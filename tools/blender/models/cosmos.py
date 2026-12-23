"""Cosmos: a seventies full-size custom van of the airbrush era, rebuilt as a rolling observatory with teeth."""
from parts import *
from hornet import Lite, Coach, LIGHT, rivets, sweep, rpoly, rrect, dens, FLAT, finish
from mathutils.geometry import delaunay_2d_cdt
A = dict(z0=-2.37, z1=2.27, y1=2.10, w=1.06)
F = dict(x=.855, z=1.46, r=.38, w=.27); R = dict(x=.835, z=-1.34, r=.41, w=.36)
ARF, ARR = (F['z'], .388, .462), (R['z'], .418, .492) # wheel arches: z, y, radius (7 cm of travel over the tyre)
VIEWS = [((4.1, 1.75, 5.6), (0, .98, .05), 36), ((-4.3, 2.3, -5.5), (0, 1.0, -.1), 36), ((8.2, 1.2, 0), (0, 1.05, 0), 38), ((1.6, 1.35, 4.7), (.1, .95, 1.8), 36),
         ((0, 4.0, -8.2), (0, 1.1, 0), 34), ((3.4, 3.6, -3.4), (0, 1.6, -.8), 40), ((-1.9, 1.3, -4.4), (-.1, 1.05, -2.2), 40), ((3.1, .75, 2.9), (.7, .7, .9), 42)]
ALU = mat(0xb6c0d0, .30, .58, 0, .35); GUN = mat(0x3a3c42, .5, .7, 0, .8); DARK = mat(0x131318, .5, .15, 0, .7); STRAW = mat(0xc8ac74, .22, .95, 0, .5); PLATE = mat(0x555a61, .5, .78, 0, 1.); UN = mat(0x17171a, .9, .1, 0, .7)
SHAG = mat(0x7a2fb0, .95, 0, 0, .1); INDIGO = mat(0x3420a8, .28, .1, 0, .3); VELVET = mat(0x7436c4, .8, 0, 0, .1); IVORY = mat(0xe9e6dc, .35, .1, 0, .5); TEAL = mat(0x1cb3a6, .35, .2, 0, .5); WOOD = mat(0x7a4a25, .6, 0, 0, .5)
SMOKE = mat(0x0b0914, .04, 0, 0, .3, 'glass'); BUBBLE = mat(0x1d3f5c, .03, 0, 0, .15, 'glass'); SPACE = mat(0x0b1240, .6, 0, .10, .1)
glow = lambda c, e: mat(c, .3, 0, e, .05)
class Van(Lite):
    """The light kit, but bars thick enough to be looked at get ten sides: with eight every facet turns into an edge."""
    def tube(self, pts, rad, m, seg=12, per=8, **k):
        q = max(rad) if isinstance(rad, (list, tuple)) else rad
        if self.lod or q < .013: return super().tube(pts, rad, m, seg, per, **k)
        Model.tube(self, pts, rad, m, 10 if q < .03 else clamp(seg, 12, 16), min(per, 5), **k)
def mouth(m, r, c=CHROME):
    """Flared end of an exhaust pipe of radius r in one skin: rolled lip outside, soot inside. Opening at z = 0, faces +z."""
    n = 28 if not m.lod else 20; k = r / .046; P = lambda *q: [(a * k, b * k) for a, b in q]
    Model.lathe(m, P((.0465, -.062), (.0510, -.056), (.0545, -.034), (.0565, -.004), (.0567, .001), (.0555, .0045), (.0535, .0050), (.0515, .002)), c, seg=n, axis='z'); Model.lathe(m, P((.0515, .002), (.0495, -.026), (.0430, -.058), (.0400, -.120), (.0, -.121)), GAP, seg=n, axis='z')
def rolled(m, PN, prof, c, R):
    """Sweep along the body like `sweep`, both ends rolled in over the last R metres as on pressed steel."""
    lo = min(h for _, h in prof); mid = (min(o for o, _ in prof) + max(o for o, _ in prof)) / 2; S = []
    for (p, n), q in ((PN[0], PN[1][0]), (PN[-1], PN[-2][0])): u = (q - p).normalized(); S.append([(p + u * R * (1 - math.sin(t)), n, 1 - .5 * (1 - math.cos(t))) for t in (math.pi / 2, 1.15, .65, 0)])
    bm = bmesh.new(); V = [[bm.verts.new(p + Vector((0, mid + (o - mid) * k, 0)) + n * (lo + (h - lo) * k)) for o, h in prof] for p, n, k in S[0] + [(p, n, 1) for p, n in PN[1:-1]] + S[1][::-1]]; N = len(prof)
    for A, B in zip(V, V[1:]): [bm.faces.new((A[j], A[(j + 1) % N], B[(j + 1) % N], B[j])) for j in range(N)]
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)

# ---- coachwork: a silhouette extruded across the car with rounded edges, exact normals ------------------------------
from mathutils.bvhtree import BVHTree
SIL = [(-2.300, .40, .07), (2.180, .40, .07), (2.224, .75, .9), (2.206, 1.082, .155), (2.03, 1.143, .9), (1.805, 1.190, .10), (1.560, 1.590, 3.), (1.292, 1.968, .23), (.70, 2.036, 1.5), (-.60, 2.052, 3.), (-1.55, 2.036, 3.), (-2.185, 1.985, .22), (-2.262, 1.2, 4.)]
DS = .006
def _gauss(s, d): k = int(3 * s / d) + 1; K = np.exp(-.5 * (np.arange(-k, k + 1) * d / s) ** 2); return K / K.sum(), k
def _ring(f, s): K, k = _gauss(s, DS); return np.convolve(np.r_[f[-k:], f, f[:k]], K, 'valid')
def _silhouette():
    """Dense closed polyline through SIL with round corners, then a light low-pass so that curvature has no jumps."""
    n = len(SIL); P = []
    for i in range(n):
        a, b, c = (Vector(SIL[(i + k) % n][:2]) for k in (-1, 0, 1)); r = SIL[i][2]; u, w = (a - b).normalized(), (c - b).normalized(); h = math.acos(clamp(u.dot(w), -1, 1)) / 2; t = min(r / math.tan(h), .42 * min((a - b).length, (c - b).length)) if h < 1.5706 else 0
        r = t * math.tan(h); o = b + (u + w).normalized() * (r / math.sin(h)) if t > 1e-4 else b; p, q = b + u * t - o, b + w * t - o; g = p.angle(q) if t > 1e-4 else 0
        P += [b] if g < 1e-4 else [o + (p * math.sin(g * (1 - j / 16)) + q * math.sin(g * j / 16)) / math.sin(g) for j in range(17)]
    D = []
    for a, b in zip(P, P[1:] + P[:1]): k = max(1, round((b - a).length / DS)); D += [a.lerp(b, j / k) for j in range(k)]
    Q = np.array([tuple(p) for p in D]); S = np.stack([_ring(Q[:, i], .022) for i in (0, 1)], 1); T = np.roll(S, -1, 0) - np.roll(S, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    th = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); k = _ring((np.roll(th, -1) - np.roll(th, 1) + math.pi) % TAU - math.pi, .02) / (2 * DS); return S, np.stack([-T[:, 1], T[:, 0]], 1), k # points, inward normals, curvature
PS, PN, PK = _silhouette(); NP = len(PS)
def blur(pts, a, b, s, n=600):
    """Table of a polyline on a..b smoothed with a Gaussian of width s."""
    x = np.linspace(a, b, n); d = (b - a) / (n - 1); y = np.interp(x, *zip(*pts)); K, k = _gauss(s, d); y = np.convolve(np.r_[2 * y[0] - y[k:0:-1], y, 2 * y[-1] - y[-2:-k - 2:-1]], K, 'valid')
    def g(v): t = clamp((v - a) / d, 0, n - 1.001); i = int(t); return float(y[i] + (y[i + 1] - y[i]) * (t - i))
    return g
SEC = blur(((.34, .915), (.40, .932), (.46, .945), (.56, .966), (.70, .980), (.90, .989), (1.085, .993), (1.103, .986), (1.30, .963), (1.60, .930), (1.80, .902), (1.92, .884), (2.06, .862)), .34, 2.06, .011) # half width over height: rocker tuck, shoulder at 1.09, tumblehome
PLAN = blur(((-2.4, .966), (-2.1, .986), (-1.5, .998), (0, 1.), (1.1, 1.), (1.7, .985), (2.05, .958), (2.3, .925)), -2.4, 2.3, .10)
def swell(z, y):
    """Moulded wheel flares: how far the flank is pulled out around the arches; the crease above the sill dies into them."""
    o = 0; f = 1
    for (za, ya, r), h in ((ARF, .030), (ARR, .036)): d = math.hypot(z - za, y - ya) - r; o = max(o, h * (1 - smooth(.02, .19, d))); f = min(f, smooth(.03, .22, d))
    return o - .011 * f * (1 - smooth(.548, .574, y))
def half(y, z): return SEC(y) * PLAN(z) + swell(z, y)
bowf = lambda y: lerp(.060, .092, smooth(1.0, 1.3, y))
def D(x, y, z):
    """Crowns that a real press gives the flat sheets: bowed front, tail and screen, arched roof and bonnet."""
    q = (x / .95) ** 2; hood = smooth(1.70, 1.84, z) * smooth(1.00, 1.09, y); y2 = y - .050 * q * smooth(1.72, 1.99, y) - .040 * q * hood + .017 * hood * smooth(.455, .385, abs(x)) * smooth(2.20, 2.05, z)
    return Vector((x, y2, z - bowf(y) * q * smooth(.35, 1.5, z) + .035 * q * smooth(-1.5, -2.2, z)))
def edge_radius(z, y):
    r = .165 if y >= 1.93 else .125 if z < 0 else .092 if y > 1.21 and z < 1.80 else .125 if y > 1.02 else .160
    return lerp(.050, r, smooth(.42, .60, y))
