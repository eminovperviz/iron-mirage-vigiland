"""Aircraft kit on top of lib.py: fuselages from section curves with real openings, torn ends, frames and stringers; wings from airfoils
with separate flaps; turbofans, landing gear, cabin fittings, lettering wrapped on the skin, coarse collision hulls. Used by the boneyard aircraft."""
from lib import *
import skins as SK
COL = mat(0xffffff, layer='col'); KILL = mat(0xff00ff, layer='kill')
PRIMER = mat(0x62634a, .62, .15, 0, .8); PRIMER2 = mat(0x565842, .7, .2, 0, .9); ALU = mat(0xb9bbb8, .38, .85, 0, .8); DULL = mat(0x8f918d, .55, .7, 0, .9); DARKIN = mat(0x1a1b1c, .85, .1, 0, .6); TITAN = mat(0x8a7f74, .42, .85); SOOT = mat(0x141312, .95, .1)
CREAM = mat(0xb7ad96, .7, 0, 0, .8); INSUL = mat(0xa9a48c, .75, .05, 0, .8); INSUL2 = mat(0x9a7c42, .9, 0, 0, .8); TYRE = mat(0x1d1c1b, .93, 0, 0, 1.2); OLEO = mat(0xd4d6d8, .14, 1, 0, .4); GEARW = mat(0xb4b5b0, .5, .25, 0, .9); FLOOR = mat(0x5d5a50, .85, .1, 0, 1)
RED = mat(0xa02818, .5, .1); WIRES = [mat(0x202022, .7), mat(0x8c2a1a, .6), mat(0x8a7a34, .6), mat(0x7d7a70, .6), mat(0x2c4a6a, .6)]
def rng(s): return random.Random(s)
def n1(*q): return mnoise.noise(Vector((*q, 0, 0)[:3]) if len(q) < 3 else Vector(q))
def fbm(*q, o=4): return sum(n1(*[c * 2 ** i + i * 7.3 for c in q]) / 2 ** i for i in range(o))
def rows2(a, b, step): n = max(1, round(abs(b - a) / step)); return [a + (b - a) * i / n for i in range(n + 1)]

# ---- transforms -------------------------------------------------------------------------------------------
@contextmanager
def frame(m, M):
    old = m.M; m.M = old @ M
    try: yield m
    finally: m.M = old
@contextmanager
def warp(m, fn):
    """Everything added inside is reshaped afterwards: fn(world position) -> position."""
    n = {k: len(b.verts) for k, b in m.hard.items()}; yield
    for k, b in m.hard.items():
        b.verts.ensure_lookup_table()
        for v in b.verts[n.get(k, 0):]: v.co = fn(v.co)
def basis(p, x, y, z): M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; return M

# ---- fuselage sections --------------------------------------------------------------------------------------
class Sec:
    """Fuselage cross-section along z: half width w, crown top, widest line mid, belly bot (functions of z), superellipse powers.
    Angle a: -pi/2 belly, 0 = +X flank, pi/2 crown, pi = -X flank."""
    def __init__(s, w, top, mid, bot, pt=2., pb=2.):
        c = lambda f: f if callable(f) else (lambda z: f); s.w, s.top, s.mid, s.bot, s.pt, s.pb = map(c, (w, top, mid, bot, pt, pb))
    def p(s, z, a, off=0.):
        c, q = math.cos(a), math.sin(a); e = 2 / (s.pt(z) if q > 0 else s.pb(z)); m = s.mid(z); f = lambda v: math.copysign(abs(v) ** e, v)
        P = Vector((s.w(z) * f(c), m + (s.top(z) - m if q > 0 else m - s.bot(z)) * f(q), z)); return P + s.n(z, a) * off if off else P
    def n(s, z, a):
        d = .02; k = 1e-3; u = s.p(z, a + d) - s.p(z, a - d); v = s.p(z + k * 10, a) - s.p(z - k * 10, a); return u.cross(v).normalized()
    def ang(s, z, y, side=1):
        m = s.mid(z); e = (s.pt(z) if y > m else s.pb(z)) / 2; h = (s.top(z) - m) if y > m else (m - s.bot(z)); q = clamp((y - m) / h, -1, 1); a = math.asin(math.copysign(abs(q) ** e, q)); return a if side > 0 else math.pi - a
    def at(s, z, y, side=1, off=0.): return s.p(z, s.ang(z, y, side), off)
    def zat(s, x, y, z0, z1):
        """z of the surface seen from the front at (x, y), searched between z0 (inside) and z1 (tip)."""
        for _ in range(40):
            z = (z0 + z1) / 2; m = s.mid(z); up = y > m; e = s.pt(z) if up else s.pb(z); h = (s.top(z) - m) if up else (m - s.bot(z)); f = (abs(x) / max(1e-6, s.w(z))) ** e + (abs(y - m) / max(1e-6, h)) ** e
            z0, z1 = (z, z1) if f < 1 else (z0, z)
        return Vector((x, y, z0))
    def fr(s, z, y, side=1, off=0.):
        """Frame on the skin: x to the right as seen from outside, y up, z out."""
        a = s.ang(z, y, side); n = s.n(z, a); p = s.p(z, a, off); t = Vector((0, 0, -side)); t = (t - n * t.dot(n)).normalized(); return basis(p, t, n.cross(t), n)
    def shrink(s, d): return Sec(lambda z: max(.01, s.w(z) - d), lambda z: max(s.mid(z) + .01, s.top(z) - d), s.mid, lambda z: min(s.mid(z) - .01, s.bot(z) + d), s.pt, s.pb)
def rr(w, h, r, n=4):
    """Rounded rectangle outline around 0."""
    return [(sx * (w / 2 - r) + math.cos(a + q) * r, sy * (h / 2 - r) + math.sin(a + q) * r) for sx, sy, a in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for q in [math.pi / 2 * i / (n - 1) for i in range(n)]]
def poly(P, r, n=3):
    """Round the corners of a polygon."""
    o = []; P = [Vector((*p, 0)) for p in P]
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p; k = min(r, a.length * .45, b.length * .45); A, B = p + a.normalized() * k, p + b.normalized() * k
        o += [tuple(((1 - t) ** 2 * A + 2 * t * (1 - t) * p + t * t * B).xy) for t in [j / (n - 1) for j in range(n)]] if n > 1 else [tuple(p.xy)]
    return o
