// Cosmos: a seventies custom van with an airbrushed night sky. Model: tools/blender/models/cosmos.py (same measures).
import { TAU, clamp, lerp, smooth, rng, fbm2 } from '../util.js';

const SILVER = '#dfe5ee', TEAL = '#35d6c6', NIGHT = '#0b0830';
// ---- airbrush: everything below draws in metres, straight on the car -----------------------------------------------
const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.max(1, Math.ceil(w)), height: Math.max(1, Math.ceil(h)) }).getContext('2d');
const ramp = (R, t) => { t = clamp(t, 0, .9999) * (R.length - 1); const i = t | 0, f = t - i, a = R[i], b = R[i + 1]; return [lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)]; };
const ROSE = [[11, 9, 50], [40, 18, 118], [128, 34, 176], [236, 84, 192], [255, 176, 226]], AQUA = [[11, 9, 50], [20, 38, 136], [22, 118, 190], [80, 214, 216], [214, 255, 248]];
// gas cloud around a centre line: c(a) = height, w(a) = half width, hue(a) 0 aqua .. 1 rose, streak(a) 0 billows .. 1 combed along a. Made in steps of a few rows, then laid on where it belongs.
function* cloud(a0, b0, a1, b1, { c, w, hue, streak = () => 0, gain = 1, seed = 0 }, q = 96) {
  const W = Math.ceil((a1 - a0) * q), H = Math.ceil((b1 - b0) * q), k = canvas(W, H), I = k.createImageData(W, H), D = I.data;
  for (let j = 0, o = 0; j < H; j++) { if (j % 24 === 23) yield; for (let i = 0; i < W; i++, o += 4) {
    const a = a0 + (i + .5) / q, b = b0 + (j + .5) / q, y = b - c(a), s = streak(a), wp = fbm2(a * 1.6 + 5 + seed, b * 1.6 + 11, 3) - .5, u = a * lerp(3.0, .9, s) + wp * 2.4, v = lerp(b * 3.0, y / w(a) * 2.2, s) + wp * 1.8 + 30 + seed;
    const e = Math.exp(-((y / w(a)) ** 2) * 1.15), n = fbm2(u, v, 5), m = smooth(.24, .74, n), dust = 1 - .72 * (1 - s) * smooth(.50, .62, fbm2(u * .8 + 47, v * .9 + 3, 4)), t = clamp(gain * (e * (.20 + 1.02 * m) * dust + .05 * n), 0, 1), h = clamp(hue(a) + (fbm2(a * 1.3 + 71 + seed, b * 1.5 + 8, 3) - .5) * 2.4, 0, 1), A = ramp(AQUA, t), B = ramp(ROSE, t);
    D[o] = lerp(A[0], B[0], h); D[o + 1] = lerp(A[1], B[1], h); D[o + 2] = lerp(A[2], B[2], h); D[o + 3] = 255;
  } }
  k.putImageData(I, 0, 0); return g => { g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(k.canvas, a0, b0, a1 - a0, b1 - b0); };
}
function glow(g, x, y, r, c, a = 1) { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(.35, `rgba(${c},${a * .38})`); q.addColorStop(1, `rgba(${c},0)`); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.restore(); }
function star(g, x, y, r, c = '#fff') { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }
function flare(g, x, y, r, c = '#fff', rot = 0) { g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = c; for (const [l, w, t] of [[1, .055, 0], [.72, .055, 1], [.34, .05, .5], [.34, .05, 1.5]]) { g.save(); g.rotate(t * Math.PI / 2); g.beginPath(); g.moveTo(-r * l, 0); g.quadraticCurveTo(0, 0, 0, r * w * 2); g.quadraticCurveTo(0, 0, r * l, 0); g.quadraticCurveTo(0, 0, 0, -r * w * 2); g.quadraticCurveTo(0, 0, -r * l, 0); g.moveTo(0, r * w); g.arc(0, 0, r * w * 1.6, 0, TAU); g.fill(); g.restore(); } g.restore(); }
function stars(g, R, n, a0, b0, a1, b1, ok = () => true) {
  for (let i = 0; i < n; i++) { const x = R.range(a0, a1), y = R.range(b0, b1), q = R(), c = R.pick(['#ffffff', '#cfe9ff', '#ffdff4', '#d8fff8']); if (!ok(x, y)) continue; if (q > .965) { glow(g, x, y, .055, '190,215,255', .55); flare(g, x, y, R.range(.045, .075), '#fff', .1); } else if (q > .86) { glow(g, x, y, .030, '170,200,255', .6); star(g, x, y, R.range(.0050, .0068), c); } else { g.globalAlpha = R.range(.45, 1); star(g, x, y, R.range(.0022, .0042), c); g.globalAlpha = 1; } }
}
// crisp disc with cloud bands, night side, lit rim and (ring) flat rings, the near half in front. L = direction of the light
function planet(g, x, y, r, { base, bands, halo, ring, tilt = 0, flat = .27, L = [.74, .67], craters }) {
  const R = rng(x * 991 + r * 7777 | 0), annulus = (a, b, c) => { g.fillStyle = c; g.beginPath(); g.ellipse(0, 0, b * r, b * r * flat, 0, 0, TAU); g.ellipse(0, 0, a * r, a * r * flat, 0, 0, TAU); g.fill('evenodd'); }, rings = () => { for (const [a, b, c] of ring) annulus(a, b, c); };
  glow(g, x, y, r * 1.75, halo, .55); g.save(); g.translate(x, y); g.rotate(tilt); if (ring) rings();
  g.save(); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip(); g.fillStyle = base; g.fillRect(-r, -r, 2 * r, 2 * r);
  for (const [h, t, c] of bands || []) { g.fillStyle = c; g.beginPath(); const n = 26, f = R() * 9; for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, bow = -(1 - u * u) * .16 * flat * 3, w = Math.sin(u * 7 + f) * .018 + Math.sin(u * 15 + f * 2) * .010; g.lineTo(u * r * 1.02, (h + t + bow + w) * r); } for (let i = n; i >= 0; i--) { const u = i / n * 2 - 1, bow = -(1 - u * u) * .16 * flat * 3, w = Math.sin(u * 6 + f * 3) * .018 + Math.sin(u * 17 + f) * .010; g.lineTo(u * r * 1.02, (h - t + bow + w) * r); } g.closePath(); g.fill(); }
  for (let i = 0; i < (craters || 0); i++) { const a = R() * TAU, d = Math.sqrt(R()) * r * .86, k = r * R.range(.07, .20), cx = Math.cos(a) * d, cy = Math.sin(a) * d; g.fillStyle = 'rgba(30,24,70,.42)'; g.beginPath(); g.arc(cx, cy, k, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.30)'; g.beginPath(); g.arc(cx - L[0] * k * .3, cy - L[1] * k * .3, k * .82, 0, TAU); g.fill(); }
  const c = Math.cos(-tilt), s = Math.sin(-tilt), l = [L[0] * c - L[1] * s, L[0] * s + L[1] * c]; let q = g.createRadialGradient(l[0] * r * .62, l[1] * r * .62, r * .05, l[0] * r * .30, l[1] * r * .30, r * 1.42); q.addColorStop(0, 'rgba(255,255,255,.50)'); q.addColorStop(.30, 'rgba(255,255,255,0)'); q.addColorStop(.52, 'rgba(8,4,46,.10)'); q.addColorStop(.80, 'rgba(8,4,46,.74)'); q.addColorStop(1, 'rgba(6,3,36,.95)'); g.fillStyle = q; g.fillRect(-r, -r, 2 * r, 2 * r);
  if (ring) { g.save(); g.translate(0, r * .17); annulus(1.30, 1.72, 'rgba(6,3,40,.42)'); g.restore(); } g.restore();
  const A = Math.atan2(l[1], l[0]); g.lineCap = 'round'; for (const [w, a, k] of [[.10, .28, .8], [.045, .85, .62]]) { g.lineWidth = r * w; g.strokeStyle = `rgba(${halo},${a})`; g.beginPath(); g.arc(0, 0, r * (1 - w * .5), A - k * 1.5, A + k * 1.5); g.stroke(); }
  if (ring) { g.save(); g.beginPath(); g.rect(-3 * r, -3 * r, 6 * r, 3 * r); g.clip(); rings(); g.restore(); } g.restore();
}
const RING = (c, d) => [[1.32, 1.46, `rgba(${c},.55)`], [1.47, 1.70, `rgba(${c},.95)`], [1.705, 1.74, `rgba(${d},.75)`], [1.75, 1.90, `rgba(${c},.80)`], [1.94, 2.10, `rgba(${d},.85)`], [2.13, 2.17, `rgba(${c},.55)`]];
const GIANT = { base: '#1fa7b8', halo: '150,250,240', tilt: .30, ring: RING('214,204,255', '120,96,224'), bands: [[.80, .10, '#0f6fa6'], [.56, .09, '#7fe6dc'], [.33, .08, '#1487ae'], [.12, .10, '#c9fff2'], [-.10, .07, '#25b9c0'], [-.27, .06, '#0f6aa2'], [-.46, .10, '#74dcd8'], [-.72, .12, '#11609c']] };
const DWARF = { base: '#d653b4', halo: '255,170,235', tilt: -.38, ring: RING('178,240,240', '66,190,196'), bands: [[.66, .14, '#8f2f9e'], [.34, .10, '#ff9fd8'], [.04, .10, '#b03aa6'], [-.26, .10, '#ffb9e2'], [-.62, .16, '#8a2a98']] };
const MOON = { base: '#b9bfe6', halo: '200,210,255', craters: 11 };
function comet(g, x, y, r) {
  g.save(); g.globalCompositeOperation = 'lighter'; const R = rng(41); // rays that open towards the tail
  for (let i = 0; i < 46; i++) { const f = (i / 45 - .5) * 2, l = R.range(.45, 1.55) * (1 - .35 * Math.abs(f)), e = [x - l, y + f * (.05 + l * .125) + .015 * l], q = g.createLinearGradient(x, 0, x - l, 0); q.addColorStop(0, `rgba(210,255,250,${.42 - .22 * Math.abs(f)})`); q.addColorStop(.4, 'rgba(90,200,240,.15)'); q.addColorStop(1, 'rgba(150,80,240,0)'); g.fillStyle = q; g.beginPath(); g.moveTo(x, y + f * r * .9); g.lineTo(e[0], e[1] - .010); g.lineTo(e[0], e[1] + .010); g.closePath(); g.fill(); }
  g.restore(); glow(g, x, y, r * 4.6, '120,230,255', .9); glow(g, x, y, r * 2.2, '255,255,255', 1); g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(x - r * .12, y, r * 1.12, r, 0, 0, TAU); g.fill(); flare(g, x, y, r * 4.4, 'rgba(255,255,255,.95)');
}

