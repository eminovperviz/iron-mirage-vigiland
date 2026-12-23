"""Outer wing of the same four-engined transport as silver_tail, one radial engine still in its nacelle. It stands on the main landing gear
(twin wheels), the tip lies on the ground at +x, so the upper side is a slope that ends at the torn root (-x) about 3.5 m up. Nose of the engine: +z."""
from silver_tail import *
SPAN = 14.; PHI = math.radians(13.2); W = Matrix.Translation((-6.82, 3.42, -.75)) @ Matrix.Rotation(-PHI, 4, 'Z')
VIEWS = [((9.5, 2.4, 11), (0, 1.5, .3), 52), ((-11, 2.2, 9), (-.8, 1.8, .6), 50), ((-9.5, 4.8, -9), (0, 1.5, -.3), 54), ((14, 3.4, -1.5), (0, 1.2, -.5), 48), ((-1.2, 1.9, 9.2), (-3.0, 2.0, 2.4), 46), ((-8.8, 1.5, 3.2), (-4.4, 1.9, .2), 58)]
w_le = keys((0, 1.72), (12.6, 1.12), (13.5, .98), (13.86, .62), (SPAN, .10)); w_te = keys((0, -3.16), (12.6, -2.02), (13.5, -1.84), (13.86, -1.50), (SPAN, -1.00)); w_th = keys((0, .78), (3.6, .70), (9, .46), (13, .27), (13.7, .17), (SPAN, .04))
def wing_at(s, h, z): return W @ Vector((s, h, z))
SN = 3.72; MN = W @ Matrix.Translation((SN, -.14, 0)) @ Matrix.Rotation(PHI - math.radians(4), 4, 'Z') # nacelle frame: almost upright, because the wing had dihedral
NS = Sec(keys((2.7, .75), (1.0, .74), (-.8, .60), (-2.0, .30), (-2.75, .05)), keys((2.7, .74), (1.4, .72), (.3, .58), (-.8, .38), (-1.8, .20), (-2.75, .06)), keys((2.7, 0), (-.8, -.04), (-2.75, 0)), keys((2.7, -.75), (1.0, -.78), (-.6, -.70), (-2.0, -.34), (-2.75, -.05)), 2.2, 2.2)
WELL = (1.55, -.62, .44) # wheel well: front, rear, half width
OIL = mat(0x33302b, .42, 1, 0, .25); SOOTY = mat(0x2b2928, .80, 1, 0, .25); GRIP = mat(0x101113, .95, 0, 0, .10); YEL = mat(0xe0a114, .5, 0, 0, .6); BLADE = mat(0x1c1f23, .50, .4, 0, .25); FIN_ = mat(0x8d8f8c, .55, .55, 0, .6); CASE = mat(0x7f8b91, .45, .5, 0, .6); PIPE = mat(0x6b4a34, .55, .8, 0, .8); STRUT = mat(0xa9adae, .42, .6, 0, .9)
STRIP = region([(-1, -.02), (8.7, -.10), (8.7, -1.12), (-1, -1.30)]); RIM = region([(-1, .04), (8.76, -.04), (8.76, -1.18), (-1, -1.36)]) # the walkway and its red edge, (span, z)
def tear_w(t): return .22 + .26 * n1(t * 2.6, 3.1, 1.) + .20 * n1(t * 9.5, 7.7, 2.) + (.55 if .30 < t < .46 else 0) + (.42 if -.62 < t < -.40 else 0) - (.30 if .62 < t < .80 else 0)
def wing(m):
    LINE_ = lambda s: 12.72 < s < 12.84
    def metal(at, seed):
        def f(u, v, i, j, seam):
            x = at.x(v); z = w_le(u) - x * (w_le(u) - w_te(u))
            if u < tear_w(v): return KILL
            if x < .062 and 5.2 < u < 12.6: return BOOT
            if v > 0 and STRIP(u, z) < 0: return GRIP
            if v > 0 and RIM(u, z) < 0: return REDS[1]
            if seam: return SEAM
            if u > 13.0 or LINE_(u): return REDS[(i + j) % 4]
            return METALS[(i * 5 + j * 3 + seed) * 17 % 23 % 7]
        return f
    RS = [1.25, 2.6, 4.9, 6.3, 7.7, 9.1, 10.5, 11.8]; EX = [5.2, 12.6, 12.72, 12.84, 13.0]
    for k, (x0, x1, a, b, rot) in enumerate(((0, .70, -.6, 13.05, 0), (.715, 1, -.3, 6.62, -.13), (.715, 1, 6.70, 13.02, .07), (0, 1, 13.0, SPAN, 0))):
        at0 = foil(w_le, w_te, w_th, wing_at, x0, x1, rot, cam=.012); at = lambda s, t, f=at0: f(s, t) + W.to_3x3() @ Vector((0, .0035 * n1(s * 1.7, t * 4 + 9, 5.), 0)); at.t, at.x = at0.t, at0.x; T = at0.t
        vs = sorted(q * T(x) for q in (1, -1) for x in ((.062, .30, .52) if k == 0 else (.062, .45, .72) if k == 3 else ())); us = [u for u in RS + (EX if k in (0, 3) else [12.72, 12.84]) if a < u < b]
        s = Skin(m, at, (a, b), (-1, 1), us, vs, lambda u: .5 if .9 < u < 13.4 else .20, .13 if k in (0, 3) else .28, wv=.005, lvs=[q * T(.062) for q in (1, -1)] if k in (0, 3) else (), lus=[u for u in (5.2, 12.72, 12.84, 13.0) if a < u < b], k=2)
        fl = lambda F: lambda u, v: F(u, w_le(u) - at0.x(v) * (w_le(u) - w_te(u))) if v > 0 else 1.
        if k < 2: s.cut(lambda u, v: u - tear_w(v)); s.cut(fl(STRIP)); s.cut(fl(RIM)) if not m.lod else None
        s.paint(metal(at0, k * 2)).done(flip=True, lining=ZINC if k == 0 else None, keep=lambda c: (W.inverted() @ c).x < 3.1)
        if k < 3: endface(m, lambda u, t: at0(max(u, .35), t), [u for u in s.U if u > .3], ZINC2 if k == 0 else METALS[4])
        s.rivets(lambda u, v: W.to_3x3() @ Vector((0, math.copysign(1, v), 0)), .13, lu=1, lv=2.0, skip=lambda u, v: u < tear_w(v) + .05 or at0.x(v) < .07 or abs(v) > .97 or v > 0 and RIM(u, w_le(u) - at0.x(v) * (w_le(u) - w_te(u))) < .03 or k == 3)
    if m.lod: return
    for u in (.9, 3.3, 6.0, 7.4, 10.2, 12.4): c = w_le(u) - w_te(u); p = foil(w_le, w_te, w_th, wing_at)(u, -(.71 ** (1 / 1.7))); m.box(.09, .10, .34, STRUT, tuple(p + W.to_3x3() @ Vector((0, -.02, -.02))), (0, 0, -PHI), b=.01, seg=1) # hinges
    A = foil(w_le, w_te, w_th, wing_at, cam=.012)
    for u, x in ((6.9, .24), (9.6, .26), (12.0, .28)): p = A(u, x ** (1 / 1.7)); m.cyl(.10, .012, METALS[4], tuple(p + Vector((0, .004, 0))), (0, 0, -PHI), seg=14, b=.003); m.box(.12, .012, .025, SEAM, tuple(p + Vector((0, .012, 0))), (0, 0, -PHI), b=0) # filler caps
