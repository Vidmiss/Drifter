<img src="pack.png" width="96" align="right" alt="">

# Drifter

Every death drops you somewhere random in the world. The world border stays at its full vanilla size, so your next life can start millions of blocks from the last one, and your death point is the only way back to your stuff.

Runs on Minecraft Java **1.21 to 26.4** as a data pack, a Paper plugin, or a Fabric / NeoForge / Forge mod.

## Features
- Random safe landing after every death, anywhere inside the world border (water, lava, fire, cactus, magma, powder snow and similar are avoided)
- Full-size world border in every dimension
- Spawn protection for a few seconds after landing
- Death coordinates and distance after each drift, click to copy (Nether deaths converted 8:1)
- Brand-new players start somewhere random too
- Optional: land near where you died, beds and respawn anchors cancel the teleport, chaos mode (one death moves everyone)
- Settings screen on 1.21.6+ (`/function drifter:settings`), clickable chat menu on older versions
- Landing radius commands for operators: `/function drifter:radius/set {blocks:5000}`, `radius/shrink`, `radius/grow`, `radius/reset`
- Player menu: `/trigger drifter` or the Quick Actions key (1.21.6+)
- All operator commands: `/function drifter:help`

## Downloads
| Platform | 1.21 – 1.21.4 | 1.21.5 | 1.21.6 – 26.4 |
|---|---|---|---|
| Data pack | `Drifter-datapack-1.21-26.4.zip` (one file, all versions) | | |
| Paper | `Drifter-paper-1.21-1.21.4` | `Drifter-paper-1.21.5` | `Drifter-paper-1.21.6-26.4` |
| Fabric (needs Fabric API) | `Drifter-fabric-1.21-1.21.4` | `Drifter-fabric-1.21.5` | `Drifter-fabric-1.21.6-26.4` |
| NeoForge | `Drifter-neoforge-1.21-1.21.4` | `Drifter-neoforge-1.21.5` | `Drifter-neoforge-1.21.6-26.4` |
| Forge | `Drifter-forge-1.21-1.21.4` | `Drifter-forge-1.21.5` | `Drifter-forge-1.21.6-26.4` |

## Branches
Every download also lives unpacked on its own branch, with a `build.sh` that rebuilds it:

| Branch | Builds |
|---|---|
| `datapack` | `Drifter-datapack-1.21-26.4.zip` |
| `paper/1.21-1.21.4`, `paper/1.21.5`, `paper/1.21.6-26.4` | Paper plugin jars (Java source + pack) |
| `fabric/1.21-1.21.4`, `fabric/1.21.5`, `fabric/1.21.6-26.4` | Fabric jars |
| `neoforge/1.21-1.21.4`, `neoforge/1.21.5`, `neoforge/1.21.6-26.4` | NeoForge jars |
| `forge/1.21-1.21.4`, `forge/1.21.5`, `forge/1.21.6-26.4` | Forge jars |

They are generated from `main`: edit here, then run `python3 release.py && python3 make_branches.py`.

## Building
Needs Python 3 and a JDK 21+.

```sh
# Paper plugin classes (compiled against small stubs of the Bukkit methods it uses)
javac --release 21 -d paper/build/stubs $(find paper/stubs -name '*.java')
javac --release 21 -cp paper/build/stubs -d paper/build/classes paper/src/drifter/paper/DrifterPlugin.java

python3 gen_pack.py   # writes the pack source into ./drifter
python3 release.py    # builds every download into ./dist
```

`icon.py` draws the 32×32 pixel-art icon (`pack.png`) from a hand-placed grid.

`paper/build.gradle.kts` builds the plugin against the real Paper API instead, if you prefer.

## How the versions are handled
| Folder in the data pack | Versions | Differences |
|---|---|---|
| `data/` | 1.21 – 1.21.4 | JSON text components, `SpawnX` respawn data, chat settings menu |
| `drifter_1_21_5/` | 1.21.5 | SNBT text components, `respawn` data, chat settings menu |
| `drifter_1_21_6/` | 1.21.6 – 26.4 | SNBT text components, settings dialog, Quick Actions dialog |

The mods and Paper jars each carry just the folder for their range.

## Validation
`validate.py` parses every command (macro lines are filled with sample values) against the real command tree of a Minecraft version, and checks registry IDs, text components, click events and dialogs. Trees and registries come from [misode/mcmeta](https://github.com/misode/mcmeta) (`commands/data.json` and `registries/data.json` on tags like `26.3-summary`).

```sh
python3 validate.py variants/modern path/to/commands.json path/to/registries.json --sample=settings=settings.snbt
python3 validate.py variants/legacy path/to/1.21.4-commands.json path/to/1.21.4-registries.json --legacy-text
```
