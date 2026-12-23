"""Grey Wolf: a late-sixties fastback with a coke-bottle waist, crowned wings and a blown V8."""
from parts import *
from hornet import Lite, Coach, finish, sweep, rpoly, LIGHT
A = dict(z0=-2.42, z1=2.40, y1=1.46, w=1.04)
F = dict(x=.80, z=1.46, r=.365, w=.27); R = dict(x=.80, z=-1.36, r=.40, w=.36)
VIEWS = [((3.4, 1.5, 4.6), (0, .6, .2), 36), ((-3.6, 1.7, -4.4), (0, .6, -.2), 36), ((5.6, .8, .0), (0, .62, 0), 40), ((.9, .75, 4.0), (.25, .6, 1.8), 34)]
ALU, RED = mat(0xc4c7ca, .26, .95), 0xe2561d
# ---- lines of the body, all over z ------------------------------------------------------------------------------------
hw = keys((-2.38, .858), (-2.18, .896), (-1.90, .948), (-1.58, .980), (-1.28, .984), (-.98, .958), (-.62, .908), (-.20, .878), (.30, .876), (.75, .896), (1.10, .924), (1.46, .944), (1.82, .936), (2.12, .912), (2.36, .880)) # half width at the feature line: waist at the doors, haunch over the rear wheels
belt = keys((-2.38, .932), (-2.10, .962), (-1.80, .986), (-1.42, 1.000), (-1.08, .978), (-.72, .930), (-.32, .892), (.10, .880), (.50, .884), (.90, .902), (1.25, .922), (1.52, .925), (1.85, .908), (2.14, .874), (2.36, .826)) # top of haunch, door and wing
line = keys((-2.38, .815), (-1.90, .800), (-1.36, .790), (-.70, .735), (.10, .700), (.80, .712), (1.46, .742), (2.00, .738), (2.36, .728)) # feature line
bot = keys((-2.38, .375), (-2.10, .300), (-1.60, .245), (-.80, .236), (1.00, .236), (1.75, .250), (2.36, .300))
roof = keys((-1.90, .992), (-1.52, 1.092), (-1.10, 1.206), (-.66, 1.288), (-.22, 1.316), (.16, 1.290), (.52, 1.140), (.90, .952))
railx = keys((-1.90, .800), (-1.50, .742), (-1.10, .690), (-.66, .662), (-.20, .655), (.18, .645), (.52, .690), (.90, .742))
ARCH = ((F['z'], F['r'] + .005, .403, .960, .924), (R['z'], R['r'] + .005, .437, 1.002, .957)) # wheel openings: z, y, radius, half width there, end of the wide inner well
class Coupe(Lite):
    """Wheel wells wider inside than their mouth in the skin, so the arch sits close to the tyre and the wheel can still travel. Bars get ten sides or more: with eight every facet turns into an edge."""
    def tube(self, pts, rad, m, seg=12, per=8, **k):
        q = max(rad) if isinstance(rad, (list, tuple)) else rad
        if self.lod or q < .011: return super().tube(pts, rad, m, seg, per, **k)
        Model.tube(self, pts, rad, m, clamp(seg, 10, 12) if q < .03 else clamp(seg, 12, 16), min(per, 5), **k)
    def trim(self, L, rad):
        """Window frames cross the ends of shut lines: points that sank into the groove go, crowded ones merge."""
        Q = []
        for p in L:
            if self.bvh.find_nearest(p)[3] < .005 and (not Q or (p - Q[-1]).length > .013): Q.append(p)
        if len(Q) > 3 and (Q[0] - Q[-1]).length < .013: Q.pop()
        return Model.trim(Q if len(Q) > .6 * len(L) else L, rad)
    def cut(self, bm, rad, w, p, m, seg=56):
        c = bmesh.new(); n = seg // (2 if self.lod else 1); a, b, q = abs(p[0]) - w / 2, next(t[4] for t in ARCH if t[2] == rad), 1 if p[0] > 0 else -1; E = []
        for i in range(n): # the wide part stays behind the skin all the way down to the sill
            t = i / n * TAU; H = [self.hit((3, p[1] + math.sin(t) * r, p[2] + math.cos(t) * r), (-1, 0, 0))[0] for r in (rad - .005, rad + .018, rad + .036)]; E.append(max(a + .06, min([b] + [h.x - .028 if h else 0 for h in H])))
        E = [min(E[i - 1], E[i], E[(i + 1) % n]) for i in range(n)]; V = [[c.verts.new((q * x[i], p[1] + math.sin(i / n * TAU) * r, p[2] + math.cos(i / n * TAU) * r)) for i in range(n)] for x, r in (([a] * n, rad + .032), (E, rad + .032), (E, rad), ([1.3] * n, rad))]
        for S, T in zip(V, V[1:]): [c.faces.new((S[i], S[(i + 1) % n], T[(i + 1) % n], T[i])) for i in range(n)]
        c.faces.new(V[0]); c.faces.new(V[-1]); bmesh.ops.recalc_face_normals(c, faces=c.faces[:]); k = self.slot(m)
        for f in c.faces: f.material_index = k
        me, mc = bpy.data.meshes.new('b'), bpy.data.meshes.new('c'); bm.to_mesh(me); c.to_mesh(mc); c.free(); o, oc = bpy.data.objects.new('b', me), bpy.data.objects.new('c', mc)
        for i in range(len(self.mats)): t = bpy.data.materials.get(f'M{i}') or bpy.data.materials.new(f'M{i}'); me.materials.append(t); mc.materials.append(t)
        for t in (o, oc): bpy.context.collection.objects.link(t)
        t = o.modifiers.new('b', 'BOOLEAN'); t.operation = 'DIFFERENCE'; t.object = oc; t.solver = 'EXACT'; t.material_mode = 'INDEX'; out = bmesh.new(); out.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh())
        for t in (o, oc): bpy.data.objects.remove(t)
        for t in (me, mc): bpy.data.meshes.remove(t)
        bm.free(); return out
