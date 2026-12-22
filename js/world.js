// The arena: layout, colliders, destructible things, pickups and the physics world.
import * as THREE from 'three';
import RAPIER from '../vendor/rapier.es.js';
import { Kit, pbrMaterial } from './kit.js';
import * as P from './props.js';
import * as SK from './skins.js';
import { height, runWorld, runLocal, normalAt, buildScrub, SIZE, N, RUN } from './terrain.js';
import { PHYS, RULES } from './config.js';
import { rng, rand, TAU, clamp, V3, smooth } from './util.js';

export { RAPIER };
const UP = V3(0, 1, 0), _v = V3(), _w = V3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = V3(1, 1, 1);

export function makeMaterials(tex) {
  const n = tex.noise, D = THREE.DoubleSide, m = {};
  m.vp = pbrMaterial(n); m.panel = pbrMaterial(n, { ...SK.panelTile(), side: D }); m.corr = pbrMaterial(n, { ...SK.corrTile(), side: D }, { dust: .35 }); m.wood = pbrMaterial(n, SK.woodTile());
  m.liner = pbrMaterial(n, { ...SK.airlinerSkin({}), side: D }, { dust: .5 });
  m.liner2 = pbrMaterial(n, { ...SK.airlinerSkin({ seed: 11, stripe: '#1f5b63', stripe2: '#e0b04a', name: 'SƏRAB AERO', burnt: .9, base: [180, 180, 176] }), side: D }, { dust: .55 });
  m.mil = pbrMaterial(n, { ...SK.militarySkin({}), side: D }, { dust: .5 }); const mp = SK.militarySkin({ seed: 14, W: 1024, H: 512, mark: '' }); for (const t of Object.values(mp)) t.wrapS = t.wrapT = THREE.RepeatWrapping; m.milp = pbrMaterial(n, { ...mp, side: D });
  m.sign = pbrMaterial(n, { map: SK.signAtlas(), side: D }, { dust: .15 });
  return m;
}
const charOf = new Map();
export function charred(mat) { let c = charOf.get(mat); if (!c) { c = mat.clone(); c.onBeforeCompile = mat.onBeforeCompile; const u = {}; for (const k in mat.userData.u) u[k] = { value: mat.userData.u[k].value }; u.uDmg.value = 1; u.uGlow.value = 0; c.userData = { u }; const self = c; c.onBeforeCompile = s => { mat.onBeforeCompile(s); Object.assign(s.uniforms, self.userData.u); }; c.customProgramCacheKey = mat.customProgramCacheKey; charOf.set(mat, c); } return c; }

export class World {
  constructor(G) { this.G = G; this.ents = []; this.obstacles = []; this.pickups = []; this.handles = new Map(); this.queue = []; this.anim = []; this.falling = []; this.contacts = []; }

  async build(tick) {
    const G = this.G, g = G.gfx; this.mats = G.mats;
    this.phys = new RAPIER.World({ x: 0, y: -PHYS.gravity, z: 0 }); this.phys.timestep = PHYS.step; this.events = new RAPIER.EventQueue(true);
    const h = G.terrain.h, n = N + 1, H = new Float32Array(n * n); for (let iz = 0; iz < n; iz++) for (let ix = 0; ix < n; ix++) H[iz + ix * n] = h[iz * n + ix];
    this.phys.createCollider(RAPIER.ColliderDesc.heightfield(N, N, H, { x: SIZE, y: 1, z: SIZE }).setFriction(0.5));
    await tick(.2);
    this.#statics(); await tick(.5); this.#destructibles(); await tick(.7); this.#pickups(); await tick(.8);
    const scrub = buildScrub(g, G.tex.noise, (x, z) => G.terrain.isHard(x, z) || Math.abs(runLocal(x, z)[0]) < 17 || this.obstacles.some(o => o.r > 1.4 && Math.hypot(o.x - x, o.z - z) < o.r * .7)); g.scene.add(scrub); this.scrub = scrub;
    this.#stones(); await tick(.9);
    G.terrain.bakeAO(this.aoMeshes); g.dirtyStatic();
  }

