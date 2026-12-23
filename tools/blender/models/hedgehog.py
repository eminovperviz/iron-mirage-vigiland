"""Hedgehog: a chopped-tail American sub-compact of the seventies. Its driver is a tailor, its roof is a pincushion."""
from parts import *
from hornet import Lite, Coach, LIGHT, pod, rivets, sweep, rpoly, rrect, dens, FLAT
from air import letters, RACING, STENCIL, SAIRA
A = dict(z0=-2.02, z1=2.12, y1=1.42, w=1.0)
F = dict(x=.765, z=1.175, r=.33, w=.25); R = dict(x=.745, z=-1.275, r=.37, w=.33)
VIEWS = [((3.3, 1.45, 4.4), (0, .62, .1), 40), ((-3.4, 1.8, -4.2), (0, .62, -.1), 40), ((6.6, .8, .05), (0, .66, .05), 42), ((1.2, .95, 4.4), (.05, .56, 1.5), 36)]
AF, AR = (F['z'], F['r'] + .02, .400), (R['z'], R['r'] + .015, .440)   # wheel arches: z, y, radius
ZB, ZF = -1.90, 2.02
PLUM = mat(0x5f1e6a, .28, .35, 0, .7); WHITE = mat(0xf3ecdc, .35, 0, 0, .6); MINT = mat(0x86d9bd, .35, .05, 0, .6); SATIN = mat(0x131315, .48, .25, 0, .8); ARGENT = mat(0xa9adb0, .34, .8, 0, .5)
# ---- lines of the body, all over z -----------------------------------------------------------------------------
hw = keys((-1.90, .795), (-1.78, .824), (-1.55, .848), (-1.275, .862), (-.85, .852), (-.2, .848), (.5, .850), (1.175, .852), (1.6, .842), (1.86, .826), (2.02, .806))
belt = keys((-1.90, .886), (-1.79, .902), (-1.55, .934), (-1.25, .948), (-.90, .932), (-.45, .904), (.1, .893), (.66, .892), (1.2, .884), (1.6, .864), (1.88, .838), (2.02, .824))
line = keys((-1.90, .800), (-1.6, .838), (-1.275, .858), (-.95, .844), (-.55, .813), (0, .800), (.7, .800), (1.175, .803), (1.6, .790), (2.02, .760))
bot = keys((-1.90, .37), (-1.72, .31), (-1.3, .250), (-.8, .230), (0, .218), (.8, .212), (1.55, .235), (1.86, .290), (2.02, .335))
roof = keys((-1.90, .886), (-1.845, .894), (-1.79, .912), (-1.72, .972), (-1.46, 1.215), (-1.38, 1.268), (-1.28, 1.300), (-1.0, 1.331), (-.55, 1.352), (-.15, 1.350), (.06, 1.326), (.16, 1.296), (.24, 1.244), (.56, .990), (.64, .936), (.70, .920))
rail = keys((-1.79, .715), (-1.40, .640), (-1.0, .650), (-.3, .655), (.15, .640), (.40, .700), (.70, .778))
bow = keys((-1.90, -.030), (-1.79, -.055), (-1.40, -.050), (-.95, 0), (-.10, 0), (.16, .055), (.45, .095), (.66, .112), (.86, .085), (1.25, 0))   # plan curve of screen, hatch and cowl
def zf(x, y): return ZF + .018 * smooth(.58, .80, y) - .060 * smooth(.56, .30, y) - .075 * (abs(x) / .80) ** 2.6
def zr(x, y): return ZB + .050 * smooth(.56, .36, y) + .030 * (abs(x) / .80) ** 2.6
def rnd(s, r): q = clamp(s / r); return (1 - math.sqrt(max(0, 1 - (1 - q) ** 2))) * r
def ring(z, s=9., end=0):
    w, yb, by, c = hw(z), bot(z), belt(z), line(z); w -= rnd(s, .036); dt = rnd(s, .022 if end < 0 else .030); yb += rnd(s, .03)
    P = [(0, yb), (w * .27, yb), (w * .50, yb), (w * .69, yb), (w * .84, yb + .004), (w * .935, yb + .016), (w * .974, yb + .062), (w * .994, lerp(yb, c, .42)), (w, lerp(yb, c, .74)), (w, c - .026), (w * .994, c + .004), (w * .948, by - .012 - dt * .8), (w * .912, by - dt)]
    h = roof(z)
    if -1.80 < z < .69:
        x = rail(z); g = smooth(by + .01, by + .24, h); a = (x + .006, lerp(by + .010, h - .066, g)); b = P[-1]
        P += [(lerp(b[0], a[0], .5) + .012 * g, lerp(b[1], a[1], .5)), a, (x - .050, lerp(by + .014, h - .020, g)), (x * .52, h - .002 * g), (0, h)]
    elif z > 0:
        u = smooth(.70, 1.0, z) * smooth(2.02, 1.80, z); P += [(w * .80, by + .012 - dt), (w * .635, by + .008 - dt), (w * .43, by + .012 + .018 * u - dt), (w * .21, by + .018 + .020 * u - dt), (0, by + .020 + .021 * u - dt)]
    else: P += [(w * .895, by + .004 - dt), (w * .860, by + .006 - dt), (w * .800, by + .007 - dt), (w * .43, by + .008 - dt), (0, by + .008 - dt)]
    f = zf if end > 0 else zr
    return [(x, y, (f(x, y) - end * s) if end else z + (bow(z) * (1 - (x / .80) ** 2) if i > 12 else 0)) for i, (x, y) in enumerate(P)]
FL = mat(0x0d0e0f, .9, 0, 0, 1)
class Hog(Lite):
    hook = None
    def sub(s, bm, n, thick=0):
        Model.sub(bm, n, thick)
        if s.hook: s.hook(bm); s.hook = None
def hips(bm):
    """Broad, low swelling of the flanks around the wheels; the sharp part of the flares is a separate pressing."""
    for v in bm.verts:
        x, y, z = v.co
        if abs(x) < .5: continue
        o = 0
        for (a, b, r), out, reach in ((AF, .020, .26), (AR, .026, .28)): d = math.hypot(z - a, y - b); o = max(o, out * smooth(r + reach, r + .02, d))
        v.co.x += math.copysign(o * smooth(.50, .74, abs(x)), x)
def shell(m):
    E0 = [0, .010, .034]; E1 = [0, .014, .050, .13]
    rings = [ring(ZB + s, s, -1) for s in E0] + [ring(z) for z in (-1.80 + .006, -1.72, -1.60, -1.47, -1.38, -1.28, -1.09, -.86, -.56, -.22, .04, .16, .25, .40, .56, .66, .76, .92, 1.14, 1.38, 1.64)] + [ring(ZF - s, s, 1) for s in E1[::-1]]
    n = len(rings) - 1
    def label(k, j):
        if k not in ('F', 'B') and j < 5: return FL
        return but(PAINT, region='S') if k not in ('F', 'B') and j == 13 else PAINT
    def crease(k, j, d):
        if k in ('F', 'B'): return (.45 if j[1] == 7 else 0) if d == 'u' else .35 if j[0] == 5 else 0
        if d == 'v': return {5: .6, 10: .75, 12: .6, 14: .35, 15: .15}.get(j, 0)
        return .45 if k == 0 else .35 if k == n else 0
    def cap(end, c, r, p): x, y, z = p; return x, y, (zf if end == 'F' else zr)(x, y)
    m.hook = hips
    m.shell(rings, 5, 12, label, None, crease, cap, cuts=[(AF[0], AF[1], AF[2], .46, 1.3), (AR[0], AR[1], AR[2], .53, 1.3)])
    return Coach(m)
def pane(m, C, v, pts, inset=.012, step=.08):
    """Glass that keeps the normals of the coachwork, so the sky glides over it without kinks."""
    P = dens(pts, step); c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); bm = bmesh.new(); mi = m.slot(GLASS); rows = []
    for f in ((1, .82, .62, .40, .18) if not m.lod else (1, .6, .28)): rows.append([bm.verts.new(p - n * inset) for p, n in (C.on(v, lerp(c[0], q[0], f), lerp(c[1], q[1], f)) for q in P)])
    p, n = C.on(v, *c); o = bm.verts.new(p - n * inset); N = len(P); F = []
    for a, b in zip(rows, rows[1:]): F += [bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i])) for i in range(N)]
    F += [bm.faces.new((rows[-1][i], rows[-1][(i + 1) % N], o)) for i in range(N)]
    bm.normal_update()
    if F[0].normal.dot(n) < 0: bmesh.ops.reverse_faces(bm, faces=F)
    for f in F: f.material_index = mi; f.smooth = True
    m.skins.append((bm, C.ref, 'glass'))