def structure_w(m):
    """Broken root: two spars, ribs, stringers, fuel and control lines."""
    A = foil(w_le, w_te, w_th, wing_at, cam=.012); R = rng(21); q = lambda x: x ** (1 / 1.7); V = lambda s, h, z: W.to_3x3() @ Vector((s, h, z))
    for x, l in ((.17, -.55), (.60, -.30)):
        P = []
        for s in (2.6, .9, .1, l): k = .94 if s > .5 else .94 - .30 * (.5 - s); u, d = A(max(s, 0), q(x)), A(max(s, 0), -q(x)); c = (u + d) / 2 + V(min(s, 0), (-.10 if s < 0 else 0) * R.random(), 0); e = (u - d) / 2 * k; t = V(0, 0, .022); P.append([c + e + t * 3, c + e - t * 3, c + e * .9 - t, c - e * .9 - t, c - e - t * 3, c - e + t * 3, c - e * .9 + t, c + e * .9 + t] if not m.lod else [c + e + t * 2, c + e - t * 2, c - e - t * 2, c - e + t * 2])
        solid(m, P, ZINC2)
    for s in (.75, 1.5, 2.3) if not m.lod else (1.5,):
        X = [.03 + .65 * i / 9 for i in range(10)]; L = [A(s, q(x)) for x in X] + [A(s, -q(x)) for x in reversed(X)]; c = sum(L, Vector()) / len(L); L = [c + (p - c) * .965 for p in L]; solid(m, [L, [p + V(.022, 0, 0) for p in L]], ZINC)
        if not m.lod:
            for x in (.32, .47): p = (A(s, q(x)) + A(s, -q(x))) / 2; m.cyl(.13, .03, GAP, tuple(p + V(.011, 0, 0)), (0, 0, -PHI), axis='x', seg=14, b=0) # lightening holes
    if m.lod: return
    for i in range(13): x = R.uniform(.07, .66); u = R.choice((1, -1)); n = V(0, u, 0); l = R.uniform(.05, .75); a, b = A(2.4, u * q(x)) - n * .04, A(.4, u * q(x)) - n * .04; m.tube([a, b, b + V(-.4 - l, R.uniform(-.30, .05) * l * 1.6, R.uniform(-.1, .1))], .018, ZINC2, seg=4, per=2)
    for x, r, c in ((.30, .055, METALS[5]), (.44, .035, WIRES[1]), (.50, .022, METALS[4]), (.27, .018, WIRES[4])): p = lambda s: (A(max(s, 0), q(x)) + A(max(s, 0), -q(x))) / 2 + V(min(s, 0), 0, 0); m.tube([p(2.4), p(.6), p(-.1), p(-.45) + Vector((0, -.12 - r, 0))], r, c, seg=7, per=2)
    for i in range(6): x = R.uniform(.12, .62); p = (A(.6, q(x)) + A(.6, -q(x))) / 2; l = R.uniform(.5, 1.2); m.tube([p, p + V(-.6, .02, 0), p + V(-.85, -.05, 0) + Vector((0, -.25 * l, 0)), p + V(-.92, 0, R.uniform(-.1, .1)) + Vector((0, -l, 0))], R.choice((.009, .012, .018)), R.choice(WIRES + [BLACK]), seg=4, per=2)
