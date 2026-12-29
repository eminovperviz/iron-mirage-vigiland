"""Shared parts of the winter models: snow that lies on things, icicles, logs, lit windows."""
from build_parts import *
SNOW = mat(0xe9eff5, .85, 0, 0, .1); ICY = mat(0xb4d6e2, .10, 0, 0, .1); ICICLE = mat(0xc6e2ec, .08, 0, 0, .05)
PINE = (0xd8a470, 0xc6925f, 0xe6b480); OLD = (0xb9b0a2, 0xa39a8c, 0xc8c0b2)   # fresh and weathered timber: tints of the wood picture
LITW = mat(0xffb860, .5, 0, 3.4, 0); LITD = mat(0xf08a34, .5, 0, 2.2, 0); STONE = tex('rock', 0xb4bcc6, 2.6, G=.6); CONC = tex('concrete', 0xd6dadd, 3.2)

def hump(a, n, e): # places from 0 to 1, close together at both ends
    q = [0, e * .10, e * .32, e] if n else [0, e * .35, e]; k = max(1, round((1 - 2 * e) / a)); return q + [e + (1 - 2 * e) * i / k for i in range(1, k)] + [1 - x for x in q[::-1]]
def cap(m, w, d, t, p=(0, 0, 0), r=(0, 0, 0), seed=1, step=.7, edge=.3, wave=.35, droop=0.):
    """A layer of snow w x d (x, z), t thick, with round edges, lying on the plane y = 0 of p."""
    R = Vector((seed * 3.7, seed * 1.9, 0)); L = m.lod; e = edge * (1 if t > .12 else .6); U, V = hump(step / w * (2 if L else 1), not L, min(.45, e / w)), hump(step / d * (2 if L else 1), not L, min(.45, e / d))
    def f(u, v):
        x, z = (u - .5) * w, (v - .5) * d; k = lambda q, s: (1 - (1 - clamp(min(q, 1 - q) * s / e)) ** 2.4) ** .5; a = min(k(u, w), k(v, d)); n = mnoise.noise(Vector((x * .9, z * .9, 0)) + R) + .5 * mnoise.noise(Vector((x * 2.1, z * 2.1, 5)) + R)
        return (x * (1 + .02 * math.sin(z * 3.1)), t * a * (1 + wave * n) - .02 - droop * (1 - a), z)
    m.grid([[f(u, v) for u in U] for v in V], SNOW, sub=0, flip=True, p=p, r=r)
def lump(m, p, s, seed=1, n=2):
    """A heap of snow: half a ball of radii s, dented."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(1, n - m.lod), radius=1); R = Vector((seed * 2.3, seed * 5.1, 1))
    for v in bm.verts: c = v.co; k = 1 + .22 * mnoise.noise(c * 1.7 + R); v.co = Vector((c.x * s[0] * k, max(-.05, c.y * s[1] * k), c.z * s[2] * k))
    m.add(bm, SNOW, p)
def icicles(m, a, b, n, seed=1, l=.45, r=.028):
    """A row of them hanging from the line a-b."""
    if m.lod: return
    R = random.Random(seed); A, B = Vector(a), Vector(b)
    for i in range(n): q = A.lerp(B, (i + R.random()) / n); h = l * R.uniform(.25, 1) ** 1.3; m.lathe([(0, -h), (r * .45, -h * .55), (r * R.uniform(.7, 1.2), 0)], ICICLE, q, seg=5)
def log(m, a, b, r, c=0, ends=True, seg=9):
    """A round beam from a to b."""
    A, B = Vector(a), Vector(b); M, L = frame_of(a, b); W = tex('planks', c if c > 99 else PINE[c % 3], 1.6); END = mat(0xc09a6a, .85); n = 5 if m.lod else seg
    bm = bmesh.new(); C = [[bm.verts.new((math.cos(i / n * TAU) * r, math.sin(i / n * TAU) * r, z)) for i in range(n)] for z in (-L / 2, L / 2)]
    for i in range(n): bm.faces.new((C[0][i], C[0][(i + 1) % n], C[1][(i + 1) % n], C[1][i]))
    bm.transform(M); m.add(bm, W)
    if ends:
        bm = bmesh.new()
        for z, k in ((-L / 2, -1), (L / 2, 1)): f = [bm.verts.new((math.cos(i / n * TAU) * r, math.sin(i / n * TAU) * r, z)) for i in range(n)]; bm.faces.new(f if k > 0 else f[::-1])
        bm.transform(M); m.add(bm, END)
def lit(m, x, y, w, h, z=0., frame=0x5a3a24, cols=2, rows=2, shut=None, sill=True, seed=0, glow=LITW, on=True):
    """A window with light behind it, on a wall that faces +z: frame, bars, warm glass, curtains; shut = colour of its shutters."""
    F = mat(frame, .7); f = .07; R = random.Random(seed + 5)
    with m.at((x, y + h / 2, z)):
        quad(m, [(-w / 2, -h / 2, .02), (w / 2, -h / 2, .02), (w / 2, h / 2, .02), (-w / 2, h / 2, .02)], glow if on else mat(0x18222a, .06, 0, 0, .3))
        if on: # darker towards the edges, curtains
            for s in (-1, 1): quad(m, [(s * w / 2, -h / 2, .03), (s * w * .30, -h / 2, .03), (s * w * R.uniform(.26, .40), h / 2, .03), (s * w / 2, h / 2, .03)][::s], LITD)
        for s in (-1, 1): bx(m, f, h + f, .10, F, (s * w / 2, 0, .05)); bx(m, w + f, f, .10, F, (0, s * h / 2, .05))
        for i in range(1, cols): m.box(.035, h, .05, F, (-w / 2 + w * i / cols, 0, .05), b=0)
        for j in range(1, rows): m.box(w, .035, .05, F, (0, -h / 2 + h * j / rows, .05), b=0)
        if sill: bx(m, w + .30, .06, .22, F, (0, -h / 2 - .05, .10)); cap(m, w + .26, .22, .09, (0, -h / 2 - .02, .11), seed=seed, edge=.09, step=.5)
        if shut:
            S = mat(shut, .7, 0, 0, .8)
            for s in (-1, 1):
                bx(m, w * .48, h + .04, .04, S, (s * (w * .74 + .05), 0, .04)); [m.box(w * .40, .05, .02, but(S, c=0xd8cdb8), (s * (w * .74 + .05), q * h * .32, .07), b=0) for q in (-1, 1)] if not m.lod else None
