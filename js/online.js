// Two players in two places, each with the whole screen. Whoever opened the room is the host: that device drives the bots and decides about every hit, every wreck and every pickup, and tells the other one.
// Each device drives its own car, so steering never waits for the net. The cars of the other side are ghosts here (car.js): they are told thirty times a second where to be, and what they fire is
// fired here once more. On the guest's screen shots and blasts push cars and make noise, but only the host's word takes hit points.
//   G.online   the room, from the moment it is opened or entered until somebody leaves it
//   G.net      the same, while a battle is on
import * as THREE from 'three';
import { Link } from './link.js';
import { CARS, COATS, STATS, TUNE, WEAPONS, WEAPON_ORDER, swaps } from './config.js';
import { account, coatOf, dress, levels, locked, pack as badge, specialOf } from './player.js';
import { isTag, met } from './calls.js';
import { clamp } from './util.js';

const OPTS = { mode: ['duel', 'survival'], time: ['dusk', 'noon', 'night'], diff: ['easy', 'normal', 'hard'], heal: ['off', 'on'], bots: [0, 1, 2, 3, 4, 5, 6] }; // the rules of the room, and what they can be
const SIZE = 34, HEAD = 6, TALLY = ['kills', 'dmg', 'taken', 'wave', 'score', 'shots', 'hits', 'work'], r2 = v => Math.round(v * 100) / 100, r3 = v => Math.round(v * 1000) / 1000;
const num = (v, m = 1e6) => Number.isFinite(v) ? clamp(v, -m, m) : 0, int = (v, n) => Number.isInteger(v) && v >= 0 && v < n ? v : 0; // whatever comes in may be nonsense
const V = () => new THREE.Vector3(), _p = V(), _v = V(), _w = V(), _q = new THREE.Quaternion();

