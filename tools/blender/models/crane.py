"""Crawler cable crane of the sixties over the wrecks: black lattice boom raised 50 degrees along +z, a scrap magnet holds a bale of crushed aluminium.
Origin on the ground in the slewing axis, +z = where the boom points. TIP = shaft of the head sheaves, the load hangs right below it, its lower edge 6 m up."""
from build_parts import *
from hornet import Lite
from air import letters, STENCIL, SK
F0 = Vector((0, 1.74, 1.32)); ANG = math.radians(50); AX = Vector((0, math.sin(ANG), math.cos(ANG))); UP = Vector((0, math.cos(ANG), -math.sin(ANG))); S1 = 24.1; RS = .30
hw = lambda s: float(np.interp(s, (0, 4.6, 18.6, S1), (.56, .56, .56, .25))); hd = lambda s: float(np.interp(s, (0, .3, 4.6, 18.6, S1), (.06, .10, .56, .56, .15))) # half width and half depth of the boom
on = lambda s, u=0., x=0.: F0 + AX * s + UP * u + Vector((x, 0, 0))
TIP = on(S1); GAN = Vector((0, 5.72, -2.62)); PEN = on(23.55, .34)
VIEWS = [((17, 3.2, 19), (0, 8.6, 6.5), 58), ((-6.5, 2.6, 7.5), (0, 2.3, -.6), 50), ((-7.5, 3.4, -7.5), (0, 2.6, -1.2), 48), ((5.6, 5.2, 22.6), (0, 7.8, 16.6), 40), ((7.2, 1.7, 2.2), (0, 2.1, -.8), 54), ((1.8, 1.4, 8.5), (0, 3.0, .6), 54), ((7.5, 6.4, 18.2), (0, 7.5, 16.8), 34), ((-7.2, 6.0, 15.0), (0, 7.5, 16.8), 34), ((5.4, 7.6, 7.2), (0, 2.4, -.6), 46), ((3.4, 2.9, 4.2), (1.1, 2.3, 1.0), 44)]
Y1, Y2, Y3 = pm(0xf7cb1c, 1.45), pm(0xecbc1a, 1.35), pm(0xfadb58, 1.6); YR = pm(0xb4702a, 1.7); YM = pm(0xd6a02c, 1.9); YF = pm(0xa88438, 1.8) # paint, a second batch, bleached, rust runs, their fading ends, splashed foot
YC = pm(0xf2c21a, 1.75); BLK = pm(0x343335, 1.3); LAC = mat(0x1b1c1e, .50, .40, 0, .9); INK = mat(0x17181a, .55, .1, 0, .7); GRS = mat(0x15110d, .22, .25, 0, .5); TRK = tex('rustmetal', 0x8a8078, 1.1); STEEL2 = mat(0x7d7b78, .36, .85, 0, .9); CAST = pm(0x5a5e60, 1.6); ROPE = mat(0x4b463f, .55, .6, 0, .8); INSIDE = mat(0x141414, .95, 0, 0, .3); RED = pm(0xb03a24, 1.6); RST = tex('rustmetal', 0xb89a86, .9)

class Pile:
    """Collects single faces by material and adds them in one go."""
    def __init__(s, m): s.m, s.q = m, {}
    def quad(s, P, mt): s.q.setdefault(s.m.slot(mt), []).append(P)
    def box(s, c, x, y, z, mt, skip=()):
        """Box from its centre and three half axes; skip = faces to leave out, e.g. '-y'."""
        c, x, y, z = map(Vector, (c, x, y, z))
        for n, a, b, d in (('+x', x, y, z), ('-x', -x, z, y), ('+y', y, z, x), ('-y', -y, x, z), ('+z', z, x, y), ('-z', -z, y, x)):
            if n not in skip: s.quad([c + a - b - d, c + a + b - d, c + a + b + d, c + a - b + d], mt)
    def done(s):
        for i, L in s.q.items():
            bm = bmesh.new(); [bm.faces.new([bm.verts.new(p) for p in P]) for P in L]; s.m.add(bm, s.m.mats[i])
def disc(m, prof, mt, p, seg, axis='y', r=(0, 0, 0)): Model.lathe(m, prof, mt, p, r, seg if not m.lod else min(seg, 14), axis) # as round as asked for: Lite.lathe takes corners off small ones
def strut(m, a, b, r, mt, seg=6): m.tube([a, b], r, mt, seg=seg, cap=False)
def sheave(m, p, r, w=.07, mt=CAST, seg=20): m.lathe([(.05, -w * .4), (r * .74, -w * .28), (r, -w * .5), (r * .86, 0), (r, w * .5), (r * .74, w * .28), (.05, w * .4)] if not m.lod else [(.05, -w * .4), (r, -w * .5), (r, w * .5), (.05, w * .4)], mt, p, seg=seg, axis='x')
def blot(P, x, y, w, h, z, R, lim, mt=None):
    """Ragged patch of bare rust, cut off at lim = (half width, half height) of its panel."""
    x, y = clamp(x, -lim[0] + .01, lim[0] - .01), clamp(y, -lim[1] + .01, lim[1] - .01)
    n = 9; q = [(clamp(x + w / 2 * math.cos(t) * k, -lim[0], lim[0]), clamp(y + h / 2 * math.sin(t) * k, -lim[1], lim[1]), z) for i in range(n) for t, k in [(i / n * TAU + R.uniform(-.22, .22), R.uniform(.55, 1.1))]]; [P.quad([(x, y, z), q[i], q[(i + 1) % n]], mt or RST) for i in range(n)]
def runs(P, x0, x1, y1, h, z, R, n):
    """Rust that ran down from an edge at height y1."""
    for _ in range(n):
        x, w, l = R.uniform(x0, x1), R.uniform(.010, .028), h * R.uniform(.25, .9); a, b, c, d = y1, y1 - l * .45, y1 - l * .75, y1 - l; k = R.uniform(-.006, .006)
        P.quad([(x - w * .8, b, z), (x + w * .8, b, z), (x + w, a, z), (x - w, a, z)], YR); P.quad([(x - w * .5 + k, c, z), (x + w * .5 + k, c, z), (x + w * .8, b, z), (x - w * .8, b, z)], YM); P.quad([(x + k, d, z), (x + w * .5 + k, c, z), (x - w * .5 + k, c, z)], YM)
def panel(m, w, h, seed, base=Y1, foot=YF, z=0., n=4, rust=2):
    """Sheet facing +z round the origin: bleached along the top, splashed along the foot, rust runs and bare patches."""
    P = Pile(m); R = random.Random(seed); q = lambda x0, x1, y0, y1, mt: P.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mt); X, Y0 = w / 2, -h / 2
    q(-X, X, Y0, Y0 + h * .10, foot); q(-X, X, Y0 + h * .10, -Y0, base)
    if not m.lod:
        runs(P, -X + .04, X - .04, -Y0, h, z + .003, R, n)
        for _ in range(rust): s = R.choice((-1, 1)); blot(P, s * (X - R.uniform(.02, .12)), Y0 + R.uniform(.04, .12), R.uniform(.10, .26), R.uniform(.08, .22), z + .004, R, (X, -Y0))
    P.done()

# ---- undercarriage ----------------------------------------------------------------------------------------
TZ, TY, TR = 2.14, .475, .43 # sprocket and idler: distance from the middle, height, radius of the chain
def chain(n, sag=.045):
    """Points round the track: (point in z-y, outward normal), starts under the sprocket."""
    L = 2 * TZ; C = math.pi * TR; T = 2 * L + 2 * C; o = []
    for i in range(n):
        s = i / n * T
        if s < L: o.append(((-TZ + s, TY - TR), (0, -1)))
        elif s < L + C: a = -math.pi / 2 + (s - L) / TR; o.append(((TZ + math.cos(a) * TR, TY + math.sin(a) * TR), (math.cos(a), math.sin(a))))
        elif s < 2 * L + C: t = (s - L - C) / L; o.append(((TZ - t * L, TY + TR - sag * abs(math.sin(t * math.pi * 4)) ** .8), (0, 1)))
        else: a = math.pi / 2 + (s - 2 * L - C) / TR; o.append(((-TZ + math.cos(a) * TR, TY + math.sin(a) * TR), (math.cos(a), math.sin(a))))
    return o
