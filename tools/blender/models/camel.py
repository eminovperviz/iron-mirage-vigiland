"""Dromedary: an early-seventies full-size pickup with a cab-over camper in its bed, home and battering ram of an old man of the desert."""
from parts import *
from hornet import Lite, Coach, LIGHT, sweep, rpoly, rrect, rivets, FLAT
A = dict(z0=-2.62, z1=2.72, y1=2.60, w=1.06)
F = dict(x=.845, z=1.86, r=.40, w=.27); R = dict(x=.845, z=-1.54, r=.40, w=.27)
VIEWS = [((4.6, 1.9, 6.0), (0, 1.25, .1), 36), ((-4.7, 2.5, -5.9), (0, 1.3, -.1), 36), ((8.4, 1.45, 0), (0, 1.3, 0), 40), ((1.9, 1.35, 5.2), (.1, 1.1, 2.0), 34),
         ((2.4, 4.6, -5.4), (0, 1.6, -.6), 40), ((-1.6, 1.7, -4.9), (0, 1.35, -2.4), 40), ((3.4, 1.7, 2.4), (.4, 1.45, .6), 46), ((2.6, 1.5, -3.8), (.5, 1.3, -1.6), 46)]
NOSE_UP, PIVOT = .012, (.40, .16)  # the body sits on its springs tail-heavy: rotated about x once everything is built level
BLK = mat(0x151516, .5, .1, 0, .8); ALU = mat(0xb4b7b8, .30, .9, 0, .6); CREAM = mat(0xeee2c8, .38, .02, 0, .7); TURQ = mat(0x16909f, .32, .1, 0, .7); STRIPE = mat(0xd9601f, .36, .05, 0, .7)
POWDER = mat(0x1b1c1e, .48, .35, 0, .8); UNDER = mat(0x141413, .92, .1, 0, .8); RED = mat(0xc33a1a, .34, .15, 0, .8); WOODY = mat(0x7a4e2a, .6, 0, 0, .3)
BODY = but(PAINT, region='S'); TAIL = but(PAINT, region='B'); NOSE = but(PAINT, region='F'); TOP = but(PAINT, region='T')
V3 = lambda *p: Vector(p)
DELETE = mat(0x010203, .5, 0, 0, 0, 'body', 'T')

# ---- helpers -------------------------------------------------------------------------------------------------
def patch(m, P, q, out, **k):
    """m.grid turned so that it looks along out: a direction, or a function (centre) -> direction."""
    f = out if callable(out) else (lambda c, o=Vector(out): o); t = 0; ni, nj = len(P), len(P[0]); cu, cv = k.get('close_u'), k.get('close_v')
    for i in range(ni if cv else ni - 1):
        for j in range(nj if cu else nj - 1): a, b, c, d = [Vector(P[u % ni][v % nj]) for u, v in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; t += (c - a).cross(d - b).dot(f((a + b + c + d) / 4))
    m.grid(P, q, flip=t < 0, sub=k.pop('sub', 0), **k)
def bent(P, r, step=9):
    """Corner points of a bent tube -> its centre line: straight runs and true bends. r = bend radius, one or one per inner corner."""
    P = [Vector(p) for p in P]; out = [P[0]]
    for i, (a, b, c) in enumerate(zip(P, P[1:], P[2:])):
        q = r[i] if isinstance(r, (list, tuple)) else r; u, w = (a - b).normalized(), (c - b).normalized(); h = u.angle(w) / 2; o = b + (u + w).normalized() * (q / math.sin(h)); e = q / math.tan(h); s, t = b + u * e - o, b + w * e - o; A = math.pi - 2 * h; k = max(1, round(math.degrees(A) / step))
        out += [o + (s * math.sin(A * (1 - j / k)) + t * math.sin(A * j / k)) / math.sin(A) for j in range(k + 1)]
    return out + [P[-1]]
def pipe(m, P, rad, q, seg=20, **k): Model.tube(m, P if not m.lod or k.get('closed') else [p for i, p in enumerate(P) if i in (0, len(P) - 1) or i % 3 == 1], rad, q, seg=seg, straight=True, **k) # round tube in the foreground: Lite would give it ten sides
def solid(faces):
    """Closed bmesh from faces given as point lists; equal points are welded, collapsed faces dropped."""
    bm = bmesh.new(); V = {}
    def v(p): k = tuple(round(c, 5) for c in p); V[k] = V.get(k) or bm.verts.new(p); return V[k]
    for f, i in faces:
        u = []
        for p in f:
            q = v(p)
            if q not in u: u.append(q)
        if len(u) > 2:
            try: g = bm.faces.new(u); g.material_index = i; g.smooth = True
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def beads(y0, y1, pitch=.076, d=.0065, crest=.60, slope=.11):
    """Levels (y, depth) of rolled siding: broad flat ribs with narrow valleys between them."""
    n = max(1, round((y1 - y0) / pitch)); p = (y1 - y0) / n; v = 1 - crest - 2 * slope
    return [(y0 + (i + t) * p, e) for i in range(n) for t, e in ((v / 2, d), (v / 2 + slope, 0), (v / 2 + slope + crest, 0), (1 - v / 2, d))]
def siding(m, f, n, Y, span, holes, q, step=.40):
    """Rolled sheet: f(a, y, depth) -> point, n = outward direction, Y = [(y, depth)], span(y) -> (a0, a1), holes = [(a0, y0, a1, y1, r)] with rounded corners."""
    if m.lod: Y = [(Y[0][0], 0), (Y[-1][0], 0)]; step *= 3
    dep = lambda y: next((lerp(a[1], b[1], (y - a[0]) / max(1e-6, b[0] - a[0])) for a, b in zip(Y, Y[1:]) if a[0] - 1e-6 <= y <= b[0] + 1e-6), 0); L = {round(y, 5) for y, _ in Y}; cs = (0, .5, 1.) if m.lod else (0, .134, .5, 1.)
    for a0, y0, a1, y1, r in holes: L |= {round(y0 + r * c, 5) for c in cs} | {round(y1 - r * c, 5) for c in cs}
    L |= {round(y, 5) for y in getattr(span, 'steps', ())}; L = sorted(y for y in L if Y[0][0] - 2e-5 <= y <= Y[-1][0] + 2e-5)
    def edge(h, y):
        a0, y0, a1, y1, r = h; e = r - min(y - y0, y1 - y); x = r - math.sqrt(max(0, r * r - e * e)) if e > 0 else 0; return a0 + x, a1 - x
    bm = bmesh.new(); V = {}
    def v(a, y): k = (round(a, 4), round(y, 4)); V[k] = V.get(k) or bm.verts.new(f(a, y, dep(y))); return V[k]
    for ya, yb in zip(L, L[1:]):
        if yb - ya < 2e-4: continue
        ym = (ya + yb) / 2; lo, hi = span(ym); I = [((lo, lo), (hi, hi))]
        for h in sorted(holes):
            if h[1] < ym < h[3]:
                (l0, l1), (r0, r1) = I.pop(); a, b = edge(h, ya), edge(h, yb); I += [((l0, l1), (a[0], b[0])), ((a[1], b[1]), (r0, r1))]
        for (l0, l1), (r0, r1) in I:
            if r0 - l0 < 1e-3 and r1 - l1 < 1e-3: continue
            k = max(1, round(max(r0 - l0, r1 - l1) / step)); B = [v(lerp(l0, r0, i / k), ya) for i in range(k + 1)]; T = [v(lerp(l1, r1, i / k), yb) for i in range(k + 1)]
            for i in range(k):
                u = []
                for w in (B[i], B[i + 1], T[i + 1], T[i]):
                    if w not in u: u.append(w)
                if len(u) > 2: bm.faces.new(u)
    bm.normal_update(); t = sum((g.normal * g.calc_area()).dot(Vector(n)) for g in bm.faces)
    if t < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, q)
def T(p):
    """Where a point of the level model ends up once the body leans back."""
    c, s = math.cos(NOSE_UP), math.sin(NOSE_UP); y, z = p[1] - PIVOT[0], p[2] - PIVOT[1]; return (p[0], y * c + z * s + PIVOT[0], -y * s + z * c + PIVOT[1])
def finish(m, wheels, lod):
    fast = os.environ.get('NOAO'); L = m.build(ao=0 if fast else 1); L['body']['ao'] = np.maximum(L['body']['ao'], .60)
    for n in ('wf', 'wr'): w = Lite(m.name + '_w', None, lod); wheels(w, n); L |= w.build(ground=None, reach=.25, ao=0 if fast else 1); L[n]['ao'] = np.maximum(L[n]['ao'], .45 if lod else .20)
    c, s = math.cos(NOSE_UP), math.sin(NOSE_UP)
    for k, v in L.items():
        if k in ('wf', 'wr', 'col'): continue
        for a, o in (('pos', np.array([0, *PIVOT])), ('nor', np.zeros(3))): q = v[a] - o; v[a] = np.stack([q[:, 0], q[:, 1] * c + q[:, 2] * s, -q[:, 1] * s + q[:, 2] * c], 1) + o
    return L

# ---- sheet metal of the truck ----------------------------------------------------------------------------------
CREASE = .985; ARCH = .487; ARCH_Y = {F['z']: .425, R['z']: .425}
hw = keys((-2.46, .978), (-1.9, .991), (0, .993), (1.3, .993), (1.9, .991), (2.3, .974), (2.64, .945))
belt = keys((-2.46, 1.168), (1.25, 1.172), (1.9, 1.158), (2.4, 1.130), (2.64, 1.106))
crease = lambda z: CREASE - .022 * smooth(1.2, 2.6, z)
def face_z(x, y): return 2.555 + (y - .56) * .165 - .050 * (x / .95) ** 2 - .020 * smooth(.80, .95, abs(x))
def flank(z, yb, by, w):
    c = crease(z); return [(w * .970, yb + .045), (w * .998, lerp(yb, c, .40)), (w * .990, c - .040), (w * 1.006, c), (w * .984, lerp(c, by, .52)), (w * .957, by)]
def front_ring(z, s=9):
    """s = distance behind the front face, over which the corners round off."""
    q = clamp(s / .10); i = (1 - math.sqrt(max(0, 1 - (1 - q) ** 2))) * .062; w = hw(z) - i; by = belt(z) - i * .55; yb = lerp(.50, .575, smooth(1.5, 2.55, z)) + i * .5; up = smooth(1.36, 1.55, z)
    P = [(0, yb), (w * .30, yb), (w * .60, yb), (w * .84, yb), (w * .935, yb + .008)] + flank(z, yb, by, w) + [(w * .905, by + .020), (w * .60, by + .034 + .016 * up), (w * .30, by + .040 + .034 * up), (0, by + .044 + .040 * up)]
    k = 1 - smooth(.10, .55, s); return [(x, y, lerp(z, face_z(x, y) - s + (.022 if y > by - .02 else 0) * smooth(.12, 0, s), k)) for x, y in P]