// ---- outlines (z, y) ------------------------------------------------------------------------------------------------
const AF = [1.46, .388, .462], AR = [-1.34, .418, .492], PLANET = [-.375, .845, .252], SMALL = [-1.195, 1.585, .088], HEAD = [1.79, 1.052, .040];
function frame(g) { // the painted window into space, drawn like one long comet
  const k = .070, a = (o, y) => Math.asin((y - o[1]) / (o[2] + k)), y0 = .622; g.beginPath(); g.moveTo(2.035, 1.040); g.bezierCurveTo(1.93, .965, 1.83, .935, AF[0] + Math.cos(1.05) * (AF[2] + k), AF[1] + Math.sin(1.05) * (AF[2] + k));
  g.arc(AF[0], AF[1], AF[2] + k, 1.05, Math.PI - a(AF, y0) - .06); g.quadraticCurveTo(AF[0] - Math.cos(a(AF, y0)) * (AF[2] + k) - .006, y0, .90, y0); const b = a(AR, y0); g.lineTo(AR[0] + Math.cos(b) * (AR[2] + k) + .05, y0); g.quadraticCurveTo(AR[0] + Math.cos(b) * (AR[2] + k), y0, AR[0] + Math.cos(b + .07) * (AR[2] + k), AR[1] + Math.sin(b + .07) * (AR[2] + k)); g.arc(AR[0], AR[1], AR[2] + k, b + .07, Math.PI - b - .06); g.quadraticCurveTo(AR[0] - Math.cos(b) * (AR[2] + k), y0, AR[0] - Math.cos(b) * (AR[2] + k) - .04, y0);
  g.lineTo(-2.08, y0); g.quadraticCurveTo(-2.15, y0, -2.15, y0 + .07); g.lineTo(-2.125, 1.71); g.quadraticCurveTo(-2.12, 1.785, -2.04, 1.785); g.lineTo(.06, 1.785); g.quadraticCurveTo(.132, 1.785, .132, 1.71); g.lineTo(.132, 1.285); g.quadraticCurveTo(.132, 1.212, .205, 1.212); g.lineTo(1.42, 1.208); g.bezierCurveTo(1.68, 1.206, 1.88, 1.150, 2.035, 1.040); g.closePath();
}
const DOORF = [[.09, 1.842], [.09, .455], [.935, .455], [.955, .53], [1.02, .67], [1.12, .79], [1.25, .87], [1.40, .912], [1.562, .915], [1.578, 1.235], [1.222, 1.842], [.09, 1.842]], DOORS = [[.03, 1.842], [.03, .455], [-.78, .455], [-.80, .56], [-.86, .69], [-.985, .845], [-.985, 1.842], [.03, 1.842]];

