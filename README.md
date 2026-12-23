# Iron Mirage

Car combat in a desert aircraft boneyard. Runs in the browser, no build step.

**Play:** https://eminovperviz.github.io/iron-mirage-vigiland/

Eleven armed cars, three times of day, two modes (last one running, waves), three difficulty levels, healing on or off, seven languages.

## Run it locally

```bash
python3 -m http.server 8080
```

Start it in this folder, then open `http://localhost:8080`. Opening `index.html` as a file does not work: ES modules and WASM need a server.

## Controls

| Key | Action |
|---|---|
| W A S D / arrows | drive |
| Space | handbrake |
| Shift | nitro |
| J / left click | machine gun |
| K / right click | selected weapon |
| F | special weapon |
| Q, E, 1-4 | change weapon |
| C, B, R | camera, look back, flip the car back |
| Esc, M | pause, mute |

Gamepad and touch screen work too.

The game is always landscape: on a phone held upright the stage turns by 90°, and a tall window gets bars above and below (`js/stage.js`).

## Heat and battery

A phone draws 30 frames a second (60 can be chosen in Settings). The title, the map, the pause and the result screens are drawn once and then left alone, so they cost nothing. `?perf=1` shows frame time, draw calls and triangles.

## Code

- `js/config.js`: every balance number (cars, weapons, difficulty, light)
- `js/game.js`: states, rules, camera, main loop
- `js/car.js`, `js/vehicles.js`, `js/cars/`: physics, liveries and moving parts
- `js/world.js`, `js/terrain.js`, `js/placed.js`: the arena
- `js/weapons.js`, `js/ai.js`, `js/fx.js`, `js/audio.js`
- `js/models.js`: loads `assets/models/*.bin`
- `js/lod.js`: distant objects use fewer triangles, the difference stays under a pixel
- `tools/blender/`: source of every model and texture (Blender Python), `tools/lods.mjs`: levels of detail and packing, see `docs/MODELS.md`
- `js/i18n.js`, `js/lang/`: texts, English is the default
- `docs/CONTRACT.md`: how the modules talk to each other

**A new language:** add `js/lang/xx.js`, then list it in `DICT` and `LANGS` in `js/i18n.js`.
The Chinese, Japanese, Arabic and Russian fonts hold only the characters in use. After changing one of those texts, cut the font again, or a new character falls back to the system font.

## Credits

three.js (MIT), Rapier (Apache-2.0). Fonts: SIL OFL (`fonts/licenses/`). Models are made by Blender scripts, textures and sounds by code.