def front(m):
    """Cab below the belt, bonnet and wings in one closed shell."""
    S = [0, .022, .07, .20, .42]; rings = [front_ring(z) for z in (.035, .06, .14, .60, 1.05, 1.34, 1.46, 1.80, 2.05)] + [front_ring(2.64 - s, s) for s in S[::-1]]; n = len(rings) - 1
    def cap(end, c, r, p):
        if end == 'B': return p[0], p[1], .035
        return p[0], p[1], face_z(p[0], p[1]) + (.022 if r == 6 else .018 if r == 5 else 0)
    def cre(k, j, d):
        if k == 'F': return .8 if d == 'u' and j[1] == 5 else .5 if d == 'u' and j[1] == 0 else 0
        if k == 'B': return .5 if d == 'u' and j[1] in (0, 6) else 0
        return {4: .6, 8: .82, 10: .30, 13: .25}.get(j, 0) if d == 'v' else 0
    m.shell(rings, 4, 10, lambda k, j: UNDER if k not in ('F', 'B') and j < 4 else PAINT, None, cre, cap, cuts=[(F['z'], ARCH_Y[F['z']], ARCH, .46, 1.3)]); return Coach(m)
def bed(m):
    """Box of the long bed: the sides carry the crease on to the tail lamps, the camper hides its top."""
    E = [0, .020, .06, .16, .40]
    def ring(z, s, end):
        q = clamp(s / .05); i = (1 - math.sqrt(max(0, 1 - (1 - q) ** 2))) * .032 if end else 0; w = hw(z) - i; by = belt(z) - i * .6; yb = .565 + i * .4
        return [(x, y, z) for x, y in [(0, yb), (w * .30, yb), (w * .60, yb), (w * .84, yb), (w * .935, yb + .006)] + flank(z, yb, by, w) + [(w * .925, by + .012), (w * .62, by + .012), (w * .30, by + .012), (0, by + .012)]]
    rings = [ring(-2.46 + s, s, 1) for s in E] + [ring(z, 9, 0) for z in (-1.75, -1.30, -.60)] + [ring(-.005 - s, s, 1) for s in E[::-1]]
    def cre(k, j, d): return ({4: .6, 8: .82, 10: .5, 11: .5}.get(j, 0) if d == 'v' else 0) if k not in ('F', 'B') else .4 if d == 'u' and j[1] in (0, 6) else 0
    m.shell(rings, 4, 10, lambda k, j: PAINT if k in ('F', 'B') or 4 <= j < 11 else UNDER if j < 4 else TAIL, None, cre, None, cuts=[(R['z'], ARCH_Y[R['z']], ARCH, .58, 1.3)]); return Coach(m)
G_Y = [1.10, 1.172, 1.30, 1.50, 1.655, 1.728, 1.772, 1.790]
gw = keys((1.10, .905), (1.172, .900), (1.655, .818), (1.728, .800), (1.772, .752), (1.790, .690)); gr = keys((1.10, .040), (1.172, .042), (1.655, .058), (1.728, .072), (1.772, .110), (1.790, .165)); gf = keys((1.10, 1.375), (1.172, 1.330), (1.655, .985), (1.728, .922), (1.772, .862), (1.790, .790))
def green_ring(y):
    w, zr, zf = gw(y), gr(y), gf(y); b = .150; return [(0, y, zr), (w * .45, y, zr), (w * .86, y, zr + .003), (w * .985, y, zr + .050), (w, y, lerp(zr, zf - b, .36)), (w, y, lerp(zr, zf - b, .72)), (w * .985, y, zf - b * .985), (w * .82, y, zf - b * .62), (w * .42, y, zf - b * .17), (0, y, zf)]
def cab_top(m):
    """Greenhouse: rings stacked upwards, so pillars and glass share one smooth surface."""
    S = [green_ring(y) for y in G_Y]; from_cap = S[-1]
    def cap(end, c, r, p):
        P = S[-1] if end == 'F' else S[0]; a, b = P[c], P[9 - c]; side = P[3 + r]; t = r / 3; z = lerp(lerp(a[2], b[2], t), side[2], (c / 3) ** 3); x = lerp(a[0], b[0], t); return x, (P[0][1] + (.014 * (1 - (x / .72) ** 2) if end == 'F' else 0)), z
    def lab(k, j):
        if k == 'F': return TOP
        if k == 'B' or k == 0: return DELETE
        return BODY if 3 <= j < 6 else NOSE # the back wall borrows the plain front of the atlas: the tail there carries the stripes of the house
    def cre(k, j, d):
        if k in ('F', 'B'): return 0
        return .5 if d == 'v' and j in (3, 6) and k < 5 else 0
    m.shell(S, 3, 6, lab, None, cre, cap); return Coach(m)

def prune(C, hidden):
    """After the cuts: drop faces that something else covers. hidden(centre, normal) -> bool."""
    bm = C.m.skins[C.i][0]; d = C.m.slot(DELETE); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == d or hidden and hidden(f.calc_center_median(), f.normal)], context='FACES')

# ---- camper ------------------------------------------------------------------------------------------------------
W, ZR = .985, -2.505; Y0, YF, Y1, YT = 1.205, 1.868, 2.405, 2.500; ZG = -.035; ZS = .80 # lower lip, floor over the cab, wall top, roof edge; front of the low part; where the nose begins to round
nose_z = keys((YF, 1.150), (YF + .035, 1.192), (YF + .075, 1.205), (2.345, 1.112))
def camper_ring(kind, t=0.):
    """Half outline of the camper, tail centre to nose centre. kind: low/lip/floor/chin/wall0/edge; t = angle of the roof edge."""
    w = W - .010; zr = ZR + .010; rr = .085; xf = .60; P = []
    for i in range(1): P.append(((0, zr), (0, -1), 0))
    for i in range(6 if not LIGHT[0] else 3): a = i / (5 if not LIGHT[0] else 2) * math.pi / 2; P.append(((w - rr + math.sin(a) * rr, zr + rr - math.cos(a) * rr), (math.sin(a), -math.cos(a)), 0))
    P.append(((w, ZG), (1, 0), 0)); n = 8 if not LIGHT[0] else 4
    y = {'low': Y0, 'lip': YF, 'floor': YF, 'chin': YF + .035, 'wall0': YF + .075}.get(kind); zf = nose_z(y if y and y > YF else YF) if kind in ('floor', 'chin', 'wall0') else nose_z(2.345)
    for i in range(n + 1): a = i / n * math.pi / 2; P.append(((xf + (w - xf) * math.cos(a), ZS + (zf - ZS) * math.sin(a)), (math.cos(a), math.sin(a) * .95), a / (math.pi / 2)))
    P.append(((0, zf), (0, 1), 1)); o = []
    for (x, z), (nx, nz), k in P:
        if kind in ('low', 'lip'): o.append((x, y, min(z, ZG))); continue
        if kind in ('floor', 'chin', 'wall0'): d = .012 if kind == 'floor' and k == 0 else 0; o.append((x - nx * d, y, z)); continue
        re = lerp(YT - Y1, .155, smooth(0, 1, k)); d = lerp(.070, .155, smooth(0, 1, k)) * (1 - math.cos(t)); o.append((x - nx * d, YT - re + re * math.sin(t), z - nz * d))
    return o
def camper_core(m):
    q = math.pi / 2; R_ = [camper_ring('low'), camper_ring('lip'), camper_ring('floor'), camper_ring('chin'), camper_ring('wall0')] + [camper_ring('edge', t) for t in ((0, q * .25, q * .5, q * .75, q) if not m.lod else (0, q * .5, q))]
    cream = m.slot(PAINT); F_ = []; n = len(R_[0]); full = lambda r: r + [(-x, y, z) for x, y, z in r[-2:0:-1]]
    for a, b in zip(R_, R_[1:]):
        A_, B_ = full(a), full(b); N = len(A_); F_ += [((A_[i], A_[(i + 1) % N], B_[(i + 1) % N], B_[i]), cream) for i in range(N)]
    F_ += [(full(R_[0]), cream), (full(R_[-1]), cream)]; bm = solid(F_); isup = lambda f: all(v.co.y > YT - 1e-4 for v in f.verts); ex = max(x for x, _, _ in R_[-1]); ez0, ez1 = R_[-1][0][2], R_[-1][-1][2]
    for co, no in [((x, 0, 0), (1, 0, 0)) for x in ((-.75, -.5, -.25, 0, .25, .5, .75) if not m.lod else (-.6, 0, .6))] + [((0, 0, z), (0, 0, 1)) for z in np.arange(-2.25, 1.0, .325 if not m.lod else .8)]:
        G = [f for f in bm.faces if isup(f)]; bmesh.ops.bisect_plane(bm, geom=G + list({e for f in G for e in f.edges}) + list({v for f in G for v in f.verts}), dist=1e-4, plane_co=co, plane_no=no)
    for v in {v for f in bm.faces if isup(f) for v in f.verts}:
        if all(f.normal.y > .9 and abs(f.calc_center_median().y - YT) < .06 for f in v.link_faces): d = clamp(min(ex - abs(v.co.x), v.co.z - ez0, ez1 - v.co.z) / .55); v.tag = d > .02; v.index = 0
    for v in bm.verts:
        if v.tag: d = clamp(min(ex - abs(v.co.x), v.co.z - ez0, ez1 - v.co.z) / .55); v.co.y += .048 * (1 - (1 - d) ** 2)
    bm.normal_update(); m.skins.append((bm, m.ref(bm), 'body')); return Coach(m)
WIN = dict(L=[(-1.06, 1.700, -.24, 2.130, .05), (.20, 2.035, .66, 2.285, .05)], R=[(-1.06, 1.700, -.24, 2.130, .05), (.20, 2.035, .66, 2.285, .05)], B=[], F=[(-.58, 1.975, .58, 2.310, .08)]) # openings (a0, y0, a1, y1, r)
DOOR = (-.335, .690, .335, 2.095, .055)
def camper_skin(m):
    Y = beads(Y0 + .004, Y1 - .004); up = lambda y: (-2.425, ZG - .004) if y < YF else (-2.425, ZS); up.steps = (YF,)
    for s, v in zip(m.sides(), 'LR'): siding(m, lambda a, y, d: (W - d, y, a), (1, 0, 0), Y, up, WIN[v], BODY)
    Yb = [(y, d) for y, d in beads(Y0 + .004 - 7 * .0752, Y1 - .004) if y > .66]; Yb = [(.66, 0)] + Yb; tail = lambda y: (-.690, .690) if y < Y0 else (-.905, .905); tail.steps = (Y0,)
    siding(m, lambda a, y, d: (a, y, ZR + d), (0, 0, -1), Yb, tail, [DOOR], TAIL)