CP = spline([(.790, 2.74), (.812, 3.02), (.820, 3.36), (.806, 3.70), (.778, 3.91), (.735, 4.05), (.690, 4.10), (.655, 4.06), (.642, 3.95), (.655, 3.78)], 2) # cowl: outside from the rear, round the lip, into the duct
def nacelle(m):
    def cowl_at(u, a): i = min(int(u), len(CP) - 2); f = u - i; r, z = lerp(CP[i][0], CP[i + 1][0], f), lerp(CP[i][1], CP[i + 1][1], f); return MN @ Vector((math.cos(a) * r, math.sin(a) * r, z))
    zu = lambda u: lerp(CP[min(int(u), len(CP) - 2)][1], CP[min(int(u), len(CP) - 2) + 1][1], u - min(int(u), len(CP) - 2)); GAPP = region([(.35, math.radians(14)), (5.4, math.radians(14)), (5.4, math.radians(80)), (.35, math.radians(80))]); n = len(CP) - 1
    s = Skin(m, cowl_at, (0, n), (-math.pi / 2, 1.5 * math.pi), (5.6,), [math.radians(q) for q in (-74, 12, 82, 118, 192, 238)], 1.0, TAU / 30, wu=.05, wv=.012, k=1.6)
    def col(u, a, i, j, seam):
        if GAPP(u, a) < 0: return KILL
        if seam: return SEAM
        return REDS[j % 4] if 6.6 < u < 9.0 else METALS[(i * 3 + j * 2 + 1) % 7]
    s.cut(GAPP); s.cut(lambda u, a: u - 6.6); s.cut(lambda u, a: u - 9.0); s.paint(col).done(wrap=True, lining=ZINC2, T=.016)
    hull_n = lambda z, a: MN @ (NS.p(z, a) + NS.n(z, a) * .004 * n1(z * 2, math.cos(a) * 3, math.sin(a) * 3 + 7)); s = Skin(m, hull_n, (-2.70, 2.66), (-math.pi / 2, 1.5 * math.pi), (-1.6, -.55, .5, 1.6), [math.radians(q) for q in (-48, 4, 58, 122, 176, 228)], .5, TAU / 28, wv=.012, k=1.7)
    s.paint(lambda u, v, i, j, seam: SEAM if seam else METALS[(i * 5 + j * 2 + 3) % 7]); zf, zb, hw = WELL; M = MN @ basis(Vector((0, -.72, (zf + zb) / 2)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))
    s.done([Cut(M, [(-hw, -(zf - zb) / 2), (hw, -(zf - zb) / 2), (hw, (zf - zb) / 2), (-hw, (zf - zb) / 2)], .55)], wrap=True, flip=False, lining=ZINC, keep=lambda c: (MN.inverted() @ c).y < .25); s.rivets(lambda z, a: MN.to_3x3() @ NS.n(z, a), .13, lu=1, lv=.75, skip=lambda z, a: z < -2.4 or (zb - .1 < z < zf + .1 and abs(NS.p(z, a).x) < hw + .05 and math.sin(a) < 0) or math.sin(a) > .1 and z < .8)
    with frame(m, MN):
        m.lathe([(.001, 0), (.74, 0)], CASE, (0, 0, 2.62), seg=26, axis='z') # firewall
        if m.lod: return
        for i in range(16): # cowl flaps, half open; two are missing
            a = i / 16 * TAU + .1; o = .055 + .05 * ((i * 7) % 5 == 0)
            if i in (2, 11): continue
            P = [[(math.cos(a + d * .185) * r, math.sin(a + d * .185) * r, z) for d in (-.96, 0, .96)] for r, z in ((.796, 2.76), (.80 + o, 2.50))]; m.grid(P, METALS[(i * 3) % 7], sub=0, thick=.008)
        for a in (-.42, math.pi + .42): c, d = math.cos(a), math.sin(a); m.tube([(c * .55, d * .55, 2.86), (c * .74, d * .74, 2.62), (c * .84, d * .84, 2.36), (c * .86, d * .86, 2.06)], .075, PIPE, seg=10, per=3); m.lathe([(.055, 0), (.001, 0)], GAP, (c * .86, d * .86, 2.062), seg=8, axis='z') # exhaust stacks
