// Hedgehog: a chopped-tail sub-compact of the seventies, driven by a tailor. Model: tools/blender/models/hedgehog.py (same measures).
import { smooth, lerp } from '../util.js';

const PLUM = '#6b2077', DEEP = '#3d1146', WHITE = '#f3ecdc', MINT = '#86dcbf', INK = '#5f1b69';
const keys = (...k) => z => { for (let i = 1; i < k.length; i++) if (z <= k[i][0]) return lerp(k[i - 1][1], k[i][1], Math.max(0, (z - k[i - 1][0]) / (k[i][0] - k[i - 1][0]))); return k[k.length - 1][1]; };
const crease = keys([-1.9, .800], [-1.6, .838], [-1.275, .858], [-.95, .844], [-.55, .813], [0, .800], [.7, .800], [1.175, .803], [1.6, .790], [2.02, .760]);
const belt = keys([-1.9, .886], [-1.79, .902], [-1.55, .934], [-1.25, .948], [-.9, .932], [-.45, .904], [.1, .893], [.66, .892], [1.2, .884], [1.6, .864], [1.88, .838], [2.02, .824]);
// smooth curve through points (Catmull-Rom)
const spline = (P, n = 10) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let j = 0; j < n; j++) { const t = j / n; o.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t))); } } o.push(P[P.length - 1]); return o; };
const offset = (L, d) => L.map((p, i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [p[0] - y / l * d, p[1] + x / l * d]; });
// stitches: short dashes along a line
const stitch = (V, v, L, w, on, off, o) => { let run = 0, dash = [], live = true; for (let i = 1; i < L.length; i++) { let a = L[i - 1]; const b = L[i]; for (;;) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), need = (live ? on : off) - run; if (live && !dash.length) dash.push(a); if (d < need) { run += d; if (live) dash.push(b); break; } a = [a[0] + (b[0] - a[0]) * need / d, a[1] + (b[1] - a[1]) * need / d]; if (live) { dash.push(a); V.line(v, dash, w, o); dash = []; } live = !live; run = 0; } } };

// little hedgehog walking towards +z; one unit = its length, quills as a saw edge
const hog = (V, v, z, y, s, c) => {
  const o = { c, r: .4, m: .1 }, P = []; for (let i = 0; i <= 12; i++) { const a = Math.PI * (.07 + .93 * i / 12), q = i % 2 ? .60 : .47; P.push([Math.cos(a) * q - .06 - (i % 2 ? .05 : 0), Math.sin(a) * q * .98 + .06]); }
  const body = [[.44, .02], [.50, .10], ...P, [-.50, .02]]; V.poly(v, body.map(p => [z + p[0] * s, y + p[1] * s]), o);
  V.poly(v, spline([[.28, .02], [.60, .02], [.70, .09], [.52, .20], [.34, .34], [.24, .22]], 5).map(p => [z + p[0] * s, y + p[1] * s]), o); V.disc(v, z + .70 * s, y + .085 * s, .045 * s, o); V.disc(v, z + .47 * s, y + .185 * s, .032 * s, { c: WHITE, r: .4 });
  for (const f of [-.30, -.14, .18, .32]) V.rect(v, z + (f - .035) * s, y - .05 * s, z + (f + .045) * s, y + .04 * s, o);
};

export default {
  dim: { z0: -2.02, z1: 2.12, y1: 1.42, w: 1.0 }, col: 0x6b2077, half: [.90, .36, 2.0], cy: .72, tyre: { f: { x: .765, z: 1.175, r: .33, w: .25 }, r: { x: .745, z: -1.275, r: .37, w: .33 } }, clear: 1,
  roof: [0, 1.364, -.225], gun: [-.58, 1.118, 1.10], lights: [[.603, .655, 2.02], [-.603, .655, 2.02]], tails: [[.57, .70, -1.94], [-.57, .70, -1.94]], pipes: [[.915, .188, -.79], [-.915, .188, -.79]],
  icon: ['M4.700 33V21.500Q4.700 19.800 7 19.600L11 18.800 5 14 13.700 16.300 8 10.300 16.500 13.700 11.300 6.600 19.500 11 15.600 3.200 23.200 9.100 20.800 1 27.400 8.200 26.300 0 31.600 7.800 31.600 -.400 35.800 7.600L53 7.400Q58.500 7.600 61.500 9L76.500 18.900 85 19.300 99.500 17.200 101 20.300Q107 20.700 112.700 21.900L113.500 33ZM43.300 10.300H33.500L31 12.300 37.500 17.500 43.300 18.600ZM46 10.300V18.600H70L61 11.700 57 10.300Z', [[24.300, 34, 10], [90.400, 35.100, 8.900]]],
  paint(V, R) {
    const P = { r: .33, m: .22 }, W = { c: WHITE, r: .34, m: .02 }, M = { c: MINT, r: .34, m: .05 }; V.sh.base({ c: PLUM, ...P });
    // a shade deeper along the sills
    V.poly('S', [[-2, .30], [2, .30], [2, 0], [-2, 0]], { c: DEEP, ...P });
    // hockey stick: a thin shaft along the crease of the wing, wide on the door, its blade goes up over the rear pillar into the white roof
    const top = spline([[1.80, .768], [1.6, .778], [1.175, .789], [.7, .786], [.2, .786], [-.30, .788], [-.58, .806], [-.80, .878], [-.99, 1.012], [-1.11, 1.150], [-1.20, 1.300], [-1.24, 1.42]]);
    const low = spline([[1.86, .741], [1.6, .752], [1.175, .757], [.86, .734], [.55, .672], [.15, .632], [-.30, .614], [-.62, .634], [-.90, .738], [-1.14, .920], [-1.32, 1.110], [-1.44, 1.290], [-1.49, 1.42]]);
    V.poly('S', [...top, ...low.slice().reverse()], W); const m = offset(low, .030); V.line('S', m, .017, M);
    V.text('S', 'HEDGEHOG', .055, .706, .142, INK, { r: .3, m: .2, maxw: .68 });
    // white padded roof under the quills, seams in plum thread
    V.rect('T', -1.388, -1, -.555, 1, W); stitch(V, 'T', [[-.580, -.72], [-.580, .72]], .009, .040, .026, { c: INK, r: .6 });
    // one long seam along the shoulder and around the bonnet
    const sh = []; for (let z = 1.93; z > -1.84; z -= .03) sh.push([z, lerp(crease(z), belt(z), .50)]); V.line('S', sh, .020, { c: DEEP, r: .5, m: .2 }); stitch(V, 'S', sh, .0095, .050, .030, W);
    for (const q of [-1, 1]) stitch(V, 'T', [[.93, .505 * q], [1.90, .490 * q]], .0095, .050, .030, W);
    // emblem on the rear pillar, number on the scoop, warning on the tail
    hog(V, 'S', -1.105, .985, .138, INK);
    V.text('T', '5', 1.235, 0, .30, WHITE, { rot: -Math.PI / 2, r: .34 });
    V.text('B', 'HANDS OFF!', 0, .842, .070, WHITE, { r: .4 }); for (const q of [-1, 1]) stitch(V, 'B', [[.24 * q, .842], [.70 * q, .842]], .009, .045, .027, M);
  },
};
