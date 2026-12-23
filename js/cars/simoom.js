// Simoom: a late-sixties endurance coupe, named after the hot desert wind. Model: tools/blender/models/simoom.py (same measures).
const GREEN = '#0c6240', DEEP = '#07452d', CREAM = '#efe4c9', GOLD = '#c8962e', INK = '#12211a';

export default {
  dim: { z0: -2.24, z1: 2.24, y1: 1.20, w: 1.02 }, col: 0x0c6240, half: [.94, .36, 2.16], cy: .56, tyre: { f: { x: .815, z: 1.30, r: .33, w: .25 }, r: { x: .80, z: -1.20, r: .36, w: .34 } }, clear: 1,
  roof: [0, 1.15, -.25], gun: [-.50, .82, 1.20], lights: [[.738, .575, 1.945], [-.738, .575, 1.945]], tails: [[.56, .622, -2.18], [-.56, .622, -2.18]], pipes: [[.096, .551, -2.32], [-.096, .551, -2.32]],
  icon: ['M4 35 5.500 23.500 3.500 20.500 9 22 17 22.800 31 18.200 44 16.300H52Q58 16.500 64 20L72.500 24.500Q86 21.500 95 23.800 107 27 112 34.500L113 38H5ZM37 24.500 40 19.200 46 18V24.500ZM48.500 24.500V18H53Q58.500 18.600 66 24.500Z', [[29.500, 35, 9.200], [93, 35.700, 8.400]]],
  paint(V, R) {
    const P = { r: .26, m: .30 }, W = { c: CREAM, r: .30, m: .02 }, G = { c: GOLD, r: .28, m: .45 }; V.sh.base({ c: GREEN, ...P });
    // a shade deeper along the sills and round the chin
    V.poly('S', [[-3, .27], [3, .27], [3, 0], [-3, 0]], { c: DEEP, ...P }); for (const v of 'FB') V.rect(v, -1.02, 0, 1.02, .27, { c: DEEP, ...P });
    // one broad band, off centre, from the mouth over the roof to the lower edge of the tail; gold pinstripes
    const a = .02, b = .44, e = .018;
    V.rect('T', -3, a - e, 3, b + e, G); V.rect('T', -3, a, 3, b, W);
    for (const v of 'FB') { V.rect(v, a - e, 0, b + e, 1.19, G); V.rect(v, a, 0, b, 1.19, W); }
    // roundels
    const disc = (v, x, y, r, t, size, rot = 0) => { const k = -.122 * size, q = Math.sign(rot); V.disc(v, x, y, r + .014, G); V.disc(v, x, y, r, W); V.text(v, t, x - q * k, y + (q ? 0 : k), size, INK, { font: 'Saira Stencil One', r: .34, rot }); }; // k: the figures sit high in this font
    disc('S', -.085, .530, .195, '12', .262);
    disc('T', 1.640, -.245, .175, '12', .238, Math.PI / 2);
    disc('T', -.420, -.235, .165, '12', .224, -Math.PI / 2); // on the roof: the deck is a valley
    // name behind the front wheel
    V.text('S', 'SIMOOM', .600, .520, .178, CREAM, { r: .32, maxw: .50 });
  },
};
