// Entry point: boot, game states, rules, camera and the main loop.
import * as THREE from 'three';
import { APPLE, BOLTS, BOOST, QUALITY, PHONE, TV, FPS, CARS, PHYS, RULES, SPECIAL, WEAPONS, waveSize } from './config.js';
import { hold, levels, locked, lookOf, specialOf, uuid, win } from './player.js';
import { Gfx, atmo, light } from './gfx.js';
import { Sky } from './sky.js';
import { groundTextures } from './textures.js';
import { Terrain, height, ground } from './terrain.js';
import { map, pick as pickMap } from './map.js';
import { World, physics, makeMaterials } from './world.js';
import { loadSurfaces, sharpen } from './placed.js';
import { borrowed, buildVehicle, painted, painting, plain, scrap, KINDS } from './vehicles.js';
import { preload } from './models.js';
import { Car } from './car.js';
import { Fx } from './fx.js';
import { Weapons } from './weapons.js';
import { Bot } from './ai.js';
import { Audio3D } from './audio.js';
import { UI, loadSettings } from './ui.js';
import { Input } from './input.js';
import { View } from './view.js';
import { Online } from './online.js';
import { Calls } from './calls.js';
import { codeIn } from './invite.js';
import { stage } from './stage.js';
import { fresh } from './fresh.js';
import { t, setLang } from './i18n.js';
import { clamp, damp, V3, rand, pick, store, files, TAU } from './util.js';

const qs = new URLSearchParams(location.search), wait = () => new Promise(r => { let d = false; const f = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(f); setTimeout(f, 60); });
const line = new MessageChannel(), due = []; line.port1.onmessage = () => due.shift()(); const breathe = () => new Promise(r => { due.push(r); line.port2.postMessage(0); });
const pace = (say, ms = 10) => { let t = performance.now(); return (...p) => { say?.(...p); return performance.now() - t < ms ? null : breathe().then(() => { t = performance.now(); }); }; }; // long work stops for a moment every few milliseconds, so that the page can answer a finger
const a = V3(), b = V3(), c = V3(), UP = V3(0, 1, 0), SIDE = 45; // degrees between the sun and the camera in the garage: the car is lit from the front
const COLD = .8; // share of the loading bar that belongs to the arena when a battle is started before it stands
const COOLER = [1, .86, .74, .74]; // size of the picture on a phone that gets warm, step by step; the last step also holds the pictures at 30 a second

// what is still locked stands in a ring of golden light
const halo = scene => {
  const c = document.createElement('canvas'), n = c.width = c.height = 256, g = c.getContext('2d'), f = g.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); for (const [at, a] of [[0, .16], [.62, .2], [.84, .5], [.875, 1], [.9, 1], [.93, .4], [1, 0]]) f.addColorStop(at, `rgba(255,255,255,${a})`); g.fillStyle = f; g.fillRect(0, 0, n, n);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: new THREE.Color(2.4, 1.45, .42), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.renderOrder = 5; scene.add(m); return m;
};

