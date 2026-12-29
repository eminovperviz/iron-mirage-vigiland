// Targeting, gun, roof weapons, projectiles, specials and the weapon models carried by the cars.
import * as THREE from 'three';
import { WEAPONS, WEAPON_ORDER, SPECIAL, BOOST, PHYS } from './config.js';
import { model } from './models.js';
import { Kit, twin } from './kit.js';
import { Batch, Mover, coarsest, levelsOf } from './lod.js';
import { clamp, lerp, rand, smooth, TAU } from './util.js';

const G0 = PHYS.gravity, UP = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const _a = V(), _b = V(), _c = V(), _d = V(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _m = new THREE.Matrix4(), _s = V(1, 1, 1);
const TARGET = { range: 115, cone: 0.72, sticky: 0.3, grace: 0.8 };
const VIOLET = 0xb42dff, GREEN = 0x38ff86; // mortar shells burn violet, souls green
const AMMO_CAP = 3; // carried at most this many pickups' worth per weapon
const LANES = 7; // strips that a blizzard is made of

// Roof heads: height of the trunnion over the roof mount, recoil, and whether the head stays put instead of aiming.
const HEADS = {
  homing: { y: .36, kick: .16 }, rocket: { y: .34, kick: .2 }, mortar: { y: .34, kick: .3 }, mine: { y: .2, kick: .05, fixed: true },
  cannon: { y: .36, kick: .42 }, flame: { y: .32, kick: .02 }, freeze: { y: .36, kick: .06 }, arc: { y: .3, kick: 0, fixed: true }, strike: { y: .3, kick: 0, fixed: true }, swarm: { y: .34, kick: .1 }, twister: { y: .36, kick: 0 },
};

// Two small things of the newer specials, made here: a gas bottle with a valve guard, and a quill.
function pieces() {
  const b = new Kit(), q = new Kit(), RED = { c: 0xc8321e, R: .38, M: .25 }, STEEL = { c: 0x9aa0a4, R: .35, M: .9 };
  b.at([0, 0, 0], [Math.PI / 2, 0, 0], () => { b.lathe([[0, -.40], [.13, -.40], [.19, -.36], [.20, -.30], [.20, .18], [.17, .27], [.10, .32], [.045, .34], [.045, .38], [0, .38]], { ...RED, seg: 14 }); b.cyl(.205, .205, .10, { p: [0, -.02, 0], c: 0xf0e6cf, R: .5, seg: 14 }); b.cyl(.03, .03, .10, { p: [0, .41, 0], ...STEEL, seg: 8 }); b.cyl(.13, .13, .025, { p: [0, .45, 0], ...STEEL, seg: 12 }); for (const a of [0, 1, 2]) b.cyl(.012, .012, .17, { p: [Math.cos(a * 2.1) * .115, .37, Math.sin(a * 2.1) * .115], ...STEEL, seg: 6 }); });
  q.at([0, 0, 0], [Math.PI / 2, 0, 0], () => { q.cyl(.045, .002, .62, { p: [0, .19, 0], c: 0xefe4c8, R: .3, M: .3, seg: 8 }); q.cyl(.045, .045, .20, { p: [0, -.22, 0], c: 0x2a1626, R: .4, seg: 8 }); q.cyl(.058, .058, .05, { p: [0, -.13, 0], ...STEEL, seg: 8 }); });
  const i = new Kit(), ICE = { c: 0xa9dcf4, R: .12, M: .1, E: .18, seg: 6 }; i.add(new THREE.CylinderGeometry(.13, .20, 1.0, 6, 1, true).toNonIndexed(), { p: [0, .42, 0], ...ICE, shade: .55 }); i.add(new THREE.ConeGeometry(.13, .42, 6, 1, true).toNonIndexed(), { p: [0, 1.13, 0], ...ICE, c: 0xe9f8ff }); const ice = i.geo('vp'); ice.computeVertexNormals(); // no shared corners, so every face stays flat
  return { gas: b.geo('vp'), quill: q.geo('vp'), ice, lid: lid() };
}
// The lid of the coffin in the hearse, with its hinge at the origin: it lies on the one of the model and swings open. Its lower side glows.
function lid() {
  const k = new Kit(), H = [[.205, .04], [.302, -.47], [.202, -1.835], [-.202, -1.835], [-.302, -.47], [-.205, .04]], R = [[0, 0], [.04, 0], [.082, .06], [.112, .10]].map(([y, d]) => H.map(([x, z]) => [x * (1 - d / .30) + .302, y, -.90 + (z + .90) * (1 - d / .94)])), P = [], tri = (...p) => P.push(...p.flat()), Q = [];
  for (let j = 0; j < 3; j++) H.forEach((_, i) => { const n = (i + 1) % 6, [a, b, c, d] = [R[j][i], R[j][n], R[j + 1][n], R[j + 1][i]]; tri(a, b, c); tri(a, c, d); }); for (let i = 1; i < 5; i++) { tri(R[3][0], R[3][i], R[3][i + 1]); Q.push(...R[0][0], ...R[0][i + 1], ...R[0][i]); }
  const g = p => { const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); o.computeVertexNormals(); return o; }; k.add(g(P), { c: 0xd9dee2, R: .12, M: 1 }); k.add(g(Q), { c: 0x5dff9a, R: .6, E: 5 }); return k.geo('vp');
}
const QUAD = `varying vec2 v; void main(){ v = position.xy; vec4 m = modelMatrix*vec4(0.,0.,0.,1.); float s = length(modelMatrix[0].xyz); vec3 r = vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), u = vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); gl_Position = projectionMatrix*viewMatrix*vec4(m.xyz + (r*v.x + u*v.y)*s, 1.); }`;
// Black disc, ring of bent light, and a tilted disc of glowing matter: in front of the hole below, bent over it above.
const HOLE = `varying vec2 v; uniform float t, k; uniform sampler2D tN;
float swirl(vec2 p){ float r = length(p), a = atan(p.y,p.x); return texture2D(tN, vec2(a/6.2832*2. + t*.22/(r+.2), r*1.1 - t*.10)).g*.7 + texture2D(tN, vec2(a/6.2832*5. + t*.5/(r+.2), r*2.3 - t*.2)).a*.6; }
void main(){ float r = length(v), c = .27; vec2 d = vec2(v.x, (v.y + .015)*4.6); float e = length(d); vec3 hot = vec3(1.,.86,.62), cool = vec3(.52,.22,1.);
  float core = smoothstep(c + .012, c - .008, r), near = smoothstep(c*1.22, c*1.4, e)*smoothstep(.98,.55,e), n = swirl(d);
  float disc = near*n*(v.y < 0. ? 1. : 1. - core)*(1.25 - .5*v.x); float q = (r - c*1.16)/.028, arc = exp(-q*q)*1.25 + smoothstep(c, c*1.1, r)*smoothstep(c*2.1, c*1.25, r)*swirl(v*1.4)*(.55 + .45*smoothstep(-.2,.4,v.y))*.8;
  float halo = pow(max(0., 1. - r), 3.)*.32; vec3 col = mix(hot, cool, smoothstep(.35,.95,e))*disc*2.6 + mix(hot, cool, smoothstep(c*1.1, c*1.9, r))*arc*1.7 + cool*halo;
  gl_FragColor = vec4(col*k, core*k); }`;
// A soul: a long face with hollow eyes and an open mouth, arms that reach out, and a robe that ends in rags. It hangs along the first column of its matrix and looks along the second one; third: size, strength, a number of its own.
const SOUL = { vs: `varying vec2 v; varying vec3 w; void main(){ v = position.xy; vec3 p = instanceMatrix[3].xyz, u = instanceMatrix[0].xyz, e = normalize(cameraPosition - p); w = vec3(instanceMatrix[2].yz, dot(instanceMatrix[1].xyz, e)); gl_Position = projectionMatrix*viewMatrix*vec4(p + (normalize(cross(u, e) + 1e-4)*v.x*.72 + u*v.y)*instanceMatrix[2].x, 1.); }`,
  fs: `varying vec2 v; varying vec3 w; uniform float t; uniform sampler2D tN;
float limb(vec2 p, vec2 a, vec2 b, float r, float q){ vec2 d = b - a; float h = clamp(dot(p - a, d)/dot(d, d), 0., 1.); return mix(r, q, h) - length(p - a - d*h); }
void main(){ float s = w.y*7., low = .5 - .5*v.y, q = low*low; vec2 p = vec2(v.x*.72 + sin(v.y*4.4 + t*7. + s)*.18*q, v.y), g = vec2(abs(p.x), p.y); float n = texture2D(tN, vec2(p.x*.5 + s*.37, v.y*.30 + t*.42)).g, f = texture2D(tN, vec2(p.x*1.3 + s*.21, v.y*.10 + t*.30)).g, u = sin(t*6. + s + p.x*3.)*.05;
  float W = v.y > .50 ? .255*sqrt(max(0., 1. - (v.y - .50)*(v.y - .50)*5.4)) : mix(.01, .285, smoothstep(-1.02, .34, v.y)); W *= 1. - .17*exp(-pow((v.y - .20)/.08, 2.)); W += (n - .5)*.36*q;
  float d = max(W - g.x, max(limb(g, vec2(.16, .10), vec2(.36, .02 + u), .070, .050), limb(g, vec2(.36, .02 + u), vec2(.46, .17 + u*2.), .045, .018))), body = smoothstep(-.010, .060, d)*smoothstep(-1., -.50, v.y + (n - .5)*.9), rim = exp(-pow((d - .034)/.034, 2.))*body, face = smoothstep(-.25, .25, w.z);
  vec2 e = (vec2(g.x + (g.y - .56)*.42, g.y) - vec2(.112, .555))/vec2(.060, .098), m = (p - vec2(0., .275 + .015*sin(t*5. + s)))/vec2(.056, .125); float hole = max(smoothstep(1.1, .8, length(e)), smoothstep(1.1, .8, length(m)))*face, spark = exp(-dot(e, e)*22.)*face;
  vec3 c = mix(vec3(.01,.46,.17), vec3(.26,.95,.50), smoothstep(-.5,.75,v.y)), k = c*(body*(.10 + .62*smoothstep(.25, .85, f)) + rim*(.75 + .5*n))*(1. - hole*.97) + vec3(.55,1.,.70)*spark*1.6 + vec3(.01,.30,.12)*exp(-max(0., -d)*10.)*(1. - body)*.6*smoothstep(1., .72, length(v)); float o = max(body*mix(.30, .58, smoothstep(-.5,.5,v.y)), hole*.92);
  gl_FragColor = vec4(k*1.35*w.x, min(o, 1.)*w.x); }` };
// Compressed air in front of a car that is faster than its own noise.
const CONE = { vs: `varying vec3 n, p; varying float h; void main(){ h = uv.y; vec4 q = modelViewMatrix*vec4(position,1.); p = q.xyz; n = normalMatrix*normal; gl_Position = projectionMatrix*q; }`, fs: `varying vec3 n, p; varying float h; uniform float k, t; uniform sampler2D tN; void main(){ float f = pow(1. - abs(dot(normalize(n), normalize(p))), 2.2); float s = texture2D(tN, vec2(h*.35 + t*1.6, h*.9 - t*3.)).g; gl_FragColor = vec4(vec3(.72,.88,1.)*(f*1.1 + s*.10)*smoothstep(0.,.35,h)*k, 0.); }` };

