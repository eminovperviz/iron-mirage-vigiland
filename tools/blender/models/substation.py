"""Electricity substation of the fifties, 13 x 9 m: control house (x -6.4..-1.4), fenced yard (x -1.4..6.3) with one big transformer, two lattice gantries 8 m high,
bus bars in phase colours, insulator strings and sagging wires. Origin on the ground in the middle, front (door, gate) towards +z."""
from build_parts import *
from air import font, RACING, STENCIL, SAIRA
VIEWS = [((9.5, 2.6, 15), (-.4, 3.4, 0), 50), ((-13, 3.0, 12), (-.8, 3.2, 0), 50), ((3.4, 1.7, 9.2), (2.2, 2.6, 0), 56), ((12.5, 5.5, -9), (0, 3.4, 0), 50), ((1.0, 6.4, 6.2), (3.0, 4.6, -1), 60), ((-3.6, 1.7, 8.0), (-3.7, 2.1, 3), 50)]
PL = tex('plaster', 0xecece2, 3.1); DADO = tex('plaster', 0x8ea79c, 3.1); CO = tex('concrete', 0xf0ece0, 2.3); COD = tex('concrete', 0xb9b2a4, 2.3); ROOF = tex('concrete', 0x77706a, 4); YARD = tex('concrete', 0xa89c86, 3.4); RST = tex('rustmetal', 0xf0dccc, 1.8)
ZN = pm(0xb4b9b4, 2.0); TR = pm(0xbcd0c4, 1.8); FEN = pm(0x93a69e, 1.6); FRM = mat(0x55645e, .5, .2)
PORC = mat(0x7c3f2a, .13, 0, 0, .35); PORW = mat(0xcfd3cc, .13, 0, 0, .35); COP = mat(0xb06a3c, .38, .9, 0, .9); WIRE = mat(0x2a2b2c, .55, .5); PH = [mat(0xe0b020, .4, .1, 0, .7), mat(0x2f8a4a, .4, .1, 0, .7), mat(0xb8301e, .4, .1, 0, .7)]
YEL_S = mat(0xf2b91e, .45, .05, 0, .9); BLK_S = mat(0x15140f, .5, 0, 0, .6); RED_S = mat(0xb42417, .45, .05, 0, .8); WHT_S = mat(0xf0ebdc, .45, 0, 0, .8)
HX, HZ, WX, WZ = -3.9, -.1, 5.0, 7.0; PX = (1.35, 2.85, 4.35); G1, G2 = 2.85, -3.35   # house centre and size, phases, gantries
TX, TZ = 2.85, -.25

# ---- small helpers ------------------------------------------------------------------------------------------------
def label(m, s, w, p, r, c, face=SAIRA, hmax=9., track=.07, res=2):
    """Flat lettering facing +z, scaled to the width w (or to the height hmax), centred on p."""
    G = []; x = 0
    for ch in s:
        if ch == ' ': x += .30; continue
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.font = font(face, ch); cu.size = 1; cu.resolution_u = res; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        X = [v.co.x for v in bm.verts]; bmesh.ops.translate(bm, verts=bm.verts[:], vec=(x - min(X), 0, 0)); x += max(X) - min(X) + track; G.append(bm)
    Y = [v.co.y for bm in G for v in bm.verts]; k = min(w / (x - track), hmax / (max(Y) - min(Y))); cy = (max(Y) + min(Y)) / 2
    for bm in G:
        bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-(x - track) / 2, -cy, 0)); bm.normal_update(); bad = [f for f in bm.faces if f.normal.z < 0]; bmesh.ops.reverse_faces(bm, faces=bad); m.add(bm, c, p, r, k)
def poly(m, P, z, c): quad(m, [(x, y, z) for x, y in P], c)
BOLT = [(-.10, -.02), (.06, .52), (.24, .52), (.12, .12), (.27, .12), (-.10, -.52), (.02, -.02)][::-1]
def tri(m, h, c=(0, 0), z=0.):
    """Warning triangle with a flash, height h, centred on c."""
    w = h * .577; T = lambda k: [(c[0] - w * k, c[1] - h * .5 * k - h * .08 * (1 - k)), (c[0] + w * k, c[1] - h * .5 * k - h * .08 * (1 - k)), (c[0], c[1] + h * .5 * k - h * .08 * (1 - k) - h * .06 * (1 - k))]
    poly(m, T(1), z, BLK_S); poly(m, T(.80), z + .002, YEL_S); poly(m, [(c[0] - h * .02 + a * h * .50, c[1] - h * .13 + b * h * .50) for a, b in BOLT], z + .004, BLK_S)
def danger(m, w, p, r=(0, 0, 0), sub=True):
    """Enamel plate TEHLUKE / YUKSEK GERGINLIK with the flash; 2.1 : 1. Without `sub` only the big word."""
    h = w / 2.1; t0, t1 = (.02, .40) if sub else (-.22, .22)
    with m.at(p, r):
        bx(m, w, h, .025, YEL_S, (0, 0, -.0135), b=.004); e = w * .018
        for a, b, c, d in ((-w / 2 + e, -h / 2 + e, w / 2 - e, -h / 2 + e * 2.2), (-w / 2 + e, h / 2 - e * 2.2, w / 2 - e, h / 2 - e), (-w / 2 + e, -h / 2 + e, -w / 2 + e * 2.2, h / 2 - e), (w / 2 - e * 2.2, -h / 2 + e, w / 2 - e, h / 2 - e)): poly(m, [(a, b), (c, b), (c, d), (a, d)], .003, BLK_S)
        tri(m, h * .66, (-w * .315, 0), .003)
        if m.lod: poly(m, [(-w * .125, h * t0), (w * .455, h * t0), (w * .455, h * t1), (-w * .125, h * t1)], .003, RED_S); poly(m, [(-w * .07, h * (t0 + .11)), (w * .40, h * (t0 + .11)), (w * .40, h * (t1 - .11)), (-w * .07, h * (t1 - .11))], .0055, WHT_S); return [poly(m, [(-w * .08, y - h * .045), (w * .41, y - h * .045), (w * .41, y + h * .045), (-w * .08, y + h * .045)], .003, BLK_S) for y in ((-h * .105, -h * .315) if sub else ())]
        poly(m, [(-w * .125, h * t0), (w * .455, h * t0), (w * .455, h * t1), (-w * .125, h * t1)], .003, RED_S); label(m, 'DANGER', w * .52, (w * .165, h * (t0 + t1) / 2, .0055), (0, 0, 0), WHT_S, hmax=h * .30)
        if sub: label(m, 'HIGH', w * .50, (w * .165, -h * .105, .003), (0, 0, 0), BLK_S, hmax=h * .155, res=1); label(m, 'VOLTAGE', w * .56, (w * .165, -h * .315, .003), (0, 0, 0), BLK_S, hmax=h * .155, res=1)
        [poly(m, [(x - .009, y - .009), (x + .009, y - .009), (x + .009, y + .009), (x - .009, y + .009)], .004, GALV) for x in (-w / 2 + e * 3.4, w / 2 - e * 3.4) for y in (-h / 2 + e * 3.4, h / 2 - e * 3.4)]
