"""Billboard 9.6 x 4.9, centre 5.6 m up, picture towards +z. Origin on the ground under the panel. The picture is the layer 'skin:board', uv 0..1: move it into a cell of signs_d.webp per copy."""
from build_parts import *
VIEWS = [((8, 1.8, 14), (0, 4.0, 0), 50), ((-7, 2.0, -9), (0, 3.8, -.5), 54), ((2.2, 1.7, 5.5), (.4, 3.3, .3), 60)]
ST = pm(0xb8a690, 2.4); CO = tex('concrete', 0xe8e0d0, 2.3); PK = tex('planks', 0xd0bc9c, 2.2); PKV = tex('planks', 0xb8a58a, 2.2, uv=swap(2.2)); GR = mat(0x4a5254, .6, .5)
def make(lod):
    m = Model('billboard', None, lod); R = random.Random(8)
    for x in (-3.6, 0, 3.6):
        ibeam(m, (x, -.1, -.26), (x, 8.0, -.26), .26, .2, ST, .016, .012, up=(0, 0, 1)); bx(m, .9, 1.57, .9, CO, (x, -.415, -.26), b=.05, seg=2); bx(m, .42, .03, .42, ST, (x, .385, -.26), b=0); boltrow(m, (x - .15, .41, -.10), (x + .15, .41, -.10), 2, .025, GALV, 'y'); boltrow(m, (x - .15, .41, -.42), (x + .15, .41, -.42), 2, .025, GALV, 'y')
        for s in ((-1, 1) if not lod else ()): m.plate([(0, .4), (s * .16, .4), (0, .8)][::s], .014, ST, (x + s * .10, 0, -.26))
    for x in (-4.0, 4.0): m.tube([(x, 7.0, -.22), (x, .1, -3)], .06, ST, seg=8); bx(m, .7, 1.5, .7, CO, (x, -.45, -3.05), b=.04, seg=2); m.tube([(x, 3.4, -.22), (x, 3.4, -1.55)], .035, ST, seg=6); bar(m, (x, 7.0, -.22), (math.copysign(3.6, x), 7.0, -.22), .1, .1, ST)
    # frame, back boards on purlins, picture sheet with lap seams
    for y in (3.35, 4.6, 5.9, 7.2, 7.95): bar(m, (-4.7, y, -.08), (4.7, y, -.08), .07, .10, ST)
    nb = 16 if lod else 32
    for i in range(nb):
        w = 9.4 / nb; miss = i in (7, 21) and not lod; bx(m, w - .012, 4.7 - (R.uniform(0, .10)), .03, PKV, (-4.7 + (i + .5) * w, 5.6 + R.uniform(-.03, .03), -.015), b=0) if not miss else bx(m, w - .012, 2.2, .03, PKV, (-4.7 + (i + .5) * w, 4.4, -.015), b=0)
    a = .13
    for y in (8.0, 3.2): bx(m, 9.6, a, .22, ST, (0, y, .06), b=.012)
    for x in (-4.735, 4.735): bx(m, a, 4.67, .22, ST, (x, 5.6, .06), b=.012)
    bd = mat(0xffffff, 1, 1, .12, .5, 'skin:board', uv=lambda p, n, c: (p[0] / 9.3 + .5, (p[1] - 5.6) / 4.65 + .5)); sheet(m, lambda u, v: ((u - .5) * 9.3, 5.6 + (v - .5) * 4.65, .115 + (0 if lod else .012 * math.sin(u * 20) * math.sin(v * 9))), 1 if lod else 16, 1 if lod else 8, bd, but(ST), .02)
    if not lod: [boltrow(m, (x, 3.42, .135), (x, 7.78, .135), 9, .016, GALV) for x in (-4.55, -2.33, 0, 2.33, 4.55)]
    # catwalk with grating bars, rail, ladder
    for x in (-3.6, 0, 3.6): bar(m, (x, 2.93, -.3), (x, 2.93, 1.0), .06, .10, ST); bar(m, (x, 2.9, .95), (x, 2.2, -.14), .05, .05, ST)
    for z in (.18, .56, .94): bar(m, (-4.8, 3.0, z), (4.8, 3.0, z), .05, .05, ST)
    [bx(m, 1.86, .035, .24, PK, (-3.84 + i * 1.92, 3.045 + (j == 1) * .004, .29 + j * .255), (0, R.uniform(-.012, .012), 0), b=0) for i in range(5) for j in range(3) if (i, j) != (3, 2)]
    railing(m, [(x, 3.05, .96) for x in (-4.75, -2.4, 0, 2.4, 4.75)], .9, 9, ST, .02, (.5,), False); 
    with m.at((-4.35, 0, -.42), (0, math.pi, 0)): ladder(m, (0, -.4, 0), 7.9, ST, w=.4, off=.12, cage=0)
    for s in (-1, 1): # stand-offs from the ladder to the purlins, ties to the post below
        for y in (3.35, 4.6, 5.9, 7.2): bar(m, (-4.35 + s * .2, y, -.55), (-4.35 + s * .2, y, -.10), .05, .012, ST)
    for y in (1.1, 2.3): bar(m, (-4.58, y, -.56), (-3.55, y, -.56), .05, .05, ST); bar(m, (-3.55, y, -.56), (-3.55, y, -.34), .05, .05, ST)
    for x in (-3, 0, 3): # floods on goosenecks, lens faces the board
        m.tube([(x, 3.0, .95), (x, 3.0, 1.35), (x, 3.04, 1.62), (x, 3.12, 1.62)], .025, GR, seg=6, per=3)
        with m.at((x, 3.22, 1.60), (-.95, math.pi, 0)): on = x != 3; bx(m, .56, .30, .20, GR, b=.03, seg=2); bx(m, .60, .34, .03, GR, (0, 0, .10), b=.01); m.box(.50, .25, .012, mat(0xffe2b0, .3, 0, 6 if on else .1, .05), (0, 0, .118), b=0); [m.box(.5, .02, .05, GR, (0, q, -.12), b=0) for q in (-.09, -.03, .03, .09)] if not lod else None; [bx(m, .02, .22, .05, GR, (s * .30, -.1, 0)) for s in (-1, 1)]
    conduit(m, [(3.0, 2.95, 1.0), (-3.0, 2.95, 1.0), (-3.5, 2.9, .2), (-3.5, 1.5, -.14), (-3.5, .3, -.14)], .014, GALV, (-3.5, 1.5, -.12)); bx(m, .4, .5, .18, mat(0x8b9690, .5, .3), (-3.6, 1.65, -.03), b=.015)
    for x in (-3.6, 0, 3.6): colbox(m, .3, 3.2, .3, (x, 1.6, -.26)); colbox(m, .9, 1.57, .9, (x, -.415, -.26))
    for x in (-4, 4): hull(m, [(x + d, y, z) for d in (-.07, .07) for y, z in ((7, -.3), (7, -.1), (0, -3.1), (0, -2.9))]); colbox(m, .7, 1.5, .7, (x, -.45, -3.05))
    colbox(m, 9.6, 4.9, .35, (0, 5.6, -.0)); colbox(m, 9.6, .12, .9, (0, 3.0, .55)); return m.build(rays=24)