def track(m, s):
    X = 1.375 * s; hi = not m.lod; P = Pile(m); K = chain(58 if hi else 18); V = lambda q, x=0.: Vector((X + x, q[1], q[0]))
    if hi: # shoes: plate, grouser, a gap to the next one
        for i, (p, n) in enumerate(K):
            q = K[(i + 1) % len(K)][0]; t = (Vector((0, q[1] - p[1], q[0] - p[0]))).normalized(); N = Vector((0, n[1], n[0])); c = V(p) + t * .09
            P.box(c + N * .016, (-.305, 0, 0), N * .016, t * .088, TRK); P.box(c + N * .052 + t * .058, (-.300, 0, 0), N * .022, t * .012, STEEL2 if i % 3 == 0 else TRK, ('-y',))
        J = K
    else: J = K;
    for i in range(len(J)): # chain links inside (light build: the whole belt)
        (p, n), (q, k) = J[i], J[(i + 1) % len(J)]; N, M = Vector((0, n[1], n[0])), Vector((0, k[1], k[0])); w, a, b, mt = (.13, -.002, -.060, GRS) if hi else (.305, .045, -.03, TRK); A, B = V(p), V(q); W = Vector((w, 0, 0)); o = [A + W + N * a, A - W + N * a, A - W + N * b, A + W + N * b]; u = [B + W + M * a, B - W + M * a, B - W + M * b, B + W + M * b]
        for j in range(4):
            if hi and j == 0: continue
            P.quad([o[j], o[(j + 1) % 4], u[(j + 1) % 4], u[j]][::-1], mt)
    P.done()
    # frame, rollers, wheels
    m.plate([(-1.62, .30), (1.55, .30), (1.86, .42), (1.86, .55), (1.50, .70), (-1.45, .70), (-1.80, .58), (-1.80, .40)], .30, Y2, (X, 0, 0), (0, -math.pi / 2, 0), b=.015)
    for i in range(9 if hi else 5): z = lerp(-1.62, 1.62, i / (8 if hi else 4)); disc(m, [(.05, -.20), (.135, -.19), (.135, .19), (.05, .20)] if hi else [(.05, -.19), (.13, -.19), (.13, .19), (.05, .19)], CAST, (X, .185, z), 22 if hi else 12, 'x'); hi and m.cyl(.045, .46, GRS, (X, .185, z), axis='x', seg=6, b=0)
    for z in (-1.0, 0, 1.0): m.cyl(.085, .34, CAST, (X, .805, z), axis='x', seg=16 if hi else 10, b=0); hi and bx(m, .10, .16, .08, Y2, (X, .74, z), b=0)
    m.lathe([(.06, -.16), (.34, -.13), (.40, -.13), (.40, -.07), (.33, -.05), (.33, .05), (.40, .07), (.40, .13), (.34, .13), (.06, .16)] if hi else [(.06, -.15), (.39, -.13), (.39, .13), (.06, .15)], CAST, (X, TY, TZ), seg=22, axis='x'); m.lathe([(.06, -.17), (.20, -.15), (.33, -.09), (.36, -.06), (.36, .06), (.33, .09), (.20, .15), (.06, .17)] if hi else [(.06, -.16), (.37, -.07), (.37, .07), (.06, .16)], CAST, (X, TY, -TZ), seg=22, axis='x')
    for z in (TZ, -TZ): m.cyl(.09, .50, Y2 if z > 0 else GRS, (X, TY, z), axis='x', seg=12, b=0); disc(m, [(.125, .20), (.125, .235), (.10, .258), (0, .262)], YM, (X, TY, z), 28 if hi else 12, 'x', (0, 0 if s > 0 else math.pi, 0))
    if hi:
        for i in range(12):
            with m.at((X, TY, -TZ), ((i + .5) / 12 * TAU, 0, 0)): m.box(.11, .085, .085, CAST, (0, .385, 0), b=0)
        for z in (-.55, .55): bx(m, .05, .12, .50, Y2, (X + s * .172, .50, z), b=.01); boltrow(m, (X + s * .20, .50, z - .18), (X + s * .20, .50, z + .18), 3, .018, GALV, 'x')
        m.cyl(.05, .60, STEEL2, (X, .50, 1.55), axis='z', seg=8, b=0) # tensioner
def carbody(m):
    bx(m, 1.95, .40, 2.15, Y2, (0, .84, 0), b=.03); [bx(m, 2.55, .30, .46, Y2, (0, .69, z), b=.025) for z in (-.92, .92)]; bx(m, 1.2, .10, 1.3, GRS, (0, .60, 0), b=0)
    m.lathe([(.80, 1.04), (.99, 1.04), (.99, 1.12), (1.05, 1.12), (1.05, 1.19), (.80, 1.19)], GRS, seg=36); m.cyl(.90, .16, CAST, (0, 1.12, 0), seg=30, b=0)
    if m.lod: return
    P = Pile(m)
    for i in range(48): a = i / 48 * TAU; d = Vector((math.cos(a), 0, math.sin(a))); P.box(d * 1.065 + Vector((0, 1.155, 0)), Vector((d.z, 0, -d.x)) * .030, (0, .030, 0), d * .022, GRS, ('-z',))
    P.done(); m.tube([(-.5, .55, 1.12), (-.75, .52, 1.2), (-1.05, .5, 1.05)], .03, RUBBER, seg=6); [m.tor(.075, .022, RED, (s * .55, .66, 1.19), axis='x', seg=14, seg2=6) for s in (-1, 1)]

# ---- superstructure ----------------------------------------------------------------------------------------
HX, HB, HF, DY, EY = 1.46, -3.36, .46, 1.42, 3.32 # house: half width, back, front, deck, eaves
def side_doors(m, s):
    """One flank: four leaves between posts, louvres, one plain leaf with the fleet number, name on the strip above."""
    N = 4; w = .885; P = Pile(m); z0 = HB + .07; pitch = (HF - .02 - z0) / N if s < 0 else (.40 - z0) / N; y0, y1 = 1.50, 3.03
    with m.at((s * HX, 0, 0), (0, s * math.pi / 2, 0)): # local x runs along the flank, z outwards
        loc = lambda z: -s * z; ends = (HB, HF if s < 0 else .42); a, b = sorted(loc(z) for z in ends)
        strip = lambda x0, x1, h0, h1, mt, z=0.: P.quad([(x0, h0, z), (x1, h0, z), (x1, h1, z), (x0, h1, z)], mt); strip(a, b, y1, EY, Y1); strip(a, b, DY, y0, YF); s > 0 and strip(a, b, y0, y1, INSIDE, -.05); e = loc(z0); strip(*sorted((loc(HB), e)), y0, y1, Y2); strip(*sorted((loc(z0 + N * pitch), b if s < 0 else a)), y0, y1, Y2)
        for i in range(N):
            x = loc(z0 + (i + .5) * pitch); gap = (pitch - w) / 2; [strip(*sorted((x + k * (w / 2 + gap), x + k * w / 2)), y0, y1, Y2) for k in (-1, 1)]; hy = (y0 + y1) / 2; h = y1 - y0 - .03; is24 = i == (2 if s > 0 else 1); ajar = s < 0 and i == 2
            if s < 0 and not ajar: strip(x - w / 2, x + w / 2, y0, y1, INSIDE, -.05)
            with m.at((x + (w / 2 if ajar else 0), hy, .004), (0, -1.95 if ajar else 0, 0)), m.at((-w / 2 if ajar else 0, 0, 0)):
                bx(m, w - .02, h, .030, Y1, (0, 0, .015), b=0)
                with m.at((0, 0, .0312)): panel(m, w - .02, h, i * 7 + (3 if s > 0 else 11))
                if not is24:
                    for yc in ((-.36, .36) if i % 2 else (.36,)): slats(m, .62, .56, (0, yc, .033))
                if not m.lod: k = (w / 2 - .075) * (1 if i % 2 else -1); m.box(.055, .13, .008, CAST, (k, -.50, .036), b=0); m.box(.024, .17, .022, STEEL2, (k, -.53, .056), b=0); [m.cyl(.018, .16, STEEL2, ((w / 2 - .005) * (-1 if i % 2 else 1), y, .035), seg=6, b=0) for y in (-.5, .5)]
                if is24: letters(m, '24', .86, INK, lambda x_, y_: (Vector((x_, y_ - .02, .036)), Vector((0, 0, 1))), STENCIL, .07, 9)
        letters(m, 'IRON MIRAGE', .245, INK, lambda x_, y_: (Vector((x_ + (a + b) / 2, y_ + 3.175, .006)), Vector((0, 0, 1))), STENCIL, .07, 9) if not m.lod else None
        P.done(); bar(m, (a, EY + .01, .02), (b, EY + .01, .02), .07, .05, Y3); bar(m, (a, DY + .04, .012), (b, DY + .04, .012), .03, .08, YF)
