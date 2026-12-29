// All sound is synthesised: one-shots, engines and music parts are rendered into buffers by small
// DSP routines, then played through one mix graph. Nothing is created before unlock().
// The rendering takes seconds. A worker does it, which is this same file started without a page (see the end).
import { CARS, PHONE } from './config.js';

const TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
let SR = 44100, seed = 0x2f6e2b1;
const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };
const nz = () => rnd() * 2 - 1;
const midi = n => 440 * Math.pow(2, (n - 69) / 12);

// ---- DSP blocks ------------------------------------------------------------
class SVF { // state variable filter: tick() then read lp / bp / hp
  constructor(f, q = 0.7) { this.a = this.b = this.lp = this.bp = this.hp = 0; this.q = q; this.set(f, q); }
  set(f, q = this.q) { this.q = q; const g = this.g = Math.tan(Math.PI * clamp(f, 12, SR * 0.45) / SR); this.k = 1 / q; this.d = 1 / (1 + g * (g + this.k)); return this; }
  tick(x) { const v3 = x - this.b, bp = this.d * (this.a + this.g * v3), lp = this.b + this.g * bp; this.a = 2 * bp - this.a; this.b = 2 * lp - this.b; this.bp = bp * this.k; this.lp = lp; this.hp = x - this.k * bp - lp; return lp; }
}
const LP = (f, q) => { const s = new SVF(f, q); return x => s.tick(x); };
const BP = (f, q) => { const s = new SVF(f, q); return x => (s.tick(x), s.bp); };
const HP = (f, q) => { const s = new SVF(f, q); return x => (s.tick(x), s.hp); };
const osc = shape => { let p = 0; return f => { p += f / SR; p -= Math.floor(p); return shape(p); }; };
const sine = () => osc(p => Math.sin(p * TAU));
const saw = () => { let p = 0; return f => { const d = f / SR; p += d; if (p >= 1) p -= 1; let v = 2 * p - 1; if (p < d) { const t = p / d; v -= t + t - t * t - 1; } else if (p > 1 - d) { const t = (p - 1) / d; v -= t * t + t + t + 1; } return v; }; };
const sq = (w = .5) => { const a = saw(), b = saw(); let init = false; return f => { if (!init) { for (let i = 0, n = SR / f * w; i < n; i++) b(f); init = true; } return (a(f) - b(f)) * .5; }; };
const decay = (t, tau) => t < 0 ? 0 : Math.exp(-t / tau);
const ad = (t, a, tau) => t < 0 ? 0 : t < a ? t / a : Math.exp(-(t - a) / tau);
const bell = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// fn() builds state and returns f(t) -> sample. Peak-normalised, soft driven, faded at the end.
function render(dur, make, { peak = .9, drive = 0, fade = .02 } = {}) {
  const n = Math.max(8, Math.floor(dur * SR)), o = new Float32Array(n), f = make(); let m = 1e-6;
  for (let i = 0; i < n; i++) { const v = o[i] = f(i / SR); const a = v < 0 ? -v : v; if (a > m) m = a; }
  if (drive) { const k = drive / m, nrm = peak / Math.tanh(drive); for (let i = 0; i < n; i++) o[i] = Math.tanh(o[i] * k) * nrm; } else { const k = peak / m; for (let i = 0; i < n; i++) o[i] *= k; }
  const e = Math.min(n, Math.floor(fade * SR)); for (let i = 0; i < e; i++) o[n - 1 - i] *= i / e;
  return o;
}
// seamless noise-type loop: the tail is cross-faded into the head
function renderLoop(dur, make, peak = .7) {
  const x = Math.floor(SR * .25), n = Math.floor(dur * SR), f = make(), a = new Float32Array(n + x), o = new Float32Array(n); let m = 1e-6;
  for (let i = 0; i < n + x; i++) a[i] = f(i / SR);
  for (let i = 0; i < n; i++) { let v = a[i]; if (i < x) { const k = i / x; v = v * Math.sqrt(k) + a[n + i] * Math.sqrt(1 - k); } o[i] = v; m = Math.max(m, Math.abs(v)); }
  for (let i = 0; i < n; i++) o[i] *= peak / m; return o;
}
// inharmonic struck metal / glass
const modal = (fs, taus, gs) => { const n = fs.length, p = fs.map(() => rnd() * TAU); return t => { let s = 0; if (t < 0) return 0; for (let i = 0; i < n; i++) s += gs[i] * Math.exp(-t / taus[i]) * Math.sin(p[i] + TAU * fs[i] * t); return s; }; };
const randModal = (n, f0, f1, t0, t1) => { const f = [], t = [], g = []; for (let i = 0; i < n; i++) { const k = rnd(); f.push(f0 * Math.pow(f1 / f0, k)); t.push(lerp(t1, t0, k) * (.6 + rnd() * .8)); g.push(.4 + rnd() * .6); } return modal(f, t, g); };
// sparse random crackle, each grain decays
const crackle = (rate, tau) => { let v = 0, s = 1; const d = Math.exp(-1 / (tau * SR)); return dens => { if (rnd() < rate * dens / SR) { v = .3 + rnd() * .7; s = rnd() < .5 ? -1 : 1; } v *= d; return v * s * (.5 + rnd() * .5); }; };

// Karplus-Strong string
function pluck(f, dur, { bright = .5, sustain = .996, pos = .18, noise = 1, attack = 0 } = {}) {
  const per = SR / f - .5, N = Math.max(2, Math.floor(per)), fr = per - N, c = (1 - fr) / (1 + fr), d = new Float32Array(N), n = Math.floor(dur * SR), o = new Float32Array(n);
  let lp = 0; for (let i = 0; i < N; i++) { lp += (nz() * noise + (1 - noise) * (i / N * 2 - 1) - lp) * bright; d[i] = lp; }
  const e = d.slice(), k = Math.max(1, Math.floor(N * pos)); let mean = 0; for (let i = 0; i < N; i++) { d[i] = e[i] - e[(i + N - k) % N]; mean += d[i]; } mean /= N; for (let i = 0; i < N; i++) d[i] -= mean;
  let j = 0, z = 0, ax = 0, ay = 0; for (let i = 0; i < n; i++) { const x = d[j]; const y = (x + z) * .5 * sustain; z = x; const a = c * y + ax - c * ay; ax = y; ay = a; d[j] = a; o[i] = attack && i < attack * SR ? x * i / (attack * SR) : x; if (++j >= N) j = 0; }
  return o;
}
const arr = a => () => { let i = 0; return () => i < a.length ? a[i++] : 0; };
const mixArr = (list, dur) => { const n = Math.floor(dur * SR), o = new Float32Array(n); for (const [a, at, g] of list) { const s = Math.floor(at * SR); for (let i = 0; i < a.length && i + s < n; i++) if (i + s >= 0) o[i + s] += a[i] * g; } return o; };

// ---- one-shot sounds --------------------------------------------------------
// [variants, gain, reverb send, priority, max voices, reference distance, builder]
function boom(dur, { sub0, sub1, subT, bodyT, f0, f1, crackT, second = 0, deb }) {
  return render(dur, () => {
    const s = sine(), s2 = sine(), lp = new SVF(f0, .6), lp2 = new SVF(900, .5), hp = HP(1400), rum = LP(110, .8), cr = crackle(deb, .006), cb = BP(2100 + rnd() * 900, 1.2), cb2 = BP(620, 1.6), wob = .8 + rnd() * .4; let c = 0, am = 0, amT = 1;
    return t => {
      if ((c++ & 31) === 0) { lp.set(f1 + (f0 - f1) * Math.exp(-t / (bodyT * .55))); if (rnd() < .06) amT = .55 + rnd() * .7; } am += (amT - am) * .0012;
      const n = nz(), crack = hp(n) * decay(t, crackT) * 1.3;
      const body = lp.tick(n) * (ad(t, .004, bodyT) + (second ? .8 * ad(t - second, .012, bodyT * .8) : 0)) * 2.1 * am;
      const sub = .84 * s(sub1 + (sub0 - sub1) * Math.exp(-t / .07)) * ad(t, .003, subT) * 1.25 + (second ? s2(sub1 * .9 + sub0 * .7 * Math.exp(-Math.max(0, t - second) / .09)) * ad(t - second, .008, subT) * .9 : 0);
      const rumble = rum(n) * ad(t, .09, bodyT * 2.6) * 3.4 * (.7 + .3 * Math.sin(t * 17 * wob));
      const g = cr(ad(t, .12, dur * .26)), d = (cb(g) * .5 + cb2(g) * 1.2) * 1.5;
      return Math.tanh((crack + body + sub) * 1.5) + rumble + d + lp2.tick(n) * .12 * ad(t, .2, dur * .22);
    };
  }, { peak: .97, drive: 1.5, fade: dur * .3 });
}
const chordTone = (freqs, dur, tau, bright = 1) => render(dur, () => { const o = freqs.map(() => [saw(), saw()]), lp = new SVF(800, .9); let c = 0; return t => { if ((c++ & 15) === 0) lp.set(500 + 3800 * bright * ad(t, .03, .16) + 700 * bright); let s = 0; o.forEach((q, i) => { const v = 1 + .004 * Math.sin(t * 34 + i) * Math.min(1, t * 4); s += q[0](freqs[i] * v) + q[1](freqs[i] * 1.006 * v); }); return lp.tick(s) * ad(t, .012, tau); }; }, { peak: .85, drive: 1.2, fade: .06 });

