"""Köhnə Qartal: a cold-war swept heavy bomber, eight jets in twin pods, bicycle gear, bomb doors hanging open."""
from air import *
VIEWS = [((22, 3.0, 31), (2, 3.2, 6), 50), ((-19, 5, -33), (0, 4.4, -5), 50), ((33, 2.2, 3), (0, 4, -1), 68), ((5.6, 1.9, 23.5), (.2, 3.4, 16.5), 50), ((9.5, 1.5, 13.5), (3.5, 2.3, 4), 62), ((-16, 1.7, 9), (-8, 2.6, 0), 60), ((4.5, 1.2, 13), (0, 1.0, 7), 60), ((6, 3, -25), (0, 5.2, -17), 62)]
SC = Sec(keys((20, .02), (19.96, .22), (19.8, .46), (19.4, .74), (18.5, 1.06), (17, 1.42), (14, 1.70), (10, 1.76), (-6, 1.76), (-12, 1.46), (-18, .84), (-20, .60)), keys((20, 2.66), (19.96, 2.85), (19.8, 3.04), (19.4, 3.28), (18.5, 3.62), (17.7, 3.90), (16.4, 4.98), (15.2, 5.26), (13.2, 5.26), (10, 5.16), (-6, 5.15), (-14, 5.0), (-18.5, 4.68), (-20, 4.42)),
         keys((20, 2.62), (17, 2.8), (14, 3.0), (10, 3.1), (-7, 3.1), (-14, 3.45), (-20, 3.85)), keys((20, 2.6), (19.96, 2.40), (19.8, 2.22), (19.4, 2.0), (18.5, 1.70), (17, 1.40), (14, 1.12), (10, 1.05), (-7, 1.05), (-12, 1.62), (-17, 2.70), (-20, 3.28)), keys((20, 2), (17, 2.3), (13, 2.7), (-10, 2.7), (-20, 2.2)), keys((20, 2), (17, 2.4), (13, 3.0), (-9, 3.0), (-18, 2.2)))