def slats(m, w, h, p):
    """Pressed louvres: slanted lips over a dark field."""
    P = Pile(m); x, y, z = p; n = 9; f = lambda y0, z0, y1, z1, mt: P.quad([(x - w / 2, y0, z0), (x + w / 2, y0, z0), (x + w / 2, y1, z1), (x - w / 2, y1, z1)], mt)
    if m.lod: [f(y - h / 2 + h * i / 5, z, y - h / 2 + h * (i + .45) / 5, z, SLOT) or f(y - h / 2 + h * (i + .45) / 5, z + .004, y - h / 2 + h * (i + 1) / 5, z + .004, Y2) for i in range(5)]; return P.done()
    f(y - h / 2, z, y + h / 2, z, INSIDE)
    for i in range(n): b = y - h / 2 + h * i / n; q = h / n; f(b + q * .22, z + .030, b + q, z + .003, YR if i in (0, 5) else Y2); f(b + q * .14, z + .024, b + q * .22, z + .030, YF)
    P.done()
def house(m):
    hi = not m.lod; bx(m, 2.96, .24, 5.35, CAST, (0, 1.30, -.70), b=.03); [bx(m, .10, .26, 5.6, YM, (s * 1.46, 1.30, -.60), b=.02) for s in (-1, 1)]
    for s in (-1, 1): side_doors(m, s)
    # roof: cambered sheet with seams, bleached
    n = 8 if hi else 4; R = [HB - .04, -2.4, -1.45, -.5, HF + .05]; prof = lambda x: 3.36 + .20 * (1 - (abs(x) / 1.56) ** 2.6)
    P = Pile(m)
    for j in range(4):
        for i in range(n): x0, x1 = lerp(-1.54, 1.54, i / n), lerp(-1.54, 1.54, (i + 1) / n); P.quad([(x0, prof(x0), R[j]), (x0, prof(x0), R[j + 1]), (x1, prof(x1), R[j + 1]), (x1, prof(x1), R[j])], (Y3, Y3, Y1, Y3)[(i * 3 + j * 5) % 4])
    for z, f in ((R[0], -1), (R[4], 1)):
        for i in range(n): x0, x1 = lerp(-1.54, 1.54, i / n), lerp(-1.54, 1.54, (i + 1) / n); q = [(x0, 3.28, z), (x1, 3.28, z), (x1, prof(x1), z), (x0, prof(x0), z)]; P.quad(q if f > 0 else q[::-1], Y2)
    for s in (-1, 1): q = [(s * 1.54, 3.28, R[0]), (s * 1.54, 3.28, R[4]), (s * 1.54, prof(1.54), R[4]), (s * 1.54, prof(1.54), R[0])]; P.quad(q[::-1] if s > 0 else q, Y2)
    P.quad([(-1.54, 3.29, R[0]), (1.54, 3.29, R[0]), (1.54, 3.29, R[4]), (-1.54, 3.29, R[4])], INSIDE) # soffit
    P.quad([(HX, DY, HB), (-HX, DY, HB), (-HX, EY, HB), (HX, EY, HB)], Y2); P.quad([(-HX, DY, HB + .02), (HX, DY, HB + .02), (HX, EY, HB + .02), (-HX, EY, HB + .02)], INSIDE) # back wall above the counterweight
    # bay behind the open leaf and the winch opening
    B0, B1 = -3.3, -.45; P.quad([(.9, DY, B0), (.9, DY, HF - .03), (.9, EY, HF - .03), (.9, EY, B0)], INSIDE); P.quad([(-HX, DY + .01, B0), (-HX, DY + .01, HF), (.9, DY + .01, HF), (.9, DY + .01, B0)], INSIDE); P.quad([(-HX, DY, B1), (.9, DY, B1), (.9, EY, B1), (-HX, EY, B1)], INSIDE); P.quad([(.9, DY, B1 - .02), (-HX, DY, B1 - .02), (-HX, EY, B1 - .02), (.9, EY, B1 - .02)], INSIDE); P.done()
    if hi:
        for z in R[1:4]: m.tube([(x, prof(x) + .004, z) for x in np.linspace(-1.54, 1.54, 7)], .016, Y2, seg=4, straight=True, cap=False)
        with m.at((-.55, 0, -1.55)): # diesel
            bx(m, .52, .62, 1.05, mat(0x5b6a5c, .5, .3, 0, 1), (0, 1.95, 0), b=.03); bx(m, .34, .16, .98, mat(0x6d7b6c, .45, .3, 0, 1), (0, 2.34, 0), b=.02); m.tube([(-.30, 2.22, -.45), (-.36, 2.24, .0), (-.30, 2.5, .42)], .055, RUSTY, seg=8, per=3); [m.cyl(.045, .10, STEEL2, (-.30, 2.08, z), axis='x', seg=8, b=0) for z in (-.35, -.12, .12, .35)]; m.cyl(.16, .05, GRS, (0, 1.85, .56), axis='z', seg=14, b=0)
    # front bulkhead: frame round the winch
    with m.at((0, 0, HF)):
        for x0, x1, y0, y1 in ((-HX, -1.24, DY, EY), (.60, .74, DY, EY), (-1.24, .60, 2.92, EY)): bx(m, x1 - x0, y1 - y0, .05, Y2, ((x0 + x1) / 2, (y0 + y1) / 2, 0), b=0)
    for x in (-.80, .10): # hoist drums
        w = .72; c = 11; coil = [(.40, -w / 2 - .03), (.40, -w / 2), (.255, -w / 2)] + [(.255 + (.022 if k % 2 else 0), -w / 2 + (k + .5) * w / (2 * c)) for k in range(2 * c)] + [(.255, w / 2), (.40, w / 2), (.40, w / 2 + .03)]
        m.lathe([(.08, -w / 2 - .03)] + (coil if hi else [(.40, -w / 2 - .03), (.40, -w / 2), (.27, -w / 2), (.27, w / 2), (.40, w / 2), (.40, w / 2 + .03)]) + [(.08, w / 2 + .03)], ROPE, (x, 2.02, .02), seg=28 if hi else 18, axis='x')
    m.cyl(.06, 2.0, GRS, (-.35, 2.02, .02), axis='x', seg=10, b=0); [bx(m, .05, .95, .5, Y2, (x, 1.88, .02), b=0) for x in (-1.24, -.35, .56)]
    # stack with a flap, roof ventilator, rail
    m.lathe([(.075, 3.40), (.075, 3.95), (.115, 3.96), (.115, 4.42), (.075, 4.43), (.070, 4.62)], RUSTY, (-.98, 0, -1.55), seg=20 if hi else 12); m.cyl(.071, .01, INSIDE, (-.98, 4.60, -1.55), seg=20 if hi else 12, b=0); m.cyl(.095, .014, RUSTY, (-.98, 4.69, -1.62), (.7, 0, 0), seg=20 if hi else 10, b=0); disc(m, [(.16, 3.50), (.16, 3.66), (.26, 3.68), (.26, 3.72), (.10, 3.80), (0, 3.81)], Y3, (.45, 0, -1.9), 28)
    if hi: m.tube([(1.40, 3.42, -3.1), (1.40, 3.78, -3.1), (1.40, 3.78, -.35), (1.40, 3.42, -.35)], .018, Y3, seg=6, straight=True); [m.tube([(1.40, 3.42, z), (1.40, 3.78, z)], .015, Y3, seg=5, cap=False) for z in (-2.2, -1.2)]
    # running board, steps, tank and box on the open deck
    for s in (-1, 1): bx(m, .22, .035, 3.5, CAST, (s * 1.60, 1.40, -1.55), b=0); [bar(m, (s * 1.68, 1.39, z), (s * 1.46, 1.20, z), .03, .03, YM) for z in (-3.1, -1.6, -.1)] if hi else None
    if hi: bx(m, .25, .028, .38, CAST, (-1.634, 1.158, .75), b=0); [m.plate([(-1.505, 1.40), (-1.505, 1.144), (-1.759, 1.144), (-1.759, 1.196), (-1.60, 1.40)], .012, YM, (0, 0, .75 + d), b=0) for d in (-.196, .196)] # one stirrup step, clear of the tracks when the house turns
    e = [(.235, .385), (.227, .418), (.195, .448), (.12, .468), (0, .475)] if hi else [(.235, .40), (.20, .45), (0, .47)]; disc(m, [(r, -z) for r, z in e[::-1]] + e, RED, (-1.13, 1.70, 1.28), 36, 'z')
    for z in (-.25, .25) if hi else (): disc(m, [(.236, -.022), (.243, -.018), (.243, .018), (.236, .022)], STEEL2, (-1.13, 1.70, 1.28 + z), 36, 'z'); m.box(.30, .10, .07, CAST, (-1.13, 1.469, 1.28 + z), b=0)
    disc(m, [(.034, -.03), (.034, .012), (.052, .014), (.052, .034), (.044, .042), (0, .044)], STEEL2, (-1.13, 1.945, 1.40), 20); bx(m, 2.9, .05, .10, YM, (0, 1.42, 1.94), b=0)
