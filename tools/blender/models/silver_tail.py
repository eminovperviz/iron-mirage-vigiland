"""Rear third of a 1950s four-engined transport in bare polished metal, torn off ahead of the freight door. It lies on its tail cone,
the open end points up and is high enough to park a car below. Modelled level (fuselage axis y = 0, nose +z), then tilted by POSE.
The first half of this file is a small sheet-metal kit (riveted panels, contour-cut paint, real openings); wing_gear.py uses it too."""
from air import *
import bisect

# ================================================ sheet-metal kit ==============================================================
METALS = [mat(c, r, 1, 0, g) for c, r, g in ((0xbcc1c5, .40, .24), (0xaab1b6, .46, .28), (0x989fa5, .52, .34), (0xb2b6b8, .43, .24), (0x899197, .58, .40), (0xa2a9ab, .48, .30), (0xc5c9ca, .38, .22))]
DUSTY = mat(0x8d877a, .68, .5, 0, .9); FADED = mat(0x63693a, .78, 0, 0, 1.0) # sheets that lie in the sand
REDS = [mat(c, r, .15, 0, g) for c, r, g in ((0x6e0419, .34, .35), (0x650518, .40, .4), (0x76051c, .32, .32), (0x5e0616, .44, .45))]
ZINC = mat(0x8f9640, .62, .12, 0, .9); ZINC2 = mat(0x767f38, .68, .12, 0, 1); SEAM = mat(0x3d4042, .55, .7, 0, .6); RIVET = mat(0x7a8286, .5, .9, 0, .6); EDGE = mat(0xd8dbdb, .28, 1, 0, .4)
BOOT = mat(0x17181a, .72, 0, 0, .9); NAVY = mat(0x0c1a44, .55, 0, 0, .6); WHITE = mat(0xefece2, .45, .05, 0, .6); INK = mat(0x12161d, .7, 0, 0, .6); RUST = mat(0x5a3420, .9, .3, 0, 1.2); BURNT = mat(0x2b2623, .85, .4, 0, 1)

class Wreck(Model):
    """Model whose skins are posed at the end, with thin overlays (rivets, paint, letters) kept out of the baked shade."""
    def thin(s, L): s.flat = getattr(s, 'flat', set()) | {tuple(q) for q in L}
    @contextmanager
    def paint(s):
        """Everything added inside lies flat on a skin and throws no baked shade."""
        n = {k: len(b.verts) for k, b in s.hard.items()}; yield
        s.over = getattr(s, 'over', []) + [(k, n.get(k, 0), len(b.verts)) for k, b in s.hard.items() if len(b.verts) > n.get(k, 0)]
    def pose(s, X, fix=lambda p: p):
        """Move all that has been built so far; only then the skins get their smooth reference normals."""
        for b in s.hard.values():
            b.transform(X)
            for v in b.verts: v.co = fix(v.co)
        L = []
        for bm, r0, k in s.skins:
            for b in (bm, r0):
                b.transform(X)
                for v in b.verts: v.co = fix(v.co)
            L.append((bm, s.ref(r0), k))
        s.skins = L
    def occlusion(s, P, N, solid, *a):
        if os.environ.get('FAST'): return np.ones(len(P))
        F = set()
        for k, i, j in getattr(s, 'over', []): V = s.hard[k].verts; V.ensure_lookup_table(); F |= {tuple(q) for q in np.round([V[q].co[:] for q in range(i, min(j, len(V)))], 4).tolist()}
        if F: q = np.array([tuple(p) in F for p in np.round(P, 4).tolist()]).reshape(-1, 3).all(1); solid = solid & ~np.repeat(q, 3)
        return super().occlusion(P, N, solid, *a)
def grid_lines(a, b, seams, step, w):
    """Grid lines from a to b: a pair w apart at every seam, the rest about `step` apart (number or function)."""
    S = [a] + [s for s in seams if a + w < s < b - w] + [b]; o = []
    if w == 0: return [a] + [lerp(p, q, (i + 1) / n) for p, q in zip(S, S[1:]) for n in [max(1, round((q - p) / (step((p + q) / 2) if callable(step) else step) - .2))] for i in range(n)]
    for p, q in zip(S, S[1:]):
        p, q = p + w / 2 * (p != a), q - w / 2 * (q != b); n = max(1, round((q - p) / (step((p + q) / 2) if callable(step) else step) - .2)); o += [lerp(p, q, i / n) for i in range(n + 1)]
    return o