const SFX = {
  gun: [5, .42, .10, 1, 5, 16, () => render(.26, () => { const s = sine(), lp = new SVF(5200, .7), hp = HP(900), bp = BP(1500 + rnd() * 500, 1.4), m = randModal(4, 1700, 5200, .008, .03), th = 150 + rnd() * 30; let c = 0; return t => { if ((c++ & 15) === 0) lp.set(700 + 7500 * Math.exp(-t / .012)); const n = nz(); return hp(n) * decay(t, .0035) * 1.5 + lp.tick(n) * ad(t, .0006, .024) * 1.7 + bp(n) * decay(t - .012, .03) * .5 + s(52 + th * Math.exp(-t / .014)) * ad(t, .001, .04) * 1.5 + m(t - .03) * .08 + m(t) * .10; }; }, { drive: 2.2 })],
  impact: [4, .34, .06, 0, 5, 11, () => render(.24, () => { const m = randModal(6, 380, 3400, .012, .05), bp = BP(700 + rnd() * 500, 1), s = sine(); return t => m(t) * .3 + bp(nz()) * decay(t, .016) * 1.7 + s(190 * Math.exp(-t * 14) + 70) * decay(t, .03) * .8; }, { drive: 1.4 })],
  ricochet: [4, .26, .28, 0, 3, 12, () => render(.62, () => { const s = sine(), s2 = sine(), f = 2300 + rnd() * 1500, k = 1.6 + rnd() * 2, hp = HP(2500), r = 26 + rnd() * 16; return t => { const w = f * Math.exp(-t * k) * (1 + .018 * Math.sin(t * TAU * r)); return (s(w) + .35 * s2(w * 2.01)) * ad(t, .01, .15) * .6 * (.75 + .25 * Math.sin(t * TAU * r * .5)) + hp(nz()) * decay(t, .006); }; })],
  explosion: [4, .95, .5, 4, 5, 26, () => boom(2.5, { sub0: 105 + rnd() * 25, sub1: 34, subT: .30, bodyT: .34, f0: 5200, f1: 190, crackT: .011, deb: 95 })],
  big: [2, 1.15, .75, 6, 3, 42, () => boom(4.2, { sub0: 92, sub1: 25, subT: .62, bodyT: .62, f0: 4600, f1: 120, crackT: .02, second: .17, deb: 120 })],
  bomb: [2, .9, .6, 5, 4, 30, () => boom(3.0, { sub0: 125, sub1: 30, subT: .45, bodyT: .44, f0: 6200, f1: 150, crackT: .016, deb: 110 })],
  missile: [2, .60, .22, 3, 4, 15, () => render(1.35, () => { const bp = new SVF(500, .8), lo = LP(230, .9), hp = HP(3200), s = saw(); let c = 0; return t => { if ((c++ & 15) === 0) bp.set(420 + 2600 * bell(t, .20, .22) + 700 * decay(t, .7)); const n = nz(); bp.tick(n); return hp(n) * decay(t, .02) * .8 + bp.bp * ad(t, .035, .42) * 2.4 + lo(n) * ad(t, .02, .5) * 2.6 * (.7 + .3 * Math.sin(t * 210)) + s(70 + 40 * t) * ad(t, .04, .3) * .22; }; }, { drive: 1.6, fade: .3 })],
  rocket: [3, .52, .22, 3, 5, 15, () => render(.8, () => { const bp = new SVF(900, .9), lo = LP(300, .8), hp = HP(2600); let c = 0; return t => { if ((c++ & 15) === 0) bp.set(600 + 3600 * Math.exp(-t / .12)); const n = nz(); bp.tick(n); return hp(n) * decay(t, .012) * 1.2 + bp.bp * ad(t, .01, .2) * 2.4 + lo(n) * ad(t, .01, .24) * 2.4; }; }, { drive: 1.9, fade: .2 })],
  mortar: [2, .70, .3, 3, 3, 17, () => render(.75, () => { const s = sine(), lp = LP(620, 2.4), bp = BP(260, 5), hp = HP(1800); return t => { const n = nz(); return s(58 + 150 * Math.exp(-t / .032)) * ad(t, .002, .13) * 1.5 + lp(n) * decay(t, .035) * 1.6 + bp(n) * ad(t, .01, .12) * 2.2 + hp(n) * decay(t, .005) * .5; }; }, { drive: 1.8 })],
  mine: [1, .5, .1, 2, 3, 12, () => render(.5, () => { const m = modal([410, 823, 1290, 2140, 3310], [.05, .04, .06, .03, .02], [1, .8, .7, .5, .4]), s = sine(); return t => m(t) * .5 + nz() * decay(t, .004) * .7 + m(t - .09) * .35 + (t > .24 && t < .33 ? s(1650) * Math.sin((t - .24) / .09 * Math.PI) * .6 : 0); })],
  beep: [1, .28, .04, 1, 3, 9, () => render(.12, () => { const s = sq(.3), lp = LP(4200); return t => lp(s(1760)) * Math.min(1, t * 400) * decay(t - .06, .012) * (t < .06 ? 1 : 1) + 0; })],
  lock: [1, .34, .02, 3, 2, 12, () => render(.24, () => { const s = sine(), s2 = sine(); return t => { const g = (t < .07 ? Math.sin(t / .07 * Math.PI) : t > .1 && t < .2 ? Math.sin((t - .1) / .1 * Math.PI) : 0), f = t < .085 ? 1400 : 2100; return (s(f) + .3 * s2(f * 3)) * Math.sqrt(g); }; })],
  cannon: [2, .95, .45, 4, 3, 26, () => render(1.5, () => { const s = sine(), s2 = sine(), ring = sine(), lp = LP(520, 1.6), bp = BP(170, 2.2), hp = HP(1500), lo = LP(90, .9); return t => { const n = nz(); return s(40 + 130 * Math.exp(-t / .045)) * ad(t, .0015, .24) * 1.9 + s2(74) * ad(t, .004, .10) * .7 + lp(n) * decay(t, .06) * 1.8 + bp(n) * ad(t, .008, .30) * 2 + hp(n) * decay(t, .007) * .9 + lo(n) * ad(t, .03, .5) * 2.2 + ring(612) * ad(t - .05, .001, .07) * .1; }; }, { drive: 2.1, fade: .3 })],
  arc: [3, .72, .35, 4, 4, 18, () => render(1.0, () => { const s = saw(), s2 = saw(), hp = HP(1500), bp = BP(3300, 1.3), cr = crackle(420, .0011), lo = sine(); let g = 1, gt = 1; return t => { if (rnd() < 70 / SR) gt = rnd() < .35 ? .1 : .5 + rnd(); g += (gt - g) * .02; const n = nz(), z = s(100) * s2(157); return hp(n) * decay(t, .008) * 2 + (bp(n * (.5 + .5 * z)) * 1.4 + hp(z) * .8 + cr(ad(t, .01, .5)) * 1.8) * g * ad(t, .002, .24) + lo(45 + 90 * Math.exp(-t / .03)) * ad(t, .002, .12); }; }, { drive: 1.9, fade: .2 })],
  thunder: [2, 1.2, .8, 6, 3, 70, () => render(3.6, () => { const hp = HP(1800), bp = BP(700, .8), lp = new SVF(4200, .6), lo = LP(110, .8), s = sine(), cr = crackle(900, .0007), R = Array.from({ length: 6 }, (_, i) => ({ d: .10 + i * .34 + rnd() * .22, a: (.9 - i * .11) * (.6 + rnd() * .6), w: .09 + rnd() * .16 })); let c = 0; return t => { if ((c++ & 15) === 0) lp.set(260 + 6500 * Math.exp(-t / .07)); const n = nz(); let r = 0; for (const q of R) r += q.a * bell(t, q.d + q.w, q.w); return hp(n) * (decay(t, .006) * 2 + ad(t - .035, .001, .012) * 1.3 + ad(t - .075, .001, .02) * .9) + cr(ad(t, .002, .10)) * 2.4 + lp.tick(n) * ad(t, .002, .13) * 2.2 + bp(n) * ad(t, .004, .2) * .9 + lo(n) * (r * 5.5 + ad(t, .02, .9) * 2.4) + s(38 + 70 * Math.exp(-t / .05)) * ad(t, .002, .26) * 1.1; }; }, { drive: 2, fade: .8 })],
  shield: [1, .6, .3, 4, 2, 20, () => render(1.3, () => { const a = [sine(), sine(), sine(), sine()], f = [220, 330, 440, 660], bp = new SVF(600, 3), w = sine(); let c = 0; return t => { const u = 1 - Math.exp(-t * 5); if ((c++ & 15) === 0) bp.set(400 + 3600 * u * u); const n = nz(); bp.tick(n); let v = 0; for (let i = 0; i < 4; i++) v += a[i](f[i] * (.5 + .5 * u)) * ad(t - i * .05, .05, .34) * (.5 - i * .08); return v * (.8 + .2 * w(11)) + bp.bp * ad(t, .16, .22) * .9; }; }, { drive: 1.2, fade: .3 })],
  shieldHit: [3, .42, .2, 2, 4, 15, () => render(.4, () => { const f = 640 + rnd() * 260, m = modal([f, f * 1.48, f * 2.13, f * 3.31], [.07, .05, .035, .02], [1, .7, .5, .35]), hp = HP(2600), s = sine(), cr = crackle(320, .0009); return t => m(t) * .5 + hp(nz()) * decay(t, .006) * .9 + s(f * .5 * (1 + .5 * Math.exp(-t / .02))) * ad(t, .001, .06) * .7 + cr(ad(t, .002, .07)) * .8; }, { drive: 1.2 })],
  shieldDown: [1, .8, .4, 5, 2, 24, () => render(1.5, () => { const g = Array.from({ length: 14 }, (_, i) => ({ d: i < 4 ? rnd() * .02 : Math.pow(rnd(), 1.5) * .55, m: randModal(4, 1500, 7600, .03, .13), a: .4 + rnd() * .6 })), hp = HP(1800), a = saw(), lp = LP(1500, 1.2), s = sine(); return t => { let v = hp(nz()) * decay(t, .03) * 1.4 + lp(a(520 * Math.exp(-t * 2.6) + 46)) * ad(t, .004, .28) * .9 + s(70 + 110 * Math.exp(-t / .05)) * ad(t, .002, .14); for (const q of g) if (t >= q.d) v += q.m(t - q.d) * q.a * .2; return v; }; }, { drive: 1.4, fade: .3 })],
  power: [1, .66, .3, 4, 2, 20, () => render(1.2, () => { const a = saw(), b = saw(), d = saw(), lp = new SVF(500, 1.6), s = sine(), hp = HP(3000); let c = 0; return t => { if ((c++ & 15) === 0) lp.set(300 + 4200 * bell(t, .16, .16) + 700 * decay(t, .6)); return lp.tick(a(82.4) + b(82.9) * .9 + d(123.6) * .7) * ad(t, .03, .4) * .8 + s(41 + 60 * Math.exp(-t / .04)) * ad(t, .002, .2) + hp(nz()) * bell(t, .13, .06) * .35; }; }, { drive: 2.2, fade: .3 })],
  jam: [1, .42, .2, 3, 2, 18, () => render(1.0, () => { const s = sq(.4), w = sine(), lp = LP(4600), hp = HP(700), cr = crackle(200, .001); let f = 1200, c = 0; return t => { if (c++ % Math.floor(SR * .045) === 0) f = 700 + rnd() * 2600; return hp(lp(s(f * (1 + .25 * w(63))))) * ad(t, .004, .3) * (t % .045 < .034 ? 1 : .15) * .8 + cr(ad(t, .01, .4)) * .6; }; }, { drive: 1.1, fade: .2 })],
  jet: [1, 1.05, .5, 6, 2, 60, () => render(3.8, () => { const bp = new SVF(500, .7), lo = LP(150, .8), hi = new SVF(3000, .8), w = sine(), w2 = saw(), q = LP(2600); let c = 0; return t => { const c0 = 1.55, x = (t - c0) * 2.6, dop = 1 - .34 * x / Math.sqrt(1 + x * x), a = 1 / (1 + (t < c0 ? 5.5 : 2.0) * (t - c0) ** 2); if ((c++ & 15) === 0) { bp.set(380 * dop + 900 * a); hi.set(2600 * dop * dop); } const n = nz(); bp.tick(n); hi.tick(n); return a * (bp.bp * 1.5 + lo(n) * 3.4 * (.7 + .3 * Math.sin(t * 95)) + hi.bp * .8 * a + (w(1650 * dop) * .28 + q(w2(840 * dop)) * .13) * (t < c0 + .3 ? 1 : .5)) * Math.min(1, t * 4); }; }, { drive: 1.6, fade: .8 })],
  swarm: [2, .55, .22, 4, 3, 16, () => render(1.5, () => { const v = Array.from({ length: 9 }, (_, i) => ({ o: saw(), f: 175 + rnd() * 120, r: 4 + rnd() * 9, p: rnd() * 6, d: i * .055 })), bp = BP(1500, .8), hp = HP(260), pn = LP(1500); return t => { let s = 0, pop = 0; for (const q of v) { const u = t - q.d; if (u < 0) continue; s += q.o(q.f * (1 + .10 * Math.sin(u * q.r + q.p) + .5 * decay(u, .06))) * ad(u, .03, .5); pop += decay(u, .012); } return hp(s) * .22 + bp(s) * .32 + pn(nz()) * pop * .9; }; }, { drive: 1.3, fade: .3 })],
  twister: [1, .7, .4, 4, 2, 24, () => render(2.2, () => { const b = new SVF(300, 2.4), b2 = new SVF(700, 3), lo = LP(140, .8); let c = 0; return t => { const w = Math.sin(t * 9 + t * t * 4); if ((c++ & 15) === 0) { b.set(260 + 500 * Math.min(1, t) + 170 * w); b2.set(620 + 900 * Math.min(1, t) - 260 * w); } const n = nz(); b.tick(n); b2.tick(n); return (b.bp * 1.5 + b2.bp * .7 + lo(n) * 2.6) * Math.min(1, t / .5) * decay(Math.max(0, t - 1.1), .4); }; }, { drive: 1.4, fade: .5 })],
  flame: [1, .7, .25, 4, 2, 17, () => render(1.1, () => { const lp = new SVF(900, .7), s = sine(), cr = crackle(140, .002); let c = 0; return t => { if ((c++ & 15) === 0) lp.set(300 + 2600 * bell(t, .12, .14) + 600 * decay(t, .5)); return lp.tick(nz()) * ad(t, .06, .32) * 2.2 + s(48 + 50 * bell(t, .08, .1)) * ad(t, .05, .16) * 1.1 + cr(ad(t, .05, .4)) * .35; }; }, { drive: 1.6, fade: .3 })],
  freeze: [2, .58, .55, 4, 3, 17, () => render(1.5, () => { const m = randModal(16, 1900, 8200, .10, .42), m2 = randModal(12, 2600, 9500, .05, .2), hp = new SVF(4200, .8), s = sine(), cr = crackle(170, .0018); let c = 0; return t => { if ((c++ & 15) === 0) hp.set(7600 - 5200 * Math.min(1, t * 1.6)); hp.tick(nz()); return m(t) * .13 + m2(t - .13) * .12 + hp.bp * ad(t, .09, .3) * 1.1 + cr(ad(t, .15, .4)) * .7 + s(1300 * Math.exp(-t * 1.9) + 260) * ad(t, .01, .16) * .35; }; }, { fade: .4 })],
  ram: [1, 1.0, .6, 5, 2, 34, () => boom(1.9, { sub0: 170, sub1: 36, subT: .32, bodyT: .22, f0: 7600, f1: 260, crackT: .018, second: .11, deb: 20 })],
  quills: [2, .62, .3, 4, 2, 17, () => render(.8, () => { const g = Array.from({ length: 12 }, () => ({ d: rnd() * .05, m: randModal(3, 1500, 6400, .02, .09), a: .5 + rnd() * .5 })), bp = new SVF(2400, .9), hp = HP(3000); let c = 0; return t => { if ((c++ & 15) === 0) bp.set(900 + 5200 * Math.exp(-t / .09)); const n = nz(); bp.tick(n); let s = bp.bp * ad(t, .004, .12) * 2 + hp(n) * decay(t, .012); for (const q of g) if (t >= q.d) s += q.m(t - q.d) * q.a * .2; return s; }; }, { drive: 1.4, fade: .2 })],
  hole: [1, .85, .6, 6, 2, 30, () => render(4.4, () => { const a = sine(), b = sine(), w = sine(), bp = new SVF(300, 2.6), lo = LP(120, .9); let c = 0; return t => { const k = clamp((t - .45) / 3.6, 0, 1), up = t < 4.05 ? 1 : decay(t - 4.05, .05); if ((c++ & 15) === 0) bp.set(180 + 1500 * k * k * k + 60 * Math.sin(t * 7)); const n = nz(); bp.tick(n); return (a(38 + 26 * k * k) * .9 + b(57 + 60 * k * k * k) * .45 * (.7 + .3 * w(6 + 9 * k)) + bp.bp * (.35 + 1.3 * k * k) + lo(n) * 2.2 * k) * Math.min(1, t * 2.5) * up; }; }, { drive: 1.5, fade: .2 })],
  blizzard: [1, .95, .55, 5, 2, 30, () => render(2.6, () => { const b = new SVF(420, 1.5), b2 = new SVF(1500, 2.6), hp = new SVF(5200, .8), lo = LP(120, .9), s = sine(), m = randModal(14, 1700, 7800, .06, .3), cr = crackle(260, .0022); let c = 0; return t => { const w = Math.sin(t * 7 + 2 * Math.sin(t * 2.3)), e = ad(t, .10, .72); if ((c++ & 15) === 0) { b.set(300 + 900 * bell(t, .35, .4) + 120 * w); b2.set(1100 + 1500 * bell(t, .5, .5) + 420 * w); hp.set(6800 - 1800 * Math.min(1, t)); } const n = nz(); b.tick(n); b2.tick(n); hp.tick(n); return (b.bp * 1.5 + b2.bp * .55 * (.7 + .3 * w) + hp.bp * .45) * e + lo(n) * 3.2 * ad(t, .04, .6) + s(44 + 70 * Math.exp(-t / .06)) * ad(t, .004, .3) * 1.1 + m(t - .02) * .10 + cr(ad(t, .1, .9)) * .8; }; }, { drive: 1.5, fade: .7 })],
  // a bell, and five voices that slide up into their chord
  souls: [1, .78, .7, 6, 2, 26, () => render(3.4, () => { const f = [57, 60, 63, 69, 72].map(midi), v = f.map((_, i) => ({ a: saw(), b: saw(), d: .10 + i * .07, r: 4.6 + rnd() * 1.4, p: rnd() * 6 })), A = new SVF(420, 5), B = new SVF(900, 7), hp = HP(170), air = BP(1700, 1.4), bell = modal([98, 197, 236, 294, 393, 531, 716], [1.3, 1.1, .8, .6, .45, .3, .2], [.8, 1, .8, .55, .5, .3, .2]); let c = 0; return t => { const o = smooth(.2, 1.1, t) * smooth(3.1, 1.7, t); if ((c++ & 15) === 0) { A.set(330 + 420 * o); B.set(760 + 420 * o); } let s = 0; v.forEach((q, i) => { const u = t - q.d; if (u < 0) return; const w = f[i] * (.70 + .30 * smooth(0, .75, u)) * (1 + .011 * Math.sin(u * TAU * q.r + q.p)); s += (q.a(w) + q.b(w * 1.007)) * Math.min(1, u * 5) * (.8 - i * .07); }); A.tick(s); B.tick(s); const e = Math.min(1, t * 6) * smooth(3.4, 1.5, t); return (hp(A.bp * .9 + B.bp * .5) * .42 + air(nz()) * .28 * (.35 + .65 * o)) * e + bell(t) * .30; }; }, { drive: 1.2, fade: .7 })],
  soul: [3, .5, .5, 3, 5, 16, () => render(.95, () => { const a = saw(), b = saw(), A = new SVF(700, 5), B = new SVF(1150, 6), air = BP(1300, 1.1), s = sine(), k = .9 + rnd() * .3; let c = 0; return t => { if ((c++ & 15) === 0) { A.set((820 - 480 * Math.min(1, t * 1.6)) * k); B.set((1300 - 560 * Math.min(1, t * 1.6)) * k); } const w = 330 * k * Math.exp(-t * .95) * (1 + .02 * Math.sin(t * 38)), n = nz(), x = a(w) + b(w * 1.01); A.tick(x); B.tick(x); return (A.bp + B.bp * .6) * ad(t, .03, .30) * .95 + air(n) * ad(t, .02, .22) * .8 + s(54 + 90 * Math.exp(-t / .04)) * ad(t, .002, .11) * .9; }; }, { drive: 1.4, fade: .25 })],
  shatter: [2, .55, .35, 3, 3, 15, () => render(1.1, () => { const g = Array.from({ length: 16 }, (_, i) => ({ d: i < 4 ? rnd() * .01 : Math.pow(rnd(), 1.6) * .6, m: randModal(4, 2300, 9800, .02, .11), a: .4 + rnd() * .6 })), hp = HP(3000); return t => { let s = hp(nz()) * decay(t, .03) * 1.6; for (const q of g) if (t >= q.d) s += q.m(t - q.d) * q.a * .24; return s; }; }, { drive: 1.1, fade: .2 })],
  pickup: [1, .42, .16, 3, 2, 30, () => { const a = pluck(midi(76), .5, { bright: .7, sustain: .992 }), b = pluck(midi(83), .6, { bright: .8, sustain: .993 }), c = pluck(midi(88), .6, { bright: .8, sustain: .992 }); return render(.62, arr(mixArr([[a, 0, 1], [b, .065, 1], [c, .13, .9], [render(.5, () => { const s = sine(), s2 = sine(); return t => s(midi(88)) * ad(t - .13, .002, .12) * .8 + s2(midi(76)) * ad(t, .002, .07) * .7; }), 0, .6]], .62))); }],
  repair: [1, .48, .14, 3, 2, 30, () => render(.95, () => { const m = modal([1180, 2310, 3790, 5200], [.012, .010, .008, .006], [1, .8, .6, .4]), s = [sine(), sine(), sine()], f = [midi(64), midi(71), midi(76)], hp = HP(1200); return t => { let v = 0; for (let i = 0; i < 6; i++) v += m(t - i * .055 - .004 * i) * .32; for (let i = 0; i < 3; i++) v += s[i](f[i]) * ad(t - .36 - i * .05, .004, .17) * .55; return v + hp(nz()) * bell(t, .34, .03) * .3; }; })],
  nitro: [1, .6, .22, 3, 3, 15, () => render(1.15, () => { const bp = new SVF(700, .8), hp = HP(3600), lo = LP(190, .9), s = saw(); let c = 0; return t => { if ((c++ & 15) === 0) bp.set(500 + 3400 * Math.min(1, t * 2.4)); const n = nz(); bp.tick(n); return bp.bp * ad(t, .10, .34) * 1.9 + hp(n) * ad(t, .03, .22) * .8 + lo(n) * ad(t, .03, .3) * 2.6 + s(60 + 130 * Math.min(1, t * 2)) * ad(t, .05, .26) * .3; }; }, { drive: 1.6, fade: .3 })],
  crash: [4, .74, .28, 3, 4, 16, () => render(1.0, () => { const m = randModal(16, 170, 4200, .02, .16), m2 = randModal(9, 300, 2600, .02, .12), lp = new SVF(2600, .6), s = sine(), cr = crackle(130, .003), b = BP(1700, 1), d2 = .05 + rnd() * .05; let c = 0; return t => { if ((c++ & 15) === 0) lp.set(400 + 4200 * Math.exp(-t / .05)); const n = nz(); return lp.tick(n) * (ad(t, .001, .06) + .6 * ad(t - d2, .002, .05)) * 2.0 + m(t) * .20 + m2(t - d2) * .17 + s(48 + 110 * Math.exp(-t / .03)) * ad(t, .001, .1) * 1.3 + b(cr(ad(t, .04, .25))) * 1.4; }; }, { drive: 2.1, fade: .2 })],
  metal: [4, .36, .2, 1, 3, 12, () => render(.6, () => { const m = randModal(9, 420, 5200, .03, .20), hp = HP(1200); return t => m(t) * .3 + hp(nz()) * decay(t, .005) * .8; }, { drive: 1.1 })],
  land: [3, .56, .1, 2, 3, 13, () => render(.5, () => { const s = sine(), lp = LP(320, 1), m = randModal(6, 220, 1500, .015, .06), bp = BP(1100, .9); return t => { const n = nz(); return s(46 + 62 * Math.exp(-t / .035)) * ad(t, .003, .10) * 1.5 + lp(n) * ad(t, .003, .05) * 1.5 + m(t - .015) * .16 + bp(n) * ad(t - .01, .01, .10) * .45; }; }, { drive: 1.6 })],
  alarm: [1, .24, 0, 5, 2, 12, () => render(.34, () => { const s = sq(.35), lp = LP(2600, .8); return t => { const i = Math.floor(t / .085), u = t - i * .085; return i > 3 ? 0 : lp(s(i & 1 ? 740 : 990)) * Math.min(1, u * 500) * (u < .06 ? 1 : decay(u - .06, .008)); }; })],
  empty: [1, .36, .02, 1, 1, 9, () => render(.12, () => { const m = modal([1500, 2900, 4700], [.008, .006, .004], [1, .7, .5]); return t => m(t) * .6 + nz() * decay(t, .002) * .6 + m(t - .05) * .5; })],
  hit: [2, .30, 0, 2, 3, 40, () => render(.09, () => { const s = sine(), hp = HP(2400), f = 2500 + rnd() * 200; return t => s(f) * decay(t, .012) * .7 + hp(nz()) * decay(t, .004) * .7 + 0; })],
  ui: [1, .26, .03, 3, 2, 40, () => render(.09, () => { const m = modal([880, 1890, 3100], [.018, .01, .006], [1, .5, .3]); return t => m(t) * .6 + nz() * decay(t, .0015) * .25; })],
  ok: [1, .46, .22, 4, 2, 40, () => render(.9, arr(mixArr([[pluck(midi(52), .8, { bright: .6 }), 0, 1], [pluck(midi(59), .8, { bright: .6 }), .012, .9], [pluck(midi(64), .8, { bright: .7 }), .024, .9], [pluck(midi(68), .8, { bright: .7 }), .036, .9], [render(.2, () => { const s = sine(); return t => s(48 + 90 * Math.exp(-t / .02)) * decay(t, .05); }), 0, 1.1]], .9)), { drive: 1.6, fade: .2 })],
  tick: [1, .44, .1, 4, 2, 40, () => render(.2, () => { const m = modal([1046, 2093 * 1.01, 3520], [.045, .02, .01], [1, .4, .3]), s = sine(); return t => m(t) * .6 + s(110) * decay(t, .03) * .8 + nz() * decay(t, .002) * .4; })],
  go: [1, .66, .4, 5, 1, 40, () => chordTone([40, 52, 59, 62, 67, 71].map(midi), 1.3, .42, 1.2)],
  horn: [1, .5, .3, 2, 2, 20, () => render(.75, () => { const a = saw(), b = saw(), f1 = BP(900, 1.4), f2 = BP(2100, 1.6), lp = LP(3400); return t => { const x = a(349) + b(440); return lp(f1(x) * 1.2 + f2(x) * .7 + x * .15) * Math.min(1, t * 60) * (t < .55 ? 1 : decay(t - .55, .03)); }; }, { drive: 1.8 })],
  win: [1, .62, .4, 7, 1, 40, () => { const st = (n, d, t) => chordTone(n.map(midi), d, t, 1.1); return render(2.9, arr(mixArr([[st([52, 64, 68, 71], .3, .11), 0, .9], [st([52, 64, 68, 71], .3, .11), .22, .7], [st([55, 67, 71, 74], .4, .16), .36, .9], [st([57, 69, 73, 76], .4, .18), .66, .95], [st([40, 52, 64, 68, 71, 74, 78], 1.9, .7), 1.0, 1.15], [DR.crash(), 1.0, .5], [DR.kick(), 0, .8], [DR.kick(), 1.0, .9], [DR.snare(), .66, .6]], 2.9)), { drive: 1.4, fade: .6 }); }],
  lose: [1, .6, .5, 7, 1, 40, () => { const st = (n, d, t) => chordTone(n.map(midi), d, t, .5); return render(3.0, arr(mixArr([[st([52, 55, 59, 64], .6, .26), 0, .9], [st([50, 53, 57, 62], .6, .26), .48, .9], [st([48, 51, 55, 60], .6, .28), .96, .9], [st([35, 47, 50, 54, 59], 1.5, .62), 1.44, 1.2], [DR.kick(), 1.44, .9], [DR.tom(), .48, .5], [DR.tom(), .96, .6]], 3.0)), { drive: 1.4, fade: .7 }); }],
};