export class Online {
  constructor(G, code) {
    this.G = G; this.mine = G.opts.car; this.theirs = null; this.ok = false; this.yes = undefined; this.coming = false; this.rules = {}; for (const k in OPTS) this.rules[k] = OPTS[k].includes(G.opts[k]) ? G.opts[k] : OPTS[k][0]; this.note = '';
    this.cars = new Map(); this.held = null; this.waits = {}; this.q = []; this.low = Infinity; this.last = -1; this.link = new Link({ state: () => this.#state(), hear: m => this.#hear(m), feel: b => this.#feel(b) }, code);
  }
  get host() { return this.link.host; } get guest() { return !this.link.host; } get here() { return this.link.state === 'open'; }
  get both() { return this.here && this.theirs !== null; } get can() { return this.host && this.both; } // everybody is there, the host may choose the rules
  get url() { const c = this.link.code; return c ? new URL('./?join=' + c, window.HOME || document.baseURI).href.replace(/#.*/, '') : ''; }
  get word() { return this.here ? this.coming ? 'net.coming' : this.yes ? 'net.again' : this.by ? 'net.paused' : '' : 'net.lost'; } // what the page of a pause has to say
  get own() { return this.host ? [this.mine, this.theirs ?? 0] : [this.theirs ?? 0, this.mine]; } // the cars of player 1 and 2
  close() { this.link.close(); this.#stop('left'); }
  back() { if (['play', 'pause'].includes(this.G.state)) this.#say({ back: 1 }); } // from the middle of a battle: both of them

  // ---- in the room ----
  pick(i) { this.agree(false); this.mine = i; this.#say(this.#own); }
  get #own() { const { id, locked: rare, special } = CARS[this.mine], sp = specialOf(id); return { car: this.mine, sp: rare && sp === special ? undefined : sp, up: levels(id), coat: coatOf(id), pack: badge(), id: account()?.tag }; }
  // The versions 1.11 to 1.16 turn down one of the locked cars, whoever drives it, unless sp is missing. So a car that has the special it was built with does not say it
  special(kind) { return kind === this.theirs && swaps.includes(this.theirSp) ? this.theirSp : CARS[kind].special; } levels(kind) { return kind === this.theirs ? this.theirUp : null; } get look() { return dress(CARS[this.theirs ?? 0].id, this.theirCoat); } // the friend may have another special on that car, or a better car
  // No battle begins before both of them have said yes: the first one, the next one, and one that starts over. An older version of the game says nothing about it, then the host decides alone
  agree(on = true) { if (this.ok === on || on && !this.both) return; this.ok = on; this.#say({ ok: on }); if (!this.#go()) this.G.ui.online.sync(); }
  #go() { if (!this.can || !this.ok || this.yes === false || this.coming || this.G.state === 'load') return false; this.G.ui.fight(); return true; }
  unsaid() { this.ok = false; if (this.yes) this.yes = false; }
  rule(k, v) { if (!this.host || !OPTS[k].includes(v)) return; this.rules[k] = v; this.#say({ rules: this.rules }); }
  #say(m) { this.link.send(m); }
  #state() {
    const L = this.link, G = this.G; if (!L) return; this.low = Infinity;
    if (L.state === 'open') { if (this.met !== L.fresh) {
        const lost = this.met && G.net === this && G.state !== 'end'; this.met = L.fresh; if (lost && this.host && this.fighting && this.knows) { this.#catchUp(); return; }
        this.theirs = null; this.yes = undefined; if (lost) this.#stop('over'); this.note = lost ? 'over' : ''; this.#say({ ...this.#own, ok: this.ok, ...(this.host ? { rules: this.rules } : {}) });
      } if (this.waiting) { this.waiting = false; G.pause(false, true); } }
    else if (L.state === 'lost') { if (G.net === this && G.state === 'play') { this.waiting = true; this.by = false; G.pause(true, true); } }
    else if (L.why) { this.theirs = null; this.ok = this.coming = false; this.yes = undefined; this.note = L.why; this.#stop(L.why); }
    G.ui.online.sync();
  }
  get fighting() { return this.G.net === this && ['play', 'pause'].includes(this.G.state); }
  #stop(why) { this.left = why; this.waiting = this.coming = false; for (const k in this.waits) this.waits[k](false); this.waits = {}; if (this.G.net === this && ['play', 'pause'].includes(this.G.state)) this.G.toRoom(); } // a battle that is still loading notices by itself
  #hear(m) {
    if (Array.isArray(m.e)) { if (this.held) this.held.push(m.e); else this.#do(m.e); return; } if (isTag(m.id) && m.id !== this.tag) { this.tag = m.id; met(m.id); } // two who have played can invite each other next time
    if (typeof m.ok === 'boolean') { this.knows = true; this.yes = m.ok && this.G.state !== 'play'; } if (Number.isInteger(m.car) && CARS[m.car] && !(this.host && this.fighting)) { this.theirs = m.car; this.theirSp = m.sp; this.theirCoat = COATS.includes(m.coat) ? m.coat : ''; this.theirPack = int(m.pack, COATS.length + 1); this.theirUp = Array.isArray(m.up) ? STATS.map((_, i) => int(m.up[i], TUNE.top + 1)) : null; } if (this.guest && Number.isInteger(m.you) && CARS[m.you] && !locked(m.you)) this.mine = this.G.opts.car = m.you; if (m.back) { if (this.G.state === 'load') this.left = 'back'; this.#stop('back'); }
    if (this.guest && m.rules) for (const k in OPTS) if (OPTS[k].includes(m.rules[k])) this.rules[k] = m.rules[k];
    if (this.guest && Array.isArray(m.load)) { this.kinds = m.load.filter(i => CARS[i]).slice(0, 8); this.held = []; const go = () => !this.here || this.G.online !== this ? 0 : this.G.state === 'load' ? setTimeout(go, 200) : this.G.go(null, this); go(); return; }
    if (!(m.ok && this.#go())) this.G.ui.online.sync();
  }

  // ---- from the button to the first second ----
  begin(kinds) { this.unsaid(); this.left = ''; this.cars.clear(); this.ids = 0; this.shots = 0; this.paused = this.isready = this.isset = this.isgo = false; this.q = []; this.t = this.tS = this.tQ = 0; this.last = -1; this.ready = false; if (this.host) { this.held = null; this.#say({ rules: this.rules, ...this.#own }); this.#say({ load: kinds }); } } // everything in the arena is laid out by the host, word by word, and the guest does it when it gets there
  until(k) { if (this.left) return Promise.resolve(false); if (this.held) { const H = this.held; this.held = null; for (let i = 0; i < H.length; i++) this.#do(H[i]); } if (this['is' + k]) { this['is' + k] = false; return Promise.resolve(true); } return new Promise(r => { this.waits[k] = r; }); }
  #come(k) { if (this.waits[k]) { this.waits[k](true); delete this.waits[k]; } else this['is' + k] = true; }
  async meet() { this.tell('ready'); this.flush(); const late = setTimeout(() => this.#stop('gone'), 12e4), ok = await this.until('ready') && (this.host ? (this.tell('go'), this.flush(), true) : await this.until('go')); clearTimeout(late); return ok; }

  // The page of the guest was closed in the middle of the battle and is back; the host has waited. The guest builds the arena again, hears how things stand, and it goes on for both
  async #catchUp() {
    const G = this.G, turn = this.turn = (this.turn || 0) + 1, S = G.seats, L = G.cars.filter(k => k.alive || k.view); this.waits.ready?.(false); this.waits = {}; this.isready = this.waiting = this.by = false; this.q = []; G.pause(true, true); this.coming = true; this.unsaid();
    this.#say({ rules: this.rules, ...this.#own, you: this.theirs }); this.#say({ load: G.kinds }); for (const k of L) this.tell('spawn', k.nid, k.kind, 0, k === S[0].car ? 1 : k === S[1].car ? 2 : 0); this.tell('set'); this.flush(); G.ui.online.sync();
    if (!await this.until('ready') || turn !== this.turn) return; const W = G.world, three = v => [r2(v.x), r2(v.y), r2(v.z)]; this.tell('ready');
    for (const k of L) { const q = k.q1; this.tell('now', k.nid, [k.hp, k.shield, k.shieldT, k.boost.power, k.boost.jam, k.nitro, k.frozen].map(r2), k.w.special, k.w.cur, WEAPON_ORDER.map(w => k.w.slots[w] || 0), three(k.p1), [q.x, q.y, q.z, q.w].map(r3)); if (!k.alive) this.tell('die', k.nid, 0); }
    this.tell('land', W.ents.flatMap((e, i) => e.alive ? [] : i), W.pickups.flatMap((p, i) => p.active ? [[i, ...three(p.pos)]] : [])); this.tell('stats', ...this.sums()); this.tell('clock', r2(S[0].stats.time)); this.tell('go'); this.flush(); this.coming = false; G.again();
  }

  // ---- what the game tells ----
  tell(...e) { this.q.push(e); this.now = true; }
  flush() { if (!this.q.length) return; for (const e of this.q) this.link.send({ e }); this.q = []; this.now = false; this.tQ = 0; }
  id(c) { return c?.nid || 0; }
  born(k, kind, i) { const who = !k.view ? 0 : k.own === this.host ? 1 : 2; if (this.host) do this.ids = this.ids % 255 + 1; while (this.cars.has(this.ids)); k.nid = this.host ? this.ids : this.next; this.cars.set(k.nid, k); if (!k.own && (this.guest || who)) k.haunt(); if (this.host) this.tell('spawn', k.nid, kind, i, who); }
  gone(k) { this.cars.delete(k.nid); if (this.host) this.tell('rm', k.nid); }
  shot(c, special, type, S) { const t = c.aimErr; this.tell('shot', c.nid, special ? 1 : 0, type, S.key, this.id(c.target), t ? r3(t.x) : 0, t ? r3(t.y) : 0, ...S.rec); }
  key() { return (++this.shots * 2 + (this.guest ? 1 : 0)) * 32; } // a shot has up to 32 parts
  boom(p, at) { if (this.host && p.key) this.tell('boom', p.key, r2(at.x), r2(at.y), r2(at.z)); }
  // small hits of one gun on one car in the same moment go as one
  hit(k, amount, full, att, point, kind, sh) {
    if (this.guest) return; const by = this.id(att); for (let i = this.q.length - 1; i >= 0 && this.q[i][0] === 'hit'; i--) { const h = this.q[i]; if (h[1] === k.nid && h[4] === by && h[5] === kind && h[6] === sh && sh < 2) { h[2] = r2(h[2] + amount); h[3] = r2(h[3] + full); h[7] = r2(k.hp); return; } }
    if (point) _p.copy(point).sub(k.pos).applyQuaternion(_q.copy(k.quat).invert()); this.q.push(['hit', k.nid, r2(amount), r2(full), by, kind, sh, r2(k.hp), ...(point ? [r2(_p.x), r2(_p.y), r2(_p.z)] : [])]);
  }
  froze(k, t) { if (this.host) this.tell('froze', k.nid, r2(t)); }
  fixed(k) { if (this.host) this.tell('hp', k.nid, r2(k.hp)); }
  died(k, by) { if (this.host) this.tell('die', k.nid, this.id(by)); }
  broke(i, p, from) { if (this.host) this.tell('broke', i, r2(p.x), r2(p.y), r2(p.z), ...(from ? [r2(from.x), r2(from.z)] : [])); }
  laid(i, p) { if (this.host) this.tell('lay', i, r2(p.x), r2(p.y), r2(p.z)); }
  took(i, k) { if (this.host) this.tell('took', i, k.nid); }

  // ---- what the game is told ----
  #do(e) { const f = (this.guest ? GUEST : HOST)[e[0]] || BOTH[e[0]]; if (typeof e[0] !== 'string' || !f || this.G.net !== this) return; f(this, this.G, ...e.slice(1)); }
  come(k) { this.#come(k); }
  car(id) { return this.cars.get(id) || null; }

  // ---- where the cars are, thirty times a second; over the server twenty times ----
  update(dt) {
    if (this.G.state !== 'play' && this.G.state !== 'end') return; this.t += dt; this.tQ += dt; this.tS += dt; if (this.q.length && (this.now || this.tQ > .05)) this.flush(); if (this.host && this.tS > .5) { this.tS = 0; this.tell('stats', ...this.sums()); }
    const every = this.link.direct ? 1 / 30 : 1 / 20; if (this.t < every - .004) return; this.t = Math.min(this.t - every, every); const L = []; this.n = (this.n || 0) + 1;
    if (this.guest) { const k = this.G.seats[0].car; if (k) L.push(k); } else for (const k of this.G.cars) if (!k.ghost && (k.alive || k.dead < 5 || this.n % 8 === 0)) L.push(k); if (!L.length) return; if (L.length > 100) L.length = 100;
    const D = new DataView(new ArrayBuffer(HEAD + L.length * SIZE)); D.setUint8(0, 1); D.setUint8(1, L.length); D.setUint32(2, performance.now() * 4 >>> 0); L.forEach((k, i) => pack(D, HEAD + i * SIZE, k, this.id(k.target), this.G.weapons)); this.link.cast(D.buffer);
  }
  #feel(b) {
    if (this.G.net !== this || this.held) return; const D = new DataView(b), n = b.byteLength > HEAD ? D.getUint8(1) : 0, at = D.byteLength > 5 ? D.getUint32(2) / 4 : 0; if (!n || D.getUint8(0) !== 1 || b.byteLength !== HEAD + n * SIZE || at <= this.last && this.last - at < 5000) return; // it was overtaken by a later one
    this.last = at; const late = performance.now() - at; this.low = Math.min(late, this.low + .02); const age = clamp(this.link.rtt / 2 + (late - this.low) / 1000, 0, .3); // the clocks of two devices differ: the quickest word of the last time shows by how much
    for (let i = 0; i < n; i++) { const o = HEAD + i * SIZE, k = this.cars.get(D.getUint8(o)); if (k?.ghost) unpack(D, o, k, age, this); }
  }
  sums() { return [this.G.seats[0], this.G.seats[1]].map(v => TALLY.map(k => Math.round(v.stats[k]))); }
  count(own, other) { [own, other].forEach((L, i) => { if (!Array.isArray(L)) return; const S = this.G.seats[i].stats; TALLY.slice(0, L.length).forEach((k, j) => { S[k] = num(L[j], 1e9); }); if (L.length < TALLY.length) S.work = S.dmg; }); } // a host from before 1.24 sends no work
}

const BIT = { gun: 1, nitro: 2, brake: 4, stop: 8, ram: 16 };
function pack(D, o, k, target, W) {
  const p = k.p1, q = k.q1, v = k.vel, w = k.ang, I = k.input, i16 = (at, x, m) => D.setInt16(o + at, clamp(Math.round(x * m), -32767, 32767)); D.setUint8(o, k.nid & 255); D.setUint8(o + 2, target & 255); D.setUint8(o + 3, Math.max(0, WEAPON_ORDER.indexOf(k.w.cur)));
  D.setUint8(o + 1, (W.firing(k) ? BIT.gun : 0) | (k.nitroOn ? BIT.nitro : 0) | (I.handbrake ? BIT.brake : 0) | (k.brake ? BIT.stop : 0) | (W.ramming(k) ? BIT.ram : 0)); i16(4, p.x, 128); i16(6, p.y, 128); i16(8, p.z, 128); i16(10, q.x, 32767); i16(12, q.y, 32767); i16(14, q.z, 32767); i16(16, q.w, 32767);
  i16(18, v.x, 256); i16(20, v.y, 256); i16(22, v.z, 256); i16(24, w.x, 1024); i16(26, w.y, 1024); i16(28, w.z, 1024); D.setInt8(o + 30, clamp(k.steer, -1, 1) * 127); D.setInt8(o + 31, clamp(I.throttle, -1, 1) * 127); D.setUint8(o + 32, clamp(k.nitro, 0, 100) * 2);
}
function unpack(D, o, k, age, N) {
  const g = (at, m) => D.getInt16(o + at) / m, f = D.getUint8(o + 1), I = k.input; _q.set(g(10, 32767), g(12, 32767), g(14, 32767), g(16, 32767)); if (_q.lengthSq() < .5) return; _q.normalize(); k.told(_p.set(g(4, 128), g(6, 128), g(8, 128)), _q, _v.set(g(18, 256), g(20, 256), g(22, 256)), _w.set(g(24, 1024), g(26, 1024), g(28, 1024)), age);
  I.gun = !!(f & BIT.gun); I.handbrake = !!(f & BIT.brake); I.steer = D.getInt8(o + 30) / 127; I.throttle = D.getInt8(o + 31) / 127; k.nitroOn = !!(f & BIT.nitro); k.brake = !!(f & BIT.stop); k.rams = !!(f & BIT.ram); k.nitro = D.getUint8(o + 32) / 2; const t = N.car(D.getUint8(o + 2)); k.target = t?.alive ? t : null; k.w.cur = WEAPON_ORDER[D.getUint8(o + 3)] || k.w.cur;
}

const at3 = (x, y, z) => new THREE.Vector3(num(x, 500), num(y, 500), num(z, 500));
const BOTH = {
  ready: N => N.come('ready'), pause(N, G, on) { if (!on && document.hidden) { N.tell('pause', true); N.flush(); return; } N.waiting = false; N.paused = N.by = !!on; G.pause(!!on, true); },
  shot(N, G, id, special, type, key, target, ex, ey, ...rec) { const c = N.car(id), own = special ? c?.special === type : type in WEAPONS && type !== 'gun'; if (!c?.ghost || !c.alive || !own) return; c.target = N.car(target) || null; if (ex || ey) c.aimErr = { x: num(ex, 1), y: num(ey, 1) }; G.weapons.replay(c, !!special, type, int(key, 1e9), rec.slice(0, 12).map(v => num(v, 1000))); },
};
const HOST = {
  crash(N, G, f, x, y, z) { const k = G.seats[1].car; if (k?.alive) k.damage((clamp(num(f), 14, 60) - 14) * .35, null, at3(x, y, z), 'crash'); },
  smash(N, G, i) { const k = G.seats[1].car, e = G.world.ents[int(i, G.world.ents.length)]; if (k && e) G.world.damageEnt(e, 99, k, k.pos); },
};
const GUEST = {
  set: N => N.come('set'), go: N => N.come('go'),
  spawn(N, G, id, kind, i, who) { if (!CARS[kind] || !(id > 0) || N.cars.has(id) || N.cars.size > 40) return; N.next = id; G.arrive(kind, int(i, 1000), int(who, 3)); },
  rm(N, G, id) { const k = N.car(id); if (k && !k.view) G.drop(k); },
  boom(N, G, key, x, y, z) { G.weapons.blow(key, at3(x, y, z)); },
  hit(N, G, id, amount, full, by, kind, sh, hp, x, y, z) {
    const k = N.car(id); if (!k?.alive) return; amount = Math.max(0, num(amount)); k.shield = sh === 1 ? Math.max(k.shield, amount + .01) : sh ? Math.min(k.shield || .01, amount) : 0; const p = x === undefined ? null : at3(x, y, z).applyQuaternion(k.quat).add(k.pos);
    k.take(amount, Math.max(0, num(full)), N.car(by), p, typeof kind === 'string' ? kind.slice(0, 12) : 'blast'); if (!sh) k.hp = clamp(num(hp), .01, k.maxHp);
  },
  now(N, G, id, V, special, cur, slots, p, q) { const k = N.car(id); if (k && [V, slots, p, q].every(Array.isArray)) k.recall(V.map(v => num(v)), int(special, 100), WEAPON_ORDER.includes(cur) ? cur : k.w.cur, Object.fromEntries(WEAPON_ORDER.map((w, i) => [w, int(slots[i], 1000)])), at3(...p), new THREE.Quaternion(...[0, 1, 2, 3].map(i => num(q[i], 1)))); },
  land(N, G, gone, lie) { if (![gone, lie].every(Array.isArray)) return; for (const i of gone) if (Number.isInteger(i) && G.world.ents[i]) G.world.fell(i); for (const p of G.world.pickups) p.active = false; for (const p of lie) if (Array.isArray(p) && Number.isInteger(p[0]) && G.world.pickups[p[0]]) G.world.lay(p[0], at3(p[1], p[2], p[3])); },
  clock(N, G, s) { for (const v of G.seats) v.stats.time = Math.max(0, num(s)); },
  hp(N, G, id, hp) { const k = N.car(id); if (k?.alive) { k.hp = clamp(num(hp), .01, k.maxHp); k.repair(0); } },
  froze(N, G, id, t) { const k = N.car(id); if (k?.alive) k.frozen = Math.max(k.frozen, clamp(num(t), 0, 9)); },
  die(N, G, id, by) { N.car(id)?.die(N.car(by)); },
  broke(N, G, i, x, y, z, fx, fz) { G.world.shatter(int(i, G.world.ents.length), at3(x, y, z), fx === undefined ? null : at3(fx, 0, fz)); },
  lay(N, G, i, x, y, z) { G.world.lay(int(i, G.world.pickups.length), at3(x, y, z)); },
  took(N, G, i, id) { const k = N.car(id); G.world.took(G.world.pickups[int(i, G.world.pickups.length)], k); },
  stats(N, G, host, guest) { N.count(guest, host); },
  wave(N, G, n, size) { G.waveNews(int(n, 1000), int(size, 20)); },
  end(N, G, win, host, guest, th, tg) { N.count(guest, host); G.finish(win === 3 ? true : win === 2 ? G.seats[0] : win === 1 ? G.seats[1] : false); G.tally = [int(tg, 1e4), int(th, 1e4)]; },
};
export const ROOM_RULES = OPTS;