def swell(z, y, x):
    for cz, cy, r, t, _ in ARCH: x = lerp(x, max(x, t), .97 * (1 - smooth(r + .020, r + .21, math.hypot(z - cz, y - cy))))
    return x
Z = [-2.38, -2.31, -2.14, -1.98, -1.86, -1.72, -1.60, -1.42, -1.24, -1.08, -.98, -.82, -.66, -.52, -.42, -.16, .18, .40, .66, .90, 1.02, 1.18, 1.36, 1.56, 1.74, 1.92, 2.08, 2.20, 2.30, 2.345]
def ring(z):
    """Half section, 19 points: 0-6 floor, 7-12 flank, 13-18 top."""
    W, by, yb, yc = hw(z), belt(z), bot(z), line(z); nose, tail = smooth(2.08, 2.32, z), smooth(-2.08, -2.33, z); h = lambda t: lerp(yb, yc, t)
    L = [(W * f, yb) for f in (0, .22, .43, .62, .80)] + [(W - .085, yb + .003), (W - .055, yb + .024)]
    S = [(W - .034, yb + .080), (W - .028, h(.42)), (W - .032, h(.72)), (W - .005, yc - .036), (W - .002, yc + .034), (W - .056 - .022 * (1 - smooth(.15, .75, abs(z + 1.40))), by - .004)]
    for i, y in ((2, .497), (3, .575), (4, .655), (5, .737)): S[i - 1] = (S[i - 1][0], lerp(S[i - 1][1], y, nose))
    for i, y in ((2, .520), (3, .604), (4, .712), (5, .820)): S[i - 1] = (S[i - 1][0], lerp(S[i - 1][1], y, tail))
    S = [(swell(z, y, x), y) for x, y in S]
    if -1.80 < z < .91: # cabin
        t = roof(z); x = railx(z); g = smooth(by + .02, by + .28, t); T = [(W - .108, by + .010), (x + .014, lerp(by + .018, t - .058, g)), (x - .054, lerp(by + .022, t - .022, g)), (x * .66, t - .009 * g - .004), (x * .33, t - .002), (0, t)]
    elif z > 0: # bonnet: crowned wings, a valley, then the raised centre with its two ridges
        u = smooth(.94, 1.18, z) * lerp(1, .40, smooth(1.95, 2.32, z)); T = [(W - .092, by + .010 + .010 * u), (.700 - .03 * nose, by - .016 * u), (.550, by - .016 * u), (.468, by + .036 * u), (.24, by + .046 * u), (0, by + .050 * u)]
    else: # boot with a ducktail
        k = smooth(-2.20, -2.34, z); T = [(W - .118, by + .010 + .020 * k), (.68, by + .010 + .030 * k), (.51, by + .013 + .034 * k), (.35, by + .016 + .036 * k), (.18, by + .018 + .037 * k), (0, by + .019 + .037 * k)]; S[5] = (S[5][0], S[5][1] + .008 * k)
    q = []
    for i, (x, y) in enumerate(L + S + T):
        b = 1 - (x / W) ** 2; d = 0
        if nose: d = nose * (.050 * b + .026 * smooth(.50, .86, y) - .034 * (1 - smooth(.30, .52, y)))
        if tail: d = tail * (-.026 * b + .075 * (1 - smooth(.36, .60, y)) - .014 * smooth(.84, .95, y))
        if i >= 13 and .1 < z < .95: d = .100 * (1 - (x / .8) ** 2) * smooth(.1, .5, z)
        if i >= 13 and -1.8 < z < -.6: d = -.055 * (1 - (x / .8) ** 2) * smooth(-.6, -1.0, z)
        q.append((x, y, z + d))
    return q
def arch(m, cz, cy, r, w, out, y0=.284, inn=.03):
    """Flare round a wheel opening, read off the skin; both ends sink into the sill."""
    a0 = math.asin((y0 - cy) / r); a1 = math.pi - a0; n = 24 if not m.lod else 14; P = []; x = 0
    for i in range(n + 1):
        t = i / n; a = lerp(a0, a1, t - .35 * math.sin(TAU * t) / TAU); f = smooth(0, .32, min(a - a0, a1 - a)); row = []
        for g, o in ((w, -.004), (w * .6, out * .55), (w * .18, out), (-.004, out * .9), (-.010, out * .4), (-.006, -inn)):
            rr = r + (g * lerp(.25, 1, f) if g > 0 else g); k = max(rr, r + .012); q = m.hit((3, cy + math.sin(a) * k, cz + math.cos(a) * k), (-1, 0, 0))[0]; x = q.x if q else x; row.append((x + (o if o < 0 else lerp(-.006, o, f)), cy + math.sin(a) * rr, cz + math.cos(a) * rr))
        P.append(row)
    for s in m.sides(): m.grid(P, but(PAINT, region='S'), sub=1)
