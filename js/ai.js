// Computer driver: picks a fight, drives attack runs, avoids trouble, and shoots with a human delay and error.
import * as THREE from 'three';
import { WEAPONS, SPECIAL, RULES, PHYS, WEAPON_ORDER } from './config.js';
import { clamp, rand, wrapAngle, TAU } from './util.js';
import { light } from './gfx.js';

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
const DIRS = [0, .22, -.22, .46, -.46, .74, -.74, 1.08, -1.08, 1.5, -1.5];
const dist2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

export class Bot {
  constructor(G, car, skillKey = 'normal') {
    this.G = G; this.car = car; this.wait = rand(.024); this.skill = RULES.diff[skillKey] || RULES.diff.normal; car.aimErr = { x: 0, y: 0 };
    this.goal = new THREE.Vector3().copy(car.pos); this.enemy = null; this.mode = 'hunt'; this.pick = null; this.phase = 'charge'; this.phaseT = 0;
    this.think = rand(.3); this.sense = rand(.07); this.turn = 0; this.side = Math.random() < .5 ? -1 : 1; this.stuck = 0; this.back = 0; this.jams = 0; this.seen = 0; this.lastT = null;
    this.burst = rand(1); this.pause = 0; this.fireT = rand(1.5, 3.5); this.specT = rand(5, 13); this.cool = false; this.e = { x: rand(TAU), y: rand(TAU), t: 0 }; this.bias = new Map(); this.block = 0; this.hp = car.hp; this.rays = [0, 0, 0]; this.near = []; this.hazards = [];
    this.mark = new THREE.Vector3().copy(car.pos); this.markT = 1; this.goalD = 1e9; this.goalT = 0; this.skip = null; this.skipT = 0;
    this.temper = rand(.8, 1.2); // aggressive drivers charge in closer and flee later
  }