def board(m, w, h, p):
    """Long enamel board over the gate."""
    with m.at(p):
        bx(m, w, h, .03, YEL_S, (0, 0, -.016), b=.004); e = .022
        for a, b, c, d in ((-w / 2 + e, -h / 2 + e, w / 2 - e, -h / 2 + e * 2), (-w / 2 + e, h / 2 - e * 2, w / 2 - e, h / 2 - e), (-w / 2 + e, -h / 2 + e, -w / 2 + e * 2, h / 2 - e), (w / 2 - e * 2, -h / 2 + e, w / 2 - e, h / 2 - e)): poly(m, [(a, b), (c, b), (c, d), (a, d)], .003, BLK_S)
        for s in (-1, 1): tri(m, h * .74, (s * (w / 2 - .27), .0), .003)
        if m.lod: return [poly(m, [(a, -h * .15), (b, -h * .15), (b, h * .15), (a, h * .15)], .003, BLK_S) for a, b in ((-w * .33, -w * .07), (-w * .02, w * .33))]
        label(m, 'HIGH VOLTAGE', w * .66, (0, 0, .003), (0, 0, 0), BLK_S, hmax=h * .52, res=1, track=.09)
def along(d): return tuple(Vector(d).to_track_quat('Y', 'Z').to_euler())
def skin(m, A, B, mt, only=None):
    """Walls between two rings of points, open ends."""
    bm = bmesh.new(); A, B = [bm.verts.new(q) for q in A], [bm.verts.new(q) for q in B]; n = len(A)
    for i in only or range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    m.add(bm, mt)
def strut(m, a, b, w, t, mt, up=(0, 1, 0)):
    """Flat bar, w wide, t thick along `up`, without end caps; the light build keeps the two broad faces."""
    M, L = frame_of(a, b, up); S = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]; skin(m, [M @ Vector((x, y, -L / 2)) for x, y in S], [M @ Vector((x, y, L / 2)) for x, y in S], mt, (0, 2) if m.lod else None)
