# Models: how they are built

Every mesh is made in Blender by a Python script and written to `assets/models/<name>.bin`. Those are the originals; the game loads `assets/mesh/<name>.bin`, which the last command here makes from them.

    pip install bpy pillow numpy          # Blender as a module, Python 3.13
    cd tools/blender
    SHOTS=/some/dir python build.py wolf --quick --preview   # lod0 + contact sheet, writes nothing to assets
    python build.py wolf                                     # writes assets/models/wolf.bin (lod0 + lod1)
    VIEW=0,2 ... --preview                                   # only some of VIEWS

Then derive the coarser levels and write the file for the game (always after a build, the result depends on the full mesh only):

    npm install --prefix /some/dir --no-save meshoptimizer@1.3.0
    MESHOPT=/some/dir node tools/lods.mjs wolf               # no name: every model that has no levels yet
    MESHOPT=/some/dir node tools/pack.mjs wolf               # writes assets/mesh/wolf.bin; no name: every model

* `lib.py` the kit: `Model` (box, cyl, lathe, sph, tor, tube, plate, text, grid, blob, cushion, shell, cut, flare, hit), `mat()`, export, AO, preview.
* `parts.py` shared vehicle parts: wheel, headlamp, lampbox, mirror, wiper, plate, seat, driver, spikes, bolts, armor, exhaust, spring, underbody, jerry. `air.py` aircraft, `snow.py` snow caps, icicles, logs and lit windows.
* `models/<name>.py` has `make(lod) -> layers` and `VIEWS`. `models/wolf.py` is the reference vehicle: copy its structure.

Coordinates: X side (+X = left flank), Y up, Z forward, metres, ground at y = 0.

## Layers
`body` paint, coloured by the livery atlas painted in `js/vehicles.js` (`D.<id>.paint`) · `trim` vertex colour/roughness/metal/emission · `glass` see-through ·
`part:<name>` a piece that can be shot off · `wf`/`wr` front/rear wheel around its own hub, outer face +X · `tex:<name>` tiling texture from `assets/tex` ·
`skin:<name>` one-off texture · `col` invisible collision mesh (world models only, a few hundred triangles, boxes and coarse hulls).

## Levels
`tools/lods.mjs` gives every model levels with a known error in metres (3 mm, 8 mm, 22 mm ... 160 mm). `js/lod.js` draws the coarsest level whose error stays
below .65 of a pixel at the present distance and resolution, so the change cannot be seen, and a car 40 m away costs a tenth of a near one.

## Files for the game
`tools/pack.mjs` makes `assets/mesh` from `assets/models`: two fifths of the size, 10.4 MB instead of 24. `js/mesh.js` reads it, for `js/models.js` in two or three workers, for the tool in node: it reads back every file and stops when a single corner differs from what it wrote.

* A shape that is there several times (a bolt, a wheel nut, a plate) is stored once; the others are movements of it. All levels use the points of the full mesh. Where a piece is gone at a coarser level, the one beside it reaches over its place: such a version is stored with those points and is never swapped for another.
* Everything else is a small difference from what one would expect, one row of bytes for each kind, and gzip on top. No coder of our own: unpacking has to be quick on a phone.
* Places are rounded to .25 mm on cars and weapons and to .5 mm in the arena, normals to .6 degrees (.1 on paint and glass, which mirror the sky), occlusion to 9 of 255. Neighbouring pieces keep their common points, so nothing cracks.

An old page may still be open when a release changes this format: then the new files need a new folder.

## Pictures
`assets/tex/<name>_{d,n,arm}.webp` (colour, normal, occlusion/roughness/metal), `plants.webp` and `pines.webp` are the originals, made by `tools/blender/textures.py`, `skins.py`, `signs.py`, `plants.py` and `pines.py` (the trees themselves are put together in `js/maps/whiteout.js`).
The game never loads them. It loads two lighter sets, which one command makes from them (always after a change to an original):

    npm install --prefix /some/dir --no-save sharp@0.35.6
    SHARP=/some/dir node tools/pictures.mjs                  # all of them, or by name: concrete signs_d

* `assets/tex/s/` half the size: all a start needs, and all that `low` ever loads.
* `assets/tex/l/` the full size, for `medium` and `high`: `sharpen()` in `js/placed.js` fetches them one after the other while the game already runs.

A small picture is exactly the first mip level of the full one, so the full one only adds a level and nothing drawn from the others changes. The rows lie bottom first, so the pictures look upside down in a viewer.
Look at the numbers and at a near wall before you turn a quality down in the tool: rough normal maps forgive a lot, weak relief on smooth metal is gone first.

The logo and the icon are drawn by `python tools/logo.py` (needs `fonttools brotli`) as `docs/logo.svg` and `docs/icon.svg`; the head of the script says where the same drawing stands in the game. The billboard at the south end, made by `signs.py`, uses the same aircraft.

## Budget (triangles)
| | lod0 | lod1 |
|---|---|---|
| vehicle with four wheels | 90-130k | 20-35k |
| aircraft | 25-60k | 5-10k |
| building | 15-40k | 3-8k |
| small prop (barrel, crate, pump) | 1-4k | 200-600 |

`m.lod` is 1 in the light build: subdivision drops one level, bevels, text and bolts are skipped automatically; skip other small detail yourself with `if not m.lod`.

## What good looks like
1. The silhouette reads as a real machine of that kind: correct proportions, stance, overhangs. Curved panels are subdivided surfaces with crisp character lines, not boxes.
2. Real shut lines, real openings with glass, a visible interior, gaskets, lamps with bowls and lenses, fasteners where parts meet. Everything is attached to something.
3. No edge is razor sharp: bevel everything the camera can come near.
4. Nothing floats, pokes through a panel, z-fights, or shows a black flipped face.
5. Three levels of detail: big shapes, medium parts (vents, handles, hinges), small parts (bolts, hoses, badges), with quiet areas between.