# ---- work on the shells --------------------------------------------------------------------------------------------
CAMEL = [(-.37, .60), (-.31, .68), (-.21, .715), (-.13, .80), (-.06, .915), (.01, .945), (.08, .89), (.14, .77), (.21, .69), (.30, .625), (.375, .61), (.43, .66), (.475, .79), (.505, .93), (.545, 1.055), (.575, 1.015), (.635, 1.), (.72, .95), (.765, .905), (.755, .865), (.69, .862), (.62, .868), (.585, .82), (.565, .70), (.53, .57), (.46, .475), (.38, .43), (.345, .37), (.365, .24), (.395, .20), (.415, .055), (.47, 0), (.365, 0), (.365, .06), (.335, .20), (.28, .33), (.23, .36), (.205, .23), (.16, .055), (.185, 0), (.075, 0), (.10, .06), (.135, .21), (.13, .36), (.03, .375), (-.09, .385), (-.18, .40), (-.195, .30), (-.215, .20), (-.18, .055), (-.13, 0), (-.24, 0), (-.235, .06), (-.28, .20), (-.305, .28), (-.335, .20), (-.385, .055), (-.355, 0), (-.465, 0), (-.445, .06), (-.405, .21), (-.40, .36), (-.425, .44), (-.475, .33), (-.50, .34), (-.45, .49), (-.415, .56)] # (towards the nose, up)
def ray(C, c, d):
    """Surface seen from outside along direction d through the inner point c -> (point, normal)."""
    c, d = Vector(c), Vector(d).normalized(); q, n, i, _ = C.bvh.ray_cast(c + d * 4, -d); assert q is not None, (c, d); n = C.m.nearest_n(C.ref, q); return q, (n if n.dot(d) > 0 else -n)
def cutline(C, PN, w=.009, depth=.014, closed=True, c=GAP):
    """Shut line along [(point, normal), ...], free in space, so that it can run round corners."""
    if C.m.lod: return
    n = len(PN); rows = []; mi = C.m.slot(c)
    for i, (p, nn) in enumerate(PN):
        a = PN[i - 1][0] if closed or i else p; b = PN[(i + 1) % n][0] if closed or i < n - 1 else p; s = (b - a).normalized().cross(nn).normalized() * w / 2; rows.append([C.bm.verts.new(x) for x in (p + s + nn * .02, p - s + nn * .02, p - s - nn * depth, p + s - nn * depth)])
    F_ = [C.bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[(i + 1) % n][(j + 1) % 4], rows[(i + 1) % n][j])) for i in range(n if closed else n - 1) for j in range(4)] + ([] if closed else [C.bm.faces.new(rows[0]), C.bm.faces.new(rows[-1])])
    for f in F_: f.material_index = mi
def run(a, b, step): n = max(1, round(abs(b - a) / step)); return [lerp(a, b, i / n) for i in range(n + 1)]
STRIP = [(-.0145, -.004), (-.0145, .005), (-.007, .012), (.007, .012), (.0145, .005), (.0145, -.004)]
LEAN = math.atan(.165); ARGENT = mat(0xb9bcbc, .38, .7, 0, .6); TANV = mat(0xa8794a, .62, 0, 0, .2); CARPET = mat(0x4a3324, .95, 0, 0, .3); CARD = mat(0x8a6a48, .75, 0, 0, .2); IVORY = mat(0xe8dcc0, .35, 0, 0, .1)

# ---- nose and flanks of the truck -----------------------------------------------------------------------------------
def nose(m, C):
    """Full-width leaning grille with four bars, round lamps in square bezels, clamshell bonnet, cowl."""
    o = rrect(-.872, .720, .872, .990, .040, 6); C.opening('F', o, .060, BLK, GAP, step=.2); C.frame('F', o, CHROME, .034, .018, .010, .055, .2)
    bar = [(-.0125, -.050), (-.0125, -.012), (-.006, -.003), (.006, -.003), (.0125, -.012), (.0125, -.050)]; post = [(-.010, -.052), (-.010, -.014), (.010, -.014), (.010, -.052)]
    for y in (.768, .826, .884, .942): C.rail('F', [(-.602, y), (.602, y)], bar if not m.lod else bar[1:5], CHROME, tol=.003)
    for x in (-.602, 0, .602): C.rail('F', [(x, .726), (x, .984)], post, CHROME, ref=(1, 0, 0), tol=1)
    if not m.lod: [m.box(.004, .256, .014, IRON, (x, .855, face_z(x, .855) - .046), (LEAN, 0, 0), b=0) for x in np.linspace(-.567, .567, 28)]
    for s in m.sides():
        x, y = .737, .855; z = face_z(x, y); m.box(.246, .250, .012, ARGENT, (x, y, z - .030), (LEAN, 0, 0), b=.003); headlamp(m, x, y, z + .014, .092, tilt=.07, deep=.5)
        m.lathe([(.122, -.040), (.119, -.012), (.112, -.006), (.108, -.018)], ARGENT, (x, y, z), (.12, 0, 0), seg=32, axis='z'); lampbox(m, .150, .030, (.505, .797, face_z(.5, .797) - .026), AMBER, (LEAN, 0, 0), .026, None, 0)
    if not m.lod:
        for x, ch in zip((-.40, -.20, 0, .20, .40), 'DROMO'): p, n = C.on('F', x, 1.070); m.text(ch, .066, CHROME, p + n * .003, (LEAN + .04, 0, 0), t=.010)
    # clamshell bonnet: one shut line round the whole lid
    yb = lambda z: belt(z) - .078; half = [C.on('F', x, yb(2.60)) for x in run(0, .80, .16)] + [ray(C, (.870, yb(2.55), 2.535), (math.cos(a), 0, math.sin(a))) for a in np.radians((72, 54, 36, 18))] + [C.on('L', z, yb(z)) for z in run(2.49, 1.445, .16)]
    half += [C.on('L', 1.418, yb(1.42) + .010), C.on('L', 1.402, yb(1.40) + .034)] + [ray(C, (.84, 1.10, 1.398), (math.cos(a), math.sin(a), 0)) for a in np.radians((36, 58, 76))] + [C.on('T', x, 1.398 + .030 * (1 - (x / .84) ** 2)) for x in run(.80, 0, .16)]
    flip = lambda q: (Vector((-q[0].x, q[0].y, q[0].z)), Vector((-q[1].x, q[1].y, q[1].z))); cutline(C, half + [flip(q) for q in half[-2:0:-1]], .010, .016)
    for s in m.sides():
        for i in range(9 if not m.lod else 0): x = .17 + i * .058; p, n = C.on('T', x, 1.352 - .03 * (x / .7) ** 2); m.box(.044, .008, .030, GAP, p + n * .001, (.10, 0, 0), b=0); m.box(.048, .008, .007, BODY, p + n * .005 + V3(0, 0, .018), b=0)
        p, n = C.on('T', .46, 1.80)
    # bonnet ornament: a little chrome camel
    p, n = C.on('T', 0, 2.40); m.box(.020, .016, .120, CHROME, p + n * .006, (.075, 0, 0), b=.005); m.plate([(-z * .115, y * .115) for z, y in CAMEL[::1 if not m.lod else 3]], .012, CHROME, p + n * .012 + V3(0, 0, 0), (.075, -math.pi / 2, 0), b=0)
    # base plate for the machine gun
    p, n = C.on('T', -.56, 1.80); y = p.y + .010; m.plate(rrect(-.145, -.215, .145, .215, .035, 4), .030, RUBBER, (-.56, y - .012, 1.80), (math.pi / 2, 0, 0), b=0); m.plate(rrect(-.130, -.200, .130, .200, .030, 4), .014, IRON, (-.56, y + .010, 1.80), (math.pi / 2, 0, 0), b=.003); bolts(m, [(-.56 + a, y + .020, 1.80 + b) for a in (-.110, .110) for b in (-.178, .178)], .011, CHROME, 'y')
def flanks(m, C, D):
    """Crease strip, belt strip, doors, lamps, handles, wheel-arch lips. C cab, D bed."""
    for s in m.sides():
        C.rail('L', [(z, crease(z)) for z in (.050, .7, 1.25, 1.9, 2.3, 2.562)], STRIP, CHROME, tol=.002); D.rail('L', [(z, CREASE) for z in (-2.435, -1.54, -.6, -.014)], STRIP, CHROME, tol=.002)
        # wheel-arch lips
        m.bvh = C.bvh; q = ray(C, (0, .86, 2.42), (1, 0, 0)); lampbox(m, .125, .034, q[0] + q[1] * .004, AMBER, (0, math.pi / 2, 0), .016, CHROME, 0); q = ray(D, (0, .86, -2.27), (1, 0, 0)); lampbox(m, .125, .034, q[0] + q[1] * .004, TAILL, (0, math.pi / 2, 0), .016, CHROME, 0)
        # push-button handle, lock
        p, n = C.on('L', .300, 1.078)
        for dz in (-.055, .060): m.cyl(.017, .014, CHROME, p + V3(.004, 0, dz), axis='x', seg=12)
        m.tube([p + V3(.006, 0, -.058), p + V3(.032, 0, -.045), p + V3(.036, 0, 0), p + V3(.032, 0, .045), p + V3(.006, 0, .058)], .009, CHROME, seg=8, per=3); p, n = C.on('L', .300, 1.038); m.cyl(.008, .008, CHROME, p + n * .003, axis='x', seg=8)
    for v in 'LR': C.groove(v, [(1.243, 1.176), (1.243, .90), (1.243, .665), (1.205, .604), (.225, .604), (.183, .645), (.183, 1.176)], False, .009)
    m.bvh = C.bvh; m.flare(F['z'], ARCH_Y[F['z']], ARCH, BODY, w=.040, out=.018, a0=.40, a1=math.pi - .24, n=24); m.bvh = D.bvh; m.flare(R['z'], ARCH_Y[R['z']], ARCH, BODY, w=.040, out=.018, a0=.36, a1=math.pi - .36, n=24); m.bvh = C.bvh
    p, n = C.on('L', .108, .860); m.lathe([(.001, .018), (.030, .016), (.038, .006), (.040, -.004)][::-1], CHROME, p, (0, 0, -.05), seg=20, axis='x'); m.box(.012, .012, .050, CHROME, p + V3(.020, 0, 0), b=.003)