UNDER = mat(0x1b1720, .92)
def flare(m, C, t, w, out, a0, a1, n):
    """Pressed wheel-arch flare: grows out of the flank without an edge (it starts with the normals of the flank), ends in a rolled lip."""
    z0, y0, R0 = t; P = []; Q = []; F0 = []; n = n // 4 if m.lod else n; last = None
    T = [0, .10, .20, .32, .45, .58, .71, .83, .94] if not m.lod else [0, .45, .94]
    for i in range(n + 1):
        a = lerp(a0, a1, i / n); s, c = math.sin(a), math.cos(a); row = []; fl = []; k = smooth(a0, a0 + .30, a) * smooth(a1, a1 - .30, a) * .45 + .55
        def X(d):
            nonlocal last
            d = max(d, R0 + .012); zz = z0 + c * d; q, _ = m.hit((3, max(y0 + s * d, bot(zz) + .035), zz), (-1, 0, 0)); last = q.x if q else last; return last
        for u in T: d = R0 + w * (1 - u); row.append(Vector((X(d) + out * k * u ** 2.1, y0 + s * d, z0 + c * d))); fl.append(m.nearest_n(C.ref, Vector((X(d), max(y0 + s * d, bot(z0 + c * d) + .035), z0 + c * d))))
        e = X(R0) + out * k * .94 ** 2.1; Q.append([row[-1], (e + .004, y0 + s * (R0 - .002), z0 + c * (R0 - .002)), (e + .001, y0 + s * (R0 - .009), z0 + c * (R0 - .009)), (e - .010, y0 + s * (R0 - .010), z0 + c * (R0 - .010)), (X(R0) - .030, y0 + s * (R0 - .006), z0 + c * (R0 - .006))][::1 if not m.lod else 2])
        P.append(row); F0.append(fl)
    N = []
    for i in range(n + 1): # normals of the pressing itself, blended from those of the flank
        N.append([])
        for j, u in enumerate(T):
            v = (P[min(n, i + 1)][j] - P[max(0, i - 1)][j]).cross(P[i][min(len(T) - 1, j + 1)] - P[i][max(0, j - 1)]).normalized(); v = -v if v.x < 0 else v; N[-1].append(F0[i][j].lerp(v, smooth(0, .42, u)).normalized())
    q = m.slot(but(PAINT, region='S'))
    for s in (1, -1):
        bm = bmesh.new(); M = Vector((s, 1, 1)); V = [[bm.verts.new(p * M) for p in r] for r in P]; nn = {}
        for r, k in zip(V, N):
            for v, o in zip(r, k): nn[v] = o * M
        for a, b in zip(V, V[1:]):
            for j in range(len(T) - 1):
                f = (a[j], a[j + 1], b[j + 1], b[j]); d = (f[1].co - f[0].co).cross(f[2].co - f[1].co); f = bm.faces.new(f if d.dot(nn[f[0]]) > 0 else f[::-1]); f.material_index = q; f.smooth = True
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.index_update(); bm.faces.ensure_lookup_table(); m.skins.append((bm, (BVHTree.FromBMesh(bm), [[v.co.copy() for v in f.verts] for f in bm.faces], [[nn[v] for v in f.verts] for f in bm.faces]), 'body'))
    W = list(range(0, n + 1, 2)) if n % 2 == 0 else list(range(n + 1)); J = (0, 4, 6, 8) if not m.lod else (0, 1, 2)
    for s in m.sides(): m.grid([q[:-1] for q in Q], but(PAINT, region='S'), sub=0); m.grid([q[-2:] for q in Q], UNDER, sub=0); m.grid([[P[i][j] - N[i][j] * .006 for j in J] for i in W], UNDER, sub=0, flip=True) # undercoat on the back of the pressing
# ---- openings ----------------------------------------------------------------------------------------------------
DOOR = [(.468, .926), (.118, 1.196), (-.06, 1.240), (-.462, 1.250), (-.468, .934)]; QUARTER = [(-.552, .938), (-.68, .944), (-.80, .985), (-1.02, 1.130), (-1.048, 1.176), (-1.00, 1.218), (-.552, 1.249)]
SCREEN = [(-.682, .962), (0, .985), (.682, .962), (.560, 1.262), (0, 1.282), (-.560, 1.262)]; HATCH = [(-.560, .950), (.560, .950), (.510, 1.228), (-.510, 1.228)]
def curve(pts, r):
    """Outline with rounded corners like rpoly, but its steps follow the arc (7 to 10 degrees, 6 cm at most), so long, flat bends stay bends."""
    N = len(pts); out = []
    for i in range(N):
        a, b, c = (Vector(pts[(i + d) % N]) for d in (-1, 0, 1)); u, w = (a - b).normalized(), (c - b).normalized(); h = math.acos(clamp(u.dot(w), -1, 1)) / 2; t = min(r[i] / math.tan(h), .48 * (a - b).length, .48 * (c - b).length); q = t * math.tan(h); o = b + (u + w).normalized() * (q / math.sin(h)); p0, p1 = b + u * t - o, b + w * t - o; A = p0.angle(p1); k = max(1, math.ceil(A / (.122 if q > .05 else .175)), math.ceil(A * q / .06)) if not LIGHT[0] else max(1, round(A / .5))
        for j in range(k + 1): v = (p0 * math.sin(A * (1 - j / k)) + p1 * math.sin(A * j / k)) / math.sin(A) + o; out.append((v.x, v.y))
    return out