  update(dt) {
    if ((this.wait += dt) < .024) return; dt = this.wait; this.wait = 0; // thirty times a second is enough, however many pictures there are
    const c = this.car, I = c.input, G = this.G; if (!c.alive) { I.throttle = I.steer = 0; I.gun = I.fire = I.special = I.nitro = I.handbrake = false; return; }
    this.think -= dt; if (this.think <= 0) { this.think = rand(.28, .5); this.#decide(); }
    this.sense -= dt; if (this.sense <= 0) { this.sense = light.on ? .1 : .066; this.#steer(); }
    this.#drive(dt); this.#shoot(dt);
    // hp loss makes a grudge against whoever is aiming here
    if (c.hp < this.hp - .5) { const by = c.lastHitBy || G.cars.find(o => o !== c && o.alive && o.target === c); if (by) this.bias.set(by, Math.min(50, (this.bias.get(by) || 0) + (this.hp - c.hp) * 2.2)); } this.hp = c.hp;
    for (const [k, v] of this.bias) { const n = v - dt * 3; n > 0 ? this.bias.set(k, n) : this.bias.delete(k); }
  }

  #decide() {
    const G = this.G, c = this.car, W = G.weapons, foes = G.cars.filter(o => o !== c && o.alive);
    // spread out: each other driver already on a victim makes it less attractive, players most of all
    const load = new Map(); for (const o of G.cars) if (o !== c && o.alive && o.wantTarget) load.set(o.wantTarget, (load.get(o.wantTarget) || 0) + 1); const maxP = foes.length < 2 ? 9 : Math.max(1, Math.round(foes.length * (.12 + .4 * this.skill.aim)));
    let best = null, bs = 1e9; for (const o of foes) { let s = dist2(c.pos, o.pos) + (load.get(o) || 0) * (o.view ? 32 - 18 * this.skill.aim : 28) - (this.bias.get(o) || 0) - (o === this.enemy ? 22 : 0) + (o.hp / (o.maxHp || 100)) * 18 + (o.shield > 0 ? 24 : 0); if (o.view && (load.get(o) || 0) >= maxP) s += 130; if (s < bs) { bs = s; best = o; } }
    if (best !== this.enemy) { this.enemy = best; this.phase = 'charge'; this.phaseT = 0; } c.wantTarget = best;
    const hp = c.hp / (c.maxHp || 100), ammo = WEAPON_ORDER.reduce((a, k) => a + (c.w.slots[k] || 0), 0);
    let pick = null, ps = 1e9; for (const p of G.world.pickups || []) { if (!p.active || (p === this.skip && this.G.time < this.skipT)) continue; const d = dist2(p.pos, c.pos); let v; if (p.type === 'repair') v = hp > .85 ? 999 : d * (.35 + hp); else if (p.type === 'nitro') v = d + (c.nitro > 60 ? 999 : 30); else if (p.type === 'shield') v = c.shield > 0 ? 999 : d * (.5 + hp * .4) + 6; else if (p.type === 'power') v = d * .8 + (c.boost.power > 3 ? 999 : 8); else if (p.type === 'jam') v = d + (c.boost.jam > 3 ? 999 : 26); else if (p.type === 'special') v = d * .7 + (c.w.special >= SPECIAL.max ? 999 : 8); else v = d * (ammo < 2 ? .6 : 1) + ((c.w.slots[p.type] || 0) >= WEAPONS[p.type].ammo * 2 ? 999 : ammo < 2 ? 0 : 26); if (p === this.pick) v -= 12; if (v < ps) { ps = v; pick = p; } }
    const low = hp < .36 / this.temper;
    if (low && pick?.type === 'repair') { this.mode = 'repair'; this.pick = pick; } else if (low && best && c.target !== best && dist2(best.pos, c.pos) < 50) { this.mode = 'flee'; this.pick = null; } else if (pick && (ammo < 1 ? ps < 90 : ps < (best ? Math.min(48, dist2(best.pos, c.pos) * .75) : 200))) { this.mode = 'pickup'; this.pick = pick; } else { this.mode = 'hunt'; this.pick = null; }
    if (this.mode === 'flee') { const S = G.world.spawnPoints || []; let q = null, m = -1; for (const s of S) { const d = Math.hypot(s.x - best.pos.x, s.z - best.pos.z) - Math.hypot(s.x - c.pos.x, s.z - c.pos.z) * .6; if (d > m) { m = d; q = s; } } if (q) this.goal.set(q.x, 0, q.z); else this.goal.copy(c.pos).multiplyScalar(2).sub(best.pos); }
    this.hazards = []; for (const p of W?.projectiles || []) if (p.type === 'mine' && p.age > .3) this.hazards.push({ x: p.pos.x, z: p.pos.z, r: 4.6 }); for (const t of W?.twisters || []) if (t.owner !== c) this.hazards.push({ x: t.pos.x + t.vel.x * .5, z: t.pos.z + t.vel.z * .5, r: 13 }); for (const h of W?.holes || []) if (h.owner !== c) this.hazards.push({ x: h.pos.x, z: h.pos.z, r: 15 }); for (const w of W?.walls || []) if (w.owner !== c) this.hazards.push({ x: w.pos.x + w.dir.x * (w.far + 8), z: w.pos.z + w.dir.z * (w.far + 8), r: 9 });
  }

  #goal() {
    const c = this.car, e = this.enemy, g = this.goal; if (this.pick && (this.mode === 'repair' || this.mode === 'pickup')) { if (!this.pick.active) { this.think = 0; } return g.copy(this.pick.pos); }
    if (this.mode === 'flee') return g; if (!e) { if (dist2(g, c.pos) < 14 || !this.roam) { const a = rand(TAU), r = rand(30, 130); g.set(Math.cos(a) * r, 0, Math.sin(a) * r); this.roam = true; } return g; } this.roam = false;
    const d = dist2(e.pos, c.pos); // attack run: charge nose-on, then break off to one side and come round again
    if (this.phase === 'charge') { const l = clamp(d / 45, 0, .9); g.copy(e.pos).addScaledVector(e.vel, l); const heavy = c.def.mass > e.def.mass * 1.4 || e.frozen > 0; if (d < (heavy ? 4 : 12 / this.temper) || this.phaseT > 9) { this.phase = 'break'; this.phaseT = 0; this.phaseL = rand(1.1, 2.3); this.side = -this.side; } }
    else { _a.copy(e.pos).sub(c.pos).setY(0).normalize(); g.copy(e.pos).addScaledVector(_a, 14); g.x += _a.z * 26 * this.side; g.z -= _a.x * 26 * this.side; if (this.phaseT > this.phaseL || d > 48) { this.phase = 'charge'; this.phaseT = 0; } } return g;
  }

