# PracticeOgl Rework v2.4.2

[EN] [translation](https://translate.google.com/translate?sl=es&tl=en&u=https://github.com/AoC-Gamers/practiceogl_rework)

PracticeOgl Rework es una configuración recreativa para Left 4 Dead 2, cuyo objetivo es brindar herramientas para pruebas y prácticas de habilidades.

## Características

### PracticeOgl 1v1
- 10.000 puntos de vida para los supervivientes.
- Como infectado especial, puedes elegir el personaje con MOUSE2.
- Regeneración de infectados instantánea.
- Munición infinita.

### Comandos
```sh
- sm_give: Permite a los jugadores recibir objetos en el juego (items). Puedes usarlos sin el prefijo weapon_.
```

| T1 | T2 | T3 |
| --- | --- | --- |
| weapon_pumpshotgun | weapon_autoshotgun | weapon_rifle_m60 |
| weapon_shotgun_chrome | weapon_shotgun_spas | weapon_grenade_launcher |
| weapon_smg | weapon_rifle |  |
| weapon_smg_silenced | weapon_rifle_ak47 |  |
| weapon_smg_mp5 | weapon_rifle_sg552 |  |
| | weapon_rifle_desert |  |
| | weapon_hunting_rifle |  |
| | weapon_sniper_awp |  |
| | weapon_sniper_scout |  |
| | weapon_sniper_military |  |

| Pistol and Bomb | Melee | Other |
| --- | --- | --- |
| weapon_pistol | weapon_chainsaw | weapon_gascan |
| weapon_pistol_magnum | | weapon_propanetank |
| weapon_vomitjar | | weapon_oxygentank |
| weapon_molotov | | weapon_gnome |
| weapon_pipe_bomb | | weapon_cola_bottles |
|  |  | weapon_fireworkcrate |
|  |  | weapon_upgradepack_explosive |
|  |  | weapon_pain_pills |
|  |  | weapon_adrenaline |
|  |  | weapon_first_aid_kit |
|  |  | weapon_defibrillator |
```sh
- sm_spawn: Permite a los jugadores invocar un infectado especial en el juego.
```
| damage | Support | Boss |
| --- | --- | --- |
| smoker | boomer | tank |
| hunter | spitter | witch |
| jockey |  |  |
| charger |  |  |
```sh
- sm_tp: Activa/desactiva la cámara de tercera persona (solo para supervivientes).
```

## Instalación
1. Instala [Refined](https://github.com/AoC-Gamers/L4D2-Competitive-Refined) como base. Para los avisos de jugadas y las estadísticas de ronda, conserva las entradas de Player Skills y Player Stats en `sharedplugins.cfg` y `protectedplugins.cfg`. El modo comparte ambos plugins con los demás perfiles.
2. Con GNU Make y Python 3.10 o posterior, genera el ZIP local con `make deps-smx`, `make build-smx` y `make release`.
3. Copia las rutas `cfg/` y `addons/sourcemod/` declaradas dentro del ZIP a `left4dead2/` en el servidor.
4. Verifica los proveedores indicados en [NOTICES.md](NOTICES.md) y registra el modo como se muestra abajo.

## Configuración

### Agregar modo de juego
Para iniciar el modo 1v1 desde la consola del servidor, ejecuta `sm_forcematch practiceogl`.
Si actualizas una instalación anterior, sustituye `pr1v1` por `practiceogl` en el menú y en la configuración de carga automática.

Si `addons/sourcemod/configs/matchmodes.txt` ya incluye `practiceogl`, conserva esa entrada. En caso contrario, añade el grupo dentro de `MatchModes` siguiendo este ejemplo.

```plaintext
"MatchModes"
{
    "PracticeOgl Rework Configs"
    {
        "practiceogl"
        {
            "name" "1v1 PracticeOgl"
        }
    }
}
```
Luego, reinicia el servidor para aplicar los cambios.

## Contribuciones
Gracias por tu interés en contribuir a *PracticeOgl Rework*, Puedes reportar problemas o sugerir mejoras a través de la [página de issues](https://github.com/AoC-Gamers/practiceogl_rework/issues) o enviando un *pull request* en el [repositorio de GitHub](https://github.com/AoC-Gamers/practiceogl_rework/pulls).

## Licencias y autoría

Las configuraciones de Confogl declaran CC BY-SA 3.0. Consulta
[NOTICES.md](NOTICES.md) para la procedencia, licencias de los plugins
y componentes pendientes de confirmar.

# Copyright
*PracticeOgl Rework* es es una adaptación de "Practiceogl 1.2", usando como base la configuración ZoneMod.
Todos los complementos y códigos acondicionados son de sus respectivos autores.
```
- https://github.com/SirPlease/L4D2-Competitive-Rework
- [L4D1/2] Zombie Character Select v0.9.7 https://forums.alliedmods.net/showthread.php?p=1142969
- [L4D2] Survivor Thirdperson (1.9) [11-Dec-2022] https://forums.alliedmods.net/showthread.php?p=1712767
- [L4D1/2] Infinite Reserve Ammo https://forums.alliedmods.net/showthread.php?p=1414496
- [L4D & L4D2] Item Giver (v1.4, 08-15-2018) https://forums.alliedmods.net/showthread.php?t=308268
- [L4D2] Model Precacher https://forums.alliedmods.net/showthread.php?p=1213161
```
