"""Touring caravan of the sixties in polished, riveted aluminium: 6.5 m with its drawbar, 2.25 m wide, 2.6 m high. Origin on the ground in the middle.
Coupling at +z, door, step and awning rail on -x, soot above the burnt-out window on +x, a dent in the tail corner on -x."""
from build_parts import *
VIEWS = [((5.4, 1.9, 6.4), (0, 1.25, .3), 40), ((-5.6, 2.2, -6.0), (0, 1.2, -.4), 40), ((7.4, 1.7, -1.6), (0, 1.3, -.4), 42), ((-4.6, 1.5, 3.6), (-.4, 1.2, .8), 44), ((0, 1.5, 8.4), (0, 1.3, 2), 34), ((3.8, 4.6, -5.0), (0, 1.5, -.6), 42)]
OZ = -.53                                    # everything is built with the axle side of things round z = 0 and then centred
ZA, ZB, ZF, ZR, HW = 1.62, -1.80, 2.62, -2.72, 1.125   # straight part of the flanks, nose and tail, half width
VW, RS = 2.05, .50; A0 = math.atan(2 * .055 / .80); VT = VW + RS * (math.radians(82) - A0)   # top of the wall, radius of the shoulder, last ring
HUB, WR = (-.75, .335), .34

# ---- the shape: a = distance along the wall from the middle of the nose (+ left flank, - right flank), v = height, above VW along the shoulder ----
def prof(v):
    if v < .62: return v, .055 * (.63 / .80) ** 2 + .10 * (1 - math.sqrt(max(0, 1 - ((.62 - v) / .12) ** 2)))
    if v <= VW: return v, .055 * ((v - 1.25) / .80) ** 2
    t = A0 + (v - VW) / RS; return VW + RS * (math.sin(t) - math.sin(A0)), .055 + RS * (math.cos(A0) - math.cos(t))
def raw(q, v): # q: 0 nose .. 1 flank .. 2 flank .. 3 tail
    y, i = prof(v); w = HW - i; e = max(0, i - .055); za, zb = ZA - 1.2 * e, ZB + 1.2 * e
    if 1 <= q <= 2: return (w, y, lerp(za, zb, q - 1))
    f = q < 1; t = ((1 - q) if f else (q - 2)) * math.pi / 2; n = 2 / (2.6 if f else 2.4); return (w * max(0, math.cos(t)) ** n, y, (za + (ZF - 1.9 * i - za) * math.sin(t) ** n) if f else (zb + (ZR + 1.7 * i - zb) * math.sin(t) ** n))
_q = np.linspace(0, 3, 1501); _p = np.array([raw(q, 1.6) for q in _q]); _s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))]); S = float(_s[-1])
aq = lambda q: float(np.interp(q, _q, _s)); az = lambda z: aq(1 + (ZA - z) / (ZA - ZB))
def at0(a, v):
    if abs(a) > S: a = math.copysign(2 * S - abs(a), -a)
    x, y, z = raw(float(np.interp(abs(a), _s, _q)), v); return Vector((math.copysign(x, a), y, z))
def nrm(a, v, e=.004):
    n = (at0(a + e, v) - at0(a - e, v)).cross(at0(a, min(v + e, VT)) - at0(a, v - e)); p = at0(a, v); return (n if n.dot(p - Vector((0, 1.3, clamp(p.z, -1.5, 1.4)))) > 0 else -n).normalized()
def W(a, v, h=0.): return at0(a, v) + nrm(a, v) * h if h else at0(a, v)
SHEET = [None]
def SK(a, v, h=0.):
    """Point h above the sheet as it was built (pillows, dent and facets included)."""
    p, n = at0(a, v), nrm(a, v); q = SHEET[0].ray_cast(p + n * .08, -n, .20)[0]; return (q if q is not None else p + n * bump(a, v)) + n * h
SEAM = [aq(.80), az(.56), az(-.28), az(-1.22), aq(2.2)]; ROWS = [.50, 1.06, 1.16, VW, 2.33, VT]
WIN = dict(bow=(-aq(.62), 1.30, aq(.62), 1.92, .085), side=(az(1.45), 1.30, az(.62), 1.92, .08), rear=(az(-.36), 1.30, az(-1.14), 1.92, .08), tail=(S - .52, 1.30, S + .52, 1.92, .08), door=(az(.36), 1.38, az(.02), 1.84, .08)); # corner radius below .087: the frame must cover the corner of the square hole
ARCH = (az(HUB[0] + .47), .3, az(HUB[0] - .47), .88)
HATCH = (aq(2.10), .715, aq(2.10) + .46, .975); DENT = (-aq(2.36), 1.47)
def bump(a, v):
    """Every sheet is a little pillow between its rivets; one corner met a gate post."""
    b = abs(a); i = sum(b > s for s in SEAM); e = [-SEAM[0]] + SEAM + [2 * S - SEAM[-1]]; u = (b - e[i]) / (e[i + 1] - e[i]); j = max(0, sum(v > r + 1e-6 for r in ROWS) - 1); t = (v - ROWS[j]) / (ROWS[min(j + 1, 5)] - ROWS[j]) if j < 5 else 0; h = .008 * math.sin(math.pi * clamp(u)) * math.sin(math.pi * clamp(t)) if j not in (1,) else 0
    x, y = a - DENT[0], v - DENT[1]; x, y = x * .92 + y * .39, y * .92 - x * .39; d = math.hypot(x * .72, y * 1.25); k = math.hypot(x + .10, y + .02); return h - .068 * math.exp(-(d / .165) ** 2) - .030 * math.exp(-(k / .085) ** 2) + .010 * math.exp(-((d - .29) / .06) ** 2)

