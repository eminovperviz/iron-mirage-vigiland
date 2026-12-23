"""Simoom: a late-sixties endurance GT coupe, long bonnet, teardrop cabin, cut-off tail, armed for the desert."""
from parts import *
from hornet import Lite, Coach, rpoly, rrect, dens, sweep, rivets, LIGHT, DEL
A = dict(z0=-2.24, z1=2.24, y1=1.20, w=1.02)
F = dict(x=.815, z=1.30, r=.33, w=.25); R = dict(x=.80, z=-1.20, r=.36, w=.34)
ARCH = {1: (F['z'], .346, .384), -1: (R['z'], .385, .420)} # wheel well: z, y of the centre, radius
VIEWS = [((3.05, 1.35, 4.15), (0, .50, .1), 38), ((-3.25, 1.70, -4.05), (0, .50, -.1), 38), ((6.5, .62, 0), (0, .55, 0), 40), ((0, 2.85, -6.7), (0, .60, 0), 38), ((1.3, .74, 4.0), (.1, .54, 1.3), 44), ((-2.8, .86, 1.45), (0, .66, .2), 46),
         ((-1.5, .9, -4.0), (0, .55, -1.6), 40), ((2.4, 3.4, 2.6), (0, .7, -.1), 40)]

class Kit(Lite):
    """Lite takes corners off small round parts. Inside `with m.round(n):` they keep up to n of them; the light build stays as it is."""
    top = 0
    @contextmanager
    def round(s, n=48): o, s.top = s.top, 0 if s.lod else n; yield; s.top = o
    def lathe(s, prof, m, p=(0, 0, 0), r=(0, 0, 0), seg=32, axis='y', arc=TAU, a0=0.): Model.lathe(s, prof, m, p, r, min(seg, s.top), axis, arc, a0) if s.top else super().lathe(prof, m, p, r, seg, axis, arc, a0)
    def tube(s, pts, rad, m, seg=12, per=8, **k): Model.tube(s, pts, rad, m, min(seg, s.top), per, **k) if s.top else super().tube(pts, rad, m, seg, per, **k)

# ---- the body: guide curves over z, one half section = 19 points from the bottom centre round the flank to the top centre ------------
wide = keys((-2.17, .872), (-1.9, .922), (-1.55, .963), (-1.2, .978), (-.85, .956), (-.45, .908), (-.05, .888), (.4, .895), (.8, .925), (1.2, .952), (1.4, .955)) # half width
low = keys((-2.17, .315), (-1.95, .245), (-1.6, .180), (-1.2, .165), (1.4, .165))                                          # bottom
cresty = keys((-2.17, .842), (-1.9, .872), (-1.55, .897), (-1.2, .902), (-.9, .884), (-.55, .830), (-.2, .788), (.15, .774), (.5, .780), (.9, .804), (1.2, .818), (1.4, .812)) # top of the wings
crestx = keys((-2.17, .785), (-1.6, .862), (-1.2, .880), (-.8, .868), (-.4, .845), (0, .834), (.5, .842), (.9, .857), (1.4, .862))
spine = keys((-2.17, .872), (-2.05, .872), (-1.9, .886), (-1.6, .942), (-1.2, 1.024), (-.8, 1.088), (-.5, 1.114), (-.3, 1.119))                          # centre line behind the roof
railx = keys((-2.17, .30), (-1.7, .325), (-1.2, .395), (-.8, .478), (-.5, .530), (-.3, .546)); raily = keys((-2.17, .866), (-1.9, .874), (-1.6, .906), (-1.2, .970), (-.8, 1.030), (-.5, 1.058), (-.3, 1.063))
footx = keys((-2.17, .50), (-1.7, .545), (-1.2, .620), (-.8, .700), (-.5, .742), (-.3, .754)); footy = keys((-2.17, .856), (-1.7, .850), (-1.2, .856), (-.8, .843), (-.5, .822), (-.3, .812))
def upper(cr, ci, va, g0, g3, rc, crown=2.2, bulge=.020):
    """Ten points from the crest of the wing to the centre line; g0..g3 is the side glass."""
    V = Vector; g0, g3, rc = V(g0), V(g3), V((0, *rc)); d = g3 - g0; n = V((d.y, -d.x, 0)).normalized() * bulge; T = [V(cr), V(ci), V(va)] + [g0.lerp(g3, t) + n * (4 * t * (1 - t)) for t in (0, 1 / 3, 2 / 3, 1)]
    for t in (.34, .67, 1): u = 1 - t; T.append(V((g3.x * u, rc.y - (rc.y - g3.y) * u ** crown, rc.z - (rc.z - g3.z) * u ** 2)))
    return T
def flank(z, w, yb, sh, x0=0):
    """Nine points from the bottom centre to the shoulder."""
    m = lambda y, d: Vector((w - d, y, z)); y1 = sh[1]; return [Vector((0, yb, z)), Vector((.40, yb, z)), Vector((w - .19, yb, z)), Vector((w - .070, yb + .012, z)), m(yb + .085, .024), m(lerp(yb, y1, .36), .006), m(lerp(yb, y1, .58), 0), m(lerp(yb, y1, .82), .003), Vector((sh[0], y1, z))]
def deck(z):
    """Upper half of a section behind the doors; towards the tail edge it flattens into one arc."""
    cy, cx, fx, fy = cresty(z), crestx(z), footx(z), footy(z); g = lambda x, y: (x, y, z); T = upper(g(cx, cy), g(lerp(cx, fx, .40), cy + .006), g(lerp(cx, fx, .74), lerp(cy, fy, .50)), g(fx, fy), g(railx(z), raily(z)), (spine(z), z)); k = smooth(-1.86, -2.12, z)
    for p in T: p.y = lerp(p.y, spine(z) - (spine(z) - cy) * (p.x / cx) ** 2.2, k)
    return T
def rings():
    S = []
    for z in (-2.12, -1.94, -1.68, -1.44, -1.20, -.97, -.76, -.54, -.32): # planar sections from the tail to the back of the doors
        w, cy = wide(z), cresty(z); hip = smooth(-.35, -.9, z)
        S.append((z, flank(z, w, low(z), (w - lerp(.014, .012, hip), cy - lerp(.086, .088, hip))) + deck(z)))
    # the greenhouse forward of the pillar: each section leans into the wrap-round screen
    for z, fz, g3, g0, rc in ((-.10, -.18, (.549, 1.055, -.155), (.760, .806, -.18), (1.110, -.10)), (.12, -.01, (.574, 1.012, -.03), (.764, .800, -.02), (1.055, .12)), (.34, .15, (.614, .938, .105), (.767, .796, .12), (.965, .34)), (.55, .30, (.660, .855, .245), (.768, .7935, .235), (.862, .55)), (.72, .44, (.700, .798, .375), (.767, .7915, .335), (.778, .72))):
        w, cy, cx = wide(fz), cresty(fz), crestx(fz); S.append((z, flank(fz, w, low(fz), (w - .014, cy - .086)) + upper((cx, cy, fz), (lerp(cx, g0[0], .45), cy + .010, lerp(fz, g0[2], .45)), (lerp(cx, g0[0], .78), lerp(cy + .012, g0[1], .6), lerp(fz, g0[2], .78)), g0, g3, rc, 2.0, .016 * smooth(.62, .2, z) + .001)))
    # bonnet between the wings
    for z, fz, g3, g0, rc in ((.83, .60, (.625, .775, .56), (.752, .790, .50), (.757, .83)), (1.02, .86, (.545, .742, .90), (.705, .777, .82), (.730, 1.02)), (1.22, 1.20, (.505, .710, 1.19), (.655, .757, 1.18), (.699, 1.22)), (1.42, 1.42, (.492, .678, 1.41), (.640, .735, 1.41), (.665, 1.42))):
        w, cy, cx = wide(fz), cresty(fz), crestx(fz); a = smooth(.55, 1.1, fz); S.append((z, flank(fz, w, low(fz), (w - .014, cy - lerp(.086, .078, a))) + upper((cx, cy, fz), (lerp(cx, g0[0], .42), cy + .006, lerp(fz, g0[2], .42)), (lerp(cx, g0[0], .74), lerp(cy, g0[1], .50), lerp(fz, g0[2], .74)), g0, g3, rc, 2.0, -.012 * a)))
    # nose: the lines run round the corner and roll into the mouth
    NZ = [1.60, 1.77, 1.92, 2.04, 2.12, 2.160, 2.125]
    col = lambda *p: p
    BC = col((0, .167, 1.60), (0, .170, 1.77), (0, .176, 1.915), (0, .190, 2.03), (0, .215, 2.10), (0, .250, 2.135), (0, .272, 2.10))
    SC = col((.888, .180, 1.57), (.858, .184, 1.72), (.800, .192, 1.85), (.718, .206, 1.95), (.620, .230, 2.025), (.530, .262, 2.070), (.500, .282, 2.045))
    MF = col((.955, .46, 1.575), (.925, .455, 1.735), (.858, .44, 1.870), (.768, .42, 1.970), (.665, .395, 2.045), (.570, .362, 2.085), (.535, .355, 2.055))
    SH = col((.940, .722, 1.572), (.905, .660, 1.728), (.836, .575, 1.862), (.748, .500, 1.965), (.648, .442, 2.043), (.556, .400, 2.086), (.522, .384, 2.056))
    CR = col((.858, .790, 1.575), (.832, .734, 1.735), (.776, .645, 1.875), (.700, .553, 1.980), (.612, .478, 2.057), (.528, .422, 2.098), (.496, .400, 2.068))
    G0 = col((.640, .708, 1.590), (.635, .660, 1.755), (.605, .592, 1.900), (.552, .523, 2.008), (.492, .466, 2.080), (.430, .423, 2.118), (.405, .403, 2.085))
    G3 = col((.490, .640, 1.595), (.485, .598, 1.763), (.455, .549, 1.910), (.410, .502, 2.020), (.362, .460, 2.095), (.315, .425, 2.133), (.297, .406, 2.099))
    RC = col((0, .625, 1.60), (0, .584, 1.77), (0, .540, 1.92), (0, .497, 2.04), (0, .458, 2.12), (0, .427, 2.158), (0, .408, 2.122))
    def lip(a, b, y0, zc, sag, roll): # the rim of the mouth: 19 points of a superellipse, bowed back towards the corners
        e = 3.2; Y = lambda x: b * (1 - min(1, abs(x) / a) ** e) ** (1 / e); X = lambda y: a * (1 - min(1, abs(y) / b) ** e) ** (1 / e); xs = [0, .30, .60, .86]; P = [(a * q, -Y(a * q)) for q in xs] + [(X(b * q), b * q) for q in (-.62, -.30, .02, .34, .66)] + [(a * q, Y(a * q)) for q in (.88, .80, .72, .65, .58, .51, .44, .30, .15, 0)]
        return [Vector((x, y0 + y, zc - sag * (x / a) ** 2.4 - roll * (y < 0) * .022)) for x, y in P]
    for i, z in enumerate(NZ):
        b, s, f, h, c, g, e, r = (Vector(q[i]) for q in (BC, SC, MF, SH, CR, G0, G3, RC)); k = [.022, .020, .016, .010, .005, 0, 0][i]
        lo = [b, b.lerp(s, .46), b.lerp(s, .80), s]; lo[1].z = lerp(b.z, s.z, .20); lo[2].z = lerp(b.z, s.z, .62)
        S.append((z, lo + [s.lerp(f, .28) + Vector((.022, 0, .010)) * (1 - i / 8), s.lerp(f, .64) + Vector((.014, 0, .008)) * (1 - i / 8), f, f.lerp(h, .55) + Vector((.007, 0, .004)) * (1 - i / 8), h] + upper(c, c.lerp(g, .40) + Vector((0, k, 0)), c.lerp(g, .74) + Vector((0, k * .8, 0)), g, e, (r.y, r.z), 2.0, -.010 if i < 4 else 0)))
    for z, q, w in ((2.12, lip(.610, .118, .338, 2.128, .088, 1), .75), (2.160, lip(.562, .090, .338, 2.162, .080, 1), 1), (2.125, lip(.530, .072, .338, 2.128, .076, 1), 1)):
        i = next(i for i, t in enumerate(S) if t[0] == z); S[i] = (z, [p.lerp(r, w) for p, r in zip(S[i][1], q)])
    return S
