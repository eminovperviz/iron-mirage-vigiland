"""Mountain Goat: a light military 4x4 of the early seventies. Pressed-steel tub on a ladder frame, flat open wings, canvas half cab, and a
twelve-tube rocket launcher on the open rear deck. The tub is one unrolled sheet with its door and wheel openings, bent round the tail."""
from parts import *
A = dict(z0=-1.94, z1=1.90, y1=1.98, w=.90)
F = dict(x=.70, z=1.24, r=.43, w=.26); R = dict(x=.70, z=-1.11, r=.43, w=.26)
VIEWS = [((3.3, 1.7, 4.4), (0, .98, .1), 36), ((-3.5, 2.1, -4.3), (0, 1.02, -.15), 36), ((6.4, 1.15, 0), (0, 1.02, 0), 38), ((0, 3.0, -6.6), (0, 1.1, 0), 36),
         ((1.5, 1.25, 3.9), (.08, .95, 1.4), 38), ((-3.0, 1.35, 1.6), (0, 1.1, .1), 44), ((2.6, .30, 3.2), (.1, .55, .4), 46), ((1.6, 4.4, 2.4), (0, 1.1, -.1), 44),
         ((2.2, 1.35, .15), (.6, 1.1, .05), 52), ((-1.4, 1.5, -3.6), (0, 1.15, -1.4), 44), ((1.9, 2.5, -2.3), (0, 1.35, -.9), 46), ((.55, 1.4, 2.9), (.35, .95, 1.5), 40)]
C = os.environ.get('PV')  # preview without the game: sand and olive instead of the painted atlas
BODY = PAINT if not C else mat(0xb8935a, .55, .05); CANVAS = but(PAINT, G=.7) if not C else mat(0x6f7049, .95, 0, 0, .7); HEMC = but(CANVAS, c=0xc4c4c4 if not C else 0x55563a)
SAND = mat(0xa9854e, .58, .05, 0, .8); OLIVE = mat(0x3d422a, .58, .08, 0, .8); GUNM = mat(0x2b2e2a, .50, .45, 0, .8); WORN = mat(0x8d8a80, .40, .85, 0, .8); ORANGE = mat(0xdb6a14, .45, .05, 0, .6); CAGE = mat(0x1d1f1c, .45, .3, 0, .6)
WEB = mat(0x5a4f30, .92, 0, 0, .7); LEATH = mat(0x4a2e1a, .7, 0, 0, .7); BONE = mat(0xddd3ba, .5, 0, 0, .7); WOODH = mat(0x9a7446, .62, 0, 0, .7); TAN = mat(0x6a6547, .9, 0, 0, .4); GALV = mat(0x8b8d88, .5, .75, 0, 1.); HOSE = mat(0x161616, .75)

# ---- toolkit ---------------------------------------------------------------------------------------------
class Jeep(Model):
    """Spends round segments by size and plain edges on thin strips."""
    round = 1.
    def lathe(self, prof, m, p=(0, 0, 0), r=(0, 0, 0), seg=32, axis='y', **k): R = max(q[0] for q in prof); super().lathe(prof, m, p, r, min(seg, int((9 + R * 110) * self.round)), axis, **k)
    def tube(self, pts, rad, m, seg=12, per=5, **k): R = max(rad) if isinstance(rad, (list, tuple)) else rad; super().tube(pts, rad, m, min(seg, int(5 + R * 140)), per=min(per, 6), **k)
    def box(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), b=None, seg=1, **k): super().box(w, h, d, m, p, r, b if min(w, h, d) > .009 or b is None else 0, seg, **k)
    def cushion(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), k=.35, sub=1): super().cushion(w, h, d, m, p, r, k, sub)
    def thin(self, L):
        """Straps lie on the canvas: remember their corners, they must not throw baked shade on the vertices right below."""
        self.flat = getattr(self, 'flat', set()) | {tuple(np.round(self.M @ q, 4).tolist()) for q in L}
    def occlusion(self, P, N, solid, *a):
        F = getattr(self, 'flat', None)
        if F: k = np.array([tuple(q) in F for q in np.round(P, 4).tolist()]).reshape(-1, 3).all(1); solid = solid & ~np.repeat(k, 3)
        return super().occlusion(P, N, solid, *a)
@contextmanager
def light(m):
    """Coarser tessellation for what is only seen through the windows or from below."""
    old = m.lod; m.lod = old + 1
    try: yield
    finally: m.lod = old
def rnd(P, r=0., n=4):
    """Round the corners of an outline [(x, y[, radius])]; the first and last corner of an open line keep radius 0 if you say so."""
    o = []; N = len(P)
    for i, p in enumerate(P):
        k = p[2] if len(p) > 2 else r; p = Vector((p[0], p[1])); a, b = Vector(P[i - 1][:2]) - p, Vector(P[(i + 1) % N][:2]) - p
        if k < 1e-4: o.append((p.x, p.y)); continue
        c = a.angle(b); d = min(k / math.tan(c / 2), a.length * .49, b.length * .49); A_, B_ = p + a.normalized() * d, p + b.normalized() * d
        for j in range(n + 1): t = j / n; o.append(tuple((1 - t) ** 2 * A_ + 2 * t * (1 - t) * p + t * t * B_)) if c > 2.6 else o.append(tuple(_arc(A_, B_, p, t)))
    return o
def _arc(a, b, p, t): # between a quadratic curve and a true arc: close enough to round for pressed steel
    w = .8; q = ((1 - t) ** 2, 2 * t * (1 - t) * w, t * t); return (a * q[0] + p * q[1] + b * q[2]) / sum(q)
def orient(bm):
    """Consistent winding turned outwards by the signed volume (recalc_face_normals trusts stale normals after a mapping)."""
    c = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts)); w = 0
    for f in bm.faces:
        L = [l.vert.co - c for l in f.loops]
        for i in range(1, len(L) - 1): w += L[0].dot(L[i].cross(L[i + 1]))
    if w < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update(); return bm
def panel(m, out, mt, t=.018, holes=(), b=.005, res=0, cut=((), ()), fn=None, p=(0, 0, 0), r=(0, 0, 0)):
    """Pressed sheet from a flat outline with holes: rounded rims, front at z = 0, back at -t. cut = (xs, ys) where it may bend, fn(x, y, z) -> point."""
    if m.lod: b = 0
    b = min(b, t * .49); cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0, t / 2 - b); cu.bevel_depth = b; cu.bevel_resolution = res; cu.offset = -b
    for L in [out, *holes]:
        s = cu.splines.new('POLY'); s.points.add(len(L) - 1); s.use_cyclic_u = True
        for i, q in enumerate(L): s.points[i].co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new('p', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, -t / 2)); bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=bm.verts[:], edges=[e for e in bm.edges if all(abs(f.normal.z) > .999 for f in e.link_faces)])
    for ax, L in enumerate(cut):
        for v in L: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(v, 0, 0) if ax == 0 else (0, v, 0), plane_no=(1, 0, 0) if ax == 0 else (0, 1, 0), dist=1e-5)
    if fn:
        for v in bm.verts: v.co = fn(*v.co)
    m.add(orient(bm), mt, p, r)
