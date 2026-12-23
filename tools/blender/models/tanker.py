"""Black Gold: a fifties American conventional turned into a flame-throwing fuel hauler."""
from parts import *
A = dict(z0=-3.5, z1=3.5, y1=2.75, w=1.28)
F = dict(x=1.0, z=2.35, r=.55, w=.34); R = dict(x=.92, z=-1.45, r=.55, w=.54); R2 = -2.62
VIEWS = [((4.6, 1.9, 6.4), (0, 1.15, .6), 36), ((-4.4, 2.6, -6.6), (0, 1.2, -.9), 36), ((8.6, 1.5, 0), (0, 1.3, 0), 44), ((1.7, 1.25, 5.9), (.25, 1.15, 2.9), 34),
         ((3.4, .5, 4.6), (.6, .9, 1.4), 44), ((2.6, 4.6, -3.2), (0, 2.0, -1.0), 48), ((-1.5, 1.5, -5.6), (0, 1.35, -3.3), 36), ((3.4, 1.7, 1.7), (.6, 1.55, .9), 46)]
ALLOY = mat(0xc9c8c4, .22, 1, 0, .6); LACQ = mat(0x151417, .22, .25, 0, .7); RED = mat(0xb3200f, .28, .2, 0, .7); BURNT = mat(0x6e4632, .42, .9, 0, .4)
TANK = ALLOY if os.environ.get('PV') else but(PAINT, region='S'); DISH = ALLOY if os.environ.get('PV') else but(PAINT, region='B')
TY, RX, RY = 1.80, 1.10, .765   # tank centre height and half axes

# ---- helpers ---------------------------------------------------------------------------------------
class Truck(Model):
    """Model that spends round segments by size: a truck has hundreds of small round parts."""
    def lathe(self, prof, m, p=(0, 0, 0), r=(0, 0, 0), seg=32, axis='y', **k): R = max(q[0] for q in prof); super().lathe(prof, m, p, r, min(seg, int(10 + R * 110)), axis, **k)
    def tube(self, pts, rad, m, seg=12, per=5, **k):
        R = max(rad) if isinstance(rad, (list, tuple)) else rad; super().tube(pts, rad, m, min(seg, int(5 + R * 130)), per=min(per, 5), **k)
    def add(self, bm, m, *a, **k):
        if not callable(m): return super().add(bm, m, *a, **k)
        bm.normal_update(); L = {} # m(face) -> material: one mesh, several materials
        for f in bm.faces: q = m(f); L.setdefault(self.slot(q), (q, set()))[1].add(f.index)
        T = self.hard.setdefault(q['layer'], bmesh.new()); n = len(T.verts)
        for q, keep in L.values(): c = bm.copy(); bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context='FACES'); super().add(c, q, *a, **k)
        T.verts.ensure_lookup_table(); bmesh.ops.remove_doubles(T, verts=T.verts[n:], dist=1e-5); bm.free()   # smooth across the paint seam
    def cushion(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), k=.35, sub=1): super().cushion(w, h, d, m, p, r, k, 1)
    def box(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), b=None, seg=1, **k): super().box(w, h, d, m, p, r, b if min(w, h, d) > .013 or b is None else 0, seg, **k)
def ogrid(m, P, q, ref, **k):
    """grid() turned so that its faces look away from ref (a point, or f(centre) -> outward vector)."""
    t = 0; cu, cv = k.get('close_u'), k.get('close_v'); ni, nj = len(P), len(P[0]); f = ref if callable(ref) else lambda c: c - Vector(ref)
    for i in range(ni if cv else ni - 1):
        for j in range(nj if cu else nj - 1): a, b, c, d = [Vector(P[u % ni][v % nj]) for u, v in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; t += (c - a).cross(d - b).dot(f((a + b + c + d) / 4))
    m.grid(P, q, flip=t < 0, **k)
def ring(m, path, prof, q, sub=1, closed=True, crease=None):
    """Sweep a closed profile [(out, z)] round a flat outline [(x, y)] in the xy plane."""
    n = len(path); P = []
    for i, (x, y) in enumerate(path):
        a, b = path[(i - 1) % n] if closed or i else path[0], path[(i + 1) % n] if closed or i < n - 1 else path[-1]; d = Vector((b[1] - a[1], a[0] - b[0])).normalized(); P.append([(x + d.x * o, y + d.y * o, z) for o, z in prof])
    c = Vector((sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)))
    def out(p):
        i = min(range(n), key=lambda i: (Vector(path[i]) - p.xy).length); a, b = path[i - 1], path[(i + 1) % n]; d = Vector((b[1] - a[1], a[0] - b[0])).normalized(); e = Vector(path[i]) + d * c.x; return p - Vector((e.x, e.y, c.y))
    ogrid(m, P, q, out, close_u=True, close_v=closed, sub=sub, crease=crease)
def ell(a, k=1., off=0.): return Vector((math.cos(a) * (RX * k + off), TY + math.sin(a) * (RY * k + off), 0))
def elln(a): return Vector((math.cos(a) / RX, math.sin(a) / RY, 0)).normalized()
def rivets(m, pn, q, r=.011, h=.006, seg=6):
    """Domed heads at [(point, normal)] in one mesh."""
    if m.lod: return
    bm = bmesh.new()
    for p, n in pn:
        p, n = Vector(p), Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); A = [bm.verts.new(p + (u * math.cos(i / seg * TAU) + v * math.sin(i / seg * TAU)) * r) for i in range(seg)]; t = bm.verts.new(p + n * h)
        for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], t))
    m.add(bm, q)