NJ = 19; FLOOR = mat(0x0d0e0f, .9, 0, 0, 1)
def tube_mesh(m, S, label, crease, levels):
    """Closed coachwork from half sections: a tube round the car, flat caps at both ends."""
    bm = bmesh.new(); cr = bm.edges.layers.float.new('crease_edge'); V = {}; n = len(S)
    for k, (_, P) in enumerate(S):
        assert len(P) == NJ, (k, len(P))
        for j, p in enumerate(P):
            for s in (1, -1): V[k, j, s] = V[k, j, 1] if s < 0 and j in (0, NJ - 1) else bm.verts.new((p.x * s if 0 < j < NJ - 1 else 0, p.y, p.z))
    def face(q, s, c): f = bm.faces.new(q if s > 0 else q[::-1]); f.material_index = m.slot(c); f.smooth = True
    for k in range(n - 1):
        for j in range(NJ - 1):
            for s in (1, -1): face([V[k, j, s], V[k, j + 1, s], V[k + 1, j + 1, s], V[k + 1, j, s]], s, label(k, j))
    loop = lambda k: [V[k, j, 1] for j in range(NJ)] + [V[k, j, -1] for j in range(NJ - 2, 0, -1)]
    face(loop(0), -1, label('B', 0)); face(loop(n - 1), 1, label('F', 0))
    for k in range(n):
        for j in range(NJ):
            for s in (1, -1):
                for d, o in (('u', (k, j + 1)), ('v', (k + 1, j))):
                    e = bm.edges.get((V[k, j, s], V[o[0], o[1], s])) if o[0] < n and o[1] < NJ else None
                    if e: e[cr] = max(e[cr], crease(k, j, d) or 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.sub(bm, levels - m.lod); bm.verts.ensure_lookup_table(); bm.normal_update()
    ref = m.ref(bm); m.bvh = ref[0]
    for q, (z, y, r) in ARCH.items():
        for s in (1, -1):
            bm = m.cut(bm, r, .70, ((1.015 if q > 0 else .945) * s, y, z), LINING, seg=56)
            if q > 0: bm = m.cut(bm, .312, .30, (.625 * s, y - .006, z), LINING, seg=40)
    m.skins.append((bm, ref, 'body')); m.body = bm
def hull(m):
    S = rings()
    # cut-off tail: the last sections lie in one plane, a tight radius leads into it
    def onplane(P, d, inset): c = Vector((0, .56, 0)); return [Vector((p.x * (1 - inset / .87), c.y + (p.y - c.y) * (1 - inset / .28), -2.176 + .16 * (.872 - p.y) + d)) for p in P]
    z = -2.17; w = wide(z); E = flank(z, w, low(z), (w - .012, cresty(z) - .080)) + deck(z)
    S = [(-2.19, onplane(E, 0, .030)), (-2.18, onplane(E, 0, .012)), (-2.17, onplane(E, .012, 0))] + S
    S.append((2.0, [Vector((p.x * .95, .345 + (p.y - .345) * .92, p.z - .13)) for p in S[-1][1]])); N = len(S); zs = [s[0] for s in S]
    girth = keys((1.60, 0), (1.735, .003), (1.87, .019), (1.97, .052), (2.045, .098), (2.085, .138), (2.12, .165)) # how much longer the way round the corner is than the way forward
    wrap = lambda p, n, c: m.uvof('S', (p[0], p[1], min(p[2] + girth(p[2]), 2.236)), n)
    def label(k, j):
        if k == 'B': return but(PAINT, region='B')
        if k == 'F': return LINING
        z = zs[k]
        if k < 2: return but(PAINT, region='B')
        if k == N - 2: return LINING
        if j < 3: return FLOOR if z < 1.7 else but(PAINT, region='F')
        if j < 9: return but(PAINT, region='S') if z < 1.70 else but(PAINT, region='S', uv=wrap) if z < 2.10 else but(PAINT, region='F')
        return but(PAINT, region='S' if 11 <= j < 15 and -.80 < z < .60 else 'T')
    def crease(k, j, d):
        z = zs[k]
        if d == 'v': return {3: .55}.get(j, 0)
        if k in (0, 1, N - 1): return 1 if k != 1 else .8
        if d == 'u' and abs(z - .72) < .01 and j >= 15: return .55
        return 0
    tube_mesh(m, S, label, crease, 2)
class Panel(Coach):
    """Coach with more ways to look at the body: W = along the lines of the windscreen, H / h = square to the left / right headlamp cover, l / r = flank and wing."""
    HC, HD = Vector((.742, .640, 1.872)), Vector((.17, .66, .72)).normalized()
    def __init__(s, m):
        super().__init__(m); S = [P for z, P in rings() if z in (.72, .55, .34, .12, -.10)][::-1]; s.G = [[Vector((-p.x, p.y, p.z)) for p in P[15:18]] + [p.copy() for p in P[:14:-1]] for P in S]
    def spline(s, a, b, c, d, t): return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    def along(s, P, t): n = len(P) - 1; t = clamp(t) * n; i = min(int(t), n - 1); g = lambda k: P[k] if 0 <= k <= n else P[0] * 2 - P[1] if k < 0 else P[n] * 2 - P[n - 1]; return s.spline(g(i - 1), g(i), g(i + 1), g(i + 2), t - i)
    def on(s, v, a, b, lift=0):
        if v == 'W': q = s.along([s.along(P, a * .5 + .5) for P in s.G], b); p, n, i, _ = s.bvh.find_nearest(q); n = s.m.nearest_n(s.ref, p)
        elif v in 'Hh':
            k = 1 if v == 'H' else -1; f = lambda q: Vector((q.x * k, q.y, q.z)); d = f(s.HD); U = d.cross(Vector((0, 1, 0))).normalized() * -k; W = U.cross(d) * k; p, n, i, _ = s.bvh.ray_cast(f(s.HC) + U * a + W * b + d, -d); n = s.m.nearest_n(s.ref, p)
        elif v in 'lr': # like L and R, but behind the door b runs on over the crest of the wing, seen from 45 degrees above
            f = 1 if v == 'l' else -1; p, n = super().on(v.upper(), a, min(b, .74) if a < 0 else b); d = Vector((-f, -1, 0)).normalized()
            if a < 0 and b > .74: p, n, i, _ = s.bvh.ray_cast(p + Vector((-f, 1, 0)).normalized() * (b - .74) - d, d); n = s.m.nearest_n(s.ref, p); n = -n if n.dot(d) > 0 else n
        else: return super().on(v, a, b, lift)
        return p + n * lift, n if n.y > -.5 else -n
    def well(s, v, pts, d, depth, wall, floor=None, k=1., step=.12, out=.05):
        """Hole with walls along one direction d; k scales the bottom."""
        d = Vector(d).normalized(); P = s.path(v, pts, True, step); c = sum((p for p, _ in P), Vector()) / len(P); wi, fi = s.m.slot(wall), s.m.slot(floor or DEL); bm = s.bm
        A = [bm.verts.new(p - d * out + (p - c) * .0) for p, n in P]; M = [bm.verts.new(p) for p, n in P]; B = [bm.verts.new(c + (p - c) * k + d * (depth - (p - c).dot(d) * 1.0)) for p, n in P]; N = len(P)
        for X, Y in ((A, M), (M, B)):
            for i in range(N): f = bm.faces.new((X[i], X[(i + 1) % N], Y[(i + 1) % N], Y[i])); f.material_index = wi
        o = bm.verts.new(s.on(v, sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))[0] - d * out)
        for i in range(N): f = bm.faces.new((A[i], A[(i + 1) % N], o)); f.material_index = wi
        f = bm.faces.new(B); f.material_index = fi; return P