def mould(m, C, v, pts, c, w=.022, h=.012, lap=.008, deep=.03, step=.07, shift=0.):
    """Moulding round an opening: each of its rails is laid on the panel by itself, so it is equally wide everywhere, also where the panel turns."""
    P = [Vector(p) for p in dens(pts, step * (1 if not m.lod else .7))]; n = len(P); b = min(w, h) * .35; prof = [(-lap, -deep), (-lap, h - b), (-lap + b, h), (w - lap - b, h), (w - lap, h - b), (w - lap, -.006)]; prof = prof if not m.lod else [prof[i] for i in (0, 2, 3, 5)]; G = []; sg = 1 if sum(a.x * q.y - q.x * a.y for a, q in zip(P, P[1:] + P[:1])) > 0 else -1
    for i, p in enumerate(P):
        a, q = (p - P[i - 1]).normalized(), (P[(i + 1) % n] - p).normalized(); t = (a + q).normalized(); o = Vector((t.y, -t.x)) * sg / max(.6, t.dot(q)); base, nn = C.on(v, *p); near = C.on(v, *(p + o * .008))[0]; k = o * (.008 / max(.004, (near - base).length)); row = []
        for x, up in prof: s, ns = C.on(v, *(p + k * (x + shift))); row.append(s + ns * up)
        G.append(row)
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in G]
    for a, b in zip(V, V[1:] + V[:1]):
        for j in range(len(prof)): bm.faces.new((a[j], a[(j + 1) % len(prof)], b[(j + 1) % len(prof)], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
def cut_glass(m, C):
    for v in 'LR':
        for pts, r in ((DOOR, [.032, .55, 1.1, .034, .034]), (QUARTER, [.034, .30, .26, .10, .040, .048, .034])): o = curve(pts, r); C.opening(v, o, .040, BLACK); mould(m, C, v, o, CHROME, .021, .011, .007, .03); pane(m, C, v, o)
    o = curve(SCREEN, [.07, 6., .075, .075, 6., .075]); C.opening('F', o, .040, BLACK); mould(m, C, 'F', o, RUBBER, .034, .006, .010, .03); mould(m, C, 'F', o, CHROME, .012, .011, 0, .006, shift=.019); pane(m, C, 'F', o)
    o = curve(HATCH, [.055] * 4); C.opening('B', o, .040, BLACK); mould(m, C, 'B', o, RUBBER, .030, .008, .010, .03); pane(m, C, 'B', o)
def cut_lines(m, C):
    for v in 'LR':
        C.groove(v, rpoly([(.572, .884), (.590, .80), (.583, .48), (.548, .262), (-.462, .274), (-.505, .34), (-.508, .80), (-.507, 1.262)], [0, .05, .2, .045, .045, .12, .3, 0], 5), False)
    C.groove('T', rpoly([(-.560, .775), (0, .850), (.560, .775), (.535, 1.945), (0, 1.992), (-.535, 1.945)], [.04, 1.4, .04, .05, 1.4, .05], 5))
    C.groove('B', rpoly([(-.620, .902), (.620, .902), (.562, 1.256), (-.562, 1.256)], .075, 6))
GRILLE = [(-.722, .545), (.722, .545), (.722, .7755), (0, .660), (-.722, .7755)]
gtop = lambda x: .660 + abs(x) * .160
def cut_ends(m, C):
    o = rpoly(GRILLE, [.028, .028, .022, .06, .022], 5); C.opening('F', o, .085, SATIN, GAP); C.frame('F', o, CHROME, .016, .010, .006, .03)
    o = rrect(-.715, .612, .715, .786, .022, 5); C.opening('B', o, .030, SATIN, SATIN); C.frame('B', o, CHROME, .014, .009, .006, .02)
def thin_floor(m):
    """The floor pan came out of the subdivision as fine as the flanks; nobody needs that."""
    bm = m.body; i = m.slot(FL); E = [e for e in bm.edges if len(e.link_faces) == 2 and all(f.material_index == i for f in e.link_faces)]
    bmesh.ops.dissolve_limit(bm, angle_limit=.07, use_dissolve_boundaries=False, verts=[v for v in bm.verts if all(f.material_index == i for f in v.link_faces)], edges=E)
# ---- front --------------------------------------------------------------------------------------------------------
def lamp(m, x, y, z, r, glow=HEADL, deep=.55, ribs=7, ring=CHROME):
    """Round lamp facing +z; like parts.headlamp, but the ribs lie on the dome of the glass."""
    white = glow is HEADL; Z = lambda q: r * (.135 - .235 * (q / r) ** 2.2); N = 36 if not m.lod else 18
    with m.at((x, y, z)):
        m.lathe([(r * 1.02, -r * deep), (r * 1.17, -r * .22), (r * 1.19, -r * .06), (r * 1.12, .0), (r * 1.03, -r * .03), (r * .98, -r * .14)], ring, seg=N, axis='z')
        m.lathe([(.001, -r * deep), (r * .40, -r * (deep - .06)), (r * .76, -r * .32), (r * .99, -r * .12)][::-1], but(glow, E=glow['E'] * (.10 if white else .42), M=.95 if white else .2, R=.10, **({'c': 0xe6eaec} if white else {})), seg=N, axis='z'); m.sph(r * .20, but(glow, E=min(8, glow['E'] * 2.2)), (0, 0, -r * .36), seg=12)
        L = but(LENS, c=0xf2f6f8 if white else glow['c']); m.lathe([(q * r, Z(q * r)) for q in ((.99, .86, .66, .42, .20, .002) if not m.lod else (.99, .6, .002))], L, seg=N, axis='z')
        if not m.lod:
            for i in range(ribs): u = (i + .5) / ribs * 2 - 1; h = math.sqrt(1 - u * u) * r * .95; m.tube([(u * r * .97, h * t, Z(math.hypot(u * r * .97, h * t)) + .0004) for t in (-1, -.72, -.36, 0, .36, .72, 1)], .0021, but(L, R=.16), seg=3, cap=False, straight=True)
def thin(P, tol):
    """Drop the points of a line that lie within tol of the chord."""
    if len(P) < 3: return P
    a, d = P[0], P[-1] - P[0]; k, e = max(((i, (p - a - d * ((p - a).dot(d) / d.length_squared)).length) for i, p in enumerate(P[1:-1], 1)), key=lambda q: q[1]); return [P[0], P[-1]] if e < tol else thin(P[:k + 1], tol)[:-1] + thin(P[k:], tol)
def outline(m, L, c, close=True):
    """Skin between loops of equal length: L = [(points, material), ...]; the material belongs to the strip that starts there."""
    for (a, q), (b, _) in zip(L, L[1:]): m.grid([a, b], q, close_u=close, sub=0)
def bar(m, path, prof, c, up=(0, 1, 0)):
    """Profile [(up, out), ...] swept along a plan curve [(x, y, z), ...]; the outside is where the curve bulges to."""
    P = [Vector(p) for p in path]; n = len(P); N = []
    for i in range(n): t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); N.append(t.cross(Vector((0, 1, 0))).normalized())
    if N[n // 2].z * P[n // 2].z < 0: N = [-q for q in N]
    sweep(m, list(zip(P, N)), prof, c, False, up)
def spline(pts, n):
    """n points on a Catmull-Rom curve, evenly spread."""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): C += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(16) / 16]
    C.append(P[-2]); D = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(C, C[1:])])]); o = []
    for s in np.linspace(0, D[-1], n): i = min(len(C) - 2, int(np.searchsorted(D, s, 'right')) - 1); o.append(C[i].lerp(C[i + 1], (s - D[i]) / max(1e-9, D[i + 1] - D[i])))
    return o
CHAN = [(-.050, -.030), (-.055, -.004), (-.052, .016), (-.040, .030), (-.018, .034), (-.0145, .028), (.0145, .028), (.018, .034), (.040, .030), (.052, .016), (.055, -.004), (.050, -.030)]
STRIP = [(-.0145, .020), (-.0145, .035), (-.009, .040), (.009, .040), (.0145, .035), (.0145, .020)]
def bumper(m, half, y, lay, over, brackets):
    """Chrome channel with a rubber insert, two rubber-faced overriders and its brackets."""
    c, k, q = (but(a, layer=lay) for a in (CHROME, RUBBER, IRON)); e = half[-1]; full = [(-x, z) for x, z in half[::-1]] + half[1:]; P = spline([(x, y, z) for x, z in full], 33 if not m.lod else 15); s = 1 if half[0][1] > 0 else -1
    bar(m, P, CHAN if not m.lod else [CHAN[i] for i in (0, 2, 4, 7, 9, 11)], c); bar(m, P[1:-1], STRIP if not m.lod else STRIP[::2] + STRIP[-1:], k)
    for x in over:
        z = min(P, key=lambda p: abs(p.x - x)).z
        for i in m.sides(): m.box(.066, .176, .052, c, (x, y + .004, z + s * .020), b=.016, seg=2); m.box(.046, .150, .030, k, (x, y + .006, z + s * .046), b=.012, seg=2); m.cyl(.008, .008, but(STEEL, layer=lay), (x, y - .066, z + s * .062), axis='z', seg=6)
    for i in m.sides():
        for x, d in brackets: z = min(P, key=lambda p: abs(p.x - x)).z; m.box(.050, .055, d, q, (x, y, z - s * (.018 + d / 2)), b=.006)
FB = [(0, 2.082), (.30, 2.079), (.56, 2.056), (.72, 2.012), (.825, 1.935), (.872, 1.82), (.884, 1.715)]
RB = [(0, -1.990), (.36, -1.987), (.62, -1.966), (.77, -1.918), (.845, -1.862), (.866, -1.832)]
def zf_b(P, x):
    """z on the bumper curve P at x."""
    a, b = sorted(P, key=lambda p: abs(p.x - x))[:2]; return lerp(a.z, b.z, clamp((x - a.x) / ((b.x - a.x) or 1)))
def brow(m, s=1):
    """Eyebrow over a headlamp: a blade that follows the edge of the bonnet, thick in the middle, tapered at both ends."""
    N = 15 if not m.lod else 6; P = []
    for i in range(N + 1):
        t = i / N; x = lerp(.285, .752, t); k = math.sin(math.pi * clamp(t * .94 + .03)) ** .62; h = .023 * k + .002; d = .046 * k + .002; y = gtop(x) + .016 + h * .6 + .015 * math.sin(t * math.pi) - .012 * smooth(.70, 1, t); z = zf(x, y) - .006
        P.append([(x, y - h, z), (x, y - h * .95, z + d * .62), (x, y - h * .55, z + d * .96), (x, y - h * .05, z + d), (x, y + h * .50, z + d * .82), (x, y + h * .95, z + d * .34), (x, y + h * 1.25, z - .012)])
    m.grid(P, WHITE, sub=0, flip=True)
