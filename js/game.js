// Entry point: boot, game states, rules, camera and the main loop.
import * as THREE from 'three';
import { BOOST, QUALITY, PHONE, FPS, CARS, PHYS, RULES, SPECIAL, TIMES, WEAPONS } from './config.js';
import { Gfx, atmo } from './gfx.js';
import { Sky } from './sky.js';
import { groundTextures } from './textures.js';
import { Terrain, height, RUN, runWorld } from './terrain.js';
import { World, RAPIER, makeMaterials, MODELS } from './world.js';
import { loadSurfaces } from './placed.js';
import { buildVehicle, paint, painted, KINDS } from './vehicles.js';
import { preload } from './models.js';
import { Car } from './car.js';
import { Fx } from './fx.js';
import { Weapons } from './weapons.js';
import { Bot } from './ai.js';
import { Audio3D } from './audio.js';
import { UI, loadSettings } from './ui.js';
import { Input } from './input.js';
import { stage } from './stage.js';
import { t, setLang } from './i18n.js';
import { clamp, lerp, damp, smooth, V3, rand, pick, store, TAU } from './util.js';

const qs = new URLSearchParams(location.search), wait = () => new Promise(r => { let d = false; const f = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(f); setTimeout(f, 60); });
const a = V3(), b = V3(), c = V3(), UP = V3(0, 1, 0), SIDE = 45; // degrees between the sun and the camera in the garage: the car is lit from the front

