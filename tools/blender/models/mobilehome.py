"""Mobile home of the early seventies that never moved again: 12 x 3 m, 3.2 m to the ridge, up on concrete blocks.
Origin on the ground in the middle. Tow bar at +z (out to 7.2), door with porch and canopy on +x (out to 2.75), air conditioner on -x. Placed in rows it needs 7 m from middle to middle."""
from build_parts import *
VIEWS = [((9.5, 2.6, 10.5), (.2, 1.5, .8), 42), ((-9.5, 4.4, -9.5), (0, 1.6, 0), 42), ((6.2, 1.7, 5.4), (1.5, 1.4, 2.4), 46), ((0, 1.7, 12), (0, 1.6, 6), 40), ((-6.0, 1.5, .2), (-1.5, 1.4, -1.0), 50), ((7, 6.5, -8), (0, 2.0, -1), 46)]
HW, ZB, ZF, Y0, Y1, RISE = 1.5, -6.0, 6.0, .80, 3.00, .17
NR = 18; RIB = (Y1 - Y0) / NR; BAND = (Y0 + 6 * RIB, Y0 + 14 * RIB); WY = (1.60, 2.44)
zf = lambda y: lerp(5.70, ZF, clamp((y - (Y0 + 5 * RIB)) / (10 * RIB))); LEAN = math.atan(.30 / (10 * RIB))   # the front leans out over the tow bar
roofy = lambda x: Y1 + .02 + RISE * (1 - (x / 1.54) ** 2)
OFFW, TEAL = 0xefe7d4, 0x62a8a6
CLAD = mat(OFFW, .50, .10, 0, .9); GABLE = mat(0xe6dcc6, .52, .10, 0, .95); ROOF = tex('paintmetal', 0xcfccc2, 2.9, G=.9); TIN = tex('corrugated', 0xe2d6c4, 2.0, G=.9); TINB = tex('corrugated', 0xa89a88, 2.0, G=1.)
ALUM = mat(0xa9adab, .42, .7, 0, .8); BRONZE = mat(0x5b4433, .5, .4, 0, .8); BLOCK = tex('concrete', 0xe6ddcc, 1.3); BEAM = tex('rustmetal', 0xb09a88, 1.6); ROOM = mat(0x1a1613, .95, 0, 0, .2); LIT = mat(0xe8a050, .9, 0, 1.15, 0); SHADE_ = mat(0xffd08a, .8, 0, 4.2, 0); SLAT = mat(0xd8cfb8, .6, 0, 0, .5); CAT = mat(0x0c0a09, .95, 0, 0, 0); FROST = mat(0x9fb0ac, .6, 0, 0, .3)
WOODS = (0xeadcc4, 0xd2c4aa, 0xf6ead4); ORANGE = pm(0xd06a38, 1.9); TANK = mat(0xe6dcc6, .46, .12, 0, 1); COOL = pm(0xd9d6c6, 2.6); COOLD = pm(0xada99c, 2.6); RUNC = 0xefe7d5; RUN = mat(RUNC, .50, .10, 0, .9)   # rust runs get their colour in weather()

# ---- helpers ---------------------------------------------------------------------------------------------
PLANK = [(3.5, .543), (6.5, .46), (3.5, 1.043), (.5, .823), (6.5, .96), (4.5, .98)]   # clean stretches of the wood picture: row, middle of a board
def grain(m, X, size, ax, c):
    """Wood for one piece of timber (X = its frame, grain along axis ax): every side lies inside a single board of the picture, so no joint and no nail crosses it."""
    I = X.inverted(); I3 = I.to_3x3(); m.nw = k = getattr(m, 'nw', 0) + 1
    def uv(p, n, _):
        a, d = I @ Vector(p), I3 @ Vector(n); f = max(range(3), key=lambda i: abs(d[i])); r, u = PLANK[(k + 2 * f + (d[f] > 0)) % len(PLANK)]; v = 1 - r / 7; i, j = (ax, 3 - ax - f) if f != ax else [i for i in range(3) if i != ax]
        s = max(.9, size[j] / .124); return u + a[i] / max(s, size[i] / .44), v + a[j] / s
    return tex('planks', c, 1.35, uv=uv)
def timber(m, w, h, d, c, p=(0, 0, 0), r=(0, 0, 0), b=0):
    """Board or post, grain along its longest side. c = number of the wood tone or a colour."""
    s = (w, h, d); bx(m, w, h, d, grain(m, m.M @ Matrix.Translation(p) @ eul(r), s, s.index(max(s)), WOODS[c % 3] if c < 99 else c), p, r, b=b)
def beam(m, a, b, w, h, c):
    """The same from point to point, h upwards."""
    X, L = frame_of(a, b); bar(m, a, b, w, h, grain(m, m.M @ X, (w, h, L), 2, WOODS[c % 3]))
