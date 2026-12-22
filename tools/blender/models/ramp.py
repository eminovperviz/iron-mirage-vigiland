"""Timber jump ramp: 6 wide, 9 long (z -4.5 .. 4.5), rises to 2.6 at +z. Deck surface is the plain slope from (y 0, z -4.5) to (y 2.6, z 4.5)."""
from build_parts import *
VIEWS = [((8, 2.2, 8.5), (0, 1.1, .6), 48), ((-7, 1.8, -8), (0, .8, 0), 50), ((4.6, 1.5, 7.6), (.6, 1.2, 3.4), 56)]
W, L, H = 6., 9., 2.6; SL = math.atan2(H, L); LEN = math.hypot(H, L); Y = lambda z: (z + L / 2) / L * H
C = [tex('planks', c, 2.0) for c in (0xecd8b6, 0xd6c09c, 0xf4e2c4, 0xc4ae8a)]; BM = tex('planks', 0xb8a07c, 1.8); BMV = tex('planks', 0xb8a07c, 1.8, uv=swap(1.8)); YEL_ = pm(0xe8b840, 1.8); IR = mat(0x5a5f60, .55, .6)
def make(lod):
    m = Model('ramp', None, lod); R = random.Random(11); n = 18 if lod else 34; b = 0 if lod else .010; d = LEN / n; th = .07
    with m.at((0, 0, -L / 2), (-SL, 0, 0)): # frame along the slope: z' runs up it, y' = 0 is the driving surface
        for i in range(n):
            e0, e1 = R.uniform(0, .12), R.uniform(0, .12); bx(m, W - e0 - e1, th, d - (.012 if not lod else .0), R.choice(C), ((e0 - e1) / 2, -th / 2 - R.uniform(0, .006), (i + .5) * d), (R.uniform(-.006, .006), R.uniform(-.003, .003), 0), b=b)
        for x in (-2.55, -1.3, 0, 1.3, 2.55): bx(m, .14, .24, LEN - .9, BM, (x, -th - .12, .45 + LEN / 2 - .06), b=b * 1.4)
        for x in (-1.45, 1.45): # steel wheel tracks, one plate curled up a little at a joint
            for j in range(4): bx(m, 1.05, .012, LEN / 4 - .03, tex('rustmetal', 0xf0dccc, 1.8), (x + R.uniform(-.02, .02), .006, (j + .5) * LEN / 4), (0, R.uniform(-.006, .006), 0), b=0); [boltrow(m, (x + s * .46, .013, j * LEN / 4 + .2), (x + s * .46, .013, (j + 1) * LEN / 4 - .2), 4, .02, GALV, 'y') for s in (-1, 1)] if not lod else None
        for s in (-1, 1): bx(m, .12, .14, LEN - .2, YEL_, (s * (W / 2 - .06), .05, LEN / 2 + .05), b=b * 1.5)
        for j in range(4): z = LEN - .35 - .22 * j; k = .9 - j * .2; [bx(m, .75, .006, .10, mat(0xe0b52c, .7), (s * (.38 + 0), .010, z - .0), (0, s * .5, 0), b=0) for s in (-1, 1)] if j < 3 else None
    bx(m, W, .20, .06, YEL_, (0, H - .10, L / 2 + .03), b=.012); [bx(m, .5, .19, .008, mat(0x1c1c1a, .7), (-2.5 + i * 1.0, H - .10, L / 2 + .063), (0, 0, 0), b=0) for i in range(6)]
    # trestles: sill, posts, cap, cross braces; blocks under the sills
    for z in (4.32, 2.6, .9, -.8, -2.3):
        top = Y(z) - .33; bx(m, W - .1, .14, .20, BM, (0, .07, z), b=b * 1.4)
        if top < .35: continue
        bx(m, W - .1, .16, .18, BM, (0, top - .08, z), b=b * 1.4); xs = (-2.8, -1.4, 0, 1.4, 2.8)
        for x in xs: bx(m, .18, top - .30, .18, BMV, (x, .14 + (top - .30) / 2, z), b=b * 1.4)
        if top > .8:
            for a, c in ((-2.8, 0), (2.8, 0)) if z != 4.32 else ((-2.8, -1.4), (0, 1.4), (2.8, 1.4), (0, -1.4)): bar(m, (a, .24, z + .115), (c, top - .10, z + .115), .035, .15, BM, (0, 0, 1))
    for s in (-1, 1): # side girts and a skirt of odd boards with gaps
        for a, c in ((4.32, 2.6), (2.6, .9), (.9, -.8)): bar(m, (s * 2.92, .25, c), (s * 2.92, Y(a) - .5, a), .15, .035, BM, (0, 1, 0))
        for i in range(8): z = 4.2 - i * .93; h = Y(z) - .13; (bx(m, .035, h, .26, BMV, (s * 2.96, h / 2 + .03, z + R.uniform(-.1, .1)), (R.uniform(-.03, .03), 0, 0), b=b) if h > .25 and i not in (2, 5) else None)
    # approach lip, tyres and sandbags as buffers
    m.box(W - .2, .02, .5, tex('rustmetal', 0xf0dccc, 1.8), (0, .012, -L / 2 - .02), (-.05, 0, 0), b=0)
    for x in (-2.3, 2.3): tyre(m, .42, .24, 0, 14, p=(x, .45, L / 2 + .15), rot=(math.pi / 2 - .1, 0, 0), seg=18) if not lod else None
    for i, (x, y) in enumerate(((-.75, 0), (0, 0), (.75, 0), (-.36, .20), (.38, .20))): bx(m, .70, .21, .38, mat(0xb8a27c, .95, 0, 0, 1.2), (x, .105 + y, L / 2 + .24), (0, R.uniform(-.1, .1), 0), b=.08, seg=1 if lod else 3)
    for s in (-1, 1): m.box(.05, .9, .05, WOOD, (s * 3.05, .45, -L / 2 + .1), b=0); sign(m, 'stripes', .2, .62, (s * 3.05, .62, -L / 2 + .07), (0, math.pi, 0), box=.01, lip=0, back=False)
    hull(m, [(x, y, z) for x in (-W / 2, W / 2) for y, z in ((0, -L / 2), (0, L / 2 + .06), (H, L / 2), (H, L / 2 + .06))]); return m.build(rays=26)