const LOOPS = {
  flame: [.62, 17, () => renderLoop(1.8, () => { const lp = new SVF(900, .6), lo = LP(140, .8), hp = HP(2600), cr = crackle(70, .003); let c = 0, w = 0, wt = 1; return t => { if ((c++ & 63) === 0) { if (rnd() < .1) wt = .55 + rnd() * .9; w += (wt - w) * .1; lp.set(500 + 900 * w); } const n = nz(); return Math.tanh((lp.tick(n) * 2.2 + lo(n) * 3.2) * w * 1.3) + hp(n) * .13 * w + cr(1) * .3; }; })],
  twister: [.72, 26, () => renderLoop(3.2, () => { const b = new SVF(300, 2.2), b2 = new SVF(800, 3.4), lo = LP(120, .8), cr = crackle(16, .004), cb = BP(1500, 1); let c = 0; return t => { const w = Math.sin(t * TAU * 1.25), w2 = Math.sin(t * TAU * .625 + 1); if ((c++ & 31) === 0) { b.set(380 + 170 * w); b2.set(900 + 380 * w2); } const n = nz(); b.tick(n); b2.tick(n); return (b.bp * 1.5 + b2.bp * .65) * (.8 + .2 * w) + lo(n) * 3.2 + cb(cr(1)) * .8; }; })],
  nitro: [.44, 15, () => renderLoop(1.3, () => { const bp = BP(1900, .7), lo = LP(210, .9), hp = HP(4200), s = saw(); return t => { const n = nz(); return bp(n) * 1.1 + lo(n) * 3 * (.75 + .25 * Math.sin(t * TAU * 62)) + hp(n) * .4 + s(110) * .12; }; })],
  skid: [.34, 13, () => renderLoop(1.4, () => { const b = new SVF(980, 7), b2 = new SVF(1530, 8), g = BP(520, 1), s = saw(), q = BP(1050, 4); let c = 0, j = 0, jt = 0; return () => { if ((c++ & 63) === 0) { if (rnd() < .12) jt = nz(); j += (jt - j) * .15; b.set(980 * (1 + .07 * j)); b2.set(1530 * (1 + .09 * j)); } const n = nz(); b.tick(n); b2.tick(n); return b.bp * 1.6 + b2.bp * .9 + g(n) * .45 + q(s(505 * (1 + .05 * j))) * .5; }; })],
};