def ellipse(a, b, n=28, e=2.3, egg=0): n = 14 if LIGHT[0] else n; f = lambda c: math.copysign(abs(c) ** (2 / e), c); return [(a * f(math.cos(t)) * (1 + egg * math.sin(t)), b * f(math.sin(t))) for t in (i / n * TAU for i in range(n))]
def arches(m, C):
    """Rolled wing lip round each wheel: follows the body, turns in towards the tyre."""
    for q, (z, y, r) in ARCH.items():
        w, out = (.038, .015) if q > 0 else (.048, .022); a0 = -.36 if q > 0 else -.42; n = 15 if m.lod else 30; P = []
        for i in range(n + 1):
            t = lerp(a0, math.pi - a0, i / n); c, s = math.cos(t), math.sin(t); row = []; e = smooth(0, .11, min(i, n - i) / n)
            for rr, o in ((w, -.003), (w * .55, out * .55 * e - .002 * (1 - e)), (w * .15, out * e), (-.004, out * .85 * e), (-.007, out * .2 * e)): p, nn = C.on('L', z + c * (r + max(rr, .010)), y + s * (r + max(rr, .010))); row.append(p + nn * o + Vector((0, s, c)) * (min(rr, .010) - .010 if rr < .010 else 0))
            row.append(row[-1] + Vector((-.045, 0, 0))); P.append(row)
        for s in m.sides(): m.grid(P, but(PAINT, region='S'), sub=1)
GILLS = [1.140, 1.198, 1.256, 1.314, 1.372]
WIN = [(.232, .822), (-.120, 1.026), (-.505, 1.034), (-.478, .840)]; QW = [(-.585, .852), (-.612, 1.030), (-.735, 1.008), (-.985, .914)]
SCREEN = [(-.945, .075), (.945, .075), (.93, .84), (-.93, .84)]
def openings(m, C):
    B = BLACK
    o = rpoly(SCREEN, [.10, .10, .13, .13], 5); C.opening('W', o, .032, B, step=.09)
    for v in 'LR':
        C.opening(v, rpoly(WIN, [.030, .055, .045, .035], 5), .030, B, step=.09); C.opening(v, rpoly(QW, [.025, .035, .05, .03], 5), .026, B, step=.09, out=.018)
    C.opening('T', rpoly([(-.405, -.755), (.405, -.755), (.250, -1.80), (-.250, -1.80)], [.05, .05, .05, .05], 5), .035, B, step=.12)
    for v in 'Hh': C.well(v, ellipse(.100, .168, egg=-.06), -Panel.HD if v == 'H' else Vector((-Panel.HD.x, Panel.HD.y, Panel.HD.z)) * -1, .17, GREEN, mat(0x757b7d, .35, .8, 0, .5), .92, step=.2)
    for s in (1, -1): C.well('T', rpoly([(.115 * s, 1.120), (.390 * s, 1.120), (.365 * s, 1.335), (.115 * s, 1.335)], .022, 4), (0, -.86, .5), .075, GAP, GAP, 1., step=.12)
    C.well('B', rrect(-.775, .455, .775, .775, .075, 9), (0, .0, 1), .055, B, mat(0x0c0d0e, .6, .2), 1., step=.25)
    for s in (1, -1):
        for z in GILLS: C.well('T', rrect(min(.748 * s, .880 * s), z - .0125, max(.748 * s, .880 * s), z + .0125, .011, 3), (0, -1, 0), .022, GAP, GAP, 1., step=.05)
    for v, s in (('L', 1), ('R', -1)): C.well(v, rpoly([(-.590, .582), (-.585, .772), (-.760, .772), (-.735, .600)], .03, 3), (-s, 0, 0), .055, GAP, GAP, 1., step=.12)
# ---- colours -------------------------------------------------------------------------------------------
TOP, SIDE = but(PAINT, region='T'), but(PAINT, region='S')
GREEN = mat(0x0c6241, .24, .20, 0, .7); CREAM = mat(0xeee3c8, .34, .03, 0, .7); GOLD = mat(0xc9993a, .27, .88, 0, .5); ALLOY = mat(0xb4b8ba, .30, .92, 0, .7); SATIN = mat(0x17191a, .46, .30, 0, .8); DARK = mat(0x3a3e40, .42, .75, 0, .8)
RED = mat(0xb5281a, .36, .2, 0, .7); COVER = mat(0x6f7f86, .04, 0, 0, .25, 'glass'); PIPE = mat(0xd8cbb8, .22, .96, 0, .5); FOG = but(HEADL, c=0xffc23c, E=1.6); HIDE = mat(0x5a3218, .62, 0, 0, .7); WEAVE = mat(0x232527, .9, 0, 0, .3)
def facing(n, z=(0, 0, 1)): return tuple(Vector(n).to_track_quat('Z', 'Y').to_euler())
@contextmanager
def seat_on(m, pn, lift=0.):
    """Local frame on the coachwork: +z = outwards, y = as far up as possible."""
    p, n = pn
    with m.at(p + n * lift, facing(n)): yield
def patch(m, C, v, a, b, w, h, c, turn=0., rv=.075, k=.022, t=.0030):
    """Sheet-metal repair that lies on the panel, cut corners, rivets round the edge."""
    co, si = math.cos(turn), math.sin(turn); at = lambda x, y, o=0: (lambda q: q[0] + q[1] * o)(C.on(v, a + x * co - y * si, b + x * si + y * co)); nx, ny = max(2, round(w / .036)), max(2, round(h / .036))
    if m.lod: nx, ny = max(1, nx // 4), max(1, ny // 4)
    P = [[at(lerp(-w / 2, w / 2, i / nx), lerp(-h / 2, h / 2, j / ny), t) for i in range(nx + 1)] for j in range(ny + 1)]; n = C.on(v, a, b)[1]; f = (P[0][1] - P[0][0]).cross(P[1][0] - P[0][0]).dot(n) < 0; m.grid(P, c, sub=0, thick=t + .001, flip=f)
    e = [(x, s * (h / 2 - .013)) for s in (-1, 1) for x in np.linspace(-w / 2 + .014, w / 2 - .014, max(2, round(w / rv)))] + [(s * (w / 2 - .013), y) for s in (-1, 1) for y in np.linspace(-h / 2, h / 2, max(2, round(h / rv)) + 1)[1:-1]]
    rivets(m, [(at(x, y, t), C.on(v, a + x * co - y * si, b + x * si + y * co)[1]) for x, y in e], .0062, ALLOY)

# ---- glass, louvres, engine, cockpit --------------------------------------------------------------------
def shift(pts, d):
    """Outline moved outwards by d."""
    n = len(pts); a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); k = d if a > 0 else -d; out = []
    for i in range(n):
        u = Vector(pts[i]) - Vector(pts[i - 1]); w = Vector(pts[(i + 1) % n]) - Vector(pts[i]); u.normalize(); w.normalize(); t = (u + w).normalized(); s = k / max(.5, t.dot(w)); out.append((pts[i][0] + t.y * s, pts[i][1] - t.x * s))
    return out