ALU_ = [0xc6cacd, 0xced2d4, 0xbcc1c5, 0xd3d5d5, 0xc2c5c4, 0xcacdd1]; PANEL = [mat(c, r, 1, 0, .55) for c, r in zip(ALU_, (.18, .31, .24, .14, .36, .22))]; OXID = mat(0xc4c6c4, .36, .95, 0, .8)
BANDC = mat(0xb8482c, .42, .05, 0, .9); FRAME = mat(0xb9bdbf, .28, .95, 0, .6); LINER = mat(0x8a6a46, .8, 0, 0, .3); SEAL = mat(0x17181a, .8, 0, 0, .4); CURT = mat(0x4f7f86, .92, 0, 0, .3); SEATC = mat(0xb5622e, .9, 0, 0, .4); BIRCH = mat(0xa9845a, .7, 0, 0, .4); BEAM = mat(0x3a3533, .75, .3, 0, 1.2); BOTTLE = mat(0x5f93a6, .45, .15, 0, 1.1); SOOT = mat(0x15110e, .95, 0, 0, .3)

# ---- helpers ---------------------------------------------------------------------------------------------
def put(m, P, q, out, close=False):
    """Grid of points turned so that it looks along out(centre)."""
    t = 0; nj = len(P[0])
    for i in range(len(P) - 1):
        for j in range(nj if close else nj - 1): a, b, c, d = Vector(P[i][j]), Vector(P[i][(j + 1) % nj]), Vector(P[i + 1][(j + 1) % nj]), Vector(P[i + 1][j]); t += (c - a).cross(d - b).dot(out((a + b + c + d) / 4))
    m.grid(P, q, close_u=close, sub=0, flip=t < 0)
OUT = lambda c: Vector((c.x, 0, c.z - clamp(c.z, -1.4, 1.2))); IN = lambda c: -OUT(c)
def rpts(a0, v0, a1, v1, r, n=3):
    """Rounded rectangle: [(point, outward direction)] in the (a, v) plane."""
    o = []
    for (cx, cy), t0 in zip(((a1 - r, v1 - r), (a0 + r, v1 - r), (a0 + r, v0 + r), (a1 - r, v0 + r)), (0, .5, 1, 1.5)): o += [((cx + r * math.cos(t), cy + r * math.sin(t)), (math.cos(t), math.sin(t))) for t in (t0 * math.pi + k / n * math.pi / 2 for k in range(n + 1))]
    return o
def dense(L, step):
    o = []
    for (p, n), (q, k) in zip(L, L[1:] + L[:1]):
        d = math.dist(p, q); c = max(1, round(d / step)); o += [((lerp(p[0], q[0], i / c), lerp(p[1], q[1], i / c)), n) for i in range(c)]
    return o
def loop(m, L, pr, mt, close=True, on=W):
    """Moulding along a line on the shell: pr = [(outwards in the surface, height above it)], outer edge first."""
    P = [[on(p[0] + n[0] * a, p[1] + n[1] * a, h) for p, n in L] for a, h in pr]; c = sum((Vector(p) for p in P[0]), Vector()) / len(P[0]); i = max(range(len(pr) - 1), key=lambda k: abs(pr[k][0] - pr[k + 1][0])); p0, n0 = L[0]; q = (Vector(P[i][1]) - Vector(P[i][0])).cross(Vector(P[i + 1][0]) - Vector(P[i][0])); m.grid(P, mt, close_u=close, sub=0, flip=q.dot(nrm(*p0)) < 0)
def patch(m, a0, v0, a1, v1, h, mt, na=1, nv=1, out=OUT, on=W): put(m, [[on(lerp(a0, a1, i / na), lerp(v0, v1, j / nv), h) for i in range(na + 1)] for j in range(nv + 1)], mt, out)
def rivet(bm, p, n, r=.0068, h=.0032):
    u = n.orthogonal().normalized(); w = n.cross(u); t = bm.verts.new(p + n * h); B = [bm.verts.new(p + (u * math.cos(a) + w * math.sin(a)) * r) for a in np.arange(5) * TAU / 5]; [bm.faces.new((B[i], B[(i + 1) % 5], t)) for i in range(5)]
def tone(a, v):
    if 1.06 < v < 1.16: return BANDC
    i = sum(abs(a) > s for s in SEAM); j = sum(v > r for r in ROWS); return PANEL[(i * 5 + j * 2 + (3 if a < 0 and 0 < i < 5 else 0)) % 6]