ER = _ring(np.array([edge_radius(*p) for p in PS]), .05); _lim = np.where(PK > .5, .80 / np.maximum(PK, .5), 9.) # never tighter than the corner of the silhouette
ER = np.minimum(_ring(np.minimum(ER, np.minimum.reduce([np.roll(_lim, k) for k in range(-9, 10)])), .025), .84 / np.maximum(PK, .1))
EE = 2 / 2.25
def fil(i, a):
    """Rounded edge at silhouette point i: a = 1 on the band (roof, front, floor), 0 on the flank -> point, (z, y) of the flank."""
    i %= NP; r = ER[i]; z, y = PS[i] + PN[i] * r * (1 - math.sin(a * math.pi / 2) ** EE); return D(half(y, z) - r * (1 - math.cos(a * math.pi / 2) ** EE if a < 1 else 1), y, z), (float(z), float(y))
def band(i, x): z, y = PS[i % NP]; return D(x, y, z)
def flank(z, y): return D(half(y, z), y, z)
def nrm(f, u, v, du, dv, ref): n = (f(u + du, v) - f(u - du, v)).cross(f(u, v + dv) - f(u, v - dv)); n.normalize(); return n if n.dot(ref) > 0 else -n
out = lambda i: -Vector((0, PN[i % NP][1], PN[i % NP][0]))
band_n = lambda i, x: nrm(lambda a, b: band(round(a), b), i, x, 2, .004, out(i))
fil_n = lambda i, a: nrm(lambda e, b: fil(round(e), b)[0], i, clamp(a, .02, .98), 2, .015, out(i) + Vector((1.2 * (1 - a) + .02, 0, 0)))
flank_n = lambda z, y: nrm(flank, z, y, .003, .003, Vector((1, 0, 0)))
def at_y(y, front): I = [i for i in range(NP) if (PS[i][0] > 1.2 if front else PS[i][0] < -2.) ]; return min(I, key=lambda i: abs(PS[i][1] - y))
def inside(p, L):
    c = False; x, y = p
    for (a, b), (e, g) in zip(L, L[1:] + L[:1]):
        if (b > y) != (g > y) and x < (e - a) * (y - b) / (g - b) + a: c = not c
    return c