def glazing(m, C):
    o = rpoly(SCREEN, [.10, .10, .13, .13], 5); C.pane('W', o, .009, step=.09); C.frame('W', o, RUBBER, .017, .0045, .004, .014, .08); C.frame('W', shift(o, .020), ALLOY, .009, .0050, .0, .004, .10)
    for v in 'LR':
        for q, r, e in ((WIN, [.030, .055, .045, .035], .09), (QW, [.025, .035, .05, .03], .09)):
            o = rpoly(q, r, 5); C.pane(v, o, .008, step=e); C.frame(v, o, RUBBER, .013, .0040, .004, .012, e); rivets(m, [C.on(v, *p) for p in dens(shift(o, .017), .062)][::1], .0046, ALLOY)
LZ = lambda z: lerp(.405, .250, (z + .755) / -1.045) # half width of the engine opening
def louvres(m, C):
    n = 10; xs = (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1) if not m.lod else (-1, -.5, 0, .5, 1); at = lambda x, z, h: C.on('T', x, z)[0] + Vector((0, h, 0))
    for i in range(n):
        z = lerp(-.812, -1.735, i / (n - 1)); w = LZ(z) - .010
        m.grid([[at(f * w, z + .054, -.017) for f in xs], [at(f * w, z + .010, .0005) for f in xs], [at(f * w, z - .040, .0185) for f in xs], [at(f * w, z - .050, .0165) for f in xs]], TOP, sub=0, thick=.0055)
    for s in m.sides(): m.tube([Vector((LZ(z) - .012, C.on('T', LZ(z) - .012, z)[0].y - .020, z)) for z in np.linspace(-.77, -1.785, 6)], .008, SATIN, seg=6, per=2)
    C.frame('T', rpoly([(-.405, -.755), (.405, -.755), (.250, -1.80), (-.250, -1.80)], .05, 5), SATIN, .012, .0045, .003, .012, .12)
def engine(m):
    y = lambda z: spine(z) - .075
    m.box(.30, .30, .62, IRON, (0, .60, -1.17), b=.02); m.box(1.0, .02, 1.2, LINING, (0, .30, -1.25), b=0); m.box(.24, .06, .56, ALLOY, (0, .775, -1.16), b=.01)
    for s in m.sides():
        with m.at((.205, .715, -1.17), (0, 0, -.62)): m.box(.135, .085, .56, GOLD, b=.018); [m.box(.10, .012, .012, GOLD, (0, .047, -.21 + i * .105), b=.003) for i in range(5) if not m.lod]
        for i in range(4):
            z = -.955 - i * .142; h = y(z); m.lathe([(.022, .80 - h), (.028, -.035), (.036, -.012), (.050, .0), (.0505, .004), (.045, .005), (.031, -.010), (.022, -.045), (0, -.047)], ALLOY, (.082, h, z), seg=18)
            if not m.lod: m.tube([(.255, .765, z), (.20, .83, z + .02), (.06, .84, z + .05)], .006, RED, seg=5, per=3)
    m.tube([(0, .845, -.93), (0, .86, -1.2), (0, .83, -1.45)], .012, GOLD, seg=8); m.cyl(.05, .11, mat(0x7a2a18, .5), (0, .84, -.86), seg=14)
def cockpit(m):
    m.box(1.50, .02, 1.75, WEAVE, (0, .215, .10), b=0); m.box(1.30, .66, .025, DASH, (0, .53, -.60), b=0); m.box(.26, .20, 1.15, DASH, (0, .31, .02), b=.03); m.box(1.27, .02, .30, DASH, (0, .855, -.66), (.05, 0, 0), b=0)
    for s in m.sides(): m.box(.15, .26, 1.50, DASH, (.735, .34, .05), b=.02); m.box(.012, .30, .90, WEAVE, (.775, .62, -.06), (0, 0, .06), b=0)
    # dash with binnacle, dials, toggles
    m.cushion(1.42, .15, .26, DASH, (0, .715, .47), k=.4, sub=1); m.cushion(.44, .13, .15, DASH, (.34, .775, .375), k=.42, sub=1); m.box(1.30, .16, .02, DASH, (0, .63, .36), b=0)
    for x, q, z in ((.34, .050, .292), (.235, .030, .296), (.445, .030, .296), (.10, .026, .342), (.03, .026, .342), (-.04, .026, .342)):
        yy = .775 if x > .2 else .690; m.lathe([(q * 1.12, -.01), (q * 1.12, .004), (q, .006), (q * .96, -.001), (.001, -.002)], ALLOY, (x, yy, z), (0, math.pi, 0), seg=16, axis='z'); m.cyl(q * .94, .001, mat(0xe9e2cd, .5, 0, .10, 0), (x, yy, z - .001), axis='z', seg=16, b=0)
        if not m.lod: m.box(.003, q * .8, .002, RED, (x + q * .2, yy + q * .22, z - .004), (0, 0, -.7), b=0)
    for i in range(5): m.box(.012, .026, .016, ALLOY, (-.12 - i * .04, .690, .344), b=.002)
    m.tube([(.075, .40, .05), (.085, .50, .02), (.09, .585, .0)], .008, CHROME, seg=6); m.sph(.021, mat(0xe9dfc6, .3), (.09, .60, .0), seg=10); m.cyl(.045, .02, ALLOY, (.075, .415, .05), seg=14); m.cyl(.048, .30, RED, (-.16, .30, .20), axis='z', seg=14, b=.012)
    SEAT = mat(0x2b3a31, .62, 0, 0, .3)
    for x in (-.34, .34):
        with m.at((x, .285, -.13), (-.20, 0, 0)):
            m.cushion(.44, .11, .46, SEAT, (0, -.01, .03), k=.42, sub=1); m.cushion(.44, .56, .11, SEAT, (0, .28, -.235), (-.20, 0, 0), k=.42, sub=1)
            for s in (-1, 1): m.cushion(.075, .15, .42, SEAT, (s * .215, .055, .03), k=.45, sub=1); m.cushion(.085, .42, .15, SEAT, (s * .205, .27, -.18), (-.20, 0, 0), k=.45, sub=1)
            for s in (-1, 1) if x < 0 and not m.lod else (): m.box(.045, .50, .008, GOLD, (s * .085, .28, -.172), (-.20, 0, 0), b=0)
    # roll-over hoop with a diagonal and rear stays
    H = [(.600, .24, -.535), (.580, .60, -.540), (.553, .82, -.545), (.500, .985, -.550), (.420, 1.043, -.555), (.22, 1.066, -.560)]; m.tube(H + [(-x, y, z) for x, y, z in H[::-1]], .0175, CREAM, seg=10, per=4); m.tube([(-.505, .975, -.552), (.585, .42, -.540)], .014, CREAM, seg=8); m.tube([(-.560, .79, -.546), (.560, .79, -.546)], .013, CREAM, seg=8)
    for s in m.sides(): m.tube([(.415, 1.035, -.565), (.36, .90, -.84), (.33, .62, -1.35)], .0145, CREAM, seg=8, per=4)
def pilot(m, p=(.34, .322, -.17)):
    """Driver lying back in the bucket, head upright: cream helmet with a green band."""
    S = mat(0x33424e, .85, 0, 0, .3); BELT = mat(0xb48a34, .7); GLOVE = mat(0x17120f, .7); V = Vector; W = V((0, .345, .465)); wr = .155; lean = -.40
    with m.at(p):
        with m.at((0, 0, 0), (lean, 0, 0)): # torso and harness
            m.cushion(.38, .47, .23, S, (0, .275, -.02), k=.42, sub=1 if m.lod else 2); m.cushion(.30, .15, .23, S, (0, .03, .03), k=.42, sub=1); m.tube([(-.17, .43, -.02), (.17, .43, -.02)], .068, S, seg=10); m.tube([(0, .45, -.03), (0, .56, .01)], .058, mat(0xb98a68, .7), seg=10)
            for s in (-1, 1) if not m.lod else (): m.tube([(s * .095, .47, -.06), (s * .090, .455, .05), (s * .075, .30, .105), (s * .035, .14, .115)], .020, BELT, seg=6, per=3, squash=(1, .30))
            m.cyl(.026, .014, ALLOY, (0, .130, .118), (math.pi / 2, 0, 0), seg=12)
        n = V((0, .46, 0)); n.rotate(Euler((lean, 0, 0))); h = n + V((0, .165, .035)); HM = mat(0xf8efd6, .14, .03, .20, .2)
        with m.at(h, (-.04, 0, 0), (1, 1.08, 1.13)):
            arc = lambda r, a0, a1, k: [(r * math.cos(lerp(a0, a1, i / k)), r * math.sin(lerp(a0, a1, i / k))) for i in range(k + 1)]
            m.sph(.136, HM, seg=30); m.lathe([(.1350, -.030), *arc(.1408, -.20, .13, 5), (.1350, .020)], mat(0x07090c, .05, .4, 0, .1), (0, -.004, 0), seg=36, arc=1.80, a0=math.pi / 2 - .90); m.lathe([(.130, -.066), (.1415, -.060), (.1420, -.036), (.133, -.030)], HM, (0, -.004, 0), seg=36, arc=2.4, a0=math.pi / 2 - 1.20)
            st = arc(.1385, .17, 3.05, 16); fit = lambda x: math.sqrt(1 - (x / .1385) ** 2); m.grid([[(x, y * fit(x), z * fit(x)) for z, y in st] for x in (-.046, -.023, 0, .023, .046)], mat(0x0d7a4c, .2, 0, .10, .2), sub=0, thick=.003); [m.grid([[(x, y * fit(x) * 1.002, z * fit(x) * 1.002) for z, y in st] for x in (q - .004, q + .004)], GOLD, sub=0, thick=.003) for q in (-.050, .050) if not m.lod]
            m.lathe([(.139, -.105), (.143, -.098), (.139, -.090)], SATIN, seg=30) if not m.lod else None
        sh = V((0, .42, 0)); sh.rotate(Euler((lean, 0, 0)))
        for s in (-1, 1):
            g = W + V((s * wr * .95, .02, -.012)); m.tube([sh + V((s * .175, .0, .0)), V((s * .265, .245, .08)), g - V((0, .02, .05)), g], [.058, .049, .039, .033], S, seg=9, per=4); m.sph(.041, GLOVE, g, seg=10); m.tube([(s * .10, .02, .05), (s * .135, .17, .36), (s * .12, .03, .66)], [.082, .066, .050], S, seg=9, per=4)
        with m.at(W, (-.42 + math.pi / 2, 0, 0)):
            m.tor(wr, .0125, HIDE, seg=30, seg2=8); m.cyl(.034, .02, SATIN, (0, -.004, 0), seg=14)
            for i in range(3): a = math.pi / 2 + i * TAU / 3; m.box(wr, .004, .022, ALLOY, (math.cos(a) * wr / 2, -.004, math.sin(a) * wr / 2), (0, -a, 0), b=.001)
        m.tube([W, W + V((0, -.12, .26))], .018, IRON, seg=8)

