"""Local Linux SourcePawn SDK cache. Keep projects independent of each other."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request

SCRIPTING = Path("addons/sourcemod/scripting")


def enabled(platform):
    return (platform == "linux" and sys.platform == "linux"
            and not os.getenv("CI") and not os.getenv("GITHUB_ACTIONS")
            and os.getenv("SMX_CACHE_DIR") != "off")


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def extract(archive, sdk):
    """Copy regular compiler files only, never extract tar links or devices."""
    with tarfile.open(archive, "r:gz") as package:
        for member in package:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not (member.isdir() or member.isreg()):
                raise ValueError("Unsafe SourceMod archive member")
            if member.isdir() or not path.is_relative_to(SCRIPTING):
                continue
            relative = path.relative_to(SCRIPTING)
            compiler = str(relative) in ("spcomp", "spcomp64")
            if not compiler and not relative.is_relative_to("include"):
                continue
            target = sdk / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with package.extractfile(member) as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            target.chmod(0o755 if compiler else 0o644)
    for name in ("spcomp", "spcomp64", "include/core.inc", "include/sourcemod.inc"):
        if not (sdk / SCRIPTING / name).stat().st_size:
            raise ValueError(f"Empty SDK input: {name}")


def prepare(cache, url, expected, sdk):
    if expected is not None and not re.fullmatch("[0-9a-f]{64}", expected):
        raise ValueError("Invalid SourceMod SHA-256")
    # Moving URLs must be revalidated by the origin on every explicit fetch.
    index = cache / (hashlib.sha256(url.encode()).hexdigest() + ".json")
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "*/*"}
    cached = expected
    if not expected and index.is_file():
        try:
            entry = json.loads(index.read_text())
            cached, etag = entry["sha256"], entry["etag"]
            if not isinstance(etag, str) or not re.fullmatch(r'"[!-~]+"', etag):
                cached = None
        except (ValueError, KeyError, TypeError):
            cached = None
    if isinstance(cached, str) and re.fullmatch("[0-9a-f]{64}", cached):
        archive = cache / (cached + ".tar.gz")
        if archive.is_file() and digest(archive) == cached:
            if expected:
                extract(archive, sdk)
                return cached, "hit"
            headers["If-None-Match"] = etag
    request = urllib.request.Request(url, headers=headers)
    try:
        response = urllib.request.urlopen(request, timeout=60)
    except urllib.error.HTTPError as exc:
        if exc.code != 304 or "If-None-Match" not in headers:
            raise
        exc.close()
        extract(archive, sdk)
        return cached, "revalidated"

    with response, tempfile.TemporaryDirectory(dir=cache) as tmp:
        incoming = Path(tmp) / "archive"
        with incoming.open("wb") as out:
            shutil.copyfileobj(response, out)
        actual = digest(incoming)
        if expected and actual != expected:
            raise ValueError("SourceMod checksum mismatch")
        extract(incoming, sdk)
        final = cache / (actual + ".tar.gz")
        if not final.is_file() or digest(final) != actual:
            incoming.replace(final)
        if not expected:
            metadata = Path(tmp) / "metadata"
            metadata.write_text(json.dumps({"sha256": actual, "etag": response.headers.get("ETag")}))
            metadata.replace(index)
        return actual, "fetched"


def install(url, destination, expected=None):
    import fcntl

    default = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache") / "sourcemod"
    cache = Path(os.getenv("SMX_CACHE_DIR") or default).expanduser()
    if not cache.is_absolute() or cache.resolve().is_relative_to(destination.resolve()):
        raise ValueError("Use an absolute cache path outside the SDK")
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise ValueError("Refusing to replace a linked SDK")
    with (cache / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
            stage, old = Path(tmp) / "sdk", Path(tmp) / "previous"
            sha, status = prepare(cache, url, expected, stage)
            if destination.exists():
                destination.rename(old)
            try:
                stage.rename(destination)
            except OSError:
                if old.exists():
                    old.rename(destination)
                raise
    print(f"SourceMod cache {status} sha256={sha} SDK={destination}")