// ---- engines ----------------------------------------------------------------
// fire: cylinder firing points within one 4-stroke cycle and their strengths; hz: cycles per second of the source loop
const ENG = {
  v8:     { hz: 14, fire: [0, .118, .25, .382, .5, .611, .75, .889], amp: [1, .62, .92, .7, 1, .58, .88, .74], res: [[62, .030, 1], [148, .014, .7], [390, .006, .35]], rasp: .30, idle: .52, top: 3.0, form: [[95, 6, 1.0], [430, 4, 1.1], [1900, 4, .8]], gears: 4, whine: 0, gain: .95 },
  suv:    { hz: 13, fire: [0, .13, .25, .375, .5, .62, .75, .87], amp: [1, .8, .9, .75, .97, .7, .9, .82], res: [[70, .026, 1], [175, .012, .6], [330, .007, .4]], rasp: .22, idle: .55, top: 2.7, form: [[110, 5, 1], [340, 4, 1], [1300, 2, .8]], gears: 4, whine: .12, gain: .9 },
  diesel: { hz: 11, fire: [0, .167, .333, .5, .667, .833], amp: [1, .82, .93, .85, 1, .78], res: [[52, .036, 1], [118, .018, .8], [900, .0022, .55], [2300, .0012, .35]], rasp: .16, idle: .52, top: 2.2, form: [[75, 7, 1], [240, 3, 1.2], [2400, 3, 1]], gears: 5, whine: .5, gain: 1.05 },
  rig:    { hz: 10, fire: [0, .160, .333, .493, .667, .826], amp: [1, .75, .95, .8, .9, .72], res: [[44, .044, 1], [96, .024, .9], [700, .003, .5], [1900, .0014, .3]], rasp: .20, idle: .5, top: 2.1, form: [[64, 8, 1], [200, 4, 1.2], [1700, 3, 1]], gears: 6, whine: .7, gain: 1.1 },
  flat4:  { hz: 20, fire: [0, .235, .5, .742], amp: [1, .78, .95, .7], res: [[120, .013, 1], [310, .007, .8], [980, .003, .55]], rasp: .55, idle: .5, top: 3.7, form: [[180, 4, 1], [760, 6, 1.2], [2800, 5, .9]], gears: 5, whine: .1, gain: .8 },
  race:   { hz: 19, fire: [0, .125, .25, .375, .5, .625, .75, .875], amp: [1, .84, .95, .8, .98, .82, .93, .86], res: [[104, .016, 1], [262, .008, .9], [810, .0036, .55]], rasp: .42, idle: .5, top: 3.9, form: [[165, 5, 1], [640, 5, 1.2], [2600, 5, 1]], gears: 5, whine: .22, gain: .85 },
  van:    { hz: 14, fire: [0, .25, .5, .75], amp: [1, .85, .95, .8], res: [[85, .02, 1], [210, .010, .7], [600, .004, .4]], rasp: .24, idle: .54, top: 2.8, form: [[130, 5, 1], [420, 3, 1], [1500, 2, .8]], gears: 4, whine: .15, gain: .85 },
};
const CAR_ENG = { wolf: 'v8', nomad: 'suv', hornet: 'diesel', fox: 'flat4', tanker: 'rig', frost: 'van', simoom: 'race', camel: 'suv', ibex: 'flat4', hedgehog: 'v8', cosmos: 'van', avalanche: 'rig', requiem: 'v8' };
function engineLoop(e, hot) {
  const cyc = 12, n = Math.round(cyc / e.hz * SR), o = new Float32Array(n), P = n / cyc;
  for (let c = 0; c < cyc; c++) e.fire.forEach((f, i) => {
    const at = Math.floor((c + f + nz() * .006) * P + n) % n, a = e.amp[i] * (1 + nz() * (hot ? .10 : .18)), L = Math.floor(P * .8), ph = nz() * .2;
    for (const [fr, tau, g] of e.res) { const k = TAU * fr * (hot ? 1.12 : 1) / SR, d = Math.exp(-1 / (tau * SR * (hot ? .8 : 1))); let env = a * g; for (let s = 0; s < L && env > .002; s++) { o[(at + s) % n] += Math.sin(s * k + ph) * env * Math.min(1, s / 14); env *= d; } }
    let nv = a * e.rasp * (hot ? 1.8 : 1), lp = 0; const nd = Math.exp(-1 / (.0055 * SR)); for (let s = 0; s < L && nv > .003; s++) { lp += (nz() - lp) * .5; o[(at + s) % n] += lp * nv * Math.min(1, s / 10); nv *= nd; }
  });
  let m = 1e-6, dc = 0; for (let i = 0; i < n; i++) dc += o[i]; dc /= n; const dr = hot ? 2.4 : 1.3; for (let i = 0; i < n; i++) m = Math.max(m, Math.abs(o[i] -= dc)); for (let i = 0; i < n; i++) o[i] = Math.tanh(o[i] / m * dr) / Math.tanh(dr) * .8;
  return o;
}

// ---- band -------------------------------------------------------------------
const DR = {
  kick: () => render(.34, () => { const s = sine(), hp = BP(2600, .8); return t => s(47 + 120 * Math.exp(-t / .018)) * ad(t, .001, .10) * 1.4 + hp(nz()) * decay(t, .004) * .5; }, { drive: 1.6 }),
  snare: () => render(.32, () => { const a = sine(), b = sine(), hp = HP(1500), bp = BP(3800, .6); return t => { const n = nz(); return a(188 + 60 * Math.exp(-t / .01)) * decay(t, .055) * .9 + b(331) * decay(t, .03) * .4 + hp(n) * ad(t, .001, .07) * .55 + bp(n) * decay(t, .11) * .45; }; }, { drive: 1.5 }),
  rim: () => render(.09, () => { const m = modal([780, 1710, 2600], [.012, .009, .006], [1, .8, .5]); return t => m(t) + nz() * decay(t, .002) * .5; }),
  hat: () => render(.07, () => { const f = [3170, 4310, 5423, 6791, 8210, 9987].map(q => [sq(), q]), hp = HP(7000, .8); return t => hp(f.reduce((s, [o, q]) => s + o(q), 0) * .5 + nz() * 1.2) * decay(t, .016); }),
  open: () => render(.42, () => { const f = [3170, 4310, 5423, 6791, 8210, 9987].map(q => [sq(), q]), hp = HP(6200, .8); return t => hp(f.reduce((s, [o, q]) => s + o(q), 0) * .5 + nz() * 1.2) * decay(t, .12); }),
  crash: () => render(1.9, () => { const f = [2110, 3170, 4310, 5423, 6791, 8210].map(q => [sq(), q * (1 + nz() * .02)]), hp = HP(3800, .7), m = randModal(12, 2200, 9000, .3, .7); return t => hp(f.reduce((s, [o, q]) => s + o(q), 0) * .22 + nz() * 1.3) * ad(t, .002, .42) + m(t) * .10; }, { fade: .6 }),
  ride: () => render(.7, () => { const m = randModal(12, 2600, 9800, .1, .3), hp = HP(6000); return t => m(t) * .3 + hp(nz()) * (decay(t, .004) + .12 * decay(t, .2)); }, { fade: .2 }),
  tom: () => render(.5, () => { const s = sine(), bp = BP(900, .8); return t => s(84 + 70 * Math.exp(-t / .03)) * ad(t, .002, .15) * 1.3 + bp(nz()) * decay(t, .012) * .7; }, { drive: 1.3 }),
  conga: () => render(.28, () => { const s = sine(), b = sine(), bp = BP(1800, 1); return t => s(236 + 28 * Math.exp(-t / .01)) * decay(t, .065) + b(478) * decay(t, .022) * .35 + bp(nz()) * decay(t, .006) * .7; }),
  slap: () => render(.16, () => { const s = sine(), hp = BP(2400, .9); return t => s(410) * decay(t, .02) * .7 + hp(nz()) * decay(t, .018) * 1.2; }),
  shaker: () => render(.11, () => { const b = BP(6800, .9); return t => b(nz()) * bell(t, .035, .022); }),
};
const INS = {
  // pick bass with an envelope-followed wah
  bass: n => { const f = midi(n), p = pluck(f, .75, { bright: .55, sustain: .9975, pos: .12 }); return render(.75, () => { const g = arr(p)(), w = new SVF(400, 2.4), s = saw(), q = sine(); let c = 0; return t => { if ((c++ & 15) === 0) w.set(210 + 1500 * ad(t, .025, .085)); const x = g() * 1.5 + s(f) * .55 * ad(t, .003, .3); w.tick(x); return w.lp * 1.0 + w.bp * .55 + q(f) * ad(t, .004, .26) * .75; }; }, { drive: 1.7, fade: .08, peak: .8 }); },
  dead: () => render(.07, () => { const b = BP(420, 1.2), h = BP(1900, 1); return t => { const n = nz(); return b(n) * decay(t, .014) * 1.3 + h(n) * decay(t, .005) * .6; }; }, { peak: .6 }),
  clav: n => { const f = midi(n), p = pluck(f, .4, { bright: .92, sustain: .990, pos: .09 }), p2 = pluck(f * 1.002, .4, { bright: .9, sustain: .989, pos: .22 }); return render(.4, () => { const a = arr(p)(), b = arr(p2)(), hp = HP(220), w = BP(1700, 1.1); return t => { const x = a() + b() * .7; return hp(x) * .55 + w(x) * .9 + nz() * decay(t, .0015) * .2; }; }, { drive: 1.8, fade: .05, peak: .7 }); },
  // wah guitar chord stab; dir +1 opens, -1 closes
  gtr: (ns, dir, len = .32) => { const st = ns.map((n, i) => [pluck(midi(n), len, { bright: .8, sustain: .993, pos: .14 }), i * .0045, 1]), a = mixArr(st, len + .03); return render(len + .03, () => { const g = arr(a)(), w = new SVF(900, 3.4), hp = HP(260); let c = 0; return t => { const k = dir > 0 ? Math.min(1, t / .11) : 1 - Math.min(1, t / .13); if ((c++ & 15) === 0) w.set(520 + 1900 * k); const x = g(); w.tick(x); return hp(w.bp * 1.0 + x * .22); }; }, { drive: 1.9, fade: .04, peak: .7 }); },
  scratch: k => render(.055, () => { const w = BP(k ? 2300 : 1250, 2.6), hp = HP(500); return t => hp(w(nz())) * ad(t, .003, .014); }, { peak: .55 }),
  // drawbar organ chord with rotary speaker, one bar long at most
  organ: (ns, len, fast) => render(len, () => { const o = ns.flatMap(n => [[1, .8], [2, .6], [3, .55], [4, .3], [6, .12]].map(([h, g]) => [sine(), midi(n) * h * .5 * (h === 3 ? 1 : 1) * 2, g / ns.length])), lp = LP(3600), r = fast ? 6.6 : 1.1; return t => { const l = Math.sin(t * TAU * r), v = 1 + .0035 * l; let s = 0; for (const [q, f, g] of o) s += q(f * v) * g; return lp(Math.tanh(s * 1.3)) * (.8 + .2 * l) * Math.min(1, t * 60) * Math.min(1, (len - t) * 25); }; }, { peak: .55 }),
  // two saxes and a trumpet, more or less
  brass: (ns, len) => render(len, () => { const o = ns.flatMap(n => [[saw(), midi(n)], [saw(), midi(n) * 1.007]]), lp = new SVF(900, .9), f = BP(1300, .9); let c = 0; return t => { if ((c++ & 15) === 0) lp.set(420 + 3300 * ad(t, .035, .22)); const b = 1 - .05 * decay(t, .025); let s = 0; for (const [q, h] of o) s += q(h * b); lp.tick(s); return (lp.lp + f(lp.lp) * .7) * Math.min(1, t * 70) * Math.min(1, (len - t) * 22); }; }, { drive: 1.4, peak: .7 }),
  // singing fuzz guitar
  lead: (n, len) => render(len, () => { const a = saw(), b = sq(.42), f = midi(n), lp = LP(2500, .9), hp = HP(320), bp = BP(1500, 1.2); return t => { const v = 1 + .007 * Math.sin(t * TAU * 5.6) * clamp((t - .16) * 5, 0, 1) - .035 * decay(t, .02); let x = a(f * v) + b(f * v) * .6; x = Math.tanh(x * 2.6); x = hp(lp(x)); return (x + bp(x) * .6) * Math.min(1, t * 120) * Math.min(1, (len - t) * 18) * (.65 + .35 * decay(t, .5)); }; }, { peak: .55 }),
  // tremolo desert guitar for the menu
  twang: (n, len = 2.4) => { const p = pluck(midi(n), len, { bright: .62, sustain: .9985, pos: .1 }), p2 = pluck(midi(n) * 1.0025, len, { bright: .5, sustain: .9984, pos: .2 }); return render(len, () => { const a = arr(p)(), b = arr(p2)(), hp = HP(130), e = BP(2300, .9); return t => { const x = a() + b() * .6; return (hp(x) + e(x) * .5) * (.72 + .28 * Math.sin(t * TAU * 5.1)); }; }, { drive: 1.2, fade: .5, peak: .7 }); },
  ubass: n => { const f = midi(n), p = pluck(f, 1.3, { bright: .25, sustain: .998, pos: .3 }); return render(1.3, () => { const g = arr(p)(), q = sine(), lp = LP(700, .8); return t => lp(g() * 1.5) + q(f) * ad(t, .008, .5) * .8; }, { fade: .2, peak: .75 }); },
  pad: (ns, len) => render(len, () => { const o = ns.flatMap(n => [[saw(), midi(n) * .997], [saw(), midi(n) * 1.004]]), lp = new SVF(500, .8), a = nz() * 3; let c = 0; return t => { if ((c++ & 31) === 0) lp.set(420 + 260 * Math.sin(t * .9 + a)); let s = 0; for (const [q, f] of o) s += q(f); return lp.tick(s) * Math.min(1, t / .7) * Math.min(1, (len - t) / .9); }; }, { peak: .5 }),
  whistle: (n, len) => render(len, () => { const s = sine(), b = BP(midi(n), 18), f = midi(n); return t => { const v = 1 + .011 * Math.sin(t * TAU * 5.2) * clamp((t - .2) * 3, 0, 1) - .05 * decay(t, .05); return (s(f * v) * .8 + b(nz()) * 1.1) * Math.min(1, t * 14) * Math.min(1, (len - t) * 7); }; }, { peak: .5 }),
  wind: () => renderLoop(7, () => { const b = new SVF(420, 2), b2 = new SVF(900, 4); let c = 0; return t => { const w = Math.sin(t * TAU / 7) + .5 * Math.sin(t * TAU / 3.5 + 1); if ((c++ & 63) === 0) { b.set(420 + 170 * w); b2.set(820 + 260 * w); } const n = nz(); b.tick(n); b2.tick(n); return (b.bp + b2.bp * .25) * (.6 + .3 * w); }; }, .5),
};

