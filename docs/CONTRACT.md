# Iron Mirage: module contract
Plain ES modules, no build step. `import * as THREE from 'three'` via the import map (three r170). +Y up, vehicle forward = +Z local, local +X = the vehicle's LEFT side. Metres, seconds. Tuning lives in `config.js`.

## Start (index.html, `Game.boot`)
The menu comes first. `index.html` shows a picture and a bar while the code of the menu arrives, `boot()` opens the title, and `#build()` loads and builds the arena behind it while the player chooses. Until `G.ready` only `gfx`, `ui`, `audio`, `input` and `views` exist: whatever a menu can call must not touch `world`, `fx`, `sky` or `weapons` before that. A battle started earlier waits for `G.stage` behind the loading bar.
`G.flat` (class `flat` on `<html>`): a picture (`#still`) instead of the arena, nothing is drawn. True until the arena stands, and always at the title of a phone.
Building must not hold up a finger: every step takes `tick(p)`, p from 0 to 1, and awaits what it returns: null most of the time, a promise when the page has to breathe (every 10 ms).
`load(path, as)` (util.js) fetches everything in `assets/`: eight files at a time, behind the pictures of the menu, with new attempts after a lost connection. Order: physics and arena, weapons, the own car, small pictures, the rivals' cars, and last, while the game already runs, the pictures in full size (`sharpen()`, placed.js, not at `low`).
Addresses: `tools/stamp.mjs` writes `?v=<hash>` for every module into the import maps of `index.html` and `pad.html`, so a browser never mixes files of two releases. If the start fails nevertheless, the page fetches everything again past the cache, once by itself and then by the button. A file in `assets/` whose format changes needs a new name.

## G (game.js) — passed to every module constructor
`G.gfx` (Gfx) · `G.scene` · `G.camera` · `G.terrain` · `G.world` · `G.fx` · `G.audio` · `G.weapons` · `G.ui` · `G.input` · `G.cars: Car[]` · `G.views: View[]` · `G.player: Car|null` (= `views[0].car`) · `G.time` (s) · `G.dt`
`G.ready` · `G.flat` · `G.stage` (promise: the arena stands) · `G.state`: 'load' | 'title' | 'garage' | 'play' | 'pause' | 'end' · `G.opts = {car:0..10, car2:0..10, time:'dusk'|'noon'|'night', diff:'easy'|'normal'|'hard', enemies:1..7, bots:0..6, mode:'duel'|'survival', heal:'off'|'on', split:'rows'|'cols'}`
`G.onHit(victim, dmg, attacker, kind)` · `G.onKill(victim, attacker)` · `G.finish(true|false|View)`: won, lost, or the one player who is left

## Players (view.js, hud.js)
Everything that belongs to one player sits in a `View`: `i` (0|1) `cam` `car` `hud` `stats = {kills, dmg, taken, time, wave, score, shots, hits}` `hurt turbo frost` (edges of the picture) `mode` (camera) `won` `focus`. `G.views` has one or two of them; `G.two` is the mode, `G.tally` the battles won. Never ask for "the player": `car.view` says whose car it is (null for a bot), `G.near(pos)` is the distance to the closest player, `G.eye(pos)` the closest camera, `G.ally(a, b)` two players who fight the waves together. A weapon never hurts, freezes or pushes an ally: `car.damage` and `world.explode` see to it themselves, anything else that moves a car must ask first.
`view.bump(p)` shakes camera and controller. `Hud`: `feed(text, kind)` · `announce(text, sub, seconds)` · `hit(dmg, shielded)` · `hurt(fromPos)` · `update(dt)` · `size(w, h, k, rem)`. In half a screen, and in a window up to 860 px wide, `ui.size()` shrinks the panel with `--hk` until it fits. `opts.split` decides how two players share the screen: rows (default) or columns; a change takes effect at the next `G.resize()`, also in a pause. The own hit points are the bar on that panel: four parts and the percentage, pale where the last hits took something, a cyan strip while the shield holds.
What moves with the picture is no element of the page: the sight with its distance, the arrows, the hit and hurt marks and all that is inside the ring of the radar. `Marks` in hud.js paints them into the picture after its last pass: one mesh in `gfx.pFinal.scene`, filled for each view in `gfx.onView`, every mark a rectangle whose shape is worked out in the shader. So they are as fine as the 3D picture (`gfx.rt`) and lie below the panels. An element that changes in every picture makes the browser put the whole screen together anew, and that costs a phone more than everything else in the battle screen. The other figures are elements: they look for a change fifteen times a second and write only what has changed, and every panel has a layer of its own that is no larger than the panel (`will-change: opacity` in style.css). Something new that moves in every picture belongs into `Marks`, a new panel needs such a layer.

