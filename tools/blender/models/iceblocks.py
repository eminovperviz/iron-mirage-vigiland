"""Ice pressed up out of the lake: a ridge of tilted slabs, 8 m long, 3 m wide, up to 2.6 m high, snow on top. Origin on the ice in the middle, the ridge runs along x."""
from snow import *
VIEWS = [((6, 2.0, 7.5), (0, .9, 0), 42), ((-6.5, 2.6, -6.5), (0, .9, 0), 42)]
def slab(m, p, r, w, h, d, seed):
    R = random.Random(seed); n = 6; P = []
    for i in range(n): a = i / n * TAU + R.uniform(-.25, .25); P.append((math.cos(a) * w * R.uniform(.42, .56), math.sin(a) * h * R.uniform(.42, .56)))
    bm = bmesh.new(); F = [bm.verts.new((x, y, d / 2)) for x, y in P]; B = [bm.verts.new((x * R.uniform(.92, 1.06), y * R.uniform(.92, 1.06), -d / 2)) for x, y in P]; bm.faces.new(F); bm.faces.new(B[::-1])
    for i in range(n): bm.faces.new((F[i], B[i], B[(i + 1) % n], F[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not m.lod: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.05, segments=1, affect='EDGES')
    m.add(bm, mat(R.choice((0x8cc4d8, 0x7ab6cf, 0xa4d2e0, 0x68a6c2)), .12, 0, 0, .25), p, r)
def make(lod):
    m = Model('iceblocks', None, lod); R = random.Random(12)
    for i in range(11): # every slab leans against the next
        x = -3.7 + i * .74; k = 1 - abs(x) / 5.2; slab(m, (x, .35 + .62 * k, R.uniform(-.5, .5)), (R.uniform(-1.0, -.35) if i % 3 else R.uniform(.4, .9), R.uniform(-.5, .5), R.uniform(-.35, .35)), 1.7 + 1.2 * k, 1.7 + 1.5 * k, R.uniform(.28, .46), i)
    for i in range(9): slab(m, (R.uniform(-4, 4), .12, R.choice((-1, 1)) * R.uniform(1.0, 1.9)), (R.uniform(-.4, .4) + 1.57, 0, R.uniform(0, 6)), R.uniform(.5, 1.2), R.uniform(.5, 1.1), R.uniform(.2, .35), 40 + i) if not lod or i < 4 else None
    for i in range(5): x = -3.2 + i * 1.6; lump(m, (x, .02 + .1 * (i % 2), R.uniform(-.4, .4)), (1.2, .55 + .5 * (1 - abs(x) / 5), 1.15), 20 + i, 2)
    hull(m, [(x, y, z) for x in (-2.6, 2.6) for y, z in ((0, -1.5), (0, 1.5), (1.7, -.5), (1.7, .5))]); hull(m, [(x, y, z) for x in (-4.4, 4.4) for y, z in ((0, -1.1), (0, 1.1), (.7, 0))])
    return m.build(rays=20, reach=1.2)