SKIN = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=fus_uv(SC, 20, 0, -20)); OD = mat(0x6d6c57, .7, .1, 0, .9); OD2 = mat(0x57563f, .75, .1, 0, .9); GLAZ = mat(0x10161a, .05, 0, 0, .7, 'glass'); BAY = mat(0x6b6d5a, .7, .1, 0, .7)
PL = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=lambda p, n, c: SK.wing_uv('wing', clamp((p[2] + 12) / 24), clamp(.25 + p[1] * .22 + abs(p[0]) * .05)))
def wskin(w): return mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=w.uv)
W = Wing(20.9, keys((.9, 7.1), (20.9, -6.4)), keys((.9, 7.6), (7, 5.6), (20.9, 2.35)), keys((.9, 4.50), (8, 4.12), (20.9, 3.17)), keys((.9, .135), (20.9, .095)), camber=.022)
FIN = Wing(7.6, keys((0, -12.7), (7.6, -19.0)), keys((0, 6.3), (7.6, 2.6)), 0, .10, Matrix.Translation((0, 4.7, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'fin', 0, mirror=False)
TP = Wing(8.1, keys((.4, -14.6), (8.1, -19.3)), keys((.4, 4.4), (8.1, 1.8)), keys((0, 4.38), (8.1, 4.5)), .095, None, 'wing', 0, smax=12)
def halfwing(m, s, cut=None):
    w = wskin(W); e = cut or 20.9; J = (lambda x: .9 * fbm(x * 4, 6.) + .3 * n1(x * 21)) if cut else None
    wingpart(m, W, .9, e, 0, .72, w, nx=12, ns=10 if not cut else 6, jag=J, cap='root' if cut else True)
    wingpart(m, W, .9, 1.9, .71, 1, w, ns=1, nx=4); wingpart(m, W, 1.94, 5.6, .735, 1, w, ns=3, nx=5, rot=.42 if not cut else .30, shift=.012 if not cut else .002, drop=.004); wingpart(m, W, 5.65, 7.2, .71, 1, w, ns=1, nx=4)
    if not cut: wingpart(m, W, 7.24, 11.5, .735, 1, w, ns=3, nx=5, rot=.40, shift=.012, drop=.004); wingpart(m, W, 11.55, 13.2, .71, 1, w, ns=1, nx=4); wingpart(m, W, 13.24, 19.6, .735, 1, w, ns=4, nx=5, rot=.12 * s); wingpart(m, W, 19.65, 20.85, .71, 1, w, ns=1, nx=4)
    else: tornwing(m, W, e, .70, seed=6, out=1.7, nr=3); wingpart(m, W, 7.24, e - .6, .735, 1, w, ns=2, nx=5, rot=.55, shift=.004, drop=.004)
    for x in (2.8, 4.7) + (() if cut else (8.4, 10.4)): fairing(m, W, x, .56, 1.08, .13, .24, OD)
    if not cut:
        m.tube([W.pt(.02, 20.85, 1), W.pt(.35, 21.05, 1, -.04), W.pt(.99, 20.88, 1)], [.05, .10, .03], OD, seg=8); m.sph(.055, mat(0xa81c10 if s > 0 else 0x14803a, .1), W.pt(.06, 20.92, 1, -.03), seg=10); wicks(m, W, (15, 16.4, 17.8, 19, 20.3))
        p = W.pt(.42, 16.6, -1) # drop tank
        with m.at((16.6, p.y - .78, p.z + .4)): rev(m, [(.001, 3.0), (.10, 2.85), (.27, 2.3), (.40, 1.3), (.43, .2), (.41, -1.0), (.27, -2.2), (.09, -2.95), (.001, -3.05)], but(w, uv=lambda p, n, c: SK.wing_uv('wing', .30 + (p[2] + 8) * .05, .5 + .3 * math.sin(math.atan2(p[1] - 2.55, abs(p[0]) - 16.6)))), 20); [m.box(.03, .5, .6, OD, (.0, .25 * (1 if a else -1) * 0 + (.38 if a == 0 else 0), -2.3) if a == 0 else ((.38 if a == 1 else -.38), 0, -2.3), (0, 0, math.pi / 2 if a else 0), b=.01) for a in (0, 1, 2)]
        with m.at((16.6, 0, p.z + .4)): pylon(m, [(1.2, p.y - .42), (.4, p.y - .40), (-.4, p.y - .40), (-1.1, p.y - .42)], [(1.2, p.y - .06), (.4, p.y + .04), (-.4, p.y + .05), (-1.1, p.y + .06)], .16, OD)
    if not m.lod:
        for i in range(26): # vortex generators
            x = 4 + i * .55
            if x < e - .8: q = W.pt(.32, x, 1); m.box(.012, .07, .13, OD, q + Vector((0, .03, 0)), (0, .3 if i % 2 else -.3, 0), b=0)
        for x in np.arange(2.2, e - 1, 1.5): q = W.pt(.28, x, 1, .001); m.cyl(.10, .008, DULL, q, seg=12, b=.003)
def pod(m, x):
    y = W.y(x) - 1.28; z = W.le(x) + .85; c = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=lambda p, n, k: SK.wing_uv('wing', (.12 if x < 9 else .5) + (p[2] - z) * .055, .5 + .42 * math.sin(math.atan2(p[1] - y, abs(p[0]) - x - math.copysign(.6, abs(k[0]) - x)))))
    for e in (-.60, .60):
        with m.at((x + e, y, z), (.0, -.02, 0)): turbojet(m, .56, 3.7, c)
    solid(m, [[(x - .55, y + .22, zz), (x + .55, y + .22, zz), (x + .45, y + h, zz), (x - .45, y + h, zz)] for zz, h in ((z + 1.25, .26), (z + .6, .46), (z - .8, .48), (z - 1.7, .28))], OD); solid(m, [[(x - .5, y - .3, zz), (x + .5, y - .3, zz), (x + .5, y - .3 - h, zz), (x - .5, y - .3 - h, zz)] for zz, h in ((z + 1.1, .02), (z + .6, .10), (z - .8, .12), (z - 1.6, .02))], OD)
    c2 = W.ch(x); L = W.le(x); f = lambda q: W.pt(max(.01, q), x, -1).y + .10
    with m.at((x, 0, 0)): pylon(m, [(z + 1.0, y + .38), (z + .2, y + .42), (z - 1.0, y + .42), (L - 1.9, y + .55), (L - 3.0, f(3.0 / c2) - .25)], [(z + .75, y + .62), (L + .1, f(0) - .02), (L - 1.0, f(1 / c2)), (L - 2.1, f(2.1 / c2)), (L - 3.1, f(3.1 / c2))], .26, OD)
def gears(m):
    for z in (9.0, -7.0):
        for s in m.sides():
            x = .88; m.box(.30, .22, .34, GEARW, (x, 1.45, z), b=.04); oleo(m, (x, 1.45, z), (x, .56, z), .10, 1 if z > 0 else -1, .45); m.tube([(x - .32, .53, z), (x + .32, .53, z)], .06, OLEO, seg=10); m.tube([(x - .3, 1.55, z + 1.0), (x, .95, z)], .05, GEARW, seg=8); m.tube([(x * .4, 1.5, z), (x, 1.0, z)], .045, GEARW, seg=8)
            for d in (1, -1):
                with m.at((x + d * .29, .55 - .04, z), (0, 0 if d > 0 else math.pi, 0)): awheel(m, .55, .32, .045, detail=d > 0)
            # doors hang from the edge of the well
            with m.at((1.47, .80, z), (0, math.pi / 2, 0)):
                with m.at((0, 0, 0), (-.16, 0, 0)): door(m, [(-1.15, .46), (1.15, .46), (1.05, -.22), (.8, -.34), (-.8, -.34), (-1.05, -.22)], .035, PL, PRIMER)
        m.lathe([(0, 0), (.10, 0)], GAP, (0, 1.0, z), seg=8)
    for s in m.sides(): # outriggers behind the outer pods
        x = 12.4; z = W.le(x) - 3.4; y = W.pt(.7, x, -1).y; dn = .11 if s < 0 else .02; oleo(m, (x, y + .1, z), (x, .36 - dn, z), .065, 1, .6) # the leg on the lower side has sunk further out; m.tube([(x, y, z + 1.0), (x, y - 1.3, z)], .035, GEARW, seg=8)
        with m.at((x + .02, .34 - dn, z)): awheel(m, .36, .20, .03)
        m.plate([(-.30, 0), (.30, 0), (.24, -1.1), (-.24, -1.1)], .03, OD, (x + .22, y - .02, z), (0, math.pi / 2, 0))
def bay(m):
    """Bomb bay between z -3.2 and 5.4: racks, ribs, doors."""
    for z in rows2(-3.0, 5.2, .55 if not m.lod else 2.2):
        for s in (1, -1): m.box(.10, 1.5, .05, PRIMER, (s * .98, 1.95, z), b=0)
        m.box(2.0, .10, .05, PRIMER, (0, 2.60, z), b=0)
    for s in m.sides():
        with m.at((1.06, .66, 1.1), (0, math.pi / 2, 0)):
            with m.at((0, 0, 0), (-.10, 0, 0)):
                m.box(8.2, .86, .04, PL, b=.01)
                for i in range(0 if m.lod else 14): m.box(.05, .78, .05, PRIMER, (-3.9 + i * .6, 0, -.035), b=0)
                for y in (-.36, .36): m.box(8.0, .05, .05, PRIMER, (0, y, -.035), b=0)
        if m.lod: continue
        for z in (4.2, 1.1, -2.0): m.tube([(1.02, .75, z), (.88, 1.55, z)], .028, OLEO, seg=8)
        for z in (3.4, .2): m.box(.12, .9, 2.4, STEEL, (.42, 2.05, z), b=.02); [m.box(.10, .06, .12, IRON, (.33, 1.72 + q * .32, z + e), b=0) for q in range(3) for e in (-.8, 0, .8)]
        m.tube([(.86, 2.45, -3), (.84, 2.40, 1), (.86, 2.45, 5.2)], .05, ALU, seg=8); m.tube([(.90, 2.3, -3), (.90, 2.28, 5.2)], .025, RED, seg=6)
def cockpit(m):
    G = mat(0x4a4e44, .8, .1, 0, .6); deck(m, SC, 3.35, 13.9, 17.4, .1, DARKIN); bulk(m, SC, 13.8, .1, DARKIN); m.box(1.7, .5, .4, G, (0, 3.80, 16.85), (.35, 0, 0), b=.05); m.box(.4, .35, 1.0, G, (0, 3.6, 16.1), b=.04)
    for s in (1, -1):
        with m.at((s * .58, 3.40, 15.7)): soft(m, .48, .14, .5, OD2, (0, .34, 0)); soft(m, .48, .85, .13, OD2, (0, .80, -.26), (-.12, 0, 0)); soft(m, .3, .22, .12, RED, (0, 1.32, -.33)); m.tube([(-.14, .66, .5), (-.12, .54, .52), (.12, .54, .52), (.14, .66, .5)], .02, BLACK, seg=8); m.tube([(0, 0, .6), (0, .54, .52)], .03, BLACK, seg=8)
def cuts():
    C = []; z = lambda x, y: SC.zat(x, y, 13.5, 20)
    for s in (1, -1):
        for P in ([(.045, 4.02), (.56, 4.0), (.52, 4.72), (.045, 4.80)], [(.635, 4.0), (1.02, 3.97), (.94, 4.52), (.60, 4.69)]): M, o = pane(SC, [Vector((s * q.x, q.y, q.z)) for q in (z(*a) for a in P)], .05); C.append(Cut(M, o, .10, BLACK, GLAZ))
        for P in ([(16.72, 4.0), (16.12, 4.0), (16.0, 4.58), (16.38, 4.52)], [(15.98, 4.0), (15.35, 4.0), (15.4, 4.56), (15.86, 4.60)]): M, o = pane(SC, [(a, b, s) for a, b in P], .06); C.append(Cut(M, o, .10, BLACK, GLAZ))
    return C
def well(z0, z1, w, d, mt=BAY):
    """Opening in the belly."""
    M = basis(Vector((0, 1.05, (z0 + z1) / 2)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))); return Cut(M, rr(w, z1 - z0, .12, 3), d, mt, None, .5, DARKIN)