class Game {
  constructor() {
    this.set = loadSettings(); setLang(this.set.lang); const had = store.get('settings', null), first = TV && !qs.get('q') && !store.get('tv', 0), Q = qs.get('q') || (had && !first ? this.set.quality : guessQuality()); if (first) { store.set('tv', 1); if (had) store.set('settings', { ...this.set, quality: Q }); } // a television that was here before there was a light way begins with that one, once
    this.set.quality = Object.hasOwn(QUALITY, Q) ? Q : 'medium'; if (!FPS.includes(this.set.fps)) this.set.fps = FPS[0]; if (PHONE) this.#watch();
    this.state = 'load'; this.warm = { step: 0, wait: 0, hot: -1, cool: 0, need: 9 }; this.time = 0; this.dt = 0; this.cars = []; this.due = []; this.bots = new Map(); this.loose = []; this.lamps = 0; this.timeScale = 1; this.acc = 0; this.idle = 0; this.redraw(); this.mats = {}; this.flat = true; this.two = false; this.online = this.net = null; this.tally = [0, 0]; // two: the mode for two players at one screen; tally: battles won
    this.gfx = new Gfx(document.getElementById('view'), QUALITY[this.set.quality]); document.documentElement.classList.toggle('light', light.on); this.scene = this.gfx.scene; this.camera = this.gfx.camera; this.seats = [new View(this, 0), new View(this, 1)]; this.views = [this.seats[0]]; document.getElementById('view').addEventListener('webglcontextlost', () => this.#lost());
    const go = this.go = (o, N) => this.start(o, N).catch(e => this.gone || window.showLoadError(e)); // better a word and a button than a loading screen for ever
    this.calls = new Calls(this); this.audio = new Audio3D(this); this.ui = new UI(this, { selectCar: i => this.showCar(i), start: o => { stage.lock(); go(o); }, resume: () => this.pause(false), restart: () => this.online ? go(null, this.online) : go(this.opts), quit: () => this.toTitle(), garage: custom => this.toGarage(custom), lobby: () => this.toLobby(), room: code => this.toRoom(code), pause: () => this.pause(true), set: (k, v) => this.setting(k, v) });
    const own = (f, i = 0) => { const v = this.views[i], k = v?.car; if (k?.alive) f(k, v); }; // orders for the car of player i
    this.input = new Input(this, { pause: () => this.pause(true), cycle: (d, i) => own(k => this.weapons.cycle(k, d), i), select: (w, i) => own(k => this.weapons.select(k, w), i), camera: i => own((k, v) => { v.mode = (v.mode + 1) % 3; }, i), reset: i => own(k => { if (k.vel.length() < 6) k.reset(); }, i), nav: (dev, k) => this.ui.nav(dev, k), gone: dev => this.ui.lobby.gone(dev), back: dev => this.ui.lobby.lost.has(dev) && this.ui.lobby.join(dev), mute: () => { this.set.mute = !this.set.mute; this.audio.setMute(this.set.mute); this.ui.syncSetting('mute', this.set.mute); } });
    this.audio.setMute(this.set.mute); this.audio.setVol('sfx', this.set.sfx); this.audio.setVol('engine', this.set.engine); this.audio.setVol('music', this.set.music);
    for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => { this.idle = 0; this.#unlock(); }, { passive: true });
    addEventListener('resize', () => this.resize()); this.resize(); this.seen = -1e5; document.addEventListener('visibilitychange', () => { if (!document.hidden) { this.seen = performance.now(); this.#fresh(); } this.audio.sleep(document.hidden || this.state === 'pause'); this.redraw(); }); for (const e of ['pageshow', 'focus']) addEventListener(e, () => this.redraw()); document.addEventListener('fullscreenchange', () => this.redraw());
  }
  // A phone that runs out of memory ends the page without a word, and it is soon opened again. Such a visit leaves a time behind that nobody has taken back: this one starts a step lighter.
  #watch() {
    if (Date.now() - store.get('alive', 0) < 6e5 && this.set.quality !== 'low') { this.set.quality = this.set.quality === 'high' ? 'medium' : 'low'; store.set('settings', this.set); }
    const beat = () => store.set('alive', document.hidden ? 0 : Date.now()); beat(); setInterval(beat, 5000); for (const e of ['visibilitychange', 'pageshow']) addEventListener(e, beat); addEventListener('pagehide', () => store.set('alive', 0));
  }
  // A phone may take the graphics memory back, mostly while another app is in front. Nearly every picture here is painted once, so the sure way back is a fresh start.
  #lost() {
    const now = performance.now(), early = !this.ready || now < 4e4; this.state = 'load'; this.gone = true; this.ui.loading(0, 'load.lib'); this.audio.setMute(true); // the canvas is black from here on: what still loads must not come to the front, and the engines must not go on behind it
    if ((early || APPLE) && !document.hidden && now - this.seen > 1e4) { // lost in plain view while the arena was built or soon after, on an iPhone at any time, and not because the player has just come back: too much for this device
      if (this.set.quality !== 'low') { this.set.quality = 'low'; store.set('settings', this.set); } else if (early) { window.showLoadError?.(new Error('WebGL context lost')); return; } }
    const again = () => { if (!document.hidden) location.reload(); }; setTimeout(again, 500); document.addEventListener('visibilitychange', again);
  }
  get player() { return this.views[0].car; }
  get crew() { return this.net ? this.seats : this.views; } // everybody who plays, wherever they sit
  get stats() { return this.views[0].stats; }
  #share(n) { const was = this.views.length; this.views = this.seats.slice(0, n); for (const v of this.seats) v.reset(); this.ui.share(this.views, false, !!this.net); if (n !== was || n > 1) this.resize(); } // the screen, among this many players
  #unlock() { this.audio.unlock(); if (!this.unlocked) { this.unlocked = true; this.audio.music(this.state === 'play' ? this.song : 'menu'); } }
  get song() { return this.set.battle ? 'battle' : null; } // what a battle sounds like: without a song unless the player wants one, so that engines and shots are heard
  // Gamepads and phones are no activity for the computer: without this the screen would go dark in the middle of a battle.
  #awake() { const on = this.state === 'play' && !document.hidden && (this.two || !!this.net || this.input.pads > 0 || !!this.ui.lobby.dev[0]); if (on === !!this.lock) return; if (on) this.lock = navigator.wakeLock?.request('screen').catch(() => null) || Promise.resolve(null); else { this.lock.then(l => l?.release()); this.lock = null; } }
  resize() { const n = this.views.length, rows = n > 1 && this.opts.split === 'rows', touch = this.input.touched && n < 2; document.documentElement.classList.toggle('touch', touch); stage.update(); this.lift = touch ? 1.15 : rows ? .3 : n > 1 ? 0 : clamp((5 * parseFloat(getComputedStyle(document.documentElement).fontSize) / stage.h - .11) / .064, 0, 1.3); // how much lower the camera looks, so that the whole car stands above the row of instruments: the lower the window, the more of it that row takes
    this.gfx.resize(stage.w, stage.h, n, rows); this.ui.size(); this.redraw(); }

  // The menu comes first: a picture and the buttons. What a battle needs is loaded and built behind it while the player chooses.
  async boot() {
    try { await Promise.race([Promise.all(['Racing Sans One', 'Saira Condensed'].map(f => document.fonts.load(`700 20px "${f}"`))), new Promise(r => setTimeout(r, 1500))]); } catch { /* fallbacks are fine */ }
    // a friend's link. The app says enterRoom() when it is opened with one while the game runs
    addEventListener('beforeunload', e => { if (!this.gone && (['play', 'pause'].includes(this.state) || this.online?.both)) e.preventDefault(); }); // the browser asks before it closes or reloads the page in the middle of a battle
    const link = qs.get('join'); this.toTitle(); const enter = s => { const c = codeIn(s || ''); if (c && this.state === 'load') setTimeout(enter, 300, s); else if (c && c !== this.online?.link.code) this.#invited(c); }; enter(link || window.enterLater); window.enterRoom = enter; window.enterLogin = c => this.ui.me.code(c); window.enterGoogle = x => this.ui.me.sheet(x); this.ui.me.begin(qs.get('login')); if (qs.has('login')) this.#address('login', ''); performance.mark('title'); this.#sharp(); if (document.hidden) this.audio.sleep(true); if (!qs.has('manual')) { this.last = performance.now(); this.#next(); }
    this.at = 0; this.stage = this.#build().catch(e => { this.state = 'load'; this.gone = true; this.ui.loading(0); window.loadFailed?.(e); }); await this.stage;
    if (this.ready) { if (this.state === 'garage') { this.#flat(false); if (!this.two && !this.online && this.shown >= 0) this.showCar(this.shown); } this.#rivals(); } else return; // in the garage, whatever page of it is open, the car itself takes the place of its picture
    await this.casting; await sharpen(this.gfx, async () => { do await new Promise(r => setTimeout(r, 300)); while (this.state === 'load'); }).catch(e => console.warn(e)); // last of all the pictures in full size, one now and then; the game can do without them
  }
  #sharp() { if (Math.max(innerWidth, innerHeight) * devicePixelRatio < 1700) return; const i = new Image(); i.fetchPriority = 'low'; i.src = 'assets/ui/title-l.webp'; i.decode().then(() => { document.getElementById('still').src = i.src; }, () => {}); } // a fine screen: the title picture once more, in 2560 x 1440
  async #build() {
    const L = pace((p, k) => { this.at = Math.max(this.at, p); if (this.state === 'load' && !this.gone) this.ui.loading(this.at * COLD, k); }); await wait(); await wait(); await pickMap(this.opts.map); // the title is on the screen before anything heavy begins
    const parts = Promise.all([physics(), preload([...map.models, 'weapons', CARS[this.opts.car].id]), Promise.race([document.fonts.load('700 20px "Saira Stencil One"').catch(() => null), new Promise(r => setTimeout(r, 2e4))])]); // the letters on the aircraft: whatever else happens, the arena does not wait for them for ever
    this.world = new World(this); this.tex = groundTextures(this.gfx, p => L(p * .05, 'load.world')); this.mats = makeMaterials(this.tex); const looks = loadSurfaces(this.gfx, this.mats, this.tex.noise, p => L(.2 + p * .3, 'load.world')), tell = setInterval(() => L(.2 + .3 * files.done / files.asked, 'load.world'), 500);
    this.sky = new Sky(this.gfx); const light = this.tex.ready.then(() => this.applyTime(this.opts.time, p => L(.05 + p * .15, 'load.sky'))), quiet = () => L(0, 'load.world');
    [this.fx, this.terrain] = await Promise.all([Fx.make(this, this.tex.noise, quiet), Terrain.make(this.gfx, this.tex, this.mats, quiet), light, parts, looks]).finally(() => clearInterval(tell)); for (const k in this.mats) this.mats[k].userData.u.uGlow.value = .25 + this.lamps * .95;
    await this.world.build(p => L(.5 + p * .27, 'load.world')); this.#lamps(); await L(.77, 'load.cars'); this.weapons = new Weapons(this); await L(.78, 'load.cars');
    this.gfx.onView.push((eye, focus, view) => { for (const k of this.cars) k.model.look(); this.star?.look(); this.#beam(view.car); });
    const own = this.opts.car; await this.#paint([this.#look(own)], p => L(.78 + p * .07, 'load.cars')); await this.#warm(own, p => L(.85 + p * .15, 'load.cars')); if (this.gone) return;
    this.ready = true; performance.mark('arena'); if (qs.has('perf')) (await import('./perf.js')).perf(this);
  }
  // The arena stands: the rivals are loaded ahead, and on a computer they fight behind the title. Their paint is for the title only: who leaves it stops the work, who comes back starts it again.
  #rivals() { this.casting ||= this.#cast().catch(e => console.warn(e)).finally(() => { this.casting = null; }); }
  async #cast() {
    const cast = [...new Set([this.opts.car, ...this.#lineup()])].slice(0, KINDS); await preload(cast.map(k => CARS[k].id)); if (PHONE) return;
    for (const k of cast) { if (this.state !== 'title') return; if (!painted(this.#seen(k))) await this.#paint([this.#seen(k)], pace()); } if (this.state === 'title' && this.#ready().length > 2) this.toTitle();
  }
  #flat(on) { this.flat = on; document.documentElement.classList.toggle('flat', on); this.redraw(); } // a picture instead of the arena: until that stands, and always behind the title of a phone, where it costs no heat
  #look(i) { return lookOf(CARS[i].id); }
  // Paint for these cars, in short steps. A number is a car as it was built, a text one in the coat of its player.
  async #paint(list, tick) {
    let i = 0; const L = [...new Set(list.map(k => CARS[k]?.id || k))]; await preload(L.map(plain));
    for (const k of L) { const job = painting(this, k); let r; while (!(r = job.next()).done) await tick(i / L.length); for (const n in r.value.tex) { this.gfx.renderer.initTexture(r.value.tex[n]); await tick(i / L.length); } await tick(++i / L.length); }
  }
  // Paint for one car while the one before still turns, a step between two pictures. false: somebody has asked for another car meanwhile
  async #coat(i) {
    const ok = () => this.shown === i && this.state === 'garage', id = this.#look(i); await preload([CARS[i].id]); const job = painting(this, id); let r;
    do { await wait(); if (!ok()) { job.return(); return false; } const t = performance.now(); do r = job.next(); while (!r.done && performance.now() - t < 8); } while (!r.done); for (const n in r.value.tex) { await wait(); this.gfx.renderer.initTexture(r.value.tex[n]); } return ok();
  }
  // The next rivals are drawn early, so that their files arrive while the player chooses. No other car is downloaded.
  #lineup() { return this.order ||= CARS.map((_, i) => i).filter(i => !CARS[i].locked).sort(() => Math.random() - .5); }
  async #warm(car, tick) { // everything a battle can show is on stage once, so that nothing has to be made ready in the middle of one
    this.#star(car); this.camera.position.set(75, 6, 40); this.camera.lookAt(75, 1, 20); this.camera.updateMatrixWorld(); this.views[0].focus = V3(75, 0, 20); this.world.warm(true); this.weapons.warm(true);
    if (light.on) { const g = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['color', 4], ['pbr', 4]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * 3), n)); const o = new THREE.Mesh(g, scrap(this)); o.visible = false; this.scene.add(o); } // so that its shader is there when the first part falls off
    this.scene.matrixAutoUpdate = false; this.scene.traverse(o => { if (o.isMesh && !o.position.lengthSq() && o.quaternion.w === 1 && o.scale.x === 1) o.matrixAutoUpdate = false; }); // most of the arena never moves, and three.js would work out its place for every picture
    await this.gfx.compile(p => tick(p * .5)); await this.gfx.rehearse(this.views, p => tick(.5 + p * .5)); await this.gfx.done(); this.weapons.warm(false); this.world.warm(false); this.#star();
  }
  async applyTime(id, tick = () => null) { await this.sky.apply(id, tick); await this.terrain?.shine?.(); this.lamps = map.times[id].lamps; this.timeId = id; for (const k in this.mats) this.mats[k].userData.u.uGlow.value = .25 + this.lamps * .95; }
  #lamps() { // warm pools of light under masts and canopy, additive discs hugging the ground
    const g = new THREE.CircleGeometry(1, 40); g.rotateX(-Math.PI / 2); const P = [...map.pools]; for (const [x, z, y] of this.world.lamps) P.push([x + Math.sin(y) * 9, z + Math.cos(y) * 9, 15]);
    const m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, blending: THREE.AdditiveBlending, uniforms: { k: this.lampU = { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v = position.xz; gl_Position = projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform float k; void main(){ float d = max(0.,1.-length(v)); gl_FragColor = vec4(vec3(1.,.66,.32)*d*d*k,1.); }' }), P.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(); P.forEach(([x, z, r], i) => m.setMatrixAt(i, M.compose(V3(x, height(x, z) + .07, z), q, V3(r, 1, r)))); m.frustumCulled = false; this.scene.add(m); this.lampMesh = m;
  }

  // ---- states --------------------------------------------------------------
  #clear() { if (!this.ready) return; if (this.gfx.scale < 1) { this.gfx.scale = 1; this.resize(); } this.seats[1].far = !!this.net; for (const k of this.cars) k.dispose(); this.cars = []; this.shotCar = null; this.due = []; this.dueT = 0; this.bots.clear(); this.#share(1); for (const l of this.loose) { this.scene.remove(l.o); this.gfx.dynCasters.delete(l.mesh); } this.loose = []; this.fx.reset(); this.world.reset(); this.weapons.reset(); this.timeScale = 1; this.endT = this.waveT = this.slow = 0; Object.assign(this.gfx, { fxFlash: 0, fade: 0 }); }
  spawn(kind, i, view, up, look) { const s = this.world.spawnPoints[i % this.world.spawnPoints.length], k = new Car(this, kind, view, up, look).place(s.x, s.z, s.a, .4); this.cars.push(k); this.net?.born(k, kind, i); return k; }
  arrive(kind, i, who) { who ? this.#enter(this.seats[2 - who], kind, i) : this.spawn(kind, i); } // the host has a new car in the arena: 1 its own, 2 the one of this player
  #enter(v, kind, i) { const old = v.car, far = this.net && v === this.seats[1], k = v.car = this.spawn(kind, i, v, far ? this.net.levels(kind) : levels(CARS[kind].id), far ? this.net.look : this.#look(kind)); k.special = far ? this.net.special(kind) : specialOf(k.def.id); if (old) { old.view = null; this.weapons.pass(old, k); } k.w.special = SPECIAL.ammo; k.w.slots.homing = 3; v.cut(); }
  #alone() {
    const N = this.online; this.online = this.net = null; N?.close(); if (this.ownOpts) { this.opts = this.ownOpts; this.ownOpts = null; } this.#address('join', '');
    this.two = false; this.ui.lobby.solo(); } // nobody else plays any more
  #fresh() { const idle = () => this.state === 'title' && !this.ui.sheet && !this.ui.asked && !document.hidden; if (idle()) fresh(idle); }
  toTitle() {
    this.#alone(); this.#clear(); this.#star(); const cast = this.ready && !PHONE ? this.#ready().slice(0, 5) : []; this.#flat(cast.length < 3);
    if (!this.flat) { cast.forEach((k, i) => { const v = this.spawn(k, i, null, null, this.#seen(k)); v.w.slots.homing = 3; v.w.slots.rocket = 4; this.bots.set(v, new Bot(this, v, 'normal')); }); this.weapons.reset(); } this.state = 'title'; this.ui.title(); this.audio.music('menu'); this.shotT = 0; this.redraw(); if (this.ready && this.flat && !PHONE) this.#rivals(); this.#fresh();
  }
  #seen(i) { return i === this.opts.car ? this.#look(i) : CARS[i].id; }
  #ready() { const P = CARS.map((_, i) => i).filter(i => painted(this.#seen(i))), c = this.opts.car; return [...P.filter(i => i === c), ...P.filter(i => i !== c)]; } // cars that can appear at once, the chosen one first
  toLobby() { if (!this.two) { this.#alone(); this.tally = [0, 0]; } this.two = true; this.#clear(); this.#star(); this.#flat(!this.ready); this.state = 'garage'; this.ui.lobbyScreen(); this.audio.music('menu'); this.redraw(); }
  #invited(code) { // a friend's link, opened in the app while something else is going on here
    const go = () => this.toRoom(code), fight = ['play', 'pause'].includes(this.state); if (this.state === 'play') this.pause(true); if (fight || this.online?.both) this.ui.ask('ask.join', this.online ? 'ask.other' : 'ask.gone', 'net.join', go); else go();
  }
  #address(k, v) { if ((qs.get(k) || '') === v) return; v ? qs.set(k, v) : qs.delete(k); const q = String(qs); history.replaceState(history.state, '', location.pathname + (q ? '?' + q : '')); } // who loads the page again is back in the room
  // Two players in two places. undefined: where they are, '' to open a room, a code to enter one
  toRoom(code) {
    if (code !== undefined) { this.calls.stop(); this.#alone(); this.tally = [0, 0]; this.online = new Online(this, code || null); this.#address('join', code); } this.net = null; if (!this.online) this.#alone(); if (this.ownOpts) { this.opts = this.ownOpts; this.ownOpts = null; } this.#clear(); this.#star(); this.#flat(!this.ready); this.state = 'garage'; this.ui.room(); this.audio.music('menu'); this.redraw();
  }
  toGarage(custom) { this.#alone(); this.#clear(); this.#flat(!this.ready); this.state = 'garage'; this.ui.garage(custom); this.audio.music('menu'); this.showCar(this.opts.car); this.camA = .75; }
  #star(i) { // the car on the turntable, or none
    if (this.star) { this.scene.remove(this.star.group); this.star.casters.forEach(o => this.gfx.dynCasters.delete(o)); this.star.dispose(); this.star = null; } if (this.halo) this.halo.visible = false; if (i === undefined) return;
    const d = this.star = buildVehicle(this, this.#look(i)); d.group.position.set(75, height(75, 20) + .02, 20); this.scene.add(d.group); d.casters.forEach(o => this.gfx.dynCasters.add(o)); this.camPop = 1; this.turn = (map.times[this.timeId].az + SIDE - (d.spec.show ?? 38)) * Math.PI / 180; // front and flank first
    if (locked(i)) { const r = d.spec.half[2] + 1.1; this.halo ||= halo(this.scene); this.halo.visible = true; this.halo.scale.set(r, 1, r); this.halo.position.copy(d.group.position).y += .03; }
  }
  // Its name first, then the car, whose file may still be on the way: a picture of it stands in as soon as that takes a moment, and stays if the file never comes
  async showCar(i) {
    this.shown = i; const look = this.#look(i); if (!this.ready) { this.ui.carPic(look); return; } const on = () => this.shown === i && this.state === 'garage', ready = painted(look), late = !ready && setTimeout(() => { if (on()) { this.ui.carPic(look); this.#star(); this.redraw(); } }, 300);
    try { if (!ready && !await this.#coat(i)) return; if (!on()) return; if (borrowed(look)) { this.#star(); this.ui.carPic(look); } else { this.#star(i); this.ui.carPic(); } this.redraw(); preload(this.#lineup().slice(0, KINDS).map(k => CARS[k].id)); } catch (e) { console.warn(e); if (on()) this.ui.carPic(look); } finally { clearTimeout(late); }
  }
  async start(o, N = null) { // N: the friend in another place, js/online.js
    if (this.state === 'load') return; // Enter reaches a button that was hidden a moment ago: a second start would put two battles into one arena
    if (N) { this.ownOpts ||= this.opts; this.opts = { ...this.ownOpts, ...N.rules }; } else { this.opts = this.ownOpts || this.opts; this.ownOpts = null; Object.assign(this.opts, o); }
    const O = this.opts, two = this.two, own = N ? N.own : two ? [O.car, O.car2] : [O.car], n = O.mode === 'survival' ? 2 + own.length : two || N ? O.bots : O.enemies, cold = this.ready ? 0 : COLD, bar = (p, k) => this.ui.loading(cold + (1 - cold) * p, k), step = pace(bar, 24);
    const kinds = this.kinds = N?.guest ? N.kinds : this.#lineup().filter(i => !own.includes(i)).slice(0, O.mode === 'survival' ? KINDS - own.length : Math.min(KINDS - own.length, n)); this.order = null; if (N) { N.begin(kinds); this.ui.tip(); } const left = () => N?.left && (this.state = 'garage', this.toRoom(), true);
    this.state = 'load'; if (cold) { this.ui.loading(this.at * COLD, 'load.world'); await this.stage; if (!this.ready) return; } bar(0, this.timeId === O.time ? 'load.cars' : 'load.sky'); this.#flat(false); // at once: on a slow line the files take seconds, and nobody may leave through the menu meanwhile
    if (this.timeId !== O.time) await this.applyTime(O.time, p => step(p * .3, 'load.sky'));
    this.net = N; this.#clear(); this.#star();
    await this.#paint([...own.map((k, i) => N && i !== +N.guest ? N.look : this.#look(k)), ...kinds], p => step(.3 + p * .6, 'load.cars')); if (left()) return;
    this.#share(N ? 1 : own.length); if (N?.guest) { bar(.9, 'net.wait'); if (!await N.until('set')) return left(); } else { own.forEach((k, i) => this.#enter(this.seats[i], k, i)); for (let i = 0; i < n; i++) this.#enemy(kinds[i % kinds.length], i + own.length); if (N) { N.tell('set'); N.flush(); } }
    this.weapons.reset(); const make = (a, b) => p => step(a + p * (b - a), 'load.cars'); await this.gfx.compile(make(.9, .94)); await this.gfx.rehearse(this.views, make(.94, 1)); this.intro = 3.2; this.introN = 4; this.acc = 0; this.state = 'play'; this.frame(.001); this.pause(false); this.state = 'load'; await this.gfx.done(); if (this.gone) return; if (N) { bar(1, 'net.wait'); if (left() || !await N.meet()) return left(); } // the first picture is the hardest one: it is ready before the loading screen goes
    this.fight = uuid(); this.wrecked = this.earned = this.paid = 0; this.counted = N ? this.seats[0].stats.work : 0; this.part = 1; this.level = O.diff; this.last = performance.now(); this.state = 'play'; this.ui.play(); this.audio.music(this.song); this.audio.intensity(.35); if (N?.paused) this.pause(true, true); else if (document.hidden || this.ui.lobby.lost.size) this.pause(true); // the player or somebody's phone went away meanwhile
  }
  #enemy(kind, i) { const k = this.spawn(kind, i); this.bots.set(k, new Bot(this, k, this.opts.diff)); return k; }
  pause(on, told) { // told: by the other device, or because the line to it is gone
    const N = this.net; if (N && !told) { if (!on && (!N.here || N.coming)) return; if (this.state === (on ? 'play' : 'pause')) { N.by = false; N.tell('pause', on); N.flush(); } }
    if (on && this.state === 'play') { this.state = 'pause'; this.ui.pause(true); this.audio.update(0); this.audio.sleep(true); } else if (!on && this.state === 'pause') { this.state = 'play'; N?.unsaid(); if (!this.two) this.ui.lobby.drop(); this.input.clear(); this.ui.pause(false); this.audio.sleep(false); this.last = performance.now(); } }
  again() { this.intro = 3.2; this.introN = 4; this.pause(false, true); } // the friend is back in the battle: three, two, one for both
  setting(k, v) { this.set[k] = v; if (k === 'lang') setLang(v); if (k === 'sfx' || k === 'engine' || k === 'music') this.audio.setVol(k, v); if (k === 'mute') this.audio.setMute(v); if (k === 'battle') { if (v) this.audio.learn('battle'); if (this.state === 'pause') this.audio.music(this.song, false); } if (k === 'quality') { const q = QUALITY[v]; Object.assign(this.gfx.q = { ...this.gfx.q }, { px: q.px, small: q.small, lod: q.lod, godrays: q.godrays }); this.gfx.scale = 1; this.resize(); } this.redraw(); }

  // ---- rules ---------------------------------------------------------------
  near(p) { let d = 1e9; for (const v of this.views) if (v.car) d = Math.min(d, p.distanceTo(v.car.pos)); return d; } // to the closest player
  eye(p) { let e = this.camera.position; for (const v of this.views) if (v.cam.position.distanceToSquared(p) < e.distanceToSquared(p)) e = v.cam.position; return e; } // the closest camera
  ally(x, y) { return !!(x?.view && y?.view && x !== y && this.opts.mode === 'survival'); } // two players fight the waves together
  shake(pos, p) { for (const v of this.views) v.bump(p * .55 * clamp(1 - v.cam.position.distanceTo(pos) / 75, 0, 1)); }
  onShield(k, broken) { const v = k.view; if (this.state === 'play' && v && broken) { v.hud.feed('msg.shieldDown', 'kill'); v.bump(.5, 1.3); } }
  onHit(k, dmg, att, kind, shielded) {
    if (this.state !== 'play') return; const v = k.view, by = att !== k && att?.view;
    if (v) { if (att && att !== k) v.hud.hurt(att.pos); if (dmg > 5) v.bump(dmg * (shielded ? .008 : .02), shielded ? 1 : 1.3); if (!shielded) { v.stats.taken += dmg; v.hurt = Math.min(1, v.hurt + dmg * .035); } }
    if (by) { by.stats.hits++; by.hud.hit(dmg, shielded); if (shielded) return; by.stats.dmg += dmg; if (!v) by.stats.work += dmg; by.stats.score += Math.round(dmg * 4); if (kind === 'gun' && this.time - by.hitSnd > .09) { by.hitSnd = this.time; this.audio.play('hit', null, .35); } }
  }
  onKill(k, att) {
    if (this.state !== 'play') return; const nm = c => this.ui.carName(c), other = att && att !== k, by = other && att.view, two = this.crew.length > 1, waves = this.opts.mode === 'survival'; if (by) { by.stats.kills++; by.stats.score += 1000; if (!two) this.slow = .5; }
    for (const v of this.views) if (by === v) v.hud.feed(t('msg.youKill', { b: nm(k) }), 'me'); else if (other && nm(att) !== nm(k)) v.hud.feed(t('msg.kill', { a: nm(att), b: nm(k) }), 'kill'); else v.hud.feed(t('msg.wreck', { b: nm(k) }), 'info');
    if (!k.view) this.wrecked++; const over = !this.net?.guest; // the host counts
    if (k.view) { if (!waves) { if (over) this.finish(two && this.crew[1 - k.view.i]); } else if (this.crew.some(v => v.car.alive)) k.view.hud.announce('msg.out', 'msg.outSub', 6); else if (over) this.finish(false); return; }
    const left = this.cars.filter(c => c.alive && !c.view).length + this.due.length; this.audio.intensity(clamp(1 - left / 7, .4, 1)); if (left || !over) return; if (!waves) { if (!two) this.finish(true); return; } // two players still have each other
    this.waveT = 4; for (const v of this.crew) { v.stats.wave++; v.stats.score += 500; if (this.opts.heal === 'on' && v.car.alive) v.car.repair(v.car.maxHp * RULES.waveRepair); } const n = this.stats.wave; this.net?.tell('stats', ...this.net.sums()); this.net?.tell('wave', n, this.#size(n)); this.waveNews(n, this.#size(n)); // the other device needs to know first what its player has done
  }
  waveNews(n, size) { this.#held(n - 1); for (const v of this.views) { v.stats.wave = n; v.hud.announce(t('msg.wave', { n }), t('msg.waveSub', { n: size })); } this.audio.play('go', null, .8); }
  finish(win) { // true or false for everyone, or the one player who is left
    this.state = 'end'; this.endT = 3.4; const N = this.net; if (!N) this.slow = 1.6; for (const v of this.crew) { v.won = win === true || win === v; if (v.won && win !== true || win === true && this.opts.mode !== 'survival') v.hud.announce('res.winner', this.ui.winner(v), 4); else if (this.crew.length > 1) v.hud.announce('res.lose', win?.car ? `${t('res.winner')}: ${this.ui.winner(win)}` : '', 4); } if (win?.car) this.tally[win.i]++; this.winner = win; const good = N ? this.seats[0].won : win; if (good) this.earned = this.#pay(); this.audio.play(good ? 'win' : 'lose'); this.audio.intensity(good ? .8 : .1); if (N?.host) { N.tell('end', win === true ? 3 : win === this.seats[1] ? 2 : win ? 1 : 0, ...N.sums(), ...this.tally); N.flush(); }
  }
  #pay() { const O = this.opts, v = this.net ? this.seats[0] : this.crew.find(v => v.won); return win(this.fight, this.wrecked, this.#deed(2, v, v.stats.work, this.crew.length > 1 ? O.bots : O.enemies)); } // Bolts for the winner, whichever of two players at one screen that is
  #held(wave) { // and for a wave: two players at one screen have one purse, online each device counts for its own player
    if (wave <= this.paid) return; this.paid = wave; const L = this.net ? [this.seats[0]] : this.crew, all = L.reduce((n, v) => n + v.stats.work, 0), n = hold({ ...this.#deed(3, L[0], all - this.counted, waveSize(this.crew.length, wave)), wave });
    this.counted = all; this.earned += n; if (n) for (const v of this.views) v.hud.feed(`${t('bolt.name')} +${n}`, 'pickup');
  }
  #deed(f, v, work, rivals) { // f: by which rule, see docs/PLAYER.md
    const O = this.opts, c = v.car, part = Math.min(1, Math.round(work / (BOLTS.own * RULES.hpScale[O.heal]) * 100) / 100); this.part = Math.min(this.part, part);
    return { f, part, diff: this.level, mode: O.mode, map: map.id, time: O.time, car: c.def.id, special: c.special, rivals, players: this.crew.length, online: !!this.net, seconds: Math.round(v.stats.time) };
  }
  takePickup(k, p) {
    if (this.net?.guest) { if (BOOST[p.type]) k.give(p.type); else if (p.type === 'nitro') { if (k.own) k.nitro = Math.min(RULES.nitroMax, k.nitro + RULES.nitroPick); } else if (p.type !== 'repair') this.weapons.give(k, p.type); } // the host has decided; hit points come by themselves
    else if (p.type === 'repair') { if (k.hp >= k.maxHp - 1) return false; k.repair(k.maxHp * RULES.repair); } else if (BOOST[p.type]) { if (!k.give(p.type)) return false; } else if (p.type === 'nitro') { if (k.nitro > 92) return false; k.nitro = Math.min(RULES.nitroMax, k.nitro + RULES.nitroPick); } else if (p.type === 'special') { if (k.w.special >= SPECIAL.max) return false; k.w.special++; } else if (this.weapons.give(k, p.type) === false) return false;
    k.view?.hud.feed('w.' + p.type, 'pickup'); return true;
  }
  #rams() {
    const N = this.net;
    for (const { a: A, b: B } of this.world.contacts) {
      const x = A?.car, y = B?.car; if (N) for (const k of [x, y]) if (k?.ghost && (x && y)) k.ghost.soft = .2; if (x && y) { if (x.ramT > 0 && y.ramT > 0) continue; a.copy(y.pos).sub(x.pos).normalize(); const rv = b.copy(x.prevVel).sub(y.prevVel).dot(a); if (rv < 6.5) continue; const sx = x.prevVel.dot(a), sy = -y.prevVel.dot(a), at = sx > sy ? x : y, vi = at === x ? y : x, d = Math.min(RULES.ramMax, (rv - 5) * RULES.ramDamage * clamp(at.mass / vi.mass, .5, 1.9)), p = a.copy(x.pos).add(y.pos).multiplyScalar(.5).setY((x.pos.y + y.pos.y) / 2 - .1).clone(); x.ramT = y.ramT = .55; vi.damage(d, at, p, 'ram'); at.damage(d * .28, vi, p, 'ram'); this.fx.spark(p, UP, 16); this.fx.debris(p, V3(0, 3, 0), 3, 0x777777); this.audio.play('crash', p, clamp(rv / 22, .4, 1.2)); for (const k of [x, y]) k.view?.bump(rv * .025, 1.2); }
      else { const k = x || y, e = (A?.ent || B?.ent); if (!k) continue; const s = k.prevVel.length(); if (e?.alive) { const T = e.smash || { pole: 6, crate: 7, barrel: 11, pump: 12, plane: 15, board: 13 }[e.kind]; if (T && s > T) { this.world.smash(e, k); if (!e.body) { const v = k.prevVel; k.body.setLinvel({ x: v.x * .8, y: v.y, z: v.z * .8 }, true); k.view?.bump(.3, 1); } continue; } } if (k.ghost) continue; // how it stopped is known where it is driven
        const dv = b.copy(k.prevVel).sub(k.body.linvel()); dv.y *= .4; const f = dv.length(); if (f > 8 && k.crashT <= 0) { k.crashT = .4; const p = a.copy(k.pos).addScaledVector(c.copy(k.prevVel).normalize(), k.spec.half[2] * .8); this.audio.play('crash', p, clamp(f / 24, .3, 1)); this.fx.spark(p, UP, 12); k.view?.bump(f * .025, 1.1); if (f > 15) { if (N?.guest) N.tell('crash', Math.round(f), p.x, p.y, p.z); else k.damage((f - 14) * .35, null, p.clone(), 'crash'); } } }
    }
  }

  // ---- frame ---------------------------------------------------------------
  // Frames follow the clock, not the display: a 120 Hz phone would otherwise draw four times as many as asked. In between the page sleeps.
  loop(now) {
    const step = this.still && !this.redraws ? this.input.pads ? 33 : 100 : 1000 / this.fps, gap = now - this.last; if (gap < step - 5) { this.#next(); return; }
    const raw = clamp(gap / 1000, 0, .1); this.last = now; this.#adapt(raw, step / 1000); this.#awake(); const from = performance.now(); try { this.frame(raw); } catch (e) { if (!this.err) { this.err = e; console.error(e); } } // a new size clears the canvas, so it comes before the picture
    this.work = damp(this.work || 0, performance.now() - from, 1.5, raw);
    const rest = now + step - 7 - performance.now(); rest > 2 ? setTimeout(() => this.#next(), rest) : this.#next();
  }
  #next() { requestAnimationFrame(n => this.loop(n)); }
  get fps() { return this.warm.step > 2 ? FPS[0] : this.set.fps; }
  // The Android app says every ten seconds how warm the phone is: load is 1 where the system slows it down hard, battery in degrees; what it cannot tell is NaN or 0. The game gets a step lighter before
  // the phone is hot in the hand, and another one when it is a degree hotter still, or has not cooled down at all after 90 seconds. After 90 cool seconds it goes a step back, twice as many after each return that did not last.
  heat(load, battery) {
    const W = this.warm, was = W.step, hot = Math.max(((load || 0) - .82) * 30, (battery || 0) - 39.5); // degrees too many
    if (hot > 0) { W.cool = 0; if (hot > W.hot + 1 || --W.wait <= 0) { if (hot > W.hot - .05) { W.step = Math.min(COOLER.length - 1, was + 1); if (W.back) W.need = Math.min(60, W.need * 2); W.back = false; } W.wait = 9; W.hot = hot; } }
    else if (hot < -2 && ++W.cool >= W.need) { W.step = Math.max(0, was - 1); W.cool = 0; W.hot = -1; W.back = true; }
    if (W.step === was) return; this.gfx.cool = COOLER[W.step]; this.resize(); if (W.step === 3 && this.set.fps > FPS[0]) for (const v of this.views) v.hud?.feed('msg.warm');
  }
  // Resolution gives way only when most frames of a second come late (a hitch while something loads does not count), and it comes back slowly:
  // each failed return doubles the wait, so a hot phone is left in peace. Two beats of a 90 Hz display (22 ms) are its even pace at 60, not a late frame.
  #adapt(dt, step) {
    if (step >= .1 || this.flat || this.state === 'load') { this.late = this.adT = 0; return; } this.late = damp(this.late || 0, dt > Math.max(step * 1.3, .023) ? 1 : 0, 1.2, dt); this.adT = (this.adT || 0) + dt; const s = this.gfx.scale, W = this.adW ||= PHONE ? 40 : 8; let n = s; const own = this.work / step / 1000; // what the page itself needs of the time for a picture. When it is all of it, a smaller picture would not help
    this.strain = this.late > .6 && (own > .75 || s <= .7) ? (this.strain || 0) + dt : 0; if (this.strain > 12) this.#lighter();
    if (this.late > .6 && this.adT > 1.6 && s > .7 && own < .95) { n = Math.max(.7, s * .9); if (this.adUp) this.adW = Math.min(W * 2, 300); this.adUp = false; } else if (this.late < .1 && this.adT > W && s < 1) { n = Math.min(1, s * 1.1); this.adUp = true; }
    if (n !== s) { this.gfx.scale = n; this.resize(); this.adT = 0; }
  }
  // Nothing helped for a while: the next start is a step lighter, and it says so. Only once: whoever turns it up again wants it that way. Not when 60 pictures were asked of a phone that could do 30
  #lighter() { this.strain = 0; const q = this.set.quality; if (q === 'low' || this.state !== 'play' || this.fps > FPS[0] || store.get('eased', 0)) return; store.set('eased', 1); const n = q === 'high' ? 'medium' : 'low'; this.setting('quality', n); this.ui.syncSetting('quality', n); for (const v of this.views) v.hud?.feed('msg.light'); }
  // Screens where nothing moves are drawn a few times and then left on the display: no drawing, no heat.
  get still() { const s = this.state; return this.flat || s === 'pause' || (s === 'garage' && (this.ui.screen !== 'garage' || !!this.ui.sheet || this.idle > 24)) || (PHONE && s === 'end' && !(this.endT > 0)); }
  redraw(n = 3) { this.redraws = n; }
  frame(raw) {
    if (this.state === 'load') return; this.idle += raw; this.input.update(raw);
    if (this.still) { if (this.redraws > 0 && (this.redraws--, !this.flat)) { if (this.state === 'garage') this.#camera(1, 1); else if (this.state === 'pause') this.#camera(0, 0); this.gfx.render(0, this.time, this.views); } return; } this.redraws = 3;
    if (this.slow > 0) { this.slow -= raw; this.timeScale = damp(this.timeScale, .32, 14, raw); } else this.timeScale = damp(this.timeScale, 1, 5, raw); const dt = raw * this.timeScale; this.dt = dt; this.time += dt; const live = this.state !== 'garage';
    if (this.state === 'play') { for (const v of this.crew) v.stats.time += dt; this.#intro(raw); if (this.waveT > 0 && (this.waveT -= dt) <= 0) this.#wave(); if (this.due.length && (this.dueT -= dt) <= 0) { this.dueT = .1; this.#enemy(...this.due.shift()); } }
    if (live) {
      for (const v of this.views) if (v.car) Object.assign(v.car.input, this.input.out[v.i], this.state === 'play' && v.car.alive && !(this.intro > .2) ? null : { throttle: 0, steer: 0, handbrake: this.intro > 0, nitro: false, gun: false, fire: false, special: false });
      for (const [k, bot] of this.bots) { if (!k.alive) continue; if (this.intro > 0.2 && this.state === 'play') { Object.assign(k.input, { throttle: 0, gun: false, fire: false, special: false }); continue; } bot.update(dt); }
      this.acc = Math.min(this.acc + dt, PHYS.step * 4); let fresh = true; while (this.acc >= PHYS.step) { this.acc -= PHYS.step; for (const k of this.cars) k.pre(PHYS.step, fresh); fresh = false; this.world.step(this.acc < PHYS.step); for (const k of this.cars) k.post(); this.#rams(); }
      const al = this.acc / PHYS.step; for (const k of this.cars) k.render(al, dt); this.weapons.update(dt); for (const k of this.cars) k.effects(dt); this.#remove(dt); this.#loose(dt); this.net?.update(raw);
    } else { const d = this.star; this.turn = (this.turn || 0) + dt * .22 * clamp((24 - this.idle) / 3, 0, 1); this.camPop = damp(this.camPop || 0, 0, 5, raw); if (d) { d.group.rotation.y = this.turn; d.group.position.y = height(75, 20) + .02 + this.camPop * .5; } }
    this.world.update(dt); this.#camera(raw, dt); const tw = this.time, fl = .9 + .1 * Math.sin(tw * 13) * Math.sin(tw * 7.3); this.lampU.value = this.lamps * fl; this.lampMesh.visible = this.lamps > .1; if (this.lamps > .1) for (const [x, z] of this.world.lamps) this.fx.glow(a.set(x, ground(x, z) + 13.1, z), 0xffd9a0, 6, this.lamps * .7);
    this.fx.update(dt); for (const v of this.views) v.feel(raw); this.audio.update(raw); this.ui.update(raw); this.gfx.render(raw, this.time, this.views);
    if (this.state === 'end' && this.endT > 0 && (this.endT -= raw) <= 0) { this.ui.result(); if (!this.song) this.audio.music('menu', false); }
  }
  #intro(dt) { if (!(this.intro > 0)) return; this.intro -= dt; const n = Math.ceil(this.intro); if (n !== this.introN && n >= 0) { this.introN = n; for (const v of this.views) n > 0 ? v.hud.announce(String(n), 'msg.ready') : v.hud.announce('msg.go'); this.audio.play(n > 0 ? 'tick' : 'go'); } }
  #size(wave) { return waveSize(this.crew.length, wave); }
  #wave() { // rivals come from far away, one after the other: a new car is some megabytes for the graphics card. A wrecked partner is back beside the other one
    const up = this.crew.filter(v => v.car.alive), far = this.world.spawnPoints.map((s, i) => ({ i, d: Math.min(...up.map(({ car: { pos: p } }) => Math.hypot(s.x - p.x, s.z - p.z))) })).sort((x, y) => y.d - x.d);
    for (const v of this.crew) if (!v.car.alive) this.#enter(v, v.car.kind, far.filter(s => s.d > 9).at(-1).i); for (let i = 0, n = this.#size(this.stats.wave); i < n; i++) this.due.push([pick(this.kinds), far[i % far.length].i]);
  }
  #beam(k) { const L = this.gfx.head; L.intensity = k?.alive && this.lamps > .8 ? 130 : 0; if (!L.intensity) return; a.set(0, k.spec.cy, k.spec.half[2] + .2).applyQuaternion(k.group.quaternion).add(k.group.position); L.position.copy(a); L.target.position.copy(a).addScaledVector(k.fwd, 14).setY(a.y - 1.4); } // headlights at night
  #remove(dt) { for (let i = this.cars.length - 1; i >= 0; i--) { const k = this.cars[i]; if (k.alive || k.view || k.dead < 22 || this.net?.guest) continue; this.drop(k); if (this.state === 'title' && this.cars.length < 5) { const v = this.spawn(pick(this.#ready()), Math.floor(rand(10))); this.bots.set(v, new Bot(this, v, 'normal')); } } }
  drop(k) { k.dispose(); this.bots.delete(k); this.weapons.leave(k); this.cars.splice(this.cars.indexOf(k), 1); this.net?.gone(k); }
  #loose(dt) { for (let i = this.loose.length - 1; i >= 0; i--) { const l = this.loose[i]; l.t += dt; if (l.t > 14) { l.o.scale.setScalar(Math.max(.001, 15 - l.t)); if (l.t > 15) { this.scene.remove(l.o); this.gfx.dynCasters.delete(l.mesh); this.loose.splice(i, 1); } continue; } if (l.rest) continue; l.v.y -= 15 * dt; l.o.position.addScaledVector(l.v, dt); const w = l.w.length(); if (w > .01) l.o.rotateOnWorldAxis(a.copy(l.w).multiplyScalar(1 / w), w * dt); const g = ground(l.o.position.x, l.o.position.z) + l.r; if (l.o.position.y < g) { l.o.position.y = g; if (Math.abs(l.v.y) > 2) { this.audio.play('metal', l.o.position, .35, rand(.9, 1.4)); this.fx.spark(l.o.position, UP, 4); } l.v.y *= -.36; l.v.x *= .66; l.v.z *= .66; l.w.multiplyScalar(.55); if (l.v.length() < .8) l.rest = true; } if (l.t < 1.4) this.fx.trail(l.o.position, 0x2a2622, .4); } }

  #camera(dt, sdt) {
    if (this.player) { for (const v of this.views) v.follow(dt, sdt); return; }
    const C = this.camera, v = this.views[0]; let fov = 50;
    if (this.state === 'garage' && this.ui.screen !== 'garage') { const A = 2.2; C.position.set(20 + Math.sin(A) * 120, 34, 10 + Math.cos(A) * 120); C.lookAt(a.set(20, 2, 10)); v.focus = V3(20, 0, 10); fov = 46; }
    else if (this.state === 'garage') { // the whole car always fits the free part of the screen, whatever its shape
      const { spec: h, tip } = this.star || { spec: { dim: { z0: -2.4, z1: 2.4, y1: 1.6 } }, tip: 1.9 }, A = (map.times[this.timeId].az + SIDE) * Math.PI / 180 + Math.sin(this.time * .16) * .14, S = this.ui.carSpot(), k = Math.tan(20 * Math.PI / 180), w = S[2] - S[0], q = S[3] - S[1];
      const L = Math.max(-h.dim.z0, h.dim.z1) + .3, top = h.dim.y1 + .45, D = L * .35 + Math.max(L / (k * C.aspect * w), top * .66 / (k * q), tip * .52 / (k * q)), mid = Math.max(top * .46, tip * .5) - .14; // it turns, so its full length must fit, and so must what stands on its roof
      const gx = (S[0] + S[2] - 1) * D * k * C.aspect, gy = (1 - S[1] - S[3]) * D * k, r = b.set(Math.cos(A), 0, -Math.sin(A)); a.set(75, height(75, 20) + mid, 20); C.position.set(75 + Math.sin(A) * D, a.y + .55 + D * .05, 20 + Math.cos(A) * D); a.addScaledVector(r, -gx); a.y -= gy; C.position.addScaledVector(r, -gx); C.position.y = Math.max(height(75, 20) + .5, C.position.y - gy); C.lookAt(a); v.focus = V3(75, 0, 20); fov = 40;
    }
    else { // slow helicopter shots that follow the fight
      this.shotT -= dt; if (this.shotT <= 0 || !this.shotCar?.alive || !this.cars.includes(this.shotCar)) { this.shotT = rand(7, 10); this.shotCar = pick(this.cars.filter(k => k.alive)) || this.cars[0]; this.shotA = rand(TAU); this.shotK = pick([0, 1, 2]); this.camLook = null; } const k = this.shotCar; if (!k) return; this.shotA += dt * .13; const D = [13, 9, 21][this.shotK], H = [3.6, 1.7, 8.5][this.shotK]; a.copy(k.group.position).add(b.set(Math.sin(this.shotA) * D, H, Math.cos(this.shotA) * D)); a.y = Math.max(a.y, ground(a.x, a.z) + 1.2); const j = !this.camLook; this.camLook ||= k.pos.clone(); this.camLook.lerp(k.pos, 1 - Math.exp(-6 * dt)); if (j) C.position.copy(a); else C.position.lerp(a, 1 - Math.exp(-4 * dt)); this.unclip(this.camLook, C.position); C.lookAt(this.camLook); v.focus = this.camLook; }
    v.lens(fov, 40, dt);
  }
  unclip(from, to) { const d = V3().copy(to).sub(from), l = d.length(); if (l < .5) return; const h = this.world.ray(from, d.multiplyScalar(1 / l), l + .4, { cars: false }); if (h && !(h.ent && h.ent.body) && h.dist > .6) to.copy(from).addScaledVector(d, Math.max(1.2, h.dist - .4)); }
}

function guessQuality() {
  const n = window.gpu || ''; if (TV || /swiftshader|llvmpipe|hd graphics|powervr/i.test(n)) return 'low'; if (APPLE && Math.min(screen.width, screen.height) * devicePixelRatio < 830) return 'low'; if (PHONE && navigator.deviceMemory < 4) return 'low'; if (PHONE) return /adreno.*\b(6[5-9]|[78]\d)\d|mali-g(7[1-9]\d|6[1-9]\d)|immortalis|xclipse|apple/i.test(n) ? 'medium' : 'low'; if (/rtx|gtx 1[06-9]|radeon (rx|pro)|apple m\d/i.test(n)) return 'high'; return 'medium';
}

const G = window.__G = new Game();
G.boot().catch(e => window.loadFailed?.(e));