  #obs(x, z, r) { this.obstacles.push({ x, z, r }); }
  #statics() {
    const k = new Kit(), R = rng(31), G = this.G, obs = (x, z, r) => this.#obs(x, z, r);
    const at = (x, z, a, f, dy = 0, tilt = 0, roll = 0) => k.at([x, height(x, z) + dy, z], [tilt, a, roll], f);
    const along = (x, z, a, l, r, n = 4) => { for (let i = 0; i < n; i++) { const t = (i / (n - 1) - .5) * l; obs(x + Math.sin(a) * t, z + Math.cos(a) * t, r); } };
    // the graveyard
    at(-96, -78, .55, () => P.airliner(k, { skin: 'liner' }), -.25, 0, .02); along(-96, -78, .55, 34, 3.6, 6); { const c = Math.cos(.55), s = Math.sin(.55); for (const d of [-1, 1]) for (const q of [6, 11]) obs(-96 + c * d * q + s * -2, -78 - s * d * q + c * -2, 3); }
    at(-168, -66, 1.2, () => P.airliner(k, { skin: 'liner2', part: 'nose', L: 38, R: 2.7 }), -.5, .03, .22); along(-160, -62, 1.2, 14, 3.6, 3);
    at(-146, -22, .3, () => P.airliner(k, { skin: 'liner2', part: 'mid', L: 40, R: 3.1, wings: [.45, 0], engines: 1, y: 2.75 }), -.2, 0, 0); for (const s of [-1, 1]) along(-146 + s * 3.3 * Math.cos(.3), -22 - s * 3.3 * Math.sin(.3), .3, 12, 1.2, 4);
    at(-112, 12, -.75, () => P.airliner(k, { skin: 'liner2', part: 'tail', L: 38, R: 2.7 }), -.3, -.05, -.12); along(-103, 2, -.75, 14, 3.6, 3);
    at(-122, 76, 1.42, () => P.bomber(k, {}), 0); along(-122, 76, 1.42, 40, 2.4, 7); for (const s of [-1, 1]) for (const q of [7, 13]) obs(-122 + 2, 76 + s * q, 2.6);
    at(-176, -138, .5, () => P.bomber(k, { wings: [1, .5], y: 2.0 }), 0, 0, .05); along(-176, -138, .5, 40, 2.6, 7);
    at(-196, 78, .12, () => P.bomber(k, { wings: [.6, 1], y: 2.0 }), -.2, 0, -.06); along(-196, 78, .12, 40, 2.6, 7);
    at(-66, 8, -.7, () => P.chopper(k, {})); along(-66, 8, -.7, 13, 2.6, 3); at(-56, 62, 2.5, () => P.chopper(k, { blades: true }), -.3, 0, .16); along(-56, 62, 2.5, 13, 2.6, 3); at(28, 84, 1.1, () => P.chopper(k, { L: 16 }), 0); along(28, 84, 1.1, 13, 2.6, 3); at(-70, -150, .2, () => P.chopper(k, {}), -.35, .02, -.2); along(-70, -150, .2, 13, 2.6, 3);
    // loose wings used as ramps, and scrap
    at(-52, -44, .4, () => P.wing(k, { root: 6, tip: 3, span: 13, sweep: 3, r: [0, 0, .20], p: [-5, .1, 0], col: true })); at(14, -128, 2.2, () => P.wing(k, { root: 7, tip: 4, span: 13, sweep: 2, r: [0, 0, .24], p: [-6, .1, 0], mat: 'milp', c: 0xffffff }));
    for (const [x, z, a] of [[-84, -28, 1], [-140, 24, 2.4], [-182, 10, .3], [-36, -168, 1.2], [60, -140, 2]]) at(x, z, a, () => { k.box(3.2, .3, 2.2, { p: [0, .4, 0], r: [.2, 0, .1], mat: 'panel', uv: 'box', us: 4, c: 0xcfd0cc, R: 1, M: 1 }); k.box(2.4, .2, 1.6, { p: [1, .75, .4], r: [-.3, .6, .2], mat: 'milp', uv: 'box', us: 4, c: 0xffffff, R: 1, M: 1 }); k.lathe([[.5, -1.2], [.75, -.8], [.8, .4], [.6, 1.2], [.55, 1.2]], { p: [-1.6, .7, .8], r: [Math.PI / 2, 0, .4], c: 0x8b8c88, R: .5, M: .7 }); k.tube([[-1, .2, -1], [.4, 1.5, -.4], [1.8, .3, .8]], .05, { c: 0x6b3a20 }); k.add(new THREE.BoxGeometry(3.4, 1, 2.6), { p: [0, .4, 0], mat: null, col: true }); obs(x, z, 2.6); });
    // hangars, tower, station, oil field
    at(151, -52, Math.PI / 2, () => P.hangar(k, { label: 4 })); at(151, 4, Math.PI / 2, () => P.hangar(k, { label: 5 }));
    for (const z of [-52, 4]) for (const s of [-1, 1]) { along(151, z + s * 15, Math.PI / 2, 32, 1.6, 7); for (const e of [-1, 1]) obs(151 + e * 17, z + s * 12.6, 2.2); }
    at(78, 62, 0, () => P.tower(k)); obs(78, 62, 5.4); along(69, 62, Math.PI / 2, 10, 4.6, 3);
    at(122, 142, 0, () => P.gasStation(k)); along(122, 128, Math.PI / 2, 16, 5, 4); for (const x of [116.5, 127.5]) for (const z of [139.6, 144.4]) obs(x, z, .8); obs(118.4, 142, 1.8); obs(125.6, 142, 1.8); for (const s of [-1, 1]) obs(137 + s * 1.5, 151 + s * .8, .8);
    this.jacks = []; for (const [x, z, a] of [[112, -168, .4], [132, -176, .2], [112, -140, 1.3]]) { at(x, z, a, () => P.pumpjackBase(k)); obs(x, z, 3.8); this.jacks.push([x, z, a]); }
    k.tube([[150, .6, -140], [140, .6, -142], [126, .6, -150], [116, .6, -160], [112, .6, -165]].map(p => [p[0], height(p[0], p[2]) + .55, p[2]]), .16, { c: 0x9a4a2a, R: .6, M: .4, seg: 9, per: 8 });
    // containers
    const cc = [0x9b3a22, 0x2f6064, 0xc08a2c, 0x5b6a4a, 0x7a6a58]; [[56, 96, .1, 0, 0], [59.2, 96.4, .12, 1, 0], [57.6, 96.2, .16, 2, 1], [70, 104, 1.5, 3, 0], [84, 92, .7, 4, 0], [44, -44, 1.62, 2, 0], [44, -41, 1.55, 0, 0], [44, -42.5, 1.6, 1, 1], [168, 40, .3, 3, 0], [20, 128, .4, 4, 0]].forEach(c => { at(c[0], c[1], c[2], () => P.container(k, cc[c[3]]), c[4] * 2.72); if (!c[4]) along(c[0], c[1], c[2], 4, 2.2, 2); });
    for (const [x, z, a] of [[6, -96, .17], [-46, 96, Math.PI + .17], [-30, -8, .17], [86, -100, -1.2], [186, -20, 0], [-78, 104, .9]]) { at(x, z, a, () => P.ramp(k, {})); obs(x, z, 0.1); }
    for (let i = 0; i < 7; i++) { const a = runWorld(19, -70 + i * 3.6); at(a[0], a[1], RUN.a, () => P.barrier(k)); obs(a[0], a[1], 1.6); } for (const [x, z, a] of [[60, 34, .5], [64, 36, .5], [56, -84, 1.2], [96, 114, 1.57], [101, 114, 1.57]]) { at(x, z, a, () => P.barrier(k)); obs(x, z, 1.6); }
    for (const [x, z, a] of [[54, -60, 1.6], [54, 20, 1.6], [164, -82, -1.2], [168, 30, -1.8], [96, 158, 2.6]]) { at(x, z, a, () => P.floodMast(k)); obs(x, z, .8); this.lamps = this.lamps || []; this.lamps.push([x, z, a]); }
    for (let i = 0; i < 9; i++) { const x = R.range(60, 165), z = R() < .5 ? R.range(-84, -72) : R.range(30, 46); const n = R.int(2, 4); at(x, z, 0, () => { for (let j = 0; j < n; j++) k.at([0, .17 + j * .33, 0], [0, 0, Math.PI / 2], () => P.wheel(k, [0, 0, 0], .5, .32)); }); }
    // rocks around the bowl
    for (let i = 0; i < 54; i++) { const a = i / 54 * TAU + R() * .1, q = R.range(196, 224), c = Math.cos(a), s = Math.sin(a), d = q / Math.pow(c ** 4 + s ** 4, .25), x = c * d, z = s * d, r = R.range(2, 7.5); at(x, z, R() * 6, () => P.rock(k, r, i * 3.1, R.pick([0x8a5a3a, 0x9a6844, 0x7a4a30])), -r * .5); obs(x, z, r); }
    for (const [x, z, r] of [[-20, 196, 3], [-80, -186, 4], [186, 110, 4.4], [-188, -14, 3.6], [46, -178, 3.4], [-158, 110, 3], [90, -186, 3], [188, -96, 4]]) { at(x, z, x, () => P.rock(k, r, x), -r * .2); obs(x, z, r); }
    const grp = k.meshes(this.mats); G.scene.add(grp); this.static = grp; this.aoMeshes = [...grp.children]; for (const m of grp.children) { m.frustumCulled = false; G.gfx.staticCasters.push(m); }
    const c = k.colliderData(); this.phys.createCollider(RAPIER.ColliderDesc.trimesh(c.v, c.idx).setFriction(.35).setRestitution(.1)); this.staticTris = c.idx.length / 3;
    // moving parts
    const mov = (f, x, y, z, a) => { const q = new Kit(); f(q); const m = q.meshes(this.mats); m.position.set(x, y, z); m.rotation.y = a; G.scene.add(m); m.traverse(o => { if (o.isMesh) G.gfx.dynCasters.add(o); }); return m; };
    for (const [x, z, a] of this.jacks) { const m = mov(P.pumpjackBeam, x, height(x, z) + 5.1, z, a); m.rotation.order = 'YXZ'; const o = R() * 6; const y = height(x, z) + 5.2, rod = mov(P.pumpjackRod, x + Math.sin(a) * 4.3, y, z + Math.cos(a) * 4.3, a); this.anim.push(t => { const q = m.rotation.x = Math.sin(t * .9 + o) * .24; rod.position.y = y - Math.sin(q) * 4.2; }); }
    { const m = mov(P.radar, 69, height(69, 58) + 4.2, 60, 0); this.anim.push(t => { m.rotation.y = t * .55; }); }
    // windsock
    { const [x, z] = runWorld(-24, 60); const m = mov(q => { q.cyl(.07, .05, 7, { p: [0, 3.5, 0], c: 0xe6e0d0 }); for (let i = 0; i < 5; i++) q.cyl(.42 - i * .05, .37 - i * .05, .7, { p: [0, 6.9 - i * .06, .5 + i * .68], r: [Math.PI / 2, 0, 0], c: i % 2 ? 0xf0ead8 : 0xd2491f, R: .9, open: true, G: .4 }); }, x, height(x, z), z, 0); this.anim.push(t => { m.rotation.y = .9 + Math.sin(t * .7) * .25 + Math.sin(t * 2.3) * .08; }); }
    this.spawnPoints = [[runWorld(0, 120), Math.PI + RUN.a], [runWorld(0, -140), RUN.a], [[86, -18], -1.57], [[-150, 14], 1.2], [[90, 166], -1.7], [[86, -150], -2.4], [[-60, -104], 1.9], [[-44, 172], 2.6], [[176, 92], -2.4], [[-184, -96], 1.0]].map(([p, a]) => ({ x: p[0], z: p[1], a }));
  }

  // ---- things that break -------------------------------------------------
  #mesh(build, x, z, a, dy = 0) { const k = new Kit(); build(k); const m = k.meshes(this.mats); m.position.set(x, height(x, z) + dy, z); m.rotation.y = a; this.G.scene.add(m); for (const c of m.children) { this.G.gfx.staticCasters.push(c); this.aoMeshes.push(c); } return m; }
  #fixed(ent, half, y, a) { const d = RAPIER.ColliderDesc.cuboid(...half).setTranslation(ent.pos.x, ent.pos.y + y, ent.pos.z).setRotation(_q.setFromAxisAngle(UP, a).clone()).setFriction(.3).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); ent.col = this.phys.createCollider(d); this.handles.set(ent.col.handle, { ent }); }
  #ent(o) { const e = Object.assign({ alive: true, explosive: false, r: 1.5 }, o); e.max = e.hp; this.ents.push(e); return e; }
  #destructibles() {
    const R = rng(77), pos = (x, z) => V3(x, height(x, z), z);
    [[104, -72, -1.2, 0xe8e2d2, 0xb23b22], [104, -46, -1.5, 0xe6c45a, 0x2c4d57], [100, 22, -1.9, 0xd8dcd8, 0x2f6d6a], [84, 36, -2.6, 0xe8e2d2, 0xd07a22], [152, -52, -1.57, 0xb9c4c0, 0xa5321c]].forEach(([x, z, a, c, c2]) => { const e = this.#ent({ kind: 'plane', hp: 42, pos: pos(x, z), explosive: true, r: 4, size: 1.7, mesh: this.#mesh(k => P.lightPlane(k, { c, c2 }), x, z, a) }); this.#fixed(e, [.8, 1.1, 3.4], 1.1, a); this.#obs(x, z, 3.6); });
    [[118.4, 141.4], [118.4, 142.9], [125.6, 141.4], [125.6, 142.9]].forEach(([x, z]) => { const e = this.#ent({ kind: 'pump', hp: 18, pos: pos(x, z), explosive: true, r: 1, size: 1.3, mesh: this.#mesh(P.pump, x, z, Math.PI / 2, .2) }); this.#fixed(e, [.35, 1, .5], 1.1, 0); });
    [[152, -166, 0xd9d0bb], [152, -152, 0xd9d0bb], [140, -160, 0xb9b3a2]].forEach(([x, z, c], i) => { const e = this.#ent({ kind: 'tank', hp: 95, pos: pos(x, z), explosive: true, r: 4, size: 3, mesh: this.#mesh(k => P.fuelTank(k, { c }), x, z, i * 2) }); const d = RAPIER.ColliderDesc.cylinder(3.6, 3.5).setTranslation(x, e.pos.y + 3.6, z).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); e.col = this.phys.createCollider(d); this.handles.set(e.col.handle, { ent: e }); this.#obs(x, z, 4.6); });
    { const x = 44, z = 44, e = this.#ent({ kind: 'tower', hp: 60, pos: pos(x, z), r: 3, mesh: this.#mesh(P.waterTower, x, z, .3) }); this.#fixed(e, [2.4, 5, 2.4], 5, .3); this.#obs(x, z, 3.6); }
    [[64, 176, 2.9, 1], [12, 186, -2.7, 8], [168, 178, 3.4, 10], [-4, -186, .3, 11], [-190, 118, 1.6, 1], [196, 20, -1.57, 8]].forEach(([x, z, a, i]) => { const e = this.#ent({ kind: 'board', hp: 40, pos: pos(x, z), r: 3, mesh: this.#mesh(k => P.billboard(k, i), x, z, a) }); this.#fixed(e, [4, 2.6, .3], 2.6, a); for (const s of [-3, 0, 3]) this.#obs(x + Math.cos(a) * s, z - Math.sin(a) * s, 1.3); });
    // power line along the road
    const pts = [[206, 178], [182, 175], [158, 173.5], [134, 174], [110, 176], [86, 173], [62, 168], [38, 176], [14, 184], [-12, 178]]; let prev = null;
    pts.forEach(([x, z], i) => { const nx = pts[Math.min(i + 1, pts.length - 1)], pv = pts[Math.max(i - 1, 0)], a = Math.atan2(nx[0] - pv[0], nx[1] - pv[1]); const e = this.#ent({ kind: 'pole', hp: 10, pos: pos(x, z), r: 1, a, wires: [], mesh: this.#mesh(P.pole, x, z, a) }); this.#fixed(e, [.18, 4.5, .18], 4.5, a); this.#obs(x, z, .8);
      if (prev) { const k = new Kit(), A = o => [o.pos.x, o.pos.y, o.pos.z]; for (const s of [-1.2, -.7, .7, 1.2]) { const p = o => V3(o.pos.x + Math.cos(o.a) * s, o.pos.y + 9.05, o.pos.z - Math.sin(o.a) * s), q = p(prev), w = p(e), L = []; for (let j = 0; j <= 8; j++) { const t = j / 8; L.push([q.x + (w.x - q.x) * t, q.y + (w.y - q.y) * t - Math.sin(t * Math.PI) * 1.1, q.z + (w.z - q.z) * t]); } k.tube(L, .018, { c: 0x111111, seg: 4, per: 1 }); } const m = k.meshes(this.mats, { cast: false }); this.G.scene.add(m); prev.wires.push(m); e.wires.push(m); } prev = e; });
    // loose bodies: barrels and crates share one instanced mesh each
    const inst = (build, list, kind, hp, half, extra) => { const k = new Kit(); build(k); const keys = Object.keys(k.buckets), ims = keys.map(q => { const im = new THREE.InstancedMesh(k.geo(q), this.mats[q], list.length); im.frustumCulled = false; im.receiveShadow = true; im.castShadow = true; this.G.gfx.dynCasters.add(im); this.G.scene.add(im); return im; });
      list.forEach(([x, z, y = 0], i) => { const e = this.#ent({ kind, hp, pos: pos(x, z), r: .8, ims, i, home: V3(x, height(x, z) + half[1] + .02 + y, z), yaw: R() * 6, half, ...extra }); this.#body(e); }); };
    const bl = [], cl = [], cluster = (L, x, z, n, r, st) => { for (let i = 0; i < n; i++) { const a = R() * TAU, q = Math.sqrt(R()) * r; L.push([x + Math.cos(a) * q, z + Math.sin(a) * q]); } };
    for (const [x, z, n] of [[136, -138, 4], [126, -164, 3], [146, -146, 3], [96, -84, 3], [168, -30, 3], [66, 44, 3], [104, 132, 3], [140, 134, 2], [-74, -58, 3], [-128, -40, 3], [-90, 52, 3], [-150, -108, 3], [22, -60, 2], [-40, 40, 2], [36, 100, 3], [-10, 130, 3]]) cluster(bl, x, z, n, 1.9);
    for (const [x, z, n] of [[88, -78, 4], [160, -44, 3], [160, 12, 3], [62, 88, 4], [48, -52, 3], [-60, -70, 3], [-160, -40, 3], [-30, 110, 3], [92, 40, 3]]) cluster(cl, x, z, n, 2.6);
    inst(k => P.barrel(k), bl, 'barrel', 7, [.3, .475, .3], { explosive: true, size: 1.25, mass: 60 }); inst(P.crate, cl, 'crate', 9, [.58, .58, .58], { mass: 70 });
  }
  #body(e) {
    const b = this.phys.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(e.home.x, e.home.y, e.home.z).setRotation(_q.setFromAxisAngle(UP, e.yaw).clone()).setAngularDamping(.6).setLinearDamping(.15)); const d = (e.kind === 'barrel' ? RAPIER.ColliderDesc.cylinder(e.half[1], e.half[0]) : RAPIER.ColliderDesc.cuboid(...e.half)).setMass(e.mass).setFriction(.6).setRestitution(.15).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); e.body = b; e.col = this.phys.createCollider(d, b); b.sleep(); this.handles.set(e.col.handle, { ent: e }); e.dirty = true;
  }

  #pickups() {
    const C = { homing: 0xff5a2a, rocket: 0xffb02a, mortar: 0x8fd04a, mine: 0xd0483a, repair: 0x4fe07a, nitro: 0x47b8ff, special: 0xff4fd0 }; this.pickupColors = C;
    const icon = { homing: k => { k.cyl(.17, .17, 1, { c: 0xf0e6d0, R: .35, M: .3 }); k.add(new THREE.ConeGeometry(.17, .38, 14), { p: [0, .69, 0], c: C.homing, R: .3 }); for (let i = 0; i < 4; i++) k.at([0, -.4, 0], [0, i * Math.PI / 2, 0], () => k.box(.32, .3, .04, { p: [.26, 0, 0], c: C.homing })); }, rocket: k => { for (const [x, z] of [[-.2, -.2], [.2, -.2], [.2, .2], [-.2, .2]]) { k.cyl(.12, .12, .8, { p: [x, 0, z], c: 0x5d6470, R: .4, M: .6 }); k.add(new THREE.ConeGeometry(.12, .26, 10), { p: [x, .53, z], c: C.rocket, R: .3 }); } }, mortar: k => { k.sph(.36, { p: [0, .1, 0], s: [1, 1.3, 1], c: 0x5e7040, R: .5, M: .3 }); k.cyl(.2, .1, .3, { p: [0, -.48, 0], c: 0x33383a }); for (let i = 0; i < 4; i++) k.at([0, -.55, 0], [0, i * Math.PI / 2, 0], () => k.box(.3, .26, .04, { p: [.2, 0, 0], c: C.mortar })); }, mine: k => { k.cyl(.5, .42, .24, { c: 0x4a4038, R: .5, M: .5 }); for (let i = 0; i < 8; i++) k.at([0, 0, 0], [0, i / 8 * TAU, 0], () => k.add(new THREE.ConeGeometry(.07, .24, 8), { p: [.52, .03, 0], r: [0, 0, -Math.PI / 2], c: 0x9a9a9a, M: .8, R: .3 })); k.sph(.17, { p: [0, .16, 0], c: C.mine, E: 3 }); }, repair: k => { k.box(.3, 1, .3, { c: C.repair, R: .35 }); k.box(1, .3, .3, { c: C.repair, R: .35 }); }, nitro: k => { k.cyl(.27, .27, .85, { c: C.nitro, R: .2, M: .5 }); k.sph(.27, { p: [0, .42, 0], c: C.nitro, R: .2, M: .5 }); k.cyl(.09, .09, .3, { p: [0, .75, 0], c: 0xdddddd, M: .9, R: .2 }); k.cyl(.275, .275, .2, { p: [0, .05, 0], c: 0xf4f4f4 }); }, special: k => { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + Math.PI / 2, r = i % 2 ? .26 : .62; i ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r); } s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: .16, bevelSize: .05, bevelThickness: .06, bevelSegments: 2 }); g.translate(0, 0, -.08); k.add(g, { c: C.special, R: .25, M: .4, E: .8 }); } };
    const mat = pbrMaterial(this.G.tex.noise, {}, { dust: 0 }); this.pickMat = mat;
    const L = [[runWorld(0, 0), 'repair'], [runWorld(-6, 80), 'homing'], [runWorld(6, -80), 'rocket'], [runWorld(0, 160), 'nitro'], [runWorld(0, -166), 'mortar'], [[151, -58], 'homing'], [[151, 4], 'special'], [[88, -20], 'mine'], [[122, 142], 'repair'], [[122, 162], 'rocket'], [[132, -150], 'homing'], [[100, -166], 'repair'], [[-146, -22], 'special'], [[-130, 142], 'homing'], [[-165, 40], 'mortar'], [[-120, -150], 'rocket'], [[-80, -40], 'nitro'], [[-168, 130], 'repair'], [[-90, 40], 'mine'], [[-186, -40], 'repair'], [[60, -110], 'nitro'], [[60, 130], 'homing'], [[186, 70], 'mortar'], [[-60, 150], 'rocket'], [[30, 20], 'mortar'], [[190, -60], 'nitro'], [[-40, -120], 'homing']];
    const geos = {}; for (const [[x, z], type] of L) { if (!geos[type]) { const k = new Kit(); icon[type](k); k.tor(.92, .035, { c: C[type], E: 2.2, R: .3, G: 0, seg: 40 }); geos[type] = k.geo('vp'); } const m = new THREE.Mesh(geos[type], mat); m.castShadow = true; this.G.gfx.dynCasters.add(m); this.G.scene.add(m); this.pickups.push({ type, pos: V3(x, height(x, z) + 1.35, z), active: true, t: 0, mesh: m, pop: 0, color: new THREE.Color(C[type]) }); }
  }
  #stones() {
    const R = rng(5), k = new Kit(); P.rock(k, 1, 3.3, 0xffffff); const g = k.geo('vp'), im = new THREE.InstancedMesh(g, this.mats.vp, 420), c = new THREE.Color(); let n = 0;
    while (n < 420) { const x = R.range(-230, 230), z = R.range(-230, 230); if (this.G.terrain.isHard(x, z) || Math.pow(x ** 4 + z ** 4, .25) > 206) continue; const s = R() < .85 ? R.range(.08, .32) : R.range(.3, .6); im.setMatrixAt(n, _m.compose(_v.set(x, height(x, z) - s * .3, z), _q.setFromEuler(new THREE.Euler(R(), R() * 6, R())), _s.set(s, s * R.range(.6, 1), s))); im.setColorAt(n, c.setHSL(.06 + R() * .03, .3, .32 + R() * .22)); n++; }
    _s.set(1, 1, 1); im.frustumCulled = false; im.receiveShadow = true; this.G.scene.add(im); this.G.gfx.staticCasters.push(im);
  }

  reset() { // rebuild everything breakable
    this.queue.length = 0; this.falling.length = 0;
    for (const e of this.ents) { e.hp = e.max; if (e.body) { if (!e.alive) this.#body(e); else { e.body.setTranslation(e.home, true); e.body.setRotation(_q.setFromAxisAngle(UP, e.yaw).clone(), true); e.body.setLinvel({ x: 0, y: 0, z: 0 }, true); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); } e.dirty = true; } else if (!e.alive) { e.mesh.visible = true; e.mesh.position.copy(e.pos); if (e.kind === 'pump') e.mesh.position.y += .2; e.mesh.quaternion.setFromAxisAngle(UP, e.yaw0 ?? 0); e.mesh.scale.set(1, 1, 1); e.mesh.children.forEach(m => { m.material = this.mats[m.name]; }); e.col.setEnabled(true); e.wires?.forEach(w => { w.visible = true; }); } e.alive = true; e.burn = 0; }
    for (const p of this.pickups) { p.active = true; p.t = 0; p.pop = 0; } this.G.gfx.dirtyStatic();
  }

  ground(x, z) { return height(x, z); }
  #ray = null;
  ray(o, d, max, { ignore = null, cars = true } = {}) {
    const r = this.#ray ||= new RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 1 }); r.origin = { x: o.x, y: o.y, z: o.z }; r.dir = { x: d.x, y: d.y, z: d.z };
    const h = this.phys.castRayAndGetNormal(r, max, true, undefined, undefined, undefined, ignore?.body, cars ? undefined : c => !this.handles.get(c.handle)?.car); if (!h) return null;
    const k = h.timeOfImpact ?? h.toi, e = this.handles.get(h.collider.handle); return { dist: k, point: V3(o.x + d.x * k, o.y + d.y * k, o.z + d.z * k), normal: V3(h.normal.x, h.normal.y, h.normal.z), car: e?.car || null, ent: e?.ent || null };
  }
  los(a, b) { _v.copy(b).sub(a); const l = _v.length(); if (l < .5) return true; const h = this.ray(a, _v.multiplyScalar(1 / l), l - .3, { cars: false }); return !h || (h.ent && (h.ent.kind === 'crate' || h.ent.kind === 'barrel')); }

  explode(pos, radius, dmg, attacker, { kind = 'blast', force = 1, size = 1, fx = true } = {}) {
    const G = this.G; if (fx) { const gy = height(pos.x, pos.z); G.fx.explosion(pos, size, { ground: pos.y - gy < 3 }); G.audio.play(size > 1.8 ? 'big' : 'explosion', pos, clamp(.5 + size * .3, .4, 1.3), rand(.88, 1.12)); if (pos.y - gy < 2.2) G.fx.decal(_w.set(pos.x, gy, pos.z).clone(), normalAt(pos.x, pos.z, V3()), radius * .75, 'scorch'); G.shake?.(pos, size); }
    for (const c of G.cars) { const d = Math.max(0, c.pos.distanceTo(pos) - c.radius * .6); if (d > radius) continue; const k = 1 - d / radius; _v.copy(c.pos).sub(pos); _v.y = Math.max(_v.y, 0) * .4; if (_v.lengthSq() < .01) _v.set(rand(-1, 1), 0, rand(-1, 1)); _v.normalize().multiplyScalar(7 * k * force); _v.y += 5.2 * k * force; c.impulse(_v, k * force * 2.4); if (c.alive) c.damage(dmg * (.35 + .65 * k), attacker, pos, kind); }
    for (const e of this.ents) { if (!e.alive) continue; const p = e.body ? e.body.translation() : e.pos, d = Math.hypot(p.x - pos.x, p.y - pos.y, p.z - pos.z) - e.r; if (d > radius) continue; const k = 1 - Math.max(0, d) / radius; if (e.body) { _v.set(p.x - pos.x, .6, p.z - pos.z).normalize().multiplyScalar(e.mass * 10 * k * force); _v.y += e.mass * 5 * k; e.body.applyImpulse(_v, true); e.body.applyTorqueImpulse({ x: rand(-1, 1) * 6, y: rand(-1, 1) * 6, z: rand(-1, 1) * 6 }, true); } this.damageEnt(e, dmg * (.4 + .6 * k), attacker, pos); }
  }
  damageEnt(e, dmg, attacker, from) { if (!e.alive) return; e.hp -= dmg; if (e.hp > 0) return; e.alive = false; this.queue.push({ e, t: e.explosive ? rand(.03, .24) : 0, attacker, from: from ? from.clone() : null }); }
  #destroy({ e, attacker, from }) {
    const G = this.G, p = e.body ? V3().copy(e.body.translation()) : e.pos.clone().setY(e.pos.y + 1.2);
    if (e.body) { this.handles.delete(e.col.handle); this.phys.removeRigidBody(e.body); e.dead = true; e.dirty = true; } else e.col.setEnabled(false);
    if (e.explosive) this.explode(p, RULES.barrelRadius * (e.kind === 'barrel' ? .85 : e.kind === 'tank' ? 2 : 1.15), RULES.barrelDmg * (e.kind === 'tank' ? 1.7 : e.kind === 'plane' ? 1.2 : 1), attacker, { kind: 'barrel', size: e.size, force: e.kind === 'tank' ? 1.7 : 1.1 });
    if (e.kind === 'crate') { G.fx.debris(p, V3(0, 5, 0), 12, 0x9b7b52); G.fx.dust(p, V3(0, 1, 0), 1.5); G.audio.play('metal', p, .5, .7); if (Math.random() < .3) { const q = this.pickups.find(k => !k.active && k.type !== 'special'); if (q) q.t = Math.min(q.t, 1); } return; }
    if (e.kind === 'barrel') { G.fx.debris(p, V3(0, 7, 0), 6, 0x8a2f1c); return; }
    e.yaw0 = e.mesh.rotation.y;
    if (e.kind === 'pole' || e.kind === 'tower' || e.kind === 'board') { const d = from ? V3(e.pos.x - from.x, 0, e.pos.z - from.z) : V3(rand(-1, 1), 0, rand(-1, 1)); if (e.kind === 'board') { const s = Math.sign(d.x * Math.sin(e.yaw0) + d.z * Math.cos(e.yaw0)) || -1; d.set(Math.sin(e.yaw0) * s, 0, Math.cos(e.yaw0) * s); } if (d.lengthSq() < .01) d.set(1, 0, 0); d.normalize(); this.falling.push({ e, axis: V3(d.z, 0, -d.x), a: 0, v: .25, q0: e.mesh.quaternion.clone(), dir: d, len: e.kind === 'pole' ? 9 : e.kind === 'tower' ? 13 : 6 }); e.wires?.forEach(w => { w.visible = false; }); G.audio.play('metal', p, 1, .6); if (e.wires) { G.fx.spark(p.clone().setY(e.pos.y + 8.5), UP, 24); } }
    else { e.mesh.children.forEach(m => { m.material = charred(this.mats[m.name]); }); e.mesh.scale.y = e.kind === 'pump' ? .35 : .55; e.mesh.rotateZ(rand(-.12, .12)); e.mesh.rotateX(rand(-.1, .1)); e.burn = e.kind === 'tank' ? 40 : 18; G.fx.debris(p, V3(0, 9, 0), 14, 0x77736a); if (e.kind !== 'pump') { e.col.setEnabled(true); } }
    G.gfx.dirtyStatic();
  }

  step(dt) { // fixed step
    for (const e of this.ents) if (e.body && e.alive && !e.body.isSleeping()) e.dirty = true;
    this.phys.step(this.events); this.contacts.length = 0;
    this.events.drainContactForceEvents(ev => { const a = this.handles.get(ev.collider1()), b = this.handles.get(ev.collider2()); if (a?.car || b?.car) this.contacts.push({ a, b, f: ev.maxForceMagnitude() }); });
  }
  update(dt) {
    const G = this.G; for (const f of this.anim) f(G.time);
    for (let i = this.queue.length - 1; i >= 0; i--) { const q = this.queue[i]; if ((q.t -= dt) <= 0) { this.queue.splice(i, 1); this.#destroy(q); } }
    const up = new Set(); for (const e of this.ents) { if (e.dirty) { e.dirty = false; if (e.alive || !e.dead) { const p = e.body.translation(), r = e.body.rotation(); e.pos.set(p.x, p.y, p.z); if (p.y < -30) this.damageEnt(e, 99); _m.compose(_v.set(p.x, p.y, p.z), _q.set(r.x, r.y, r.z, r.w), _s); _m.multiply(new THREE.Matrix4().makeTranslation(0, -e.half[1], 0)); } else _m.makeScale(0, 0, 0); for (const im of e.ims) { im.setMatrixAt(e.i, _m); up.add(im); } if (e.alive) e.dead = false; }
      if (e.burn > 0) { e.burn -= dt; if (Math.random() < dt * 22) { _v.set(e.pos.x + rand(-1, 1) * e.r * .5, e.pos.y + rand(.3, 1.4), e.pos.z + rand(-1, 1) * e.r * .5); G.fx.fire(_v, _w.set(0, 1.6, 0), e.kind === 'tank' ? 1.8 : 1); } if (Math.random() < dt * 9) G.fx.smoke(_v.set(e.pos.x + rand(-1, 1), e.pos.y + 2.4, e.pos.z + rand(-1, 1)), _w.set(.8, 3.2, .4), { size: e.kind === 'tank' ? 3 : 1.7, life: 3.6, color: 0x15130f, alpha: .6, rise: 1.4 }); } }
    for (const im of up) im.instanceMatrix.needsUpdate = true;
    for (let i = this.falling.length - 1; i >= 0; i--) { const f = this.falling[i]; f.v += dt * 2.6 * Math.sin(Math.max(.12, f.a)); f.a += f.v * dt; const end = Math.PI / 2 - .04; if (f.a >= end) { f.a = end; this.falling.splice(i, 1); for (let j = 1; j <= 5; j++) { const p = f.e.pos.clone().addScaledVector(f.dir, f.len * j / 5); p.y = height(p.x, p.z) + .3; G.fx.dust(p, V3(rand(-2, 2), 1.5, rand(-2, 2)), 2.2); } const tip = f.e.pos.clone().addScaledVector(f.dir, f.len); tip.y = height(tip.x, tip.z) + .6; G.audio.play('metal', tip, 1.2, .5); G.shake?.(tip, .8); G.fx.debris(tip, V3(0, 4, 0), 16, 0x7b6a52); if (f.e.kind === 'tower') { this.explode(tip, 6, 22, null, { fx: false }); } } f.e.mesh.quaternion.setFromAxisAngle(f.axis, f.a).multiply(f.q0); G.gfx.dirtyStatic(); }
    for (const p of this.pickups) {
      if (!p.active) { if ((p.t -= dt) <= 0) { p.active = true; p.pop = 0; } } p.pop = Math.min(1, p.pop + dt * 2.5); const s = p.active ? 1.12 * (1 + .25 * Math.sin(p.pop * Math.PI)) * smooth(0, .6, p.pop) : .0001; p.mesh.visible = p.active; if (!p.active) continue;
      p.mesh.position.copy(p.pos); p.mesh.position.y += Math.sin(G.time * 2 + p.pos.x) * .14; p.mesh.rotation.y = G.time * 1.6 + p.pos.z; p.mesh.scale.setScalar(s); G.fx.glow(p.mesh.position, p.color, 3.4, .30);
      for (const c of G.cars) if (c.alive && Math.abs(c.pos.x - p.pos.x) < 3.1 && Math.abs(c.pos.z - p.pos.z) < 3.1 && Math.abs(c.pos.y - p.pos.y) < 3 && G.takePickup(c, p)) { p.active = false; p.t = RULES.pickupRespawn * (p.type === 'special' ? 2.4 : 1) * rand(.8, 1.3); G.fx.burst(p.pos, p.color); G.audio.play(p.type === 'repair' ? 'repair' : 'pickup', p.pos, c.isPlayer ? 1 : .5); break; }
    }
  }
}