def make(lod, belly=False, cut=None):
    m = Model('bomber', None, lod); q = 2 if lod else 1; dy = -1.1 if belly else 0
    Zs = sorted({19.99 - 7 * (i / (18 // q)) ** 1.8 for i in range(18 // q + 1)} | set(rows2(12.99, 0, 1.0 * q)) | set(rows2(0, -20, 1.0 * q)))
    C = cuts() + ([] if belly else [well(7.7, 10.3, 2.7, .55), well(-8.3, -5.7, 2.7, .55), well(-3.1, 5.3, 2.1, 1.7)])
    with m.at():
        fuselage(m, SC, Zs, 48, SKIN, C, inner=DARKIN, T=.08, izs=(13.6, 99), icut=C[:8]); cockpit(m)
        for s in m.sides():
            k = cut if s > 0 else None; halfwing(m, s, k)
            for x in (6.4, 12.4):
                if not k or x < k - 1.5: pod(m, x)
            t = wskin(TP); wingpart(m, TP, .4, 8.1, 0, .68, t, ns=6, nx=8); wingpart(m, TP, 1.4, 7.9, .70, 1, t, ns=4, nx=4, rot=.16); m.tube([TP.pt(.02, 8.06, 1), TP.pt(.4, 8.2, 1, -.03), TP.pt(.99, 8.08, 1)], [.04, .07, .02], OD, seg=8); wicks(m, TP, (5, 6.2, 7.6), rot=.16, x0=.7)
            # chin sensor blisters, side scoops
            with m.at((.52, 1.86, 18.25), (.25, 0, 0)): m.sph(.36, OD, (0, 0, 0), s=(.95, .8, 1.5), seg=20); m.sph(.20, mat(0x0a0c0e, .06, .3), (0, -.03, .44), seg=16); m.tor(.215, .02, OD2, (0, -.03, .45), axis='z', seg=20, seg2=6)
            if not lod: pitot(m, SC.fr(17.6, 2.7, 1))
            with frame(m, SC.fr(8.2, 4.35, 1)): m.box(.7, .26, .20, OD, b=.05); m.box(.02, .18, .14, GAP, (-.35, 0, .02), b=0)
        w = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=FIN.uv); wingpart(m, FIN, 0, 7.6, 0, .76, w, ns=7, nx=9); wingpart(m, FIN, .7, 7.4, .775, 1, w, ns=5, nx=4, rot=-.12); wingpart(m, FIN, 0, .66, .75, 1, w, ns=1, nx=4); m.tube([FIN.pt(.01, 7.55, 1), FIN.pt(.4, 7.72, 1, -.05), FIN.pt(1, 7.58, 1)], [.06, .12, .04], OD, seg=8); wicks(m, FIN, (4, 5.5, 7), rot=-.12, x0=.77)
        solid(m, [[(-.16, SC.top(z) - .1, z), (-.05, SC.top(z) + h * .6, z), (0, SC.top(z) + h, z), (.05, SC.top(z) + h * .6, z), (.16, SC.top(z) - .1, z)] for z, h in ((-8.4, .01), (-10.4, .12), (-12, .32), (-13.4, .80), (-14.2, 1.35))], but(w, uv=lambda p, n, c: SK.wing_uv('fin', .03 + (p[1] - 4.9) * .02, .3 + (-8 - p[2]) * .05)))
        # tail position: turret with two stub barrels, warning radar
        m.sph(.58, OD2, (0, 3.86, -19.95), s=(1, 1, .8), seg=20); m.cyl(.34, .3, BLACK, (0, 3.80, -20.35), axis='z', seg=16); [m.tube([(x, 3.80, -20.4), (x, 3.80, -21.0)], .04, IRON, seg=8) for x in (-.16, .16)]; m.lathe([(0, .5), (.16, .42), (.24, .2), (.26, 0)][::-1], BLACK, (0, 4.42, -20.0), (0, math.pi, 0), seg=14, axis='z')
        for z in (12.2, 4.0, -3.2): antenna(m, (0, SC.top(z) - .02, z), .42, .36, OD)
        beacon(m, (0, SC.top(1), 1)); m.tube([(0, 5.24, 11.2), (0, 4.7 + 5.4, FIN.le(5.4) + .02)], .022, BLACK, seg=5) if not lod else None
        t = mat(0xcfc6a6, .75, 0, 0, .9)
        for lay, no in ((None, '08'),) if not belly else (('n:0', '12'), ('n:1', '23')): # n:* = one number per copy, the game shows one of them
            tn = mat(0xcfc6a6, .75, 0, 0, .9, lay or 'trim')
            for s in (1, -1):
                letters(m, no, 1.15, tn, onskin(SC, 13.0, 3.45, s), STENCIL, cut=.2, res=2); letters(m, '78-01' + no, .42, tn, onskin(SC, -10.6, 4.1, s), STENCIL, res=1) if not lod else None
                def tail(x, h, s=s): sp = 5.2 + h; p = FIN.pt(clamp((FIN.le(sp) - (-18.3 - s * x)) / FIN.ch(sp), .02, .98), sp, -s, .012); return p, Vector((s, 0, 0))
                letters(m, no, 1.3, tn, tail, STENCIL, cut=.3, res=2)
        stencils(m, SC, [(14.8, 2.75, 'XİLAS · KƏS'), (7.0, 2.25, 'DİQQƏT · OKSİGEN'), (-3.4, 2.4, 'BURAYA BASMA'), (-10.6, 2.9, 'HİDRAVLİKA')], t, .13)
        if belly:
            for s, z in ((1, 9.2), (-1, 8.6), (1, -6.4)): # crushed doors squeezed out from under the belly
                m.plate([(-1.1, 0), (1.1, .05), (1.0, .55), (-.8, .62)], .035, PL, (s * 1.86, 1.16, z), (-1.1, s * math.pi / 2, 0), b=.006)
        else: gears(m); bay(m)
        if not lod:
            colhull(m, SC, [-19.9, -14, -8, 8, 14, 17, 18.8, 19.9], 8); wingpart(m, FIN, 0, 7.6, 0, 1, COL, ns=1, nx=2)
            for s in m.sides():
                k = cut if s > 0 else None; wingpart(m, W, 1.2, k or 20.9, 0, 1, COL, ns=2, nx=3); wingpart(m, TP, .4, 8.1, 0, 1, COL, ns=1, nx=2)
                for x in (6.4, 12.4):
                    if not k or x < k - 1.5: z = W.le(x) + .85; y = W.y(x) - 1.28; m.box(2.2, 1.05, 3.5, COL, (x, y, z), b=0); m.box(.2, 1.2, 3.4, COL, (x, y + .8, z - 1.4), b=0)
                if not belly:
                    for z in (9., -7.): m.box(1.0, 1.1, 1.05, COL, (.88, .56, z), b=0); m.box(.12, .9, 2.4, COL, (1.55, .75, z), b=0)
                    m.box(.12, .95, 8.3, COL, (1.06, .66, 1.1), b=0); m.box(.3, 3.2, .6, COL, (12.42, 1.6, W.le(12.4) - 3.4), b=0)
    L = finish(m, bleached, reach=1.8, ground=-dy)
    for v in L.values(): v['pos'] = v['pos'] + np.array([0, dy, 0]) # belly on the ground
    return L