def perf(m, r, y0, y1, q, p=(0, 0, 0), n=18, slots=6, web=.28, t=0):
    """Slotted tube along y: rows of long holes, every other one shifted."""
    if m.lod: n, slots = 12, max(3, slots * 2 // 3)
    ys = [0] + [(i + e) / slots for i in range(slots) for e in (web / 2, 1 - web / 2)] + [1]; rows = len(ys) - 1; skip = lambda i, j: j % 2 and (i + j // 2) % 2
    bm = bmesh.new(); V = [[bm.verts.new((math.cos(i / n * TAU) * r, lerp(y0, y1, ys[j]), math.sin(i / n * TAU) * r)) for i in range(n)] for j in range(rows + 1)]
    for j in range(len(V) - 1):
        for i in range(n):
            if skip(i, j): continue
            bm.faces.new((V[j][i], V[j + 1][i], V[j + 1][(i + 1) % n], V[j][(i + 1) % n]))
    if not m.lod: m.sub(bm, 0, t)
    m.add(bm, q, p)
def louvre(m, p, n, h, w, q, d=.018):
    """Pressed vertical louvre on a panel at p with outward normal n (mostly x): opens rearwards."""
    n = Vector(n).normalized(); y = Vector((0, 1, 0)); f = n.cross(y).normalized(); f = f if f.z > 0 else -f; P = []
    for v, k in ((-.5, 0), (-.40, .8), (0, 1), (.40, .8), (.5, 0)): c = Vector(p) + y * v * h; P.append([c + f * w * .5 - n * .002, c + f * w * .1 + n * d * .55 * k, c - f * w * .42 + n * d * k])
    ogrid(m, P, q, lambda c: n, sub=1 - m.lod); c = Vector(p) - f * w * .47 + n * .004
    if not m.lod: m.add(slab(c, y * h * .40, n * d * .42), GAP)
def sign(m, s, text, size, q, p, r, **k):
    """text() inside sides(): stays readable on the mirrored flank."""
    with m.at(p, r, (s, 1, 1)): m.text(text, size, q, **k)
def slab(c, u, v):
    bm = bmesh.new(); w = u.cross(v).normalized() * .002; bmesh.ops.convex_hull(bm, input=[bm.verts.new(c + u * a + v * b + w * k) for a in (-1, 1) for b in (-1, 1) for k in (-1, 1)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def hexbolts(m, pn, q=STEEL, r=.011, h=.010):
    if m.lod: return
    bm = bmesh.new()
    for p, n in pn:
        p, n = Vector(p), Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); A = [[bm.verts.new(p + (u * math.cos(i / 6 * TAU) + v * math.sin(i / 6 * TAU)) * r * k + n * z) for i in range(6)] for k, z in ((1.05, 0), (.92, h))]
        for a, b in zip(A, A[1:]):
            for i in range(6): j = (i + 1) % 6; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(A[-1])
    m.add(bm, q)

# ---- bonnet ----------------------------------------------------------------------------------------
HZ = [1.66, 1.78, 1.84, 2.25, 2.7, 3.06, 3.12, 3.16]
hhw = keys((1.66, .76), (1.84, .715), (2.5, .535), (3.16, .375)); hsh = keys((1.66, 1.655), (2.4, 1.635), (3.16, 1.565))
def bonnet(m):
    def rg(z):
        w, s = hhw(z), hsh(z); return [(x, y, z) for x, y in ((0, .96), (w * .5, .96), (w * .9, .96), (w * 1.0, .975), (w * 1.005, 1.20), (w, s - .13), (w * .985, s - .035), (w * .925, s + .022), (w * .66, s + .066), (w * .30, s + .088), (0, s + .096))]
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        z = HZ[k]
        if d == 'u': return z in (1.78,) and j >= 4 or z == 3.12 and j >= 4
        return j == 5 and 1.78 <= z < 3.12
    def crease(k, j, d):
        if k in ('F', 'B'): return 0
        return {5: .3, 7: .25, 10: .35}.get(j, 0) if d == 'v' else .5 if HZ[k] in (1.66, 3.16) else 0
    TOP = but(PAINT, region='T'); m.shell([rg(z) for z in HZ], 3, 7, lambda k, j: TOP if k not in ('F', 'B') and j >= 7 else PAINT, groove, crease)
    top = lambda z: hsh(z) + .096
    m.tube([(0, top(z) + .002, z) for z in (1.80, 2.2, 2.7, 3.11)], .009, CHROME, seg=10)   # piano hinge
    if not m.lod:
        for i in range(26): z = 1.84 + i * .049; m.box(.026, .006, .012, STEEL, (0, top(z) + .001, z), b=0)
    def side(z, y): q, n = m.hit((3, y, z), (-1, 0, 0)); return q, n
    for s in m.sides():
        for b in (2.95, 2.56):
            for i in range(8): q, n = side(b - i * .046, 1.405); louvre(m, q, n, .175, .040, but(PAINT, region='S'))
        q0, n = side(2.00, 1.40); sign(m, s, 'BLAZE', .115, CHROME, q0 + n * .004, (0, math.atan2(n.x, n.z), 0), t=.012)
        P = [side(z, 1.27)[0] + side(z, 1.27)[1] * .004 for z in (1.80, 2.2, 2.7, 3.09)]; m.tube(P, .011, CHROME, seg=8, squash=(1, .6))
        for z in (1.86, 3.045): # over-centre latches
            q, n = side(z, hsh(z) - .085); a = math.atan2(n.x, n.z)
            with m.at(q + n * .008, (0, a, 0)): m.box(.030, .075, .012, CHROME, b=.004); m.box(.044, .020, .014, STEEL, (0, .042, 0), b=.004); m.cyl(.007, .05, STEEL, (0, -.028, .006), axis='x', seg=8)
        q, n = m.hit((.20, 9, 2.2), (0, -1, 0)); m.tube([q + Vector((0, 0, -.07)), q + Vector((0, .028, -.055)), q + Vector((0, .028, .055)), q + Vector((0, 0, .07))], .007, CHROME, seg=8, per=4)

def outline(w0, w1, y0, y1, up, r=.10, n=5):
    """Grille outline, clockwise seen from the front half on +x first: narrow foot w0, shoulders w1, arched top."""
    H = [(w0 - .05, y0), (w0, y0 + .05)] + [(lerp(w0, w1, t), lerp(y0 + .05, y1 - r, t)) for t in (.33, .66, 1)] + [(w1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in np.linspace(.35, math.pi / 2 - .15, n)] + [(w1 * .5, y1 + up * .62), (w1 * .22, y1 + up * .94), (0, y1 + up)]
    return [(0, y0)] + H + [(-x, y) for x, y in H[:-1]][::-1]
def grille(m):
    O = outline(.345, .385, .845, 1.60, .080); ring(m, O, [(.030, 3.10), (.034, 3.20), (.030, 3.255), (.012, 3.292), (-.018, 3.300), (-.040, 3.285), (-.046, 3.25), (-.046, 3.16), (-.03, 3.10)], CHROME, crease=lambda i, j, d: .3 if d == 'v' and j in (2, 4, 6) else 0)
    ring(m, [(x * 1.0, y) for x, y in O], [(.036, 3.105), (.044, 3.12), (.044, 3.155), (.036, 3.17), (.02, 3.17), (.02, 3.105)], but(PAINT, region='S'), sub=0)
    inner = lambda x: 1.60 + .080 * (1 - (x / .385) ** 2) - .045 - max(0, abs(x) - .28) * .55; m.plate([(-.33, .86), (.33, .86), (.35, 1.56), (.18, 1.63), (-.18, 1.63), (-.35, 1.56)], .02, GAP, (0, 0, 3.14), b=0)
    if not m.lod: # radiator core
        for i in range(30): m.box(.66, .004, .02, mat(0x3a2f26, .6, .6, 0, .4), (0, .88 + i * .0245, 3.158), b=0)
    n = 15
    for i in range(n):
        x = (i - (n - 1) / 2) * .0455; big = i == n // 2; r = .0135 if big else .0092; y1 = inner(x); m.tube([(x, .87, 3.262), (x, 1.2, 3.285 + (.012 if big else 0)), (x, y1, 3.262)], [r, r, r], CHROME, seg=8, per=5, squash=(1.9, 1))
    if m.lod: return
    for y in (1.06, 1.36): m.tube([(-.35, y, 3.235), (0, y, 3.25), (.35, y, 3.235)], .008, STEEL, seg=6)
    with m.at((0, 1.625, 3.302), (-.08, 0, 0)): # badge
        m.plate([(-.075, -.028), (.075, -.028), (.088, .0), (.05, .034), (0, .046), (-.05, .034), (-.088, 0)], .012, BRASS, b=.004); m.plate([(-.062, -.020), (.062, -.020), (.072, 0), (.042, .025), (0, .035), (-.042, .025), (-.072, 0)], .006, RED, (0, 0, .005), b=.002); m.text('BLAZE', .036, CHROME, (0, .002, .010), t=.006)
    # radiator cap: a chromed flame leaning back
    y = 1.705; m.lathe([(.05, 0), (.052, .014), (.036, .022), (.030, .04), (.040, .048), (.034, .062), (.001, .066)], CHROME, (0, y - .012, 3.17), seg=24)
    for q, l, a, w in ((0, .25, .75, .030), (-.012, .17, 1.05, .024), (.012, .15, .42, .022)): m.tube([(0, y + .04, 3.17), (0, y + .04 + l * .35 * math.cos(a * .5), 3.175 - l * .3 * math.sin(a * .5)), (0, y + .04 + l * .72 * math.cos(a), 3.17 - l * .72 * math.sin(a)), (0, y + .05 + l * math.cos(a * .75), 3.17 - l * math.sin(a * .85))], [w * .6, w, w * .55, .002], CHROME if q == 0 else BRASS, seg=10, per=5, squash=(1, .55))

def apron(m):
    """Louvred splash pan between grille, fenders and bumper."""
    X = [-.66, -.45, -.2, 0, .2, .45, .66]; ogrid(m, [[(x, y, z - .05 * (x / .6) ** 2) for x in X] for y, z in ((.90, 3.12), (.855, 3.265), (.80, 3.325), (.70, 3.345), (.46, 3.30))], LACQ, lambda c: Vector((0, .2, 1)), sub=1)
    for i in range(9): x = (i - 4) * .066; m.box(.014, .070, .020, GAP, (x, .765, 3.334 - .05 * (x / .6) ** 2), (-.2, 0, 0), b=0)

# ---- front fenders, lamps, bumper --------------------------------------------------------------------
frho = keys((-5, .965), (0, .975), (18, .97), (36, .885), (58, .765), (90, .700), (118, .715), (140, .80), (156, .885), (168, .90))
def fender(m):
    PA = but(PAINT, region='S'); C = Vector((0, F['r'], F['z'])); T = [-5, 3, 12, 21, 30, 39, 48, 57, 66, 76, 86, 96, 106, 116, 126, 136, 146, 155, 163, 168]; lip = []; rows = []
    for t in T:
        a = math.radians(t); d = Vector((0, math.sin(a), math.cos(a))); r = frho(t); k = r - .632; row = []; f = smooth(38, 12, t); inn = lerp(.44, .60, f)
        for x, q in ((inn - .012 * f, .30 * f + .02), (inn, .05 + .10 * f), (inn + .05, .012 + .02 * f), (.80, -.006), (.95, -.012), (1.08, -.004), (1.165, .022), (1.222, .30 * k + .02), (1.248, .62 * k), (1.246, k - .012), (1.238, k), (1.222, k - .004), (1.215, k * .7)): row.append(Vector((x, 0, 0)) + C + d * (r - q))
        rows.append(row); lip.append(row[10] + Vector((.001, 0, 0)))
    TOP = but(PAINT, region='T'); crown = lambda f: (lambda c: TOP if .62 < c.x < 1.17 and 42 < math.degrees(math.atan2(c.y - C.y, c.z - C.z)) < 131 else PA)(f.calc_center_median())
    for s in m.sides():
        ogrid(m, rows, crown, lambda c: Vector((max(0, c.x - .95) * 1.5, c.y - C.y, c.z - C.z)), sub=1, crease=lambda i, j, d: (.45 if d == 'v' and j in (9, 10) else .5 if d == 'u' and i in (0, len(T) - 1) else 0)); m.tube(lip, .0085, CHROME, seg=6, per=2)
        # inner arch, splash apron and brace
        ogrid(m, [[C + Vector((x, math.sin(math.radians(t)) * .665, math.cos(math.radians(t)) * .665)) for x in (.42, .80, 1.20)] for t in range(0, 181, 20)], LINING, lambda c: C - Vector((0, c.y, c.z)), sub=0)
        m.box(.03, .42, 1.30, BLACK, (.43, .93, 2.35), b=.006); m.tube([(.40, .86, 2.98), (.66, .90, 3.02), (.95, .98, 3.05)], .018, IRON, seg=8)
        # bullet headlamp on a cast stalk with a tie bar to the radiator shell, turn signal on the crown
        x, y, z = .92, 1.12, 3.40; headlamp(m, x, y, z, .118); m.lathe([(.001, -.40), (.03, -.392), (.075, -.35), (.115, -.26), (.136, -.15), (.141, -.05), (.138, -.03), (.12, -.03)], CHROME, (x, y, z), seg=36, axis='z')
        m.lathe([(.078, -.02), (.078, -.004), (.060, .012), (.038, .030), (.034, .09), (.050, .14)], CHROME, (x, .915, 3.19), (.80, 0, 0), seg=20); m.tube([(x - .09, y + .01, 3.24), (.62, 1.10, 3.215), (.40, 1.09, 3.20)], .014, CHROME, seg=10); m.tor(.028, .008, CHROME, (.425, 1.09, 3.20), axis='x', seg=16, seg2=6)
        m.tube([(x + .06, y + .135, 3.30), (x, y + .150, 3.32), (x - .06, y + .135, 3.30)], .010, CHROME, seg=8)
        with m.at((1.06, F['r'] + .70, 2.52), (-.28, 0, 0)): m.lathe([(.034, -.07), (.030, -.04), (.018, -.01), (.001, -.0)][::1], CHROME, (0, .03, -.01), seg=16, axis='z') ; m.lathe([(.040, -.07), (.044, -.02), (.040, .012), (.034, .012)], CHROME, (0, .032, 0), seg=20, axis='z'); m.lathe([(.036, .004), (.028, .022), (.001, .032)], AMBER, (0, .032, 0), seg=20, axis='z'); m.box(.03, .03, .05, CHROME, (0, 0, -.02), b=.008)
def bumper(m):
    pf = [(0, .150), (.020, .162), (.045, .150), (.052, .10), (.058, 0), (.052, -.10), (.045, -.150), (.020, -.162), (0, -.150), (.006, 0)]
    X = [-1.225, -1.222, -1.20, -1.155, -1.07, -.80, -.40, 0]; Z = [3.10, 3.20, 3.285, 3.34, 3.378, 3.415, 3.438, 3.445]; X += [-x for x in X[:-1]][::-1]; Z += Z[:-1][::-1]; P = []
    for i, (x, z) in enumerate(zip(X, Z)): a = Vector((X[max(i - 1, 0)], Z[max(i - 1, 0)])); b = Vector((X[min(i + 1, len(X) - 1)], Z[min(i + 1, len(X) - 1)])); d = (b - a).normalized(); P.append([(x - d.y * o, .62 + h, z + d.x * o) for o, h in pf])
    P[0] = [(x, y, z) for x, y, z in P[0]]; ogrid(m, P, CHROME, lambda c: Vector((c.x * .5, (c.y - .62) * 1.0, 1.)) , close_u=True, sub=1, crease=lambda i, j, d: .4 if d == 'v' and j in (1, 7) else .8 if d == 'u' and i in (0, 14) else 0)
    m.tube([(-1.1, .62, 3.432), (-.6, .62, 3.492), (0, .62, 3.508), (.6, .62, 3.492), (1.1, .62, 3.432)], .016, mat(0x151417, .4, .2), seg=8, squash=(1.5, .6)); spikes(m, [(x, .62, 3.497 - .055 * (x / 1.0) ** 2) for x in np.linspace(-1.0, 1.0, 7)], .20, .030, STEEL)
    for s in m.sides():
        m.box(.09, .13, .26, IRON, (.40, .66, 3.33), b=.012); hexbolts(m, [((.40 + dx, .62 + dy, 3.492 - .012 * (dx > 0)), (0, 0, 1)) for dx in (-.09, .09) for dy in (-.10, .10)], CHROME, .014, .012)
        m.tube([(.22, .52, 3.47), (.22, .50, 3.56), (.22, .43, 3.57), (.22, .41, 3.49)], .016, mat(0xb8281a, .4, .3), seg=10, per=5)
        lampbox(m, .15, .05, (1.0, .53, 3.452), AMBER, (0, .16, 0), d=.03)
        # flame thrower: jacketed barrel on a clamp, burnt bell, pilot burner, feed hose and tap
        with m.at((.63, .905, 3.36), (-.03, 0, 0)):
            m.tube([(0, 0, -.22), (0, 0, .24)], .040, IRON, seg=16)
            with m.at((0, 0, 0), (math.pi / 2, 0, 0)): perf(m, .056, -.04, .21, STEEL, n=16, slots=4)
            for z in (-.05, .22): m.lathe([(.056, -.014), (.066, -.010), (.066, .010), (.056, .014)], BRASS, (0, 0, z), seg=24, axis='z')
            m.lathe([(.040, .22), (.046, .25), (.074, .33), (.094, .385), (.100, .39), (.098, .398), (.088, .394), (.066, .34), (.040, .27), (.001, .26)], BURNT, seg=28, axis='z'); m.lathe([(.001, 0), (.018, 0), (.018, .05), (.010, .06), (.001, .06)], BRASS, (0, 0, .27), seg=12, axis='z')
            m.tube([(0, -.05, .02), (0, -.082, .10), (0, -.090, .30), (0, -.082, .385)], .009, BRASS, seg=8); m.lathe([(.010, .37), (.016, .385), (.016, .41), (.011, .41), (.001, .40)], BRASS, (0, -.082, 0), seg=12, axis='z'); m.lathe([(.001, .398), (.011, .405), (.014, .425), (.008, .46), (.001, .49)], mat(0xff8a20, .4, 0, 7, 0), (0, -.082, 0), seg=10, axis='z'); m.lathe([(.001, .40), (.005, .405), (.006, .43), (.001, .45)], mat(0x9ad0ff, .4, 0, 8, 0), (0, -.078, 0), seg=8, axis='z')
            if m.lod: continue
            m.box(.12, .030, .06, IRON, (0, -.055, .02), b=.008); m.box(.12, .030, .06, IRON, (0, -.055, -.10), b=.008); m.box(.05, .07, .14, IRON, (0, -.09, -.04), b=.008)
            m.lathe([(.05, 0), (.056, .01), (.056, .05), (.044, .062), (.001, .064)][::-1], BRASS, (0, 0, -.24), seg=20, axis='z'); m.cyl(.012, .06, STEEL, (0, .06, -.15), seg=10); m.box(.075, .012, .018, RED, (.02, .092, -.15), b=.004)
            m.tube([(0, 0, -.27), (0, .0, -.36), (-.06, -.08, -.44), (-.12, -.12, -.60)], .022, RUBBER, seg=10); m.cyl(.027, .03, BRASS, (0, 0, -.285), axis='z', seg=12)

# ---- cab -------------------------------------------------------------------------------------------
CZ = [.60, .64, .73, .80, 1.10, 1.38, 1.49, 1.58, 1.62]
sill, head = 1.735, 2.185
lean = lambda y: max(0, y - sill) * .44
def cab(m):
    def rg(z):
        f = smooth(1.15, 1.62, z); k = 1 - .035 * smooth(.70, .60, z) - .015 * smooth(1.5, 1.62, z); ins = .012 * smooth(.66, .60, z)
        L = [(0, .90), (.34, .90), (.64, .90), (.855, .90), (.955, .905)]; S = [(.985, .97), (1.0, 1.25), (1.0, 1.60), (.985, sill), (.915, head), (.885, 2.275), (.79, 2.365)]; T = [(.65, 2.402), (.42, 2.428), (.20, 2.438), (0, 2.442)]; q = []
        for i, (x, y) in enumerate(L + S + T):
            b = .085 * (1 - (x / 1.0) ** 2) * smooth(1.45, 1.62, z) if i > 11 else 0; b -= .04 * (1 - x ** 2) * smooth(.66, .60, z) if i > 11 else 0
            q.append((x * k, y - (ins * 2 if i > 10 else 0), z - lean(y) * f + b))
        return q
    def label(k, j):
        if k == 'F': c, r = j; return GLASS if r == 4 and c < 3 else PAINT
        if k == 'B': c, r = j; return GLASS if r == 4 and c < 2 else but(PAINT, region='T')
        z = CZ[k]; return GLASS if j == 8 and .80 <= z < 1.38 else PAINT
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        z = CZ[k]
        if d == 'u': return z in (.73, 1.49) and 5 <= j < 10
        return .73 <= z < 1.49 and j in (5, 10)
    def crease(k, j, d):
        if k == 'F': c, r = j; return .7 if d == 'v' and c == 0 and r >= 4 else .6 if r in (4, 5) and d == 'u' and c < 3 else .6 if d == 'v' and c == 3 and r == 4 else 0
        if k == 'B': c, r = j; return .5 if r in (4, 5) and d == 'u' and c < 2 or d == 'v' and c == 2 and r == 4 else 0
        z = CZ[k]
        if d == 'v': return {4: .4, 7: .45, 8: .6, 9: .6}.get(j, 0)
        return .7 if j == 8 and z in (.80, 1.38) else .25 if z in (.60, 1.62) else 0
    def cap(end, c, r, p):
        x, y, z = p; w = abs(x) / .97; y = [.905, .97, 1.25, 1.60, sill + .025, head + .01, 2.29, 2.37][r] if r else y
        if end == 'F': return x, y, 1.62 - lean(y) + (.13 * (1 - w) if r >= 4 else .13 * (1 - w ** 2))
        return x, y, .60 - .035 * (1 - w ** 2)
    m.shell([rg(z) for z in CZ], 4, 11, label, groove, crease, cap, gasket=(.0095, CHROME, .003))
    # split-screen bar, wipers, visor, marker lamps, horns, drip rails
    P = []
    for y in (sill + .01, 1.9, 2.05, head + .02): q, n = m.hit((.002, y, 9), (0, 0, -1)); P.append(q + n * .006)
    m.tube(P, .014, CHROME, seg=10, squash=(1, .8)); wiper(m, .10, .50, sill + .035, 1.98); wiper(m, -.50, -.10, sill + .035, 1.98)
    V = [[(x, y - .028 * (abs(x) / .9) ** 2 - .05 * max(0, abs(x) - .8), z - .10 * (x / .95) ** 2) for x in (-.97, -.90, -.6, -.2, 0, .2, .6, .90, .97)] for y, z in ((2.325, 1.44), (2.318, 1.60), (2.275, 1.78), (2.205, 1.90), (2.180, 1.90))]; ogrid(m, V, LACQ, lambda c: Vector((0, 1, .3)), sub=1, thick=.014, crease=lambda i, j, d: .5 if d == 'u' and i in (3, 4) else 0)
    m.tube([(x, 2.180 - .028 * (abs(x) / .9) ** 2 - .05 * max(0, abs(x) - .8), 1.90 - .10 * (x / .95) ** 2) for x in (-.97, -.90, -.6, -.2, 0, .2, .6, .90, .97)], .010, CHROME, seg=8, per=4)
    for s in m.sides():
        for x in (.22, .74): m.tube([(x, 2.245, 1.80 - .1 * x * x), (x, 2.20, 1.62), (x, 2.215, 1.50)], .008, CHROME, seg=6)
        m.tube([(.905, 2.262, .64), (.897, 2.268, 1.1), (.893, 2.262, 1.36)], .011, CHROME, seg=8, squash=(.7, 1.2))
    for s in m.sides(): m.plate([(-1.44, 2.262), (-1.78, 2.170), (-1.72, 2.150), (-1.42, 2.19)], .010, LACQ, (.895, 0, 0), (0, math.pi / 2, 0), b=.003)
    for x in (-.70, -.35, 0, .35, .70):
        q, n = m.hit((x, 9, 1.375), (0, -1, 0))
        with m.at(q + Vector((0, .004, 0)), (0, 0, 0)): m.lathe([(.001, -.10), (.020, -.095), (.036, -.06), (.043, -.01), (.043, .012), (.036, .014)], CHROME, (0, .026, 0), (.06, 0, 0), seg=20, axis='z'); m.lathe([(.037, .006), (.030, .026), (.014, .036), (.001, .038)], AMBER, (0, .026, 0), seg=16, axis='z'); m.box(.05, .016, .10, CHROME, (0, 0, -.03), b=.006)
    for s in m.sides(): # air horns lying on the roof beside the launcher
        q, n = m.hit((.56, 9, .95), (0, -1, 0)); L = 1.0 if s > 0 else .8; y = q.y + .075
        m.lathe([(.001, -.30 * L), (.030, -.295 * L), (.034, -.26 * L), (.020, -.235 * L), (.017, -.1), (.023, .06), (.042, .15), (.078, .215), (.086, .22), (.082, .226), (.070, .212), (.030, .12), (.001, .10)], CHROME, (.60, y, 1.05), seg=28, axis='z')
        for z in (.90, 1.09): m.box(.022, .075, .022, CHROME, (.60, y - .045, z), b=.004)
    # launcher plinth
    for s in m.sides():
        for z in (.74, 1.26): m.tube([(.33, 2.405, z), (.33, 2.565, z)], .020, STEEL, seg=10); m.cyl(.036, .012, IRON, (.33, 2.425, z), seg=14)
        m.tube([(.33, 2.44, .75), (.33, 2.56, 1.25)], .012, STEEL, seg=8)
    m.box(.80, .035, .70, mat(0x34373a, .45, .8), (0, 2.590, 1.0), b=.010); m.lathe([(.36, 0), (.36, .012), (.31, .016)], STEEL, (0, 2.606, 1.0), seg=32); hexbolts(m, [((sx * x, 2.608, 1.0 + sz * .31), (0, 1, 0)) for sx in (-1, 1) for sz in (-1, 1) for x in (.10, .36)], CHROME)
    # doors: handle, hinges, quarter light, tall mirrors, grab rail
    for s in m.sides():
        q, n = m.hit((3, 1.50, .84), (-1, 0, 0)); x = q.x; m.lathe([(.001, .010), (.030, .008), (.034, 0)][::-1], CHROME, (x, 1.50, .82), seg=20, axis='x'); m.tube([(x + .004, 1.50, .82), (x + .040, 1.50, .835), (x + .044, 1.495, .90), (x + .038, 1.49, .98)], [.013, .013, .011, .008], CHROME, seg=10)
        for y in (1.10, 1.55): q, n = m.hit((3, y, 1.50), (-1, 0, 0)); m.cyl(.015, .10, CHROME, (q.x + .008, y, 1.492), seg=12); m.box(.010, .055, .10, CHROME, (q.x + .003, y, 1.44), b=.003); m.box(.010, .055, .05, CHROME, (q.x + .003, y, 1.525), b=.003)
        a, b = [m.hit((3, y, 1.24), (-1, 0, 0))[0] for y in (sill + .02, head - .01)]; m.tube([a, b], .009, CHROME, seg=8)
        M = Vector((1.235, 1.90, 1.50)); m.box(.15, .36, .035, LACQ, M, (0, .10, 0), b=.014, seg=3); m.box(.128, .335, .006, mat(0xaebcc4, .03, 1, 0, .1), M + Vector((-.002, 0, -.019)), (0, .10, 0), b=.002)
        m.tube([(.985, 1.68, 1.44), (1.10, 1.665, 1.48), (1.235, 1.685, 1.508), (1.255, 1.90, 1.525), (1.235, 2.115, 1.508), (1.08, 2.14, 1.44), (.92, 2.14, 1.38)], .010, CHROME, seg=8, per=5)
        m.tube([(1.005, 1.02, .665), (1.045, 1.04, .665), (1.045, 1.56, .665), (1.0, 1.58, .665)], .012, CHROME, seg=8, per=4)
        q, n = m.hit((3, 1.47, 1.05), (-1, 0, 0))
    # interior
    if m.lod: m.box(1.7, .6, .10, DASH, (0, 1.42, 1.5)); m.box(1.6, .6, .2, mat(0x5a1712, .5, 0, 0, .3), (0, 1.55, .74)); m.sph(.15, mat(0xf2e8d2, .16), (.46, 2.0, .92), seg=16); m.box(.24, .07, .02, mat(0x07090c, .05, .4), (.46, 2.0, 1.065)); m.box(.42, .6, .28, mat(0xc4481c, .85), (.46, 1.58, .90)); return
    m.box(1.86, .03, .96, CLOTH, (0, .95, 1.08)); m.box(1.80, .55, .10, DASH, (0, 1.42, 1.55), b=.03); m.cushion(1.78, .12, .26, DASH, (0, 1.70, 1.50), k=.4, sub=1); TAN = mat(0xa08a6a, .8, 0, 0, .3); m.box(1.50, .02, .60, TAN, (0, 2.315, .98)); m.box(1.78, .75, .02, TAN, (0, 1.30, .64))
    m.cushion(1.60, .17, .46, mat(0x5a1712, .5, 0, 0, .3), (0, 1.29, .92), k=.4, sub=1); m.cushion(1.60, .52, .15, mat(0x5a1712, .5, 0, 0, .3), (0, 1.60, .74), (-.12, 0, 0), k=.4, sub=1); driver(m, (.46, 1.28, .92), 0xc4481c, 0xf2e8d2, 0xb3200f, wheel=(0, .34, .46), wr=.22, tilt=-.75)
    for x in (.30, .46, .62): m.lathe([(.040, .0085), (.001, .0095)], mat(0xffc070, .5, 0, 2.6, 0), (x, 1.60, 1.485), (0, math.pi, 0), seg=16, axis='z')
    m.box(.62, .012, .012, mat(0xffb060, .5, 0, 3.2, 0), (.46, 1.672, 1.40), b=0)   # lit instruments, hooded strip over them
    for i, x in enumerate((.30, .46, .62)): m.lathe([(.045, 0), (.050, .006), (.045, .012), (.040, .010), (.001, .008)], CHROME, (x, 1.60, 1.485), (0, math.pi, 0), seg=16, axis='z')
    m.tube([(.08, .96, 1.25), (.10, 1.35, 1.22), (.10, 1.52, 1.12)], .011, CHROME, seg=8); m.sph(.030, BLACK, (.10, 1.53, 1.115), seg=12)

# ---- stacks, saddle tanks, frame ----------------------------------------------------------------------
def chassis(m):
    CH = mat(0x1b1b1d, .45, .4, 0, .9)
    for s in m.sides():
        for y in (.75, .93): m.box(.10, .016, 6.36, CH, (.40, y, -.14), b=.004)
        m.box(.016, .18, 6.36, CH, (.445, .84, -.14), b=.004)
        if not m.lod: hexbolts(m, [((.453, y, z), (1, 0, 0)) for z in np.arange(-.5, .5, .25) for y in (.80, .88)], STEEL, .009, .007)
        # stack: elbow from the frame, chromed riser, perforated guard, curved tip
        x, z = 1.12, .36; m.tube([(.43, .80, .20), (.60, .80, .20), (.86, .80, .22), (1.08, .84, .32), (x, .98, z), (x, 1.16, z)], .055, BURNT, seg=14, cap=False); m.lathe([(.050, 0), (.082, .015), (.082, .055), (.090, .06), (.090, .075), (.066, .085)], CHROME, (x, 1.12, z), seg=28)
        m.tube([(x, 1.18, z), (x, 2.72, z)], .070, CHROME, seg=20, cap=False); exhaust(m, [(x, 2.70, z), (x + .004, 2.82, z - .004), (x + .035, 3.0, z - .05)], .070, CHROME, per=5); perf(m, .100, 1.30, 2.28, CHROME, (x, 0, z), n=20, slots=9)
        for y in (1.30, 2.28): m.lathe([(.072, -.016), (.106, -.016), (.106, .016), (.072, .016)], CHROME, (x, y, z), seg=28)
        for y in (1.42, 2.16): m.lathe([(.104, -.014), (.108, -.010), (.108, .010), (.104, .014)], STEEL, (x, y, z), seg=28); m.tube([(x - .05, y, z + .07), (.91, y, .64)], .013, STEEL, seg=8)
        # saddle tank with straps, cap and tread steps
        X, Y = .965, .70; m.lathe([(.001, -.455), (.12, -.452), (.215, -.436), (.250, -.405), (.262, -.375), (.262, .375), (.250, .405), (.215, .436), (.12, .452), (.001, .455)], ALLOY, (X, Y, .955), seg=48, axis='z')
        for z0 in (-.25, .25): m.lathe([(.262, -.030), (.272, -.026), (.272, .026), (.262, .030)], CHROME, (X, Y, .955 + z0), seg=48, axis='z'); m.lathe([(.271, -.010), (.275, -.008), (.275, .008), (.271, .010)], RUBBER, (X, Y, .955 + z0), seg=32, axis='z') if 0 else None; m.cyl(.012, .08, STEEL, (X - .05, Y + .270, .955 + z0), axis='x', seg=8); m.box(.13, .41, .05, CH, (.51, Y - .075, .955 + z0), b=.006); m.box(.30, .05, .05, CH, (.70, Y - .255, .955 + z0), b=.006)
        m.lathe([(.05, 0), (.062, .004), (.062, .032), (.052, .040), (.001, .042)], CHROME, (X + .165, Y + .195, 1.22), (0, 0, -.72), seg=24)
        for y, x0, w in ((Y + .285, X, .33), (Y - .02, X + .30, .12)):
            m.box(w, .018, .62 if y > Y else .42, mat(0x8f9294, .36, .9), (x0, y, .955), b=.004)
            if not m.lod:
                for i in range(13 if y > Y else 9): m.box(w * .86, .006, .010, ALLOY, (x0, y + .011, .955 + (i - (6 if y > Y else 4)) * .045), (0, .35 if i % 2 else -.35, 0), b=0)
            for z0 in (-.17, .17): m.box(.03, .05, .03, CH, (x0 - w * .3, y - .025, .955 + z0), b=.004)
    # centre section between saddle tanks and bogie: locker, air tanks
    for s in m.sides():
        with m.at((.84, .78, -.36)):
            m.box(.62, .40, .56, mat(0xa9abab, .30, .95), b=.014, seg=3); m.box(.010, .33, .49, mat(0xb9bbbb, .24, .95), (.312, 0, 0), b=.004)
            if not m.lod: # diamond tread on the lid
                for i in range(5):
                    for j in range(8): m.box(.006, .007, .042, mat(0xc6c8c8, .22, 1), (.318, -.13 + i * .065, -.20 + j * .057), (.8 if (i + j) % 2 else -.8, 0, 0), b=0)
            for z in (-.16, .16): m.box(.018, .06, .035, CHROME, (.322, .10, z), b=.005); m.box(.014, .02, .07, STEEL, (.318, -.165, z), b=.003)
            m.box(.64, .012, .58, mat(0xb9bbbb, .24, .95), (0, .204, 0), b=.004)
        m.box(.10, .06, .05, CH, (.50, .80, -.20), b=.005); m.box(.10, .06, .05, CH, (.50, .80, -.52), b=.005)
    for x in (-.17, .17) if not m.lod else (): m.lathe([(.001, -.30), (.07, -.285), (.10, -.24), (.10, .24), (.07, .285), (.001, .30)], RED, (x, .62, .25), seg=24, axis='z')
    m.cushion(.46, .52, .95, IRON, (0, .92, 2.60), k=.2, sub=1); m.cushion(.42, .34, .70, IRON, (0, .74, 1.75), k=.2, sub=1); m.box(.9, .05, .30, IRON, (0, .62, 3.10), b=.01)   # engine, gearbox, crossmember
    underbody(m, F, R, .60, .90, -3.2, 3.0, R2)
    for s in m.sides() if not m.lod else (): # leaf packs, kingpins, brake pots
        for z, L in ((F['z'], .52), ((R['z'] + R2) / 2, .74)):
            for i in range(3 if not m.lod else 1): k = 1 - i * .24; m.tube([(.525, .60 + .10 - i * .016 + .05 * (1 - 0), z - L * k), (.525, .585 - i * .016, z), (.525, .60 + .10 - i * .016 + .05, z + L * k)], .015, IRON, seg=6, per=4, squash=(.5, 2.0))
        for z in (R['z'], R2): m.lathe([(.001, -.06), (.07, -.055), (.082, -.02), (.082, .02), (.07, .055), (.001, .06)], IRON, (.42, .66, z - .17), seg=16, axis='z')
        if not m.lod: spring(m, (.50, .56, F['z'] + .16), (.44, .94, F['z'] + .10), .045, turns=3)

# ---- tank ------------------------------------------------------------------------------------------
def tank(m):
    n = 36; an = [i / n * TAU for i in range(n)]; fine = an if m.lod else [i / 72 * TAU for i in range(72)]; row = lambda z, k: [ell(a, k) + Vector((0, 0, z)) for a in an]
    BZ = [-3.13, -2.86, -1.64, -.42, .10]
    row = lambda z, k: [ell(a, k) + Vector((0, 0, z)) for a in fine]; ogrid(m, [row(z, 1) for z in (-3.20, -3.13, -1.70, .08, .13)], TANK, lambda c: Vector((c.x, (c.y - TY) * 1.9, 0)), close_u=True, sub=0)
    for sgn, z0, q in ((-1, -3.20, DISH), (1, .13, ALLOY)):
        P = [row(z0 + sgn * d, k) for d, k in ((0, 1), (.075, .945), (.148, .70), (.172, .02))] if sgn > 0 else [row(z0 + sgn * d, k) for d, k in ((0, 1), (.025, .992), (.052, .972), (.080, .935), (.106, .875), (.128, .79), (.148, .66), (.162, .47), (.170, .24), (.172, .02))]; ogrid(m, P, q, lambda c: Vector((c.x * .2, (c.y - TY) * .2, sgn)), close_u=True, sub=0)
        ogrid(m, [[ell(a, 1, o) + Vector((0, 0, z0 + d)) for a in fine] for d, o in ((-.022, -.004), (-.022, .014), (.022, .014), (.022, -.004))], CHROME, lambda c: Vector((c.x, (c.y - TY) * 1.9, 0)), close_u=True, sub=0)
    for z in BZ[1:-1]: # weld bands with a double row of rivets
        ogrid(m, [[ell(a, 1, o) + Vector((0, 0, z + d)) for a in fine] for d, o in ((-.046, -.003), (-.042, .009), (.042, .009), (.046, -.003))], mat(0xaeada8, .30, 1, 0, .7), lambda c: Vector((c.x, (c.y - TY) * 1.9, 0)), close_u=True, sub=0)
        rivets(m, [(ell(a, 1, .008) + Vector((0, 0, z + d)), elln(a)) for a in np.arange(72) / 72 * TAU if math.sin(a) > -.55 for d in (-.026, .026)], ALLOY, .010, .007)
    rivets(m, [(ell(a, 1, -.001) + Vector((0, 0, z)), elln(a)) for a in np.arange(80) / 80 * TAU if math.sin(a) > -.62 for z in (-3.15, .08)], ALLOY, .009, .006)
    # cradles
    for z in (-2.95, -2.03, -.80, .02):
        P = [ell(-math.pi / 2 + t, 1, .004) for t in np.linspace(-.52, .52, 9)]; m.plate([(p.x, p.y) for p in P] + [(.50, .94), (-.50, .94)], .05, mat(0x1b1b1d, .45, .4), (0, 0, z), b=.006)
        for s in m.sides(): m.box(.14, .02, .14, mat(0x1b1b1d, .45, .4), (.42, .945, z), b=.004)
    # catwalk: side rails, gratings, handrails, three manlids
    top = lambda x: TY + RY * math.sqrt(1 - (x / RX) ** 2); Y = 2.585; z0, z1 = -3.05, .06; STP = mat(0x9a9c9d, .38, .9)
    for s in m.sides():
        for x in (.27, .47): m.box(.012, .045, z1 - z0, STP, (x, Y, (z0 + z1) / 2), b=.003)
        if not m.lod:
            for i in range(47): m.box(.19, .022, .008, STP, (.37, Y + .006, z0 + .03 + i * .0655), b=0)
            for x in (.32, .37, .42): m.box(.006, .020, z1 - z0, STP, (x, Y + .004, (z0 + z1) / 2), b=0)
        else: m.box(.19, .02, z1 - z0, STP, (.37, Y, (z0 + z1) / 2))
        for z in np.linspace(z0 + .12, z1 - .12, 5): h = Y - top(.37); m.box(.20, .02, .04, STP, (.37, Y - .03, z), b=0); m.box(.02, h + .06, .04, STP, (.30, Y - h / 2 - .02, z), b=0); m.box(.02, h + .10, .04, STP, (.45, Y - h / 2 - .04, z), b=0)
        m.tube([(.49, Y - .04, z1 - .02), (.49, Y + .20, z1 - .06), (.49, Y + .235, z1 - .20), (.49, Y + .235, z0 + .25), (.49, Y + .20, z0 + .07), (.49, Y - .04, z0 + .03)], .015, CHROME, seg=10, per=5)
        for z in np.linspace(z0 + .75, z1 - .75, 3): m.tube([(.49, Y - .04, z), (.49, Y + .235, z)], .012, CHROME, seg=8); m.sph(.020, CHROME, (.49, Y + .235, z), seg=10)
    for z in (-2.62, -1.50, -.38):
        y = top(0) - .02; m.lathe([(.20, 0), (.20, .05), (.235, .055), (.235, .072), (.20, .074)], STP, (0, y, z), seg=36); m.lathe([(.225, 0), (.228, .014), (.19, .030), (.10, .044), (.001, .048)], ALLOY, (0, y + .075, z), seg=36); hexbolts(m, [((.216 * math.cos(a), y + .088, z + .216 * math.sin(a)), (0, 1, 0)) for a in np.arange(12) / 12 * TAU], STEEL, .011, .012)
        if m.lod: continue
        m.tor(.075, .010, RED, (0, y + .165, z), seg=24, seg2=6); m.cyl(.013, .07, STEEL, (0, y + .14, z), seg=10)
        for i in range(3): a = i * TAU / 3; m.tube([(0, y + .165, z), (math.cos(a) * .075, y + .165, z + math.sin(a) * .075)], .006, RED, seg=6)
        m.tube([(.05, y + .095, z + .16), (.05, y + .14, z + .165), (-.05, y + .14, z + .165), (-.05, y + .095, z + .16)], .007, CHROME, seg=6, per=3)
    m.tube([(0, top(0) + .03, -.62), (0, top(0) + .03, -1.26)], .022, BRASS, seg=10); m.tube([(0, top(0) + .03, -1.74), (0, top(0) + .03, -2.38)], .022, BRASS, seg=10)
    # rear ladder that bends over onto the catwalk
    X = .575
    for s in (-.105, .105): m.tube([(X + s, .690, -3.47), (X + s, 1.4, -3.47), (X + s, 2.36, -3.47), (X + s * 1.0, 2.62, -3.42), (X + s, 2.70, -3.25), (X + s, 2.64, -3.05), (X + s, 2.50, -3.0)], .014, CHROME, seg=10, per=5)
    for i in range(8): y = .92 + i * .205; m.tube([(X - .105, y, -3.47), (X + .105, y, -3.47)], .012, CHROME, seg=8)
    for s in (-.105, .105): m.box(.06, .010, .07, STEEL, (X + s, .692, -3.47), b=.002); m.lathe([(.020, 0), (.020, .030), (.014, .034)], STEEL, (X + s, .696, -3.47), seg=14)
    for y in (.955, 1.95):
        for s in (-.105, .105): m.tube([(X + s, y, -3.47), (X + s, y, -3.33 if y > 1 else -3.40)], .010, CHROME, seg=6)
    m.box(.36, .02, .22, STP, (.60, Y - .0, -3.03), b=.004); m.box(.02, .13, .18, STP, (.70, Y - .07, -3.03), b=.003)
    if m.lod: return
    # belly pipework
    for z in (-2.62, -1.50, -.38): m.tube([(.0, TY - RY + .02, z), (0, .86, z)], .045, STEEL, seg=12); m.lathe([(.045, -.012), (.075, -.012), (.075, .012), (.045, .012)], STEEL, (0, .90, z), seg=20)
    m.tube([(0, .86, -.38), (0, .86, -3.30)], .045, STEEL, seg=12)

def bogie(m):
    """Scalloped rear fenders over the tandem, mud flaps, lamp bar."""
    PA = LACQ; r0 = .655; zs = [R['z'], R2]; path = []
    path += [(-.70, .70)]
    for z in zs: lim = math.radians(18 if z == zs[0] else 0); mid = math.acos((zs[0] - zs[1]) / 2 / r0); a0, a1 = (math.radians(26), math.pi - mid) if z == zs[0] else (mid, math.radians(172)); path += [(z + math.cos(a) * r0, R['r'] + math.sin(a) * r0) for a in np.linspace(a0, a1, 9)]
    rows = []; edge = []; k = len(path)
    for i, (z, y) in enumerate(path):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, k - 1)]); d = (b - a).normalized(); n = Vector((d.y, -d.x)); n = -n if n.dot(Vector((z + 2.03, y - .3))) < 0 else n; sec = ((.62, -.008), (.74, -.010), (.95, -.010), (1.13, -.004), (1.205, .012), (1.243, .045), (1.250, .085), (1.244, .100), (1.232, .095)); rows.append([(x, y - n.y * o, z - n.x * o) for x, o in sec]); edge.append((1.248, y - n.y * .092, z - n.x * .092))
    dip = [i for i in range(k) if i and (path[i][0] - path[i - 1][0]) ** 2 + (path[i][1] - path[i - 1][1]) ** 2 < 1e-6]; keep = [i for i in range(k) if i not in dip]; rows = [rows[i] for i in keep]; edge = [edge[i] for i in keep]; vi = min(range(8, 12), key=lambda i: rows[i][2][1])
    for s in m.sides():
        ogrid(m, rows, PA, lambda c: Vector((max(0, c.x - 1.) * 2, .5, 0)), sub=1, crease=lambda i, j, d: .7 if d == 'u' and i == vi else .5 if d == 'v' and j in (6, 7) else 0); m.tube(edge, .009, CHROME, seg=6, per=2)
        for z in (R['z'], R2): m.tube([(.48, .95, z), (.56, 1.12, z), (.612, 1.195, z)], .014, IRON, seg=8)
        m.box(.50, .635, .012, RUBBER, (.93, .5425, -3.32), b=.004); m.tube([(.44, .86, -3.29), (1.17, .86, -3.29)], .022, IRON, seg=10); m.box(.50, .045, .010, STEEL, (.93, .835, -3.331), b=.003); hexbolts(m, [((.93 + dx, .835, -3.336), (0, 0, -1)) for dx in (-.20, -.07, .07, .20)], CHROME, .010, .008)
        for x in (.60, 1.05): m.box(.05, .10, .10, IRON, (x, .895, -3.335), b=.006)
        sign(m, s, 'BLAZE', .100, mat(0xd8d2c4, .6), (.93, .340, -3.328), (0, math.pi, 0), t=.004); m.box(.50, .030, .02, CHROME, (.93, .245, -3.33), b=.005)
    m.box(2.18, .13, .05, mat(0x1b1b1d, .4, .4), (0, .95, -3.40), b=.010)
    for s in m.sides():
        for x, g in ((1.0, TAILL), (.875, TAILL), (.75, AMBER)):
            with m.at((x, .95, -3.428), (0, math.pi, 0)): m.lathe([(.046, -.01), (.056, 0), (.056, .018), (.049, .026), (.045, .016)], CHROME, seg=24, axis='z'); m.lathe([(.047, .008), (.040, .022), (.022, .030), (.001, .032)], g, seg=20, axis='z')
    m.box(.30, .10, .012, IRON, (-.665, .865, -3.424), b=.003); plate(m, (-.665, .795, -3.436), 'BLAZE 451', (0, math.pi, 0), w=.37, h=.10)
    if m.lod: return
    m.box(.20, .20, .12, IRON, (0, .72, -3.28), b=.012)

# ---- pieces that can be shot off ----------------------------------------------------------------------
def parts(m):
    L = lambda q, n: but(q, layer='part:' + n); V = 'valves'; ST = L(mat(0xa4a6a7, .32, .95), V)
    y, z = 1.02, -3.44 # valve cabinet: open steel box, three valves with hand wheels, gauges, hose
    for sx in (-1, 1): m.box(.018, .46, .22, ST, (sx * .37, y, z), b=.004)
    m.box(.758, .018, .22, ST, (0, y + .23, z), b=.004); m.box(.758, .018, .22, ST, (0, y - .23, z), b=.004); m.box(.74, .44, .012, L(mat(0x3a3c3e, .5, .6), V), (0, y, z + .10), b=.003); m.plate([(-.40, 0), (.40, 0), (.40, .012), (-.40, .012)], .28, ST, (0, y + .238, z - .02), (-.06, 0, 0), b=.003)
    for x in (-.23, 0, .23):
        m.lathe([(.040, 0), (.040, .03), (.062, .034), (.062, .052), (.046, .056), (.046, .12), (.056, .124), (.056, .150), (.040, .150), (.036, .11), (.001, .11)], L(BRASS, V), (x, y - .11, z + .08), (0, math.pi, 0), seg=24, axis='z'); m.cyl(.018, .16, L(BRASS, V), (x, y - .02, z + .02), seg=12)
        with m.at((x, y + .06, z + .02), (-1.35, 0, 0)):
            m.tor(.062, .009, L(RED, V), seg=26, seg2=8); m.cyl(.016, .025, L(RED, V), seg=12)
            for i in range(4): a = i * math.pi / 2 + .4; m.tube([(0, 0, 0), (math.cos(a) * .062, 0, math.sin(a) * .062)], .006, L(RED, V), seg=6)
    for x in (-.115, .115): m.lathe([(.040, 0), (.044, .012), (.038, .020), (.034, .014), (.001, .013)], L(CHROME, V), (x, y + .15, z + .096), (0, math.pi, 0), seg=24, axis='z'); m.lathe([(.034, .014), (.001, .0145)], L(mat(0xeee8d8, .4), V), (x, y + .15, z + .096), (0, math.pi, 0), seg=20, axis='z'); m.box(.003, .026, .003, L(RED, V), (x + .006, y + .158, z + .078), (0, 0, .5), b=0)
    H = [Vector((x, yy, zz)) for x, yy, zz in ((.23, y - .11, z - .07), (.232, y - .115, z - .125), (.262, y - .15, z - .165), (.268, y - .215, z - .178), (.19, y - .285, z - .172), (.06, y - .318, z - .165), (-.09, y - .316, z - .165), (-.21, y - .28, z - .172), (-.275, y - .21, z - .178), (-.264, y - .148, z - .165), (-.232, y - .115, z - .125), (-.23, y - .11, z - .07))]; C = [] # loading hose, hangs in one bow
    for i in range(len(H) - 1):
        q = [H[max(0, i - 1)], H[i], H[i + 1], H[min(len(H) - 1, i + 2)]]; C += [.5 * (2 * q[1] + (q[2] - q[0]) * u + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * u * u + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * u ** 3) for u in (0, .25, .5, .75)]
    m.tube((C + [H[-1]])[::3 if m.lod else 1], .026, L(RUBBER, V), seg=14, straight=True)
    for x in (-.23, .23): m.lathe([(.030, 0), (.036, .006), (.036, .04), (.030, .046)], L(BRASS, V), (x, y - .11, z - .115), seg=18, axis='z')
    S = 'sign' # flammable diamond on brackets
    with m.at((-.10, 1.80, -3.415), (0, math.pi, 0)):
        with m.at(r=(0, 0, math.pi / 4)): m.box(.46, .46, .012, L(mat(0xe7dfca, .45), S), b=.004); m.box(.41, .41, .014, L(mat(0xb3200f, .4), S), (0, 0, .001), b=.003)
        m.plate([(-.045, -.065), (.045, -.065), (.082, -.025), (.090, .025), (.072, .075), (.058, .045), (.045, .085), (.020, .140), (-.022, .190), (-.012, .125), (-.036, .080), (-.055, .105), (-.082, .045), (-.090, -.005), (-.075, -.040)], .006, L(mat(0xf3ead2, .5), S), (0, -.01, .011), b=0); m.plate([(-.026, -.052), (.026, -.052), (.042, -.020), (.030, .015), (.010, .052), (-.004, .020), (-.022, .032), (-.040, -.012)], .004, L(mat(0xb3200f, .4), S), (0, -.01, .0145), b=0)
        m.box(.16, .016, .006, L(mat(0xf3ead2, .5), S), (0, -.085, .011), b=.001); m.text('3', .11, L(mat(0xf3ead2, .5), S), (0, -.17, .011), t=.006)
        rivets(m, [((math.cos(a) * .275, math.sin(a) * .275, .006), (0, 0, 1)) for a in (0, math.pi / 2, math.pi, -math.pi / 2)], L(STEEL, S), .012, .007); m.box(.05, .30, .06, L(IRON, S), (0, 0, -.035), b=.006)
    B = 'step' # rear bumper with grip treads, hazard tape and hooks
    m.box(2.36, .15, .10, L(mat(0x1d1d1f, .42, .5), B), (0, .60, -3.50), b=.014, seg=3); m.box(2.30, .012, .13, L(STEEL, B), (0, .682, -3.49), b=.003)
    for i in range(14): m.plate([(-.045, -.055), (.005, -.055), (.045, .055), (-.005, .055)], .004, L(mat(0xe0a51c if i % 2 else 0xe8e2d2, .5), B), (-1.08 + i * .166, .60, -3.552), (0, math.pi, 0), b=0)
    for s in m.sides(): m.box(.07, .20, .16, L(IRON, B), (.42, .70, -3.44), b=.008); m.tube([(.30, .55, -3.55), (.30, .52, -3.62), (.30, .45, -3.62), (.30, .43, -3.56)], .016, L(RED, B), seg=10, per=5); hexbolts(m, [((.42 + dx, .60 + dy, -3.553), (0, 0, -1)) for dx in (-.04, .04) for dy in (-.05, .05)], L(STEEL, B))
def pedestal(m):
    """Seat for the gatling on the right fender: the gun's cradle bottom is at y 1.48."""
    x, z = -.86, 2.60; q = mat(0x34373a, .45, .8); m.lathe([(.13, 1.215), (.13, 1.250), (.085, 1.275), (.060, 1.30), (.060, 1.42), (.085, 1.445), (.085, 1.465)], q, (x, 0, z), seg=28); m.box(.24, .022, .34, q, (x, 1.472, z), b=.006); hexbolts(m, [((x + .108 * math.cos(a), 1.250, z + .108 * math.sin(a)), (0, 1, 0)) for a in np.arange(8) / 8 * TAU + .2], CHROME); hexbolts(m, [((x + a, 1.483, z + b), (0, 1, 0)) for a in (-.10, .10) for b in (-.14, .14)], CHROME)
    m.tube([(x + .05, 1.33, z - .02), (x + .28, 1.40, z - .10), (x + .36, 1.36, z - .18)], .016, RUBBER, seg=8)

# ---- wheels ----------------------------------------------------------------------------------------
HUB = 0xc4c6c8
def dual(m):
    r, w = R['r'], .245; h = w / 2; ir = r * .64
    with m.at((.147, 0, 0)):
        wheel(m, r, w, 'dual', HUB)
        q = mat(HUB, .24, .9, 0, .7); m.lathe([(.10, -.045), (.20, -.045), (.225, -.052), (ir - .06, -.075), (ir - .046, -.082)][::-1], q, seg=48, axis='x')
        m.lathe([(.001, .150), (.060, .148), (.088, .135), (.095, .11), (.098, .02), (.125, .0), (.125, -.045)][::-1], CHROME, seg=40, axis='x')
        for i in range(10):
            with m.at(r=(i / 10 * TAU, 0, 0)):
                m.cyl(.016, .042, CHROME, (-.030, .165, 0), axis='x', seg=6, b=.004); m.lathe([(0, .004), (r * .042, .004), (r * .055, .008), (r * .062, 0)][::-1], GAP, (-.060, .262, 0), (0, 0, .12), seg=14, axis='x')
                if not m.lod: m.cyl(.008, .010, STEEL, (.151, .040, 0), axis='x', seg=6, b=.002) if i % 2 else None
    with m.at((-.132, 0, 0)): # inner twin: tyre and rim barrel only
        m.lathe([(ir - .03, -h * .7), (ir + .004, -h * .86), (lerp(ir, r, .5), -h * 1.03), (r * .955, -h * .92), (r * .985, -h * .8), (r, -h * .62), (r, h * .62), (r * .985, h * .8), (r * .955, h * .92), (lerp(ir, r, .5), h * 1.03), (ir + .004, h * .86), (ir - .03, h * .7), (ir - .03, -h * .7)], RUBBER, seg=40, axis='x')
        if not m.lod:
            for i in range(30):
                with m.at(r=(i / 30 * TAU, 0, 0)):
                    for s in (-1, 1): m.box(w * .22, .014, r * .085, RUBBER, (s * w * .30, r, 0), (0, s * .30, 0), b=0)
def wheels(m):
    with relayer(m, 'wf'):
        wheel(m, F['r'], F['w'], 'truck', HUB)
    with relayer(m, 'wr'): dual(m)
def make(lod):
    m = Truck('tanker', A, lod); bonnet(m); grille(m); apron(m); fender(m); bumper(m); cab(m); chassis(m); tank(m); bogie(m); pedestal(m); parts(m); 
    L = m.build()
    for n in ('wf', 'wr'): w = Model('tanker_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ao=.8, ground=None, reach=.22) # one at a time, both sit at the origin
    return L
def placed(L): return place(L, F, R, R2)
