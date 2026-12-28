// Requiem: a coachbuilt hearse with a jet engine between its fins. Model: tools/blender/models/requiem.py (same measures).
import { TAU, lerp, smooth, rng } from '../util.js';

const BLACK = '#0c0713', GOLD = '#dcb055', keys = (...k) => z => { for (let i = 1; i < k.length; i++) if (z <= k[i][0]) return lerp(k[i - 1][1], k[i][1], Math.max(0, (z - k[i - 1][0]) / (k[i][0] - k[i - 1][0]))); return k[k.length - 1][1]; };
const crest = keys([-3.1, 1.425], [-2.75, 1.342], [-2.35, 1.222], [-1.95, 1.106], [-1.5, 1.004], [-1.1, .946], [-.7, .918], [-.2, .906], [.4, .908], [1.0, .928]); // upper edge of the flank and the fin
const spear = keys([-3.0, 1.055], [-2.45, .975], [-1.8, .900], [-1.05, .850], [0, .836], [.9, .850], [1.8, .862], [2.66, .840]); // bright strip

// Letters written with a broad pen held at 40 degrees; one unit = height of the small letters.
const NIB = [Math.cos(.70) * .135, Math.sin(.70) * .135], stem = (x, a = .98, b = .02) => [[x - .10, a - .06], [x + .05, a - .19], [x + .05, b + .17], [x + .19, b + .02]];
const LETTER = {
  r: [.56, stem(0), [[.13, .84], [.27, .97], [.42, .82]]], e: [.60, [[.18, .97], [.02, .83], [.02, .18], [.17, .03], [.40, .17]], [[.18, .97], [.37, .80], [.10, .47]]], q: [.68, [[.20, .97], [.02, .83], [.02, .18], [.17, .03], [.40, .20]], [[.20, .97], [.43, .82], [.43, -.42]]],
  u: [.74, stem(0), stem(.44), [[.18, .05], [.45, .22]]], i: [.36, stem(0), [[.02, 1.27], [.10, 1.20]]], m: [1.16, stem(0), stem(.42), stem(.84), [[.08, .82], [.34, .95]], [[.50, .82], [.76, .95]]],
};
const write = word => { let x = 0; const o = []; for (const c of word) { const [w, ...L] = LETTER[c]; for (const l of L) o.push(l.map(p => [p[0] + x, p[1]])); x += w; } return o.map(l => l.map(p => [p[0] - x / 2 + .1, p[1]])); };

