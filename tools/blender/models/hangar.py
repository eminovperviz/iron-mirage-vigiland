"""Arched hangar, 30 wide, 34 deep (along z), 12.5 high. Origin on the ground in the centre. Cars drive through along z: the opening is 15.3 wide between
the door leaves, 7.6 high. The number boards over the doors are layer 'skin:board' (uv 0..1): map them to signs.CELLS hangar3 / hangar8."""
from build_parts import *
VIEWS = [((21, 3.5, 36), (0, 5.4, 6), 50), ((-7, 1.8, 30), (6, 5.0, 4), 58), ((2.5, 2.0, 16.6), (-2, 4.6, -6), 72), ((-27, 9, -20), (0, 6, 0), 52), ((10.5, 1.8, 24.5), (11.5, 3.2, 17), 52), ((6, 1.7, -2), (14, 1.6, 3), 66)]
CELL = 'hangar3'
W, D, H = 30., 34., 12.5; DW, DH = W * .36, H * .62
TA = np.linspace(0, math.pi, 400); LX, LY = np.cos(TA) * W / 2, np.sin(TA) ** .82 * H; LS = np.concatenate([[0], np.cumsum(np.hypot(np.diff(LX), np.diff(LY)))])
def arch(t, d=0.): # t 0 (+x foot) .. 1 (-x foot), d inwards
    a = math.pi * t; return math.cos(a) * (W / 2 - d), max(0., math.sin(a)) ** .82 * (H - d)
def top(x, d=0.): return (max(0., 1 - (x / (W / 2 - d)) ** 2) ** .5) ** .82 * (H - d)
def roofuv(p, n, c): # ribs run round the arch
    return p[2] / 2.8, float(np.interp(math.atan2((max(0., p[1]) / H) ** (1 / .82), p[0] / (W / 2)), TA, LS)) / 2.8
skin = lambda c: tex('corrugated', c, G=1., uv=roofuv)
OUTS = [skin(c) for c in (0xf0ece2, 0xded8cc, 0xe6d9c4, 0xcfc9be)]; RST = skin(0xd8a888); INS = skin(0xd2cdc0); STL = mat(0x4f5b60, .55, .5); STR = mat(0x5a4a40, .7, .35, 0, 1.2); CO = tex('concrete', 0xf6f0e4, 2.3); GAB = tex('corrugated', 0xe8e1d2, 2.8); GABI = tex('corrugated', 0xa8a498, 2.8); FIB = mat(0xc9cfae, .35, 0, .12, .4, 'glass')

