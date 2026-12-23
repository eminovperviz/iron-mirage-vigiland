// Mountain Goat: a light military 4x4 with a canvas half cab and a twelve-tube launcher on the rear deck. Model: tools/blender/models/ibex.py (same measures).
import { TAU, lerp, smooth } from '../util.js';

const SAND = '#c6a164', OLIVE = '#3b4427', RUST = '#5c3119', ORANGE = '#ec7413', WHITE = '#f0e8d4', CLOTH = '#7b7950', DARK = '#23261a';
const scoop = z => 1.052 - .056 * smooth(.375, .22, z) * smooth(-.27, -.13, z);  // upper edge of the steel half door
// ibex head in profile, nose towards +z: u forward, v up
const HEAD = [[-.055, .125], [.045, .155], [.105, .115], [.17, .035], [.25, -.055], [.305, -.115], [.325, -.165], [.305, -.205], [.255, -.215], [.215, -.225], [.205, -.30], [.175, -.415], [.145, -.32], [.125, -.245], [.060, -.262], [.005, -.262], [-.045, -.292], [-.125, -.345], [-.150, -.250], [-.165, -.150], [-.150, -.050], [-.120, .035]];
const EAR = [[-.135, .055], [-.215, .060], [-.300, .015], [-.345, -.045], [-.265, -.045], [-.185, -.020], [-.140, .010]];
// ridged horn: outer edge with knots, inner edge smooth
function horn(cu, cv, r0, a0, a1, w0, knots, depth) {
  const out = [], inn = [], n = knots * 8, rad = a => r0 * (1 + .10 * Math.sin((a - a0) / (a1 - a0) * Math.PI)), P = (a, r) => [cu + Math.cos(a) * r * 1.12, cv + Math.sin(a) * r];
  for (let i = 0; i <= n; i++) { const t = i / n, a = lerp(a0, a1, t), w = w0 * Math.pow(1 - t, .62) + .012, k = (i % 8) / 8, b = t < .80 ? depth * (1 - t * .8) * (k < .55 ? Math.sin(k / .55 * Math.PI) ** .7 : 0) : 0; out.push(P(a, rad(a) + b)); inn.push(P(a, rad(a) - w)); }
  return [...out, ...inn.reverse()];
}
const NEAR = horn(-.425, -.020, .455, .40, 3.62, .135, 11, .030), FAR = horn(-.385, .020, .555, .42, 2.45, .052, 1, 0);
const smoothPath = (g, L) => { const n = L.length, q = i => L[(i + n) % n]; g.moveTo(...q(0)); for (let i = 0; i < n; i++) { const a = q(i - 1), b = q(i), c = q(i + 1), d = q(i + 2); g.bezierCurveTo(b[0] + (c[0] - a[0]) / 7, b[1] + (c[1] - a[1]) / 7, c[0] - (d[0] - b[0]) / 7, c[1] - (d[1] - b[1]) / 7, ...c); } g.closePath(); };
function ibex(V, v, z, y, s, c, bg) {
  const o = { c, r: .62 }, k = { c: bg, r: .66 }, T = p => ([a, b]) => p(z + a * s, y + b * s);
  V.curve(v, (g, p) => { FAR.map(T(p)).forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.closePath(); }, o);
  V.curve(v, (g, p) => { NEAR.map(T(p)).forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.closePath(); }, o);
  V.curve(v, (g, p) => smoothPath(g, HEAD.map(T(p))), o);
  V.curve(v, (g, p) => smoothPath(g, EAR.map(([a, b]) => T(p)([a * 1.10 + .022, b * 1.25 + .004]))), k); V.curve(v, (g, p) => smoothPath(g, EAR.map(T(p))), o);
  // eye, nostril, mouth, cheek and horn root cut out in the ground colour
  V.curve(v, (g, p) => smoothPath(g, [[.015, .045], [.045, .066], [.085, .046], [.055, .026]].map(T(p))), k); V.curve(v, (g, p) => smoothPath(g, [[.262, -.112], [.284, -.106], [.292, -.128], [.272, -.132]].map(T(p))), k);
  V.line(v, [[.305, -.178], [.235, -.176], [.185, -.150]].map(([a, b]) => [z + a * s, y + b * s]), .014 * s, k); V.line(v, [[.105, -.225], [.055, -.150], [.045, -.075]].map(([a, b]) => [z + a * s, y + b * s]), .013 * s, k); V.line(v, [[-.075, .118], [.020, .165], [.070, .145]].map(([a, b]) => [z + a * s, y + b * s]), .020 * s, k);
}