export default {
  dim: { z0: -3.14, z1: 2.86, y1: 1.50, w: 1.02 }, col: 0x1a0c2c, half: [.98, .50, 2.94], cy: .93, dust: .07, wear: { rust: .08, mud: .12, scratch: .2 }, tyre: { f: { x: .80, z: 1.80, r: .37, w: .27 }, r: { x: .785, z: -1.78, r: .395, w: .35 } }, clear: 1,
  roof: [0, 1.462, .10], gun: [-.405, .372, 2.12], lights: [[.744, .65, 2.80], [-.744, .65, 2.80]], tails: [[.90, .96, -3.10], [-.90, .96, -3.10]], pipes: [[0, 1.24, -3.30], [1.07, .268, -1.27], [-1.07, .268, -1.27]],
  icon: ['M8.500 38.500 7.800 27.500 5.300 26 3.800 14.800 10.900 17.300 18 19.900 23.500 21.700 29 15 30 14.700V12.400H31V14.700H34.500V12.400H35.500V14.700H39V12.400H40V14.700H43.500V12.400H44.500V14.700H48V12.400H49V14.700H52.500V12.400H53.500V14.700L70.600 14.600 84.600 24 110.400 25.200 111 34H113.500V38L107 39.500ZM2.500 13.400 8.500 12H19.400L20.400 11 22.200 11.600V19.300L18 17.900 10.900 15.500ZM73.700 24.600 68.400 16.700H60V24.800ZM57.700 24.800V16.700H35.100V22.900L41.800 24.300ZM55.700 23.500V20.400L54 19.200H39L37.300 20.300V22.200L42 23.300Z', [[30.200, 36.300, 7.700], [93, 36.600, 7.400]]],
  paint(V, R) {
    const { z0, z1, y1, w } = V.d, s = V.s, G = V.sh.c[0], P = { r: .33, m: .80 }, AU = { c: GOLD, r: .27, m: .60 }; V.sh.base({ c: BLACK, ...P });
    const box = (v, W, H, f) => { const [x, y] = V.o[v]; G.save(); G.beginPath(); G.rect(x, y, W * s, H * s); G.clip(); f(x, y, W * s, H * s); G.restore(); };
    // black at the sills, violet in the depth of the lacquer further up
    for (const v of 'LRFB') box(v, v === 'L' || v === 'R' ? z1 - z0 : 2 * w, y1, (x, y, W, H) => { const q = G.createLinearGradient(0, y, 0, y + H); q.addColorStop(0, '#451c7e'); q.addColorStop(.36, '#2e1158'); q.addColorStop(.62, '#1a0c32'); q.addColorStop(1, '#0c0716'); G.fillStyle = q; G.fillRect(x, y, W, H); });
    box('T', z1 - z0, 2 * w, (x, y, W, H) => { const q = G.createLinearGradient(0, y, 0, y + H); for (const [t, c] of [[0, '#3b186c'], [.25, '#220e42'], [.5, '#36185f'], [.75, '#220e42'], [1, '#3b186c']]) q.addColorStop(t, c); G.fillStyle = q; G.fillRect(x, y, W, H); });
    // mist in the paint: long pale wisps that rise towards the fins
    const M = rng(66); G.save(); G.globalCompositeOperation = 'lighter'; G.lineCap = 'round';
    for (const v of 'LR') box(v, z1 - z0, y1, () => { for (let i = 0; i < 90; i++) { const a = M.range(.6, -2.4), l = M.range(.5, 1.5), y = lerp(spear(a), crest(a), M.range(-.4, .5)), e = a - l, f = Math.max(spear(e), .5) + M.range(-.10, .34), k = M.range(-.10, .10), p = [V.px(v, a, y), V.px(v, a - l * .35, y + k), V.px(v, a - l * .7, f - k), V.px(v, e, f)]; G.strokeStyle = M() < .3 ? `rgba(60,150,110,${M.range(.02, .055)})` : `rgba(120,70,200,${M.range(.03, .09)})`; G.lineWidth = M.range(.006, .035) * s; G.beginPath(); G.moveTo(...p[0]); G.bezierCurveTo(...p[1], ...p[2], ...p[3]); G.stroke(); } });
    G.restore();
    // roof and quarters in black leather cloth
    const HIDE = { c: '#120e17', r: .62, m: .02, h: .52 }; V.poly('T', [[.44, -.72], [.44, .72], [-1.86, .68], [-1.86, -.68]], HIDE); V.poly('S', [[-1.545, 1.5], [-1.545, 1.06], [-1.70, 1.075], [-1.95, 1.13], [-2.12, 1.18], [-1.86, 1.5]], HIDE); V.poly('S', [[-.05, 1.5], [-.05, .925], [-.245, .925], [-.245, 1.5]], HIDE);
    // gold lines: one below the bright strip from wheel to wheel, one around the fin, both end in a drop
    const run = (a, b, f, n = 40) => Array.from({ length: n + 1 }, (_, i) => { const z = lerp(a, b, i / n); return [z, f(z)]; }), drop = (z, y, r) => { V.disc('S', z, y, r, AU); V.poly('S', [[z - Math.sign(z + .5) * r * 5, y], [z, y + r * .8], [z, y - r * .8]], AU); };
    V.line('S', run(1.22, -1.20, z => spear(z) - .052), .0085, AU); V.line('S', run(1.12, -1.12, z => spear(z) - .068), .0045, AU); drop(1.23, spear(1.23) - .052, .012); drop(-1.21, spear(-1.21) - .052, .012);
    V.line('S', [...run(-1.62, -2.93, z => crest(z) - .034), ...run(-2.93, -1.62, z => Math.min(spear(z) + .034, crest(z) - .034))], .0055, AU);
    for (const q of [-1, 1]) { V.line('T', [[2.42, .60 * q], [1.62, .655 * q], [1.30, .72 * q]], .0085, AU); V.line('T', [[2.42, .612 * q], [1.62, .668 * q], [1.30, .733 * q]], .0045, AU); }
    // the name, written with a broad pen
    const N = write('requiem'), z = -.690, y = .545, h = .150; for (const v of 'LR') { const d = v === 'L' ? -1 : 1; for (const l of N) for (let i = 1; i < l.length; i++) { const a = l[i - 1], b = l[i]; V.poly(v, [[-1, a], [1, a], [1, b], [-1, b]].map(([k, p]) => [z + d * (p[0] + k * NIB[0]) * h, y + (p[1] + k * NIB[1]) * h]), AU); } }
    V.text('S', 'REST  IN  SPEED', z, .455, .046, GOLD, { font: 'Saira Condensed', r: .3, m: .7, maxw: .55 });
    // a small moon and hourglass on the front door
    const E = [.42, .56]; V.line('S', Array.from({ length: 49 }, (_, i) => [E[0] + Math.cos(i / 48 * TAU) * .092, E[1] + Math.sin(i / 48 * TAU) * .118]), .006, AU);
    for (const q of [1, -1]) { V.poly('S', [[E[0] - .044, E[1] + .072 * q], [E[0] + .044, E[1] + .072 * q], [E[0] + .036, E[1] + .050 * q], [E[0] + .004, E[1]], [E[0] - .004, E[1]], [E[0] - .036, E[1] + .050 * q]], AU); V.line('S', [[E[0] - .054, E[1] + .076 * q], [E[0] + .054, E[1] + .076 * q]], .009, AU); }
  },
};