def roof(m, R):
    nz, nr = (8, 13) if m.lod else (16, 13); dz = D / nz; miss = {(3, 4), (9, 8), (12, 3), (13, 3), (6, 10)}; bent = {(4, 4), (11, 9), (1, 7), (14, 5)}
    for i in range(nz):
        for j in range(nr):
            z0, z1 = -D / 2 + i * dz, -D / 2 + (i + 1) * dz; k = (i, j)
            if not m.lod and k in miss: continue
            sky = j in (3, 9) and (i // (1 if m.lod else 2)) % 2 == 1; o = R.uniform(0, .02); mt = FIB if sky else RST if R.random() < .07 else R.choice(OUTS); lift = .0
            if not m.lod and k in bent: lift = R.uniform(.35, .7)
            up = 1 if j < nr / 2 else -1 # the lower edge lies over the sheet below
            def f(u, v, j=j, o=o, z0=z0, z1=z1, lift=lift, s=R.choice((0, 1))):
                t = (j + v) / nr; x, y = arch(t); low = (1 - v) if j + .5 < nr / 2 else v; q = o + .035 * low; e = lift * max(0, (u if s else 1 - u) - .35) ** 2 * low ** 1.5 * 2.2; a = math.pi * t; nx, ny = math.cos(a), math.sin(a); return x + nx * (q + e), y + ny * (q + e), lerp(z0 - .03, z1 + .03, u)
            n = 1 if m.lod else 4 if lift else 1; sheet(m, lambda u, v: f(1 - u, v), n, 2 if not lift else 4, mt, None if sky else INS, .03)
            if sky: sheet(m, lambda u, v: (lambda p: (p[0] * .997, p[1] * .997, p[2]))(f(u, v)), 1, 2, mt)
    # verge flashings, ridge cap
    for e in (-1, 1): m.tube([(*arch(t / 26, -.05), e * (D / 2 + .02)) for t in range(27)], .11, STL, seg=5 if m.lod else 6, straight=True)
    n = 6 if m.lod else 17
    for i in range(n):
        for s in (-1, 1): z = -D / 2 + (i + .5) * D / n; bx(m, .55, .02, D / n + .04, mat(0xa8a69c, .5, .6), (s * .26, H + .08, z), (0, 0, -s * .06), b=0)
    for i in range(5):
        with m.at((0, H + .02, -D / 2 + 4 + i * 6.5)):
            bx(m, 1.4, .22, 2.0, STL, (0, .1, 0)); bx(m, 1.1, .5, 1.75, mat(0x3a4043, .7, .3), (0, .38, 0), b=0); [louvre(m, 1.65, .42, (s * .57, .42, 0), (0, s * math.pi / 2, 0), GALV, 5) for s in (-1, 1)]
            for s in (-1, 1): bx(m, .86, .03, 2.1, mat(0x9c9a90, .5, .6), (s * .38, .78, 0), (0, 0, -s * .32), b=0)
            [m.plate([(-.6, .62), (.6, .62), (0, .86)], .03, STL, (0, 0, s * .9)) for s in (-1, 1)]
def frame(m):
    N = 9; Z = [-D / 2 + .3 + i * (D - .6) / (N - 1) for i in range(N)]; n = 8 if m.lod else 18
    for z in Z:
        A = [(*arch(lerp(.012, .988, i / n), .26), z) for i in range(n + 1)]; B = [(*arch(lerp(.012, .988, i / n), .95), z) for i in range(n + 1)]
        for L, w in ((A, .10), (B, .10)): m.tube(L, w / 1.41, STL, seg=5 if m.lod else 4, straight=True, cap=False)
        for i in range(n): bar(m, A[i] if i % 2 else B[i], B[i + 1] if i % 2 else A[i + 1], .05, .05, STL, (0, 0, 1))
        for s in (0, 1): p = Vector(A[-s]) * .5 + Vector(B[-s]) * .5; bx(m, 1.0, .9, .5, CO, (math.copysign(W / 2 - .55, p.x), .45, z), b=.04, seg=2); m.box(.9, .04, .4, STR, (math.copysign(W / 2 - .6, p.x), .92, z), b=0)
    for j in (range(1, 13, 2) if m.lod else range(0, 14)):
        x, y = arch(lerp(.03, .97, j / 13), .14); a = math.pi * lerp(.03, .97, j / 13); m.box(.12, .07, D - .3, STL, (x, y, 0), (0, 0, a), b=0)
    for s in (-1, 1): # sill wall
        bx(m, .5, .85, D - .1, CO, (s * (W / 2 - .12), .42, 0), b=.05, seg=2)
        if not m.lod:
            for i in (0, 7): # wind bracing rods in the end bays
                for t0, t1 in ((.04, .18), (.18, .04), (.18, .34), (.34, .18)):
                    a, b = arch(t0, .3), arch(t1, .3); m.tube([(a[0] * s, a[1], Z[i]), (b[0] * s, b[1], Z[i + 1])], .014, STL, seg=4, cap=False)
    # hoist rail with an electric hoist
    y = arch(.5, .95)[1] - .02; ibeam(m, (0, y - .16, Z[1]), (0, y - .16, Z[7]), .30, .16, YEL); [bx(m, .2, .02, .2, STL, (0, y, z)) for z in Z[1:8]]
    if m.lod: m.cyl(.17, .9, YEL, (0, y - .65, 5.2), axis='z', seg=12)
    else:
      with m.at((0, y - .33, 5.2)):
        for s in (-1, 1): bx(m, .02, .34, .5, DARK, (s * .11, .06, 0)); [m.cyl(.06, .03, IRON, (s * .08, .09, q), axis='x', seg=10) for q in (-.15, .15)]
        bx(m, .24, .04, .4, DARK, (0, -.12, 0)); m.cyl(.17, .75, YEL, (0, -.32, 0), axis='z', seg=18); m.cyl(.13, .2, DARK, (0, -.32, .45), axis='z', seg=14); bx(m, .2, .24, .18, PAINTG, (.2, -.32, -.2)); sign(m, 'stripes', .5, .1, (.176, -.32, .08), (0, math.pi / 2, 0), box=.004, lip=0, back=False)
        [m.box(.012, 1.5, .012, IRON, (q, -1.2, 0), b=0) for q in (-.03, .03)]; bx(m, .14, .2, .1, YEL, (0, -2.0, 0), b=.02); m.tube([(0, -2.1, 0), (0, -2.2, 0), (.09, -2.28, 0), (.08, -2.42, 0), (-.03, -2.46, 0), (-.09, -2.37, 0)], .025, IRON, seg=7); m.tube([(.2, -.42, -.2), (.35, -1.6, -.3), (.35, -3.4, -.3)], .012, RUBBER, seg=5); bx(m, .09, .22, .07, YEL, (.35, -3.5, -.3), b=.015)
    for i in (1, 5) if m.lod else (1, 3, 5, 7): # high-bay lamps
        for s in (-1, 1):
            x = s * 5.4; yy = top(x, .95); m.box(.02, 1.0, .02, DARK, (x, yy - .5, Z[i]), b=0); on = (i, s) not in ((3, 1), (7, -1))
            with m.at((x, yy - 1.0, Z[i]), (0, 0, .0 if on else .25)): m.lathe([(.40, -.42), (.41, -.40), (.30, -.22), (.14, -.08), (.12, .06), (.001, .10)], mat(0x3b4a48, .4, .3), seg=20); m.lathe([(.39, -.41), (.28, -.23), (.001, -.14)][::-1], PAINTW, seg=20); m.sph(.13, but(LAMP, E=6 if on else 0), (0, -.24, 0), seg=10)
def gable(m, e, R):
    with m.at((0, 0, e * D / 2), (0, 0 if e > 0 else math.pi, 0)):
        Xs = lines(-W / 2, W / 2, [-DW, DW] + [arch(i / 26)[0] for i in range(1, 26)], 3); Ys = [0, .9, 2.6, 4.4, 6.1, DH, 9.4, 11., 14] if not m.lod else [0, 4, DH, 10.5, 14]
        for z, mt, fl in ((0, GAB, False), (-.14, GABI, True)):
            bm = bmesh.new()
            for a, b in zip(Xs, Xs[1:]):
                ta, tb = top(a), top(b)
                for y0, y1 in zip(Ys, Ys[1:]):
                    if abs((a + b) / 2) < DW and y1 <= DH + 1e-6: continue
                    P = [(a, min(y0, ta)), (b, min(y0, tb)), (b, min(y1, tb)), (a, min(y1, ta))]; q = []
                    for p in P:
                        if not q or (abs(p[0] - q[-1][0]) + abs(p[1] - q[-1][1])) > 1e-4: q.append(p)
                    if len(q) > 2 and abs(sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1]))) > 1e-4: V = [bm.verts.new((p[0], p[1], z)) for p in q]; bm.faces.new(V[::-1] if fl else V)
            m.add(bm, mt)
        # frame behind the sheeting
        for x in (-5.4, 0, 5.4): ibeam(m, (x, DH + .2, -.28), (x, top(x) - .4, -.28), .16, .12, STL, up=(0, 0, 1))
        for y in (2.2, 4.4, 6.6):
            for s in (-1, 1): w = (top(0), 0)[0] and next(x for x in np.arange(15, 9, -.05) if top(x) > y + .2); channel(m, (s * DW, y, -.2), (s * w, y, -.2), .14, .06, STL)
        for y in (9.2, 10.7): w = next(x for x in np.arange(15, 0, -.05) if top(x) > y + .2); channel(m, (-w, y, -.2), (w, y, -.2), .14, .06, STL)
        # jambs, header, rails
        for s in (-1, 1):
            bx(m, .5, DH, .6, pm(0x8e9c9c, 2.6), (s * DW, DH / 2, 0), b=.03, seg=2); bx(m, .7, .5, .8, CO, (s * DW, .22, 0), b=.05, seg=2); sign(m, 'stripes', .5, 1.5, (s * DW, 1.3, .306), box=.004, lip=0, back=False); boltrow(m, (s * DW - .17, 2.6, .305), (s * DW - .17, 7.2, .305), 7, .02); boltrow(m, (s * DW + .17, 2.6, .305), (s * DW + .17, 7.2, .305), 7, .02)
        bx(m, W * .74, .5, .5, pm(0x8e9c9c, 2.6), (0, DH + .1, 0), b=.03, seg=2)
        if not m.lod: [m.plate([(-.18, -.2), (.18, -.2), (.18, .2), (-.18, .2)], .02, STL, (x, DH + .1, .262)) for x in np.arange(-9.6, 9.7, 2.4)]
        ibeam(m, (-12.45, DH - .02, .52), (12.45, DH - .02, .52), .16, .14, STL); bx(m, 25.2, .03, .62, mat(0x8d8a80, .5, .5), (0, DH + .20, .55), (.10, 0, 0), b=0); [bar(m, (x, DH + .18, .1), (x, DH + .02, .5), .05, .1, STL) for x in np.arange(-12, 12.1, 3)]
        bx(m, 25.4, .03, .16, STL, (0, .008, .52), b=0); m.box(25.4, .045, .03, IRON, (0, .02, .52), b=0)
        # sliding leaves, parked open
        for s in (-1, 1):
            c = tex('corrugated', 0xa9cdc6 if e > 0 else 0xe0b48c, 2.8); w, h = 4.7, DH - .28; tilt = .012 if s * e > 0 else 0
            with m.at((s * 10.0, .10, .52), (0, 0, tilt)):
                F = pm(0x6f9690 if e > 0 else 0xa87450, 2.6); y1 = h - 1.35
                m.box(w - .1, y1 - .1, .06, c, (0, y1 / 2 + .05, 0), b=0)
                for x in (-w / 2 + .07, w / 2 - .07): bx(m, .14, h, .13, F, (x, h / 2, 0), b=.015)
                for y in (.09, h * .40, y1 + .05, h - .07): bx(m, w - .28, .16, .12, F, (0, y, 0), b=.015)
                for a, b in (((-w / 2 + .1, .15), (w / 2 - .1, h * .38)), ((-w / 2 + .1, h * .42), (w / 2 - .1, y1))): bar(m, (a[0], a[1], -.05), (b[0], b[1], -.05), .08, .05, F, (0, 0, 1)); bar(m, (a[0], a[1], .05), (b[0], b[1], .05), .08, .05, F, (0, 0, 1))
                gw = (w - .28) / 5
                for i in range(5): # glazed strip
                    x = -w / 2 + .14 + (i + .5) * gw; i and bx(m, .06, 1.1, .08, F, (x - gw / 2, h - .7, 0)); bk = R.random() < .3
                    if bk and not m.lod:
                        with m.at((x, h - .7, 0)): shards(m, gw, 1.1, R)
                    elif not bk: m.box(gw, 1.12, .01, PANE, (x, h - .7, 0), b=0)
                if s < 0: # wicket door
                    for z in (.045,): bx(m, .95, 2.05, .05, F, (.9, 1.25, z), b=.012); bx(m, .7, .8, .06, c, (.9, 1.75, z + .01), b=0); bx(m, .7, .8, .06, c, (.9, .75, z + .01), b=0); bx(m, .05, .22, .04, GALV, (1.27, 1.2, .09), b=.006); m.tube([(1.27, 1.25, .1), (1.27, 1.25, .15), (1.15, 1.25, .15)], .012, GALV, seg=6); [m.cyl(.018, .14, GALV, (.42, y, .08), seg=8) for y in (.5, 1.25, 2.0)]
                else: sign(m, 'caution', 1.5, .75, (-.2, 2.2, .075), box=.02, lip=.02, back=False)
                m.tube([(s * -w / 2 + s * .22, 1.0, .06), (s * -w / 2 + s * .22, 1.0, .14), (s * -w / 2 + s * .22, 1.5, .14), (s * -w / 2 + s * .22, 1.5, .06)], .016, GALV, seg=6, straight=True)
                for x in (-1.7, 1.7): m.cyl(.13, .06, IRON, (x, .0, 0), axis='z', seg=14); bx(m, .3, .2, .10, STL, (x, .12, 0)) ; bx(m, .12, .34, .03, STL, (x, h + .08, .09)); m.cyl(.07, .04, IRON, (x, h + .13, .055), axis='z', seg=10)
        # number board, lamps, round louvre
        sign(m, None, 9.0, 2.25, (0, 9.75, .24), box=.10, lip=.09, layer='skin:board', E=.12)
        for x in (-3.4, 0, 3.4): bx(m, .08, 2.6, .14, STL, (x, 9.75, .06))
        for x in (-3.3, 0, 3.3): barnlamp(m, (x, 11.05, .0), reach=1.25, up=.5, s=1.25)
        m.lathe([(.46, .0), (.46, .06), (.40, .08), (.38, .03), (.001, .02)], STL, (0, 11.82, 0), seg=22, axis='z'); [m.box(2 * math.sqrt(.15 - y * y) if y * y < .15 else .1, .02, .06, GALV, (0, 11.82 + y, .05), (.6, 0, 0), b=0) for y in (-.27, -.18, -.09, 0, .09, .18, .27)] if not m.lod else None

