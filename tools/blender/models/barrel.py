"""Steel drum, .6 across, .95 high; origin at the base centre. Two layers: painted steel and trim."""
from build_parts import *
VIEWS = [((1.1, .95, 1.6), (0, .46, 0), 40), ((-.9, 1.7, 1.1), (0, .6, 0), 40)]
def cyluv(p, n, c):
    a = math.atan2(p[0], p[2]); b = math.atan2(c[0], c[2]); a += TAU if b - a > math.pi else -TAU if a - b > math.pi else 0; return (p[0] / 1.2, p[2] / 1.2) if abs(n[1]) > .9 else (a / TAU * 2 + .13, p[1] / .95 + .4)   # two repeats round the drum
C = tex('paintmetal', 0xd8492f, uv=cyluv); Y = tex('paintmetal', 0xf0cc62, uv=cyluv); RS = C
def make(lod):
    m = Model('barrel', None, lod); n = 24 if lod else 32
    # dents: two soft hollows pushed into the wall
    D = [(.9, .20, .32, .13, .035), (3.8, .72, .4, .12, .03)]
    def r(a, y, q): return q - sum(d * math.exp(-(((a - A + math.pi) % TAU - math.pi) / w) ** 2 - ((y - Y0) / h) ** 2) for A, Y0, w, h, d in D)
    P = [(.292, .045), (.300, .005), (.309, .0), (.312, .012), (.311, .03), (.298, .048), (.297, .12), (.296, .20), (.296, .285), (.313, .308), (.314, .325), (.296, .348), (.296, .40), (.296, .50), (.296, .60), (.313, .623), (.314, .640), (.296, .663), (.296, .74), (.297, .82), (.298, .902), (.311, .920), (.312, .938), (.309, .950), (.300, .945), (.292, .905)]
    if lod: P = [P[i] for i in (2, 4, 6, 8, 10, 11, 14, 16, 17, 20, 22, 23, 25)]
    def strip(ps, mt):
        bm = bmesh.new(); V = [[bm.verts.new((math.sin(a) * r(a, y, q), y, math.cos(a) * r(a, y, q))) for a in np.arange(n) * TAU / n] for q, y in ps]
        for A, B in zip(V, V[1:]):
            for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
        m.add(bm, mt)
    ys = [q[1] for q in P]; a, b = next(i for i, y in enumerate(ys) if y > .345), next(i for i, y in enumerate(ys) if y > .595); strip(P[: a + 1], C); strip(P[a: b + 1], Y); strip(P[b:], C)
    m.lathe([(.293, .908), (.16, .912), (.001, .912)], C, seg=n); m.lathe([(.001, .04), (.293, .045)], RS, seg=n)
    m.lathe([(.042, .912), (.042, .928), (.034, .932), (.034, .922), (.001, .922)], GALV, (.17, 0, .06), seg=14); m.lathe([(.022, .912), (.022, .926), (.001, .928)], GALV, (-.18, 0, -.07), seg=10)
    if not lod: m.box(.05, .008, .012, GALV, (.17, .930, .06), b=0); m.lathe([(.262, .911), (.27, .918), (.28, .911)], C, seg=n); m.box(.012, .25, .003, C, (math.sin(2.4) * .297, .47, math.cos(2.4) * .297), (0, 2.4, 0), b=0); m.box(.012, .22, .003, C, (math.sin(2.4) * .298, .17, math.cos(2.4) * .298), (0, 2.4, 0), b=0); m.box(.012, .23, .003, C, (math.sin(2.4) * .298, .78, math.cos(2.4) * .298), (0, 2.4, 0), b=0)
    for a in (0, math.pi): # flammable diamond, bent to the drum
        s = .085; F = lambda q: (lambda u, v: (math.sin(a + (u + v - 1) * q * s / .3) * .2995, .474 + (v - u) * q * s, math.cos(a + (u + v - 1) * q * s / .3) * .2995 + 0)); 
        for q, c, o in ((1.18, 0x1c1a18, 0), (1.06, 0xc8402a, .0012)):
            f = F(q); sheet(m, lambda u, v: (lambda p: (p[0] * (1 + o * 4), p[1], p[2] * (1 + o * 4)))(f(u, v)), 2 if lod else 4, 2 if lod else 4, mat(c, .55, .1, 0, 1), None, 0)
    return m.build(rays=32)
