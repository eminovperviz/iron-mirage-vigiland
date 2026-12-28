"""Snow groomer: two wide tracks, a glass cab, a blade in front and a roller behind; its engine cover stands open. 2.9 m high, 8 m long with blade and roller, 4 m wide. Origin on the ground, front at +z."""
from snow import *
VIEWS = [((5.4, 2.4, 6.6), (0, 1.3, .2), 46), ((-5.6, 2.6, -6.0), (0, 1.2, -.4), 46)]
RED = mat(0xc03a1c, .32, .15, 0, .7); BLK = mat(0x17191b, .8, .1, 0, .8); STEEL2 = pm(0x5c6468, 1.6); GL = mat(0x1a2a32, .05, 0, 0, .4, 'glass'); RUB = mat(0x1c1c1d, .95, 0, 0, 1)
def make(lod):
    m = Model('snowcat', None, lod); X, TW, LZ = 1.35, 1.15, 2.25
    # tracks: belt around two big and four small wheels
    def belt(t): # 0..1 around the belt -> (y, z, angle)
        a = [(.09, 1.65), (.55, 2.35), (1.0, 2.05), (1.0, -1.95), (.55, -2.3), (.09, -1.6)]; L = [math.dist(p, q) for p, q in zip(a, a[1:] + a[:1])]; s = t % 1 * sum(L)
        for i, l in enumerate(L):
            if s <= l: p, q = a[i], a[(i + 1) % 6]; k = s / l; return lerp(p[0], q[0], k), lerp(p[1], q[1], k), math.atan2(q[0] - p[0], q[1] - p[1])
            s -= l
        return a[0][0], a[0][1], 0
    n = 28 if lod else 56
    for s in m.sides():
        P = [belt(i / 36) for i in range(36)]; m.grid([[(X + o, y, z) for y, z, _ in P] for o in (-TW / 2, TW / 2)], RUB, close_u=True, sub=0, flip=True); m.grid([[(X + o, y * .93 + .035, z * .97) for y, z, _ in P] for o in (-TW / 2, TW / 2)], RUB, close_u=True, sub=0) if not lod else None
        for i in range(n):
            y, z, a = belt((i + .5) / n); m.box(TW + .10, .10, .05, STEEL2, (X, y, z), (-a, 0, 0), b=0)
        for z, y, r in ((1.95, .58, .38), (-1.9, .58, .38), (1.05, .40, .27), (.35, .40, .27), (-.35, .40, .27), (-1.05, .40, .27)):
            for o in (-.36, .36): m.cyl(r, .13, BLK, (X + o, y, z), axis='x', seg=20); m.cyl(r * .62, .15, RED, (X + o, y, z), axis='x', seg=16) if not lod else None
        cap(m, TW + .1, 2.2, .20, (X, 1.03, -.9), seed=4, edge=.25, step=.45); bx(m, .7, .06, 4.0, RED, (X - .15, 1.12, -.1), b=.02); lump(m, (X + .6, -.08, -.4), (.8, .45, 1.7), 8)
    # chassis, deck, engine box behind, cab in front
    m.box(1.45, .62, 4.6, BLK, (0, .78, -.05), b=.05); m.box(2.3, .22, 4.4, RED, (0, 1.20, -.1), b=.06)
    m.box(2.0, .75, 1.7, RED, (0, 1.65, -1.35), b=.10); cap(m, 1.95, 1.65, .26, (0, 2.0, -1.35), seed=9, edge=.35, step=.4); [louvre(m, .9, .42, (s * 1.01, 1.68, -1.35), (0, s * math.pi / 2, 0), BLK, 6) for s in (-1, 1)]; m.tube([(.75, 2.0, -.62), (.75, 2.85, -.62), (.75, 3.0, -.75)], .06, IRON, seg=8)
    y0, y1 = 1.30, 2.92
    C = [(-1.02, y0, 1.95), (1.02, y0, 1.95), (1.05, y0, -.35), (-1.05, y0, -.35)]; B = [(-1.06, 1.95, 2.10), (1.06, 1.95, 2.10), (1.08, 1.95, -.40), (-1.08, 1.95, -.40)]; T = [(-.86, y1, 1.35), (.86, y1, 1.35), (.90, y1, -.30), (-.90, y1, -.30)]
    for i in range(4):
        j = (i + 1) % 4; a, b, c, d = map(Vector, (C[i], C[j], B[j], B[i])); quad(m, [a, b, c, d], RED); e, f = Vector(T[j]), Vector(T[i]); q = (c + d + e + f) / 4; quad(m, [q + (v - q) * .97 for v in (d, c, e, f)], GL); [bar(m, u, v, .10, .10, RED) for u, v in ((d, c), (d, f), (f, e))]
        if i == 1 or i == 3: g, h = (d * .45 + c * .55), (f * .45 + e * .55); bar(m, g, h, .07, .07, RED)
    m.box(1.86, .10, 1.8, RED, (0, y1 + .03, .52), b=.04); cap(m, 1.85, 1.8, .34, (0, y1 + .07, .52), seed=2, edge=.4, step=.4); icicles(m, (-.85, y1, 1.42), (.85, y1, 1.42), 9, 2, .3)
    m.box(1.5, .5, .5, BLK, (0, 1.6, 1.5), b=.06); [(m.cushion(.52, .16, .5, BLK, (x, 1.72, .5)), m.cushion(.52, .75, .15, BLK, (x, 2.1, .22), (-.12, 0, 0))) for x in (-.45, .45)]
    for x in (-.7, -.25, .25, .7): m.cyl(.10, .10, BLK, (x, y1 + .02, 1.50), axis='z', seg=12); m.cyl(.085, .02, mat(0xfff0c8, .1, 0, 1.6 if x > 0 else 0, 0), (x, y1 + .02, 1.555), axis='z', seg=12)
    m.sph(.10, mat(0xff8a10, .15, 0, 1.4, 0), (-.7, y1 + .30, -.1), seg=10); [m.box(.06, .34, .22, BLK, (s * 1.30, 2.35, 1.75), b=.02) for s in (-1, 1)]; [bar(m, (s * 1.05, 2.25, 1.75), (s * 1.30, 2.25, 1.75), .03, .03, BLK) for s in (-1, 1)]
    m.text('07', .34, mat(0xf0ead8, .5), (1.05, 1.62, .6), (0, math.pi / 2, 0), t=.02); m.text('07', .34, mat(0xf0ead8, .5), (-1.05, 1.62, .6), (0, -math.pi / 2, 0), t=.02)
    # blade: a curved sheet with wings on both ends, on two arms
    prof = [(.05, 3.32), (.10, 3.10), (.45, 2.92), (.85, 2.95), (1.12, 3.14)]; XB = [-2.05, -1.55, 0, 1.55, 2.05]
    m.grid([[(x, y, z + (.34 if abs(x) > 2 else 0)) for x in XB] for y, z in prof], pm(0xc89a24, 1.8), sub=0, thick=.05); [m.box(.09, .9, .16, STEEL2, (x, .55, 2.88), b=.01) for x in (-1.2, -.4, .4, 1.2)]
    for s in (-1, 1): bar(m, (s * .55, .75, 2.1), (s * .55, .50, 2.9), .14, .20, BLK); m.tube([(s * .3, 1.15, 2.05), (s * .3, .80, 2.85)], .05, CHROME, seg=8)
    lump(m, (.2, -.05, 3.55), (2.1, .55, .7), 5, 3)
    # the roller behind
    bar(m, (0, .9, -2.3), (0, .55, -3.0), .2, .2, BLK); m.cyl(.30, 3.7, STEEL2, (0, .38, -3.2), axis='x', seg=20); [m.box(3.7, .07, .12, STEEL2, (0, .38 + math.sin(a) * .32, -3.2 + math.cos(a) * .32), (-a, 0, 0), b=0) for a in [i / 10 * TAU for i in range(10)]] if not lod else None; m.box(3.9, .1, .9, RED, (0, .80, -3.2), b=.03); cap(m, 3.8, .85, .22, (0, .84, -3.2), seed=11, edge=.3, step=.5)
    for s in m.sides(): colbox(m, TW + .1, 1.1, 4.5, (X, .55, 0))
    colbox(m, 2.2, 1.0, 4.4, (0, 1.4, -.1)); hull(m, B + T); colbox(m, 4.1, 1.1, .5, (0, .55, 3.05)); colbox(m, 3.9, .9, .9, (0, .45, -3.2))
    return m.build(rays=20, reach=1.2)
