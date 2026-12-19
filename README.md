# Euphoria Fighter

**Moonlight Blades Shine Entertainment | PC art and animation edition 0.3**

Three armed fighters, two locations, 95 complete raster drawings. This edition opens directly into an **animation viewer**, not a playable match. It preserves all nine ordered pairings on either stage, including mirrors. There are no movement commands, CPU opponents, combat, scoring, match modes or audio in this milestone.

## Two frames from the viewer

**Midnight Crossing** | Jin Ha-yul and Baek Seol-a below the last train. The nameplates and control strip are active mouse targets.

![Jin with her saber facing Seol-a with her scythe on the wet rail crossing](print/crossing.png)

**Solstice Hall** | Yun Na-rae and Baek Seol-a on the observatory floor, with the interface hidden.

![Na-rae with open war fans facing Seol-a in front of the golden orrery](print/solstice.png)

## Launch on PC

Extract the complete archive. Open a terminal in the `EuFi` folder next to `eufi.py`. Use **Python 3.10.0** with **Pygame 2.6.1**. In a fresh virtual environment with that interpreter:

```sh
python -m pip install -r requirements.txt
python eufi.py
```

On Windows you can use `py -3.10` instead of `python`; on Linux use `python3.10` if needed. No artwork build, font installation, network or audio device is needed to launch. The only runtime dependency is Pygame.

The software canvas is 683 x 384 at 60 updates per second. The default window presents it at 1366 x 768 with sharp 2x nearest-neighbor scaling. Other window sizes use the largest centered integer scale that fits. Windows smaller than the native canvas use a reduced image. Fullscreen uses the desktop mode.

## Controls

| Action | Keys | Mouse |
| --- | --- | --- |
| Select left fighter | A / D | Click left portrait or name |
| Select right fighter | Left / Right | Click right portrait or name |
| Change stage and center | S, Down / Up | Click the location name |
| Pause or resume | Space or P | Pause / Play |
| Previous or next distinct exposure | Comma / period | Right / left click Step while paused |
| Switch between normal and half speed | T | Click 1X / 0.5X |
| Pan or center camera | Home centers | Drag scene sideways; right-click to center |
| Hide or restore UI and cursor | H | Hide; restore with H |
| Fullscreen or window | F or F11 | Display |
| Exit | Esc | Close the window |

The bottom hints also accept clicks. Left-click advances; right-click reverses. Stepping automatically pauses and skips held ticks until at least one drawing changes. Focus loss pauses playback. Changing a selection while paused does not resume it. Pan stops before the widest exposure clips, including the tips of Seol-a's wings.

## Cast

| Fighter | Equipment | Performance | Drawings / ticks at 1x |
| --- | --- | --- | --- |
| Jin Ha-yul, 26 | Crescent saber | Low check, forward weight transfer, delayed ponytail and knot | 31 / 100 |
| Baek Seol-a, 29 | Lunar scythe | Gather, wing opening, slow settling of the feathers | 32 / 126 |
| Yun Na-rae, 28 | Twin war fans | Fold, opposing wrist sweeps and quick fan release | 32 / 107 |

## Development

- `eufi.py`, `reel.py`, `projection.py` and `catalog.json` are the launcher, playback model, raster projection and catalog. The studio programs are not imported by the viewer.
- `drawings/` holds every full-resolution editable RGBA master and timing sheet. `art/` holds the player-ready atlases, metadata, interface and layered scenery. `print/` holds the examples above and the [jacket illustration](print/seol-a.png).
- Run `python -m unittest -v` for the regression suite or `python measure.py --frames 3600` for uncapped rendering measurements. For a diagnostic still use `python eufi.py --frames 120 --capture frame.png`. Set `SDL_VIDEODRIVER=dummy` before launching for offscreen checks.
- See [Raster production and verification](ART.md) for the offline tools, editable source conventions and actual validation limits.

The supplied 0.2 archive lacked Git metadata. This delivery initializes a **local** `main` history for the extracted project, not a rewritten copy of the hosting repository. Extract hidden files and add the folder containing `eufi.py` to GitHub Desktop. No remote or authentication data is configured. See [LICENSE](LICENSE).