# ---- lamps -----------------------------------------------------------------------------------------------
def lamps(m, C):
    for v, s in (('H', 1), ('h', -1)):
        o = ellipse(.100, .168, 60, egg=-.06); C.pane(v, [(a * .985, b * .99) for a, b in o], .001, COVER, step=.4); C.frame(v, o, ALLOY, .013, .0055, .003, .010, .4)
        rivets(m, [(p + n * .0054, n) for p, n in (C.on(v, *q) for q in shift(o, .0036)[3::9])], .0034, STEEL) # screws in the ring itself
        x, r = .738 * s, .070; z = 1.838; y = C.on('T', x, z - .010)[0].y - r * 1.22 - .018
        with m.round(40): headlamp(m, x, y, z, r, tilt=-.12)
        p = C.on('F', .800 * s, .418)
        with seat_on(m, p), m.round(): m.lathe([(.034, -.02), (.036, .004), (.032, .008), (.027, .003)], CHROME, seg=34, axis='z'); m.lathe([(.028, .002), (.022, .010), (.012, .014), (0, .015)], AMBER, seg=28, axis='z')

# ---- nose ------------------------------------------------------------------------------------------------
GRID = mat(0x2b2e31, .42, .8, 0, .8); TOOTH = mat(0x9a9d9e, .30, .92, 0, .9); PRIMER = mat(0x7d3326, .62, .05, 0, 1.); GOLDP = mat(0xc4932f, .32, .30, 0, .7); BLUED = mat(0xa58f8c, .20, .96, 0, .5)
both = lambda P: P + [(-x, z) for x, z in P[-2::-1]] # half a plan outline, left flank to centre line, made whole
def turned(m, prof, c, seg):
    """Lathe along z that keeps its segments in the full build."""
    (m.lathe if m.lod else lambda *a, **k: Model.lathe(m, *a, **k))(prof, c, seg=seg, axis='z')
def spl(P, n=6):
    """Points on a Catmull-Rom curve through 2D points."""
    o = []; g = lambda k: P[max(0, min(len(P) - 1, k))]
    for i in range(len(P) - 1):
        for j in range(n): t = j / n; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return o + [tuple(P[-1])]
def bend(pts, r, n=5):
    """Open line with rounded corners."""
    return rpoly(pts, [0] + [r] * (len(pts) - 2) + [0], n)
def mouth(m, C):
    bow = lambda x: 2.078 - .075 * (abs(x) / .53) ** 2.4; high = lambda x: .070 * max(.02, 1 - (abs(x) / .535) ** 3.2) ** (1 / 3.2)
    m.box(.94, .15, .02, mat(0x3a3d40, .55, .7, 0, .5), (0, .338, 1.998), b=0)
    for y in (.303, .338, .373) if not m.lod else (.338,): m.tube([(x, y, bow(x)) for x in np.linspace(-.50, .50, 11)], .0042, GRID, seg=5, per=1)
    n = 14 if not m.lod else 6
    for i in range(-n, n + 1): x = i * .518 / n * .995; m.box(.0045, 2 * high(x), .020, GRID, (x, .338, bow(x) - .004), b=0)
    for s in (1, -1):
        x = .375 * s; z = bow(x) + .030
        with m.at((x, .338, z), (0, .12 * s, 0)):
            with m.round(): m.lathe([(.044, -.055), (.058, -.040), (.0585, -.006), (.054, .002), (.048, -.004), (.046, -.012)], CHROME, seg=36, axis='z'); m.lathe([(.047, -.008), (.036, .005), (.020, .011), (0, .013)], but(HEADL, c=0xffb52a, E=1.5), seg=32, axis='z')
            if not m.lod: m.box(.092, .004, .003, CHROME, (0, 0, .013), b=0); m.box(.004, .092, .003, CHROME, (0, 0, .013), b=0)
        # tow hook: forged eye on a tongue that comes out of the chin
        with m.at((.235 * s, .232, 2.150)): m.box(.018, .034, .11, RED, (0, 0, -.022), b=.004); m.tor(.027, .0105, RED, (0, 0, .052), axis='x', seg=20, seg2=7)
def splitter(m):
    """Shoot-off steel blade under the nose: a ram with short forged teeth."""
    P = lambda q: but(q, layer='part:splitter'); y = .126
    ED = spl(both([(.978, 1.715), (.948, 1.835), (.885, 1.950), (.795, 2.040), (.680, 2.112), (.540, 2.165), (.370, 2.203), (.190, 2.224), (0, 2.231)]), 3 if not m.lod else 1); IN = both([(.80, 1.715), (.73, 1.86), (.60, 1.965), (.36, 2.03), (0, 2.05)])
    BLADE = P(mat(0x4c5052, .40, .85, 0, .9)); m.plate(ED + IN[::-1], .011, BLADE, (0, y, 0), (math.pi / 2, 0, 0), b=.003); m.tube([(x, y, z) for x, z in ED], .0095, P(TOOTH), seg=7, straight=True)
    # air dam between blade and chin
    D = both([(.858, 1.720), (.800, 1.850), (.718, 1.950), (.620, 2.025), (.530, 2.070), (.360, 2.104), (.180, 2.122), (0, 2.128)]); D = spl(D, 2) if not m.lod else D
    def chin(x, z): p = m.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]; return (x, (p.y if p and p.y < .4 else .195) + .009, z) # up to the underside of the nose, never through it
    m.grid([[(x * .985, y + .004, z - .012) for x, z in D], [chin(x * .985, z - .030) for x, z in D]], P(SATIN), sub=0, thick=.006)
    # teeth square to the edge, each with a welded foot
    DD = spl(both([(.978, 1.715), (.948, 1.835), (.885, 1.950), (.795, 2.040), (.680, 2.112), (.540, 2.165), (.370, 2.203), (.190, 2.224), (0, 2.231)]), 12); S = [0]
    for a, b in zip(DD, DD[1:]): S.append(S[-1] + math.dist(a, b))
    n = 12; mid = S[-1] / 2; pitch = .142
    for k in range(n):
        t = mid + (k - (n - 1) / 2) * pitch; i = next(i for i in range(len(S) - 1) if S[i + 1] >= t); f = (t - S[i]) / (S[i + 1] - S[i]); a, b = Vector(DD[i]), Vector(DD[i + 1]); q = a.lerp(b, f); d = (b - a).normalized(); o = Vector((d.y, -d.x)); o = o if o.y > 0 else -o; yaw = math.atan2(o.x, o.y)
        with m.at((q.x, y, q.y), (0, yaw, 0)):
            m.box(.050, .034, .040, P(TOOTH), (0, .002, -.008), b=.005)
            with m.at((0, .002, .010), (.06, 0, 0)): m.lathe([(.0275, 0), (.0265, .010), (.0155, .058), (.0045, .098), (.001, .101)], P(TOOTH), seg=4, axis='z', a0=math.pi / 4)
    for s in m.sides():
        a, b = Vector((.455, y + .008, 2.150)), Vector((.448, .262, 2.104)); m.tube([a, b], .0085, P(ALLOY), seg=7); m.box(.030, .022, .030, P(STEEL), a, b=.004); m.sph(.014, P(STEEL), b, seg=8)
        rivets(m, [(Vector((x, y + .006, z)), Vector((0, 1, 0))) for x, z in ((.86, 1.80), (.80, 1.93), (.70, 2.02), (.58, 2.085))], .0085, P(STEEL))