def front(m, C):
    # rectangular mesh, cut to the V of the bonnet edge
    for i in range(-8, 9):
        x = i * .0565; t = gtop(x) - .010
        if abs(x) < .06: continue
        m.box(.0055, t - .556, .020, ARGENT, (x, (t + .556) / 2, zf(x, .62) - .034), b=.0015)
    for j in range(5):
        y = .574 + j * .0345
        a = max(.070, (y - .650) / .160)
        for s in m.sides():
            X = np.linspace(a, .488, 4 if not m.lod else 2); m.tube([(x, y, zf(x, y) - .031) for x in X], .0042, ARGENT, seg=6, straight=True)
    # muzzle panel with the painted nose
    z = zf(0, .6); m.plate([(-.058, .550), (.058, .550), (.080, .600), (.066, .664), (.0, .656), (-.066, .664), (-.080, .600)][::1], .030, but(PAINT, region='F'), (0, 0, z - .022), b=.006)
    m.sph(1, CHROME, (0, .606, z - .008), s=(.071, .050, .022), seg=28); m.sph(1, mat(0x0a0709, .06, .1, 0, .15), (0, .608, z + .004), s=(.060, .041, .050), seg=28)
    # headlamps in squared bezels that follow the brow
    for s in m.sides():
        x, y, r = .603, .6545, .0800; zz = zf(x, y) - .016; n = 40 if not m.lod else 16; sl = math.atan(.160) * .8; Q = lambda k, ex, ox=0, oy=0: [(x + ox + math.cos(a) * k[0] / (abs(math.cos(a)) ** ex + abs(math.sin(a)) ** ex) ** (1 / ex), y + oy + math.sin(a) * k[1] / (abs(math.cos(a)) ** ex + abs(math.sin(a)) ** ex) ** (1 / ex) + math.cos(a) * k[0] * .10 * (math.sin(a) > 0) * math.sin(a)) for a in np.arange(n) * TAU / n]
        lp = lambda k, ex, z: [Vector((a, b, z - .02 * (a - x) / .1)) for a, b in Q(k, ex)]
        O = [(lp((.108, .1035), 9, zz - .055), CHROME), (lp((.108, .1035), 9, zz + .003), CHROME), (lp((.105, .1005), 9, zz + .007), CHROME), (lp((.099, .0945), 8, zz + .005), CHROME), (lp((.096, .0915), 7, zz - .006), SATIN), (lp((.096, .096), 2, zz - .012), SATIN), (lp((.090, .090), 2, zz - .05), SATIN)]
        outline(m, O, None); lamp(m, x, y, zz + .010, r, deep=.70, ribs=9)
    for s in m.sides(): brow(m)
    # wing corner lamps
    for v in 'LR': p, n = C.on(v, 1.835, .600); marker(m, p, n, .115, .042, AMBER)
    # chin: air dam in body colour, black rubber lip, bound in mint like a hem; its ends rise into the wings, which gives the face its smile
    P = spline([(x, 0, z) for x, z in [(-a, b) for a, b in FB[:0:-1]] + FB], 33 if not m.lod else 15); G = []; up = lambda p: .100 * smooth(.52, .89, abs(p.x)) ** 1.5
    for y, d in ((.372, -.110), (.345, -.100), (.312, -.084), (.280, -.066), (.268, -.058), (.262, -.050), (.236, -.030), (.224, -.018), (.217, -.011), (.212, -.012), (.209, -.019), (.216, -.060)): G.append([(p.x * (1 + d * .28), min(.372, y + up(p) * (.372 - y) / .16), p.z + d * (1 - .75 * smooth(.70, .88, abs(p.x)))) for p in P])
    m.grid(G[:5], but(PAINT, region='F'), sub=0, flip=True); m.grid(G[4:9], SATIN, sub=0, flip=True); m.grid(G[8:], MINT, sub=0, flip=True)
    for s in m.sides():
        with m.at((.600, .323, 1.958), tuple(Vector((.172, .474, .863)).to_track_quat('Z', 'Y').to_euler())): # brake duct, square on the valance: its black throat lies before the paint
            m.lathe([(.040, .003), (.040, .014), (.0425, .0185), (.0465, .020), (.0505, .017), (.052, .010), (.053, -.025)][::-1], CHROME, seg=32 if not m.lod else 14, axis='z'); m.lathe([(.001, .0048), (.045, .0048)][::-1], GAP, seg=16, axis='z')
            if not m.lod: [m.box(.074, .0035, .006, STEEL, (0, (i - 1) * .019, .0105), b=0) for i in range(3)]
    if not m.lod:
        for i in range(-6, 7):  # press studs along the lip
            q = min(P, key=lambda p: abs(p.x - i * .125)); y = .250 + up(q) * .122 / .16; z = q.z - .040 * (1 - .75 * smooth(.70, .88, abs(q.x))); m.sph(.0085, CHROME, (q.x * .989, y, z + .001), s=(1, 1, .7), seg=10)
    # fog and driving lamps on the bumper
    for s in m.sides():
        with relayer(m, 'part:front'):
            q = (.285, .548, 2.098); m.tube([(q[0], .470, 2.070), (q[0], .500, 2.066), (q[0], .505, 2.058)], .011, IRON, seg=8); m.lathe([(.001, -.058), (.030, -.054), (.052, -.034), (.062, -.008), (.062, .004)], CHROME, q, seg=26, axis='z'); lamp(m, q[0], q[1], q[2] + .010, .0545, glow=but(HEADL, c=0xffc23c, E=2.0), deep=.5, ribs=6)
    bumper(m, FB, .425, 'part:front', (.43,), ((.43, .085), (.62, .10)))
def marker(m, p, n, w, h, glow, d=.014):
    """Side lamp lying on the skin at p with normal n: pad, bright frame, lens."""
    with m.at(p, (-math.asin(clamp(n.y, -1, 1)), math.atan2(n.x, n.z), 0)):
        m.box(w + .024, h + .024, .016, CHROME, (0, 0, 0), b=.005); m.box(w, h, d, glow, (0, 0, .006), b=.004)
        if not m.lod: [m.box(.003, h * .9, .003, but(glow, E=glow['E'] * .6), (w * (i / 6 - .5), 0, .0135), b=0) for i in range(1, 6)]
# ---- rear ---------------------------------------------------------------------------------------------------------
def rear(m, C):
    # lamps standing in the dark panel: red, red, white, each in its own bright frame, ribbed, with a reflector that catches the bulb
    RED = but(TAILL, c=0xb3130a, E=.85, R=.12); CLEAR = mat(0xe9e6dc, .12, 0, .30, .15)
    for s in m.sides():
        for x, w, g in ((.632, .120, RED), (.503, .120, RED), (.396, .072, CLEAR)):
            z = zr(x, .70) + .020
            with m.at((x, .699, z), (0, math.pi - .05, 0)):
                m.box(w + .012, .146, .030, CHROME, (0, 0, .004), b=.008); m.box(w - .004, .130, .034, g, (0, 0, .006), b=.007, seg=2)
                if m.lod: continue
                hot = but(g, c=0xff4a30 if g is RED else 0xfff6e2, E=2.6 if g is RED else .9); m.box(w * .52, .052, .006, hot, (0, 0, .0225), b=.002)
                for i in range(7): m.box(w - .012, .0045, .007, but(g, c=0x6e0b06 if g is RED else 0xb9b4a6, E=g['E'] * .25), (0, .118 * (i / 6 - .5), .0232), b=0)
    def on(x, y): return Vector((-x, .699 + y, zr(x, .7) + .024)), Vector((0, 0, -1))
    tag(m, 'HEDGEHOG', .105, CHROME, (0, .699, ZB + .030), (0, math.pi, 0), .010)
    plate(m, (0, .543, zr(0, .543) - .010), 'SPIKE 05', (0, math.pi, 0), w=.42, h=.108); m.box(.30, .018, .022, CHROME, (0, .604, ZB - .002), b=.005)
    p, n = C.on('B', 0, .915); m.lathe([(.001, .016), (.016, .015), (.020, .010), (.022, -.004)][::-1], CHROME, p, tuple(n.to_track_quat('Y', 'Z').to_euler()), seg=18)
    for v in 'LR': p, n = C.on(v, -1.853, .560); marker(m, p, n, .075, .036, TAILL)
    bumper(m, RB, .425, 'part:rear', (.40,), ((.40, .125), (.62, .12)))
    # fuel tank between the rails, two straps, tow eye
    TK = mat(0x3d4043, .55, .7, 0, .9); m.box(.74, .13, .34, TK, (0, .335, -1.690), b=.030, seg=2); m.box(.80, .012, .39, TK, (0, .345, -1.690), b=.004)
    for x in (-.22, .22): m.box(.034, .138, .352, STEEL, (x, .335, -1.690), b=.004)
    m.tor(.030, .009, mat(0xb8281a, .4, .3), (-.52, .335, -1.900), axis='x', seg=18, seg2=8); m.box(.02, .05, .10, IRON, (-.52, .355, -1.855), b=.004)
