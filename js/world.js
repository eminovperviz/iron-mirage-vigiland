// The arena: layout, colliders, destructible things, pickups and the physics world.
import * as THREE from 'three';
export let RAPIER = null; let engine; export const physics = () => engine ||= Promise.all([import('../vendor/rapier.js'), load('../vendor/rapier.bin', 'blob')]).then(async ([m, b]) => { await m.init(await new Response(await unzip(b)).arrayBuffer()); RAPIER = m.default; }); // the menu does not wait for it
import { Kit, pbrMaterial, twin } from './kit.js';
import { Placer, herdOf, picture } from './placed.js';
import { forget, model } from './models.js';
import { Batch, Herd, Item, Mover, inView, levelsOf } from './lod.js';
import { height, ground, keepHeights, normalAt, buildScrub, SIZE, N } from './terrain.js';
import { map } from './map.js';
import { BOOST, GLOW, GROUP, PHYS, RULES } from './config.js';
import { rng, rand, TAU, clamp, V3, smooth, load, unzip } from './util.js';
import { light, paced } from './gfx.js';
import { Blobs } from './light.js';

const UP = V3(0, 1, 0), _v = V3(), _w = V3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = V3(1, 1, 1), STAY = new THREE.Matrix4();

export const makeMaterials = tex => ({ vp: pbrMaterial(tex.noise) }); // surfaces from pictures are added by loadSurfaces()
const charOf = new Map();
export function charred(mat) { if (Array.isArray(mat)) return mat.map(charred); let c = charOf.get(mat); if (!c && mat.twin) charOf.set(mat, c = mat.twin({ uDmg: { value: 1 }, uGlow: { value: 0 } })); if (!c) { c = twin(mat); const u = {}; for (const k in mat.userData.u) u[k] = { value: mat.userData.u[k].value }; u.uDmg.value = 1; u.uGlow.value = 0; c.userData = { u }; const self = c; c.onBeforeCompile = s => { mat.onBeforeCompile(s); Object.assign(s.uniforms, self.userData.u); }; c.customProgramCacheKey = mat.customProgramCacheKey; charOf.set(mat, c); } return c; }

const LATER = { update() {} };
export class World {
  constructor(G) { this.G = G; this.plants = picture(map.plants.pic, G.gfx.q.fine ? 2048 : 1024, true, 4, false).catch(e => console.warn(e.message)); this.ents = []; this.obstacles = []; this.pickups = []; this.handles = new Map(); this.queue = []; this.anim = []; this.falling = []; this.contacts = []; this.herds = []; }