def ballast(m):
    """Cast counterweight: rounded plan, number and warning stripes at the back."""
    O = [(-1.52, -3.37), (-1.52, -4.16), (-1.30, -4.53), (-.92, -4.73), (.92, -4.73), (1.30, -4.53), (1.52, -4.16), (1.52, -3.37)]; y0, y1 = 1.22, 2.78
    m.plate(O, y1 - y0, YC, (0, (y0 + y1) / 2, 0), (math.pi / 2, 0, 0), b=.045); P = Pile(m); e = .006; a, b = 1.34, 1.72; W = [Vector((x, 0, z)) for x, z in O[2:6]]; L = [0]
    for p, q in zip(W, W[1:]): L.append(L[-1] + (q - p).length)
    for i in range(3): # slanted bars, cut off at the ends of each rear face
        d = (W[i + 1] - W[i]) / (L[i + 1] - L[i]); nrm = Vector((d.z, 0, -d.x)); o = lambda t, y: W[i] + d * (t - L[i]) + nrm * e + Vector((0, y, 0)); h = b - a; per = .46; t0, t1 = L[i] + (-.002 if i else .01), L[i + 1] - (-.002 if i < 2 else .01); P.quad([o(t1, a), o(t0, a), o(t0, b), o(t1, b)], Y3)
        for k in range(-3, int(L[-1] / per) + 2):
            q = [(k * per, a), (k * per + per / 2, a), (k * per + per / 2 + h, b), (k * per + h, b)]
            for lim, sg in ((t0, 1), (t1, -1)): # clip against both ends
                r = []
                for (u, v), (x, y) in zip(q, q[1:] + q[:1]):
                    iu, ix = (u - lim) * sg >= 0, (x - lim) * sg >= 0
                    if iu: r.append((u, v))
                    if iu != ix: t = (lim - u) / (x - u); r.append((lim, v + (y - v) * t))
                q = r
                if not q: break
            if len(q) > 2: P.quad([o(t, y) + nrm * .003 for t, y in q][::-1], INK)
    if not m.lod:
        for p, r, w, k in (((1.524, 2., -3.765), (0, math.pi / 2, 0), .70, 1), ((-1.524, 2., -3.765), (0, -math.pi / 2, 0), .70, 2), ((0, 2., -4.734), (0, math.pi, 0), 1.72, 3)):
            with m.at(p, r):
                S = Pile(m); Q = random.Random(k + 40); runs(S, -w / 2, w / 2, .735, 1.25, 0, Q, 3 + k); [blot(S, Q.uniform(-w / 2, w / 2), y + Q.uniform(-.05, .05), Q.uniform(.12, .34), Q.uniform(.07, .16), .002, Q, (.39 if k < 3 else .91, .73)) for y in ((-.70, -.70, -.68, .70) if k < 3 else (.70, .69, .71))]; S.done()
    P.done(); letters(m, '24', .80, INK, lambda x, y: (Vector((-x, y + 2.23, -4.742)), Vector((0, 0, -1))), STENCIL, .07, 9)
    if not m.lod: [m.tube([(s * .55, 2.77, -4.1 - d), (s * .55, 2.93, -4.1 - d), (s * .55, 2.93, -4.1 + d), (s * .55, 2.77, -4.1 + d)], .022, YM, seg=6, straight=True) for s in (-1, 1) for d in (.11,)]; sign(m, 'caution', .42, .21, (1.05, 2.98, HB - .012), (0, math.pi, 0), box=.004, lip=0, back=False)