def pane(sec, pts, r=.05, axis=None, grow=0.):
    """Opening from corner points (z, y, side) lying on the skin -> (frame, outline)."""
    Q = [q if isinstance(q, Vector) else sec.at(*q) for q in pts]; c = sum(Q, Vector()) / len(Q); n = Vector(axis).normalized() if axis else sum(((Q[i] - c).cross(Q[(i + 1) % len(Q)] - c) for i in range(len(Q))), Vector()).normalized()
    if n.dot(c - Vector((0, sec.mid(c.z), c.z - .5))) < 0: n = -n
    x = Vector((0, 1, 0)).cross(n); x = x.normalized() if x.length > .1 else Vector((1, 0, 0)); M = basis(c, x, n.cross(x), n); I = M.inverted(); L = [(I @ q).xy for q in Q]
    if grow: L = [q * (1 + grow / max(.01, q.length)) for q in L]
    A = sum(a.x * b.y - b.x * a.y for a, b in zip(L, L[1:] + L[:1])); L = L if A > 0 else L[::-1]; return M, poly(L, r)
class Cut:
    """An opening: prism of an outline in a frame. depth = reveal, rim = its material, glass = glazing material or None."""
    def __init__(s, M, out, depth=.09, rim=BLACK, glass=None, up=.35, floor=None): s.M, s.out, s.d, s.rim, s.glass, s.up, s.floor = M, out, depth, rim, glass, up, floor
def prisms(m, cuts, one=False):
    bm = bmesh.new(); k = m.slot(KILL)
    for c in cuts:
        n = len(c.out); T = [bm.verts.new(c.M @ Vector((x, y, c.up))) for x, y in c.out]; B = [bm.verts.new(c.M @ Vector((x, y, -c.d))) for x, y in c.out]; r = m.slot(c.rim) if not one else k
        bm.faces.new(T).material_index = k; bm.faces.new(B[::-1]).material_index = m.slot(c.floor) if c.floor and not one else k
        for i in range(n): bm.faces.new((T[(i + 1) % n], T[i], B[i], B[(i + 1) % n])).material_index = r
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def boolean(m, bm, cb, op='DIFFERENCE'):
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); mc = bpy.data.meshes.new('c'); cb.to_mesh(mc); o, oc = bpy.data.objects.new('b', me), bpy.data.objects.new('c', mc)
    for i in range(len(m.mats)): q = bpy.data.materials.get(f'M{i}') or bpy.data.materials.new(f'M{i}'); me.materials.append(q); mc.materials.append(q)
    for q in (o, oc): bpy.context.collection.objects.link(q)
    k = o.modifiers.new('b', 'BOOLEAN'); k.operation = op; k.object = oc; k.solver = 'EXACT'; k.material_mode = 'INDEX'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); out = bmesh.new(); out.from_mesh(e); [bpy.data.objects.remove(q) for q in (o, oc)]; [bpy.data.meshes.remove(q) for q in (me, mc)]; return out
def kill(m, bm, extra=()):
    k = {i for i, q in enumerate(m.mats) if q['layer'] == 'kill'} | set(extra); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in k], context='FACES'); return bm
def dirs(n): return [-math.pi / 2 + TAU * i / n for i in range(n)]
def tube(m, sec, Zs, na, mt, off=0., jag=(None, None), cap=KILL, mid=None, bend=None):
    """Closed body along ascending Zs. jag = (f(a), f(a)) metres to push the first / last ring outwards along z (torn edge), fading over the next rings."""
    bm = bmesh.new(); A = dirs(na); V = []; k = m.slot(cap); si = m.slot(mt); z0, z1 = Zs[0], Zs[-1]
    for z in Zs:
        row = []
        for a in A:
            zz = z; o = off
            if jag[0]: q = clamp(1 - (z - z0) / 2.4); zz -= jag[0](a) * q ** 1.5; o += (bend(a, z0) * q ** 5 if bend else 0)
            if jag[1]: q = clamp(1 - (z1 - z) / 2.4); zz += jag[1](a) * q ** 1.5; o += (bend(a, z1) * q ** 5 if bend else 0)
            p = sec.p(z, a) + (sec.n(z, a) * o if o else Vector()); p.z += zz - z; row.append(bm.verts.new(p))
        V.append(row)
    for R, S in zip(V, V[1:]):
        for j in range(na): f = bm.faces.new((R[j], R[(j + 1) % na], S[(j + 1) % na], S[j])); f.material_index = si; f.smooth = True
    for R, e, s in ((V[0], jag[0], 1), (V[-1], jag[1], -1)):
        c = bm.verts.new(sum((v.co for v in R), Vector()) / na)
        for j in range(na): f = bm.faces.new((R[j], c, R[(j + 1) % na]) if s > 0 else (R[(j + 1) % na], c, R[j])); f.material_index = m.slot(KILL) if e else k if cap is not KILL else si; f.smooth = True
    return bm
def fuselage(m, sec, Zs, na, mt, cuts=(), jag=(None, None), inner=None, T=.08, bend=None, edge=PRIMER, izs=None, glass_in=.02, icut=None, end=KILL):
    """Skin with real openings; torn ends get a sheet-metal thickness and the inner face `inner` (material). izs = (z0, z1) range of the lining."""
    na = na // 2 // 2 * 2 if m.lod else na; torn = bool(jag[0] or jag[1])
    bm = tube(m, sec, Zs, na, mt, jag=jag, bend=bend, cap=end); r0 = bm.copy(); kill(m, r0); ref = m.ref(r0); si = m.slot(mt)
    if cuts:
        gl = [c for c in cuts if c.glass]
        if gl:
            for c in gl:
                g = boolean(m, bm, prisms(m, [c], True), 'INTERSECT'); bmesh.ops.delete(g, geom=[f for f in g.faces if f.material_index != si], context='FACES'); gi = m.slot(c.glass)
                for v in g.verts: v.co -= v.normal * glass_in
                for f in g.faces: f.material_index = gi; f.smooth = True
                m.skins.append((g, ref, 'glass'))
        bm = boolean(m, bm, prisms(m, cuts))
    kill(m, bm); m.skins.append((bm, ref, 'body')); m.bvh = ref[0]
    if inner:
        Zi = [z for z in Zs if not izs or izs[0] - 1e-6 <= z <= izs[1] + 1e-6]; b2 = tube(m, sec, Zi, na, inner, off=-T, jag=jag, bend=bend, cap=KILL)
        ic = [c for c in cuts if not izs or izs[0] - .5 < c.M.translation.z < izs[1] + .5] if icut is None else icut
        if ic: b2 = boolean(m, b2, prisms(m, ic, True))
        kill(m, b2)
        k = m.slot(KILL); bmesh.ops.reverse_faces(b2, faces=b2.faces[:]); m.add(b2, inner)
        if torn: # close the sheet edge at the torn rings
            for e, i in ((jag[0], 0), (jag[1], -1)):
                if not e: continue
                A = dirs(na); f = jag[i]; z = Zs[i]; s = -1 if i == 0 else 1; b = lambda a: bend(a, z) if bend else 0
                P = [[(lambda p: (p.x, p.y, p.z + s * f(a)))(sec.p(z, a) + sec.n(z, a) * (b(a) - o)) for a in A] for o in (0, T)]
                m.grid(P, edge, close_u=True, sub=0, flip=i != 0)
    return ref
