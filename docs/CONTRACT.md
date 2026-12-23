# Dəmir Sərab (Iron Mirage) — module contract
Plain ES modules, no build step. `import * as THREE from 'three'` via the import map (three r170). +Y up, vehicle forward = +Z local, local +X = the vehicle's LEFT side. Metres, seconds. Tuning lives in `config.js`.

## G (game.js) — passed to every module constructor
`G.gfx` (Gfx) · `G.scene` · `G.camera` · `G.terrain` · `G.world` · `G.fx` · `G.audio` · `G.weapons` · `G.ui` · `G.input` · `G.cars: Car[]` · `G.player: Car|null` · `G.time` (s) · `G.dt`
`G.state`: 'load' | 'title' | 'garage' | 'play' | 'pause' | 'end' · `G.opts = {car:0..10, time:'dusk'|'noon'|'night', diff:'easy'|'normal'|'hard', enemies:1..7, mode:'duel'|'survival'}`
`G.stats = {kills, dmg, taken, time, wave, score, shots, hits}` · `G.onHit(victim, dmg, attacker, kind)` · `G.onKill(victim, attacker)`

## Drawing (gfx.js, lod.js, placed.js)
Nothing is drawn that nobody sees: `gfx.onView` callbacks pick the level of every `Item`/`Mover` for exactly this picture, a `Batch` draws all parts of one material in one call, a `Herd` draws many copies of one small thing. `Placer.put()` adds a model to the batches, `Placer.make()` gives a thing that breaks meshes of its own, `Placer.moving()` is for pumpjacks and the radar.
Shadows: `gfx.staticCasters` go once into the big map (`gfx.dirtyStatic()` asks for a new one), `gfx.dynCasters` every frame into the small one around the player.
Frames: `game.loop` keeps to `set.fps` (phones 30 or 60, desktop 60). `game.still` screens (title, pause, map choice, result on a phone) are drawn three times and then left alone; `game.redraw()` asks for a new picture. `?perf=1` shows frame time, draw calls and triangles.
Landmarks: `SITES` in terrain.js holds outline and places; the ground, the plants, the colliders and the drivers' obstacles follow from it.

## Car (car.js)
`id` (int) `def` (CARS entry) `name` `isPlayer` `pos,vel,fwd,up,left: Vector3` `quat` `speed` (signed fwd m/s) `radius` `height` `hp` `maxHp` `alive` `nitro` 0..100 `nitroOn` `grounded` `airTime` `frozen` (s left) `target: Car|null`
`input = {throttle -1..1, steer -1..1 (+1 = LEFT), handbrake, nitro, gun, fire, special}` (booleans are levels, not edges)
`w = {slots:{homing,rocket,mortar,mine}, cur:'homing', heat 0..1, hot:bool, special:int, charge 0..1, cd:number}`
`damage(amount, attacker|null, point: Vector3|null, kind)` · `impulse(vec3 deltaV (m/s), spin=0)` · `repair(n)` · `muzzle('gun'|'roof', out: Vector3)` world position · `gunMount`, `roofMount`: Object3D (roofMount holds the visible weapon model) · `group`: Object3D

## World (world.js)
`ray(origin, dir(unit), max, {ignore: Car|null, cars=true})` -> `{dist, point, normal, car|null, ent|null}` | null · `los(a: Vector3, b: Vector3)` bool (statics only)
`ground(x,z)` height · `explode(pos, radius, dmg, attacker, {kind='blast', force=1, size=1, fx=true})` damages cars + destructibles, pushes bodies, spawns fx + sound
`damageEnt(ent, dmg, attacker)` · `ents: [{kind, pos, hp, alive, explosive:bool}]` · `pickups: [{type:'homing'|'rocket'|'mortar'|'mine'|'repair'|'nitro'|'special', pos, active}]`
`obstacles: [{x,z,r}]` coarse circles for AI avoidance · `spawnPoints: [{x,z,a}]`

## Fx (fx.js) — `new Fx(G, noiseTexture)`; `update(dt)`; `reset()`
Pooled, zero allocation per call where practical, premultiplied-alpha particles in ONE draw call.
`explosion(pos, size=1, {ground=true, tint})` · `muzzle(pos, dir, vel)` · `tracer(from, dir, dist, speed)` · `spark(pos, normal, n=8)` · `dust(pos, vel, amount=1)` · `smoke(pos, vel, {size=1, life=1.5, color=0x333333, alpha=.5, rise=1})` · `fire(pos, vel, size=1)` · `trail(pos, color=0xddccbb, size=.5)`
`decal(pos, normal, size, 'scorch'|'crater')` · `skid(key:int, pos, normal, width, alpha)` continuous ribbons, alpha 0 breaks the ribbon · `debris(pos, vel, n=8, color=0x555555)` tumbling shards that bounce
`lightning(a, b, life=.18)` · `ring(pos, radius, color, life=.6)` ground shockwave · `twister(pos, radius, power)` per frame · `flame(pos, dir, range)` per frame · `frost(pos, size)` · `burst(pos, color)` pickup sparkle · `glow(pos, color, size, intensity=1)` immediate mode, one frame

## Audio (audio.js) — `new Audio3D(G)`; all WebAudio synthesis, no files
`unlock()` from a gesture · `play(name, pos=null, gain=1, rate=1)` · `update(dt)` (engines of G.cars, listener = G.camera) · `music('menu'|'battle'|null)` · `intensity(0..1)` · `setMute(b)` `muted` · `setVol('sfx'|'music', 0..1)` · `loop(key, name, on, pos)` for held sounds (flame, twister, nitro, skid)
names: gun impact ricochet explosion big missile rocket mortar mine beep arc jet bomb swarm twister flame freeze shatter pickup repair nitro crash metal land lock empty hit ui ok win lose tick go horn

## Weapons (weapons.js) — `new Weapons(G)`; `reset()`; `update(dt)` handles every car: targeting, gun, slots, projectiles, specials · `give(car, type)` · `cycle(car, ±1)` · `select(car, type)` · `projectiles` · `threat(car)` nearest homing missile chasing car or null
## Bot (ai.js) — `new Bot(G, car, skillKey)`; `update(dt)` writes `car.input` and may call `G.weapons.select`

## UI (ui.js, input.js, i18n.js, index.html, css/style.css)
`new UI(G, cb)`; `loading(p, key)` · `title()` · `garage()` · `play()` · `pause(b)` · `result({win, stats})` · `update(dt)` reads G each frame · `feed(text, kind)` · `announce(text, sub)` · `hit(dmg)` hit marker · `hurt(fromPos)` direction arc
`cb = {selectCar(i), start(opts), resume(), restart(), quit(), garage(), set(key, value)}` (keys: lang, quality, fps, sfx, music, mute)
`new Input(G, cb)`: `update(dt)` returns the same object shape as `car.input`; `cb = {pause, cycle(±1), select(type), camera, reset, mute}`; `lookBack` bool; keyboard + mouse + touch + gamepad.
`t(key)` from i18n.js, English default, 8 languages; car names and blurbs live there under `car.<id>.name/.driver/.bio/.special`.
