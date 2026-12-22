"""One 4.5 m length of oil line along z, centred on the origin (ground at y 0). Pipe axis y .55, diameter .32; the flange joint sits at z = +2.25, the saddle at z = 0 reaches down to y -.6. Units repeat every 4.5 m."""
from build_parts import *
VIEWS = [((3.2, 1.6, 4.2), (0, .4, .4), 46), ((1.4, 1.0, 3.2), (0, .5, 2.0), 40)]
RP, AX = .16, .55
def cyluv(p, n, c):
    a = math.atan2(p[1] - AX, p[0]); b = math.atan2(c[1] - AX, c[0]); a += TAU if b - a > math.pi else -TAU if a - b > math.pi else 0; return a / TAU + .2, p[2] / 1.125
PIPE = tex('paintmetal', 0xd2623e, uv=cyluv); FL = pm(0xc05a3c, 1.2); CO = tex('concrete', 0xece4d6, 1.6)
def flange(m, z, t=.04, r=.255, both=True, n=8):
    for s in ((-1, 1) if both else (1,)): m.cyl(r, t, FL, (0, AX, z + s * (t / 2 + .003)), axis='z', seg=12 if m.lod else 6 + n * 2, b=.006 if n > 6 else 0); m.lathe([(.205, 0), (.185, .035), (RP + .004, .06)], FL, (0, AX, z + s * (t + .003)), (0, 0 if s > 0 else math.pi, 0), seg=12 if m.lod else 4 + n * 2, axis='z')
    if not m.lod:
        for q in np.arange(n) * TAU / n + .2: m.cyl(.017, t * 2 + .07, GALV, (.222 * math.cos(q), AX + .222 * math.sin(q), z), axis='z', seg=6, b=0)
def make(lod):
    m = Model('pipeline', None, lod); n = 20
    m.lathe([(RP, -2.25), (RP, -1.1), (RP, 0), (RP, 1.1), (RP, 2.25)], PIPE, (0, AX, 0), seg=n if not lod else 24, axis='z'); flange(m, 2.25)
    if not lod: m.tor(RP, .009, FL, (0, AX, -1.12), (math.pi / 2, 0, 0), seg=20, seg2=4)
    # saddle: tapered block with a cradle, steel strap bolted down over the pipe
    A = [(RP + .012) * math.cos(q) for q in np.linspace(math.pi, TAU, 4 if lod else 7)]; prof = [(-.46, -.6), (.46, -.6), (.46, .0), (.34, .52), (.21, .52)] + [(-x, AX - math.sqrt(max(0, (RP + .012) ** 2 - x * x))) for x in A] + [(-.21, .52), (-.34, .52), (-.46, .0)]
    m.plate(prof, .46, CO, b=0 if lod else .025); S = mat(0x5a5f60, .5, .7)
    k = 6 if lod else 12; arc = [((RP + .012) * math.cos(q), AX + (RP + .012) * math.sin(q)) for q in np.linspace(0, math.pi, k + 1)]; path = [(.30, .532), (RP + .012, .532)] + arc + [(-RP - .012, .532), (-.30, .532)]
    for a, b in zip(path, path[1:]):
        if math.dist(a, b) > .005: bar(m, (*a, 0), (*b, 0), .09, .012, S, (-(b[1] - a[1]), b[0] - a[0], 0))
    for x in (-.255, .255): m.cyl(.024, .035, GALV, (x, .555, 0), seg=6, b=0); m.cyl(.011, .08, GALV, (x, .57, 0), seg=6, b=0)
    colbox(m, .5, 1.36, 4.5, (0, .04, 0)); return m.build(rays=30)