def solid(m, R, mt, cap=True, closed=False, keep=False):
    """Skin loops of points into a closed body with outward normals. cap: True both ends, 'root' only the first, False open."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in R]; n = len(R[0]); N = len(V)
    for i in range(N if closed else N - 1):
        a, b = V[i], V[(i + 1) % N]
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    c = [] if closed else [bm.faces.new(V[0][::-1]), bm.faces.new(V[-1])]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); d = c[1:] if cap == 'root' else c if not cap else []
    if d: bmesh.ops.delete(bm, geom=d, context='FACES_ONLY')
    m.add(bm, mt)
def rib(m, sec, z, a0=-math.pi / 2, a1=1.5 * math.pi, off=.02, h=.10, w=.035, mt=PRIMER, n=40, flange=.03):
    """Fuselage frame: a C-section hoop just inside the skin."""
    n = max(4, int(n * (a1 - a0) / TAU)); n = max(4, n // 2) if m.lod else n; full = a1 - a0 > TAU - .01; R = []
    for i in range(n if full else n + 1):
        a = a0 + (a1 - a0) * i / n; N = sec.n(z, a); p = sec.p(z, a) - N * off; q = p - N * h; Z = Vector((0, 0, 1))
        R.append([p + Z * flange, p, q, q + Z * flange, q + Z * flange + N * .010, (p + q) / 2 + Z * .010] if not m.lod else [p, q, q + Z * w, p + Z * w])
    solid(m, R, mt, closed=full)
def stringer(m, sec, a, z0, z1, off=.02, h=.035, w=.03, mt=PRIMER2, step=1.2, droop=None):
    Z = rows2(z0, z1, step * (3 if m.lod else 1)); R = []
    for z in Z:
        N = sec.n(z, a); p = sec.p(z, a) - N * off; t = Vector((0, 0, 1)).cross(N).normalized(); d = droop(z) if droop else Vector(); R.append([p + t * w + d, p - t * w + d, p - t * w - N * h * .3 + d, p - t * w * .25 - N * h + d, p + t * w * .25 - N * h + d, p + t * w - N * h * .3 + d] if not m.lod else [p + t * w + d, p - t * w + d, p - N * h + d])
    solid(m, R, mt)
def patch(m, sec, z0, z1, a0, a1, off, mt, nz=4, na=6, bulge=0., seed=0, thick=.0, sag=0., inward=True):
    """Pad that follows the wall: insulation, lining panels, doublers."""
    nz, na = (max(1, nz // 2), max(2, na // 2)) if m.lod else (nz, na); P = []
    for i in range(nz + 1):
        row = []
        for j in range(na + 1):
            u, v = i / nz, j / na; z, a = lerp(z0, z1, u), lerp(a0, a1, v); e = min(1, 4 * min(u, 1 - u), 4 * min(v, 1 - v)) if bulge else 0; row.append(sec.p(z, a) - sec.n(z, a) * (off + bulge * e * (.7 + .6 * n1(z * 3 + seed, a * 3))) + Vector((0, -sag * v * u, 0)))
        P.append(row)
    m.grid(P, mt, sub=0, thick=thick, flip=inward)
def windows(m, sec, Z, y, w=.235, h=.34, kinds=None, frame_m=ALU, seed=1, panes=True):
    """Cabin windows on the unbroken skin: pressed frame and a pane (glass, blind down, crazed or black hole)."""
    R = rng(seed); fbs = {}; pb = {}; n = 2 if m.lod else 4; K = {'g': mat(0x0b1015, .07, .3, 0, .5), 'b': mat(0xb5ad98, .6, 0, 0, .6), 'k': mat(0x040404, .95, 0, 0, .1), 'h': mat(0x3b3d3a, .35, 0, 0, .8)}
    for side in (1, -1):
        for z in Z:
            M = sec.fr(z, y, side); fm = frame_m(z, y, side) if callable(frame_m) else frame_m; fb = fbs.setdefault(repr(fm), (fm, bmesh.new()))[1]; kd = R.choices('gbkh', (5, 2, 1, 2))[0]; q = pb.setdefault(kd, bmesh.new()); L = [[(a * x, b * yy, o) for x, yy in rr(1, 1, .42, max(3, n))] for a, b, o in (((w * 1.42, h * 1.32, -.006), (w * 1.30, h * 1.24, .012), (w * 1.06, h * 1.05, .013), (w, h, .005)) if not m.lod else ((w * 1.3, h * 1.24, .012),))]
            if not m.lod:
                V = [[fb.verts.new(M @ Vector(p)) for p in l] for l in L]; N = len(V[0])
                for A, B in zip(V, V[1:]):
                    for i in range(N): fb.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i]))
            if not panes: continue
            q.faces.new([q.verts.new(M @ Vector((x * w * 1.02, yy * h * 1.02, .006 if not m.lod else .02))) for x, yy in rr(1, 1, .42, max(3, n))])
            if kd == 'b' and not m.lod: s = pb.setdefault('g', bmesh.new()); f = R.uniform(.25, .7); s.faces.new([s.verts.new(M @ Vector(p)) for p in ((-w * .47, -h * .36, .008), (w * .47, -h * .36, .008), (w * .47, h * (.5 - f) * .5, .008), (-w * .47, h * (.5 - f) * .5, .008))])
    for fm, fb in fbs.values():
        if len(fb.verts): m.add(fb, fm)
    for k, b in pb.items():
        if len(b.verts): m.add(b, K[k])

def fus_uv(sec, front, split, back, A='A', B='B', flip=False):
    """Skin sheet coordinates of a fuselage: the part ahead of `split` lies on strip A, the rest on B. Both flanks share one strip."""
    def uv(p, n, c):
        z = c[2]; a, b, k = (front, split, A) if z > split else (split, back, B); u = clamp((a - p[2]) / (a - b)); m = sec.mid(p[2]); h = (sec.top(p[2]) - m) if p[1] > m else (m - sec.bot(p[2])); q = math.atan2((p[1] - m) / max(h, 1e-3), abs(p[0]) / max(1e-3, sec.w(p[2]))) / math.pi + .5
        return SK.strip_uv(k, 1 - u if flip else u, q)
    return uv

# ---- lettering ----------------------------------------------------------------------------------------------
_F = {}
def font(name, ch):
    f = os.path.join(ROOT, 'fonts', f"{name[0]}-{'latin' if ord(ch) < 256 else 'latin-ext'}-{name[1]}-normal.woff2")
    if f not in _F or f not in {bpy.path.abspath(q.filepath) for q in bpy.data.fonts}: _F[f] = bpy.data.fonts.load(f, check_existing=True)
    return _F[f]
RACING = ('racing-sans-one', 400); STENCIL = ('saira-stencil-one', 400); SAIRA = ('saira-condensed', 700)
def letters(m, s, size, mt, fn, face=RACING, track=.06, cut=.12, res=3):
    """Lettering mapped by fn(x, y) -> (point, normal), x right, y up, centred. Flat faces cut finely enough to follow the skin."""
    x = 0; G = []
    for ch in s:
        if ch == ' ': x += .32; continue
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.font = font(face, ch); cu.size = 1; cu.resolution_u = 1 if m.lod else res; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        X = [v.co.x for v in bm.verts]; w = max(X) - min(X); bmesh.ops.translate(bm, verts=bm.verts[:], vec=(x - min(X), 0, 0)); x += w + track; G.append(bm)
    for bm in G:
        bmesh.ops.scale(bm, verts=bm.verts[:], vec=(size,) * 3); bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-x * size / 2, -.35 * size, 0)); Y = [v.co.y for v in bm.verts]; c = cut * (2 if m.lod else 1)
        for i in range(1, int((max(Y) - min(Y)) / c) + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, min(Y) + c * i, 0), plane_no=(0, 1, 0))
        ns = {}
        for v in bm.verts: p, n = fn(v.co.x, v.co.y); v.co = p; ns[v] = n
        bm.normal_update(); bad = [f for f in bm.faces if f.normal.dot(ns[f.verts[0]]) < 0]; bmesh.ops.reverse_faces(bm, faces=bad); m.add(bm, mt)
def onskin(sec, z, y, side, off=.008):
    """Mapping for letters() around a point of the fuselage."""
    a0 = sec.ang(z, y, side)
    def f(x, h):
        zz = z - side * x; a = a0; d = (.02 if side > 0 else -.02); n = max(1, int(abs(h) / .05)); q = sec.p(zz, a); L = 0
        r = (sec.p(zz, a + d) - q).length / abs(d); a += h / r * (1 if side > 0 else -1); return sec.p(zz, a, off), sec.n(zz, a)
    return f

def stencils(m, sec, T, mt, h=.10):
    """Small service lettering on both flanks: (z, y, text). Real geometry, because the two flanks share one picture."""
    if m.lod: return
    for z, y, t in T:
        for s in (1, -1): letters(m, t, h, mt, onskin(sec, z, y, s, .006), SAIRA, res=1)

# ---- wings ----------------------------------------------------------------------------------------------------
class Wing:
    """Planform along local x (span): le(s) leading edge z, ch(s) chord, y(s) height, th(s) thickness ratio. M places it. uv from the skin sheet's wing or fin area."""
    def __init__(s, span, le, ch, y=0., th=.12, M=None, area='wing', camber=.018, smax=None, mirror=True):
        c = lambda f: f if callable(f) else (lambda z: f); s.span = span; s.le, s.ch, s.y, s.th = c(le), c(ch), c(y), c(th); s.M = M or Matrix.Identity(4); s.I = s.M.inverted(); s.cam = camber; s.smax = smax or span; s.area = area
        def uv(p, n, k):
            q = Vector((abs(p[0]) if mirror else p[0], p[1], p[2])); q = s.I @ q; return SK.wing_uv(area, clamp(q.x / s.smax), clamp((s.le(q.x) - q.z) / s.ch(q.x)))
        s.uv = uv
    def yy(s, x, th): t = 5 * th * (.2969 * math.sqrt(max(0, x)) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1015 * x ** 4) + .0012; c = s.cam * 4 * x * (1 - x); return c + t, c - t
    def pt(s, x, sp, up=1, off=0.):
        """Point of the surface at span sp, chord fraction x (0 = leading edge), in the parent space."""
        c = s.ch(sp); q = s.yy(x, s.th(sp))[0 if up > 0 else 1] * c; return s.M @ Vector((sp, s.y(sp) + q + off * up, s.le(sp) - x * c))
    def mapping(s, x0, sp0, up=1, off=.008, rot=0.):
        """letters() mapping on the upper / lower side: text runs along the span."""
        def f(x, h): X, H = x * math.cos(rot) - h * math.sin(rot), x * math.sin(rot) + h * math.cos(rot); sp = sp0 - up * X; p = s.pt(clamp(x0 - H / s.ch(sp0), .01, .99), sp, up, off); return p, (s.M.to_3x3() @ Vector((0, up, 0)))
        return f