def solid(m, R, mt, cap=True, closed=False, inv=False):
    """Loops of points skinned into a body with outward normals."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in q] for q in R]; n = len(R[0]); N = len(V)
    for i in range(N if closed else N - 1):
        a, b = V[i], V[(i + 1) % N]
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if cap and not closed: bm.faces.new(V[0][::-1]); bm.faces.new(V[-1])
    orient(bm); inv and bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); m.add(bm, mt)
def sweep(m, path, prof, mt, closed=False, cap=True):
    """Closed profile [(a, b)] along frames [(point, u, v)]: point + u a + v b."""
    solid(m, [[Vector(p) + Vector(u) * a + Vector(v) * b for a, b in prof] for p, u, v in path], mt, cap, closed)
def line_frames(L, x=0.):
    """Frames along a (z, y) line at height x on the flank: u outwards, v away from the wheel (left of the travel direction)."""
    o = []
    for i, (z, y) in enumerate(L): a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); o.append(((x, y, z), (1, 0, 0), (0, -d.x, d.y)))
    return o
def ring(m, path, prof, mt, p=(0, 0, 0), r=(0, 0, 0)):
    """Profile [(out, z)] round a flat closed outline: gaskets and pressed frames."""
    n = len(path); A2 = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(path, path[1:] + path[:1])); k = 1 if A2 > 0 else -1; P = []
    for i in range(n): a, b = path[i - 1], path[(i + 1) % n]; d = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized() * k; P.append((Vector((*path[i], 0)), d, Vector((0, 0, 1))))
    with m.at(p, r): sweep(m, P, prof, mt, closed=True)
def ogrid(m, P, q, ref, **k):
    """grid() turned so that it looks away from ref (point) or along ref(centre)."""
    t = 0; f = ref if callable(ref) else lambda c: c - Vector(ref)
    for i in range(len(P) - 1):
        for j in range(len(P[0]) - 1): a, b, c, d = [Vector(P[u][v]) for u, v in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; t += (c - a).cross(d - b).dot(f((a + b + c + d) / 4))
    m.grid(P, q, flip=t < 0, **k)
def bolt(m, pn, q=WORN, r=.010, h=.008):
    """Hexagon heads at [(point, normal)] in one mesh."""
    if m.lod: return
    bm = bmesh.new()
    for p, n in pn:
        p, n = Vector(p), Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); L = [[bm.verts.new(p + (u * math.cos(i / 6 * TAU) + v * math.sin(i / 6 * TAU)) * r * k + n * z) for i in range(6)] for k, z in ((1.05, -.001), (.9, h))]
        for i in range(6): j = (i + 1) % 6; bm.faces.new((L[0][i], L[0][j], L[1][j], L[1][i]))
        bm.faces.new(L[1])
    m.add(bm, q)
def rivet(m, pn, q=WORN, r=.007, h=.004):
    if m.lod: return
    bm = bmesh.new()
    for p, n in pn:
        p, n = Vector(p), Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); L = [bm.verts.new(p + (u * math.cos(i / 6 * TAU) + v * math.sin(i / 6 * TAU)) * r) for i in range(6)]; t = bm.verts.new(p + n * h)
        for i in range(6): bm.faces.new((L[i], L[(i + 1) % 6], t))
    m.add(bm, q)
def strap(m, P, w, mt=WEB, t=.004):
    """Webbing band through [(point, normal)]."""
    L = []
    for i, (p, n) in enumerate(P): p, n = Vector(p), Vector(n).normalized(); d = (Vector(P[min(len(P) - 1, i + 1)][0]) - Vector(P[max(0, i - 1)][0])).normalized(); u = d.cross(n).normalized(); L.append([p + u * a + n * b for a, b in ((-w / 2, -.001), (-w / 2, t), (w / 2, t), (w / 2, -.001))])
    m.thin([q for r in L for q in r]); solid(m, L, mt)
def buckle(m, p, n, d, w=.044, mt=WORN):
    """Wire buckle with a tongue: p on the surface, n outwards, d along the strap."""
    if m.lod: return
    n, d = Vector(n).normalized(), Vector(d).normalized(); u = d.cross(n).normalized(); p = Vector(p) + n * .008; h = w * .42; m.tube([p + u * a + d * b for a, b in ((-w / 2 - .004, -h), (w / 2 + .004, -h), (w / 2 + .004, h), (-w / 2 - .004, h))], .0032, mt, seg=5, closed=True, straight=True); m.tube([p - d * h, p + d * h + n * .003], .0026, mt, seg=5)
def sign(m, s, text, size, q, p, r, **k):
    """text() inside sides(): stays readable on the mirrored flank."""
    with m.at(p, r, (s, 1, 1)): m.text(text, size, q, **k)
def refresh(m): m.bvh = BVHTree.FromBMesh(m.hard['body' if not C else 'trim']) # what hit() sees

# ---- tub ---------------------------------------------------------------------------------------------------
W, RC, ZT = .72, .07, -1.66                      # half width, tail corner radius, tail panel
S0, S1 = W - RC, W - RC + RC * math.pi / 2; ZS = ZT + RC - S1   # unrolled length: s = z - ZS on the flanks
SILL, RAIL, DECK = .50, 1.046, .965; DZ0, DZ1 = -.299, .409     # door opening
ARCH = [(-1.588, SILL), (-1.545, .66, .16), (-1.372, .950, .13), (-.848, .950, .13), (-.675, .66, .16), (-.632, SILL)]
barrel = lambda y: -.013 * ((y - .80) / .30) ** 2
bead = lambda y: .007 * math.sqrt(max(0, 1 - ((y - .997) / .013) ** 2))
def skin(s, y, o=0.):
    """Point of the tub sheet: s from the middle of the tail, + left, - right; o outwards."""
    a = abs(s); g = 1 if s >= 0 else -1; o += barrel(y)
    if a < S0: return Vector((s, y, ZT - o))
    if a < S1: q = (a - S0) / RC; return Vector((g * (S0 + math.sin(q) * (RC + o)), y, ZT + RC - math.cos(q) * (RC + o)))
    return Vector((g * (W + o), y, ZS + a))
scoop = lambda z: 1.052 - .056 * smooth(.375, .22, z) * smooth(-.27, -.13, z)   # upper edge of the steel half door
def arches(): return rnd(ARCH, 0, 6)
def tub(m):
    h = [(z - ZS, y) for z, y in arches()] + [(.50 - ZS, SILL), (.62 - ZS, .615), (.62 - ZS, 1.0), (DZ1 - ZS, 1.0)] + [(z - ZS, y) for z, y in rnd([(DZ1, 1.0), (DZ1, .645, .05), (DZ0, .645, .15), (DZ0, RAIL)], 0, 6)[1:-1]] + [(DZ0 - ZS, RAIL)]
    q = [S0 + (S1 - S0) * i / (5 if not m.lod else 2) for i in range(6 if not m.lod else 3)]; far = [a for a in (.98, 1.23, 1.5, 1.9, 2.06, 2.4, 2.7, 2.85)] if not m.lod else []
    ys = (.55, .60, .66, .72, .80, .88, .94, .984, .988, .997, 1.006, 1.010) if not m.lod else (.62, .80, .92)
    panel(m, h + [(-s, y) for s, y in h[::-1]], BODY, .018, b=.005, cut=([s * g for s in q + far for g in (1, -1)] + ([-.45, -.22, 0, .22, .45] if not m.lod else []), ys), fn=lambda s, y, z: skin(s, y, z + (bead(y) if z > -.009 else 0)))
    # rolled rail round the deck
    L = [skin(s, RAIL, -.006) for s in [DZ0 + .004 - ZS, -.55 - ZS, -.85 - ZS, -1.15 - ZS, -1.45 - ZS] + q[::-1] + [.35, 0]]; L += [Vector((-p.x, p.y, p.z)) for p in L[-2::-1]]; m.tube(L, .015, BODY, seg=8, straight=True)
    # wheel-arch lips: the same flat, open edge as the front wings
    for s in m.sides():
        P = line_frames(arches()[::-1] if not m.lod else rnd(ARCH, 0, 3)[::-1], W - .012); prof = [(0, .012), (.112, .013), (.140, .008), (.150, -.006), (.150, -.032), (.146, -.040), (.139, -.040), (.136, -.032), (.136, -.010), (.128, .001), (.112, .004), (0, .003)] if not m.lod else [(0, .012), (.144, .010), (.150, -.036), (.138, -.036), (.132, .002), (0, .002)]
        sweep(m, P, prof, BODY); bolt(m, [((W + .042, y + ny * .013, z + nz * .013), (0, ny, nz)) for (x, y, z), _, (_, ny, nz) in P[3:-3:4]], r=.008, h=.005)
        a = rnd([(q[0], q[1], .1 if 0 < i < 5 else 0) for i, q in enumerate(ARCH)], 0, 2); solid(m, [[(x, y, z) for z, y in a] for x in (.494, .506)], LINING); ogrid(m, [[(x, y, z) for z, y in a] for x in (.500, W - .010)], LINING, lambda c: Vector((0, R['r'], R['z'])) - c, sub=0)   # wheel box, open underneath
        # cowl side below the windscreen, door sill plate
        m.box(.05, .10, .72, LINING, (W - .045, .57, .055), b=0)
    # cowl: overlaps the tub, carries the windscreen
    m.box(1.456, .206, .205, BODY, (0, 1.0475, .5175), b=.030, seg=3 if not m.lod else 1)
    refresh(m)
    # pressed stiffeners and jack pads on the tail
    for s in m.sides(): m.box(.15, .03, .016, BODY, (.52, .535, ZT - .008), b=.006)
def doors(m):
    zs, ys = [-.18, -.06, .06, .18, .30], [.70, .78, .86, .94]
    for s in m.sides():
        top = [(z, scoop(z)) for z in np.linspace(DZ1 - .035, DZ0 + .035, 13 if not m.lod else 5)]; o = rnd([(DZ1 - .007, scoop(DZ1), .03), *top, (DZ0 + .007, scoop(DZ0), .03), (DZ0 + .007, .652, .145), (DZ1 - .007, .652, .044)], 0, 5 if not m.lod else 2)
        f = lambda z, y, d: (W + barrel(y) + .006 + d, y, z); panel(m, o, BODY, .030, b=.008, res=1, cut=([], ys), fn=f)
        for y in (.74, .955): # strap hinges on the front edge
            m.cyl(.011, .062, GUNM, (W + .016, y, DZ1 + .001), seg=10, b=.002)
            for z0, z1 in ((.018, .090), (-.100, -.014)): z = DZ1 + (z0 + z1) / 2; m.box(.008, .040, z1 - z0, BODY if not C else BODY, (W + barrel(y) + .010, y, z), b=.003); bolt(m, [((W + barrel(y) + .014, y, DZ1 + a), (1, 0, 0)) for a in ((z0 * .4 + z1 * .6), (z0 * .15 + z1 * .85) if z0 > 0 else (z0 * .8 + z1 * .2))], r=.007, h=.005)
        # lever handle in a dished plate
        m.box(.006, .066, .085, GUNM, (W + .010, .985, -.238), b=.002); m.cyl(.012, .030, WORN, (W + .020, .990, -.258), axis='x', seg=10); m.box(.012, .022, .105, WORN, (W + .036, .985, -.218), (.12, 0, 0), b=.005)
def wing(m):
    path = rnd([(1.712, .800), (1.712, .955, .095), (.850, .955, .17), (.604, .560)], 0, 7 if not m.lod else 3); L = path[:]
    if not m.lod: i = max(range(len(L) - 1), key=lambda i: Vector(L[i]).to_3d().__sub__(Vector(L[i + 1]).to_3d()).length); a, b = L[i], L[i + 1]; L[i + 1:i + 1] = [(lerp(a[0], b[0], t), a[1]) for t in np.linspace(0, 1, 8)[1:-1]]
    lip = lambda z, y: lerp(.052, .036, smooth(.90, .66, z))
    for s in m.sides():
        G = []
        for (p, u, v) in line_frames(L[::-1]):
            d = lip(p[2], p[1]); G.append([Vector(p) + Vector((x, 0, 0)) + Vector(v) * b for x, b in ([(.470, 0), (.56, .003), (.68, .0045), (.79, .003), (.835, .0), (.856, -.007), (.866, -.022), (.868, -d + .008), (.864, -d), (.857, -d), (.854, -d + .008), (.853, -.022), (.846, -.013), (.79, -.006), (.470, -.007)] if not m.lod else [(.470, 0), (.80, .003), (.866, -.012), (.868, -d), (.855, -d), (.80, -.008), (.470, -.008)])])
        solid(m, G, BODY)
        # beading where the wing meets the engine bay
        m.tube([(.478, .962, 1.555), (.478, .962, .86)], .006, RUBBER, seg=6)
        bolt(m, [((.505, .959, z), (0, 1, 0)) for z in (.74, 1.00, 1.26, 1.52)], r=.008)
bw = keys((.62, .530), (1.55, .468)); bh = keys((.62, 1.148), (1.10, 1.142), (1.55, 1.112))
def bonnet(m):
    Zb = [.628, .636, .70, .92, 1.16, 1.40, 1.53, 1.572, 1.594, 1.602]; dy = [-.006, 0, 0, 0, 0, 0, -.001, -.007, -.019, -.040]; P = []
    for z, d in zip(Zb, dy):
        w, h = bw(z) - (.006 if z > 1.58 else 0), bh(z) + d; k = smooth(.66, .76, z) * smooth(1.58, 1.46, z); H = [(w, .964), (w + .001, 1.03), (w, h - .050), (w - .009, h - .018), (w - .036, h - .001), (w * .70, h + .012), (w * .60, h + .015), (w * .52, h + .017 + .013 * k), (w * .26, h + .021 + .013 * k), (0, h + .022 + .013 * k)]
        if z > 1.59: H[0] = (w, 1.034); H[1] = (w, 1.048)
        zz = lambda x: z - (.030 * (x / .5) ** 2 + .014 * smooth(.400, .445, x)) * smooth(1.46, 1.594, z); P.append([(x, y, zz(x)) for x, y in H] + [(-x, y, zz(x)) for x, y in H[-2::-1]])
    ogrid(m, P, BODY, lambda c: Vector((c.x * 1.2, (c.y - .95) * 3, max(0, c.z - 1.5) * 6)), sub=1, thick=.012, crease=lambda i, j, d: (.35 if d == 'v' and j in (6, 7, 11, 12) else .9 if i in (0, 9) and d == 'u' else 0)); refresh(m)
    top = lambda x, z: m.hit((x, 9, z), (0, -1, 0))
    # air scoop: low ram intake on the raised panel, open to the front
    S = []
    for z, w, h in ((.94, .150, .004), (1.00, .158, .030), (1.10, .166, .052), (1.24, .172, .060), (1.335, .175, .061)): y = top(0, z)[0].y; S.append([(-w - .012, y - .004, z), (-w, y + h * .55, z), (-w + .022, y + h * .96, z), (-w * .45, y + h, z), (w * .45, y + h, z), (w - .022, y + h * .96, z), (w, y + h * .55, z), (w + .012, y - .004, z)])
    ogrid(m, S, but(BODY, region='T') if not C else BODY, lambda c: Vector((c.x, 1, 0)), sub=2, thick=.007, crease=lambda i, j, d: .9 if i == 4 and d == 'u' else 0); y = top(0, 1.32)[0].y; m.box(.296, .046, .006, GAP, (0, y + .024, 1.295), b=0)
    if not m.lod: [m.box(.004, .046, .004, WORN, (x, y + .027, 1.318), b=0) for x in np.linspace(-.135, .135, 12)]; [m.box(.30, .003, .004, WORN, (0, y + .012 + i * .013, 1.320), b=0) for i in range(3)]
    rivet(m, [((a * .180, top(a * .18, z)[0].y + .001, z), (0, 1, 0)) for a in (-1, 1) for z in (1.0, 1.09, 1.18, 1.27)])
    for s in m.sides():
        for z in (1.335, .78): # over-centre catches from the wing to the bonnet
            x = bw(z); m.box(.030, .012, .050, GUNM, (x + .016, .966, z), b=.003); m.box(.010, .036, .030, GUNM, (x + .010, .990, z), b=.003); m.tube([(x + .014, 1.000, z - .012), (x + .013, 1.052, z - .012), (x + .013, 1.052, z + .012), (x + .014, 1.000, z + .012)], .0035, WORN, seg=5, straight=True); m.box(.012, .022, .036, GUNM, (x + .006, 1.060, z), (0, 0, .15), b=.004); m.box(.007, .046, .018, WORN, (x + .021, .994, z), (0, 0, -.12), b=.002)
        q = top(.36, 1.46)[0]; m.cyl(.016, .016, RUBBER, q + Vector((0, .006, 0)), seg=10)   # rest for the folded windscreen
    q = top(0, 1.52)[0]; m.box(.050, .010, .036, GUNM, q + Vector((0, .004, 0)), b=.003); m.tube([(-.016, q.y + .008, 1.52), (-.016, q.y + .030, 1.52), (.016, q.y + .030, 1.52), (.016, q.y + .008, 1.52)], .004, WORN, seg=6, straight=True)
def face(m):
    slot = lambda y, w: rnd([(-w, y - .015), (w, y - .015), (w, y + .015), (-w, y + .015)], .0149, 3); hole = lambda x, y, r, n=22: [(x + math.cos(i / n * TAU) * r, y + math.sin(i / n * TAU) * r) for i in range(n)]
    LY, LX, LR = .974, .372, .092; out = rnd([(-.360, .600), (.360, .600), (.500, .795, .05), (.500, 1.01, .02), (.440, 1.088, .07), (-.440, 1.088, .07), (-.500, 1.01, .02), (-.500, .795, .05)], .035, 4 if not m.lod else 2) # lower corners cut back for the tyres at full lock
    bow = lambda x, y, z: (x, y, z - .030 * (x / .5) ** 2)
    panel(m, out, but(BODY, region='F') if not C else BODY, .026, [slot(y, w) for y, w in ((.650, .340), (.708, .385), (.766, .425), (.824, .425))] + [slot(y, .232) for y in (.905, .963, 1.021)] + [hole(s * LX, LY, LR, 22 if not m.lod else 12) for s in (-1, 1)], b=.007, res=1, cut=([-.36, -.24, -.12, 0, .12, .24, .36] if not m.lod else [-.25, 0, .25], []), fn=bow, p=(0, 0, 1.600))
    solid(m, [[(x, y, z) for x, y in ((-.335, .612), (.335, .612), (.440, .765), (.440, 1.00), (.395, 1.066), (-.395, 1.066), (-.440, 1.00), (-.440, .765))] for z in (1.514, 1.526)], GAP); m.box(.66, .036, .05, SAND, (0, .625, 1.535), b=.006)
    if not m.lod: [m.box(.005, 1.045 - y, .016, mat(0x3c3e3c, .5, .6), (x, (1.045 + y) / 2, 1.531), b=0) for x in np.linspace(-.40, .40, 34) for y in [.625 + 1.46 * max(0, abs(x) - .335)]]   # radiator core
    for s in m.sides():
        m.round = 1.8; headlamp(m, LX, LY, 1.597, .0755, ring=CHROME); m.lathe([(.1005, -.016), (.1000, .016), (.0975, .020), (.0935, .020), (.0900, .010)], OLIVE, (LX, LY, 1.587), (0, .09, 0), seg=36, axis='z'); m.round = 1.
        bolt(m, [((LX + math.cos(a) * .114, LY + math.sin(a) * .114, 1.601 - .030 * ((LX + math.cos(a) * .114) / .5) ** 2), (0, 0, 1)) for a in (-.75, 2.6, 3.93)], r=.006, h=.004)
        # turn lamp on the wing, stalk and hood
        m.cyl(.012, .040, GUNM, (.735, .972, 1.565), seg=10); m.lathe([(.001, -.050), (.026, -.046), (.041, -.020), (.044, .006), (.040, .010)], OLIVE, (.735, 1.020, 1.575), seg=20, axis='z'); m.lathe([(.040, .004), (.030, .018), (.012, .024), (.001, .025)], AMBER, (.735, 1.020, 1.575), seg=18, axis='z')
        # frame horns and the splash apron between them
        m.box(.066, .115, .26, GUNM, (.338, .592, 1.62), b=.008)
    m.grid([[(-.365, .606, 1.585), (.365, .606, 1.585)], [(-.39, .55, 1.63), (.39, .55, 1.63)], [(-.42, .53, 1.71), (.42, .53, 1.71)]], OLIVE, sub=1, thick=.006, flip=True)

def bay(m):
    """Inner wings, firewall, engine and hoses: closed from wheel to wheel. The wall keeps clear of the tyre at full lock (steer angle .52, 7 cm of travel)."""
    DK = mat(0x26281f, .82, .05, 0, 1.); IR = mat(0x33352c, .55, .35, 0, .9); far = m.lod > 1; rail = keys((.40, .478), (.66, .500), (1.04, .592), (1.70, .592))
    for s in m.sides():
        P = []
        for z in (.612, .70, .79, .87, .91, .95, 1.10, 1.24, 1.40, 1.560) if not far else (.612, .79, .87, .95, 1.560):
            k = smooth(.95, .87, z); y = rail(z); A_ = [(.357, y), (.364, y + .062), (.386, .745), (.420, .835), (.466, .922), (.486, .9515)]; B_ = [(.362, y), (.440, y + .062), (.470, .70), (.474, .80), (.478, .90), (bw(z) - .008, .974)]
            P.append([(lerp(a, c, k), lerp(b, d, k), z) for (a, b), (c, d) in zip(A_, B_)])
        ogrid(m, P, DK, lambda c: Vector((1, 0, 0)), thick=.006)
        m.box(.226, .345, .010, but(BODY, region='F') if not C else BODY, (.590, .7825, .617), b=0)   # footwell front beside the bonnet
        if far: continue
        for z in (1.04, 1.24, 1.44): m.tube([(.366, .672, z), (.390, .750, z), (.423, .836, z), (.462, .908, z)], .010, DK, seg=6, straight=True, squash=(1, .6))   # pressed ribs
        m.box(.034, .050, .070, IR, (.386, .700, 1.080), b=0)   # top mount of the damper
        m.tube([(.372, .690, 1.175), (.420, .660, 1.185), (.470, .560, 1.200), (.530, .470, 1.215)], .0065, HOSE, seg=6, per=4); m.cyl(.012, .03, WORN, (.378, .692, 1.175), axis='x', seg=8)
        m.tube([(.380, .728, 1.500), (.398, .772, 1.30), (.398, .772, 1.00), (.452, .700, .84)], .0070, HOSE, seg=6, per=3)   # loom clipped along the wall
    m.box(.88, .008, .87, LINING, (0, 1.052, 1.070), b=0)   # felt under the bonnet
    if far: return
    m.cushion(.185, .085, .54, OLIVE, (0, .842, 1.12), k=.3, sub=1); [m.cyl(.014, .016, WORN, (0, .888, z), seg=8) for z in (.94, 1.30)]
    m.lathe([(.001, -.040), (.098, -.036), (.108, -.012), (.108, .022), (.094, .040), (.020, .048), (.001, .048)], IR, (-.17, .945, 1.00), seg=18); m.tube([(-.17, .915, 1.00), (-.165, .86, 1.02), (-.13, .80, 1.05)], .030, IR, seg=8)
    m.tube([(.06, .862, 1.36), (.075, .925, 1.42), (.10, .945, 1.515)], .024, HOSE, seg=9, per=4); m.tube([(-.13, .640, 1.40), (-.19, .650, 1.46), (-.22, .690, 1.515)], .024, HOSE, seg=9, per=4)
    m.lathe([(.196, -.030), (.206, .034), (.196, .036)], IR, (0, .800, 1.474), seg=22, axis='z'); m.cyl(.050, .10, IR, (0, .800, 1.430), axis='z', seg=12)
    for i in range(5):
        with m.at((0, .800, 1.468), (0, 0, i / 5 * TAU)): m.box(.066, .150, .006, IR, (0, .105, 0), (0, .5, 0), b=0)
    m.cyl(.056, .17, IR, (.236, .735, 1.24), axis='z', seg=14); m.cyl(.040, .014, WORN, (.236, .735, 1.335), axis='z', seg=12)
    m.tube([(-.195, .765, 1.36), (-.232, .745, 1.24), (-.232, .700, 1.04), (-.200, .550, .950)], [.024, .030, .030, .026], mat(0x5a4a3c, .7, .5, 0, 1.), seg=9, per=4)
    for z in (1.30, 1.18, 1.06): m.tube([(-.10, .775, z), (-.215, .755, z - .02)], .020, mat(0x5a4a3c, .7, .5, 0, 1.), seg=7)
    for i, z in enumerate((1.30, 1.21, 1.10, 1.01)): m.tube([(.10, .800, z), (.150, .845, z + .01), (.150, .860, 1.155 + .015 * i), (.120, .855, 1.155 + .015 * i)], .0050, HOSE, seg=5, per=3)

# ---- windscreen ------------------------------------------------------------------------------------------------
WS, RAKE = (0, 1.148, .506), -.122
def screen(m):
    o = rnd([(-.704, 0, .02), (.704, 0, .02), (.640, .706, .10), (-.640, .706, .10)], .040, 5 if not m.lod else 2); h = rnd([(-.648, .092), (.648, .092), (.604, .672), (-.604, .672)], .045, 5 if not m.lod else 2)
    with m.at(WS, (RAKE, 0, 0)):
        panel(m, o, but(BODY, region='F') if not C else BODY, .036, [h], b=.009, res=1); g = [(-.004, .010), (.014, .010), (.016, .004), (.016, -.030), (.014, -.046), (-.004, -.046), (-.010, -.030), (-.016, -.022), (-.016, -.014), (-.010, -.004)] if not m.lod else [(-.004, .008), (.014, .008), (.014, -.044), (-.012, -.018)]
        ring(m, h, g, RUBBER); m.plate([(x * 1.012, y) for x, y in h], .006, GLASS, (0, 0, -.018), b=0)
        for s in m.sides():
            # hinge, side clamp, wiper with its motor
            m.box(.090, .060, .010, GUNM, (.44, .044, .005), b=.003); m.cyl(.013, .10, GUNM, (.44, -.002, .012), axis='x', seg=12); bolt(m, [((.44 + a * .030, .044 + b * .016, .010), (0, 0, 1)) for a in (-1, 1) for b in (-1, 1)], r=.007, h=.005)
            m.box(.020, .11, .022, GUNM, (.690, .085, .012), b=.004); m.cyl(.018, .014, WORN, (.690, .125, .028), axis='z', seg=8)
        for x, d in ((.30, .36), (-.34, .36)):
            m.cyl(.016, .030, GUNM, (x, .056, .010), axis='z', seg=12); a = Vector((x, .056, .024)); b = Vector((x - .16, .135, .022)); m.tube([a, a.lerp(b, .5) + Vector((0, 0, .008)), b], .0055, BLACK, seg=6, per=3); m.box(d, .016, .010, RUBBER, (x - .16, .137, .008), (0, 0, .015), b=.003); m.box(d * .9, .006, .012, BLACK, (x - .16, .145, .014), (0, 0, .015), b=0)
        m.box(.20, .055, .014, BLACK, (.0, .640, -.050), b=.006)   # inside mirror
    for s in m.sides(): # round mirrors on the hinge posts
        p = Vector((.862, 1.375, .500)); m.tube([(.690, 1.245, .492), (.78, 1.26, .508), (.835, 1.30, .510), p - Vector((0, .03, 0))], .008, GUNM, seg=8, per=4); m.box(.022, .05, .024, GUNM, (.690, 1.245, .490), b=.004)
        with m.at(p, (0, math.pi - .18, 0)): m.lathe([(.001, -.022), (.045, -.020), (.066, -.008), (.070, .004), (.066, .009)], OLIVE, seg=24, axis='z'); m.lathe([(.066, .007), (.064, .009), (.001, .009)], mat(0xaebcc4, .03, 1, 0, .1), seg=24, axis='z')

# ---- canvas ------------------------------------------------------------------------------------------------------
HEM, VAL, BOWS = 1.030, 1.768, (-.665, -.10, .405)
hx = lambda y: .731 - .082 * (y - 1.05) / .80
he = keys((-.76, 1.866), (-.665, 1.880), (-.10, 1.890), (.405, 1.866), (.46, 1.862)); cr = keys((-.76, .030), (-.10, .046), (.46, .018))
def fbmr(a, b, s=0.): # ridged noise: creases with soft valleys
    return sum((1 - 2.2 * abs(mnoise.noise(Vector((a * f, b * f, s + f))))) / f for f in (1, 2)) - .75
def folds(z, x, y, t):
    """Offset along the normal at (z, x, y); t = 0 at the hem .. 1 on the centre line of the roof."""
    i = 0 if z < BOWS[1] else 1; q = clamp((z - BOWS[i]) / (BOWS[i + 1] - BOWS[i])); roof = smooth(.42, .66, t); side = 1 - smooth(.30, .46, t); s = math.copysign(1, x or 1)
    d = -.030 * math.sin(math.pi * q) ** 1.3 * (.25 + .75 * roof) * (1 - side * .75) + .0065 * max(math.exp(-((z - b) / .024) ** 2) for b in BOWS)
    d += .0135 * roof * fbmr(z * 1.5 + 3 + x * .8, x * 6.0, 2.) * math.sin(math.pi * q) ** .5; k = smooth(1.76, 1.50, y); d += side * (.0150 * fbmr(z * 5.6 + s + (y - 1.4) * 1.7, y * 1.3, 7.) * (.55 + .45 * k) + .0070 * math.sin(math.pi * q) * k)
    d += .0085 * math.exp(-((t - .46) / .10) ** 2) * fbmr(z * 8.5, s * 3., 11.) # pulled seams at the roof edge
    return d
def canvas(m):
    fine = not m.lod; r = .095; Y = (HEM, 1.065, 1.11, 1.18, 1.27, 1.37, 1.47, 1.57, 1.67, VAL) if fine else (HEM, 1.20, 1.45, VAL); X = np.linspace(1, 0, 14 if fine else 6)[1:]; T = (.14, .34, .54, .74, .94) if fine else (.3, .7)
    def sec(z):
        h = he(z); c = cr(z); a, k, b = Vector((hx(h - r), h - r)), Vector((hx(h) + .002, h + .001)), Vector((hx(h) - r, h + .006)); L = [Vector((hx(y), y)) for y in Y] + [(1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b for t in T] + [Vector((b.x * q, b.y + c * (1 - q * q))) for q in X]
        return L + [Vector((-p.x, p.y)) for p in L[-2::-1]]
    nh = len(Y) + len(T) + len(X); ncol = nh * 2 - 1; tt = lambda j: min(j, ncol - 1 - j) / (nh - 1); step = .036 if fine else .12
    Zf = [.448] + rows(.425, DZ0, step) + rows(DZ0, -.700, step)[1:]; G, drop = [], []
    for z in Zf: G.append([Vector((p.x, p.y, z)) for p in sec(z)])
    base = [[p.copy() for p in q] for q in G]
    for i in range(len(G)):
        for j in range(ncol):
            u = base[min(i + 1, len(G) - 1)][j] - base[max(i - 1, 0)][j]; v = base[i][min(j + 1, ncol - 1)] - base[i][max(j - 1, 0)]; n = u.cross(v).normalized(); p = base[i][j]; n = n if n.dot(Vector((p.x, p.y - 1.3, 0))) > 0 else -n; G[i][j] = p + n * folds(p.z, p.x, p.y, tt(j))
    front = [Vector((p.x, p.y - .040, .452)) for p in G[0]]; G.insert(0, front); G[1] = [Vector((p.x, p.y - .012, .456)) for p in G[1]]   # turned down over the header rail
    # rounded into the rear wall, then inwards to the opening
    oy, ox, orr = 1.655, .455, .07; e = G[-1]; op = []
    for j, p in enumerate(e):
        s = 1 if j < nh else -1; k = min(j, ncol - 1 - j)
        if k < len(Y): op.append(Vector((s * ox, lerp(1.062, oy - orr, (p.y - HEM) / (VAL - HEM)))))
        elif k < len(Y) + len(T): a = (k - len(Y) + .8) / (len(T) + .6) * math.pi / 2; op.append(Vector((s * (ox - orr + math.cos(a) * orr), oy - orr + math.sin(a) * orr)))
        else: op.append(Vector((p.x / abs(e[len(Y) + len(T)].x) * (ox - orr), oy)))
    for k, z in ((.008, -.722), (.030, -.740), (.075, -.748)): c = Vector((0, 1.30)); G.append([Vector((p.x, p.y, z)) - Vector(((p.x), max(0, p.y - 1.5) * 1.6, 0)).normalized() * k * (1 if k < .05 else .9) for p in e])
    last = G[-1]
    for k in ((.25, .5, .75, 1) if fine else (1,)):
        row = []
        for j, p in enumerate(last): q = p.xy.lerp(op[j], k); row.append(Vector((q.x, q.y, -.750 - .012 * math.sin(math.pi * k) * fbmr(q.x * 4, q.y * 4, 5.) - .004 * k)))
        G.append(row)
    G[-1] = [Vector((q.x, q.y, p.z)) for q, p in zip(op, G[-1])]
    # one mesh: the door openings are left out
    nv = len(Y) - 1; bm = bmesh.new(); V = [[bm.verts.new(p) for p in q] for q in G]
    for i in range(len(G) - 1):
        zc = 1 if i == 0 else (Zf[i - 1] + Zf[i]) / 2 if i < len(Zf) else -1
        for j in range(ncol - 1):
            if zc > DZ0 + .001 and (j < nv or j >= ncol - 1 - nv): continue
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - Vector((0, 1.3, -.15))) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.cbvh = BVHTree.FromBMesh(bm); m.add(bm, CANVAS)
    # inside: a coarse lining, so that the cab is not a black hole
    I = [1, *range(4, len(Zf), 4 if fine else 2), len(Zf), len(Zf) + 1, len(G) - 1]; J = sorted({*range(0, nh, 3 if fine else 1), len(Y) - 1, nh - 1}); J = J + [ncol - 1 - j for j in J[-2::-1]]; bm = bmesh.new(); ax = Vector((0, 1.35, 0)); V = [[bm.verts.new(G[i][j] + Vector((-G[i][j].x * .030, (1.35 - G[i][j].y) * .030, .012 if i > len(Zf) else 0))) for j in J] for i in I]
    for a in range(len(I) - 1):
        for b in range(len(J) - 1):
            if (Zf[I[a] - 1] > DZ0 + .02 if I[a] <= len(Zf) else False) and (J[b] < nv or J[b] >= ncol - 1 - nv): continue
            bm.faces.new((V[a][b], V[a][b + 1], V[a + 1][b + 1], V[a + 1][b]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - Vector((0, 1.3, -.15))) for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, mat(0x4c4b34, .95, 0, 0, .5))
    # bound edges and piped seams
    iz = 1 + min(range(len(Zf)), key=lambda i: abs(Zf[i] - DZ0)); ic = len(Y) + 2 if fine else len(Y); sm = 2 if fine else 1
    m.tube(G[0][nv:ncol - nv], .006, HEMC, seg=6, straight=True)
    for a in (lambda q: q, lambda q: q[::-1]):
        m.tube([a(G[i])[nv] for i in range(0, iz + 1)] + [a(G[iz])[j] for j in range(nv - 1, -1, -1)], .0055, HEMC, seg=6, straight=True); m.tube([a(G[i])[0] for i in range(iz, len(G) - (4 if fine else 1), 1)], .0065, HEMC, seg=6, straight=True)
        if fine: m.tube([a(G[i])[ic] + Vector((0, .002, 0)) for i in range(1, len(G) - 7)], .0042, HEMC, seg=5, straight=True)
    m.tube(G[-1], .0065, HEMC, seg=6, straight=True)
    if fine: m.tube([p + Vector((0, 0, -.002)) for p in G[-5]], .0042, HEMC, seg=5, straight=True)
def rows(a, b, step): n = max(1, round(abs(b - a) / step)); return [a + (b - a) * i / n for i in range(n + 1)]
def on_roof(m, x, z, o=.002): p, n, _, _ = m.cbvh.ray_cast(Vector((x, 3, z)), Vector((0, -1, 0))); return p + n * o, n
def on_side(m, s, y, z, o=.002): p, n, _, _ = m.cbvh.ray_cast(Vector((3 * s, y, z)), Vector((-s, 0, 0))); return (p + n * o, n) if p else (Vector((s * hx(y), y, z)), Vector((s, 0, 0)))
def rigging(m):
    """Straps, buckles and the rolled-up rear flap."""
    for x in (.415, -.415): # webbing over the bows
        Z = np.linspace(.44, -.695, 20 if not m.lod else 6); P = [on_roof(m, x, z) for z in Z]; strap(m, [(P[0][0] + Vector((0, -.045, .014)), (0, .1, 1))] + P + [(P[-1][0] + Vector((0, -.050, -.052)), (0, .3, -1)), (P[-1][0] + Vector((0, -.125, -.062)), (0, 0, -1))], .036); p, n = on_roof(m, x, .30); buckle(m, p, n, (0, 0, 1)); p, n = on_roof(m, x, -.60); buckle(m, p, n, (0, 0, 1))
    for s in (1, -1):
        for z in (-.375, -.62): # hem to hooks on the tub
            if s < 0 and z > -.5: continue
            P = [on_side(m, s, y, z) for y in (1.185, 1.12, 1.045)] + [((s * (W + .010), .985, z), (s, 0, 0)), ((s * (W + .010), .918, z), (s, 0, 0))]; strap(m, P, .028); buckle(m, P[2][0].lerp(Vector(P[3][0]), .4), (s, 0, 0), (0, 1, 0), .034); m.box(.010, .030, .040, GUNM, (s * (W + .010), .912, z), b=.003); m.tube([(s * (W + .014), .905, z - .012), (s * (W + .026), .915, z), (s * (W + .014), .905, z + .012)], .004, WORN, seg=5, per=3)
    # flap: a soft roll above the opening, tied twice
    P = []; n = 12 if not m.lod else 7
    for i, x in enumerate(np.linspace(-.495, .495, 19 if not m.lod else 6)): k = 1 + .05 * math.sin(i * 1.9) - (.16 if min(abs(x - .27), abs(x + .27)) < .03 else 0); y = 1.706 - .014 * math.cos(x / .5 * math.pi / 2) - .010; P.append([(x, y + math.sin(a) * .050 * k * (1 + .06 * math.sin(3 * a + i * .7)), -.806 + math.cos(a) * .046 * k) for a in np.arange(n) * TAU / n])
    solid(m, P, but(CANVAS, region='B') if not C else CANVAS)
    for s in m.sides(): m.tube([(.499, 1.686 + math.sin(a) * a * .0031, -.806 + math.cos(a) * a * .0029) for a in np.linspace(1, 15, 30)], .004, HEMC, seg=5, straight=True) if not m.lod else None
    for x in (-.27, .27): m.tube([(x, 1.690 + math.sin(a) * .0455, -.806 + math.cos(a) * .0425) for a in np.arange(14) * TAU / 14], .013, LEATH, seg=6, closed=True, straight=True, squash=(.3, 1)); buckle(m, (x, 1.690, -.852), (0, 0, -1), (0, 1, 0), .030); strap(m, [((x, 1.735, -.835), (0, .3, -1)), ((x, 1.775, -.775), (0, .4, -1)), ((x, 1.81, -.752), (0, 0, -1))], .024, LEATH)
def uppers(m):
    """Canvas door tops with clear windows, hanging over the scooped steel doors."""
    zf = lambda y: .462 - .122 * (y - 1.15); zs, ys = ([], []) if m.lod else (list(np.arange(-.26, .44, .05)), list(np.arange(1.0, 1.78, .055)))
    for s in m.sides():
        low = [(z, scoop(z) - .030) for z in np.linspace(DZ0 + .012, DZ1 - .012, 12 if not m.lod else 4)]; o = low + [(DZ1 - .006, 1.158), (zf(1.166) - .004, 1.166), (zf(1.784), 1.784), (DZ0 + .006, 1.784)]; w = rnd([(-.225, 1.215), (zf(1.215) - .080, 1.215), (zf(1.700) - .070, 1.700), (-.225, 1.700)], .045, 4 if not m.lod else 2)
        def f(z, y, d): e = min(z - DZ0, zf(y) - z, 1.784 - y, y - .96); b = smooth(0, .10, e); return (hx(y) + .004 - .014 * smooth(1.66, 1.77, y) + (.0115 * fbmr(z * 5.5 + 9 * s + y * 1.8, y * 2.4, 3.) + .005) * b + d, y, z)
        panel(m, o, CANVAS, .007, [w], b=.002, cut=(zs, ys), fn=f)
        ring(m, w, [(-.004, 0), (-.004, .004), (.016, .0045), (.018, 0)], HEMC) if False else sweep(m, [(Vector(f(z, y, .001)), Vector((0, 0, 0)) + Vector((0, (y - 1.4575), (z - .07))).normalized(), Vector((1, 0, 0))) for z, y in w], [(-.003, -.001), (-.003, .004), (.015, .004), (.018, -.001)], HEMC, closed=True)
        g = [(z + (z - .07) * .05, y + (y - 1.4575) * .05) for z, y in w]; panel(m, g, GLASS, .002, b=0, cut=(zs[::2], ys[::2]), fn=lambda z, y, d: (f(z, y, 0)[0] - .007 + d + .004 * fbmr(z * 5, y * 5, 21. + s), y, z))
        m.tube([f(z, y, .001) for z, y in low], .0055, HEMC, seg=5, straight=True); m.tube([f(z, y, .001) for z, y in ((DZ1 - .006, 1.06), (DZ1 - .006, 1.158), (zf(1.17) - .004, 1.168), (zf(1.45), 1.45), (zf(1.76), 1.76))], .0055, HEMC, seg=5, straight=True)
        if m.lod: continue
        for z in (-.245, -.06, .13, .335): y = scoop(z) - .012; q = f(z, y, .003); m.lathe([(.001, .006), (.009, .005), (.012, 0)][::-1], WORN, q, (0, 0, -math.pi / 2), seg=10)   # snap fasteners along the hem

# ---- inside -------------------------------------------------------------------------------------------------------
def cab(m):
    FL = mat(0x23251f, .85, .1, 0, .8); m.box(1.00, .02, 1.38, FL, (0, .600, -.075)); m.box(1.40, .55, .02, DASH, (0, .87, .595)); solid(m, [[(x, y, z) for x, y in ((-.50, .605), (.50, .605), (.50, .828), (.71, .828), (.71, 1.059), (-.71, 1.059), (-.71, .828), (-.50, .828))] for z in (-.778, -.758)], SAND); m.tube([(-.70, 1.060, -.768), (.70, 1.060, -.768)], .013, SAND, seg=8)
    for s in m.sides(): m.box(.205, .02, 1.262, FL, (.6005, .600, -.016), b=0)
    m.box(1.36, .20, .022, OLIVE, (0, 1.045, .425), (.12, 0, 0), b=.008); m.box(1.38, .025, .10, OLIVE, (0, 1.150, .455), b=.008); m.box(.30, .15, .012, GUNM, (.34, 1.055, .408), (.12, 0, 0), b=.004)
    for x, y, r in () if m.lod > 1 else ((.27, 1.075, .036), (.355, 1.075, .036), (.43, 1.09, .024), (.43, 1.03, .024), (.27, 1.012, .018), (.33, 1.012, .018)): m.lathe([(.001, .0), (r * .86, .0), (r * .9, .004), (r, .002), (r * 1.05, -.004)][::-1], BONE if r > .03 else WORN, (x, y, .398), (0, math.pi, 0), seg=18, axis='z')
    m.box(.26, .07, .012, BONE, (-.36, 1.065, .410), (.12, 0, 0), b=.003)
    for x in (-.34, .34): m.box(.38, .13, .34, GUNM, (x, .675, -.12), b=.02); seat(m, (x, .805, -.10), c=TAN, w=.46, head=False)
    m.box(.30, .20, .62, FL, (0, .67, .26), b=.05)
    if m.lod < 2: m.tube([(-.02, .76, .20), (.02, .98, .14)], .008, CHROME); m.sph(.022, BLACK, (.02, .985, .14), seg=10); m.tube([(-.09, .76, .10), (-.09, .90, .08)], .007, CHROME); m.sph(.017, BLACK, (-.09, .905, .08), seg=10)
    driver(m, (.34, .885, -.08), suit=0x4c4f33, helmet=0xc6a66c, stripe=0xcf5317, wheel=(0, .285, .385), wr=.185, tilt=-.85)
    for s in m.sides(): m.tube([(hx(y) - .036, y, DZ0 + .003) for y in (1.03, 1.40, 1.755)], .011, OLIVE, seg=8, straight=True); m.tube([(hx(1.755) - .036, 1.755, DZ0), (hx(1.755) - .036, 1.752, .20), (hx(1.755) - .036, 1.748, .40)], .011, OLIVE, seg=8, straight=True)
    # roll cage: carries the roof mount, doubles as tilt bows
    for z in (-.10, -.665):
        h = he(z) - .040; m.tube([(-.640, .62, z), (-.625, 1.55, z), (-.50, h, z), (0, h + cr(z) - .010, z), (.50, h, z), (.625, 1.55, z), (.640, .62, z)], .024, CAGE, seg=8, straight=True) if m.lod > 1 else m.tube([(-.640, .62, z), (-.640, 1.30, z), (-.612, 1.70, z), (-.545, h - .012, z), (-.40, h + .010, z), (0, h + cr(z) - .010, z), (.40, h + .010, z), (.545, h - .012, z), (.612, 1.70, z), (.640, 1.30, z), (.640, .62, z)], .024, CAGE, seg=10, per=4)
    for s in m.sides(): m.tube([(.50, 1.850, -.10), (.50, 1.840, -.665)], .020, CAGE, seg=8); m.tube([(.50, 1.850, -.10), (.545, 1.822, .39)], .016, CAGE, seg=8); m.tube([(.60, 1.70, -.10), (.55, 1.12, -.665)], .017, CAGE, seg=8)
def deck(m):
    """Open rear bed: chequer plate, turntable foot, a crate; sand channels as side boards."""
    PL = mat(0x4a4b45, .5, .6, 0, 1.); m.box(1.396, .016, .872, PL, (0, DECK - .008, -1.206), b=0)
    if not m.lod:
        bm = bmesh.new()
        for i in range(24):
            for j in range(15):
                x, z = -.665 + i * .0578, -1.605 + j * .057
                if math.hypot(x, z + 1.20) < .37: continue
                a = .7 if (i + j) % 2 else -.7; u, v = Vector((math.cos(a), 0, math.sin(a))) * .020, Vector((-math.sin(a), 0, math.cos(a))) * .006; c = Vector((x, DECK, z)); L = [bm.verts.new(c + p) for p in (u, v, -u, -v)]; t = [bm.verts.new(c + p * .55 + Vector((0, .0035, 0))) for p in (u, v, -u, -v)]
                for k in range(4): bm.faces.new((L[k], L[(k + 1) % 4], t[(k + 1) % 4], t[k]))
                bm.faces.new(t)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
        if sum(f.normal.y for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        m.add(bm, mat(0x77766c, .42, .75, 0, .9))
    m.lathe([(.372, 0), (.372, .012), (.352, .016), (.348, .034), (.30, .036), (.001, .036)], GUNM, (0, DECK, -1.20), seg=44); bolt(m, [((math.cos(a) * .360, DECK + .014, -1.20 + math.sin(a) * .360), (0, 1, 0)) for a in np.arange(12) * TAU / 12], r=.011, h=.010)
    m.lathe([(.12, .036), (.12, .044), (.001, .044)], GAP, (0, DECK, -1.20), seg=20)
    for s in m.sides():
        # sand channel, bolted to two stanchions
        y0, y1, z0, z1 = 1.078, 1.318, -1.625, -.800; H = [[(z0 + .055 + i * .0715 + math.cos(a) * .024, y0 + .048 + k * .072 + math.sin(a) * .024) for a in np.arange(10) * TAU / 10] for i in range(11) for k in range(3)] if not m.lod else [[(z0 + .08 + i * .167 + math.cos(a) * .050, (y0 + y1) / 2 + math.sin(a) * .050) for a in np.arange(6) * TAU / 6] for i in range(5)]
        panel(m, rnd([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], .012, 2), GALV, .005, H, b=0, fn=lambda z, y, d: (W + .024 + d, y, z))
        for y in (y0 + .002, y1 - .002): m.box(.024, .007, z1 - z0, GALV, (W + .014, y, (z0 + z1) / 2), b=.002)
        for z in (-1.50, -.93): m.box(.034, .33, .040, GUNM, (W - .006, 1.165, z), b=.005); bolt(m, [((W + .026, y, z), (1, 0, 0)) for y in (1.115, 1.284)], r=.011)
    # rocket crate behind the cab, left
    with m.at((.525, DECK + .092, -.905), (0, .03, 0)):
        m.box(.26, .165, .20, OLIVE, (0, -.006, 0), b=.008); m.box(.272, .034, .212, OLIVE, (0, .082, 0), b=.008)
        for x in (-.07, .07): m.box(.018, .19, .216, GUNM, (x, .004, 0), b=.003); m.box(.022, .036, .012, WORN, (x, .06, -.110), b=.003)

# ---- hung on the outside ----------------------------------------------------------------------------------------------
def kit(m):
    # left sill: shovel
    y, x = .572, W + .034; m.tube([(x, y, .19), (x + .004, y, -.12), (x, y, -.48)], [.0165, .0175, .0155], WOODH, seg=10, per=4); m.tube([(x, y, .30), (x, y, .17)], [.012, .0205], GUNM, seg=10)
    m.tube([(x, y - .010, -.475), (x, y - .050, -.525), (x, y - .050, -.575), (x, y + .050, -.575), (x, y + .050, -.525), (x, y + .010, -.475)], .008, GUNM, seg=6, straight=True); m.tube([(x, y - .048, -.573), (x, y + .048, -.573)], .0125, WOODH, seg=8)
    B = [[(x - .008 + .016 * (1 - (2 * v - 1) ** 2) * (.4 + .6 * u) + .010 * math.sin(u * 2.5), y + (v - .5) * w, z) for v in (0, .15, .5, .85, 1)] for u, z, w in ((0, .272, .040), (.12, .292, .150), (.4, .35, .168), (.75, .45, .158), (.93, .515, .110), (1, .545, .030))]; ogrid(m, B, mat(0x7d7f78, .42, .8, 0, 1.), lambda c: Vector((1, 0, 0)), sub=1, thick=.004)
    for z in (-.36, .06): m.box(.030, .075, .034, GUNM, (W + .012, y, z), b=.004); m.tube([(W + .010, y - .034, z), (x + .021, y - .018, z), (x + .024, y, z), (x + .021, y + .018, z), (W + .010, y + .034, z)], .013, LEATH, seg=6, per=3, squash=(.28, 1)); buckle(m, (x + .018, y, z), (1, 0, 0), (0, 1, 0), .026)
    m.box(.026, .10, .05, GUNM, (W + .008, y, .40), b=.004)
    # left quarter: filler cap
    z, y = -.485, .800; m.lathe([(.056, 0), (.056, .006), (.047, .012), (.045, .022), (.040, .026), (.001, .027)], WORN, (W + .001, y, z), (0, 0, -math.pi / 2), seg=24); m.box(.010, .016, .066, WORN, (W + .030, y, z), (.5, 0, 0), b=.004); m.tube([(W + .012, y - .05, z + .02), (W + .014, y - .085, z + .005), (W + .010, y - .07, z - .03)], .0028, WORN, seg=5, per=4)
    # right quarter: jerry can in its tray
    x, z = -(W + .100), -.478; jerry(m, (x, .862, z), (0, math.pi, 0), 0x4a4f30)
    m.box(.175, .012, .345, GUNM, (x, .634, z), b=.003); [m.box(.008, .055, .345, GUNM, (x + a, .660, z), b=.002) for a in (-.086, .086)]; [m.box(.175, .055, .008, GUNM, (x, .660, z + a), b=.002) for a in (-.170, .170)]
    for yy in (.80, .95): L = [(-(W + .006), yy, z - .182), (x - .090, yy, z - .176), (x - .090, yy, z + .176), (-(W + .006), yy, z + .182)]; strap(m, [(L[0], (0, 0, -1)), (Vector(L[0]).lerp(Vector(L[1]), .9), (-.1, 0, -1)), (L[1], (-1, 0, -1)), (Vector(L[1]).lerp(Vector(L[2]), .08), (-1, 0, -.1)), (Vector(L[1]).lerp(Vector(L[2]), .92), (-1, 0, .1)), (L[2], (-1, 0, 1)), (Vector(L[3]).lerp(Vector(L[2]), .9), (-.1, 0, 1)), (L[3], (0, 0, 1))], .026); buckle(m, (x - .092, yy, z + .05), (-1, 0, 0), (0, 0, 1), .032)
    # gun table on the left wing, blackout lamp and horn on the right
    m.box(.250, .014, .40, GUNM, (.632, .966, .930), b=.003); m.box(.215, .010, .35, WORN, (.632, .977, .930), b=.003); bolt(m, [((.632 + a * .108, .973, .930 + b * .18), (0, 1, 0)) for a in (-1, 1) for b in (-1, 0, 1)], r=.010)
    m.cyl(.010, .05, GUNM, (-.640, .985, 1.44), seg=8); m.lathe([(.001, -.040), (.024, -.036), (.036, -.012), (.038, .012), (.034, .014), (.032, .004), (.001, .004)], OLIVE, (-.640, 1.025, 1.45), seg=18, axis='z'); m.box(.040, .008, .006, HEADL, (-.640, 1.022, 1.456), b=0); m.box(.074, .006, .040, OLIVE, (-.640, 1.052, 1.460), (.25, 0, 0), b=.002)
def roofmount(m):
    x, z = 0, -.10; c = on_roof(m, 0, z)[0].y; t = 1.982; m.lathe([(.262, c - .035), (.262, t - .016), (.312, t - .016), (.316, t - .012), (.316, t - .003), (.313, t), (.262, t), (.258, t - .004), (.256, t - .010), (.001, t - .010)], GUNM, (x, 0, z), seg=44); P = [[Vector((x + math.cos(a) * q, 0, z + math.sin(a) * q)) for a in np.arange(33) * TAU / 32] for q in (.375, .368, .255)]; P = [[Vector((v.x, on_roof(m, v.x, v.z)[0].y + h, v.z)) for v in q] for q, h in zip(P, (.001, .007, .008))]; ogrid(m, P, but(LEATH, c=0x4b4a31), lambda c: Vector((0, 1, 0))); rivet(m, [((x + math.cos(a) * .352, on_roof(m, x + math.cos(a) * .352, z + math.sin(a) * .352)[0].y + .007, z + math.sin(a) * .352), (0, 1, 0)) for a in np.arange(20) * TAU / 20], r=.006)
    bolt(m, [((x + math.cos(a) * .288, t, z + math.sin(a) * .288), (0, 1, 0)) for a in np.arange(12) * TAU / 12 + .26], r=.010, h=.006)
def tail(m):
    for s in m.sides():
        # lamp box with a visor, red over amber
        x, y, z = .630, .640, ZT - .012; m.box(.118, .222, .050, OLIVE, (x, y, z - .012), b=.010); m.box(.126, .010, .078, OLIVE, (x, y + .114, z - .028), (-.10, 0, 0), b=.003)
        for yy, r, g in ((y + .042, .046, TAILL), (y - .064, .034, AMBER)): headlamp(m, x, yy, z - .048, r, back=True, glow=g, ring=WORN)
        m.box(.020, .075, .012, GUNM, (.43, .60, ZT - .012), b=.003)
        # mud flaps
        m.box(.250, .235, .010, RUBBER, (.690, .415, -1.605), (.10, 0, 0), b=.003); m.box(.250, .026, .018, WORN, (.690, .520, -1.592), b=.003)
    # bumperettes on the frame, pintle hook in the middle
    m.box(1.40, .105, .055, GUNM, (0, .470, ZT - .040), b=.010); m.box(1.40, .012, .080, GUNM, (0, .526, ZT - .036), b=.003); bolt(m, [((a, .470, ZT - .068), (0, 0, -1)) for a in (-.62, -.40, -.36, .36, .40, .62)], r=.012)
    P = ZT - .068; m.box(.135, .150, .018, WORN, (0, .470, P - .006), b=.006); bolt(m, [((a * .050, .470 + b * .056, P - .015), (0, 0, -1)) for a in (-1, 1) for b in (-1, 1)], r=.010); m.lathe([(.040, 0), (.034, .016), (.030, .040), (.034, .050)], GUNM, (0, .470, P - .012), (-math.pi / 2, 0, 0), seg=16)
    m.tube([(0, .462, P - .055), (0, .440, P - .085), (0, .443, P - .125), (0, .478, P - .142), (0, .510, P - .128)], [.030, .029, .027, .022, .013], GUNM, seg=10, per=4); m.box(.036, .024, .100, GUNM, (0, .520, P - .085), (-.12, 0, 0), b=.006); m.cyl(.009, .060, WORN, (0, .515, P - .050), axis='x', seg=8); m.tube([(.03, .515, P - .05), (.055, .47, P - .06), (.045, .415, P - .05)], .003, WORN, seg=5)
    for x in (-.165, .165): m.tor(.026, .008, WORN, (x, .425, ZT - .070), (0, 0, 0), seg=16, seg2=6, axis='x')
    plate(m, (.40, .470, ZT - .082), 'GOAT 019', (0, math.pi, 0), w=.34, h=.090)
    exhaust(m, [(-.50, .405, -.95), (-.45, .56, -1.10), (-.46, .56, -1.30), (-.52, .43, -1.52), (-.545, .395, -1.72)], .027, STEEL)
def chassis(m):
    DK = mat(0x24261f, .62, .35, 0, 1.); far = m.lod > 1
    for s in m.sides():
        rail = [(.345, .592, 1.70), (.345, .592, 1.04), (.352, .500, .66), (.40, .478, .40), (.40, .478, -.42), (.40, .600, -.78), (.40, .625, -1.10), (.40, .600, -1.45), (.40, .575, -1.66)]; solid(m, [[(x + a, y + b, z) for a, b in ((-.026, -.056), (.026, -.056), (.026, .056), (-.026, .056))] for x, y, z in rail], DK)
        for t, x in ((F, .345), (R, .415)): # leaf packs under the axle, shackles, dampers
            zc = t['z']
            for i in (range(5) if not far else (0, 3)): e = .43 - i * .075; q = lambda u: .356 + .115 * (u / .43) ** 2 - i * .0125; m.tube([(x, q(e), zc + e), (x, q(e * .5), zc + e * .5), (x, q(0), zc), (x, q(e * .5), zc - e * .5), (x, q(e), zc - e)] if not far else [(x, q(e), zc + e), (x, q(0), zc), (x, q(e), zc - e)], .026, GUNM, seg=6, per=2, squash=(.21, 1), straight=far)
            if far: continue
            m.cyl(.020, .066, WORN, (x, .474, zc + .43), axis='x', seg=10); m.cyl(.020, .066, WORN, (x, .474, zc - .43), axis='x', seg=10); [m.box(.010, .10, .032, GUNM, (x + a, .515, zc - .43), b=.003) for a in (-.032, .032)]
            m.box(.082, .014, .120, WORN, (x, .296, zc), b=.003); [m.tube([(x + a, .300, zc + b), (x + a, .462, zc + b), (x + a, .478, zc)], .007, WORN, seg=5, straight=True) for a in (-.034, .034) for b in (-.040, .040)]
            a, b = (x + .075, .375, zc - .05), (x + .035, .70 if t is F else .74, zc - .16); m.tube([a, Vector(a).lerp(Vector(b), .55)], .024, OLIVE, seg=10); m.tube([Vector(a).lerp(Vector(b), .5), b], .012, CHROME, seg=8)
            m.lathe([(.05, -.03), (.082, -.02), (.088, .03), (.06, .05)], GUNM, (t['x'] - .175, t['r'], zc), seg=16, axis='x')
    for t, xo in ((F, -.16), (R, -.06)):
        m.tube([(-t['x'] + .12, t['r'], t['z']), (t['x'] - .12, t['r'], t['z'])], .040, DK, seg=12); g = -1 if t is F else 1
        if far: m.sph(.132, DK if t is F else mat(0xb9b3a2, .6, .1, 0, 1.), (xo, t['r'], t['z']), seg=10); continue
        with m.at((xo, t['r'], t['z'])): m.lathe([(.001, -.118), (.055, -.112), (.100, -.085), (.128, -.030), (.132, .010), (.128, .018), (.110, .050), (.070, .095), (.045, .135), (.042, .150), (.001, .152)], mat(0x3a3d33, .5, .5, 0, 1.) if t is F else mat(0xb9b3a2, .6, .1, 0, 1.), (0, 0, 0), (0, 0 if g > 0 else math.pi, 0), seg=28, axis='z'); m.lathe([(.128, -.034), (.141, -.032), (.141, -.018), (.128, -.016)], DK, (0, 0, 0), (0, 0 if g > 0 else math.pi, 0), seg=28, axis='z'); bolt(m, [((math.cos(a) * .118, math.sin(a) * .118, -g * .058), (math.cos(a) * .5, math.sin(a) * .5, -g)) for a in np.arange(10) * TAU / 10], r=.008); m.cyl(.012, .010, WORN, (0, -.02, -g * .116), axis='z', seg=6)
    for z, y in ((1.42, .592), (.58, .49), (-.10, .478), (-.62, .54), (-1.58, .59)): m.box(.74, .070, .055, DK, (0, y, z), b=0)
    m.cushion(.36, .30, .66, DK, (0, .66, 1.12), k=.2, sub=0); m.cushion(.30, .13, .44, DK, (0, .47, 1.02), k=.3, sub=0); m.cushion(.26, .24, .50, DK, (0, .52, .52), k=.3, sub=0); m.cushion(.34, .22, .28, DK, (-.06, .455, .10), k=.25, sub=0)
    m.tube([(-.16, F['r'] + .01, F['z'] - .15), (-.14, .455, .24)], .023, WORN, seg=10); m.tube([(-.06, R['r'] + .01, R['z'] + .15), (-.05, .455, -.04)], .023, WORN, seg=10)
    if not far: m.tube([(-.56, .425, F['z'] - .14), (.56, .425, F['z'] - .14)], .014, WORN, seg=8); m.tube([(.30, .50, F['z'] + .20), (-.42, .435, F['z'] + .16)], .013, WORN, seg=8)
    m.cushion(.20, .17, .62, GUNM, (.55, .565, -.14), k=.2, sub=0)   # tank under the driver's seat
    m.lathe([(.001, -.22), (.05, -.21), (.062, -.19), (.062, .19), (.05, .21), (.001, .22)], mat(0x5a4a3c, .7, .5, 0, 1.), (-.52, .425, -.10), seg=16, axis='z'); m.tube([(-.20, .55, .95), (-.42, .44, .62), (-.52, .425, .10)], .025, STEEL, seg=8); m.tube([(-.52, .425, -.30), (-.51, .405, -.72), (-.50, .405, -.95)], .025, STEEL, seg=8)

# ---- pieces that can be shot off -------------------------------------------------------------------------------------
def launcher(m):
    L = 'part:launcher'; OL, SD, GM, WN, OR, BK = [but(q, layer=L) for q in (mat(0x474b2e, .55, .1, 0, .8), mat(0xb08a52, .52, .1, 0, .8), GUNM, WORN, ORANGE, GAP)]; z0 = -1.20; c = Vector((0, 1.885, z0)); tilt = math.radians(25)
    with relayer(m, L):
        # turntable, welded pedestal, yoke
        m.lathe([(.001, 1.002), (.335, 1.002), (.340, 1.008), (.340, 1.034), (.330, 1.042), (.24, 1.046), (.001, 1.046)], GM, (0, 0, z0), seg=44); m.lathe([(.341, 1.012), (.349, 1.014), (.349, 1.028), (.341, 1.030)], WN, (0, 0, z0), seg=44)
        P = [[(x * w, y, z0 + z * d + o) for x, z in rnd([(-1, -1), (1, -1), (1, 1), (-1, 1)], .16, 2)] for y, w, d, o in ((1.046, .222, .215, 0), (1.10, .214, .205, 0), (1.40, .150, .150, -.01), (1.470, .150, .150, -.01))]; solid(m, P, OL)
        m.box(.10, .16, .012, GM, (0, 1.25, z0 - .196), (-.17, 0, 0), b=.004); bolt(m, [((a * .036, 1.25 + b * .064, z0 - .200 + b * .011), (0, .1, -1)) for a in (-1, 1) for b in (-1, 1)], WN, .006); m.box(.32, .030, .004, OR, (0, 1.375, z0 - .165), (-.17, 0, 0), b=0) if False else None
        for a in (0, 1, 2, 3): # gussets
            with m.at((0, 0, z0), (0, a * math.pi / 2, 0)): m.plate([(.18, 1.044), (.310, 1.044), (.305, 1.060), (.200, 1.200), (.17, 1.200)], .014, OL, b=.003)
        m.box(.62, .052, .200, OL, (0, 1.490, z0 - .01), b=.012)
        for s in m.sides():
            o = rnd([(-.105, 1.468), (.085, 1.468), (.072, 1.76, .1), (.062, 1.90, .06), (.0, 1.962, .055), (-.062, 1.90, .06), (-.085, 1.76, .1)], .012, 4 if not m.lod else 2); h = rnd([(-.048, 1.560), (.036, 1.560), (.030, 1.740), (-.040, 1.740)], .028, 3); panel(m, o, OL, .022, [h] if not m.lod else [], b=.005, fn=lambda z, y, d: (.312 + d, y, z0 + z)); m.lathe([(.055, 0), (.055, .012), (.040, .020), (.022, .020), (.020, .030), (.001, .031)], WN, (.311, c.y, z0), (0, 0, -math.pi / 2), seg=22); bolt(m, [((.324, c.y + math.cos(a) * .042, z0 + math.sin(a) * .042), (1, 0, 0)) for a in np.arange(6) * TAU / 6], r=.006)
        # elevation jack
        a, b = Vector((0, 1.185, z0 + .235)), Vector((0, 1.772, z0 + .275)); m.tube([a, a.lerp(b, .62)], .030, OL, seg=14); m.tube([a.lerp(b, .62), a.lerp(b, .66)], .036, GM, seg=14); m.tube([a.lerp(b, .6), b], .017, CHROME, seg=10); m.box(.055, .070, .07, GM, (0, 1.165, z0 + .215), b=.008); m.cyl(.012, .09, WN, a, axis='x', seg=8)
        m.lathe([(.001, 0), (.062, 0), (.066, .006), (.062, .012), (.001, .012)], GM, (.075, 1.30, z0 + .238), (0, 0, -math.pi / 2), seg=18) if False else None
        # the pack: 3 rows of 4 tubes in two pierced frames
        with m.at(c, (-tilt, 0, 0)):
            X, Y, r, l = [(-.183 + i * .122) for i in range(4)], (-.120, 0, .120), .0525, .43; hole = lambda x, y, r, n: [(x + math.cos(i / n * TAU) * r, y + math.sin(i / n * TAU) * r) for i in range(n)]; o = rnd([(-.258, -.196), (.258, -.196), (.258, .196), (-.258, .196)], .030, 3); n = 14 if not m.lod else 8
            for z in (.300, -.285): panel(m, o, OL, .024, [hole(x, y, r + .001, n) for x in X for y in Y] if not m.lod else [], b=.004, p=(0, 0, z))
            if not m.lod: panel(m, [(x * .985, y * .98) for x, y in o], OL, .012, [hole(x, y, r + .001, n) for x in X for y in Y], b=.002, p=(0, 0, .01))
            for x in X:
                for y in Y:
                    f = l + .012 * math.sin(x * 40 + y * 31)
                    m.lathe([(r * .86, -l + .05), (r * .86, -l), (r, -l), (r + .0045, -l + .006), (r + .0045, -l + .030), (r, -l + .034), (r, l - .034), (r + .0045, l - .030), (r + .0045, l - .004), (r, l), (r * .86, l), (r * .86, l - .10)] if not m.lod else [(r * .86, -l + .03), (r * .9, -l), (r, -l + .004), (r, l - .004), (r * .9, l), (r * .86, l - .06)], SD, (x, y, 0), seg=16, axis='z')
                    m.lathe([(r * .82, l - .09), (r * .82, f - .010), (r * .72, f + .030)], GM, (x, y, 0), seg=12, axis='z'); m.lathe([(r * .74, f + .026), (r * .52, f + .060), (r * .22, f + .084), (.001, f + .090)], OR, (x, y, 0), seg=12, axis='z')
                    m.lathe([(.001, -l + .010), (r * .30, -l + .012), (r * .42, -l + .004), (r * .50, -l + .014), (r * .87, -l + .018)], GM, (x, y, 0), seg=12, axis='z'); m.lathe([(r * .60, -l - .002), (r * .84, -l - .003), (r * .86, -l + .012)] if not m.lod else [(r * .56, -l - .002), (r * .92, -l - .003)], OR, (x, y, 0), seg=12, axis='z')
            for s in m.sides(): m.box(.012, .250, .560, OL, (.255, 0, .007), b=.004); m.box(.018, .045, .60, OL, (.258, .150, .007), b=.005); m.box(.018, .045, .60, OL, (.258, -.150, .007), b=.005); m.cyl(.032, .060, WN, (.285, 0, 0), axis='x', seg=16)
            for s in m.sides(): sign(m, s, 'HORNS', .105, but(BONE, layer=L), (.2622, .000, .178), (0, math.pi / 2, 0), t=.003, w=.205, font=STEN) if not m.lod else None
            m.box(.10, .060, .080, GM, (0, .222, -.235), b=.008); m.tube([(-.02, .215, .03), (-.02, .245, .03), (.02, .245, .03), (.02, .215, .03)], .007, WN, seg=6, straight=True)
            m.box(.20, .012, .055, OL, (0, .200, .03), b=.003)
            if not m.lod: # firing leads to the tube ends
                for i, x in enumerate(X): m.tube([(x * .25, .240, -.272), (x * .6, .225, -.33), (x, .192, -.385), (x, .175, -.42)], .0035, but(HOSE, layer=L), seg=5, per=3)
        m.tube([(.03, 1.975, z0 - .33), (.10, 1.90, z0 - .42), (.21, 1.66, z0 - .34), (.17, 1.45, z0 - .21), (.12, 1.30, z0 - .19)], .011, but(HOSE, layer=L), seg=7, per=5)
        # layer's sight on the left cheek
        m.box(.030, .10, .050, GM, (.350, 1.985, z0 - .02), b=.006); m.tube([(.350, 2.03, z0 - .09), (.350, 2.06, z0 + .05)], .018, GM, seg=10); m.lathe([(.001, 0), (.015, .001)], but(LENS, layer=L, c=0x6a88a0, R=.05), (.350, 2.0305, z0 - .0945), (math.pi + .2, 0, 0), seg=10, axis='z')
STEN = os.path.join(ROOT, 'fonts', 'saira-stencil-one-latin-400-normal.woff2')
def spare(m):
    x, y, z = -.262, 1.122, ZT - .150
    with relayer(m, 'part:spare'):
        with m.at((x, y, z), (0, math.pi / 2, 0)): tyre(m, R['r'], .235, True)
        m.box(.30, .055, .030, GUNM, (x, y, ZT - .020), b=.006); m.box(.055, .30, .030, GUNM, (x, y, ZT - .020), b=.006); m.cyl(.060, .05, GUNM, (x, y, ZT - .050), axis='z', seg=16)
        for a in np.arange(3) * TAU / 3 + .5: m.cyl(.011, .05, WORN, (x + math.cos(a) * .070, y + math.sin(a) * .070, z - .075), axis='z', seg=6)
        m.box(.10, .022, .012, WORN, (x, y, z - .098), (0, 0, .6), b=.004); m.cyl(.016, .03, WORN, (x, y, z - .088), axis='z', seg=8)
def bumper(m):
    BM = mat(0x2f3324, .52, .35, 0, .8)
    with relayer(m, 'part:bumper'):
        prof = [(.512, 1.722), (.500, 1.734), (.500, 1.786), (.514, 1.802), (.654, 1.802), (.668, 1.786), (.668, 1.734), (.656, 1.722)]; st = [(-.780, -.034, .90), (-.768, -.028, 1), (-.64, 0, 1), (.64, 0, 1), (.768, -.028, 1), (.780, -.034, .90)]
        solid(m, [[(x, .584 + (y - .584) * k, 1.762 + (z - 1.762) * k + dz) for y, z in prof] for x, dz, k in st], BM); bolt(m, [((a, y, 1.803), (0, 0, 1)) for a in (-.375, -.315, .315, .375) for y in (.548, .620)], r=.012)
        for s in m.sides():
            # ram post: box section, chamfered crown, bare wear strip, gusset behind
            o = [(1.800, .455), (1.800, 1.080), (1.832, 1.092), (1.886, 1.030), (1.886, .480), (1.868, .455)]; solid(m, [[(.530 + x, .7735 + (y - .7735) * k, 1.843 + (z - 1.843) * k) for z, y in o] for x, k in ((-.043, .975), (-.038, 1), (.038, 1), (.043, .975))], BM)
            m.box(.050, .500, .010, WORN, (.530, .752, 1.887), b=.003); m.plate([(1.735, .660), (1.805, .660), (1.805, .940), (1.785, .940)], .014, BM, (.530, 0, 0), (0, -math.pi / 2, 0), b=.003) if s > 0 else m.plate([(1.735, .660), (1.805, .660), (1.805, .940), (1.785, .940)], .014, BM, (.530, 0, 0), (0, -math.pi / 2, 0), b=.003)
            bolt(m, [((.530, y, 1.892), (0, 0, 1)) for y in (.545, .752, .960)], r=.010)
            # shackle and frame bracket
            m.box(.030, .080, .060, BM, (.690, .575, 1.815), b=.010); m.tube([(.690 - .034, .578, 1.838), (.690 - .040, .540, 1.858), (.690, .506, 1.868), (.690 + .040, .540, 1.858), (.690 + .034, .578, 1.838)], .012, ORANGE, seg=9, per=4); m.cyl(.013, .100, WORN, (.690, .580, 1.838), axis='x', seg=8)
            # winch end housings
            m.box(.014, .150, .120, BM, (.165, .742, 1.775), b=.004); m.lathe([(.001, 0), (.040, .001), (.058, .010), (.060, .016), (.060, .150), (.054, .158), (.001, .160)], GUNM, (.172, .742, 1.775), (0, 0, -math.pi / 2), seg=22); [m.lathe([(.060, a), (.066, a + .003), (.066, a + .010), (.060, a + .013)], GUNM, (.172, .742, 1.775), (0, 0, -math.pi / 2), seg=22) for a in (.045, .070, .095, .120)] if not m.lod else None
            m.box(.020, .110, .018, BM, (.120, .742, 1.858), b=.004); m.cyl(.011, .096, CHROME, (.092, .742, 1.862), seg=10)
        m.tube([(-.49, .838, 1.842), (.49, .838, 1.842)], .021, BM, seg=12)
        m.cyl(.034, .32, STEEL, (0, .742, 1.775), axis='x', seg=14); m.tube([(-.145 + .29 * i / 44, .742 + .046 * math.sin(i * .95), 1.775 + .046 * math.cos(i * .95)) for i in range(45)], .0095, BRASS, seg=5, straight=True) if not m.lod else m.cyl(.050, .29, BRASS, (0, .742, 1.775), axis='x', seg=10)
        for y in (.700, .784): m.cyl(.011, .19, CHROME, (0, y, 1.866), axis='x', seg=10)
        m.box(.46, .012, .13, BM, (0, .672, 1.775), b=.003); m.tube([(.03, .730, 1.862), (.10, .712, 1.888), (.35, .640, 1.880), (.655, .582, 1.872)], .0065, BRASS, seg=6); m.box(.022, .030, .050, ORANGE, (.645, .584, 1.872), b=.006)
        # wire cutter: angle bar with a toothed hook, stayed to the cross tube
        a, b = Vector((0, .668, 1.752)), Vector((0, 1.880, 1.668)); d = (b - a).normalized(); f = Vector((0, d.z, -d.y)) * -1; u = Vector((1, 0, 0)); sweep(m, [(a, u, f), (b, u, f)], [(-.020, .018), (-.020, -.018), (-.013, -.018), (-.013, .011), (.020, .011), (.020, .018)], BM); m.box(.10, .012, .07, BM, (0, .674, 1.752), b=.003); bolt(m, [((x, .680, 1.752 + z), (0, 1, 0)) for x in (-.036, .036) for z in (-.02, .02)], r=.008)
        H = [(1.655, 1.860), (1.700, 1.860), (1.704, 1.900), (1.722, 1.912), (1.728, 1.935), (1.742, 1.940), (1.748, 1.962), (1.790, 2.012), (1.772, 2.026), (1.690, 1.990), (1.655, 1.930)]; panel(m, [(-z, y) for z, y in H], WORN, .010, b=.002, fn=lambda z, y, q: (-.005 - q - .010 + .005, y, -z)); bolt(m, [((-.012, y, 1.680), (-1, 0, 0)) for y in (1.880, 1.930)], r=.008)
        for s in m.sides(): m.tube([(.008, 1.300, 1.705), (.285, .850, 1.838)], .0085, BM, seg=7); m.box(.030, .030, .030, BM, (.285, .848, 1.838), b=.005)

# ---- wheels ------------------------------------------------------------------------------------------------------------
def tyre(m, r, w, plain=False):
    """Bar-tread military tyre on a split steel rim, outer face +x."""
    h = w / 2; ir = r * .535; X = 'x'; g = .024; n = 18
    prof = [(ir - .010, -h * .66), (ir + .006, -h * .80), (lerp(ir, r, .22), -h * .97), (lerp(ir, r, .48), -h * 1.03), (lerp(ir, r, .72), -h * 1.0), (r * .925, -h * .93), (r - g, -h * .80), (r - g + .002, 0), (r - g, h * .80), (r * .925, h * .93), (lerp(ir, r, .72), h * 1.0), (lerp(ir, r, .48), h * 1.03), (lerp(ir, r, .22), h * .97), (ir + .006, h * .80), (ir - .010, h * .66)]
    if m.lod: prof = [prof[i] for i in (0, 2, 4, 5, 6, 8, 9, 10, 12, 14)]
    Model.lathe(m, prof, RUBBER, seg=48, axis=X)
    if not m.lod:
        for y in (.16, .60): Model.tor(m, lerp(ir, r, y), .0035, RUBBER, (h * (.955 if y < .3 else 1.018), 0, 0), axis=X, seg=48, seg2=5)
    # bars: from past the centre line over the shoulder and down the wall
    bm = bmesh.new(); L = [(-.020, r - g - .004), (-.020, r - .001), (h * .72, r), (h * .93, r - .010), (h * 1.035, r - .042), (h * 1.055, r * .845), (h * .98, r * .840), (h * .86, r - g - .012)] if not m.lod else [(-.020, r - g), (-.020, r), (h * .85, r - .002), (h * 1.05, r * .87), (h * .9, r * .86)]
    for i in range(n):
        for s in (1, -1):
            a0 = (i + (.5 if s < 0 else 0)) / n * TAU; V = []
            for q, k in ((-.105, .0), (-.092, 1), (.092, 1), (.105, .0)) if not m.lod else ((-.10, 1), (.10, 1)):
                row = []
                for j, (x, y) in enumerate(L): y2 = y - (.006 * (1 - k) if 0 < j < len(L) - 1 else 0); a = a0 + q + (x / h) * .055 * (1 if s > 0 else 1); row.append(bm.verts.new((x * s, math.cos(a) * y2, math.sin(a) * y2)))
                V.append(row)
            nl = len(L)
            for A_, B_ in zip(V, V[1:]):
                for j in range(nl - 1): bm.faces.new((A_[j], A_[j + 1], B_[j + 1], B_[j]) if s > 0 else (B_[j], B_[j + 1], A_[j + 1], A_[j]))
            bm.faces.new(V[0][::-1] if s > 0 else V[0]); bm.faces.new(V[-1] if s > 0 else V[-1][::-1])
    bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, RUBBER)
    # split rim: lock ring, well, pierced disc, driving flange
    RM = mat(0xb48d53, .50, .15, 0, .9); m.lathe([(ir - .010, -h * .78), (ir - .038, h * .10), (ir - .006, h * .66), (ir + .010, h * .82), (ir - .010, h * .86), (ir - .046, h * .30)] if m.lod else [(ir - .020, -h * .76), (ir + .004, -h * .78), (ir + .002, -h * .66), (ir - .030, -h * .5), (ir - .038, h * .10), (ir - .022, h * .52), (ir - .006, h * .66), (ir + .010, h * .78), (ir + .010, h * .86), (ir + .002, h * .885), (ir - .010, h * .86), (ir - .018, h * .70), (ir - .040, h * .44), (ir - .048, h * .30)], RM, seg=44 if not m.lod else 32, axis=X)
    if not m.lod: m.lathe([(ir + .003, h * .80), (ir + .009, h * .91), (ir - .006, h * .93), (ir - .010, h * .82)], WORN, seg=44, axis=X)
    m.lathe([(ir - .046, h * .20), (ir - .050, h * .34), (ir * .74, h * .46), (ir * .60, h * .60), (ir * .50, h * .63), (ir * .40, h * .56), (ir * .30, h * .54), (ir * .10, h * .54)] if not m.lod else [(ir - .046, h * .26), (ir * .74, h * .46), (ir * .55, h * .62), (ir * .30, h * .55)], RM, seg=40 if not m.lod else 28, axis=X); m.lathe([(ir - .05, -h * .30), (ir * .2, -h * .36)], IRON, seg=20, axis=X)
    for i in range(8 if not m.lod else 0):
        with m.at(r=((i + .5) / 8 * TAU, 0, 0)): m.lathe([(.020, -.006), (.0245, .001), (.0215, .004), (.017, .0025), (.001, .0015)], RM, (h * .515, ir * .74, 0), (0, 0, .30), seg=12, axis=X) if False else m.lathe([(.023, -.002), (.020, .0035), (.017, .001), (.001, .0008)], GAP, (h * .468, ir * .725, 0), (0, 0, .42), seg=12, axis=X)
    HB = mat(0x474b2e, .5, .2, 0, .8); m.lathe([(ir * .34, h * .50), (ir * .34, h * .66), (ir * .30, h * .72), (ir * .22, h * .74), (ir * .20, h * .98), (ir * .16, h * 1.04), (.001, h * 1.05)] if not m.lod else [(ir * .34, h * .50), (ir * .30, h * .72), (ir * .20, h * .98), (.001, h * 1.05)], HB, seg=24, axis=X)
    for i in range(6):
        with m.at(r=((i + .5) / 6 * TAU, 0, 0)): m.cyl(.007, .012, WORN, (h * .745, ir * .27, 0), axis=X, seg=6, b=0) if not m.lod else None
    for i in range(0 if m.lod else 5 if not plain else 3):
        with m.at(r=(i / (5 if not plain else 3) * TAU, 0, 0)): m.cyl(.0125, .026, WORN, (h * .64, ir * .43, 0), axis=X, seg=6, b=.003)
    if not plain: m.lathe([(.001, -h * .80), (ir * .70, -h * .80), (ir * .79, -h * .66), (ir * .80, -h * .36), (ir - .040, -h * .32), (ir - .019, -h * .755)], GUNM, seg=24, axis=X)
def wheels(m):
    for n, t in (('wf', F), ('wr', R)):
        with relayer(m, n): tyre(m, t['r'], t['w'])
def make(lod):
    m = Jeep('ibex', A, lod); only = os.environ.get('ONLY'); tub(m); doors(m); wing(m); bonnet(m); face(m); screen(m)
    canvas(m); rigging(m); uppers(m)
    with light(m): cab(m); chassis(m); bay(m)
    deck(m); kit(m); roofmount(m); tail(m); launcher(m); spare(m); bumper(m)
    if os.environ.get('FAST'):
        L = m.build(ao=0)
        for n in ('wf', 'wr'): w = Jeep(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ao=0)
        return L
    L = m.build()
    for n in ('wf', 'wr'): w = Jeep(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25)
    return L
def placed(L): return place(L, F, R)