MOUTH = {**mat(0x08080a, .8, .1, 0, .4), 'recess': .150}; TAILP = {**mat(0x101113, .35, .3, 0, .5), 'recess': .040}; FLOOR = mat(0x0d0e0f, .9, 0, 0, 1); TOP = but(PAINT, region='T')
def shell(m):
    def label(k, j):
        if k == 'F': return MOUTH if j[0] < 5 and j[1] in (2, 3, 4) else TOP if j[1] > 1 else PAINT # the stripes of the bonnet run down to the mouth
        if k == 'B': return TAILP if j[0] < 5 and j[1] in (3, 4) else PAINT
        z = (Z[k] + Z[k + 1]) / 2
        if j < 5: return FLOOR
        if j >= 15 and (.18 < z < .90 or -1.60 < z < -.66): return GLASS
        if j == 13 and (-.42 < z < .66 or -.98 < z < -.52): return GLASS
        return PAINT
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        z = Z[k]
        if d == 'u': return (z in (.66, -.42) and 7 <= j < 13) or (z in (1.02, 2.20) and j >= 14) or (z in (-1.86, -2.31) and j >= 14)
        return (j == 7 and -.42 <= z < .66) or (j == 14 and 1.02 <= z < 2.20) or (j == 14 and -2.31 <= z < -1.86)
    def crease(k, j, d):
        if k == 'F': return .85 if (d == 'u' and j[0] < 5 and j[1] in (2, 5)) or (d == 'v' and j[0] == 5 and j[1] in (2, 3, 4)) else 0
        if k == 'B': return .80 if (d == 'u' and j[0] < 5 and j[1] in (3, 5)) or (d == 'v' and j[0] == 5 and j[1] in (3, 4)) else 0
        z = Z[k]
        if d == 'v': return .5 if j == 6 else .55 if j == 11 else .30 if j == 12 else (.75 if -1.8 < z < .9 else .30) if j == 13 else (.90 if j == 16 else .60 if j == 15 else 0) if .95 < z else 0
        if z == -2.38: return .60
        if z == 2.345: return .45
        if j >= 14 and z in (.18, .90, -.66, -1.60): return .4
        return 0
    m.shell([ring(z) for z in Z], 6, 12, label, groove, crease, None, cuts=[(z, y, r, a, 1.3) for (z, y, r, *_), a in zip(ARCH, (.50, .44))], gasket=(.008, CHROME, .002))
    b, i = m.body, m.slot(FLOOR); own = lambda e: all(f.material_index == i for f in e.link_faces); fl = [f for f in b.faces if f.material_index == i] # nobody looks at the floor from below
    bmesh.ops.dissolve_limit(b, angle_limit=.04, verts=list({v for f in fl for v in f.verts if own(v)}), edges=list({e for f in fl for e in f.edges if own(e)}))
    for c, r, lift in ((MOUTH, .009, .003), (TAILP, .006, .002)): # bright edges of the mouth and the tail panel
        i = m.slot(c); m.loops([e for e in b.edges if len(e.link_faces) == 2 and {f.material_index == i for f in e.link_faces} == {True, False}], (r, CHROME, lift))
    for (z, y, r, *_), o, w in zip(ARCH, (.018, .022), (.046, .052)): arch(m, z, y, r, w, o)
def girth(m, y, s=1, off=lambda t: .045, z1=2.0, n=9, tuck=0, bar=False):
    """[(point, normal), ...] round the nose (s=1) or tail (s=-1) at height y, `off(t)` clear of the skin (t = 0 centre .. 1 flank); ends on both flanks at |z| = z1."""
    H = []; n = n // (2 if m.lod else 1)
    for i in range(n): H.append(m.hit((.62 * i / n, y, 9 * s), (0, 0, -s)))
    for i in range(n + 1): a = i / n * math.pi / 2; H.append(m.hit((.62 + math.sin(a) * 2, y, s * (2.05 + math.cos(a) * 2)), (-math.sin(a), 0, -s * math.cos(a))))
    H.append(m.hit((3, y, s * z1), (-1, 0, 0))); o = []
    for i, (p, q) in enumerate(H): h = Vector((q.x, 0, q.z)).normalized(); o.append((Vector((p.x, y, p.z)) + h * off(i / (len(H) - 1)), h))
    if tuck: p, h = o[-1]; o.append((p - h * tuck - Vector((0, 0, s * .030)), (h - Vector((0, 0, s))).normalized())) # the end turns into the wing
    o = [(Vector((-p.x, p.y, p.z)), Vector((-q.x, q.y, q.z))) for p, q in o[:0:-1]] + o
    if not bar: return o
    P = np.array([p for p, _ in o]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, l[-1], 101); P = np.stack([np.interp(g, l, P[:, i]) for i in range(3)], 1) # a bent bar: even steps, rounded corners
    for _ in range(12): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 2] * s, T[:, 1] * 0, T[:, 0] * s], 1); keep = [0]
    for i in range(1, 100):
        if T[i] @ T[keep[-1]] < math.cos(.09 * (1 + 2 * m.lod)) or i == 50: keep.append(i)
    return [(Vector(P[i]), Vector(N[i])) for i in keep + [100]]