def kit(m):
    q = math.pi / 2
    if m.lod: # plain stand-ins
        for s in (-1, 1):
            for w, h, d, c, x, y, z in ((.8, .12, 3., 0x7a5a3c, 13.55, .92, -6), (.7, .7, .6, 0x4c5a58, 13.55, .5, -7), (.03, 1., 3., 0x5f6a58, 13.95, 1.65, -6), (.6, 1.45, 1.2, 0xa22e1c if s > 0 else 0x2f5a6a, 13.4, .75, 6), (.62, .5, 2.3, 0x6e5538, 13.6, .5, 1.4), (.62, .5, 2.3, 0x7a6a58, 13.6, 1.3, 1.4), (.62, .4, 2.3, 0x5b6a4a, 13.6, 2.0, 1.4)): m.box(w, h, d, mat(c, .6, .1), (s * x, y, z), b=0)
            m.cyl(.5, 1.0, RUBBER, (s * 13.3, .5, 10.2), seg=20); m.cyl(.3, .88, mat(0x3f6a72 if s > 0 else 0x9a4a2a, .5, .3), (s * 13.5, .44, 13.3), seg=16); m.cyl(.3, .88, mat(0x9a4a2a if s > 0 else 0x6d705c, .5, .3), (s * 13.0, .44, 13.7), seg=16)
        m.cyl(.29, 1.4, mat(0x3f6a5a, .45, .3), (13.5, .5, -10.6), axis='z', seg=16); m.lathe([(.62, -.1), (.62, .1), (.3, .2), (.05, .6), (.001, .6)], mat(0x54585a, .5, .7), (-13.3, 1.25, -11), (0, 1.1, 0), seg=18, axis='z'); m.box(1.6, 1.2, .04, PAINTR, (11.9, 1.55, -D / 2 + .22), b=0); return
    for s in (-1, 1):
        workbench(m, (s * 13.55, 0, -6), -s * q); toolchest(m, (s * 13.4, 0, 6), -s * q, mat(0xa22e1c if s > 0 else 0x2f5a6a, .4, .2))
        for i in range(3 if s > 0 else 2): tyre(m, .5, .31, i * .31, 14, (s * 13.3 + .05 * (i % 2), 0, 10.2), seg=20)
    fireboard(m, (11.9, 0, -D / 2 + .22)); tyre(m, .5, .31, 0, 14, (13.75, .5, 8.9), (0, 0, 1.35), seg=20)
    rack(m, (13.6, 0, 1.5), -q, seed=4); rack(m, (-13.6, 0, 1.2), q, seed=9); rack(m, (-13.6, 0, 3.8), q, seed=12); compressor(m, (13.5, 0, -10.6), -q); aeroengine(m, (-13.3, 0, -11), 1.1)
    for x, z, c in ((-13.5, 13.3, 0x9a4a2a), (-12.95, 13.7, 0x3f6a72), (-13.6, 14.0, 0x6d705c), (13.6, 13.2, 0x3f6a72), (13.1, 13.7, 0x9a4a2a), (13.5, -13.6, 0x8d8a80)): drum(m, (x, 0, z), c)
    bx(m, 1.0, 1.7, .35, mat(0x6b7a78, .5, .3), (-12.2, 1.6, -D / 2 + .36), b=.02); sign(m, 'fire', .3, .18, (-12.2, 2.0, -D / 2 + .54), box=.003, lip=0, back=False); conduit(m, [(-12.2, 2.45, -D / 2 + .3), (-12.2, 7.0, -D / 2 + .3), (-10.4, 8.6, -D / 2 + .3), (0, 8.6, -D / 2 + .3)], .03)
    with m.at((-14.0, 0, 8.2), (0, q, -.0)): # step ladder leaning on the wall
        for s in (-1, 1): bar(m, (s * .22, 0, .6), (s * .17, 4.2, -.42), .05, .09, WOODG)
        [m.box(.4, .035, .05, WOODG, (0, .35 + i * .33, .6 - (.35 + i * .33) * .243), b=0) for i in range(12)]