## Drawing (gfx.js, lod.js, placed.js)
Nothing is drawn that nobody sees: `gfx.onView` callbacks pick the level of every `Item`/`Mover` for exactly this picture, a `Batch` draws all parts of one material in one call, a `Herd` draws many copies of one small thing. `Placer.put()` adds a model to the batches, `Placer.make()` gives a thing that breaks meshes of its own, `Placer.moving()` is for pumpjacks and the radar. Lists are made again only when the camera has moved (`viewNow()` in lod.js changes) or a thing has; `inView(sphere)` tells whether the last picture showed a place. A batch whose things move by themselves is made with `live` and sorts out its shadows in every frame.
`gfx.resize(w, h, n, rows)`: n pictures, side by side or one below the other · `gfx.rows` says which · `gfx.render(dt, time, views)` draws them one after the other. A new size clears the canvas, so `resize` only notes it and the next `render` sets it. `onView(eye, focus, view)` runs before each.
Shadows: `gfx.staticCasters` go once into the big map (`gfx.dirtyStatic()` asks for a new one, `gfx.dirtyStatic(sphere)` for that place in it), `gfx.dynCasters` every frame into a small one around each player.
Frames: `game.loop` keeps to `set.fps` (phones 30 or 60, desktop 60). `game.still` screens (title, pause, map choice, result on a phone) are drawn three times and then left alone; `game.redraw()` asks for a new picture. `?perf=1` shows frame time, draw calls and triangles.
Size: `gfx.scale` gives way when frames come late, `gfx.cool` when the phone is warm: `game.heat(load, battery)` is called from outside, by the Android app, and moves both `gfx.cool` and `game.fps`.
No loading in the middle of a battle: behind the loading screen `gfx.compile()` makes the shaders, `gfx.rehearse(views)` draws one picture with everything in it and `gfx.done()` waits for the graphics card. What exists only after somebody fires it needs a sample in `weapons.warm()`. Long work is a generator in short steps (`painting()` in vehicles.js) or goes to a worker (audio.js); a dent sends only the blocks of points it moved; the rivals of a wave enter one after the other.
Landmarks: `SITES` in terrain.js holds outline and places; the ground, the plants, the colliders and the drivers' obstacles follow from it.

## Car (car.js)
`id` (int) `def` (CARS entry) `view: View|null` `pos,vel,fwd,up,left: Vector3` `quat` `speed` (signed fwd m/s) `radius` `height` `hp` `maxHp` `alive` `nitro` 0..100 `nitroOn` `grounded` `airTime` `frozen` (s left) `target: Car|null`
`input = {throttle -1..1, steer -1..1 (+1 = LEFT), handbrake, nitro, gun, fire, special}` (booleans are levels, not edges)
`w = {slots:{homing,rocket,mortar,mine}, cur:'homing', heat 0..1, hot:bool, special:int, charge 0..1, cd:number}`
`damage(amount, attacker|null, point: Vector3|null, kind)` · `impulse(vec3 deltaV (m/s), spin=0)` · `repair(n)` · `muzzle('gun'|'roof', out: Vector3)` world position · `gunMount`, `roofMount`: Object3D (roofMount holds the visible weapon model) · `group`: Object3D

## World (world.js)
`ray(origin, dir(unit), max, {ignore: Car|null, cars=true})` -> `{dist, point, normal, car|null, ent|null}` | null · `los(a: Vector3, b: Vector3)` bool (statics only)
`ground(x,z)` height · `explode(pos, radius, dmg, attacker, {kind='blast', force=1, size=1, fx=true})` damages cars + destructibles, pushes bodies, spawns fx + sound
`damageEnt(ent, dmg, attacker)` · `ents: [{kind, pos, hp, alive, explosive:bool}]` · `pickups: [{type:'homing'|'rocket'|'mortar'|'mine'|'repair'|'nitro'|'special', pos, active}]`
`obstacles: [{x,z,r}]` coarse circles for AI avoidance · `spawnPoints: [{x,z,a}]`
Collision groups (`GROUP` in config.js) only serve questions: a ray that ignores cars, a probe that ignores cars and the ground. Everything still touches everything, and a collider without a group is in all of them.

## Fx (fx.js) — `new Fx(G, noiseTexture)`; `update(dt)`; `reset()`
Pooled, zero allocation per call where practical, premultiplied-alpha particles in ONE draw call.
`explosion(pos, size=1, {ground=true, tint})` · `muzzle(pos, dir, vel)` · `tracer(from, dir, dist, speed)` · `spark(pos, normal, n=8)` · `dust(pos, vel, amount=1)` · `smoke(pos, vel, {size=1, life=1.5, color=0x333333, alpha=.5, rise=1})` · `fire(pos, vel, size=1)` · `trail(pos, color=0xddccbb, size=.5)`
`decal(pos, normal, size, 'scorch'|'crater')` · `skid(key:int, pos, normal, width, alpha)` continuous ribbons, alpha 0 breaks the ribbon · `debris(pos, vel, n=8, color=0x555555)` tumbling shards that bounce
`lightning(a, b, life=.18)` · `ring(pos, radius, color, life=.6)` ground shockwave · `twister(pos, radius, power)` per frame · `flame(pos, dir, range)` per frame · `frost(pos, size)` · `burst(pos, color)` pickup sparkle · `glow(pos, color, size, intensity=1)` immediate mode, one frame