def cab(m):
    """Glazed driver's cab on the left front corner."""
    X0, X1 = .76, 1.67; O = [(.44, 1.42), (1.92, 1.42), (2.03, 2.14), (1.87, 3.36), (.44, 3.42)]; hi = not m.lod; W = X1 - X0; cx = (X0 + X1) / 2; V = lambda x, q: Vector((x, q[1], q[0])); P = Pile(m); knee = 2.14; back = (.44, knee)
    bx(m, W + .06, .10, 1.62, CAST, (cx, 1.40, 1.20), b=0)
    P.quad([V(X0, O[1]), V(X1, O[1]), V(X1, O[2]), V(X0, O[2])], Y1) # below the front window
    for x, f in ((X1, 1), (X0, -1)): q = [V(x, O[1]), V(x, O[0]), V(x, back), V(x, O[2])]; P.quad(q if f > 0 else q[::-1], Y1)
    P.quad([V(X0, O[0]) + Vector((0, .06, 0)), V(X0, O[1]) + Vector((0, .06, 0)), V(X1, O[1]) + Vector((0, .06, 0)), V(X1, O[0]) + Vector((0, .06, 0))], INSIDE); P.quad([V(X0, O[0]), V(X1, O[0]), V(X1, O[4]), V(X0, O[4])], YM); P.quad([(X1, 1.42, .43), (1.40, 1.42, .43), (1.40, 3.42, .43), (X1, 3.42, .43)], Y2); i0, i1 = X0 + .02, X1 - .02; P.quad([(i0, 1.44, 1.90), (i0, 1.44, .45), (i0, 2.14, .45), (i0, 2.14, 2.0)], LINER); P.quad([(i1, 1.44, .45), (i1, 1.44, 1.90), (i1, 2.14, 2.0), (i1, 2.14, .45)], LINER); P.quad([(i1, 1.44, 1.90), (i0, 1.44, 1.90), (i0, 2.14, 2.0), (i1, 2.14, 2.0)], LINER); P.done()
    if hi:
        with m.at((X1 + .002, 1.78, 1.20), (0, math.pi / 2, 0)): panel(m, 1.40, .66, 5)
        with m.at((cx, 1.80, 1.978), (-.152, 0, 0)): panel(m, W - .04, .64, 9)
    pw = .05 # posts and rails
    for x in (X0, X1):
        for a, b in ((O[1], O[2]), (O[2], O[3]), (O[3], O[4]), (O[0], O[4]), (back, O[2])): bar(m, V(x, a), V(x, b), pw, pw * 1.2, Y2, (1, 0, 0))
    for q in (O[1], O[2], O[3], O[4]): bar(m, V(X0, q), V(X1, q), pw, pw * 1.2, Y2)
    dz = 1.22; bar(m, (X1, knee, dz), (X1, 3.38, dz), .05, .06, Y2, (1, 0, 0)); bar(m, (X1, 1.46, dz), (X1, knee, dz), .012, .03, INK, (1, 0, 0)); bar(m, (cx, 2.16, 2.028), (cx, 3.34, 1.874), .035, .04, Y2, (1, 0, 0))
    # panes: one front half is gone but for its shards
    f0 = lambda u, v: Vector((lerp(X0 + .03, X1 - .03, u), lerp(2.17, 3.33, v), lerp(2.024, 1.872, v)))
    quad(m, [f0(.52, 0), f0(1, 0), f0(1, 1), f0(.52, 1)], PANE)
    if hi: quad(m, [f0(0, 0), f0(.30, 0), f0(.12, .22), f0(0, .46)], PANE); quad(m, [f0(0, 1), f0(0, .72), f0(.10, .80), f0(.26, 1)], PANE); quad(m, [f0(.34, 0), f0(.48, 0), f0(.48, .30)], PANE)
    for z0, z1 in ((.48, dz - .03), (dz + .03, 1.93)): quad(m, [(X1, 2.17, z1), (X1, 2.17, z0), (X1, 3.38, z0), (X1, 3.35, min(z1, 1.87))], PANE)
    quad(m, [(X0, 2.17, .48), (X0, 2.17, 1.97), (X0, 3.35, 1.84), (X0, 3.38, .48)], PANE)
    # roof with a brow, lamps
    m.grid([[(x, y, z) for x in (X0 - .05, cx, X1 + .05)] for z, y in ((.40, 3.42), (.42, 3.49), (1.80, 3.46), (2.12, 3.40), (2.13, 3.36))], Y3, sub=0, flip=True); quad(m, [(X0 - .05, 3.36, 2.13), (X1 + .05, 3.36, 2.13), (X1 + .05, 3.41, .40), (X0 - .05, 3.41, .40)][::-1], INSIDE); [m.plate([(.40, 3.41), (2.13, 3.355), (2.12, 3.40), (1.80, 3.46), (.42, 3.49)], .006, Y2, (x, 0, 0), (0, -math.pi / 2, 0), b=0) for x in (X0 - .05, X1 + .05)]
    for x in (X0 + .15, X1 - .15):
        with m.at((x, 3.56, 1.98), (.25, 0, 0)): m.lathe([(.001, -.12), (.07, -.11), (.095, -.04), (.10, .0), (.085, .004), (.08, -.01), (.001, -.015)], INK if x < 1 else INK, seg=12, axis='z'); m.cyl(.08, .006, LENSD, (0, 0, -.002), axis='z', seg=12, b=0)
    if hi:
        S = mat(0x2a1c14, .7, 0, 0, .8); m.cushion(.46, .12, .46, S, (cx, 1.98, .92), k=.4, sub=1); m.cushion(.46, .56, .12, S, (cx, 2.30, .70), (-.14, 0, 0), k=.4, sub=1); bx(m, .24, .42, .24, CAST, (cx, 1.70, .92), b=0); bx(m, .60, .42, .20, CAST, (cx, 1.72, 1.60), b=.02)
        for i in range(4): x = cx - .21 + i * .14; m.tube([(x, 1.90, 1.60), (x, 2.24, 1.50 - .05 * (i % 2))], .010, STEEL2, seg=5); m.sph(.028, RED if i == 1 else INK, (x, 2.26, 1.50 - .05 * (i % 2)), seg=8)
        m.box(.05, .012, .02, STEEL2, (X1 + .035, 2.02, .62), b=0); m.tube([(X1 + .03, 2.05, .47), (X1 + .075, 2.10, .47), (X1 + .075, 2.75, .47), (X1 + .03, 2.80, .47)], .013, STEEL2, seg=6, straight=True); m.tube([f0(.76, .98) + Vector((0, .04, .03)), f0(.62, .35) + Vector((0, 0, .02))], .007, INK, seg=4)
LINER = mat(0x868b78, .75, .05, 0, 1.); LENSD = mat(0xcfd2c8, .12, .3, 0, .6)
def gantry(m):
    """A-frame over the house, sheaves on its top shaft, mast ropes to the bridle, pendants to the boom head."""
    hi = not m.lod; G = GAN
    for s in (-1, 1):
        for f in ((s * 1.06, 3.40, -.50), (s * 1.06, 3.40, -3.12)): bar(m, f, G + Vector((s * .62, 0, 0)), .10, .14, Y2, (0, 0, 1)); bx(m, .22, .16, .24, YM, (f[0], 3.44, f[2]), b=0)
    bar(m, (-.84, 4.56, -1.56), (.84, 4.56, -1.56), .07, .08, Y2); bar(m, (-.84, 4.56, -2.87), (.84, 4.56, -2.87), .07, .08, Y2); hi and [strut(m, (s * 1.0, 3.55, -3.09), (-s * .82, 4.54, -2.87), .022, YM, 5) for s in (-1, 1)]
    m.cyl(.055, 1.52, GRS, G, axis='x', seg=10, b=0); bx(m, 1.40, .05, .30, Y2, G + Vector((0, .30, .02)), b=0); [bx(m, .035, .52, .34, Y2, G + Vector((x, .08, .02)), b=0) for x in ((-.70, -.24, .24, .70) if hi else (-.70, .70))]
    T = PEN; d = (T - G).normalized(); B = G.lerp(T, .21); n = 8 if hi else 3
    for i in range(4 if hi else 2): x = lerp(-.42, .42, i / (3 if hi else 1)); sheave(m, G + Vector((x, 0, 0)), .20, .06, CAST, 16); sheave(m, B + Vector((x, 0, 0)), .15, .06, CAST, 14)
    side = d.cross(Vector((1, 0, 0))).normalized()
    for i in range(n): x = lerp(-.44, .44, i / (n - 1)); o = side * (.17 if i % 2 else -.17); m.tube([G + o + Vector((x, 0, 0)), B + o * .8 + Vector((x, 0, 0))], .013 if hi else .035, ROPE, seg=4, cap=False)
    bar(m, B - Vector((.62, 0, 0)), B + Vector((.62, 0, 0)), .07, .20, Y2, side); [bx(m, .03, .34, .30, YM, B + Vector((x, 0, 0)), b=0) for x in (-.56, .56)] if hi else None
    for s in (-1, 1): a, b = B + Vector((s * .58, 0, 0)) + d * .10, T + Vector((s * .27, 0, 0)); q = [a.lerp(b, t) - Vector((0, 1, 0)) * (.55 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9 if hi else 5)]; m.tube(q, .021 if hi else .030, ROPE, seg=5 if hi else 4, straight=True, cap=False); hi and [m.tube([q[k].lerp(q[k + 1], .5) - d * .12, q[k].lerp(q[k + 1], .5) + d * .12], .040, CAST, seg=6) for k in (2, 5)]

