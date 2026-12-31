# Changelog

## [Unreleased]

### Desarrollo

- En Linux local, `make deps-smx` reutiliza una caché compartida de paquetes de SourceMod.

### Cambiado

- El perfil deja de modificar `sv_alltalk`, `sv_voiceenable`, `sv_log_onefile`, `sv_logbans` y `sv_allow_lobby_connect_only`. Configura estos valores en el `autoexec.cfg` o `server.cfg` del servidor.

- El modo respeta los valores del servidor para `coinflip_delay` y `teamflip_delay`. Ambos plugins usan `-1` por defecto, sin tiempo de espera.

- ReadyUp usa los valores del servidor para `l4d_ready_delay`, `l4d_ready_enable_sound` y `l4d_ready_chuckle`. El perfil mantiene `l4d_ready_survivor_freeze 0`.

- Confogl gestiona `l4d_ready_enabled 1` y el nombre del perfil (`l4d_ready_cfg_name`) durante la partida y restaura ambos valores al finalizar.

- El perfil 1v1 y sus archivos compartidos quedan en `cfg/cfgogl/practiceogl/`. Sustituye el ID `pr1v1` por `practiceogl` en las votaciones, la carga automática y los comandos de Confogl.

- El modo deja de iniciar y reiniciar los controles de cliente. Refined los mantiene activos con `anticheat/l4d2_cvar_tracking.smx`.

- El modo usa Player Skills y Player Stats desde la configuración compartida de Refined. Se retiraron las cargas y variables de estadísticas anteriores.

## [2.4.2] - 2026-11-20

### Corregido

- Retirados `l4d2_steady_boost` y sus cvars tras su retirada de la base competitiva.

## [2.4.1] - 2026-11-19

### Cambiado

- PracticeOgl usa `fix_pill_pass` con pase por recarga, como ZoneMod.

- Los datos y comandos por mapa de PracticeOgl se sincronizaron con ZoneMod
  1v1 v2.9.2b, incluida la configuración de Dead Center 2025.

- El ZIP instalable conserva las rutas de Confogl y reúne los plugins
  recompilados, su código fuente y los recursos de PracticeOgl. Para el
  Stripper de ZoneMod se usa la instalación de L4D2-Competitive-Rework.

### Corregido

- Al salir de PracticeOgl, Confogl usa Plugin Manager para descargar los
  plugins del modo y recargar los de carga automática.

### Desarrollo

- Make y GitHub Actions compilan y validan el ZIP a partir de las fuentes.