export default {
  dim: { z0: -1.94, z1: 1.90, y1: 1.98, w: .90 }, col: 0xc39a57, half: [.86, .54, 1.80], cy: 1.08, tyre: { f: { x: .70, z: 1.24, r: .43, w: .26 }, r: { x: .70, z: -1.11, r: .43, w: .26 } }, clear: .16,
  roof: [0, 1.984, -.10], gun: [.632, 1.166, .93], lights: [[.372, .982, 1.62], [-.372, .982, 1.62]], tails: [[.630, .682, -1.74], [-.630, .682, -1.74]], pipes: [[-.545, .395, -1.76]],
  icon: ['M9 35V25H47L50 21.5H78L104 23 108 27V35ZM50 20V5Q50 3 52 3H73L77.5 20ZM55 8V17H72.5L70.5 8ZM37.5 2L42 11.5 21 21.3 16.5 11.8ZM36.6 5.8L21.6 12.8 22.3 14.3 37.3 7.3ZM38 9L23 16 23.7 17.5 38.7 10.5ZM27 20.5L33 17.7V24H27ZM2 19Q2 17 4 17H7.5V34H4Q2 34 2 32ZM109 29H115V37H109ZM110.5 17H113.5V28H110.5Z', [[30, 37, 11], [93, 37, 11]]],
  paint(V, R) {
    const P = { r: .58, m: .04 }, pol = (v, c, ...L) => L.forEach(p => V.poly(v, p, { c, ...P })); V.sh.base({ c: SAND, ...P });
    // ---- splinter camouflage, laid out so that it runs over the edges of bonnet, wings, tub and tail
    pol('T', OLIVE, [[1.32, .56], [1.24, .30], [1.06, .10], [.93, .22], [.80, .30], [.72, .56]], [[1.30, .92], [1.22, .56], [.86, .56], [.98, .92]], [[1.95, -.92], [1.95, -.34], [1.66, -.22], [1.535, -.40], [1.62, -.62], [1.56, -.92]], [[.63, -.46], [.62, -.02], [.50, .10], [.36, .02], [.36, -.52]]);
    pol('T', RUST, [[1.10, -.92], [1.17, -.54], [1.02, -.26], [.86, -.36], [.70, -.18], [.63, -.40], [.66, -.92]], [[1.95, .92], [1.95, .66], [1.70, .54], [1.58, .92]]);
    pol('L', OLIVE, [[1.32, 1.25], [1.345, .962], [.66, .962], [.72, 1.25]], [[1.30, .961], [1.24, .82], [.92, .82], [.98, .961]], [[.47, .74], [.31, .46], [-.21, .46], [-.41, .70], [-.33, .96], [-.24, 1.10], [.36, 1.10], [.47, .96]]);
    pol('L', RUST, [[1.95, .961], [1.95, .60], [1.72, .60], [1.60, .961]], [[-.70, 1.10], [-.60, .90], [-.74, .70], [-1.06, .82], [-1.40, 1.10]], [[-1.46, .46], [-1.52, .72], [-1.95, .90], [-1.95, .46]]);
    pol('R', RUST, [[1.17, 1.25], [1.36, .962], [.70, .962], [.66, 1.25]], [[1.10, .961], [1.16, .82], [.92, .82], [.86, .961]], [[-.40, 1.10], [-.56, .84], [-.52, .60], [-.66, .46], [-.82, .60], [-.86, .90], [-1.06, 1.10]]);
    pol('R', OLIVE, [[1.95, .961], [1.95, .70], [1.62, .70], [1.56, .961]], [[.46, .70], [.32, .46], [-.24, .46], [-.39, .74], [-.31, 1.10], [.34, 1.10], [.45, .94]], [[-1.40, 1.10], [-1.30, .84], [-1.56, .64], [-1.95, .74], [-1.95, 1.10]]);
    pol('B', OLIVE, [[.70, 1.08], [.655, .82], [.42, .795], [.16, .72], [.07, .90], [.15, 1.08]], [[-.95, .72], [-.60, .66], [-.42, .84], [-.52, 1.08], [-.95, 1.08]]); pol('B', RUST, [[.10, .46], [.06, .60], [-.16, .74], [-.38, .62], [-.44, .46]]);
    pol('F', RUST, [[-.60, .50], [-.60, .84], [-.40, .74], [-.22, .62], [-.26, .50]], [[.66, .75], [.95, .75], [.95, 1.0], [.72, 1.0]]); pol('F', OLIVE, [[.60, 1.14], [.60, .88], [.42, .80], [.27, .90], [.32, 1.14]], [[-.62, .75], [-.95, .75], [-.95, 1.0], [-.52, 1.0]], [[-.75, 1.14], [-.75, 1.42], [-.61, 1.26], [-.40, 1.14]], [[.75, 1.60], [.75, 1.90], [.40, 1.90], [.55, 1.78]]);
    // ---- canvas: sun-bleached on top, darker towards the hems, patched twice
    const F = { r: .95, m: 0 }, cloth = (v, L, c = CLOTH) => V.poly(v, L, { c, ...F }), door = []; for (let i = 0; i <= 24; i++) { const z = lerp(-.302, .412, i / 24); door.push([z, scoop(z) - .037]); }
    cloth('S', [[-.756, 1.99], [-.756, 1.016], [-.304, 1.016], ...door, [.412, 1.162], [.475, 1.162], [.475, 1.99]]); cloth('T', [[-.80, -.715], [-.80, .715], [.462, .715], [.462, -.715]]); V.rect('B', -.95, 1.054, .95, 2, { c: CLOTH, ...F }); V.rect('F', -.95, 1.824, .95, 2, { c: CLOTH, ...F });
    for (let i = 0; i < 46; i++) { const z = R.range(-.74, .44), x = R.range(-.7, .7), l = R.range(.08, .34), w = R.range(.03, .10), c = R() < .6 ? `rgba(176,168,122,${R.range(.05, .15)})` : `rgba(58,56,34,${R.range(.05, .14)})`; V.curve('T', (g, p) => { const q = p(Math.min(.40, z), x), e = p(Math.min(.40, z) - l * .6, x + w * .5); g.ellipse(q[0], q[1], Math.abs(e[0] - q[0]) + 2, Math.abs(e[1] - q[1]) + 2, R.range(-.5, .5), 0, TAU); }, { c }); }
    for (const v of ['L', 'R']) for (let i = 0; i < 26; i++) { const z = R.range(-.72, .40), y = R.range(1.20, 1.80), h = R.range(.10, .42), w = R.range(.006, .030); V.poly(v, [[z - w, y], [z + w, y], [z + w * .3 + R.range(-.02, .02), y - h * .9]].map(([a, b]) => [Math.max(-.745, a), Math.max(b, 1.12)]), { c: R() < .5 ? `rgba(54,51,30,${R.range(.06, .17)})` : `rgba(170,162,118,${R.range(.05, .14)})` }); }
    V.rect('S', -.75, 1.018, -.304, 1.10, { c: 'rgba(88,66,38,.26)' }); V.rect('B', -.95, 1.054, .95, 1.13, { c: 'rgba(88,66,38,.26)' }); V.rect('T', -.80, -.715, -.62, .715, { c: 'rgba(60,54,34,.14)' });
    const patch = (v, a, b, w, h, c) => { const L = [[a - w, b - h], [a + w * .96, b - h * 1.04], [a + w, b + h], [a - w * 1.03, b + h * .95]]; V.poly(v, L, { c, ...F, h: .56 }); V.line(v, [...L.map(([p, q]) => [a + (p - a) * .88, b + (q - b) * .86]), [a - w * .88, b - h * .86]], .0035, { c: 'rgba(38,36,22,.75)', r: .9 }); }; patch('L', -.55, 1.48, .058, .066, '#6a6d4a'); patch('T', .24, -.46, .070, .055, '#8a8258'); patch('R', -.60, 1.31, .050, .058, '#8b7f55');
    // ---- recognition stripe and stencils
    V.rect('T', 1.380, -.473, 1.545, .473, { c: ORANGE, r: .5, m: .02 }); V.rect('S', 1.380, 1.008, 1.545, 1.25, { c: ORANGE, r: .5, m: .02 });
    const ST = { font: 'Saira Stencil One', r: .62 }; V.text('S', 'M-19', 1.035, 1.052, .125, WHITE, { ...ST, maxw: .42 }); V.text('B', 'M-19', .405, .925, .145, WHITE, { ...ST, maxw: .37 });
    V.text('F', 'MOUNTAIN GOAT', -.02, 1.186, .052, DARK, { ...ST, maxw: .44 }); V.text('T', 'AIR', 1.150, 0, .098, '#33250f', { ...ST, rot: Math.PI / 2, maxw: .26 }); V.text('L', 'FUEL', -.485, .886, .036, WHITE, { ...ST, maxw: .17 });
    ibex(V, 'S', .170, .768, .305, WHITE, OLIVE);
    // ---- wear: paint rubbed off along the edges people climb over, dust on the sills
    for (let i = 0; i < 90; i++) { const z = R.range(-1.6, -.80), l = R.range(.01, .06); V.line('S', [[z, 1.046 + R.range(-.012, .012)], [z + l, 1.046 + R.range(-.012, .012)]], R.range(.002, .006), { c: `rgba(150,146,132,${R.range(.25, .7)})`, r: .45, m: .6 }); }
    for (let i = 0; i < 60; i++) { const z = R.range(.66, 1.68), x = (R() < .5 ? -1 : 1) * R.range(.84, .868), l = R.range(.01, .07); V.line('T', [[z, x], [z + l, x]], R.range(.002, .006), { c: `rgba(150,146,132,${R.range(.25, .7)})`, r: .45, m: .6 }); }
  },
};
