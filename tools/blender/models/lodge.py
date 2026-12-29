"""Rescue lodge: a log house on a stone foot, 11 x 13 m, 9 m to the ridge, under half a metre of snow. Origin on the ground in the middle, door and balcony at +z, chimney on the +x side. Light in every window."""
from snow import *
VIEWS = [((17, 5, 23), (0, 4.2, 0), 46), ((-18, 7.5, -20), (0, 4, 0), 46)]
W, D, BASE, F1, EAVE, RIDGE = 11., 13., .9, 3.75, 5.9, 9.2; HW, HD = W / 2, D / 2; OV, OF = 1.35, 2.3 # how far the roof stands out at the sides and in front
RED = 0x8c2a20
def walls(m):
    r = .17; n = round((F1 - BASE) / (2 * r * .93)); st = (F1 - BASE) / n; door = (-.65, .65); wins = [(-3.2, 1.0), (3.2, 1.0)] # x, half width of the openings in front
    for i in range(n): # the logs cross at the corners, every other one stands out
        y = BASE + (i + .5) * st; e = .42 if i % 2 else .18; c = i * 7 % 3
        inwin = BASE + .85 < y < BASE + 2.25
        for s in (-1, 1):
            z = s * HD
            if s > 0:
                cuts = [door if y < BASE + 2.2 else None] + ([(a - b, a + b) for a, b in wins] if inwin else []); cuts = sorted(c_ for c_ in cuts if c_); x = -HW - e
                for a, b in cuts + [(HW + e, 0)]: log(m, (x, y, z), (a, y, z), r, c, ends=True); x = b
            else: log(m, (-HW - e, y, z), (HW + e, y, z), r, c)
            for a, b in ([(-HD - .6 + e, -3.2), (-1.4, 1.4), (3.2, HD + .6 - e)] if inwin else [(-HD - .6 + e, HD + .6 - e)]): log(m, (s * HW, y + st / 2, a), (s * HW, y + st / 2, b), r, c + 1)
    for s in (-1, 1): bx(m, W - .1, F1 - BASE, .1, mat(0x2a1c12, .95), (0, (F1 + BASE) / 2, s * (HD - .1)), b=0); bx(m, .1, F1 - BASE, D - .1, mat(0x2a1c12, .95), (s * (HW - .1), (F1 + BASE) / 2, 0), b=0)
    # upper floor: boards that stand upright, a gable at each end
    B = tex('planks', 0xb98254, 1.7, uv=swap(1.7)); B2 = tex('planks', 0x966844, 1.7, uv=swap(1.7))
    for s in (-1, 1):
        P = [(-HW + .1, F1), (HW - .1, F1), (HW - .1, EAVE), (0, RIDGE - .12), (-HW + .1, EAVE)]; m.plate(P, .2, B, (0, 0, s * (HD - .05)), b=0)
        if not m.lod:
            for i in range(-13, 14): x = i * .4; h = EAVE + (RIDGE - .3 - EAVE) * (1 - abs(x) / HW); m.box(.05, h - F1, .03, B2, (x, (F1 + h) / 2, s * (HD + .07)), b=0)
        bx(m, .16, EAVE - F1, D - .2, B, (s * (HW - .08), (F1 + EAVE) / 2, 0), b=0); bar(m, (-HW - .2, F1 + .02, s * (HD + .05)), (HW + .2, F1 + .02, s * (HD + .05)), .26, .24, tex('planks', 0x8a5c38, 1.6))
def foot(m):
    m.box(W + .5, BASE, D + .5, STONE, (0, BASE / 2, 0), b=.06)
    R = random.Random(4)
    if not m.lod:
        for i in range(46): # single stones stand out of the wall
            s = R.choice((-1, 1)); a = R.uniform(-.48, .48); q = (.35 * R.uniform(.7, 1.5), .22 * R.uniform(.7, 1.3), .10)
            if R.random() < .5: m.box(q[0], q[1], q[2], STONE, (a * W, R.uniform(.15, .75), s * (HD + .27)), (0, 0, R.uniform(-.1, .1)), b=.03, seg=1)
            else: m.box(q[2], q[1], q[0], STONE, (s * (HW + .27), R.uniform(.15, .75), a * D), (R.uniform(-.1, .1), 0, 0), b=.03, seg=1)
    for s in (-1, 1): # drifts against the walls
        m.grid([[(s * (HW + .1 + 2.3 * v), max(-.1, 1.5 * (1 - v) ** 1.8 * (.7 + .5 * mnoise.noise(Vector((u * 5, s * 3, 0)))) * min(1, 6 * min(u, 1 - u) + .15)), (u - .5) * (D + 2.4)) for u in np.linspace(0, 1, 7 if m.lod else 15)] for v in (0, .12, .3, .55, .8, 1)], SNOW, sub=0, flip=s > 0)
    m.grid([[((u - .5) * (W + 2.2), max(-.1, 1.7 * (1 - v) ** 1.8 * (.7 + .5 * mnoise.noise(Vector((u * 5, 9, 0)))) * min(1, 6 * min(u, 1 - u) + .15)), -(HD + .1 + 2.6 * v)) for u in np.linspace(0, 1, 7 if m.lod else 15)] for v in (0, .12, .3, .55, .8, 1)], SNOW, sub=0, flip=False)