# ---- the shell ------------------------------------------------------------------------------------------
def shell(m):
    H = {1: [WIN['bow'][:4], WIN['side'][:4], WIN['rear'][:4], WIN['tail'][:4], ARCH], -1: [WIN['bow'][:4], WIN['side'][:4], WIN['rear'][:4], WIN['tail'][:4], WIN['door'][:4], ARCH]}
    E = {round(clamp(h[i], 0, S), 4) for s in H for h in H[s] for i in (0, 2)} | {0, round(S, 4)}; F = {.50, .62, 1.06, 1.16, VW, VT} | {h[i] for s in H for h in H[s] for i in (1, 3) if h[i] > .5}
    if m.lod: E |= {aq(q) for q in (.25, .45, .8, 1, 2, 2.3, 2.5)} | {az(-.20), az(-1.32), az(-1.52)}; F |= {2.25, 2.42}; nr = 2
    else: E |= {aq(q) for q in (.05, .11, .18, .26, .35, .44, .53, .70, .78, .86, .94, 1, 2, 2.07, 2.14, 2.21, 2.28, 2.35, 2.42, 2.49, 2.57, 2.9)} | {az(z) for z in (1.04, .56, .43, -.045, -.52, -.68, -.84, -1.0, -1.32, -1.5, -1.66)} | set(SEAM); F |= {.515, .55, 1.38, 1.46, 1.54, 1.63, 1.84, 2.14, 2.235, 2.33, 2.43, 2.53}; nr = 6
    A = sorted(E); A = [a for i, a in enumerate(A) if i == 0 or a - A[i - 1] > .012 or a == A[-1]]; Y = sorted(F); bm = bmesh.new(); V = {}
    hb = (lambda a, v: 0) if m.lod else bump
    def vert(s, a, v):
        k = (0 if a < 1e-4 or a > S - 1e-3 else s, a, v); return V.get(k) or V.setdefault(k, bm.verts.new(W(s * a, v, hb(s * a, v))))
    for s in (1, -1):
        for a, b in zip(A, A[1:]):
            for c, d in zip(Y, Y[1:]):
                am, vm = (a + b) / 2, (c + d) / 2
                if any(h[0] < am < h[2] and h[1] < vm < h[3] for h in H[s]): continue
                q = [vert(s, a, c), vert(s, b, c), vert(s, b, d), vert(s, a, d)]; f = bm.faces.new(q if s < 0 else q[::-1]); f.material_index = m.slot(tone(s * am, vm))
        arch_sheet(m, bm, s, A, Y, vert)
    top = [[vert(1, a, VT) for a in A], [vert(-1, a, VT) for a in A]]; ro = m.slot(OXID); G = []
    for i, a in enumerate(A):
        p, x = V.get((1, a, VT)) or V[(0, a, VT)], abs((V.get((1, a, VT)) or V[(0, a, VT)]).co.x); r = [p]
        for k in range(1, nr): t = 1 - 2 * k / nr; r.append(bm.verts.new((x * t, p.co.y + .075 * x * (1 - t * t), p.co.z)))
        G.append(r + [V.get((-1, a, VT)) or V[(0, a, VT)]])
    for r0, r1 in zip(G, G[1:]):
        for k in range(nr):
            u = []
            for w in (r0[k], r1[k], r1[k + 1], r0[k + 1]):
                if w not in u: u.append(w)
            if len(u) > 2: f = bm.faces.new(u); f.material_index = ro
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bm.normal_update()
    for f in bm.faces: # all of it looks outwards
        c = f.calc_center_median(); o = Vector((c.x, (c.y - 1.45) * (1 if c.y > 2.1 else .1), c.z - clamp(c.z, -1.5, 1.35)))
        if f.normal.dot(o) < 0: f.normal_flip()
    SHEET[0] = BVHTree.FromBMesh(bm); m.add(bm, None, keepmat=True)
    # lining, floor and ceiling, so that one looks into a room
    L = sorted({round(clamp(h[i], 0, S), 4) for s in H for h in H[s][:5] for i in (0, 2) if h is not ARCH} | {0, aq(.8), aq(1), aq(2), aq(2.4), round(S, 4)}); Z = (.62, 1.30, 1.38, 1.84, 1.92, VW); bm = bmesh.new()
    for s in (1, -1):
        for a, b in zip(L, L[1:]):
            for c, d in zip(Z, Z[1:]):
                if any(h[0] < (a + b) / 2 < h[2] and h[1] < (c + d) / 2 < h[3] for h in H[s] if h is not ARCH): continue
                q = [bm.verts.new(W(s * x, y, -.06 - (.10 * math.exp(-((x + DENT[0]) / .55) ** 2) if s < 0 else 0))) for x, y in ((a, c), (b, c), (b, d), (a, d))]; bm.faces.new(q if s > 0 else q[::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(OUT(f.calc_center_median())) > 0: f.normal_flip()
    m.add(bm, LINER)
    for y, up, c in ((.66, 1, BIRCH), (VW - .01, -1, LINER), (.52, -1, but(BEAM, c=0x1c1917))):
        R = []
        for s, Q in ((1, L), (-1, L[::-1])): # the outline, with a notch for each wheel well
            q = math.sqrt(max(0, (AR + .004) ** 2 - (y - HUB[1]) ** 2)) if y < VW - .02 else 0; N = [(HUB[0] + s * q, 0), (HUB[0] + s * q, 1), (HUB[0] - s * q, 1), (HUB[0] - s * q, 0)] if q else []
            e = [a for a in Q if not q or abs(a - az(HUB[0])) > q + .01]; k = next((i for i, a in enumerate(e) if (a > az(HUB[0])) == (s > 0)), 0); w = lambda a: W(s * a, .64, -.05); p = [w(a) for a in e]; n = [Vector((s * .735 if i else w(az(z)).x, 0, z)) for z, i in N]
            R += p[:k] + n + p[k:]
        R = [p for i, p in enumerate(R) if (Vector((p.x, 0, p.z)) - Vector((R[i - 1].x, 0, R[i - 1].z))).length > 1e-3]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p.x, y, p.z)) for p in R]); f.normal_update()
        if f.normal.y * up < 0: f.normal_flip()
        m.add(bm, c)