def ring(m, w, h, prof, mt):
    """Mitred frame round a w x h opening, seen from +z: prof = [(distance outside of the opening, z)], outer edge first."""
    m.grid([[(x * (w / 2 + a), y * (h / 2 + a), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in prof], mt, close_u=True, sub=0)
def panel(m, w, h, z, mt, y=0): quad(m, [(-w / 2, y - h / 2, z), (w / 2, y - h / 2, z), (w / 2, y + h / 2, z), (-w / 2, y + h / 2, z)], mt)
def ribs(lod, d=.014, v=.017):
    """Levels (y, depth) of the rolled siding: flat ribs with V grooves between them."""
    if lod: return [(Y0, 0), (BAND[0], 0), (BAND[1], 0), (Y1, 0)]
    return [(Y0, 0)] + [q for i in range(1, NR) for y in (Y0 + i * RIB,) for q in ((y - v, 0), (y, d), (y + v, 0))] + [(Y1, 0)]
def clad(m, f, A, holes, flip, mt=CLAD, lev=None):
    """Ribbed wall on one common grid, so nothing cracks: f(a, y, depth) -> point, A = columns, holes [(a0, y0, a1, y1)]."""
    Y = lev or ribs(m.lod); dep = lambda y: next(lerp(p[1], q[1], (y - p[0]) / (q[0] - p[0])) for p, q in zip(Y, Y[1:]) if p[0] - 1e-6 <= y <= q[0] + 1e-6)
    As = sorted({round(a, 4) for a in A} | {round(h[i], 4) for h in holes for i in (0, 2)}); Ys = sorted({round(y, 5) for y, _ in Y} | {round(h[i], 5) for h in holes for i in (1, 3) if Y0 < h[i] < Y1}); bm = bmesh.new(); V = {}
    def v(a, y): return V.get((a, y)) or V.setdefault((a, y), bm.verts.new(f(a, y, dep(y))))
    for a, b in zip(As, As[1:]):
        for c, d in zip(Ys, Ys[1:]):
            if any(h[0] < (a + b) / 2 < h[2] and h[1] < (c + d) / 2 < h[3] for h in holes): continue
            q = (v(a, c), v(b, c), v(b, d), v(a, d)); bm.faces.new(q[::-1] if flip else q)
    m.add(bm, mt)
def lines_(m, w, holes=(), z=.012, lean=False, s=0):
    """Light build: the grooves of the siding as thin dark strips between the openings, seen from +z, x -w/2..w/2."""
    for i in range(1, NR):
        y = Y0 + i * RIB; c = GROOVE[1 if 6 <= i <= 14 else 0]; e = [-(zf(y) - .05) if s > 0 else -w / 2] + [q for a, b, c0, d in sorted(holes) if b - .05 < y < d + .05 for q in (a - .05, c0 + .05)] + [zf(y) - .05 if s < 0 else w / 2]; o = zf(y) - ZF if lean else 0
        if i in (6, 14): continue
        for a, b in zip(e[::2], e[1::2]): quad(m, [(a, y - .012, z + o), (b, y - .012, z + o), (b, y + .012, z + o), (a, y + .012, z + o)], c)
GROOVE = [mat(0x9a8f7c, .8, 0, 0, .6), mat(0x3f706c, .8, 0, 0, .6)]
def rust(m, f, flip, a, y, l, w=.06, k=.8, c=0x86532f):
    """Rust that ran down the siding from (a, y), l long: laid on the flats of the ribs, clear at both edges and at the end. f, flip as in clad()."""
    if m.lod: return
    for i in range(NR):
        t, b = min(y, Y0 + (i + 1) * RIB - .017), max(y - l, Y0 + i * RIB + .017)
        if t - b < .012: continue
        q = [(e, (y - e) / l) for e in (b, t)]; G = [[(f(a + s * w / 2 * (1 - .45 * v), e, -.003), k * max(0, 1 - v) ** 1.3 * (s == 0)) for s in (-1, 0, 1)] for e, v in q]
        for j in (0, 1): P = [G[0][j], G[0][j + 1], G[1][j + 1], G[1][j]]; quad(m, [p for p, _ in (P[::-1] if flip else P)], RUN); m.runs += [(p, v, c) for p, v in P]
def oldtyre(m, r=.34, w=.19, p=(0, 0, 0), rot=(0, 0, 0), seg=26):
    """Worn tyre lying flat, lower side at y = 0."""
    h = w / 2; ir = r * .60; m.lathe([(ir, h * .45), (ir + .025, 0), (r * .91, .004), (r, h * .55), (r, h * 1.45), (r * .91, w - .004), (ir + .025, w), (ir, h * 1.55), (r * .88, h), (ir, h * .45)] if not m.lod else [(ir, h * .4), (r * .92, 0), (r, h), (r * .92, w), (ir, h * 1.6)], RUBBER, p, rot, seg=seg if not m.lod else 18)

# ---- openings --------------------------------------------------------------------------------------------
def slats(m, w, h, q, k=0., z=-.085, mt=SLAT):
    """Venetian blind let down by q of the height, k = crooked."""
    n = int(q * h / .052); W = w / 2 - .025; m.box(w - .03, .035, .035, mt, (0, h / 2 - .02, z), b=0)
    for i in range(n): y = h / 2 - .06 - i * .052; a = k * (i + 1) / n; quad(m, [(-W, y - .021 - a, z + .016), (W, y - .021 + a, z + .016), (W, y + .021 + a, z - .012), (-W, y + .021 - a, z - .012)], mt)
    if n: y = h / 2 - .06 - n * .052; m.box(w - .04, .018, .026, mt, (0, y + .012, z), (0, 0, math.atan2(k, W)), b=0)
def drapes(m, w, h, c, z=-.11):
    n = 7
    for s in (-1, 1):
        x0, x1, x2 = w / 2, w * .10, w * .24; P = [[(s * lerp(x0, a, i / n), y, z - (.030 if i % 2 else 0)) for i in range(n + 1)] for y, a in ((h / 2, x1), (-h * .10, x2), (-h / 2, w * .20))]; m.grid(P, c, sub=0, flip=s < 0)
def sash(m, w, h, kind, R):
    """Aluminium window with two sliding sashes; origin in the middle of the opening on the ribs, facing +z."""
    lit = kind == 'lit'
    if m.lod:
        ring(m, w, h, [(.050, .012), (-.02, .012)], ALUM); panel(m, w, h, -.012, PANE); panel(m, w + .30, h + .12, -.06, but(LIT, c=0xd98f42, E=.85) if lit else FROST if kind == 'frost' else but(SLAT, c=0x97907f) if kind == 'blind' else ROOM); m.box(w, .04, .02, ALUM, (0, 0, -.004), b=0)
        if lit: # blind, curtain, picture, lamp and cat as flat shapes
            for x, y, a, b, c in ((0, h * .36, w + .28, h * .30, mat(0xa88c68, .8, 0, .10, 0)), (w * .385, -h * .04, w * .21, h * .92, mat(0xa85a26, .9, 0, .40, 0)), (w * .06, .10, .27, .21, mat(0x6a8c7c, .8, 0, .30, 0)), (-w * .27, -.03, .25, .18, but(SHADE_, E=2.5)), (w * .20, -h / 2 + .11, .16, .22, CAT)): quad(m, [(x - a / 2, y - b / 2, -.05), (x + a / 2, y - b / 2, -.05), (x + a / 2, y + b / 2, -.05), (x - a / 2, y + b / 2, -.05)], c)
        elif kind == 'curtain': [quad(m, [(q * w * .33 - w * .15, -h / 2, -.05), (q * w * .33 + w * .15, -h / 2, -.05), (q * w * .33 + w * .15, h / 2, -.05), (q * w * .33 - w * .15, h / 2, -.05)], mat(0x6e4024, .9, 0, 0, .3)) for q in (-1, 1)]
        return
    ring(m, w, h, [(.052, -.018), (.052, .010), (.038, .022), (.010, .022), (0, .012), (0, -.06)], ALUM); m.box(w + .13, .020, .055, ALUM, (0, -h / 2 - .058, .018), (.12, 0, 0), b=0)
    ring(m, w, h, [(0, -.06), (0, -.55)], but(LIT, E=.5) if lit else ROOM); panel(m, w, h, -.55, LIT if lit else ROOM)
    ring3 = lambda y, z: ring(m, w, h / 2, [(0, z), (-.028, z), (-.028, z - .016)], ALUM)
    with m.at((0, h / 4, 0)): ring3(0, -.034); panel(m, w - .05, h / 2 - .05, -.044, PANE)
    with m.at((0, -h / 4 + .012, 0)): ring3(0, -.012); panel(m, w - .05, h / 2 - .05, -.022, PANE)
    m.box(.09, .016, .014, ALUM, (0, .0, -.004), b=0)
    if kind == 'blind': slats(m, w, h, R.uniform(.62, .94), R.choice((0, .02, -.035)))
    elif kind == 'frost': panel(m, w, h, -.058, FROST)
    elif kind == 'curtain': drapes(m, w, h, mat(0x9c5a32, .9, 0, 0, .3))
    elif lit:
        slats(m, w, h, .30, .012); m.lathe([(.15, -.10), (.09, .09)], SHADE_, (-w * .27, -.03, -.36), seg=12); m.cyl(.03, .26, CAT, (-w * .27, -.26, -.36), seg=8, b=0); m.box(.34, .02, .2, CAT, (-w * .27, -h / 2 + .06, -.36), b=0); m.box(.30, .24, .01, mat(0x5a3418, .8, 0, .25, 0), (w * .06, .10, -.54), b=0); m.box(.24, .18, .012, mat(0x8ab0a0, .8, 0, .5, 0), (w * .06, .10, -.539), b=0); quad(m, [(w * .28, -h / 2, -.545), (w * .49, -h / 2, -.545), (w * .49, h * .42, -.545), (w * .28, h * .42, -.545)], mat(0xa85a26, .9, 0, .55, 0))
        cat = [(-.105, 0), (.10, 0), (.112, .03), (.095, .10), (.060, .155), (.052, .185), (.066, .205), (.068, .235), (.058, .285), (.036, .258), (.010, .258), (-.014, .285), (-.022, .235), (-.018, .20), (-.036, .165), (-.075, .11), (-.100, .05), (-.16, .045), (-.205, .075), (-.225, .06), (-.17, .018)]
        m.plate(cat, .012, CAT, (w * .20, -h / 2 + .002, -.13), (0, .25, 0), b=0)
def leaf(m, w, h, mt, R, chain=False):
    """Trailer door with a small window; origin on the threshold, facing +z."""
    with m.at((0, h / 2, 0)): ring(m, w, h, [(.055, .012), (-.02, .012)] if m.lod else [(.055, -.018), (.055, .012), (.040, .026), (.008, .026), (0, .014), (0, -.05)], ALUM)
    bx(m, w + (.14 if m.lod else 0), h, .03, mt, (0, h / 2, -.034), b=0)
    if m.lod: return panel(m, .34, .42, -.016, mat(0x67625a, .7, 0, 0, .4), h * .72)
    for y, k in ((h * .215, .66), (h * .455, .16)): bx(m, w * .74, k * h / 2, .012, mt, (0, y, -.016), b=.006)
    with m.at((0, h * .72, -.019)): ring(m, .34, .42, [(.03, 0), (.026, .014), (.004, .014), (0, .004)], ALUM); panel(m, .34, .42, .002, ROOM); quad(m, [(-.17, -.21, .006), (.17, -.21, .006), (.17, .21, .006), (-.17, .21, .006)], PANE); [quad(m, [(-.165, y, .0035), (.165, y, .0035), (.165, y + .025, .0035), (-.165, y + .025, .0035)], SLAT) for y in np.arange(-.19, .19, .042)]
    m.box(w - .06, .20, .006, ALUM, (0, .13, -.016), b=0); m.cyl(.034, .012, ALUM, (w * .40, h * .47, -.012), axis='z', seg=12, b=0); m.sph(.026, ALUM, (w * .40, h * .47, .026), seg=10)
    for y in (.25, h - .25): m.box(.02, .10, .02, ALUM, (-w / 2 + .012, y, -.012), b=0)
    if chain: m.box(.035, .05, .02, BRASS, (w * .40, h * .53, .02), b=0); m.box(.12, .03, .012, GALV, (w * .44, h * .53, .012), b=0)

# ---- the long walls ---------------------------------------------------------------------------------------
SIDE = {1: [(4.50, 1.50, 'lit'), (2.55, .84, 'door'), (.95, .64, 'blind'), (-1.10, 1.50, 'curtain'), (-2.95, .60, 'frost'), (-4.65, 1.36, 'blind')],
        -1: [(4.55, 1.36, 'blind'), (2.75, .64, 'dark'), (.95, .80, 'door'), (-1.10, 1.50, 'ac'), (-2.95, .60, 'frost'), (-4.60, 1.50, 'ply')]}
DOOR = (.84, 2.74)
def walls(m, R):
    for s in (1, -1):
        H = [(z - w / 2, *(DOOR if k == 'door' else WY), z + w / 2) for z, w, k in SIDE[s]]; H = [(a, b, d, c) for a, b, c, d in H]; A = [ZB, ZF, 5.62] + ([] if m.lod else list(np.arange(-5.3, 5.6, 1.9)))
        f = lambda a, y, d: (s * (HW - d), y, zf(y) if a > 5.99 else a); clad(m, f, A, H, s > 0)
        if m.lod:
            with m.at((s * HW, 0, 0), (0, s * math.pi / 2, 0)): lines_(m, 11.9, [(min(-s * a, -s * c), b, max(-s * a, -s * c), d) for a, b, c, d in H], s=s)
        for z, w, k in SIDE[s]:
            with m.at((s * HW, 0, z), (0, s * math.pi / 2, 0)):
                if k == 'door':
                    with m.at((0, DOOR[0], 0)): leaf(m, w, DOOR[1] - DOOR[0], ORANGE if s > 0 else GABLE, R, s < 0)
                    continue
                with m.at((0, (WY[0] + WY[1]) / 2, 0)): sash(m, w, WY[1] - WY[0], k, R); (ply(m, w) if k == 'ply' else ac(m, w) if k == 'ac' else None)
            for q in (-1, 1): l, t = R.uniform(.18, .55), R.uniform(.018, .034); rust(m, f, s > 0, z - s * q * (w / 2 + .03), WY[0] - .055, l + .06, t * 2.4, min(1, .72 + .6 * l))
        if s < 0: [rust(m, f, False, z, y, l, w, k) for z, y, l, w, k in ((-1.135, 1.30, .38, .07, 1), (-1.61, 1.30, .27, .06, .9))]; rust(m, f, False, -1.04, .99, .15, .13, .55, 0x8d8468)   # below the brackets and the hose of the air conditioner
        # trim: edges of the band, foot rail
        gaps = [(z - w / 2 - .055, z + w / 2 + .055) for z, w, k in SIDE[s] if k == 'door']
        for y in BAND:
            e = [ZB] + [q for g in sorted(gaps) for q in g] + [zf(y)]
            for a, b in zip(e[::2], e[1::2]): m.box(.012, .034, b - a, BRONZE, (s * (HW + .004), y, (a + b) / 2), b=0)
        e = [ZB] + ([q for g in gaps for q in g] if s > 0 else []) + [5.70]
        for a, b in zip(e[::2], e[1::2]): bx(m, .034, .07, b - a, ALUM, (s * (HW + .004), Y0 + .005, (a + b) / 2), b=.008)
    # front and back
    hw = (1.12, 1.60, 2.44); A = [-HW, HW, 0, -.6, .6]
    clad(m, lambda a, y, d: (a, y, zf(y) - d), A, [(-hw[0], hw[1], hw[0], hw[2])], False); clad(m, lambda a, y, d: (a, y, ZB + d), A, [(-.95, WY[0], .15, WY[1])], True)
    if m.lod:
        with m.at((0, 0, ZF)): lines_(m, 2 * HW, [(-hw[0], hw[1], hw[0], hw[2])], lean=True)
        with m.at((0, 0, ZB), (0, math.pi, 0)): lines_(m, 2 * HW, [(-.15, WY[0], .95, WY[1])])
    for y in BAND:
        for s in (-1, 1): m.box(HW - hw[0] - .05, .034, .012, BRONZE, (s * (HW + hw[0] + .05) / 2, y, zf(y) + .004), (LEAN, 0, 0), b=0) if y < hw[1] - .06 or y > hw[2] + .06 else None
        if WY[0] - .06 > y or y > WY[1] + .06: m.box(2 * HW, .034, .012, BRONZE, (0, y, ZB - .004), b=0)
    for q, z in ((1, lambda y: zf(y)), (-1, lambda y: ZB)): # rounded corner posts
        Y = [Y0 - .03, Y0 + 5 * RIB, Y0 + 15 * RIB, Y1] if q > 0 else [Y0 - .03, Y1]; r = .055; n = 2 if m.lod else 4
        for s in (-1, 1):
            P = [[(s * (HW + .010 - r * (1 - math.sin(a))), y, z(y) + q * (.010 - r * (1 - math.cos(a)))) for a in np.linspace(0, math.pi / 2, n + 1)] for y in Y]; P = [[(s * (HW + .010 - r - .035), y, p[0][2]) for p in [P[i]]] + P[i] + [(s * (HW + .010), y, P[i][-1][2] - q * .035)] for i, y in enumerate(Y)]; m.grid(P, ALUM, sub=0, flip=s * q < 0)
        X = np.linspace(-1.5, 1.5, 5 if m.lod else 13); m.grid([[(x, Y1, q * ZF) for x in X], [(x, roofy(x), q * ZF) for x in X]], GABLE, sub=0, flip=q < 0); bx(m, 2 * HW, .06, .034, ALUM, (0, Y0 + .005, z(Y0) + q * .004), b=0)
    m.box(2 * HW - .06, .04, 11.6, mat(0x15120f, .95, 0, 0, .4), (0, Y0 - .01, -.12), b=0)
    with m.at((0, (hw[1] + hw[2]) / 2, zf((hw[1] + hw[2]) / 2)), (LEAN, 0, 0)): bay(m, 2 * hw[0], (hw[2] - hw[1]) / math.cos(LEAN), R)
    with m.at((-.40, (WY[0] + WY[1]) / 2, ZB), (0, math.pi, 0)): sash(m, 1.10, WY[1] - WY[0], 'curtain', R)
    for q in (-1, 1): rust(m, lambda a, y, d: (a, y, ZB + d), True, -.40 - q * .58, 1.545, R.uniform(.3, .6), .075, .95); rust(m, lambda a, y, d: (a, y, zf(y) - d), False, q * (hw[0] + .02), 1.545, .5 - .08 * q, .075, .95)
def bay(m, w, h, R):
    """Front window: a broad middle pane between two narrow ones, under a striped tin visor."""
    if m.lod: ring(m, w, h, [(.055, .012), (-.02, .012)], ALUM); panel(m, w, h, -.012, PANE); panel(m, w + .30, h + .12, -.06, ROOM); [m.box(.05, h, .02, ALUM, (s * w * .27, 0, -.004), b=0) for s in (-1, 1)]
    else:
        ring(m, w, h, [(.056, -.018), (.056, .012), (.040, .026), (.010, .026), (0, .014), (0, -.06)], ALUM); ring(m, w, h, [(0, -.06), (0, -.7)], ROOM); panel(m, w, h, -.7, ROOM)
        for s in (-1, 1): m.box(.05, h, .045, ALUM, (s * w * .27, 0, -.012), b=0); m.box(w * .22, .03, .03, ALUM, (s * w * .39, 0, -.02), b=0)
        for x, q in ((0, .49), (-w * .385, .21), (w * .385, .21)): panel_ = [(x + a * w * q / 1.0 * .5, b * h / 2, -.03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; quad(m, panel_, PANE)
        drapes(m, w - .04, h, mat(0xb08a4a, .9, 0, 0, .3), -.13); m.box(w + .13, .022, .06, ALUM, (0, -h / 2 - .06, .02), b=0)
    # visor: seven teal and white bands, side cheeks, two struts
    with m.at((0, h / 2 + .10, .012), (.62 - LEAN, 0, 0)): # local +z runs out along the visor
        n = 13; W = w / 2 + .10; D = .84; x = np.linspace(-W, W, n + 1)
        for i in range(n):
            c = VIS[i % 2]; z = .008 if i % 2 else 0; P = [(x[i], z, 0), (x[i], z, D), (x[i + 1], z, D), (x[i + 1], z, 0)]; quad(m, P, c); quad(m, [(a, b - .012 - z, d) for a, b, d in P[::-1]], VISB)
            quad(m, [(x[i], z - .07, D), (x[i + 1], z - .07, D), (x[i + 1], z, D), (x[i], z, D)], c); quad(m, [(x[i + 1], z - .07, D - .002), (x[i], z - .07, D - .002), (x[i], z, D - .002), (x[i + 1], z, D - .002)], VISB)
        for s in (-1, 1): m.box(.02, .03, D, ALUM, (s * W, -.004, D / 2), b=0)
        if not m.lod: m.cyl(.014, 2 * W, ALUM, (0, .004, .005), axis='x', seg=8, b=0)
    for s in (-1, 1): m.tube([(s * (w / 2 + .03), -h * .18, .02), (s * (w / 2 + .06), h / 2 + .10 - math.sin(.62 - LEAN) * .80 - .02, .012 + math.cos(.62 - LEAN) * .80)], .010, ALUM, seg=6)
VIS = [pm(0x4f9c98, 2.2), pm(0xf0e8d6, 2.2)]; VISB = mat(0xa8a294, .6, .3, 0, .8)
def ply(m, w):
    """One pane is gone: a board screwed over it, somebody wants to sell."""
    if m.lod: return timber(m, w * .60, .80, .016, 0xe8cfa4, (-w * .16, .01, .036), (0, 0, .025))
    for i, (l, x, a, c) in enumerate(((.600, 0, .025, 0xe8cfa4), (.632, .012, .016, 0xf2dcb4), (.585, -.010, .030, 0xdcc296))): timber(m, w * l, .258, .016, c, (-w * .16 + x, .01 + (1 - i) * .267, .036), (0, 0, a))
    [m.cyl(.010, .006, GALV, (-w * .16 + a * w * .27, .01 + b * .267 + a * .010, .047), axis='z', seg=6, b=0) for a in (-1, 1) for b in (-1, 1)]
    m.text('FOR SALE', .20, mat(0x8e2a18, .8), (-w * .16, .005, .0462), (0, 0, .016), t=0, font=FONT, w=.76); m.text('CHEAP', .15, mat(0x2c2119, .8), (-w * .16, -.262, .0462), (0, 0, .030), t=0, font=FONT)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FONT = FONT if os.path.exists(FONT) else None
def ac(m, w):
    """Window unit on two brackets, with the streak it left on the wall."""
    c = mat(0xc9c2ae, .5, .15, 0, .9)
    with m.at((-w * .18, -.21, .17)):
        bx(m, .68, .42, .50, c, b=.018, seg=2); m.box(w * .5, .44, .02, SLAT, (w * .36, 0, -.18), b=0) if not m.lod else None
        if m.lod: return panel(m, .58, .32, .254, but(DARK, c=0x5a564c))
        for i in range(8): y = -.16 + i * .043; quad(m, [(-.29, y, .2515), (.29, y, .2515), (.29, y + .024, .2515), (-.29, y + .024, .2515)], DARK)
        for s in (-1, 1):
            for i in range(5): quad(m, [(s * .3415, -.10 + i * .05, -s * -.02), (s * .3415, -.10 + i * .05, -s * .20 - s * .02 + s * .02), (s * .3415, -.075 + i * .05, -s * .20), (s * .3415, -.075 + i * .05, s * .02)], DARK)
            bar(m, (s * .24, -.225, .22), (s * .24, -.225, -.16), .03, .02, GALV); bar(m, (s * .24, -.23, .18), (s * .24, -.52, -.155), .025, .02, GALV)
        m.tube([(.30, -.20, .1), (.33, -.28, .0), (.33, -.42, -.13), (.33, -.86, -.14)], .011, mat(0xb9b09a, .8), seg=5, straight=True)

# ---- below ------------------------------------------------------------------------------------------------
def under(m, R):
    for s in (-1, 1):
        ibeam(m, (s * .78, .67, ZB + .15), (s * .78, .67, 5.5), .20, .10, BEAM)
        for z in (-5.3, -3.55, .55, 2.55, 4.85): pier(m, s * .78, z, R)
    if not m.lod:
        for z in np.arange(-5.7, 5.7, 1.14): bx(m, 2.9, .10, .05, BEAM, (0, .72, z), b=0)
        m.tube([(.35, .62, -3.0), (.35, .50, -3.0), (.35, .46, -3.4), (.35, .40, -5.0), (.35, .30, -5.35), (.35, .0, -5.45)], .055, mat(0x6d706c, .8), seg=8, per=2); m.tube([(-.3, .60, 5.0), (-.3, .56, 1.0), (-.32, .58, -3.0)], .022, COPPER, seg=5, straight=True)
    # two axles, four flat tyres
    for z in (-1.58, -.74):
        m.tube([(-1.12, .30, z), (1.12, .30, z)], .045, BEAM, seg=8)
        for s in (-1, 1):
            with m.at((s * 1.24, .30, z), (0, 0 if s > 0 else math.pi, 0)): flat(m, z)
            if not m.lod: P = [(s * .92, .46 - .10 * math.cos(t * math.pi / 2), z + t * .36) for t in np.linspace(-1, 1, 5)]; [m.tube([(x, y - k * .024, z + (q - z) * (1 - k * .3)) for x, y, q in P], .013, IRON, seg=4, straight=True, squash=(3.0, 1), cap=False) for k in range(2)]; m.box(.05, .20, .06, BEAM, (s * .86, .55, z - .38), b=0)
def pier(m, x, z, R):
    """Hollow blocks stacked crosswise, a wooden pad and a wedge on top."""
    if m.lod: return m.box(.40, .56, .40, BLOCK, (x, .28, z), b=0)
    for i in range(3):
        with m.at((x + R.uniform(-.012, .012), .093 + i * .187, z + R.uniform(-.012, .012)), (0, (i % 2) * math.pi / 2 + R.uniform(-.04, .04), 0)):
            for s in (-1, 1): m.box(.395, .183, .19, BLOCK, (0, 0, s * .099), b=0); [quad(m, [(t * .095 + a * .062, b * .055, s * .1955) for a, b in ((-s, -1), (s, -1), (s, 1), (-s, 1))], ROOM) for t in (-1, 1)]
    timber(m, .30, .032, .24, 1, (x, .575, z))
def flat(m, seed):
    """Wheel with a tyre that lost its air years ago; hub at the origin .30 above the ground, outer face +x."""
    n = 12 if m.lod else 36; r, w, g = .365, .105, .304; sag = lambda y: -g + .018 * math.log(1 + math.exp((y + g) / .018)); pr = [(.215, -1), (.345, -.92), (r, -.55), (r, .55), (.345, .92), (.285, 1.06), (.215, 1), (.205, .8)] if not m.lod else [(.205, -.9), (.30, -1.0), (r, -.55), (r, .55), (.30, 1.0), (.205, .9)]
    P = []
    for q, x in pr:
        row = []
        for j in range(n): a = j * TAU / n; y, z = -math.cos(a) * q, math.sin(a) * q; b = smooth(-.10, -.30, y); row.append((x * w * (1 + .42 * b * (q > .22)), sag(y - (.02 * b if q > .22 else 0)), z * (1 + .10 * b)))
        P.append(row)
    m.grid(P, RUBBER, close_u=True, sub=0, flip=True); RIMC = but(RUSTY, c=0x8a5a3c)
    m.lathe([(.001, .040), (.055, .038), (.07, .016), (.170, .032), (.187, .088), (.212, .085)][::-1] if not m.lod else [(.21, .085), (.16, .03), (.001, .035)], RIMC, seg=28 if not m.lod else 8, axis='x')
    if not m.lod: [m.box(.022, .022, .022, IRON, (.032, .095 * math.cos(a), .095 * math.sin(a)), (a, 0, 0), b=0) for a in np.arange(5) * TAU / 5]
def tin(m, w, h, mt=TIN, back=TINB, pitch=.15, amp=.020):
    """Light corrugated sheet, ribs up, centred on the origin, facing +z."""
    n = 1 if m.lod else round(w / pitch) * 4; f = lambda u, v: ((u - .5) * w, (v - .5) * h, 0 if m.lod else amp / 2 * math.cos((u - .5) * w / pitch * TAU)); sheet(m, f, n, 1, mt, back if not m.lod else None, .003)
def skirting(m, R):
    keep = {1: {0: 0, 1: .06, 2: 0, 5: 0, 6: 0, 7: 0, 9: 0}, -1: {0: 0, 1: 0, 2: 0, 5: 0, 6: -.05, 8: 0, 9: 0}}; h = .74
    for s in (1, -1):
        for i, k in keep[s].items():
            z = -5.4 + 1.2 * i - (.14 if i == 9 else 0); w = 1.19 if i < 9 else .92
            with m.at((s * (HW - .035), .40 - abs(k) * .5, z), (R.uniform(-.02, .02), s * math.pi / 2, k)): tin(m, w, h, tex('corrugated', R.choice((0xe6dcca, 0xd8ccb8, 0xeee6d6)), 2.0, G=.9))
    for x, w in ((-1.06, .84), (1.06, .84)):
        with m.at((x, .40, 5.68)): tin(m, w, h)
    for x, k in ((-.98, 0), (.02, .03)):
        with m.at((x, .40 - abs(k), ZB + .03), (0, math.pi, k)): tin(m, .99, h)
    with m.at((-1.74, .325, 2.95), (-.32, -math.pi / 2, 0)): tin(m, 1.10, .70)   # one that fell off, put back somehow
def tow(m):
    for s in (-1, 1): bar(m, (s * .78, .66, 5.2), (s * .05, .66, 6.95), .07, .13, BEAM)
    bx(m, 1.04, .05, .5, BEAM, (0, .74, 6.03), b=0); bx(m, .16, .13, .30, IRON, (0, .67, 7.02), b=.02); m.sph(.085, IRON, (0, .665, 7.13), s=(1, .8, 1), seg=10 if not m.lod else 6)
    m.tube([(0, .10, 6.72), (0, .98, 6.72)], .034, GALV, seg=10 if not m.lod else 6); timber(m, .26, .10, .22, 1, (0, .05, 6.72))
    if not m.lod: m.cyl(.055, .30, GALV, (0, .66, 6.72), seg=12, b=0); m.cyl(.09, .015, GALV, (0, .105, 6.72), seg=12, b=0); m.tube([(0, .97, 6.72), (.0, 1.0, 6.72), (.15, 1.0, 6.72), (.15, 1.07, 6.72)], .010, GALV, seg=6, straight=True); m.tube([(-.06, .62, 7.0), (-.10, .36, 6.9), (-.16, .22, 6.7), (-.22, .52, 6.45)], .009, IRON, seg=5)
    # gas tank lying across the bar
    with m.at((0, 1.03, 6.03)):
        r, l = .235, .66; m.lathe([(.001, -l), (r * .5, -l + .02), (r * .86, -l + .08), (r, -l + .17), (r, l - .17), (r * .86, l - .08), (r * .5, l - .02), (.001, l)] if not m.lod else [(.001, -l), (r * .8, -l + .05), (r, -l + .17), (r, l - .17), (r * .8, l - .05), (.001, l)], TANK, seg=22, axis='x')
        for s in (-1, 1): bx(m, .05, .16, .36, IRON, (s * .36, -.20, 0), b=0); (m.lathe([(r + .001, -.02), (r + .008, -.018), (r + .008, .018), (r + .001, .02)], IRON, (s * .36, 0, 0), seg=22, axis='x') if not m.lod else None)
        m.cyl(.075, .13, mat(0xb04a28, .5, .2, 0, 1), (.0, r + .04, 0), seg=14, b=.012)
        if not m.lod:
            n0 = len(m.hard['trim'].verts); m.text('GAS', .20, mat(0xb8431f, .6), (0, .01, 0), t=0, font=FONT); b_ = m.hard['trim']; b_.verts.ensure_lookup_table(); I = m.M.inverted()
            for v in b_.verts[n0:]: q = I @ v.co; v.co = m.M @ Vector((q.x, (r + .0035) * math.sin(q.y / r), (r + .0035) * math.cos(q.y / r)))   # rolled onto the tank
            m.tube([(.05, r + .06, 0), (.14, r + .10, -.04), (.30, r - .02, -.20), (.42, -.10, -.30), (.42, -.33, -.34)], .012, COPPER, seg=6, per=3)

# ---- above ------------------------------------------------------------------------------------------------
def roof(m, R):
    z0, z1 = ZB - .06, ZF + .10; nu, nv = (4, 1) if m.lod else (10, 10); X = np.linspace(-1.54, 1.54, nu + 1); sheet(m, lambda u, v: (lerp(-1.54, 1.54, u), roofy(lerp(-1.54, 1.54, u)), lerp(z1, z0, v)), nu, nv, ROOF, None, 0)
    for s in (-1, 1): m.box(.034, .085, z1 - z0, ALUM, (s * 1.545, Y1 + .005, (z0 + z1) / 2), b=0)
    for z, q in ((z1, 1), (z0, -1)): m.grid([[(x, roofy(x) - .075, z) for x in X], [(x, roofy(x) + .010, z) for x in X], [(x, roofy(x) + .010, z - q * .05) for x in X]], ALUM, sub=0, flip=q < 0); m.grid([[(x, roofy(x) - .075, z - q * .10) for x in X], [(x, roofy(x) - .075, z) for x in X]], ALUM, sub=0, flip=q < 0)
    if not m.lod:
        for i in range(1, 10): z = lerp(z0, z1, i / 10); m.grid([[(x, roofy(x) + e, z + d) for x in X] for d, e in ((.022, .0), (.012, .020), (-.012, .020), (-.022, .0))], ROOF, sub=0)
    vent(m, (.72, roofy(.72) - .03, 1.05), .085, .42, GALV) if not m.lod else m.cyl(.10, .55, GALV, (.72, roofy(.72) + .25, 1.05), seg=8, b=0)
    bx(m, .42, .12, .42, COOL, (-.35, roofy(.35) + .04, -2.95), b=.02); bx(m, .46, .035, .46, COOL, (-.35, roofy(.35) + .13, -2.93), (.10, 0, 0), b=.012)
    for x, z, r in ((-.62, 3.75, .34), (.55, -.35, .33), (.40, -4.75, .35)): a = math.atan(2 * RISE * x / 1.54 ** 2); oldtyre(m, r, .19, (x, roofy(x) + .012, z), (0, 0, -a))
    # evaporative cooler: the box that makes the desert bearable
    with m.at((.10, roofy(.10), -1.75)):
        w, h = .92, .74; [m.box(.05, .26, .05, GALV, (x * .38, .10, z * .38), b=0) for x in (-1, 1) for z in (-1, 1)]; bx(m, w, h, w, COOL, (0, .20 + h / 2, 0), b=.02); bx(m, w + .05, .05, w + .05, COOL, (0, .20 + h + .02, 0), b=.015); m.box(.46, .24, .46, GALV, (0, .08, 0), b=0)
        for a in range(4):
            with m.at((0, .20 + h / 2, 0), (0, a * math.pi / 2, 0)):
                if m.lod: panel(m, w * .72, h * .66, w / 2 + .003, COOLD); continue
                panel(m, w * .76, h * .70, w / 2 + .002, DARK)
                for i in range(7): y = (i - 3) * h * .096; quad(m, [(-w * .37, y - .030, w / 2 + .022), (w * .37, y - .030, w / 2 + .022), (w * .37, y + .022, w / 2 + .003), (-w * .37, y + .022, w / 2 + .003)], COOL)
        if not m.lod: m.tube([(w / 2, .28, .30), (w / 2 + .1, .24, .32), (w / 2 + .16, .03, .5), (w / 2 + .30, -.02, 2.0)], .012, COPPER, seg=5)
    # television aerial on a mast at the tail, one stay
    x, z = -1.12, ZB - .075; top = 5.35; m.tube([(x, 1.35, z), (x + .02, 3.4, z), (x + .07, top, z + .03)], .019, GALV, seg=6 if not m.lod else 4, straight=True); [m.box(.06, .05, .09, GALV, (x, y, z + .03), b=0) for y in (1.7, 2.75)]
    with m.at((x + .068, top - .10, z + .03), (.05, .9, .04)):
        r = .008 if not m.lod else .012; m.box(.022, .022, 1.30, GALV, (0, 0, .10), b=0)
        for i, l in enumerate((1.06, .92, .74, .70, .66, .62) if not m.lod else (1.06, .84, .66)): k = i * (1 if not m.lod else 2); zz = -.52 + k * .245 + (.03 if k > 1 else 0); m.tube([(-l / 2, .016, zz), (l / 2, .016 + (.0 if i != 3 else -.10), zz)], r, GALV, seg=4, cap=False)
        if not m.lod: m.tube([(-.42, .016, -.26), (-.44, .045, -.26), (-.42, .075, -.26), (.42, .075, -.26), (.44, .045, -.26), (.42, .016, -.26)], .007, GALV, seg=4, straight=True); m.box(.07, .05, .05, DARK, (0, -.02, -.26), b=0)
    if not m.lod: m.tube([(x + .055, 4.75, z + .03), (.35, roofy(.35) + .02, -4.0)], .004, IRON, seg=4, straight=True, cap=False); m.tube([(x + .06, 5.15, z + .02), (x + .05, 4.2, z - .015), (x + .03, 3.2, z - .02), (x + .03, 2.62, z + .02), (x + .30, 2.56, z + .06)], .007, BLACK, seg=4, straight=True)

# ---- porch, canopy and what lies about -------------------------------------------------------------------
def porch(m, R):
    x0, x1, z0, z1, y = 1.545, 2.55, 1.78, 3.36, .76; n = 7; d = (x1 - x0) / n
    if m.lod: timber(m, x1 - x0, .05, z1 - z0, 0, ((x0 + x1) / 2, y - .025, (z0 + z1) / 2))
    else: [timber(m, d - .010, .034, z1 - z0 + R.uniform(-.02, .05), i, (x0 + (i + .5) * d, y - .017, (z0 + z1) / 2), (0, 0, R.uniform(-.008, .008))) for i in range(n)]
    for z in (z0 + .04, z1 - .04): timber(m, x1 - x0, .13, .042, 1, ((x0 + x1) / 2, y - .10, z))
    timber(m, .042, .13, z1 - z0 - .08, 1, (x1 - .03, y - .10, (z0 + z1) / 2))
    yc = lambda x: 2.93 - (x - 1.5) * .19
    for z in (z0 + .06, z1 - .06): timber(m, .085, yc(x1 - .05) - .06, .085, 1, (x1 - .05, (yc(x1 - .05) - .06) / 2, z), b=.006); timber(m, .08, y - .04, .08, 1, (x0 + .10, (y - .04) / 2, z))
    # rails: along the front and at the end, one cross
    X = x1 - .05
    for h in (.90, .48): timber(m, .038, .085, z1 - z0 - .18, 0, (X, y + h, (z0 + z1) / 2)); timber(m, x1 - x0 - .12, .085, .038, 0, ((x0 + X) / 2, y + h, z1 - .06))
    if not m.lod: timber(m, .10, .03, z1 - z0 - .05, 2, (X, y + .955, (z0 + z1) / 2), (0, 0, -.03))
    # three steps down towards the tail
    for i in range(3):
        yy, zz = y - .19 * (i + 1), z0 - .27 * (i + .5)
        if m.lod: timber(m, x1 - x0 - .06, .04, .26, i, ((x0 + x1) / 2, yy - .02, zz))
        else: [timber(m, x1 - x0 + R.uniform(-.04, .02), .036, .125, i + k, ((x0 + x1) / 2, yy - .018, zz + (k - .5) * .134), (0, R.uniform(-.012, .012), 0)) for k in range(2)]
    for x in (x0 + .06, x1 - .07): beam(m, (x, y - .12, z0 + .02), (x, -.02, z0 - .74), .042, .20, 1)
    timber(m, .075, .86, .075, 1, (X, .43, z0 - .72), b=.005); beam(m, (X, y + .90, z0 + .05), (X, .84, z0 - .74), .040, .085, 0)
    # canopy: tin on a wooden frame, a little tired
    cz0, cz1, cx1 = 1.45, 3.70, 2.74; w = cz1 - cz0; f = lambda u, v: (1.50 + v * (cx1 - 1.50), yc(1.5 + v * (cx1 - 1.5)) - .035 * math.sin(math.pi * u) * math.sin(math.pi * v) + (0 if m.lod else .010 * math.cos(u * w / .15 * TAU)), cz0 + u * w)
    sheet(m, f, 1 if m.lod else 60, 1 if m.lod else 2, tex('corrugated', 0x988f82, 2.0, G=.9) if m.lod else TIN, TINB, .003 if not m.lod else .02); beam(m, (X, yc(X) - .055, cz0 + .06), (X, yc(X) - .055, cz1 - .06), .05, .085, 1); timber(m, .05, .07, w - .1, 1, (1.535, yc(1.535) - .055, (cz0 + cz1) / 2))
    timber(m, .022, .10, w + .02, 0, (cx1 + .004, yc(cx1) - .022, (cz0 + cz1) / 2)); [beam(m, (1.50, yc(1.50) - .012, z), (cx1, yc(cx1) - .012, z), .018, .07, 0) for z in (cz0, cz1)]
    if not m.lod: [beam(m, (1.52, yc(1.52) - .05, z), (cx1 - .04, yc(cx1 - .04) - .05, z), .04, .06, 1) for z in (z0 + .06, (z0 + z1) / 2, z1 - .06)]
    if not m.lod: # bulb by the door, mat, cactus in a tin
        with m.at((HW, 2.30, 1.86), (0, math.pi / 2, 0)): m.cyl(.045, .02, ALUM, (0, 0, .015), axis='z', seg=10, b=0); m.tube([(0, 0, .02), (0, .02, .09), (0, -.02, .12)], .010, ALUM, seg=5); m.sph(.036, mat(0xffd48a, .3, 0, 3.0, 0), (0, -.055, .12), seg=8)
        m.box(.40, .012, .62, mat(0x6a3a26, .95), (1.80, y + .006, 2.55), b=0); m.lathe([(.001, .004), (.085, .004), (.095, .19), (.085, .19), (.08, .16), (.001, .16)], mat(0xb8502c, .5, .3, 0, 1), (2.34, y, 3.10), seg=12)
        G = mat(0x54714a, .8, 0, 0, .3); m.lathe([(.001, .14), (.048, .16), (.055, .30), (.050, .42), (.030, .47), (.001, .485)], G, (2.34, y, 3.10), seg=10); m.tube([(2.34, y + .30, 3.10), (2.34, y + .31, 3.19), (2.34, y + .34, 3.215), (2.34, y + .44, 3.215)], .026, G, seg=8, per=2)
def junk(m, R):
    z = 3.92; oldtyre(m, .35, .20, (1.66, .345, z + .50), (0, 0, math.pi / 2 - .20), 30)
    with m.at((1.80, 0, z - .16), (0, .22, 0)): # crate
        s = .46; m.box(s - .05, .32, s - .10, mat(0x1d150e, 1), (0, .18, 0), b=0)
        if m.lod: return timber(m, s, .34, s, 0, (0, .17, 0))
        for i in range(3): y = .06 + i * .118; [timber(m, s, .10, .018, i + k, (0, y, k * (s / 2 - .01))) for k in (-1, 1)]; [timber(m, .018, .10, s - .04, i + k, (k * (s / 2 - .01), y, 0)) for k in (-1, 1)]
        for a in (-1, 1): [timber(m, .04, .35, .04, 1, (a * (s / 2 - .035), .18, b * (s / 2 - .035))) for b in (-1, 1)]
        for a, b, c in ((-.10, -.09, 0x4a3018), (.02, .10, 0x37503a), (.12, -.05, 0x4a3018)): m.lathe([(.036, .20), (.036, .36), (.013, .43), (.013, .48), (.001, .48)], mat(c, .15, 0, 0, .5), (a, .02, b), seg=8)
    m.lathe([(.001, .01), (.10, .01), (.135, .26), (.128, .26), (.095, .03), (.001, .03)], but(GALV, G=1), (1.86, 0, 4.52), seg=14); m.tube([(1.86, .25, 4.385), (1.95, .16, 4.42), (1.99, .13, 4.52), (1.95, .16, 4.62), (1.86, .25, 4.655)], .005, GALV, seg=4) if not m.lod else None
def meter(m):
    """Electricity: meter, main switch and a pipe into the ground, on the back wall."""
    bx(m, .30, .42, .14, mat(0x8d918c, .5, .4, 0, 1), (.95, 1.72, ZB - .07), b=.012)
    if m.lod: return
    m.cyl(.075, .05, mat(0x20282a, .1, 0), (.95, 1.80, ZB - .16), axis='z', seg=16); m.cyl(.085, .02, ALUM, (.95, 1.80, ZB - .145), axis='z', seg=16); m.tube([(.95, 1.52, ZB - .06), (.95, .0, ZB - .06)], .024, GALV, seg=7); m.tube([(.88, 1.93, ZB - .06), (.88, 2.86, ZB - .05)], .016, GALV, seg=6); bx(m, .17, .24, .09, mat(0x8d918c, .5, .4, 0, 1), (.62, 1.66, ZB - .045), b=.01); m.box(.03, .11, .03, mat(0xa83a28, .5), (.52, 1.66, ZB - .07), b=0)

def weather(L, lod, runs=()):
    """Paints the band and the years into the vertex colours of the siding: sun on top, dust at the foot. Rust runs take colour and shade of the wall behind them and fade into it."""
    q = L['trim']; k = np.all(np.abs(q['col'] - lin(OFFW)) < 1e-6, 1); P = q['pos'][k]; cy = np.repeat(P[:, 1].reshape(-1, 3).mean(1), 3); x, y, z = P.T; mix = lambda a, b, t: a + (b - a) * t[:, None]; sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    n = lambda f, a: .5 + .5 * np.sin(z * f + a + 1.9 * np.sin(y * 1.7 + a * 2) + x * 1.3) * np.sin(z * f * .43 + a * 3); teal = (cy > BAND[0]) & (cy < BAND[1])
    C = np.where(teal[:, None], lin(TEAL), lin(OFFW)); C = mix(C, lin(0xd6ddcf), teal * (.08 + .30 * n(1.15, .6) + .16 * sm(BAND[0], BAND[1], y))); C = mix(C, lin(0xc7a878), .55 * sm(1.42, .80, y) * (.35 + .65 * n(1.9, 2.1))); C = mix(C, lin(0x9c8c72), .30 * sm(2.80, 3.0, y)); q['col'][k] = C
    if runs:
        i = np.nonzero(np.all(np.abs(q['col'] - lin(RUNC)) < 1e-6, 1))[0]; W = np.concatenate([C, q['ao'][k][:, None]], 1); N = q['nor'][k]; S = np.array([p for p, _, _ in runs])
        for j in i:
            p, o = q['pos'][j], q['nor'][j]; _, t, c = runs[np.abs(S - p).sum(1).argmin()]; w = np.nonzero((N @ o > .995) & (np.abs((P - p) @ o) < .03))[0]; ax = 0 if abs(o[2]) > .5 else 2; lev = np.unique(np.round(y[w], 4)); e = (lev[lev < p[1] + 5e-4].max(), lev[lev > p[1] - 5e-4].min()); v = []
            for h in e: r = w[np.abs(y[w] - h) < 2e-4]; r = r[np.argsort(P[r, ax])]; v.append([np.interp(p[ax], P[r, ax], W[r, n_]) for n_ in range(4)])
            g = 0 if e[1] - e[0] < 1e-3 else (p[1] - e[0]) / (e[1] - e[0]); v = np.array(v[0]) * (1 - g) + np.array(v[1]) * g; q['col'][j] = v[:3] * (1 - t) + lin(c) * t; q['ao'][j] = v[3]
    if lod: # the tall panes of the light version smear the dark foot over the whole wall: give every side the mean shading of the full version, plus the sky light that its ribs catch
        T = P.reshape(-1, 3, 3); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = np.linalg.norm(N, axis=1); d = np.abs(N).argmax(1) * 2 + (N.max(1) > -N.min(1)); h = cy[::3]; a = q['ao'][k].reshape(-1, 3)
        for s in range(6):
            for lo, hi, t in ((0, BAND[0], .53 if s == 5 else .80), (BAND[1], 9, .70 if s == 5 else .86)):
                i = (d == s) & (h > lo) & (h < hi) & (w > 1e-9)
                if i.any(): a[i] = np.clip(t + .4 * (a[i] - np.average(a[i].mean(1), weights=w[i])), .1, 1)
        q['ao'][k] = a.ravel()
    return L
def make(lod):
    m = Model('mobilehome', None, lod); R = random.Random(71); m.runs = []
    walls(m, R); under(m, R); skirting(m, R); tow(m); roof(m, R); porch(m, R); junk(m, R); meter(m)
    colbox(m, 3.04, 3.2, 11.9, (0, 1.6, -.05)); colbox(m, 1.06, 1.68, 1.64, (2.04, .84, 2.59)); hull(m, [(x, y, z) for x in (1.525, 2.58) for y, z in ((0, .96), (.88, .96), (1.66, 1.76), (0, 1.76))]); colbox(m, .42, .46, .72, (-1.71, 1.80, -1.37)); hull(m, [(x, y, z) for x in (-1.23, 1.23) for y, z in ((2.52, 5.98), (2.56, 6.02), (2.10, 6.70), (2.02, 6.68))]); colbox(m, 1.24, .12, 2.25, (2.12, 2.80, 2.575)); colbox(m, .60, .60, 1.24, (1.80, .30, 4.02)); hull(m, [(x, y, z) for y in (0, 1.28) for x, z in ((-.75, 5.8), (.75, 5.8), (.75, 6.3), (-.75, 6.3))]); hull(m, [(x, y, z) for y in (0, 1.0) for x, z in ((-.5, 6.2), (.5, 6.2), (.12, 7.2), (-.12, 7.2))])
    return weather(m.build(ao=0 if os.environ.get('NOAO') else 1, rays=24), lod, m.runs)