def tag(m, s, size, c, p, r, t, track=.07):
    """Raised badge in the game's display face."""
    if m.lod: return
    G = []; x = 0
    from air import font
    for ch in s:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.font = font(RACING, ch); cu.size = 1; cu.extrude = t / 2 / size; cu.bevel_depth = 0; cu.resolution_u = 2; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        X = [v.co.x for v in bm.verts]; bmesh.ops.translate(bm, verts=bm.verts[:], vec=(x - min(X), -.35, 0)); x += max(X) - min(X) + track; G.append(bm)
    for bm in G: bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-(x - track) / 2, 0, 0)); m.add(bm, c, p, r, size)
# ---- flanks -------------------------------------------------------------------------------------------------------
def flanks(m, C):
    H = lambda z: roof(z) - .066 - .010 * smooth(.20, .50, z) - .036 * smooth(-.74, -1.17, z)
    for v in 'LR':
        s = 1 if v == 'L' else -1; P = thin([(lambda q: q[0] + q[1] * .003)(C.on(v, z, H(z))) for z in np.linspace(.555, -1.13, 240)], .0007 if not m.lod else .004); m.tube(P, .0065, CHROME, seg=6, straight=True)
        # handle in a dished pan, lock
        p, n = C.on(v, -.375, .758); r = (0, 0, 0); m.box(.010, .044, .150, CHROME, p + n * .001, b=.004); m.box(.020, .018, .124, CHROME, p + n * .020 + Vector((0, .004, 0)), b=.007, seg=2); [m.box(.026, .020, .018, CHROME, p + n * .010 + Vector((0, .004, e)), b=.005) for e in (-.053, .053)]; p, n = C.on(v, -.41, .716); m.cyl(.009, .008, STEEL, p + n * .002, axis='x', seg=12)
        # sill plate and side pipe
    for s in m.sides():
        PI = mat(0xc9c4ba, .20, 1, 0, .8); HOT = mat(0xa98f74, .28, .95, 0, .8)
        for k in range(2): m.tube([(.60, .30, .80 - k * .03), (.70, .245, .735 - k * .05), (.80, .188 + .0 * k, .66 - k * .075), (.845, .182, .55 - k * .08)], .027, HOT, seg=12, per=5)
        m.tube([(.838, .183, .60), (.846, .182, .50), (.850, .181, .38)], [.036, .048, .050], HOT, seg=16, per=4); m.tube([(.850, .181, .385), (.850, .181, -.50)], .050, PI, seg=20, straight=True)
        for z in (.385, .0, -.42): m.tor(.051, .0045, CHROME, (.850, .181, z), axis='z', seg=20, seg2=4)
        exhaust(m, [(.850, .181, -.48), (.852, .181, -.60), (.876, .184, -.70), (.915, .188, -.78)], .044, PI)
        for i in range(8 if not m.lod else 0): # louvred heat shield
            z = .325 - i * .082 - (.014 if i > 3 else 0); m.box(.012, .046, .052, mat(0x8f8b84, .34, .95, 0, .9), (.9005, .1875, z), (0, 0, .06), b=.004); m.box(.006, .010, .040, GAP, (.9065, .1935, z), b=0); m.box(.006, .010, .040, GAP, (.9070, .1785, z), b=0)
        for z in (.30, -.36): m.box(.090, .012, .030, IRON, (.800, .222, z), b=.003); m.box(.012, .06, .030, IRON, (.850, .222, z), b=.003)
    for s in m.sides(): glassmirror(m, (.985, .992, .405), 0x631f6e, .160, .105, (-.200, -.105, .025))
    p, n = C.on('R', -1.46, 1.005); e = tuple(n.to_track_quat('Y', 'Z').to_euler()); m.lathe([(.001, .013), (.030, .013), (.040, .009), (.047, .003), (.050, -.006)][::-1], CHROME, p, e, seg=28); m.lathe([(.010, .018), (.012, .012)], STEEL, p, e, seg=10); m.box(.050, .010, .010, STEEL, p + n * .016, e, b=.003)
def top(m, C):
    Y = lambda x, z: m.hit((x, 9, z), (0, -1, 0))[0].y
    # bonnet scoop, painted with the bonnet
    T = [0, .06, .16, .30, .46, .62, .78, .90, 1.0] if not m.lod else [0, .16, .46, .78, 1.0]; z0, z1 = 1.555, .985; P, Q = [], []; PT = but(PAINT, region='T')
    prof = [(-1.0, -.004, -.034), (-1.0, .02, -.022), (-1.0, .50, .0), (-.97, .84, .010), (-.88, .985, .024), (-.5, 1.05, 0), (0, 1.07, 0)]; prof = prof + [(-a, b, -c) for a, b, c in prof[-2::-1]]
    def row(t, z, k=1., sh=0.): w = lerp(.215, .165, t); h = .088 * (1 - smooth(.30, 1.02, t)) * k; return [(a * w + c * (.6 + .4 * h / .088) + (-sh if a > 0 else sh if a < 0 else 0), max(Y(a * w + c, z), 0) + b * h - (sh if b > .4 else 0) + .001, z + (.028 * b if t == 0 else .014 * b if t < .1 else 0)) for a, b, c in prof]
    for t in T: P.append(row(t, lerp(z0, z1, t)))
    m.grid(P, PT, sub=1 if not m.lod else 0, crease=lambda i, j, d: .7 if d == 'u' and i == 0 else 0)
    I = [row(0, z0, 1, .012), row(.02, z0 - .02, 1, .014), row(.2, z0 - .15, .9, .016)]; m.grid([P[0], I[0]], PT, sub=0, flip=True); m.grid(I, GAP, sub=0, flip=True); m.grid([[(a, b, z0 - .13) for a in (-.165, .165)] for b in (.88, .972)], GAP, sub=0)
    if not m.lod:
        for i in range(4): m.box(.36, .004, .006, ARGENT, (0, Y(0, z0) + .020 + i * .017, z0 - .012), b=0)
        for i in range(-5, 6): m.box(.004, .072, .006, ARGENT, (i * .033, Y(0, z0) + .042, z0 - .014), b=0)
    # cowl vents, wipers, bonnet pins, aerial
    for s in m.sides():
        for i in range(5): x = .075 + i * .075; z = .806 + .055 * (1 - (x / .56) ** 2) - .010; m.box(.055, .006, .016, GAP, (x, Y(x, z) + .0005, z), (.10, .12, 0), b=0) if not m.lod else None
        x, z = .44, 1.865; q, n = m.hit((x, 9, z), (0, -1, 0)); m.cyl(.021, .007, STEEL, q + n * .002, seg=16); m.cyl(.010, .026, CHROME, q + n * .012, seg=12); m.tube([q + n * .018 + Vector((-.030, 0, 0)), q + n * .018 + Vector((.030, 0, 0))], .003, STEEL, seg=5); m.tube([q + n * .016 + Vector((.030, 0, 0)), q + n * .008 + Vector((.052, 0, -.03)), q + n * .004 + Vector((.040, 0, -.075))], .0022, STEEL, seg=5)
    for a, b in ((.10, .56), (-.52, -.06)): wiper(m, a, b, .990, 1.20)
    q, n = m.hit((.70, 9, .98), (0, -1, 0)); m.lathe([(.020, -.004), (.018, .008), (.008, .016), (.006, .03)], CHROME, q, seg=14); m.tube([q, q + Vector((.012, .42, -.10)), q + Vector((.03, .86, -.27))], [.0045, .0035, .0018], STEEL, seg=5)
    # machine-gun table on the right wing
    x, z = GUN[0], GUN[2]; yt = GUN[1] - .188; FT = rpoly([(-.132, -.228), (.106, -.228), (.122, -.170), (.272, -.170), (.272, -.034), (.122, -.034), (.106, .186), (-.132, .186)], [.04, .03, .02, .025, .025, .02, .03, .04], 3 if not m.lod else 1); O = lambda k: [(x + a - k * (1 if a > 0 else -1), z + b - k * (1 if b > -.05 else -1)) for a, b in FT[::-1]]; P = [[(a, Y(a, b) - .004, b) for a, b in O(-.016)], [(a, yt - .006, b) for a, b in O(0)], [(a, yt, b) for a, b in O(.006)]]
    ST = mat(0x5d6267, .42, .85, 0, .8); m.grid(P, ST, close_u=True, sub=0); m.plate([(a, -b) for a, b in O(.006)], .002, ST, (0, yt - .001, 0), (-math.pi / 2, 0, 0)); bolts(m, [(x + a, yt + .003, z + b) for a, b in ((-.108, -.204), (.084, -.204), (.084, .162), (-.108, .162), (.250, -.150), (.250, -.054))], .009, CHROME, 'y')
    # the weapon stands on a big coat button whose skirt follows the roof
    BT = mat(0xe9e2cf, .30, 0, 0, .5); N = 48 if not m.lod else 20; cx, cy, cz = ROOF; P = []
    for r, y in ((.338, None), (.337, .008), (.331, .015), (.321, .017), (.312, .012), (.303, .000), (.001, .000)): P.append([(math.cos(a) * r, cy + y if y is not None else Y(math.cos(a) * r, cz + math.sin(a) * r) - .006, cz + math.sin(a) * r) for a in np.arange(N) * TAU / N])
    m.grid(P, BT, close_u=True, sub=0, flip=True)
    for i in range(4 if not m.lod else 0): a = i * TAU / 4 + TAU / 8; m.cyl(.030, .004, GAP, (math.cos(a) * .085, cy + .001, cz + math.sin(a) * .085), seg=18, b=0)
    for a in ((-1, -1, 1, 1), (-1, 1, 1, -1)): m.tube([(a[0] * .060, cy - .004, cz + a[1] * .060), (a[0] * .045, cy + .010, cz + a[1] * .045), (a[2] * .045, cy + .010 + .004 * (a[1] > 0), cz + a[3] * .045), (a[2] * .060, cy - .004, cz + a[3] * .060)], .010, mat(0x59cfa8, .6), seg=8) if not m.lod else None