def make(lod):
    m = Model('hangar', None, lod); R = random.Random(5); roof(m, R); frame(m); gable(m, 1, R); gable(m, -1, R); kit(m)
    n = 14
    for d, fl in ((0, False), (.45, True)):
        f = lambda u, v: (*arch(v, d), (u - .5) * D * (1 if fl else -1)); sheet(m, f, 1, n, COL)
    for e in (-1, 1):
        z0, z1 = e * (D / 2 - .16), e * (D / 2 + .02); P = [x for x in np.linspace(-DW, DW, 9)]; hull(m, [(x, y, z) for x in P for y in (DH - .12, top(x)) for z in (z0 - e * .1, z1 + e * .25)])
        for s in (-1, 1):
            for a, b in ((DW - .25, 12.4), (12.4, 14.0), (14., 14.95)): hull(m, [(s * x, y, z) for x in (a, b) for y in (0, max(.3, top(x))) for z in (z0 - e * .15, z1 + e * .28)])
            colbox(m, 4.7, DH - .1, .2, (s * 10.0, DH / 2, e * (D / 2 + .52)))
    for s in (-1, 1): colbox(m, 1.0, .95, D - .1, (s * (W / 2 - .5), .47, 0)); colbox(m, .9, 1.1, 3.1, (s * 13.55, .55, -6)); colbox(m, .8, 1.5, 1.3, (s * 13.4, .75, 6)); colbox(m, .95, 1.24, .95, (s * 13.3, .62, 10.2)); colbox(m, .8, .9, 1., (s * 13.4, .45, 13.6))
    colbox(m, .7, 2.3, 2.5, (13.6, 1.15, 1.5)); colbox(m, .7, 2.3, 5.1, (-13.6, 1.15, 2.5)); colbox(m, .7, 1.2, 1.6, (13.5, .6, -10.6)); colbox(m, 1.3, 1.9, 1.3, (-13.3, .95, -11))
    return m.build(rays=20, reach=1.8)