// Songs. Pattern strings are 16 steps: x hit, X accent, o ghost, . rest.
const Em9 = [55, 62, 66, 71], A13 = [55, 61, 66, 71], G6 = [55, 59, 64, 71], A7 = [57, 61, 64, 67], C9 = [58, 62, 64, 67], D9 = [54, 60, 64, 69], B7s = [57, 62, 63, 69];
const BATTLE = {
  bpm: 109, swing: .13,
  // kind, bars
  form: [['intro', 2], ['A', 8], ['B', 4], ['A2', 8], ['brk', 4], ['C', 8], ['A', 4], ['B', 4], ['solo', 8], ['stop', 2]],
};
const K = { A: ['X..x..x...x..x..', 'X..x..x...x.x..x'], B: ['X.x...x.x.x...x.', 'X.x...x.x.x..xx.'], C: ['X...x.x...x...x.', 'X..x..x.x.x...x.'], brk: ['X.........x.....', 'X.....x...x.....'] };
const S = { A: ['....X..o.o..X..o', '....X..o.o..X.oo'], B: ['....X..o....X..o', '....X..o.o..X.o.'], C: ['....X..o.o..X...', '....X..o.o.oX..x'], brk: ['....r..r....r...', '....r.....r.r..r'] };
// bass: [step, midi, sixteenths] ; 0 = dead note
const BL = {
  Em: [[[0, 40, 2], [3, 40, 1], [4, 0, 1], [6, 50, 1], [7, 52, 2], [10, 47, 1], [11, 0, 1], [12, 50, 1], [13, 47, 1], [14, 45, 1], [15, 43, 1]], [[0, 40, 2], [3, 40, 1], [6, 50, 1], [7, 52, 1], [8, 0, 1], [10, 45, 1], [11, 46, 1], [12, 47, 2], [14, 50, 1], [15, 38, 1]]],
  A: [[[0, 45, 2], [3, 45, 1], [4, 0, 1], [6, 55, 1], [7, 57, 2], [10, 52, 1], [12, 49, 1], [13, 50, 1], [14, 52, 1], [15, 39, 1]], [[0, 45, 2], [2, 0, 1], [3, 45, 1], [6, 43, 1], [7, 45, 1], [10, 48, 1], [11, 49, 1], [12, 52, 2], [14, 43, 1], [15, 39, 1]]],
  G: [[[0, 43, 3], [3, 43, 1], [6, 50, 2], [10, 43, 1], [11, 44, 1], [12, 45, 2], [14, 52, 1], [15, 45, 1]]],
  C: [[[0, 36, 3], [3, 48, 1], [6, 36, 1], [7, 46, 1], [8, 48, 2], [11, 0, 1], [12, 43, 1], [14, 46, 1], [15, 37, 1]]], D: [[[0, 38, 3], [3, 50, 1], [6, 38, 1], [7, 48, 1], [8, 50, 2], [11, 0, 1], [12, 45, 1], [14, 48, 1], [15, 39, 1]]],
  B: [[[0, 47, 2], [2, 47, 1], [4, 45, 1], [6, 47, 2], [8, 35, 2], [10, 47, 1], [12, 45, 1], [13, 43, 1], [14, 42, 1], [15, 39, 1]]],
};
const CH = { A: ['Em', 'Em', 'A', 'Em', 'Em', 'Em', 'A', 'A'], A2: ['Em', 'A', 'Em', 'A', 'Em', 'A', 'G', 'B'], B: ['G', 'A', 'G', 'B'], C: ['C', 'D', 'Em', 'Em', 'C', 'D', 'G', 'B'], brk: ['Em', 'Em', 'Em', 'Em'], solo: ['Em', 'A', 'Em', 'A', 'C', 'D', 'Em', 'B'], intro: ['Em', 'Em'], stop: ['Em', 'B'] };
const VO = { Em: Em9, A: A13, G: G6, C: C9, D: D9, B: B7s }, OR = { Em: [52, 59, 62, 67], A: [52, 57, 61, 67], G: [50, 55, 59, 64], C: [52, 55, 58, 62], D: [50, 54, 60, 64], B: [51, 57, 59, 62] };
const GT = ['X.sS..sSx.sS.sS.', 'X.s..xsS..sSx.sS', '..sSX.sS.x.S..sS', 'X..sS.x.sSs.X.sS'];
const CL = [[[0, 52], [2, 64], [3, 62], [5, 59], [6, 62], [8, 52], [9, 64], [11, 62], [14, 57], [15, 59]], [[0, 52], [3, 64], [4, 62], [6, 64], [7, 67], [10, 62], [11, 59], [13, 57], [14, 59]]];
const BR = { A: [[7, 1], [10, 2]], A2: [[0, 1], [3, 1], [14, 2]], B: [[0, 2], [3, 1], [6, 3], [12, 2]], C: [[0, 6], [8, 2], [11, 3]], solo: [[14, 2]] };
const LD = [ // [bar, step, midi, sixteenths]
  [[0, 2, 71, 2], [0, 4, 74, 2], [0, 6, 76, 6], [0, 14, 74, 2], [1, 0, 73, 3], [1, 3, 71, 1], [1, 4, 69, 6], [2, 0, 71, 1], [2, 1, 74, 1], [2, 2, 76, 2], [2, 6, 79, 2], [2, 8, 78, 2], [2, 10, 76, 2], [2, 12, 74, 4], [3, 0, 76, 10], [4, 0, 79, 4], [4, 4, 76, 2], [4, 6, 74, 2], [4, 8, 72, 6], [5, 0, 74, 4], [5, 4, 76, 2], [5, 6, 78, 8], [6, 0, 83, 6], [6, 6, 81, 2], [6, 8, 79, 2], [6, 10, 76, 6], [7, 2, 75, 2], [7, 4, 78, 2], [7, 6, 81, 2], [7, 8, 83, 7]],
  [[0, 0, 76, 1], [0, 1, 74, 1], [0, 2, 76, 5], [0, 10, 71, 2], [0, 12, 74, 3], [1, 0, 76, 2], [1, 3, 79, 1], [1, 4, 78, 4], [1, 10, 76, 1], [1, 11, 73, 1], [1, 12, 71, 4], [2, 3, 67, 1], [2, 4, 69, 1], [2, 5, 71, 1], [2, 6, 74, 2], [2, 8, 76, 6], [3, 0, 81, 5], [3, 6, 79, 2], [3, 8, 76, 5], [4, 0, 84, 6], [4, 8, 83, 2], [4, 10, 79, 4], [5, 0, 81, 6], [5, 8, 78, 2], [5, 10, 74, 4], [6, 0, 76, 3], [6, 3, 79, 1], [6, 4, 83, 10], [7, 0, 81, 2], [7, 2, 78, 2], [7, 4, 75, 2], [7, 6, 71, 6]],
];
const MENU = { bpm: 76, swing: .09, chords: ['Em', 'Em', 'C', 'G', 'Am', 'Em', 'B', 'Em'], bass: { Em: 40, C: 36, G: 43, Am: 45, B: 35 }, arp: { Em: [52, 59, 64, 67], C: [48, 55, 64, 67], G: [55, 59, 62, 67], Am: [57, 60, 64, 69], B: [47, 54, 63, 69] }, pad: { Em: [52, 59, 67], C: [48, 55, 64], G: [50, 55, 59], Am: [48, 57, 64], B: [51, 54, 59] },
  mel: [[0, 4, 71], [0, 10, 74], [0, 12, 76], [1, 4, 74], [1, 8, 71], [2, 4, 72], [2, 10, 71], [2, 12, 67], [3, 6, 69], [3, 8, 71], [4, 4, 72], [4, 8, 76], [4, 12, 74], [5, 2, 71], [5, 8, 67], [6, 4, 66], [6, 8, 69], [6, 12, 71], [7, 0, 64]], wh: [[0, 0, 76, 10], [0, 12, 79, 4], [1, 0, 83, 12], [2, 0, 79, 8], [2, 8, 76, 8], [3, 0, 74, 14], [4, 0, 76, 8], [4, 8, 81, 8], [5, 0, 79, 6], [5, 8, 76, 6], [6, 0, 75, 8], [6, 8, 78, 8], [7, 0, 76, 14]] };

