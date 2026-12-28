"""Valley station of the cable car: a timber hall on concrete piers, 12 x 15 m, 12.5 m high, open at +z where the ropes leave (x = +-2.9, y = 10.4) and with a big wheel inside. Cars drive through below, along z: 7.4 m wide, 4.6 m high. Origin on the ground in the middle."""
from snow import *
VIEWS = [((17, 6, 22), (0, 5.5, 0), 48), ((-15, 3, 20), (0, 6, 2), 50), ((-18, 8, -20), (0, 5.5, 0), 46)]
W, D, F, E, R = 12., 15., 5.1, 10.9, 12.6; HW, HD = W / 2, D / 2
BOARD = tex('planks', 0xb88c62, 1.8, uv=swap(1.8)); BEAM = tex('planks', 0x8a6040, 1.7); TIN = tex('corrugated', 0x8a3226, 2.4)
def make(lod):
    m = Model('cablestation', None, lod)
    for s in m.sides(): # piers and the walls between them
        for z in (-5.6, 0, 5.6): m.box(1.5, F - .5, 1.7, CONC, (HW - .85, (F - .5) / 2, z), b=.06)
        m.box(.5, F - .5, D - 3.4, CONC, (HW - .45, (F - .5) / 2, 0), b=0); lump(m, (HW + .3, -.1, -3.2), (1.6, .9, 2.6), 3); lump(m, (HW + .4, -.1, 3.6), (1.5, .7, 2.9), 5); lump(m, (HW - 1.4, -.1, -HD + .3), (1.1, .5, 1.1), 6)
    m.box(W + .6, .55, D + 1.0, CONC, (0, F - .27, .2), b=.05); [bar(m, (x, F - .72, -HD), (x, F - .72, HD + .5), .35, .40, CONC) for x in (-2.4, 0, 2.4)]
    # hall: boarded walls with a row of windows, open in front
    for s in m.sides():
        with m.at((HW - .15, 0, 0), (0, math.pi / 2, 0)):
            wall(m, D - .2, E, BOARD, [(q - .9, F + 2.0, q + .9, F + 3.6) for q in (-5, -1.7, 1.7, 5)], .2, inner=BEAM, y0=F, foot=False)
            for q in (-5, -1.7, 1.7, 5): lit(m, q, F + 2.0, 1.8, 1.6, -.06, on=q * s < 3, seed=int(q * 3 + s), cols=3)
            for q in (-7.2, -3.35, 0, 3.35, 7.2): bx(m, .28, E - F, .16, BEAM, (q, (E + F) / 2, .06), b=0)
            bx(m, D, .28, .16, BEAM, (0, F + .9, .07), b=0)
    with m.at((0, 0, -HD + .1), (0, math.pi, 0)):
        wall(m, W - .3, E, BOARD, [(-1.6, F + 1.9, 1.6, F + 3.7)], .2, inner=BEAM, y0=F, foot=False); lit(m, 0, F + 1.9, 3.2, 1.8, -.06, cols=4, seed=8); P = [(-HW + .1, E), (HW - .1, E), (0, R - .1)]; m.plate(P, .2, BOARD, (0, 0, 0), b=0)
    # front: parapet, posts, big sign
    z = HD - .1; m.box(W - .3, 1.0, .25, BOARD, (0, F + .5, z), b=0); [bar(m, (x, F, z), (x, E, z), .32, .32, BEAM, up=(0, 0, 1)) for x in (-HW + .2, -1.1, 1.1, HW - .2)]; m.plate([(-HW + .1, E), (HW - .1, E), (0, R - .1)], .2, BOARD, (0, 0, z), b=0); bar(m, (-HW, E, z + .05), (HW, E, z + .05), .34, .4, BEAM)
    m.box(6.6, .95, .10, mat(0x7a1f18, .5), (0, E + .55, z + .22), b=.02); m.box(6.8, 1.1, .06, mat(0xe8e2d2, .6), (0, E + .55, z + .18), b=.02); m.text('WHITEOUT PASS', .62, mat(0xf6f0e0, .5), (0, E + .66, z + .29), t=.03, w=5.8); m.text('2460 m', .26, mat(0xf0c860, .5), (0, E + .24, z + .29), t=.03)
    # inside: floor light, the wheel that turns the rope around, its frame, a motor
    m.box(W - .6, .05, D - .6, mat(0x6b6f70, .8), (0, F + .02, 0), b=0); y = 10.4; [m.box(2.4, .10, .3, LAMP, (x, E - .35, q), b=0) for x in (-2.6, 2.6) for q in (-3.5, 1.5, 5.5)]
    m.tor(2.9, .13, IRON, (0, y, -2.6), seg=40, seg2=8); m.cyl(.45, .6, IRON, (0, y, -2.6), seg=16); [m.box(5.6, .14, .22, pm(0xd8a02c), (0, y, -2.6), (0, a, 0), b=0) for a in (0, math.pi / 3, 2 * math.pi / 3)]
    bar(m, (0, F, -2.6), (0, y, -2.6), .5, .5, pm(0x4c5a58)); m.box(1.8, 1.4, 2.4, pm(0x3f6a5c), (0, F + .7, -5.0), b=.05); m.cyl(.5, 1.6, pm(0x3f6a5c), (0, F + 1.7, -5.0), axis='z', seg=14)
    for s in (-1, 1): m.tube([(s * 2.9, y, -2.6), (s * 2.9, y, HD + 2.2)], .03, IRON, seg=5, straight=True); bar(m, (s * 2.9, E - .1, 2.5), (s * 2.9, E - .1, HD + 1.6), .2, .3, pm(0x7d868a)); [m.cyl(.17, .1, IRON, (s * 2.9, y - .20, q), axis='x', seg=12) for q in (4.6, 5.8, 7.0, 8.2)]
    # roof of rusty sheet under deep snow
    a = math.atan2(R - E, HW); O = 1.0; L = (HW + O) / math.cos(a); z0, z1 = -HD - .9, HD + 2.0; mid = (z0 + z1) / 2
    for s in (-1, 1):
        with m.at((s * (HW + O) / 2, R - math.tan(a) * (HW + O) / 2 + .1, mid), (0, 0, -s * a)): m.box(L, .12, z1 - z0, TIN, b=0); cap(m, L + .1, z1 - z0 + .2, .55, (0, .05, 0), seed=12 + s, step=1., edge=.45, droop=.1)
        icicles(m, (s * (HW + O), E - .30, z0), (s * (HW + O), E - .30, z1), 34, 2 + s, .8)
        for q in (z0 + .1, z1 - .1): bar(m, (0, R, q), (s * (HW + O), R - math.tan(a) * (HW + O), q), .12, .32, BEAM)
    with m.at((0, R + .1, mid)): cap(m, 1.6, z1 - z0 + .2, .42, (0, .02, 0), seed=5, step=1., edge=.6, droop=.3)
    icicles(m, (-HW, F - .5, HD + .7), (HW, F - .5, HD + .7), 24, 9, .6); cap(m, W - .6, .5, .2, (0, F + 1.0, z), seed=2, edge=.2)
    # stairs up the back
    with m.at((-HW - .2, 0, -1.5)):
        n = 14
        for i in range(n): m.box(1.1, .05, .30, mat(0x6b7072, .6, .4), (-.6, (i + 1) * F / n, -4.5 + i * .42), b=0)
        for x in (-.05, -1.15): bar(m, (x, .1, -4.7), (x, F + .1, 1.2), .06, .24, GALV); m.tube([(x, 1.1, -4.7), (x, F + 1.1, 1.2)], .025, GALV, seg=5, straight=True)
    for s in m.sides(): colbox(m, 1.6, F, D - 1.6, (HW - .8, F / 2, 0))
    colbox(m, W + .6, E - F + .5, D + 1.0, (0, (E + F) / 2, .2)); hull(m, [(x, y, q) for q in (z0, z1) for x, y in ((-HW - O, E - .3), (HW + O, E - .3), (0, R + .5))]); hull(m, [(-HW - x, y, q) for x in (.2, 1.4) for y, q in ((0, -6.3), (.3, -6.3), (F, -.3), (0, -.3))])
    return m.build(rays=16, reach=2.2)
