"""Local Linux checks. No SDK or Internet connection needed."""
import concurrent.futures
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

DEPS = Path(__file__).resolve().parents[2] / "scripts" / "deps"
sys.path.insert(0, str(DEPS))
import smx_cache as cache


@unittest.skipUnless(sys.platform == "linux", "Linux cache")
class CacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = self.root / "cache"
        self.sdk = self.root / "sdk"
        self.archive = self.root / "source.tar.gz"
        env = patch.dict(os.environ, SMX_CACHE_DIR=str(self.store), CI="", GITHUB_ACTIONS="")
        env.start()
        self.addCleanup(env.stop)
        self.pack()

    def pack(self, extra="plugins/unused.smx"):
        with tarfile.open(self.archive, "w:gz") as package:
            for name in ("spcomp", "spcomp64", "include/core.inc", "include/sourcemod.inc", extra):
                item = tarfile.TarInfo(str(cache.SCRIPTING / name))
                item.size = 3
                package.addfile(item, io.BytesIO(b"sdk"))
        self.sha = hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def install(self):
        cache.install(self.archive.as_uri(), self.sdk, self.sha)

    def test_hit_offline_and_independent_outputs(self):
        self.install()
        self.archive.unlink()
        second = self.root / "other"
        cache.install("https://invalid.invalid", second, self.sha)
        compiler = self.sdk / cache.SCRIPTING / "spcomp"
        self.assertTrue(os.access(compiler, os.X_OK))
        self.assertFalse((compiler.parent / "plugins").exists())
        compiler.write_bytes(b"local")
        self.assertEqual((second / cache.SCRIPTING / "spcomp").read_bytes(), b"sdk")

    def test_repair_and_reject_incorrect_digest(self):
        self.install()
        blob = self.store / (self.sha + ".tar.gz")
        blob.write_bytes(b"bad")
        self.install()
        self.assertEqual(cache.digest(blob), self.sha)
        self.sha = "0" * 64
        with self.assertRaises(ValueError):
            self.install()
        self.assertTrue((self.sdk / cache.SCRIPTING / "spcomp").is_file())

    def test_reject_traversal_without_replacing_sdk(self):
        self.install()
        self.pack("../../../../escape")
        with self.assertRaises(ValueError):
            self.install()
        self.assertFalse((self.store / (self.sha + ".tar.gz")).exists())
        self.assertTrue((self.sdk / cache.SCRIPTING / "spcomp").is_file())

    def test_concurrent_fetch(self):
        command = [sys.executable, "-c",
                   "import smx_cache as c,sys; c.install(sys.argv[1],c.Path(sys.argv[2]),sys.argv[3])",
                   self.archive.as_uri(), str(self.sdk), self.sha]
        def run(_):
            return subprocess.check_output(command, cwd=DEPS, text=True)
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            results = list(pool.map(run, range(3)))
        self.assertEqual(sum("fetched" in result for result in results), 1)
        self.assertEqual(sum("hit" in result for result in results), 2)

    def test_moving_source_revalidates_and_refreshes(self):
        url = "https://example.invalid/latest"
        def respond(request, timeout):
            stream = io.BytesIO(self.archive.read_bytes())
            stream.headers = {"ETag": '"v1"'}
            return stream

        def unchanged(request, timeout):
            self.assertEqual(request.get_header("If-none-match"), '"v1"')
            raise cache.urllib.error.HTTPError(url, 304, "unchanged", {}, None)

        with patch.object(cache.urllib.request, "urlopen", respond):
            cache.install(url, self.sdk)
        with patch.object(cache.urllib.request, "urlopen", unchanged):
            cache.install(url, self.sdk)
        self.pack("include/new.inc")
        with patch.object(cache.urllib.request, "urlopen", respond):
            cache.install(url, self.sdk)
        self.assertTrue((self.sdk / cache.SCRIPTING / "include/new.inc").exists())

    def test_original_path(self):
        self.assertFalse(cache.enabled("windows"))
        for setting in ({"CI": "true"}, {"GITHUB_ACTIONS": "true"}, {"SMX_CACHE_DIR": "off"}):
            with patch.dict(os.environ, setting):
                self.assertFalse(cache.enabled("linux"))


if __name__ == "__main__":
    unittest.main()
