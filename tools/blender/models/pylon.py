"""Pylon of the cable car: a riveted lattice mast, 21 m high, with a cross arm for two ropes (x = +-2.9, y = 20.35), wheels under them, a ladder and a maintenance deck. The ropes run along z. Origin on the ground in the middle."""
from snow import *
VIEWS = [((14, 6, 22), (0, 10.5, 0), 52), ((6, 21.5, 8), (0, 19.6, 0), 48)]
H, B0, B1, ARM = 19.2, 1.75, .55, 2.9
RED = pm(0xb03a28, 2.4); WHITE = pm(0xd9d6cc, 2.4); GREY = pm(0x7d868a, 2.4)
def make(lod):
    m = Model('pylon', None, lod); n = 8; Y = [.9 + (H - .9) * (1 - (1 - i / n) ** 1.12) for i in range(n + 1)]; w = lambda y: lerp(B0, B1, (y - .9) / (H - .9))
    for x in (-1, 1):
        for z in (-1, 1): m.box(1.0, 1.3, 1.0, CONC, (x * B0, .45, z * B0), b=.05, taper=(.8, .8)); cap(m, .8, .8, .16, (x * B0, 1.09, z * B0), seed=x + z * 3, edge=.2, step=.4)
    for i in range(n):
        a, b = Y[i], Y[i + 1]; c = RED if i % 2 else WHITE; A, D = w(a), w(b)
        for x in (-1, 1):
            for z in (-1, 1): angle(m, (x * A, a, z * A), (x * D, b, z * D), .15, c, .02, up=(-x, 0, -z)) if not lod else bar(m, (x * A, a, z * A), (x * D, b, z * D), .12, .12, c)
        for k in range(4): # rungs and crossed braces of the four sides
            t = lambda s, q, y: (s * q, y, q) if k == 0 else (q, y, -s * q) if k == 1 else (-s * q, y, -q) if k == 2 else (-q, y, s * q)
            bar(m, t(-1, D, b), t(1, D, b), .07, .07, c); bar(m, t(-1, A, a), t(1, D, b), .055, .055, c)
            if not lod or i < 3: bar(m, t(1, A, a), t(-1, D, b), .055, .055, c)
    y = H + .15; m.box(2 * ARM + 1.3, .42, .36, GREY, (0, y + .35, .32), b=.02); m.box(2 * ARM + 1.3, .42, .36, GREY, (0, y + .35, -.32), b=.02); m.box(1.5, .3, 1.5, GREY, (0, y, 0), b=.02)
    for s in m.sides():
        bar(m, (.5, y - 2.2, 0), (ARM - .3, y + .2, 0), .16, .16, GREY); m.box(.20, .34, 3.6, GREY, (ARM, y + .72, 0), b=.02)
        for z in np.linspace(-1.55, 1.55, 6): m.cyl(.19, .10, IRON, (ARM, y + .98, z), axis='x', seg=14); m.cyl(.13, .14, mat(0x9aa0a2, .4, .8), (ARM, y + .98, z), axis='x', seg=10) if not lod else None
        cap(m, .22, 3.5, .12, (ARM, y + .88, 0), seed=3, edge=.1, step=.6); cap(m, 1.9, .9, .16, (1.75, y + .55, 0), seed=5, edge=.15, step=.5); icicles(m, (.6, y + .15, .45), (ARM + .6, y + .15, .45), 12, 4, .5)
        m.box(.28, .28, .28, mat(0xd01208, .2, 0, 4, 0), (ARM + .55, y + .72, 0), b=.04) # red light at the end of the arm
    P = [(-1.2, y + .57, 1.05), (1.2, y + .57, 1.05), (1.2, y + .57, -1.05), (-1.2, y + .57, -1.05)]; railing(m, P, 1.0, 1.2, GALV, .02, closed=True, kick=False); m.box(2.4, .05, 2.1, mat(0x4a5052, .6, .5), (0, y + .56, 0), b=0)
    if not lod: # the ladder leans with the mast
        for q in (-.2, .2): m.tube([(q, 1.0, B0 + .22), (q, H, B1 + .22)], .022, GALV, seg=5, straight=True)
        for i in range(48): t = (i + .5) / 48; m.box(.4, .025, .025, GALV, (0, lerp(1.0, H, t), lerp(B0, B1, t) + .22), b=0)
        m.box(.5, .7, .04, mat(0xe0b23a, .5), (.55, 2.3, B0 + .06), (-.06, 0, 0), b=.01)
    cap(m, 4.6, 4.6, .5, (0, -.12, 0), seed=9, edge=1.4, step=.8)
    hull(m, [(x * k, y0, z * k) for y0, k in ((0, B0 + .4), (4.0, w(4) + .1)) for x in (-1, 1) for z in (-1, 1)]); hull(m, [(x * k, y0, z * k) for y0, k in ((4.0, w(4)), (H, B1)) for x in (-1, 1) for z in (-1, 1)]); colbox(m, 2 * ARM + 1.2, .8, 1.2, (0, y + .5, 0))
    return m.build(rays=16, reach=1.2)
