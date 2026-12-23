"""Silent Flight: a retired narrow-body jet lying on its belly, sun-bleached, one engine gone."""
from air import *
CY = 2.15; ZN = 18.0; ZT = -18.0; S5 = lambda *kv: (lambda f: (lambda d: f(math.sqrt(max(0, d)))))(keys(*[(math.sqrt(a), b) for a, b in kv]))
VIEWS = [((19, 3.2, 30), (0, 2.6, 4), 48), ((-17, 4.5, -31), (0, 3.4, -4), 48), ((26, 2.0, 1), (0, 3, 0), 72), ((7.5, 1.7, 21.5), (.4, 2.4, 14.5), 50), ((9.2, 1.5, 7.5), (6.2, .9, 4), 40), ((-9.5, 1.8, 7), (-5.5, 1.0, 1), 60), ((5.5, 2.5, 14.5), (1.5, 2.4, 12), 50), ((0, 24, 14), (0, 0, -1), 80)]
nt = S5((0, -.78), (.04, -.52), (.15, -.32), (.45, .0), (.9, .30), (1.55, .64), (2.9, 1.62), (4.3, 2.10), (6.6, 2.40)); nb = S5((0, -.82), (.04, -1.05), (.15, -1.22), (.45, -1.50), (.9, -1.75), (1.6, -2.0), (3, -2.28), (5, -2.42), (7, -2.46))
nw = S5((0, .02), (.04, .27), (.15, .50), (.45, .86), (.9, 1.18), (1.6, 1.53), (2.9, 1.94), (4.5, 2.20), (6.6, 2.30)); nm = S5((0, -.8), (.45, -.74), (1.6, -.55), (4, -.18), (7, 0))
tt = keys((-7, 2.40), (-12, 2.38), (-15.5, 2.26), (-17.4, 2.06), (-18, 1.92)); tb = keys((-5.5, -2.46), (-7.5, -2.22), (-11, -1.0), (-14.5, .42), (-17.4, 1.36), (-18, 1.46)); tw = keys((-5, 2.30), (-8, 2.24), (-12, 1.66), (-15, .98), (-17.4, .36), (-18, .22)); tm = keys((-5.5, 0), (-8, .12), (-12, .85), (-15.5, 1.40), (-18, 1.69))
def section(k=1., cy=CY, L=36.):
    """k scales the girth, L the length (the wrecks use a fatter, longer hull)."""
    h = L / 2; e = L / 36; f = lambda n, t: (lambda z: cy * 0 + (n((h - z) / e) if z > 0 else t(z / e)) * k)
    up = lambda g: (lambda z: g(z) + cy); return Sec(f(nw, tw), up(f(nt, tt)), up(f(nm, tm)), up(f(nb, tb)), 2., keys((-7, 2.), (-3, 2.7), (4, 2.7), (8, 2.)))
SEC = section(); FUV = fus_uv(SEC, ZN, 0, ZT); SKIN = mat(0xffffff, 1, 1, 0, .8, 'skin:liner', uv=FUV); WHITE = mat(0xc9c4b6, .55, .05, 0, .9); GLAZ = mat(0x0e1417, .05, 0, 0, .6, 'glass')
def glass_cuts(sec, k=1., zn=ZN, glaz=GLAZ):
    """Flight deck windows: three a side and the two eyebrows, given in the front view."""
    C = []; z = lambda x, y: sec.zat(x * k, sec_y(sec, y, k), zn - 8 * k, zn)
    for s in (1, -1):
        for P in ([(.055, .70), (.90, .66), (.84, 1.36), (.055, 1.50)], [(1.0, .66), (1.44, .66), (1.36, 1.20), (.94, 1.33)], [(1.525, .66), (1.80, .70), (1.70, 1.02), (1.45, 1.16)], [(.70, 1.50), (.96, 1.44), (.93, 1.62), (.66, 1.68)]):
            M, o = pane(sec, [Vector((s * q.x, q.y, q.z)) for q in (z(*a) for a in P)], .07 * k); C.append(Cut(M, o, .10, BLACK, glaz))
    return C