## Audio (audio.js) — `new Audio3D(G)`; all WebAudio synthesis, no files. The sounds are made after the first tap, by a worker that runs the same file; without one the page makes them in slices of 5 ms
`unlock()` from a gesture · `play(name, pos=null, gain=1, rate=1)` · `update(dt)` (engines of G.cars; every sound is heard by the closest view; side by side, each player hears on their own side) · `music('menu'|'battle'|null)` · `intensity(0..1)` · `setMute(b)` `muted` · `setVol('sfx'|'music', 0..1)` · `loop(key, name, on, pos)` for held sounds (flame, twister, nitro, skid)
names: gun impact ricochet explosion big missile rocket mortar mine beep arc jet bomb swarm twister flame freeze shatter pickup repair nitro crash metal land lock empty hit ui ok win lose tick go horn

## Weapons (weapons.js) — `new Weapons(G)`; `reset()`; `update(dt)` handles every car: targeting, gun, slots, projectiles, specials · `give(car, type)` · `cycle(car, ±1)` · `select(car, type)` · `projectiles` · `threat(car)` nearest homing missile chasing car or null
## Bot (ai.js) — `new Bot(G, car, skillKey)`; `update(dt)` writes `car.input` and may call `G.weapons.select`

## UI (ui.js, lobby.js, input.js, touch.js, i18n.js, index.html, css/style.css)
`new UI(G, cb)`; `loading(p, key)` · `title()` · `garage()` · `lobbyScreen()` · `rules()` · `play()` · `pause(b)` · `result()` · `update(dt)` · `nav(device, 'up'|'down'|'left'|'right'|'ok'|'back'|'start')`: a menu key from a gamepad or a phone
`cb = {selectCar(i), start(opts), resume(), restart(), quit(), garage(), lobby(), set(key, value)}` (keys: lang, quality, fps, sfx, music, mute)
`new Input(G, cb)`: `update(dt)` fills `out[0]` and `out[1]`, the same shape as `car.input`; `cb = {pause, cycle(±1, i), select(type), camera(i), reset(i), mute, nav(device, key), gone(device), back(device)}`. One player drives with everything at once. Two players hold one device each, named in `ui.lobby.dev`: `keysL`, `keysR`, `pad0`..`pad3` or `phone:<id>`. The page never zooms: `touch-action` in style.css for fingers, a refused `ctrl`+wheel for trackpads (input.js); a new list that scrolls sideways or down still works, anything that wants a pinch does not.
`ui.lobby`: `join(device)` · `leave(i)` · `gone(device)`: in a battle the seat is kept in `lost` and the game pauses, `join` gives it back.

## Skills (guide.js)
The page behind the "Skills" button: `page(tab, opts, cars)` writes what every weapon, special and bonus does and how many hit points it takes, `loss(special)` and `body(car, heal)` give the garage its figures. Every figure is worked out from config.js, so a change in the balance shows up here by itself. Two values in `SPECIAL` exist only for this page, because only a battle can tell them: `lands` (how many of the bombs usually hit one car) and `holds` (seconds in the twister). A new weapon or special needs a line in `HIT`, an icon in hud.js and the texts `sk.<id>`.

## Phones (net.js on the big screen, pad.js on the phone)
`new PhoneHost({state(s), seat(id), join(id), leave(id), key(id, k), act(id, a)})` (`seat`: true if this phone holds a seat): `code` · `link` · `qr()` · `read(id)` → input · `tell(id, {ui, n, lang, car, hp})` · `buzz(id, ms)` · `close()`. Both files are loaded only for two players.
One unordered, unreliable WebRTC channel per phone, short JSON texts. Phone → screen: `{d:[seq, x, y, buttons]}` the whole state, up to 20 or more a second with a thumb down and 4 without; `{k}` menu key; `{a}` swap, pause, camera, reset; `{bye}`. Screen → phone: `{s, ui, n, lang, car, hp}` always complete; `{z: ms}` vibrate; `{off}` the same phone opened a newer page; `{bye}`. Both sides drop everything that is not a known word or a number in its range. The room prefix, the alphabet of the code and the version `PROTO` stand in both files: change them together.

`t(key)` from i18n.js, English default, 7 languages; car names and blurbs live there under `car.<id>.name/.driver/.bio/.special`.
