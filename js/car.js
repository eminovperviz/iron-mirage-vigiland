// A driveable, dentable car: ray-cast suspension with arcade handling on top of a rigid body.
import * as THREE from 'three';
import { RAPIER } from './world.js';
import { buildVehicle, BLOCK } from './vehicles.js';
import { map } from './map.js';
import { PHYS, RULES, CARS, BOOST, GROUP, WEAPON_ORDER, tuned } from './config.js';
import { clamp, lerp, damp, smooth, V3, rand, noise2 } from './util.js';

let nextId = 1;
const a = V3(), b = V3(), c = V3(), n = V3(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), c2 = V3(), WHITE = new THREE.Color(1, .86, .62), RED = new THREE.Color(1, .06, .02), UP = V3(0, 1, 0), STILL = { x: 0, y: 0, z: 0, w: 1 };

const turn = (Q, w, t) => { const l = w.length() * t; if (l > 1e-5) Q.premultiply(q2.setFromAxisAngle(c2.copy(w).normalize(), l)).normalize(); }; // as this much spin turns it in t seconds
const EMPTY = Object.fromEntries(WEAPON_ORDER.map(k => [k, 0]));
// Where a wheel touches in the second step of the same picture: still on the plane it found in the first, half a metre further at most. A new ray costs ten times as much
const HIT = { dist: 0, point: V3(), normal: null }; const again = (w, o, d, max) => { const k = d.dot(w.n), t = k < -.05 ? (w.p.dot(w.n) - o.dot(w.n)) / k : -1; if (!(t >= 0 && t <= max)) return null; HIT.dist = t; HIT.normal = w.n; HIT.point.copy(o).addScaledVector(d, t); return HIT; };
// three.js works out where every part is right before it draws; the guns have asked for that already
const once = function (force) { if (this.done) this.done = false; else THREE.Object3D.prototype.updateMatrixWorld.call(this, force); };
export class Car {
  constructor(G, kind, view = null, up, look) { // view: the player who drives it, null for a computer driver. up: the levels of its figures
    this.G = G; this.id = nextId++; this.def = tuned(CARS[kind], up); this.special = this.def.special; this.kind = kind; this.view = view;
    const m = this.model = buildVehicle(G, look || this.def.id), s = m.spec; this.spec = s; this.jet = JET[look?.split('+')[1]] || NIT; this.group = m.group; this.chassis = m.chassis; this.gunMount = m.gunMount; this.roofMount = m.roofMount;
    this.group.updateMatrixWorld = once; G.scene.add(this.group); for (const o of m.casters) G.gfx.dynCasters.add(o);
    this.pos = V3(); this.vel = V3(); this.fwd = V3(0, 0, 1); this.up = V3(0, 1, 0); this.left = V3(1, 0, 0); this.quat = new THREE.Quaternion(); this.ang = V3(); this.p0 = V3(); this.p1 = V3(); this.q0 = new THREE.Quaternion(); this.q1 = new THREE.Quaternion(); this.prevVel = V3(); this.spot = V3();
    this.radius = Math.hypot(s.half[0], s.half[2]) * .92; this.height = s.half[1] * 2; this.maxHp = this.hp = this.def.armor * RULES.hpScale[G.opts.heal]; this.alive = true; this.nitro = 60; this.nitroOn = false; this.grounded = false; this.airTime = 0; this.frozen = 0; this.speed = 0; this.target = null; this.steer = 0; this.dead = 0; this.flip = this.fore = this.aft = 0; this.throttleVis = 0; this.pitch = 0; this.roll = 0; this.ramT = 0; this.crashT = 0; this.slip = 0; this.brake = false;
    this.input = { throttle: 0, steer: 0, handbrake: false, nitro: false, gun: false, fire: false, special: false }; this.w = { slots: { ...EMPTY, homing: 2, rocket: 2 }, cur: 'homing', heat: 0, hot: false, special: 1, charge: 0, cd: 0 };
    this.wheels = m.wheels.map(w => ({ ...w, comp: .35, hit: false, y: w.r, p: V3(), n: V3(0, 1, 0), hard: false }));
    this.lostAt = [.72, .5, .28]; this.boost = { power: 0, jam: 0 }; this.shield = this.shieldT = this.shAge = this.shock = 0; this.shHits = []; // seconds left; what the shield still takes
    const M = this.def.mass, h = s.half, com = { x: 0, y: s.tyre.f.r * .9, z: s.extraAxle ? (s.tyre.f.z + s.tyre.r.z) / 2 : 0 }; this.mass = M; // over the middle of the springs, or a truck on three axles sits on its tail
    const w = 2 * h[0], l = 2 * h[2], t = 2 * h[1], I = { x: M / 12 * (l * l + t * t) * .75, y: M / 12 * (l * l + w * w) * .75, z: M / 12 * (w * w + t * t) * 1.5 };
    this.body = G.world.phys.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setCanSleep(false).setLinearDamping(.02).setAngularDamping(.5).setAdditionalMassProperties(M, com, I, { x: 0, y: 0, z: 0, w: 1 })); this.com = V3(0, com.y, com.z);
    this.cols = [RAPIER.ColliderDesc.roundCuboid(h[0] - .12, h[1] - .12, h[2] - .12, .12).setTranslation(0, s.cy, 0)].map(d => { const k = G.world.phys.createCollider(d.setDensity(0).setFriction(.25).setRestitution(.12).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS).setCollisionGroups(GROUP.car), this.body); G.world.handles.set(k.handle, { car: this }); return k; });
  }
  get own() { return !!this.view && !this.view.far; } // driven by a player at this screen
  place(x, z, yaw, dy = .25) { return this.#put({ x, y: this.G.world.ground(x, z) + dy, z }, q.setFromAxisAngle(UP, yaw)); }
  #put(p, r) { this.body.setTranslation(p, true); this.body.setRotation({ x: r.x, y: r.y, z: r.z, w: r.w }, true); this.body.setLinvel({ x: 0, y: 0, z: 0 }, true); this.body.setAngvel({ x: 0, y: 0, z: 0 }, true); this.#read(); this.p0.copy(this.p1); this.q0.copy(this.q1); this.#frame(1); this.render(1, 0); return this; }
  #read() { const t = this.body.translation(), r = this.body.rotation(), v = this.body.linvel(), w = this.body.angvel(); this.p1.set(t.x, t.y, t.z); this.q1.set(r.x, r.y, r.z, r.w); this.vel.set(v.x, v.y, v.z); this.ang.set(w.x, w.y, w.z); this.#axes(this.q1); this.pos.copy(this.p1).addScaledVector(this.up, this.spec.cy); }
  #axes(Q) { this.quat.copy(Q); this.fwd.set(0, 0, 1).applyQuaternion(Q); this.up.set(0, 1, 0).applyQuaternion(Q); this.left.set(1, 0, 0).applyQuaternion(Q); }
  #frame() { }

  pre(dt, fresh = true) { // before the physics step
    const G = this.G, B = this.body, d = this.def, I = this.input, P = PHYS; this.#read(); this.prevVel.copy(this.vel); this.p0.copy(this.p1); this.q0.copy(this.q1);
    this.frozen = Math.max(0, this.frozen - dt); this.ramT -= dt; this.crashT -= dt; this.#boosts(dt); const ctrl = this.alive && this.frozen <= 0, th = ctrl ? clamp(I.throttle, -1, 1) : 0, st = ctrl ? clamp(I.steer, -1, 1) : 0, hb = ctrl && I.handbrake;
    this.steer = damp(this.steer, st, P.steerRate * 1.6, dt);
    // suspension
    let hits = 0; n.set(0, 0, 0); const m4 = this.mass / 4;
    for (const w of this.wheels) {
      const y0 = w.r + .5; a.set(w.x, y0, w.z).applyQuaternion(this.q1).add(this.p1); b.copy(this.up).negate(); const free = y0 + P.gravity / P.suspStiff; const h = this.up.y > .15 ? fresh || !w.hit ? G.world.ray(a, b, free, { ignore: this, cars: false }) : again(w, a, b, free) : null; w.hit = !!h;
      if (!h) { w.comp = damp(w.comp, 0, 8, dt); continue; } hits++; const nn = h.normal.y < 0 ? h.normal.negate() : h.normal; n.add(nn); w.n.copy(nn); w.p.copy(h.point); if (h.normal !== w.n) w.stat = !!h.ent || !this.#onTerrain(h.point); const comp = free - h.dist; b.copy(h.point).sub(a.copy(this.com).applyQuaternion(this.q1).add(this.p1)); const pv = a.copy(this.ang).cross(b).add(this.vel).dot(this.up);
      let F = P.suspStiff * comp - P.suspDamp * 1.25 * pv; if (comp > .62) F += (comp - .62) * 260; F = clamp(F, 0, 95) * m4 * dt; w.comp = comp; if (!this.ghost) B.applyImpulseAtPoint({ x: nn.x * F * .35 + this.up.x * F * .65, y: nn.y * F * .35 + this.up.y * F * .65, z: nn.z * F * .35 + this.up.z * F * .65 }, { x: h.point.x, y: h.point.y, z: h.point.z }, true);
    }
    const g = hits / 4; this.grounded = hits >= 2; if (this.grounded) { if (this.airTime > .55 && this.alive) { G.audio.play('land', this.pos, clamp(this.airTime * .6, .3, 1)); for (const w of this.wheels) if (w.hit) G.fx.dust(w.p, V3(rand(-2, 2), 1.4, rand(-2, 2)), 1.6); if (this.view) this.view.bump(clamp(this.airTime * .28, .11, .55)); } this.airTime = 0; } else this.airTime += dt; if (this.ghost) { this.#follow(dt, th); return; }
    const v = B.linvel(); a.set(v.x, v.y, v.z); const w = B.angvel(); b.set(w.x, w.y, w.z);
    if (this.grounded) {
      n.normalize(); const f = c.copy(this.fwd).addScaledVector(n, -this.fwd.dot(n)).normalize(), l = V3().crossVectors(n, f); let vf = a.dot(f); const vl = a.dot(l); this.speed = vf; const boost = ctrl && I.nitro && this.nitro > (this.nitroOn ? 0 : RULES.nitroMin) && th > 0; this.nitroOn = boost; const top = d.speed * (boost ? RULES.nitroBoost : 1);
      let acc = 0; if (th > 0) acc = vf < 0 ? d.accel * 2.2 : d.accel * (boost ? 2.1 : 1) * th * clamp(1.15 - Math.pow(Math.max(0, vf) / top, 1.6), 0, 1); else if (th < 0) acc = vf > 1 ? -d.accel * 2.1 : vf > -d.speed * .45 ? -d.accel * .8 : 0;
      this.brake = th < 0 && vf > 1; acc *= g; vf += acc * dt; const drag = (this.frozen > 0 ? .15 : th === 0 ? .85 : .12) + (hb ? 1.1 : 0) + (vf > top ? .8 : 0) + (this.alive ? 0 : 1.6); vf *= Math.exp(-drag * dt);
      const grip = (hb ? 1.5 : d.grip) * (this.frozen > 0 ? .12 : 1) * (this.alive ? 1 : .35) * (map.grip?.(this.p1.x, this.p1.z) ?? 1) * lerp(1, .8, clamp(Math.abs(vl) / 16, 0, 1)); const dl = -vl * (1 - Math.exp(-grip * dt)) * g; this.slip = vl; a.addScaledVector(f, vf - this.speed).addScaledVector(l, dl); if (hb && Math.abs(vl) > 3 && th > 0) a.addScaledVector(f, d.accel * .35 * dt);
      if (this.alive) { const s = Math.abs(vf), tr = this.steer * d.turn * smooth(0, 7.5, s) * lerp(1, .62, clamp(s / d.speed, 0, 1)) * Math.sign(vf || 1) * (hb ? 1.5 : 1), wu = b.dot(this.up); b.addScaledVector(this.up, (tr - wu) * (1 - Math.exp(-(this.frozen > 0 ? .3 : 9) * dt))); }
      if (Math.abs(vf) < 1.2 && th === 0) a.multiplyScalar(Math.exp(-5 * dt)); a.y -= Math.abs(vf) * .035 * dt * 60 * .12;
      this.pitch = damp(this.pitch, clamp(-acc * .0022, -.05, .06), 6, dt); this.roll = damp(this.roll, clamp(this.steer * vf * .0024, -.09, .09), 5, dt);
    } else {
      this.nitroOn = false; this.slip = 0; this.speed = a.dot(this.fwd); const t = b.dot(this.left); if (this.alive) { c.crossVectors(this.up, UP); b.addScaledVector(c, P.airControl * 1.6 * dt * (this.airTime > .25 ? 1 : 0)); b.addScaledVector(this.up, this.steer * 1.4 * dt); b.multiplyScalar(Math.exp(-1.1 * dt)); }
      this.pitch = damp(this.pitch, 0, 4, dt); this.roll = damp(this.roll, 0, 4, dt);
    }
    // a car that cannot help itself: on its side, hanging on a wreck with its wheels in the air, or wedged, so that a real push in either gear does not get it going. A phone has no key for this
    const pace = a.length(), here = this.p1.distanceTo(this.spot) < 1.5, push = (t, on) => on && pace < 2 ? t + dt : t < .5 ? 0 : t; if (!here) { this.spot.copy(this.p1); this.fore = this.aft = 0; } this.fore = push(this.fore, th > 0); this.aft = push(this.aft, th < 0); this.flip = (this.up.y < .5 ? pace < 7 : here && th && hits < 3) ? this.flip + dt : 0;
    if (this.alive && (this.flip > 1.1 || this.fore > .5 && this.aft > .5) && (this.up.y < .5 || Math.max(this.flip, this.fore + this.aft) > 6 || !G.cars.some(o => o !== this && o.alive && o.p1.distanceTo(this.p1) < 6))) { this.reset(this.up.y < .5); return; } // to be held by another car is part of the game, for a while
    // soft arena wall
    const x = this.p1.x, z = this.p1.z, R = Math.pow(x ** 4 + z ** 4, .25); if (R > P.arenaRadius) { const k = (R - P.arenaRadius), il = 1 / Math.hypot(x, z); a.x -= x * il * k * 2.6 * dt; a.z -= z * il * k * 2.6 * dt; if (R > P.arenaRadius + 16) { const o = a.x * x * il + a.z * z * il; if (o > 0) { a.x -= x * il * o; a.z -= z * il * o; } } }
    if (this.p1.y < G.world.ground(x, z) - 4) { this.place(x * .9, z * .9, 0, 2); return; }
    this.#ahead(a); const L = b.length(); if (L > 9) b.multiplyScalar(9 / L); B.setLinvel({ x: a.x, y: a.y, z: a.z }, true); B.setAngvel({ x: b.x, y: b.y, z: b.z }, true);
    if (this.nitroOn) this.nitro = Math.max(0, this.nitro - RULES.nitroDrain * dt); else this.nitro = Math.min(RULES.nitroMax, this.nitro + RULES.nitroRegen * dt);
  }
  // ---- a car that is driven on the other device, when two play in two places: it goes where that one says it is, and what it meets here on its way still feels like a car
  // as it was when the player had to leave, see catchUp in online.js
  recall([hp, shield, shieldT, power, jam, nitro, frozen], special, cur, slots, p, r) {
    if (r.lengthSq() > .5) this.#put(p, r.normalize()); if (this.ghost) this.haunt(); this.hp = clamp(hp, .01, this.maxHp); this.shield = Math.max(0, shield); this.shieldT = shieldT; this.boost.power = power; this.boost.jam = jam; this.nitro = clamp(nitro, 0, 100); this.frozen = clamp(frozen, 0, 9); Object.assign(this.w, { special, cur, slots: { ...this.w.slots, ...slots } }); this.view?.cut(); this.#look();
  }
  haunt() { this.ghost = { p: V3().copy(this.p1), q: new THREE.Quaternion().copy(this.q1), v: V3(), w: V3(), t: 0, soft: 0, jump: true }; this.body.setGravityScale(0, true); }
  told(p, Q, v, w, age) { // where it was `age` seconds ago; from there it has gone on as it went, round its bend
    const g = this.ghost, k = w.y * age; g.v.copy(v).applyAxisAngle(UP, k / 2); g.p.copy(p).addScaledVector(g.v, age); g.v.applyAxisAngle(UP, k / 2); g.w.copy(w); turn(g.q.copy(Q), w, age); if (!this.grounded) { g.p.y -= PHYS.gravity / 2 * age * age; g.v.y -= PHYS.gravity * age; } g.t = 0;
  }
  #follow(dt, th) {
    const g = this.ghost, B = this.body, d = this.def; g.soft -= dt; if ((g.t += dt) > .3) { const k = Math.exp(-4 * dt); g.v.multiplyScalar(k); g.w.multiplyScalar(k); } else if (!this.grounded) g.v.y -= PHYS.gravity * dt; // no news: it rolls to a stop
    g.v.applyAxisAngle(UP, g.w.y * dt); g.p.addScaledVector(g.v, dt); turn(g.q, g.w, dt); a.copy(g.p).sub(this.p1);
    if (g.jump || a.lengthSq() > 49) { g.jump = false; this.p1.copy(g.p); this.p0.copy(g.p); this.q1.copy(g.q); this.q0.copy(g.q); this.#axes(g.q); this.pos.copy(g.p).addScaledVector(this.up, this.spec.cy); B.setTranslation(g.p, true); B.setRotation(g.q, true); B.setLinvel(g.v, true); B.setAngvel(g.w, true); return; } // too far off to be driven there
    const k = g.soft > 0 ? 3 : 11; a.multiplyScalar(k).clampLength(0, 22).add(g.v); if (g.soft > 0) a.lerpVectors(this.vel, a, 1 - Math.exp(-9 * dt)); // it has just run into another car: for a moment that decides
    q.copy(this.q1).invert().premultiply(g.q); if (q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); const s = Math.hypot(q.x, q.y, q.z), r = s > 1e-4 ? 2 * Math.atan2(s, q.w) / s * k : 0; b.set(q.x, q.y, q.z).multiplyScalar(r).clampLength(0, 9).add(g.w); if (g.soft > 0) b.lerpVectors(this.ang, b, 1 - Math.exp(-9 * dt)); B.setLinvel(a, true); B.setAngvel(b, true);
    this.speed = this.vel.dot(this.fwd); this.slip = this.grounded ? this.vel.dot(this.left) : 0; const on = this.grounded ? 1 : 0; this.pitch = damp(this.pitch, clamp(-th * d.accel * .0013, -.05, .06) * on, 6, dt); this.roll = damp(this.roll, clamp(this.steer * this.speed * .0024, -.09, .09) * on, 5, dt);
  }
  // A fast car must not end up inside a wall, or behind a thin one. The physics can look for that along the whole way of every step, but this costs as much as all the rest of it: so only at the speed that nitro gives, and with something solid in front.
  #ahead(v) {
    if (this.odd = !(this.odd ?? this.id % 2)) return; const s = v.length(), B = this.body; let on = false; // every other step, for the next four
    if (s > 36) { const h = this.spec.half; this.probe ||= new RAPIER.Ball(Math.min(h[0], h[1]) * .95); on = !!this.G.world.phys.castShape(this.pos, STILL, v, this.probe, .3, h[2] / s + PHYS.step * 4, false, undefined, GROUP.solid, undefined, B); }
    if (on !== this.ccd) B.enableCcd(this.ccd = on);
  }
  #onTerrain(p) { return Math.abs(p.y - this.G.world.ground(p.x, p.z)) < .25; }
  reset(stay = true) { // upright again, on the nearest piece of ground with room for the car and to drive off. Elsewhere only under the open sky: a hull or a building has room as well, but no way out
    const W = this.G.world, { half: h, cy } = this.spec, y = Math.atan2(this.fwd.x, this.fwd.z), Q = new THREE.Quaternion().setFromAxisAngle(UP, y), box = new RAPIER.Cuboid(h[0], h[1] + .3, h[2] + 1.5); let { x, z } = this.p1; this.flip = this.fore = this.aft = this.airTime = 0;
    for (let i = stay ? 0 : 1; i < 97; i++) { const r = Math.ceil(i / 8) * 1.5, A = y + i * Math.PI / 4, X = this.p1.x + Math.sin(A) * r, Z = this.p1.z + Math.cos(A) * r, g = W.ground(X, Z); if (!W.phys.intersectionWithShape({ x: X, y: g + cy + .6, z: Z }, Q, box, undefined, undefined, undefined, this.body, c => c !== W.floor) && (!i && this.pos.y < g + 2 || !W.ray({ x: X, y: g + 40, z: Z }, { x: 0, y: -1, z: 0 }, 39, { cars: false }))) { x = X; z = Z; break; } }
    this.place(x, z, y, .9);
  }
  post() { this.#read(); }

  impulse(dv, spin = 0) { if (this.ghost) return; const v = this.body.linvel(), k = clamp(1700 / this.mass, .45, 1.35); this.body.setLinvel({ x: v.x + dv.x * k, y: v.y + dv.y * k, z: v.z + dv.z * k }, true); if (spin) { const w = this.body.angvel(); this.body.setAngvel({ x: w.x + rand(-1, 1) * spin * k, y: w.y + rand(-1, 1) * spin * k * .6, z: w.z + rand(-1, 1) * spin * k }, true); } }
  muzzle(which, out) { const o = which === 'roof' ? this.roofMount : this.gunMount; out.copy(o.position); if (which === 'roof') out.y += .35; else out.z += .75; return out.applyQuaternion(this.group.quaternion).add(this.group.position); }
  // Take a shield, double damage or a jammer; a fresh one starts the time again.
  give(type) {
    const B = BOOST[type], left = type === 'shield' ? Math.min(this.shield / (this.maxHp * B.share), this.shieldT / B.time) : this.boost[type] / B.time; if (left > .9) return false;
    if (type === 'shield') { if (!(this.shield > 0)) { this.shAge = 0; this.shHits = []; } this.shield = this.maxHp * B.share; this.shieldT = B.time; } else this.boost[type] = B.time; return true;
  }
  #boosts(dt) {
    const b = this.boost; b.power = Math.max(0, b.power - dt); b.jam = Math.max(0, b.jam - dt); this.shock = Math.max(0, this.shock - dt); if (!(this.shield > 0)) return;
    this.shAge += dt; for (const h of this.shHits) h.t += dt; if ((this.shieldT -= dt) <= 0) this.#shieldEnd(false);
  }
  #shieldEnd(broken) { this.shield = 0; this.G.fx.shieldOff(this, broken); this.G.audio.play('shieldDown', this.pos, broken ? 1 : .45, broken ? 1 : 1.35); this.G.onShield(this, broken); }
  freeze(t) { const N = this.G.net; if (N?.guest) return; this.frozen = Math.max(this.frozen, t); N?.froze(this, t); }
  repair(k) { this.hp = Math.min(this.maxHp, this.hp + k); this.#look(); this.G.net?.fixed(this); }
  die(by) { if (this.alive) this.#die(by); } // the other device has said so
  #look() { const d = this.alive ? clamp(1 - this.hp / this.maxHp, 0, 1) : 1; for (let i = 0; i < 2; i++) this.model.mats[i].userData.u.uDmg.value = this.alive ? smooth(.15, 1, d) * .62 : 1; }

  damage(amount, attacker, point, kind) {
    const G = this.G, full = amount; if (!this.alive || amount <= 0 || G.net?.guest || G.state === 'end' && this.view || G.ally(this, attacker)) return; // online the device of the host counts, and the other one is told
    if (this.view) amount *= !attacker || attacker === this ? RULES.ownDmg : attacker.view ? 1 : RULES.diff[G.opts.diff].dmg; // rivals hurt each other in full, and so do two players
    this.take(amount, full, attacker, point, kind);
  }
  take(amount, full, attacker, point, kind) { // full: before the difficulty made less of it
    const G = this.G, N = G.net; this.lastHitBy = attacker || this.lastHitBy; this.hitT = G.time;
    if (this.shield > 0) { this.shield -= amount; N?.hit(this, amount, full, attacker, point, kind, this.shield > 0 ? 1 : 2); G.onHit(this, amount, attacker, kind, true); if (point) G.fx.shieldHit(this, point); if (this.shield > 0) G.audio.play('shieldHit', this.pos, clamp(.35 + amount * .03, .35, 1), rand(.9, 1.15)); else this.#shieldEnd(true); return; } // it swallows the hit that breaks it too
    amount = Math.min(amount, this.hp); this.hp -= amount; N?.hit(this, amount, full, attacker, point, kind, 0); G.onHit(this, amount, attacker, kind); this.#look();
    if (point && full > 4) this.dent(point, clamp(full / this.maxHp * 1.9, .03, .30)); const f = this.hp / this.maxHp; while (this.lostAt.length && f < this.lostAt[0] && this.model.parts) { this.lostAt.shift(); this.shed(this.model.lose()); }
    if (N?.guest) this.hp = Math.max(this.hp, .01); else if (this.hp <= 0) this.#die(attacker);
  }
  dent(point, amt) {
    this.group.done = false; this.group.updateMatrixWorld(); const p = this.group.worldToLocal(a.copy(point)), h = this.spec.half; p.set(clamp(p.x, -h[0], h[0]), clamp(p.y, .3, this.spec.cy + h[1]), clamp(p.z, -h[2], h[2])); if (Math.abs(p.x) < h[0] * .8 && Math.abs(p.z) < h[2] * .9 && p.y < this.spec.cy + h[1] * .7) p.x = Math.sign(p.x || 1) * h[0]; b.set(-p.x, (this.spec.cy - p.y) * .6, -p.z * .5).normalize(); const R = .55 + amt * 1.6; if (this.model.dint) return this.model.dint(p, b, amt, R);
    for (const g of this.model.dents) {
      const P = g.attributes.position, N = g.attributes.normal, A = P.array, B = N.array, K = g.boxes; let from = -1, to = 0; const send = () => { if (from < 0) return; for (const t of [P, N]) { t.addUpdateRange(from, to - from); t.needsUpdate = true; } };
      for (let o = 0, n = 0; n < A.length; o += 6, n += BLOCK) {
        const u = Math.max(K[o] - p.x, 0, p.x - K[o + 3]), v = Math.max(K[o + 1] - p.y, 0, p.y - K[o + 4]), w = Math.max(K[o + 2] - p.z, 0, p.z - K[o + 5]); if (u * u + v * v + w * w > R * R) continue; let hit = false;
        for (let i = n, e = Math.min(n + BLOCK, A.length); i < e; i += 3) { const x = A[i] - p.x, y = A[i + 1] - p.y, z = A[i + 2] - p.z, d = x * x + y * y + z * z; if (d > R * R) continue; hit = true; const f = 1 - Math.sqrt(d) / R, X = A[i], Y = A[i + 1], Z = A[i + 2], j = noise2(X * 7 + Z * 5, Y * 7 - Z * 4) - .5, k2 = noise2(Z * 8 + 3, Y * 6 + X * 5) - .5, k = amt * f * f * (3 - 2 * f) * (1 + j * 1.3); A[i] += b.x * k + k2 * amt * f * .25; A[i + 1] += b.y * k + j * amt * f * .22; A[i + 2] += b.z * k + j * amt * f * .25; B[i] += j * f * 1.3; B[i + 1] += k2 * f * 1.3; B[i + 2] += (j - k2) * f; const l = Math.hypot(B[i], B[i + 1], B[i + 2]) || 1; B[i] /= l; B[i + 1] /= l; B[i + 2] /= l; for (let q = 0; q < 3; q++) { if (A[i + q] < K[o + q]) K[o + q] = A[i + q]; if (A[i + q] > K[o + 3 + q]) K[o + 3 + q] = A[i + q]; } }
        if (!hit) continue; if (from >= 0 && n - to > BLOCK * 2) { send(); from = -1; } if (from < 0) from = n; to = Math.min(n + BLOCK, A.length); // a short gap costs less than another transfer
      }
      send();
    }
  }
  shed(mesh, power = 1) { // throw a part off
    if (!mesh) return; mesh.updateWorldMatrix(true, false); const g = mesh.geometry; g.boundingBox || g.computeBoundingBox(); const ctr = g.boundingBox.getCenter(V3()), o = new THREE.Group(); mesh.matrixWorld.decompose(o.position, o.quaternion, o.scale); o.position.copy(mesh.localToWorld(ctr.clone())); mesh.parent.remove(mesh); mesh.position.copy(ctr).negate(); mesh.quaternion.identity(); o.add(mesh); mesh.castShadow = mesh.receiveShadow = true; this.G.gfx.dynCasters.add(mesh); this.G.scene.add(o); this.G.loose.push({ o, mesh, v: this.vel.clone().multiplyScalar(.6).add(V3(rand(-3, 3), rand(4, 8) * power, rand(-3, 3))), w: V3(rand(-8, 8), rand(-8, 8), rand(-8, 8)), t: 0, r: Math.min(.5, g.boundingBox.getSize(V3()).length() * .22) }); this.G.fx.spark(o.position, UP, 10);
  }
  #die(attacker) {
    const G = this.G; this.alive = false; this.hp = 0; this.dead = 0; this.frozen = this.boost.power = this.boost.jam = 0; this.#look(); this.model.mats[1].userData.u.uGlow.value = 0; this.roofMount.visible = this.gunMount.visible = false; while (this.model.parts) this.shed(this.model.lose(), 1.6);
    for (const i of [0, 3]) { this.wheels[i].gone = true; this.shed(this.model.loseWheel(i), 1.7); } G.net?.died(this, attacker); G.onKill(this, attacker); G.world.explode(this.pos.clone(), 9, 14, attacker, { kind: 'wreck', size: 2.3, force: .7 }); this.impulse(V3(rand(-2, 2), 8.5, rand(-2, 2)), 4.5); G.fx.debris(this.pos, V3(0, 9, 0), 26, this.spec.col); this.dent(a.copy(this.pos).addScaledVector(this.fwd, 2), .4); this.dent(a.copy(this.pos).addScaledVector(this.fwd, -2).add(UP), .4); // counted before the blast: whoever the wreck takes along went second
  }

  render(alpha, dt) {
    const g = this.group, G = this.G; let lift = 0; for (const w of this.wheels) if (!w.gone && w.hit !== false) lift = Math.max(lift, w.comp - .348 - TRAVEL); this.lift = damp(this.lift || 0, Math.min(lift, .3), 13, dt || 1); g.position.lerpVectors(this.p0, this.p1, alpha); g.position.y += this.lift; g.quaternion.slerpQuaternions(this.q0, this.q1, alpha); this.chassis.rotation.x = this.pitch; this.chassis.rotation.z = -this.roll; this.chassis.position.y = -Math.abs(this.roll) * .2;
    for (const w of this.wheels) { if (w.gone) continue; const y = w.r + clamp(w.comp - .348, -.26, TRAVEL); w.y = damp(w.y, y, 26, dt || 1); const lock = this.input.handbrake && !w.front && this.alive; w.spin += (lock ? 0 : (this.speed + (this.nitroOn ? 5 : 0)) / w.r) * (dt || 0); this.model.turn(w, w.y, w.front ? this.steer * .52 : 0); }
    const sh = this.model.shade; sh.material.opacity = damp(sh.material.opacity, this.grounded ? 1 : 0, 12, dt); sh.visible = sh.material.opacity > .02;
    this.model.mats.forEach(m => { const u = m.userData.u.uIce; u.value = damp(u.value, this.frozen > 0 ? 1 : 0, 5, dt); });
  }
  effects(dt) { // particles, skids, lights
    const G = this.G, fx = G.fx, s = Math.abs(this.speed), eye = G.eye(this.pos), near = this.pos.distanceToSquared(eye) < 130 * 130; if (!this.alive) { this.dead += dt; if (this.dead < 16 && near) { if (Math.random() < dt * 26) fx.fire(a.copy(this.pos).add(b.set(rand(-.8, .8), rand(-.2, .5), rand(-1.6, 1.6))), c.set(0, 1.8, 0), 1.1); if (Math.random() < dt * 11) fx.smoke(a.copy(this.pos).add(b.set(rand(-.6, .6), 1.1, rand(-1, 1))), c.set(.6, 3, .3), { size: 1.8, life: 3.2, color: 0x12100e, alpha: .62, rise: 1.3 }); } return; }
    if (!near) return;
    if (this.shield > 0) fx.shield(this, this.shield / (this.maxHp * BOOST.shield.share), this.shAge, this.shHits, clamp(this.shieldT / 1.5, 0, 1)); if (this.shock > 0) fx.crackle(this, dt, Math.min(1, this.shock)); if (this.boost.power > 0) fx.embers(this, dt);
    if (this.boost.jam > 0) { fx.crackle(this, dt, .22, 2); if ((this.jamT = (this.jamT || 0) - dt) <= 0) { this.jamT = 1.5; fx.ring(this.pos, 4.5, JAM, .8); } }
    this.wheels.forEach((w, i) => { if (w.front && Math.abs(this.slip) < 5) { fx.skid(this.id * 4 + i, w.p, w.n, w.w, 0); return; } const hard = w.hit && (w.stat || G.terrain.isHard(w.p.x, w.p.z)), slide = clamp((Math.abs(this.slip) - 2.5) / 6, 0, 1) + (this.input.handbrake && s > 5 ? .6 : 0) + (this.brake && s > 8 ? .4 : 0) + (this.nitroOn && s < 14 ? .5 : 0); fx.skid(this.id * 4 + i, w.p, w.n, w.w * .8, !w.hit || s < 1 ? 0 : hard ? clamp(slide, 0, .85) : clamp(.16 + slide * .5, 0, .6)); if (w.hit && Math.random() < dt * (hard ? slide * 16 : clamp(s / 20, 0, 1) * 15 + slide * 18)) { if (hard) fx.smoke(a.copy(w.p), b.copy(this.vel).multiplyScalar(.15).add(c.set(0, .7, 0)), { size: .9, life: 1.1, color: 0xb5b0a8, alpha: .3 * slide + .05, rise: .5 }); else fx.dust(w.p, b.copy(this.vel).multiplyScalar(.22).add(c.set(rand(-.6, .6), .9, rand(-.6, .6))), .5 + s * .03 + slide * .6); } });
    const f = this.hp / this.maxHp, h = this.spec.half; if (f < .5 && Math.random() < dt * lerp(16, 5, f * 2)) fx.smoke(a.set(rand(-.3, .3), this.spec.cy + h[1] * .5, h[2] * .75).applyQuaternion(this.group.quaternion).add(this.group.position), b.copy(this.vel).multiplyScalar(.4).add(c.set(0, 1.9, 0)), { size: 1.1, life: 1.7, color: f < .25 ? 0x17130f : 0x5a5650, alpha: .5, rise: 1.2 }); if (f < .25 && Math.random() < dt * 14) fx.fire(a.set(rand(-.4, .4), this.spec.cy + h[1] * .45, h[2] * .7).applyQuaternion(this.group.quaternion).add(this.group.position), b.copy(this.vel).multiplyScalar(.6).add(c.set(0, 1.4, 0)), .6);
    if (this.nitroOn) for (const p of this.spec.pipes) { a.set(...p).applyQuaternion(this.group.quaternion).add(this.group.position); b.copy(this.fwd).multiplyScalar(-1); fx.glow(a, this.jet, 1.3, 1.6); if (Math.random() < dt * 60) fx.fire(a, c.copy(this.vel).addScaledVector(this.fwd, -9), .5); }
    const night = G.lamps; for (const l of this.spec.lights) { a.set(...l).applyQuaternion(this.group.quaternion).add(this.group.position); const D = b.copy(eye).sub(a).length(), k = b.dot(this.fwd) / D; if (night > .1 && k > 0) fx.glow(a, WHITE, clamp(D * .075, .6, 2.6) * (.6 + .4 * k), .15 + night * .4 * k * k, .8); } // glare keeps its size on the screen
    for (const l of this.spec.tails) { a.set(...l).applyQuaternion(this.group.quaternion).add(this.group.position); const k = -b.copy(eye).sub(a).normalize().dot(this.fwd); if (k > 0 && (night > .1 || this.brake)) fx.glow(a, RED, this.brake ? .6 : .48, (this.brake ? .4 : .24) * k, .4); }
  }
  dispose() { const G = this.G; for (const k of this.cols) G.world.handles.delete(k.handle); G.world.phys.removeRigidBody(this.body); G.scene.remove(this.group); for (const o of this.model.casters) G.gfx.dynCasters.delete(o); this.model.dispose(); this.wheels.forEach((_, i) => G.fx.skid(this.id * 4 + i, this.pos, UP, .1, 0)); }
}
const NIT = new THREE.Color(.35, .6, 1), JET = { crimson: new THREE.Color(1, .1, .1), gold: new THREE.Color(1, .62, .1), onyx: new THREE.Color(.6, .2, 1) }, JAM = new THREE.Color(.42, .46, .05);
const TRAVEL = .07; // how far a wheel may rise into its arch before the body is lifted instead
