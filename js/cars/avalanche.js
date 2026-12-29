// Avalanche: a seventies heavy six-wheeler that a mountain rescue station has turned into a snow breaker. Model: tools/blender/models/avalanche.py (same measures).
import { TAU, lerp, rng } from '../util.js';

const SNOW = '#e2edf6', PALE = '#bcd8ea', ICE = '#6db9de', BLUE = '#12508f', DEEP = '#0a2c58', NIGHT = '#071c3a', GOLD = '#c8a862', STEEL = '#8b98a3';
const LACK = { r: .26, m: .06 }, METAL = { r: .20, m: .55 }, G = { c: GOLD, r: .30, m: .75 };
// snow crystal: six arms with two pairs of twigs
function crystal(V, v, a, b, r, o, w = r * .13) {
  for (let i = 0; i < 6; i++) {
    const t = i / 6 * TAU + TAU / 12, at = (d, q = 0, e = 0) => [a + Math.cos(t) * d * r + Math.cos(t + q) * e * r, b + Math.sin(t) * d * r + Math.sin(t + q) * e * r];
    V.line(v, [at(0), at(1)], w, o); for (const [d, l] of [[.36, .30], [.64, .26]]) V.line(v, [at(d, .95, l), at(d), at(d, -.95, l)], w * .8, o);
  }
}
// splinters of ice: a fan of long slim kites that start on a line and point one way
function shards(V, v, R, n, from, len, wide, tones, o = METAL) { for (let i = 0; i < n; i++) { const [a, b, t] = from(i / (n - 1), i), l = len * R.range(.45, 1), w = wide * R.range(.5, 1), c = Math.cos(t), s = Math.sin(t), P = (u, k) => [a + c * u - s * k, b + s * u + c * k]; V.poly(v, [P(-l * .25, 0), P(l * .22, w), P(l, 0), P(l * .22, -w)], { c: tones[i % tones.length], ...o }); V.poly(v, [P(-l * .25, 0), P(l * .22, w), P(l, 0)], { c: 'rgba(255,255,255,.16)' }); } }