def wire(m, a, b, sag=.3, r=.013, c=WIRE, n=8):
    """Three-sided rope hanging from a to b."""
    A, B = Vector(a), Vector(b); n = max(1, n // 2) if m.lod else n; r = r * (1.35 if m.lod else 1.1); P = [A.lerp(B, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]; bm = bmesh.new(); O = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 1, 0))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); v = u.cross(t); O.append([bm.verts.new(p + (u * math.cos(k) + v * math.sin(k)) * r) for k in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)])
    for A, B in zip(O, O[1:]):
        for i in range(3): j = (i + 1) % 3; bm.faces.new((A[i], B[i], B[j], A[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
def bushing(m, p, h, r, n, c=PORC, d=(0, 1, 0), seg=16, foot=None):
    """Ribbed ceramic insulator from p along d: skirts that shed rain, metal foot and cap."""
    with m.at(p, along(d)):
        k = max(1, n // 3) if m.lod else n; q = h / k; P = [(r * .80, 0)]
        for i in range(k): P += [(r * (1 - .18 * i / k), i * q + q * .16), (r * .56, i * q + q * .82)]
        m.lathe(P + [(r * .50, h)], c, seg=10 if m.lod else seg)
        if not m.lod: m.lathe([(r * 1.06, -.05), (r * 1.06, .0), (r * .78, .015)], foot, seg=seg) if foot else None; m.lathe([(r * .46, h - .01), (r * .40, h + .05), (r * .16, h + .06), (r * .16, h + .13)], GALV, seg=8)
def string(m, a, b, n=7, r=.125, c=PORC):
    """Cap-and-pin discs from a (steel) to b (wire)."""
    A, B = Vector(a), Vector(b); L = (B - A).length; k = 3 if m.lod else n; q = L * .82 / k
    with m.at(a, along(B - A)):
        if m.lod: return m.lathe([w for i in range(k) for w in ((r * .3, L * .1 + i * q), (r * 1.05, L * .1 + (i + .45) * q))] + [(.012, L * .92), (.012, L)], c, seg=10)
        skin(m, *[[(.017 * math.cos(t), y, -.017 * math.sin(t)) for t in (0, math.pi / 2, math.pi, math.pi * 1.5)] for y in (0, L)], GALV); m.tor(.030, .010, GALV, (0, .03, 0), axis='z', seg=6, seg2=3)
        for i in range(n): m.lathe([(.030, -.012), (r, -.012), (r * .92, .018), (.034, .056)], c, (0, L * .12 + i * q, 0), seg=14)
def lattice(m, a, b, wa, wb, n, mt, up=(0, 1, 0), corner=.07, brace=.04):
    """Square lattice girder from a to b, half widths wa -> wb, n bays, one diagonal per bay and face, struts at every second node."""
    M, L = frame_of(a, b, up); P = lambda t, x, y: M @ Vector((x * lerp(wa, wb, t), y * lerp(wa, wb, t), (t - .5) * L)); n = max(2, round(n * .55)) if m.lod else n; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; mid = lambda t: M @ Vector((0, 0, (t - .5) * L))
    for i, (x, y) in enumerate(C):
        p, q = P(0, x, y), P(1, x, y); out = (p - mid(0)).normalized()
        if m.lod: M2, L2 = frame_of(p, q, out); S = [(-corner * .5, -corner * .3), (corner * .5, -corner * .3), (0, corner * .5)]; skin(m, [M2 @ Vector((*u, -L2 / 2)) for u in S], [M2 @ Vector((*u, L2 / 2)) for u in S], mt)
        else: angle(m, p, q, corner, mt, .008, tuple(-(p - P(0, *C[(i + 1) % 4])).normalized() if i % 2 == 0 else -(p - P(0, *C[(i - 1) % 4])).normalized()))
        x1, y1 = C[(i + 1) % 4]; nn = tuple((M.to_3x3() @ Vector((x + x1, y + y1, 0))).normalized())
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n; u, v = ((x, y), (x1, y1)) if (j + i) % 2 else ((x1, y1), (x, y)); strut(m, P(t0, *u), P(t1, *v), brace * (1.25 if m.lod else 1), .009, mt, nn)
            if j and j % 2 == 0 and not m.lod: strut(m, P(t0, x, y), P(t0, x1, y1), brace, .009, mt, nn)
def bolts(m, a, b, n, r=.018, mt=GALV, axis='y'):
    """Row of hexagon heads standing on a plate."""
    if m.lod: return
    for i in range(n): m.lathe([(r, -r * .6), (r, r * .6), (.0, r * .7)], mt, Vector(a).lerp(Vector(b), i / max(1, n - 1)), seg=5, axis=axis)
def pale(m, x, k, w, t, c):
    """Pointed flat pale of the palisade fence, foot at (x, 0), k high, turned by t in its plane."""
    C, S = math.cos(t), math.sin(t); f = lambda u, v, z: (x + u * C - v * S, u * S + v * C, z)
    if m.lod: q = [(-w, 0), (w, 0), (w, k), (-w, k)]; quad(m, [f(*u, .004) for u in q], c); return quad(m, [f(*u, .003) for u in q[::-1]], c)
    q = [(-w, 0), (w, 0), (w, k - .07), (0, k), (-w, k - .07)]; quad(m, [f(*u, .007) for u in q], c); quad(m, [f(*u, 0) for u in q[::-1]], c)
    for i, j in ((1, 2), (4, 0)): quad(m, [f(*q[i], .007), f(*q[i], 0), f(*q[j], 0), f(*q[j], .007)], c)

# ---- control house --------------------------------------------------------------------------------------------------
def house(m, R):
    bx(m, WX + .14, .75, WZ + .14, COD, (HX, -.02, HZ), b=.04, seg=2); m.box(WX - .5, 3.4, WZ - .5, GAP, (HX, 2.1, HZ), b=0)
    SW = [(-2.25, 2.25, 1.35, .85), (0, 2.25, 1.35, .85), (2.25, 2.25, 1.35, .85)]
    for f in range(4): # 0 front, 1 yard side, 2 back, 3 far side
        w, d = (WX, WZ / 2) if f % 2 == 0 else (WZ, WX / 2)
        with m.at((HX, 0, HZ), (0, f * math.pi / 2, 0)), m.at((0, 0, d)):
            W = {0: [], 1: [SW[2]], 2: [(-1.2, 2.25, 1.2, .85)], 3: SW}[f]; D = {0: [(0, .35, 1.75, 2.35, 2)], 1: [(-2.35, .35, .95, 2.15, 1)], 2: [], 3: []}[f]
            H = [(x - a / 2, y, x + a / 2, y + b) for x, y, a, b in W] + [(x - a / 2, y, x + a / 2, y + b) for x, y, a, b, _ in D]
            lo = [(a, max(b, .35), c, min(e, 1.35)) for a, b, c, e in H if b < 1.35]; hi = [(a, max(b, 1.35), c, e) for a, b, c, e in H if e > 1.35]
            wall(m, w, 1.35, DADO, lo, t=.25, reveal=CO, cell=1.8, y0=.35, foot=False, back=False); wall(m, w, 3.92, PL, hi, t=.25, reveal=CO, cell=1.8, y0=1.35, foot=False, back=False)
            m.box(w, .035, .012, mat(0x3f5a52, .6), (0, 1.35, .004), b=0) if not D else [m.box(b - a, .035, .012, mat(0x3f5a52, .6), ((a + b) / 2, 1.35, .004), b=0) for a, b in ((-w / 2, H[-1][0]), (H[-1][2], w / 2))]
            for s in (-1, 1): bx(m, .44, 3.52, .07, CO, (s * (w / 2 - .20), 2.12, .035), b=.02)
            for x, y, a, b in W: window(m, x, y, a, b, R, frame=FRM, cols=3, rows=2, sill=CO, broken=.22, depth=.10, f=.035)
            if f == 0:
                door(m, 0, .35, 1.75, 2.35, leaf=pm(0x6f847c, 1.7), frame=PAINTG, depth=.10, leaves=2)
                bx(m, 2.5, .13, .95, CO, (0, 2.98, .47), (.03, 0, 0), b=.03, seg=2); [m.plate([(0, 0), (.62, 0), (0, -.34)], .07, CO, (s * 1.02, 2.93, .0), (0, -math.pi / 2, 0)) for s in (-1, 1)]
                for i, (q, e) in enumerate(((2.3, .95), (1.9, .55))): bx(m, q, .175, e, CO, (0, .0875 + i * .175, e / 2 + .05), b=.02)
                for x in (-1.72, 1.72): louvre(m, .85, .42, (x, 3.30, .012), mt=FEN)
                danger(m, 1.08, (1.51, 2.08, .035)); label(m, '1954', .80, (0, 3.60, .012), (0, 0, 0), mat(0x5b5348, .9), RACING) if not m.lod else None; bulkhead(m, (0, 3.24, .02))
                with m.at((-1.66, 1.58, .03)): fireshield(m)
                conduit(m, [(.16, 3.24, .03), (1.12, 3.24, .03), (1.12, 3.86, .03)], .014)
            if f == 1: # towards the yard: small door, three wall bushings with copper bars, louvres
                door(m, -2.35, .35, .95, 2.15, leaf=pm(0x6f847c, 1.7), frame=PAINTG, depth=.10); bx(m, 1.1, .17, .7, CO, (-2.35, .10, .35), b=.02); tri_plate(m, .36, (-2.35, 1.78, -.045))
                for i, z in enumerate((.75, -.15, -1.05)):
                    x = HZ - z; bx(m, .42, .42, .03, FEN, (x, 3.18, .015), b=.006); bushing(m, (x, 3.18, .05), .46, .095, 4, PORC, (0, .25, 1), 14); bolts(m, (x - .17, 3.35, .034), (x + .17, 3.35, .034), 2, .014, axis='z'); bolts(m, (x - .17, 3.01, .034), (x + .17, 3.01, .034), 2, .014, axis='z')
                louvre(m, 1.3, .85, (.55, .98, .012), mt=FEN, n=9); bx(m, .62, .85, .22, FEN, (-1.15, 1.55, .11), b=.02); conduit(m, [(-1.3, 1.15, .06), (-1.3, .1, .06)], .025); conduit(m, [(-1.0, 1.15, .06), (-1.0, .1, .06)], .025); conduit(m, [(-1.15, 1.95, .06), (-1.15, 3.80, .03)], .016)
                tri_plate(m, .26, (-1.15, 1.62, .226))
            if f == 2: louvre(m, .85, .42, (1.25, 3.30, .012), mt=FEN); louvre(m, 1.1, .8, (1.25, .95, .012), mt=FEN, n=8); danger(m, 1.18, (1.30, 2.15, .03), sub=False)
            if f == 3: downpipe(m, -2.95, 3.86, .07, .05, y0=.40); ladder(m, (1.12, .35, 0), 4.05, w=.42, off=.17, cage=0, over=.75, foot=.4) if not m.lod else None; tri_plate(m, .40, (-1.12, 1.95, .02)); conduit(m, [(-1.55, .4, .03), (-1.55, 3.8, .03)], .016, box_=(-1.55, 1.6, .05))
            for q in {0: [(3, 1.75, .80, 1.3, .9, (.98, .37, 2.06, 1.32)), (4, -1.45, 2.72, 1.3, .8, (-2.06, 2.32, -.90, 3.06)), (5, 1.7, 2.75, 1.3, .5, (1.27, 2.48, 2.06, 3.05))],
                      1: [(6, 1.9, 1.9, 1.4, 1.2, (1.25, 1.37, 3.06, 2.22)), (8, 2.6, .7, 1.4, 1.1, (1.25, .37, 3.06, 1.32))],
                      2: [(9, .1, 2.6, 1.8, 2.2, (-.55, 1.37, .80, 3.9)), (10, -1.4, .8, 1.6, 1.0, (-2.06, .37, .6, 1.32))],
                      3: [(12, -2.2, 1.0, 1.9, 1.3, (-2.85, .37, -.9, 1.32)), (13, 1.2, 3.35, 2.6, .9, (-.6, 3.14, 2.9, 3.90)), (14, 2.4, 1.75, 1.6, .9, (1.42, 1.37, 3.06, 2.20)), (15, -1.12, 2.8, .8, 1.5, (-1.5, 2.25, -.74, 3.9))]}[f]: spall(m, *q)
    # roof: slab with a drip edge, felt, vents, bracket with post insulators over the yard wall
    bx(m, WX + .16, .10, WZ + .16, CO, (HX, 3.93, HZ), b=.02); bx(m, WX + .56, .17, WZ + .56, CO, (HX, 4.06, HZ), b=.035, seg=2); bx(m, WX + .30, .03, WZ + .30, ROOF, (HX, 4.155, HZ), b=0)
    m.lathe([(.27, 4.16), (.16, 4.26), (.16, 4.62), (.26, 4.66), (.27, 4.69), (.0, 4.83)], ZN, (HX - 1.1, 0, HZ + 1.3), seg=12); bx(m, .8, .28, .8, COD, (HX + .6, 4.30, HZ - 1.9), b=.03); bx(m, .9, .05, .9, ZN, (HX + .6, 4.46, HZ - 1.9), (.05, 0, .03), b=.01)
    for z in (.95, -1.25): bar(m, (-1.75, 4.14, z), (-1.75, 5.15, z), .08, .08, ZN); bar(m, (-1.75, 5.05, z), (-2.7, 4.16, z), .05, .05, ZN)
    channel(m, (-1.75, 5.18, 1.25), (-1.75, 5.18, -1.55), .12, .07, ZN)
    for z in (.75, -.15, -1.05): bushing(m, (-1.75, 5.24, z), .45, .085, 4, PORC, seg=12)
def tri_plate(m, h, p, r=(0, 0, 0)):
    with m.at(p, r): w = h * .577; m.plate([(-w * 1.06, -h * .53), (w * 1.06, -h * .53), (0, h * .56)], .012, FRM, (0, 0, -.0075)); tri(m, h)
def fireshield(m):
    """Red board with a hook, a shovel, two buckets; sand box below."""
    rd = mat(0xb3261a, .45, .1, 0, .9); bx(m, 1.05, .95, .035, rd, (0, 0, 0), b=.006)
    if m.lod: bx(m, .95, .50, .42, rd, (0, -.98, .20)); return
    m.tube([(-.40, -.36, .035), (-.40, .36, .035)], .014, WOOD, seg=6); m.plate([(-.08, 0), (.08, 0), (.09, -.18), (0, -.26), (-.09, -.18)], .008, DARK, (-.40, -.18, .045)); m.tube([(.40, -.40, .035), (.40, .36, .035)], .014, WOOD, seg=6); m.tube([(.40, .36, .035), (.40, .43, .035), (.33, .40, .035)], .010, DARK, seg=5)
    for x in (-.15, .15): m.lathe([(.001, -.20), (.05, -.19), (.120, .06), (.105, .03), (.001, -.02)], rd, (x, .02, .15), seg=9); m.tube([(x - .115, .08, .15), (x, .22, .10), (x + .115, .08, .15)], .005, GALV, seg=4)
    bx(m, .95, .50, .42, rd, (0, -.98, .20), b=.015); bx(m, 1.0, .04, .47, rd, (0, -.71, .20), (.10, 0, 0), b=.008); label(m, 'SAND', .34, (0, -.99, .415), (0, 0, 0), WHT_S)

# ---- transformer ------------------------------------------------------------------------------------------------------
def fin(m, x, s):
    """One pressed radiator element, thin at both edges."""
    z0, z1, t = s * .66, s * 1.10, .021 if not m.lod else .05; P = [(x, z0), (x - t, z0 + s * .04), (x - t, z1 - s * .04), (x, z1), (x + t, z1 - s * .04), (x + t, z0 + s * .04)] if not m.lod else [(x - t, z0), (x - t, z1), (x + t, z1), (x + t, z0)]; P = P if s < 0 else P[::-1]
    A, B = [(a, .92, b) for a, b in P], [(a, 2.12, b) for a, b in P]; skin(m, A[::-1], B[::-1], TR); quad(m, B[::-1], TR); quad(m, A, TR)
def transformer(m):
    bx(m, 3.7, .62, 2.6, CO, (0, .09, 0), b=.05, seg=2); poly3 = [(.2, 1.12), (.55, 1.18), (1.05, 1.10), (1.35, .85), (1.45, .5), (1.2, .42), (.8, .55), (.35, .7)]; quad(m, [(x, .404, z) for x, z in poly3], mat(0x17130e, .16, .1, 0, .2))
    for z in (-.42, .42):
        ibeam(m, (-1.6, .46, z), (1.6, .46, z), .12, .10, RST)
        for x in (-.72, .72): s = math.copysign(1, z); m.lathe([(.0, .035), (.125, .035), (.125, -.03), (.155, -.035), (.155, -.055), (.0, -.055)][::-1], RST, (x, .645, z), (0, 0 if s > 0 else math.pi, 0), seg=18, axis='z'); bx(m, .16, .20, .16, TR, (x, .72, z))
    bx(m, 2.15, .10, 1.10, TR, (0, .80, 0), b=.01); bx(m, 2.0, 1.45, .92, TR, (0, 1.56, 0), b=.06, seg=2); bx(m, 2.2, .05, 1.12, TR, (0, 2.29, 0), b=.01); bx(m, 2.16, .045, 1.08, TR, (0, 2.342, 0), b=.012)
    for z in (-1, 1): bolts(m, (-1.0, 2.37, z * .50), (1.0, 2.37, z * .50), 8, .020)
    for s in (-1, 1): [bx(m, .05, 1.40, .07, TR, (s * 1.025, 1.55, z), b=.006) for z in (-.28, .28)]; bx(m, .05, .07, .90, TR, (s * 1.025, 1.55, 0), b=.006)
    for s in (-1, 1): # radiators: headers and pressed fins
        for y in (.98, 2.06): m.tube([(-.92, y, s * .62), (.92, y, s * .62)], .048, TR, seg=8, straight=True); [m.tube([(x, y, s * .44), (x, y, s * .62)], .042, TR, seg=7, cap=False) for x in (-.6, .6)]
        n = 11 if not m.lod else 5
        for i in range(n): x = (i / (n - 1) - .5) * 1.76; fin(m, x, s)
        if not m.lod: [m.tube([(-.92, y, s * 1.09), (.92, y, s * 1.09)], .010, TR, seg=4, cap=False) for y in (1.25, 1.80)]
    # conservator with gauge, relay, breather
    with m.at((1.36, 3.02, 0)):
        e = [(.001, .800), (.110, .792), (.190, .768), (.238, .728), (.255, .672)] if not m.lod else [(.001, .80), (.15, .785), (.255, .70)]; m.lathe([(a, -b) for a, b in e] + e[::-1], TR, seg=36 if not m.lod else 16, axis='z'); [m.lathe([(.25, z - .025), (.270, z - .02), (.270, z + .02), (.25, z + .025)], TR, seg=36, axis='z') for z in ((-.42, .42) if not m.lod else ())]
        m.cyl(.095, .03, GALV, (0, 0, .80), axis='z', seg=24); m.cyl(.078, .012, mat(0xf2efe4, .2), (0, 0, .818), axis='z', seg=24, b=0); m.box(.010, .10, .004, RED_S, (.012, .02, .826), (0, 0, -.5), b=0); m.cyl(.05, .07, TR, (0, .27, .2), seg=8)
    for z in (-.42, .42): bar(m, (.98, 2.35, z), (1.30, 2.80, z), .07, .07, TR); bar(m, (1.02, 1.95, z), (1.44, 2.80, z), .06, .06, TR)
    m.tube([(1.36, 2.78, .12), (1.36, 2.58, .12), (1.10, 2.50, .10), (.86, 2.46, .06), (.86, 2.36, .06)], .036, TR, seg=8, straight=True); bx(m, .17, .15, .13, mat(0xa8442c, .45, .2), (1.02, 2.50, .09), (0, 0, .25), b=.01)
    m.tube([(1.42, 2.80, -.5), (1.42, 2.55, -.5), (1.30, 2.45, -.5), (1.30, 1.75, -.5)], .014, TR, seg=5, straight=True); m.cyl(.055, .20, mat(0x9fc4d8, .08, 0, 0, .2), (1.30, 1.66, -.5), seg=10); m.cyl(.062, .03, DARK, (1.30, 1.77, -.5), seg=10); m.cyl(.062, .03, DARK, (1.30, 1.55, -.5), seg=10)
    for i, x in enumerate((-.78, -.08, .62)): bushing(m, (x, 2.42, .20), .92, .125, 9, PORC, (x * .10, 1, .10), 20, foot=TR); m.lathe([(.16, 2.36), (.16, 2.42), (.12, 2.44)], TR, (x, 0, .20), seg=20)
    for x in (-.86, -.50, -.14, .22): bushing(m, (x, 2.36, -.28), .40, .075, 3, PORW, (0, 1, -.12), 14)
    bx(m, .34, .46, .16, FEN, (-1.13, 1.35, .15), b=.015); conduit(m, [(-1.14, 1.12, .15), (-1.14, .42, .15)], .022); m.box(.30, .20, .008, ALU, (-.0, 2.12, .466), b=0); tri_plate(m, .30, (-1.225, 1.40, .15), (0, -math.pi / 2, 0)); m.tube([(-.95, .92, .44), (-.95, .92, .58)], .03, TR, seg=7); m.tor(.055, .010, mat(0xb8281a, .4, .3), (-.95, .92, .60), axis='z', seg=12, seg2=4)
TOPS = [(TX + x + x * .10 * 1.05, 2.42 + 1.05, TZ + .20 + .10) for x in (-.78, -.08, .62)]

# ---- gantries, bars, wires ------------------------------------------------------------------------------------------------
LEG = (.25, 5.45)
def gantry(m, z, s):
    """Portal along x at z; s = direction towards the other one."""
    for x in LEG:
        bx(m, .95, .62, .95, CO, (x, .10, z), b=.04); bx(m, .66, .03, .66, ZN, (x, .425, z), b=0); bolts(m, (x - .27, .45, z + .27), (x + .27, .45, z + .27), 2, .026); bolts(m, (x - .27, .45, z - .27), (x + .27, .45, z - .27), 2, .026)
        lattice(m, (x, .43, z), (x, 8.0, z), .27, .15, 10, ZN, (0, 0, 1)); m.tube([(x, 7.9, z), (x, 8.75, z)], [.035, .012], ZN, seg=6); bx(m, .36, .03, .36, ZN, (x, 8.0, z), b=0)
    lattice(m, (LEG[0] - .62, 7.30, z), (LEG[1] + .62, 7.30, z), .17, .17, 10, ZN, corner=.055, brace=.036)
    for e in (-1, 1): x0, x1 = (LEG[0] - .35, LEG[1] + .35)[::e]; channel(m, (x0, 4.70, z + e * .24), (x1, 4.70, z + e * .24), .14, .06, ZN)
    for i, x in enumerate(PX):
        if not m.lod: bx(m, .22, .02, .56, ZN, (x, 4.78, z), b=0)
        bushing(m, (x, 4.83, z), .52, .11, 5, PORC, foot=GALV); bx(m, .12, .06, .10, PH[i], (x, 5.47, z), b=.01)
        string(m, (x, 7.16, z + s * .10), (x, 7.02, z + s * 1.08)); string(m, (x + .45, 7.12, z), (x + .45, 6.42, z), 5, .10, PORW) if not m.lod and i != 1 else None
def tee(m, i, z):
    """Point at depth z on the conductor that hangs between the strings of phase i, on the very chord the wire is drawn with."""
    n = 4 if m.lod else 8; t = (G1 - 1.08 - z) / (G1 - G2 - 2.16) * n; k = min(n - 1, int(t)); f = lambda j: 1.68 * j / n * (1 - j / n); return Vector((PX[i], 7.02 - lerp(f(k), f(k + 1), t - k), z))
def lines_(m):
    for i, x in enumerate(PX):
        m.tube([(x, 5.50, G1 + .28), (x, 5.50, G2 - .28)], .034, PH[i], seg=7 if not m.lod else 5, straight=True)                     # bus bars
        a, b = (x, 7.02, G1 - 1.08), (x, 7.02, G2 + 1.08); wire(m, a, b, .42); [m.cyl(.03, .16, GALV, p, (.2, 0, 0), axis='z', seg=6, b=0) for p in (a, b)]   # span between the strings
        wire(m, (x, 6.93, G1 - 1.35), (x, 5.53, G1 - .35), -.22, .011, n=6); wire(m, (x, 5.48, TZ + .15), TOPS[i], -.10, .013, n=7)                         # jumper, dropper to the transformer
        if not m.lod: bx(m, .07, .09, .07, GALV, (x, 5.50, TZ + .15), b=0); m.sph(.035, GALV, TOPS[i], seg=8)
    for z in (G1, G2): wire(m, (LEG[0], 8.70, z), (LEG[1], 8.70, z), .30, .008)
    for x in LEG: wire(m, (x, 8.70, G1), (x, 8.70, G2), .35, .008)
    for i, z in enumerate((.75, -.15, -1.05)): # low side: house bushings to transformer; roof bracket to the conductors between the gantries
        wire(m, (-.94, 3.31, z), (TX - .86 + i * .36, 2.88, TZ - .33), .22, .014, COP); q = tee(m, i, z - .30 - .12 * i); wire(m, (-1.75, 5.80, z), q, .24, .011); bx(m, .045, .075, .10, GALV, q, b=0) if not m.lod else None; wire(m, (-1.75, 5.80, z), (-.92, 3.34, z), -.12, .011, n=6)
    if not m.lod: m.tube([(PX[2] + .45, 6.42, G1), (PX[2] + .46, 5.6, G1 + .03), (PX[2] + .52, 4.2, G1 + .10), (PX[2] + .44, 3.0, G1 + .06), (PX[2] + .60, 2.55, G1 + .14), (PX[2] + .72, 2.75, G1 + .20)], .011, WIRE, seg=4, per=3)   # a torn end

def stork(m, p, yaw=0.):
    """Nest of sticks around the spike of a gantry leg, and its owner."""
    R = random.Random(21); tw = [mat(c, .95, 0, 0, .8) for c in (0x6a543a, 0x8a7350, 0x4c3c2a)]; wh, bl, rd = mat(0xf4efe2, .8, 0, 0, .3), mat(0x16171a, .7, 0, 0, .3), mat(0xc8371c, .5, 0, 0, .3)
    with m.at(p, (0, yaw, 0)):
        m.lathe([(.16, -.02), (.34, .03), (.47, .12), (.56, .27), (.50, .36), (.30, .30), (.0, .26)] if not m.lod else [(.16, -.02), (.44, .10), (.56, .27), (.50, .36), (.30, .30), (.0, .26)], tw[0], seg=20 if not m.lod else 14)
        for i in range(46 if not m.lod else 0):
            a = R.random() * TAU; y = R.uniform(.05, .36); r = lerp(.36, .56, min(1, y / .26)) * R.uniform(.96, 1.06); c = Vector((math.cos(a) * r, y, math.sin(a) * r)); d = Vector((-math.sin(a), R.uniform(-.30, .30), math.cos(a))) + Vector((math.cos(a), 0, math.sin(a))) * R.uniform(-.25, .55); d = d.normalized() * R.uniform(.13, .30); wire(m, c - d, c + d, 0, .011, R.choice(tw), 1)
        with m.at((.04, .31, .20)):
            if m.lod:
                for x, z in ((-.045, .0), (.045, .03)): strut(m, (x, 0, z), (x, .50, z - .03), .018, .018, rd)
                m.lathe([(.0, -.30), (.075, -.20), (.130, -.02), (.125, .12), (.075, .23), (.035, .30)], wh, (0, .60, .02), (1.05, 0, 0), seg=10); m.lathe([(.0, -.27), (.10, -.16), (.135, -.02), (.10, .08), (.0, .12)], bl, (0, .60, -.10), (1.22, 0, 0), seg=8)
                wire(m, (0, .72, .25), (0, 1.02, .30), 0, .036, wh, 2); m.lathe([(.0, -.06), (.048, -.02), (.044, .03), (.0, .07)], wh, (0, 1.04, .32), (1.45, 0, 0), seg=8); m.lathe([(.020, .0), (.0, .25)], rd, (0, 1.03, .37), (1.78, 0, 0), seg=8)
            else:
                for x, z in ((-.045, .0), (.045, .03)): m.tube([(x, -.02, z), (x, .25, z + .012), (x * .9, .50, z - .03)], [.0085, .012, .0095], rd, seg=6, straight=True)
                for x, z in ((-.045, .0), (.045, .03)): m.lathe([(.012, -.055), (.032, .02), (.040, .10)], wh, (x * .9, .50, z - .03), seg=8)
                m.lathe([(.0, -.33), (.036, -.27), (.078, -.19), (.112, -.10), (.131, .0), (.128, .09), (.105, .17), (.074, .235), (.050, .285), (.040, .33)], wh, (0, .60, .02), (1.05, 0, 0), seg=16)
                with m.at((0, .615, -.09), (1.24, 0, 0), (1.04, 1, .80)): m.lathe([(.0, -.33), (.040, -.27), (.088, -.17), (.122, -.05), (.126, .03), (.104, .10), (.058, .145), (.0, .16)], bl, seg=16)
                m.tube([(0, .715, .225), (0, .79, .300), (0, .88, .314), (0, .975, .286), (0, 1.045, .300)], [.050, .042, .034, .030, .036], wh, seg=10, per=3); m.lathe([(.0, -.066), (.028, -.056), (.046, -.026), (.049, .006), (.040, .040), (.024, .066), (.014, .078)], wh, (0, 1.052, .318), (1.52, 0, 0), seg=12)
                m.lathe([(.021, .0), (.017, .08), (.010, .18), (.0, .27)], rd, (0, 1.052, .380), (1.70, 0, 0), seg=8); [m.sph(.0085, bl, (x, 1.066, .345), seg=6) for x in (-.040, .040)]
# ---- yard ---------------------------------------------------------------------------------------------------------------------
Z0, Z1, X0, X1 = -4.3, 4.3, -1.4, 6.3; GATE = (1.2, 4.4)
POSTS = [(-1.4, Z1), (-.1, Z1), (1.2, Z1), (4.4, Z1), (5.35, Z1), (X1, Z1), (X1, 2.58), (X1, .86), (X1, -.86), (X1, -2.58), (X1, Z0), (4.76, Z0), (3.22, Z0), (1.68, Z0), (.14, Z0), (-1.4, Z0)]
def pales(m, a, b, R, h=2.0, y0=.16, lean=0., gap=.158, wound=0.):
    """Palisade panel between two points on the ground: two rails and flat pointed pales, leaning out by `lean`."""
    A, B = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); d = B - A; L = d.length; yaw = math.atan2(-d.z, d.x)
    with m.at(tuple(A), (0, yaw, 0)), m.at((0, y0, 0), (lean, 0, 0)):
        for y in (.28, h - .38): strut(m, (.03, y, -.022), (L - .03, y, -.022), .045, .035, FEN, (0, 0, 1))
        n = max(2, round((L - .10) / (gap * (1.8 if m.lod else 1)))); w = .019 if not m.lod else .028
        for i in range(n):
            x = .05 + (i + .5) * (L - .10) / n; t = R.uniform(-.018, .018); k = h + R.uniform(-.015, .015)
            if not m.lod and R.random() < wound: t = R.uniform(-.22, .22); k *= R.uniform(.55, .95)
            c = RST if R.random() < .16 else FEN
            pale(m, x, k, w, 0 if m.lod else t, c)
def yard(m, R):
    bx(m, X1 - X0 + .1, .46, Z1 - Z0 + .1, YARD, ((X0 + X1) / 2 + .02, -.17, 0), b=0)
    for x0, x1, z0, z1 in ((X0 - .12, GATE[0] + .12, Z1 - .12, Z1 + .12), (GATE[1] - .12, X1 + .12, Z1 - .12, Z1 + .12), (X0 - .12, X1 + .12, Z0 - .12, Z0 + .12), (X1 - .12, X1 + .12, Z0 + .12, Z1 - .12), (X0 - .12, X0 + .12, Z0 + .12, HZ - WZ / 2 - .05), (X0 - .12, X0 + .12, HZ + WZ / 2 + .05, Z1 - .12)): bx(m, x1 - x0, .34, z1 - z0, COD, ((x0 + x1) / 2, .06, (z0 + z1) / 2), b=.02)
    for i, (x, z) in enumerate(POSTS):
        o = Vector((x - 2.4, 0, z)); o = Vector((0, 0, math.copysign(1, z))) if abs(z) > 4 else Vector((1, 0, 0)); g = x in GATE and z == Z1
        bx(m, .10 if not g else .14, 2.2 if not g else 3.0, .10 if not g else .14, FEN, (x, 1.2 if not g else 1.6, z), b=0 if not g else .02)
        if not g: bar(m, (x, 2.28, z), (x + o.x * .26, 2.62, z + o.z * .26), .04, .04, FEN)
        else: m.lathe([(.125, 3.08), (.125, 3.12), (.0, 3.24)], FEN, (x, 0, z), seg=8 if m.lod else 4, a0=math.pi / 4)
    seq = [(0, 1), (1, 2), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15)]
    for k, (i, j) in enumerate(seq): pales(m, POSTS[i], POSTS[j], R, lean=0 if k not in (6, 11) else (.13 if k == 6 else .09), wound=.03 if k not in (6, 11) else .22)
    pales(m, (X0, Z0), (X0, HZ - WZ / 2 - .05), R); pales(m, (X0, HZ + WZ / 2 + .05), (X0, Z1), R)
    for q in range(3) if not m.lod else (2,): # barbed wire on the brackets
        f = (q + .5) / 3; P = [(x + (.26 * f if abs(z) < 4 or x == X1 else 0), 2.28 + .34 * f, z + (math.copysign(.26 * f, z) if abs(z) > 4 else 0)) for x, z in POSTS]
        for i, j in seq: wire(m, P[i], P[j], .03 + .05 * R.random(), .008, WIRE, 2)
        if not m.lod: [[quad(m, w, WIRE) for w in ((c - d, c + n, c + d, c - n), (c - n, c + d, c + n, c - d))] for i, j in seq for t in (.3, .7) for c in [Vector(P[i]).lerp(Vector(P[j]), t) - Vector((0, .045, 0))] for d in [Vector((R.uniform(-1, 1), R.uniform(.3, 1), R.uniform(-1, 1))).normalized() * .042] for n in [d.orthogonal().normalized() * .009]]
    # gate: two leaves with frames, chain and lock, the plate
    for s, x in ((1, GATE[0]), (-1, GATE[1])):
        with m.at((x + s * .09, .16, Z1), (0, 0 if s > 0 else math.pi, 0)):
            w = 1.50; [bar(m, a, b, .05, .05, FEN) for a, b in (((0, .1, 0), (w, .1, 0)), ((0, 2.05, 0), (w, 2.05, 0)), ((0, .08, 0), (0, 2.07, 0)), ((w, .08, 0), (w, 2.07, 0)), ((.02, .12, 0), (w - .02, 2.03, 0)))]
        a, b = sorted((x + s * .11, x + s * 1.57)); pales(m, (a, Z1 + .03), (b, Z1 + .03), R, h=1.95, y0=.22)
    danger(m, .96, (2.0, 1.36, Z1 + .085), sub=False); board(m, 3.16, .46, (2.8, 2.80, Z1 + .105)); tri_plate(m, .34, (5.85, 1.45, Z1 + .026)); tri_plate(m, .34, (X1 + .026, 1.45, 1.72), (0, math.pi / 2, 0)); tri_plate(m, .34, (.91, 1.45, Z0 - .026), (0, math.pi, 0))
    if not m.lod: m.tube([(2.70, 1.15, Z1 + .05), (2.80, 1.02, Z1 + .09), (2.90, 1.15, Z1 + .05), (2.88, 1.24, Z1 - .02), (2.72, 1.24, Z1 - .02), (2.70, 1.15, Z1 + .05)], .013, GALV, seg=5, straight=True); bx(m, .07, .09, .03, BRASS, (2.80, .97, Z1 + .09), b=.008)
    # cable duct from the house to the transformer: concrete lips, slabs, one lifted off
    z, x0, x1 = 1.42, -1.40, 2.35
    for s in (-1, 1): bx(m, x1 - x0, .20, .10, CO, ((x0 + x1) / 2, .10, z + s * .32), b=.01)
    bx(m, .10, .20, .74, CO, (x1 + .02, .10, z), b=.01); m.box(x1 - x0, .012, .56, DIRTY, ((x0 + x1) / 2, .068, z), b=0); n = 8
    for k in (-.16, 0, .15): m.tube([(x0, .115, z + k), (.2, .11, z + k * .8), (x1, .115, z + k)], .035, BLACK, seg=6, per=2)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; w = (x1 - x0) / n - .02
        if i == 4: bx(m, w, .06, .70, CO, (x + .15, .30, z + .62), (.62, .12, .05), b=.008)
        elif i != 5: bx(m, w, .06, .70, CO, (x, .225 + R.uniform(-.004, .006), z), (0, R.uniform(-.02, .02), R.uniform(-.015, .015)), b=.008)
    # leaning lamp beside the gate
    with m.at((-.75, .05, 3.86), (.13, 0, -.10)):
        bx(m, .42, .30, .42, CO, (0, .06, 0), b=.03); m.lathe([(.075, .15), (.072, .9), (.060, .95), (.052, 2.6), (.045, 4.3), (.001, 4.32)], ZN, seg=9); barnlamp(m, (0, 4.05, .03), reach=.85, up=.45, s=1.15); bx(m, .13, .24, .09, FEN, (0, 1.35, .09)); m.tube([(0, .4, .075), (0, 1.25, .075)], .012, GALV, seg=5) if not m.lod else None
    # spare drum of cable, oil barrels, broken insulators
    with m.at((-2.32, .0, 3.785), (0, -.03, 0)), m.at((0, .56, 0), (-.13, 0, 0)):
        for s in (-1, 1): m.cyl(.56, .05, WOODG, (0, 0, s * .27), axis='z', seg=20, b=0)
        if m.lod: poly(m, [(-.07, -.07), (.07, -.07), (.07, .07), (-.07, .07)], .298, DARK)
        else: m.cyl(.07, .02, DARK, (0, 0, .30), axis='z', seg=10, b=0)
        m.lathe([(.42 + .022 * (i % 2), -.245 + i * .07) for i in range(8)] if not m.lod else [(.43, -.245), (.43, .245)], BLACK, seg=14, axis='z')
        for k in range(-3, 4) if not m.lod else (): q = math.sqrt(.555 ** 2 - (k * .15 + .02) ** 2); poly(m, [(-q, k * .15 - .006), (q, k * .15 - .006), (q, k * .15 + .006), (-q, k * .15 + .006)], .2965, DIRTY)
    m.lathe([(.27, .06), (.29, .07), (.29, .34), (.31, .36), (.29, .38), (.29, .63), (.31, .65), (.29, .67), (.29, .94), (.26, .94), (.0, .92)] if not m.lod else [(.29, .06), (.29, .94), (.0, .92)], mat(0x3f6a72, .5, .3, 0, 1), (5.60, 0, -1.75), seg=12)
    if not m.lod:
        for i in range(4): x, zz = R.uniform(4.75, 5.8), R.uniform(1.0, 2.0); m.lathe([(.030, -.012), (.125, -.012), (.115, .018), (.036, .050), (.030, .09), (.0, .09)], PORC if i % 3 else PORW, (x, .13, zz), (R.uniform(.4, 1.8), R.random() * 6, 0), seg=8)
def straight(L):
    """One projection per triangle for the tiling pictures. The kit chooses it corner by corner from the soft normals, which squeezes the picture into stripes on every chamfer."""
    def ax(n): q = np.abs(n); return np.where((q[..., 0] > q[..., 1]) & (q[..., 0] >= q[..., 2]), 0, np.where(q[..., 1] > q[..., 2], 1, 2))
    def flat(p, a): return np.stack([np.where(a == 0, p[..., 2], p[..., 0]), np.where(a == 1, p[..., 2], p[..., 1])], -1)
    for k, q in L.items():
        if not k.startswith('tex:'): continue
        P, U = (np.asarray(q[n], 'f8').reshape(-1, 3, d) for n, d in (('pos', 3), ('uv', 2))); A = ax(np.asarray(q['nor'], 'f8').reshape(-1, 3, 3)); W = flat(P, A); s = np.abs(W).sum((1, 2)) / np.maximum(np.abs(U).sum((1, 2)), 1e-9); s = s[:, None, None]
        mixed = (A != A[:, :1]).any(1) & (np.abs(W / s - U).max((1, 2)) < 2e-3); B = ax(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))[:, None]; U[mixed] = (flat(P, np.repeat(B, 3, 1)) / s)[mixed]; q['uv'] = U.reshape(-1, 2).astype(q['uv'].dtype)
    return L
def make(lod):
    m = Model('substation', None, lod); R = random.Random(7)
    yard(m, R); house(m, R)
    with m.at((TX, 0, TZ)): transformer(m)
    gantry(m, G1, -1); gantry(m, G2, 1); lines_(m); stork(m, (LEG[0], 8.02, G1), -.7)
    # collision: house with its steps, transformer, posts, feet of the gantries, cable drum. Wires and pales never collide; no car fits between two posts
    colbox(m, WX + .10, 4.1, WZ + .10, (HX, 2.05, HZ)); colbox(m, 2.3, .34, .95, (HX, .17, 3.85)); colbox(m, 3.7, 2.5, 2.6, (TX, 1.25, TZ)); [colbox(m, .16, 2.3, .16, (x, 1.15, z)) for x, z in POSTS + [(2.8, Z1)]]; [colbox(m, .6, 8.0, .6, (x, 4.0, z)) for x in LEG for z in (G1, G2)]; colbox(m, 1.15, 1.1, .74, (-2.32, .55, 3.79))
    return straight(m.build(rays=24))