def sec_y(sec, y, k): return sec.top(0) - 2.40 * k + y * k
W = Wing(16.55, keys((1.4, 4.45), (6.3, 1.45), (16.55, -4.55)), keys((1.4, 6.9), (6.3, 4.05), (16.55, 1.65)), keys((0, .74), (2, .80), (16.55, 1.80)), keys((1.4, .135), (6.3, .115), (16.55, .10)))
def tailwings(cy=CY, k=1., e=1.):
    """Fin and tailplane; k girth scale, e length scale of the hull they stand on."""
    return (Wing(5.9, keys((0, -10.7 * e), (5.9, -16.55 * e)), keys((0, 6.1), (5.9, 2.35)), 0, .105, Matrix.Translation((0, cy + 2.0 * k, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'fin', 0, mirror=False),
            Wing(5.9, keys((.3, -13.7 * e), (5.9, -16.7 * e)), keys((.3, 3.5), (5.9, 1.5)), keys((0, 0), (5.9, .52)), .10, Matrix.Translation((0, cy + 1.62 * k, 0)), 'wing', 0, smax=9))
FIN, TP = tailwings()
def wsk(w, name='liner', c=0xffffff): return mat(c, 1, 1, 0, .9, 'skin:' + name, uv=w.uv)
def wings(m, sk, sides=(1, -1)):
    w = wsk(W)
    for s in m.sides():
        if s not in sides: continue
        wingpart(m, W, 1.4, 16.55, 0, .70, w, nx=12, S=[1.4, 2.6, 4, 5.2, 6.3, 7.6, 9.4, 11.2, 13, 14.8, 16.1, 16.55])
        wingpart(m, W, 1.4, 2.5, .69, 1, w, ns=2, nx=4); wingpart(m, W, 5.75, 6.75, .69, 1, w, ns=2, nx=4); wingpart(m, W, 11.3, 11.7, .69, 1, w, ns=1, nx=4); wingpart(m, W, 15.6, 16.5, .69, 1, w, ns=2, nx=4)
        d = .32 if s > 0 else .12
        wingpart(m, W, 2.54, 5.71, .715, 1, w, ns=3, nx=5, rot=d, shift=.02, drop=.004); wingpart(m, W, 6.79, 11.26, .715, 1, w, ns=4, nx=5, rot=d * .9, shift=.02, drop=.004); wingpart(m, W, 11.74, 15.56, .715, 1, w, ns=4, nx=5, rot=.10 if s > 0 else -.16)
        for sp in (3.6, 7.6, 10.4): fairing(m, W, sp, .52, 1.10, .15, .26, WHITE)
        m.tube([W.pt(.02, 16.5, 1), W.pt(.35, 16.68, 1, -.03), W.pt(.99, 16.52, 1)], [.05, .075, .03], WHITE, seg=8); m.sph(.05, mat(0xa81c10 if s > 0 else 0x14803a, .1), W.pt(.06, 16.55, 1, -.02), seg=10); wicks(m, W, (12.6, 13.6, 14.6, 15.4), rot=.10 if s > 0 else -.16)
        if not m.lod:
            for sp in (7.4, 8.8, 10.2): # spoilers left up a little
                a = [W.pt(x, sp + q, 1, .012) for x, q in ((.58, -.62), (.58, .62), (.69, .62), (.69, -.62))]; a[2].y += .10; a[3].y += .10; solid(m, [a, [p + Vector((0, .02, 0)) for p in a]], w)
            for sp in np.arange(3.2, 15.5, 1.05): p = W.pt(.30, sp, 1, .001); m.cyl(.085, .008, DULL, p, seg=12, b=.003)
def fins(m, sec=SEC, name='liner', FIN=FIN, TP=TP, fin1=None, stab=(None, None)):
    """fin1 / stab: spans where the fin or a tailplane half (+X, -X) has been torn off."""
    w = wsk(FIN, name); z0 = FIN.le(0); y0 = FIN.M.translation.y; T = lambda s: (lambda x: .55 * fbm(x * 5, s, o=3)); f1 = fin1 or 5.9
    wingpart(m, FIN, 0, f1, 0, .69, w, ns=6, nx=9, jag=T(3) if fin1 else None, cap='root' if fin1 else True); wingpart(m, FIN, .75, min(5.75, f1 - .6), .71, 1, w, ns=5, nx=5, rot=.10); wingpart(m, FIN, 0, .72, .68, 1, w, ns=1, nx=4)
    if fin1: tornwing(m, FIN, f1, .66, seed=5, out=.7)
    else: m.tube([FIN.pt(.01, 5.85, 1), FIN.pt(.4, 6.0, 1, -.05), FIN.pt(1, 5.88, 1)], [.05, .11, .03], WHITE, seg=8)
    wicks(m, FIN, (3, 4, 5), rot=.10, x0=.7); R = []; SY = lambda z: sec.top(z)
    for d, h in ((4.1, .0), (2.5, .10), (1.1, .30), (.1, .58), (-.9, .98), (-1.9, 1.30)): z = z0 + d; y = SY(z); k = .06 + .05 * clamp((4.1 - d) / 4); R.append([(-k * 2.2, y - .12, z), (-k, y + h * .15 - .02, z), (-.045, y + h * .75 - .01, z), (0, y + h, z), (.045, y + h * .75 - .01, z), (k, y + h * .15 - .02, z), (k * 2.2, y - .12, z)])
    solid(m, R, but(w, uv=lambda p, n, c: SK.wing_uv('fin', .03 + (p[1] - y0 - .2) * .02, .3 + (z0 + 4.7 - p[2]) * .05)))
    t = wsk(TP, name)
    for s in m.sides():
        e = stab[0 if s > 0 else 1]; a = e or 5.9; wingpart(m, TP, .3, a, 0, .70, t, ns=5, nx=8, jag=T(7) if e else None, cap='root' if e else True); wingpart(m, TP, .95, min(5.7, a - .5), .72, 1, t, ns=4, nx=4, rot=.20)
        if e: tornwing(m, TP, a, .66, seed=8, out=.8, nr=1)
        else: m.tube([TP.pt(.02, 5.88, 1), TP.pt(.4, 5.98, 1, -.03), TP.pt(.99, 5.9, 1)], [.04, .06, .02], WHITE, seg=8); wicks(m, TP, (3.6, 4.6, 5.5), rot=.2)
def cockpit(m, sec=SEC, zn=ZN, k=1.):
    y = sec_y(sec, 0, k); G = mat(0x55594f, .8, .1, 0, .6); f = y - .55 * k
    deck(m, sec, f, zn - 4.9 * k, zn - 1.6 * k, .1, DARKIN); bulk(m, sec, zn - 4.9 * k, .1, DARKIN)
    m.box(2.2 * k, .5 * k, .5 * k, G, (0, y + .28 * k, zn - 2.05 * k), (.25, 0, 0), b=.06); m.box(2.3 * k, .06, .42 * k, BLACK, (0, y + .60 * k, zn - 1.98 * k), (.12, 0, 0), b=.02); m.box(.55 * k, .5 * k, 1.1 * k, G, (0, f + .35 * k, zn - 2.7 * k), b=.04); m.box(1.0 * k, .08, .8 * k, G, (0, y + 1.62 * k, zn - 3.75 * k), (-.25, 0, 0), b=.02)
    for s in (1, -1):
        for i in range(0 if m.lod else 3): m.cyl(.075, .01, mat(0x0a0a0a, .3), (s * (.30 + i * .22) * k, y + .32 * k, zn - 2.31 * k), (.25, 0, 0), axis='z', seg=12, b=0)
        with m.at((s * .72 * k, f + .1, zn - 3.35 * k), s=k): soft(m, .5, .14, .5, CREAM, (0, .42, 0)); soft(m, .5, .75, .13, CREAM, (0, .82, -.28), (-.14, 0, 0)); soft(m, .3, .2, .1, CREAM, (0, 1.3, -.36)); m.box(.3, .38, .3, IRON, (0, .16, 0), b=.02); m.tube([(0, .1, .62), (0, .62, .52)], .03, BLACK, seg=8); m.tube([(-.16, .78, .5), (-.14, .62, .52), (.14, .62, .52), (.16, .78, .5)], .02, BLACK, seg=8)
def details(m):
    s5 = SEC
    for z in (9.2, 3.0, -5): antenna(m, (0, SEC.top(z) - .01, z), .34, .32)
    beacon(m, (0, SEC.top(-1), -1)); 
    if not m.lod:
        for s in (1, -1): pitot(m, SEC.fr(14.6, CY - .35, s, 0) @ Matrix.Rotation(math.pi if s < 0 else 0, 4, 'Y') @ Matrix.Rotation(math.pi if s < 0 else 0, 4, 'Y')); pitot(m, SEC.fr(14.6, CY - .62, s, 0))
    # doors: raised frames, handles and small windows on the closed ones
    D = [(12.2, -1), (-9.6, 1), (-9.6, -1)]
    for z, s in D:
        with frame(m, SEC.fr(z, CY + .45, s)):
            m.box(.20, .26, .02, ALU, (0, .02, .0), b=.008); m.box(.14, .20, .024, mat(0x0b1015, .07, .3), (0, .02, .002), b=.008)
            if not m.lod: m.box(.30, .10, .02, DULL, (.12, -.42, .012), (0, 0, 0), b=.008); m.box(.22, .03, .03, STEEL, (.12, -.42, .025), (0, 0, .2), b=.008)
    for s in (1, -1):
        for z in (2.6, 1.3): # overwing exits
            with frame(m, SEC.fr(z, CY + .42, s)): m.tube([(x * .56, y * .98 - .02, .004) for x, y in rr(1, 1, .2, 3 if m.lod else 4)], .010, DULL, seg=5, closed=True, straight=True)
    # APU outlet
    m.lathe([(.26, 0), (.25, .10), (.21, .10), (.19, -.3), (.001, -.3)][::-1], mat(0x2a2521, .7, .6), (0, CY + 1.69, ZT - .02), (0, math.pi, 0), seg=20, axis='z')
def open_door(m):
    """Front left door swung out and forward on its hinge arm, galley behind the opening."""
    z = 12.2; y = CY + .32; F = SEC.fr(z, y, 1)
    deck(m, SEC, y - .96, z - 1.3, z + .8, .02, FLOOR); deck(m, SEC, y + 1.28, z - 1.3, z + .8, .1, CREAM); bulk(m, SEC, z - 1.3, .1, CREAM, y0=y - 1, y1=y + 1.3); bulk(m, SEC, z + .82, .1, CREAM, y0=y - 1, y1=y + 1.3); m.box(.05, 2.24, 2.1, CREAM, (-.9, y + .16, z - .25), b=0)
    if not m.lod:
        for i in range(4): m.box(.05, .42, .55, ALU, (-.86, y - .62 + i * .48, z - .75), b=.02); m.box(.05, .42, .55, ALU, (-.86, y - .62 + i * .48, z - .12), b=.02) if i < 9 else None; m.box(.03, .04, .2, STEEL, (-.82, y - .50 + i * .48, z - .12), b=.008)
    sh = lambda p: p
    with m.at((2.62, y, z + .98), (0, -.12, 0)):
        O = rr(1.0, 1.9, .14, 4); bow = lambda yy: -.5 * (yy / 1.0) ** 2 * .42
        P = [[(bow(yy) + o, yy, zz) for zz in np.linspace(.47, -.47, 3)] for o in (0,) for yy in np.linspace(-.93, .93, 9)]
        m.grid(P, but(SKIN, uv=lambda p, n, c: SK.strip_uv('A', (ZN - p[2] + z + .98 - z) / 18, math.asin(clamp((p[1] - CY) / 2.42, -.99, .99)) / math.pi + .5)), sub=0, thick=.0, flip=True); m.grid([[(x - .11, a, b) for x, a, b in r] for r in P], CREAM, sub=0, flip=False)
        L = [(bow(yy) - .055, yy, zz) for yy, zz in [(-.93, .47)] + [(q, .47) for q in np.linspace(-.7, .93, 8)] + [(.93, -.47)] + [(q, -.47) for q in np.linspace(.7, -.93, 8)]]; m.tube(L, .058, ALU, seg=6, closed=True, straight=True)
        m.plate([(a, b) for a, b in rr(.19, .27, .07, 4)], .02, mat(0x0b1015, .07, .3), (.004, .15, 0), (0, math.pi / 2, 0)); m.box(.03, .05, .3, STEEL, (.02, -.22, 0), b=.01)
    m.tube([(2.16, y - .1, z + .55), (2.45, y - .1, z + .72), (2.56, y - .1, z + .98)], .05, DULL, seg=8)
def engine(m):
    with m.at((6.2, .74, 3.0), (.02, -.02, 0)):
        turbofan(m, .98, 3.5, mat(0xffffff, 1, 1, 0, .9, 'skin:liner', uv=lambda p, n, c: SK.wing_uv('wing', .1 + (p[2] - 1) * .11, .32 + .22 * math.sin(math.atan2(p[1] - .74, abs(p[0] - 6.2))))), missing=(3, 4, 11))
        if not m.lod:
            for s in (1, -1): m.plate([(-.5, 0), (.1, .0), (-.1, .22), (-.4, .22)], .02, DULL, (s * .80, .52, .5), (0, math.pi / 2, s * -.8)) # strakes
            for i in range(5): m.box(.05, .10, .05, STEEL, (math.cos(-1.9 + i * .18) * .99, math.sin(-1.9 + i * .18) * .99, .2), b=.01)
    pylon(m, [(3.9, 1.52), (3.0, 1.55), (1.6, 1.38), (.2, 1.05), (-1.0, .95)], [(3.7, 1.66), (2.6, 1.74), (1.2, 1.50), (.0, 1.15), (-1.0, 1.0)], .34, WHITE) if False else None
    with m.at((6.2, 0, 0)): pylon(m, [(3.95, 1.60), (3.0, 1.58), (1.7, 1.35), (.4, .95), (-.9, .85)], [(3.85, 1.68), (2.9, 1.82), (1.5, 1.42), (.4, 1.18), (-.9, 1.02)], .36, WHITE)
def stripped_pylon(m):
    with m.at((-6.2, 0, 0)):
        pylon(m, [(3.2, .95), (2.4, .90), (1.4, .80), (.4, .80), (-.9, .85)], [(3.1, 1.30), (2.4, 1.36), (1.4, 1.34), (.4, 1.15), (-.9, 1.02)], .34, PRIMER)
        for z in (2.9, .9): m.box(.30, .10, .14, STEEL, (0, .86, z), b=.02); m.tube([(-.10, .86, z), (.10, .86, z)], .05, IRON, seg=8)
        loom(m, [(.05, .92, 2.6), (.10, .60, 2.7), (.25, .20, 2.5), (.5, .02, 2.2)], 5, .05, 2); loom(m, [(-.05, .9, 1.9), (-.12, .45, 2.0), (-.15, .15, 1.7)], 4, .05, 5, (.015, .028)); m.tube([(0, 1.0, 3.1), (0, .98, 3.35), (.02, .7, 3.5)], .07, TITAN, seg=10)
def collision(m):
    colhull(m, SEC, [ZT + .1, -14, -9, -5, 6, 11.5, 14.5, 16.3, 17.4, 17.95], 10)
    for s in m.sides():
        wingpart(m, W, 1.4, 16.5, 0, 1, COL, nx=3, S=[1.4, 6.3, 16.5]) if not m.lod else None; wingpart(m, TP, .3, 5.9, 0, 1, COL, nx=2, ns=1) if not m.lod else None
    if not m.lod: wingpart(m, FIN, 0, 5.9, 0, 1, COL, nx=2, ns=1); m.lathe([(0, -1.9), (.6, -1.6), (1.0, -.2), (.95, 1.7), (0, 1.75)], COL, (6.2, .74, 3.0), seg=8, axis='z')
def make(lod):
    m = Model('airliner', None, lod); q = 2 if lod else 1
    Zs = sorted({ZN - .012 - 7 * (i / (16 // q)) ** 2 for i in range(16 // q + 1)} | set(rows2(ZN - 7.012, 0, .85 * q)) | set(rows2(0, ZT, .85 * q)))
    dM, dO = pane(SEC, [(12.2 + a, CY + b, 1) for a, b in ((-.46, -.62), (.46, -.62), (.46, 1.26), (-.46, 1.26))], .14); cuts = glass_cuts(SEC) + [Cut(dM, dO, .10, ALU)]
    fuselage(m, SEC, Zs, 56, SKIN, cuts, inner=DARKIN, T=.09, izs=(Zs[-1] - 5.2, 99))
    windows(m, SEC, [z for z in np.arange(11.0, -8.6, -.535) if abs(z - 1.95) > .1], CY + .46, seed=4)
    cockpit(m); open_door(m); wings(m, SKIN); fins(m); engine(m); stripped_pylon(m); details(m)
    t = but(SKIN, c=0xa54a30); letters(m, 'MIRAGE AERO', 1.05, t, onskin(SEC, 6.2, CY + 1.28, 1), cut=.14); letters(m, 'MIRAGE AERO', 1.05, t, onskin(SEC, 6.2, CY + 1.28, -1), cut=.14)
    for s in (1, -1): letters(m, 'MX-207', .52, mat(0x2b2b2c, .6), onskin(SEC, -8.0, CY + .98, s), SAIRA)
    if not lod: letters(m, 'MX-207', 1.5, mat(0x2b2b2c, .6), W.mapping(.42, 10.6, 1, .012), SAIRA, cut=.25)
    stencils(m, SEC, [(14.4, CY - .95, 'STATIC PORT · KEEP CLEAR'), (8.35, CY - .55, 'CARGO DOOR'), (-5.2, CY - .55, 'CARGO DOOR'), (-11.3, CY - .02, 'WATER FILL')], mat(0x25211f, .7)); collision(m); return finish(m, bleached)
