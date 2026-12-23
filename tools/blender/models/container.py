"""Freight container 2.5 x 2.6 x 6.2, bottom .05 above the origin, doors at +z. Neutral light paint: tint per instance. Stack step 2.72."""
from build_parts import *
VIEWS = [((5, 1.8, 7.5), (0, 1.35, 0), 48), ((-1.8, 1.7, 6.2), (0, 1.35, 3.1), 50), ((-5.5, 2.9, -6.5), (0, 1.3, 0), 48)]
P1 = pm(0xf2ece0, 3.1); PR = tex('paintmetal', 0xf2ece0, uv=lambda p, n, c: ((p[2] if abs(c[2]) < 3.0 else p[0]) / 2.8, p[1] / 2.8)); P2 = pm(0xd8d2c6, 2.6); IN = pm(0xa8a298, 2.6); FL = tex('planks', 0xc8b494, 2.2); BLK = mat(0x2a2c2c, .7, .1); ROD = mat(0xb4b6b4, .45, .7)
def make(lod):
    m = Model('container', None, lod); W, H0, H1, L = 1.25, .05, 2.65, 3.1; k = .055
    for x in (-1, 1): # corner posts, castings with slots, rails
        for z in (-1, 1):
            bx(m, .16, 2.42, .16, P2, (x * (W - .08), 1.35, z * (L - .08)), b=.015)
            for y in (H0 + .06, H1 - .06):
                bx(m, .19, .12, .19, P2, (x * (W - .085), y, z * (L - .085)), b=.012)
                if not lod: m.box(.012, .055, .09, GAP, (x * (W + .006), y, z * (L - .085)), b=0); m.box(.09, .055, .012, GAP, (x * (W - .085), y, z * (L + .006)), b=0)
        bx(m, .10, .15, 2 * L - .36, P2, (x * (W - .055), H0 + .085, 0), b=.012); bx(m, .08, .09, 2 * L - .36, P2, (x * (W - .045), H1 - .055, 0), b=.012)
        if not lod: [m.box(.012, .11, .34, GAP, (x * (W - .001), H0 + .085, z), b=0) for z in (-1.0, 1.0)]
    for z in (-1, 1): bx(m, 2 * W - .36, .13, .12, P2, (0, H0 + .075, z * (L - .065)), b=.012); bx(m, 2 * W - .36, .11, .12, P2, (0, H1 - .065, z * (L - .065)), b=.012)
    # trapezoid ribs: walls and front, one dent
    def ribs(w, h, n, p, r, mt, dent=None):
        X = []; pit = w / n
        for i in range(n): X += [(i * pit + pit * q, z) for q, z in (((0, 0), (.42, 0), (.50, -k), (.92, -k)) if lod else ((0, 0), (.34, 0), (.48, -k), (.86, -k)))]
        X.append((w, 0)); nv = 1 if lod or not dent else 6
        def f(u, v):
            i = round(u * (len(X) - 1)); x, q = X[i]; x -= w / 2; y = (v - .5) * h
            if dent and not lod: q -= dent[3] * math.exp(-((x - dent[0]) / dent[2]) ** 2 - ((y - dent[1]) / dent[2]) ** 2)
            return Vector(p) + eul(r) @ Vector((x, y, q))
        sheet(m, f, len(X) - 1, nv, mt, None, 0)
    n = 12 if lod else 20
    ribs(5.88, 2.36, n, (W - .03, 1.36, 0), (0, math.pi / 2, 0), PR, (-1.3, -.4, .42, .10)); ribs(5.88, 2.36, n, (-W + .03, 1.36, 0), (0, -math.pi / 2, 0), PR, (1.6, .1, .5, .07)); ribs(2.2, 2.36, 5 if lod else 8, (0, 1.36, -L + .03), (0, math.pi, 0), PR, (.3, -.5, .35, .06))
    sheet(m, lambda u, v: ((u - .5) * 2.36, H1 - .035 + (.012 * math.cos(v * n * TAU) if not lod else 0) - .03 * math.sin(math.pi * u) * math.sin(math.pi * v), -(v - .5) * 5.96), 2, 1 if lod else n * 2, P1, None, 0)
    m.box(2.34, .04, 5.9, mat(0x2c2a28, .9), (0, H0 + .10, 0), b=0); [m.box(2.3, .10, .06, P2, (0, H0 + .06, z), b=0) for z in np.arange(-2.6, 2.7, .65)] if not lod else None
    # doors
    z = L - .02
    for s in (-1, 1):
        with m.at((s * .575, 1.35, z)):
            bx(m, 1.135, 2.36, .05, P1, (0, 0, -.02), b=.012)
            for j in range(4): bx(m, .86, .30 if not lod else .34, .03, P2, (s * .06, -.84 + j * .56, .012), b=.025 if not lod else 0)
            for x in (-.40, .16): # lock bars with cams, keepers and a handle
                x *= -s; m.tube([(x, -1.22, .075), (x, 1.22, .075)], .020, ROD, seg=6 if lod else 8)
                for y in (-1.20, 1.20): bx(m, .10, .07, .06, ROD, (x, y, .07), b=.008)
                if not lod: [bx(m, .09, .05, .05, ROD, (x, y, .05), b=.006) for y in (-.72, -.05, .72)]
                hx = .26 * (1 if x * s < 0 else -1) * s; m.box(.30, .035, .014, ROD, (x + hx * .5, -.28, .10), b=0); m.box(.05, .10, .03, ROD, (x + hx, -.28, .085), b=0)
            [m.cyl(.028, .16, P2, (s * .575, y, .03), seg=8) for y in (-.95, -.32, .32, .95)] if not lod else None
            m.box(.02, 2.34, .012, BLK, (-s * .56, 0, .008), b=0)
    sign(m, 'cargo', .92, .137, (.62, 2.33, z + .034), box=.004, lip=0, back=False); sign(m, 'caution', .5, .25, (-.62, 1.83, z + .034), box=.004, lip=0, back=False)
    for s in (-1, 1): sign(m, 'cargo', 1.9, .282, (s * (W + .001), 2.2, s * -1.8), (0, s * math.pi / 2, 0), box=.006, lip=0, back=False)
    if not lod: [m.box(.02, .06, .20, P2, (s * W, 2.45, z), b=0) for s in (-1, 1) for z in (-2.5, 2.5)]; m.cyl(.012, .09, BRASS, (.12, 1.0, z + .10), axis='z', seg=8); bx(m, .045, .06, .025, BRASS, (.12, .93, z + .125))
    colbox(m, 2.5, 2.6, 6.2, (0, 1.35, 0)); return m.build(rays=32)