def roof(m):
    a = math.atan2(RIDGE - EAVE, HW); L = (HW + OV) / math.cos(a); z0, z1 = -HD - 1.2, HD + OF; mid, dz = (z0 + z1) / 2, z1 - z0; T = tex('planks', 0x6e4a30, 1.7); y = lambda x: RIDGE - math.tan(a) * abs(x)
    for s in (-1, 1):
        with m.at((s * (HW + OV) / 2, y((HW + OV) / 2) + .06, mid), (0, 0, -s * a)):
            m.box(L, .14, dz, T, b=0); cap(m, L + .30, dz + .26, .62, (s * .12, .07, 0), seed=3 + s, step=.9, edge=.42, wave=.30, droop=.10)
        e = (s * (HW + OV + .10), y(HW + OV) - .03); icicles(m, (*e, z0 + .1), (*e, z1 - .1), 34, 11 + s, .75)
        for z in ((z1 - .04, z0 + .04)): bar(m, (0, RIDGE + .02, z), (s * (HW + OV), y(HW + OV) + .02, z), .10, .30, tex('planks', 0xa87044, 1.7)) # barge boards
        for z in np.arange(z0 + .5, z1, 1.45): bar(m, (s * (HW - .2), y(HW - .2) - .10, z), (s * (HW + OV - .1), y(HW + OV - .1) - .10, z), .12, .16, T) if not m.lod else None
        for x in (HW * .5, HW): bar(m, (s * x, y(x) - .16, HD), (s * x, y(x) - .16, z1 - .15), .20, .24, T) # beams that carry the roof in front
    with m.at((0, RIDGE + .02, mid)): cap(m, 1.7, dz + .30, .52, (0, .10, 0), seed=8, step=.9, edge=.7, wave=.25, droop=.35)
    bar(m, (0, RIDGE - .2, HD), (0, RIDGE - .2, z1 - .15), .22, .26, T)
def chimney(m):
    m.box(1.3, 9.9, 1.1, STONE, (HW + .35, 4.95, -2.2), b=.05); m.box(1.55, .22, 1.35, CONC, (HW + .35, 9.95, -2.2), b=.03); m.box(.55, .35, .5, mat(0x5a3a2c, .9), (HW + .35, 10.2, -2.2), b=.02); cap(m, 1.5, 1.3, .30, (HW + .35, 10.06, -2.2), seed=2, edge=.35, step=.4); m.cyl(.16, .5, mat(0x181818, .9), (HW + .35, 10.45, -2.2), seg=12)
def front(m):
    z = HD + .17; o = mat(0x3c2416, .75)
    for x in (-3.2, 3.2): lit(m, x, BASE + .85, 2.0, 1.45, z, cols=3, shut=RED, seed=int(x))
    # the door, a lamp above it, steps
    with m.at((0, BASE, z)):
        bx(m, 1.3, 2.2, .10, o, (0, 1.1, -.02)); bx(m, 1.06, 2.0, .08, tex('planks', 0x7a3c28, 1.4, uv=swap(1.4)), (0, 1.02, .04)); quad(m, [(-.28, 1.25, .085), (.28, 1.25, .085), (.28, 1.72, .085), (-.28, 1.72, .085)], LITW); m.cyl(.03, .10, BRASS, (.40, .95, .12), axis='z', seg=8); bulkhead(m, (0, 2.42, .06), s=1.3)
    for i in range(4): bx(m, 2.4, .24, .42, CONC, (0, BASE - .12 - i * .225, HD + 1.95 + i * .40), b=.02)
    bx(m, W - .2, .16, 1.75, tex('planks', 0x9a7a58, 1.5), (0, BASE - .08, HD + 1.05), b=.02); [m.box(.3, BASE - .1, .3, STONE, (x, (BASE - .1) / 2, HD + 1.7), b=.03) for x in (-5, -2.4, 2.4, 5)]
    for s in (-1, 1): cap(m, 3.0, 1.0, .22, (s * 3.8, BASE, HD + 1.35), seed=5 + s, edge=.35)
    # balcony on posts, with a cut-out railing
    yb = F1 + .12; zb = HD + 1.95
    for x in (-5.1, -1.75, 1.75, 5.1): bar(m, (x, BASE, zb - .1), (x, yb, zb - .1), .20, .20, tex('planks', 0x8a5c38, 1.6), up=(0, 0, 1)); [bar(m, (x, yb - .75, zb - .1), (x + s * .6, yb - .1, zb - .1), .12, .12, tex('planks', 0x8a5c38, 1.6), up=(0, 0, 1)) for s in (-1, 1) if abs(x + s * .6) < 5.2] if not m.lod else None
    bx(m, W + .1, .14, 2.0, tex('planks', 0x9a7a58, 1.5), (0, yb, HD + 1.0), b=.02); T = tex('planks', 0xa87044, 1.5)
    for a, b in (((-5.4, zb), (5.4, zb)), ((-5.4, HD), (-5.4, zb)), ((5.4, HD), (5.4, zb))): # rails and boards
        A, B = Vector((a[0], yb + 1.0, a[1])), Vector((b[0], yb + 1.0, b[1])); bar(m, A, B, .14, .10, T); bar(m, A - Vector((0, .82, 0)), B - Vector((0, .82, 0)), .08, .10, T); n = round((B - A).length / .30)
        if m.lod: bar(m, A - Vector((0, .42, 0)), B - Vector((0, .42, 0)), .04, .62, T); continue
        for i in range(n): p = A.lerp(B, (i + .5) / n) - Vector((0, .42, 0)); m.box(.19 if abs(A.x - B.x) > .1 else .035, .70, .035 if abs(A.x - B.x) > .1 else .19, T, p, b=0)
    cap(m, 10.9, .24, .16, (0, yb + 1.05, zb), seed=4, edge=.12, step=.6); [cap(m, .24, 1.7, .15, (s * 5.4, yb + 1.05, HD + 1.0), seed=6 + s, edge=.12, step=.5) for s in (-1, 1)]
    icicles(m, (-5.4, yb - .06, zb + .02), (5.4, yb - .06, zb + .02), 26, 5, .5)
    # upstairs: a glazed door between two windows, one more under the ridge
    zz = HD + .10; lit(m, 0, yb + .1, 1.7, 2.0, zz, cols=2, rows=3, sill=False, seed=3)
    for x in (-3.1, 3.1): lit(m, x, yb + .75, 1.3, 1.2, zz, shut=RED, seed=int(x) + 9)
    lit(m, 0, 7.0, .95, .85, zz, seed=20)
    m.box(3.9, .56, .08, mat(0x20496a, .6), (0, 6.52, HD + .16), b=.01); m.box(4.0, .66, .05, mat(0xe8e2d2, .6), (0, 6.52, HD + .13), b=.01); m.text('MOUNTAIN RESCUE', .36, mat(0xf4efe2, .5), (0, 6.51, HD + .21), t=.02, w=3.6)