def shell(m):
    lod = m.lod; tol, gap = (.14, .24) if not lod else (.32, .60); FORCE = (.53, .552, .57, .60, 1.055, 1.080, 1.097, 1.115, 1.15) if not lod else (1.09, 1.12); U = []; d = 0; last = None # stations along the silhouette: close where it bends or a crease passes
    for i in range(NP):
        t = PN[i]; ang = 0 if last is None else math.acos(clamp(float(t @ last), -1, 1)); d += DS; y0, y1 = PS[i - 1][1], PS[i][1]
        if last is None or ang > tol or d > gap or (abs(t[0]) > .8 and any((y0 - h) * (y1 - h) <= 0 for h in FORCE)): U.append(i); last = t; d = 0
    if NP - U[-1] < 8: U.pop()
    J = [1, .84, .67, .5, .33, .16, 0] if not lod else [1, .62, .30, 0]; XF = [0, .17, .33, .385, .42, .455, .62] if not lod else [0, .385, .455]
    bm = bmesh.new(); V, N = {}, {}
    def vert(co, n, s=1): v = bm.verts.new((co.x * s, co.y, co.z)); N[v] = Vector((n.x * s, n.y, n.z)); return v
    for k, i in enumerate(U):
        xe = fil(i, 1)[0].x; xs = [x for x in XF if x < xe - .04] + [lerp(XF[-1], xe, .5)] * (xe - XF[-1] > .12)
        while len(xs) < len(XF) + 1: xs.append(lerp(xs[-1], xe, .5))
        for j, (p, n) in enumerate([(band(i, x), band_n(i, x)) for x in xs] + [(fil(i, a)[0], fil_n(i, a)) for a in J]):
            for s in (1, -1): V[k, j, s] = V[k, j, 1] if s < 0 and j == 0 else vert(p, n, s)
    nk, nj, nx = len(U), len(XF) + 1 + len(J), len(XF) + 1
    def add(q, m2): f = bm.faces.new(q); f.material_index = m.slot(m2); f.smooth = True
    def reg(i): # which livery sheet the centre band belongs to
        z, y = PS[i % NP]; return None if y < .43 and abs(PN[i % NP][1]) > .8 else 'B' if z < -2.17 and y < 1.93 else 'F' if z > 2.14 and y < 1.06 else 'F' if 1.215 < y < 1.93 and z > 0 else 'T'
    for k in range(nk):
        i0, i1 = U[k], U[(k + 1) % nk] + (NP if k == nk - 1 else 0); r0 = reg((i0 + i1) // 2)
        for j in range(nj - 1):
            for s in (1, -1):
                q = [V[k, j, s], V[k, j + 1, s], V[(k + 1) % nk, j + 1, s], V[(k + 1) % nk, j, s]]; add(q if s < 0 else q[::-1], UN if r0 is None and j < nj - 3 else but(PAINT, region='S' if j >= nx + len(J) // 2 - 1 or r0 is None else r0))
    # flank: long rows, fans round the arches, triangulated inside the edge loop
    L = [fil(i, 0)[1] for i in U]; pts = []; far = lambda z, y: min(math.hypot(z - za, y - ya) - r for za, ya, r in (ARF, ARR))
    for za, ya, r in (ARF, ARR):
        for dr in ((-.03, .0, .03, .06, .09, .12, .15, .185) if not lod else (-.03, .03, .10, .18)):
            for a in np.linspace(-.35, math.pi + .35, 46 if not lod else 16):
                q = (za + math.cos(a) * (r + dr), ya + math.sin(a) * (r + dr))
                if q[1] < (1.02 if not lod else 1.03): pts.append(q)
    for y in ((.47, .505, .535, .55, .561, .573, .59, .66, .80, .94) if not lod else (.50, .58, .85)): pts += [(z, y) for z in np.arange(-2.2, 2.2, .13 if not lod else .42) if far(z, y) > (.215 if not lod else .30)]
    for y in ((1.045, 1.065, 1.080, 1.090, 1.100, 1.112, 1.135, 1.19, 1.33, 1.48, 1.63, 1.78) if not lod else (1.07, 1.10, 1.16, 1.50)): pts += [(z, y) for z in np.arange(-2.2, 2.2, .14 if not lod else .40)]
    ok = [p for p in pts if inside(p, L) and min(math.dist(p, q) for q in L) > (.030 if not lod else .08)]
    vc, _, tr, ov, *_ = delaunay_2d_cdt([Vector(p) for p in L + ok], [(i, (i + 1) % len(L)) for i in range(len(L))], [], 1, 1e-7); W = {}
    for s in (1, -1):
        for i, p in enumerate(vc): o = ov[i][0] if ov[i] else None; W[i, s] = V[o, nj - 1, s] if o is not None and o < len(L) else vert(flank(p.x, p.y), flank_n(p.x, p.y), s)
        for t in tr:
            a, b, c = (W[i, s].co for i in t); q = [W[i, s] for i in t]; add(q if (b - a).cross(c - a).x * s > 0 else q[::-1], but(PAINT, region='S'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.verts.index_update(); bm.verts.ensure_lookup_table(); NV = [N[v] for v in bm.verts]
    t = bm.copy(); bmesh.ops.triangulate(t, faces=t.faces[:]); t.verts.ensure_lookup_table(); ref = (BVHTree.FromBMesh(t), [[v.co.copy() for v in f.verts] for f in t.faces], [[NV[v.index] for v in f.verts] for f in t.faces]); t.free(); m.bvh = ref[0]
    for (z, y, r), w in ((ARF, .90), (ARR, .84)):
        for s in (1, -1): bm = m.cut(bm, r, w, (s * 1.0, y, z), LINING, 72)
    m.skins.append((bm, ref, 'body')); m.body = bm; return Coach(m)
def lip(m, z, y, r, c, y0=.426, y1=.426, w=.036, out=.014, inn=.05):
    """Rolled edge of a wheel arch, read off the skin. Its ends (heights y0 in front, y1 behind) sink into the panel."""
    a0, a1 = math.asin((y0 - y) / r), math.pi - math.asin((y1 - y) / r); n = 44 if not m.lod else 16; P = []; x = .9
    for i in range(n + 1):
        t = i / n; t = t + .35 * math.sin(TAU * t) / TAU * -1; a = lerp(a0, a1, t); f = smooth(0, .24, min(a - a0, a1 - a)); row = [] # stations closer together near the ends
        for rr, o in ((r + lerp(.010, w, f), -.018), (r + lerp(.006, w * .68, f), out * .5), (r + lerp(.003, w * .28, f), out), (r - .003, out * .85), (r - .009, out * .3), (r - .007, -inn)): q = max(rr, r + .004); g = m.hit((3, y + math.sin(a) * q, z + math.cos(a) * q), (-1, 0, 0))[0]; x = g.x if g else x; row.append((x + (o if o < 0 else lerp(-.007, o, f)), y + math.sin(a) * rr, z + math.cos(a) * rr))
        P.append(row)
    for s in m.sides(): m.grid(P, but(c, region='S') if c['layer'] == 'body' else c, sub=0)
def wrap(y, zend, front=True, k=8, lift=0.):
    """[(point, normal), ...] round the nose or the tail at height y, from the right flank to the left one: a level section of the body."""
    t = max(y, .475); i = at_y(t, front); xe = fil(i, 1)[0].x; k = k // 2 if LIGHT[0] else k; J = range(i - 24, i + 25); H = [(band(i, xe * j / k), band_n(i, xe * j / k)) for j in range(k)]
    for a in ((1, .87, .74, .61, .48, .35, .22, .10, 0) if not LIGHT[0] else (1, .6, .3, 0)): j = min(J, key=lambda j: abs(fil(j, a)[0].y - t)); H.append((fil(j, a)[0], fil_n(j, a)))
    z = H[-1][0].z; n = max(1, round(abs(z - zend) / (.12 if not LIGHT[0] else .3))); H += [(flank(lerp(z, zend, j / n), t), flank_n(lerp(z, zend, j / n), t)) for j in range(1, n + 1)]; H = [(Vector((p.x, y, p.z)) + Vector((q.x, 0, q.z)).normalized() * lift, Vector((q.x, 0, q.z)).normalized()) for p, q in H]; return [(Vector((-p.x, p.y, p.z)), Vector((-q.x, q.y, q.z))) for p, q in H[:0:-1]] + H
def face_to(n, up=(0, 1, 0)):
    """Euler angles that turn +z to n and keep y near up."""
    z = Vector(n).normalized(); x = Vector(up).cross(z).normalized(); return tuple(Matrix((x, z.cross(x), z)).transposed().to_euler('XYZ'))
def bold(m, s, size, c, p=(0, 0, 0), r=(0, 0, 0), t=.006, k=.03, res=4):
    """Raised lettering with fattened strokes, else like Model.text."""
    if m.lod: return
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = t / 2; cu.offset = size * k; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = res; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES_ONLY'); m.add(bm, c, p, r); bpy.data.objects.remove(o)
def spline(P, per=6):
    """The same Catmull-Rom curve that Model.tube draws, as a point list."""
    P = [Vector(p) for p in P]; n = len(P); g = lambda k: P[k] if 0 <= k < n else P[0] * 2 - P[1] if k < 0 else P[-1] * 2 - P[-2]; o = []
    for i in range(n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [j / per for j in range(per)]]
    return o + [P[-1]]
def seam(C, fn, pts, closed=False, w=.010, depth=.014, step=.08):
    """Shut line through any surface fn(u, v) -> (point, normal)."""
    if C.m.lod: return
    P = dens(pts, step, closed); n = len(P); rows = []; mi = C.m.slot(GAP)
    for i in range(n):
        a = Vector(P[i]) - Vector(P[i - 1]) if closed or i else Vector(P[1]) - Vector(P[0]); b = Vector(P[(i + 1) % n]) - Vector(P[i]) if closed or i < n - 1 else a; a.normalize(); b.normalize(); t = (a + b).normalized(); k = w / 2 / max(.5, t.dot(b)); o = Vector((-t.y, t.x)) * k
        p, q = fn(P[i][0] + o.x, P[i][1] + o.y), fn(P[i][0] - o.x, P[i][1] - o.y); rows.append([C.bm.verts.new(x) for x in (p[0] + p[1] * .02, q[0] + q[1] * .02, q[0] - q[1] * depth, p[0] - p[1] * depth)])
    for f in [C.bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[(i + 1) % n][(j + 1) % 4], rows[(i + 1) % n][j])) for i in range(n if closed else n - 1) for j in range(4)] + ([] if closed else [C.bm.faces.new(rows[0]), C.bm.faces.new(rows[-1])]): f.material_index = mi

# ---- glass and doors --------------------------------------------------------------------------------------------
WIN = [(1.500, 1.258), (1.165, 1.795), (.20, 1.795), (.20, 1.258)]; SLOT = (-.90, 1.560, -.09, 1.715, .068); PORT = (-1.72, 1.545, .195)
SCREEN = rpoly([(-.815, 1.258), (0, 1.250), (.815, 1.258), (.772, 1.55), (.705, 1.838), (0, 1.848), (-.705, 1.838), (-.772, 1.55)], [.07, 1e-5, .07, .9, .07, 1e-5, .07, .9], 6)
def arch_pts(z, y, r, a0, a1, n): return [(z + math.cos(lerp(a0, a1, i / n)) * r, y + math.sin(lerp(a0, a1, i / n)) * r) for i in range(n + 1)]
def bead(C, v, pts): sweep(C.m, C.path(v, pts, True, .12), [(.0125, .002), (.0145, .0125), (.0195, .0125), (.0215, .002)], CHROME)
def glazing(m, C):
    S = SCREEN if not m.lod else rpoly([(-.815, 1.254), (.815, 1.254), (.705, 1.842), (-.705, 1.842)], .07, 3)
    C.opening('F', S, .05, BLACK); C.pane('F', S, .012, SMOKE); C.frame('F', S, BLACK, .036, .009, .006); m.lod or bead(C, 'F', S)
    W = rpoly(WIN, [.05, .06, .05, .05]); q = rrect(*SLOT)
    for v in 'LR':
        C.opening(v, W, .045, BLACK); C.pane(v, W, .014, SMOKE); C.frame(v, W, BLACK, .024, .007, .006); m.lod or bead(C, v, W)
        C.rail(v, [(1.03, 1.262), (1.00, 1.79)], FLAT(.022, .008, -.02), CHROME)
        C.opening(v, q, .045, BLACK); C.pane(v, q, .014, SMOKE); C.frame(v, q, CHROME, .020, .010, .005)
    for s in (1, -1): b = [(s * x, y) for x, y in rrect(.115, 1.27, .685, 1.625, .055)]; C.opening('B', b, .045, BLACK); C.pane('B', b, .014, SMOKE); C.frame('B', b, BLACK, .024, .007, .006); m.lod or bead(C, 'B', b)
def porthole(m, C):
    z, y, r = PORT; c = [(z + math.cos(a) * r, y + math.sin(a) * r) for a in np.linspace(0, TAU, 33 if not m.lod else 17)[:-1]]
    for v in 'LR': C.opening(v, c, .075, DARK, SPACE)
    p, n = C.on('L', z, y); e = face_to(n); T = random.Random(7)
    for s in m.sides():
        with m.at(p, e):
            m.lathe([(r + .036, -.02), (r + .040, .004), (r + .030, .017), (r + .008, .020), (r - .004, .012), (r - .006, -.05)], CHROME, seg=44, axis='z')
            h = .100; k = 7 if not m.lod else 4; RS = (r * r + h * h) / (2 * h); m.lathe([(math.sin(t) * RS if t > 0 else 0, h - RS + math.cos(t) * RS) for t in [math.asin(r / RS) * (1 - i / k) for i in range(k + 1)]], BUBBLE, seg=36, axis='z')
            m.sph(.060, glow(0x24c3b4, .55), (-.045, -.03, -.035), seg=16); m.lathe([(.080, -.001), (.108, 0), (.080, .001)], glow(0xe7c8ff, .8), (-.045, -.03, -.035), (.45, .35, 0), seg=24, axis='z'); m.sph(.022, glow(0xff5fb8, .9), (.085, .075, -.03), seg=10)
            if not m.lod:
                for i in range(10): a = i / 10 * TAU; m.cyl(.0065, .007, STEEL, (math.cos(a) * (r + .021), math.sin(a) * (r + .021), .019), axis='z', seg=6, b=0)
                for i in range(26): a, q = T.uniform(0, TAU), r * .93 * math.sqrt(T.random()); Model.lathe(m, [(T.choice((.0022, .003, .0045)), 0), (0, 0)], glow(T.choice((0xffffff, 0xbfe9ff, 0xffd0f0)), 3.), (math.cos(a) * q, math.sin(a) * q, -.0705), axis='z', seg=6)
def doors(m, C):
    f = [(.09, .455)] + arch_pts(*ARF[:2], .528, math.pi - .127, 1.385, 9) + [(1.562, 1.0), (1.578, 1.235), (1.222, 1.842), (.09, 1.842)]; s = [(.03, .455), (.03, 1.842), (-.985, 1.842), (-.985, .93)] + arch_pts(*ARR[:2], .558, .90, .067, 7)
    fr = [.03] + [1e-5] * 10 + [.05, .05, .05, .04]; sr = [.03, .05, .05, 1e-5] + [1e-5] * 8
    for v in 'LR': C.groove(v, rpoly(f, fr), step=.09)
    C.groove('R', rpoly(s, sr), step=.09); C.groove('L', rrect(-2.045, .855, -1.905, .995, .025), w=.007); C.rail('R', [(-1.0, 1.822), (-1.98, 1.822)], FLAT(.020, .007), STEEL)
    zs = [(1.62, 1.262), (1.262, 1.872), (1.12, 1.884), (.2, 1.888), (-1.2, 1.888), (-2.02, 1.884), (-2.10, 1.872)] # rain gutter
    for v in 'LR': C.rail(v, zs, [(-.009, -.004), (-.010, .012), (-.004, .017), (.008, .013), (.008, -.004)], CHROME)
    for i, (v, z, y) in enumerate((('L', .20, 1.150), ('R', .20, 1.150), ('R', -.10, 1.150))):
        p, n = C.on(v, z, y)
        with m.at(p, face_to(n)):
            m.box(.150, .030, .010, CHROME, (0, 0, .004), b=.004); m.tube([(-.062, 0, .006), (-.055, 0, .026), (0, 0, .032), (.055, 0, .026), (.062, 0, .006)], .0085, CHROME, seg=8, per=3, squash=(1.2, .7)); m.cyl(.011, .012, CHROME, (.050 if v == 'L' else -.050, 0, .012), axis='z', seg=10)
    p, n = C.on('L', -1.975, .925)
    with m.at(p, face_to(n)): m.cyl(.020, .012, CHROME, (0, 0, .004), axis='z', seg=14); m.box(.026, .005, .005, GAP, (0, 0, .011), b=0)
    c = rrect(-.79, .685, .79, 1.835, .06); C.groove('B', c, step=.09); C.groove('B', [(0, .698), (0, 1.822)], False, step=.09)
    for x in (-1, 1):
        for y in (.80, 1.22, 1.72):
            p, n = C.on('B', x * .79, y)
            with m.at(p, face_to(n)): m.box(.085, .042, .014, CHROME, (0, 0, .004), b=.005); m.cyl(.0095, .050, CHROME, (0, 0, .013), seg=8)
    p, n = C.on('B', -.045, 1.10)
    with m.at(p, face_to(n)): m.box(.030, .16, .012, CHROME, (0, 0, .004), b=.005); m.tube([(0, .055, .008), (0, .048, .034), (0, -.045, .034), (0, -.055, .008)], .0085, CHROME, seg=8, per=3)

# ---- nose ---------------------------------------------------------------------------------------------------------
def rloop(w, h, r, z, n=4): return [(x, y, z) for x, y in rrect(-w / 2, -h / 2, w / 2, h / 2, r, n)]
def rectlamp(m, w, h, bulb=2.):
    """Rectangular lamp of the time: chrome bezel, silvered bowl, bulb, fluted lens. Faces +z, bezel front at z = 0."""
    Z = Vector((0, 0, 1)); sweep(m, [(Vector(p), Z) for p in rloop(w, h, .022, 0)], [(-.004, -.05), (-.004, -.006), (.004, .002), (.013, .002), (.018, -.006), (.018, -.05)] if not m.lod else [(-.004, -.05), (0, .002), (.018, -.004), (.018, -.05)], CHROME)
    BO = mat(0xf0f3f6, .22, .55, .55, .05); m.grid([rloop(w * a, h * a, .022 * a, -z) for a, z in ((1, .010), (.94, .024), (.66, .046), (.12, .054))], BO, close_u=True, sub=0); m.box(w * .13, h * .13, .004, BO, (0, 0, -.054), b=0); m.sph(h * .17, glow(0xfff3d6, 7.), (0, 0, -.034), seg=12)
    if not m.lod: [m.box(.0045, h * .93, .005, mat(0xffffff, .15, 0, .75, .05), (w * t, 0, -.010 + .004 * (1 - abs(t) * 2)), b=0) for t in np.linspace(-.42, .42, 8)]; m.box(w * .93, .0045, .005, mat(0xffffff, .15, 0, .75, .05), (0, 0, -.009), b=0)
    m.grid([rloop(w * a, h * a, .022 * a, -z) for a, z in ((1, .006), (.80, -.001), (.40, -.004), (.01, -.005))], LENS, close_u=True, sub=0)
def planet(m, r, p, e=(0, 0, 0), c=CHROME, ring=CHROME):
    """Our badge: a ringed planet."""
    with m.at(p, e): m.sph(r, c, s=(1, 1, .45), seg=24); m.lathe([(r * 1.30, -.003), (r * 1.87, -.003), (r * 1.85, .003), (r * 1.32, .003), (r * 1.30, -.003)], ring, (0, 0, r * .10), (1.12, .30, 0), seg=32, axis='z')
def nose(m, C):
    M = rrect(-.850, .662, .850, .966, .045); C.opening('F', M, .060, DARK, DARK); C.frame('F', M, CHROME, .026, .016, .006, .05)
    for s in m.sides():
        p, n = C.on('F', .690, .814)
        with m.at(p - n * .010, face_to(n)): rectlamp(m, .262, .180)
        for v, (a, b) in (('F', (.70, .612)),):
            q = rrect(a - .115, b - .018, a + .115, b + .018, .010); p, n = C.on(v, a, b)
            with m.at(p, face_to(n)): m.box(.246, .052, .012, CHROME, (0, 0, .002), b=.005); m.cushion(.226, .034, .026, AMBER, (0, 0, .008), k=.3, sub=0)
    zf = lambda x, y, d=.028: C.on('F', x, y)[0].z - d # expanded metal between the lamps
    y0, y1, w = .650, .978, .535; H = y1 - y0; step = .046 if not m.lod else .092
    for k in np.arange(-w - H, w, step):
        for t in (1, -1):
            a, b = max(-w, k), min(w, k + H); u = [(x * t, y0 + (x - k)) for x in (a, b)]
            if b - a > .02: m.tube([(x, y, zf(x, y)) for x, y in u], .0042, GUN, seg=4, cap=False)
    for x in (-w, w): m.box(.016, H, .03, CHROME, (x, (y0 + y1) / 2, zf(x, .81, .020)), b=.004)
    m.box(2 * w, .012, .018, CHROME, (0, .814, zf(.3, .81, .024)), b=.003) if m.lod else m.tube([(x, .814, zf(x, .814, .020)) for x in np.linspace(-w, w, 9)], .0075, CHROME, seg=6, straight=True)
    planet(m, .046, (0, .814, zf(0, .814, .004)), (0, 0, .35))
    if not m.lod:
        for i, ch in enumerate('COSMOS'): x = (i - 2.5) * .150; p, n = C.on('F', x, 1.027); bold(m, ch, .081, CHROME, p + n * .002, face_to(n), .012, res=6)
    # bumper with a rubber strip, chin spoiler with two brake ducts
    P = wrap(.515, 1.932); CH = but(PAINT, region='S'); Q = wrap(.43, 1.924)
    if m.lod: sweep(m, P, [(-.055, -.02), (-.046, .046), (.046, .046), (.055, -.02)], CHROME, False); sweep(m, Q, [(.045, .004), (-.138, .036), (-.146, .028), (.045, -.012)], CH, False); sweep(m, Q, [(-.130, .026), (-.142, .050), (-.156, .030)], BLACK, False)
    else:
        rolled(m, P, [(-.050, -.03), (-.056, .020), (-.046, .046), (-.018, .057), (.018, .057), (.046, .046), (.056, .020), (.050, -.03)], CHROME, .040); rolled(m, P[2:-2], [(-.013, .050), (-.011, .065), (.011, .065), (.013, .050)], RUBBER, .012)
        sweep(m, Q, [(.045, .004), (.0, .0035), (-.045, .006), (-.095, .015), (-.138, .036), (-.146, .029), (-.100, .003), (-.045, -.010), (.045, -.012)], CH, False); rolled(m, Q, [(-.128, .024), (-.134, .046), (-.150, .052), (-.156, .040), (-.146, .022)], BLACK, .015) # chin with a rubber lip
    for s in m.sides(): # brake ducts outside the push bar
        p = C.on('F', .655, .47)[0]
        with m.at((.655, .364, p.z + .014), (-.30, .16, 0)): m.lathe([(.049, -.03), (.052, .010), (.047, .016), (.041, .008), (.038, -.03)], CHROME, seg=24, axis='z'); m.cyl(.041, .004, GAP, (0, 0, -.002), axis='z', seg=18, b=0); m.lod or [m.box(.082, .004, .004, STEEL, (0, y, .002), b=0) for y in (-.018, 0, .018)]
    # bonnet: shut lines, cowl grille, hinges of the gun plinth
    i0 = at_y(1.0, True); i1 = min(range(NP), key=lambda i: math.dist(PS[i], (1.835, 1.186)) if PS[i][0] > 1.7 else 9); f = lambda u, v: (band(int(v / DS), u).lerp(band(int(v / DS) + 1, u), v / DS % 1), band_n(round(v / DS), u)); lo, hi = i0 * DS, i1 * DS
    seam(C, f, rpoly([(-.70, hi), (-.70, lo - .01), (.70, lo - .01), (.70, hi)], [0, .05, .05, 0]))
    if not m.lod:
        for x in np.linspace(-.56, .56, 15): p, n = C.on('T', x, 1.865); m.box(.052, .004, .013, GAP, p + n * .0005, face_to(-Vector((0, n.z, -n.y))), b=0)
    x, z = GUNP[0], GUNP[2]; t = GUNP[1] - .190; yb = lambda z, x=x: C.on('T', x, min(z, 2.17))[0].y # bracket of the machine-gun: plate on two gussets
    m.box(.240, .014, .370, PLATE, (x, t - .007, z), b=.004); m.box(.30, .010, .24, PLATE, (x, yb(1.965) + .003, 1.965), (math.atan2(yb(1.87) - yb(2.06), .19), 0, 0), b=.003); bolts(m, [(x + a, yb(1.965 + b, x + a) + .010, 1.965 + b) for a in (-.135, .135) for b in (-.095, .095)], .010, axis='y')
    m.plate([(1.880, yb(1.880) - .012), (2.17, yb(2.17) - .012), (2.232, t - .034), (2.232, t - .012), (1.880, t - .012)], .150, PLATE, (x, 0, 0), (0, -math.pi / 2, 0), b=.004); m.lod or [m.cyl(.020, .004, CHROME, (x + e * .0755, lerp(yb(z), t, .5), z), axis='x', seg=14) for e in (-1, 1) for z in (2.07, 2.15)]
    for s in m.sides(): # side markers
        for z, y, c in ((2.035, .735, AMBER), (-2.10, .735, TAILL)):
            p, n = C.on('L', z, y)
            with m.at(p, face_to(n)): m.box(.106, .040, .010, CHROME, (0, 0, .002), b=.004); m.box(.090, .026, .016, c, (0, 0, .004), b=.005)
def pushbar(m, C):
    z = C.on('F', 0, .6)[0].z + .170; T = .023
    with relayer(m, 'part:push'):
        m.tube([(-.455, .300, z - .10), (-.465, .42, z - .015), (-.470, .66, z), (-.455, .87, z - .008), (-.385, .935, z - .014), (0, .945, z - .008), (.385, .935, z - .014), (.455, .87, z - .008), (.470, .66, z), (.465, .42, z - .015), (.455, .300, z - .10)], T, CHROME, seg=12, per=5)
        for y, a in ((.42, .465), (.60, .470)): m.tube([(-a, y, z), (0, y, z + .012), (a, y, z)], T * .85, CHROME, seg=10, per=5)
        for x in (-.185, .185): m.tube([(x, .315, z - .09), (x, .44, z + .008), (x, .70, z + .010), (x, .940, z - .008)], T, CHROME, seg=12, per=4); m.cushion(.052, .34, .030, RUBBER, (x, .67, z + .033), k=.4, sub=1)
        for x in (-.185, .185, -.455, .455): m.tube([(x, .50, z - .175), (x, .50, z)], .017, STEEL, seg=8); m.box(.080, .10, .014, PLATE, (x, .50, z - .104), b=.004)
        for x in (-.325, .325): # driving lamps with star covers
            with m.at((x, .770, z + .006)): m.lathe([(0, -.075), (.050, -.066), (.078, -.030), (.084, 0), (.079, .008), (.072, .002)], CHROME, seg=26, axis='z'); m.lathe([(.074, .0), (.060, .012), (.030, .020), (0, .022)], glow(0xfff1c8, 1.5), seg=26, axis='z'); m.box(.150, .010, .006, CHROME, (0, 0, .022), b=.002); m.box(.010, .150, .006, CHROME, (0, 0, .022), b=.002); m.tube([(0, .078, -.02), (0, .125, -.015), (0, .168, -.012)], .009, CHROME, seg=8)

# ---- flanks, tail ---------------------------------------------------------------------------------------------------
def flanks(m, C):
    for s in m.sides():
        x, y = .957, .283; d = Vector((.060, -.004, -.135)).normalized(); o = Vector((x + .072, y - .004, -.735)) # collector pipe, domed in front, flared mouth behind
        m.tube([(x - .004, y, .905), (x, y, .60), (x, y, -.45), (x + .012, y, -.60), o - d * .060], .046, CHROME, seg=16, per=4, cap=False); m.lathe([(.046 * math.cos(t), .040 * math.sin(t)) for t in (0, .35, .70, 1.05, 1.35)] + [(0, .040)], CHROME, (x - .004, y, .905), seg=16, axis='z')
        with m.at(o, face_to(d)): mouth(m, .046)
        for z in (.80, .665, .53, .395): m.tube([(.78, .45, z + .085), (.90, .415, z + .078), (x - .012, .355, z + .035), (x - .003, y + .012, z - .055)], [.027, .027, .026, .024], STRAW, seg=10, per=5, cap=False); m.lod or m.tor(.030, .006, STEEL, (.895, .418, z + .078), (0, 0, 1.25), seg=14, seg2=4)
        for z in (.10, -.40): m.tor(.049, .007, STEEL, (x, y, z), axis='z', seg=18, seg2=5); m.box(.012, .12, .032, STEEL, (x - .015, y + .10, z), b=.002)
        p = C.on('L', 1.315, 1.30)[0]; q = p + Vector((.135, .100, .01)); 
        with m.at(q, (0, .10, 0)): m.cushion(.158, .222, .070, INDIGO, (0, 0, .012), k=.42, sub=1 - m.lod); m.plate(rrect(-.077, -.109, .077, .109, .040, 4), .020, CHROME, (0, 0, -.016), b=.004); m.plate(rrect(-.066, -.098, .066, .098, .031, 3), .006, mat(0xaebcc4, .03, 1, 0, .1), (0, 0, -.025), b=0)
        
        for h, g in ((.075, .02), (-.065, -.03)): m.tube([p + Vector((-.006, h + .06 + g, -.01)), p + Vector((.06, h + .10, .0)), q + Vector((-.02, h, .012))], .0085, CHROME, seg=8, per=3); m.box(.012, .05, .04, CHROME, p + Vector((0, h + .06 + g, -.01)), b=.004)
def rear(m, C):
    for s in (1, -1): # upright tail lamps that follow the corner
        X = lambda a, b, c, d, r: [(s * x, y) for x, y in rrect(a, b, c, d, r)]; o = X(.822, .790, .925, 1.150, .020); C.opening('B', o, .030, CHROME, DARK); C.frame('B', o, CHROME, .016, .014, .004, .02)
        for a, b, c, Y in ((.985, 1.140, TAILL, (1.016, 1.047, 1.078, 1.109)), (.898, .975, AMBER, (.9235, .9495)), (.800, .888, mat(0xf2ede0, .15, .1, .5, .1), (.829, .859))): # lenses pressed in one piece with their ribs
            k = 6 if not m.lod else 2; rows = [(a, .007, .0), (a + .003, .002, .002), (a + .009, 0, .003)][m.lod * 2:] + [(y + d, 0, h) for y in (Y if not m.lod else ()) for d, h in ((-.0045, .003), (-.0016, .0078), (.0016, .0078), (.0045, .003))] + [(b - .009, 0, .003), (b - .003, .002, .002), (b, .007, .0)][:3 - m.lod * 2]
            m.grid([[(lambda p, n: p + n * h)(*C.on('B', s * lerp(.832 + q, .915 - q, i / k), y)) for i in range(k + 1)] for y, q, h in rows], c, sub=0, flip=s > 0)
    for x in (-.66, -.115, 0, .115, .66): p, n = C.on('B', x, 1.905); m.box(.074, .026, .012, CHROME, p, face_to(n), b=.004); m.cushion(.060, .017, .026, TAILL, p + n * .008, face_to(n), k=.3, sub=0)
    # bolted plates below the doors, number plate, hooks
    zb = C.on('B', 0, .55)[0].z
    for s in m.sides(): armor(m, .46, .275, (.690, .520, zb - .022), (0, math.pi + .055, 0), 0x4d5258, .014); [m.cyl(.018, .100, GUN, (x, y, zb + .002), axis='z', seg=8) for x in (.40, .56, .82) for y in (.45, .60)]
    armor(m, .96, .285, (0, .515, zb - .044), (0, math.pi, 0), 0x5d636a, .016); plate(m, (0, .512, zb - .066), 'MOON 69', (0, math.pi, 0), w=.42, h=.112); m.box(.26, .026, .040, CHROME, (0, .594, zb - .070), b=.010); m.box(.20, .010, .010, glow(0xfff0cc, 2.), (0, .580, zb - .074), b=0)
    for s in m.sides(): m.tube([(.335, .40, zb - .03), (.335, .405, zb - .10), (.335, .455, zb - .118), (.335, .50, zb - .09)], [.017, .017, .014, .010], CHROME, seg=10, per=5); spikes(m, [(.60, .56, zb - .034), (.78, .56, zb - .030), (.60, .47, zb - .034), (.78, .47, zb - .030)], .085, .020, STEEL, (0, 0, -1))
    # ladder on the left door
    E = spline([(0, .690, zb + .03), (0, .690, zb - .050), (0, .76, zb - .072), (0, 1.25, zb - .062), (0, 1.72, zb - .046), (0, 1.93, zb - .012), (0, 2.050, zb + .080), (0, 2.080, zb + .22), (0, 2.050, zb + .31), (0, 1.99, zb + .335)], 4 if not m.lod else 2)
    def rail_z(y): k = next(i for i in range(len(E) - 1) if E[i].z < zb - .03 and E[i].y <= y <= E[i + 1].y or E[i].y <= y <= E[i + 1].y and y > 1.8); return lerp(E[k].z, E[k + 1].z, (y - E[k].y) / max(1e-6, E[k + 1].y - E[k].y))
    for x in (.505, .745): m.tube([(x, p.y, p.z) for p in E], .0135, CHROME, seg=10, straight=True); p, n = C.on('B', x, 1.70); m.tube([p - n * .01, (x, 1.70, rail_z(1.70))], .009, CHROME, seg=8); m.cyl(.020, .008, CHROME, p, (math.pi / 2, 0, 0), seg=10)
    for y in np.arange(.82, 1.95, .22): m.tube([(.505, y, rail_z(y)), (.745, y, rail_z(y))], .0105, CHROME, seg=8); m.lod or m.box(.17, .008, .026, RUBBER, (.625, y + .011, rail_z(y)), b=.002)
def spare(m, C):
    c = Vector((-.405, 1.005, C.on('B', -.4, 1.0)[0].z - .165)); r = .355
    with relayer(m, 'part:spare'):
        with m.at(c, (0, math.pi, 0)):
            h = .105; ir = r * .66; m.lathe([(ir, -h * .8), (lerp(ir, r, .3), -h), (lerp(ir, r, .75), -h), (r * .96, -h * .9), (r, -h * .6), (r, -h * .08), (r - .010, -h * .05), (r - .010, h * .05), (r, h * .08), (r, h * .6), (r * .96, h * .9), (lerp(ir, r, .75), h), (lerp(ir, r, .3), h), (ir, h * .8)], RUBBER, seg=48, axis='z')
            if not m.lod:
                for i in range(40):
                    with m.at(r=(0, 0, i / 40 * TAU)): m.box(.030, .012, .030, RUBBER, (0, r - .001, h * .72), b=0)
            m.lathe([(ir - .03, -h * .8), (ir - .03, h * .4), (ir + .012, h * .92), (ir + .030, h * 1.03), (ir + .024, h * 1.12), (ir + .006, h * 1.16), (ir - .010, h * 1.12), (ir - .020, h * 1.05)] + [(ir * f, h * (1.42 - .36 * f * f)) for f in (.86, .74, .60, .45, .30, .15)] + [(0, h * 1.42)], CHROME, seg=44, axis='z') # hub cover
            zc = lambda f: h * (1.42 - .36 * f * f); m.lathe([(ir * f, zc(f) + .0025) for f in (.80, .73, .66, .60)], mat(0x4a22c0, .25, .35, 0, .4), seg=44, axis='z'); [m.lathe([(ir * (f + .018), zc(f + .018) + .0015), (ir * f, zc(f) + .0045), (ir * (f - .018), zc(f - .018) + .0015)], c, seg=44, axis='z') for f, c in ((.82, TEAL), (.585, TEAL))]
            planet(m, .072, (0, 0, h * 1.44), (0, 0, .35), mat(0x5a2bd0, .22, .45, 0, .4), CHROME)
            for i in range(3 if not m.lod else 0): a = math.pi / 2 + i * TAU / 3; m.cyl(.014, .016, CHROME, (math.cos(a) * ir * .82, math.sin(a) * ir * .82, h * 1.17), axis='z', seg=6)
        for y in (.90, 1.11): q = C.on('B', -.800, y)[0]; m.tube([q + Vector((0, 0, .02)), (-.785, y, c.z + .128)], .020, GUN, seg=8, straight=True); m.tube([(-.770, y, c.z + .125), (-.70, y, c.z + .105), (-.40, y + (1.005 - y) * .5, c.z + .075)], .016, GUN, seg=10, per=4)
        m.cyl(.085, .05, GUN, (c.x, c.y, c.z + .075), axis='z', seg=18); m.cyl(.018, .30, GUN, (-.775, 1.005, c.z + .128), seg=10)

# ---- roof -------------------------------------------------------------------------------------------------------------
DOME = (0., -.74); TOP = lambda C, x, z: C.on('T', x, z)[0].y
def roof(m, C):
    n = 20 if not m.lod else 6; G = [(2.036, 1.078), (2.043, 1.110), (2.039, 1.200), (2.022, 1.295), (1.991, 1.395), (1.954, 1.483), (1.944, 1.490), (1.938, 1.479), (1.975, 1.386), (2.007, 1.280), (2.024, 1.110)]; P = [] # visor above the windscreen
    for i in range(n + 1):
        x = lerp(-.80, .80, i / n); q = (x / .95) ** 2; e = smooth(.70, .80, abs(x)); P.append([(x, y - .050 * q - .040 * e, z - .092 * q) for y, z in G])
    m.grid(P, PAINT, close_u=True, sub=0); [m.grid([[row[j] for j in J] for J in ((0, 1, 2, 3, 4, 5, 6), (0, 10, 10, 9, 8, 7, 7))], PAINT, sub=0, flip=f) for row, f in ((P[0], True), (P[-1], False))]
    for x in (-.62, -.24, .24, .62): q = (x / .95) ** 2; m.plate([(1.12, 1.97 - .05 * q), (1.27, 1.93 - .05 * q), (1.29, 2.012 - .05 * q), (1.13, 2.032 - .05 * q)], .010, CHROME, (x, 0, -.092 * q), (0, -math.pi / 2, 0))
    for x in (-.22, 0, .22): m.box(.066, .024, .060, CHROME, (x, 2.007, 1.345 - .092 * (x / .95) ** 2), (.33, 0, 0), b=.005); m.cushion(.054, .024, .048, AMBER, (x, 2.019, 1.346 - .092 * (x / .95) ** 2), (.33, 0, 0), k=.35, sub=0)
    y = TOP(C, 0, ROOFP[2]); z = ROOFP[2]; t = ROOFP[1] - .10 # turntable of the roof weapon
    m.lathe([(.372, y - .03), (.372, y + .010), (.362, y + .016), (.345, y + .016), (.338, t - .004), (.330, t), (0, t)], GUN, (0, 0, z), seg=40); m.tor(.345, .006, TEAL, (0, y + .018, z), seg=40, seg2=4); bolts(m, [(math.cos(a) * .315, t + .003, z + math.sin(a) * .315) for a in np.arange(12) / 12 * TAU], .009, CHROME, 'y')
    observatory(m, C); wok(m, C); antennas(m, C)
def observatory(m, C):
    X, Z = DOME; y = TOP(C, X, Z); r, h = .328, .275
    with m.at((X, y, Z)):
        m.lathe([(.392, -.03), (.392, .006), (.380, .020), (.352, .028), (.347, .042), (.337, .047), (.324, .040), (.322, .012), (0, .012)], CHROME, seg=48); bolts(m, [(math.cos(a) * .366, .027, math.sin(a) * .366) for a in np.arange(16) / 16 * TAU], .0075, STEEL, 'y')
        m.cyl(.318, .006, mat(0x101a58, .6, 0, .25, .1), (0, .018, 0), seg=36, b=0); m.tor(.300, .006, glow(0x38e0d0, 3.2), (0, .024, 0), seg=40, seg2=4)
        k = 8 if not m.lod else 4; m.lathe([(math.cos(a) * r if a < 1.57 else 0, .036 + math.sin(a) * h) for a in [math.pi / 2 * i / k for i in range(k + 1)]], BUBBLE, seg=40)
        T = random.Random(5); m.sph(.085, mat(0x0a0d2a, .35, .3, 0, .1), (-.13, .115, .13), seg=16); m.cyl(.018, .06, BRASS, (-.13, .04, .13), seg=10) # little star projector
        if not m.lod:
            for i in range(26): d = Vector((T.gauss(0, 1), T.gauss(.3, 1), T.gauss(0, 1))).normalized(); m.box(.007, .007, .007, glow(0xe8f6ff, 5.), Vector((-.13, .115, .13)) + d * .085, b=0)
    with relayer(m, 'part:dome'):
        with m.at((X, y, Z)):
            az = 2.62; d = Vector((math.sin(az) * math.cos(.60), math.sin(.60), math.cos(az) * math.cos(.60))); o = Vector((0, .115, 0)); g = lambda a, t, q=1.03: Vector((math.sin(a) * math.cos(t) * r * q, .036 + math.sin(t) * h * q, math.cos(a) * math.cos(t) * r * q))
            m.tor(r * 1.035, .010, CHROME, (0, .050, 0), seg=44, seg2=6)
            for i in range(8): a = az + (i + .5) * TAU / 8; m.tube([g(a, t) for t in np.linspace(.04, 1.40, 7 if not m.lod else 4)], .0065, CHROME, seg=6 if not m.lod else 4, per=2 if not m.lod else 1)
            m.lathe([(.060, .306), (.058, .318), (.030, .328), (0, .330)], CHROME, seg=20); m.sph(.014, glow(0xff3a2a, 4.), (0, .338, 0), seg=10)
            e = face_to(d) # telescope through the gap between two ribs
            with m.at(o, e):
                m.lathe([(0, -.20), (.026, -.20), (.026, -.13), (.050, -.12), (.055, -.10), (.055, .52), (.066, .53), (.070, .54), (.070, .70), (.064, .705), (.060, .69), (.060, .60)], IVORY, seg=28, axis='z'); m.lathe([(.060, .60), (.030, .615), (0, .62)], mat(0x3a7fd0, .04, .6, .5, .05), seg=24, axis='z')
                for z in (-.02, .16, .30, .515)[m.lod * 2:]: m.lathe([(.055, z - .012), (.061, z - .010), (.061, z + .010), (.055, z + .012)], BRASS, seg=28, axis='z')
                m.lathe([(0, .02), (.013, .02), (.013, .18), (.018, .19), (.018, .26), (.014, .262), (0, .255)], BRASS, (0, .088, 0), seg=14, axis='z'); m.lod or [m.cyl(.006, .035, BRASS, (0, .070, z), seg=8) for z in (.06, .17)]; m.lod or m.cyl(.016, .04, BLACK, (0, 0, -.215), axis='z', seg=12)
                m.box(.15, .030, .05, GUN, (0, 0, .02), b=.008)
            for s in (-1, 1): q = Vector((d.z, 0, -d.x)).normalized() * (s * .078); m.tube([q + Vector((0, .02, 0)), q + o + d * .02], .012, GUN, seg=8)
            m.box(.05, .034, .05, GUN, g(az, .52, 1.02), e, b=.008)
def wok(m, C):
    x, z = -.60, -1.80; y = TOP(C, x, z); o = Vector((x - .01, y + .285, z)); d = Vector((-.22, .60, -.77)).normalized(); e = face_to(d); W = mat(0x34363c, .32, .85, 0, .7)
    m.lathe([(.070, -.02), (.070, .008), (.060, .014), (.024, .018), (.020, .030), (.020, .24), (0, .24)], GUN, (x, y, z), seg=18); bolts(m, [(x + math.cos(a) * .052, y + .014, z + math.sin(a) * .052) for a in np.arange(5) / 5 * TAU], .008, CHROME, 'y'); m.tube([(x, y + .22, z), o - d * .06], .018, GUN, seg=10)
    with m.at(o, e):
        m.lathe([(0, -.088), (.07, -.085), (.15, -.066), (.23, -.030), (.292, .022), (.302, .024), (.304, .030), (.298, .033), (.288, .029), (.226, -.022), (.148, -.057), (.07, -.075), (0, -.078)], W, seg=36, axis='z')
        for a in (.0, .5, 1.0): m.lod or m.tor(.10 + a * .13, .0016, mat(0x8a8f96, .3, .9), (0, 0, -.070 + a * a * .055), axis='z', seg=36, seg2=4)
        for a in (.35, .35 + math.pi): # rolled handles with wooden grips
            u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); m.tube([u * .296 + v * .055 + Vector((0, 0, .026)), u * .352 + v * .050 + Vector((0, 0, .046)), u * .352 - v * .050 + Vector((0, 0, .046)), u * .296 - v * .055 + Vector((0, 0, .026))], .0075, W, seg=8, per=5); m.tube([u * .357 + v * .034 + Vector((0, 0, .047)), u * .357 - v * .034 + Vector((0, 0, .047))], .0145, WOOD, seg=10)
        for i in range(3): a = i / 3 * TAU + .9; m.tube([(math.cos(a) * .285, math.sin(a) * .285, .028), (math.cos(a) * .018, math.sin(a) * .018, .225)], .0050, CHROME, seg=6)
        m.cyl(.024, .075, COPPER, (0, 0, .235), axis='z', seg=16); m.sph(.016, glow(0x38e0d0, 4.), (0, 0, .196), seg=10); m.lod or [m.tube([(math.cos(a) * w, math.sin(a) * w, q) for w, q in ((.010, .198), (.034, .165), (.030, .130), (0, .118), (-.030, .130), (-.034, .165), (-.010, .198))], .0020, CHROME, seg=4, per=3) for a in (0, 1.05, 2.09)]
    m.lod or m.tube([o - d * .10, o + Vector((.10, -.16, .02)), (x + .15, y + .015, z + .05), (x + .26, y + .012, z + .22), (x + .30, y - .01, z + .30)], .0075, RUBBER, seg=6, per=4)
def antennas(m, C):
    x, z = .62, -1.62; y = TOP(C, x, z); m.lathe([(.055, -.02), (.055, .008), (.022, .016), (.013, .03), (.013, .46), (0, .465)], GUN, (x, y, z), seg=14); m.lod or bolts(m, [(x + math.cos(a) * .040, y + .012, z + math.sin(a) * .040) for a in np.arange(4) / 4 * TAU + .4], .007, CHROME, 'y')
    m.tube([(x + .06, y + .43, z + .34), (x - .05, y + .43, z - .36)], .0085, STEEL, seg=8) # aerial: boom, reflector, dipole, directors
    for i, (t, w) in enumerate(((.0, .22), (.17, .20), (.36, .165), (.53, .150), (.70, .138), (.85, .126), (.98, .115))): c = Vector((lerp(x + .06, x - .05, t), y + .44, lerp(z + .34, z - .36, t))); u = Vector((1, 0, -.157)).normalized(); m.tube([c - u * w, c + u * w], .0048, CHROME, seg=6); (i == 1 and not m.lod) and m.tube([c - u * w + Vector((0, .001, 0)), c - u * w + Vector((0, .022, 0)), c + u * w + Vector((0, .022, 0)), c + u * w], .0040, CHROME, seg=6, straight=True)
    for px, pz, h, c in ((.80, -1.98, .82, 0xff2a1c), (.72, -1.30, .55, 0)): # whips on springs
        q = TOP(C, px, pz); m.cyl(.026, .03, GUN, (px, q + .008, pz), seg=14); [m.tor(.013, .0045, CHROME, (px, q + .028 + k * .010, pz), seg=10, seg2=4) for k in range(6 if not m.lod else 2)]; m.tube([(px, q + .02, pz), (px, q + .10, pz), (px + .015, q + h * .6, pz - h * .06), (px + .03, q + h, pz - h * .17)], [.009, .0045, .003, .002], STEEL, seg=6, per=4); m.sph(.012, glow(c, 5.) if c else CHROME, (px + .03, q + h, pz - h * .17), seg=8)

# ---- cab --------------------------------------------------------------------------------------------------------------
def chair(m, p):
    """Captain's chair in crushed velvet: rolled pleats, arm rests, head rest on chrome posts."""
    with m.at(p):
        for x in (-.155, 0, .155): m.cushion(.165, .15, .50, VELVET, (x, 0, .02), k=.42, sub=1); m.cushion(.165, .60, .14, VELVET, (x, .33, -.23), (-.18, 0, 0), k=.42, sub=1)
        for s in (-1, 1): m.cushion(.07, .07, .36, VELVET, (s * .285, .20, .0), k=.42, sub=1); m.tube([(s * .285, .19, .10), (s * .285, .03, .08), (s * .16, -.045, .06)], .012, CHROME, seg=6, per=3); m.tube([(s * .115, .56, -.272), (s * .115, .72, -.312)], .008, CHROME, seg=6)
        m.cushion(.30, .17, .10, VELVET, (0, .735, -.315), (-.12, 0, 0), k=.42, sub=1); m.cyl(.03, .19, CHROME, (0, -.125, 0), seg=12); m.box(.36, .03, .36, IRON, (0, -.212, 0), b=.01)
def curtain(m, P, c, n=22, amp=.012):
    """Pleated cloth between a top and a bottom edge, P = (top left, top right, bottom right, bottom left), waist = pinch."""
    a, b, d, e = (Vector(p) for p in P); N = (b - a).cross(e - a).normalized(); n = n if not m.lod else n // 2; m.grid([[lerp(lerp(a, e, t), lerp(b, d, t), i / n) + N * (amp if i % 2 else -amp) for i in range(n + 1)] for t in (0, 1)], c, sub=0, thick=.002)
def cab(m, C):
    T = random.Random(11); L = m.lod; m.grid([[(x, .675, z) for x in ((-.89, -.80, -.62, 0, .62, .80, .89) if not L else (-.89, -.7, .7, .89))] for z in (.95, .19)], mat(0x22183a, .95, 0, 0, .3), sub=0); m.box(1.02, .03, .90, mat(0x22183a, .95, 0, 0, .3), (0, .66, 1.38), b=0)
    for x in (-.42, .42): chair(m, (x, .90, .60))
    driver(m, (.42, .93, .62), suit=0xa9b4c8, helmet=0xdfe3e8, stripe=0x1fc4b4, wheel=(0, .33, .47), wr=.19, tilt=-.75)
    m.cushion(1.60, .22, .36, SHAG, (0, 1.105, 1.50), k=.45, sub=1) # shaggy dashboard
    q = bmesh.new(); bmesh.ops.create_cube(q, size=1, matrix=Matrix.Diagonal((1.60, .22, .36, 1))); bmesh.ops.bevel(q, geom=q.edges[:], offset=.22 * .45, segments=1, affect='EDGES'); m.sub(q, 1); DT = BVHTree.FromBMesh(q); q.free(); dash = lambda x, z: 1.105 + (DT.ray_cast(Vector((x, .5, z - 1.50)), Vector((0, -1, 0)))[0] or Vector((0, -9, 0))).y
    if not L:
        bm = bmesh.new()
        for i in range(450): # tufts
            x, z = T.uniform(-.80, .80), T.uniform(1.32, 1.70); y = dash(x, z) - .006
            if y < 1.13: continue # beside the cushion
            a = T.uniform(0, TAU); r = .013; u, w = Vector((math.cos(a), 0, math.sin(a))) * r, Vector((-math.sin(a), 0, math.cos(a))) * r * .5; o = Vector((x, y, z)); q = o + Vector((T.uniform(-.022, .022), T.uniform(.022, .044), T.uniform(-.022, .022))); V = [bm.verts.new(o + k) for k in (u, w, -u, -w)] + [bm.verts.new(q)]; [bm.faces.new((V[(k + 1) % 4], V[k], V[4])) for k in range(4)]
        m.add(bm, but(SHAG, c=0x9a45d6))
    m.lathe([(.040, 0), (.046, .004), (.022, .060), (.026, .070), (.034, .075)], CHROME, (-.13, 1.20, 1.47), seg=16); m.lathe([(.026, .070), (.036, .10), (.034, .20), (.020, .265)], glow(0x7a20c8, 1.3), (-.13, 1.20, 1.47), seg=16); m.lathe([(.022, .262), (.014, .300), (0, .304)], CHROME, (-.13, 1.20, 1.47), seg=14) # lava lamp
    for a, y, r, R in ((.35, .115, .027, .0357), (-.75, .163, .020, .0347), (1.0, .203, .0155, .0332), (-.1, .234, .0105, .0268)): c = R + .005 - r; m.sph(r, glow(0xff4fae, 4.), (-.13 + math.sin(a) * c, 1.20 + y, 1.47 + math.cos(a) * c), seg=12, s=(1, 1.15, 1))
    # lining: velvet walls and roof in the back, headliner over the seats, curtains, a string of small lamps
    LV = mat(0x2c1550, .9, 0, 0, .1); H = [(0, 1.990), (.45, 1.972), (.70, 1.915), (.795, 1.80), (.85, 1.50), (.885, 1.15), (.885, .96), (.54, .96), (.54, .68)]; m.grid([[(-x, min(y, t), z) for x, y in H[:0:-1]] + [(x, min(y, t), z) for x, y in H] for z, t in ((-2.13, 1.86), (-1.98, 1.95), (-1.0, 2.0), (.185, 2.0))], LV, sub=0); m.box(1.08, .02, 2.32, LV, (0, .68, -.97), b=0)
    m.grid([[(x, y, z) for x, y in [(-.80, 1.868 - d * .5), (-.70, 1.905 - d), (-.45, 1.965 - d), (0, 1.985 - d), (.45, 1.965 - d), (.70, 1.905 - d), (.80, 1.868 - d * .5)]] for z, d in ((.21, .0), (.80, .012), (1.10, .035), (1.27, .09))], but(LV, c=0x4a2a78), sub=0)
    for s in m.sides(): m.grid([[(half(y, z) - i, y, z) for z in (.205, .60, 1.0, 1.30, zz)] for y, zz, i in ((.880, 1.56, .035), (1.05, 1.56, .035), (1.225, 1.545, .035), (1.254, 1.53, .010))], but(LV, c=0x5a2c9c), sub=0); m.grid([[(lambda p, n: p - n * i)(*C.on('L', z, y)) for y, i in ((1.800, .014), (1.822, .034), (1.872, .034))] for z in (1.245, 1.14, .70, .205)], but(LV, c=0x4a2a78), sub=0); m.grid([[(half(y, z) - .036, y, z) for z in (.205, .60, .97)] for y in (.69, .885)], but(LV, c=0x5a2c9c), sub=0); m.cushion(.09, .05, .42, VELVET, (.905, 1.10, .62), k=.4, sub=0)
    q = [(lambda p, n: p - n * .022)(*C.on('F', x, 1.240)) for x in np.linspace(-.80, .80, 11 if not L else 5)]; m.grid([q, [(p.x * .985, 1.140, p.z - .130) for p in q]], DARK, sub=0)
    CU = mat(0x8d3cd8, .85, 0, 0, .1)
    for s in m.sides():
        curtain(m, [(.872, 1.745, -.05), (.872, 1.745, -.94), (.895, 1.535, -.94), (.895, 1.535, -.05)], CU, 30)
        for a, b, w in ((.10, .24, .15), (.70, .56, .60)): x0, x1 = (a, b) if a < b else (b, a); curtain(m, [(x0, 1.66, -2.165), (x1, 1.66, -2.165), (w + .045, 1.42, -2.165), (w - .045, 1.42, -2.165)], CU, 8); curtain(m, [(w - .045, 1.42, -2.165), (w + .045, 1.42, -2.165), (lerp(w, (x0 + x1) / 2, .8) + .06, 1.24, -2.165), (lerp(w, (x0 + x1) / 2, .8) - .06, 1.24, -2.165)], CU, 8)
        L or m.tube([(.10, 1.640, -2.178)] + [(.13 + i * .108, 1.600 - .022 * math.sin(i / 5 * math.pi), -2.178) for i in range(6)] + [(.70, 1.640, -2.178)], .0025, BLACK, seg=4, per=2)
        for i in range(6): m.sph(.011, glow((0xff4fae, 0x38e0d0, 0xffd34d)[i % 3], 4.), (.13 + i * .108, 1.600 - .022 * math.sin(i / 5 * math.pi), -2.178), seg=6)
    # star chart behind the seats
    # a hollow pan, 3.5 cm deeper in the middle, whose rim turns back beside the skin: a flat wall seen exactly edge-on shines through the skin as a hairline
    N = glow(0x9fe8ff, 1.0); CH = mat(0x14227c, .7, 0, .16, .1); zw = lambda x, d=0: .210 + d - .035 * (1 - (x / .865) ** 2)
    def ring(i, z): B = [(half(y, z) - i, y) for y in (.68, .95, 1.2, 1.45, 1.70)] + [(half(1.80, z) - i * 1.1, 1.80), (.79 - i, 1.915 - i * .5), (.62 - i * .8, 1.990 - i * .7), (.30, 2.022 - i), (0, 2.027 - i)]; return [(x, y, z) for x, y in B] + [(-x, y, z) for x, y in B[-2::-1]]
    P = [ring(.095, .210), ring(.072, .207), ring(.054, .192), ring(.044, .160), ring(.042, .120)][::1 + L]; P[0] = [(x, y, zw(x)) for x, y, _ in P[0]]; m.grid(P[::-1], CH, sub=0); m.grid([[(x * k, y, zw(x * k)) for x, y, _ in P[0]] for k in ((1, .82, .60, .34, 0) if not L else (1, .6, 0))], CH, sub=0)
    arc = lambda r, n: [(r * math.cos(i * TAU / n), 1.42 + r * math.sin(i * TAU / n), zw(r * math.cos(i * TAU / n), .004)) for i in range(n)]
    for r in (.13, .25, .37): m.grid([arc(r + .0035, 56 if not L else 24), arc(r - .0035, 56 if not L else 24)], N, close_u=True, sub=0)
    if not L:
        for a in range(6): u = Vector((math.cos(a * math.pi / 6), math.sin(a * math.pi / 6))); m.grid([[(u.x * t - u.y * w, 1.42 + u.y * t + u.x * w, zw(u.x * t, .004)) for t in np.linspace(-.37, .37, 9)] for w in (-.0016, .0016)], N, sub=0)
        bm = bmesh.new()
        for i in range(60): a = T.choice((.005, .007, .0106)); x, y = T.uniform(-.78, .78), T.uniform(1.0, 1.82); bm.faces.new([bm.verts.new((x + a * u, y + a * v, zw(x + a * u, .004))) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))])
        m.add(bm, glow(0xffffff, 1.6))
    m.box(.30, .004, .22, mat(0x16309a, .7, 0, .25, .1), (-.48, 1.245, 1.50), (.25, .2, 0), b=0); m.tube([(-.66, 1.216, 1.42), (-.34, 1.216, 1.38)], .018, IVORY, seg=10) # chart on the dash
    
    if not L:
        with m.at((-.48, 1.245, 1.50), (.25, .2, 0)): [m.box(.008, .004, .008, glow(0xffffff, 1.4), (T.uniform(-.13, .13), .0025, T.uniform(-.09, .09)), b=0) for _ in range(14)]
    m.box(.22, .06, .022, BLACK, (0, 1.80, 1.30), b=.01); m.tube([(0, 1.82, 1.30), (0, 1.925, 1.250)], .007, CHROME, seg=6)
    for x, y, r, c in ((-.03, 1.66, .020, 0x24c3b4), (.03, 1.61, .015, 0xff5fb8)): m.tube([(x, 1.78, 1.30), (x, y, 1.30)], .0012, STEEL, seg=4); m.sph(r, glow(c, .7), (x, y, 1.30), seg=10); m.lathe([(r * 1.35, -.001), (r * 1.8, 0), (r * 1.35, .001)], glow(c, .9), (x, y, 1.30), (.3, 0, .2), seg=16)