def vents(m, C):
    """Hot air outlets of the bonnet, gills over the front wheels."""
    at = lambda x, z, h: C.on('T', x, z)[0] + Vector((0, h, 0))
    for s in (1, -1):
        o = rpoly([(.115 * s, 1.120), (.390 * s, 1.120), (.365 * s, 1.335), (.115 * s, 1.335)], .022, 4); C.frame('T', o, SATIN, .010, .0040, .003, .012, .14)
        for i in range(3 if not m.lod else 2):
            z = 1.170 + i * (.055 if not m.lod else .09); w = lerp(.378, .362, i / 2); a, b = at(.118 * s, z, -.016), at(w * s, z, -.016); d = b - a
            with m.at(a.lerp(b, .5), (0, 0, math.atan2(d.y, d.x) if s > 0 else math.atan2(-d.y, -d.x))): m.box(d.length, .0045, .050, SATIN, r=(-.62, 0, 0), b=0)
        if m.lod: continue
        for z in GILLS: C.rail('T', [(.750 * s, z + .0165), (.878 * s, z + .0165)], [(-.0045, -.002), (-.0045, .0035), (.0045, .0035), (.0045, -.002)], TOP, step=.05, ref=(0, 0, 1))

# ---- tail ------------------------------------------------------------------------------------------------
STRIPE = (.02, .44); PIN = .018 # cream band and its gold edges, the same numbers as in js/cars/simoom.js
def tail(m, C):
    X = lambda y: -2.176 + .16 * (.872 - y)
    C.frame('B', rrect(-.775, .455, .775, .775, .075, 9), SATIN, .014, .0060, .004, .02, .3)
    for i in range(7 if not m.lod else 4): y = lerp(.486, .748, i / (6 if not m.lod else 3)); w = 1.50 if .52 < y < .71 else 1.44; m.box(w, .0055, .022, GRID, (0, y, X(y) + .020), (.25, 0, 0), b=0)
    for x in (-.36, -.19, .19, .36) if not m.lod else (): m.box(.006, .285, .010, GRID, (x, .617, -2.118), (-.158, 0, 0), b=0)
    for s in m.sides():
        for x in (.640, .478):
            with m.at((x, .622, X(.622)), (-.158, math.pi, 0)):
                turned(m, [(.060, -.040), (.0745, -.012), (.0755, .010), (.0715, .017), (.0655, .012), (.063, .002)], CHROME, 32); turned(m, [(.064, .004), (.058, .016), (.0415, .0275), (.0405, .0245), (.0385, .0245), (.0375, .0285), (.020, .0335), (0, .0345)], TAILL, 32)
        with m.at((.745 - .182, .500, X(.500) + .004), (-.158, math.pi, 0)): m.lathe([(.017, -.02), (.0215, .004), (.0195, .009), (.015, .006)], CHROME, seg=18, axis='z'); m.lathe([(.016, .004), (.009, .011), (0, .013)], AMBER, seg=12, axis='z')
    # two megaphones out of the middle, plate above, lit by two small lamps
    for s in m.sides():
        with m.at((.096, .551, -2.040), (.010, math.pi, 0)): # height runs backwards
            turned(m, [(.047, -.06), (.047, .05), (.0555, .13), (.0625, .198)], PIPE, 28); turned(m, [(.0625, .198), (.066, .232), (.0665, .238), (.0685, .240), (.0705, .246), (.0690, .252), (.0655, .250)], BLUED, 28); turned(m, [(.0655, .250), (.0625, .236), (.049, .11), (.001, .108)], GAP, 28)
            m.lathe([(.0480, .060), (.0535, .064), (.0545, .074), (.0510, .080)], STEEL, seg=24, axis='z')
    plate(m, (0, .706, X(.706) - .004), 'SIMOOM 12', (-.158, math.pi, 0), w=.345, h=.088)
    for s in m.sides(): m.box(.028, .014, .030, CHROME, (.10, .760, X(.760) - .008), b=.004)
    # keel: strakes of the diffuser, transaxle, hook
    for x in (-.56, -.28, 0, .28, .56): m.plate([(-1.60, .195), (-2.120, .335), (-2.150, .205), (-2.105, .172), (-1.66, .150)], .008, SATIN, (x, 0, 0), (0, -math.pi / 2, 0), b=.002)
    m.box(1.22, .010, .020, SATIN, (0, .196, -2.120), b=.002)
    with m.at((-.42, .350, -2.120)): m.box(.018, .036, .12, RED, (0, 0, .0), b=.004); m.tor(.029, .011, RED, (0, 0, -.082), axis='x', seg=20, seg2=7)
def spoiler(m, C):
    """Shoot-off lip along the edge of the tail, painted like the deck in front of it. Both ends dive into the deck in a quarter ellipse, so no end face stands open."""
    P = lambda q: but(q, layer='part:spoiler'); a, b = STRIPE; B, E = .520, .768; n = 7 if not m.lod else 3; xe = [B + (E - B) * math.sin(math.pi / 2 * i / n) for i in range(n + 1)]; k = 14 if not m.lod else 5
    X = [-x for x in xe[::-1]] + [lerp(-B, B, i / k) for i in range(1, k)] + xe; ZH = [(-2.020, -.004), (-2.023, .0028), (-2.085, .013), (-2.150, .034), (-2.214, .070), (-2.226, .073), (-2.232, .066), (-2.226, .050), (-2.196, .018), (-2.166, -.034)]
    def sec(x):
        f = math.sqrt(max(0, 1 - max(0, (abs(x) - B) / (E - B)) ** 2)); R = []
        for z, h in ZH: z = lerp(-2.150, z, f); R.append(Vector((x, C.on('T', x, max(z, -2.140))[0].y + h * f - .012 * (1 - f), z)))
        return R
    for x0, x1, c in ((-E, a - PIN, GREEN), (a - PIN, a, GOLDP), (a, b, CREAM), (b, b + PIN, GOLDP), (b + PIN, E, GREEN)):
        S = [sec(x) for x in [x0] + [x for x in X if x0 + .012 < x < x1 - .012] + [x1]]; m.grid([list(r) for r in zip(*S)], P(c), sub=0)
    rivets(m, [(p, n) for x in np.linspace(-.69, .69, 13) for S in [sec(x)] for p, n in [(S[1].lerp(S[2], .42), (S[1] - S[2]).cross(Vector((1, 0, 0))).normalized())]], .0062, P(ALLOY))