// --------------------------------------------------------------- system ---
export class Weapons {
  constructor(G) {
    this.G = G; this.projectiles = []; this.twisters = []; this.jobs = []; this.beams = []; this.souls = []; this.lids = []; this.rigs = new Map(); this.st = new Map();
    this.mat = G.mats?.vp || new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .4 });
    const { levels, err } = levelsOf(model('weapons')), geo = {}; this.geo = k => geo[k] ||= levels.map(q => q[k]); // a piece in all its levels
    this.err = err; this.free = []; const b = this.guns = new Batch(['gat', 'bar', 'base', ...Object.keys(HEADS).map(k => 'head_' + k)].map(this.geo), 80, twin(this.mat), true); b.castShadow = true; b.renderOrder = 0; G.scene.add(b); G.gfx?.dynCasters?.add(b); G.gfx?.onView.push(() => { for (const r of this.rigs.values()) r.item.look(); }); // the guns of all cars in one draw call
    const inst = (k, n) => { const m = new THREE.InstancedMesh(this.geo(k)[coarsest(err, .005)], this.mat, n); m.count = 0; m.frustumCulled = false; m.castShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); G.scene.add(m); G.gfx?.dynCasters?.add(m); return m; };
    this.inst = { homing: inst('missile', 48), rocket: inst('rocket', 96), bee: inst('bee', 60), mortar: inst('shell', 24), cannon: inst('slug', 24), mine: inst('mine', 40), bomb: inst('bomb', 32) }; const P = pieces(); for (const [k, n] of [['gas', 36], ['quill', 96], ['ice', 120]]) { geo[k] = levels.map(() => P[k]); this.inst[k] = inst(k, n); } this.lid = P.lid;
    this.holes = []; const S = o => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { t: { value: 0 }, k: { value: 0 }, tN: { value: G.tex?.noise } }, ...o });
    this.shade = { hole: () => S({ vertexShader: QUAD, fragmentShader: HOLE }), cone: () => S({ vertexShader: CONE.vs, fragmentShader: CONE.fs, side: THREE.DoubleSide }) }; this.quad = new THREE.PlaneGeometry(2, 2); this.ghosts = new THREE.InstancedMesh(this.quad, S({ vertexShader: SOUL.vs, fragmentShader: SOUL.fs, side: THREE.DoubleSide, forceSinglePass: true }), 40); this.ghosts.count = 1; this.ghosts.frustumCulled = false; this.ghosts.renderOrder = 944; this.coneGeo = new THREE.ConeGeometry(1, 1.25, 28, 6, true).rotateX(Math.PI / 2).translate(0, 0, -.62); this.cones = []; // the ghosts are in the scene only while there are souls
    this.jets = []; this.walls = []; this.spikes = []; // rolling walls of snow, and the ice they leave standing for a moment
    this.beamGeo = new THREE.CylinderGeometry(1, 1, 1, 10, 1, true).rotateX(Math.PI / 2).translate(0, 0, .5);
    this.markers = []; this.ringN = 40;
  }

  // On stage for a moment while the game loads: one of everything that is made only when somebody fires it. They are kept, and so are their shaders.
  warm(on) {
    const G = this.G; if (!this.extra) { const jet = this.#jetMesh(), beam = this.#beamMesh(0x8fdcff); this.#mark(V(75, 0, 20), 4, 1); this.extra = [jet, beam, new THREE.Mesh(this.coneGeo, this.shade.cone()), new THREE.Mesh(this.quad, this.shade.hole()), this.ghosts]; }
    for (const m of this.extra) on ? G.scene.add(m) : G.scene.remove(m); if (on) G.gfx.dynCasters.add(this.extra[0]); else { G.gfx.dynCasters.delete(this.extra[0]); this.reset(); }
  }
  reset() {
    this.projectiles.length = 0; this.twisters.length = 0; this.jobs.length = 0; this.st.clear();
    for (const b of this.beams) { this.G.scene.remove(b.mesh); b.mesh.material.dispose(); } this.beams.length = 0;
    for (const j of this.jets) this.#dropJet(j); this.jets.length = 0; for (const o of [...this.holes, ...this.cones]) this.#drop(o.mesh); this.holes.length = this.cones.length = this.souls.length = this.walls.length = this.spikes.length = 0; this.G.scene.remove(this.ghosts); for (const l of this.lids) l.mesh.removeFromParent(); this.lids.length = 0;
    for (const m of this.markers) m.mesh.visible = false, m.on = false;
    for (const c of this.rigs.keys()) if (!this.G.cars.includes(c)) this.#unrig(c);
    for (const k in this.inst) this.inst[k].count = 0;
    for (const n of ['flame', 'twister']) for (let i = 0; i < 12; i++) this.G.audio?.loop(n + i, n, false, null);
  }

  // ---- inventory ----
  give(car, type) {
    if (type === 'special') { car.w.special = Math.min(SPECIAL.max, car.w.special + 1); return; }
    const s = car.w.slots, had = s[car.w.cur] > 0, W = WEAPONS[type].ammo, cap = W * AMMO_CAP; if (s[type] >= cap) return false; s[type] = Math.min(cap, (s[type] || 0) + W); if (!had) car.w.cur = type;
  }
  cycle(car, d = 1) { const i = WEAPON_ORDER.indexOf(car.w.cur); const N = WEAPON_ORDER.length; for (let k = 1; k <= N; k++) { const n = WEAPON_ORDER[(i + d * k + N * 2) % N]; if (car.w.slots[n] > 0) return this.select(car, n); } return false; }
  select(car, type) { if (!(type in car.w.slots) || car.w.cur === type) return false; car.w.cur = type; if (car.own) this.G.audio.play('ui', null, .5); return true; }
  threat(car) { let b = null, bd = 1e9; for (const p of this.projectiles) if (p.turn && p.target === car && !p.dead) { const d = p.pos.distanceToSquared(car.pos); if (d < bd) { bd = d; b = p; } } return b; }

  // ---- per frame ----
  update(dt) {
    if (!(dt > 0)) return; const G = this.G;
    for (const c of G.cars) { const s = this.#state(c); this.#rig(c, s, dt); if (!c.alive) { this.#stopFlame(c, s); if (s.ram > 0) this.#calm(s); continue; } this.#target(c, s, dt); this.#car(c, s, dt); }
    for (let i = this.jobs.length - 1; i >= 0; i--) { const j = this.jobs[i]; j.t -= dt; if (j.t <= 0) { this.jobs.splice(i, 1); j.f(); } }
    this.#projectiles(dt); this.#twisters(dt); this.#holes(dt); this.#walls(dt); this.#souls(dt); this.#jets(dt); this.#beams(dt); this.#markers(dt); this.#draw();
  }
  #state(c) { let s = this.st.get(c); if (!s) this.st.set(c, s = { scan: Math.random() * .1, lost: 0, gun: 0, side: 0, heat: 0, spin: 0, was: false, wasS: false, wasG: false, scd: 0, show: null, showT: 0, kick: 0, yaw: 0, pitch: .1, flame: 0, tick: 0, ent: null, dir: V(0, 0, 1), swap: 0 }); return s; }
  #mul(a) { return a?.boost.power > 0 ? BOOST.power.mul : 1; }
  #after(t, f) { this.jobs.push({ t, f }); }
  center(c, o) { return o.copy(c.pos).addScaledVector(c.up, (c.height || 1.4) * .3); }

  #target(c, s, dt) {
    s.scan -= dt; const t = c.target; if (t && !t.alive) c.target = null; if (c.ghost || s.scan > 0) return; s.scan = .11;
    const G = this.G, eye = _a.copy(c.pos).addScaledVector(c.up, (c.height || 1.4) * .75).clone(); let best = null, bs = 1e9;
    for (const o of G.cars) {
      if (o === c || !o.alive || G.ally(o, c)) continue; this.center(o, _b).sub(eye); const d = _b.length(); if (d > TARGET.range || d < .01) continue;
      const ang = Math.acos(clamp(_b.dot(c.fwd) / d, -1, 1)); const lim = TARGET.cone + (o === t ? .25 : 0) + (d < 14 ? .35 : 0); if (ang > lim) continue;
      const sc = ang * 1.25 + d / 95 - (o === t ? TARGET.sticky : 0) - (c.wantTarget === o ? .8 : 0); if (sc >= bs) continue;
      if (!G.world.los(eye, this.center(o, _c))) { if (o !== t || s.lost > TARGET.grace) continue; s.lost += .11; } else if (o === t) s.lost = 0;
      bs = sc; best = o;
    }
    if (best !== t) { s.lost = 0; c.target = best; if (best && c.own) G.audio.play('lock', null, .35); }
    s.ent = null; if (!best && c.input.gun && G.world.ents) { let e0 = .16; for (const e of G.world.ents) { if (!e.alive || !e.pos) continue; _b.copy(e.pos).sub(eye); _b.y += .5; const d = _b.length(); if (d > 70 || d < 2) continue; const a = Math.acos(clamp(_b.dot(c.fwd) / d, -1, 1)) + (e.explosive ? 0 : .06); if (a < e0) { e0 = a; s.ent = e; } } }
  }

  // unit direction from `from`, bent towards the target inside `cone`; bots add their own aim error
  #aim(c, s, from, cone, speed, out) {
    out.copy(c.fwd); const t = c.target;
    if (t) { this.center(t, _b); if (speed) { const tt = _b.distanceTo(from) / speed; _b.addScaledVector(t.vel, tt * .92); } _b.sub(from); const d = _b.length(); if (d > .5) { _b.divideScalar(d); if (Math.acos(clamp(_b.dot(c.fwd), -1, 1)) < cone) out.copy(_b); } }
    else if (s.ent) { _b.copy(s.ent.pos); _b.y += .5; _b.sub(from); if (_b.lengthSq() > .2) out.copy(_b.normalize()); }
    else { out.y = Math.max(out.y, -.02); out.normalize(); }
    if (c.aimErr) { out.addScaledVector(c.left, c.aimErr.x).addScaledVector(c.up, c.aimErr.y).normalize(); } return this.#same(out);
  }

  // ---- a battle over the net ----
  // Every shot is fired twice: where the car is driven, and once more on the other device. What was worked out for it there, a direction or a place, is taken over here
  #same(v) { const S = this.now; if (!S) return v; if (!S.play) S.rec.push(+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)); else if (S.play.length > 2) v.set(...S.play.splice(0, 3)); return v; }
  #pull(c, s, type, special) { const N = this.G.net, S = this.now = N ? { rec: [], key: N.key() } : null; special ? this.#special(c, s, type) : this.#fire(c, s, type); this.now = null; if (N) N.shot(c, special, type, S); }
  replay(c, special, type, key, play) { const s = this.#state(c); this.now = { key, play }; if (special) c.w.special = Math.max(0, c.w.special - 1); special ? this.#special(c, s, type) : this.#fire(c, s, type); this.now = null; }
  blow(key, at) { const p = this.projectiles.find(q => q.key === key && !q.dead); if (p) { p.pos.copy(at); if (p.type === 'mine') p.dead = true; this.#boom(p, at.clone(), null); } } // on the host it has hit something. A copy that did so here is gone already
  firing(c) { return c.ghost ? c.input.gun : !!(c.alive && c.input.gun && !c.w.hot && !(c.frozen > 0)); }

  #car(c, s, dt) {
    const G = this.G, w = c.w, I = c.input, g = WEAPONS.gun, ok = !(c.frozen > 0);
    w.cd = Math.max(0, w.cd - dt); s.scd = Math.max(0, s.scd - dt); s.gun = Math.max(-dt, s.gun - dt);
    if (w.special < SPECIAL.max) { w.charge += dt / SPECIAL.recharge; if (w.charge >= 1) { w.charge = 0; w.special++; if (c.own) G.audio.play('repair', null, .5, 1.5); } } else w.charge = 0;
    // gun
    if (c.ghost) { w.heat = 0; w.hot = false; } const firing = this.firing(c); s.spin = clamp(s.spin + (firing ? 6 : -1.6) * dt, 0, 1);
    if (firing && s.spin > .25) { while (s.gun <= 0) { s.gun += g.rate; this.#shot(c, s); w.heat += g.heat; if (w.heat >= 1) { w.heat = 1; w.hot = true; G.audio.play('empty', c.pos, .8, .7); break; } } }
    else { w.heat = Math.max(0, w.heat - g.cool * dt); if (w.hot && w.heat < .28) w.hot = false; if (w.hot && Math.random() < dt * 14) { c.muzzle('gun', _a); G.fx.smoke(_a, _b.set(0, .8, 0), { size: .25, life: .8, color: 0x999999, alpha: .35 }); } }
    // roof weapon
    if (ok && I.fire && w.cd <= 0) { if (w.slots[w.cur] > 0) this.#pull(c, s, w.cur, false); else if (!s.was) { if (!this.cycle(c, 1)) { w.cd = .3; if (c.own) G.audio.play('empty', null, .7); } } }
    s.was = !!I.fire; if (s.swap > 0 && (s.swap -= dt) <= 0 && !(w.slots[w.cur] > 0) && !c.ghost) this.cycle(c, 1);
    // special
    if (ok && I.special && !s.wasS && s.scd <= 0) { if (w.special > 0) { w.special--; s.scd = 1.2; this.#pull(c, s, c.special, true); } else if (c.own) G.audio.play('empty', null, .7); }
    s.wasS = !!I.special;
    if (s.flame > 0) { if (ok) this.#flame(c, s, dt); else this.#stopFlame(c, s); }
    if (s.ram > 0) this.#ram(c, s, dt);
  }

  #shot(c, s) {
    const G = this.G, g = WEAPONS.gun, from = c.muzzle('gun', V()) || c.pos.clone(), dir = this.#aim(c, s, from, g.cone, 0, V());
    dir.addScaledVector(c.left, rand(-g.spread, g.spread)).addScaledVector(c.up, rand(-g.spread, g.spread)).normalize();
    const h = G.world.ray(from, dir, g.range, { ignore: c, cars: true }), dist = h ? h.dist : g.range; s.shots = (s.shots | 0) + 1;
    G.fx.muzzle(from, dir, c.vel); if (s.shots % 2 || c.view) { G.fx.tracer(from, dir, dist, g.speed, c.boost.power > 0); G.audio.play('gun', c.pos, c.own ? .8 : .5, rand(.94, 1.06)); }
    if (c.view) c.view.stats.shots++;
    if (!h) return; const dmg = g.dmg * this.#mul(c) * (dist > g.range * .6 ? .65 : 1);
    if (h.car) { h.car.damage(dmg, c, h.point, 'gun'); G.fx.spark(h.point, h.normal, 5); if (Math.random() < .5) G.audio.play('impact', h.point, .5, rand(.9, 1.2)); }
    else { if (h.ent) G.world.damageEnt(h.ent, dmg * 1.6, c); if (h.normal.y > .75 && !h.ent) G.fx.dust(h.point, _c.set(0, 2, 0), .35); else G.fx.spark(h.point, h.normal, 4); if (Math.random() < .12) G.audio.play('ricochet', h.point, .4, rand(.85, 1.25)); }
  }

  #add(type, o) { const c = WEAPONS[type] || {}; const p = Object.assign({ type, pos: V(), vel: V(), q: new THREE.Quaternion(), age: 0, life: 5, radius: 4, dmg: 10, turn: 0, grav: 0, target: null, owner: null, roll: rand(TAU), dead: false, trail: 0 }, { turn: c.turn || 0, life: c.life || 5, radius: c.radius || 4, dmg: c.dmg || 10 }, o); this.projectiles.push(p); return p; }
  // muzzle position that is never on the far side of a wall
  #safe(c, which = 'roof') { const m = c.muzzle(which, V()) || c.pos.clone(), o = this.center(c, V()), d = _d.copy(m).sub(o), l = d.length(); if (l > .05) { d.divideScalar(l); const h = this.G.world.ray(o, d, l, { ignore: c, cars: false }); if (h) m.copy(o).addScaledVector(d, Math.max(0, h.dist - .15)); } return m; }

  #fire(c, s, type) {
    const G = this.G, W = WEAPONS[type], w = c.w, K = this.now?.key || 0; w.slots[type] = Math.max(0, w.slots[type] - 1); w.cd = W.rate; s.kick = 1; if (w.slots[type] <= 0) s.swap = .4; if (c.view) c.view.stats.shots++;
    if (type === 'homing') {
      const p = this.#safe(c), d = this.#aim(c, s, p, .9, 0, V()); d.y += .16; d.normalize();
      this.#add('homing', { key: K, owner: c, target: c.target?.boost.jam > 0 ? null : c.target, pos: p, vel: d.multiplyScalar(Math.max(W.speed * .55, c.speed + 14)), top: W.speed }); G.audio.play('missile', c.pos); G.fx.smoke(p, _a.copy(c.fwd).multiplyScalar(-4), { size: 1, life: .9, color: 0xbbb0a0, alpha: .45 });
    } else if (type === 'rocket') {
      for (let i = 0; i < W.burst; i++) this.#after(i * .085, () => { if (!c.alive) return; const p = this.#safe(c), d = this.#aim(c, s, p, .42, W.speed + c.speed * .4, V()), a = i * 1.9; d.addScaledVector(c.left, Math.cos(a) * .014 + rand(-.006, .006)).addScaledVector(c.up, Math.sin(a) * .008 + .004).normalize(); p.addScaledVector(c.left, Math.cos(a) * .16).addScaledVector(c.up, Math.sin(a) * .12); this.#add('rocket', { key: K && K + i, owner: c, pos: p, vel: d.multiplyScalar(W.speed + Math.max(0, c.speed) * .4) }); s.kick = 1; G.audio.play('rocket', c.pos, .8, rand(.92, 1.1)); G.fx.muzzle(p, _a.copy(d).normalize(), c.vel); });
    } else if (type === 'mortar') {
      const p = this.#safe(c), sol = this.#lob(c, p, W.speed); this.#same(sol.v); this.#same(sol.at); this.#add('mortar', { key: K, owner: c, pos: p, vel: sol.v, grav: G0, life: sol.t + 3, direct: true }); this.#mark(sol.at, W.radius * .7, sol.t); s.lob = Math.asin(clamp(sol.v.y / sol.v.length(), -1, 1)); s.dir.copy(sol.v).normalize(); G.audio.play('mortar', c.pos); G.fx.flare(p, VIOLET, .8); G.fx.smoke(p, _a.copy(sol.v).multiplyScalar(.12), { size: 1.4, life: 1.2, color: 0xb9a0c8, alpha: .5 }); c.impulse(_a.set(0, -.6, 0));
    } else if (type === 'mine') {
      const p = _a.copy(c.pos).addScaledVector(c.fwd, -((c.radius || 2) + .9)).clone(); p.y += .6; const h = G.world.ray(p, _b.set(0, -1, 0), 30, { ignore: c, cars: false }); const at = h ? h.point.clone() : V(p.x, G.world.ground(p.x, p.z), p.z), n = h ? h.normal.clone() : UP.clone(); this.#same(at); this.#same(n).normalize();
      const mines = this.projectiles.filter(q => q.type === 'mine' && !q.dead); if (mines.length >= 38) mines[0].dead = true;
      this.#add('mine', { key: K, owner: c, pos: at, n, y0: p.y - at.y, q: new THREE.Quaternion().setFromUnitVectors(UP, n) }); G.audio.play('mine', c.pos);
    } else if (type === 'arc') this.#arc(c, W, this.#mul(c));
    else if (type === 'flame') this.#burn(c, s, W);
    else if (type === 'cannon') { // flat and fast, and the car feels it
      const p = this.#safe(c), d = this.#aim(c, s, p, .5, W.speed + Math.max(0, c.speed) * .4, V()), r = this.rigs.get(c), m = r?.shown === 'cannon' ? r.head.localToWorld(V(0, 0, 1.25)) : p; this.#add('cannon', { key: K, owner: c, pos: p, vel: d.clone().multiplyScalar(W.speed + Math.max(0, c.speed) * .4) });
      G.audio.play('cannon', c.pos); G.fx.flare(m, 0xffc070, 1.5); for (let i = 0; i < 3; i++) G.fx.muzzle(m, d, c.vel); for (const q of [-1, 1]) G.fx.smoke(m, _a.copy(c.left).multiplyScalar(q * 7).addScaledVector(d, 3), { size: .9, life: .9, color: 0xcfc4b2, alpha: .36 }); G.fx.dust(_a.copy(c.pos).addScaledVector(c.fwd, 2), _b.copy(c.fwd).multiplyScalar(3).setY(1.5), 1.6); c.impulse(_a.copy(d).multiplyScalar(-3.2).setY(.8), 0); if (c.view) G.shake(c.pos, .7);
    }
  }
  // fixed 42 degree lob with the speed solved for the distance, leading the target
  #lob(c, p, vmax) {
    const G = this.G, t = c.target, at = V(), th = .733, cs = Math.cos(th), sn = Math.sin(th); let T = 1.8, v = vmax; const f = _c.set(c.fwd.x, 0, c.fwd.z).normalize().clone();
    for (let i = 0; i < 5; i++) {
      if (t) at.copy(t.pos).addScaledVector(t.vel, T * .85); else at.copy(p).addScaledVector(f, 38);
      if (c.aimErr) at.addScaledVector(c.left, c.aimErr.x * 40).addScaledVector(f, c.aimErr.y * 60);
      at.y = Math.max(G.world.ground(at.x, at.z), t ? t.pos.y - 1 : -1e9); const dx = at.x - p.x, dz = at.z - p.z; const x = clamp(Math.hypot(dx, dz), 7, 95), y = at.y - p.y, k = 2 * cs * cs * (x * sn / cs - y);
      v = k > .1 ? Math.min(vmax, Math.sqrt(G0 * x * x / k)) : vmax; T = x / (v * cs); f.set(dx, 0, dz); if (f.lengthSq() < .01) f.copy(c.fwd).setY(0); f.normalize();
    }
    const vel = f.clone().multiplyScalar(v * cs).setY(v * sn); if (v >= vmax - .01) { const disc = Math.max(0, vel.y * vel.y + 2 * G0 * (p.y - at.y)); T = (vel.y + Math.sqrt(disc)) / G0; at.set(p.x + vel.x * T, 0, p.z + vel.z * T); at.y = G.world.ground(at.x, at.z); }
    return { v: vel, t: T, at };
  }

  // ---- specials ----
  #spares(o, c) { return o === c || this.G.ally(o, c); } // cars that a weapon of c leaves alone
  #special(c, s, kind) {
    const G = this.G, S = SPECIAL[kind], m = this.#mul(c), K = this.now?.key || 0; s.show = kind; s.showT = 1.6; s.kick = 1; if (c.view) c.view.stats.shots++;
    if (kind === 'arc') this.#arc(c, S, m);
    else if (kind === 'strike') this.#strike(c, S, m);
    else if (kind === 'swarm') { s.showT = 2; const foes = G.cars.filter(o => o !== c && o.alive && !G.ally(o, c) && o.pos.distanceTo(c.pos) < 80).sort((a, b) => a.pos.distanceToSquared(c.pos) - b.pos.distanceToSquared(c.pos)); const main = c.target || foes[0] || null; G.audio.play('swarm', c.pos); for (let i = 0; i < S.count; i++) this.#after(i * .065, () => { if (!c.alive) return; const p = this.#safe(c), a = (i / (S.count - 1) - .5) * 1.7, d = c.fwd.clone().applyAxisAngle(c.up, a).addScaledVector(c.up, rand(.25, .6)).normalize(); s.kick = .6; this.#add('bee', { key: K && K + i, owner: c, target: i % 4 === 3 && foes.length > 1 ? foes[1 + (i % (foes.length - 1))] : main, pos: p, vel: d.multiplyScalar(S.speed * .7), top: S.speed, turn: S.turn, life: 4.2, dmg: S.dmg, radius: S.radius, wob: rand(TAU) }); G.fx.muzzle(p, _a.copy(d).normalize(), c.vel); }); }
    else if (kind === 'twister') { const f = _a.set(c.fwd.x, 0, c.fwd.z).normalize(), p = c.pos.clone().addScaledVector(f, (c.radius || 2) + 7); p.y = G.world.ground(p.x, p.z); this.#same(p); this.twisters.push({ pos: p, vel: f.clone().multiplyScalar(S.speed), owner: c, target: c.target, life: S.life, age: 0, id: this.twisters.length ? (this.twisters[this.twisters.length - 1].id + 1) % 12 : 0, hits: new Map(), tick: 0 }); G.audio.play('twister', p); G.fx.ring(p, S.radius, 0xd8b488, .7); }
    else if (kind === 'flame') this.#burn(c, s, S);
    else if (kind === 'ram') { s.ram = S.time; s.hits = new Set([c]); const mesh = new THREE.Mesh(this.coneGeo, this.shade.cone()); mesh.renderOrder = 950; mesh.frustumCulled = false; G.scene.add(mesh); this.cones.push(s.cone = { mesh }); G.audio.play('ram', c.pos); G.audio.play('nitro', c.pos); G.fx.ring(c.pos, 11, 0xcfeaff, .5); G.gfx?.shockwave?.(c.pos, .9); if (c.view) G.shake(c.pos, .9); }
    else if (kind === 'gas') { for (let i = 0; i < S.count; i++) this.#after(i * .075, () => { if (!c.alive) return; const p = this.#rack(c, 'gas', 0, 2.95, -2.1), t = c.target, a = (i - (S.count - 1) / 2) * .13 + rand(-.03, .03); if (t) _a.copy(t.pos).addScaledVector(t.vel, 1.1).sub(p); else _a.copy(c.fwd).multiplyScalar(30); _a.y = 0; const v = clamp(_a.length() * .62, 9, 27); _a.normalize().applyAxisAngle(UP, a); this.#add('gas', { key: K && K + i, owner: c, pos: p, vel: V(_a.x * v, 6.6 + rand(1.2), _a.z * v).addScaledVector(c.vel, t ? .1 : .7), grav: G0, life: S.fuse + i * .09, dmg: S.dmg, radius: S.radius, bounce: .5, ax: V(_a.z, rand(-.3, .3), -_a.x).normalize(), w: v / .55 }); G.audio.play('metal', p, .6, rand(1.1, 1.5)); s.kick = .5; }); G.audio.play('mortar', c.pos, .6, 1.25); }
    else if (kind === 'rain') { let f = null; for (let i = 0; i < S.count; i++) this.#after(i * .085, () => { if (!c.alive) return; const t = c.target, at = t ? t.pos.clone() : c.pos.clone().addScaledVector(c.fwd, 38), a = i * 2.4, r = S.spread * Math.sqrt((i + .3) / S.count), p = this.#rack(c, 'rain', (i % 4 - 1.5) * .122, 1.96 + (i % 3) * .11, -.76 - (i % 3) * .05), T = 1.75 + Math.min(p.distanceTo(at), 95) / 120; if (t) at.addScaledVector(t.vel, T * .8); at.x += Math.cos(a) * r; at.z += Math.sin(a) * r; if (c.aimErr) at.addScaledVector(c.left, c.aimErr.x * 40); at.y = Math.max(G.world.ground(at.x, at.z), t ? t.pos.y - 1 : -1e9); if (!f) this.#mark(f = at.clone(), S.spread + 1.5, T + .4); const v = at.sub(p).divideScalar(T); v.y += S.grav * T / 2; this.#add('rain', { key: K && K + i, owner: c, pos: p, vel: v, grav: S.grav, life: T + 2, dmg: S.dmg, radius: S.radius, look: 'rocket' }); G.audio.play('rocket', p, .7, rand(.85, 1.05)); G.fx.muzzle(p, _a.copy(v).normalize(), c.vel); G.fx.smoke(p, _a.multiplyScalar(-3), { size: 1.1, life: 1, color: 0xb8ab98, alpha: .4 }); s.kick = 1; }); }
    else if (kind === 'quills') { const p0 = c.pos.clone().addScaledVector(c.up, (c.height || 1.2) * .35); G.audio.play('quills', c.pos); G.fx.ring(c.pos, 7, 0xe6d6ff, .35); for (let i = 0; i < S.count; i++) { const a = i / S.count * TAU, d = V(Math.sin(a), .015, Math.cos(a)); for (const o of G.cars) { if (this.#spares(o, c) || !o.alive) continue; const q = this.center(o, _b).sub(p0), l = q.length(); if (l > S.range || l < .5) continue; q.divideScalar(l); if (Math.acos(clamp(q.dot(d), -1, 1)) < .20 + 1.1 / l) { q.addScaledVector(o.vel, .8 / S.speed).normalize(); d.lerp(q, .85).normalize(); break; } } this.#add('quill', { owner: c, pos: p0.clone().addScaledVector(d, .9), vel: d.multiplyScalar(S.speed).addScaledVector(c.vel, .25), grav: 2, life: S.range / S.speed, dmg: S.dmg, radius: 0 }); } }
    else if (kind === 'hole') { const t = c.target, p = t ? t.pos.clone().addScaledVector(t.vel, .5) : c.pos.clone().addScaledVector(c.fwd, 24), o = _a.copy(p).sub(c.pos).setY(0), l = o.length(); if (l > S.range) p.copy(c.pos).addScaledVector(o, S.range / l); else if (l < 9) p.copy(c.pos).addScaledVector(l > .1 ? o : _a.copy(c.fwd), 9 / Math.max(l, .1)); p.y = G.world.ground(p.x, p.z) + 3; this.#same(p); const mesh = new THREE.Mesh(this.quad, this.shade.hole()); mesh.frustumCulled = false; mesh.renderOrder = 945; G.scene.add(mesh); this.holes.push({ mesh, from: this.#safe(c), pos: p, age: 0, owner: c, m, tick: 0, puff: 0 }); G.audio.play('hole', p); G.audio.play('freeze', c.pos, .4, .6); }
    else if (kind === 'souls') { // which rivals: the same ones on both devices
      let foes = G.cars.filter(o => !this.#spares(o, c) && o.alive && o.pos.distanceTo(c.pos) < S.range).sort((a, b) => a.pos.distanceToSquared(c.pos) - b.pos.distanceToSquared(c.pos)).slice(0, 3); const ids = this.#same(V(...[0, 1, 2].map(i => foes[i]?.nid || 0))).toArray(); if (this.now?.play) foes = ids.map(n => n && G.cars.find(o => o.nid === n)).filter(Boolean);
      for (let i = 0; i < S.count; i++) this.souls.push({ owner: c, foe: foes[i % foes.length] || null, m, i, age: -.12 - i * .06, pos: this.#from(c, 0, 1.05, -.85), vel: V(), up: V(0, 1, 0), free: false });
      const mesh = new THREE.Mesh(this.lid, this.mat); c.chassis.add(mesh); this.lids.push({ mesh, c, age: 0 }); G.audio.play('souls', c.pos); G.fx.ring(c.pos, 6, GREEN, .7); G.gfx?.flash?.(this.#from(c, 0, 1.9, -.85), GREEN, 110, .5); }
    else if (kind === 'blizzard') this.#blizzard(c, S, m);
    else if (kind === 'freeze') { const mesh = this.#beamMesh(0x8fdcff); this.beams.push({ mesh, c, s, t: .42, hit: false, S, m }); G.audio.play('freeze', c.pos); }
  }
  #rack(c, kind, ...at) { return c.def.special === kind ? this.#from(c, ...at) : this.#safe(c); } // the car that comes with this special has a rack for it, on any other one it leaves from the gun on the roof
  #from(c, x, y, z) { return V(x, y, z).applyQuaternion(c.group.quaternion).add(c.group.position); } // a point of the car
  #drop(mesh) { this.G.scene.remove(mesh); mesh.material.dispose(); }
  // Sound barrier: for a second the car itself is the missile, and whoever is in its way flies aside.
  #ram(c, s, dt) {
    const G = this.G, S = SPECIAL.ram, B = c.body, v = B.linvel(), f = _a.copy(c.fwd), was = Math.hypot(v.x, v.z), t = c.target; s.ram -= dt; c.crashT = Math.max(c.crashT, .3);
    if (t) { _b.copy(t.pos).sub(c.pos).setY(0).normalize(); if (_b.dot(f) > .8) f.lerp(_b, .5).normalize(); } const k = 1 - Math.exp(-7 * dt); if (!c.ghost) B.setLinvel({ x: v.x + (f.x * S.speed - v.x) * k, y: Math.min(v.y, 9), z: v.z + (f.z * S.speed - v.z) * k }, true);
    const h = c.spec.half, nose = this.#from(c, 0, c.spec.cy, h[2] + 1.1), pow = smooth(0, .15, S.time - s.ram) * smooth(0, .25, s.ram), M = s.cone.mesh; M.position.copy(nose); M.quaternion.copy(c.group.quaternion); M.scale.set(h[0] * 2.3, h[1] * 3.2, 5.2); M.material.uniforms.k.value = pow; M.material.uniforms.t.value = G.time; G.fx.glow(nose, 0xbfe2ff, 2.6, .9 * pow); G.fx.dust(_b.copy(c.pos).addScaledVector(c.fwd, -h[2]), _c.set(rand(-4, 4), 2, rand(-4, 4)), 1.4);
    for (const o of G.cars) { if (s.hits.has(o) || this.#spares(o, c) || !o.alive) continue; _b.copy(o.pos).sub(c.pos); const a = _b.dot(c.fwd), b = _b.dot(c.left), r = o.radius || 2; if (a < -1 || a > h[2] + r + .8 || Math.abs(b) > h[0] + r * .75 || Math.abs(_b.y) > 3) continue; s.hits.add(o); c.ramT = o.ramT = .7; const p = this.center(o, V()); o.damage(S.dmg * this.#mul(c), c, p, 'ram'); o.impulse(V(0, 8.5, 0).addScaledVector(c.fwd, 13).addScaledVector(c.left, (Math.sign(b) || 1) * 9), 5); G.fx.spark(p, UP, 26); G.fx.ring(o.pos, 9, 0xcfeaff, .45); G.fx.debris(p, V(0, 6, 0), 8, o.spec.col); G.audio.play('crash', p, 1.2); G.gfx?.shockwave?.(p, .8); if (c.view || o.view) G.shake(p, 1.2); }
    for (const e of G.world.ents) if (e.alive && e.pos) { _b.copy(e.pos).sub(c.pos).setY(0); const a = _b.dot(c.fwd); if (a > -1 && a < h[2] + 2.5 && Math.abs(_b.dot(c.left)) < h[0] + 1.2) G.world.damageEnt(e, 40, c); }
    if (c.ghost ? !c.rams && s.ram < S.time - .35 : s.ram < S.time - .25 && was < 16) { s.ram = 0; G.audio.play('crash', nose, 1); G.fx.spark(nose, UP, 18); if (c.view) G.shake(nose, .8); } // ran into something that does not give way
    if (s.ram <= 0 || !c.alive) this.#calm(s);
  }
  #calm(s) { s.ram = 0; if (s.cone) { this.#drop(s.cone.mesh); this.cones.splice(this.cones.indexOf(s.cone), 1); s.cone = null; } }
  ramming(c) { return this.st.get(c)?.ram > 0; }
  // Blizzard: a wall of snow leaves the plough and rolls straight ahead, opening to its full width. It is made of lanes, and a lane ends where something solid stands: behind a wall one is safe.
  #blizzard(c, S, m) {
    const G = this.G, f = V(c.fwd.x, 0, c.fwd.z).normalize(), p = c.pos.clone().addScaledVector(f, c.spec.half[2] + .6); this.#same(p); this.#same(f).normalize(); p.y = G.world.ground(p.x, p.z);
    this.walls.push({ pos: p, dir: f, left: V(f.z, 0, -f.x), owner: c, m, age: 0, far: 0, row: 0, hits: new Set([c]), lanes: Array.from({ length: LANES }, () => ({ y: p.y, open: true })) });
    G.audio.play('blizzard', p); G.fx.ring(p, 9, 0xcdefff, .45); G.gfx?.shockwave?.(_a.copy(p).addScaledVector(f, 6), .35); G.fx.frost(p, 1.6); c.impulse(_a.copy(f).multiplyScalar(-1.6)); if (c.view) G.shake(p, .8);
  }
  #walls(dt) {
    const G = this.G, S = SPECIAL.blizzard;
    for (let i = this.walls.length - 1; i >= 0; i--) {
      const w = this.walls[i], was = w.far; w.age += dt; w.far += S.speed * dt; if (was > S.range || !w.lanes.some(l => l.open)) { this.walls.splice(i, 1); continue; }
      const wide = lerp(3.4, S.width, smooth(0, S.range * .35, w.far)), low = 1 - smooth(S.range * .8, S.range, w.far), at = (k, d, o) => o.copy(w.pos).addScaledVector(w.dir, d).addScaledVector(w.left, ((k + .5) / LANES - .5) * wide), grow = w.far > w.row; if (grow) w.row += 1.5;
      w.lanes.forEach((l, k) => {
        if (!l.open) return; at(k, was, _a).y = l.y + 1.3; at(k, w.far + .4, _b); const y = G.world.ground(_b.x, _b.z); if (Math.abs(y - l.y) < 3) { l.y = y; _b.y = y + 1.3; } else _b.y = l.y + 1.3; // off the edge of a mesa it flies on at its height
        if (!G.world.los(_a, _b)) { l.open = false; G.fx.frost(_b, .9); return; } _b.y = l.y; G.fx.snow(_b, w.dir, S.speed, 5 * (.4 + .6 * low) * smooth(-6, 8, w.far), dt);
        if (grow) { _b.x += rand(-.7, .7); _b.z += rand(-.7, .7); this.#spike(_b, w.dir, (.9 + 2.1 * Math.random() ** 1.7) * (.45 + .55 * low)); }
      });
      const mid = Math.floor(LANES / 2); G.fx.glow(at(mid, w.far, _c).setY(w.lanes[mid].y + 1), 0xa8e0ff, 7, .5 * low);
      const reach = (o, r) => { _c.copy(o).sub(w.pos).setY(0); const a = _c.dot(w.dir), b = _c.dot(w.left); return a > was - 2.5 - r && a < w.far + r && Math.abs(b) < wide / 2 + r ? w.lanes[clamp(Math.floor((b / wide + .5) * LANES), 0, LANES - 1)] : null; };
      for (const o of G.cars) {
        if (w.hits.has(o) || this.#spares(o, w.owner) || !o.alive) continue; const l = reach(o.pos, (o.radius || 2) * .6); if (!l?.open || Math.abs(o.pos.y - l.y) > 3.4) continue; w.hits.add(o); const p = this.center(o, V());
        if (!(o.shield > 0)) o.freeze(S.time); o.damage(S.dmg * w.m, w.owner, p, 'blizzard'); o.impulse(V(0, 3.2, 0).addScaledVector(w.dir, 7.5), rand(-1.2, 1.2)); G.fx.frost(p, 1.7); G.fx.ring(o.pos, 6, 0x9fe4ff, .5); G.audio.play('freeze', p, .8, 1.15); if (o.view || w.owner.view) G.shake(p, .7);
      }
      if (grow && G.world.ents) for (const e of G.world.ents) if (e.alive && e.pos && !w.hits.has(e) && reach(e.pos, 1)?.open) { w.hits.add(e); G.world.damageEnt(e, S.dmg, w.owner); }
    }
    for (let i = this.spikes.length - 1; i >= 0; i--) if ((this.spikes[i].t += dt) > this.spikes[i].life) this.spikes.splice(i, 1);
  }
  #spike(p, dir, h) { // a crystal shoots out of the ground, leaning the way the snow goes
    if (this.spikes.length >= this.inst.ice.instanceMatrix.count) this.spikes.shift(); _c.set(dir.x * rand(.2, .75) + rand(-.35, .35), 1, dir.z * rand(.2, .75) + rand(-.35, .35)).normalize();
    this.spikes.push({ p: p.clone(), q: new THREE.Quaternion().setFromUnitVectors(UP, _c).multiply(_q.setFromAxisAngle(UP, rand(TAU))), h, w: h * rand(.55, 1), t: 0, life: rand(.9, 1.5) });
  }
  // Black hole: thrown to its place, pulls everything in, then gives it all back at once.
  #holes(dt) {
    const G = this.G, S = SPECIAL.hole;
    for (let i = this.holes.length - 1; i >= 0; i--) {
      const h = this.holes[i], u = h.mesh.material.uniforms; h.age += dt; const fly = Math.min(1, h.age / .45), t = h.age - .45, open = smooth(0, .5, t), shut = smooth(S.time, S.time - .28, t), p = h.at ||= V(); p.lerpVectors(h.from, h.pos, fly); p.y += Math.sin(fly * Math.PI) * 2.5; h.mesh.position.copy(p); h.mesh.scale.setScalar((.5 + 4.6 * open) * (.12 + .88 * shut) * (1 + .03 * Math.sin(h.age * 19))); u.t.value = h.age; u.k.value = Math.min(1, h.age * 6);
      if (fly < 1) { G.fx.glow(p, 0x8a5cff, 2, 1.4); continue; }
      if (t > S.time) { this.#drop(h.mesh); this.holes.splice(i, 1); G.world.explode(p.clone().setY(p.y - 1.5), S.radius * .62, S.dmg * h.m, h.owner, { kind: 'hole', size: 1.7, force: 1.7 }); G.fx.burst(p, 0xb58cff); G.fx.ring(p, S.radius, 0xa884ff, .6); G.gfx?.shockwave?.(p, 1.2); G.gfx?.flash?.(p, 0xb79cff, 420, .4); continue; }
      G.fx.glow(p, 0x7a4cff, 9 * open, .35 * shut); h.tick -= dt; const tick = h.tick <= 0; if (tick) h.tick += .25;
      h.puff += dt * 34 * open; while (h.puff > 1) { h.puff--; const a = rand(TAU), r = rand(5, S.radius), x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r; _a.set(x, G.world.ground(x, z) + rand(.2, 1.2), z); _b.copy(p).sub(_a).multiplyScalar(1.5); _b.x -= Math.sin(a) * 9; _b.z += Math.cos(a) * 9; G.fx.dust(_a, _b, .7); }
      for (const o of G.cars) {
        if (this.#spares(o, h.owner)) continue; _a.copy(p).sub(o.pos); const d = _a.length(); if (d > S.radius) continue; const k = (1 - d / S.radius) * open; _a.divideScalar(Math.max(d, .5)); _b.set(-_a.z, 0, _a.x).multiplyScalar(9 * k).addScaledVector(_a, d < 2.6 ? 6 : 20 + 34 * k); _b.y = Math.max(_b.y * .5, 0) + G0 * .75 * k; const v = o.body.linvel(), q = Math.exp(-2.2 * k * dt); if (!o.ghost) o.body.setLinvel({ x: v.x * q, y: v.y * q, z: v.z * q }, true); o.impulse(_b.multiplyScalar(dt), 2 * k * dt);
        if (tick && o.alive) o.damage(S.pull * .25 * h.m, h.owner, null, 'hole');
      }
      if (tick) for (const e of G.world.ents) if (e.alive && e.pos && e.pos.distanceToSquared(p) < 40) G.world.damageEnt(e, 9, h.owner);
    }
  }
  // Last rites: out of the open coffin, up through the roof, once around the car, and then after the rivals they were given. No wall and no jammer stops them, only their time does.
  #souls(dt) {
    const G = this.G, S = SPECIAL.souls, L = this.souls, M = this.ghosts, A = M.instanceMatrix.array, T = 1.45; let n = 0, k = 0;
    for (let i = this.lids.length - 1; i >= 0; i--) { const l = this.lids[i]; l.age += dt; if (l.age > 1.7 || !l.c.alive) { l.mesh.removeFromParent(); this.lids.splice(i, 1); continue; } const o = smooth(0, .28, l.age) * smooth(1.7, 1.25, l.age), p = this.#from(l.c, .05, 1.12, -.85); l.mesh.position.set(-.302, 1.062, 0); l.mesh.rotation.z = o * .56; G.fx.glow(p, GREEN, .5 + 1.5 * o, 2.6 * o); G.fx.glow(p.setY(p.y + .55), GREEN, 2.6 * o, .8 * o); }
    for (const p of L) {
      const c = p.owner, f0 = p.foe; p.age += dt; if (p.age < 0) { L[n++] = p; continue; } if (p.age > S.life) { G.fx.glow(p.pos, GREEN, 1.6, 1.2); continue; }
      if (!p.free) { // with the car
        const t = p.age / T, a = p.i / S.count * TAU + TAU * 1.1 * t * t * (3 - 2 * t), out = smooth(.05, .5, t), at = _a.copy(c.group.position).add(_b.set(Math.sin(a) * 2.9, 2.5 + .35 * Math.sin(p.i * 2.4 + t * 5), Math.cos(a) * 2.9)), from = this.#from(c, 0, 1.05 + 1.6 * smooth(0, .3, t), -.85); at.lerpVectors(from, at, out); p.vel.copy(at).sub(p.pos).divideScalar(dt); p.pos.copy(at);
        if (t >= 1 || !c.alive) { p.free = true; p.vel.clampLength(S.speed * .4, S.speed * .8); }
      } else {
        if (!f0?.alive) { let b = null, bd = S.range; for (const o of G.cars) if (!this.#spares(o, c) && o.alive) { const d = o.pos.distanceTo(p.pos); if (d < bd) { bd = d; b = o; } } p.foe = b; } const f = p.foe, sp = Math.min(S.speed, p.vel.length() + 40 * dt), dir = _a.copy(p.vel).normalize();
        if (f) { const w = this.center(f, _b), d = w.distanceTo(p.pos); if (d < (f.radius || 2) * .55 + .7) { this.#claim(p, f, dir); continue; } w.addScaledVector(f.vel, Math.min(.7, d / S.speed) * .8); w.sub(p.pos).normalize(); const s = Math.sin(p.age * 5 + p.i * 1.9) * .22 * Math.min(1, d / 14); w.x += dir.z * s; w.z -= dir.x * s; w.y += .10 * Math.min(1, d / 10); w.normalize(); const ang = Math.acos(clamp(dir.dot(w), -1, 1)); if (ang > 3) w.x += .2; dir.lerp(w, Math.min(1, S.turn * dt / Math.max(ang, 1e-3))).normalize(); } else dir.y += .5 * dt;
        p.vel.copy(dir).multiplyScalar(sp); p.pos.addScaledVector(p.vel, dt); p.pos.y = Math.max(p.pos.y, G.world.ground(p.pos.x, p.pos.z) + .9);
      }
      L[n++] = p; const pow = smooth(0, .3, p.age) * smooth(S.life, S.life - .5, p.age), l = p.vel.length(); _b.copy(p.vel).divideScalar(Math.max(l, .1)); p.up.lerp(_c.set(0, 1, 0).addScaledVector(_b, l / S.speed * 1.35).normalize(), 1 - Math.exp(-9 * dt)).normalize(); G.fx.ribbon(p, _c.copy(p.pos).addScaledVector(p.up, -.35), GREEN, .30 * pow, .42); G.fx.glow(p.pos, GREEN, 1.9, .55 * pow); if (k < 40) A.set([p.up.x, p.up.y, p.up.z, 0, _b.x, _b.y, _b.z, 0, .98 + .1 * (p.i % 3), pow, p.i * .19 + .1, 0, p.pos.x, p.pos.y, p.pos.z, 1], k++ * 16);
    }
    L.length = n; if (k) { if (!M.parent) G.scene.add(M); M.count = k; M.instanceMatrix.needsUpdate = true; M.material.uniforms.t.value = G.time; } else if (M.parent) G.scene.remove(M);
  }
  #claim(p, o, dir) { const G = this.G, at = p.pos.clone(); o.damage(SPECIAL.souls.dmg * p.m, p.owner, at, 'souls'); o.impulse(_c.copy(dir).multiplyScalar(2.4).setY(1.7), rand(-.6, .6)); G.fx.burst(at, GREEN); G.fx.ring(o.pos, 4, GREEN, .4); G.gfx?.flash?.(at, GREEN, 160, .3); for (let i = 0; i < 3; i++) G.fx.smoke(at, _b.copy(dir).multiplyScalar(3), { size: 1.3, life: .8, color: 0x3fae6a, alpha: .32, rise: 1.6 }); G.audio.play('soul', at); }
  // Gas bottles roll and jump until something is near or the fuse is out.
  #tumble(p, dt) {
    const G = this.G; p.vel.y -= p.grav * dt; const sp = p.vel.length() || 1e-4, h = G.world.ray(p.pos, _a.copy(p.vel).divideScalar(sp), sp * dt + .22, { ignore: p.owner, cars: true }); let n = null;
    if (h?.car && p.age > .12) return this.#boom(p, h.point.clone(), h); if (h && !h.car) { n = h.normal; p.pos.copy(h.point).addScaledVector(n, .24); } else p.pos.addScaledVector(p.vel, dt); const gy = G.world.ground(p.pos.x, p.pos.z) + .2; if (p.pos.y < gy) { p.pos.y = gy; n ||= UP; }
    if (n) { const d = p.vel.dot(n); if (d < 0) { p.vel.addScaledVector(n, -(1 + (d < -1.6 ? p.bounce : 0)) * d); p.vel.x *= .88; p.vel.z *= .88; p.w *= .8; if (d < -2.5) { G.audio.play('metal', p.pos, clamp(-d * .07, .2, .8), rand(1.2, 1.7)); G.fx.spark(p.pos, n, 5); } } }
    p.q.premultiply(_q.setFromAxisAngle(p.ax, p.w * dt)).normalize(); if (p.age > p.life) return this.#boom(p, p.pos.clone(), null); if (p.age > .4) for (const o of G.cars) if (!this.#spares(o, p.owner) && o.alive && o.pos.distanceTo(p.pos) < (o.radius || 2) + .5) return this.#boom(p, p.pos.clone(), null);
    if (p.age > p.life - 1 && (p.age * 9) % 1 < .4) G.fx.glow(p.pos, 0xff4a1a, .9, 1.4); if ((p.trail -= dt) <= 0) { p.trail += .05; G.fx.trail(p.pos, 0xd8d2c4, .22); }
  }
  // Lightning: the coil calls it down on the locked rival, and from there it jumps to the cars around.
  #arc(c, S, m) {
    const G = this.G, hit = new Set([c]), vict = [], coil = this.#coil(c), lead = .13; let from = c, dmg = S.dmg;
    for (let j = 0; j <= S.jumps; j++) { let b = null, bd = j ? 24 : S.range; if (!j && c.target && c.target.pos.distanceTo(c.pos) < S.range) b = c.target; else for (const o of G.cars) { if (hit.has(o) || !o.alive || G.ally(o, c)) continue; const d = o.pos.distanceTo(from.pos); if (d < bd) { bd = d; b = o; } } if (!b) break; hit.add(b); vict.push([b, dmg]); dmg *= S.keep; from = b; }
    G.audio.play('arc', c.pos); G.fx.glow(coil, 0x9cc8ff, 3, 3); for (let i = 0; i < 5; i++) this.#after(i * .03, () => { const p = this.#coil(c); G.fx.lightning(p, V(rand(-1.3, 1.3), rand(-.7, 1.2), rand(-1.3, 1.3)).add(p), { life: .1, width: .16, branches: 1, n: 8, vel: c.vel }); });
    const first = vict[0]?.[0], ent = first ? null : (G.world.ents || []).filter(o => o.alive && o.pos && o.pos.distanceTo(c.pos) < S.range * .7).sort((p, q) => p.pos.distanceToSquared(c.pos) - q.pos.distanceToSquared(c.pos))[0];
    const end = first ? this.center(first, V()).addScaledVector(first.vel, lead) : ent ? ent.pos.clone() : c.pos.clone().addScaledVector(c.fwd, 20); if (!first && !ent) end.y = G.world.ground(end.x, end.z);
    if (G.world.ray(_a.copy(end).setY(end.y + 2), UP, 45, { cars: false })) this.#after(lead, () => G.fx.lightning(this.#coil(c), end, { life: .3, width: .8, branches: 5, power: 1.3 })); // under a roof it comes straight from the coil
    else G.fx.lightning(V(rand(-20, 20), 82, rand(-20, 20)).add(end), end, { sky: lead, life: .85, width: 1.25, branches: 7, power: 1.5, amp: .085 });
    this.#after(lead, () => { const p = first ? this.center(first, V()) : end; G.fx.strike(p); G.audio.play('thunder', p); G.shake?.(p, .8); if (ent) G.world.damageEnt(ent, S.dmg * m, c); });
    vict.forEach(([o, d], i) => this.#after(lead + i * .10, () => { if (!o.alive) return; const p = this.center(o, V()); o.shock = 1.5; o.damage(d * m, c, p, 'arc'); o.impulse(V(rand(-1, 1), 3.4, rand(-1, 1)).addScaledVector(o.fwd, -o.speed * .35), rand(-1.6, 1.6)); if (i) { G.fx.spark(p, UP, 16); G.fx.ring(o.pos, 5, 0x8fc4ff, .35); G.gfx?.flash?.(p, 0x9cc8ff, 260, .25); } }));
    if (vict.length > 1) for (let k = 0; k < 8; k++) this.#after(lead + .08 + k * .06, () => { let a = null; vict.forEach(([o], i) => { const b = this.center(o, V()); if (i && k >= i - 1) G.fx.lightning(a, b, { life: .085, width: .55, branches: 3, amp: .16 }); a = b; }); });
  }
  #coil(c) { const r = this.rigs.get(c); return r && r.shown === 'arc' ? r.head.localToWorld(V(0, .84, 0)) : (c.muzzle('roof', V()) || c.pos.clone()); }
  #strike(c, S, m) {
    const G = this.G, t = c.target, at = t ? t.pos.clone().addScaledVector(t.vel, 1.7) : c.pos.clone().addScaledVector(c.fwd, 46), R = PHYS.arenaRadius; const l = Math.hypot(at.x, at.z); if (l > R) at.multiplyScalar(R / l); at.y = G.world.ground(at.x, at.z);
    let d = V(at.x - c.pos.x, 0, at.z - c.pos.z); if (t && Math.hypot(t.vel.x, t.vel.z) > 9) d.set(t.vel.x, 0, t.vel.z); if (d.lengthSq() < 1) d.copy(c.fwd).setY(0); d.normalize(); if (d.dot(_a.copy(at).sub(c.pos)) < 0) d.negate(); this.#same(at); this.#same(d).normalize();
    const mesh = this.#jetMesh(); G.scene.add(mesh); G.gfx?.dynCasters?.add(mesh);
    const drops = []; for (let i = 0; i < S.count; i++) { const off = (i - (S.count - 1) / 2) * 7, p = at.clone().addScaledVector(d, off).addScaledVector(V(d.z, 0, -d.x), (i % 2 ? 1 : -1) * 1.6); p.y = G.world.ground(p.x, p.z); drops.push({ p, s: off, done: false }); }
    this.jets.push({ key: this.now?.key || 0, mesh, at, d, s: -245, h: at.y + 36, c, m, S, drops, snd: false }); this.#mark(at, S.radius * 1.4, 2.1); G.audio.play('lock', c.pos, .8, .7);
  }
  #jetMesh() { const m = new THREE.Mesh(this.geo('jet')[coarsest(this.err, .02)], this.mat); m.castShadow = true; m.frustumCulled = false; return m; }
  #dropJet(j) { this.G.scene.remove(j.mesh); this.G.gfx?.dynCasters?.delete(j.mesh); }
  #jets(dt) {
    const G = this.G, v = 118, T = 1.15;
    for (let i = this.jets.length - 1; i >= 0; i--) {
      const j = this.jets[i]; j.s += v * dt; const climb = j.s > 40 ? ((j.s - 40) / 200) ** 2 * 60 : 0; j.mesh.position.copy(j.at).addScaledVector(j.d, j.s).setY(j.h + climb + Math.sin(j.s * .02)); j.mesh.quaternion.setFromUnitVectors(Z, _a.copy(j.d).setY(climb ? (j.s - 40) / 340 : 0).normalize()).multiply(_q.setFromAxisAngle(Z, Math.sin(j.s * .015) * .25 + (j.s > 60 ? (j.s - 60) * .006 : 0)));
      if (!j.snd && j.s > -170) { j.snd = true; G.audio.play('jet', j.at); }
      for (const e of [-.45, .45]) { _a.set(e, 0, -8.6); j.mesh.localToWorld(_a); G.fx.glow(_a, 0xff9a48, 2.4, 2.2); }
      for (const [i, b] of j.drops.entries()) if (!b.done && j.s > b.s - v * T * .42) { b.done = true; const p = j.mesh.position.clone(); p.y -= 1; const vel = b.p.clone().sub(p).divideScalar(T); vel.y += G0 * T / 2; this.#add('bomb', { key: j.key && j.key + i, owner: j.c, pos: p, vel, grav: G0, life: 3.5, dmg: j.S.dmg * j.m, radius: j.S.radius, raw: true }); G.audio.play('bomb', b.p, .5, rand(.9, 1.1)); }
      if (j.s > 420) { this.#dropJet(j); this.jets.splice(i, 1); }
    }
  }
  #twisters(dt) {
    const G = this.G, S = SPECIAL.twister;
    for (let i = this.twisters.length - 1; i >= 0; i--) {
      const w = this.twisters[i]; w.age += dt; const live = w.age < w.life, pow = Math.min(1, w.age / .6, (w.life + .8 - w.age) / .8);
      G.audio.loop('twister' + w.id, 'twister', live, w.pos); if (w.age > w.life + .8) { this.twisters.splice(i, 1); continue; }
      if (!w.target?.alive || w.target === w.owner) { let b = null, bd = 90; for (const o of G.cars) if (o !== w.owner && o.alive && !G.ally(o, w.owner)) { const d = o.pos.distanceTo(w.pos); if (d < bd) { bd = d; b = o; } } w.target = b; }
      if (w.target) { _a.copy(w.target.pos).sub(w.pos).setY(0); const d = _a.length(); if (d > .1) { _a.multiplyScalar(S.speed / d); w.vel.lerp(_a, 1 - Math.exp(-1.7 * dt)); } }
      w.vel.x += Math.sin(w.age * 3.1) * 7 * dt; w.vel.z += Math.cos(w.age * 2.3) * 7 * dt; w.pos.addScaledVector(w.vel, dt); w.pos.y = G.world.ground(w.pos.x, w.pos.z); G.fx.twister(w.pos, S.radius, pow);
      if (!live) continue; w.tick -= dt; const tick = w.tick <= 0; if (tick) w.tick += .2;
      for (const o of G.cars) {
        if (this.#spares(o, w.owner) || !o.alive) continue; _a.copy(o.pos).sub(w.pos); const h = _a.y; _a.y = 0; const d = _a.length(); if (d > S.radius * 1.25 || h > 16) continue; const k = 1 - d / (S.radius * 1.25); if (d > .01) _a.divideScalar(d); else _a.set(1, 0, 0);
        // pull in, swirl, lift; the lift alone beats gravity near the core
        _b.set(-_a.z, 0, _a.x).multiplyScalar(26 * k).addScaledVector(_a, -13 * k); _b.y = (h < 7 ? G0 * 1.55 : G0 * .55) * Math.min(1, k * 1.8); o.impulse(_b.multiplyScalar(dt), 2.4 * k * dt);
        if (tick) o.damage(S.dmg * .2 * this.#mul(w.owner), w.owner, null, 'twister');
        const last = w.hits.get(o) ?? -9; if (k > .45 && w.age - last > 2.2) { w.hits.set(o, w.age); o.impulse(_c.set(-_a.z * 6, 9.5, _a.x * 6), rand(-3, 3)); G.audio.play('metal', o.pos, .7, .8); G.fx.dust(o.pos, UP, 2); }
      }
      if (tick && G.world.ents) for (const e of G.world.ents) if (e.alive && e.pos && e.pos.distanceToSquared(w.pos) < S.radius * S.radius * .6) G.world.damageEnt(e, 7, w.owner);
    }
  }
  #burn(c, s, S) { s.fuel = S; s.flame = S.time; s.show = 'flame'; s.showT = S.time + .4; s.tick = 0; this.G.audio.play('flame', c.pos); }
  #flame(c, s, dt) {
    const G = this.G, S = s.fuel, p = this.#safe(c), d = this.#aim(c, s, p, .6, 0, V()); s.flame -= dt; s.showT = Math.max(s.showT, .4); if (s.fd) s.fd.lerp(d, 1 - Math.exp(-9 * dt)).normalize(); else s.fd = d.clone(); const f = s.fd; f.y = clamp(f.y, -.3, .35); f.normalize();
    const h = G.world.ray(p, f, S.range, { ignore: c, cars: false }), R = h ? Math.max(1.5, h.dist) : S.range; G.fx.flame(p, f, R); G.audio.loop('flame' + (c.id % 12), 'flame', true, p); s.kick = .5;
    s.tick -= dt; if (s.tick <= 0) { s.tick += .1; const inCone = q => { _b.copy(q).sub(p); const l = _b.length(); return l < R + 2.5 && (l < 3 || Math.acos(clamp(_b.dot(f) / l, -1, 1)) < S.cone + 1.2 / l); };
      for (const o of G.cars) if (!this.#spares(o, c) && o.alive && inCone(this.center(o, _c)) && G.world.los(p, _c)) { o.damage(S.dmg * .1 * this.#mul(c), c, _c.clone(), 'flame'); G.fx.fire(_c, o.vel, 1.1); }
      if (G.world.ents) for (const e of G.world.ents) if (e.alive && e.pos && inCone(e.pos)) G.world.damageEnt(e, 3, c); }
    if (s.flame <= 0) this.#stopFlame(c, s);
  }
  #stopFlame(c, s) { if (s.flame || s.fd) { s.flame = 0; s.fd = null; this.G.audio.loop('flame' + (c.id % 12), 'flame', false, c.pos); } }
  #beamMesh(col) { const m = new THREE.Mesh(this.beamGeo, new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(4), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide, forceSinglePass: true })); m.frustumCulled = false; m.renderOrder = 950; this.G.scene.add(m); return m; }
  #beams(dt) {
    const G = this.G;
    for (let i = this.beams.length - 1; i >= 0; i--) {
      const b = this.beams[i], c = b.c, S = b.S; b.t -= dt; if (b.t <= 0 || !c.alive) { G.scene.remove(b.mesh); b.mesh.material.dispose(); this.beams.splice(i, 1); continue; }
      const p = this.#safe(c), d = this.#aim(c, b.s, p, .62, 0, V()), h = G.world.ray(p, d, S.range, { ignore: c, cars: true }), L = Math.max(.1, h ? h.dist : S.range), e = p.clone().addScaledVector(d, L), k = Math.min(1, b.t / .2);
      b.mesh.position.copy(p); b.mesh.quaternion.setFromUnitVectors(Z, d); const r = (.08 + .05 * Math.sin(b.t * 90)) * k + .01; b.mesh.scale.set(r, r, L); G.fx.glow(p, 0x9fe4ff, 1.6, 2 * k); G.fx.glow(e, 0x9fe4ff, 3, 2.5 * k); if (Math.random() < .6) G.fx.frost(_a.copy(p).addScaledVector(d, rand(L)), .5);
      if (!b.hit) { const v = h?.car && !this.#spares(h.car, c) ? h.car : (c.target && this.center(c.target, _b).distanceTo(e) < 3.5 ? c.target : null); if (v || b.t < .1) { b.hit = true; G.fx.frost(e, v ? 3 : 2); if (v) { if (!(v.shield > 0)) v.freeze(S.time); v.damage(S.dmg * b.m, c, e, 'freeze'); G.fx.ring(v.pos, 6, 0x9fe4ff, .5); G.audio.play('freeze', e, .7, 1.3); } for (const o of G.cars) if (!this.#spares(o, c) && o !== v && o.alive && !(o.shield > 0) && o.pos.distanceTo(e) < 6) { o.freeze(S.time * .5); G.fx.frost(o.pos, 1.5); } if (h?.ent) G.world.damageEnt(h.ent, S.dmg, c); } }
    }
  }

  // ---- projectiles ----
  #projectiles(dt) {
    const G = this.G, L = this.projectiles;
    for (const p of L) {
      if (p.dead) continue; p.age += dt; if (p.type === 'mine') { this.#mine(p, dt); continue; }
      if (p.bounce) { this.#tumble(p, dt); continue; }
      if (p.turn) this.#guide(p, dt); if (p.grav) p.vel.y -= p.grav * dt; const sp = p.vel.length() || 1e-4, dir = _a.copy(p.vel).divideScalar(sp), step = sp * dt, h = G.world.ray(p.pos, dir, step + .12, { ignore: p.owner, cars: true });
      if (h) { if (p.type === 'quill') this.#prick(p, h); else this.#boom(p, h.point.clone().addScaledVector(h.normal, .15), h); continue; }
      p.pos.addScaledVector(p.vel, dt); const gy = G.world.ground(p.pos.x, p.pos.z); if (p.pos.y < gy + .05) { if (p.type === 'quill') { G.fx.dust(p.pos, UP, .3); p.dead = true; } else this.#boom(p, p.pos.clone().setY(gy + .15), null); continue; }
      if (p.age > p.life || Math.abs(p.pos.x) > 420 || Math.abs(p.pos.z) > 420) { if (p.type === 'quill') p.dead = true; else if (p.type === 'bee' || p.type === 'rocket') { G.fx.spark(p.pos, UP, 8); p.dead = true; } else this.#boom(p, p.pos.clone(), null); continue; }
      p.q.setFromUnitVectors(Z, dir.copy(p.vel).normalize()); p.roll += dt * (p.type === 'rocket' ? 14 : 3); p.q.multiply(_q.setFromAxisAngle(Z, p.roll));
      p.trail -= dt; const tr = p.trail <= 0; if (tr) p.trail += p.type === 'bee' ? .035 : .02; _b.copy(p.pos).addScaledVector(dir, -.45);
      if (p.type === 'homing') { if (tr) G.fx.trail(_b, 0xe0d2bf, .55); G.fx.ribbon(p, _b, 0xff8a2a, .30, .30); G.fx.glow(_b, 0xffa04a, 1.3, 2.2); } else if (p.type === 'rocket' || p.type === 'rain') { if (tr) G.fx.trail(_b, 0xc9bba6, .36); G.fx.ribbon(p, _b, p.type === 'rain' ? 0xff4a1e : 0xffa030, .20, .22); G.fx.glow(_b, 0xff8a3a, .8, 1.8); }
      else if (p.type === 'cannon') { if (tr) G.fx.trail(_b, 0xd9cdb8, .5); G.fx.ribbon(p, _b, 0xffb45a, .42, .26); G.fx.glow(_b, 0xffa850, 1.9, 2.4); }
      else if (p.type === 'bee') { if (tr) G.fx.trail(_b, 0xf2c65a, .2); G.fx.ribbon(p, _b, 0xffc23a, .10, .30); G.fx.glow(_b, 0xffc83a, .5, 1.5); } else if (p.type === 'mortar') { G.fx.ribbon(p, p.pos, VIOLET, 1.0, 1.25); G.fx.glow(p.pos, 0xd27aff, 2.6, 2.2); G.fx.glow(p.pos, 0xffffff, .8, 3); }
    }
    let n = 0; for (const p of L) if (!p.dead) L[n++] = p; L.length = n;
  }
  #guide(p, dt) {
    const G = this.G; if (p.target?.boost.jam > 0) { p.target = null; p.lost = rand(TAU); G.fx.spark(p.pos, UP, 4); } const t = p.target?.alive ? p.target : null; let sp = p.vel.length(); sp = Math.min(p.top, sp + 45 * dt); const dir = _a.copy(p.vel).normalize();
    if (t) {
      const want = this.center(t, _b), d = want.distanceTo(p.pos); want.addScaledVector(t.vel, Math.min(.8, d / p.top) * .85).sub(p.pos).normalize();
      if (p.type === 'bee') { want.x += Math.sin(p.age * 9 + p.wob) * .28; want.y += Math.cos(p.age * 7 + p.wob) * .16; want.normalize(); }
      if (d > 14) { const lift = 1.7 - (p.pos.y - G.world.ground(p.pos.x + dir.x * sp * .35, p.pos.z + dir.z * sp * .35)); if (lift > 0) { want.y += lift * .45; want.normalize(); } }
      const ang = Math.acos(clamp(dir.dot(want), -1, 1)); if (ang > 1e-4) { const k = Math.min(1, p.turn * dt * (p.age < .15 ? .3 : 1) / ang); if (ang > 3.1) want.add(_c.set(dir.z, .2, -dir.x)).normalize(); dir.lerp(want, k).normalize(); }
      if (p.age > 1.2 && dir.dot(want) < -.2 && d > 25) p.target = null; // overshot: it flies on straight
    } else if (p.lost !== undefined) { dir.x += Math.sin(p.age * 8 + p.lost) * 2.6 * dt; dir.y += (.35 + Math.cos(p.age * 6 + p.lost)) * 1.6 * dt; dir.z += Math.cos(p.age * 7 + p.lost * 2) * 2.6 * dt; dir.normalize(); // jammed: it staggers off
    } else if (p.type === 'bee') { let bd = 45; for (const o of G.cars) if (o !== p.owner && o.alive && !(o.boost.jam > 0) && !G.ally(o, p.owner)) { const d = o.pos.distanceTo(p.pos); if (d < bd) { bd = d; p.target = o; } } dir.y -= .25 * dt; dir.normalize(); }
    p.vel.copy(dir).multiplyScalar(sp);
  }
  #mine(p, dt) {
    const G = this.G; if (p.y0 > 0) { p.fall = (p.fall || 0) + G0 * dt; p.y0 = Math.max(0, p.y0 - p.fall * dt); }
    let near = 1e9; for (const o of G.cars) { if (!o.alive || (o === p.owner && p.age < 3) || G.ally(o, p.owner)) continue; const d = o.pos.distanceTo(p.pos) - (o.radius || 2) * .55; if (d < near) near = d; }
    const armed = p.age > .8; if (armed && near < 2.1 && !G.net?.guest) { p.dead = true; this.#boom(p, p.pos.clone().setY(p.pos.y + .3), null); return; } if (p.age > p.life) { p.dead = true; G.fx.spark(p.pos, UP, 6); return; }
    const f = !armed ? 9 : near < 14 ? 6 : 1.4, on = (p.age * f) % 1 < .28; if (on) { _b.copy(p.pos).addScaledVector(p.n, .3 + p.y0); G.fx.glow(_b, armed ? 0xff2a14 : 0xffb02a, near < 14 ? 1.5 : .9, 1.8); } if (on && !p.on && near < 14 && armed) G.audio.play('beep', p.pos, .5, 1.3); p.on = on;
  }
  #prick(p, h) { p.dead = true; const G = this.G; if (h.car) { if (!G.ally(h.car, p.owner)) { h.car.damage(p.dmg * this.#mul(p.owner), p.owner, h.point, 'quills'); h.car.impulse(_c.copy(p.vel).normalize().multiplyScalar(1.1).setY(.9), .4); } G.audio.play('impact', h.point, .7, rand(.8, 1.1)); } else if (h.ent) G.world.damageEnt(h.ent, p.dmg * 1.5, p.owner); G.fx.spark(h.point, h.normal, 6); }
  #boom(p, at, h) {
    if (p.dead && p.type !== 'mine') return; p.dead = true; this.G.net?.boom(p, at); const G = this.G, m = p.raw ? 1 : this.#mul(p.owner), car = h?.car, big = p.type === 'mortar' || p.type === 'bomb' || p.type === 'mine';
    let dmg = p.dmg * m; if (car && !big && !G.ally(car, p.owner)) { car.damage(dmg * .6, p.owner, at.clone(), p.type === 'bee' ? 'swarm' : p.type); dmg *= .4; const [f, u] = { homing: [2.4, 2.2], cannon: [8, 3.6] }[p.type] || [.8, .5]; car.impulse(_c.copy(p.vel).normalize().multiplyScalar(f).setY(u), rand(-.7, .7)); }
    if (h?.ent) G.world.damageEnt(h.ent, p.dmg * .8, p.owner);
    const size = { homing: 1, cannon: 1.35, rocket: .6, bee: .38, mortar: 1.5, mine: 1.25, bomb: 1.45, gas: 1.15, rain: .72 }[p.type]; G.world.explode(at, p.radius, dmg, p.owner, { kind: p.type === 'bee' ? 'swarm' : p.type, force: { homing: 1, cannon: 1.2, rocket: .5, bee: .3, mortar: 1.5, mine: 1.7, bomb: 1.5, gas: 1.3, rain: .7 }[p.type], size, tint: p.type === 'mortar' ? VIOLET : undefined });
    if (big || p.type === 'cannon') { const d = G.near(at); if (d < 60) G.gfx.shockwave(at, 1 - d / 75); }
  }

  // ---- landing markers ----
  #mark(at, r, t) {
    let m = this.markers.find(o => !o.on); const G = this.G, n = this.ringN;
    if (!m) { if (this.markers.length > 11) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * 4 * 3), 3)); const idx = []; for (let b = 0; b < 2; b++) for (let i = 0; i < n; i++) { if (b === 0 && i % 5 === 4) continue; const o = b * (n + 1) * 2 + i * 2; idx.push(o, o + 2, o + 1, o + 1, o + 2, o + 3); } g.setIndex(idx); const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xff3a14).multiplyScalar(2.4), transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, blending: THREE.AdditiveBlending, fog: false })); mesh.frustumCulled = false; mesh.renderOrder = 940; G.scene.add(mesh); m = { mesh, on: false }; this.markers.push(m); }
    m.on = true; m.t = m.T = Math.max(.2, t); m.at = at.clone(); m.r = r; m.mesh.visible = true; this.#ring(m, 0, r, .22); this.#ring(m, 1, r * .95, .14);
  }
  #ring(m, b, r, w) { const p = m.mesh.geometry.attributes.position, n = this.ringN, G = this.G; for (let i = 0; i <= n; i++) { const a = i / n * TAU, c = Math.cos(a), s = Math.sin(a), o = b * (n + 1) * 2 + i * 2; for (let e = 0; e < 2; e++) { const q = r + e * w, x = m.at.x + c * q, z = m.at.z + s * q; p.setXYZ(o + e, x, Math.max(G.world.ground(x, z), m.at.y - 1.5) + .14, z); } } p.needsUpdate = true; }
  #markers(dt) { for (const m of this.markers) { if (!m.on) continue; m.t -= dt; if (m.t <= -.05) { m.on = false; m.mesh.visible = false; continue; } const k = clamp(m.t / m.T, 0, 1); this.#ring(m, 1, m.r * (.12 + .83 * k), .14); m.mesh.material.opacity = .45 + .55 * Math.abs(Math.sin(m.t * (6 + 10 * (1 - k)))); } }

  // ---- drawing ----
  #draw() {
    const n = this.cnt ||= {}; for (const k in this.inst) n[k] = 0;
    for (const p of this.projectiles) { const l = p.look || p.type, m = this.inst[l]; if (!m || p.dead || n[l] >= m.instanceMatrix.count) continue; _b.copy(p.pos); if (p.type === 'mine') _b.addScaledVector(UP, p.y0); m.setMatrixAt(n[l]++, _m.compose(_b, p.q, _s.setScalar(p.type === 'bomb' ? 1.25 : p.type === 'bee' ? 1.5 : p.type === 'mortar' || p.type === 'cannon' ? 1.4 : 1.15))); }
    for (const p of this.spikes) { const u = Math.min(1, p.t / .13), k = u * (1.35 - .35 * u) * (1 - smooth(p.life - .4, p.life, p.t)); if (k > .01) this.inst.ice.setMatrixAt(n.ice++, _m.compose(_b.copy(p.p).addScaledVector(UP, -.12), p.q, _s.set(p.w * (.6 + .4 * k), p.h * k, p.w * (.6 + .4 * k)))); }
    for (const k in n) { const m = this.inst[k]; if (m.count || n[k]) { m.count = n[k]; m.instanceMatrix.needsUpdate = true; } m.visible = n[k] > 0; }
  }
  #rig(c, s, dt) {
    let r = this.rigs.get(c);
    if (!r) {
      r = this.free.pop(); if (!r) { const N = () => new THREE.Object3D(), item = new Mover(1.1, this.err); r = { item, gat: N(), bar: N(), base: N(), head: N() }; r.gat.add(r.bar); r.bar.position.set(0, .02, .15); r.head.rotation.order = 'YXZ'; r.parts = ['gat', 'bar', 'base', 'head'].map(k => [r[k], this.guns.add(this.geo(k === 'head' ? 'head_homing' : k), item)]); }
      c.gunMount.add(r.gat); c.roofMount.add(r.base, r.head); r.shown = 'homing'; r.pop = 1; r.parts[3][1].kind = this.guns.kinds.get(this.geo('head_homing')); this.rigs.set(c, r);
    }
    const G = this.G; r.item.on = c.alive;
    s.showT -= dt; const want = s.showT > 0 && s.show ? s.show : c.w.cur; if (want !== r.shown && HEADS[want]) { r.shown = want; r.parts[3][1].kind = this.guns.kinds.get(this.geo('head_' + want)); r.pop = 0; }
    r.pop = Math.min(1, r.pop + dt * 5); const H = HEADS[r.shown], e = 1 - (1 - r.pop) ** 3, sc = .25 + .75 * e; r.head.scale.setScalar(sc);
    r.bar.rotation.z += s.spin * 34 * dt; r.gat.position.z = c.input.gun && s.spin > .3 && !c.w.hot && c.alive ? rand(-.025, .01) : 0;
    let yaw = 0, pitch = r.shown === 'mortar' ? .75 : .06; const t = c.target;
    if (H.fixed) { yaw = pitch = 0; } else if (t && c.roofMount) { _a.setFromMatrixPosition(c.roofMount.matrixWorld); _q2.setFromRotationMatrix(c.roofMount.matrixWorld).invert(); this.center(t, _b).sub(_a).normalize().applyQuaternion(_q2); yaw = clamp(Math.atan2(_b.x, _b.z), -1.2, 1.2); if (r.shown !== 'mortar') pitch = clamp(Math.asin(clamp(_b.y, -1, 1)), -.12, .6); }
    const k = 1 - Math.exp(-10 * dt); s.yaw += (yaw - s.yaw) * k; s.pitch += (pitch - s.pitch) * k; s.kick = Math.max(0, s.kick - dt * 4.5); r.head.rotation.set(-s.pitch, s.yaw, 0);
    const kb = H.kick * s.kick * s.kick; r.head.position.set(-Math.sin(s.yaw) * Math.cos(s.pitch) * kb, H.y - Math.sin(s.pitch) * kb, -Math.cos(s.yaw) * Math.cos(s.pitch) * kb);
    c.group.done = false; c.group.updateMatrixWorld(); c.group.done = true; r.item.sphere.center.setFromMatrixPosition(c.roofMount.matrixWorld); r.item.sphere.radius = 1.4 + c.spec.half[2]; for (const [n, p] of r.parts) this.guns.setMatrixAt(p.i, n.matrixWorld);
  }
  pass(a, b) { for (const L of [this.projectiles, this.twisters, this.holes, this.walls, this.souls]) for (const p of L) if (p.owner === a) p.owner = b; } // the mines of a wrecked player who is back in a new car know their friends
  leave(c) { if (this.rigs.has(c)) this.#unrig(c); this.st.delete(c); } // a car that is gone hands its guns to the next one
  #unrig(c) { const r = this.rigs.get(c); r.item.on = false; for (const [n] of r.parts) if (n !== r.bar) n.removeFromParent(); this.free.push(r); this.rigs.delete(c); }
}