ROOF = (0, 1.364, -.225); GUN = (-.580, 1.118, 1.10)
def chair(m, p, c, stripe, w=.46):
    with m.at(p):
        m.cushion(w, .15, .50, c, (0, 0, .02), k=.42, sub=1); m.cushion(w * .96, .62, .15, c, (0, .33, -.24), (-.20, 0, 0), k=.42, sub=1)
        for s in (-1, 1): m.cushion(.09, .13, .46, c, (s * w * .47, .06, .03), k=.45, sub=1); m.cushion(.09, .48, .15, c, (s * w * .45, .33, -.19), (-.20, 0, 0), k=.45, sub=1); m.tube([(s * w * .13, .55, -.29), (s * w * .13, .68, -.32)], .008, CHROME, seg=6, straight=True)
        m.cushion(w * .52, .17, .10, c, (0, .715, -.325), (-.12, 0, 0), k=.42, sub=1); m.box(w * .26, .60, .012, stripe, (0, .34, -.163), (-.20, 0, 0), b=.004)
def glassmirror(m, p, c, w, h, arm):
    a = Vector(p); m.tube([a + Vector(arm), a + Vector(arm) * .45 + Vector((0, .012, 0)), a], .011, CHROME, seg=8, per=4); m.cushion(w, h, .085, mat(c, .22, .3, 0, .5), p, (0, .12, 0), k=.30); r = (0, .12, 0)
    m.box(w * .86, h * .82, .012, BLACK, a + Vector((-.005, 0, -.0395)), r, b=.005); m.box(w * .77, h * .71, .010, mat(0xaebcc4, .03, 1, 0, .1), a + Vector((-.005, 0, -.0425)), r, b=.004)
# ---- cabin --------------------------------------------------------------------------------------------------------
ROOFLINE, SIDES = mat(0xd9ccb5, .85, 0, 0, .2), mat(0x3c2441, .70, 0, 0, .3)
def lining(m, C):
    """Trim inside the cabin: the shell once more, 14 mm further in. Without it the livery shows through the glass from behind, in mirror writing."""
    bm = m.body.copy(); P = {i for i, q in enumerate(m.mats) if q['layer'] == 'body'}; r, d = m.slot(ROOFLINE), m.slot(SIDES)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in P or not (-1.95 < f.calc_center_median().z < .80 and f.calc_center_median().y > .47)], context='FACES')
    for f in bm.faces: c = f.calc_center_median(); f.material_index = r if -1.36 < c.z < .17 and abs(c.x) < rail(c.z) - .012 and c.y > belt(c.z) + .2 else d
    for v in bm.verts: v.co -= m.nearest_n(C.ref, v.co) * .014
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bmesh.ops.dissolve_limit(bm, angle_limit=.14, use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={'MATERIAL'}); m.add(bm, ROOFLINE, keepmat=True)
def cabin(m):
    CR = mat(0xd9ccb4, .85, 0, 0, .2); VIN = mat(0x3d2440, .55, 0, 0, .3); CORD = mat(0x9fd8c4, .85, 0, 0, .3)
    m.box(1.10, .02, 2.1, CLOTH, (0, .262, -.38), b=0); m.box(1.40, .02, 1.0, CLOTH, (0, .262, -.20), b=0); m.box(1.36, .42, .03, DASH, (0, .60, .70), b=0)
    # dash with pod, rim, radio
    m.cushion(1.40, .17, .34, VIN, (0, .845, .545), k=.42); m.cushion(.42, .12, .17, VIN, (.36, .925, .445), k=.42, sub=1); m.box(1.34, .20, .05, DASH, (0, .72, .52), b=.012); m.box(1.30, .016, .012, CHROME, (0, .795, .494), b=.004)
    for x, q in ((.29, .036), (.43, .036), (.36, .022)): m.lathe([(q, 0), (q * 1.12, .006), (q * 1.12, -.02)], CHROME, (x, .925, .362), (0, math.pi, 0), seg=18, axis='z'); m.lathe([(.001, .002), (q, .002)], mat(0xe9f3ea, .5, 0, .4, 0), (x, .925, .362), (0, math.pi, 0), seg=16, axis='z')
    m.box(.20, .07, .02, SATIN, (0, .72, .486), b=.005); [m.cyl(.012, .02, CHROME, (a, .72, .472), axis='z', seg=10) for a in (-.075, .075)]
    m.box(.24, .16, .62, DASH, (0, .36, .16), b=.03); m.tube([(0, .43, .16), (.015, .60, .12)], .008, CHROME); m.sph(.026, WHITE, (.016, .615, .117), seg=12)
    for x in (.35, -.35): chair(m, (x, .34, -.40), VIN, CORD)
    m.cushion(1.03, .16, .40, VIN, (0, .45, -1.00), k=.4, sub=1); m.cushion(1.02, .40, .13, VIN, (0, .66, -1.20), (-.30, 0, 0), k=.4, sub=1)
    driver(m, (.35, .36, -.36), suit=0x2f6f64, helmet=0xf3ecdc, stripe=0x5f1e6a, wheel=(0, .345, .50), wr=.165, tilt=-.55)
    for s in m.sides(): m.box(.05, .44, 1.02, VIN, (.782, .635, .04), b=.006); m.box(.03, .05, .34, DASH, (.755, .66, -.10), b=.012); m.box(.07, .38, .27, VIN, (.785, .675, -.675), b=.006)
    m.box(.17, .045, .025, DASH, (0, 1.205, .10), b=.010); m.tube([(0, 1.215, .11), (0, 1.300, .145)], .007, DASH, seg=6)
    # the tailor's things: thread, pincushion, tape, cloth in the boot
    d = (-.245, .925, .560)
    with m.at(d, (.05, .3, 0)):
        WD = mat(0xc79a5e, .6, 0, 0, .2); TH = mat(0x59cfa8, .55, 0, 0, .1); m.lathe([(.001, 0), (.050, 0), (.052, .012), (.034, .024), (.022, .026), (.022, .110), (.034, .112), (.052, .124), (.050, .136), (.012, .136), (.010, .130), (.001, .130)], WD, seg=22)
        m.lathe([(.022, .024)] + [((.041 + .0022 * (i % 2)), .026 + i * .0052) for i in range(17)] + [(.022, .112)], TH, seg=22) if not m.lod else m.cyl(.042, .086, TH, (0, .068, 0), seg=12)
        m.tube([(.043, .06, 0), (.065, .03, .03), (.085, .004, .05), (.13, .004, .03)], .0022, TH, seg=4) if not m.lod else None
    with m.at((-.045, .925, .575)):
        RD = mat(0xc8301f, .7, 0, 0, .1)
        for i in range(8): a = i * TAU / 8; m.sph(.030, RD, (math.cos(a) * .030, .036, math.sin(a) * .030), s=(1, 1.15, 1), seg=12) if not m.lod else None
        m.sph(.046, RD, (0, .036, 0), s=(1, .85, 1), seg=18)
        for i in range(6): a = i * TAU / 6; m.box(.030, .003, .010, mat(0x3f7a34, .7), (math.cos(a) * .018, .074, math.sin(a) * .018), (0, -a, -.25), b=0) if not m.lod else None
        for i in range(11):
            a, b = i * 2.4, .35 + .5 * ((i * 7 % 11) / 11); v = Vector((math.cos(a) * math.sin(b), math.cos(b), math.sin(a) * math.sin(b))); o = Vector((0, .036, 0))
            if not m.lod: m.tube([o + v * .035, o + v * .092], .0014, STEEL, seg=4); m.sph(.0068, mat((0xf3ecdc, 0x59cfa8, 0xf2c13a, 0x3a86c8)[i % 4], .25), o + v * .094, seg=8)
    if not m.lod:
        TP = mat(0xf6c62e, .5, 0, 0, .1); o = Vector((.35, .36, -.36)); W = spline([(-.092, .17, .150), (-.090, .30, .128), (-.086, .42, .085), (-.078, .505, .010), (-.050, .545, -.070), (0, .560, -.105), (.050, .545, -.070), (.078, .505, .010), (.086, .42, .085), (.090, .27, .130), (.094, .10, .152)], 26); c0 = Vector((0, .33, -.04)); R2 = []
        for i, p in enumerate(W): t = (W[min(25, i + 1)] - W[max(0, i - 1)]).normalized(); n = (p - c0); n = (n - t * n.dot(t)).normalized(); w = t.cross(n) * .013; R2.append([o + p - w + n * .004, o + p + w + n * .004])
        m.grid(R2, TP, sub=0, thick=.002)
        for i in range(1, 25, 1): p = (R2[i][0] + R2[i][1]) / 2; d = (R2[i][1] - R2[i][0]) * (.36 if i % 2 else .20); n = (p - o - c0).normalized(); m.tube([p + d + n * .002, p - d * .1 + n * .002], .0012, BLACK, seg=4)
    for i, (c, x, y, z) in enumerate(((0x59cfa8, 0, .575, -1.66), (0xf0e4c8, .0, .575, -1.50), (0xd8405a, .0, .700, -1.585))):
        q = mat(c, .9, 0, 0, .2); m.lathe([(.001, -.46), (.066, -.46), (.074, -.45), (.074, .45), (.066, .46), (.001, .46)], q, (x + (i - 1) * .02, y, z), seg=18, axis='x'); m.lathe([(.001, -.50), (.018, -.50), (.018, .50), (.001, .50)], mat(0xb89868, .8), (x + (i - 1) * .02, y, z), seg=10, axis='x')
    m.box(1.10, .02, .56, CLOTH, (0, .492, -1.58), b=0)