def engine(m):
    """Two-row radial: nine cylinders in front, nine in the gaps behind, reduction gear, ignition ring."""
    with frame(m, MN):
        rev(m, [(.001, 4.52), (.085, 4.52), (.10, 4.30), (.17, 4.24), (.205, 4.05), (.25, 3.94), (.27, 3.80), (.27, 2.70)], CASE, 22)
        F = [q for i in range(4 if not m.lod else 0) for q in ((.086, -.15 + i * .062), (.113, -.147 + i * .062), (.113, -.130 + i * .062), (.086, -.127 + i * .062))]
        for row, z in ((0, 3.60), (1, 3.18)):
            if m.lod and row: continue
            for i in range(9):
                a = (i + .5 * row) / 9 * TAU + math.pi / 2; c, s = math.cos(a), math.sin(a)
                with m.at((c * .43, s * .43, z), (0, 0, a - math.pi / 2)):
                    if m.lod: m.lathe([(.10, -.17), (.11, .22), (.001, .22)], FIN_, seg=12); continue
                    m.lathe([(.086, -.17)] + F + [(.086, .10), (.118, .11), (.121, .20), (.10, .225), (.001, .235)] if not row else [(.10, -.17), (.112, .12), (.12, .20), (.001, .235)], FIN_, seg=12 if not row else 9)
                    if not row:
                        for x in (-.07, .07): m.box(.055, .075, .10, CASE, (x, .215, .055), (0, 0, -x * 3), b=.012, seg=1); m.tube([(x * .8, -.18, .13), (x, .19, .115)], .011, METALS[4], seg=5)
        if m.lod: return
        m.tor(.33, .020, BRASS, (0, 0, 3.93), axis='z', seg=30, seg2=6)
        for i in range(9): a = i / 9 * TAU + math.pi / 2 + .12; c, s = math.cos(a), math.sin(a); m.tube([(c * .335, s * .335, 3.93), (c * .45, s * .45, 3.90), (c * .60, s * .60, 3.70)], .009, BLACK, seg=4, per=3)
        for x in (-.12, .12): m.cyl(.055, .16, CASE, (x, .20, 4.02), (.35, 0, 0), axis='z', seg=10); m.box(.10, .09, .13, BLACK, (x * 1.9, -.20, 3.98), (0, 0, x * 3), b=.015, seg=1) # magnetos, pumps
        m.tube([(.10, -.26, 3.95), (.20, -.45, 3.75), (.22, -.52, 3.4)], .028, COPPER, seg=7, per=3)