export default {
  dim: { z0: -2.37, z1: 2.27, y1: 2.10, w: 1.06 }, col: 0x3d25b4, half: [1.0, .80, 2.36], cy: 1.24, tyre: { f: { x: .855, z: 1.46, r: .38, w: .27 }, r: { x: .835, z: -1.34, r: .41, w: .36 } }, clear: .5,
  roof: [0, 2.19, .45], gun: [-.58, 1.355, 2.06], lights: [[.69, .814, 2.24], [-.69, .814, 2.24]], tails: [[.875, .98, -2.36], [-.875, .98, -2.36]], pipes: [[1.04, .28, -.82], [-1.04, .28, -.82]],
  icon: ['M8 37.5V9Q8 4.6 13 4.4L73 4Q86 4 89.500 7L100 21 108.500 23.300Q110 24 110 26V33H112V36.500L109 37.500ZM65 9.200V20.200H93.500L86 9.200ZM40 10.800V14.200H58V10.800ZM17.300 14.300a4.200 4.200 0 1 0 8.400 0a4.200 4.200 0 1 0-8.400 0ZM36 4a7.500 7 0 0 1 15 0ZM8 17.500H5.500Q3.500 17.500 3.500 19.500V31.500Q3.500 33.500 5.500 33.500H8Z', [[30, 37.6, 8.8], [92.7, 38.2, 8.2]]],
  *paint(V, R) {
    const flank = yield* cloud(-2.2, .55, 2.1, 1.85, { c: z => lerp(lerp(1.05, 1.02, smooth(1.8, .5, z)), 1.36, smooth(.35, -1.9, z)), w: z => lerp(.055, .40, smooth(1.95, -.9, z)), hue: z => lerp(-.45, .80, smooth(1.5, -.5, z)), streak: z => smooth(-.1, 1.2, z), gain: 1.02 });
    const roof = yield* cloud(-2.1, -.75, .98, .75, { c: z => .10 + .34 * Math.sin(z * 1.5 + 1.1), w: () => .34, hue: z => lerp(.1, .95, smooth(-1.9, .7, z)), gain: .95, seed: 9 }), tail = yield* cloud(-.80, .70, .80, 1.84, { c: x => 1.02 + .10 * Math.sin(x * 4), w: () => .30, hue: x => lerp(.95, .15, smooth(-.7, .8, x)), gain: 1.08, seed: 21 });
    const s = V.s, { z0, z1, y1, w } = V.d, G = V.sh.c[0], P = { r: .36, m: .05 }; V.sh.base({ c: '#2a1a92', ...P });
    const sheet = (v, X, W, H, draw) => { const [ox, oy] = V.o[v]; G.save(); G.beginPath(); G.rect(ox, oy, W * s, H * s); G.clip(); G.transform(X[0] * s, 0, 0, X[1] * s, ox + X[2] * s, oy + X[3] * s); draw(G); G.restore(); }; // from here on in metres
    const fade = (g, y0, y2) => { const q = g.createLinearGradient(0, y0, 0, y2); q.addColorStop(0, '#8a35d6'); q.addColorStop(.16, '#6d2cc8'); q.addColorStop(.42, '#3b1fa4'); q.addColorStop(1, '#1d1674'); return q; };
    // flanks: one mural, laid down on the left and turned over for the right
    const m = canvas((z1 - z0) * s, y1 * s), g = m; g.setTransform(-s, 0, 0, -s, z1 * s, y1 * s); const base = fade(g, .40, 1.95), T = rng(19); g.fillStyle = base; g.fillRect(z0, 0, z1 - z0, y1);
    g.lineJoin = 'round'; frame(g); for (const [q, c] of [[.082, TEAL], [.066, base], [.034, SILVER]]) { g.lineWidth = q; g.strokeStyle = c; g.stroke(); }
    g.save(); frame(g); g.clip(); flank(g);
    glow(g, -.95, 1.22, .50, '255,150,225', .30); glow(g, -.05, 1.08, .42, '120,190,255', .30); glow(g, -1.95, 1.42, .40, '110,120,255', .28);
    stars(g, T, 520, -2.15, .62, 1.7, 1.79, (z, y) => Math.hypot(z - PLANET[0], y - PLANET[1]) > .28 && !(z < -1.36 && z > -2.1 && y > 1.10 && y < 1.32)); comet(g, ...HEAD);
    planet(g, .66, .800, .062, MOON); planet(g, ...SMALL, DWARF); g.restore(); planet(g, ...PLANET, GIANT);
    { const [lx, ly] = V.o.L, [rx, ry] = V.o.R, M = m.canvas; G.drawImage(M, lx, ly); G.save(); G.translate(rx + (z1 - z0) * s, ry); G.scale(-1, 1); G.drawImage(M, 0, 0); G.restore(); }
    // roof: a star chart turned around the dome
    sheet('T', [-1, 1, z1, w], z1 - z0, 2 * w, g => {
      g.fillStyle = '#1d1674'; g.fillRect(z0, -w, z1 - z0, 2 * w); const box = () => { g.beginPath(); g.roundRect(-2.07, -.735, 3.02, 1.47, .16); }; box(); for (const [q, c] of [[.074, TEAL], [.060, '#1d1674'], [.030, SILVER]]) { g.lineWidth = q; g.strokeStyle = c; g.stroke(); }
      g.save(); box(); g.clip(); roof(g); stars(g, rng(5), 230, -2.05, -.72, .93, .72); g.strokeStyle = 'rgba(205,235,255,.80)'; const X = -.74;
      for (const [r, q] of [[.47, .007], [.655, .012], [.685, .005]]) { g.lineWidth = q; g.beginPath(); g.arc(X, 0, r, 0, TAU); g.stroke(); } g.strokeStyle = TEAL; g.lineWidth = .007; g.beginPath(); g.arc(X, 0, .93, 0, TAU); g.stroke(); g.strokeStyle = 'rgba(205,235,255,.80)';
      for (let i = 0; i < 72; i++) { const a = i / 72 * TAU, l = i % 6 ? .635 : .585; g.lineWidth = i % 6 ? .004 : .008; g.beginPath(); g.moveTo(X + Math.cos(a) * l, Math.sin(a) * l); g.lineTo(X + Math.cos(a) * .655, Math.sin(a) * .655); g.stroke(); }
      const C = [[[.02, -.46], [.16, -.30], [.10, -.10], [.30, .02], [.24, .22], [.44, .30]], [[-1.42, .52], [-1.30, .34], [-1.52, .20], [-1.72, .30], [-1.66, .52], [-1.42, .52]], [[-1.36, -.10], [-1.55, -.22], [-1.80, -.12], [-1.95, -.34]], [[.52, -.52], [.66, -.30], [.86, -.36]], [[.60, .46], [.74, .28], [.72, .56]]];
      for (const c of C) { g.lineWidth = .006; g.strokeStyle = 'rgba(190,240,255,.75)'; g.beginPath(); c.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); for (const p of c) { glow(g, ...p, .045, '180,220,255', .7); star(g, ...p, .013); } } g.restore();
      // bonnet: pinstripes that part around the raised centre
      g.lineCap = 'round'; for (const q of [1, -1]) for (const [c, l, d] of [[SILVER, .013, 0], [TEAL, .007, .030]]) { g.strokeStyle = c; g.lineWidth = l; g.beginPath(); g.moveTo(2.21, q * (.10 - d)); g.bezierCurveTo(2.10, q * (.14 - d), 2.13, q * (.36 - d), 1.99, q * (.50 - d)); g.bezierCurveTo(1.93, q * (.56 - d), 1.90, q * (.64 - d), 1.80, q * (.72 - d)); g.stroke(); } flare(g, 2.0, 0, .13, SILVER); });
    // tail: the cloud goes on around the doors, below it violet
    sheet('B', [-1, -1, w, y1], 2 * w, y1, g => { g.fillStyle = fade(g, .40, 1.95); g.fillRect(-w, 0, 2 * w, y1); const box = () => { g.beginPath(); g.roundRect(-.760, .715, 1.52, 1.09, .05); }; box(); for (const [q, c] of [[.044, TEAL], [.032, fade(g, .40, 1.95)], [.018, SILVER]]) { g.lineWidth = q; g.strokeStyle = c; g.stroke(); } g.save(); box(); g.clip(); tail(g); stars(g, rng(8), 150, -.75, .72, .75, 1.80, (x, y) => y < 1.66 || Math.abs(x) > .52); planet(g, .285, .985, .115, { ...DWARF, tilt: -.3, L: [-.5, .8] }); g.restore(); });
    sheet('F', [1, -1, w, y1], 2 * w, y1, g => { const all = c => { g.fillStyle = c; g.fillRect(-w, 0, 2 * w, y1); }, q = g.createLinearGradient(-w, 0, w, 0); for (const [x, o] of [[-.90, 0], [-.70, 1], [.70, 1], [.90, 0]]) q.addColorStop((x + w) / (2 * w), `rgba(0,0,0,${o})`);
      all(fade(g, .40, 1.95)); g.globalCompositeOperation = 'destination-out'; all(q); g.globalCompositeOperation = 'destination-over'; all(fade(g, .22, 1.35)); g.globalCompositeOperation = 'source-over'; }); // round the corners the front takes over the shades of the flank
    // shut lines for the light model, lettering
    const D = { c: 'rgba(6,4,24,.92)', r: .8, m: 0 }; V.line('S', DOORF, .010, D); V.line('R', DOORS, .010, D); V.frame('B', -.79, .685, .79, 1.835, .010, { ...D, rad: .06 }); V.line('B', [[0, .69], [0, 1.83]], .010, D); V.line('F', [[-.70, 1.05], [-.70, 1.0], [.70, 1.0], [.70, 1.05]], .010, D); V.line('T', [[1.82, -.70], [2.2, -.70]], .010, D); V.line('T', [[1.82, .70], [2.2, .70]], .010, D);
    const metal = h => { const q = G.createLinearGradient(0, -h * .42 * s, 0, h * .42 * s); [[0, '#ffffff'], [.40, '#e9eefb'], [.51, '#8d9bcb'], [.58, '#ffffff'], [1, '#ccd6ee']].forEach(a => q.addColorStop(...a)); return q; };
    V.text('L', 'COSMOS', -1.722 - .007, 1.206 - .010, .176, TEAL, { stroke: TEAL, r: .3, m: 0 }); V.text('R', 'COSMOS', -1.722 - .007, 1.206 - .010, .176, TEAL, { stroke: TEAL, r: .3, m: 0 }); V.text('S', 'COSMOS', -1.722, 1.206, .176, metal(.176), { stroke: NIGHT, r: .24, m: .06 }); for (const [t, x] of [['LOOK', .262], ['UP!', -.258]]) { V.text('B', t, x - .006, 1.728 - .008, .165, TEAL, { stroke: TEAL, r: .3, m: 0, maxw: .44 }); V.text('B', t, x, 1.728, .165, metal(.165), { stroke: NIGHT, r: .24, m: .06, maxw: .44 }); }
  },
};