def underneath(m):
    """Live rear axle, front cross member, rails, gearbox and prop shaft; no tank of the common kit, it would hang out behind this short tail."""
    y = .25
    m.tube([(-.60, R['r'], R['z']), (.60, R['r'], R['z'])], .042, IRON, seg=12); m.sph(.145, IRON, (0, R['r'], R['z']), s=(1, .95, 1.1), seg=20); m.box(.96, .07, .12, IRON, (0, F['r'] - .02, F['z']), b=.02)
    for s in m.sides():
        m.tube([(F['x'] - .15, F['r'] + .02, F['z']), (.44, y + .10, F['z'] + .02)], .026, IRON, seg=8); m.tube([(F['x'] - .15, F['r'] - .08, F['z']), (.42, y - .02, F['z'] - .10)], .022, IRON, seg=8)
        m.box(.07, .10, 3.35, IRON, (.36, y + .01, .02), b=.01); m.box(.05, .014, 1.05, STEEL, (.50, R['r'] - .065, R['z']), b=.003); m.tube([(.50, R['r'] - .06, R['z'] + .52), (.50, y + .02, R['z'] + .56)], .016, IRON, seg=8)
    m.tube([(0, R['r'], R['z'] + .1), (0, y + .03, -.05), (0, y + .07, .70)], .036, STEEL, seg=10, straight=True); m.cushion(.34, .24, .62, IRON, (0, y + .05, .82), k=.2, sub=1)
    if not m.lod:
        for z in (-.90, -.45, 0, .45): m.box(.72, .05, .06, IRON, (0, y + .02, z), b=.008)
# ---- quills -------------------------------------------------------------------------------------------------------
def quills(m, C):
    L = lambda q: but(q, layer='part:quills'); ST = L(mat(0xb4b9bd, .28, .85, 0, .6)); TIP = L(mat(0xf4f5f3, .20, .75, 0, .2)); BAND = L(mat(0x1a141c, .40, .3, 0, .5)); BASE = L(mat(0x878c92, .38, .75, 0, .7)); rn = random.Random(5)
    def at(x, z):
        q, n = m.hit((x, 9, z), (0, -1, 0)); return q, n
    rows = [(z, .50, 8 - i % 2, l) for i, (z, l) in enumerate(((-.635, .122), (-.765, .142), (-.895, .160), (-1.025, .195), (-1.155, .220), (-1.285, .215)))]
    glass = [(-1.440, .470, 7, .205), (-1.545, .490, 8, .185), (-1.650, .505, 7, .165), (-1.755, .520, 8, .140)]
    S = 4
    for k, (z, half, n, l) in enumerate(rows + glass):
        hatch = z < -1.35; lift = .030 if hatch else .002; X = np.linspace(-half - .045, half + .045, 13 if not m.lod else 5); PN = [(lambda q: (q[0] + q[1] * lift, q[1]))(at(x, z)) for x in X]
        sweep(m, PN, [(-.021, -.002), (-.021, .006), (-.017, .009), (.017, .009), (.021, .006), (.021, -.002)] if not m.lod else [(-.021, 0), (-.021, .008), (.021, .008), (.021, 0)], BASE, False, (0, 0, 1))
        xs = [((i + .5) / n * 2 - 1) * half for i in range(n)]
        if not m.lod: rivets(m, [(lambda q: (q[0] + q[1] * (lift + .009), q[1]))(at(x, z)) for x in np.concatenate([[(a + b) / 2 for a, b in zip(xs, xs[1:])], [-half - .025, half + .025]])], .0065, L(CHROME))
        for i, x in enumerate(xs):
            q, nn = at(x, z); q = q + nn * (lift + .008); u = x / .52; el = lerp(1.12, .62, clamp((-.60 - z) / 1.15)); d = Vector((u * .34 + rn.uniform(-.03, .03), math.sin(el) + rn.uniform(-.03, .03), -math.cos(el))).normalized(); d = (d + nn * .15).normalized(); ln = l * (1 - .22 * abs(u) ** 2) * rn.uniform(.95, 1.04)
            with m.at(q, d.to_track_quat('Y', 'Z').to_euler()):
                r = .0165
                if m.lod: m.lathe([(r * 1.1, 0), (r * .93, ln * .30)], ST, seg=6); m.lathe([(r * .93, ln * .30), (r * .80, ln * .52)], BAND, seg=6); m.lathe([(r * .80, ln * .52), (.001, ln)], TIP, seg=6); continue
                m.lathe([(r * 1.55, -.006), (r * 1.50, .008), (r * 1.0, .015)], BASE, seg=S * 2); m.lathe([(r, .010), (r * .92, ln * .30)], ST, seg=S * 2); m.lathe([(r * .93, ln * .30), (r * .80, ln * .52)], BAND, seg=S * 2); m.lathe([(r * .79, ln * .52), (r * .46, ln * .80), (.0006, ln)], TIP, seg=S * 2)
    # rails that carry the strips over the hatch glass
    for s in m.sides():
        for x0, x1 in ((.500, .545),): P = [(lambda q: q[0] + q[1] * .018)(at(lerp(x0, x1, t), lerp(-1.36, -1.795, t))) for t in np.linspace(0, 1, 7 if not m.lod else 3)]; m.tube(P, .011, BASE, seg=8, straight=True)
        for x, z in ((.500, -1.365), (.545, -1.795)): q, n = at(x, z); m.lathe([(.001, .020), (.018, .020), (.024, .012), (.026, -.003)][::-1], BASE, q, tuple(n.to_track_quat('Y', 'Z').to_euler()), seg=14)