AR = .43 # radius of the wheel opening
def arch_sheet(m, bm, s, A, Y, vert):
    """Wall between the square hole of the grid and the round opening: shares its outer points with the wall, so nothing can tear."""
    z0, y0 = HUB; a0, _, a1, v1 = ARCH; C = [a for a in A if a0 - .02 < a < a1 + .02]; Z = [v for v in Y if v < v1 - 1e-3]; z = lambda a: ZA + (ZB - ZA) * (float(np.interp(a, _s, _q)) - 1); r = AR + .012; f = lambda a, v: vert(s, a, v)
    side = lambda a, d: [((a, v), (z0 + d * math.sqrt(r * r - (v - y0) ** 2), v)) for v in Z]; top = [((a, v1), (lambda t: (z0 + r * math.cos(t), y0 + r * math.sin(t)))(math.atan2(v1 - y0, z(a) - z0))) for a in C]; K = side(C[0], 1) + top + side(C[-1], -1)[::-1]
    rows = [[f(*o) for o, _ in K]] + [[bm.verts.new(W(s * a, v, 0 if m.lod else bump(s * a, v))) for a, v in ((lerp(az(i[0]), o[0], t), lerp(i[1], o[1], t)) for o, i in K)] for t in ((.45, 0) if not m.lod else (0,))]
    for P, Q in zip(rows, rows[1:]):
        for i in range(len(K) - 1): f_ = bm.faces.new((P[i], P[i + 1], Q[i + 1], Q[i])); f_.material_index = m.slot(tone(s * clamp((K[i][0][0] + K[i + 1][0][0]) / 2, a0 + .01, a1 - .01), .8))
def arch(m, s):
    """Rolled lip round the wheel opening, down into the curl of the sill, and the dark well behind it."""
    z0, y0 = HUB; on = W if m.lod else SK; f = lambda t, k, h: on(s * az(z0 + (AR + k) * math.cos(t)), y0 + (AR + k) * math.sin(t), h); n = 7 if m.lod else 21; P = []
    for k, h in (((.030, -.004), (.029, .009), (.020, .015), (.006, .015), (-.002, .008), (-.002, -.024)) if not m.lod else ((.030, 0), (.012, .015), (-.002, -.01))): t = math.asin((.528 - y0) / (AR + k)); P.append([f(t, k, h) for t in np.linspace(t, math.pi - t, n)])
    put(m, P, FRAME, OUT)
    for i in (0, -1): bm = bmesh.new(); g = bm.faces.new([bm.verts.new(r[i]) for r in P]); g.normal_update(); (g.normal.y > 0 and g.normal_flip()); m.add(bm, FRAME)
    t0 = math.asin((.501 - y0) / AR); r = AR + .007; T = np.linspace(t0, math.pi - t0, 7 if m.lod else 14); w = lambda t: W(s * az(z0 + r * math.cos(t)), max(.501, y0 + r * math.sin(t))) - Vector((s * .010, 0, 0)); put(m, [[w(t) for t in T], [Vector((s * .735, max(.501, y0 + r * math.sin(t)), z0 + r * math.cos(t))) for t in T]], SOOT, lambda c: Vector((0, y0 - c.y, z0 - c.z))); m.box(.02, .30, .90, SOOT, (s * .735, .640, z0), b=0)