class Song {
  constructor(A, kind) { this.A = A; this.kind = kind; this.step = 0; this.t = 0; this.B = kind === 'battle' ? BATTLE : MENU; this.dt = 60 / this.B.bpm / 4; this.loops = 0; this.r = 12345; if (kind === 'battle') { this.bars = []; for (const [k, n] of BATTLE.form) for (let i = 0; i < n; i++) this.bars.push([k, i, n]); } }
  rnd() { this.r = (Math.imul(this.r, 1103515245) + 12345) & 0x7fffffff; return this.r / 0x7fffffff; }
  // every buffer the song needs, so it can be warmed up before the first bar
  keys() {
    const k = []; if (this.kind === 'battle') {
      for (const d in DR) k.push(['d:' + d, DR[d]]); const bs = new Set(); for (const c in BL) for (const p of BL[c]) for (const e of p) if (e[1]) bs.add(e[1]); for (const n of bs) k.push(['b' + n, () => INS.bass(n)]); k.push(['dead', INS.dead], ['s0', () => INS.scratch(0)], ['s1', () => INS.scratch(1)]);
      for (const n of [52, 57, 59, 62, 64, 67]) k.push(['c' + n, () => INS.clav(n)]); for (const c in VO) { k.push(['g+' + c, () => INS.gtr(VO[c], 1)], ['g-' + c, () => INS.gtr(VO[c], -1)]); k.push(['o' + c, () => INS.organ(OR[c], 16 * this.dt, true)]); for (const l of [1, 2, 3, 6]) k.push(['h' + c + l, () => INS.brass(VO[c].map((n, i) => n + (i ? 0 : 12)).concat(VO[c][3] + 5 > 76 ? [] : [VO[c][3] + 5]), l * this.dt * .92 + .03)]); }
      const ld = new Map(); for (const p of LD) for (const [, , n, l] of p) ld.set(n + '_' + l, [n, l]); for (const [q, [n, l]] of ld) k.push(['l' + q, () => INS.lead(n, l * this.dt * .96)]);
    } else {
      for (const d of ['kick', 'rim', 'shaker', 'conga', 'ride']) k.push(['d:' + d, DR[d]]); for (const c in MENU.bass) { k.push(['u' + MENU.bass[c], () => INS.ubass(MENU.bass[c])], ['u' + (MENU.bass[c] + 7), () => INS.ubass(MENU.bass[c] + 7)], ['p' + c, () => INS.pad(MENU.pad[c], 16 * this.dt + .8)]); for (const n of MENU.arp[c]) k.push(['t' + n, () => INS.twang(n)]); } for (const m of MENU.mel) k.push(['t' + m[2], () => INS.twang(m[2])]); for (const w of MENU.wh) k.push(['w' + w[2] + '_' + w[3], () => INS.whistle(w[2], w[3] * this.dt)]); k.push(['wind', INS.wind]);
    } return k;
  }
  hit(k, t, g, bus = 'dry', pan = 0, rate = 1, dur = 0) { const b = this.A.bufs.get(k); if (b) this.A._note(b, t, g, bus, pan, rate, dur, this.out); }
  schedule(until) { while (this.t < until) { const s = this.step, sw = s % 2 ? this.B.swing * this.dt : 0; this.kind === 'battle' ? this.battle(s, this.t + sw) : this.menu(s, this.t + sw); this.step++; this.t += this.dt; } }

  battle(s, t) {
    const bar = Math.floor(s / 16) % this.bars.length, i = s % 16, [sec, bi, bn] = this.bars[bar], I = this.A.inten, dt = this.dt, h = () => (this.rnd() - .5) * .006; if (s && s % (this.bars.length * 16) === 0) this.loops++;
    const ch = CH[sec][bi % CH[sec].length], v = (bi + this.loops) % 2, P = { A2: 'A', solo: 'C', intro: 'A', stop: 'B' }[sec] || sec, fill = bi % 4 === 3 && sec !== 'brk' && i >= 12, last = bi === bn - 1;
    // drums
    if (sec !== 'stop') {
      const k = K[P][v][i], sn = S[P][v][i];
      if (k !== '.' && !(fill && last)) this.hit('d:kick', t, k === 'X' ? .92 : .72); if (sn === 'X' && !fill) this.hit('d:snare', t + .004, .78); if (sn === 'x') this.hit('d:snare', t, .5); if (sn === 'o') this.hit('d:snare', t + h(), .13 + .06 * this.rnd()); if (sn === 'r') this.hit('d:rim', t, .5, 'wet', .2);
      if (fill) { const r = this.rnd(); if (last) { const n = i - 12; this.hit(n < 2 ? 'd:snare' : 'd:tom', t, .62 + n * .07, 'dry', -.3 + n * .2, n < 2 ? 1 : 1.25 - n * .14); if (r > .5) this.hit('d:tom', t + dt / 2, .4, 'dry', .2, 1.1); } else this.hit('d:snare', t, i === 12 ? .75 : .25 + .3 * r); }
      if (sec !== 'brk') { if (I > .72 && (P === 'C' || P === 'B')) { if (i % 2 === 0) this.hit('d:ride', t, i % 4 === 0 ? .30 : .2, 'dry', .35); } else if (i === 14 && v) this.hit('d:open', t, .26, 'dry', .25, 1, dt * 1.7); else this.hit('d:hat', t + h(), (i % 4 === 0 ? .34 : i % 2 === 0 ? .25 : .13) * (.85 + .3 * this.rnd()), 'dry', .25); }
      if (i === 0 && bi === 0 && sec !== 'intro' && sec !== 'brk') this.hit('d:crash', t, .4, 'wet', -.3);
    } else { if (i % 8 === 0 || (bi && i % 4 === 0)) this.hit('d:kick', t, .9); if (bi === 1 && i >= 8) this.hit(i < 12 ? 'd:snare' : 'd:tom', t, .4 + (i - 8) * .06, 'dry', (i - 12) * .1, i < 12 ? 1 : 1.3 - (i - 12) * .12); if (i === 0) this.hit('d:crash', t, .35, 'wet', .3); }
    // congas and shaker
    if (sec !== 'stop' && (I > .12 || sec === 'brk')) { const c = '..h.L.hh..l.L.hs'[i], g = sec === 'brk' ? .5 : .27; if (c === 'h') this.hit('d:conga', t + h(), g * .8, 'wet', -.45, 1.18); if (c === 'l' || c === 'L') this.hit('d:conga', t + h(), g, 'wet', -.35, .86); if (c === 's') this.hit('d:slap', t, g, 'wet', -.45); this.hit('d:shaker', t + h(), i % 4 === 2 ? .2 : .1, 'dry', .55); }
    // bass
    const bl = BL[ch][(bi >> 1) % BL[ch].length]; if (sec === 'intro' ? bi === 1 && i >= 10 : sec === 'stop' ? i < 8 : true) for (const [st, n, l] of bl) if (st === i) n ? this.hit('b' + n, t + .004, (st === 0 ? .82 : .68) * (.9 + .15 * this.rnd()), 'dry', 0, 1, l * dt * .95 + .02) : this.hit('dead', t, .5);
    if (sec === 'intro') return;
    // clav, answers the bass
    if ((sec === 'A2' || sec === 'brk' || sec === 'A' && bi >= 4 || sec === 'solo' && I > .5) && I > .08) for (const [st, n] of CL[v]) if (st === i) this.hit('c' + (ch === 'A' && n === 62 ? 62 : n), t + h(), .34 * (sec === 'brk' ? 1.2 : 1) * (.8 + .4 * this.rnd()), 'dry', -.5, ch === 'G' ? 1.189 : ch === 'C' ? .794 : ch === 'D' ? .891 : 1, dt * 1.3);
    // wah guitar
    if (I > .22 && sec !== 'stop' && !(sec === 'brk' && bi < 2)) { const c = GT[(bi + (sec === 'B' ? 2 : 0) + this.loops) % 4][i]; if (c === 's' || c === 'S') this.hit(c === 'S' ? 's1' : 's0', t + h(), .30 * (c === 'S' ? 1 : .75), 'dry', .5); if (c === 'x' || c === 'X') this.hit((c === 'X' ? 'g-' : 'g+') + ch, t, c === 'X' ? .46 : .38, 'wet', .5, 1, c === 'X' ? dt * 2.4 : dt * 1.2); }
    // organ holds the chord
    if (I > .46 && sec !== 'brk' && sec !== 'stop' && i === 0) this.hit('o' + ch, t, sec === 'C' || sec === 'solo' ? .32 : .2, 'wet', -.2);
    // horns
    if ((I > .62 || sec === 'stop') && (BR[sec] || sec === 'stop')) { const p = sec === 'stop' ? (bi ? [[0, 1], [3, 1], [6, 2]] : [[0, 1], [3, 3]]) : BR[sec]; if (sec === 'B' || sec === 'stop' || sec === 'C' || bi % 2 === 1) for (const [st, l] of p) if (st === i) this.hit('h' + ch + l, t, .44, 'wet', .12); }
    // lead
    if (sec === 'solo' && I > .3) for (const [b, st, n, l] of LD[this.loops % 2]) if (b === bi && st === i) this.hit('l' + n + '_' + l, t, .36, 'wet', .08);
  }

  menu(s, t) {
    const i = s % 16, bar = Math.floor(s / 16), b = bar % 8, ph = Math.floor(bar / 8) % 4, ch = MENU.chords[b], dt = this.dt;
    if (i === 0) this.hit('p' + ch, t, .34, 'wet', b % 2 ? .25 : -.25);
    const root = MENU.bass[ch]; if (bar >= 4) { if (i === 0) this.hit('u' + root, t, .72); if (i === 7) this.hit('u' + root, t, .4, 'dry', 0, 1, dt * 1.6); if (i === 10) this.hit('u' + (root + 7), t, .5); }
    const A = MENU.arp[ch], ar = { 0: 0, 3: 1, 6: 2, 8: 3, 11: 2, 14: 1 }[i]; if (ar !== undefined && ph !== 3) this.hit('t' + A[ar], t + ar * .004, .30, 'wet', -.35);
    if (bar >= 8 && ph !== 2) { if (i === 0 || i === 10 && b % 2) this.hit('d:kick', t, .5); if (i === 8) this.hit('d:rim', t, .42, 'wet', .2); if (i % 4 === 2) this.hit('d:ride', t, .09, 'dry', .3); }
    if (bar >= 4) this.hit('d:shaker', t, i % 4 === 0 ? .13 : i % 2 ? .04 : .08, 'dry', .45); if (bar >= 8 && i === 13 && b % 2) this.hit('d:conga', t, .2, 'wet', -.5, .8); if (bar >= 8 && i === 14 && b % 2) this.hit('d:conga', t, .24, 'wet', -.5, .7);
    if (ph === 1 || ph === 3) for (const [B, st, n] of MENU.mel) if (B === b && st === i) this.hit('t' + n, t, .56, 'wet', .2);
    if (ph === 2) for (const [B, st, n, l] of MENU.wh) if (B === b && st === i) this.hit('w' + n + '_' + l, t, .22, 'wet', .1);
  }
}

// ---- echo ----------------------------------------------------------------------
// Delays that feed each other: every turn takes away more of the high notes than of the low ones, and no two turns take equally long.
// Convolution with seconds of noise sounds much the same and costs ten times as much. T: seconds of each delay; lo, hi: seconds until low and high notes have fallen by 60 dB, crossing at fc; g: loudness, eh of it for high notes above ec
const ARENA = { T: [.019, .029, .041, .053, .067, .083], lo: 3.416, hi: 1.655, fc: 1666, g: .2092, eh: .3857, ec: 7132 }, ROOM = { T: [.011, .017, .027, .041], lo: 1.756, hi: .858, fc: 1362, g: .1106, eh: .3746, ec: 6451 }; // for shots and blasts, and for the music

// ---- public API ---------------------------------------------------------------
export const SOUND_NAMES = Object.keys(SFX), LOOP_NAMES = Object.keys(LOOPS);

const LOUD = { sfx: .36, music: .8 }, TAPS = .5; // the level of a slider that is all the way up, and of a menu button next to it
export class Audio3D {
  constructor(G) { this.G = G; this.ctx = null; this.muted = false; this.vol = { sfx: .5, music: .5, engine: .5 }; this.inten = .5; this.want = null; this.song = null; this.voices = []; this.loops = new Map(); this.engines = new Map(); this.bufs = new Map(); this.queue = []; this.last = {}; this.rr = {}; this.lag = 1; this.ears = [{ x: 0, y: 0, z: 0, rx: 1, ry: 0, rz: 0, side: 0 }]; }

  unlock() {
    try {
      if (!this.ctx) {
        const C = globalThis.AudioContext || globalThis.webkitAudioContext, lite = this.lite = !!this.G.gfx?.q.light, o = { latencyHint: lite ? .06 : PHONE ? 'balanced' : 'interactive' }; if (!C) return; let x; try { x = new C(lite ? { ...o, sampleRate: 24000 } : o); } catch { x = new C(o); } // the light way: half the numbers for every sound, and nothing is missed on the speakers of a television or a small phone if (x.sampleRate > 48000) { x.close(); x = new C({ ...o, sampleRate: 48000 }); } // a sound card may run at 96 or 192 kHz, but the echo only takes a buffer in the rate of its context, and that would be four times the work for nothing
        this._build(x); this._warm(); if (this.muted) this._nap(300); const c = this.ctx, tick = () => { clearInterval(this.timer); if (c.state === 'running') this.ran = true, this.timer = setInterval(() => this._pump(), 60); }; c.onstatechange = tick; tick(); }
      if (this.ctx.state !== 'running' && !this.asleep && !this.muted) { const p = this.ctx.resume(); if (p && p.catch) p.catch(() => {}); } // iOS calls it interrupted after a phone call or another app
    } catch (e) { console.warn('audio off:', e && e.message); this.ctx = null; }
  }