# ---- wheels: five-slot steel mags with trim rings -----------------------------------------------------------------
def wheel5(m, r, w):
    h = w / 2; ir = r * .635; X = 'x'; L0 = m.lod; RIM = 72
    g = .009; crown = [q for x in (-.44, 0, .44) for q in ((r, (x - .085) * h), (r - g, (x - .065) * h), (r - g, (x + .065) * h), (r, (x + .085) * h))]
    side = [(ir - .010, .74), (ir + .004, .88), (lerp(ir, r, .24), 1.0), (lerp(ir, r, .50), 1.045), (lerp(ir, r, .76), 1.01), (r * .955, .935), (r * .988, .82), (r, .66)]
    bead = [(ir - .010, .74), (ir + .004, .88), (lerp(ir, r, .15), .965), (lerp(ir, r, .18), 1.005), (lerp(ir, r, .22), .985), (lerp(ir, r, .42), 1.040), (lerp(ir, r, .62), 1.040), (lerp(ir, r, .84), .985), (lerp(ir, r, .87), 1.000), (lerp(ir, r, .90), .965), (r * .988, .82), (r, .66)]
    m.lathe([(a, -b * h) for a, b in (side[::2] + side[-1:])] + (crown if not L0 else []) + [(a, b * h) for a, b in (bead if not L0 else side)[::-1]], RUBBER, seg=60, axis=X)
    if not L0:
        n = 36
        for i in range(n):
            with m.at(r=(i / n * TAU, 0, 0)):
                for s in (-1, 1): m.box(w * .15, .012, r * .105, RUBBER, (s * w * .350, r - .0015, 0), (0, s * .34, 0), b=0)
                m.box(.010, r * .055, r * .095, RUBBER, (h * .935, r * .955, 0), b=0)
                m.box(w * .13, .009, r * .13, RUBBER, (w * .10 * (1 if i % 2 else -1), r - .001, 0), (0, .5, 0), b=0)
        LT = mat(0xe6e0d2, .65, 0, 0, .7)
        for k in (0, math.pi):
            def on(x, y, k=k): q = lerp(ir, r, .52) + y; a = k + x / lerp(ir, r, .52); return Vector((h * 1.045 + .003, math.cos(a) * q, -math.sin(a) * q)), Vector((1, 0, 0))
            letters(m, TYRE, r * .150, LT, on, SAIRA, track=.16, res=2)
    # barrel, chrome trim ring, dished disc with slots
    m.lathe([(ir + .002, -h * .84), (ir - .035, -h * .55), (ir - .0385, h * .26), (ir - .034, h * .36)][::-1], mat(0x6a6e72, .40, .85, 0, .8), seg=36, axis=X)
    m.lathe([(ir - .040, h * .24), (ir - .0375, h * .44), (ir - .030, h * .60), (ir - .014, h * .78), (ir + .001, h * .89), (ir + .007, h * .92), (ir + .012, h * .90), (ir + .006, h * .78)][::-1 if not L0 else -2], CHROME, seg=RIM, axis=X) # the ring starts behind the disc, so the disc meets it in one clean circle
    ST = mat(0xa6abaf, .30, .85, 0, .6); N = 5; ri, ro = r * .155, ir - (.0355 if not L0 else .031); xo = keys((ri, h * .58), (r * .26, h * .50), (r * .40, h * .56), (r * .50, h * .53), (ro, h * .40)); K = 28 if not L0 else 12; r0, r1 = lerp(ri, ro, .34), lerp(ri, ro, .86); rm = (r0 + r1) / 2; bm = bmesh.new()
    for s in range(N):
        a0 = s * TAU / N + .3; loops = []
        def pt(a, q, dx=0): return bm.verts.new((xo(q) + dx, math.cos(a) * q, math.sin(a) * q))
        for f, dx in (((0, 0), (.45, 0), (.80, 0), (.93, -.002), (1, -.007), (1, -.05)) if not L0 else ((0, 0), (1, 0), (1, -.05))):
            lp = []
            for i in range(K):
                t = i / K * TAU + math.pi / 4; c, d = math.cos(t), math.sin(t); k = 1 / max(abs(c), abs(d)); sx, sy = c * k, d * k   # square
                e = (abs(c) ** 3.6 + abs(d) ** 3.6) ** (-1 / 3.6); ex, ey = c * e, d * e
                qo = lerp(ri, ro, sy * .5 + .5); ao = sx * math.pi / N; qi = rm + ey * (r1 - r0) / 2; ai = ex * (.40 - .05 * ey)
                lp.append(pt(a0 + lerp(ao, ai, f), lerp(qo, qi, f), dx))
            loops.append(lp)
        for A_, B_ in zip(loops, loops[1:]):
            for i in range(K): bm.faces.new((A_[i], A_[(i + 1) % K], B_[(i + 1) % K], B_[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    if sum(f.normal.x * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, ST)
    m.lathe([(.001, h * .84), (r * .050, h * .835), (r * .085, h * .79), (r * .098, h * .70), (r * .104, h * .58), (r * .165, h * .57)][::-1], CHROME, seg=28, axis=X); m.lathe([(.001, h * .855), (r * .042, h * .848), (r * .045, h * .83)][::-1], PLUM, seg=20, axis=X)
    for i in range(5):
        with m.at(r=((i + .5) / 5 * TAU + .3, 0, 0)): m.cyl(.010, .020, CHROME, (h * .54, r * .205, 0), axis=X, seg=6, b=.003)
    m.lathe([(r * .16, -.018), (ir * .82, -.018), (ir * .82, .0), (r * .16, .0)], mat(0x77736e, .35, .9, 0, .5), (h * .05, 0, 0), seg=32, axis=X); m.box(.07, ir * .32, ir * .5, mat(0xb8281a, .4, .1), (h * .05, 0, -ir * .62), b=.012)
    m.lathe([(.001, -h * .70), (r * .2, -h * .70), (r * .24, -h * .45), (ir * .84, -h * .28), (ir - .045, -h * .28)], IRON, seg=24, axis=X)
def wheels(m):
    with relayer(m, 'wf'): wheel5(m, F['r'], F['w'])
    with relayer(m, 'wr'): wheel5(m, R['r'], R['w'])
def finish(m, lod):
    L = m.build(); L['body']['ao'] = np.maximum(L['body']['ao'], .60)
    q = L['trim']; x, y, z = np.abs(q['pos'][:, 0]), q['pos'][:, 1], q['pos'][:, 2]; k = (x < .72) & (y > .55) & (y < 1.29) & (z > -1.45) & (z < .64); q['ao'][k] = np.maximum(q['ao'][k], .80)
    for n in ('wf', 'wr'): w = Lite(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25)
    return L
def make(lod, only=None):
    m = Hog('hedgehog', A, lod); LIGHT[0] = lod; C = shell(m)
    cut_glass(m, C); cut_lines(m, C); cut_ends(m, C); C.apply()
    flare(m, C, AF, .085, .040, -.12, math.pi + .26, 40); flare(m, C, AR, .105, .050, -.20, math.pi - .01, 44)
    lining(m, C); thin_floor(m); m.bvh = C.bvh
    if only != 'shell': quills(m, C); rear(m, C); front(m, C); flanks(m, C); top(m, C); cabin(m); underneath(m)   # pieces are shot off from the last one: front bumper, rear bumper, quills
    if only:
        L = m.build(ao=0)
        for n in ('wf', 'wr'): w = Lite(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ao=0, ground=None, reach=.25)
        return L
    return finish(m, lod)
def placed(L): return place(L, F, R)