def blade(m, PN, prof, c, R=.055):
    """Bumper bar along the body, its ends rolled in over the last R metres."""
    if m.lod: return sweep(m, PN, prof, c, False, (0, 1, 0))
    P, N = (np.array([q[i] for q in PN]) for i in (0, 1)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; lo = min(h for _, h in prof); T = (math.pi / 2, 1.15, .75, .35, 0); a = [(R * (1 - math.sin(t)), 1 - .62 * (1 - math.cos(t))) for t in T]
    S = a + [(q, 1) for q in l if R * 1.2 < q < l[-1] - R * 1.2] + [(l[-1] - q, k) for q, k in a[::-1]]; bm = bmesh.new(); V = []
    for q, k in S: p, d = (Vector([np.interp(q, l, A[:, i]) for i in range(3)]) for A in (P, N)); V.append([bm.verts.new(p + Vector((0, o * k, 0)) + d.normalized() * (lo + (h - lo) * k)) for o, h in prof])
    for A, B in zip(V, V[1:]): [bm.faces.new((A[j], A[(j + 1) % len(prof)], B[(j + 1) % len(prof)], B[j])) for j in range(len(prof))]
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
def face_to(n, up=(0, 1, 0)):
    """Euler angles that turn +z to n and keep y near up."""
    z = Vector(n).normalized(); x = Vector(up).cross(z).normalized(); return tuple(Matrix((x, z.cross(x), z)).transposed().to_euler('XYZ'))
def turn(m, prof, c, *a, **k):
    """Lathe with its full number of sides; the light build keeps the caps of the kit."""
    (Lite if m.lod else Model).lathe(m, prof, c, *a, **k)
def pipe(m, pts, r, seg=14, per=5):
    """Exhaust pipe with a flared mouth in one skin: rolled lip outside, soot inside."""
    a, b = Vector(pts[-2]), Vector(pts[-1]); d = (b - a).normalized(); o = b + d * .007; k = r / .046; n = 28; P = lambda *q: [(u * k, v * k) for u, v in q]; m.tube([*pts[:-1], o - d * r * 1.31], r, CHROME, seg=seg, per=per, cap=False)
    with m.at(o, face_to(d)): turn(m, P((.0465, -.062), (.0510, -.056), (.0545, -.034), (.0560, -.004), (.0562, .001), (.0550, .0045), (.0530, .0050), (.0510, .002)), CHROME, seg=n, axis='z'); turn(m, P((.0510, .002), (.0490, -.026), (.0430, -.058), (.0400, -.110), (.0, -.111)), GAP, seg=n, axis='z')
def ribbed(m, w, h, p, c, r, d, n, dome=0.):
    """Rectangular lamp facing +z: bright bezel, lens pressed in one piece with its n ribs."""
    with m.at(p, r):
        m.box(w + .018, h + .018, d * .8, CHROME, (0, 0, -d * .15), b=.005 if d < .03 else .009); z = lambda y: d * .56 + dome * (1 - (2 * y / h) ** 2); t = min(.0035, h / n * .16); u = .0042 if d > .03 else .0030; e = min(.007, h * .14); o = d * .18
        Y = [(-h / 2, o, o), (-h / 2 + e, z(-h / 2 + e), z(-h / 2 + e))] + [(q + a * t, z(q) + (u if abs(a) < 1 else 0), z(q)) for q in [h * ((i + 1) / (n + 1) - .5) * .94 for i in range(0 if m.lod else n)] for a in (-1.9, -.7, .7, 1.9)] + [(h / 2 - e, z(h / 2 - e), z(h / 2 - e)), (h / 2, o, o)]
        m.grid([[(x, y, (o, g, q)[k]) for x, k in ((-w / 2, 0), (-w / 2 + e, 1), (-w / 2 + e * 2.1, 2), (w / 2 - e * 2.1, 2), (w / 2 - e, 1), (w / 2, 0))] for y, q, g in Y], c, sub=0)
def letter(m, s, size, c, p=(0, 0, 0), r=(0, 0, 0), t=.006, k=.02, res=4, w=None):
    """Raised letter with a slightly fattened stroke and round bends, without its hidden back."""
    if m.lod: return
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = t / 2; cu.offset = size * k; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = res; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES_ONLY'); X = [v.co.x for v in bm.verts]; m.add(bm, c, p, r, (min(1, w / (max(X) - min(X))) if w else 1, 1, 1)); bpy.data.objects.remove(o)
def scoops(m, C):
    """Intakes where the haunch starts to swell."""
    P = rpoly([(-.668, .600), (-.878, .600), (-.952, .734), (-.742, .734)], .020, 4)
    for v, s in (('L', 1), ('R', -1)):
        C.opening(v, P, .055, BLACK, GAP, .10); C.frame(v, P, CHROME, w=.0075, h=.005, lap=.002, deep=.02, step=.10)
        for i in range(4): z = lerp(-.742, -.878, i / 3); q, n = C.on(v, z, .667); m.box(.030, .136, .007, mat(0x8a9199, .35, .8, 0, .7), q - n * .024, (-.505, s * .50, 0), b=.002)
def seat(m, p):
    with m.at(p):
        for x in (-.12, .12): m.cushion(.24, .15, .50, LEATHER, (x, 0, .02), k=.42, sub=1); m.cushion(.24, .60, .14, LEATHER, (x, .33, -.24), (-.20, 0, 0), k=.42, sub=1)
        for s in (-1, 1): m.cushion(.09, .13, .46, LEATHER, (s * .225, .06, .03), k=.45, sub=1); m.cushion(.09, .48, .15, LEATHER, (s * .216, .33, -.19), (-.20, 0, 0), k=.45, sub=1); m.tube([(s * .062, .55, -.29), (s * .062, .68, -.32)], .008, CHROME, seg=6)
        m.cushion(.25, .17, .10, LEATHER, (0, .715, -.325), (-.12, 0, 0), k=.42, sub=1)
def cabin(m):
    m.box(1.54, .03, 1.66, CLOTH, (0, .34, -.03)); m.box(.84, .03, .66, CLOTH, (0, .34, -1.17)); m.box(1.66, .46, .03, DASH, (0, .60, .80)); m.box(1.40, .02, .54, DASH, (0, .905, -1.43)) # the rear part stays between the wheel wells
    m.cushion(1.48, .18, .36, DASH, (0, .85, .66), k=.4); m.cushion(.42, .13, .16, DASH, (.36, .93, .56), k=.4); m.box(.30, .30, .9, DASH, (0, .44, .1), b=.04); m.tube([(0, .58, .12), (.02, .74, .10)], .010, CHROME); m.sph(.028, BLACK, (.02, .75, .10), seg=12)
    seat(m, (-.36, .36, -.20)); seat(m, (.36, .36, -.20)); m.cushion(.84, .16, .42, LEATHER, (0, .50, -.98), k=.4); m.cushion(.84, .42, .14, LEATHER, (0, .72, -1.20), (-.35, 0, 0), k=.4)
    driver(m, (.36, .37, -.16), wheel=(0, .35, .50))
    for s in m.sides(): m.box(.02, .42, 1.04, DASH, (.814, .60, .1), b=.008)
def engine(m):
    red = mat(0xd8481a, .28, .1, 0, .6); y = .950
    m.box(.56, .10, .84, RUBBER, (0, y - .028, 1.50), b=.02); m.box(.44, .05, .66, IRON, (0, y + .04, 1.48), b=.01); m.box(.36, .17, .56, ALU, (0, y + .15, 1.46), b=.035, seg=3, taper=(.86, 1))
    for i in range(9): m.box(.385, .012, .018, ALU, (0, y + .16, 1.24 + i * .055), b=.004)
    for s in m.sides():
        for i in range(8): m.box(.016, .12, .02, mat(0xb4b7ba, .3, .95), (.176, y + .14, 1.235 + i * .064), (0, 0, .13), b=.004)
    turn(m, [(.10, -.02), (.12, 0), (.12, .025), (.105, .035), (0, .035)], CHROME, (0, y + .15, 1.755), seg=40, axis='z'); turn(m, [(.05, 0), (.075, .0), (.078, .01), (.070, .02), (.078, .03), (.078, .055), (.05, .06), (0, .06)], STEEL, (0, y + .15, 1.785), seg=30, axis='z'); turn(m, [(.04, 0), (.062, 0), (.062, .055), (.054, .060), (0, .060)], STEEL, (.12, y + .02, 1.785), seg=26, axis='z')
    m.tube([(.075 * math.cos(a), y + .15 + .079 * math.sin(a), 1.822) for a in np.linspace(.2, math.pi + .6, 12)] + [(.06, y - .03, 1.822), (.155, y - .03, 1.822), (.182, y + .02, 1.822)], .012, RUBBER, seg=6, closed=True, per=3, squash=(1, 1.7))
    with m.at((0, y + .27, 1.44), (-.10, 0, 0)):
        m.box(.40, .05, .40, STEEL, (0, .0, 0), b=.01)
        for x in (-.095, .095): m.box(.15, .06, .30, mat(0xb0b3b6, .3, .9), (x, .045, 0), b=.012); m.box(.02, .03, .1, BRASS, (x, .06, .17), b=.005)
        m.grid([[(x, .066, -.170) for x in (-.215, -.129, -.043, .043, .129, .215)], [(-.215, .07, -.17), (-.215, .16, -.155), (-.18, .205, -.146), (.18, .205, -.146), (.215, .16, -.155), (.215, .07, -.17)], [(-.225, .07, .05), (-.225, .19, .05), (-.19, .235, .05), (.19, .235, .05), (.225, .19, .05), (.225, .07, .05)], [(-.225, .065, .20), (-.225, .20, .24), (-.19, .245, .245), (.19, .245, .245), (.225, .20, .24), (.225, .065, .20)]], red, sub=2, crease=lambda i, j, d: .6 if d == 'v' and i and j in (1, 2, 3, 4) else .8 if d == 'u' and i in (0, 1, 3) else 0, thick=.012)
        m.plate([(-.205, -.082), (.205, -.082), (.205, .034), (.176, .073), (-.176, .073), (-.205, .034)], .008, BLACK, (0, .152, .208), (.227, 0, 0), b=0)
        for x in (-.135, 0, .135): turn(m, [(.058, 0), (.066, .012), (.056, .024), (.050, .012), (.046, -.05), (.0, -.052)], CHROME, (x, .155, .222), seg=32, axis='z'); m.box(.086, .004, .006, BRASS, (x, .155, .19), b=0); m.cyl(.040, .004, GAP, (x, .155, .180), axis='z', seg=20, b=0)
    for s in m.sides(): q, n = m.hit((.275, 5, 1.49), (0, -1, 0)); m.tube([(.19, y + .05, 1.62), (.265, y + .10, 1.59), q - n * .025], .011, RUBBER, seg=8, per=5); m.lathe([(.022, -.006), (.022, .002), (.017, .006), (0, .006)], BLACK, q, (Vector((0, 1, 0)).rotation_difference(n)).to_euler(), seg=12); bolts(m, [(.20, y + .07, 1.22 + i * .09) for i in range(6)], .008, CHROME, 'y')
def lamp(m, x, y, z, r):
    """Round headlamp with fluted glass, z = front of its bezel."""
    with m.at((x, y, z)):
        turn(m, [(r * 1.02, -r * .55), (r * 1.20, -r * .22), (r * 1.22, -r * .06), (r * 1.14, 0), (r * 1.03, -r * .03), (r * .98, -r * .14)], CHROME, seg=40, axis='z'); m.lathe([(0, -r * .5), (r * .45, -r * .46), (r * .80, -r * .30), (r * .99, -r * .12)][::-1], mat(0xf0f3f2, .22, .50, .62, .05), seg=32, axis='z')
        m.sph(r * .20, mat(0xfff0cc, .3, 0, 6.), (0, 0, -r * .30), seg=12); m.lathe([(r * .99, -r * .10), (r * .86, -r * .02), (r * .60, r * .07), (r * .30, r * .12), (0, r * .135)], but(LENS, c=0xf2f6f8), seg=32, axis='z')
        for i in range(-3, 4 if not m.lod else -3): m.box(.0042, math.sqrt(1 - (i * .27) ** 2) * r * 1.86, .003, mat(0xffffff, .15, 0, .80, .05), (i * .27 * r, 0, -r * .09), b=0)
BLADE = [(-.052, -.012), (-.055, .008), (-.040, .026), (-.012, .034), (.012, .034), (.040, .026), (.055, .008), (.052, -.012)]
def front(m):
    lip = lambda x: 2.352 + .050 * (1 - (x / .87) ** 2) # the mouth's edge in plan
    for i in range(6): y = .525 + i * .037; m.tube([(x, y, lip(x) - .096) for x in (-.80, -.5, -.18, .18, .5, .80)], .0065, CHROME, seg=6, per=3)
    for x in np.linspace(-.36, .36, 7): m.box(.006, .225, .030, BLACK, (x, .617, lip(x) - .108), b=0)
    m.box(.17, .17, .03, BLACK, (0, .617, lip(0) - .078), b=.008); turn(m, [(.060, 0), (.068, .008), (.056, .017), (.030, .0195), (.0, .020)], BRASS, (0, .617, lip(0) - .063), seg=36, axis='z'); letter(m, 'W', .092, IRON, (0, .617, lip(0) - .0415), t=.006, k=.03)
    for s in m.sides():
        for x in (.715, .525): lamp(m, x, .617, lip(x) - .040, .084); m.cyl(.094, .07, BLACK, (x, .617, lip(x) - .128), axis='z', seg=20 - 8 * m.lod)
        q, n = m.hit((3, .655, 2.13), (-1, 0, 0)); ribbed(m, .10, .030, q + n * .002, AMBER, face_to(n), .016, 2)
    G = girth(m, .438, 1, lambda t: lerp(.050, .016, smooth(.5, 1, t)), 2.03, tuck=.045, bar=True); blade(m, G, BLADE, CHROME); at = lambda x: next((a.lerp(b, (x - a.x) / (b.x - a.x)), p.lerp(q, .5).normalized()) for (a, p), (b, q) in zip(G, G[1:]) if a.x <= x <= b.x)
    for x in (-.76, -.60, -.30, -.10, .10, .30, .60, .76):
        p, n = at(x)
        with m.at(p + n * .032, face_to(n)): turn(m, [(.032, -.012), (.032, .004), (.022, .010), (.012, .077), (0, .14)], STEEL, seg=18 - 11 * m.lod, axis='z')
    for s in m.sides(): p, n = at(.445); m.box(.075, .185, .05, CHROME, p + n * .014, face_to(n), b=.015); m.box(.055, .17, .04, RUBBER, p + n * .042, face_to(n), b=.014); m.box(.05, .05, .20, IRON, (.35, .425, 2.33))
    a, b, c = (girth(m, .345, 1, lambda t, o=o: .003 + o * (1 - smooth(.80, 1, t)), 2.0) for o in (.010, .034, .070)); d = lambda G, y: [(p.x, lerp(y, .350 - (.355 - y) * .15, smooth(.66, 1, abs(i / (len(G) - 1) * 2 - 1))), p.z) for i, (p, _) in enumerate(G)]; m.grid([d(a, .355), d(b, .326), d(c, .288)], BLACK, sub=0, thick=.014, flip=True)
    zc = lambda x: next(lerp(p.z, q.z, (x - p.x) / (q.x - p.x)) for (p, _), (q, _) in zip(c, c[1:]) if p.x <= x <= q.x)
    for s in m.sides() if not m.lod else (): # stays with turnbuckles between blade and bumper
        for x in (.205, .530): p, n = at(x); u, v = Vector((x, .300, zc(x) - .018)), Vector((x, .392, p.z + n.z * .010)); Model.tube(m, [u, v], .0050, STEEL, seg=10); Model.tube(m, [u.lerp(v, .34), u.lerp(v, .40), u.lerp(v, .60), u.lerp(v, .66)], [.0055, .0095, .0095, .0055], CHROME, seg=10, straight=True); m.cyl(.013, .012, STEEL, u + Vector((0, .004, 0)), (.75, 0, 0), seg=12)
def tail(m):
    for s in m.sides():
        for i in range(3): x = .290 + i * .186; q, n = m.hit((x, .712, -9), (0, 0, 1)); ribbed(m, .156, .118, (x, .714, q.z + .022), TAILL if i != 1 else but(TAILL, E=1.0), (0, math.pi, 0), .035, 5, .004)
        pipe(m, [(.400, .345, -1.930), (.425, .288, -2.030), (.468, .250, -2.150), (.520, .240, -2.300), (.540, .240, -2.510)], .038); q, n = m.hit((3, .610, -2.20), (-1, 0, 0)); ribbed(m, .10, .030, q + n * .002, TAILL, face_to(n), .016, 2)
    G = girth(m, .462, -1, lambda t: lerp(.092, .016, smooth(.35, .95, t)), 2.00, tuck=.045, bar=True); blade(m, G, BLADE, CHROME); z = G[len(G) // 2][0].z
    for s in m.sides(): m.box(.055, .17, .05, RUBBER, (.42, .466, z - .040), b=.014); m.box(.075, .185, .05, CHROME, (.42, .466, z - .014), b=.014); m.box(.05, .05, .16, IRON, (.36, .455, z + .07)); m.box(.022, .060, .042, IRON, (.14, .392, z - .016), b=.003)
    q, n = m.hit((0, .712, -9), (0, 0, 1)); m.lathe([(0, .0), (.048, .0), (.060, .010), (.060, .020), (.048, .026), (.040, .016), (0, .014)], CHROME, (0, .712, q.z + .030), (0, math.pi, 0), seg=28, axis='z'); 
    with m.at((0, .345, z - .040), (0, math.pi, 0)): m.box(.50, .125, .008, mat(0xece6d4, .45, 0), b=.003); m.box(.52, .145, .006, IRON, (0, 0, -.004), b=.002); letter(m, 'WOLF 067', .0975, mat(0x1a2a5a, .5), (0, -.002, .005), t=.003, k=.014, res=5, w=.44)
def flanks(m):
    CO = mat(0xb79c7c, .22, .95)
    for s in m.sides():
        for i in range(4):
            z = .972 - i * .094; q, n = m.hit((3, .572, z), (-1, 0, 0)); m.tube([q - n * .05, q + n * .035, (.966, .44, z - .030), (.958, .290, z - .135)], .028, CO, seg=12, per=4); m.lod or m.lathe([(.029, 0), (.043, .004), (.043, .012), (.029, .014)], CHROME, q - n * .002, (Vector((0, 1, 0)).rotation_difference(n)).to_euler(), seg=16)
        o = (.958, .276, .905); m.tube([o, (.958, .271, .72), (.958, .264, .50), (.958, .264, .1), (.960, .264, -.58)], [.046, .053, .057, .057, .057], CHROME, seg=16, per=3, cap=False); m.lathe([(.046 * math.cos(t), .038 * math.sin(t)) for t in (0, .35, .70, 1.05, 1.35)] + [(0, .038)], CHROME, o, seg=16, axis='z') # collector with a domed nose: all four headers end in it
        m.tube([(.959, .264, -.30), (.960, .264, -.60)], .061, mat(0xc4c7ca, .32, 1), seg=16, straight=True); pipe(m, [(.960, .264, -.58), (.980, .269, -.71), (1.038, .280, -.850)], .053, 16)
        for z in (.52, .02): m.lathe([(.0560, -.016), (.0605, -.013), (.0605, .013), (.0560, .016)], STEEL, (.958, .264, z), seg=18, axis='z')
        for z in (.52, .02, -.48): q, n = m.hit((3, .275, z), (-1, 0, 0)); m.box(.10, .016, .020, IRON, (q.x + .02, .300, z), b=.003)
        q, n = m.hit((3, .817, -.352), (-1, 0, 0)); a = face_to(n); m.box(.150, .036, .014, CHROME, q + n * .018, a, b=.006); m.box(.150, .040, .006, GAP, q + n * .001, a, b=.002); [m.box(.018, .030, .022, CHROME, q + n * .008 + Vector((0, 0, t * .062)), a, b=.004) for t in (-1, 1)]
        p = Vector((.945, .985, .53)); q, n = m.hit((.80, 5, .56), (0, -1, 0)); m.tube([q - n * .016, q + n * .014, (.862, .948, .555), p + Vector((-.045, -.012, .02))], .010, CHROME, seg=8, per=3); m.lathe([(.021, -.010), (.021, .001), (.016, .006), (0, .008)], CHROME, q, (Vector((0, 1, 0)).rotation_difference(n)).to_euler(), seg=12) # bullet mirror on its foot
        with m.at(p, (0, -.10, 0)): turn(m, [(.060, -.010)] + [(.060 * math.cos(t), .100 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)][:-1] + [(0, .100)], CHROME, seg=24, axis='z'); m.lathe([(.060, -.008), (.064, -.012), (.064, -.022), (.056, -.024), (.054, -.016)][::-1], CHROME, seg=24, axis='z'); m.lathe([(0, -.0165), (.056, -.017)], mat(0xaebcc4, .03, 1, 0, .1), seg=24, axis='z')
        q, n = m.hit((.62, 5, 2.115), (0, -1, 0)); r = (Vector((0, 1, 0)).rotation_difference(n)).to_euler(); m.cyl(.024, .008, STEEL, q + n * .002, r, seg=16 - 8 * m.lod); m.lod or m.cyl(.014, .022, CHROME, q + n * .010, r, seg=16); m.lod or m.tube([q + n * .018, q + n * .008 + Vector((.05, 0, .02))], .004, STEEL, seg=5) # bonnet pins
        x = lambda z: railx(z) - .085; m.tube([Vector(m.hit((x(z), 5, z), (0, -1, 0))[0]) + Vector((0, o, 0)) for z, o in ((-.76, .022), (-1.0, .022), (-1.22, .022), (-1.46, .022), (-1.655, .021), (-1.715, -.020))], .012, BLACK, seg=8, per=3)
        m.tube([m.hit((3, y, z), (-1, 0, 0))[0] for y, z in ((.905, .345), (1.135, .333))], .007, CHROME, seg=6, straight=True) # quarter light
    q, n = m.hit((.80, 5, -1.99), (0, -1, 0)); r = (Vector((0, 1, 0)).rotation_difference(n)).to_euler()
    with m.at(q, r): m.lathe([(.064, -.006), (.058, .005), (.046, .011), (0, .011)], CHROME, seg=28); bolts(m, [(.050 * math.cos(a), .009, .050 * math.sin(a)) for a in np.arange(6) * TAU / 6], .005, STEEL, 'y'); m.box(.060, .010, .014, CHROME, (0, .014, 0), b=.003)
    wiper(m, .08, .56, .985, 1.14); wiper(m, -.54, -.06, .985, 1.14); q, n = m.hit((.70, 5, 1.0), (0, -1, 0)); m.lathe([(.020, -.004), (.020, .006), (.010, .014), (0, .014)], CHROME, q, seg=12); m.tube([q, (.74, 1.35, .90), (.80, 1.85, .72)], [.005, .004, .002], STEEL, seg=5)
    for i in range(7): # louvres over the rear glass
        z = lerp(-.76, -1.60, i / 6); q, n = m.hit((0, 5, z), (0, -1, 0)); w = railx(z) - .070; k = m.hit((w, 5, z), (0, -1, 0))[0].y - q.y; m.grid([[(x, q.y + .026 + k * (x / w) ** 2 + e, z + d) for x in (-w, -w * .5, 0, w * .5, w)] for d, e in ((.055, .004), (0, .002), (-.075, -.004))], mat(0x20262f, .38, .4, 0, .3), sub=0, thick=.010, flip=True)
    underbody(m, F, R, .255, .84, -2.0, 2.0)
def parts(m):
    P = lambda c: mat(c, .28, .3, 0, .7, layer='part:spoiler'); SATIN = 0x1b2129
    m.grid([[(-.968, 1.150, -1.98), (-.4, 1.160, -2.00), (.4, 1.160, -2.00), (.968, 1.150, -1.98)], [(-.968, 1.178, -2.08), (-.4, 1.190, -2.10), (.4, 1.190, -2.10), (.968, 1.178, -2.08)], [(-.968, 1.215, -2.34), (-.4, 1.230, -2.38), (.4, 1.230, -2.38), (.968, 1.215, -2.34)]], P(SATIN), sub=2, thick=.026)
    for s in m.sides():
        m.plate([(-2.40, 1.10), (-1.96, 1.08), (-1.92, 1.14), (-2.02, 1.25), (-2.42, 1.27)], .016, P(RED), (.94, 0, 0), (0, -math.pi / 2, 0)); m.plate([(-2.24, .965), (-2.06, .965), (-2.08, 1.172), (-2.30, 1.198)], .022, but(IRON, layer='part:spoiler'), (.62, 0, 0), (0, -math.pi / 2, 0))
    C = 'part:coil'; y = m.hit((0, 5, -1.98), (0, -1, 0))[0].y - .98
    with m.at((0, y, 0)):
        m.lathe([(0, -.02), (.16, -.02), (.16, .012), (.13, .03), (.11, .06), (0, .06)], but(IRON, layer=C), (0, .98, -1.98), seg=32); m.lathe([(.05, 0), (.062, .02), (.05, .04), (.062, .06), (.05, .08), (.062, .10), (.05, .12), (.05, .36), (.086, .395), (.086, .42), (0, .42)], mat(0xe6ddc8, .22, 0, 0, .5, C), (0, 1.03, -1.98), seg=28)
        m.tube([(math.cos(i / 14 * TAU) * q, 1.158 + i * .00156, -1.98 + math.sin(i / 14 * TAU) * q) for i in range(0, 141, 1 + 3 * m.lod) for q in [.045 if i in (0, 140) else .068]], .0095, but(COPPER, layer=C), seg=6, straight=True); m.tor(.115, .036, but(CHROME, layer=C), (0, 1.455, -1.98), seg=40, seg2=14); m.sph(.062, mat(0x9fd4ff, .1, 0, 2.6, 0, C), (0, 1.475, -1.98), seg=20)
        for i in range(3): a = i * TAU / 3 + .5; m.tube([(math.cos(a) * .13, .99, -1.98 + math.sin(a) * .13), (math.cos(a) * .10, 1.20, -1.98 + math.sin(a) * .10), (math.cos(a) * .07, 1.40, -1.98 + math.sin(a) * .07)], .007, but(RUBBER, layer=C), seg=6)
def mag(m, r, w):
    """White-letter tyre on a deep five-spoke mag with a polished lip."""
    h = w / 2; ir = r * .64; X = 'x'; k = lambda t: lerp(ir, r, t); side = [(ir - .012, .70), (ir + .004, .86), (k(.27), .99), (k(.53), 1.03), (k(.80), .985), (r * .957, .92), (r * .985, .80), (r, .62)][::1 + m.lod]
    m.lathe([(a, -b * h) for a, b in (side if m.lod else [side[i] for i in (0, 2, 4, 6, 7)])] + [q for x in (-.29, .29)[:2 - 2 * m.lod] for q in ((r, (x - .085) * h), (r - .010, (x - .07) * h), (r - .010, (x + .07) * h), (r, (x + .085) * h))] + [(a, b * h) for a, b in side[::-1]], RUBBER, seg=52, axis=X)
    if not m.lod:
        for i in range(38):
            with m.at(r=(i / 38 * TAU, 0, 0)):
                for s in (-1, 1): m.box(w * .15, .012, r * .105, RUBBER, (s * w * .355, r - .001, 0), (0, s * .30, 0), b=0); s > 0 and m.box(.010, r * .05, r * .095, RUBBER, (h * .925, r * .955, 0), b=0)
                if i % 2: m.box(w * .20, .009, r * .11, RUBBER, (0, r - .0005, 0), (0, .5, 0), b=0)
        for t in (0, math.pi):
            for i, ch in enumerate(TYRE):
                with m.at(r=(t - (i - 3.5) * .165, 0, 0)): letter(m, ch, r * .150, mat(0xe2dccc, .7, 0, 0, .3), (h * 1.018, k(.52), 0), (0, math.pi / 2, 0))
    else: m.lathe([(k(.42), h * 1.028), (k(.62), h * 1.022)][::-1], mat(0x4c4a48, .7, 0, 0, .5), seg=52, axis=X)
    L = [(ir - .006, h * .72), (ir + .008, h * .84), (ir + .005, h * .91), (ir - .010, h * .91), (ir - .025, h * .79)]; B = [(ir - .0235, h * .80), (ir - .040, h * .52), (ir - .054, h * .06), (ir - .052, -h * .32), (ir - .030, -h * .80), (ir + .004, -h * .80), (ir - .006, -h * .72)] # polished lip; barrel closed to the back
    if m.lod: m.lathe(L[1:4] + B[1:3] + B[4:5], CHROME, seg=48, axis=X)
    else: turn(m, L, CHROME, seg=64, axis=X); turn(m, B, CHROME, seg=40, axis=X)
    m.lod or m.lathe([(r * .16, -.018), (ir * .78, -.018), (ir * .78, .0), (r * .16, .0)], mat(0x77736e, .35, .9, 0, .5), (h * .02, 0, 0), seg=36, axis=X); m.box(.07, ir * .34, ir * .55, mat(0xb8281a, .4, .1), (h * .03, 0, -ir * .64), b=.015)
    H = mat(0x9298a0, .28, .80, 0, .6); D = mat(0x23262b, .5, .5, 0, .8)
    for i in range(5):
        with m.at(r=(i / 5 * TAU, 0, 0)):
            rows = []
            for t, a, d, x in ((.10, .25, .14, .67), (.34, .215, .12, .63), (.62, .200, .105, .56), (.86, .235, .09, .45), (1.0, .33, .09, .36)): y = t * (ir - .030); a *= ir; z = d * ir; o = h * x; rows.append([(o - z, y, -a * .85), (o - z, y, a * .85), (o - z * .2, y, a), (o + .006, y, a * .74), (o - .008, y, a * .30), (o - .008, y, -a * .30), (o + .006, y, -a * .74), (o - z * .2, y, -a)])
            m.grid(rows, H, close_u=True, sub=1, crease=lambda i, j, d: .7 if d == 'v' and j in (2, 3, 6, 7) else 0)
    b = h * .67 + .010; turn(m, [(r * .206, h * .40), (r * .206, b - .012), (r * .196, b - .004), (r * .170, b), (r * .108, b + .001), (r * .102, b + h * .075), (r * .088, b + h * .135), (r * .066, b + h * .165)], H, seg=24 if not m.lod else 14, axis=X); turn(m, [(r * .067, b + h * .160), (r * .063, b + h * .185), (r * .054, b + h * .200), (0, b + h * .205)], CHROME, seg=16 if not m.lod else 8, axis=X)
    for i in range(0 if m.lod else 5):
        with m.at(r=((i + .5) / 5 * TAU, 0, 0)): m.cyl(.011, .022, CHROME, (h * .67 + .018, r * .140, 0), axis=X, seg=6, b=.003)
    [m.lathe([(0, -h * .5 + o), (ir * .84, -h * .32 + o), (ir - .05, -h * .30 + o)][::q], IRON, seg=28, axis=X) for q, o in ((-1, .004), (1, 0))[:2 - m.lod]]
def wheels(m):
    with relayer(m, 'wf'): mag(m, F['r'], F['w'])
    with relayer(m, 'wr'): mag(m, R['r'], R['w'])
def make(lod):
    LIGHT[0] = lod; m = Coupe('wolf', A, lod); shell(m); C = Coach(m); scoops(m, C); C.apply(); cabin(m); engine(m); front(m); tail(m); flanks(m); parts(m); return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