def wingpart(m, W, s0, s1, x0=0., x1=1., mt=ALU, ns=6, nx=9, rot=0., drop=0., cap=True, jag=None, S=None, shift=0.):
    """Closed piece of wing between spans and chord fractions. x0 > 0 gets a round nose (flap, aileron, rudder); rot = deflection down (rad); jag(x) tears the outer end."""
    ns = max(1, ns // 2) if m.lod else ns; nx = max(4, nx // 2) if m.lod else nx; S = S or [lerp(s0, s1, i / ns) for i in range(ns + 1)]; R = []
    for sp in S:
        th, c = W.th(sp), W.ch(sp); X = [x0 + (x1 - x0) * ((1 - math.cos(math.pi * i / nx)) / 2 if x0 == 0 and x1 == 1 else (i / nx) ** (1.9 if x0 == 0 else 1)) for i in range(nx + 1)]; U = [(x, W.yy(x, th)[0]) for x in X]; L = [(x, W.yy(x, th)[1]) for x in X]
        if x0 == 0: P = U[::-1] + L[1:]
        else:
            h = (U[0][1] - L[0][1]); a, b = U[0], L[0]; U[0] = (a[0] + h * .25, W.yy(a[0] + h * .25, th)[0]); L[0] = (b[0] + h * .25, W.yy(b[0] + h * .25, th)[1]); my = (a[1] + b[1]) / 2; P = U[::-1] + [(x0 + h * .04, my + h * .34), (x0 - h * .02, my), (x0 + h * .04, my - h * .34)] + L
        hx, hy = x0 + .02, W.yy(max(x0, .01), th)[1]; Q = []
        for x, y in P:
            if rot or drop or shift: dx, dy = x - hx, y - hy; cr, sr = math.cos(rot), math.sin(rot); x, y = hx + dx * cr + dy * sr + shift, hy - dx * sr + dy * cr - drop
            e = jag(x) if jag and sp == S[-1] else 0; q = Vector((sp + e, 0, 0)); Q.append(W.M @ Vector((sp + e, W.y(sp + e) + y * c, W.le(sp + e) - x * c)))
        R.append(Q)
    solid(m, R, mt, cap=cap)
def tornwing(m, W, sp, x1, mt=PRIMER, seed=3, out=1.4, xs=(.16, .36, .62), nr=2):
    """Broken wing end: spar stubs, ribs behind the tear, torn stringers, pipes and wires."""
    R = rng(seed)
    for i, x in enumerate(xs):
        l = out * R.uniform(.5, 1.1); P = []
        for s in (sp - 1.6, sp - .4, sp + l * .5, sp + l):
            u, v = W.pt(x, s, 1), W.pt(x, s, -1); k = .92 if s < sp else .92 - .5 * (s - sp) / out; c = (u + v) / 2; d = (u - v) * k / 2; w = W.M.to_3x3() @ Vector((0, 0, .025)); b = W.M.to_3x3() @ Vector((0, R.uniform(-.1, .02) * (s > sp), 0)); P.append([c + d + w * 3 + b, c + d - w * 3 + b, c + d * .9 - w + b, c - d * .9 - w + b, c - d - w * 3 + b, c - d + w * 3 + b, c - d * .9 + w + b, c + d * .9 + w + b])
        solid(m, P, mt)
    for r in range(nr):
        s = sp - .35 - r * .75; N = 10; P = [[W.pt(lerp(.02, x1, i / N), s, u) * 1.0 for i in range(N + 1)] for u in (1, -1)]; L = P[0] + P[1][::-1]; c = sum(L, Vector()) / len(L); L = [c + (p - c) * .97 for p in L]; d = W.M.to_3x3() @ Vector((.02, 0, 0)); solid(m, [L, [p + d for p in L]], mt)
    if m.lod: return
    for i in range(12):
        x = R.uniform(.12, x1); u = R.choice((1, -1)); l = R.uniform(.1, .9) * out; n = W.M.to_3x3() @ Vector((0, 1, 0)); a, b, c = W.pt(x, sp - 1, u, -.07), W.pt(x, sp, u, -.06), W.pt(x, sp + l, u, -.05) + n * R.uniform(-.35, .1); m.tube([a, b, c], .016, mt, seg=4)
    for i in range(7):
        x = R.uniform(.08, x1); a = (W.pt(x, sp - .8, 1) + W.pt(x, sp - .8, -1)) / 2; l = R.uniform(.5, 1.3) * out; e = W.M.to_3x3() @ Vector((l, 0, R.uniform(-.3, .3))); m.tube([a, a + e * .6 + Vector((0, .03, 0)), a + e * .9 + Vector((0, -.18, 0)), a + e + Vector((0, -.18 - R.uniform(.2, .6), 0))], R.choice((.012, .018, .03)), R.choice(WIRES + [ALU]), seg=6, per=4)
def wicks(m, W, sps, x=1.0, l=.22, rot=0., x0=.72):
    if m.lod: return
    for s in sps: c = W.ch(s) * (1 - x0); p = W.pt(x, s, 1) + W.M.to_3x3() @ Vector((0, -math.sin(rot) * c, (1 - math.cos(rot)) * c)); d = W.M.to_3x3() @ Vector((.02, -.01, -1)); m.tube([p, p + d * l], .006, BLACK, seg=4)
def fairing(m, W, sp, x0, x1, w=.16, h=.24, mt=ALU, droop=.12):
    """Flap track fairing: canoe under the wing."""
    c = W.ch(sp); P = []; N = 5 if m.lod else 8
    for i in range(N + 1):
        t = i / N; k = max(.05, math.sin(math.pi * min(.992, t * .955 + .035)) ** .7); x = lerp(x0, x1, t); a = W.pt(min(x, .98), sp, -1) + Vector((0, .03 - droop * t * t, 0)); a.z = (W.M @ Vector((sp, 0, W.le(sp) - x * c))).z; P.append([a + Vector((math.cos(q) * w * k, (math.sin(q) - .35) * h * k, 0)) for q in [TAU * j / (6 if m.lod else 10) for j in range(6 if m.lod else 10)]])
    solid(m, P, mt)

# ---- engines ----------------------------------------------------------------------------------------------------
def turbofan(m, R, L, cowl=ALU, lip=mat(0xc8cacb, .22, .95), blades=26, fan=True, missing=(), core=True):
    """High-bypass engine around the origin, intake towards +z, front lip at z = L/2."""
    f = L / 2; s = 40
    m.lathe([(R * .955, f - .16 * R), (R * .925, f - .045 * R), (R * .885, f), (R * .845, f - .035 * R), (R * .82, f - .13 * R)], lip, seg=s, axis='z')
    rev(m, [(R * .957, f - .165 * R), (R * .985, f - .34 * R), (R, f * .38), (R * .985, f * .05), (R * .90, -f * .30), (R * .72, -f * .62)], cowl, s) # outer cowl
    m.lathe([(R * .82, f - .13 * R), (R * .815, f - .40 * R), (R * .83, f - .60 * R), (R * .83, f - .95 * R)], mat(0x6b6d6b, .5, .5), seg=s, axis='z') # intake duct
    if fan:
        z = f - .66 * R; m.lathe([(R * .83, 0), (0, 0)], mat(0x070707, .9), (0, 0, z - .28 * R), seg=24, axis='z'); B = mat(0x74777a, .3, .95, 0, .7); n = blades if not m.lod else 12
        for i in range(n):
            if i in missing: continue
            q = i / n * TAU; rows = []
            for t in ((0, .35, .7, 1) if not m.lod else (0, 1)): r = lerp(.24, .815, t) * R; tw = lerp(.35, 1.05, t); w = lerp(.10, .155, t) * R * (26 / blades) ** .5; e = [(-w, -.006), (0, -.014), (w, -.004), (0, .012)] if not m.lod else [(-w, 0), (w, -.004), (w, .004)]; rows.append([Vector(((a * math.sin(tw) + b * math.cos(tw)), r, a * math.cos(tw) - b * math.sin(tw) + z)) for a, b in e])
            solid(m, [[Matrix.Rotation(q, 3, 'Z') @ p for p in r] for r in rows], B)
        rev(m, [(.001, z + .52 * R), (R * .06, z + .50 * R), (R * .15, z + .36 * R), (R * .225, z + .12 * R), (R * .25, z - .10 * R)], mat(0x2c2e30, .4, .5), 24)
        if not m.lod: m.tube([(math.cos(a) * r, math.sin(a) * r, z + .52 * R - (r / (R * .225)) ** 1.6 * .40 * R + .006) for a, r in [(i * .42, R * (.03 + i * .0125)) for i in range(15)]], .010, mat(0xd8d4c8, .6), seg=4, per=2)
    rev(m, [(R * .725, -f * .62), (R * .69, -f * .60), (R * .72, -f * .3)], mat(0x3a3a3a, .6, .5), s) # fan nozzle lip
    if core:
        rev(m, [(R * .66, -f * .20), (R * .62, -f * .58), (R * .50, -f * .86), (R * .42, -f * 1.0), (R * .40, -f * 1.0), (R * .41, -f * .85)], TITAN, 32); rev(m, [(R * .33, -f * .80), (R * .31, -f * .95), (R * .22, -f * 1.12), (R * .06, -f * 1.30), (.001, -f * 1.31)], mat(0x57483c, .5, .8), 24); m.lathe([(R * .3, 0), (R * .70, 0)], mat(0x080808, .9), (0, 0, -f * .5), seg=24, axis='z'); m.lathe([(0.001, 0), (R * .42, 0)], mat(0x080808, .9), (0, 0, -f * .8), seg=20, axis='z')
def turbojet(m, R, L, cowl, z=0., blades=16, tail=TITAN):
    """Slim early jet pod around the origin: sharp lip, guide vanes, bullet, clamshell seams, convergent nozzle."""
    f = L / 2; s = 22; m.lathe([(R * .93, f - .22 * R), (R * .86, f - .04 * R), (R * .80, f), (R * .75, f - .06 * R), (R * .74, f - .3 * R)], ALU, seg=s, axis='z'); m.lathe([(R * .74, f - .3 * R), (R * .77, f - 1.1 * R)], mat(0x55564f, .6, .4), seg=s, axis='z')
    rev(m, [(R * .93, f - .22 * R), (R, f - .8 * R), (R * 1.02, f * .1), (R * .97, -f * .45), (R * .80, -f * .82)], cowl, s); rev(m, [(R * .78, -f * .80), (R * .70, -f * .93), (R * .62, -f), (R * .59, -f), (R * .62, -f * .85)], tail, s); m.lathe([(R * .77, 0), (0, 0)], GAP, (0, 0, f - 1.1 * R), seg=16, axis='z'); m.lathe([(0, 0), (R * .68, 0)], GAP, (0, 0, -f * .82), seg=16, axis='z')
    rev(m, [(.001, f - .42 * R), (R * .10, f - .48 * R), (R * .24, f - .75 * R), (R * .28, f - 1.08 * R)], mat(0x3a3b38, .5, .4), 16); rev(m, [(R * .34, -f * .80), (R * .22, -f * .98), (.001, -f * 1.10)], mat(0x4a3e34, .6, .7), 16)
    n = 7 if m.lod else blades
    for i in range(n):
        q = i / n * TAU; solid(m, [[Matrix.Rotation(q, 3, 'Z') @ Vector(p) for p in ((-R * .05, r, f - .80 * R), (0, r, f - .78 * R), (R * .05, r, f - .98 * R))] for r in (R * .24, R * .76)], DULL)
    if not m.lod:
        for a in (.3, 2.84): m.box(R * .10, R * .05, L * .22, cowl, (math.cos(a) * R * 1.0, math.sin(a) * R * 1.0, f * .1), (0, 0, a - math.pi / 2), b=.008)
        m.tor(R * 1.005, .010, DULL, (0, 0, f - .95 * R), axis='z', seg=22, seg2=4); m.tor(R * .985, .010, DULL, (0, 0, -f * .36), axis='z', seg=22, seg2=4)
def rev(m, prof, mt, seg=32, arc=TAU, a0=0.):
    """Revolve around z. The profile is listed from front (+z) to back on outer faces, back to front on inner ones."""
    m.lathe([(r, z) for r, z in prof][::-1], mt, seg=seg, axis='z', arc=arc, a0=a0)
def pylon(m, a, b, w, mt, h=None):
    """Streamlined strut. a, b = lists of (z, y) outlines of the lower and upper edge from front to back."""
    n = len(a); P = []
    for t in (0, .5, 1):
        L = []
        for s in (1, -1):
            for i in (range(n) if s > 0 else range(n - 1, -1, -1)): u = i / (n - 1); L.append((s * w * (math.sin(math.pi * min(1, u * .86 + .06)) ** .7) / 2, lerp(a[i][1], b[i][1], t), lerp(a[i][0], b[i][0], t)))
        P.append(L)
    solid(m, P, mt)

# ---- landing gear ---------------------------------------------------------------------------------------------------
def awheel(m, r, w, flat=.0, hub=GEARW, detail=True):
    """Aircraft wheel around the origin, axle x, outer face +x. flat = how far the tyre has sunk (flat contact patch, bulged sidewall)."""
    h = w / 2; ir = r * .56; g = .012
    def f(p):
        q = m_I @ p; k = -(r - flat)
        if flat and q.y < k + .10: t = clamp((k + .10 - q.y) / (.10 + flat)); q.x *= 1 + .28 * t; q.y = max(q.y, k)
        return m_M @ q
    m_M = m.M.copy(); m_I = m_M.inverted()
    with warp(m, f):
        if m.lod: P = [(ir, -h * .84), (lerp(ir, r, .6), -h), (r, -h * .60), (r, h * .60), (lerp(ir, r, .6), h), (ir, h * .84)]
        else:
            G = [q for x in (-.28, .28) for q in ((r, (x - .08) * h), (r - g, (x - .05) * h), (r - g, (x + .05) * h), (r, (x + .08) * h))] if detail else []
            P = [(ir - .01, -h * .72), (ir + .01, -h * .84), (lerp(ir, r, .4), -h * 1.0), (lerp(ir, r, .75), -h * .97), (r * .97, -h * .80), (r, -h * .60)] + G + [(r, h * .60), (r * .97, h * .80), (lerp(ir, r, .75), h * .97), (lerp(ir, r, .4), h * 1.0), (ir + .01, h * .84), (ir - .01, h * .72)]
        m.lathe(P, TYRE, seg=28 if detail or m.lod else 20, axis='x')
    if m.lod or not detail: m.lathe([(ir + .008, h * .8), (ir * .8, h * .55), (.001, h * .7)], hub, seg=20, axis='x'); m.lathe([(.001, -h * .4), (ir + .004, -h * .86)], hub, seg=20, axis='x') if detail else None; return
    for s in (1, -1):
        m.lathe([(ir + .008, h * .78), (ir + .004, h * .86), (ir - .02, h * .84), (ir * .86, h * .62), (ir * .60, h * .52), (ir * .42, h * .56), (ir * .34, h * .74), (ir * .22, h * .80), (.001, h * .80)] if s > 0 else [(.001, -h * .4), (ir * .8, -h * .5), (ir + .004, -h * .86)], hub, seg=20, axis='x')
    for i in range(8):
        with m.at(r=(i / 8 * TAU, 0, 0)): m.lathe([(ir * .11, 0), (0, .004)], BLACK, (h * .585, ir * .73, 0), (0, 0, -.12), axis='x', seg=8)
def oleo(m, top, ax, r=.075, link=1, ratio=.55, brace=None):
    """Strut from top down to the axle point ax: cylinder, chrome piston, torque links (link = +1 behind, -1 ahead)."""
    A, B = Vector(top), Vector(ax); d = B - A; k = A + d * ratio; m.tube([A, k], r, GEARW, seg=16); m.tube([k - d * .01, k + d.normalized() * .05], r * 1.22, GEARW, seg=16); m.tube([k, B], r * .68, OLEO, seg=14)
    if m.lod: return
    m.tube([A + d * .12, A + d * .15], r * 1.2, GEARW, seg=16); e = Vector((0, 0, -link)); mid = (k + B) / 2 + e * r * 3.6
    for s in (-1, 1): x = Vector((s * r * .7, 0, 0)); m.tube([k + e * r * 1.0 + x, mid + x * .5], [r * .30, r * .22], GEARW, seg=6); m.tube([B + e * r * .8 + x + Vector((0, .05, 0)), mid + x * .5], [r * .30, r * .22], GEARW, seg=6)
    m.cyl(r * .2, r * 2.2, STEEL, mid, axis='x', seg=8); m.tube([A + e * -r * 1.1, k + e * -r * 1.3, B + e * -r * 1.2 + Vector((0, .1, 0))], .012, BLACK, seg=6); m.tube([A + Vector((r * 1.1, 0, 0)), k + Vector((r * 1.3, -.02, 0)), B + Vector((r * 1.6, .12, 0))], .010, WIRES[1], seg=6)
def door(m, pts, t, mt, inner=PRIMER, p=(0, 0, 0), r=(0, 0, 0)):
    """Gear or bay door: painted plate with a ribbed inner face (towards -z)."""
    m.plate(pts, t, mt, p, r, b=.006)
    if m.lod: return
    with m.at(p, r):
        X = [q[0] for q in pts]; Y = [q[1] for q in pts]; x0, x1, y0, y1 = min(X) * .86, max(X) * .86, min(Y) * .84 if min(Y) < 0 else lerp(min(Y), max(Y), .08), max(Y) * .84 if max(Y) > 0 else lerp(min(Y), max(Y), .92)
        for i in range(4): m.box(.05, y1 - y0, .03, inner, (lerp(x0, x1, i / 3), (y0 + y1) / 2, -t / 2 - .012), b=.006, seg=1)
        for y in (y0, y1): m.box(x1 - x0, .05, .03, inner, ((x0 + x1) / 2, y, -t / 2 - .012), b=.006, seg=1)

# ---- inner walls ----------------------------------------------------------------------------------------------------
def bulk(m, sec, z, off, mt, t=.03, y0=-99, y1=99, n=28, hole=None):
    """Bulkhead that fills the fuselage section between heights y0 and y1."""
    s = sec.shrink(off); L = [s.p(z, a) for a in dirs(n if not m.lod else n // 2)]; L = [Vector((p.x, clamp(p.y, y0, y1), 0)) for p in L]; Q = []
    for p in L:
        if not Q or (p - Q[-1]).length > .01: Q.append(p)
    solid(m, [[p + Vector((0, 0, z + d)) for p in Q] for d in (-t / 2, t / 2)], mt)
def deck(m, sec, y, z0, z1, off, mt, t=.05, n=8, x0=None):
    """Floor or ceiling between the walls at height y; x0 leaves only side strips outside |x| > x0."""
    s = sec.shrink(off); Z = [lerp(z0, z1, i / n) for i in range(n + 1)]; w = lambda z: min(abs(s.at(z, y).x), abs(s.at(z, y - t).x)) # the lower edge must stay inside a rising belly too
    if x0 is None: solid(m, [[(-w(z), y, z), (w(z), y, z), (w(z), y - t, z), (-w(z), y - t, z)] for z in Z], mt)
    else:
        for q in (1, -1): solid(m, [[(q * max(x0(z, q), .1), y, z), (q * w(z), y, z), (q * w(z), y - t, z), (q * max(x0(z, q), .1), y - t, z)] for z in Z], mt)
# ---- cabin -----------------------------------------------------------------------------------------------------------
def soft(m, w, h, d, mt, p, r=(0, 0, 0), k=.3):
    if m.lod: m.box(w, h, d, mt, p, r, b=0)
    else: m.cushion(w, h, d, mt, p, r, k=k, sub=1)
def seats(m, p, r=(0, 0, 0), n=3, c=0x3d5468, seed=0, burnt=False, lost=()):
    """Row of airline seats facing +z, origin on the floor under the middle of the cushion."""
    R = rng(seed); C = mat(c, .9, 0, 0, .9); w = .47
    with m.at(p, r):
        W = n * w
        for x in (-W * .3, W * .3): m.tube([(x, 0, .20), (x, .30, .12)], .02, ALU, seg=6); m.tube([(x, 0, -.24), (x, .30, .0)], .02, ALU, seg=6)
        for z in (.14, -.10): m.tube([(-W / 2, .31, z), (W / 2, .31, z)], .022, ALU, seg=6)
        for i in range(n):
            if i in lost: continue
            x = (i - (n - 1) / 2) * w; rec = R.uniform(-.08, .16) if not burnt else R.uniform(-.1, .5)
            soft(m, w * .90, .13, .46, C, (x, .40, .02))
            with m.at((x, .42, -.20), (-.14 - rec, 0, 0)): soft(m, w * .90, .66, .11, C, (0, .33, 0)); soft(m, w * .62, .20, .09, mat(0xb9b09a, .9, 0, 0, .9), (0, .66, .035)); m.box(w * .86, .60, .02, mat(0x5a5a56, .6), (0, .33, -.055), b=.005)
        for i in range(n + 1): m.box(.045, .05, .40, mat(0x3a3a3a, .6), ((i - n / 2) * w, .60, -.02), b=.012, seg=1); m.box(.03, .26, .06, ALU, ((i - n / 2) * w, .47, -.14), b=0)
def loom(m, pts, n=4, spread=.05, seed=0, r=(.010, .020)):
    """Bundle of cables along points."""
    R = rng(seed)
    for i in range(1 if m.lod else n): o = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * spread; m.tube([Vector(p) + o * (1 + j * .8) for j, p in enumerate(pts)], R.uniform(*r), R.choice(WIRES), seg=5, per=4)
def antenna(m, p, h=.35, c=.30, mt=mat(0xd6d2c6, .5), sweep=.14):
    """Blade aerial standing on the crown at p."""
    R = []
    for t, k in ((0, 1), (.5, .8), (1, .5)): R.append([(math.cos(a) * .022 * k, h * t, math.sin(a) * c / 2 * k - sweep * t) for a in [TAU * j / 8 for j in range(8)]])
    with m.at(p): solid(m, R, mt); m.box(.09, .02, c * 1.2, mt, b=.006)
def beacon(m, p, c=0xb01c10, r=.07, flip=False):
    with m.at(p, (math.pi if flip else 0, 0, 0)): m.cyl(r * 1.2, .03, ALU, (0, .01, 0), seg=16); m.sph(r, mat(c, .12, .1), (0, .02, 0), s=(1, 1.15, 1), seg=14, cut=math.pi / 2)
def pitot(m, M, l=.22):
    with frame(m, M): m.box(.05, .10, .06, ALU, (0, 0, .05), b=.012); m.tube([(0, 0, .10), (0 - l, 0, .10)], [.018, .010], STEEL, seg=8)

# ---- output -----------------------------------------------------------------------------------------------------------
def colhull(m, sec, Z, n=8, grow=0.):
    if m.lod: return
    bm = tube(m, sec, Z, n, COL, off=grow, cap=COL); m.add(bm, COL)
def colbox(m, w, h, d, p, r=(0, 0, 0)):
    if not m.lod: m.box(w, h, d, COL, p, r, b=0)
def colplate(m, pts, y0, y1):
    """Prism over a plan outline [(x, z)], heights y0 / y1 may be functions of (x, z)."""
    if m.lod: return
    f = lambda y, x, z: y(x, z) if callable(y) else y; solid(m, [[(x, f(y0, x, z), z) for x, z in pts], [(x, f(y1, x, z), z) for x, z in pts]], COL)
def finish(m, tint=None, rays=32, reach=1.6, ground=0.):
    """Export layers; tint(P, N) -> n x 3 multiplies the colours (soot, dust, faded tops)."""
    for b in m.hard.values(): bmesh.ops.dissolve_degenerate(b, edges=b.edges[:], dist=1e-5)
    L = m.build(rays=rays, reach=reach, ground=ground)
    for v in L.values(): # slivers without a normal of their own
        b = np.linalg.norm(v['nor'], axis=1) < .5
        if b.any(): P = v['pos']; F = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); F /= np.maximum(1e-12, np.linalg.norm(F, axis=1))[:, None]; v['nor'][b] = np.repeat(F, 3, 0)[b]
        v['ao'] = np.maximum(np.nan_to_num(v['ao'], nan=.7), .26) # deep interiors stay readable
    if tint:
        for k, v in L.items():
            if k not in ('col', 'glass'): v['col'] = np.clip(v['col'] * tint(v['pos'], v['nor'], k), 0, 1)
    return L
def bleached(P, N, k):
    """Default tint: broad stains and dust on upward faces of the vertex coloured parts."""
    if k.startswith('skin'): return np.ones((len(P), 1))
    m = (1 + .16 * noise3(P, 1.1, 5) + .10 * noise3(P, 6., 8))[:, None]; up = (np.clip(N[:, 1] - .35, 0, 1) * np.clip(.35 + noise3(P, 1.7, 3), 0, 1) * .30)[:, None]; return m * (1 - up) + np.array([1.15, .98, .78]) * up * 1.2
def noise3(P, s, seed=0): return np.array([mnoise.noise(Vector(p) * s + Vector((seed, seed * 1.7, -seed))) for p in P])