# ---- boom ---------------------------------------------------------------------------------------------------
def boom(m):
    hi = not m.lod; J = [.30, 4.6, 11.6, 18.6, 23.75]; c = lambda s, sx, sd: on(s, sd * hd(s), sx * hw(s))
    for sx in (-1, 1):
        for sd in (-1, 1): [strut(m, c(a, sx, sd), c(b, sx, sd), .056 if hi else .062, BLK, 7 if hi else 4) for a, b in zip(J, J[1:])]
    k = 1 if hi else 2; B = [*np.linspace(.9, 4.6, 4 // k + 1), *np.linspace(4.6, 18.6, 12 // k + 1)[1:], *np.linspace(18.6, 23.3, 6 // k + 1)[1:]]; r = .027 if hi else .040; g = 1; sg = 5 if hi else 3
    for a, b in zip(B, B[1:]):
        for s in (-1, 1): strut(m, c(a, s, -g * s), c(b, s, g * s), r, LAC, sg); strut(m, c(a, -g * s, s), c(b, g * s, s), r, LAC, sg)
        g = -g
    Q = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    for s in (.9, 4.6, 11.6, 18.6, 23.3) if hi else (.9, 4.6, 23.3): [strut(m, c(s, *Q[i]), c(s, *Q[(i + 1) % 4]), r * 1.1, LAC, sg) for i in range(4)]
    if hi:
        for s in (4.6, 11.6, 18.6): # pinned joints
            for sx, sd in Q: bar(m, c(s - .13, sx, sd), c(s + .13, sx, sd), .15, .15, BLK, UP); p = c(s, sx, sd); m.cyl(.032, .24, STEEL2, p, axis='x', seg=7, b=0)
    # foot: cheeks down to the pin, brackets on the deck
    for s in (-1, 1): x = s * .56; hull(m, [on(q, u, x + e) for q, u in ((-.10, -.10), (-.10, .10), (.95, hd(.9) + .06), (.95, -hd(.9) - .06)) for e in (-.022, .022)], BLK); [bx(m, .035, .52, .50, Y2, (x + e, 1.62, 1.32), b=0) for e in ((-.055, .055) if hi else (0,))]
    m.cyl(.065, 1.40, STEEL2, F0, axis='x', seg=10, b=0)
    # head: cheeks, hoist sheaves, pendant ears, red lamp
    for x in (-.27, .27): hull(m, [on(q, u, x + e) for q, u in ((23.2, -hd(23.2) - .05), (23.2, hd(23.2) + .05), (23.75, .30), (24.30, .16), (24.36, -.06), (24.18, -.17)) for e in (-.014, .014)], Y2); m.cyl(.05, .05, STEEL2, PEN + Vector((x, 0, 0)), axis='x', seg=8, b=0)
    m.cyl(.045, .66, STEEL2, TIP, axis='x', seg=10, b=0); [sheave(m, TIP + Vector((x, 0, 0)), RS, .075, CAST, 22) for x in ((-.15, .0, .15) if hi else (-.12, .12))]; [strut(m, on(q, u, -.27), on(q, u, .27), .02, LAC, 5) for q, u in ((24.32, .13), (24.12, -.16))] if hi else None
    m.tube([on(24.2, .15, .27), on(24.2, .15, .27) + Vector((0, .34, 0))], .013, STEEL2, seg=5); m.sph(.075, mat(0xff2a14, .2, 0, 6, 0), on(24.2, .15, .27) + Vector((0, .38, 0)), seg=10)
    # hoist rope from the drum over the back of the boom
    R = on(11.6, hd(11.6) + .15); sheave(m, R + Vector((-.15, 0, 0)), .13, .06, CAST, 14); hi and [bx(m, .02, .26, .20, BLK, R + Vector((-.15 + e, -.08, 0)), (math.pi / 2 - ANG, 0, 0), b=0) for e in (-.05, .05)]
    q = 0.; m.tube([Vector((-.15, 2.30, .02)), R + UP * .12 + Vector((-.15, 0, 0)), TIP + UP * RS * .97 + Vector((-.15, 0, 0))], .013 if hi else .024, ROPE, seg=4, straight=True, cap=False)
    if hi: m.tube([Vector((.15, 2.30, .02)), on(6, hd(6) + .06, .15), on(18, hd(18) + .06, .15), TIP + UP * RS * .97 + Vector((.15, 0, 0))], .013, ROPE, seg=4, straight=True, cap=False)
    # working lamp under the boom, fed by a cable clipped to a chord
    if hi: m.tube([c(s, 1, -1) + Vector((.07, 0, 0)) for s in (.6, 4.6, 11.6, 18.6, 23.4)], .014, RUBBER, seg=4, straight=True, cap=False)

# ---- load ---------------------------------------------------------------------------------------------------
BY0, BY1 = 6.02, 8.16
def load(m):
    hi = not m.lod; x0, z0 = 0., TIP.z; C = lambda y, x=0., z=0.: Vector((x0 + x, y, z0 + z)); by = 10.95
    for x in (-.15, .15):
        for s in (-1, 1): m.tube([C(TIP.y, x, s * RS * .93), C(by, x, s * .25)], .013 if hi else .024, ROPE, seg=4, cap=False)
    # hook block
    for x in (-.15, .15): sheave(m, C(by, x), .26, .07, CAST, 18)
    for x in ((-.24, 0, .24) if hi else (-.22, .22)): m.plate([(-.20, by - .52), (.20, by - .52), (.31, by - .05), (.24, by + .26), (-.24, by + .26), (-.31, by - .05)], .03, Y1 if x else INK, C(0, x), (0, -math.pi / 2, 0), b=0)
    if hi: [quad(m, [C(by + yy, .258 * s, zz * s) for zz, yy in ((.20 - k, -.45 + k * .0), (.20 - k - .10, -.45), (.20 - k - .04, -.30), (.20 - k + .06, -.30))][::1], INK) for s in (-1, 1) for k in (0, .2)]
    bx(m, .30, .16, .30, INK, C(by - .56), b=0); m.cyl(.055, .20, STEEL2, C(by - .72), seg=8, b=0); m.tube([C(by - .78), C(by - .88, 0, .02), C(by - 1.00, 0, .13), C(by - 1.15, 0, .10), C(by - 1.20, 0, -.03), C(by - 1.12, 0, -.14), C(by - 1.03, 0, -.16)], [.05, .05, .052, .055, .050, .036, .02], CAST, seg=8, per=3)
    # magnet on three chains
    my = BY1 - .05; m.tor(.13, .026, STEEL2, C(by - 1.26), (0, 0, math.pi / 2), seg=16, seg2=6)
    m.lathe([(.001, my), (.68, my), (.70, my + .02), (.90, my + .02), (.97, my - .02), (1.05, my), (1.05, my + .36), (.97, my + .43), (.50, my + .50), (.46, my + .62), (.001, my + .63)], CAST, C(0), seg=32); m.lathe([(1.055, my + .07), (1.055, my + .29)], RED, C(0), seg=32)
    for i in range(8 if hi else 0):
        with m.at(C(my + .455), (0, i / 8 * TAU, 0)): m.box(.045, .08, .48, CAST, (0, .01, .73), (.13, 0, 0), b=0); m.cyl(.03, .05, STEEL2, (.19, .0, .84), seg=6, b=0)
    for i in range(3):
        a = i / 3 * TAU + .5; e = C(my + .52, math.cos(a) * .76, math.sin(a) * .76); t = C(by - 1.36); d = e - t
        if hi:
            n = 10; u = d.normalized()
            for k in range(n): p = t + d * ((k + .5) / n); w = u.orthogonal().normalized(); w = w if k % 2 else u.cross(w); L = d.length / n * .62; m.tube([p - u * L - w * .022, p - u * L + w * .022, p + u * L + w * .022, p + u * L - w * .022], .0105, STEEL2, seg=4, closed=True, straight=True)
        else: strut(m, t, e, .03, STEEL2, 3)
        bx(m, .10, .14, .05, CAST, e - Vector((0, .05, 0)), (0, -a, 0), b=0)
    m.tube([on(23.9, .1, .33), Vector((.42, 17.2, z0 - .25)), Vector((.50, 13.2, z0 - .15)), Vector((.46, 11.0, z0 + .10)), Vector((.68, 9.45, z0 + .24)), Vector((.50, 8.98, z0 + .16)), Vector((.26, my + .64, z0 + .05))], .020 if hi else .026, RUBBER, seg=5 if hi else 3, per=4, cap=False)
    bale(m, C((BY0 + BY1) / 2), (2.75, BY1 - BY0, 2.25))
# pieces of the airliner's paint sheet: (weight, u range, v range) = wing metal, cream, red line, belly, second half of the hull, fin
SHEETS = [(12, (.05, .69), (.05, .21)), (4, (.12, .94), (.88, .96)), (3, (.12, .94), (.79, .82)), (4, (.12, .94), (.69, .74)), (2, (.06, .94), (.50, .58)), (2, (.06, .94), (.41, .44)), (3, (.06, .94), (.31, .36)), (1, (.80, .95), (.08, .20))]
TINT = [0xffffff, 0xdfe2e4, 0xb9bcbe, 0x9a9da0, 0x74777a, 0x8f9a72, 0x7f9fb8]
def paintuv(c, u, v, rot, cu, cv, k=.085):
    """Flat cut-out of the paint sheet: c middle, u v its directions, rot turn, (cu, cv) the place on the sheet, k sheet widths per metre."""
    a, b = math.cos(rot) * k, math.sin(rot) * k
    def f(p, n, _): d = Vector(p) - c; x, y = d.dot(u), d.dot(v); return clamp(cu + x * a - y * b, .004, .996), clamp(cv + x * b + y * a, .004, .996)
    return f
def slab(m, f, nu, nv, mt, t): m.grid([[f(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], mt, sub=0, thick=t)
def bale(m, c, size):
    """Aircraft skin pressed into a block: every scrap keeps its own piece of paint, steel straps hold it, larger parts stick out."""
    hi = not m.lod; R = random.Random(27); n = (26, 20, 21) if hi else (9, 7, 7); V = {}; H = Vector([s / 2 for s in size]); T = m.M @ Matrix.Translation(c) @ eul((.035, .42, -.045)); I = T.inverted(); old = m.M; ru = lambda k: Vector([R.uniform(-k, k) for _ in range(3)]); S = []
    for i in range(78):
        ax = R.choices((0, 1, 2), (4.8, 6.2, 5.9))[0]; q = Vector([R.uniform(-h, h) for h in H]); q[ax] = H[ax] * R.choice((-1, 1)); deep = R.random() < .09; w = R.choices(SHEETS, [k[0] for k in SHEETS])[0]
        S.append(dict(q=q, a=-.16 if deep else R.uniform(-.050, .050), t=ru(.24), e=ru(1).normalized(), k=R.uniform(0, 5), f=ru(1).normalized() * R.uniform(9, 17), ph=R.uniform(0, 6), am=R.uniform(.005, .035), c=4 if deep else R.choices((0, 1, 2, 3, 5, 6), (8, 6, 4, 1.5, .7, .7))[0], rot=R.choice((0, math.pi / 2, math.pi)) + R.uniform(-.5, .5), u=R.uniform(*w[1]), v=R.uniform(*w[2])))
    def near(p): return min(S, key=lambda s: (lambda d: d.length_squared + s['k'] * d.dot(s['e']) ** 2)(p - s['q']))
    jit = random.Random(5)
    def vert(i, j, k):
        if (i, j, k) not in V:
            q = Vector([2 * a / b - 1 + (jit.uniform(-.62, .62) / b if 0 < a < b else 0) for a, b in zip((i, j, k), n)]); r = max(0, q.length_squared - 1.75); p = Vector([a * h for a, h in zip(q, H)]) * (1 - .045 * r); g = Vector([math.copysign(abs(a) ** 9, a) for a in q]).normalized(); s = near(p); d = s['a'] + s['t'].dot(p - s['q']) + s['am'] * abs(math.sin(s['f'].dot(p) + s['ph'])) * 2; top = smooth(.78, 1, q.y); lid = top * (1 - smooth(1.05, 1.25, math.hypot(p.x, p.z))); V[i, j, k] = bm.verts.new(p + g * (clamp(d, -.19, .12) * (1 - .92 * lid) * (1 - .55 * top) - .06 * lid - .11 * top * smooth(1.0, 1.5, math.hypot(p.x, p.z))))
        return V[i, j, k]
    bm = bmesh.new(); F = lambda ax, sg: (Vector((0, 0, -sg)), Vector((0, 1, 0))) if ax == 0 else (Vector((1, 0, 0)), Vector((0, 0, -sg))) if ax == 1 else (Vector((sg, 0, 0)), Vector((0, 1, 0)))
    def uv(p, nn, k):
        p, k = I @ Vector(p), I @ Vector(k); q = [k[i] / H[i] for i in range(3)]; ax = max(range(3), key=lambda i: abs(q[i])); u, v = F(ax, 1 if q[ax] > 0 else -1); s = near(k); return paintuv(s['q'], u, v, s['rot'], s['u'], s['v'])(p, 0, 0)
    MT = [mat(t, 1.05, 1 if i != 4 else .3, 0, .8, 'skin:liner', uv=uv) for i, t in enumerate(TINT)]
    for ax in range(3):
        a, b = [(1, 2), (2, 0), (0, 1)][ax]
        for side in (0, n[ax]):
            for i in range(n[a]):
                for j in range(n[b]):
                    f = []
                    for u, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): t = [0, 0, 0]; t[ax] = side; t[a] = u; t[b] = w; f.append(vert(*t))
                    fc = bm.faces.new(f if side else f[::-1]); fc.material_index = m.slot(MT[near(fc.calc_center_median())['c']])
    bm.normal_update(); t = bm.copy(); bmesh.ops.triangulate(t, faces=t.faces[:]); bvh = BVHTree.FromBMesh(t); t.free(); m.M = T; hit = lambda e, d: bvh.ray_cast(Vector(e) + Vector(d) * 5, -Vector(d))[:2]
    ST = mat(0x4a4038, .45, .75, 0, .9)
    for ax, o in ((0, -.72), (0, .02), (0, .74), (2, -.30)) if hi else ((0, -.72), (0, .74), (2, -.30)): # straps are taut: hull of the cut, bridging the hollows
        A, B, W = (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((.036, 0, 0))) if ax == 0 else (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, .036))); O = W.normalized() * o; q = []
        for off in (-1, 0, 1):
            for i in range(60 if hi else 24): d = A * math.cos(i / (60 if hi else 24) * TAU) + B * math.sin(i / (60 if hi else 24) * TAU); p = hit(O + W * off, d)[0]; p and q.append((p.dot(A), p.dot(B)))
        q = sorted(set(q)); h = []
        for L in (q, q[::-1]):
            g = []
            for p in L:
                while len(g) > 1 and (g[-1][0] - g[-2][0]) * (p[1] - g[-2][1]) - (g[-1][1] - g[-2][1]) * (p[0] - g[-2][0]) <= 0: g.pop()
                g.append(p)
            h += g[:-1]
        P = Pile(m); out = [O + A * x * 1.006 + B * y * 1.006 for x, y in h]; inn = [O + A * x * .996 + B * y * .996 for x, y in h]
        for i in range(len(out)): p, q_, r, s_ = out[i], out[(i + 1) % len(out)], inn[i], inn[(i + 1) % len(out)]; P.quad([p - W, q_ - W, q_ + W, p + W], ST); hi and [P.quad([r - W, s_ - W, s_ + W, r + W][::-1], ST), P.quad([p + W, q_ + W, s_ + W, r + W], ST), P.quad([p - W, q_ - W, s_ - W, r - W][::-1], ST)]
        P.done(); i = max(range(len(out)), key=lambda i: (out[(i + 1) % len(out)] - out[i]).length * (1 if abs(out[i].y) < .7 else .2)); p, q_ = out[i], out[(i + 1) % len(out)]; hi and bar(m, p.lerp(q_, .42), p.lerp(q_, .60), .10, .030, STEEL2, W)
    # a piece of hull with its windows, pressed flat across the +x face
    d = Vector((1, 0, 0)); rot = .30; U, W = Vector((0, math.sin(rot), -math.cos(rot))), Vector((0, math.cos(rot), math.sin(rot))); mid = Vector((0, .16, -.05))
    def lay(x, y, off=.035): e = mid + U * x + W * y; q = max([k.x for k in (hit(e + U * a + W * b, d)[0] for a, b in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2), (.13, .13), (-.13, .13), (.13, -.13), (-.13, -.13))) if k] or [H.x * .8]); return Vector((lerp(H.x + .06, q, .45) + off + .03 * math.sin(x * 5 + y * 3 + 1), e.y, e.z))
    jag = lambda t, k: .06 * math.sin(t * 19 + k) + .05 * math.sin(t * 41 + k * 3)
    skin = lambda u, v, off=0.: lay((u - .5) * (1.86 + jag(v, 1.)), (v - .5) * (1.16 + jag(u, 2.)), .035 + off); PM = mat(0xf4f4f0, 1.05, 1, 0, .8, 'skin:liner', uv=lambda p, n_, k: paintuv(mid, U, W, 0, .52, .822, .080)(I @ Vector(p), 0, 0))
    sheet(m, skin, 12 if hi else 4, 7 if hi else 3, PM, PRIMG, .012)
    for i in range(4): # windows: pressed frame, black hole
        x, y = -.60 + i * .40, .24
        for w, h, off, mt in ((.120, .172, .012, SCRAP), (.090, .140, .020, INSIDE)):
            k = 12 if hi else 6; q = [lay(x + w * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), y + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t)), .035 + off) for t in [j / k * TAU + .01 for j in range(k)]]; c0 = sum(q, Vector()) / k; g = Pile(m); [g.quad([c0, q[j], q[(j + 1) % k]], mt) for j in range(k)]; g.done()
    # the top of the fin with the sun, bent over, out of the -x side
    b0 = hit((0, .30, .42), (-1, 0, 0))[0]; so, ch, nn = Vector((-.80, .46, .38)).normalized(), Vector((.10, -.55, .83)), Vector(); ch = (ch - so * ch.dot(so)).normalized(); nn = so.cross(ch)
    fin = lambda u, v: b0 - so * .10 + so * (v * 1.12) + ch * ((u - .5) * (1.02 - .42 * v) - .30 * v) + nn * (.34 * v * v + .035 * math.sin(u * 8 + v * 5)); FM = mat(0xffffff, 1, 1, 0, .8, 'skin:liner', uv=lambda p, n_, k: (lambda q: SK.wing_uv('fin', clamp(.30 + .60 * q.dot(so) / 1.12), clamp(.52 + .55 * (q.dot(ch) + .30 * q.dot(so) / 1.12))))(I @ Vector(p) - b0)); slab(m, fin, 6 if hi else 3, 7 if hi else 3, FM, .055)
    # bent propeller blade low on the front, torn sheets, frames, wires
    p0 = hit((.62, -.62, 0), (0, 0, 1))[0]; bl = lambda u, v: p0 + Vector((.10 + .50 * v, -.42 * v * v, -.12 + .95 * v - .30 * v * v)) + Vector((.75, .55, -.30)).normalized() * ((u - .5) * (.13 + .15 * math.sin(clamp(v * 1.15 + .1) * math.pi))) ; slab(m, bl, 2, 9 if hi else 3, INK, .030); sheet(m, lambda u, v: bl(u, .86 + .14 * v) + Vector((0, .003, .003)), 2, 2 if hi else 1, YTIP, YTIP, .038)
    for i in range(20 if hi else 5):
        d = Vector((R.uniform(-1, 1), R.uniform(-.9, .55), R.uniform(-1, 1))).normalized(); p, nv = hit((0, 0, 0), d); u = nv.cross(ru(1)).normalized(); w = nv.cross(u); k = R.uniform(.24, .62); l = R.uniform(.14, .34); cur = R.uniform(-.7, .9); o = R.choices(SHEETS, [q[0] for q in SHEETS])[0]; cu, cv, ro = R.uniform(*o[1]), R.uniform(*o[2]), R.uniform(0, 6)
        q = lambda a, b, p=p, u=u, nv=nv, w=w, k=k, l=l, cur=cur: p - nv * .06 + u * ((a - .5) * k * (1 - .45 * b) + .05 * math.sin(a * 13) * b) + nv * (b * l * (1 + .3 * math.sin(a * 11 + k * 9))) + w * (cur * b * b * l + .04 * math.sin(a * 6 + b * 3)); sheet(m, q, 4 if hi else 1, 3 if hi else 2, mat(TINT[R.choice((0, 1, 1, 2))], 1.05, 1, 0, .8, 'skin:liner', uv=lambda a, b, c_, f=paintuv(p, u, w, ro, cu, cv): f(I @ Vector(a), 0, 0)), PRIMG, .005)
    if hi:
        for _ in range(11): d = Vector((R.uniform(-1, 1), -R.uniform(.6, 1.6), R.uniform(-1, 1))).normalized(); p = hit((0, 0, 0), d)[0]; l = R.uniform(.25, .7); m.tube([p + d * -.05, p + d * .08, p + d * .13 + Vector((R.uniform(-.1, .1), -l * .5, 0)), p + d * .11 + Vector((R.uniform(-.15, .15), -l, R.uniform(-.1, .1)))], .008, mat(R.choice((0x1c1c1e, 0x8c2a1a, 0x7d7a70)), .7), seg=4, per=3)
        p, nv = hit((-.75, -.55, 0), (0, 0, -1)) # a nose wheel went into the press as well
        with m.at(p + Vector((0, 0, .02)), tuple((Vector((-.35, .30, -1)).normalized()).to_track_quat('X', 'Y').to_euler())): m.lathe([(.12, -.10), (.20, -.11), (.255, -.07), (.27, 0), (.255, .07), (.20, .11), (.12, .10)], RUBBER, seg=18, axis='x'); m.lathe([(.001, .05), (.05, .06), (.115, .04), (.13, .10)][::-1], SCRAP, seg=14, axis='x')
    m.M = T; m.add(bm, MT[0], keepmat=True); m.M = old
SLOT = mat(0x6e5116, .8, 0, 0, 1.); SCRAP = mat(0xa9adae, .38, .85, 0, .9); YTIP = mat(0xe2a21c, .5, .1, 0, .9)
PRIMG = mat(0x6f7348, .7, .1, 0, 1.)
def make(lod):
    m = Lite('crane', None, lod); [track(m, s) for s in (-1, 1)]; carbody(m); house(m); ballast(m); cab(m); gantry(m); boom(m); load(m)
    for s in (-1, 1): colbox(m, .66, .95, 5.22, (s * 1.375, .475, 0))
    colbox(m, 2.1, .8, 2.3, (0, .75, 0)); colbox(m, 3.06, 2.26, 5.20, (0, 2.36, -2.12)); colbox(m, .98, 2.12, 1.66, (1.205, 2.42, 1.22)); colbox(m, 2.2, .75, 1.5, (-.37, 1.56, 1.20)); hull(m, [on(s, a * hd(s), b * hw(s)) for s in (0, 4.4) for a in (-1, 1) for b in (-1, 1)])
    return m.build(rays=24)
