"""Wooden freight crate, 1.15 cube on two skids; origin at the base centre. Two layers: planks and trim."""
from build_parts import *
VIEWS = [((1.7, 1.35, 2.3), (0, .56, 0), 40), ((-1.6, 2.2, 1.9), (0, .6, 0), 40)]
C = [tex('planks', c, 1.35) for c in (0xf0dcb8, 0xdcc49c, 0xfae8c8, 0xccb48c)]; CV = [tex('planks', c, 1.35, uv=swap(1.35)) for c in (0xd8bf96, 0xe6cfa8)]; NAIL = mat(0x4a4640, .6, .6)
def make(lod):
    m = Model('crate', None, lod); R = random.Random(5); S = 1.10; t = .022; n = 6; h = S / n; b = 0; be = 0 if lod else .008
    m.box(S - .07, S - .02, S - .07, mat(0x1d150e, 1), (0, .575, 0), b=0)
    for a in range(4):
        with m.at((0, 0, 0), (0, a * math.pi / 2, 0)):
            z = S / 2 - .012
            for i in range(n):
                if a == 1 and i == 3 and not lod: bx(m, .62, h - .012, t, R.choice(C), (-.22, .045 + (i + .5) * h * .985, z), (0, 0, .02), b=b); continue   # snapped board
                bx(m, S - .03, h - .012, t, R.choice(C), (R.uniform(-.004, .004), .045 + (i + .5) * h * .985, z + R.uniform(-.003, .003)), (0, 0, R.uniform(-.006, .006)), b=b)
            for s in (-1, 1): bx(m, .13, S + .02, .03, CV[0], (s * (S / 2 - .045), .585, z + .024), b=be); bx(m, S - .16, .12, .03, C[3], (0, .585 + s * (S / 2 - .06), z + .024), b=be)
            L = math.hypot(S - .16, S - .24)
            if a % 2: bx(m, L - .06, .11, .026, C[1], (0, .585, z + .022), (0, 0, math.atan2(S - .24, S - .16)), b=b)
            if not lod:
                for s in (-1, 1):
                    m.cyl(.008, .006, NAIL, (s * (S / 2 - .045), .585, z + .040), axis='z', seg=5, b=0)
    for x in (-1, 1): # steel corners
        for z in (-1, 1):
            for y in (.10, 1.07): [bx(m, .10, .10, .006, GALV, (x * (S / 2 - .03), y, z * (S / 2 + .029)), b=0), bx(m, .006, .10, .10, GALV, (x * (S / 2 + .029), y, z * (S / 2 - .03)), b=0)]
    for i in range(n): bx(m, S - .02, t, h - .010, R.choice(C), (0, 1.135 + R.uniform(-.002, .002), -S / 2 + (i + .5) * h), (0, R.uniform(-.006, .006), 0), b=b)
    for x in (-1, 1): bx(m, .11, .026, S + .02, tex('planks', 0xd8bf96, 1.35, uv=lambda p, n, c: (p[2] / 1.35, p[0] / 1.35)), (x * .40, 1.158, 0), b=be); bx(m, .12, .07, S + .04, C[3], (x * .38, .035, 0), b=b)
    if not lod:
        INK = mat(0x2c2119, .9)
        for a in (0, math.pi): # stencils: this way up, keep dry
            with m.at((0, 0, .5545), (0, a, 0)) if a == 0 else m.at((0, 0, -.5545), (0, a, 0)):
                for x in (-.30, -.17): quad(m, [(x - .02, .60, 0), (x + .02, .60, 0), (x + .02, .74, 0), (x - .02, .74, 0)], INK); quad(m, [(x - .055, .74, 0), (x + .055, .74, 0), (x + .002, .82, 0), (x - .002, .82, 0)], INK)
                quad(m, [(-.36, .555, 0), (-.11, .555, 0), (-.11, .58, 0), (-.36, .58, 0)], INK); T = [(.20 + .11 * math.cos(q), .72 + .09 * math.sin(q), 0) for q in np.linspace(0, math.pi, 7)]; m.plate([t[:2] for t in T], .002, INK, b=0); quad(m, [(.19, .58, 0), (.21, .58, 0), (.21, .72, 0), (.19, .72, 0)], INK)
        for s in (-1, 1): m.tube([(s * .60, .72, -.13), (s * .63, .66, -.09), (s * .63, .66, .09), (s * .60, .72, .13)], .012, mat(0xb09a70, .95), seg=6, per=2)
    return m.build(rays=32)
