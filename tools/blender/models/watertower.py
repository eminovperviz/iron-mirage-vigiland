"""Timber water tower: legs 2.5 out at the foot, tank radius 2.7 from 9 to 13, roof to 14.7. Origin on the ground in the axis; ladder on +z."""
from build_parts import *
VIEWS = [((9, 2.0, 17), (0, 7.4, 0), 54), ((4.5, 6.8, 7.5), (0, 10.6, 0), 52), ((4.2, 1.7, 5.4), (0, 2.6, 0), 60)]
WD = lambda c: tex('planks', c, 2.2, uv=swap(2.2)); STL = pm(0xa8a294, 2.2); IRN = tex('rustmetal', 0xf0dccc, 1.8); CO = tex('concrete', 0xe8e0d0, 2.3); RF = tex('corrugated', 0xd8b898, 2.8)
def make(lod):
    m = Model('watertower', None, lod); R = random.Random(4); L = lambda y: lerp(2.5, 1.7, y / 9.); lv = [0.35, 3.1, 5.9, 8.75]
    for x in (-1, 1):
        for z in (-1, 1):
            bx(m, .8, .4, .8, CO, (x * 2.5, .15, z * 2.5), b=.05, seg=2); bx(m, .42, .03, .42, STL, (x * 2.48, .365, z * 2.48), b=0); a, b = (x * L(.36), .36, z * L(.36)), (x * L(8.9), 8.9, z * L(8.9)); up = (x, 0, -z)
            for q in ((1, 0), (0, 1)): bar(m, a, b, .20 if q[0] else .022, .022 if q[0] else .20, STL, (0, 0, 1)) # cruciform legs
            if not lod: boltrow(m, (x * 2.48 - .15, .4, z * 2.48 - .15), (x * 2.48 + .15, .4, z * 2.48 - .15), 2, .025, GALV, 'y'); boltrow(m, (x * 2.48 - .15, .4, z * 2.48 + .15), (x * 2.48 + .15, .4, z * 2.48 + .15), 2, .025, GALV, 'y')
    for a in range(4):
        with m.at(r=(0, a * math.pi / 2, 0)):
            for i, y in enumerate(lv[1:]): w = L(y); angle(m, (-w, y, w), (w, y, w), .10, STL)
            for y0, y1 in zip(lv, lv[1:]):
                w0, w1 = L(y0), L(y1); ym = y0 + (y1 - y0) * w0 / (w0 + w1); wm = L(ym)
                for s in (-1, 1): m.tube([(-s * w0, y0 + .1, w0), (s * w1, y1 - .08, w1)], .022, IRN if a == 1 else STL, seg=6, cap=False)
                if not lod: m.plate([(-.14, -.1), (.14, -.1), (.14, .1), (-.14, .1)], .02, STL, (0, ym, wm + .0)); m.cyl(.05, .14, STL, (0, ym, wm), axis='z', seg=10); [m.plate([(-.02, -.16), (.24, -.16), (.24, .02), (.1, .2), (-.02, .2)], .014, STL, (-w1 + .03, y1, w1 - .01)), m.plate([(.02, -.16), (.02, .2), (-.1, .2), (-.24, .02), (-.24, -.16)], .014, STL, (w1 - .03, y1, w1 - .01))]
    # deck: steel joists, planks, walkway and rail
    for i in range(5): bar(m, (-2.75, 8.93, -1.7 + i * .85), (2.75, 8.93, -1.7 + i * .85), .12, .16, STL)
    n = 8 if lod else 17
    for i in range(n): x = -3.25 + (i + .5) * 6.5 / n; l = 2 * math.sqrt(max(.1, 3.3 ** 2 - x * x)); bx(m, 6.5 / n - .02, .06, l + R.uniform(-.12, .12), WD(0xd8c8ac), (x, 9.04, 0), b=.008)
    railing(m, [(math.sin(q) * 3.22, 9.07, math.cos(q) * 3.22) for q in np.linspace(.16, TAU - .16, 9 if lod else 17)], 1.0, 9, STL, .02, (.5,), False)
    # staves with a gap between them, hoops, lugs
    ns = 20 if lod else 44; C = [WD(c) for c in (0xe6d2b4, 0xd2bb98, 0xf0dcc0, 0xc4ac88)]; y0, y1, r = 9.08, 13.0, 2.68
    m.cyl(r - .07, y1 - y0 - .06, GAP, (0, (y0 + y1) / 2, 0), seg=ns, b=0)
    for i in range(ns):
        a = i * TAU / ns; w = TAU * r / ns; hh = y1 - y0 + R.uniform(-.05, .02); bx(m, w - (.0 if lod else .014), hh, .09, R.choice(C), (math.sin(a) * (r - .045), y0 + hh / 2, math.cos(a) * (r - .045)), (0, a, 0), b=.010)
    for j, y in enumerate((9.35, 9.8, 10.35, 10.95, 11.6, 12.35)):
        rr = r + .012; m.lathe([(rr, y - .035), (rr + .018, y - .03), (rr + .018, y + .03), (rr, y + .035)], IRN, seg=28 if lod else 44)
        if not lod: a = .5 + j * .5; [bx(m, .06, .11, .09, IRN, (math.sin(a + k) * (rr + .03), y, math.cos(a + k) * (rr + .03)), (0, a, 0), b=0) for k in (-.045, .045)]; m.cyl(.014, .3, GALV, (math.sin(a) * (rr + .045), y, math.cos(a) * (rr + .045)), (0, a, 0), axis='x', seg=6, b=0)
    # leak stains need a wet foot: moss-dark staves are left to the texture. Roof: tin sheets on a cone, hatch, finial
    m.lathe([(3.02, 12.92), (3.05, 12.94), (.12, 14.62)], RF, seg=24 if lod else 28); m.lathe([(3.0, 12.90), (.1, 14.56)][::-1], WD(0xb8a080), seg=24)
    if not lod: [bar(m, (math.sin(q) * 3.05, 12.96, math.cos(q) * 3.05), (math.sin(q) * .12, 14.64, math.cos(q) * .12), .05, .03, RF) for q in np.arange(14) * TAU / 14]
    m.lathe([(.22, 14.52), (.24, 14.60), (.05, 14.74), (.04, 14.95), (.07, 15.0), (.001, 15.05)], STL, seg=12)
    with m.at((0, 13.62, 1.85), (.52, 0, 0)): bx(m, .8, .12, .8, WD(0xc8b290), b=.015); [m.box(.06, .02, .3, IRN, (s * .25, .07, -.25), b=0) for s in (-1, 1)]
    with m.at((0, 0, 2.28)): ladder(m, (0, .1, .0), 9.1, STL, w=.45, off=.95, cage=2.6, over=1.0)
    with m.at((0, 0, r)): ladder(m, (.0, 9.1, .0), 13.0, STL, w=.42, off=.14, cage=0, over=.15)
    # riser, overflow, spout
    m.cyl(.16, 8.9, STL, (0, 4.45, 0), seg=14); [m.cyl(.24, .06, STL, (0, y, 0), seg=14) for y in (.5, 3.1, 5.9, 8.6)]; bx(m, .9, .45, .9, CO, (0, .18, 0), b=.05, seg=2); m.tube([(-.1, .8, 0), (-.9, .8, 0), (-1.2, .7, 0), (-1.25, .1, 0)], .07, STL, seg=8); m.cyl(.13, .12, STL, (-.6, .8, 0), axis='x', seg=10); bx(m, .16, .17, .17, STL, (-.6, .80, 0), b=.02); m.cyl(.055, .10, STL, (-.6, .92, 0), seg=10); m.cyl(.018, .20, GALV, (-.6, 1.00, 0), seg=6); m.tor(.13, .014, PAINTR, (-.6, 1.07, 0), seg=14, seg2=5); m.cyl(.03, .035, PAINTR, (-.6, 1.07, 0), seg=8); [m.box(.26, .016, .022, PAINTR, (-.6, 1.07, 0), (0, q, 0), b=0) for q in (.3, .3 + math.pi / 2)]
    m.tube([(2.75, 12.6, .8), (2.95, 12.6, .85), (3.0, 12.4, .87), (3.0, 9.3, .87)], .04, STL, seg=7, straight=True); bx(m, .10, 2.6, .03, PAINTW, (-1.4, 11.2, 2.38), (0, -.53, 0), b=0); [m.box(.07 if i % 5 else .10, .015, .035, IRON, (-1.4, 10.0 + i * .12, 2.385), (0, -.53, 0), b=0) for i in range(20)] if not lod else None; sign(m, 'motel', 2.2, 1.1, (1.45, 11.15, 2.42), (0, .54, 0), box=.03, lip=.03)
    for x in (-1, 1): [hull(m, [(x * k * w + d, y, z * k * w + e) for k, y in ((2.5, 0), (1.7, 9)) for w in (1,) for d in (-.14, .14) for e in (-.14, .14)]) for z in (-1, 1)]
    m.cyl(3.0, 5.7, COL, (0, 11.8, 0), seg=16, b=0); colbox(m, .9, .5, .9, (0, .2, 0)); colbox(m, .3, 9, .3, (0, 4.5, 0))
    return m.build(rays=24)