def windows(m, R):
    pr = [(.036, 0), (.031, .012), (.010, .014), (.003, .004), (0, -.012), (0, -.06)] if not m.lod else [(.036, .012), (-.01, .012)]
    for k, w in WIN.items():
        for s in ((1,) if k in ('bow', 'tail') else (-1,) if k == 'door' else (1, -1)):
            a0, v0, a1, v1, r = w; L = rpts(a0, v0, a1, v1, r, 1 if m.lod else 3); L = dense(L, .16 if not m.lod else .4) if k == 'bow' else dense(L, .28 if not m.lod else 9) if k == 'tail' else L; L = [((s * p[0], p[1]), (s * n[0], n[1])) for p, n in L]; burnt = k == 'rear' and s > 0
            loop(m, L, pr, but(FRAME, c=0x6a655f, R=.6, M=.4) if burnt else FRAME); n = {'bow': 12, 'tail': 4}.get(k, 1); n = max(1, n // (3 if m.lod else 1))
            if burnt and not m.lod: brokenpane(m, [W(a, v, -.020) for a, v in ((a1, v0), (a0, v0), (a0, v1), (a1, v1))], R)
            elif not burnt: patch(m, s * a0, v0, s * a1, v1, -.020, PANE, n)
            if k == 'bow': [patch(m, x - .020, v0, x + .020, v1, .006, FRAME) for x in (-.40, .40)]
            if k in ('side', 'rear'): x = (a0 + a1) / 2; patch(m, s * (x - .012), v0, s * (x + .012), v1, -.010, FRAME)
            if m.lod: continue
            if k != 'door' and not burnt: # curtains drawn half way, pleated
                for e in (0, 1):
                    q = (a1 - a0) * (.24 if k != 'bow' else .16); n = 6; X = [lerp(a1 if e else a0, (a1 - q) if e else (a0 + q), i / n) for i in range(n + 1)]; put(m, [[W(s * (x + (0 if y > v0 + .3 else (.05 if e else -.05) * i / n)), y, -.085 - (.022 if i % 2 else 0)) for i, x in enumerate(X)] for y in (v0 - .03, v0 + .25, v1 + .02)], CURT, OUT)
def rivets(m):
    if m.lod: return
    bm = bmesh.new(); H = [w[:4] for w in WIN.values()]; hit = lambda a, v: any(h[0] - .045 < q < h[2] + .045 and h[1] - .045 < v < h[3] + .045 for h in H for q in ((abs(a),) if h[0] > 0 else (a,))) or (ARCH[0] < abs(a) < ARCH[2] and v < .80) or (a < 0 and az(.55) < -a < az(-.17) and v < 2.02) or (HATCH[0] - .035 < a < HATCH[2] + .035 and HATCH[1] - .03 < v < HATCH[3] + .03)
    def one(a, v):
        if not hit(a, v): rivet(bm, SK(a, v, -.0006), nrm(a, v))
    for a in SEAM:
        for s in (1, -1): [one(s * (a + d), v) for d in (-.014,) for v in np.arange(.66, VT - .02, .14) if not 1.05 < v < 1.17]
    for v in (.645, 1.035, 1.185, VW + .015, 2.345): n = int(2 * S / .14); [one(-S + (i + .5) * 2 * S / n, v) for i in range(n)]
    for a in SEAM[:5]:
        p = at0(a, VT); n = int(p.x * 2 / .13)
        for i in range(1, n): t = 1 - 2 * i / n; rivet(bm, Vector((p.x * t, p.y + .075 * p.x * (1 - t * t) - .0005, p.z)), Vector((.15 * t * p.x * 2, 1, 0)).normalized())
    m.add(bm, mat(0xb4b8ba, .34, .9, 0, .6)); J = mat(0x4b4e50, .6, .6, 0, .6); L = [.503, .515, .55, .62, HATCH[1] - .025, .88, HATCH[3] + .025, 1.055, None, 1.165, 1.30, 1.38, 1.46, 1.54, 1.63, 1.84, 1.92, VW, 2.14, 2.235, 2.33, 2.43, 2.53, VT - .002]
    for a in SEAM: # the joints themselves: a hair line of dirt
        for s in (1, -1):
            for v0, v1 in zip(L, L[1:]):
                if v0 is None or v1 is None or hit(s * a, (v0 + v1) / 2): continue
                put(m, [[SK(s * (a + d), v, .0012) for d in (-.0025, .0025)] for v in (v0, v1)], J, OUT if v0 < 2.2 else lambda c: Vector((c.x * .3, 1, c.z * .2)))

# ---- things on the walls ----------------------------------------------------------------------------------
def door(m):
    s = -1; a0, a1 = az(.53), az(-.15); L = rpts(a0, .68, a1, 2.00, .10, 1 if m.lod else 4); L = L if m.lod else dense(L, .16); on = W if m.lod else SK; L = [((s * p[0], p[1]), (s * n[0], n[1])) for p, n in L]
    loop(m, L, [(.022, -.002), (.018, .009), (.004, .009), (0, -.002)] if not m.lod else [(.02, .006), (0, .006)], FRAME, on=on); loop(m, L, [(.001, .0016), (-.008, .0016)], GAP, on=on)
    if m.lod: return
    with m.at(W(-az(-.09), 1.26, .012), (0, -math.pi / 2, 0)): bx(m, .07, .14, .012, CHROME, b=.005); m.tube([(0, .02, .006), (0, .02, .045), (.10, .015, .048)], .010, CHROME, seg=6, straight=True); m.cyl(.011, .01, BRASS, (0, -.04, .010), axis='z', seg=8, b=0)
    for v in (.92, 1.72): m.cyl(.011, .11, FRAME, SK(-az(.545), v, .010), seg=8, b=0)
    patch(m, -az(.47), .70, -az(-.09), .865, .004, mat(0x9ea3a5, .45, .9, 0, .9), 3, 1, on=SK)
    with m.at(W(-az(.66), 1.98, .01), (0, -math.pi / 2, 0)): bx(m, .07, .10, .05, FRAME, (0, 0, .02), b=.01); m.sph(.030, mat(0xf0d9a4, .25, 0, 0, .3), (0, -.01, .05), seg=8)
    # fold-out step
    for q in (-1, 1): bar(m, (-.98, .50, .19 + q * .24), (-1.27, .27, .19 + q * .24), .03, .012, GALV)
    bx(m, .27, .022, .52, GALV, (-1.29, .27, .19), b=.006); [m.box(.018, .006, .48, DARK, (-1.29 + k * .06, .284, .19), b=0) for k in (-1.5, -.5, .5, 1.5)]
def rail(m, R):
    """Awning rail over the door side; a torn rest of the awning still hangs in it."""
    A = [aq(.86), aq(.905), aq(.96)] + [az(z) for z in (1.0, .4, -.4, -1.1)] + [aq(2), aq(2.035), aq(2.08)]; V = [1.86, 2.045] + [2.085] * 5 + [2.08, 2.045, 1.96]; # its bends pass between the points of the wall, which would turn dark under it
    m.tube([W(-a, v, .012) for a, v in zip(A, V)], .014, FRAME, seg=6 if not m.lod else 4, per=2 if not m.lod else 1)
    nx, ny = (4, 2) if m.lod else (10, 5); P = []
    for j in range(ny + 1):
        t = j / ny; row = []
        for i in range(nx + 1):
            u = i / nx; l = .62 + .16 * math.sin(u * 9.) + .14 * math.sin(u * 23 + 1) - .22 * u; p = W(-az(-.62 - u * 1.02), 2.075, .016); row.append(p + Vector((-.034 * math.sin(min(1.57, t * 9)) - .022 * math.sin(t * 2.6) - .026 * math.sin(u * 13 + t) * t, -l * t, .05 * t * math.sin(u * 7))))
        P.append(row)
    for i in range(nx): # striped canvas, both sides
        Q = [[r[i], r[i + 1]] for r in P]; c = CLOTHS[(i * (10 // nx) // 2) % 2]; put(m, Q, c, lambda c: Vector((-1, 0, 0))); put(m, [[q + Vector((.004, 0, 0)) for q in r] for r in Q], but(c, c=0x6d5a48), lambda c: Vector((1, 0, 0)))
CLOTHS = [mat(0xc9632e, .95, 0, 0, .9), mat(0xe3d5b8, .95, 0, 0, .9)]
def fittings(m):
    # tail: round lamps, plate, name; nose: two small lamps; flank: vents of the fridge, hatch, socket
    for s in (1, -1):
        for v, a, c, r in ((.80, S - .78, TAILL, .058), (.94, S - .78, AMBER, .040), (.80, aq(.55), mat(0xe8e4d4, .15, 0, .25, .2), .040)):
            p, n = (W if m.lod else SK)(s * a, v, .001), nrm(s * a, v); q = Vector((0, 0, 1)).rotation_difference(n).to_euler()
            with m.at(p, tuple(q)): m.lathe([(r * 1.35, 0), (r * 1.32, .016), (r * 1.06, .022), (r, .010)], CHROME, seg=(18 if r > .05 else 16) if not m.lod else 6, axis='z'); m.lathe([(r * 1.02, .010), (r * .8, .028), (.001, .036)], but(c, E=c['E'] * .35), seg=(18 if r > .05 else 16) if not m.lod else 6, axis='z')
        for v in (2.06,): p = W(s * (S - .62), v + .05, .006); m.box(.075, .028, .03, but(TAILL, E=.5), p, b=0)
        m.box(.075, .028, .03, but(AMBER, E=.45), W(s * aq(.60), 2.10, .006), b=0)
    with m.at(W(S, .82, .016), (-.03, math.pi, 0)): bx(m, .44, .125, .010, mat(0xe9e4d6, .5, .1, 0, 1), b=.004); m.text('10-SR-66', .085, mat(0x1a1a1c, .6), (0, -.004, .0062), t=0, font=FONT, w=.38)
    if not m.lod:
        with m.at(W(S, .97, .010), (-.02, math.pi, 0)): m.text('DRIFTER', .13, but(BANDC, G=.5), (0, 0, .003), t=0, font=FONT, w=.70)
    for v0, v1 in ((1.32, 1.50), (.665, .845)):
        patch(m, az(.40), v0, az(-.02), v1, .005, FRAME, 3, 1, on=SK) if not m.lod else patch(m, az(.40), v0, az(-.02), v1, .008, mat(0x55585a, .6, .5))
        if not m.lod: [patch(m, az(.375), v, az(.005), v + .014, .0066, DARK, 3, 1, on=SK) for v in np.arange(v0 + .022, v1 - .02, .028)]
    if not m.lod: # locker hatch, bent round the corner like the wall
        a0, v0, a1, v1 = HATCH; L = dense(rpts(*HATCH, .045, 3), .07); loop(m, L, [(.016, -.002), (.014, .008), (.003, .008), (-.001, .0)], FRAME, on=SK); loop(m, L, [(.001, .0025), (-.007, .0025)], GAP, on=SK)
        with m.at(SK(a1 - .055, .845, .002), tuple(Vector((0, 0, 1)).rotation_difference(nrm(a1 - .055, .845)).to_euler())): m.cyl(.017, .012, CHROME, (0, 0, .005), axis='z', seg=14, b=0); m.box(.004, .020, .004, DARK, (0, 0, .012), b=0)
        [m.box(.040, .012, .012, FRAME, SK(a, v0 + .007, .004), (0, math.atan2(nrm(a, .85).x, nrm(a, .85).z), 0), b=0) for a in (a0 + .10, a1 - .10)]
def inside(m):
    m.box(.52, .81, 1.10, SOOT, (.74, 1.19, -.75), b=0); m.box(.23, .14, 1.10, SOOT, (.595, .72, -.75), b=0) # what burned
    if m.lod: return
    for x in (-1, 1): m.box(.50, .16, 1.0, SEATC, (x * .72, 1.02, 1.30), b=.04); m.box(.50, .30, 1.0, BIRCH, (x * .74, .80, 1.30), b=0)
    m.box(.62, .035, .80, BIRCH, (0, 1.20, 1.42), b=0); m.box(.06, .54, .06, FRAME, (0, .93, 1.42), b=0)
    m.box(.50, .46, 1.4, BIRCH, (-.76, 1.02, -1.0), b=0); m.box(.21, .14, 1.4, BIRCH, (-.615, .72, -1.0), b=0); m.box(1.9, .42, .75, SEATC, (0, .95, -1.95), b=0)
    for x, c, h in ((.12, 0x2f5a34, .24), (-.10, 0x9a3a28, .12)): m.cyl(.035, h, mat(c, .3, 0, 0, .3), (x, 1.22 + h / 2, 1.55), seg=8, b=0)

# ---- roof, chassis, wheels --------------------------------------------------------------------------------
def roof(m):
    yr = lambda x, z: prof(VT)[0] + .075 * .64 * (1 - (x / .64) ** 2)
    with m.at((0, yr(0, .55) - .01, .55)): # hatch, propped open
        bx(m, .44, .07, .44, FRAME, (0, .03, 0), b=.01); m.box(.36, .01, .36, SOOT, (0, .066, 0), b=0)
        with m.at((0, .072, -.215), (-.24, 0, 0)): m.box(.47, .055, .47, OXID, (0, .026, .225), b=.022, seg=2)
        if not m.lod: bar(m, (.17, .07, .15), (.17, .165, .17), .014, .008, GALV)
    with m.at((-.05, yr(0, -.95) - .012, -.95)): m.lathe([(.20, 0), (.20, .045), (.17, .055)], FRAME, seg=18 if not m.lod else 8); m.lathe([(.18, .05), (.15, .11), (.08, .145), (.001, .155)], mat(0xd8d4c0, .3, 0, 0, .8), seg=18 if not m.lod else 8)
    with m.at((.42, yr(.42, 1.0) - .02, 1.02)): m.lathe([(.10, 0), (.085, .03), (.045, .05), (.045, .25)], GALV, seg=12 if not m.lod else 6); m.lathe([(.08, .27), (.082, .285), (.05, .32), (.001, .335)], GALV, seg=12 if not m.lod else 6); (m.lathe([(.078, .27), (.001, .30)][::-1], DARK, seg=12), [m.box(.012, .06, .004, GALV, (.045 * math.cos(q), .26, .045 * math.sin(q)), (0, -q, 0), b=0) for q in (0, 2.1, 4.2)]) if not m.lod else None
def wheel(m, s):
    z0, y0 = HUB; r, w = WR, .10; n = 12 if m.lod else 36
    with m.at((s * .955, y0, z0), (0, 0 if s > 0 else math.pi, 0)):
        pr = [(.200, -.8), (.275, -1.05), (r, -.56), (r, .56), (.325, .90), (.275, 1.05), (.21, 1), (.200, .8)] if not m.lod else [(.2, -.9), (.28, -1), (r, -.55), (r, .55), (.28, 1), (.2, .9)]; P = []
        for q, x in pr:
            row = []
            for j in range(n): t = j * TAU / n; y, z = -math.cos(t) * q, math.sin(t) * q; b = smooth(-.18, -.33, y) * smooth(.21, .27, q); row.append((x * w * (1 + .16 * b), max(y, -y0 + .001), z * (1 + .03 * b)))
            P.append(row)
        m.grid(P, RUBBER, close_u=True, sub=0, flip=True)
        m.lathe([(.001, .0625), (.026, .0612), (.056, .0545), (.082, .0425), (.105, .036)][::-1] if not m.lod else [(.105, .036), (.05, .058), (.001, .062)], CHROME, seg=24 if not m.lod else 8, axis='x'); m.lathe([(.10, .036), (.12, .020), (.16, .034), (.178, .03), (.188, .088), (.205, .090), (.212, .080)][::-1], mat(0xd8cfba, .5, .1, 0, 1.1), seg=32 if not m.lod else 8, axis='x')
    if not m.lod: [m.box(.14, .08, .12, WOODG, (s * .95, .038, z0 + k * .36), (k * .5, 0, 0), b=0) for k in (-1, 1)]
def chassis(m):
    for s in (-1, 1): bar(m, (s * .62, .455, -2.35), (s * .62, .455, 1.70), .06, .10, BEAM); bar(m, (s * .62, .455, 1.68), (s * .035, .455, 3.42), .06, .10, BEAM)
    m.tube([(-.92, HUB[1], HUB[0]), (.92, HUB[1], HUB[0])], .035, BEAM, seg=6); bx(m, .80, .02, .46, GALV, (0, .515, 2.70), b=0)
    for x in (-.17, .17): # gas bottles
        m.lathe([(.001, 0), (.12, 0), (.145, .03), (.145, .40), (.12, .47), (.001, .505)], BOTTLE, (x, .525, 2.86), seg=16 if not m.lod else 8)
        if not m.lod: m.lathe([(.085, .49), (.095, .50), (.095, .58), (.085, .59)], BOTTLE, (x, .525, 2.86), seg=12, arc=4.6, a0=.8); m.cyl(.022, .07, BRASS, (x, 1.055, 2.86), seg=8, b=0)
    if not m.lod: m.tube([(-.17, 1.07, 2.86), (-.10, 1.13, 2.82), (.08, 1.13, 2.80), (.17, 1.07, 2.86)], .008, mat(0xc7772c, .7), seg=5, per=3); bx(m, .74, .035, .012, FRAME, (0, .84, 3.012), b=0); bar(m, (0, .50, 3.02), (0, .86, 3.02), .03, .012, FRAME)
    # coupling, handbrake, jockey wheel let down
    bx(m, .10, .11, .30, IRON, (0, .47, 3.52), b=.02); m.sph(.062, IRON, (0, .455, 3.70), s=(1, .85, 1.25), seg=10 if not m.lod else 6); bar(m, (0, .53, 3.55), (0, .60, 3.36), .030, .022, IRON); m.tube([(.05, .52, 3.30), (.05, .78, 3.42)], .012, GALV, seg=6); m.cyl(.017, .10, BLACK, (.05, .80, 3.43), (.45, 0, 0), seg=8, b=0) if not m.lod else None
    x, z = -.13, 3.30; m.tube([(x, .20, z), (x, .92, z)], .026, GALV, seg=8 if not m.lod else 5); m.cyl(.032, .22, GALV, (x, .50, z), seg=8, b=0); bx(m, .12, .05, .08, IRON, (x * .5, .47, z), b=0)
    with m.at((x, .105, z)): m.lathe([(.001, -.028), (.07, -.030), (.095, -.026), (.105, -.014), (.105, .014), (.095, .026), (.07, .030), (.001, .028)], RUBBER, seg=16 if not m.lod else 8, axis='x'); [m.box(.008, .15, .05, GALV, (q * .042, .055, 0), b=0) for q in (-1, 1)]; m.box(.092, .012, .05, GALV, (0, .125, 0), b=0); m.cyl(.03, .064, GALV, seg=8, axis='x', b=0) if not m.lod else None
    if not m.lod: m.tube([(x, .92, z), (x, .945, z), (x - .10, .945, z), (x - .10, 1.01, z)], .009, GALV, seg=5, straight=True); m.tube([(.02, .42, 3.5), (.06, .26, 3.52), (.10, .20, 3.45), (.16, .33, 3.25), (.20, .42, 3.05)], .009, BLACK, seg=5, per=3)
    # rear bumper and corner steadies wound down
    r = .15; m.tube([(-.62, .455, -2.28)] + [(sx * (.50 + r * math.sin(a)), .455, -2.80 + r - r * math.cos(a)) for sx, T in ((-1, (90, 72, 54, 36, 18, 0)), (1, (0, 18, 36, 54, 72, 90))) for a in np.radians(T if not m.lod else T[::5])] + [(.62, .455, -2.28)], .030, CHROME, seg=12 if not m.lod else 8, straight=True)
    for sx in (-1, 1):
        for zz in (-2.15, 1.50): bar(m, (sx * .80, .47, zz), (sx * .92, .03, zz + .10), .045, .03, GALV); bx(m, .14, .02, .12, GALV, (sx * .93, .012, zz + .10), b=0)

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FONT = FONT if os.path.exists(FONT) else None
def weather(L):
    """Dust along the sill and soot over the burnt window, written into the vertex colours of the sheet metal."""
    q = L['trim']; k = np.zeros(len(q['pos']), bool)
    for c in ALU_ + [0xc4c6c4, 0xb8482c]: k |= np.all(np.abs(q['col'] - lin(c)) < 1e-6, 1)
    P = q['pos'][k]; x, y, z = P.T; z = z - OZ; sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); C, B = q['col'][k], q['pbr'][k]
    d = sm(1.05, .50, y) * (.45 + .25 * np.sin(z * 2.3) * np.sin(z * .9 + 1)); C += (lin(0xb3946a) - C) * (d * .8)[:, None]; B[:, 0] += (.85 - B[:, 0]) * d; B[:, 1] *= 1 - .75 * d
    zc = -.75 + .10 * np.sin(y * 5.) - .16 * sm(2.0, 2.6, y); up = np.exp(-((z - zc) / (.46 - .10 * sm(1.9, 2.6, y))) ** 4) * sm(1.80, 1.96, y) * (1 - .92 * sm(2.10, 2.56, y)); hz, hy = np.maximum(np.abs(z + .75) - .39, 0), np.maximum(np.abs(y - 1.61) - .31, 0); rim = np.exp(-((hz ** 2 + hy ** 2) / .115 ** 2)) * .9; s = np.where(x > .2, np.maximum(up, rim), 0)
    t = np.clip(4 * s * (1 - s), 0, 1) * .45; C += (lin(0x7a5230) - C) * t[:, None]; C += (lin(0x120e0b) - C) * (sm(.18, .85, s) * .96)[:, None]; B[:, 0] += (.93 - B[:, 0]) * sm(.05, .6, s); B[:, 1] *= 1 - .95 * sm(.05, .6, s); q['col'][k], q['pbr'][k] = C, B; return L
def make(lod):
    m = Model('caravan', None, lod); R = random.Random(66)
    with m.at((0, 0, OZ)):
        shell(m); [arch(m, s) for s in (1, -1)]; windows(m, R); rivets(m); door(m); rail(m, R); fittings(m); inside(m); roof(m); [wheel(m, s) for s in (1, -1)]; chassis(m)
        O = [s * aq(q) for s in (1, -1) for q in ((0, .3, .62, 1, 2, 2.35, 2.7, 3) if s > 0 else (.3, .62, 1, 2, 2.35, 2.7))]; hull(m, [(p.x, .28, p.z) for p in (at0(a, 1.25) for a in O)] + [tuple(at0(a, v)) for a in O for v in (VW, VT)] + [(0, 2.52, 1.2), (0, 2.52, -1.4)]); colbox(m, .34, .30, .54, (-1.27, .16, .19))
        hull(m, [(x, y, z) for y in (.05, 1.05) for x, z in ((-.45, 2.4), (.45, 2.4), (.12, 3.76), (-.20, 3.76))])
    return weather(m.build(ao=0 if os.environ.get('NOAO') else 1, rays=24))
