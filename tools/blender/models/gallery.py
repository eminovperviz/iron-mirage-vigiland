"""Avalanche gallery over the road, 24 m long (z), 10 m wide: closed against the slope at -x, columns on the open side at +x, a sloping roof under a metre and a half of snow. The drive-through is 7.4 m wide and 4.6 m high. Origin on the road in the middle."""
from snow import *
VIEWS = [((17, 5, 21), (0, 3, 0), 46), ((8, 2.2, 21), (0, 2.6, 0), 50), ((1.5, 1.7, 10), (0, 2.6, -8), 60)]
L, X0, X1, H0, H1 = 24., -4.4, 4.4, 7.0, 5.0
def make(lod):
    m = Model('gallery', None, lod); hl = L / 2; y = lambda x: lerp(H0, H1, (x - X0) / (X1 - X0)); C2 = tex('concrete', 0xbcc2c6, 3.2)
    m.box(.7, H0, L, CONC, (X0, H0 / 2, 0), b=.04); m.box(1.0, .7, L, CONC, (X1, .35, 0), b=.05); m.box(.75, .75, L, CONC, (X1, H1 - .35, 0), b=.05)
    n = 6
    for i in range(n + 1): z = -hl + .45 + (L - .9) * i / n; m.box(.6, H1 - .7, .8, CONC, (X1, (H1 - .7) / 2 + .35, z), b=.05); m.plate([(X0 + .3, H0 - .5), (X0 + .3, H0 - 1.9), (X0 + 1.8, y(X0 + 1.8) - .95), (X1 - .3, H1 - .85), (X1 - .3, y(X1 - .3) - .3)], .5, C2, (0, 0, z), b=.03)
    m.plate([(X0 - .8, y(X0 - .8)), (X1 + .8, y(X1 + .8)), (X1 + .8, y(X1 + .8) - .45), (X0 - .8, y(X0 - .8) - .45)], L + .6, CONC, (0, 0, 0), b=.05)
    for i in range(n): z = -hl + .45 + (L - .9) * (i + .5) / n; m.box(.28, .14, 1.3, LAMP if i != 2 else mat(0x5a5e60, .4), (-1.4, y(-1.4) - .62, z), b=.02); m.box(.4, .06, 1.5, GALV, (-1.4, y(-1.4) - .52, z), b=0)
    for s in (-1, 1): # striped edges at both mouths, a height sign
        for i in range(8): m.box(.72, .5, .06, mat(0xe0b030 if i % 2 else 0x17181a, .6), (X1, .6 + i * .5, s * (hl - .01)), b=0) if .6 + i * .5 < H1 - .8 else None
        m.box(1.5, .75, .06, mat(0xe8e4d8, .5), (-.2, y(-.2) - .85, s * (hl + .28)), b=.02); m.text('4.5 m', .42, mat(0x18191a, .5), (-.2, y(-.2) - .86, s * (hl + .32)), (0, 0 if s > 0 else math.pi, 0), t=.02)
    a = math.atan2(H0 - H1, X1 - X0); w = (X1 - X0 + 2.0) / math.cos(a)
    with m.at((0, y(0), 0), (0, 0, -a)): cap(m, w, L + .9, 1.15, (0, -.02, 0), seed=6, step=1.1, edge=.8, wave=.45, droop=.2)
    m.grid([[(X0 - 1.0 - v * 5.0, lerp(H0 + .9, -.3, max(0, v) ** .8) + .5 * mnoise.noise(Vector((u * 6, v * 3, 0))), (u - .5) * (L + 3)) for u in np.linspace(0, 1, 9 if lod else 19)] for v in (-.12, .06, .22, .42, .62, .82, 1)], SNOW, sub=0, flip=False) # the slope runs over it
    icicles(m, (X1 + .8, H1 - .6, -hl), (X1 + .8, H1 - .6, hl), 60, 3, 1.1); [icicles(m, (X0 + 1, y(0) - .35, s * (hl + .3)), (X1, H1 - .4, s * (hl + .3)), 14, 7 + s, .7) for s in (-1, 1)]
    for i in range(5): lump(m, (X1 + .9 + (i % 2) * .4, -.1, -10 + i * 5), (1.3, .75 + .3 * (i % 3 == 0), 2.6), 30 + i)
    colbox(m, .7, H0, L, (X0, H0 / 2, 0)); colbox(m, 1.0, .7, L, (X1, .35, 0)); [colbox(m, .7, H1, .8, (X1, H1 / 2, -hl + .45 + (L - .9) * i / n)) for i in range(n + 1)]; hull(m, [(x, yy, z) for z in (-hl - .4, hl + .4) for x, yy in ((X0 - .8, y(X0 - .8) - .5), (X1 + .8, y(X1 + .8) - .5), (X1 + .8, y(X1 + .8) + .7), (X0 - .8, y(X0 - .8) + .9))])
    hull(m, [(x, yy, z) for z in (-hl - .8, hl + .8) for x, yy in ((X0 - .4, 0), (X0 - .4, H0 + .6), (X0 - 6, 0))])
    return m.build(rays=16, reach=2.4)