export default {
  dim: { z0: -3.55, z1: 3.80, y1: 2.80, w: 1.52 }, col: 0xdfe9ef, half: [1.22, .92, 3.35], cy: 1.50, tyre: { f: { x: 1.13, z: 2.0, r: .69, w: .52 }, r: { x: 1.13, z: -1.10, r: .69, w: .52 } }, extraAxle: -2.56, clear: 1, wear: { mud: .3, rust: .4 },
  roof: [0, 2.885, .40], gun: [-1.06, 1.70, 1.95], lights: [[1.02, 1.385, 2.93], [-1.02, 1.385, 2.93]], tails: [[1.0, 1.14, -3.56], [-1.0, 1.14, -3.56]], pipes: [[1.02, 3.08, -.34], [-1.02, 3.08, -.34]],
  icon: ['M7.500 30.500 9 22.600H50L52 30.500ZM10 21.200 12 13.700H50.300L51.300 21.200ZM15.500 5.200H29Q32.500 5.200 32.500 8.800T29 12.400H15.500Q12 12.400 12 8.800T15.500 5.200ZM34.500 12.400 38 3.200 45 -1.200 50.800 8.300 44.500 12.400ZM52.600 -1.500H55.400V30.500H53.400L52.600 24ZM57 30.500V6.700Q57 5.200 58.500 5.200H71.500L76 15.800V30.500ZM60 8V15.500H72.500L69.300 8ZM69 3.800V.200H75.500V3.800ZM77.300 30.500V16.200L100 17.600V21.500L102 22.500V30.500ZM81 15.200V10.300L93.500 9.500V16ZM57 32V37H76V32ZM103.300 32V35.500H106ZM107 23 111.500 22Q108.500 32 116 42.500H107.500Q103 33 107 23Z', [[19.500, 34.800, 9], [41, 34.800, 9], [88.500, 34.800, 9]]],
  paint(V, R) {
    V.sh.base({ c: SNOW, ...LACK }); const T = rng(66);
    // ---- wings: glacier blue, darker towards the hem, frost on top
    for (const s of [-1, 1]) { V.poly('T', [[3.0, .64 * s], [2.78, .625 * s], [1.6, .745 * s], [1.13, .86 * s], [1.0, 1.6 * s], [3.0, 1.6 * s]], { c: BLUE, ...METAL }); V.rect('T', -3.55, .60 * s, -.20, 1.6 * s, { c: BLUE, ...METAL }); }
    V.rect('S', -3.55, 0, 3.8, 1.605, { c: BLUE, ...METAL }); V.poly('S', [[-3.55, 0], [3.8, 0], [3.8, 1.10], [2.86, 1.18], [1.13, 1.12], [-.22, 1.12], [-3.55, 1.20]], { c: DEEP, ...METAL });
    // ---- cab: blue below, ice breaking up from the sill towards the back
    V.poly('S', [[1.16, .9], [1.16, 1.90], [.92, 1.80], [.60, 1.80], [.36, 1.72], [.02, 1.70], [-.20, 1.62], [-.20, .9]], { c: BLUE, ...METAL }); V.poly('S', [[1.16, .9], [1.16, 1.18], [.86, 1.16], [0, 1.12], [-.20, 1.08], [-.20, .9]], { c: DEEP, ...METAL });
    shards(V, 'S', T, 9, (t, i) => [lerp(1.02, -.06, t), lerp(1.79, 1.66, t), 2.05 + (i % 3) * .14], .40, .042, [BLUE, ICE, DEEP, PALE, BLUE]);
    // ---- bonnet: white top with a blue band down the middle and two gold lines, blue flanks
    V.poly('S', [[1.13, 1.55], [1.13, 1.80], [2.84, 1.70], [2.84, 1.55]], { c: BLUE, ...METAL }); V.line('S', [[1.14, 1.812], [2.84, 1.712]], .014, G);
    for (const v of ['T']) { V.poly(v, [[1.0, -.30], [1.0, .30], [2.84, .20], [2.84, -.20]], { c: BLUE, ...METAL }); for (const s of [-1, 1]) { V.line(v, [[1.0, .335 * s], [2.84, .235 * s]], .016, G); shards(V, v, T, 5, (t, i) => [lerp(2.70, 1.25, t), s * lerp(.26, .37, t), Math.PI - s * .30], .34, .030, [ICE, PALE, BLUE]); } }
    // ---- brow over the windscreen and roof: a blue field with a crystal, seen from the air
    V.poly('T', [[1.22, -.34], [1.22, .34], [.84, .30], [.84, -.30]], { c: BLUE, ...METAL }); for (const s of [-1, 1]) V.line('T', [[1.22, .375 * s], [.84, .335 * s]], .016, G);
    V.rect('T', -.20, -.95, -.02, .95, { c: BLUE, ...METAL }); V.rect('T', -.018, -.95, .0, .95, G); V.rect('B', -1.1, .9, 1.1, 1.86, { c: BLUE, ...METAL });
    // ---- body behind: white, the name in it, ice shooting back from the cab
    V.rect('S', -3.55, 1.605, -.30, 2.10, { c: SNOW, ...LACK }); V.poly('S', [[-.30, 1.6], [-.30, 2.1], [-.86, 2.1], [-.70, 1.94], [-1.02, 1.86], [-.80, 1.76], [-1.10, 1.6]], { c: BLUE, ...METAL });
    shards(V, 'S', T, 10, (t, i) => [lerp(-.72, -.84, (i % 2)), lerp(1.64, 2.05, t), Math.PI + (t - .5) * -.35], .50, .030, [BLUE, ICE, DEEP, PALE]);
    V.rect('S', -3.55, 1.585, -1.02, 1.612, G); const N = { font: 'Racing Sans One', r: .24, m: 0 };
    V.text('S', 'AVALANCHE', -2.10 - .010, 1.812 - .012, .345, PALE, { ...N, maxw: 1.90 }); V.text('S', 'AVALANCHE', -2.10, 1.812, .345, DEEP, { ...N, maxw: 1.90 });
    V.rect('B', -1, 1.5, 1, 2.1, { c: SNOW, ...LACK });
    // ---- lettering and crest
    V.disc('S', .43, 1.42, .205, G); V.disc('S', .43, 1.42, .192, { c: NIGHT, ...METAL }); crystal(V, 'S', .43, 1.42, .160, { c: '#eaf6fc', r: .25, m: .2 }); const ST = { font: 'Saira Stencil One', r: .36 };
    V.text('S', 'MOUNTAIN RESCUE', -1.83, 1.470, .088, '#eef6fb', { ...ST, maxw: 1.3 }); V.text('S', '6X6', 2.02, 1.474, .084, '#eef6fb', { ...ST, maxw: .3 });
    // ---- plough: blue paint that the ice has worn away from the bottom up; what is left is polished steel
    V.rect('F', -1.52, 0, 1.52, 1.34, { c: STEEL, r: .42, m: .92 });
    for (let i = 0; i < 260; i++) { const x = T.range(-1.5, 1.5), y = T.range(.12, 1.15), l = T.range(.05, .36), k = T(); V.line('F', [[x, y], [x + Math.sign(x) * l * .45, y + l]], T.range(.002, .007), { c: k < .5 ? `rgba(255,255,255,${T.range(.15, .5)})` : `rgba(70,84,98,${T.range(.10, .34)})`, r: k < .5 ? .34 : .5, m: .92 }); }
    for (const s of [-1, 1]) { // the edge of the paint is torn, higher where the snow rolls most
      const E = []; for (let x = .0, i = 0; x < 1.52; x += T.range(.015, .075), i++) E.push([s * x, lerp(.72, .84, x / 1.5) + .07 * Math.sin(x * 5.1) + (i % 2 ? T.range(.0, .05) + (T() < .22 ? T.range(.06, .17) : 0) : -T.range(0, .05) - (T() < .18 ? T.range(.04, .12) : 0))]);
      V.poly('F', [[s * 1.52, 1.34], [0, 1.34], ...E, [s * 1.52, .86]], { c: BLUE, ...METAL }); V.line('F', E, .007, { c: 'rgba(176,196,210,.7)', r: .4, m: .5 });
      for (let i = 0; i < 80; i++) { const x = T.range(.05, 1.48), y = T.range(.84, 1.05 + .16 * x), l = T.range(.012, .085) * (y < 1 ? 1.2 : .7), w = T.range(.002, .010); V.poly('F', [[s * x, y], [s * (x + w), y + l * .5], [s * (x + l * .4), y + l], [s * (x - w * .4), y + l * .5]], { c: STEEL, r: .4, m: .92 }); }
      V.line('F', [[s * .06, .975], [s * .75, 1.045], [s * 1.46, 1.185]], .016, G);
    }
    // ---- frost: thin veils along the upper edges, drawn into needles
    const veil = (v, n, a0, a1, b, h, up = -1) => { for (let i = 0; i < n; i++) { const a = T.range(a0, a1), l = h * T.range(.2, 1), w = T.range(.006, .030); V.poly(v, [[a - w, b], [a + w, b], [a + w * T.range(-1, 1), b + up * l]], { c: `rgba(240,248,252,${T.range(.10, .42)})`, r: .62, m: 0 }); } };
    veil('S', 70, -3.36, -.34, 1.534, .07); veil('S', 40, 1.2, 2.8, 1.572, .10); for (const s of [-1, 1]) { for (let i = 0; i < 70; i++) { const z = R() < .4 ? T.range(1.2, 2.8) : T.range(-3.35, -.3), l = T.range(.04, .16); V.poly('T', [[z - .02, 1.44 * s], [z + .02, 1.44 * s], [z + T.range(-.02, .02), (1.44 - l) * s]], { c: `rgba(240,248,252,${T.range(.12, .45)})`, r: .62, m: 0 }); } }
  },
};