class Skin:
    """Riveted sheet over the surface at(u, v): grid with seams, paint edges cut along contours, openings, tears."""
    def __init__(s, m, at, u, v, us=(), vs=(), du=.5, dv=.13, wu=.012, wv=.008, off=lambda i, q: False, lus=(), lvs=(), k=2.2):
        s.m, s.at, s.us, s.vs, s.wu, s.wv, s.off = m, at, list(us), list(vs), wu, wv, off; f = 1 if not m.lod else k; mul = lambda d: (lambda x: d(x) * f) if callable(d) else d * f
        s.U = grid_lines(*u, us if not m.lod else lus, mul(du), 0 if m.lod else wu); s.V = grid_lines(*v, vs if not m.lod else lvs, mul(dv), 0 if m.lod else wv); bm = s.bm = bmesh.new(); s.lu, s.lv = bm.verts.layers.float.new('u'), bm.verts.layers.float.new('v'); s.fu, s.fv = u, v; s.build(bm, s.U, s.V)
    def build(s, bm, U, V):
        lu, lv = bm.verts.layers.float['u'], bm.verts.layers.float['v']; G = []
        for u in U:
            r = []
            for v in V: q = bm.verts.new(s.at(u, v)); q[lu] = u; q[lv] = v; r.append(q)
            G.append(r)
        for A, B in zip(G, G[1:]):
            for j in range(len(V) - 1): bm.faces.new((A[j], A[j + 1], B[j + 1], B[j])).smooth = True
    def cut(s, f, eps=1e-6):
        """Split the faces along f(u, v) = 0."""
        bm, lu, lv = s.bm, s.lu, s.lv; val = {v: f(v[lu], v[lv]) for v in bm.verts}; val = {v: 0. if abs(x) < eps else x for v, x in val.items()}
        for e in list(bm.edges):
            a, b = e.verts; fa = val[a]
            if fa * val[b] >= 0: continue
            A, B = (a[lu], a[lv]), (b[lu], b[lv]); t0, t1 = 0., 1.
            for _ in range(14):
                t = (t0 + t1) / 2
                if f(lerp(A[0], B[0], t), lerp(A[1], B[1], t)) * fa > 0: t0 = t
                else: t1 = t
            t = clamp((t0 + t1) / 2, .004, .996); q = bmesh.utils.edge_split(e, a, t)[1]; q[lu], q[lv] = lerp(A[0], B[0], t), lerp(A[1], B[1], t); q.co = s.at(q[lu], q[lv]); val[q] = 0.
        todo = [g for g in bm.faces if any(val[v] > 0 for v in g.verts) and any(val[v] < 0 for v in g.verts)]
        while todo:
            g = todo.pop(); L = list(g.verts); n = len(L); Z = [i for i in range(n) if val[L[i]] == 0]
            for a, b in zip(Z, Z[1:] + Z[:1]): # split off a chain that lies wholly on one side
                k = (b - a) % n
                if 2 <= k <= n - 2 and len({val[L[(a + i) % n]] > 0 for i in range(1, k)}) == 1:
                    try: h = bmesh.utils.face_split(g, L[a], L[b])[0]
                    except ValueError: continue
                    h.smooth = True; todo += [q for q in (g, h) if any(val[v] > 0 for v in q.verts) and any(val[v] < 0 for v in q.verts)]; break
        return s
    def cell(s, u, v):
        """-> (ring, sector, on a seam?) of the panel at u, v."""
        i = bisect.bisect(s.us, u); V = [q for k, q in enumerate(s.vs) if not s.off(i, k)]; return i, bisect.bisect(V, v), not s.m.lod and (any(abs(u - q) < s.wu / 2 for q in s.us) or any(abs(v - q) < s.wv / 2 for q in V))
    def paint(s, fn):
        """fn(u, v, ring, sector, seam) -> material (KILL = no sheet there)."""
        lu, lv = s.lu, s.lv
        for f in s.bm.faces: k = len(f.verts); u, v = sum(q[lu] for q in f.verts) / k, sum(q[lv] for q in f.verts) / k; f.material_index = s.m.slot(fn(u, v, *s.cell(u, v)))
        return s
    def done(s, holes=(), wrap=False, flip=False, lining=None, T=.012, keep=lambda c: True, edge=EDGE):
        """Punch the openings, line the inside with primer and hand the sheet over to the model."""
        m, bm = s.m, s.bm
        if wrap: bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
        if flip: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        if holes:
            k = m.slot(KILL)
            for f in bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']: f.material_index = k
            bm.normal_update(); bm = boolean(m, bm, prisms(m, holes, True))
        kill(m, bm); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
        if lining:
            I, E, Q = bmesh.new(), bmesh.new(), {}
            def iv(v):
                if v not in Q: Q[v] = I.verts.new(v.co - v.normal * T)
                return Q[v]
            for f in bm.faces:
                if keep(f.calc_center_median()): I.faces.new([iv(v) for v in reversed(f.verts)])
            for e in bm.edges:
                if e.is_boundary and all(v in Q for v in e.verts): l = e.link_loops[0]; a, b = l.vert, l.link_loop_next.vert; E.faces.new([E.verts.new(p) for p in (b.co, a.co, Q[a].co, Q[b].co)])
            m.add(I, lining); m.add(E, edge)
        r0 = bmesh.new(); r0.verts.layers.float.new('u'), r0.verts.layers.float.new('v'); s.build(r0, grid_lines(*s.fu, (), min(.35, (s.fu[1] - s.fu[0]) / 8), 0), s.V if m.lod else [v for i, v in enumerate(s.V) if i == 0 or i == len(s.V) - 1 or v - s.V[i - 1] > s.wv * 1.01])
        if wrap: bmesh.ops.remove_doubles(r0, verts=r0.verts[:], dist=2e-5)
        if flip: bmesh.ops.reverse_faces(r0, faces=r0.faces[:])
        m.skins.append((bm, r0, 'body')); return bm
    def rivets(s, normal, step=.12, size=.012, off=.0025, gap=.030, skip=lambda u, v: False, lu=1., lv=1.):
        """Rivet rows beside the seams; lu, lv = metres per unit of u and v."""
        if s.m.lod: return
        bm = bmesh.new(); L = []
        for u in s.us: n = max(2, int((s.fv[1] - s.fv[0]) * lv / step)); L += [(u + gap / lu, lerp(*s.fv, (i + .5) / n)) for i in range(n)]
        for k, v in enumerate(s.vs): n = max(2, int((s.fu[1] - s.fu[0]) * lu / step)); L += [(u, v + gap / lv) for u in (lerp(*s.fu, (i + .5) / n) for i in range(n)) if not s.off(bisect.bisect(s.us, u), k)]
        for u, v in L:
            if not (s.fu[0] < u < s.fu[1] and s.fv[0] < v < s.fv[1]) or skip(u, v): continue
            p, n = s.at(u, v), normal(u, v); x = Vector((0, 1, 0)).cross(n); x = (x if x.length > .2 else Vector((1, 0, 0)).cross(n)).normalized(); y = n.cross(x); p = p + n * off; bm.faces.new([bm.verts.new(p + (x * a + y * b) * size * .6) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))])
        with s.m.paint(): s.m.add(bm, RIVET)
def region(P):
    """Signed distance to a closed outline: negative inside."""
    A = np.array(P, float); B = np.roll(A, -1, 0); D = B - A; L = np.maximum((D ** 2).sum(1), 1e-12); dy = np.where(np.abs(D[:, 1]) < 1e-9, 1e-9, D[:, 1])
    def f(x, y): q = np.array((x, y)); t = np.clip(((q - A) * D).sum(1) / L, 0, 1); d = math.sqrt(((A + D * t[:, None] - q) ** 2).sum(1).min()); return -d if (((A[:, 1] > y) != (B[:, 1] > y)) & (x < D[:, 0] * (y - A[:, 1]) / dy + A[:, 0])).sum() % 2 else d
    return f