  #steer() { // context steering: score a fan of headings, then turn towards the best
    const G = this.G, c = this.car, g = this.#goal(), yaw = Math.atan2(c.fwd.x, c.fwd.z), sp = Math.abs(c.speed); let want = Math.atan2(g.x - c.pos.x, g.z - c.pos.z); const th = G.weapons?.threat?.(c); this.dodge = false;
    if (th) { const d = th.pos.distanceTo(c.pos); if (d < 34) { this.dodge = true; want += this.side * .8 * Math.sin(G.time * 3 + this.e.x) * this.skill.aim; } }
    const R = PHYS.arenaRadius - 12, r = Math.hypot(c.pos.x, c.pos.z), r4 = Math.pow(c.pos.x ** 4 + c.pos.z ** 4, .25); if (r4 > R) want = Math.atan2(-c.pos.x, -c.pos.z) + (r > R + 10 ? 0 : .4 * this.side);
    const look = 9 + sp * .75, own = (c.radius || 2) * .75, near = this.near; near.length = 0; const gx = this.pick ? this.pick.pos.x : 1e9, gz = this.pick ? this.pick.pos.z : 1e9;
    for (let k = 0; k < 2; k++) for (let i = 0, L = k ? this.hazards : G.world.obstacles; i < L.length; i++) { const o = L[i], dx = o.x - c.pos.x, dz = o.z - c.pos.z, q = look + o.r; if (dx * dx + dz * dz < q * q && Math.hypot(o.x - gx, o.z - gz) > o.r + 1) near.push(o.r + own, Math.sqrt(dx * dx + dz * dz), Math.atan2(dx, dz)); }
    for (const o of G.cars) if (o !== c && o !== this.enemy) { const d = dist2(o.pos, c.pos); if (d < look && d > .1) near.push((o.radius || 2) + own * .7, d, Math.atan2(o.pos.x - c.pos.x, o.pos.z - c.pos.z)); }
    // short feelers catch walls the circles do not describe
    _a.copy(c.pos).addScaledVector(c.up, .35); const fl = 6 + sp * .5, F = [0, .38, -.38]; for (let i = 0; i < 3; i++) { _b.copy(c.fwd).applyAxisAngle(_c.set(0, 1, 0), F[i]); _b.y = Math.max(_b.y, -.02) + .03; _b.normalize(); const h = G.world.ray(_a, _b, fl, { ignore: c, cars: false }); this.rays[i] = h && Math.abs(h.normal.y) < .62 && !(h.ent && !h.ent.explosive && h.ent.hp < 25) ? 1 - h.dist / fl : 0; }
    let best = 0, bs = -1e9; for (const a of DIRS) {
      const hd = yaw + a; let s = Math.cos(wrapAngle(hd - want)) * 1.0 - Math.abs(a) * .06 - (Math.sign(a) !== Math.sign(this.turn) && Math.abs(this.turn) > .3 ? .08 : 0);
      for (let i = 0; i < near.length; i += 3) { const rr = near[i], d = near[i + 1], da = Math.abs(wrapAngle(near[i + 2] - hd)); if (da > 1.7) continue; const half = d <= rr ? 1.4 : Math.asin(rr / d); if (da < half + .12) s -= (1.15 - Math.min(1, da / (half + .12)) * .55) * clamp(1.25 - (d - rr) / look, 0, 1.25) * 1.5; }
      for (let i = 0; i < 3; i++) if (this.rays[i]) { const da = Math.abs(a - F[i]); if (da < .5) s -= this.rays[i] * (1 - da / .5) * 2.2; } if (s > bs) { bs = s; best = a; }
    }
    this.block = Math.max(this.rays[0], clamp(-bs, 0, 1)); // when the way is clear use the exact bearing, not the fan step
    const exact = wrapAngle(want - yaw); this.turn = Math.abs(exact - best) < .16 ? exact : best; if (Math.abs(exact) > 1.5 && Math.abs(best) > 1) this.turn = Math.sign(best) * Math.max(Math.abs(best), 1.5); this.off = Math.abs(exact);
  }

  #drive(dt) {
    const c = this.car, I = c.input, sp = c.speed, a = this.turn; this.phaseT += dt;
    if (this.back > 0) { this.back -= dt; I.throttle = -1; I.steer = -this.bs; I.handbrake = I.nitro = false; if (this.back <= 0) this.stuck = -.6; return; }
    I.steer = clamp(a * 2.1, -1, 1); const sharp = Math.abs(a), lim = sharp > 1 ? 13 : sharp > .55 ? 21 : 99; I.throttle = sp > lim ? (sp > lim + 7 ? -.6 : .15) : 1; if (this.block > .55 && sp > 12) I.throttle = -.7; I.handbrake = sharp > 1.25 && sp > 11 && c.grounded !== false;
    const e = this.enemy, d = e ? dist2(e.pos, c.pos) : 0; const straight = sharp < .2 && this.block < .1; I.nitro = straight && c.nitro > (this.nit ? 6 : 38) && (this.dodge || this.mode === 'flee' || this.mode === 'repair' || (this.mode === 'hunt' && d > 48) || (this.phase === 'charge' && d < 22 && d > 7 && c.def.mass > 2500)); this.nit = I.nitro;
    if (Math.abs(sp) < 1.6 && !(c.frozen > 0) && c.grounded !== false) this.stuck += dt; else this.stuck = Math.min(0, this.stuck + dt); if (Math.abs(sp) > 9) this.jams = Math.max(0, this.jams - dt * .5);
    // spinning wheels against something, or circling a goal that cannot be reached
    if ((this.markT -= dt) <= 0) { this.markT = 1; if (dist2(this.mark, c.pos) < 2.6 && !(c.frozen > 0) && c.grounded !== false) this.stuck = 1; this.mark.copy(c.pos); }
    if (this.pick || !e) { const g = dist2(this.goal, c.pos); if (g < this.goalD - 3) { this.goalD = g; this.goalT = 0; } else if ((this.goalT += dt) > 4.5) { this.goalT = 0; this.goalD = 1e9; this.roam = false; if (this.pick) { this.skip = this.pick; this.skipT = this.G.time + 12; this.pick = null; this.mode = 'hunt'; this.think = 0; } } } else { this.goalD = 1e9; this.goalT = 0; }
    if (this.stuck > .85) { this.jams++; this.stuck = 0; this.back = .8 + Math.min(1.6, this.jams * .35) + rand(.3); this.bs = this.rays[1] > this.rays[2] ? -1 : this.rays[2] > this.rays[1] ? 1 : this.side; if (this.jams > 2) this.side = -this.side; if (this.jams > 3 && this.mode === 'pickup') { this.pick = null; this.mode = 'hunt'; this.think = 2; } }
  }

  #shoot(dt) {
    const c = this.car, I = c.input, G = this.G, S = this.skill, w = c.w, t = c.target; I.fire = I.special = false;
    if (t !== this.lastT) { this.lastT = t; this.seen = 0; } if (t) this.seen += dt; const ready = t && this.seen > .22 + (1 - S.aim) * .95;
    // aim error wanders; it grows with the target's crossing speed and shrinks as the driver settles
    this.e.x += dt * 1.9; this.e.y += dt * 1.4; let mag = .006 + (1 - S.aim) * .085, d = 0, ang = 9; if (t) { _a.copy(t.pos).sub(c.pos); d = _a.length() || .1; _a.divideScalar(d); ang = Math.acos(clamp(_a.dot(c.fwd), -1, 1)); const cross = _b.copy(t.vel).sub(c.vel).addScaledVector(_a, -_b.dot(_a)).length(); mag *= (1 + cross / 28) * (1 + .8 * Math.exp(-this.seen)); } c.aimErr.x = Math.sin(this.e.x) * mag + Math.sin(this.e.x * 2.7) * mag * .5; c.aimErr.y = Math.cos(this.e.y) * mag * .5;
    if (w.heat > .86) this.cool = true; else if (w.heat < .4) this.cool = false; this.burst -= dt; if (this.burst < -this.pause) { this.burst = rand(.7, 1.7) * S.fire; this.pause = rand(.25, .9) / S.fire; }
    I.gun = !!(ready && !this.cool && !w.hot && this.burst > 0 && d < WEAPONS.gun.range * .85 && ang < WEAPONS.gun.cone + .04);
    this.fireT -= dt; this.specT -= dt; const L = w.slots;
    // drop a mine on whoever is right behind
    if (L.mine > 0 && this.fireT < 1 && w.cd <= 0) for (const o of G.cars) if (o !== c && o.alive) { _b.copy(o.pos).sub(c.pos); const q = _b.length(); if (q < 20 && q > 4 && _b.dot(c.fwd) / q < -.75 && _b.dot(o.vel) < 0) { G.weapons.select(c, 'mine'); I.fire = true; this.fireT = rand(2, 4) / S.fire; return; } }
    if (!ready) return; const clear = d > 7;
    if (this.fireT <= 0 && w.cd <= 0) { let k = null; if (L.flame > 0 && d < WEAPONS.flame.range * .75 && ang < .4) k = 'flame'; else if (L.arc > 0 && d < WEAPONS.arc.range * .85) k = 'arc'; else if (L.cannon > 0 && ang < .22 && d > 9 && d < 62) k = 'cannon'; else if (L.mortar > 0 && d > 20 && d < 66 && (t.vel.length() < 14 || Math.random() < .15)) k = 'mortar'; else if (L.rocket > 0 && ang < .3 && d < 48 && clear) k = 'rocket'; else if (L.homing > 0 && ang < .6 && d > 12 && !(t.boost.jam > 0)) k = 'homing'; else if (L.mortar > 0 && d > 16 && d < 60) k = 'mortar'; if (k) { G.weapons.select(c, k); I.fire = w.cur === k; this.fireT = rand(1.4, 3.4) / S.fire * (t.view ? 1.15 : 1) * (k === 'arc' ? 1.8 : 1); } else this.fireT = .3; }
    if (this.specT <= 0 && w.special > 0) { const k = c.special, go = { arc: d < SPECIAL.arc.range * .9, strike: d > 22 && d < 95, swarm: d > 9 && d < 65, twister: d > 9 && d < 60, flame: d < SPECIAL.flame.range * .72 && ang < .4, freeze: d < SPECIAL.freeze.range * .9 && ang < .42, blizzard: d > 3 && d < SPECIAL.blizzard.range * .7 && ang < .26 && c.grounded !== false, souls: d < SPECIAL.souls.range * .8, ram: d > 6 && d < 42 && ang < .16 && c.grounded !== false, gas: d > 8 && d < 38 && ang < .7, rain: d > 16 && d < 80, quills: d < 13, hole: d > 9 && d < SPECIAL.hole.range }[k]; if (go) { I.special = true; this.specT = rand(8, 17) / S.fire; } else this.specT = .25; }
  }
}