  _build(ctx) {
    this.ctx = ctx; this.lvl = []; SR = Math.min(48000, ctx.sampleRate); const g = (v = 1) => { const n = ctx.createGain(); n.gain.value = v; return n; };
    const comp = (th, ratio, at, re, kn = 6) => { const c = ctx.createDynamicsCompressor(); c.threshold.value = th; c.ratio.value = ratio; c.attack.value = at; c.release.value = re; c.knee.value = kn; return c; };
    this.master = g(this.muted ? 0 : 1); const glue = comp(-14, 3, .008, .2), lim = comp(-4, 20, .001, .09, 0), clip = ctx.createWaveShaper(), n = 2049, cv = new Float32Array(n);
    for (let i = 0; i < n; i++) { const x = (i / (n - 1) * 2 - 1), a = Math.abs(x); cv[i] = Math.sign(x) * (a < .8 ? a : .8 + .17 * Math.tanh((a - .8) / .17)); } clip.curve = cv;
    this.master.connect(clip).connect(ctx.destination);
    // the two sliders come last: in front of a compressor it would give back half of what they take away
    this.sfx = g(this._level('sfx')); this.sfx.connect(this.master); this.mus = g(this._level('music')); this.mus.connect(this.master);
    this.mix = g(1); this.mix.connect(glue).connect(lim).connect(this.sfx); this.world = g(1); this.world.connect(this.mix); this.engBus = g(0); this.engBus.connect(this.mix);
    this.taps = g(TAPS); this.taps.connect(this.sfx); // the buttons of the menus: the same on every page, and no louder than the music there
    this.duck = g(1); const mc = comp(-16, 2, .02, .2); this.duck.connect(this.mus); this.musIn = g(.5); this.musIn.connect(mc).connect(this.duck);
    this.rev = this._echo(this.lite ? { ...ARENA, T: [.029, .053, .083], g: .296 } : ARENA, g); this.air = 0; this.room = this._echo(ROOM, g); // heard while there is a song
  }
  // Each delay gets the sum of all, turned so that nothing is lost or gained: x - 2/n * sum. No createIIRFilter here: it plays seconds of sound through every new filter, which stops the page for 20 ms and more
  _echo(e, g) {
    const c = this.ctx, n = e.T.length, inp = g(e.g), neg = g(-1), sum = g(-2 / n), split = c.createChannelSplitter(n), all = c.createChannelMerger(n), sides = c.createChannelMerger(2);
    const shelf = (db, hz) => { const f = c.createBiquadFilter(); f.type = 'highshelf'; f.gain.value = db; f.frequency.value = hz; return f; }, out = shelf(20 * Math.log10(e.eh), e.ec);
    inp.channelCount = 1; inp.channelCountMode = 'explicit'; inp.connect(neg); all.connect(split);
    e.T.forEach((t, i) => { const d = c.createDelay(.2), f = shelf(60 * t * (1 / e.lo - 1 / e.hi), e.fc); d.delayTime.value = (Math.round(t * SR) - 128) / SR; // whole samples, or every turn would dull the sound; and one block less, because a circle of nodes takes that much longer than its delay
      (i < n / 2 ? inp : neg).connect(d); split.connect(d, i); d.connect(g(10 ** (-3 * t / e.lo))).connect(f); f.connect(all, 0, i); f.connect(sum); sum.connect(all, 0, i); split.connect(sides, i, i & 1); });
    sides.connect(out); inp.out = out; return inp;
  }
  _buf(key, make) { return this.bufs.get(key) || this._keep(key, make()); }
  _keep(key, d) { const b = this.ctx.createBuffer(1, d.length, SR); b.copyToChannel(d, 0); this.bufs.set(key, b); return b; }
  _allKeys() { const k = []; for (const n in SFX) for (let i = 0; i < SFX[n][0]; i++) k.push([`${n}#${i}`, SFX[n][6]]); for (const n in LOOPS) k.push(['loop:' + n, LOOPS[n][2]]); return k; }
  _engKeys(type) { return [['eng:' + type, () => engineLoop(ENG[type], false)], ['engH:' + type, () => engineLoop(ENG[type], true)]]; }
  _library(songs = ['battle', 'menu']) { return [...['ui', 'ok'].map(n => [`${n}#0`, SFX[n][6]]), ...this._allKeys(), ...Object.keys(ENG).flatMap(t => this._engKeys(t)), ...songs.flatMap(k => new Song(this, k).keys())]; }
  _warm() { this.queue.push(...this._library(this.G.set?.battle ? undefined : ['menu'])); this._slice(); } // everything, the most urgent sounds first; the song of the battle is 12 MB, for those who want to hear it
  learn(kind) { if (this._ok()) { this.queue.push(...new Song(this, kind).keys()); this._slice(); } } // a song that will be needed soon
  _slice() { // what is needed next: by a worker, or, where there is none, in short slices between the frames
    const need = () => this.queue = this.queue.filter(([k]) => !this.bufs.has(k)), L = need();
    if (L.length && !this.worker && !this.alone) try {
      let made = 0; const w = this.worker = new Worker(import.meta.url, { type: 'module' }), end = ok => { w.terminate(); this.worker = null; if (!ok) this.alone = true; if (need().length) this._slice(); };
      w.onmessage = ({ data }) => { if (!data) end(made > 0); else { made++; if (!this.bufs.has(data[0])) this._keep(...data); } }; w.onerror = e => { e.preventDefault?.(); end(false); }; w.postMessage(SR); // it may have finished just when something new was asked for: then the next one makes that
    } catch { this.alone = true; }
    if (this.worker) { this.worker.postMessage(L.map(([k]) => k)); return; } if (this.slicing || !L.length) return; this.slicing = true; const run = () => { const t0 = now(); try { while (this.queue.length && now() - t0 < 5) { const [k, m] = this.queue.shift(); this._buf(k, m); } } catch (e) { console.warn('audio synth', e); } if (this.queue.length) setTimeout(run, 12); else this.slicing = false; }; setTimeout(run, 0); }
  _ok() { return this.ctx && this.ctx.state !== 'closed'; }
  _level(k) { return LOUD[k] * this.vol[k] ** 1.5; } // half the slider sounds about half as loud

