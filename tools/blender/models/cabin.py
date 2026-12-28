"""Cabin of the cable car for eight people, red below and cream above, with its hanger. The rope passes through the origin along z; the floor hangs 4.35 m below it."""
from snow import *
VIEWS = [((4.2, -1.6, 5.4), (0, -2.4, 0), 46), ((-4.6, -4.0, -4.6), (0, -2.6, 0), 44)]
RED = mat(0xa8281c, .28, .2, 0, .5); CREAM = mat(0xe6dcc2, .3, .1, 0, .5); TR = mat(0xb9bcbc, .3, .8); WIN = mat(0x22343c, .05, 0, 0, .4, 'glass')
def make(lod):
    m = Model('cabin', None, lod); W, L, Y0, Y1 = 1.0, 1.35, -4.35, -2.0; n = 3 if lod else 6; seg = 5 if lod else 9
    def ring(w, l, r): return [(sx * (w - r) + r * math.cos(a), sz * (l - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for a in [a0 + i / n * math.pi / 2 for i in range(n + 1)]]
    prof = [(Y0, .82, 1.12, RED), (Y0 + .10, .95, 1.29, RED), (Y0 + .5, 1.0, 1.35, RED), (Y0 + 1.05, 1.0, 1.35, RED), (Y0 + 1.05, 1.005, 1.355, TR), (Y0 + 1.11, 1.005, 1.355, TR), (Y0 + 1.11, 1.0, 1.35, WIN), (Y1 - .32, .955, 1.30, WIN), (Y1 - .32, .97, 1.31, CREAM), (Y1 - .06, .91, 1.24, CREAM), (Y1 + .06, .70, 1.0, CREAM)]
    R = [ring(w, l, .34) for _, w, l, _ in prof]
    for i in range(len(prof) - 1): m.grid([[(x, prof[k][0], z) for x, z in R[k]] for k in (i, i + 1)], prof[i][3], close_u=True, sub=0, flip=True)
    m.plate([(x, z) for x, z in R[-1]], .02, CREAM, (0, Y1 + .06, 0), (math.pi / 2, 0, 0), b=0); m.plate([(x, z) for x, z in R[0]], .04, IRON, (0, Y0, 0), (math.pi / 2, 0, 0), b=0)
    m.box(1.3, .5, 2.0, mat(0x1a1614, .95), (0, Y0 + .70, 0), b=0); m.box(1.2, .30, 1.9, mat(0xffc070, .5, 0, 1.6, 0), (0, Y1 - .20, 0), b=0) # benches, the light inside
    for z in (-.95, -.33, .33, .95): [m.box(.03, .92, .05, TR, (s * .99, Y0 + 1.57, z), (0, 0, s * .045), b=0) for s in (-1, 1)]
    for x in (-.5, 0, .5): [m.box(.05, .92, .03, TR, (x, Y0 + 1.57, s * 1.335), (-s * .045, 0, 0), b=0) for s in (-1, 1)]
    for s in (-1, 1): m.box(.02, .18, 1.5, CREAM, (s * 1.01, Y0 + .78, 0), b=0); m.text('6', .5, CREAM, (0, Y0 + .72, 1.37), (0, 0, 0), t=.02) if s > 0 else m.text('6', .5, CREAM, (0, Y0 + .72, -1.37), (0, math.pi, 0), t=.02); m.box(.05, .06, 2.0, TR, (s * 1.03, Y0 + .30, 0), b=.01)
    cap(m, 1.80, 2.46, .36, (0, Y1 - .04, 0), seed=4, edge=.40, step=.4); icicles(m, (.92, Y1 - .3, -1.1), (.92, Y1 - .3, 1.1), 9, 3, .25)
    m.tube([(0, Y1, 0), (0, Y1 + .5, 0), (.34, Y1 + .95, 0), (.34, -.42, 0), (0, -.10, 0)], .055, GALV, seg=seg); m.box(.16, .24, 1.0, IRON, (0, -.02, 0), b=.02); [m.cyl(.11, .08, GALV, (0, .13, z), axis='x', seg=12) for z in (-.35, .35)]
    return m.build(rays=16, reach=.9, ground=None)