def prop(m):
    """Three paddle blades with yellow tips, two of them curled back by the last landing."""
    ZH = 4.72; w = keys((0, .055), (.10, .062), (.28, .135), (.60, .180), (.86, .165), (.96, .115), (1, .045)); th = keys((0, .055), (.12, .050), (.35, .024), (1, .008))
    with frame(m, MN):
        rev(m, [(.001, ZH + .34), (.055, ZH + .33), (.098, ZH + .27), (.112, ZH + .16), (.112, ZH + .08), (.165, ZH + .07), (.175, ZH - .07), (.13, ZH - .10), (.12, ZH - .19)], CASE, 20)
        for ang, bend, side in ((96, 0, 0), (216, 2.05, .5), (336, 1.15, -.35)):
            a = math.radians(ang); er, et = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); ez = Vector((0, 0, 1)); N = 15 if not m.lod else 6; p = er * .12 + ez * ZH; R = []; d = er
            for i in range(N + 1):
                t = i / N; b = bend * smooth(.30, 1.05, t) ** 1.25; tw = math.radians(lerp(58, 24, t ** .8)); n = (d.cross(et)).normalized(); wv = et * math.cos(tw) + n * -math.sin(tw); nv = et * math.sin(tw) + n * math.cos(tw)
                R.append([p + wv * (x * w(t)) + nv * (y * th(t)) for x, y in (((1, 0), (.55, .8), (-.1, 1), (-.7, .55), (-1, 0), (-.6, -.35), (.5, -.35)) if not m.lod else ((1, 0), (0, 1), (-1, 0), (0, -.4)))])
                d2 = (er * math.cos(b) - ez * math.sin(b) + et * side * b * .22).normalized(); p = p + (d + d2) / 2 * (1.92 / N); d = d2
            k = N - (2 if not m.lod else 1); solid(m, R[:k + 1], BLADE); solid(m, R[k:], YEL); m.tube([er * .10 + ez * ZH, er * .24 + ez * ZH], [.085, .066], CASE, seg=12)
AX = Vector((0, -1.835, .62)) # axle in the nacelle frame
def gear(m):
    with frame(m, MN):
        top = Vector((0, -.10, .30)); oleo(m, tuple(top), tuple(AX), .095, 1, .60)
        for s in (1, -1): m.tube([(s * .36, -.28, -.42), (s * .05, -1.05, .44)], [.040, .034], STRUT, seg=9); m.tube([(s * .37, -.20, 1.25), (s * .07, -.92, .40)], .032, STRUT, seg=8) if not m.lod else None
        m.cyl(.055, .98, STRUT, tuple(AX), axis='x', seg=12); m.box(.20, .20, .20, STRUT, tuple(AX), b=.05, seg=1)
        for s in (1, -1): # twin wheels, the outer one flat
            with m.at((s * .34, AX.y, AX.z), (.4 * s, 0, 0) if s < 0 else (0, 0, 0), (s, 1, 1)): awheel(m, .56, .36, .055 if s > 0 else .02, GEARW, detail=False)
        if not m.lod:
            m.tube([(.05, -1.0, .52), (.13, -1.35, .66), (.12, -1.70, .70), (.2, -1.80, .66)], .012, BLACK, seg=5, per=3); m.tube([(-.05, -1.0, .52), (-.14, -1.40, .66), (-.2, -1.80, .66)], .010, WIRES[1], seg=5, per=3)
            for x in (-.30, .30): m.cyl(.25, .05, CASE, (x * .55, AX.y, AX.z), axis='x', seg=16) # brake drums
        L = [(-1.02, 0), (1.05, 0), (1.05, -.42), (.80, -.56), (-.92, -.50), (-1.02, -.36)]
        for s in (1, -1): # doors hang from the edges of the well
            M = basis(Vector((s * (WELL[2] + .01), -.66, .46)), Vector((0, 0, s)), Vector((s * .22, .975, 0)), Vector((s * .975, -.22, 0)))
            with frame(m, M): door(m, [(x * s, y) for x, y in L][::s], .022, METALS[2 if s > 0 else 5], ZINC2)