  _spatial(pos, ref) { // -> gain, pan, low-pass cutoff, distance
    const top = SR * .45; if (!pos) return { g: 1, p: 0, f: Math.min(20000, top), d: 0 }; let e = null, x = 0, y = 0, z = 0, d = Infinity; for (const q of this.ears) { const i = pos.x - q.x, j = pos.y - q.y, k = pos.z - q.z, l = Math.sqrt(i * i + j * j + k * k); if (l < d) { e = q; x = i; y = j; z = k; d = l; } } const k = Math.max(0, d - ref * .5); // heard by whoever is closer
    return { g: ref / (ref + k * 1.15) * clamp((330 - d) / 80, 0, 1), p: d > .5 ? clamp(e.side + (x * e.rx + y * e.ry + z * e.rz) / d * Math.min(1, d / 9) * (e.side ? .4 : .8), -.85, .85) : e.side, f: clamp(19000 * Math.exp(-d / 62) + 750, 750, Math.min(19000, top)), d };
  }
  _chain(sp, bus) { const c = this.ctx, g = c.createGain(), lp = c.createBiquadFilter(), p = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); lp.type = 'lowpass'; lp.Q.value = .3; lp.frequency.value = sp.f; if (p.pan) p.pan.value = sp.p; lp.connect(p).connect(g).connect(bus); return { g, lp, p }; }

  play(name, pos = null, gain = 1, rate = 1) {
    const S0 = SFX[name]; if (!S0 || !this._ok() || this.muted) return; if (this.ctx.state !== 'running') { if (this.asleep && !pos && !document.hidden) this.ctx.resume().then(() => { this._nap(700); this.play(name, null, gain, rate); }).catch(() => {}); return; }
    try {
      const tap = (name === 'ui' || name === 'ok') && this.G?.state !== 'play', [vars, vol, send, pri, max, ref] = S0, t = this.ctx.currentTime, sp = this._spatial(pos, ref), v = vol * gain * sp.g; if (!(v > .004)) return;
      if (t - (this.last[name] ?? -1) < (pri < 2 ? .028 : .012) && pos) return; this.last[name] = t;
      const same = this.voices.filter(q => q.name === name); if (same.length >= max) this._kill(same[0]);
      if (this.voices.length >= (this.lite ? 14 : 30)) { let w = this.voices[0]; for (const q of this.voices) if (q.pri < w.pri || q.pri === w.pri && q.v < w.v) w = q; if (w.pri > pri) return; this._kill(w); }
      const i = this.rr[name] = ((this.rr[name] ?? -1) + 1) % vars, b = this._buf(`${name}#${i}`, S0[6]), s = this.ctx.createBufferSource(); s.buffer = b; s.playbackRate.value = clamp(rate, .2, 4) * (vars > 1 ? 1 + (Math.random() - .5) * .07 : 1);
      const c = this._chain(sp, tap ? this.taps : this.world); c.g.gain.value = v; s.connect(c.lp); if (send && !tap) { c.r = this.ctx.createGain(); c.r.gain.value = vol * gain * send * Math.sqrt(sp.g) * .8; c.lp.connect(c.r).connect(this.rev); if (!this.air) this.rev.out.connect(this.world); this.air = Math.max(this.air, t + b.duration * 2 + 4); }
      const vo = { name, pri, v, s, c, tap }; this.voices.push(vo); s.onended = () => { this._drop(vo); }; s.start(t + Math.min(.35, sp.d > 40 ? (sp.d - 40) / 600 : 0));
      if (pri >= 4 && v > .3) { const d = this.duck.gain; d.cancelScheduledValues(t); d.setTargetAtTime(name === 'big' || name === 'jet' ? .45 : .68, t, .02); d.setTargetAtTime(1, t + .25, .35); }
    } catch (e) { /* a lost voice is harmless */ }
  }
  _kill(v) { const t = this.ctx.currentTime; v.c.g.gain.setTargetAtTime(0, t, .012); try { v.s.stop(t + .06); } catch { /* not started */ } this.voices = this.voices.filter(q => q !== v); }
  _cut(t = this.ctx.currentTime) { for (const v of [...this.voices]) if (!v.tap) this._kill(v); this.mix.gain.cancelScheduledValues(t); this.mix.gain.setTargetAtTime(0, t, .03); } // nothing of this scene is heard in the next one
  _drop(v) { this.voices = this.voices.filter(q => q !== v); try { v.c.g.disconnect(); v.c.r?.disconnect(); v.c.lp.disconnect(); } catch { /* gone */ } }

  loop(key, name, on, pos = null) {
    const L = LOOPS[name]; if (!L || !this._ok()) return; const t = this.ctx.currentTime; let l = this.loops.get(key);
    if (l && (l.name !== name || !on)) { if (l.name !== name || !l.off) { l.c.g.gain.cancelScheduledValues(t); l.c.g.gain.setTargetAtTime(0, t, .07); try { l.s.stop(t + .5); } catch { /* stopped */ } this.loops.delete(key); } l = null; } if (!on || this.ctx.state !== 'running') return;
    try {
      const sp = this._spatial(pos, L[1]); if (!l) { const s = this.ctx.createBufferSource(); s.buffer = this._buf('loop:' + name, L[2]); s.loop = true; const c = this._chain(sp, this.world); c.g.gain.value = 0; s.connect(c.lp); s.onended = () => c.g.disconnect(); s.playbackRate.value = .95 + Math.random() * .1; s.start(t, Math.random() * s.buffer.duration); l = { name, s, c }; this.loops.set(key, l); }
      l.c.g.gain.setTargetAtTime(L[0] * sp.g, t, .05); l.c.lp.frequency.setTargetAtTime(sp.f, t, .06); l.c.p.pan?.setTargetAtTime(sp.p, t, .06);
    } catch (e) { /* ignore */ }
  }
  stopLoops() { for (const [k, l] of [...this.loops]) this.loop(k, l.name, false); }

  _engine(car) {
    const id = car.def?.id, type = CAR_ENG[id] || 'v8', E = ENG[type], c = this.ctx; for (const [k, m] of this._engKeys(type)) this._buf(k, m);
    const lp = c.createBiquadFilter(), pan = c.createStereoPanner ? c.createStereoPanner() : c.createGain(), form = E.form.map(([f, db, q]) => { const p = c.createBiquadFilter(); p.type = 'peaking'; p.frequency.value = f; p.gain.value = db; p.Q.value = q; return p; }), gain = to => { const g = c.createGain(); g.gain.value = 0; g.connect(to); return g; }, lo = gain(form[0]), hi = gain(form[0]), src = (k, to) => { const s = c.createBufferSource(); s.buffer = this.bufs.get(k + type); s.loop = true; s.start(c.currentTime, Math.random() * .5); s.connect(to); return s; };
    lp.type = 'lowpass'; lp.Q.value = .7; lp.frequency.value = 900; form[0].connect(form[1]).connect(form[2]).connect(lp).connect(pan).connect(this.engBus); const a = src('eng:', lo), b = src('engH:', hi);
    let w = null, wg = null; if (E.whine) { w = c.createOscillator(); w.type = 'sine'; w.connect(wg = gain(pan)); w.start(); }
    for (const q of [lp.frequency, pan.pan, w?.frequency]) if (q) q.automationRate = 'k-rate'; // once per block of 3 ms is smooth enough, and a filter that moves with every sample costs three times as much
    return { type, E, lp, pan, lo, hi, a, b, w, wg, rpm: .1, load: 0, gear: 0, shift: 0 };
  }
  _freeEngine(k, e) { const t = this.ctx.currentTime; for (const g of [e.lo, e.hi, e.wg]) g?.gain.setTargetAtTime(0, t, .06); for (const s of [e.a, e.b, e.w]) try { s?.stop(t + .4); } catch { /* stopped */ } e.a.onended = () => e.pan.disconnect(); this.engines.delete(k); }

  update(dt) {
    if (!this._ok()) return;
    try {
      const G = this.G, t = this.ctx.currentTime, V = G.views, two = V.length > 1; this.ears.length = V.length; V.forEach(({ cam }, i) => { const m = cam.matrixWorld.elements, e = this.ears[i] ||= {}; e.rx = m[0]; e.ry = m[1]; e.rz = m[2]; e.x = m[12]; e.y = m[13]; e.z = m[14]; e.side = two && !G.gfx.rows ? i * .7 - .35 : 0; }); // side by side, each player hears on their own side
      this.lag += dt; if (dt && this.lag < .03) return; dt = dt && this.lag; this.lag = 0; // every value glides, so thirty steps a second are enough
      const st = G.still ? 'still' : G.state, lvl = st === 'play' ? 1 : st === 'title' ? .3 : st === 'end' ? .35 : 0; [[this.engBus, lvl * .52 * this.vol.engine ** 1.5, .12], [this.world, st === 'title' ? .38 : 1, .15]].forEach(([n, v, tau], i) => { if (v !== this.lvl[i]) n.gain.setTargetAtTime(this.lvl[i] = v, t, tau); }); if (st !== 'play' && st !== 'title' && st !== 'end' && this.loops.size) this.stopLoops();
      if (this.ctx.state !== 'running') return;
      const near = []; for (const c of G.cars || []) if (c.alive && c.pos && lvl && this.vol.engine) near.push([c.own ? -1 : this._spatial(c.pos, 13).d, c]); near.sort((a, b) => a[0] - b[0]); const keep = new Set();
      for (const [d, car] of near.slice(0, this.lite ? 3 : 5)) { // the players and the closest rivals
        if (d > 140) break; keep.add(car); let q = this.engines.get(car); if (!q) this.engines.set(car, q = this._engine(car)); const E = q.E, top = car.def?.speed || 35, sp = Math.abs(car.speed || 0) / top, thr = Math.abs(car.input?.throttle || 0), air = car.grounded === false;
        const gears = E.gears, gp = clamp(sp, 0, .999) * gears, want = Math.floor(gp + (q.gear > gp - 1 && gp < q.gear + .12 ? .0 : 0)); if (want > q.gear || want < q.gear && gp < q.gear - .12) { if (want > q.gear) q.shift = .14; q.gear = want; } q.shift = Math.max(0, q.shift - dt);
        let rpm = .10 + (q.gear === 0 ? .82 * (gp - q.gear) : .42 + .46 * clamp(gp - q.gear, -.1, 1.05)); if (sp > 1) rpm += (sp - 1) * .35; rpm = Math.max(rpm, .1 + thr * (air ? .8 : .22)); if (car.nitroOn) rpm += .10; if (q.shift > 0) rpm *= .82; if (car.frozen > 0) rpm = .06;
        q.rpm += (rpm - q.rpm) * (1 - Math.exp(-dt * (rpm > q.rpm ? 7 : 5))); const load = q.shift > 0 ? .15 : clamp(thr * .85 + (car.nitroOn ? .3 : 0) + .12, 0, 1.15); q.load += (load - q.load) * (1 - Math.exp(-dt * 9));
        const s = this._spatial(car.pos, car.own ? 40 : 13), r = lerp(E.idle, E.top, clamp(q.rpm, 0, 1.15)) * (1 + .006 * Math.sin(t * 7.3 + (car.id || 0))), hot = clamp(q.rpm * .75 + q.load * .55 - .25, 0, 1);
        const vol = E.gain * s.g * (.42 + .42 * q.load + .2 * q.rpm) * (car.own ? .92 : .8); for (const n of [q.a, q.b]) n.playbackRate.setTargetAtTime(r, t, .03); q.lo.gain.setTargetAtTime((1 - hot * .72) * .95 * vol, t, .055); q.hi.gain.setTargetAtTime(hot * .85 * vol, t, .055);
        q.lp.frequency.setTargetAtTime(Math.min(s.f, 380 + 900 * q.rpm + 5200 * q.load * (.35 + q.rpm)), t, .05); if (q.pan.pan) q.pan.pan.setTargetAtTime(car.own && !two ? s.p * .3 : s.p, t, .06);
        if (q.w) { q.w.frequency.setTargetAtTime(700 + 3600 * q.rpm + 900 * q.load, t, .12); q.wg.gain.setTargetAtTime(E.whine * .05 * q.load * (.2 + q.rpm) * vol, t, .15); }
      }
      for (const [k, q] of [...this.engines]) if (!keep.has(k)) this._freeEngine(k, q);
    } catch (err) { if (!this.warned) { this.warned = true; console.warn('audio update', err); } }
  }

  // The audio thread costs power even in silence: it stops while the game is paused, hidden or muted. A menu click wakes it for as long as it sounds.
  sleep(on, gap = 0) { this.asleep = on; if (!this._ok()) return; const t = this.ctx.currentTime; this.mus.gain.setTargetAtTime(on ? 0 : this._level('music'), t + gap, on ? .05 : .2); if (on) { this._cut(t); this._nap(document.hidden ? 0 : 450); } else { this.mix.gain.setTargetAtTime(1, t, .1); this.unlock(); } }
  _nap(ms) { clearTimeout(this.nap); this.nap = setTimeout(() => { if (!this._ok() || !(this.asleep || this.muted)) return; if (this.asleep) this.mus.gain.setValueAtTime(0, this.ctx.currentTime); this.ctx.suspend().catch(() => {}); }, ms); }
  music(kind, scene = true) { // 'menu', 'battle' or null. scene: a new one begins, and nothing of the old one is heard in it
    if (kind !== 'menu' && kind !== 'battle') kind = null; const same = kind === this.want && (this.song || !kind), woke = this.asleep;
    if (woke && !scene) { if (!same) { this.want = kind; this._end(.01); } return; } // chosen in the pause menu: heard when the battle goes on
    if (woke) this.sleep(false, same ? 0 : .4); // the rest of the paused song is over before anything is heard
    if (same) return; this.want = kind; if (!this._ok()) return; this._end(woke ? .01 : .25); if (scene) { const t = this.ctx.currentTime; this._cut(t); this.mix.gain.setTargetAtTime(1, t + .25, .1); } if (kind) this._start(kind);
  }
  _end(fade) { const s = this.song; if (!s) return; this.song = null; const t = this.ctx.currentTime, g = s.out.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0, t, fade); setTimeout(() => { try { s.out.disconnect(); if (!this.song) this.room.out.disconnect(); } catch { /* gone */ } }, 2500); s.wind?.stop(t + 2); }
  _start(kind) {
    const s = this.song = new Song(this, kind); s.out = this.ctx.createGain(); s.out.gain.value = 0; s.out.connect(this.musIn); this.room.out.connect(this.duck); s.send = this.ctx.createGain(); s.send.gain.value = 1; s.out.connect(s.send); s.keysLeft = s.keys().filter(([k]) => !this.bufs.has(k)); this.queue.unshift(...s.keysLeft); this._slice();
  }
  _note(buf, t, g, bus, pan, rate, dur, out) {
    const c = this.ctx, s = c.createBufferSource(), a = c.createGain(); s.buffer = buf; s.playbackRate.value = rate; a.gain.value = g; let n = s.connect(a); if (pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = pan; n = n.connect(p); } n.connect(out); if (bus === 'wet') { const w = c.createGain(); w.gain.value = .5; n.connect(w); w.connect(this.room); }
    s.start(Math.max(t, 0)); if (dur) { a.gain.setValueAtTime(g, t + dur); a.gain.setTargetAtTime(0, t + dur, .018); s.stop(t + dur + .15); }
  }
  _pump() { // look-ahead scheduler
    try {
      const c = this.ctx, G = this.G; if (!c || c.state !== 'running') return; if ((G.still || G.state === 'load') && this.engines.size + this.loops.size) this.update(0); // no frame tells the engines there that their cars are gone
      if (this.air && c.currentTime > this.air) { this.air = 0; this.rev.out.disconnect(); } // the echo has died away: its circles would turn on for ever
      if (this.want && !this.song) this._start(this.want); const s = this.song; if (!s) return;
      if (!s.ready) { if (s.keysLeft.some(([k]) => !this.bufs.has(k))) return; s.ready = true; s.t = c.currentTime + .08; s.out.gain.setTargetAtTime(s.kind === 'battle' ? .75 : 1, s.t, .5); if (s.kind === 'menu') { const w = s.wind = c.createBufferSource(); w.buffer = this.bufs.get('wind'); w.loop = true; const g = c.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(.10, c.currentTime, 1.5); w.connect(g).connect(s.out); w.start(); } }
      if (s.t < c.currentTime - .25) s.t = c.currentTime + .05; // after a throttled tab, carry on from here
      s.schedule(c.currentTime + .28);
    } catch (e) { if (!this.warnedM) { this.warnedM = true; console.warn('audio music', e); } }
  }
  // the engines are silent in the menus: while their slider moves, one of them says how loud they will be
  _rev() {
    if (!this._ok() || this.muted) return; if (this.asleep) { this.ctx.resume().catch(() => {}); this._nap(1800); } const c = this.ctx, now = performance.now(); if (now - (this.revved || 0) < 350) return; this.revved = now; const type = CAR_ENG[CARS[this.G.ui?.look ?? this.G.opts?.car]?.id] || 'v8', E = ENG[type], [k, make] = this._engKeys(type)[1];
    const s = c.createBufferSource(), g = c.createGain(), t = c.currentTime + .02; s.buffer = this._buf(k, make); s.loop = true; s.playbackRate.setValueAtTime(E.idle, t); s.playbackRate.linearRampToValueAtTime(E.top * .6, t + .45); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(E.gain * .4 * this.vol.engine ** 1.5, t + .06); g.gain.setTargetAtTime(0, t + .5, .08); s.connect(g).connect(this.mix); s.start(t); s.stop(t + 1);
  }
  intensity(v) { this.inten = clamp(+v || 0, 0, 1); }
  setMute(b) { this.muted = !!b; if (!this._ok()) return; this.master.gain.setTargetAtTime(b ? 0 : 1, this.ctx.currentTime, .03); if (b) this._nap(300); else this.unlock(); }
  setVol(k, v) { if (!(k in this.vol)) return; this.vol[k] = clamp(+v || 0, 0, 1); if (k === 'engine') { this._rev(); return; } if (this._ok()) (k === 'sfx' ? this.sfx : this.mus).gain.setTargetAtTime(this._level(k), this.ctx.currentTime, .04); if (this.asleep && this._ok() && !this.muted) { this.ctx.resume().catch(() => {}); this._nap(1800); if (k === 'sfx') this.play('ui'); } } // a slider moved in the pause menu can be heard
}

// The worker: gets the sample rate, then lists of names, the latest list first. Every sound goes to the page as soon as it is ready, and an empty message says that it was the last one.
if (typeof document === 'undefined' && typeof postMessage === 'function') {
  const make = new Map(new Audio3D(null)._library()); let L = null, on = false;
  const run = () => { const k = L.shift(), f = make.get(k); make.delete(k); if (f) { const d = f(); postMessage([k, d], [d.buffer]); } if (L.length) setTimeout(run); else { on = false; postMessage(null); } };
  onmessage = ({ data }) => { if (typeof data === 'number') { SR = data; return; } L = data; if (!on && L.length) { on = true; setTimeout(run); } };
}