class Game {
  constructor() {
    this.set = loadSettings(); setLang(this.set.lang); const Q = qs.get('q') || (store.get('settings', null) ? this.set.quality : guessQuality()); this.set.quality = QUALITY[Q] ? Q : 'medium'; if (!FPS.includes(this.set.fps)) this.set.fps = FPS[0];
    this.state = 'load'; this.time = 0; this.dt = 0; this.cars = []; this.bots = new Map(); this.player = null; this.loose = []; this.lamps = 0; this.timeScale = 1; this.shakeV = 0; this.camMode = 0; this.acc = 0; this.idle = 0; this.redraw(); this.mats = {}; this.stats = this.#stats(); this.opts = { car: 0, time: 'dusk', diff: 'normal', enemies: 5, mode: 'duel', heal: 'off' };
    this.gfx = new Gfx(document.getElementById('view'), QUALITY[this.set.quality]); this.scene = this.gfx.scene; this.camera = this.gfx.camera; document.getElementById('view').addEventListener('webglcontextlost', () => this.#lost());
    this.audio = new Audio3D(this); this.ui = new UI(this, { selectCar: i => this.showCar(i), start: o => { stage.lock(); this.start(o); }, resume: () => this.pause(false), restart: () => this.start(this.opts), quit: () => this.toTitle(), garage: () => this.toGarage(), pause: () => this.pause(true), set: (k, v) => this.setting(k, v) });
    this.input = new Input(this, { pause: () => this.pause(true), cycle: d => this.player && this.weapons.cycle(this.player, d), select: w => this.player && this.weapons.select(this.player, w), camera: () => { this.camMode = (this.camMode + 1) % 3; }, reset: () => { if (this.player?.alive && this.player.vel.length() < 6) this.player.reset(); }, mute: () => { this.set.mute = !this.set.mute; this.audio.setMute(this.set.mute); this.ui.syncSetting('mute', this.set.mute); } });
    this.audio.setMute(this.set.mute); this.audio.setVol('sfx', this.set.sfx); this.audio.setVol('music', this.set.music);
    for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => { this.idle = 0; this.#unlock(); }, { passive: true });
    addEventListener('resize', () => this.resize()); this.resize(); document.addEventListener('visibilitychange', () => { this.audio.sleep(document.hidden || this.state === 'pause'); this.redraw(); });
  }
  // A phone may take the graphics memory back, mostly while another app is in front. Nearly every picture here is painted once, so the sure way back is a fresh start.
  #lost() {
    if (!document.hidden && performance.now() < 4e4) { if (this.set.quality === 'low') return; this.set.quality = 'low'; store.set('settings', this.set); } // lost at once and in plain view: too much for this device
    const again = () => { if (!document.hidden) location.reload(); }; setTimeout(again, 500); document.addEventListener('visibilitychange', again);
  }
  #stats() { return { kills: 0, dmg: 0, taken: 0, time: 0, wave: 1, score: 0, shots: 0, hits: 0 }; }
  #unlock() { this.audio.unlock(); if (!this.unlocked) { this.unlocked = true; this.audio.music(this.state === 'play' ? 'battle' : 'menu'); } }
  resize() { stage.update(); this.lift = document.documentElement.classList.contains('touch') ? .75 : 0; // the car stays above the weapon panel of a phone
    this.gfx.resize(stage.w, stage.h); this.ui.size(); this.redraw(); }

  async boot() {
    const L = (p, k) => { this.ui.loading(p, k); return wait(); }; await L(.02, 'load.lib'); await RAPIER.init(); try { await Promise.all(['Racing Sans One', 'Saira Condensed', 'Saira Stencil One'].map(f => document.fonts.load(`700 20px "${f}"`, 'ğış'))); } catch { /* fallbacks are fine */ }
    this.tex = groundTextures(this.gfx); await L(.10, 'load.sky'); this.sky = new Sky(this.gfx); await this.applyTime(this.opts.time, p => p * 8 % 1 < .34 ? L(.10 + p * .16, 'load.sky') : null); await L(.28, 'load.world');
    this.mats = makeMaterials(this.tex); await Promise.all([preload([...MODELS, 'weapons']), loadSurfaces(this.gfx, this.mats, this.tex.noise, p => L(.28 + p * .14, 'load.world'))]); for (const k in this.mats) this.mats[k].userData.u.uGlow.value = .25 + this.lamps * .95; await L(.42, 'load.world'); this.terrain = new Terrain(this.gfx, this.tex, this.mats['tex:rock']); await L(.5, 'load.world'); this.world = new World(this); await this.world.build(p => L(.5 + p * .22, 'load.world')); this.#lamps();
    this.fx = new Fx(this, this.tex.noise); await L(.76, 'load.cars'); this.weapons = new Weapons(this);
    this.gfx.onView.push(() => { for (const k of this.cars) k.model.look(); this.star?.look(); });
    await this.#paint(PHONE ? [0, 2, 1] : [0, 3, 2, 4, 5], p => L(.76 + p * .2, 'load.cars'));
    await this.#warm(); this.toTitle(); this.ready = true;
    if (qs.has('perf')) (await import('./perf.js')).perf(this); if (!qs.has('manual')) { this.last = performance.now(); this.#next(); }
  }
  // Paint for these cars, a frame at a time so that the page stays alive.
  async #paint(list, tick) { let i = 0; const L = [...new Set(list)]; await preload(L.map(k => CARS[k].id)); for (const k of L) { paint(this, CARS[k].id); await tick?.(++i / L.length); } }
  // The next rivals are drawn early, so that their files arrive while the player chooses. No other car is downloaded.
  #lineup() { return this.order ||= CARS.map((_, i) => i).sort(() => Math.random() - .5); }
  async #compile() { try { await this.gfx.renderer.compileAsync(this.scene, this.camera); } catch { /* compiled on first draw instead */ } }
  async #warm() { this.#star(0); this.camera.position.set(75, 6, 40); this.camera.lookAt(75, 1, 20); this.world.warm(true); await this.#compile(); this.gfx.render(.016, 0, V3(75, 0, 20)); this.world.warm(false); this.#star(); }
  async applyTime(id, tick = () => null) { await this.sky.apply(id, tick); this.lamps = TIMES[id].lamps; this.timeId = id; for (const k in this.mats) this.mats[k].userData.u.uGlow.value = .25 + this.lamps * .95; }
  #lamps() { // warm pools of light under masts and canopy, additive discs hugging the ground
    const g = new THREE.CircleGeometry(1, 40); g.rotateX(-Math.PI / 2); const P = [[122, 142, 12], [122, 131, 8], [131, -52, 9], [131, 4, 9], [78, 70, 7], [137, 155, 7]]; for (const [x, z, y] of this.world.lamps) P.push([x + Math.sin(y) * 9, z + Math.cos(y) * 9, 15]);
    const m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, blending: THREE.AdditiveBlending, uniforms: { k: this.lampU = { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v = position.xz; gl_Position = projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform float k; void main(){ float d = max(0.,1.-length(v)); gl_FragColor = vec4(vec3(1.,.66,.32)*d*d*k,1.); }' }), P.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(); P.forEach(([x, z, r], i) => m.setMatrixAt(i, M.compose(V3(x, height(x, z) + .07, z), q, V3(r, 1, r)))); m.frustumCulled = false; this.scene.add(m); this.lampMesh = m;
  }

  // ---- states --------------------------------------------------------------
  #clear() { if (this.gfx.scale < 1) { this.gfx.scale = 1; this.resize(); } for (const k of this.cars) k.dispose(); this.cars = []; this.bots.clear(); this.player = null; for (const l of this.loose) { this.scene.remove(l.o); this.gfx.dynCasters.delete(l.mesh); } this.loose = []; this.fx.reset(); this.world.reset(); this.weapons.reset(); this.timeScale = 1; this.endT = 0; Object.assign(this.gfx, { fxHurt: 0, fxFlash: 0, fxTurbo: 0, fxFrost: 0, fade: 0 }); }
  spawn(kind, i, o = {}) { const s = this.world.spawnPoints[i % this.world.spawnPoints.length], k = new Car(this, kind, o).place(s.x, s.z, s.a, .4); k.name = this.ui.carName(k); this.cars.push(k); return k; }
  toTitle() { this.#clear(); this.#star(); if (PHONE) this.#pose(); else this.#ready().slice(0, 5).forEach((k, i) => { const v = this.spawn(k, i); v.w.slots.homing = 3; v.w.slots.rocket = 4; this.bots.set(v, new Bot(this, v, 'normal')); }); this.weapons.reset(); this.state = 'title'; this.ui.title(); this.audio.music('menu'); this.shotT = 0; this.redraw(); }
  #pose() { // phones: one still picture behind the title, the chosen car leading two rivals down the runway
    const [c0, c1, c2] = this.#ready(), P = [[c0, 0, 0], [c1, 5.5, -9], [c2, -4.5, -17]].map(([k, x, z]) => this.spawn(k, 0).place(...runWorld(x, 40 + z), RUN.a, .3)), S = PHYS.step, C = this.camera; C.position.copy(P[0].pos);
    for (let i = 0; i < 100; i++) { for (const k of P) { k.input.throttle = .8; k.pre(S); } this.world.step(S); for (const k of P) { k.post(); k.render(1, S); k.effects(S); } this.fx.update(S); }
    const p = P[0], h = height(p.pos.x, p.pos.z); C.position.copy(p.pos).addScaledVector(p.fwd, 6.6).addScaledVector(p.left, -2.6); C.position.y = h + 1.15; this.fov = C.fov = 50; C.lookAt(a.copy(p.pos).addScaledVector(p.left, -3.2).setY(h + 1.35)); C.updateProjectionMatrix(); C.updateMatrixWorld(); this.focus = p.pos; for (const k of P) k.render(1, 0); this.world.update(0);
  }
  #ready() { const P = CARS.map((_, i) => i).filter(i => painted(CARS[i].id)), c = this.opts.car; return [...P.filter(i => i === c), ...P.filter(i => i !== c)]; } // cars that can appear at once, the chosen one first
  toGarage() { this.#clear(); this.state = 'garage'; this.ui.garage(); this.audio.music('menu'); this.showCar(this.opts.car); this.camA = .75; }
  #star(i) { // the car on the turntable, or none
    if (this.star) { this.scene.remove(this.star.group); this.star.casters.forEach(o => this.gfx.dynCasters.delete(o)); this.star.dispose(); this.star = null; } if (i === undefined) return;
    const d = this.star = buildVehicle(this, CARS[i].id); d.group.position.set(75, height(75, 20) + .02, 20); this.scene.add(d.group); d.casters.forEach(o => this.gfx.dynCasters.add(o)); this.camPop = 1; this.turn = (TIMES[this.timeId].az + SIDE - 38) * Math.PI / 180; // front and flank first
  }
  async showCar(i) { this.shown = i; if (!painted(CARS[i].id)) { await wait(); await this.#paint([i]); } if (this.shown === i && this.state === 'garage') { this.#star(i); this.redraw(); preload(this.#lineup().slice(0, KINDS).map(k => CARS[k].id)); } } // its name first, then the car, which may need its paint
  async start(o) {
    Object.assign(this.opts, o); const O = this.opts; this.state = 'load'; if (this.timeId !== O.time) { await this.applyTime(O.time, p => { this.ui.loading(p, 'load.sky'); return p * 8 % 1 < .34 ? wait() : null; }); }
    this.#clear(); this.#star(); this.stats = this.#stats(); this.camMode = 0;
    const kinds = this.kinds = this.#lineup().filter(i => i !== O.car).slice(0, O.mode === 'survival' ? KINDS - 1 : Math.min(KINDS - 1, O.enemies)); this.order = null; await this.#paint([O.car, ...kinds], p => { this.ui.loading(p, 'load.cars'); return wait(); });
    this.player = this.spawn(O.car, 0, { player: true }); this.player.w.special = SPECIAL.ammo; this.player.w.slots.homing = 3;
    const n = O.mode === 'survival' ? 3 : O.enemies; for (let i = 0; i < n; i++) this.#enemy(kinds[i % kinds.length], i + 1); this.weapons.reset(); await this.#compile(); this.state = 'play'; this.ui.play(); this.intro = 3.2; this.introN = 4; this.audio.music('battle'); this.audio.intensity(.35); this.camYaw = null; this.acc = 0;
  }
  #enemy(kind, i) { const k = this.spawn(kind, i); this.bots.set(k, new Bot(this, k, this.opts.diff)); return k; }
  pause(on) { if (on && this.state === 'play') { this.state = 'pause'; this.ui.pause(true); this.audio.update(0); this.audio.sleep(true); } else if (!on && this.state === 'pause') { this.state = 'play'; this.input.clear(); this.ui.pause(false); this.audio.sleep(false); this.last = performance.now(); } }
  setting(k, v) { this.set[k] = v; if (k === 'lang') setLang(v); if (k === 'sfx' || k === 'music') this.audio.setVol(k, v); if (k === 'mute') this.audio.setMute(v); if (k === 'quality') { const q = QUALITY[v]; Object.assign(this.gfx.q = { ...this.gfx.q }, { px: q.px, lod: q.lod, godrays: q.godrays }); this.gfx.scale = 1; this.resize(); } this.redraw(); }

  // ---- rules ---------------------------------------------------------------
  shake(pos, p) { const d = this.camera.position.distanceTo(pos); this.shakeV = Math.min(1.4, this.shakeV + p * .55 * clamp(1 - d / 75, 0, 1)); }
  onShield(v, broken) { if (this.state === 'play' && v.isPlayer && broken) { this.ui.feed(t('msg.shieldDown'), 'kill'); this.shakeV = Math.min(1.3, this.shakeV + .5); } }
  onHit(v, dmg, att, kind, shielded) {
    if (this.state !== 'play') return; if (shielded) { if (v.isPlayer) { if (att && att !== v) this.ui.hurt(att.pos); if (dmg > 5) this.shakeV = Math.min(1, this.shakeV + dmg * .008); } else if (att?.isPlayer) { this.stats.hits++; this.ui.hit(dmg, true); } return; }
    if (v.isPlayer) { this.stats.taken += dmg; this.gfx.fxHurt = Math.min(1, this.gfx.fxHurt + dmg * .035); if (att && att !== v) this.ui.hurt(att.pos); if (dmg > 5) this.shakeV = Math.min(1.3, this.shakeV + dmg * .02); } else if (att?.isPlayer) { this.stats.dmg += dmg; this.stats.hits++; this.stats.score += Math.round(dmg * 4); this.ui.hit(dmg); if (kind === 'gun') { if (this.time - (this.hitSnd || 0) > .09) { this.hitSnd = this.time; this.audio.play('hit', null, .35); } } } }
  onKill(v, att) {
    if (this.state !== 'play') return; const nm = k => this.ui.carName(k); if (att?.isPlayer && v !== att) { this.stats.kills++; this.stats.score += 1000; this.ui.feed(t('msg.youKill', { b: nm(v) }), 'me'); this.slow = .5; } else if (att && att !== v) this.ui.feed(t('msg.kill', { a: nm(att), b: nm(v) }), 'kill'); else this.ui.feed(t('msg.wreck', { b: nm(v) }), 'info');
    if (v.isPlayer) { this.finish(false); return; } const left = this.cars.filter(k => k.alive && !k.isPlayer).length; this.audio.intensity(clamp(1 - left / 7, .4, 1)); if (left) return;
    if (this.opts.mode === 'survival') { this.stats.wave++; this.stats.score += 500; this.waveT = 4; if (this.opts.heal === 'on') this.player.repair(this.player.maxHp * RULES.waveRepair); this.ui.announce(t('msg.wave', { n: this.stats.wave }), t('msg.waveSub', { n: Math.min(6, 2 + this.stats.wave) })); this.audio.play('go', null, .8); } else this.finish(true);
  }
  finish(win) { this.state = 'end'; this.endT = 3.4; this.won = win; this.slow = 1.6; this.audio.play(win ? 'win' : 'lose'); this.audio.intensity(win ? .8 : .1); }
  takePickup(k, p) {
    if (p.type === 'repair') { if (k.hp >= k.maxHp - 1) return false; k.repair(k.maxHp * RULES.repair); } else if (BOOST[p.type]) { if (!k.give(p.type)) return false; } else if (p.type === 'nitro') { if (k.nitro > 92) return false; k.nitro = Math.min(RULES.nitroMax, k.nitro + RULES.nitroPick); } else if (p.type === 'special') { if (k.w.special >= SPECIAL.max) return false; k.w.special++; } else if (this.weapons.give(k, p.type) === false) return false;
    if (k.isPlayer) { this.ui.feed(t('w.' + p.type), 'pickup'); } return true;
  }
  #rams() {
    for (const { a: A, b: B } of this.world.contacts) {
      const x = A?.car, y = B?.car; if (x && y) { if (x.ramT > 0 && y.ramT > 0) continue; a.copy(y.pos).sub(x.pos).normalize(); const rv = b.copy(x.prevVel).sub(y.prevVel).dot(a); if (rv < 6.5) continue; const sx = x.prevVel.dot(a), sy = -y.prevVel.dot(a), at = sx > sy ? x : y, vi = at === x ? y : x, d = Math.min(RULES.ramMax, (rv - 5) * RULES.ramDamage * clamp(at.mass / vi.mass, .5, 1.9)), p = a.copy(x.pos).add(y.pos).multiplyScalar(.5).setY((x.pos.y + y.pos.y) / 2 - .1).clone(); x.ramT = y.ramT = .55; vi.damage(d, at, p, 'ram'); at.damage(d * .28, vi, p, 'ram'); this.fx.spark(p, UP, 16); this.fx.debris(p, V3(0, 3, 0), 3, 0x777777); this.audio.play('crash', p, clamp(rv / 22, .4, 1.2)); if (x.isPlayer || y.isPlayer) this.shakeV = Math.min(1.2, this.shakeV + rv * .025); }
      else { const k = x || y, e = (A?.ent || B?.ent); if (!k) continue; const s = k.prevVel.length(); if (e?.alive) { const T = { pole: 6, crate: 7, barrel: 11, pump: 12, plane: 15, board: 13 }[e.kind]; if (T && s > T) { this.world.damageEnt(e, 99, k, k.pos); if (!e.body) { const v = k.prevVel; k.body.setLinvel({ x: v.x * .8, y: v.y, z: v.z * .8 }, true); this.shakeV = Math.min(1, this.shakeV + .3); } continue; } }
        const dv = b.copy(k.prevVel).sub(k.body.linvel()); dv.y *= .4; const f = dv.length(); if (f > 8 && k.crashT <= 0) { k.crashT = .4; const p = a.copy(k.pos).addScaledVector(c.copy(k.prevVel).normalize(), k.spec.half[2] * .8); this.audio.play('crash', p, clamp(f / 24, .3, 1)); this.fx.spark(p, UP, 12); if (k.isPlayer) this.shakeV = Math.min(1.1, this.shakeV + f * .025); if (f > 15) k.damage((f - 14) * .35, null, p.clone(), 'crash'); } }
    }
  }

  // ---- frame ---------------------------------------------------------------
  // Frames follow the clock, not the display: a 120 Hz phone would otherwise draw four times as many as asked. With 30 a second the page sleeps in between.
  loop(now) {
    const step = this.still && !this.redraws ? 100 : 1000 / this.set.fps, gap = now - this.last; if (gap < step - 5) { this.#next(); return; }
    const raw = clamp(gap / 1000, 0, .1); this.last = now; this.#adapt(raw, step / 1000); try { this.frame(raw); } catch (e) { if (!this.err) { this.err = e; console.error(e); } } // a new size clears the canvas, so it comes before the picture
    const rest = step > 20 ? now + step - 7 - performance.now() : 0; rest > 2 ? setTimeout(() => this.#next(), rest) : this.#next();
  }
  #next() { requestAnimationFrame(n => this.loop(n)); }
  // Resolution gives way only when most frames of a second come late (a hitch while something loads does not count), and it comes back slowly:
  // each failed return doubles the wait, so a hot phone is left in peace.
  #adapt(dt, step) {
    if (step >= .1 || this.state === 'load') { this.late = this.adT = 0; return; } this.late = damp(this.late || 0, dt > step * 1.3 ? 1 : 0, 1.2, dt); this.adT = (this.adT || 0) + dt; const s = this.gfx.scale, W = this.adW ||= PHONE ? 40 : 8; let n = s;
    if (this.late > .6 && this.adT > 1.6 && s > .7) { n = Math.max(.7, s * .9); if (this.adUp) this.adW = Math.min(W * 2, 300); this.adUp = false; } else if (this.late < .1 && this.adT > W && s < 1) { n = Math.min(1, s * 1.1); this.adUp = true; }
    if (n !== s) { this.gfx.scale = n; this.resize(); this.adT = 0; }
  }
  // Screens where nothing moves are drawn a few times and then left on the display: no drawing, no heat.
  get still() { const s = this.state; return s === 'pause' || (s === 'garage' && (this.ui.screen === 'battle' || !!this.ui.sheet || this.idle > 24)) || (PHONE && (s === 'title' || (s === 'end' && !(this.endT > 0)))); }
  redraw(n = 3) { this.redraws = n; }
  frame(raw) {
    if (this.state === 'load') return; this.idle += raw;
    if (this.still) { this.input.update(raw); if (this.redraws > 0) { this.redraws--; if (this.state === 'garage') this.#camera(1, 1); this.gfx.render(0, this.time, this.focus || V3()); } return; } this.redraws = 3;
    if (this.slow > 0) { this.slow -= raw; this.timeScale = damp(this.timeScale, .32, 14, raw); } else this.timeScale = damp(this.timeScale, 1, 5, raw); const dt = raw * this.timeScale; this.dt = dt; this.time += dt; const live = this.state !== 'garage';
    if (this.state === 'play') { this.stats.time += dt; this.#intro(raw); if (this.waveT > 0 && (this.waveT -= dt) <= 0) this.#wave(); }
    if (live) {
      const P = this.player; if (P) { const I = this.input.update(raw); if (this.state === 'play' && P.alive && !(this.intro > 0.2)) Object.assign(P.input, I); else Object.assign(P.input, { throttle: 0, steer: 0, handbrake: this.intro > 0, nitro: false, gun: false, fire: false, special: false }); }
      for (const [k, bot] of this.bots) { if (!k.alive) continue; if (this.intro > 0.2 && this.state === 'play') { Object.assign(k.input, { throttle: 0, gun: false, fire: false, special: false }); continue; } bot.update(dt); }
      this.acc = Math.min(this.acc + dt, PHYS.step * 4); while (this.acc >= PHYS.step) { this.acc -= PHYS.step; for (const k of this.cars) k.pre(PHYS.step); this.world.step(PHYS.step); for (const k of this.cars) k.post(); this.#rams(); }
      const al = this.acc / PHYS.step; for (const k of this.cars) k.render(al, dt); this.weapons.update(dt); for (const k of this.cars) k.effects(dt); this.#remove(dt); this.#loose(dt);
    } else { this.input.update(raw); const d = this.star; this.turn = (this.turn || 0) + dt * .22 * clamp((24 - this.idle) / 3, 0, 1); this.camPop = damp(this.camPop || 0, 0, 5, raw); if (d) { d.group.rotation.y = this.turn; d.group.position.y = height(75, 20) + .02 + this.camPop * .5; } }
    this.world.update(dt); this.#camera(raw, dt); const tw = this.time, fl = .9 + .1 * Math.sin(tw * 13) * Math.sin(tw * 7.3); this.lampU.value = this.lamps * fl; this.lampMesh.visible = this.lamps > .1; if (this.lamps > .1) for (const [x, z] of this.world.lamps) this.fx.glow(a.set(x, height(x, z) + 13.1, z), 0xffd9a0, 6, this.lamps * .7);
    this.fx.update(dt); const G = this.gfx, P = this.player; G.fxHurt = damp(G.fxHurt, P && this.state === 'play' ? clamp(.32 - P.hp / P.maxHp, 0, .32) : 0, 3, raw); G.fxTurbo = damp(G.fxTurbo, P?.nitroOn || (P && this.weapons.ramming(P)) ? 1 : 0, 6, raw); G.fxFrost = damp(G.fxFrost, P?.frozen > 0 ? 1 : 0, 5, raw); if (P && this.lamps > .8 && P.alive) { G.head.intensity = 130; a.set(0, P.spec.cy, P.spec.half[2] + .2).applyQuaternion(P.group.quaternion).add(P.group.position); G.head.position.copy(a); G.head.target.position.copy(a).addScaledVector(P.fwd, 14).setY(a.y - 1.4); } else G.head.intensity = 0;
    this.audio.update(raw); this.ui.update(raw); G.render(raw, this.time, this.focus);
    if (this.state === 'end' && this.endT > 0 && (this.endT -= raw) <= 0) this.ui.result({ win: this.won, stats: this.stats });
  }
  #intro(dt) { if (!(this.intro > 0)) return; this.intro -= dt; const n = Math.ceil(this.intro); if (n !== this.introN && n >= 0) { this.introN = n; if (n > 0) { this.ui.announce(String(n), 'msg.ready'); this.audio.play('tick'); } else { this.ui.announce('msg.go'); this.audio.play('go'); } } }
  #wave() { const n = Math.min(6, 2 + this.stats.wave), far = this.world.spawnPoints.map((s, i) => ({ i, d: Math.hypot(s.x - this.player.pos.x, s.z - this.player.pos.z) })).sort((x, y) => y.d - x.d); for (let i = 0; i < n; i++) this.#enemy(pick(this.kinds), far[i % far.length].i); }
  #remove(dt) { for (let i = this.cars.length - 1; i >= 0; i--) { const k = this.cars[i]; if (k.alive || k.isPlayer || k.dead < 22) continue; k.dispose(); this.bots.delete(k); this.cars.splice(i, 1); if (this.state === 'title' && this.cars.length < 5) { const v = this.spawn(pick(this.#ready()), Math.floor(rand(10))); this.bots.set(v, new Bot(this, v, 'normal')); } } }
  #loose(dt) { for (let i = this.loose.length - 1; i >= 0; i--) { const l = this.loose[i]; l.t += dt; if (l.t > 14) { l.o.scale.setScalar(Math.max(.001, 15 - l.t)); if (l.t > 15) { this.scene.remove(l.o); this.gfx.dynCasters.delete(l.mesh); this.loose.splice(i, 1); } continue; } if (l.rest) continue; l.v.y -= 15 * dt; l.o.position.addScaledVector(l.v, dt); const w = l.w.length(); if (w > .01) l.o.rotateOnWorldAxis(a.copy(l.w).multiplyScalar(1 / w), w * dt); const g = height(l.o.position.x, l.o.position.z) + l.r; if (l.o.position.y < g) { l.o.position.y = g; if (Math.abs(l.v.y) > 2) { this.audio.play('metal', l.o.position, .35, rand(.9, 1.4)); this.fx.spark(l.o.position, UP, 4); } l.v.y *= -.36; l.v.x *= .66; l.v.z *= .66; l.w.multiplyScalar(.55); if (l.v.length() < .8) l.rest = true; } if (l.t < 1.4) this.fx.trail(l.o.position, 0x2a2622, .4); } }

  #camera(dt, sdt) {
    const C = this.camera; this.shakeV = Math.max(0, this.shakeV - dt * 1.9); let fov = 62;
    if (this.state === 'garage' && this.ui.screen === 'battle') { const A = 2.2; C.position.set(20 + Math.sin(A) * 120, 34, 10 + Math.cos(A) * 120); C.lookAt(a.set(20, 2, 10)); this.focus = V3(20, 0, 10); fov = 46; }
    else if (this.state === 'garage') { // the whole car always fits the free part of the screen, whatever its shape
      const { spec: h, tip } = this.star || { spec: { dim: { z0: -2.4, z1: 2.4, y1: 1.6 } }, tip: 1.9 }, A = (TIMES[this.timeId].az + SIDE) * Math.PI / 180 + Math.sin(this.time * .16) * .14, S = this.ui.carSpot(), k = Math.tan(20 * Math.PI / 180), w = S[2] - S[0], q = S[3] - S[1];
      const L = Math.max(-h.dim.z0, h.dim.z1) + .3, top = h.dim.y1 + .45, D = L * .35 + Math.max(L / (k * C.aspect * w), top * .66 / (k * q), tip * .52 / (k * q)), mid = Math.max(top * .46, tip * .5) - .14; // it turns, so its full length must fit, and so must what stands on its roof
      const gx = (S[0] + S[2] - 1) * D * k * C.aspect, gy = (1 - S[1] - S[3]) * D * k, r = b.set(Math.cos(A), 0, -Math.sin(A)); a.set(75, height(75, 20) + mid, 20); C.position.set(75 + Math.sin(A) * D, a.y + .55 + D * .05, 20 + Math.cos(A) * D); a.addScaledVector(r, -gx); a.y -= gy; C.position.addScaledVector(r, -gx); C.position.y = Math.max(height(75, 20) + .5, C.position.y - gy); C.lookAt(a); this.focus = V3(75, 0, 20); fov = 40;
    }
    else if (this.state === 'title') { // slow helicopter shots that follow the fight
      this.shotT -= dt; if (this.shotT <= 0 || !this.shotCar?.alive || !this.cars.includes(this.shotCar)) { this.shotT = rand(7, 10); this.shotCar = pick(this.cars.filter(k => k.alive)) || this.cars[0]; this.shotA = rand(TAU); this.shotK = pick([0, 1, 2]); this.camLook = null; } const k = this.shotCar; if (!k) return; this.shotA += dt * .13; const D = [13, 9, 21][this.shotK], H = [3.6, 1.7, 8.5][this.shotK]; a.copy(k.group.position).add(b.set(Math.sin(this.shotA) * D, H, Math.cos(this.shotA) * D)); a.y = Math.max(a.y, height(a.x, a.z) + 1.2); const j = !this.camLook; this.camLook ||= k.pos.clone(); this.camLook.lerp(k.pos, 1 - Math.exp(-6 * dt)); if (j) C.position.copy(a); else C.position.lerp(a, 1 - Math.exp(-4 * dt)); this.#unclip(this.camLook, C.position); C.lookAt(this.camLook); this.focus = this.camLook; fov = 50; }
    else {
      const k = this.player, g = k.group, L = k.spec.half[2], H = k.spec.cy + k.spec.half[1], back = this.input.lookBack ? Math.PI : 0, f = a.set(0, 0, 1).applyQuaternion(g.quaternion), sp = Math.hypot(k.vel.x, k.vel.z); let y = Math.atan2(f.x, f.z); if (sp > 6 && k.airTime > .3 && k.speed > 0) y = Math.atan2(k.vel.x, k.vel.z); if (this.camYaw === null) this.camYaw = y; let d = y - this.camYaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.camYaw += d * (1 - Math.exp(-(k.alive ? 5.2 : .4) * sdt)); if (!k.alive || this.won && this.state === 'end') this.camYaw += dt * .35;
      const [D0, H0, look] = [[4.6, 1.75, 1.0], [7.6, 3.1, .8], [2.2, 1.0, 1.4]][this.camMode], portrait = C.aspect < 1 ? 1.35 : 1, tall = this.camMode === 2 ? 0 : Math.max(0, H - 1.5), D = (D0 + L + tall * 1.5 + (k.nitroOn ? .9 : 0)) * portrait, Y = this.camYaw + back, S = Math.sin(Y), Z = Math.cos(Y); this.camV = damp(this.camV ?? g.position.y, g.position.y, 9, sdt); b.set(g.position.x, this.camV + H + tall * .4 + (k.spec.eye || 0) + H0 * (k.alive ? 1 : 1.8), g.position.z); b.x -= S * D; b.z -= Z * D; b.y = Math.max(b.y, height(b.x, b.z) + 1.1); c.set(g.position.x + S * 7, this.camV + H * .8 + look * .6 - .95 - this.lift * (1 + tall * 1.3), g.position.z + Z * 7); C.position.copy(b); this.#unclip(b.set(g.position.x, this.camV + H + .5, g.position.z), C.position); const s = this.shakeV * this.shakeV; C.position.x += (Math.sin(this.time * 71) + Math.sin(this.time * 113)) * s * .16; C.position.y += (Math.sin(this.time * 83) + Math.sin(this.time * 127)) * s * .15; C.lookAt(c); C.rotateZ(Math.sin(this.time * 67) * s * .022 - clamp(k.steer * sp * .0009, -.03, .03)); fov = 62 + clamp(sp / 40, 0, 1) * 9 + (k.nitroOn ? 9 : 0); this.focus = k.pos;
    }
    this.fov = damp(this.fov ?? fov, fov, this.state === 'play' ? 5 : 40, dt); C.fov = this.fov * (C.aspect < 1 && this.state === 'play' ? 1.12 : 1); C.updateProjectionMatrix(); C.updateMatrixWorld();
  }
  #unclip(from, to) { const d = V3().copy(to).sub(from), l = d.length(); if (l < .5) return; const h = this.world.ray(from, d.multiplyScalar(1 / l), l + .4, { cars: false }); if (h && !(h.ent && h.ent.body) && h.dist > .6) to.copy(from).addScaledVector(d, Math.max(1.2, h.dist - .4)); }
}

function guessQuality() {
  try { const g = document.createElement('canvas').getContext('webgl2'), e = g.getExtension('WEBGL_debug_renderer_info'), n = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; g.getExtension('WEBGL_lose_context')?.loseContext(); if (/swiftshader|llvmpipe|hd graphics|powervr/i.test(n)) return 'low'; if (matchMedia('(pointer: coarse)').matches) return /adreno.*\b(6[5-9]|[78]\d)\d|mali-g(7[1-9]\d|6[1-9]\d)|immortalis|xclipse|apple/i.test(n) ? 'medium' : 'low'; if (/rtx|gtx 1[06-9]|radeon (rx|pro)|apple m\d/i.test(n)) return 'high'; } catch { /* fall through */ } return 'medium';
}

const G = window.__G = new Game();
G.boot().catch(e => { console.error(e); window.showLoadError?.(e); });