def blend(a, b, t):
    """Material between a and b."""
    c = [round(lerp(a['c'] >> k & 255, b['c'] >> k & 255, t)) for k in (16, 8, 0)]; return mat(c[0] << 16 | c[1] << 8 | c[2], *(round(lerp(a[k], b[k], t), 3) for k in 'RMEG'))
def streaks(m):
    """Oil blown back from the cowl flaps over the wing, soot behind the exhausts: stained metal that fades out into the bare skin."""
    A = foil(w_le, w_te, w_th, wing_at, cam=.012); R = rng(4); q = lambda x: x ** (1 / 1.7); BARE = mat(0xa3a9ad, .47, 1, 0, .30)
    def strip(P, mt, flip, k0=0.):
        n = len(P) - 1
        for i in range(n): m.grid(P[i:i + 2], blend(mt, BARE, k0 + (1 - k0) * smooth(.05, 1.0, (i + .5) / n)), sub=0, flip=flip)
    def run(u0, x0, x1, w0, mt, up, off, wob=.05, k0=0.):
        P = []; n = 10 if not m.lod else 4; a = R.uniform(0, 9)
        for i in range(n):
            t = i / (n - 1); x = lerp(x0, x1, t); k = w0 * (.10 + .90 * smooth(0, .22, t) * (1 - t) ** .55) * (1 + .5 * n1(t * 5 + a, a, up)); c = u0 + wob * (t * n1(t * 2.4 + a, 2., a) * 3); row = []
            for e in (-1, 0, 1): p = A(c + e * k / 2, up * q(x)); row.append(p + W.to_3x3() @ Vector((0, up * off, 0)))
            P.append(row)
        strip(P, mt, up < 0, k0)
    with m.paint():
        for up, x0 in ((1, .085), (-1, .12)):
            for c in (SN - .98, SN + 1.0):
                run(c, x0, .68, .50 if up > 0 else .34, OIL, up, .0035, .05, .62)
                for i in range((9 if up > 0 else 6) if not m.lod else 3): run(c + R.uniform(-.27, .27), x0 + R.uniform(0, .20), R.uniform(.34, .69), R.uniform(.018, .062) * (1 if not m.lod else 1.8), SOOTY if up < 0 and i < 2 else OIL, up, .007, .05, R.uniform(0, .25))
        # down the nacelle sides
        for a, z0, z1, w, mt in ((-.42, 1.98, -.2, .16, SOOTY), (math.pi + .42, 1.98, -.4, .17, SOOTY), (-.15, 2.40, .9, .05, OIL), (-.62, 2.42, 1.3, .06, OIL), (math.pi + .12, 2.40, .8, .05, OIL), (math.pi + .70, 2.4, 1.0, .07, OIL), (-1.35, 2.4, 1.65, .06, OIL)):
            if m.lod and mt is OIL: continue
            P = [[MN @ (NS.p(z, a + e * w * k) + NS.n(z, a + e * w * k) * .010) for e in (-.7, 0, .7)] for i in range(9) for t in [i / 8] for z, k in [(lerp(z0, z1, t), math.sin(math.pi * min(1, .2 + .8 * t)) ** .6 * (1 + .4 * n1(t * 5 + a, a)))]]; strip(P, mt, False)
def marks(m):
    A = foil(w_le, w_te, w_th, wing_at, cam=.012); up = W.to_3x3() @ Vector((0, 1, 0))
    def top(u0, z0, off=.008): # text on the upper side, read from the engine side
        def f(x, h): u, z = u0 + x, z0 - h; k = clamp((w_le(u) - z) / (w_le(u) - w_te(u)), .004, .69); return A(u, k ** (1 / 1.7)) + up * off, up
        return f
    star(m, top(10.75, -.36, .008 if not m.lod else .02), .78)
    with m.paint():
        letters(m, 'BURADAN KEÇİN', .50, YEL, top(5.7, -.66), SAIRA, track=.09, cut=.4)
        if not m.lod:
            B = foil(w_le, w_te, w_th, wing_at, .715, 1, -.13); C = foil(w_le, w_te, w_th, wing_at, .715, 1, .07)
            for F, u0 in ((B, 2.0), (B, 5.0), (C, 9.4)):
                def f(x, h, F=F, u0=u0): u = u0 - x; t = clamp(.55 + h / 1.35, .1, .95); return F(u, t) + up * .006, up
                letters(m, 'BASMAYIN', .17, REDS[2], f, SAIRA, res=1)
    for s in (1, -1): # engine number on the cowl
        def f(x, h, s=s): a = (math.radians(8) if s > 0 else math.pi - math.radians(20)) + s * h / .82 - s * .34; r = .822 + .006; z = 3.28 - s * x; return MN @ Vector((math.cos(a) * r, math.sin(a) * r, z)), MN.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))
        with m.paint(): letters(m, '3', .46, INK, f, STENCIL, cut=.12)
