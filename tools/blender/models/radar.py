"""Airfield surveillance radar on its turntable. Origin on the roof in the turning axis, dish looks towards +z; the whole model turns about y."""
from build_parts import *
VIEWS = [((4.6, 2.4, 6.6), (0, 1.9, .2), 48), ((-4.6, 2.2, -5.6), (0, 1.9, 0), 48)]
MESH = mat(0xc4bca6, .5, .4); ORG = pm(0xd07a4a, 2.); WH = pm(0xe8e0cc, 2.); GRN = pm(0x9aa48c, 2.2)
F = 2.3; dish = lambda x, y: (x * x + y * y) / (4 * F)
def make(lod):
    m = Model('radar', None, lod); W, HH = 2.62, 1.55; outline = lambda y: W * (1 - abs(y / HH) ** 2.6) ** .5 if abs(y) < HH else 0
    m.lathe([(.62, 0), (.62, .10), (.50, .14), (.46, .50), (.52, .54), (.52, .66), (.30, .70), (.001, .70)], GRN, seg=24); [m.cyl(.03, .05, GALV, (.56 * math.cos(q), .12, .56 * math.sin(q)), seg=6, b=0) for q in np.arange(10) * TAU / 10] if not lod else None
    bx(m, 1.1, .95, .95, GRN, (0, 1.12, -.55), b=.04, seg=2); [louvre(m, .5, .34, (s * .556, 1.2, -.55), (0, s * math.pi / 2, 0), GALV, 5) for s in (-1, 1)]; bx(m, .7, .7, .03, GRN, (0, 1.12, -1.03), b=.012); bx(m, .04, .16, .04, GALV, (.26, 1.12, -1.055)); sign(m, 'yangin', .3, .18, (-.12, 1.3, -1.05), (0, math.pi, 0), box=.003, lip=0, back=False); m.cyl(.16, .3, GRN, (.3, 1.68, -.7), seg=14); m.cyl(.16, .5, IRON, (-.25, 1.72, -.55), axis='x', seg=14)
    with m.at((0, 2.45, -.05), (-.10, 0, 0)):
        # reflector: open slats on ribs, so the sky shows through
        ny = 9 if lod else 23
        for i in range(ny):
            y = -HH + (i + .5) * 2 * HH / ny; w = min(outline(y - .06), outline(y + .06)) * .985; n = 6 if lod else 12; h = .10 if lod else .052
            sheet(m, lambda u, v: ((u - .5) * 2 * w, y + (v - .5) * h * 2, dish((u - .5) * 2 * w, y + (v - .5) * h * 2)), n, 1, MESH, but(MESH, c=0x8f8a7c), .012)
        for x in np.linspace(-2.1, 2.1, 5 if lod else 9): h = HH * (1 - abs(x / W) ** 2) ** (1 / 2.6); m.tube([(x, y, dish(x, y) - .045) for y in np.linspace(-h, h, 4 if lod else 8)], .028, WH, seg=4, straight=True)
        m.tube([(outline(HH * math.sin(a)) * (1 if math.cos(a) >= 0 else -1), HH * math.sin(a) * .999, dish(outline(HH * math.sin(a)), HH * math.sin(a)) - .01) for a in [math.pi * (k / (8 if lod else 14) - .5) for k in range(0, (8 if lod else 14) + 1)] + [math.pi * (.5 + k / (8 if lod else 14)) for k in range(1, (8 if lod else 14))]], .038, ORG, seg=6, straight=True, closed=True)
        for y in (-.62, .62): m.tube([(x, y, dish(x, y) - .12 - .20 * (1 - (x / 2.3) ** 2)) for x in np.linspace(-2.3, 2.3, 5 if lod else 9)], .04, WH, seg=6); [m.tube([(x, y, dish(x, y) - .04), (x, y, dish(x, y) - .12 - .20 * (1 - (x / 2.3) ** 2))], .018, WH, seg=4) for x in (-1.6, -1.05, -.5, .5, 1.05, 1.6)]
        for s in (-1, 1): m.tube([(s * .5, -.62, -.28), (s * .35, -1.0, -.25), (s * .30, -1.45, -.40)], .05, WH, seg=6); m.tube([(s * .5, .62, -.28), (s * .32, -.3, -.55), (s * .30, -1.25, -.72)], .045, WH, seg=6); m.tube([(s * 1.05, .62, -.10), (0, 0, -.42), (s * 1.05, -.62, -.10)], .025, WH, seg=4)
        # feed horn on a tripod
        for p in ((-1.7, -.75), (1.7, -.75), (0, 1.35)): m.tube([(p[0], p[1], dish(*p)), (0, -.12 if p[1] < 0 else .05, 1.95)], .024, WH, seg=6)
        bx(m, .34, .26, .3, ORG, (0, -.05, 2.02), b=.03); m.grid([[(-.22, -.16, 1.68), (.22, -.16, 1.68), (.22, .08, 1.68), (-.22, .08, 1.68)], [(-.10, -.10, 1.90), (.10, -.10, 1.90), (.10, .0, 1.90), (-.10, .0, 1.90)]], ORG, close_u=True, sub=0, flip=True); m.tube([(0, -.15, 2.05), (0, -.6, 1.5), (0, -1.1, .6), (0, -1.45, -.2)], .03, BRASS, seg=6)
    for s in (-1, 1): bx(m, .14, .5, .5, ORG, (s * .30, 1.05, .22), b=.02); bar(m, (s * .30, .74, .1), (s * .30, .74, -1.0), .10, .10, ORG)
    m.tube([(0, .7, .5), (0, 1.0, .42)], .05, IRON, seg=8); m.sph(.06, mat(0xff2a14, .2, 0, 6, 0), (0, 4.12, -.05), seg=10); m.cyl(.03, .14, IRON, (0, 4.03, -.05), seg=6)
    colbox(m, 1.1, 1.6, 1.2, (0, .8, -.4)); hull(m, [(x, 2.45 + y, dish(x, y) + d) for x in (-2.4, 0, 2.4) for y in (-1.3, 1.3) for d in (-.1, .1)])
    return m.build(ground=None, rays=20)
