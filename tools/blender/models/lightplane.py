"""Four-seat high-wing light aircraft. Paint is white so that the game can tint it; stripes are darker shades of the same tint."""
from air import *
VIEWS = [((5.6, 1.7, 7.4), (0, 1.3, .6), 46), ((-5.4, 2.1, -7.6), (0, 1.4, -.4), 46), ((3.4, 1.7, 3.2), (.2, 1.6, .6), 48), ((1.4, 1.5, 5.6), (0, 1.35, 2.6), 42), ((7.6, 1.5, 0), (0, 1.4, 0), 60), ((-3.2, 3.9, -4.2), (0, 2.1, 0), 50), ((0, 1.98, -.55), (0, 1.52, 1.5), 75)]
SC = Sec(keys((3.46, .30), (3.44, .37), (3.38, .43), (3.2, .485), (2.6, .55), (1.6, .585), (.4, .59), (-.4, .565), (-1.4, .41), (-2.5, .215), (-3.5, .06)), keys((3.46, 1.62), (3.44, 1.68), (3.38, 1.735), (3.2, 1.79), (2.6, 1.85), (1.86, 1.89), (1.62, 1.97), (1.12, 2.27), (.8, 2.33), (-.2, 2.33), (-.42, 2.29), (-1.35, 1.96), (-2.2, 1.84), (-3.5, 1.70)),
         keys((3.46, 1.36), (0, 1.42), (-3.5, 1.56)), keys((3.46, 1.10), (3.44, 1.03), (3.38, .97), (3.2, .89), (2.6, .77), (1.5, .68), (0, .68), (-1, .80), (-2.2, 1.12), (-3.5, 1.44)), keys((3.4, 2.6), (1, 3.4), (-1, 2.9), (-3.5, 2.2)), keys((3.4, 2.6), (1, 3.8), (-1, 3.0), (-3.5, 2.2)))