# ---- wheels -----------------------------------------------------------------------------------------------------------
def slotmag(m, r, w):
    """White-letter tyre on a cast alloy wheel with five slots."""
    h = w / 2; ir = r * .64; X = 'x'; k = lambda t: lerp(ir, r, t); side = [(ir - .012, .70), (ir + .004, .86), (k(.27), .99), (k(.53), 1.03), (k(.80), .985), (r * .957, .92), (r * .985, .80), (r, .62)][::1 + m.lod]
    m.lathe([(a, -b * h) for a, b in side] + [q for x in (-.29, .29)[:2 - 2 * m.lod] for q in ((r, (x - .085) * h), (r - .010, (x - .07) * h), (r - .010, (x + .07) * h), (r, (x + .085) * h))] + [(a, b * h) for a, b in side[::-1]], RUBBER, seg=52, axis=X)
    if not m.lod:
        for i in range(38):
            with m.at(r=(i / 38 * TAU, 0, 0)):
                for s in (-1, 1): m.box(w * .15, .012, r * .105, RUBBER, (s * w * .355, r - .001, 0), (0, s * .30, 0), b=0); s > 0 and m.box(.010, r * .05, r * .095, RUBBER, (h * .925, r * .955, 0), b=0)
                if i % 2: m.box(w * .20, .009, r * .11, RUBBER, (0, r - .0005, 0), (0, .5, 0), b=0)
        for t in (0, math.pi):
            for i, ch in enumerate('COMET'):
                with m.at(r=(t - (i - 2) * .20, 0, 0)): bold(m, ch, r * .170, mat(0xefece2, .7, 0, 0, .3), (h * 1.018, k(.52), 0), (0, math.pi / 2, 0), .007, .035)
    else: m.lathe([(k(.42), h * 1.028), (k(.62), h * 1.022)][::-1], mat(0x55545a, .7, 0, 0, .5), seg=52, axis=X)
    L = [(ir - .006, h * .72), (ir + .008, h * .84), (ir + .005, h * .91), (ir - .010, h * .91), (ir - .0225, h * .81)]; B = [(ir - .021, h * .82), (ir - .034, h * .58), (ir - .052, h * .14), (ir - .052, -h * .32), (ir - .030, -h * .80), (ir + .004, -h * .80), (ir - .006, -h * .72)] # polished lip; barrel closed to the back
    if m.lod: m.lathe(L[1:4] + B[1:3] + B[4:5], CHROME, seg=48, axis=X)
    else: Model.lathe(m, L, CHROME, seg=60, axis=X); Model.lathe(m, B, CHROME, seg=36, axis=X)
    m.lathe([(0, h * .84), (r * .070, h * .83), (r * .092, h * .78), (r * .105, h * .66), (r * .150, h * .62), (r * .155, h * .30)][::-1], ALU, seg=28, axis=X); m.lathe([(0, h * .855), (r * .058, h * .845), (r * .064, h * .82)][::-1], mat(0x3a1f9c, .25, .4, 0, .4), seg=20, axis=X)
    for i in range(0 if m.lod else 5):
        with m.at(r=((i + .5) / 5 * TAU, 0, 0)): m.cyl(.011, .022, CHROME, (h * .64, r * .126, 0), axis=X, seg=6, b=.003)
    m.lathe([(0, -h * .5), (ir * .84, -h * .32), (ir - .05, -h * .30)][::1 + m.lod], IRON, seg=28, axis=X)
    n = 40 if not m.lod else 20; q = n // 5; o = 5 if not m.lod else 2; P = ((.23, .615), (.34, .60), (.430, .585), (.55, .555), (.67, .505), (.755, .455), (.86, .385)) if not m.lod else ((.23, .615), (.43, .585), (.755, .455), (.86, .385)); S = (2, 3, 4) if not m.lod else (1,); bm = bmesh.new()
    V = [[bm.verts.new((h * x, math.cos(i / n * TAU) * ir * f, math.sin(i / n * TAU) * ir * f)) for i in range(n)] for f, x in P]
    for j in range(len(P) - 1):
        for i in range(n):
            if not (j in S and i % q < o): bm.faces.new((V[j][i], V[j + 1][i], V[j + 1][(i + 1) % n], V[j][(i + 1) % n])[::-1])
    m.sub(bm, 1 - m.lod); bm.normal_update()
    if sum(f.normal.x for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    wa = bmesh.new()
    for e in bm.edges:
        a, b = e.verts; c = (a.co + b.co) / 2; f = math.hypot(c.y, c.z) / ir
        if e.is_boundary and .3 < f < .80:
            t = (math.floor(math.atan2(c.z, c.y) / TAU * 5) + (o / 2 / q)) / 5 * TAU; k = Vector((c.x, math.cos(t) * .59 * ir, math.sin(t) * .59 * ir)) - c; v = [wa.verts.new(p) for p in (a.co, b.co, b.co - Vector((.034, 0, 0)), a.co - Vector((.034, 0, 0)))]; g = wa.faces.new(v); g.normal_update(); g.normal.dot(k) < 0 and g.normal_flip()
    bmesh.ops.remove_doubles(wa, verts=wa.verts[:], dist=1e-5); m.add(wa, mat(0x4a4d55, .45, .7, 0, .7)); m.add(bm, ALU); m.lathe([(ir * .20, 0), (ir * .93, 0)][::-1], mat(0x26262a, .6, .6, 0, .8), (h * .06, 0, 0), seg=30, axis='x')
def wheels(m):
    with relayer(m, 'wf'): slotmag(m, F['r'], F['w'])
    with relayer(m, 'wr'): slotmag(m, R['r'], R['w'])
BOLD = None; ROOFP = (0, 2.190, .45); GUNP = (-.58, 1.355, 2.06)
def make(lod):
    m = Van('cosmos', A, lod); LIGHT[0] = lod; C = shell(m); glazing(m, C); porthole(m, C); doors(m, C); nose(m, C); flanks(m, C); rear(m, C); roof(m, C); spare(m, C); pushbar(m, C); cab(m, C); m.bvh = C.bvh
    for a, b in ((.10, .66), (-.62, -.08)): wiper(m, a, b, 1.272, 1.66)
    C.apply()
    lip(m, *ARF, PAINT, y0=.470); lip(m, *ARR, PAINT)
    underbody(m, F, R, .36, .86, -2.15, 1.95); return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