  // In short steps: tick(p) from 0 to 1
  async build(tick) {
    const G = this.G, g = G.gfx, step = paced(tick), steps = async (job, a, b) => { let n = 0; for (const _ of job) await step(Math.min(b, a + ++n * .01)); await step(b); }; this.mats = G.mats; this.placer = new Placer(G, G.mats); this.hard = [];
    this.phys = new RAPIER.World({ x: 0, y: -PHYS.gravity, z: 0 }); this.phys.timestep = PHYS.step; this.events = new RAPIER.EventQueue(true);
    const h = G.terrain.h, n = N + 1, H = new Float32Array(n * n); for (let iz = 0; iz < n; iz++) for (let ix = 0; ix < n; ix++) H[iz + ix * n] = h[iz * n + ix]; keepHeights(h); G.terrain.h = null; if (light.on) this.blobs = new Blobs(G.scene, h, n, SIZE / N);
    this.floor = this.phys.createCollider(RAPIER.ColliderDesc.heightfield(N, N, H, { x: SIZE, y: 1, z: SIZE }).setFriction(0.5).setCollisionGroups(GROUP.floor));
    await steps(this.#statics(), .02, .1); await steps(this.#walls(), .1, .3); await steps(this.#destructibles(), .3, .4); this.#pickups(); await step(.4);
    const pic = await this.plants, big = this.obstacles.filter(o => o.r > 1.4); if (pic) this.herds.push(...await buildScrub(g, pic, (x, z) => map.plants.clear(x, z) || map.bare(x, z) || big.some(o => { const a = o.x - x, b = o.z - z, r = o.r * .7; return a * a + b * b < r * r; }), () => step(.45))); if (pic && map.trees) this.herds.push(...map.trees(g, pic, this));
    await steps(this.#stones(), .5, .6); const still = await this.placer.build(p => step(.6 + p * .1)); await G.terrain.bakeAO(still, p => step(.7 + p * .3)); g.dirtyStatic(); forget(map.models);
    map.weather?.(this); this.small = this.ents.filter(e => e.body); g.onView.push((eye, focus) => { this.placer.update(); for (const h of this.herds) h.update(focus); if (this.blobs) this.#blobs(focus); });
  }
  #blobs(focus) { // see light.js
    const B = this.blobs, near = (p, d) => Math.abs(p.x - focus.x) < d && Math.abs(p.z - focus.z) < d;
    for (const c of this.G.cars) { const p = c.group.position, h = c.spec.half; if (!near(p, 120) || !inView(c.model.item.sphere)) continue; _w.set(0, 0, 1).applyQuaternion(c.group.quaternion); _v.set(0, 1, 0).applyQuaternion(c.group.quaternion); const on = c.grounded && _v.y > .5 && c.wheels.some(w => w.stat && w.hit); B.add(p.x, p.y, p.z, _w.x, _w.z, h[0], h[2], c.model.tip, on ? 0 : Math.max(0, p.y - ground(p.x, p.z)), on ? _v : null); }
    for (const p of this.pickups) if (p.active && near(p.pos, 60)) B.add(p.pos.x, 0, p.pos.z, 0, 1, .5, .5, .3, p.pos.y - ground(p.pos.x, p.pos.z));
    for (const e of this.small) if (e.alive && near(e.pos, 45)) B.add(e.pos.x, 0, e.pos.z, Math.sin(e.yaw), Math.cos(e.yaw), e.half[0], e.half[2], e.half[1] * 2, Math.max(0, e.pos.y - e.half[1] - ground(e.pos.x, e.pos.z)));
    B.send();
  }

  #place(name, M, o = {}) { if (!o.dyn) this.hard.push([name, M, o.pick]); return this.placer.put(name, M, o); } // one thing of the arena and its solid shape
  // The solid shapes of all that stands still, as one list of triangles
  *#walls() {
    const L = []; let nv = 0, ni = 0; for (const [name, M, pick] of this.hard) { const l = model(name).lods, g = pick ? l[1][pick] : l[0].col; if (!g) continue; const p = g.attributes.position, x = g.index; L.push([p, x, M]); nv += p.count; ni += (x || p).count; }
    const V = new Float32Array(nv * 3), I = new Uint32Array(ni); let v = 0, i = 0; this.hard = null;
    for (const [p, x, M] of L) { const o = v / 3; for (let k = 0; k < p.count; k++, v += 3) _v.fromBufferAttribute(p, k).applyMatrix4(M).toArray(V, v); for (let k = 0; k < (x || p).count; k++) I[i++] = o + (x ? x.array[k] : k); yield; }
    this.phys.createCollider(RAPIER.ColliderDesc.trimesh(V, I).setFriction(.35).setRestitution(.1));
  }
  #obs(x, z, r) { this.obstacles.push({ x, z, r }); }
  *#statics() { // in steps, as all that follows
    const R = rng(31), obs = (x, z, r) => this.#obs(x, z, r);
    const along = (x, z, a, l, r, n = 4) => { for (let i = 0; i < n; i++) { const t = (i / (n - 1) - .5) * l; obs(x + Math.sin(a) * t, z + Math.cos(a) * t, r); } };
    const put = (name, x, z, a, dy = 0, tilt = 0, roll = 0, o = {}) => { this.#place(name, new THREE.Matrix4().compose(V3(x, height(x, z) + dy, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, a, roll, 'YXZ')), V3(1, 1, 1).multiplyScalar(o.s || 1)), o); };
    const landmarks = function* () { for (const name in map.sites) { yield; // the drivers know them as a row of circles along the longer side
      const { hull: [z0, z1, w], at, posts } = map.sites[name], l = z1 - z0, wide = 2 * w > l, r = Math.min(w, l / 2) + .4; at.forEach(([x, z, a], n) => {
        put(name, x, z, a, 0, 0, 0, { n }); const s = Math.sin(a), c = Math.cos(a), m = (z0 + z1) / 2; if (posts) for (const [px, pz, pr] of posts) obs(x + c * px + s * pz, z - s * px + c * pz, pr); else along(x + s * m, z + c * m, wide ? a + Math.PI / 2 : a, Math.max(l, 2 * w) - 2 * r, r, Math.max(2, Math.ceil(Math.max(l, 2 * w) / (1.6 * r)))); });
    } };
    const rock = (x, z, r, a, dy, c) => { const n = normalAt(x, z, V3()), sl = Math.hypot(n.x, n.z); put('rocks', x, z, a, dy - r * (.10 + sl * .9), sl * .5 * Math.sin(a), sl * .5 * Math.cos(a), { s: r, pick: 'r' + R.int(0, 4), tint: c }); }; // sunk into slopes
    const mov = (name, x, y, z, a) => { const m = this.placer.moving(name); m.position.set(x, y, z); m.rotation.y = a; return m; };
    const post = (x, z, half, r) => this.phys.createCollider(RAPIER.ColliderDesc.cylinder(half, r).setTranslation(x, height(x, z) + half, z));
    yield* map.statics({ W: this, R, obs, along, put, landmarks, rock, mov, post });
  }

  // ---- things that break -------------------------------------------------
  #mesh(name, x, z, a, dy = 0, o = {}) { // drawn with its neighbours while whole; its own meshes wait outside the scene until it breaks
    const M = new THREE.Matrix4().compose(_v.set(x, height(x, z) + dy, z), _q.setFromAxisAngle(UP, a), _s), g = this.placer.make(name, o); M.decompose(g.position, g.quaternion, g.scale); g.userData.item = this.#place(name, M, { ...o, dyn: true }); return g; }
  warm(on) { for (const e of this.ents) if (e.mesh) on ? this.G.scene.add(e.mesh) : this.G.scene.remove(e.mesh); } // everything on stage once, so that its shaders are there when it breaks
  #broken(e, on) { e.mesh.userData.item.on = !on; if (on) this.G.scene.add(e.mesh); else this.G.scene.remove(e.mesh); }
  #shadow(e, list) { const g = this.G.gfx; for (const m of e.mesh.children) if (!m.userData.noShadow) { g.staticCasters.delete(m); g.dynCasters.delete(m); if (list) g[list].add(m); } g.dirtyStatic(e.mesh.userData.item.sphere); g.dirtyStatic(new THREE.Box3().setFromObject(e.mesh).getBoundingSphere(new THREE.Sphere())); } // its place in the still shadows is drawn again when it starts to fall and when it lies, not in between
  #fixed(ent, half, y, a) { const d = RAPIER.ColliderDesc.cuboid(...half).setTranslation(ent.pos.x, ent.pos.y + y, ent.pos.z).setRotation(_q.setFromAxisAngle(UP, a).clone()).setFriction(.3).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); ent.col = this.phys.createCollider(d); this.handles.set(ent.col.handle, { ent }); }
  #shape(ent, name, a) { const g = model(name).lods[0].col, p = (g.index ? g.toNonIndexed() : g).attributes.position.array, d = RAPIER.ColliderDesc.trimesh(new Float32Array(p), Uint32Array.from({ length: p.length / 3 }, (_, i) => i)).setTranslation(ent.pos.x, ent.pos.y, ent.pos.z).setRotation(_q.setFromAxisAngle(UP, a).clone()).setFriction(.3).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); ent.col = this.phys.createCollider(d); this.handles.set(ent.col.handle, { ent }); } // open between the legs
  #ent(o) { const e = Object.assign({ alive: true, explosive: false, r: 1.5 }, o); e.max = e.hp; if (e.mesh) e.yaw0 = 2 * Math.atan2(e.mesh.quaternion.y, e.mesh.quaternion.w); this.ents.push(e); return e; } // rotation.y ends at a quarter turn
  *#destructibles() {
    const R = rng(77), pos = (x, z) => V3(x, height(x, z), z);
    const drum = (e, half, r) => { const d = RAPIER.ColliderDesc.cylinder(half, r).setTranslation(e.pos.x, e.pos.y + half, e.pos.z).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); e.col = this.phys.createCollider(d); this.handles.set(e.col.handle, { ent: e }); };
    const wires = (a, b) => { const k = new Kit(), A = o => [o.pos.x, o.pos.y, o.pos.z]; for (const s of [-1.2, -.7, .7, 1.2]) { const p = o => V3(o.pos.x + Math.cos(o.a) * s, o.pos.y + 9.05, o.pos.z - Math.sin(o.a) * s), q = p(a), w = p(b), L = []; for (let j = 0; j <= 8; j++) { const t = j / 8; L.push([q.x + (w.x - q.x) * t, q.y + (w.y - q.y) * t - Math.sin(t * Math.PI) * 1.1, q.z + (w.z - q.z) * t]); } k.tube(L, .018, { c: 0x111111, seg: 4, per: 1 }); } const g = k.geo('vp'); g.computeBoundingBox(); const wire = new Item(STAY, g.boundingBox, [0], -1); this.placer.items.push(wire); this.placer.lot('vp', [g], wire, STAY); a.wires.push(wire); b.wires.push(wire); }; // between two poles
    const inst = (name, list, kind, hp, half, extra) => { // loose bodies
      const { levels, err } = herdOf(model(name)), herd = new Herd(this.G.gfx, this.G.scene, { levels, err, mat: k => this.placer.crowd(k, 0), n: list.length, r: Math.hypot(...half), up: half[1], cast: 'live' }); this.herds.push(herd);
      list.forEach(([x, z, y = 0], i) => { const e = this.#ent({ kind, hp, pos: pos(x, z), r: .8, herd, i, home: V3(x, height(x, z) + half[1] + .02 + y, z), yaw: R() * 6, half, ...extra }); this.#body(e); }); };
    const cluster = (L, x, z, n, r, gap) => { for (let i = 0; i < n; i++) for (let k = 0; k < 60; k++) { const a = R() * TAU, q = Math.sqrt(R()) * r * (1 + k * .03), p = [x + Math.cos(a) * q, z + Math.sin(a) * q]; if (L.some(o => Math.hypot(o[0] - p[0], o[1] - p[1]) < gap)) continue; L.push(p); break; } };
    yield* map.things({ W: this, R, pos, ent: o => this.#ent(o), mesh: (...p) => this.#mesh(...p), fixed: (...p) => this.#fixed(...p), shape: (...p) => this.#shape(...p), drum, obs: (x, z, r) => this.#obs(x, z, r), wires, inst, cluster });
  }
  #body(e) {
    const b = this.phys.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(e.home.x, e.home.y, e.home.z).setRotation(_q.setFromAxisAngle(UP, e.yaw).clone()).setAngularDamping(.6).setLinearDamping(.15)); const d = (e.kind !== 'crate' ? RAPIER.ColliderDesc.cylinder(e.half[1], e.half[0]) : RAPIER.ColliderDesc.cuboid(...e.half)).setMass(e.mass).setFriction(.6).setRestitution(.15).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS); e.body = b; e.col = this.phys.createCollider(d, b); b.sleep(); this.handles.set(e.col.handle, { ent: e }); e.dirty = true;
  }

  #pickups() {
    const mat = pbrMaterial(this.G.tex.noise, {}, { dust: 0 }); this.pickMat = mat;
    const L = Object.entries({ homing: 3, rocket: 3, mortar: 2, mine: 2, arc: 3, cannon: 2, flame: 3, nitro: 2, special: 2, shield: 3, power: 3, jam: 2 }).flatMap(([type, n]) => Array(n).fill([type])), one = 'homing rocket mortar cannon arc'.split(' ');
    for (const k of one) L.push(['repair', 'on'], [k, 'off']); // without healing something else lies there instead
    const { levels, err } = levelsOf(model('weapons')), kinds = Object.fromEntries(Object.keys(GLOW).map(k => [k, levels.map(q => q['pick_' + k])])), b = this.pickBatch = new Batch(Object.values(kinds), L.length, mat, true); b.castShadow = true; this.G.gfx.dynCasters.add(b); this.G.scene.add(b);
    for (const [type, heal] of L) { const item = new Mover(1, err); this.placer.items.push(item); this.pickups.push({ type, heal, pos: V3(), active: false, t: 0, part: b.add(kinds[type], item, _m.makeTranslation(0, -50, 0)), item, pop: 0, color: new THREE.Color(GLOW[type]) }); }
  }
  // Somewhere else every time: open ground that a car can reach, not next to another pickup and not in front of a car
  #lay(p) {
    const G = this.G; if (G.net?.guest) return; // the host says where
    const near = (L, x, z, r) => L.some(o => { const a = o.x - x, b = o.z - z; return a * a + b * b < r * r; }), lie = this.pickups.filter(q => q !== p && q.active).map(q => q.pos), cars = this.G.cars.length ? this.G.cars.map(c => c.pos) : this.spawnPoints, F = { cars: false };
    for (let i = 0; i < 400; i++) {
      const x = rand(-190, 190), z = rand(-190, 190), gap = 34 - i * .1; if (Math.pow(x ** 4 + z ** 4, .25) > 188 || i < 200 && !map.bare(x, z) && Math.random() < .5 || near(lie, x, z, gap) || near(cars, x, z, gap * .6) || this.obstacles.some(o => { const a = o.x - x, b = o.z - z, r = o.r + 2.6; return a * a + b * b < r * r; })) continue;
      const y = height(x, z); if (normalAt(x, z, _w).y < .94) continue; _v.set(x, y + 1, z); if (this.ray(_v, UP, 7, F)) continue; let free = true; for (let k = 0; k < 8 && free; k++) free = !this.ray(_v, _w.set(Math.sin(k * Math.PI / 4), .12, Math.cos(k * Math.PI / 4)), 5, F); if (!free) continue;
      p.pos.set(x, y + 1.35, z); p.item.sphere.center.copy(p.pos); break;
    }
    p.active = true; p.t = p.pop = 0; G.net?.laid(this.pickups.indexOf(p), p.pos);
  }
  lay(i, at) { const p = this.pickups[i]; p.pos.copy(at); p.item.sphere.center.copy(at); p.active = true; p.t = p.pop = 0; }
  *#stones() {
    const R = rng(5), c = new THREE.Color(), { levels, err } = levelsOf(model('rocks')), from = Math.min(1, levels.length - 1), L = levels.slice(from), keys = Object.keys(L[0]).filter(k => k[0] === 's').slice(0, light.on ? 2 : 99), n = light.on ? 330 : 110; // small stones: every shape is one herd
    for (const key of keys) {
      const h = new Herd(this.G.gfx, this.G.scene, { levels: herdOf({ levels: L.map(q => ({ 'tex:rock': q[key] })), err }).levels, err: err.slice(from), mat: k => this.placer.crowd(k, 1), n, r: L[0][key].boundingSphere.radius + L[0][key].boundingSphere.center.length(), cast: 'still', tint: true }); this.herds.push(h); let i = 0; yield;
      while (i < n) { const x = R.range(-230, 230), z = R.range(-230, 230); if (map.bare(x, z) || Math.pow(x ** 4 + z ** 4, .25) > 206 || this.obstacles.some(o => { const a = o.x - x, b = o.z - z, r = o.r + .4; return a * a + b * b < r * r; })) continue; const s = R() < .85 ? R.range(.08, .32) : R.range(.3, .6); h.put(i, _m.compose(_v.set(x, height(x, z) + s * .12, z), _q.setFromEuler(new THREE.Euler(R.range(-.3, .3), R() * 6, R.range(-.3, .3))), _w.set(s, s * R.range(.7, 1.1), s)), map.snow ? c.setHSL(.6, .06, .5 + R() * .3) : c.setHSL(.06 + R() * .03, .25, .62 + R() * .3)); i++; }
    }
  }

  reset() { // rebuild everything breakable; what was hit but has not burst yet still has its old body
    this.queue.length = this.falling.length = this.contacts.length = 0;
    for (const e of this.ents) { e.hp = e.max; if (e.body) { if (!e.alive) { if (this.handles.delete(e.col.handle)) this.phys.removeRigidBody(e.body); this.#body(e); } else { e.body.setTranslation(e.home, true); e.body.setRotation(_q.setFromAxisAngle(UP, e.yaw).clone(), true); e.body.setLinvel({ x: 0, y: 0, z: 0 }, true); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); } e.dirty = true; } else if (!e.alive) { this.#broken(e, false); this.#shadow(e); e.mesh.position.copy(e.pos); if (e.kind === 'pump') e.mesh.position.y += .2; e.mesh.quaternion.setFromAxisAngle(UP, e.yaw0); e.mesh.scale.set(1, 1, 1); e.mesh.children.forEach(m => { m.material = m.userData.mat; }); e.col.setEnabled(true); e.wires?.forEach(w => { w.on = true; }); } e.alive = true; e.burn = 0; }
    for (const p of this.pickups) { p.off = !!p.heal && p.heal !== this.G.opts.heal; p.active = false; } this.phys.updateSceneQueries(); for (const p of this.pickups) if (!p.off) this.#lay(p); this.G.gfx.dirtyStatic();
  }

  ground(x, z) { return ground(x, z); }
  #ray = null;
  ray(o, d, max, { ignore = null, cars = true } = {}) {
    const r = this.#ray ||= new RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 1 }); r.origin.x = o.x; r.origin.y = o.y; r.origin.z = o.z; r.dir.x = d.x; r.dir.y = d.y; r.dir.z = d.z;
    const h = this.phys.castRayAndGetNormal(r, max, true, undefined, cars ? undefined : GROUP.noCars, undefined, ignore?.body); if (!h) return null;
    const k = h.timeOfImpact ?? h.toi, e = this.handles.get(h.collider.handle); return { dist: k, point: V3(o.x + d.x * k, o.y + d.y * k, o.z + d.z * k), normal: V3(h.normal.x, h.normal.y, h.normal.z), car: e?.car || null, ent: e?.ent || null };
  }
  los(a, b) { _v.copy(b).sub(a); const l = _v.length(); if (l < .5) return true; const h = this.ray(a, _v.multiplyScalar(1 / l), l - .3, { cars: false }); return !h || (h.ent && h.ent.body); }

  explode(pos, radius, dmg, attacker, { kind = 'blast', force = 1, size = 1, fx = true, tint } = {}) {
    const G = this.G; if (fx) { const gy = ground(pos.x, pos.z); G.fx.explosion(pos, size, { ground: pos.y - gy < 3, tint }); G.audio.play(size > 1.8 ? 'big' : 'explosion', pos, clamp(.5 + size * .3, .4, 1.3), rand(.88, 1.12)); if (pos.y - gy < 2.2) G.fx.decal(_w.set(pos.x, gy, pos.z).clone(), normalAt(pos.x, pos.z, V3()), radius * .75, 'scorch'); G.shake?.(pos, size); }
    for (const c of G.cars) { const d = Math.max(0, c.pos.distanceTo(pos) - c.radius * .6); if (d > radius || G.ally(c, attacker)) continue; const k = 1 - d / radius; _v.copy(c.pos).sub(pos); _v.y = Math.max(_v.y, 0) * .4; if (_v.lengthSq() < .01) _v.set(rand(-1, 1), 0, rand(-1, 1)); _v.normalize().multiplyScalar(7 * k * force); _v.y += 5.2 * k * force; c.impulse(_v, k * force * 2.4); if (c.alive) c.damage(dmg * (.35 + .65 * k), attacker, pos, kind); }
    for (const e of this.ents) { if (!e.alive) continue; const p = e.body ? e.body.translation() : e.pos, d = Math.hypot(p.x - pos.x, p.y - pos.y, p.z - pos.z) - e.r; if (d > radius) continue; const k = 1 - Math.max(0, d) / radius; if (e.body) { _v.set(p.x - pos.x, .6, p.z - pos.z).normalize().multiplyScalar(e.mass * 10 * k * force); _v.y += e.mass * 5 * k; e.body.applyImpulse(_v, true); e.body.applyTorqueImpulse({ x: rand(-1, 1) * 6, y: rand(-1, 1) * 6, z: rand(-1, 1) * 6 }, true); } this.damageEnt(e, dmg * (.4 + .6 * k), attacker, pos); }
  }
  damageEnt(e, dmg, attacker, from) { if (!e.alive || this.G.net?.guest) return; e.hp -= dmg; if (e.hp > 0) return; e.alive = false; this.queue.push({ e, t: e.explosive ? rand(.03, .24) : 0, attacker, from: from ? from.clone() : null }); }
  // a car runs it down. In a battle over the net the guest does not wait for the host with that: the car would stand in front of something that is no longer there
  smash(e, k) { const N = this.G.net; if (!N?.guest) this.damageEnt(e, 99, k, k.pos); else if (k.own && e.alive) { e.alive = false; this.queue.push({ e, t: e.explosive ? .1 : 0, attacker: k, from: k.pos.clone() }); N.tell('smash', this.ents.indexOf(e)); } }
  shatter(i, at, from) { const e = this.ents[i]; if (!e.alive) return; if (e.body) e.body.setTranslation(at, true); e.alive = false; this.#destroy({ e, attacker: null, from }); } // the host says so
  fell(i) { const e = this.ents[i]; if (e.alive) { e.alive = false; this.#destroy({ e, quiet: true }); this.G.gfx.dirtyStatic(); } } // it was broken before this player came back: no noise and no dust
  #destroy({ e, attacker, from, quiet }) {
    const G = this.G, p = e.body ? V3().copy(e.body.translation()) : e.pos.clone().setY(e.pos.y + 1.2); G.net?.broke(this.ents.indexOf(e), e.body ? p : e.pos, from);
    if (e.body) { this.handles.delete(e.col.handle); this.phys.removeRigidBody(e.body); e.dead = true; e.dirty = true; } else e.col.setEnabled(false);
    if (quiet && e.body) return; if (e.explosive && !quiet) this.explode(p, RULES.barrelRadius * (e.kind === 'barrel' ? .85 : e.kind === 'tank' ? 2 : 1.15), RULES.barrelDmg * (e.kind === 'tank' ? 1.7 : e.kind === 'plane' ? 1.2 : 1), attacker, { kind: 'barrel', size: e.size, force: e.kind === 'tank' ? 1.7 : 1.1 });
    if (e.kind === 'crate') { G.fx.debris(p, V3(0, 5, 0), 12, 0x9b7b52); G.fx.dust(p, V3(0, 1, 0), 1.5); G.audio.play('metal', p, .5, .7); if (Math.random() < .3 && !G.net?.guest) { const q = this.pickups.find(k => !k.active && !k.off && k.type !== 'special'); if (q) q.t = Math.min(q.t, 1); } return; }
    if (e.kind === 'barrel') { G.fx.debris(p, V3(0, 7, 0), 6, 0x8a2f1c); return; }
    this.#broken(e, true);
    if (e.burst && !quiet) { G.fx.debris(p, V3(0, 5, 0), e.fall ? 7 : 16, e.burst); G.fx.debris(p, V3(0, 4, 0), 6, map.soil.bits); G.fx.dust(p, V3(0, 1.4, 0), 1.8); G.audio.play('metal', p, .6, .7); } // boards and snow fly
    if (e.kind === 'pole' || e.kind === 'tower' || e.kind === 'board' || e.fall) { const d = from ? V3(e.pos.x - from.x, 0, e.pos.z - from.z) : V3(rand(-1, 1), 0, rand(-1, 1)); if (e.kind === 'board' || e.burst) { const s = Math.sign(d.x * Math.sin(e.yaw0) + d.z * Math.cos(e.yaw0)) || -1; d.set(Math.sin(e.yaw0) * s, 0, Math.cos(e.yaw0) * s); } if (d.lengthSq() < .01) d.set(1, 0, 0); d.normalize(); if (quiet) { e.mesh.quaternion.setFromAxisAngle(V3(d.z, 0, -d.x), Math.PI / 2 - .04).multiply(e.mesh.quaternion.clone()); e.wires?.forEach(w => { w.on = false; }); this.#shadow(e, 'staticCasters'); return; } this.falling.push({ e, axis: V3(d.z, 0, -d.x), a: 0, v: e.fall ? 2.4 : .25, q0: e.mesh.quaternion.clone(), dir: d, len: e.fall || (e.kind === 'pole' ? 9 : e.kind === 'tower' ? 13 : 6) }); e.wires?.forEach(w => { w.on = false; }); this.#shadow(e, 'dynCasters'); if (!e.burst) G.audio.play('metal', p, 1, .6); if (e.wires) { G.fx.spark(p.clone().setY(e.pos.y + 8.5), UP, 24); } }
    else if (e.burst) { e.mesh.scale.y = .16; e.mesh.rotateZ(rand(-.05, .05)); this.#shadow(e, 'staticCasters'); } // a heap of boards
    else { e.mesh.children.forEach(m => { m.material = charred(m.userData.mat); }); e.mesh.scale.y = e.kind === 'pump' ? .35 : .55; e.mesh.rotateZ(rand(-.12, .12)); e.mesh.rotateX(rand(-.1, .1)); if (!quiet) { e.burn = e.kind === 'tank' ? 40 : 18; G.fx.debris(p, V3(0, 9, 0), 14, 0x77736a); } if (e.kind !== 'pump') { e.col.setEnabled(true); } this.#shadow(e, 'staticCasters'); }
  }

  #taken(p, c) { const G = this.G; p.active = false; G.fx.burst(p.pos, p.color); G.audio.play(p.type === 'repair' || BOOST[p.type] ? p.type : 'pickup', p.pos, c?.own ? 1 : .5); }
  took(p, c) { if (c) this.G.takePickup(c, p); this.#taken(p, c); } // the host says so

  step(last) { // fixed step. Rays have to hear of what moved only once, after the last step of a picture: a third of the work
    const P = this.phys, Q = P.queryPipeline; if (!last) P.queryPipeline = LATER; P.step(this.events); P.queryPipeline = Q; this.contacts.length = 0; if (last) for (const e of this.ents) if (e.body && e.alive && !e.body.isSleeping()) e.dirty = true;
    this.events.drainContactForceEvents(ev => { const a = this.handles.get(ev.collider1()), b = this.handles.get(ev.collider2()); if (a?.car || b?.car) this.contacts.push({ a, b, f: ev.maxForceMagnitude() }); });
  }
  update(dt) {
    const G = this.G, two = G.gfx.n > 1, far = !!G.net?.guest; for (const f of this.anim) f(G.time); this.placer.follow(two);
    for (let i = this.queue.length - 1; i >= 0; i--) { const q = this.queue[i]; if ((q.t -= dt) <= 0) { this.queue.splice(i, 1); this.#destroy(q); } }
    for (const e of this.ents) { if (e.dirty) { e.dirty = false; if (e.alive || !e.dead) { const p = e.body.translation(), r = e.body.rotation(); e.pos.set(p.x, p.y, p.z); if (p.y < -30) this.damageEnt(e, 99); _q.set(r.x, r.y, r.z, r.w); e.herd.put(e.i, _m.compose(_v.set(0, -e.half[1], 0).applyQuaternion(_q).add(e.pos), _q, _s)); } else e.herd.hide(e.i); if (e.alive) e.dead = false; }
      if (e.burn > 0) { e.burn -= dt; if (Math.random() < dt * 22) { _v.set(e.pos.x + rand(-1, 1) * e.r * .5, e.pos.y + rand(.3, 1.4), e.pos.z + rand(-1, 1) * e.r * .5); G.fx.fire(_v, _w.set(0, 1.6, 0), e.kind === 'tank' ? 1.8 : 1); } if (Math.random() < dt * 9) G.fx.smoke(_v.set(e.pos.x + rand(-1, 1), e.pos.y + 2.4, e.pos.z + rand(-1, 1)), _w.set(.8, 3.2, .4), { size: e.kind === 'tank' ? 3 : 1.7, life: 3.6, color: 0x15130f, alpha: .6, rise: 1.4 }); } }
    for (let i = this.falling.length - 1; i >= 0; i--) { const f = this.falling[i]; f.v += dt * 2.6 * Math.sin(Math.max(.12, f.a)); f.a += f.v * dt; const end = Math.PI / 2 - .04; if (f.a >= end) { f.a = end; this.falling.splice(i, 1); for (let j = 1; j <= (f.len < 4 ? 2 : 5); j++) { const p = f.e.pos.clone().addScaledVector(f.dir, f.len * j / (f.len < 4 ? 2 : 5)); p.y = ground(p.x, p.z) + .3; G.fx.dust(p, V3(rand(-2, 2), 1.5, rand(-2, 2)), 2.2); } const tip = f.e.pos.clone().addScaledVector(f.dir, f.len); tip.y = ground(tip.x, tip.z) + .6; if (f.len > 2) { G.audio.play('metal', tip, 1.2, .5); G.shake?.(tip, .8); G.fx.debris(tip, V3(0, 4, 0), 16, map.soil.bits); } if (f.e.kind === 'tower') { this.explode(tip, 6, 22, null, { fx: false }); } } f.e.mesh.quaternion.setFromAxisAngle(f.axis, f.a).multiply(f.q0); if (f.a === end) this.#shadow(f.e, 'staticCasters'); }
    for (const p of this.pickups) {
      if (!p.active) { if (!p.off && !far && (p.t -= dt) <= 0) this.#lay(p); } p.pop = Math.min(1, p.pop + dt * 2.5); const s = p.active ? 1.12 * (1 + .25 * Math.sin(p.pop * Math.PI)) * smooth(0, .6, p.pop) : .0001; p.item.on = p.active; if (!p.active) continue;
      if (two || inView(p.item.sphere)) { _v.copy(p.pos).y += Math.sin(G.time * 2 + p.pos.x) * .14; this.pickBatch.setMatrixAt(p.part.i, _m.compose(_v, _q.setFromAxisAngle(UP, G.time * 1.6 + p.pos.z), _w.setScalar(s))); p.item.sphere.center.copy(_v); G.fx.glow(_v, p.color, 3.4, .30); }
      // boosts come back later than ammunition; the fewer cars are left the rarer the repairs, so that every duel ends
      if (!far) for (const c of G.cars) if (c.alive && Math.abs(c.pos.x - p.pos.x) < 3.1 && Math.abs(c.pos.z - p.pos.z) < 3.1 && Math.abs(c.pos.y - p.pos.y) < 3 && G.takePickup(c, p)) { p.t = RULES.pickupRespawn * (p.type === 'repair' ? 12 / G.cars.filter(k => k.alive).length : p.type === 'special' || BOOST[p.type] ? 2.4 : 1) * rand(.8, 1.3); this.#taken(p, c); G.net?.took(this.pickups.indexOf(p), c); break; }
    }
  }
}