def uvb(p, n, c): return SK.strip_uv('B', .06 + (3.6 - p[2]) * .060, clamp(.655 + (p[1] - .7) * .165, .65, .94)) # the white crown of the airliner sheet
WH = mat(0xffffff, .92, 1, 0, .8, 'skin:liner', uv=uvb); AC = but(WH, c=0xb5452c); AC2 = but(WH, c=0x2f3b46); GLAZ = mat(0x1a2326, .04, 0, 0, .5, 'glass'); VIN = mat(0x9a4a30, .7, 0, 0, .5); TRIM = mat(0xcfcac0, .6, 0, 0, .7)
def wmat(W, c=0xffffff): return mat(c, .92, 1, 0, .8, 'skin:liner', uv=lambda p, n, k: (lambda q: SK.strip_uv('B', .08 + clamp(q.x / 6.) * .40, .93 - .26 * clamp((W.le(q.x) - q.z) / W.ch(q.x))))(W.I @ Vector((abs(p[0]) if W.mir else p[0], p[1], p[2]))))
def mk(*a, mir=True, **k): w = Wing(*a, mirror=mir, **k); w.mir = mir; return w
W = mk(5.25, keys((0, 1.32), (2.6, 1.32), (5.25, 1.16)), keys((0, 1.62), (2.6, 1.62), (5.25, 1.14)), keys((0, 2.335), (.58, 2.335), (5.25, 2.43)), keys((0, .125), (5.25, .115)), camber=.026)
FIN = mk(1.18, keys((0, -2.18), (1.18, -3.02)), keys((0, 1.40), (1.18, .72)), 0, .10, Matrix.Translation((0, 1.74, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'fin', 0, mir=False)
TP = mk(1.68, keys((0, -2.60), (1.68, -2.84)), keys((0, 1.0), (1.68, .64)), 1.62, .10, None, 'wing', 0)
def top(z, x): e = SC.pt(z); return Vector((x, SC.mid(z) + (SC.top(z) - SC.mid(z)) * (1 - (abs(x) / SC.w(z)) ** e) ** (1 / e), z))
def seam(m, pts, c=GAP, r=.0045): m.tube(pts, r, c, seg=4, closed=True, straight=True) if not m.lod else None
BLADE = mat(0x3a3b3c, .45, .4, 0, .6); TIP = mat(0xd8d2c0, .6); RUST = mat(0x4a382e, .8, .4); PAN = mat(0x2a2b2a, .7, 0, 0, .5); FACE = mat(0x0c0d0e, .25); TICK = mat(0xe6e2d4, .6)
def cabin(m):
    deck(m, SC, .84, -.86, 1.9, .05, mat(0x5b5248, .95, 0, 0, .8), t=.03); bulk(m, SC, 1.86, .05, IRON, y0=.80, y1=1.86); bulk(m, SC, -1.40, .12 if m.lod else .05, VIN, y0=.80, y1=2.2)
    # panel with coaming, six flight instruments, radios, knobs
    bulk(m, SC, 1.48, .06, PAN, t=.03, y0=1.20, y1=1.72); m.box(1.0, .035, .34, PAN, (0, 1.735, 1.56), (.10, 0, 0), b=.015)
    if not m.lod:
        with m.at((0, 0, 1.462)):
            for i in range(3):
                for j in range(2): x, y = .40 - i * .115, 1.63 - j * .115; m.lathe([(.047, 0), (.050, -.012), (.043, -.012), (.041, -.004), (0, -.004)], PAN, (x, y, 0), seg=16, axis='z'); m.cyl(.041, .002, FACE, (x, y, -.005), axis='z', seg=16, b=0); a = i * 1.9 + j * 2.6; m.box(.006, .036, .002, TICK, (x + .014 * math.sin(a), y + .014 * math.cos(a), -.008), (0, 0, -a), b=0)
            for j in range(4): m.box(.17, .042, .02, FACE, (-.06, 1.655 - j * .05, -.008), b=.004); m.box(.07, .016, .003, mat(0x7a3a18, .4), (-.055, 1.655 - j * .05, -.019), b=0); [m.cyl(.008, .02, STEEL, (-.06 + q, 1.655 - j * .05, -.022), axis='z', seg=8) for q in (-.072, .072)]
            m.box(.22, .16, .012, PAN, (-.33, 1.58, -.006), b=.004); [m.cyl(.012, .05, c, (x, 1.36, -.03), axis='z', seg=10) for x, c in ((.06, BLACK), (0, RED), (-.06, BLACK))]; [m.box(.018, .03, .014, TICK, (.42 - i * .035, 1.34, -.01), b=.003) for i in range(7)]
        for s in (1, -1): # yokes and pedals
            m.tube([(s * .27, 1.42, 1.46), (s * .27, 1.41, 1.26)], .013, STEEL, seg=8); m.tube([(s * .27 - .13, 1.52, 1.235), (s * .27 - .12, 1.42, 1.24), (s * .27, 1.39, 1.25), (s * .27 + .12, 1.42, 1.24), (s * .27 + .13, 1.52, 1.235)], .014, BLACK, seg=8)
            for q in (-.09, .09): m.box(.08, .10, .02, STEEL, (s * .27 + q, .92, 1.72), (.4, 0, 0), b=.006)
        m.box(.10, .03, .30, PAN, (0, .84, .75), b=.01); m.cyl(.07, .03, BLACK, (0, .92, .95), axis='x', seg=16)
    for x, z, w in ((.27, .42, .44), (-.27, .36, .44), (0, -.58, .84)): # two front seats and the rear bench
        soft(m, w, .13, .46, VIN, (x, 1.10, z)); soft(m, w, .62, .12, VIN, (x, 1.42, z - .26), (-.16, 0, 0)); m.box(min(w * .8, .52), .18, .34, IRON, (x, .95, z), b=.02)
        if w < .5 and not m.lod: soft(m, .24, .15, .08, VIN, (x, 1.80, z - .33), (-.12, 0, 0)); [m.tube([(x + q, 1.68, z - .31), (x + q, 1.76, z - .33)], .007, STEEL, seg=6) for q in (-.06, .06)]; m.box(.045, .008, .40, BLACK, (x + .04, 1.18, z + .02), (0, .3, 0), b=0); m.box(.05, .02, .06, CHROME, (x, 1.185, z + .05), b=.004)
    if not m.lod: m.box(.34, .012, .13, TRIM, (.27, 2.18, 1.02), (.55, 0, 0), b=.004); m.box(.34, .012, .13, TRIM, (-.27, 2.18, 1.02), (.55, 0, 0), b=.004)
def pant(m, x, z, r):
    """Wheel fairing, a teardrop that leaves the lower third of the tyre visible."""
    R = [[(x + math.cos(a) * w, y + math.sin(a) * h, z + q) for a in dirs(8 if m.lod else 14)] for q, w, h, y in ((.47, .012, .02, r + .06), (.44, .062, .085, r + .07), (.34, .104, .165, r + .085), (.16, .122, .225, r + .105), (-.06, .122, .235, r + .11), (-.28, .098, .185, r + .10), (-.52, .056, .10, r + .09), (-.76, .012, .02, r + .09))]
    solid(m, R, WH)
def gear(m):
    for s in m.sides():
        solid(m, [[Vector((x, y, .62)) + Vector((-.022 * math.sin(a) * .6, .022 * math.sin(a), math.cos(a) * w)) for a in dirs(8)] for x, y, w in ((.34, .80, .075), (.58, .68, .070), (.82, .48, .058), (.94, .33, .05))], WH)
        if s > 0: pant(m, 1.02, .62, .285)
        else: m.box(.03, .16, .16, STEEL, (.955, .29, .62), b=.01); m.cyl(.10, .02, STEEL, (.945, .285, .62), axis='x', seg=16)
        with m.at((1.02, .285, .62)): awheel(m, .30, .15, .015 if s > 0 else .05)
    with m.at((0, .235, 2.46)): awheel(m, .25, .13, .015)
    m.tube([(0, .86, 2.36), (0, .60, 2.40)], .042, TRIM, seg=12); m.tube([(0, .62, 2.40), (0, .52, 2.415)], .028, OLEO, seg=12); m.box(.19, .05, .10, TRIM, (0, .52, 2.42), b=.015)
    for q in (-1, 1): m.box(.018, .33, .055, TRIM, (q * .088, .37, 2.44), b=.006)
    m.cyl(.014, .20, STEEL, (0, .235, 2.46), axis='x', seg=8); m.tube([(0, .56, 2.36), (0, .60, 2.24), (0, .72, 2.33)], .012, STEEL, seg=6)
def make(lod):
    m = Model('lightplane', None, lod); q = 2 if lod else 1; C = []
    side = [([(1.20, 1.76), (.30, 1.72), (.30, 2.17), (.92, 2.17)], .07), ([(.20, 1.72), (-.66, 1.77), (-.58, 2.06), (.20, 2.17)], .07)]
    M, o = pane(SC, [top(1.70, -.50), top(1.70, .50), top(1.15, .44), top(1.15, -.44)], .08); C.append(Cut(M, o, .05, BLACK, GLAZ, .3)); M, o = pane(SC, [top(-.50, -.37), top(-.50, .37), top(-1.20, .27), top(-1.20, -.27)], .07); C.append(Cut(M, o, .05, BLACK, GLAZ, .3))
    for s in (1, -1):
        for P, r in side: M, o = pane(SC, [(a, b, s) for a, b in P], r); C.append(Cut(M, o, .05, BLACK, GLAZ, .15))
        C.append(Cut(basis(Vector((s * .245, 1.43, 3.40)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), [(math.cos(a) * .105, math.sin(a) * .085) for a in dirs(14 if lod else 24)], .16, mat(0x3b3b38, .6, .4), None, .2, GAP))
    C.append(Cut(basis(Vector((0, 1.10, 3.38)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), rr(.24, .10, .04, 3), .16, mat(0x3b3b38, .6, .4), None, .2, GAP))
    Zs = sorted({3.46, 3.44, 3.38, 3.28, 3.15, -3.5} | set(rows2(2.95, 1.75, .3 * q)) | set(rows2(1.62, 1.1, .13 * q)) | set(rows2(.9, -.3, .3 * q)) | set(rows2(-.45, -3.4, .27 * q)))
    fuselage(m, SC, Zs, 44, WH, C, inner=mat(0x8c8678, .85, 0, 0, .6), T=.035, izs=(-1.75, 1.78), icut=C[:6])
    # stripes: a broad one rising from the nose, a thin dark one below
    for s in m.sides():
        for y0, y1, c in ((lambda z: 1.27 + .012 * (3.4 - z), lambda z: 1.47 + .022 * (3.4 - z) - .0045 * max(0, 1.5 - z) ** 2, AC), (lambda z: 1.20 + .012 * (3.4 - z), lambda z: 1.235 + .012 * (3.4 - z), AC2)):
            m.grid([[SC.at(z, lerp(y0(z), y1(z), j / 3), 1, .012 if lod else .005) for j in range(4)] for z in rows2(3.22, -3.3, .22)], c, sub=0, flip=True)
        # door, cowling seams, handles, hinges, step
        D = [(1.26, .86), (.26, .84), (.26, 2.20), (.90, 2.20), (1.26, 1.80)]; L = [SC.at(lerp(a[0], b[0], t), lerp(a[1], b[1], t), 1, .0035) for a, b in zip(D, D[1:] + D[:1]) for t in (0, .2, .4, .6, .8)]; seam(m, L)
        with frame(m, SC.fr(.36, 1.60, 1)): m.box(.13, .03, .018, CHROME, (-.02, 0, .012), b=.006); m.cyl(.012, .008, STEEL, (.07, 0, .006), axis='z', seg=8)
        for y in (1.05, 1.62):
            with frame(m, SC.fr(1.29, y, 1)): m.box(.05, .06, .012, TRIM, (0, 0, .004), b=.004)
        if not lod:
            for a, b in ((1.42, 3.36),): m.tube([SC.at(z, a, 1, .0085) for z in rows2(b, 1.80, .2)], .004, GAP, seg=4)
            m.tube([SC.p(1.80, a, .0035) for a in np.linspace(-math.pi / 2, math.pi / 2, 24)], .004, GAP, seg=4)
            for z, y in [(z, 1.445) for z in (3.1, 2.6, 2.1)]:
                with frame(m, SC.fr(z, y, 1)): m.cyl(.011, .006, STEEL, (0, .012, .003), axis='z', seg=8, b=0)
            with frame(m, SC.fr(2.45, 1.05, 1)): [m.box(.16, .012, .02, IRON, (0, i * .03, .004), (.5, 0, 0), b=0) for i in range(4)]
            m.tube([(.50, .74, .10), (.66, .58, .10)], .012, BLACK, seg=6); m.box(.12, .015, .09, BLACK, (.70, .57, .10), b=.004)
    # wing: centre panel over the cabin, flaps, ailerons, strut
    w = wmat(W)
    for s in m.sides():
        wingpart(m, W, 0, 5.2, 0, .74, w, S=[0, .6, 1.4, 2.6, 3.6, 4.5, 5.2], nx=12); wingpart(m, W, 0, .60, .73, 1, w, ns=1, nx=4); wingpart(m, W, .63, 2.62, .755, 1, w, ns=2, nx=5, rot=.30 if s > 0 else .28, shift=.01); wingpart(m, W, 2.66, 5.0, .755, 1, w, ns=2, nx=5, rot=.10 * s, shift=.004); wingpart(m, W, 5.03, 5.2, .73, 1, w, ns=1, nx=4)
        T = [[W.pt(x, 5.2, u) for x in (1, .8, .55, .3, .14, .05, .01)] + [W.pt(x, 5.2, -1) for x in (.05, .14, .3, .55, .8)] for u in (1,)][0]; c = sum(T, Vector()) / len(T); solid(m, [T, [p + (c - p) * .06 + Vector((.10, .012, -.01)) for p in T], [p + (c - p) * .42 + Vector((.17, .02, -.04)) for p in T]], AC)
        m.sph(.03, mat(0xa81c10 if s > 0 else 0x14803a, .1), W.pt(.10, 5.30, 1, -.05), seg=10)
        solid(m, [[Vector((x, y, .55)) + Vector((-.45 * math.sin(a) * .026, .9 * math.sin(a) * .026, math.cos(a) * .075)) for a in dirs(8 if lod else 12)] for x, y in ((.555, .90), (1.6, 1.65), (2.60, W.pt(.45, 2.6, -1).y + .03))], WH)
        m.box(.20, .06, .24, WH, (2.62, W.pt(.45, 2.6, -1).y - .01, .55), (0, 0, .5), b=.02); m.box(.05, .10, .22, WH, (.575, .89, .55), b=.02)
        wicks(m, W, (3.4, 4.2, 4.9), rot=.10 * s, x0=.75, l=.12)
        p = W.pt(.35, 1.1, 1); m.cyl(.055, .02, TRIM, p, seg=14, b=.004); m.box(.07, .012, .015, STEEL, p + Vector((0, .014, 0)), b=.003)
    m.tube([W.pt(.3, 3.4, -1) + Vector((0, .02, 0)), W.pt(.3, 3.4, -1) + Vector((0, -.12, 0)), W.pt(.3, 3.4, -1) + Vector((0, -.12, .26))], .011, STEEL, seg=6, straight=True)
    # tail
    wingpart(m, FIN, 0, 1.16, 0, .60, wmat(FIN), ns=3, nx=8); wingpart(m, FIN, .02, 1.02, .62, 1, wmat(FIN, 0xb5452c), ns=3, nx=4, rot=.18); wingpart(m, FIN, 1.03, 1.17, .58, 1, wmat(FIN, 0xb5452c), ns=1, nx=4)
    solid(m, [[(-.045, 1.70, z), (-.018, y - .02, z), (0, y, z), (.018, y - .02, z), (.045, 1.70, z)] for z, y in ((-1.15, 1.99), (-1.7, 1.99), (-2.15, 2.05), (-2.38, 2.16), (-2.5, 2.24))], WH)
    for s in m.sides(): wingpart(m, TP, .02, 1.66, 0, .56, wmat(TP), ns=2, nx=8); wingpart(m, TP, .10, 1.64, .58, 1, wmat(TP), ns=2, nx=4, rot=.24)
    m.sph(.05, mat(0xe8e4dc, .1), (0, 1.64, -3.53), seg=10); beacon(m, (0, 2.915, -3.35), r=.035)
    # engine: spinner, propeller, exhaust, air filter, landing lamp
    with m.at((0, 1.38, 0)):
        rev(m, [(.001, 3.90), (.05, 3.88), (.105, 3.80), (.145, 3.68), (.16, 3.54), (.16, 3.50), (.02, 3.49)], CHROME, 24); m.cyl(.09, .14, STEEL, (0, 0, 3.44), axis='z', seg=16)
        for k in range(2):
            with m.at((0, 0, 3.60), (0, 0, .55 + k * math.pi)): # blade along +y
                R = []; n = 4 if lod else 9
                for j in range(n + 1):
                    t = j / n; y = lerp(.10, .95, t); tw = lerp(.95, .30, t ** .7); c = lerp(.10, .165, clamp(t * 2.4)) * (1 - .45 * clamp((t - .55) / .45) ** 2.2); h = lerp(.045, .009, t ** .6); P = []
                    for a in dirs(8 if lod else 12): x, z = math.cos(a) * c / 2, math.sin(a) * h / 2; P.append((x * math.cos(tw) - z * math.sin(tw), y, x * math.sin(tw) + z * math.cos(tw)))
                    R.append(P)
                solid(m, R[:-1], BLADE); solid(m, R[-2:], TIP)
    m.tube([(.20, .86, 2.55), (.21, .72, 2.50), (.22, .62, 2.36)], .032, RUST, seg=12); m.cyl(.026, .01, BLACK, (.2215, .607, 2.34), (.7, 0, 0), seg=10, b=0)
    m.lathe([(.055, 0), (0, .012)], mat(0xd8dcd8, .1, .2), (0, 1.10, 3.34), seg=14, axis='z')
    cabin(m); gear(m)
    antenna(m, (0, 2.32, -.10), .22, .10, TRIM, .10); antenna(m, (0, 1.86, -2.0), .16, .12, TRIM, .08) if not lod else None
    if not lod:
        m.tube([(0, 2.30, .25), (0, 2.62, .05)], .005, STEEL, seg=4); m.tube([(0, 2.60, .06), (0, 2.88, -3.2)], .003, BLACK, seg=3)
        for s in (1, -1): letters(m, '4K-QUM', .22, AC2, onskin(SC, -1.55, 1.60, s, .006), SAIRA, cut=.12)
        stencils(m, SC, [(.35, .92, 'BENZİN · YAĞ')], AC2, .045)
        # collision
        colhull(m, SC, [3.4, 2.6, 1.6, .9, -.3, -1.4, -2.5, -3.4], 8); m.cyl(.16, .4, COL, (0, 1.38, 3.68), axis='z', seg=8, b=0)
        for s in m.sides(): wingpart(m, W, 0, 5.3, 0, 1, COL, ns=1, nx=3); wingpart(m, TP, 0, 1.68, 0, 1, COL, ns=1, nx=3); m.tube([(.56, .90, .55), (2.6, 2.28, .55)], .06, COL, seg=4); m.box(.24, .6, .6, COL, (1.02, .30, .62), b=0)
        wingpart(m, FIN, 0, 1.17, 0, 1, COL, ns=1, nx=3); m.box(.22, .9, .52, COL, (0, .45, 2.46), b=0)
    return finish(m, reach=1.0)