def edge_line(P, far):
    """Signed distance to an open curve; `far` = points that close it into the outline of its negative side."""
    A = np.array(P, float); D = A[1:] - A[:-1]; L = np.maximum((D ** 2).sum(1), 1e-12); inside = region(list(P) + list(far)); A = A[:-1]
    def f(x, y): q = np.array((x, y)); t = np.clip(((q - A) * D).sum(1) / L, 0, 1); d = math.sqrt(((A + D * t[:, None] - q) ** 2).sum(1).min()); return -d if inside(x, y) < 0 else d
    return f
def spline(P, n=8):
    """Catmull-Rom curve through plane points."""
    P = [Vector((*p, 0)) for p in P]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[i - 1] if i else 2 * P[0] - P[1], P[i], P[i + 1], P[i + 2] if i + 2 < len(P) else 2 * P[-1] - P[-2]
        for j in range(n): t = j / n; q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); o.append((q.x, q.y))
    return o + [(P[-1].x, P[-1].y)]
def beside(P, d):
    """Curve parallel to an open polyline, d to its right."""
    o = []
    for i, p in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; x, y = b[0] - a[0], b[1] - a[1]; l = math.hypot(x, y); o.append((p[0] + y / l * d, p[1] - x / l * d))
    return o
def prof(x): return (.2969 * math.sqrt(max(0, x)) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4) / .2 # half thickness of a wing section, 0.5 at most
def foil(le, te, th, place, x0=0., x1=1., rot=0., cam=0.):
    """Surface at(s, t) of a wing, fin or flap: s along the span, |t| from the nose (0) to the end (1), t > 0 = upper side. le, te, th (metres) are functions of s; place(s, h, z) puts it into the aircraft."""
    c, d = math.cos(rot), math.sin(rot)
    def at(s, t):
        q = abs(t); C = le(s) - te(s); T = th(s)
        if x0 == 0: x = x1 * q ** 1.7; h = T * prof(x)
        else: x = x0 + (x1 - x0) * q ** 1.4; h = T * prof(x) * min(1, (q * 6) ** .5) + .003
        h = math.copysign(h, t) + cam * C * 4 * x * (1 - x); z = le(s) - x * C
        if rot: zh = le(s) - (x0 + .02) * C; a = z - zh; z, h = zh + a * c - h * d, h * c + a * d
        return place(s, h, z)
    at.t = lambda x: ((x - x0) / (x1 - x0)) ** (1 / (1.7 if x0 == 0 else 1.4)); at.x = lambda t: (x1 * abs(t) ** 1.7 if x0 == 0 else x0 + (x1 - x0) * abs(t) ** 1.4); return at
def endface(m, at, U, mt, flip=False):
    """Closes the blunt rear side of a foil part (spar web)."""
    m.grid([[at(u, 1), at(u, -1)] for u in U], mt, sub=0, flip=flip)
def star(m, fn, r, n=8, ring=True):
    """Our own insignia: outline of an eight-point star in a dark blue disc. fn(x, y) -> (point, normal)."""
    k = 14 if m.lod else 32; C = lambda R, i, o: fn(math.cos(TAU * i / k) * R, math.sin(TAU * i / k) * R)[0] + fn(math.cos(TAU * i / k) * R, math.sin(TAU * i / k) * R)[1] * o; rr_ = (0.02, r * .5, r) if not m.lod else (.02, r)
    with m.paint():
        m.grid([[C(R, i, 0) for i in range(k)] for R in rr_], NAVY, close_u=True, sub=0, flip=True)
        if ring: m.grid([[C(R, i, .001) for i in range(k)] for R in (r, r * 1.09)], WHITE, close_u=True, sub=0, flip=True)
        a = math.pi / n; Ro, Ri = r * .84, r * .47; P0, P1 = Vector((Ro, 0)), Vector((Ri * math.cos(a), Ri * math.sin(a))); d = abs(P0.x * P1.y - P0.y * P1.x) / (P1 - P0).length; q = 1 - r * .105 / d; S = [(Ro if i % 2 == 0 else Ri, a * i + math.pi / 2) for i in range(2 * n)]
        def at(R, t, o): p, nn = fn(math.cos(t) * R, math.sin(t) * R); return p + nn * o
        rows_ = []
        for f in (1, q):
            row = []
            for i in range(2 * n):
                (Ra, ta), (Rb, tb) = S[i], S[(i + 1) % (2 * n)]; A, B = Vector((Ra * math.cos(ta), Ra * math.sin(ta))), Vector((Rb * math.cos(tb), Rb * math.sin(tb)))
                for t in ((0, .5) if not m.lod else (0,)): c = (A + (B - A) * t) * f; p, nn = fn(c.x, c.y); row.append(p + nn * .005)
            rows_.append(row)
        m.grid(rows_, WHITE, close_u=True, sub=0)