def ground_bits(m):
    """The missing cowl panel, chocks, a few tubes."""
    R = rng(17); P = [[(math.cos(a) * .82, math.sin(a) * .82 - .60, z) for a in np.linspace(math.radians(52), math.radians(128), 7 if not m.lod else 4)] for z in (-.5, 0, .5)]
    with m.at((-1.55, .06, 3.15), (.05, .6, .10)): m.grid(P, DUSTY, sub=0); m.grid([[(x, y - .014, z) for x, y, z in r] for r in P], ZINC, sub=0, flip=True)
    a = MN @ AX; TB = [mat(c, .95, 0, 0, 1.2) for c in (0x6a543a, 0x57432e)]
    for z in (a.z + .62, a.z - .62):
        s = 1 if z > a.z else -1; solid(m, [[(x, 0, z + s * .20), (x, 0, z - s * .27), (x, .10, z - s * .22), (x, .21, z - s * .145), (x, .07, z + s * .20)] for x in (a.x - .55, a.x + .55)], TB[s > 0])
    if m.lod: return
    for x, z, l, an, r, c in ((-5.6, 1.9, 1.3, .5, .025, METALS[4]), (-5.1, 1.3, .9, 1.9, .03, ZINC2), (-6.0, -.9, 1.6, 1.2, .02, RUST), (-1.0, 2.6, .8, 2.5, .022, METALS[5])): m.tube([(x, .03, z), (x + math.cos(an) * l * .5, .03 + R.uniform(.02, .10), z + math.sin(an) * l * .5), (x + math.cos(an) * l, .03, z + math.sin(an) * l)], r, c, seg=6, per=2)
    sheet_piece(m, Matrix.Translation((-5.7, .12, -2.0)) @ Matrix.Rotation(.7, 4, 'Y') @ Matrix.Rotation(-1.45, 4, 'X'), 1.3, .9, DUSTY, seed=5, bend=.25); sheet_piece(m, Matrix.Translation((-6.2, .10, .9)) @ Matrix.Rotation(2.0, 4, 'Y') @ Matrix.Rotation(-1.5, 4, 'X'), 1.0, .7, BURNT, seed=9, bend=.3)
def collision_w(m):
    if m.lod: return
    A = foil(w_le, w_te, w_th, wing_at, cam=.012); q = lambda x: x ** (1 / 1.7)
    solid(m, [[A(s, t) for t in (0, q(.12), q(.35), q(.65), 1, -q(.55), -q(.12))] for s in (.45, 4.5, 9., 13.6)] + [[W @ Vector((14.45, h, z)) for h, z in ((.02, .5), (.02, .3), (.02, 0), (.02, -.8), (.02, -1.5), (-.02, -.8), (-.02, .3))]], COL)
    with frame(m, MN):
        colhull(m, NS, [-2.4, -.6, 1.2, 2.7], 8); rev(m, [(.001, 4.15), (.72, 4.12), (.82, 3.8), (.82, 2.7), (.001, 2.7)], COL, 10); colbox(m, 1.02, 1.75, .30, (0, -1.0, .45)); colbox(m, 1.02, 1.14, 1.06, (0, AX.y, AX.z)); colbox(m, .26, .26, .8, (0, 0, 4.55)); colbox(m, .28, 1.9, .10, (-.10, 1.05, 4.72))
        for a in (216, 336): t = math.radians(a); colbox(m, 1.25, .28, .12, (math.cos(t) * .75, math.sin(t) * .75, 4.62), (0, 0, t))
def make(lod):
    m = Wreck('wing_gear', None, lod); wing(m); structure_w(m); nacelle(m); engine(m); prop(m); gear(m); streaks(m); marks(m); collision_w(m)
    m.pose(Matrix.Identity(4), lambda p: Vector((p.x, max(p.y, -.02), p.z))); ground_bits(m); return silver(finish(m, weather, rays=28, reach=1.8))