def glasshouse(m, C, CF):
    ws = rpoly([(-.795, 1.226), (.795, 1.226), (.712, 1.668), (-.712, 1.668)], [.05, .05, .09, .09], 6); C.opening('F', ws, .040, BLK, step=.16); C.frame('F', ws, RUBBER, .024, .010, .012, .032, .16); C.frame('F', ws, CHROME, .010, .014, -.012, .004, .16); C.pane('F', ws, .012, step=.2)
    dw = rpoly([(.168, 1.226), (1.092, 1.226), (.790, 1.662), (.168, 1.662)], [.03, .045, .07, .05], 5); vent = rpoly([(.812, 1.236), (1.075, 1.236), (.784, 1.652), (.744, 1.652)], [.01, .035, .03, .01], 4)
    for v in 'LR':
        C.opening(v, dw, .045, BLK, step=.3); C.frame(v, dw, CHROME, .018, .010, .008, .035, .3); C.pane(v, vent, .012, step=.4); C.rail(v, [(.806, 1.230), (.738, 1.658)], FLAT(.018, .004, -.03), CHROME, ref=(0, 0, 1), tol=1)
        C.groove(v, [(.112, 1.178), (.112, 1.650), (.150, 1.700), (.770, 1.700), (.826, 1.672), (1.158, 1.196)], False, .008, .012)
    main = rrect(.172, 1.230, .794, 1.658, .03, 3); main = rpoly([(.172, 1.230), (.798, 1.230), (.732, 1.658), (.172, 1.658)], [.02, .01, .01, .04], 3); C.pane('R', main, .020, step=.4); C.pane('L', rpoly([(.172, 1.230), (.798, 1.230), (.784, 1.318), (.172, 1.318)], .004), .020, step=.4) # his window is wound down
    for s in m.sides(): # drip rail over the door and down the pillar; bright strip where the cab top meets the body
        C.rail('L', [(.085, 1.722), (.45, 1.724), (.80, 1.722), (.862, 1.680), (1.02, 1.462), (1.176, 1.235)], [(-.006, -.008), (-.009, .010), (.002, .020), (.008, .016), (.006, -.008)], CREAM, tol=.003)
        P = []
        for a in (-88, -60, -30): q, n = ray(C, (.835, 1.200, .100), (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); P.append((V3(q.x, 1.197, q.z), (V3(math.cos(math.radians(a)), 1, math.sin(math.radians(a)))).normalized()))
        for z in run(.120, 1.150, .18): q, n = C.on('L', z, 1.200); P.append((V3(q.x, 1.197, z), V3(.7, .7, 0)))
        sweep(m, P, [(-.015, -.012), (-.015, .008), (-.004, .017), (.004, .017), (.015, .008), (.015, -.012)], CHROME, False, (0, 1, 0))
    m.bvh = C.bvh
    for a, b in ((.10, .64), (-.66, -.12)): wiper(m, a, b, 1.236, 1.66)
def cabin(m, C, CG):
    """Interior: well between the doors, bench, metal dash in body colour, ivory wheel, evil-eye bead."""
    C.opening('T', rpoly([(-.845, .100), (.845, .100), (.845, 1.10), (.60, 1.235), (-.60, 1.235), (-.845, 1.10)], .05, 3), .52, CARD, CARPET, step=.3); gz = lambda x: ray(CG, (x, 1.232, .6), (0, 0, 1))[0].z - .016
    X = np.linspace(-.80, .80, 9 if not m.lod else 5); m.grid([[(x, 1.175, 1.050) for x in X], [(x, 1.226, 1.040) for x in X], [(x, 1.240, 1.075) for x in X], [(x, 1.236, gz(x)) for x in X]], BLK, sub=0, flip=True)
    m.box(1.66, .150, .030, TURQ, (0, 1.105, 1.080), (-.10, 0, 0), b=.008); m.box(1.66, .012, .012, CHROME, (0, 1.170, 1.056), b=.003); m.box(1.60, .30, .04, BLK, (0, .92, 1.13), b=0); m.box(1.60, .012, .012, CHROME, (0, 1.040, 1.066), b=.003)
    m.cushion(1.50, .15, .50, TANV, (0, .835, .500), k=.36, sub=1); m.cushion(1.50, .50, .14, TANV, (0, 1.120, .215), (-.16, 0, 0), k=.42, sub=2); m.box(1.48, .10, .44, BLK, (0, .735, .48), b=0)
    for i, c in enumerate((0xb8321e, 0xe8dcc0, 0x1c5f78, 0xe8dcc0, 0xb8321e)): m.box(1.10, .040, .012, mat(c, .95, 0, 0, .2), (.0, 1.250 - i * .042, .288 + i * .0067), (-.16, 0, 0), b=0) # kilim over the backrest
    m.box(1.56, .62, .02, CARD, (0, 1.42, .100), b=0); m.box(1.22, .012, .50, IVORY, (0, 1.748, .43), b=0); m.box(.86, .30, .012, CHROME, (0, 1.46, .114), b=.004); m.box(.82, .26, .012, mat(0xd9862e, .9), (0, 1.46, .118), b=0)
    if m.lod: m.cushion(.42, .50, .26, mat(0x6b4a2e, .9), (.40, 1.16, .40), k=.4, sub=1); m.sph(.105, mat(0xb9815c, .6), (.40, 1.565, .42), s=(.85, 1.15, 1), seg=12); m.sph(.118, mat(0x4d463c, .95), (.40, 1.625, .43), s=(1, .62, 1.2), seg=12); m.tor(.19, .012, IVORY, (.40, 1.16, .83), (-1.05 + math.pi / 2, 0, 0), seg=20); return
    for x, q in ((.33, .050), (.47, .050), (.40, .024)): y = 1.110 if q > .03 else 1.060; m.lathe([(.001, 0), (q * .9, 0), (q, .008), (q * .92, .014)][::-1], CHROME, (x, y, 1.055), (.10, 0, 0), seg=18, axis='z'); m.lathe([(q * .88, 0), (.001, 0)][::-1], IVORY, (x, y, 1.0445), (.10, 0, 0), seg=18, axis='z')
    m.box(.22, .070, .014, BLK, (-.02, 1.105, 1.060), (-.10, 0, 0), b=.004); [m.cyl(.012, .022, CHROME, (-.02 + a, 1.105, 1.048), axis='z', seg=10) for a in (-.09, .09)]; m.box(.40, .100, .010, TURQ, (-.46, 1.105, 1.060), (-.10, 0, 0), b=.004); m.box(.06, .014, .016, CHROME, (-.46, 1.135, 1.050), b=.003)
    m.box(.22, .055, .030, CHROME, (0, 1.640, .905), (.12, 0, 0), b=.010); m.box(.20, .042, .004, mat(0xaebcc4, .03, 1, 0, .1), (0, 1.640, .888), (.12, 0, 0), b=0); m.tube([(0, 1.665, .915), (0, 1.715, .90)], .007, CHROME, seg=6)
    m.tube([(.0, 1.615, .90), (.0, 1.520, .90)], .0018, IVORY, seg=5)
    for a, q, c in ((0, .026, 0x1446b8), (.0035, .018, 0xf2f2ec), (.006, .011, 0x57b4e6), (.008, .005, 0x101014)): m.lathe([(q, -.004), (q, .003), (.001, .0045)], mat(c, .12, 0, 0, .1), (0, 1.496, .90 + a), seg=16, axis='z'); m.lathe([(q, -.004), (q, .003), (.001, .0045)], mat(c, .12, 0, 0, .1), (0, 1.496, .90 - a), (0, math.pi, 0), seg=16, axis='z')
    m.lathe([(.001, 0), (.020, 0), (.024, .010), (.015, .034), (.022, .066), (.0205, .066), (.013, .034), (.001, .010)], LENS, (-.30, 1.241, 1.130), seg=14); m.lathe([(.001, .008), (.020, .010), (.0145, .034), (.019, .056), (.001, .056)], mat(0x9c3a0c, .1), (-.30, 1.241, 1.130), seg=12) # tea glass
    elder(m, (.40, .905, .425), (0, .262, .415), .195)
def elder(m, p, wheel, wr):
    """The old man at p (hip point): flat cap, white moustache, waistcoat, both hands on the wheel (centre relative to p)."""
    SK = mat(0xc99670, .60, 0, 0, .1); HAIR = mat(0xf0ede6, .8, 0, 0, .1); SHIRT = mat(0x8fb0c4, .9, 0, 0, .1); VEST = mat(0x7a4a28, .9, 0, 0, .1); CAP = mat(0x8c7b60, .96, 0, 0, .1); TRO = mat(0x343a42, .95, 0, 0, .1); W = Vector(wheel)
    with m.at(p):
        m.cushion(.39, .47, .24, SHIRT, (0, .275, -.03), (-.13, 0, 0), k=.42, sub=1); m.cushion(.34, .17, .30, TRO, (0, .02, .05), k=.42, sub=1); [m.cushion(.165, .42, .262, VEST, (s * .118, .255, -.032), (-.13, 0, s * .05), k=.36, sub=1) for s in (-1, 1)]; m.tube([(0, .46, -.045), (0, .585, -.015)], .056, SK, seg=12); m.lathe([(.082, -.02), (.074, .008), (.064, .024), (.058, .024)], SHIRT, (0, .500, -.035), (.12, 0, 0), seg=16)
        with m.at((0, .665, .005), (.05, 0, 0)):
            m.sph(.100, SK, (0, .005, 0), s=(.80, 1.10, .96), seg=20); m.sph(.064, SK, (0, -.056, .020), s=(.94, .92, 1.0), seg=16); m.sph(.021, SK, (0, -.014, .100), s=(.85, 1.40, 1.25), seg=10); m.sph(.100, HAIR, (0, .004, -.036), s=(.80, .86, .74), seg=18)
            for s in (-1, 1): m.sph(.025, SK, (s * .083, -.008, -.002), s=(.45, 1.25, .85), seg=10); m.sph(.0085, mat(0x181210, .2), (s * .030, .012, .087), seg=8); m.tube([(s * .012, .031, .096), (s * .034, .038, .090), (s * .054, .028, .074)], [.005, .008, .005], HAIR, seg=6, per=3); m.sph(.028, SK, (s * .038, -.020, .058), s=(1, .9, .9), seg=10)
            m.tube([(-.056, -.062, .076), (-.030, -.046, .098), (0, -.040, .106), (.030, -.046, .098), (.056, -.062, .076)], [.007, .015, .012, .015, .007], HAIR, seg=8, per=3)
            with m.at((0, .058, -.002), (.12, 0, 0)): # flat cap: wide soft crown pulled down to the peak
                m.lathe([(.090, -.026), (.097, -.018), (.112, .006), (.122, .024), (.118, .040), (.095, .056), (.050, .066), (.001, .068)], CAP, (0, 0, .004), seg=24); m.sph(.010, CAP, (0, .068, .004), seg=8)
                P = [[(math.sin(a) * q * .92, -.012 - d, .012 + math.cos(a) * q) for a in np.radians(np.linspace(-58, 58, 9))] for q, d in ((.092, -.012), (.128, .000), (.158, .012), (.160, .017), (.128, .007), (.092, .004))]; patch(m, P, CAP, lambda c: c - V3(0, -.012, .110))
        for s in (-1, 1):
            h = W + V3(s * wr * .92, .045, -.012); sh, el, cu = V3(s * .168, .432, -.052), V3(s * .258, .272, .085), h - V3(s * .012, .025, .075); m.sph(.071, SHIRT, sh, s=(1, .96, 1), seg=16); m.tube([sh, sh.lerp(el, .5) + V3(s * .014, .006, 0), el, el.lerp(cu, .55), cu], [.068, .062, .054, .047, .038], SHIRT, seg=14, per=4); m.tube([cu - (cu - el).normalized() * .022, cu + (cu - el).normalized() * .004], .0415, SHIRT, seg=14); m.tube([h - V3(s * .012, .025, .080), h - V3(s * .004, .006, .020)], [.031, .029], SK, seg=8); m.sph(.040, SK, h, s=(.85, 1.1, .85), seg=10); m.tube([(s * .095, .02, .06), (s * .135, .055, .34), (s * .115, -.14, .52)], [.084, .070, .054], TRO, seg=10, per=4)
        with m.at(W, (-1.05 + math.pi / 2, 0, 0)):
            m.tor(wr, .0115, IVORY, seg=36, seg2=8); m.tor(wr * .62, .004, CHROME, (0, .004, 0), seg=28, seg2=6); m.cyl(.042, .030, IVORY, (0, .004, 0), seg=16); m.cyl(.026, .012, CHROME, (0, .022, 0), seg=14)
            for a in (0, math.pi, math.pi * 1.5): m.box(wr, .010, .022, IVORY, (math.cos(a) * wr / 2, -.002, math.sin(a) * wr / 2), (0, -a, 0), b=.003)
        m.tube([W, W + V3(0, -.17, .27)], .024, TURQ, seg=10)
def mirrors(m, C):
    """Tall towing mirrors on tube frames: he has to see past the house on his back."""
    for s in m.sides():
        a, b = C.on('L', 1.13, 1.090)[0], C.on('L', .90, 1.090)[0]; q = V3(1.205, 1.440, 1.10)
        for y in (.115, -.115): m.tube([a + V3(-.004, 0 if y < 0 else .050, 0), q + V3(-.045, y, -.012), q + V3(-.012, y, -.004)], .0095, CHROME, seg=8, per=3)
        m.tube([b, q + V3(-.012, -.115, -.006)], .0085, CHROME, seg=8); m.cyl(.020, .010, CHROME, a, axis='x', seg=10); m.cyl(.018, .010, CHROME, b, axis='x', seg=10); m.cyl(.018, .010, CHROME, a + V3(0, .050, 0), axis='x', seg=10)
        with m.at(q, (0, -.14, 0)): m.box(.150, .285, .034, CHROME, b=.016, seg=2); m.box(.134, .268, .006, BLK, (0, 0, -.017), b=.002); m.box(.126, .260, .004, mat(0xaebcc4, .03, 1, 0, .1), (0, 0, -.0205), b=0)

# ---- the house --------------------------------------------------------------------------------------------------------
GLOW = mat(0x9a6230, .9, 0, .45, 0); DRAPE = mat(0xe07a1e, .92, 0, .05, .1); FRILL = mat(0x7a3617, .92, 0, 0, .1); SIGN = mat(0xffffff, 1, 1, 0, .6, 'body', 'B')
def drapes(m, C, v, a0, y0, a1, y1, d, part=.30, n=6):
    """Two gathered curtains and a frill, d behind the wall."""
    o = C.on(v, (a0 + a1) / 2, (y0 + y1) / 2)[1]; n = n if not m.lod else 2
    def fold(a, y, i, k): p, q = C.on(v, a, y); return p - q * (d + (k if i % 2 else -k))
    for s0, s1 in ((a0, a1), (a1, a0)): patch(m, [[fold(lerp(s0, s1, part * g * i / (2 * n)), y, i, .009) for i in range(2 * n + 1)] for y, g in ((y1, 1), (lerp(y1, y0, .45), .86), (lerp(y1, y0, .62), .62), (y0, .84))], DRAPE, o)
    k = max(4, round((a1 - a0) / .026)) if not m.lod else 2; patch(m, [[fold(lerp(a0, a1, i / k), y, i, .006 if y < y1 - .01 else .003) for i in range(k + 1)] for y in (y1, y1 - .062)], FRILL, o)
def window(m, C, v, q, deep=.080):
    """Aluminium slider: two panes on their own tracks, curtains, warm light behind."""
    a0, y0, a1, y1, r = q; g = .011; am = (a0 + a1) / 2; o = rrect(a0, y0, a1, y1, r, 5); C.opening(v, o, deep, BLK, GLOW, step=.3); C.frame(v, o, ALU, .036, .027, .012, .060, .3)
    C.pane(v, rrect(a0 + g, y0 + g, am + .012, y1 - g, r * .6, 3), .002, step=.4); C.pane(v, rrect(am - .012, y0 + g, a1 - g, y1 - g, r * .6, 3), .016, step=.4); C.rail(v, [(am, y0 + g), (am, y1 - g)], FLAT(.024, .003, -.040), ALU, ref=(0, 0, 1) if v in 'LR' else (1, 0, 0), tol=1); drapes(m, C, v, a0 + .012, y0 + .012, a1 - .012, y1 - .012, .046)
def camper(m, C):
    for v in 'LR':
        for q in WIN[v]: window(m, C, v, q)
    a0, y0, a1, y1, r = WIN['F'][0]; o = rrect(a0, y0, a1, y1, r, 6); C.opening('F', o, .16, BLK, GLOW, step=.2); C.frame('F', o, RUBBER, .030, .010, .014, .050, .2); C.frame('F', o, ALU, .014, .016, -.014, .004, .2); C.pane('F', o, .010, step=.2); drapes(m, C, 'F', a0 + .014, y0 + .014, a1 - .014, y1 - .014, .060, .24, 7)
    m.box(1.10, .05, .05, mat(0x8fb7b0, .9), (0, y0 - .005, 1.06), b=.01); m.lathe([(.001, 0), (.024, 0), (.032, .050), (.034, .056), (.001, .052)], mat(0xb5562c, .8), (.27, y0 + .022, 1.065), seg=12); m.cushion(.030, .11, .030, mat(0x4d7a3c, .8), (.27, y0 + .125, 1.065), k=.45, sub=1); m.cushion(.030, .045, .018, mat(0x4d7a3c, .8), (.297, y0 + .130, 1.065), (0, 0, -.5), k=.45, sub=1) # cactus on the sill
    rr = .099; cx, cz = W - .095, ZR + .095; prof = [(cx - .050, cz - rr + .014), (cx - .050, cz - rr)] + [(cx + math.sin(a) * rr, cz - math.cos(a) * rr) for a in np.radians(np.linspace(0, 90, 7 if not m.lod else 3))] + [(cx + rr, cz + .050), (cx + rr - .014, cz + .050)]
    for s in m.sides():
        patch(m, [[(x, y, z) for x, z in prof] for y in run(Y0 - .004, Y1 + .008, .4)], ALU, lambda c: c - V3(.5, c.y, -2.)); ys = run(Y0 + .06, Y1 - .05, .165); rivets(m, [(V3(cx - .036, y, cz - rr), V3(0, 0, -1)) for y in ys] + [(V3(cx + rr, y, cz + .036), V3(1, 0, 0)) for y in ys], .0062, ALU)
        C.rail('L', [(z, Y0 + .016) for z in run(-2.40, ZG - .004, .6)], FLAT(.044, .026), ALU, tol=1); C.rail('B', [(.700, Y0 + .016), (.905, Y0 + .016)], FLAT(.044, .024), ALU, tol=1)
        C.rail('L', [(ZS, y) for y in (YF + .045, 2.15, Y1 - .01)], FLAT(.036, .021), ALU, ref=(0, 0, 1), tol=1); C.rail('L', [(ZG - .019, y) for y in (Y0 + .02, 1.55, YF + .02)], FLAT(.038, .021), ALU, ref=(0, 0, 1), tol=1)
        m.box(.032, .555, .052, ALU, (.692, .930, -2.486), b=.006); m.box(.075, .022, 2.36, RUBBER, (.925, 1.193, -1.235), b=0); m.box(.235, .062, .050, RUBBER, (.8055, 1.178, -2.420), b=.006)
        # turnbuckles that hold the house down
        for z in (-.30, -2.10) if not m.lod else (): p = C.on('L', z, 1.262)[0]; q = V3(1.012, .930, z); m.box(.018, .05, .05, STEEL, p + V3(.012, 0, 0), b=.004); m.box(.026, .05, .06, STEEL, (.996, .930, z), b=.005); m.tube([p + V3(.030, 0, 0), q], .006, CHROME, seg=6); m.tube([p.lerp(q, .36) + V3(.020, 0, 0), p.lerp(q, .66) + V3(.010, 0, 0)], .013, CHROME, seg=8)
    m.box(1.42, .034, .052, ALU, (0, .656, -2.486), b=.006); flip = lambda q: (Vector((-q[0].x, q[0].y, q[0].z)), Vector((-q[1].x, q[1].y, q[1].z)))
    def band(y, z0, back=False): h = ([C.on('B', x, y) for x in (0, .45, .86)] + [ray(C, (W - .13, y, ZR + .13), (math.cos(a), 0, math.sin(a))) for a in np.radians((-76, -60, -45, -30, -14))] if back else []) + [C.on('L', z, y) for z in run(z0, ZS - .03, .5)] + [ray(C, (.60, y, ZS), (math.cos(a), 0, math.sin(a))) for a in np.radians((10, 24, 38, 52, 66, 79))] + [C.on('F', x, y) for x in (.55, .28, 0)]; return h + [flip(q) for q in (h[-2:0:-1] if back else h[-2::-1])]
    sweep(m, band(Y1 + .004, -2.38, True), FLAT(.036, .024), ALU, True, (0, 1, 0)); sweep(m, band(YF + .034, ZG + .01), FLAT(.044, .021), ALU, False, (0, 1, 0))
    for x in (-.64, -.32, 0, .32, .64): p, n = C.on('F', x, 2.448); m.box(.090, .036, .020, CHROME, p + n * .003, (-math.asin(n.y), 0, 0), b=.006); m.box(.074, .024, .022, AMBER, p + n * .009, (-math.asin(n.y), 0, 0), b=.006)
    for z in (-1.98, -1.36, -.74, .06, .98) if not m.lod else (): C.rail('T', [(x, z) for x in (-.88, -.5, 0, .5, .88)], FLAT(.034, .008), CREAM, ref=(0, 0, 1), tol=.004)
def tail(m, C, D):
    x0, y0, x1, y1, r = DOOR; z = ZR; RZ = (0, math.pi, 0)
    m.plate(rrect(x0 + .006, y0 + .006, x1 - .006, y1 - .006, r - .006, 5), .024, TAIL, (0, 0, z + .006), b=.005); sweep(m, [(V3(x, y, z + .004), V3(0, 0, -1)) for x, y in rrect(*DOOR, 5)], [(-.012, -.02), (-.012, .008), (-.006, .016), (.018, .016), (.024, .008), (.024, -.02)] if not m.lod else [(-.012, -.02), (-.012, .014), (.024, .014), (.024, -.02)], ALU)
    # window in the door: warm light, curtain, bars
    w = rrect(-.185, 1.640, .185, 1.985, .05, 5); m.plate(w, .006, GLOW, (0, 0, z - .008), b=0); patch(m, [[(x, y, z - .0135 - (.004 if i % 2 else 0)) for i, x in enumerate(np.linspace(-.18, .18, 19 if not m.lod else 3))] for y in (1.985, 1.80)], DRAPE, (0, 0, -1)); m.plate(w, .003, GLASS, (0, 0, z - .023), b=0); sweep(m, [(V3(x, y, z - .006), V3(0, 0, -1)) for x, y in w], [(-.016, -.004), (-.016, .022), (-.010, .028), (.012, .028), (.018, .020), (.018, -.004)] if not m.lod else [(-.016, .0), (-.016, .026), (.018, .026), (.018, .0)], ALU)
    for x in (-.115, -.0383, .0383, .115): m.tube([(x, 1.615, z - .040), (x, 2.010, z - .040)], .0085, IRON, seg=6)
    for y in (1.622, 2.003): m.box(.31, .026, .012, IRON, (0, y, z - .036), b=.003)
    # armour plate with weld beads, hinges, handle
    armor(m, .560, .500, (0, 1.020, z - .020), RZ, 0x55595b, .018); m.box(.40, .012, .010, mat(0x6d6258, .5, .8), (0, .905, z - .031), b=.003); m.box(.40, .012, .010, mat(0x6d6258, .5, .8), (0, 1.135, z - .031), b=.003)
    for y in (.84, 1.46, 1.94) if not m.lod else (): m.box(.090, .046, .012, CHROME, (x0 + .020, y, z - .018), b=.003); m.cyl(.011, .070, CHROME, (x0 - .012, y, z - .020), seg=10)
    m.box(.050, .130, .014, CHROME, (.262, 1.490, z - .012), b=.005); m.tube([(.262, 1.505, z - .015), (.262, 1.508, z - .046), (.215, 1.508, z - .052), (.165, 1.505, z - .050)], .010, CHROME, seg=8, per=3); m.cyl(.009, .008, CHROME, (.262, 1.455, z - .020), axis='z', seg=8)
    # name board
    b = rrect(-.475, 2.142, .475, 2.362, .035, 4); m.plate(b, .016, SIGN, (0, 0, z - .006), b=.003); sweep(m, [(V3(x, y, z - .010), V3(0, 0, -1)) for x, y in b], [(-.006, -.004), (-.006, .008), (.010, .008), (.010, -.004)], ALU)
    for s in m.sides():
        # upright lamp clusters on the bed corners
        p = D.on('B', .845, .92)[0]
        with m.at((.845, .920, p.z), RZ):
            m.box(.168, .360, .034, CHROME, (0, 0, .006), b=.016, seg=2)
            for y, h, c in ((.122, .072, AMBER), (.006, .140, TAILL), (-.117, .078, mat(0xf0ece0, .15, 0, .25, .1))): m.box(.132, h, .034, c, (0, y, .012), b=.008); [m.box(.124, .0035, .005, but(c, E=c['E'] * .55), (0, y + h * (i / 5 - .5), .030), b=0) for i in range(1, 5) if not m.lod]
            bolts(m, [(a, b_, .024) for a in (-.075, .075) for b_ in (-.170, .170)], .006, CHROME)
        p, n = C.on('B', .80, 2.450); m.box(.090, .036, .020, CHROME, p + n * .003, (math.asin(n.y), 0, 0), b=.006); m.box(.074, .024, .022, TAILL, p + n * .009, (math.asin(n.y), 0, 0), b=.006)
        m.tube([(.36, .40, .10), (.42, .385, -.70), (.50, .375, -1.25), (.60, .345, -1.75), (.66, .400, -2.20), (.68, .405, -2.45)], .030, mat(0x8a7a68, .42, .85), seg=12, per=2); m.lathe([(.001, -.30), (.055, -.29), (.075, -.26), (.075, .26), (.055, .29), (.001, .30)], mat(0x8a7a68, .42, .85), (.405, .390, -.55), seg=18, axis='z'); a = V3(.681, .404, -2.395); Model.lathe(m, [(.0300, 0), (.0360, .004), (.0360, .285), (.0385, .300), (.0412, .318), (.0412, .324), (.0385, .328), (.0355, .324), (.0335, .300)], CHROME, a, RZ, seg=32, axis='z'); Model.lathe(m, [(.0335, .300), (.0330, .200), (.001, .200)], GAP, a, RZ, seg=24, axis='z'); m.box(.028, .10, .03, IRON, (.68, .47, -2.40), b=.004)
        m.box(.300, .370, .012, RUBBER, (.845, .370, -2.070), (.05, 0, 0), b=.003); m.box(.310, .030, .024, STEEL, (.845, .550, -2.062), b=.003)
    for x in (-.13, 0, .13): p, n = C.on('B', x, 2.450); m.box(.090, .036, .020, CHROME, p + n * .003, (math.asin(n.y), 0, 0), b=.006); m.box(.074, .024, .022, TAILL, p + n * .009, (math.asin(n.y), 0, 0), b=.006)
    plate(m, (.525, .850, z - .010), 'DUNE 71', RZ, w=.275, h=.125); m.box(.10, .022, .034, CHROME, (.525, .936, z - .022), b=.006); m.box(.08, .006, .026, mat(0xfff0d0, .3, 0, 1.2, 0), (.525, .923, z - .024), b=0)
    # pressed step bumper with rubber treads and a row of short spikes
    def pr(x):
        top = lerp(.590, .674, smooth(.300, .350, abs(x))); e = smooth(.84, 1.0, abs(x)); zf, zb = lerp(-2.690, -2.600, e ** 1.6), -2.500; return [(x, top - .004, zb), (x, top, zb - .012), (x, top, zf + .018), (x, top - .005, zf + .005), (x, top - .018, zf), (x, lerp(.508, top, .5), zf - .006), (x, .526, zf + .002), (x, .511, zf + .009), (x, .506, zf + .024), (x, .506, zb)]
    X = [0, .15, .285, .305, .325, .345, .365, .60, .80, .88, .94, .985, 1.005]; X = [-x for x in X[:0:-1]] + X; X = X if not m.lod else X[::3]; G = [pr(x) for x in X]; G = [[(x, y, -2.500) for x, y, _ in G[0]]] + G + [[(x, y, -2.500) for x, y, _ in G[-1]]]; patch(m, G, CHROME, lambda c: c - V3(c.x * .98, .585, -2.560))
    m.box(.500, .010, .110, RUBBER, (0, .594, -2.600), b=.003); [m.box(.480, .006, .008, RUBBER, (0, .601, -2.560 - i * .020), b=0) for i in range(5) if not m.lod]
    for s in m.sides():
        m.box(.480, .010, .110, RUBBER, (.630, .678, -2.600), b=.003); [m.box(.460, .006, .008, RUBBER, (.630, .685, -2.560 - i * .020), b=0) for i in range(5) if not m.lod]; m.box(.07, .07, .34, IRON, (.50, .555, -2.36), b=.008)
        pts = [(x, .592, pr(x)[5][2] + .004) for x in (.430, .550, .670, .790, .905)]; spikes(m, pts, .105, .021, STEEL, (0, 0, -1)) if not m.lod else [m.lathe([(.024, 0), (.001, .105)], STEEL, p, (0, math.pi, 0), seg=10, axis='z') for p in pts]
        # ladder
    AL = mat(0xc3c6c7, .26, .92, 0, .5)
    for x in (.545, .845): m.tube([(x, 1.262, z - .010), (x, 1.262, z - .070), (x, 1.31, z - .092), (x, 1.80, z - .092), (x, 2.40, z - .092), (x, 2.545, z - .070), (x, 2.600, z + .020), (x, 2.590, z + .120), (x, 2.525, z + .150)], .0125, AL, seg=8, per=3); m.tube([(x, 2.300, z - .004), (x, 2.300, z - .092)], .010, AL, seg=6); m.cyl(.024, .010, AL, (x, 2.300, z - .012), axis='z', seg=10); m.cyl(.024, .010, AL, (x, 1.262, z - .014), axis='z', seg=10)
    for i in range(5): y = 1.385 + i * .235; m.box(.290, .026, .032, AL, (.695, y, z - .092), b=.005); m.lod or m.box(.260, .004, .024, RUBBER, (.695, y + .014, z - .092), b=0)
def roof(m, C):
    # plinth for the turret
    m.lathe([(.001, 0), (.325, 0), (.342, -.012), (.346, -.045), (.372, -.060), (.386, -.080), (.390, -.13)][::-1], mat(0x3a3d40, .5, .7, 0, .9), (0, 2.625, .45), seg=36); bolts(m, [(math.cos(a) * .300, 2.628, .45 + math.sin(a) * .300) for a in np.arange(10) * TAU / 10], .013, CHROME, 'y'); m.tor(.350, .010, CHROME, (0, 2.598, .45), seg=36, seg2=6)
    # crank vent, half open
    VE = mat(0xe9e2d0, .5, .05, 0, .8); m.box(.420, .070, .420, ALU, (0, 2.560, -.26), b=.012); m.box(.350, .012, .350, GAP, (0, 2.597, -.26), b=0)
    with m.at((0, 2.605, -.475), (-.30, 0, 0)): m.cushion(.440, .055, .440, VE, (0, .030, .215), k=.35, sub=1); m.box(.400, .010, .400, mat(0x34332e if m.lod else 0x6a6a62, .8), (0, -.001 if m.lod else .006, .215), b=0)
    for s in m.sides(): m.tube([(.190, 2.600, -.10), (.200, 2.660, -.13)], .006, STEEL, seg=6)
    # stove chimney
    SO = mat(0x1a1817, .9, .1, 0, .3); GV = mat(0x9b9d9c, .42, .85, 0, .7)
    m.lathe([(.120, 0), (.110, .012), (.066, .055), (.060, .075), (.050, .075), (.050, .190), (.053, .194), (.053, .206), (.050, .210), (.050, .255)], GV, (.62, 2.505, -.26), seg=20); m.lathe([(.050, .255), (.052, .330), (.046, .332), (.046, .270)], SO, (.62, 2.505, -.26), seg=20); m.lathe([(.108, .372), (.110, .378), (.060, .418), (.012, .440), (.001, .442)], GV, (.62, 2.505, -.26), seg=20); m.lathe([(.001, .376), (.108, .372)], SO, (.62, 2.505, -.26), seg=20)
    for i in range(3): a = i * TAU / 3 + .4; m.box(.012, .075, .004, GV, (.62 + math.cos(a) * .050, 2.505 + .345, -.26 + math.sin(a) * .050), (0, -a, 0), b=0)
    # rack: two rails on feet, cross bars
    K = POWDER; x0, za, zb = .600, -.680, -2.330; loop = lambda y, r=.10: [(x, y, z) for x, z in rrect(-x0, zb, x0, za, r, 3)]
    m.tube(loop(2.690), .0135, K, closed=True, straight=True, seg=8); m.tube(loop(2.606), .0110, K, closed=True, straight=True, seg=8)
    for s in m.sides():
        for z in (-.86, -1.30, -1.74, -2.18): p, n = C.on('T', x0, z); m.tube([(x0, p.y, z), (x0, 2.690, z)], .010, K, seg=6); m.cyl(.026, .010, K, (x0, p.y + .004, z), seg=10)
        for z in (za, zb): m.tube([(.22, 2.606, z), (.22, 2.690, z)], .009, K, seg=6)
    for z in (-.86, -1.08, -1.30, -1.52, -1.74, -1.96, -2.18): m.box(1.195, .014, .030, K, (0, 2.606, z), b=.003)

# ---- pieces that can be shot off (the last one made goes first) ---------------------------------------------------------
def few(m, seq, k=2): return seq if not m.lod else seq[::k]
def step(m):
    L = lambda q: but(q, layer='part:step'); AL = L(mat(0xb4b7b8, .32, .9, 0, .7))
    m.box(.480, .024, .190, AL, (0, .405, -2.800), b=.006); m.box(.480, .050, .014, AL, (0, .395, -2.893), b=.004); [m.box(.440, .006, .014, L(RUBBER), (0, .420, -2.735 - i * .030), b=0) for i in range(5) if not m.lod]; m.box(.440, .006, .140, L(mat(0x4c4a47, .7, .2)), (0, .420, -2.795), b=0) if m.lod else None
    for s in m.sides(): m.tube([(.225, .530, -2.640), (.225, .500, -2.705), (.225, .412, -2.730)], .012, L(STEEL), seg=8, per=3); m.tube([(.246, .585, -2.700), (.246, .418, -2.880)], .006, L(CHROME), seg=6); m.cyl(.018, .016, L(CHROME), (.244, .418, -2.878), axis='x', seg=10); m.cyl(.018, .016, L(CHROME), (.244, .580, -2.697), axis='x', seg=10)
def bull(m):
    """Chrome bumper, welded tube guard, winch, wire mesh in front of the lamps."""
    L = lambda q: but(q, layer='part:bumper'); CH, K, ST, IR = L(CHROME), L(POWDER), L(STEEL), L(IRON)
    path = [(0, 2.742), (.30, 2.740), (.60, 2.728), (.80, 2.700), (.92, 2.655), (.985, 2.585), (1.012, 2.490), (1.018, 2.400)]; path = [(-x, z) for x, z in path[:0:-1]] + path; path = path if not m.lod else path[::2]; prof = [(-.045, .664), (-.014, .668), (.004, .660), (.014, .640), (.020, .600), (.014, .555), (.002, .528), (-.016, .512), (-.045, .508)]; P = []
    for i, (x, z) in enumerate(path): a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = V3(b[1] - a[1], a[0] - b[0]).normalized() * -1; P.append([(x + d.x * o, y, z + d.y * o) for o, y in (prof if not m.lod else prof[1::2])])
    patch(m, P, CH, lambda c: V3(c.x * .6, 0, c.z - 1.6))
    pipe(m, bent([(-.365, .540, 2.775), (-.365, 1.036, 2.802), (.365, 1.036, 2.802), (.365, .540, 2.775)], .105), .0235, K)
    for s in m.sides():
        m.box(.07, .11, .26, IR, (.40, .585, 2.590), b=.008); m.sph(.080, CH, (1.004, .588, 2.400), s=(.18, .95, .3), seg=12); [m.sph(.016, CH, (bx_, .600, bz), s=(1, 1, .55), seg=10) for bx_, bz in ((.52, 2.752), (.80, 2.720)) if not m.lod]
        # guard: centre hoop, side hoop round the lamp, mesh
        pipe(m, bent([(.365, .925, 2.796), (.585, 1.002, 2.798), (.952, 1.002, 2.742), (.930, .590, 2.688)], [.26, .125]), .0200, K)
        with m.at((.934, .606, 2.670), (0, .585, 0)): m.box(.104, .070, .012, K, b=.003); bolts(m, [(a, b, .009) for a in (-.039, .039) for b in (-.020, .020)], .008, ST)
        m.box(.075, .110, .014, K, (.365, .590, 2.770), b=.004); bolts(m, [(.365 + a, .590 + b, 2.779) for a in (-.024, .024) for b in (-.038, .038)], .009, ST)
        q = rrect(.625, .722, .850, .972, .038, 5); pipe(m, [(x, y, 2.752 + (y - .85) * .06) for x, y in q], .0095, K, 12, closed=True)
        for x, y in ((.737, .982), (.862, .850)): pipe(m, [(x, y - (.012 if y > .9 else 0), 2.756), (x + (.075 if y < .9 else 0), y + (.028 if y > .9 else 0), 2.735 if y < .9 else 2.783)], .008, K, 10)
        pipe(m, [(.625, .800, 2.750), (.500, .790, 2.770), (.365, .785, 2.788)], .009, K, 10)
        if not m.lod:
            for i in range(1, 8): x = .625 + i * .0281; e = .010 if 1 < i < 7 else .018; m.tube([(x, .722 + e - .008, 2.747 + (.0022 if i % 2 else -.0022)), (x, .972 - e + .008, 2.760 + (.0022 if i % 2 else -.0022))], .0026, ST, seg=5)
            for i in range(1, 9): y = .722 + i * .028; m.tube([(.625, y, 2.752 + (y - .85) * .06), (.850, y, 2.752 + (y - .85) * .06)], .0026, ST, seg=5)
            for x, y, z in ((.365, .955, 2.798), (.365, .785, 2.788)): m.tor(.025, .005, IR, (x, y, z), seg=12, seg2=5)
        else: [m.tube([(.625 + i * .056, .735, 2.750), (.625 + i * .056, .975, 2.758)], .003, ST, seg=5) for i in (1, 2, 3)]; m.tube([(.63, .854, 2.752), (.845, .854, 2.752)], .003, ST, seg=5)
    # winch on its tray, cable through the fairlead, red hook
    m.box(.66, .016, .115, IR, (0, .676, 2.700), b=.004); Model.lathe(m, [(.001, -.125), (.062, -.125), (.062, -.115)] + ([(.040 + (.004 if i % 2 else 0), -.108 + i * .012) for i in range(19)] if not m.lod else [(.042, -.108), (.042, .108)]) + [(.062, .115), (.062, .125), (.001, .125)], L(mat(0x9a9288, .45, .8)), (0, .742, 2.700), seg=28 if not m.lod else 16, axis='x')
    for s in m.sides(): m.cyl(.054, .150, L(mat(0x34373a, .45, .5)), (.202, .742, 2.700), axis='x', seg=28); m.cyl(.040, .020, ST, (.285, .742, 2.700), axis='x', seg=22); m.box(.020, .10, .10, IR, (.128, .725, 2.700), b=.004)
    m.box(.250, .085, .022, IR, (0, .606, 2.768), b=.006); m.cyl(.012, .170, ST, (0, .626, 2.784), axis='x', seg=10); m.cyl(.012, .170, ST, (0, .586, 2.784), axis='x', seg=10); [m.cyl(.011, .070, ST, (a, .606, 2.788), seg=10) for a in (-.092, .092)]; m.tube([(0, .700, 2.735), (0, .640, 2.775), (0, .606, 2.800)], .006, ST, seg=6, per=3)
    RH = L(mat(0xc6271a, .4, .2)); Model.tube(m, [(0, .606, 2.795), (0, .590, 2.812), (0, .560, 2.822), (0, .528, 2.815), (0, .515, 2.790), (0, .530, 2.770), (0, .552, 2.768)], [.010, .011, .012, .013, .012, .010, .006], RH, 10, 4)
def load(m):
    """Rolled striped awning, kilim, two folding chairs."""
    L = lambda q: but(q, layer='part:rack'); ST = L(mat(0x2a211a, .8, .1)); y0 = 2.614; r = .088; x, y = -.420, y0 + r; a, b = -.560, -2.450; n = 13
    for i in range(n):
        z0, z1 = lerp(a, b, i / n), lerp(a, b, (i + 1) / n); m.lathe([(r * .985, 0), (r, (z0 - z1) * .3), (r, (z0 - z1) * .7), (r * .985, z0 - z1)], L(mat(0xe2621c if i % 2 == 0 else 0xf0e4ca, .9, 0, 0, .7)), (x, y, z1), seg=20, axis='z')
    for z, s in ((a, 1), (b, -1)):
        m.lathe([(.001, 0), (r * .985, 0)] if s < 0 else [(r * .985, 0), (.001, 0)], L(mat(0xe2621c, .9, 0, 0, .7)), (x, y, z), seg=20, axis='z')
        if not m.lod: m.tube([(x + math.cos(t) * r * (.95 - t / 22), y + math.sin(t) * r * (.95 - t / 22), z + s * .002) for t in np.arange(0, 19, .5)], .0035, L(mat(0x7a3617, .9)), seg=5, straight=True)
    m.tube([(x, y, a + .035), (x, y, b - .035)], .014, L(ALU), seg=8)
    KI = [0x9c1f1a, 0x9c1f1a, 0x1c4a6e, 0xe8dcc0, 0x9c1f1a, 0xd9862e, 0x9c1f1a, 0x1c4a6e, 0x9c1f1a, 0xe8dcc0, 0x9c1f1a, 0x9c1f1a]; q = .068
    for i, c in enumerate(KI): z0, z1 = lerp(-.80, -2.22, i / len(KI)), lerp(-.80, -2.22, (i + 1) / len(KI)); m.lathe([(q, 0), (q, z0 - z1)], L(mat(c, .95, 0, 0, .7)), (x + r + q - .004, y0 + q, z1), seg=16, axis='z')
    for z, s in ((-.80, 1), (-2.22, -1)): m.lathe([(.001, 0), (q, 0)] if s < 0 else [(q, 0), (.001, 0)], L(mat(0x7a1814, .95)), (x + r + q - .004, y0 + q, z), seg=16, axis='z')
    for z in few(m, (-.98, -1.50, -2.05)): m.tube([(x - r - .006, y0, z), (x - r - .004, y + .02, z), (x - r * .6, y + r * .84, z), (x, y + r + .003, z), (x + r * .72, y + r * .74, z), (x + r + q - .004, y0 + q * 2 + .004, z), (x + r + q * 1.75, y0 + q * 1.68, z), (x + r + q * 2 + .002, y0 + q, z), (x + r + q * 2, y0, z)], .010, ST, seg=6, per=3, squash=(.35, 1.4))
    # chairs lie flat on top of each other
    for k, (c, c2, dx, dz, t) in enumerate(((0x1791a3, 0xf0e4ca, 0, 0, .02), (0xe2621c, 0xf0e4ca, .012, .055, -.05))):
        with m.at((.250 + dx, y0 + .024 + k * .062, -1.42 + dz), (0, t, 0)):
            FR = L(mat(0xc8cacb, .25, .95, 0, .5)); m.tube([(px, 0, pz) for px, pz in rrect(-.235, -.46, .235, .46, .06, 3)], .0115, FR, closed=True, straight=True, seg=8); m.tube([(px, .026, pz) for px, pz in rrect(-.215, -.30, .215, .52, .05, 3)], .0100, FR, closed=True, straight=True, seg=8)
            for i in range(7): xa = -.205 + i * .0586; patch(m, [[(xa, .034, pz), (xa + .0586, .034, pz)] for pz in few(m, (-.27, .02, .06, .49), 3)], L(mat(c if i % 2 == 0 else c2, .9, 0, 0, .7)), (0, 1, 0))
            for s in (-1, 1): m.box(.038, .018, .300, L(mat(0x8a5a32, .6)), (s * .240, .030, .10), b=.005)
    for z in few(m, (-1.15, -1.72)): m.tube([(-.02, y0, z), (.0, y0 + .10, z), (.10, y0 + .128, z), (.40, y0 + .128, z), (.51, y0 + .095, z), (.53, y0, z)], .009, ST, seg=6, per=3, squash=(.35, 1.4))
def gas(m):
    """Two red bottles in a rack on the tail."""
    L = lambda q: but(q, layer='part:gas'); RD, K, BR = L(mat(0xc42a18, .34, .12, 0, .8)), L(POWDER), L(BRASS); zc = ZR - .170; y = 1.236; r = .132
    m.box(.590, .020, .300, K, (-.665, y - .010, zc), b=.005); m.box(.590, .060, .012, K, (-.665, y + .020, zc - .148), b=.004); m.box(.590, .050, .012, K, (-.665, y + .010, ZR - .010), b=.003); m.box(.590, .050, .012, K, (-.665, y + .330, ZR - .010), b=.003)
    for x in (-.955, -.375): m.box(.012, .060, .300, K, (x, y + .020, zc), b=.003); m.box(.030, .420, .014, K, (x, y + .160, ZR - .012), b=.003)
    for x in (-.420, -.645): m.tube([(x, y - .016, zc - .130), (x, y - .190, ZR - .008)], .011, K, seg=6)
    for x in (-.523, -.807):
        m.lathe([(.098, .0), (.104, .004), (.104, .030), (.118, .036), (.130, .062), (r, .090), (r, .200), (r + .0025, .204), (r + .0025, .212), (r, .216), (r, .330), (.128, .368), (.106, .402), (.066, .424), (.030, .430), (.001, .430)], RD, (x, y, zc), seg=26); m.lathe([(.082, .398), (.084, .410), (.084, .505), (.080, .512), (.077, .505), (.077, .410)], RD, (x, y, zc), seg=24, arc=TAU * .80, a0=-math.pi * .30); m.cyl(.018, .060, BR, (x, y + .455, zc), seg=10); m.lod or m.cyl(.011, .050, BR, (x, y + .462, zc + .022), axis='z', seg=8); m.lathe([(.001, 0), (.030, 0), (.033, .007), (.030, .014), (.001, .014)], L(mat(0x23262a, .5)), (x, y + .486, zc), seg=12)
        for i, ch in enumerate('GAS'):
            with m.at((x, y + .272, zc), (0, math.pi - (1 - i) * .50, 0)): m.text(ch, .082, L(mat(0xf4ecd8, .5, 0, 0, .6)), (0, 0, r + .0005), t=.003)
        m.lod or m.tube([(x, y + .462, zc + .045), (x + .01, y + .505, zc + .090), (lerp(x, -.665, .6), y + .560, ZR - .060), (-.665, y + .570, ZR - .030)], .0085, L(mat(0xd9862e, .7)), seg=6, per=4)
    m.lathe([(.001, 0), (.030, 0), (.034, .010), (.026, .026), (.001, .028)], BR, (-.665, y + .570, ZR - .008), (math.pi, 0, 0), seg=14, axis='z'); m.box(.05, .05, .012, K, (-.665, y + .570, ZR - .006), b=.003)
    s = r + .006; m.tube([(-.955, y + .262 - .110, ZR - .016), (-.945, y + .152, zc - .02), (-.905, y + .152, zc - s * .72), (-.807, y + .152, zc - s), (-.665, y + .152, zc - s - .002), (-.523, y + .152, zc - s), (-.425, y + .152, zc - s * .72), (-.385, y + .152, zc - .02), (-.375, y + .152, ZR - .016)], .011, L(STEEL), seg=6, per=4, squash=(1.4, .35)); m.box(.05, .04, .016, L(STEEL), (-.665, y + .152, zc - s - .006), b=.004)
def chassis(m):
    m.box(1.86, .66, .036, RUBBER, (0, .885, .015), b=0); m.box(1.62, .52, .050, RUBBER, (0, 1.440, .000), b=0) # rubber boots: no daylight between cab, bed and house
    underbody(m, F, R, .430, .96, -2.36, 2.36)
    for s in m.sides() if not m.lod else ():
        for i, (l, t) in enumerate(((1.10, 0), (.84, .016), (.56, .032))): m.tube([(.62, .430 - t - .075 * (1 - (k / l) ** 2), R['z'] + k * .55) for k in np.linspace(-l, l, 7)], .010, IRON, seg=6, per=2, squash=(.7, 2.6)) # leaf springs
        m.tube([(.70, .40, R['z'] + .06), (.66, .62, R['z'] + .30)], .022, mat(0xe0a52c, .4, .2), seg=8); m.tube([(.62, .38, F['z'] - .05), (.60, .70, F['z'] - .10)], .024, mat(0xe0a52c, .4, .2), seg=8)
        for z in (.36, 1.04): m.box(.30, .03, .05, IRON, (.77, .485, z), b=.004)
        m.box(.095, .006, .92, RUBBER, (.905, .550, .70), b=0)
    for s in m.sides(): m.box(.09, .085, 1.02, BLK, (.905, .505, .70), b=.012) # sill step

# ---- wheels -------------------------------------------------------------------------------------------------------
def wheels(m, n):
    with relayer(m, n): at_wheel(m, F['r'], F['w'])
def at_wheel(m, r, w):
    """All-terrain tyre on a cream eight-spoke steel wheel with a chrome cap. Axle on x, outer face +x."""
    h = w / 2; ir = .218; g = r - .013; L = m.lod; WH = mat(0xeadfc4, .36, .08, 0, .7); hub = h * .62
    half = [(ir - .004, .62), (ir + .008, .84), (ir + .032, .945), (.300, 1.00), (.352, .985), (.380, .930), (g - .002, .80), (g, .40)] if not L else [(ir, .80), (.30, 1.0), (.375, .95), (r - .004, .78)]
    m.lathe([(a, -b * h) for a, b in half] + ([(g, 0)] if not L else []) + [(a, b * h) for a, b in half[::-1]], RUBBER, seg=44 if not L else 40, axis='x')
    if not L:
        bm = bmesh.new(); N = 25
        def block(P, Q): # P outline on the tyre, Q outline at the top; sides and top only
            a, b = [bm.verts.new(p) for p in P], [bm.verts.new(p) for p in Q]; F_ = [bm.faces.new(b)] + [bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for i in range(4)]; c = sum((v.co for v in a + b), Vector()) / 8
            for f in F_:
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip()
        at = lambda x, q, a: (x * h, math.cos(a) * q, math.sin(a) * q)
        for i in range(N):
            for s in (-1, 1):
                a = (i + (.25 if s > 0 else -.25)) / N * TAU; d = TAU / N
                q = [(.04, -.36), (.40, -.24), (.40, .30), (.04, .18)]; block([at(s * x, g - .001, a + t * d) for x, t in q], [at(s * lerp(x, .22, .08), r, a + t * d * .90) for x, t in q])
                a += d * .42; q = [(.47, -.33), (.90, -.27), (.90, .27), (.47, .33)]; block([at(s * x, g - .001 if x < .8 else .378, a + t * d) for x, t in q], [at(s * lerp(x, .7, .06), r - .001 if x < .8 else r - .008, a + t * d * .90) for x, t in q])
                block([at(s * x, q0, a + t * d) for x, q0, t in ((.90, .386, -.27), (.955, .345, -.20), (.955, .345, .20), (.90, .386, .27))], [at(s * x, q0, a + t * d) for x, q0, t in ((.955, .391, -.25), (1.03, .350, -.18), (1.03, .350, .18), (.955, .391, .25))])
        m.add(bm, RUBBER)
        for k in (0, math.pi):
            for i, ch in enumerate(TYRE):
                with m.at(r=(k - (i - 3.5) * .185, 0, 0)): m.text(ch, .056, mat(0xe6dfcf, .7, 0, 0, .5), (h * 1.004, .282, 0), (0, math.pi / 2, 0), t=.008)
    Model.lathe(m, [(ir - .020, -h * .82), (ir + .006, -h * .86), (ir - .022, -h * .60), (ir - .028, h * .30), (ir - .012, h * .62), (ir - .002, h * .80), (ir + .010, h * .885), (ir + .004, h * .935), (ir - .008, h * .90), (ir - .018, h * .66), (ir - .036, h * .30), (ir - .036, -h * .55)], WH, seg=52 if not L else 36, axis='x')
    m.lathe([(.001, -h * .10), (ir - .034, -h * .10)][::-1], GAP, seg=24, axis='x'); m.lathe([(.001, -h * .60), (.10, -h * .60), (.12, -h * .40), (ir - .034, -h * .34)], IRON, seg=18, axis='x')
    if not L: m.lathe([(.150, -h * .08), (.150, h * .10), (.140, h * .14), (.001, h * .14)], mat(0x5a4c40, .7, .5), seg=18, axis='x') # brake drum
    m.lathe([(.120, hub - .034), (.120, hub - .010), (.110, hub), (.058, hub + .006), (.001, hub + .006)], WH, seg=32, axis='x')
    for i in range(8): # stamped spokes with a raised rib and folded edges
        with m.at(r=(i / 8 * TAU, 0, 0)):
            P = [[(x - e, y, z * ww) for z, e in ((-1, .030), (-.94, .004), (-.42, 0), (-.30, -.007), (.30, -.007), (.42, 0), (.94, .004), (1, .030))] for y, ww, x in ((.095, .030, hub - .003), (.140, .034, hub - .010), (ir - .038, .058, hub - .026))]; P = P if not L else [[P[k][1], P[k][6]] for k in (0, 2)]; patch(m, P, WH, (1, 0, 0))
    m.lathe([(ir - .030, hub - .050), (ir - .032, hub - .034), (ir - .038, hub - .027), (ir - .050, hub - .023), (ir - .052, hub - .040)][::-1], WH, seg=36, axis='x')
    m.lathe([(.070, hub), (.070, hub + .010), (.064, hub + .024), (.048, hub + .036), (.024, hub + .042), (.001, hub + .043)], CHROME, seg=26, axis='x')
    if not L:
        for i in range(6):
            with m.at(r=((i + .5) / 6 * TAU, 0, 0)): m.cyl(.0095, .022, CHROME, (hub + .010, .090, 0), axis='x', seg=6)

def make(lod):
    m = Lite('camel', A, lod); LIGHT[0] = lod; CF = front(m); CB = bed(m); CG = cab_top(m); CC = camper_core(m); camper_skin(m)
    nose(m, CF); flanks(m, CF, CB); glasshouse(m, CG, CF); cabin(m, CF, CG); mirrors(m, CF); camper(m, CC); tail(m, CC, CB); roof(m, CC); chassis(m)
    step(m); bull(m); load(m); gas(m)
    for c in (CF, CB, CG, CC): c.apply()
    prune(CG, None); prune(CB, lambda c, n: n.y > .9 and abs(c.x) < .84 and c.y > 1.1 or abs(c.x) < .66 and c.z < -2.40 and n.z < -.9 and c.y > .70 or c.z > -.02 and abs(c.x) < .85); prune(CF, lambda c, n: c.z < .045 and abs(c.x) < .85 and n.z < -.9)
    prune(CC, lambda c, n: abs(n.x) > .99 and abs(c.x) > W - .02 and Y0 + .03 < c.y < Y1 - .02 and c.z < ZS - .03 or n.z < -.99 and c.z < ZR + .02 and abs(c.x) < .90 and Y0 + .03 < c.y < Y1 - .02)
    i = CC.i; m.skins[i] = (m.skins[i][0], None, 'body')
    return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
