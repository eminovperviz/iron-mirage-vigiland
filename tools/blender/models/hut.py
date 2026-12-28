"""Hut of an ice fisher on two runners, 2.5 x 2.1 m, 3 m high: painted boards, a lit window, a stove pipe, a rod and a bucket outside. Breaks. Origin on the ice in the middle, door at +z."""
from snow import *
VIEWS = [((4.2, 1.9, 5.2), (0, 1.35, 0), 42), ((-4.4, 2.2, -4.2), (0, 1.35, 0), 42)]
def make(lod):
    m = Model('hut', None, lod); W, D, Y, E, R = 2.5, 2.1, .28, 2.15, 2.75; B = tex('planks', 0x4f86a0, 1.2, uv=swap(1.2)); B2 = tex('planks', 0x3f708a, 1.2, uv=swap(1.2)); T = tex('planks', 0xe8e2d4, 1.2); o = tex('planks', 0x9a7a58, 1.3)
    for s in (-1, 1): bar(m, (s * .85, .10, -1.35), (s * .85, .10, 1.35), .12, .18, o); bar(m, (s * .85, .10, 1.32), (s * .85, .38, 1.72), .12, .14, o)
    m.box(W, .1, D, o, (0, Y - .02, 0), b=0)
    for s in (-1, 1): bx(m, .06, E - Y, D, B, (s * (W / 2 - .03), (Y + E) / 2, 0), b=0); m.plate([(-W / 2, Y), (W / 2, Y), (W / 2, E), (0, R), (-W / 2, E)], .06, B, (0, 0, s * (D / 2 - .03)), b=0)
    if not lod:
        for s in (-1, 1):
            for i in range(9): x = (i - 4) * .27; h = R - abs(x) * (R - E) / (W / 2) - .06; m.box(.045, h - Y, .025, B2, (x, (Y + h) / 2, s * D / 2), b=0)
            for i in range(7): z = (i - 3) * .29; m.box(.025, E - Y, .045, B2, (s * W / 2, (Y + E) / 2, z), b=0)
    for x in (-1, 1):
        for z in (-1, 1): m.box(.11, E - Y, .11, tex('planks', 0xe8e2d4, 1.2, uv=swap(1.2)), (x * W / 2, (Y + E) / 2, z * D / 2), b=0)
    with m.at((0, 0, D / 2 + .01)): bx(m, .86, 1.78, .06, tex('planks', 0xd8542c, 1.1, uv=swap(1.1)), (-.45, Y + .93, .02), b=.01); [m.box(.80, .09, .03, T, (-.45, Y + q, .06), b=0) for q in (.35, 1.5)]; m.cyl(.025, .08, STEEL, (-.13, Y + .9, .08), axis='z', seg=8); lit(m, .62, 1.05, .62, .62, .02, frame=0xe8e2d4, seed=4)
    with m.at((W / 2 + .01, 0, 0), (0, math.pi / 2, 0)): lit(m, 0, 1.05, .8, .62, 0, frame=0xe8e2d4, seed=6)
    a = math.atan2(R - E, W / 2); L = (W / 2 + .28) / math.cos(a)
    for s in (-1, 1):
        x = s * (W / 2 + .28) / 2
        with m.at((x, R - math.tan(a) * abs(x) + .06, 0), (0, 0, -s * a)): m.box(L, .06, D + .5, o, b=0); cap(m, L + .06, D + .56, .30, (0, .02, 0), seed=3 + s, edge=.3, step=.4, droop=.05)
        icicles(m, (s * (W / 2 + .28), E - .08, -D / 2 - .2), (s * (W / 2 + .28), E - .08, D / 2 + .2), 9, 5 + s, .35)
    with m.at((0, R + .05, 0)): cap(m, .8, D + .56, .24, (0, .03, 0), seed=9, edge=.35, step=.4, droop=.12)
    m.cyl(.075, 1.1, IRON, (-.65, 2.95, -.45), seg=12); m.cyl(.13, .12, IRON, (-.65, 3.5, -.45), seg=12, r1=.02)
    if not lod: m.cyl(.16, .3, pm(0xc8ccc8), (.95, .15, 1.45), seg=14); m.tube([(1.0, .05, 1.5), (1.05, .9, 1.85), (1.12, 1.35, 2.35)], .012, WOOD, seg=5); m.box(.4, .3, .4, WOOD, (.5, .15, 1.55), (0, .4, 0), b=.02)
    lump(m, (-1.3, -.05, -.3), (.55, .5, 1.1), 4); lump(m, (.2, -.05, -1.15), (1.2, .4, .5), 6); lump(m, (1.35, -.05, -.4), (.5, .35, .7), 7)
    return m.build(rays=20, reach=1.)
