// Dəvə: an early-seventies pickup with a cab-over camper. Model: tools/blender/models/camel.py (same measures, body level; it leans back .012 rad on export).

const TQ = '#1195a5', CR = '#f0e4ca', TAN = '#dba65e', OR = '#e2621c', BR = '#5a2d18';
// walking camel, nose towards +z, one unit = from the soles to just under the ears
const CAMEL = [[-.37, .60], [-.31, .68], [-.21, .715], [-.13, .80], [-.06, .915], [.01, .945], [.08, .89], [.14, .77], [.21, .69], [.30, .625], [.375, .61], [.43, .66], [.475, .79], [.505, .93], [.53, .995], [.545, 1.055], [.575, 1.015], [.635, 1], [.72, .95], [.765, .905], [.755, .865], [.69, .862], [.62, .868], [.585, .82], [.565, .70], [.53, .57], [.46, .475], [.38, .43], [.345, .37], [.365, .24], [.395, .20], [.415, .055], [.47, 0], [.365, 0], [.365, .06], [.335, .20], [.28, .33], [.23, .36], [.205, .23], [.16, .055], [.185, 0], [.075, 0], [.10, .06], [.135, .21], [.13, .36], [.03, .375], [-.09, .385], [-.18, .40], [-.195, .30], [-.215, .20], [-.18, .055], [-.13, 0], [-.24, 0], [-.235, .06], [-.28, .20], [-.305, .28], [-.335, .20], [-.385, .055], [-.355, 0], [-.465, 0], [-.445, .06], [-.405, .21], [-.40, .36], [-.425, .44], [-.475, .33], [-.50, .34], [-.45, .49], [-.415, .56]];
const camel = (V, v, z, y, s, o) => V.curve(v, (g, p) => { const q = i => { const c = CAMEL[(i + CAMEL.length) % CAMEL.length]; return p(z + c[0] * s, y + c[1] * s); }, n = CAMEL.length; g.moveTo(...q(0)); for (let i = 0; i < n; i++) { const a = q(i - 1), b = q(i), c = q(i + 1), d = q(i + 2); g.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, ...c); } g.closePath(); }, o);

export default {
  dim: { z0: -2.62, z1: 2.72, y1: 2.60, w: 1.06, belt: 1.17 }, col: 0x1195a5, half: [1.0, .92, 2.7], cy: 1.46, tyre: { f: { x: .845, z: 1.86, r: .40, w: .27 }, r: { x: .845, z: -1.54, r: .40, w: .27 } }, clear: .9,
  roof: [0, 2.643, .423], gun: [-.56, 1.445, 1.79], lights: [[.737, .884, 2.60], [-.737, .884, 2.60]], tails: [[.845, .894, -2.51], [-.845, .894, -2.51]], pipes: [[.685, .366, -2.74], [-.685, .366, -2.74]],
  icon: ['M5 36.5V33H9V6Q9 3.4 12 3.4H80Q83 3.4 83.5 6L84.8 14.8H78.5L87 26L112 27.2Q115 28 115 31H118V36.5ZM38 10.5V17.5H55V10.5ZM64 8V12H73.5V8ZM64 18V25H81.5L76.5 18Z', [[28.5, 37, 8.5], [98, 37, 8.5]]],
  paint(V, R) {
    const P = { r: .32, m: .06 }; V.sh.base({ c: CR, ...P });
    // truck: turquoise below the belt, bonnet included
    V.rect('S', -3, 0, 3, 1.176, { c: TQ, ...P }); V.rect('T', 1.30, -1.2, 3, 1.2, { c: TQ, ...P }); V.rect('FB', -1.2, 0, 1.2, 1.18, { c: TQ, ...P }); V.rect('B', -.72, .5, .72, 1.212, { c: TQ, ...P }); V.rect('B', -.72, 1.205, .72, 1.222, { c: '#c9cccb', r: .3, m: .7 });
    V.poly('S', [[-2.45, 1.011], [1.2, 1.011], [1.9, 1.001], [2.3, .993], [2.55, .989], [2.55, 1.003], [2.3, 1.008], [1.9, 1.018], [1.2, 1.031], [-2.45, 1.031]], { c: CR, ...P }); // pinstripe above the chrome strip
    // triple stripe: along the camper, up in a wide curve at the tail and over the roof
    const zc = -1.66, y0 = 1.560, r0 = .46, yc = y0 + r0, bands = [[0, .078, TAN], [.088, .166, OR], [.176, .254, BR]];
    for (const [a, b, c] of bands) {
      const side = k => { const o = [[-.034, y0 - k], [zc, y0 - k]]; for (let i = 1; i <= 24; i++) { const t = i / 24 * Math.PI / 2; o.push([zc - (r0 + k) * Math.sin(t), yc - (r0 + k) * Math.cos(t)]); } o.push([zc - r0 - k, 2.7]); return o; };
      V.poly('S', [...side(a), ...side(b).reverse()], { c, ...P }); V.rect('T', zc - r0 - b, -1.2, zc - r0 - a, 1.2, { c, ...P }); V.rect('B', -1.2, y0 - b, 1.2, y0 - a, { c, ...P });
    }
    // dirt in the valleys of the siding (keeps the ribs readable from afar)
    const rib = { c: 'rgba(86,66,44,.20)' }; for (let i = 0; i <= 16; i++) { const y = 1.209 + i * .07475; V.line('S', [[-2.42, y], [y < 1.868 ? -.05 : .785, y]], .012, rib); } for (let i = 0; i <= 23; i++) { const y = .6826 + i * .07472, x = y < 1.205 ? .68 : .90; V.line('B', [[-x, y], [x, y]], .012, rib); }
    V.disc('S', -1.61, 1.985, .275, { c: OR, ...P }); camel(V, 'S', -1.65, y0 + .004, .60, { c: BR, ...P });
    V.text('S', 'DƏVƏ', .705, .795, .25, '#f4ead4', { r: .34 }); V.text('B', 'ÇÖL EVİ', 0, 2.25, .215, BR, { r: .4, maxw: .84 });
    for (let i = 0; i < 266; i++) R(); // moves the rust spots of V.weather() off the lettering, the camel and the nose cap
  },
};
