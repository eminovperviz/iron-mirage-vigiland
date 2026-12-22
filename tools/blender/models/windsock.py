"""Windsock on a 7 m pole. Origin at the foot; the sock streams towards +z from y 6.9 (the whole model is turned about y by the game)."""
from build_parts import *
VIEWS = [((7, 1.8, 6), (0, 4.0, 1.2), 52), ((2.6, 6.4, 3.8), (0, 6.6, 1.8), 48)]
CL = [mat(c, .9, 0, 0, 1) for c in (0xc84a2a, 0xe8e0cc)]; CI = [mat(c, .95, 0, 0, 1) for c in (0x7e3422, 0x9a9484)]; PL = pm(0xe8e2d4, 1.8); RD = pm(0xc8432c, 1.8)
def make(lod):
    m = Model('windsock', None, lod); n = 10 if lod else 20; L = 3.5
    m.lathe([(.55, -.1), (.55, .10), (.50, .15), (.09, .17)], tex('concrete', 0xe8e0d0, 1.6), seg=20)
    ys = [.17, 1.1, 2.1, 3.1, 4.1, 5.1, 6.1, 7.0]
    for i, (a, b) in enumerate(zip(ys, ys[1:])): r = lerp(.075, .045, i / 7); m.lathe([(r, a), (r * .97, b)], RD if i % 2 else PL, seg=n)
    m.lathe([(.12, .17), (.12, .20), (.085, .22)], GALV, seg=14); [m.plate([(.07, .17), (.24, .17), (.07, .50)], .014, PL, (0, 0, 0), (0, q, 0)) for q in np.arange(4) * TAU / 4 + .4]
    m.lathe([(.07, 6.82), (.075, 6.84), (.075, 7.02), (.05, 7.05), (.001, 7.06)], GALV, seg=14); m.sph(.05, mat(0xff2a14, .2, 0, 6, 0), (0, 7.12, 0), seg=10); m.tube([(.07, .2, 0), (.07, 6.6, 0)], .010, BLACK, seg=4)
    for q in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3): m.tube([(.05 * math.sin(q), 5.1, .05 * math.cos(q)), (2.29 * math.sin(q), .23, 2.29 * math.cos(q))], .008, GALV, seg=4); bx(m, .42, .5, .42, tex('concrete', 0xe8e0d0, 1.6), (2.36 * math.sin(q), -.08, 2.36 * math.cos(q)), (0, q, 0), b=.04, seg=2); m.tor(.045, .012, GALV, (2.3 * math.sin(q), .20, 2.3 * math.cos(q)), (0, q, 0), seg=12, seg2=5); m.cyl(.014, .07, GALV, (2.3 * math.sin(q), .17, 2.3 * math.cos(q)), seg=6); m.cyl(.03, .012, GALV, (2.3 * math.sin(q), .173, 2.3 * math.cos(q)), seg=8)
    # swivel frame, hoop, sock with wind wrinkles and a drooping tail
    m.tube([(0, 6.92, .04), (0, 6.92, .62)], .016, GALV, seg=6); m.tor(.42, .014, GALV, (0, 6.9, .16), (math.pi / 2, 0, 0), seg=16 if lod else 28, seg2=5); [m.tube([(0, 6.9, .10), (.42 * math.cos(q), 6.9 + .42 * math.sin(q), .16)], .009, GALV, seg=4) for q in np.arange(4) * TAU / 4 + .4]; m.tube([(0, 7.2, .1), (0, 6.95, .04)], .010, GALV, seg=4)
    def P(u, t):
        a = u * TAU - math.pi / 2; r = lerp(.42, .17, t ** .9) * (1 + (.05 * math.sin(3 * a + t * 16) + .035 * math.sin(5 * a - t * 23)) * min(1, t * 5)); y = 6.9 - .55 * t ** 2.2 + .05 * math.sin(t * 9); x = .10 * math.sin(t * 6.) * t
        return (x + r * math.cos(a), y + r * math.sin(a) * (1 - .12 * t), .16 + t * L)
    for i in range(5):
        t0, t1 = i / 5, (i + 1) / 5; sheet(m, lambda u, v, t0=t0, t1=t1: P(-u, lerp(t0, t1, v)), 10 if lod else 22, 2 if lod else 6, CL[i % 2], CI[i % 2], .012)
    if not lod: # frayed tail
        for k in range(11): a = k * TAU / 11; p = Vector(P(k / 11, 1)); m.plate([(-.035, 0), (.035, 0), (.012, .14 + .07 * (k % 3)), (-.01, .12)], .004, CL[0], tuple(p), (math.pi / 2, 0, 0), b=0)
    colbox(m, .16, 7, .16, (0, 3.5, 0)); colbox(m, 1., .16, 1., (0, .08, 0)); return m.build(rays=24)