def sides(m):
    for s in m.sides():
        with m.at((HW + .17, 0, 0), (0, math.pi / 2, 0)):
            for z in (-2.3, 2.3): lit(m, z, BASE + .85, 1.7, 1.45, 0, shut=RED, seed=int(z) + 30) if s < 0 or z < 0 else lit(m, z, BASE + .85, 1.7, 1.45, 0, seed=33, on=False)
            for z in (-3.6, 0, 3.6): lit(m, z, F1 + .75, 1.2, 1.05, -.12, seed=int(z) + 40, on=z != 0)
    with m.at((0, 0, -HD - .10), (0, math.pi, 0)): [lit(m, x, F1 + 1.0, 1.4, 1.2, 0, seed=50 + int(x), on=x > 0) for x in (-2.6, 2.6)]
def yard(m):
    R = random.Random(9); # firewood under the balcony, skis and a rescue sledge against the wall
    for j in range(5):
        for i in range(12 - j): log(m, (-5.25 + i * .21 + j * .1, BASE + .10 + j * .18, HD + .45), (-5.25 + i * .21 + j * .1, BASE + .10 + j * .18, HD + .95), .095 * R.uniform(.85, 1.1), i, seg=6) if not m.lod else None
    if m.lod: m.box(2.5, .9, .5, WOOD, (-4.1, BASE + .45, HD + .7), b=0)
    for i, c in enumerate((0xc8442c, 0xe0b040, 0x2f6a8a)):
        for q in (0, .11): m.box(.085, 1.95, .025, mat(c, .35), (.95 + i * .30 + q, BASE + 1.0, HD + .36), (-.10, 0, .04 * (i - 1)), b=0)
    bx(m, .6, .10, 1.9, mat(0xd06a28, .5), (4.95, BASE + .85, HD + .46), (math.pi / 2 - .12, 0, 0), b=.03)
def make(lod):
    m = Model('lodge', None, lod); foot(m); walls(m); front(m); sides(m); roof(m); chimney(m); yard(m)
    colbox(m, W + .5, F1, D + .5, (0, F1 / 2, 0)); hull(m, [(x, y, z) for z in (-HD - 1.3, HD + OF + .1) for x, y in ((-HW - OV, EAVE - 1.0), (HW + OV, EAVE - 1.0), (HW + OV, EAVE - .3), (0, RIDGE + .5), (-HW - OV, EAVE - .3))]); colbox(m, W, F1 + 1.2 - BASE, .25, (0, (F1 + 1.2 + BASE) / 2 + 1.3, HD + 1.95)); colbox(m, W, .3, 2, (0, F1 + .1, HD + 1)); hull(m, [(x, y, z) for x in (-HW, HW) for y, z in ((0, HD), (BASE, HD), (BASE, HD + 1.95), (0, HD + 3.4))]); colbox(m, 1.3, 9.9, 1.1, (HW + .35, 4.95, -2.2)); [colbox(m, .25, F1, .25, (x, F1 / 2, HD + 1.85)) for x in (-5.1, -1.75, 1.75, 5.1)]
    return m.build(rays=20, reach=2.2)