def sheet_piece(m, M, w, h, mt, back=ZINC2, bend=.3, seed=0, ribs=2, n=5):
    """Torn, bent panel lying about: front skin, primed back, stiffeners."""
    R = rng(seed); n = 2 if m.lod else n; e = [R.uniform(-.09, .09) for _ in range(8)]; k = R.uniform(-1, 1); q = R.uniform(0, 6)
    def f(u, v): x = (u - .5) * w * (1 + e[int(v * 3.9)] * (u > .9)); y = (v - .5) * h * (1 + e[4 + int(u * 3.9)] * (v > .9)); return Vector((x, y, bend * w * (.35 * k * (u - .5) ** 2 * 4 + max(0, u - .6) ** 2 * 3 * (1 + v) - max(0, .22 - v) ** 2 * 7) + .02 * math.sin(u * 8 + q) * math.sin(v * 7)))
    G = [[f(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)]
    with frame(m, M):
        m.grid(G, mt, sub=0); m.grid([[p - Vector((0, 0, .012)) for p in r] for r in G], back, sub=0, flip=True)
        if not m.lod:
            for i in range(ribs): v = (i + .7) / (ribs + .4); m.tube([f(u, v) - Vector((0, 0, .035)) for u in (.03, .35, .65, .93)], .022, back, seg=4, per=2)

# ================================================ the tail ====================================================================
SC = Sec(keys((6.2, 1.60), (-.4, 1.60), (-2.0, 1.43), (-3.6, .99), (-4.9, .50), (-5.75, .17)), keys((6.2, 1.62), (-.8, 1.62), (-3, 1.50), (-5.75, 1.03)), keys((6.2, 0), (-.4, 0), (-3, .20), (-5.75, .78)), keys((6.2, -1.62), (-.3, -1.62), (-1.8, -1.36), (-3.6, -.62), (-5.0, .14), (-5.75, .56)))
YF = -.74; BH = -1.75; WIN = [3.85, 2.75, 1.65]; WY = .20; DOOR = (-1.02, 1.06, -.66, .98); Z0 = -5.72
PITCH = math.radians(23); ROLL = math.radians(4); POSE = Matrix.Translation((0, 2.02, 1.15)) @ Matrix.Rotation(-PITCH, 4, 'X') @ Matrix.Rotation(ROLL, 4, 'Z')
VIEWS = [((13, 2.6, 9), (0, 2.6, -.6), 52), ((-12.5, 2.8, 8), (0, 2.6, -.6), 52), ((2.6, 1.5, 13), (0, 2.8, 2), 50), ((-11, 4.5, -11), (0, 2.8, -1), 52), ((15.5, 3.2, -1), (0, 2.8, -.8), 52), ((3.6, 1.5, 6.6), (-.3, 1.7, 1.6), 62)]
_base = keys((-1.7, 5.10), (-1.0, 4.95), (-.35, 4.75), (.3, 4.85), (.9, 5.35), (1.6, 5.75), (2.2, 5.35), (2.8, 4.75), (3.4, 4.85), (4.0, 4.70), (4.72, 5.10))
def tear(a):
    """Where the sheet ends (z) at angle a: long tongues, rectangular bites along the panel seams, short teeth."""
    c, s = math.cos(a), math.sin(a); b = sum(d for p, q, d in ((.08, .50, -.62), (1.02, 1.33, -.40), (1.95, 2.42, -.85), (2.98, 3.30, .55), (3.62, 3.98, -.45), (-1.02, -.62, .42)) if p < a < q); return _base(a) + b + .20 * n1(c * 3.1 + 5, s * 3.1, 2.) + .17 * n1(c * 11 + 3, s * 11, 7.)
def curl(a): c, s = math.cos(a), math.sin(a); return .05 + .30 * n1(c * 2.6 + 9, s * 2.6, 4.) + .12 * n1(c * 9, s * 9 + 2, 1.)
def hull(z, a, off=0.):
    """Point of the skin, with the slight buckles of old sheet metal and the curled edge."""
    n = SC.n(z, a); q = clamp(1 - (tear(a) - z) / 1.1); return SC.p(z, a) + n * (off + .0045 * n1(z * 1.9, math.cos(a) * 3, math.sin(a) * 3) + curl(a) * q ** 3)
# paint: a broad band through the windows that sweeps up the fin, with a thin line below it
LOW = spline([(7, -.34), (4, -.34), (1.0, -.33), (-1.0, -.20), (-2.4, .28), (-3.5, 1.12), (-4.35, 2.22), (-5.0, 3.5), (-5.55, 4.9), (-6.2, 7.4)]); UP = spline([(7, .58), (4, .58), (1.0, .60), (-.5, .80), (-1.6, 1.28), (-2.45, 2.05), (-3.15, 3.05), (-3.88, 4.35), (-4.62, 5.7), (-5.3, 7.4)])
BAND = region(LOW + UP[::-1]); LINE = region(beside(LOW, -.12) + beside(LOW, -.19)[::-1]); _lo = edge_line(LOW, [(-9, 7.4), (-9, -9), (7, -9)]); _up = edge_line(UP, [(-9, 7.4), (-9, -9), (7, -9)])
EDGES = [_up, _lo, lambda z, y: _lo(z, y) + .12, lambda z, y: _lo(z, y) + .19] # one cut per paint edge: thin lines are never narrower than a cell
YT = 7.05 # fin top above the axis
f_le = keys((1.1, -.20), (1.62, -.55), (1.80, -1.25), (2.15, -1.95), (2.75, -2.48), (3.6, -3.03), (6.2, -4.62), (6.65, -4.95), (6.92, -5.30), (YT, -5.80)); f_te = keys((1.0, -5.86), (6.5, -6.52), (6.85, -6.46), (YT, -6.14)); f_th = keys((1.1, .40), (1.7, .34), (2.4, .36), (3.4, .33), (6.4, .19), (6.9, .11), (YT, .03))
FIN = lambda s, h, z: Vector((h, s, z)); RUD = foil(f_le, f_te, f_th, FIN, .685, 1, -.20)
def on_rudder(y, z, sx, off=.010):
    """Point of the deflected rudder that lies at height y and level z when it is straight."""
    X = clamp((f_le(y) - z) / (f_le(y) - f_te(y)), .70, .995); return RUD(y, sx * RUD.t(X)) + Vector((sx * off, 0, 0))
def paint_fin(at, seed):
    """Colours of fin and rudder: rubber boot, band, metal."""
    def f(u, v, i, j, seam):
        x = at.x(v); y = u; z = f_le(y) - x * (f_le(y) - f_te(y)); k = (i * 7 + j * 5 + seed) * 31 % 97
        if x < .085 and y > 2.3: return BOOT if not seam or y > 0 and abs(v) < at.t(.08) else SEAM
        if seam: return SEAM
        return REDS[k % 4] if BAND(z, y) < 0 or LINE(z, y) < 0 else METALS[k % 7]
    return f
def flat_fin(at, F): return lambda u, v: F(f_le(u) - at.x(v) * (f_le(u) - f_te(u)), u)
def fin(m):
    for x0, x1, rot in ((0, .665, 0), (.685, 1, -.20)):
        at = foil(f_le, f_te, f_th, FIN, x0, x1, rot); T = at.t; vs = sorted(q * s for s in (1, -1) for q in ((T(.085), T(.36)) if not x0 else (T(.86),))); s = Skin(m, at, (1.15 if not x0 else 1.72, YT), (-1, 1), (2.3, 3.05, 3.9, 4.75, 5.6, 6.35) if not x0 else (2.6, 4.1, 5.7), vs, lambda y: .42 if y < 6.35 else .13, .17, wv=.006, lvs=[q * T(.085) for q in (-1, 1)] if not x0 else (), lus=(2.3, 6.35) if not x0 else (6.35,), k=2)
        [s.cut(flat_fin(at, F)) for F in EDGES]; s.paint(paint_fin(at, 3 if x0 else 11)).done(); endface(m, at, s.U, ZINC2 if not x0 else METALS[4], flip=True)
        s.rivets(lambda u, v: Vector((math.copysign(1, v), 0, 0)), .13, lu=1, lv=1.9, skip=lambda u, v: at.x(v) < .09 or u > 6.7 or abs(v) > .97)
    if not m.lod:
        for y in (2.6, 4.1, 5.7): z = lerp(f_le(y), f_te(y), .675); m.cyl(.035, .10, DULL, (0, y, z), seg=8) # hinges
        for y0, y1 in ((2.2, 3.4),): # trim tab line and horn
            for sx in (1, -1): P = [on_rudder(y, f_te(y) + .20, sx, .001) for y in (y0, (y0 + y1) / 2, y1)]; m.tube(P, .005, SEAM, seg=4, straight=True)
        m.sph(.06, mat(0xb01c10, .12, .1), (0, YT + .01, -5.98), s=(.8, 1, 1.2), seg=10); antenna(m, (0, SC.top(1.9), 1.9), .34, .30, BOOT)
t_le = keys((0, -3.42), (3.6, -4.44), (4.1, -4.66), (4.34, -5.02)); t_te = keys((0, -5.62), (3.7, -5.58), (4.15, -5.46), (4.34, -5.22)); t_th = keys((0, .25), (3.7, .12), (4.2, .07), (4.34, .02))
def tailplane(m, side):
    """side = +1 whole, -1 bent down where its tip struck the ground."""
    def place(s, h, z): b = max(0, s - 2.5) if side < 0 else 0; return Vector((side * (.16 + s - b * b * .05), .60 + .07 * s + h - .20 * b ** 1.5 - .02 * b * (z + 4.5), z))
    for x0, x1, rot in ((0, .66, 0), (.68, 1, .30 if side > 0 else -.12)):
        at = foil(t_le, t_te, t_th, place, x0, x1, rot); T = at.t; vs = sorted(q * s for s in (1, -1) for q in ((T(.095), T(.38)) if not x0 else ())); s = Skin(m, at, (0, 4.34) if not x0 else (.62, 4.12), (-1, 1), (1.0, 2.0, 3.0, 3.8) if not x0 else (1.5, 2.8), vs, lambda y: .55 if y < 3.7 else .16, .17, wv=.006, lvs=[q * T(.095) for q in (-1, 1)] if not x0 else (), lus=(3.8,), k=2)
        def col(u, v, i, j, seam): return BOOT if at.x(v) < .09 else SEAM if seam else METALS[(i * 5 + j * 3 + (side > 0) * 2) % 7] if u < 3.8 else REDS[1]
        s.paint(col).done(flip=side > 0); endface(m, at, s.U, ZINC2 if not x0 else METALS[4], flip=side < 0); s.rivets(lambda u, v: Vector((0, math.copysign(1, v), 0)), .14, lu=1, lv=1.1, skip=lambda u, v: at.x(v) < .1 or abs(v) > .97)
    if not m.lod: m.box(.05, .34, 1.1, METALS[2], (side * .44, .66, -4.6), (0, side * .28, 0), b=.02) # root cuff
def body(m):
    RS = [-4.6, -3.5, -2.4, -1.3, -.2, .9, 2.0, 3.1, 4.2, 5.2]; AS = [-math.pi / 2 + .26 + TAU * i / 12 for i in range(12)]
    s = Skin(m, hull, (Z0, 5.95), (-math.pi / 2, 1.5 * math.pi), RS, AS, lambda z: .52 if z < 3 else .26, TAU / 48, wv=.0075, off=lambda i, k: (i * 5 + k) % 4 == 0, k=1.75)
    s.cut(lambda z, a: z - tear(a)); y = lambda z, a: SC.p(z, a).y; [s.cut(lambda z, a, F=F: F(z, y(z, a))) for F in EDGES]
    PRIMED = {s.cell(-.75, 3.62)[:2]}
    def col(z, a, i, j, seam):
        if z > tear(a): return KILL
        k = (i * 13 + j * 7) % 89; h = y(z, a)
        if seam: return SEAM
        if (i, j) in PRIMED: return ZINC2 # repaired with primed sheet
        return REDS[k % 4] if (BAND(z, h) < 0 or LINE(z, h) < 0) and (i, j) != (7, 4) else METALS[k % 7]
    s.paint(col); W = [(z, sd) for z in WIN[:3] for sd in (1, -1)]
    H = ([Cut(SC.fr(z, WY, sd), rr(.44, .50, .15, 4), .5) for z, sd in W] if not m.lod else []) + [Cut(*pane(SC, [(DOOR[0], DOOR[2], 1), (DOOR[1], DOOR[2], 1), (DOOR[1], DOOR[3], 1), (DOOR[0], DOOR[3], 1)], .12, axis=(1, 0, 0)), .6)]
    s.done(H, wrap=True, lining=ZINC, keep=lambda c: c.z > BH - .1); s.rivets(lambda z, a: SC.n(z, a), .14, lu=1, lv=1.6, skip=lambda z, a: z > tear(a) - .06 or z < -5.3 or a in () or DOOR[0] - .1 < z < DOOR[1] + .1 and DOOR[2] - .1 < y(z, a) < DOOR[3] + .1 and math.cos(a) > 0 or min(abs(z - w) for w in WIN) < .33 and abs(y(z, a) - WY) < .36)
    windows(m, SC, WIN, WY, .42, .48, frame_m=METALS[1], panes=False)
    if m.lod: # dark patches with a light rim instead of real openings
        for w, h, c, off, mt in ((.29, .32, .13, .026, METALS[6]), (.205, .235, .09, .040, GAP)):
            q = bmesh.new()
            for z in WIN[:3]:
                for sd in (1, -1): M = SC.fr(z, WY, sd); q.faces.new([q.verts.new(M @ Vector((x, y_, off))) for x, y_ in ((-w, c - h), (c - w, -h), (w - c, -h), (w, c - h), (w, h - c), (w - c, h), (c - w, h), (-w, h - c))])
            m.add(q, mt)
    m.lathe([(.001, -.13), (.10, -.11), (.17, -.04), (.20, .05)], METALS[2], (0, .795, Z0), (0, 0, 0), seg=16, axis='z'); m.sph(.05, WHITE, (0, .80, Z0 - .12), seg=8)
def inside(m):
    """Frames, stringers, freight floor, bulkhead - all in yellow-green zinc primer."""
    R = rng(5)
    def crush(p): # the last bays are bent out of shape
        q = clamp((p.z - 3.9) / 2.0); a = math.atan2(p.y, p.x); k = 1 - q * q * (.10 + .26 * n1(math.cos(a) * 1.4 + 2, math.sin(a) * 1.4, 3.)); return Vector((p.x * k, p.y * k - q * q * .10 * max(0, p.y), p.z + q * .45 * n1(math.cos(a) * 1.6, math.sin(a) * 1.6 + 4, 1.)))
    with warp(m, crush):
        for i in range(13 if not m.lod else 5):
            z = BH + .55 * (i + 1) * (1 if not m.lod else 2.4); n = 26
            if z < 4.3: rib(m, SC, z, off=.018, h=.085, mt=ZINC2, n=n)
            else:
                for a, b in (((-1.75, -.25), (.15, 3.3)) if z < 5.0 else ((.45, 2.65),)): rib(m, SC, z, a, b, off=.018, h=.085, mt=ZINC2, n=n)
        for i in range(24 if not m.lod else 12):
            a = -math.pi / 2 + .12 + TAU * i / (24 if not m.lod else 12); e = tear(a if a < 4.7 else a - TAU) + R.uniform(-.25, .75) * (1 if not m.lod else .4); d = R.uniform(-.10, .42); y = SC.p(1, a).y; f = lambda z, d=d, a=a: Vector((0, -max(0, z - 4.4) ** 2 * d, 0))
            for z0, z1 in ((BH, DOOR[0] - .06), (DOOR[1] + .06, e)) if math.cos(a) > 0 and DOOR[2] < y < DOOR[3] and not m.lod else ((BH if not m.lod else 3.2, e),): stringer(m, SC, a, z0, z1, off=.016, h=.04, w=.024, mt=ZINC2, droop=f, step=1.5) if abs(y - WY) > .25 else None
    bulk(m, SC, BH, .02, ZINC, t=.04, n=32)
    for x in (-1.05, -.55, .55, 1.05): h = SC.at(BH, 0).x; t = math.sqrt(max(.1, 1 - (x / h) ** 2)); m.box(.06, t * 2.9, .07, ZINC2, (x, 0, BH + .05), b=0)
    m.box(.80, 1.55, .03, mat(0x14150f, .9), (0, YF + .80, BH + .03), b=.01); m.box(.90, .06, .05, METALS[4], (0, YF + 1.62, BH + .04), b=0) if not m.lod else None
    w = abs(SC.shrink(.12).at(0, YF).x)
    for i in range(5): z1 = (4.15, 4.85, 4.45, 4.95, 4.05)[i]; x = (i - 2) * w * .4; m.box(w * .4 - .014, .035, z1 - BH, mat((0x6d6f68, 0x74766c, 0x666860)[i % 3], .55, .6, 0, 1.1), (x, YF, (z1 + BH) / 2), (R.uniform(-.004, .004), 0, 0), b=.004)
    for i in range(11 if not m.lod else 4): z = BH + .55 * (i + 1) * (1 if not m.lod else 2.4); m.box(w * 2, .15, .045, ZINC2, (0, YF - .10, z), (0, R.uniform(-.02, .02) + (.10 if z > 3.8 else 0), 0), b=0)
    if m.lod: return
    for x in (-.62, .62): # roller tracks
        for q in (-.13, .13): m.box(.03, .06, 5.8, METALS[4], (x + q, YF + .045, 1.15), b=0)
        for i in range(14): m.cyl(.026, .22, METALS[2], (x, YF + .055, -.6 + i * .33), axis='x', seg=6, b=0)
    for x, z, k in ((.62, 1.9, 1), (.60, 2.95, .82), (-.62, 2.3, .9)): # crates left on the rollers
        h = .62 * k; m.box(.86 * k, h, .92 * k, 'x' and mat(0x9a7648, .85, 0, 0, 1.1), (x, YF + .09 + h / 2, z), (0, R.uniform(-.2, .2), 0), b=.01, seg=1)
        for d in (-.30, .30): m.box(.90 * k, h + .03, .07, mat(0x7d5d36, .9, 0, 0, 1.1), (x, YF + .09 + h / 2, z + d * k), (0, 0, 0), b=0)
    for s in (1, -1): # wiring runs and ducts along the walls
        m.tube([SC.shrink(.16).at(z, .86, s) for z in (BH + .05, 0, 2, 3.9)] + [SC.shrink(.30).at(4.9, .70, s)], .035, METALS[5], seg=8, per=3); loom(m, [SC.shrink(.14).at(z, .74, s) for z in (BH, 0, 1.8, 3.9)] + [SC.shrink(.30).at(4.8, .55, s), SC.shrink(.45).at(5.3, .1, s)], 4, .03, 3 + s)
    for i in range(9): # what is left of the quilted lining between the frames
        z = BH + .55 * R.randrange(1, 9); s = R.choice((1, -1)); a, b = sorted((SC.ang(z, .52, s), math.pi / 2 - s * R.uniform(-.1, .5))); patch(m, SC, z + .05, z + .5, a, b, .05, INSUL2 if i % 3 else INSUL, 2, 5, .06, i, sag=R.choice((0, 0, .5, .8)))
def onhull(z, y, side, off=.008):
    """letters() mapping like onskin(), but on the skin as built, buckles included."""
    a0 = SC.ang(z, y, side); r = SC.p(z, 0).x
    def f(x, h): zz = z - side * x; a = a0 + side * h / max(.4, abs(SC.w(zz)) * .5 + r * .5); n = SC.n(zz, a); return hull(zz, a) + n * off, n
    return f
def signs(m):
    with m.paint():
        for s in (1, -1):
            letters(m, 'HAVA NƏQLİYYATI', .46, INK, onhull(2.80, .90, s), SAIRA, track=.075, cut=.2); letters(m, 'AZ 1972', .60, INK, onhull(2.2, -.86, s), STENCIL, cut=.22)
        if not m.lod:
            for s in (1, -1):
                for t, z, y, h in (('XİLASETMƏ', -3.0, .95, .085), ('BASMAYIN', -4.2, .62, .07)): letters(m, t, h, INK, onhull(z, y, s, .006), SAIRA, res=1)
    for s in (1, -1): star(m, onhull(-2.18, .44, s, .008 if not m.lod else .03), .54)
    for sx in (1, -1): # serial on the rudder
        for t, y0 in (('AZ', 2.98), ('1972', 2.50)):
            def f(x, h, y0=y0): y = y0 + h; return on_rudder(y, lerp(f_le(y0), f_te(y0), .845) - sx * x, sx, .010 if not m.lod else .02), Vector((sx, 0, 0))
            with m.paint(): letters(m, t, .46, INK, f, SAIRA, cut=.3)
def frames_round_openings(m):
    if m.lod: return
    z0, z1, y0, y1 = DOOR; P = [SC.at(z, y, 1, .012) for z, y in [(z0, y) for y in np.linspace(y0, y1, 6)] + [(z, y1) for z in (lerp(z0, z1, .5),)] + [(z1, y) for y in np.linspace(y1, y0, 6)]]; m.tube(P, .022, METALS[3], seg=5, straight=True); m.box(.10, .05, z1 - z0 + .1, METALS[2], tuple(SC.at((z0 + z1) / 2, y0, 1, -.02)), b=.01)
    for z in (z0 + .25, z1 - .25): p = SC.at(z, y1, 1, .02); m.cyl(.03, .24, DULL, tuple(p + Vector((0, .03, 0))), axis='z', seg=8)
def belly(x, z):
    """Height of the hull above the ground at a plan position (world space), None beside it."""
    I = POSE.inverted()
    for i in range(-4, 115):
        q = I @ Vector((x, i * .04, z))
        if Z0 < q.z < 5.1 and abs(q.x) < SC.w(q.z):
            mi = SC.mid(q.z); k = math.sqrt(1 - (q.x / SC.w(q.z)) ** 2)
            if mi - (mi - SC.bot(q.z)) * k <= q.y <= mi + (SC.top(q.z) - mi) * k: return i * .04
def mound(x, z):
    """Top of the scrap: high beside and behind the sleepers, nothing where a car drives in."""
    r = ((abs(x) / 2.95) ** 3 + (abs(z + .5) / 3.1) ** 3) ** (1 / 3) + .20 * n1(x * 1.5 + 7, z * 1.5, 2.); e = clamp((1 - r) * 2.8) # ragged outline
    h = -.03 + (.42 + .50 * n1(x * .9 + 3, z * .9, 4.) + .30 * n1(x * 2.3, z * 2.3 + 5, 1.) + .34 * smooth(.6, 1.7, abs(x))) * e; b = belly(x, z); return min(h, b + .05) if b is not None else h
def heap(m):
    """World space: sleepers that carry the tail and the dark scrap that has been pushed below it."""
    R = rng(12); TB = [mat(c, .95, 0, 0, 1.2) for c in (0x4d4439, 0x3c342b, 0x5c5246, 0x453a2f)]; ZC = 2.35
    for x in (-.80, .80):
        y = belly(x, ZC) + .06; n = max(2, round(y / .27)); h = y / n
        for k in range(n):
            for q in ((-.42, .42) if m.lod == 0 else (0,)): w = 1.42 + (R.uniform(-.14, .22) if not m.lod else 0); d = R.uniform(.24, .31) if m.lod == 0 else 1.10; m.box(*((w, h * .97, d) if k % 2 else (d, h * .97, w)), TB[R.randrange(4)], (x + (R.uniform(-.09, .09) if k % 2 else q + R.uniform(-.04, .04)), h * (k + .5), ZC + (q + R.uniform(-.04, .04) if k % 2 else R.uniform(-.09, .09))), (0, R.uniform(-.09, .09), 0), b=0)
    n = (15, 17) if not m.lod else (7, 8); C = [BURNT, mat(0x3a2c22, .95, .15, 0, 1.2), mat(0x23262a, .7, .6, 0, 1), RUST]
    P = [[(x + (.10 * n1(x * 3, z * 3, 9.) if not m.lod else 0), max(-.05, mound(x, z)) - .02, z) for x in np.linspace(-3.0, 3.0, n[1])] for z in np.linspace(-3.6, 2.6, n[0])]; bm = bmesh.new(); V = [[bm.verts.new(q) for q in r] for r in P]; T = {}
    for A, B in zip(V, V[1:]):
        for j in range(len(A) - 1):
            for t in ((A[j], B[j], B[j + 1]), (A[j], B[j + 1], A[j + 1])):
                if max(v.co.y for v in t) > .0: T.setdefault(R.randrange(4), []).append([v.co.copy() for v in t])
    bm.free()
    for k, L in T.items():
        q = bmesh.new(); [q.faces.new([q.verts.new(p) for p in t]) for t in L]; m.add(q, C[k])
    MT = [DUSTY, BURNT, FADED, mat(0x5a1a1e, .62, .1, 0, 1.0), DUSTY, BURNT, RUST, FADED, DUSTY, BURNT]
    for i, (x, z, w, h, rx, rz, ry) in enumerate(((1.9, 1.35, 1.7, 1.2, -1.05, .3, .5), (-2.0, 1.45, 1.9, 1.3, -.95, -.2, -.6), (2.5, -.3, 1.6, 1.0, -1.25, .2, 1.3), (-2.45, .15, 1.5, 1.1, -1.0, -.3, -1.2), (1.35, 2.35, 1.3, .8, -1.45, .5, .1), (-1.35, 2.45, 1.2, .9, -1.5, .1, -.3), (2.2, -1.6, 1.4, 1.0, -1.3, -.3, 1.9), (-2.6, -1.2, 1.4, 1.0, -1.42, .3, -1.9), (2.75, .7, 1.0, .8, -1.45, .2, 1.0), (-2.9, .9, 1.1, .8, -1.5, .1, -1.0))):
        if m.lod and i > 5: continue
        sheet_piece(m, Matrix.Translation((x, max(.05, mound(x, z)) + .12, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z'), w, h, MT[i], seed=i + 3, bend=.2 + .03 * i, ribs=1 + i % 2, n=4)
    for i in range(20 if not m.lod else 6): # bent frames, tubes, stringers
        s = R.choice((1, -1)); x, z = s * R.uniform(.9, 2.7), R.uniform(-2.0, 2.2); a = R.uniform(0, TAU); l = R.uniform(.4, 1.0); d = Vector((math.cos(a) * l, R.uniform(.05, .45), math.sin(a) * l)); p = Vector((x, mound(x, z), z)); m.tube([p, p + d * .5 + Vector((0, R.uniform(.0, .15), 0)), p + d], R.choice((.018, .025, .032)), R.choice((BURNT, ZINC2, METALS[4], RUST, BURNT)), seg=4, per=2)
    for x, z, r, c in ((2.85, 1.55, (1.52, .4, .2), RUST), (-2.75, 1.9, (1.5, 1.1, .1), mat(0x2c465c, .7, .2, 0, 1.1))): # drums
        with m.at((x, .28, z), r): m.lathe([(.001, -.42), (.27, -.42), (.285, -.44), (.28, -.15), (.295, -.14), (.27, .13), (.295, .14), (.285, .44), (.27, .42), (.001, .42)] if not m.lod else [(.001, -.43), (.285, -.43), (.285, .43), (.001, .43)], c, seg=14)
    if m.lod: return
    with frame(m, Matrix.Translation((-1.75, .20, 2.75)) @ Matrix.Rotation(1.42, 4, 'Z')): awheel(m, .42, .28, detail=False)
    for p in ((2.3, .02, 2.15), (3.05, .02, -.7)): m.grid([[(p[0] + (u - .5) * .9 + .1 * n1(v * 3, u, p[2]), .02 + .10 * max(0, n1(u * 3, v * 3, p[0]) + .3), p[2] + (v - .5) * .6) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 4)], INSUL2, sub=0, thick=.03, flip=True) # torn quilt
    colbox(m, 2.75, belly(0, ZC), 1.15, (0, belly(0, ZC) / 2, ZC)); solid(m, [[(-2.5, -.1, z0), (2.5, -.1, z0), (2.5, h, z0), (-2.5, h, z0)] for z0, h in ((-2.6, .35), (-1.2, .55), (1.75, .60))], COL)
def hang(m):
    """World space: cables and hoses that hang from the crown on to the floor and from the lower lip into the open."""
    R = rng(8)
    for i in range(11 if not m.lod else 3):
        up = i % 11 < 6; a = R.uniform(.75, 2.4) if up else R.uniform(-2.2, -.9); a_ = a if a > -math.pi / 2 else a + TAU; z = tear(a_) - (R.uniform(.1, .5) if up else -.02); p = POSE @ SC.shrink(R.uniform(.10, .30) if up else .05).p(z, a); b = POSE @ SC.shrink(.12).p(z - .9, a); L = R.uniform(.5, 1.5) if up else R.uniform(.35, .85); r = R.choice((.008, .010, .014, .02, .026)); c = R.choice(WIRES + [BLACK, DULL]); o = Vector((R.uniform(-.15, .15), 0, R.uniform(-.1, .1) if up else R.uniform(.05, .25)))
        for _ in range(1 if r > .012 else 3): e = Vector((R.uniform(-.07, .07), 0, R.uniform(-.05, .05))); l = L * R.uniform(.7, 1); m.tube([b, p, p + o * .4 + e + Vector((0, -l * .25, 0)), p + o * .8 + e * 2 + Vector((0, -l * .65, 0)), p + o + e * 3 + Vector((0, -l, 0))], r, c, seg=4 if r < .015 else 6, per=2)
def collision(m):
    if m.lod: return
    colhull(m, SC, [Z0, -3.6, -1.6, 0, 4.9], 12); L = [(f_le(y), f_te(y), y) for y in (1.2, 2.2, 3.6, YT)]; solid(m, [[(-.16, y, a), (.16, y, a), (.16, y, b), (-.16, y, b)] for a, b, y in L], COL)
    for s in (1, -1): f = lambda x: .60 + .07 * x - (.20 * max(0, x - 2.5) ** 1.5 if s < 0 else 0); solid(m, [[(s * (.16 + x), f(x) + .10, t_le(x)), (s * (.16 + x), f(x) + .10, t_te(x)), (s * (.16 + x), f(x) - .10, t_te(x)), (s * (.16 + x), f(x) - .10, t_le(x))] for x in (0, 2.4, 4.2)], COL)
def weather(P, N, k):
    """Dust on what faces up, darker sheet near the tear, dirt low down."""
    q = noise3(P, .9, 4); m = 1 + .10 * q + .07 * noise3(P, 5., 8); up = np.clip(N[:, 1] - .55, 0, 1) * np.clip(.35 + q, 0, 1) * .35; low = np.clip(1 - P[:, 1] / .9, 0, 1) * .22; return (m * (1 - low))[:, None] * (1 - up[:, None]) + np.array([1.05, .92, .74]) * up[:, None]
def silver(L):
    """Bare metal mirrors the sand on its lower half: a cooler tint there keeps it silver instead of cream."""
    v = L['trim']; k = v['pbr'][:, 1] > .95; d = np.clip(.45 - v['nor'][k, 1] * .8, 0, 1)[:, None]; v['col'] = v['col'].copy(); v['col'][k] *= np.array([1., .97, .93]) * (1 - d) + np.array([.54, .69, .86]) * d; return L
def make(lod):
    m = Wreck('silver_tail', None, lod)
    body(m); inside(m); fin(m); [tailplane(m, s) for s in (1, -1)]; signs(m); frames_round_openings(m); collision(m)
    m.pose(POSE, lambda p: Vector((p.x, max(p.y, -.04 + .03 * n1(p.x * 2, p.z * 2)), p.z))); heap(m); hang(m); return silver(finish(m, weather, rays=28, reach=2.0))