# ---- flanks ----------------------------------------------------------------------------------------------
def scoop(m, C, v, layer):
    """Air scoop behind the door: a hood that grows out of the haunch, open to the front, gold lip."""
    P = lambda q: but(q, layer=layer); s = 1 if v == 'L' else -1; nu, nv = (7, 9) if not m.lod else (4, 6); H = .078; R = []
    for i in range(nu + 1):
        t = i / nu; row = []
        for j in range(nv + 1):
            q = j / nv; yb, yt = lerp(.556, .622, t), lerp(.800, .806, t); y = lerp(yb, yt, q); z = lerp(lerp(-.600, -.572, q), lerp(-.800, -.950, q), t); p, n = C.on(v, z, y); e = 1 - abs(2 * q - 1) ** 3.6; h = H * e * (1 - t ** 1.7) ** .9; row.append(p + n * (h - .003) + Vector((0, 0, .030 * e * (1 - t) ** 3)))
        dive = lambda a, b: a + (a - b).normalized() * lerp(.022, .010, t); R.append([dive(row[0], row[1])] + row + [dive(row[-1], row[-2])]) # both edges go on under the panel, so nothing ends in the open
    m.grid(R, P(GREEN), sub=1, thick=.007, flip=s < 0); f = R[0]; Q = [f[0]] + [(a + b * 6 + c) / 8 + Vector((0, 0, .002)) for a, b, c in zip(f, f[1:], f[2:])] + [f[-1]] # the lip lies on the rounded edge of the hood
    with m.round(8): m.tube(Q, .0068, P(GOLDP), seg=8, per=2)
    if not m.lod: # splitter vane and stay in the mouth
        a, b = C.on(v, -.600, .690)[0], R[0][nv // 2]; m.box(.066, .005, .10, P(SATIN), (a.x + s * .032, .690, -.652), b=0)
def flanks(m, C):
    for v, s in (('L', 1), ('R', -1)):
        # flush door handle, hinge screws, sill guard
        p = C.on(v, -.445, .742)
        with seat_on(m, p): m.box(.088, .030, .004, GAP, (0, 0, .000), b=0); m.box(.070, .012, .012, CHROME, (0, .003, .006), b=.003)
        C.rail(v, [(.84, .222), (.30, .212), (-.30, .212), (-.705, .222)], [(-.030, -.004), (-.030, .005), (-.022, .010), (.022, .010), (.030, .005), (.030, -.004)], DARK, step=.14); rivets(m, [(q + n * .010, n) for q, n in (C.on(v, z, .214) for z in np.linspace(.78, -.65, 13))], .0085, ALLOY)
        # bullet mirror on the wing
        q, n = C.on('T', .822 * s, .455); h = q + Vector((.030 * s, .118, -.012)); m.tube([q - n * .01, q + n * .05 + Vector((.006 * s, 0, 0)), h - Vector((.004 * s, .02, 0))], [.015, .0085, .0085], CHROME, seg=8, per=4)
        with m.at(h, (0, -.10 * s, 0)), m.round(): m.lathe([(.046, -.036), (.0515, -.030), (.050, .004), (.041, .042), (.023, .072), (0, .086)], CHROME, seg=30, axis='z'); m.lathe([(0, -.0335), (.0465, -.0335)], mat(0xaebcc4, .03, 1, 0, .1), seg=30, axis='z')
        # leather straps over the joint of the bonnet
        x = .565 * s; C.rail('T', [(x, .885), (x, .715)], [(-.016, -.003), (-.016, .0045), (.016, .0045), (.016, -.003)], HIDE, step=.05, ref=(1, 0, 0)); [m.box(.038, .008, .012, ALLOY, C.on('T', x, z)[0] + Vector((0, .003, 0)), b=.002) for z in (.892, .708)]
        with seat_on(m, C.on('T', x, .790)): m.tube([(-.022, -.018, .008), (.022, -.018, .008), (.022, .018, .008), (-.022, .018, .008)], .0032, BRASS, seg=5, closed=True, straight=True); m.box(.004, .034, .004, BRASS, (0, 0, .009), b=0)
        with seat_on(m, C.on('T', .715 * s, -1.985)): m.lathe([(.022, -.002), (.022, .003), (.008, .004), (.007, .014), (.001, .015)], ALLOY, seg=14, axis='z'); m.tor(.011, .0022, STEEL, (.006, 0, .009), axis='x', seg=12, seg2=5)
    # quick filler on the left wing
    with seat_on(m, C.on('T', .800, .610)):
        with m.round(): m.lathe([(.060, -.004), (.060, .004), (.054, .007), (.050, .007), (.049, .020), (.044, .026), (.020, .029), (0, .029)], ALLOY, seg=30, axis='z')
        m.box(.018, .112, .007, CHROME, (0, .012, .033), b=.003); m.box(.028, .020, .016, STEEL, (0, -.052, .012), b=.003); m.sph(.010, CHROME, (0, .072, .033), seg=8)
        rivets(m, [(Vector((math.cos(a) * .0565, math.sin(a) * .0565, .005)), Vector((0, 0, 1))) for a in np.linspace(0, TAU, 9)[:-1]], .0045, STEEL)
def snorkel(m, C):
    """Raised breather for the dusty runs: an alloy pipe out of the right haunch, horn at roof height."""
    q, n = C.on('T', -.650, -1.030); T = mat(0xa2a7a9, .30, .92, 0, .8); P = [q - n * .03, q + n * .05, Vector((-.632, 1.020, -.985)), Vector((-.590, 1.135, -.890)), Vector((-.566, 1.192, -.805)), Vector((-.560, 1.204, -.752))]; r = .0385
    with m.round(): m.tube(P, [r] * 4 + [r * 1.05, r * 1.15], T, seg=20, per=5, cap=False)
    e = Vector((-.560, 1.205, -.752))
    with m.at(e, (.02, 0, 0)):
        turned(m, [(.043, -.004), (.049, .026), (.0595, .056), (.0625, .060), (.0605, .064), (.0565, .060), (.047, .030), (.041, .0)], T, 26); m.lathe([(.043, .004), (0, .004)], GAP, seg=18, axis='z')
        for i in range(-2, 3) if not m.lod else (): h = 2 * math.sqrt(.052 ** 2 - (i * .019) ** 2); m.box(.0025, h, .0025, GRID, (i * .019, 0, .044), b=0); m.box(h, .0025, .0025, GRID, (0, i * .019, .046), b=0)
    with seat_on(m, (q, n)), m.round(): m.lathe([(.064, -.004), (.064, .006), (.058, .009), (.045, .010), (.041, .026)], T, seg=28, axis='z'); rivets(m, [(Vector((math.cos(a) * .0545, math.sin(a) * .0545, .009)), Vector((0, 0, 1))) for a in np.linspace(0, TAU, 7)[:-1]], .0055, STEEL)
    with m.round():
        for i in (2, 3): m.tor(r + .0025, .005, STEEL, P[i], facing(P[i + 1] - P[i - 1]), axis='z', seg=24, seg2=6)
    a = C.on('T', -.490, -.830)[0]; m.tube([a, Vector((-.572, 1.125, -.900))], .0075, STEEL, seg=7); m.sph(.013, STEEL, a, seg=8)
def details2(m, C):
    # single wiper, parked across the middle of the screen
    W = lambda a, b, h: (lambda q: q[0] + q[1] * h)(C.on('W', a, b)); m.cyl(.017, .035, SATIN, W(.02, .055, .010), seg=12); m.tube([W(.02, .055, .024), W(.13, .22, .020), W(.235, .385, .013)], [.0075, .006, .0045], SATIN, seg=6, per=3); m.tube([W(.02, .30, .008), W(.13, .345, .008), W(.235, .385, .008), W(.34, .42, .008), W(.45, .45, .008)], .0055, RUBBER, seg=5, per=3)
    # repairs
    patch(m, C, 'R', -1.850, .560, .215, .160, ALLOY, .07); patch(m, C, 'L', .600, .340, .300, .120, ALLOY, -.03); patch(m, C, 'T', .655, 1.565, .165, .150, ALLOY, .16)
    # steel table for the gun on the right of the bonnet
    g = C.on('T', GUN[0], GUN[1]); T = mat(0x565b5e, .45, .85, 0, .9)
    P = [[C.on('T', x, z)[0] + Vector((0, .013 if i and j else -.004, 0)) for x, i in ((-.645, 0), (-.640, 1), (-.57, 1), (-.50, 1), (-.43, 1), (-.425, 0))] for z, j in ((1.020, 0), (1.025, 1), (1.12, 1), (1.20, 1), (1.28, 1), (1.365, 1), (1.370, 0))]; m.grid(P, T, sub=0, flip=True)
    rivets(m, [(C.on('T', x, z)[0] + Vector((0, .012, 0)), Vector((0, 1, 0))) for x in (-.620, -.535, -.450) for z in (1.045, 1.345)], .0095, STEEL)
GUN = (-.50, 1.20)
def chassis(m):
    """Seen from below and through the arches: floor ribs, wishbones, gearbox, shafts."""
    CASE = mat(0x5d6265, .48, .8, 0, 1.); m.cushion(.36, .24, .50, CASE, (0, .335, -1.62), k=.3, sub=1); m.box(.22, .13, .24, CASE, (0, .345, -1.93), b=.03, taper=(.8, .9)); m.tube([(-.66, R['r'], R['z']), (-.12, .33, R['z']), (.12, .33, R['z']), (.66, R['r'], R['z'])], .026, STEEL, seg=8, straight=True)
    if m.lod: return
    for z in np.arange(-.9, 1.0, .38): m.box(1.30, .012, .030, IRON, (0, .160, z), b=0)
    for s in m.sides():
        m.box(.05, .024, 1.70, IRON, (.50, .156, .0), b=0); m.tube([(.30, .172, -.95), (.30, .168, -.2), (.26, .168, .5)], .030, mat(0x6b6058, .5, .8), seg=8, per=3)
        for t, xi, xo in ((F, .44, .70), (R, .48, .66)):
            y, z = t['r'], t['z']; h = Vector((xo, y - .085, z)); g = Vector((xo - .01, y + .105, z)); [m.tube([Vector((xi, .215, z + d)), h], .013, STEEL, seg=6) for d in (-.17, .17)]; [m.tube([Vector((xi, y + .10, z + d)), g], .011, STEEL, seg=6) for d in (-.13, .13)]; m.tube([h - Vector((0, .02, 0)), g + Vector((0, .02, 0))], .024, IRON, seg=8); m.cyl(.055, .09, IRON, (xo, y, z), axis='x', seg=14)
            a, b = Vector((xi + .02, y + .24, z + .04)), h + Vector((-.06, .02, .03)); m.tube([a, b], .020, GOLD, seg=8); L = (a - b).length
            with m.at(a.lerp(b, .42), facing(b - a)): m.lathe([(.030 if i % 2 else .040, L * .34 * (i / 4 - 1)) for i in range(9)], RED, seg=8, axis='z')

# ---- wheels ----------------------------------------------------------------------------------------------
def stamp(m, ch, size, c, p, r, t):
    """Raised letter that lies on a surface: its back is taken off again."""
    old = {k: len(b.faces) for k, b in m.hard.items()}; m.text(ch, size, c, p, r, t=t); d = (m.M.to_3x3() @ eul(r).to_3x3()) @ Vector((0, 0, 1))
    for k, b in m.hard.items(): b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces[old.get(k, 0):] if f.normal.dot(d) < -.9], context='FACES')
def race_wheel(m, r, w, dish, text=TYRE):
    """Fat slick on a split rim: crossed gold spokes far inside a polished dish, one big three-eared nut. Axle x, outside +x."""
    h = w / 2; ir = r * .635; X = 'x'; g = .007; hi = not m.lod; WG = mat(0xdcb458, .26, .70, 0, .45); LIP = mat(0xd0d3d5, .13, 1, 0, .5); xd = h - dish; at = lambda t: lerp(ir, r, t)
    cr = [(r * .986, -h * .83), (r, -h * .70)] + ([q for x in (-.27, .27) for q in ((r, x * h - .007), (r - g, x * h), (r, x * h + .007))] if hi else []) + [(r, h * .70), (r * .986, h * .83)]
    wall = lambda t: h * float(np.interp(t, (0, .10, .28, .50, .66, .76, .90), (.80, .93, 1.02, 1.055, 1.045, 1.013, .955))); q = .0045 / (r - ir); ring = lambda t: [(at(t - q), wall(t - q)), (at(t), wall(t) + .0034), (at(t + q), wall(t + q))] # moulded ring on the sidewall
    side = [(ir - .004, h * .80), (at(.28), h * 1.02), (at(.72), h * 1.03), (at(.90), h * .955)]; face = [(ir - .004, h * .80), (at(.10), h * .93), *ring(.24), (at(.50), h * 1.055), (at(.66), h * 1.045), *ring(.80), (at(.90), h * .955)] if hi else side
    with m.round(72):
        m.lathe([(a, -b) for a, b in side] + cr + face[::-1], RUBBER, seg=64 if hi else 48, axis=X)
        # barrel: outer half polished, bolted to the centre
        m.lathe([(ir - .030, -h * .80), (ir + .004, -h * .87), (ir + .006, -h * .76), (ir + .006, h * .76), (ir + .010, h * .86), (ir + .007, h * .905), (ir - .003, h * .915), (ir - .012, h * .87), (ir - .017, h * .70), (ir - .021, xd + .010)] if hi else [(ir - .030, -h * .80), (ir + .006, -h * .82), (ir + .010, h * .86), (ir - .003, h * .915), (ir - .021, xd + .010)], LIP, seg=72 if hi else 48, axis=X)
        m.lathe([(ir - .021, xd + .010), (ir - .046, xd + .008), (ir - .050, xd + .002), (ir - .052, -h * .62), (ir - .030, -h * .80)], WG, seg=64 if hi else 48, axis=X)
    if hi:
        for k in range(2):
            for i, ch in enumerate(text):
                with m.at(r=(k * math.pi - (i - (len(text) - 1) / 2) * .150, 0, 0)): stamp(m, ch, r * .118, mat(0xe2dac4, .65, 0, 0, .6), (h * 1.047, at(.54), 0), (0, math.pi / 2, 0), .006)
        for i in range(20):
            with m.at(r=((i + .5) / 20 * TAU, 0, 0)): m.lathe([(.0052, -.003), (.0052, .004), (0, .004)], STEEL, (xd + .011, ir - .033, 0), seg=6, axis=X)
    # crossed spokes
    N = 9; rh = ir * .27; re = ir - .040; xh = xd + min(.040, dish * .45); cr6 = [(-.0125, -.030), (-.0125, -.007), (-.006, 0), (.006, 0), (.0125, -.007), (.0125, -.030)] if hi else [(-.012, -.026), (-.007, 0), (.007, 0), (.012, -.026)]
    for i in range(N):
        for s in (1, -1):
            a0 = i / N * TAU; a1 = a0 + s * TAU / N * .98; A = Vector((0, math.cos(a0) * rh, math.sin(a0) * rh)); B = Vector((0, math.cos(a1) * re, math.sin(a1) * re)); d = (B - A).normalized(); l = Vector((1, 0, 0)).cross(d); rows = []
            for t, k in ((-.08, 1.2), (.45, .92), (1.03, 1.15)) if hi else ((0, 1.1), (1.0, 1.1)): x = lerp(xh, xd + .004, clamp(t) ** 1.5) - s * .0012; rows.append([A.lerp(B, t) + l * (q * k) + Vector((x + e * k, 0, 0)) for q, e in cr6])
            m.grid(rows, WG, close_u=True, sub=0, flip=True)
    # hub and knock-off nut
    q = xh + .010
    with m.round():
        m.lathe([(ir * .30, xd - .035), (ir * .33, xh - .012), (ir * .315, xh + .002), (ir * .25, xh + .010), (ir * .20, xh + .012)], WG, seg=36 if hi else 26, axis=X)
        m.lathe([(ir * .235, q - .004), (ir * .235, q + .006), (ir * .185, q + .014), (ir * .165, q + .040), (ir * .115, q + .052), (0, q + .056)], CHROME, seg=30 if hi else 24, axis=X); m.lathe([(ir * .095, q + .050), (ir * .088, q + .0585), (0, q + .060)], RED, seg=22 if hi else 16, axis=X)
    for i in range(3):
        with m.at(r=(i / 3 * TAU, 0, 0)):
            if hi: m.plate([(-.0165, ir * .10), (.0165, ir * .10), (.0185, ir * .30), (.0150, ir * .44), (.006, ir * .50), (-.007, ir * .49), (-.0150, ir * .42), (-.0170, ir * .28)], .013, CHROME, (q + .033, 0, 0), (0, math.pi / 2, .16), b=.0035)
            else: m.box(.012, ir * .36, .030, CHROME, (q + .033, ir * .30, 0), (0, 0, -.16), b=0)
    # brake behind it
    m.lathe([(r * .16, xd - .075), (ir * .80, xd - .075), (ir * .80, xd - .055), (r * .16, xd - .055)], mat(0x77736e, .35, .9, 0, .5), seg=36, axis=X); m.box(.060, ir * .32, ir * .52, RED, (xd - .062, 0, -ir * .62), b=.012)
    if hi:
        for i in range(16):
            with m.at(r=(i / 16 * TAU, 0, 0)): m.lathe([(.0065, 0), (0, 0)], GAP, (xd - .0538, ir * (.57 + .12 * (i % 2)), 0), seg=6, axis=X)
    m.lathe([(0, -h * .70), (r * .2, -h * .70), (r * .24, -h * .55), (ir * .84, -h * .48), (ir - .046, -h * .48)], IRON, seg=28, axis=X)
def wheels(m):
    with relayer(m, 'wf'): race_wheel(m, F['r'], F['w'], .070)
    with relayer(m, 'wr'): race_wheel(m, R['r'], R['w'], .125)

# ---- assembly --------------------------------------------------------------------------------------------
def seams(m):
    """Shut lines. Cutters of one pass must not touch, so every view gets its own pass."""
    if m.lod: return
    C = Panel(m); C.groove('T', [(-.870, .790), (.870, .790)], False, .0075, .012, .07); C.groove('T', [(-.470, -.690), (.470, -.690)], False, .0075, .012, .07); C.groove('B', [(-.850, .405), (.850, .405)], False, .0075, .012, .2); C.apply(); C = Panel(m)
    for v in 'LR':
        C.groove(v.lower(), bend([(.262, .812), (.322, .772), (.335, .262), (-.500, .262), (-.512, .735)], .05) + [(-.512, .755 + i * .0155) for i in range(14)], False, .0075, .012, .10); C.groove(v, bend([(.790, .792), (.790, .700), (.955, .586)], .05), False, .0075, .012, .10); C.groove(v, [(-1.640, .398), (-2.075, .404)], False, .0075, .012, .10)
    C.apply()
def shell(m):
    hull(m); C = Panel(m); arches(m, C); openings(m, C); C.apply(); m.C = Panel(m); return m.C
def lighten(m):
    """The black floor needs no fine mesh."""
    bm, ref, kind = m.skins[-1]; i = m.slot(FLOOR); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(6), use_dissolve_boundaries=False, verts=[], edges=[e for e in bm.edges if len(e.link_faces) == 2 and all(f.material_index == i for f in e.link_faces)])
def details(m):
    C = m.C; glazing(m, C); louvres(m, C); engine(m); cockpit(m); pilot(m); lamps(m, C); mouth(m, C); vents(m, C); tail(m, C); flanks(m, C); snorkel(m, C); details2(m, C); chassis(m); scoop(m, C, 'R', 'trim')
    splitter(m); scoop(m, C, 'L', 'part:scoop'); spoiler(m, C)
def make(lod):
    LIGHT[0] = lod; m = Kit('simoom', A, lod); shell(m); seams(m); lighten(m); details(m); L = m.build(); L['body']['ao'] = np.maximum(L['body']['ao'], .66) # hidden rims under the mouldings must not bleed into the panels
    for n in ('wf', 'wr'): w = Kit('simoom_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25) # one at a time: both sit at the origin and would shade each other black
    p, a = L['trim']['pos'], L['trim']['ao']; k = (np.abs(p[:, 0]) < .74) & (p[:, 1] > .42) & (p[:, 2] > -.58) & (p[:, 2] < .52); a[k] = np.maximum(a[k], .72) # daylight falls through the screens: the driver must be seen
    for v in L.values(): # slivers without a normal get the one of their face
        b = np.nonzero(~(np.linalg.norm(v['nor'], axis=1) > .5))[0]
        for i in b: t = i // 3 * 3; n = np.cross(v['pos'][t + 1] - v['pos'][t], v['pos'][t + 2] - v['pos'][t]); v['nor'][i] = n / max(1e-12, np.linalg.norm(n)); v['ao'][i] = min(v['ao'][i], .5)
    return L
def placed(L): return place(L, F, R)
