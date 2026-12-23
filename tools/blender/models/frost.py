"""Old Man Frost: a sixties step-van that sells ice cream and trouble."""
from parts import *
from hornet import Lite, Coach, LIGHT, finish, pod, rivets, sweep, rpoly, rrect, FLAT
A = dict(z0=-2.66, z1=2.66, y1=2.62, w=1.2)
F = dict(x=.94, z=1.72, r=.42, w=.27); R = dict(x=.94, z=-1.55, r=.42, w=.32)
VIEWS = [((5.4, 2.4, 7.4), (0, 2.05, 0), 42), ((-5.6, 2.8, -7.2), (0, 2.05, 0), 42), ((7.6, 1.5, 0), (0, 1.6, 0), 42), ((2.0, 1.25, 4.9), (.1, 1.1, 1.8), 36)]
PINK = mat(0xe88aa4, .30, .1, 0, .7); CREAM = mat(0xf3ecdc, .38, 0, 0, .7); MINT = mat(0x8ed3c2, .32, .05, 0, .7); BLK = mat(0x151516, .5, .1, 0, .8); ALU = mat(0xb4b7b8, .30, .9, 0, .6); RED = mat(0xd3436a, .4, 0, 0, .7); WALL = mat(0xf2eee2, .45, 0, 0, .3); BLUE = mat(0x2f86a8, .35, 0, 0, .5)
W = 1.03; YS = [.44, .58, .80, .98, 1.06, 1.105, 1.150, 1.24, 1.62, 2.02, 2.12, 2.20]
face = keys((.44, 2.45), (.58, 2.52), (.80, 2.555), (.98, 2.545), (1.06, 2.47), (1.105, 2.27), (1.150, 1.93), (1.24, 1.875), (2.02, 1.665), (2.12, 1.660), (2.20, 1.62), (2.285, 1.52), (2.325, 1.40), (2.36, 1.20)); back = keys((.44, .02), (.58, 0), (2.12, 0), (2.20, .025), (2.285, .11), (2.325, .21), (2.36, .36))
bow = lambda x, y: lerp(.10, .055, smooth(1.0, 1.25, y)) * (x / .95) ** 2
def ring(z, s, end):
    P = []; q = lambda rr: (1 - math.sqrt(max(0, 1 - (1 - clamp(s / rr)) ** 2))) * rr * .8 if end else 0
    ins = lambda y: q(lerp(.24, .13, smooth(1.0, 1.22, y)) if end > 0 else .15); drop = q(.12) * .7 if end else 0
    side = lambda y: W - .020 * smooth(.80, .44, y) - .028 * smooth(1.2, 2.05, y) - .03 * smooth(2.05, 2.20, y)
    wb = side(.44) - ins(.44); P = [(0, .43), (.28, .43), (.54, .43), (.74, .43), (.90 if not end else min(.90, wb - .05), .43), (wb, .44)] + [(side(y) - ins(y), y) for y in YS[1:]] + [(side(2.2) - .075 - ins(2.2), 2.285 - drop * .5), (.72, 2.328 - drop), (.48, 2.348 - drop), (.24, 2.358 - drop), (0, 2.361 - drop)]
    f = lambda x, y: face(y) - bow(x, y) if end > 0 else -2.52 + back(y) + .03 * (x / .95) ** 2
    return [(x, y, z) if not end else (x, y, f(x, y) - end * s) for x, y in P]
def shell(m):
    S = [0, .045, .14, .34]; rings = [ring(0, s, -1) for s in S] + [ring(z, 9, 0) for z in (-1.7, -.8, .0, .62)] + [ring(0, s, 1) for s in S[::-1]]; UN = mat(0x1a1a1a, .9, .1, 0, .6)
    def cap(end, c, r, p): x, y, z = p; return (x, y, face(y) - bow(x, y)) if end == 'F' else (x, y, -2.52 + back(y) + .03 * (x / .95) ** 2)
    def label(k, j):
        if k == 'F': return but(PAINT, region='T') if j[1] in (4, 5) else PAINT
        return UN if k != 'B' and j < 5 else PAINT
    def crease(k, j, d):
        if k in ('F', 'B'): return .8 if d == 'u' and j[1] == 0 else .45 if k == 'F' and d == 'u' and j[1] in (6,) else 0
        return .8 if d == 'v' and j == 5 else 0
    m.shell(rings, 5, 16, label, None, crease, cap, cuts=[(t['z'], t['r'] + .01, .515, .56, 1.5) for t in (F, R)])
    return Coach(m)
def glazing(m, C):
    for s in (1, -1):
        o = rpoly([(.030 * s, 1.300), (.850 * s, 1.300), (.800 * s, 1.985), (.030 * s, 1.985)], [.05, .11, .13, .05], 6); C.opening('F', o, .05, BLK); C.frame('F', o, CHROME, .026, .014, .010, .03); C.pane('F', o, .018)
        o = rrect(.075 * s, 1.40, .62 * s, 1.96, .09, 6); C.opening('B', o, .045, BLK); C.frame('B', o, RUBBER, .026, .010, .012, .03); C.pane('B', o, .014)
    for v in 'LR': # cab door: shut line round the wheel arch, quarter-light window, slide rail
        o = rpoly([(1.60, 1.36), (1.425, 1.965), (1.10, 1.965), (1.10, 1.36)], [.05, .09, .06, .05], 5); C.opening(v, o, .045, BLK); C.frame(v, o, CHROME, .024, .012, .010, .03); C.pane(v, o, .016); C.rail(v, [(1.375, 1.37), (1.375, 1.955)], FLAT(.020, .010, -.03), CHROME, .3, (0, 0, 1))
        arc = [(F['z'] + math.cos(a) * .585, .43 + math.sin(a) * .585) for a in np.linspace(math.pi - .15, math.pi / 2 + .02, 9)]
        C.groove(v, rpoly([(1.03, .52), (1.135, .52)] + arc + [(1.715, 1.24), (1.50, 2.045), (1.03, 2.045)], [.03, 0] + [0] * 9 + [.03, .09, .04], 4), step=.14)
        s = 1 if v == 'L' else -1; e = .86 if v == 'L' else .62; C.rail(v, [(e, 2.095), (1.44, 2.095)], [(-.016, -.004), (-.016, .022), (.010, .030), (.016, .022), (.016, -.004)], ALU, .3)
        for z in (1.12, 1.36): p, n = C.on(v, z, 2.075); m.box(.028, .055, .05, CHROME, p + n * .012, b=.006)
        p, n = C.on(v, 1.10, 1.20); m.box(.012, .055, .15, CHROME, p + n * .004, b=.005); m.box(.020, .020, .13, CHROME, p + n * .028, b=.007); m.cyl(.012, .02, CHROME, p + n * .012 + Vector((0, 0, .055)), axis='x', seg=8); m.cyl(.012, .02, CHROME, p + n * .012 - Vector((0, 0, .055)), axis='x', seg=8)
HZ0, HZ1, HY0, HY1 = -.98, .80, 1.30, 1.975
def shop(m, C):
    """Serving hatch, counter and the shop behind it."""
    o = rrect(HZ0, HY0, HZ1, HY1, .05, 5); C.opening('L', o, .07, WALL, step=.3); C.frame('L', o, CHROME, .040, .018, .012, .06, .3)
    # stainless counter with a rolled edge, brackets, napkins, tip jar
    m.box(.34, .030, 1.90, ALU, (1.165, 1.268, -.09), b=.012, seg=2); m.tube([(1.335, 1.262, .86), (1.335, 1.262, -1.04)], .020, ALU, seg=10)
    for z in (.70, -.09, -.88): m.plate([(0, 0), (.26, .0), (.26, -.03), (.05, -.22), (0, -.24)], .014, PINK, (1.035, 1.252, z)); 
    m.box(.10, .09, .13, CHROME, (1.20, 1.33, .62), b=.012); m.box(.075, .02, .10, WALL, (1.20, 1.378, .62), b=.003); m.cyl(.045, .11, but(LENS), (1.22, 1.338, .40), seg=16, b=0); m.cyl(.040, .05, COPPER, (1.22, 1.312, .40), seg=14)
    m.lathe([(.001, 0), (.035, 0), (.012, .012), (.010, .06), (.046, .09), (.058, .15), (.052, .15), (.040, .095), (.001, .085)], but(LENS), (1.20, 1.284, -.70), seg=18); m.sph(.050, mat(0xf4a9bd, .5), (1.20, 1.412, -.70), seg=14); m.sph(.042, mat(0xf3e3b0, .5), (1.20, 1.475, -.69), seg=14); m.sph(.015, mat(0xb8122a, .15), (1.20, 1.522, -.69), seg=8)
    # freezer chest with tubs behind the glass
    m.box(.52, .60, 1.76, WALL, (.70, .94, -.09), b=.02); m.box(.56, .03, 1.80, CHROME, (.70, 1.245, -.09), b=.008); m.box(.46, .02, 1.70, GAP, (.70, 1.258, -.09), b=0)
    for i, c in enumerate((0xf4a9bd, 0xf3e3b0, 0x8b5a3a, 0xa8dccb, 0xe4583c, 0xc9b4e6)):
        z = .62 - i * .285
        with m.at((.70, 1.27, z)): m.box(.40, .035, .255, ALU, b=.01); m.box(.37, .02, .225, mat(c, .6), (0, .014, 0), b=.008)
        r = random.Random(i)
        for k in range(3 if not m.lod else 1): m.sph(.075 + r.random() * .02, mat(c, .6), (.70 + (k - 1) * .10, 1.295 + r.random() * .02, z + (r.random() - .5) * .08), s=(1, .75, 1), seg=14)
        m.tube([(.70, 1.33, z), (.78, 1.42, z + .05)], .008, CHROME, seg=6)
    # back wall: shelves, cone racks, syrup bottles, menu
    m.box(.03, 1.45, 1.78, mat(0xf2c6d2, .5), (.02, 1.52, -.09), b=0); m.box(.94, 1.60, .02, WALL, (.47, 1.42, .800), b=0); m.box(1.0, 1.60, .03, WALL, (.50, 1.42, -1.00), b=0); m.box(1.0, .02, 1.84, WALL, (.50, 2.235, -.09), b=0); m.box(1.10, .04, 4.3, mat(0x9a9d9c, .5, .6), (0, .60, -.3), b=0); m.box(1.84, .04, 2.10, mat(0x9a9d9c, .5, .6), (0, .598, .10), b=0)
    for y in (1.42, 1.72): m.box(.24, .022, 1.70, ALU, (.15, y, -.09), b=.005)
    for i in range(9):
        z = .62 - i * .088; m.cyl(.034, .13, mat((0xb01c3a, 0xe0a52c, 0x5a2c18, 0x3f9a6a)[i % 4], .2), (.17, 1.494, z), seg=12); m.lathe([(.034, 0), (.012, .04), (.010, .075), (.001, .078)], CREAM, (.17, 1.557, z), seg=10)
    WAF = mat(0xc98a45, .7)
    for i in range(3 if not m.lod else 2):
        z = -.35 - i * .17
        for k in range(4 if not m.lod else 2): m.lathe([(.046, .13), (.012, 0), (.001, 0)][::-1], WAF, (.17, 1.435 + k * .045, z), seg=12)
    for i in range(7): z = .60 - i * .22; m.lathe([(.001, 0), (.042, 0), (.055, .09), (.048, .09), (.001, .02)], mat((0xe4583c, 0x58b09a, 0xf2c13a, 0x3b8fae)[i % 4], .3), (.16, 1.733, z), seg=12)
    m.box(.012, .34, .80, mat(0x16302c, .8), (.045, 2.02, .22), b=.004); m.box(.012, .34, .62, RED, (.045, 2.02, -.62), b=.004)
    if not m.lod:
        for i, t in enumerate(('VANILLA  2', 'CHOCOLATE  3', 'STRAWBERRY  3', 'PISTACHIO  4')): m.text(t, .062, CREAM, (.052, 2.13 - i * .072, .22), (0, math.pi / 2, 0), t=.003)
        m.text('ICE!', .20, CREAM, (.054, 2.02, -.62), (0, math.pi / 2, 0), t=.004)
    m.box(.05, .035, 1.55, mat(0xfff2d8, .4, 0, 3.2, 0), (.62, 2.205, -.09), b=.01); m.box(.30, .56, .30, ALU, (.30, 1.56, -.80), b=.02); m.cyl(.02, .08, BLK, (.47, 1.52, -.80), seg=10); m.box(.02, .16, .2, RED, (.455, 1.72, -.80), b=.008)
    # one sliding pane, pushed to the rear
    m.grid([[(.985, y, z) for z in (-.95, -.42)] for y in (1.315, 1.965)], GLASS, sub=0, flip=True); m.box(.022, .65, .022, CHROME, (.985, 1.64, -.42), b=.005)
def cab(m):
    """Dash, two seats, driver, and the galley wall the windscreen looks at: a glass-door lolly freezer and a cup shelf."""
    Z = .845; CW = mat(0xf6efdf, .5, 0, 0, .05); PT = mat(0xe79bb0, .4, 0, 0, .05); IC = mat(0x9fc8c0, .4, 0, 0, .05)
    m.box(1.10, .04, 1.1, mat(0x2a2b2c, .8), (0, .604, 1.30), b=0); m.box(1.90, 1.62, .03, CW, (0, 1.42, Z - .02), b=0); m.box(1.90, .52, .012, PT, (0, 1.02, Z), b=0); m.box(1.88, .024, .022, CHROME, (0, 1.285, Z + .008), b=.005)
    # dash: fascia, instrument pod, glovebox, radio, vents, a toy cone on top
    m.box(1.80, .10, .03, MINT, (0, 1.10, 1.66), b=0); m.box(1.10, .44, .03, MINT, (0, .86, 1.66), b=0); m.cushion(1.66, .16, .26, but(MINT, G=.2), (0, 1.17, 1.70), k=.35, sub=1); m.cushion(.42, .15, .14, but(MINT, G=.2), (.40, 1.29, 1.65), k=.4, sub=1); m.box(1.60, .018, .012, CHROME, (0, 1.10, 1.576), b=.004)
    for x, q in ((.40, .062), (.27, .036), (.53, .036)): m.lathe([(.001, 0), (q * .9, 0), (q, .010), (q * .92, .016)][::-1], CHROME, (x, 1.295, 1.585), (.25, 0, 0), seg=20, axis='z'); m.lathe([(q * .88, 0), (.001, 0)][::-1], CREAM, (x, 1.295, 1.574), (.25, 0, 0), seg=20, axis='z')
    m.box(.44, .13, .012, but(MINT, G=.2), (-.30, 1.00, 1.640), b=.004); m.box(.07, .02, .02, CHROME, (-.30, 1.035, 1.630), b=.004); m.box(.24, .085, .02, BLK, (.09, 1.01, 1.640), b=.006); [m.cyl(.014, .025, CHROME, (.09 + a, 1.01, 1.625), axis='z', seg=10) for a in (-.095, .095)]
    m.lathe([(.001, 0), (.030, .0), (.012, .012), (.040, .10), (.046, .105), (.040, .108)], mat(0xc98a45, .7), (-.16, 1.245, 1.70), seg=14); m.sph(.045, mat(0xf4a9bd, .5), (-.16, 1.375, 1.70), seg=14); m.sph(.034, CREAM, (-.16, 1.425, 1.70), seg=12); m.sph(.012, mat(0xb8122a, .15), (-.16, 1.464, 1.70), seg=8)
    # seats
    for x in (.40, -.42):
        m.box(.44, .30, .42, IRON, (x, .78, 1.12), b=.02); m.box(.50, .13, .46, PINK, (x, .98, 1.12), b=.045, seg=2); m.box(.48, .60, .12, PINK, (x, 1.30, .93), (-.10, 0, 0), b=.045, seg=2); m.box(.36, .46, .02, CREAM, (x, 1.30, .998), (-.10, 0, 0), b=.006); m.tube([(x - .20, 1.60, .885), (x, 1.625, .885), (x + .20, 1.60, .885)], .014, CHROME, seg=8, per=3)
    if m.lod: m.box(.40, .5, .25, CREAM, (.40, 1.30, 1.10), b=0); m.sph(.15, CREAM, (.40, 1.72, 1.12), seg=16)
    else: driver(m, (.40, 1.02, 1.12), suit=0xd3436a, helmet=0xf3ecdc, stripe=0x2f86a8, wheel=(0, .28, .42), wr=.21, tilt=-.95)
    # lolly freezer with a glass door
    m.box(.84, 1.42, .05, but(ALU, G=.1), (-.44, 1.36, Z + .025), b=.012); m.box(.70, .70, .012, mat(0xdff2f6, .3, 0, .5, 0), (-.44, 1.62, Z + .052), b=0)
    for y in (1.47, 1.72): m.box(.70, .014, .05, but(ALU, G=.1), (-.44, y, Z + .080), b=0)
    COL = (0xe4583c, 0xf2c13a, 0x58b06a, 0xf4a9bd, 0x3b8fae, 0x7a4a2a)
    for k, y in enumerate((1.375, 1.565, 1.815)):
        for i in range(6): x = -.71 + i * .108; m.box(.070, .125, .026, mat(COL[(i + k * 2) % 6], .4, 0, .15, 0), (x, y + .035, Z + .084), b=.020 if not m.lod else 0, seg=2); m.box(.016, .06, .010, mat(0xd9b98a, .7), (x, y - .055, Z + .084), b=0)
    m.box(.80, .045, .05, but(CHROME, G=.1), (-.44, 1.985, Z + .095), b=.008); m.box(.80, .045, .05, but(CHROME, G=.1), (-.44, 1.27, Z + .095), b=.008); [m.box(.045, .76, .05, but(CHROME, G=.1), (-.44 + a, 1.628, Z + .095), b=.008) for a in (-.378, .378)]; m.box(.71, .67, .004, GLASS, (-.44, 1.628, Z + .108), b=0)
    m.tube([(-.10, 1.76, Z + .11), (-.10, 1.75, Z + .15), (-.10, 1.51, Z + .15), (-.10, 1.50, Z + .11)], .012, CHROME, seg=8, per=3); m.box(.60, .10, .01, BLUE, (-.44, 1.12, Z + .052), b=0); m.text('ICE', .085, CREAM, (-.44, 1.12, Z + .058), t=.004)
    # cup shelf, clock and pennants behind the driver
    m.box(.80, .022, .16, but(ALU, G=.1), (.50, 1.80, Z + .07), b=.005); [m.box(.02, .10, .12, but(ALU, G=.1), (.50 + a, 1.745, Z + .055), b=0) for a in (-.34, .34)]
    for i in range(5): x = .20 + i * .15; m.lathe([(.001, 0), (.036, 0), (.050, .13), (.046, .135)], mat(COL[i], .4, 0, 0, .05), (x, 1.811, Z + .075), seg=12)
    m.lathe([(.001, 0), (.10, 0), (.112, .012), (.100, .028), (.092, .020), (.001, .018)], CHROME, (.78, 1.55, Z - .002), seg=26, axis='z'); m.lathe([(.090, .0), (.001, .0)], CREAM, (.78, 1.55, Z + .021), seg=26, axis='z'); m.box(.010, .070, .006, BLK, (.78, 1.58, Z + .024), b=0); m.box(.052, .010, .006, BLK, (.80, 1.55, Z + .024), b=0)
    m.box(1.0, .03, .05, mat(0xfff2d8, .4, 0, 2.4, 0), (0, 2.12, Z + .10), b=.01); m.box(1.04, .02, .12, CREAM, (0, 2.14, Z + .06), b=0)
def nose(m, C):
    # oval grille: opening, chrome surround and bars, snowflake
    o = rrect(-.50, .625, .50, .875, .115, 7); C.opening('F', o, .09, BLK, GAP); C.frame('F', o, CHROME, .040, .022, .012, .05); zf = face(.75)
    for i in range(4): y = .666 + i * .056; w = .47 if i in (1, 2) else .43; m.tube([(x, y, zf - bow(x, .8) - .030) for x in np.linspace(-w, w, 5)], .011, CHROME, seg=8, per=2)
    for x in (-.30, .30): m.box(.018, .22, .03, CHROME, (x, .75, zf - .055), b=.004)
    m.lathe([(.001, 0), (.090, 0), (.104, .012), (.090, .028), (.001, .030)], CHROME, (0, .75, zf - .022), seg=30, axis='z'); m.lathe([(.001, .030), (.078, .029), (.082, .020)][::-1], BLUE, (0, .75, zf - .020), seg=30, axis='z')
    for i in range(6):
        with m.at((0, .75, zf + .013), (0, 0, i * TAU / 6)): m.box(.010, .064, .008, CREAM, (0, .034, 0), b=.002); [m.box(.007, .026, .008, CREAM, (s * .009, .050, 0), (0, 0, -s * .8), b=0) for s in (1, -1)]
    for s in m.sides():
        zs = [C.on('F', .74 + math.cos(a) * .182, .905 + math.sin(a) * .182)[0].z for a in np.arange(16) / 16 * TAU]; z1, z0 = max(zs) + .008, min(zs) - .04 # the pod clears the wing all round and reaches back into it
        headlamp(m, .74, .905, z1 + .038, .122, deep=.75); m.lathe([(.130, z0 - z1), (.180, z0 - z1), (.180, -.06), (.176, -.02), (.160, .016), (.142, .022), (.138, -.04)], PINK, (.74, .905, z1), seg=44, axis='z')
        p, n = C.on('F', .74, .665); pod(m, .74, .665, p.z + .030, .048, AMBER, ring=CHROME)
        # bumper: wraps the corners, over-rider hoops
        m.tube([(0, .50, 2.665), (.40, .50, 2.655), (.76, .50, 2.605), (.98, .50, 2.47), (1.075, .50, 2.25)], .062, CHROME, seg=14, per=5, squash=(1.0, .50)); m.box(.06, .06, .22, IRON, (.42, .50, 2.55), b=.008); m.tube([(.45, .37, 2.12), (.62, .375, 2.36), (.86, .43, 2.40), (1.00, .485, 2.41)], [.034, .032, .030, .028], IRON, seg=10, per=3); m.sph(.058, CHROME, (1.075, .50, 2.25), s=(.5, 1, .35), seg=14)
        m.tube([(.30, .50, 2.70), (.30, .66, 2.715), (.33, .745, 2.71), (.42, .775, 2.700), (.52, .745, 2.695), (.55, .66, 2.69), (.55, .50, 2.68)], .021, CHROME, seg=10, per=4)
    spikes(m, [(x, .50, z) for x, z in ((-.86, 2.605), (-.68, 2.650), (-.18, 2.692), (0., 2.695), (.18, 2.692), (.68, 2.650), (.86, 2.605))], .20, .030, but(PINK, R=.22, M=.35)); 
    for s in m.sides(): # wipers' pivots, bonnet shut line, vents, latch
        for i in range(5): p, n = C.on('T', .16 + i * .10, 2.02); m.box(.055, .012, .075, GAP, p + n * .001, (.10, 0, 0), b=0); m.box(.062, .012, .010, CHROME, p + n * .006 + Vector((0, 0, .036)), b=.003)
    C.groove('T', rpoly([(-.60, 2.10), (.60, 2.10), (.56, 2.40), (-.56, 2.40)], [.05, .05, .08, .08], 5)); p, n = C.on('T', 0, 2.36); m.box(.12, .022, .035, CHROME, p + n * .010, b=.008)
    # gun plinth
    y = max(C.on('T', -.72 + math.cos(a) * .16, 2.1 + math.sin(a) * .16)[0].y for a in np.arange(12) / 12 * TAU) + .010; m.lathe([(.001, .012), (.13, .012), (.15, .0), (.155, -.012), (.158, -.11)][::-1], IRON, (-.72, y, 2.1), seg=32); bolts(m, [(-.72 + math.cos(a) * .125, y + .013, 2.1 + math.sin(a) * .125) for a in np.arange(6) * TAU / 6], .011, CHROME, 'y')
    for s in m.sides(): # round mirrors
        p, n = C.on('L', 1.735, 1.16); q = Vector((1.235, 1.60, 1.80)); m.tube([p, p + Vector((.10, .10, .03)), q + Vector((0, -.16, .02)), q + Vector((0, -.095, .004))], .011, CHROME, seg=8, per=5); m.cyl(.026, .014, CHROME, p, axis='x', seg=12)
        with m.at(q, (0, -.12, 0)): m.lathe([(.001, .055), (.05, .050), (.095, .025), (.112, -.008), (.108, -.020), (.098, -.018)][::-1], PINK, seg=26, axis='z'); m.lathe([(.001, -.022), (.06, -.020), (.100, -.014)], mat(0xaebcc4, .03, 1, 0, .1), seg=26, axis='z')
def flanks(m, C):
    mol = [(-.024, -.004), (-.024, .008), (-.014, .017), (.0, .020), (.014, .017), (.024, .008), (.024, -.004)]
    for v in 'LR':
        for a, b in ((-2.36, 1.015), (1.045, 2.26)): C.rail(v, [(a, 1.03), (b, 1.03)], mol if not m.lod else mol[::2], CHROME, .3)
        C.rail(v, [(-2.36, .52), (-2.12, .52)], FLAT(.05, .012), CHROME, .3); C.rail(v, [(-.98, .52), (1.0, .52)], FLAT(.05, .012), CHROME, .4)
        C.rail(v, [(-2.40, 2.215), (1.42, 2.215)], [(-.010, -.012), (-.014, .016), (.006, .026), (.012, .022), (.012, -.012)], CREAM, .25)
        for z in (-2.30, 2.20): p, n = C.on(v, z, .885 if z < 0 else .80); m.box(.02, .035, .085, CHROME, p + n * .004, b=.006); m.box(.026, .022, .07, TAILL if z < 0 else AMBER, p + n * .006, b=.006)
        rivets(m, [C.on(v, z, 2.165) for z in np.arange(-2.30, .84 if v == 'L' else 1.0, .16)], .006, CREAM)
    C.groove('R', [(-1.05, .46), (-1.05, .995)], False); C.groove('R', [(-1.29, 1.065), (-1.29, 2.19)], False)
    side = lambda y: (0, -math.pi / 2, 0)
    def on(z, y, lift=0): p, n = C.on('R', z, y); return p + n * lift
    # cold-store door with a porthole, vent, strap hinges and lever
    C.groove('R', rrect(.50, 1.10, .955, 2.045, .05, 5), w=.012); o = [(.727 + math.cos(a) * .125, 1.74 + math.sin(a) * .125) for a in np.arange(24 if not m.lod else 12) * TAU / (24 if not m.lod else 12)]; C.opening('R', o, .05, BLK); C.frame('R', o, CHROME, .034, .018, .010, .03); C.pane('R', o, .016); rivets(m, [C.on('R', .727 + math.cos(a) * .142, 1.74 + math.sin(a) * .142, .017) for a in np.arange(8) * TAU / 8], .007, STEEL)
    o = rrect(.60, 1.21, .855, 1.38, .02, 3); C.opening('R', o, .04, BLK, GAP); C.frame('R', o, CHROME, .018, .010, .006, .03)
    for i in range(5): m.box(.028, .007, .245, CREAM, on(.727, 1.232 + i * .032, -.008), (0, 0, -.6), b=0)
    for y in (1.18, 1.95): m.box(.014, .045, .17, CHROME, on(.565, y, .006), b=.004); m.cyl(.014, .07, CHROME, on(.492, y, .010), seg=10)
    m.box(.016, .14, .055, CHROME, on(.905, 1.50, .006), b=.005); m.tube([on(.905, 1.53, .010), on(.905, 1.53, .050), on(.90, 1.50, .056), on(.885, 1.40, .056)], .011, CHROME, seg=8, per=3)
    # menu board
    o = rrect(-2.27, 1.21, -1.42, 2.04, .05, 5); C.pane('R', o, -.012, but(PAINT, region='S'), .1); C.frame('R', o, CHROME, .034, .026, .006, .006)
    for k, (z, c, d) in enumerate(((-2.12, 0xe4583c, 0xf6e2b8), (-1.95, 0x58b09a, 0xf6cfda))): # two lollies in relief, one bitten
        with m.at(on(z, 1.60 - k * .03, .036), (0, -math.pi / 2, .03)):
            h, w = .19, .062; top = [(math.cos(a) * w, h - w + math.sin(a) * w) for a in np.linspace(0, math.pi, 9)]
            if k: top = [(w, h - .085), (w * .62, h - .080), (w * .50, h - .050), (w * .10, h - .046), (w * -.02, h - .004)] + top[5:]
            m.plate([(-w, -.10), (w, -.10)] + top, .036, mat(c, .28, 0, 0, .4), b=.012); m.plate([(-w, .0), (-w, -.10), (w, -.10), (w, .0), (w * .4, .018), (-w * .3, -.012)], .040, mat(d, .3, 0, 0, .4), b=.012); m.box(.030, .13, .012, mat(0xd2a86c, .7), (0, -.155, 0), b=.004)
            for a in (-.022, .022): m.box(.010, .15, .006, mat(c, .2, 0, 0, .4), (a, .075, .018), b=.002) if not k else None
    C.groove('L', [(-1.08, .46), (-1.08, .995)], False); C.groove('L', [(-1.08, 1.065), (-1.08, 2.19)], False)
    # right flank: fuel flap, compressor louvres
    C.groove('R', rrect(-.80, .66, -.62, .84, .03, 4)); p, n = C.on('R', -.65, .75); m.box(.012, .05, .018, CHROME, p + n * .004, b=.004)
    o = rrect(-.45, .62, .25, .90, .03, 4); C.opening('R', o, .05, BLK, GAP, step=.4); C.frame('R', o, CHROME, .022, .010, .008, .03, .4)
    for i in range(6): p, n = C.on('R', -.10, .655 + i * .042); m.box(.030, .008, .70, MINT, p - n * .010, (0, 0, -.6), b=0)
    m.bvh = C.bvh
    for t in (F, R): m.flare(t['z'], t['r'] + .01, .515, but(PAINT, region='S'), w=.05, out=.030, n=22, a0=.03, a1=math.pi - .03)
def rear(m, C):
    zb = -2.52; d = rpoly([(-.72, .52), (.72, .52), (.72, 2.08), (-.72, 2.08)], [.04, .04, .09, .09], 5); C.groove('B', d, w=.012); C.groove('B', [(0, .535), (0, 2.065)], False, w=.012)
    for s in m.sides():
        for y in (.72, 1.32, 1.90): p, n = C.on('B', .74, y); m.box(.13, .045, .014, CHROME, (.70, y, p.z - .010), b=.004); m.cyl(.013, .075, CHROME, (.755, y, p.z - .014), seg=10)
        p, n = C.on('B', .88, .95); pod(m, .88, .95, p.z - .045, .078, TAILL, True, 0, CHROME); p, n = C.on('B', .88, .74); pod(m, .88, .74, p.z - .040, .052, AMBER, True, 0, CHROME); p, n = C.on('B', .86, 2.02); pod(m, .86, 2.02, p.z - .035, .045, TAILL, True, 0, CHROME)
        m.box(.07, .07, .30, IRON, (.62, .43, zb - .02), b=.01); m.tube([(.45, .37, -2.20), (.70, .375, -2.40), (.99, .455, -2.44)], [.034, .032, .028], IRON, seg=10, per=3)
    p, n = C.on('B', -.07, 1.18); m.box(.07, .15, .016, CHROME, (-.075, 1.18, p.z - .008), b=.006); m.tube([(-.075, 1.18, p.z - .012), (-.075, 1.185, p.z - .045), (-.02, 1.19, p.z - .050), (.07, 1.19, p.z - .050)], .012, CHROME, seg=8, per=4)
    plate(m, (0, .655, zb - .004), 'ICE 005', (0, math.pi, 0))
    # exhaust: silencer hung from the floor, pipe under the axle and out past the bumper
    PI = mat(0x8a7a68, .42, .85); m.tube([(-.30, .34, .70), (-.45, .33, .10), (-.62, .325, -.38)], .030, PI, seg=10, per=4); m.lathe([(.001, -.40), (.060, -.39), (.082, -.36), (.082, .36), (.060, .39), (.001, .40)], PI, (-.62, .325, -.76), seg=18, axis='z'); exhaust(m, [(-.62, .325, -1.12), (-.60, .295, -1.38), (-.60, .295, -1.72), (-.72, .325, -2.10), (-.90, .34, -2.42), (-.90, .34, -2.70)], .036)
    for x, z in ((-.62, -.50), (-.62, -1.02), (-.90, -2.44)): m.box(.030, .12, .030, IRON, (x, .405, z), b=.004); m.tor(.084 if z > -2 else .042, .008, IRON, (x, .325 if z > -2 else .34, z), axis='z', seg=18, seg2=6)
def roof(m, C):
    # launcher plinth
    m.lathe([(.001, .0), (.315, .0), (.335, -.012), (.340, -.045), (.372, -.055), (.385, -.16), (.40, -.22)][::-1], CREAM, (0, 2.505, 1.10), seg=40); m.tor(.345, .013, CHROME, (0, 2.452, 1.10)); bolts(m, [(math.cos(a) * .285, 2.507, 1.10 + math.sin(a) * .285) for a in np.arange(10) * TAU / 10], .013, CHROME, 'y')
    # lit name box over the windscreen
    with m.at((0, 2.40, 1.50), (-.10, 0, 0)):
        m.box(.92, .20, .11, CHROME, b=.03, seg=2); m.box(.86, .155, .118, mat(0x2f86a8, .3, 0, .8, .3), b=.02, seg=2); m.text('FROST', .15, mat(0xfff8ea, .4, 0, 1.6, .2), (0, -.004, .062), t=.008, w=.7)
        for s in m.sides(): m.box(.05, .12, .06, CHROME, (.33, -.13, -.01), b=.01)
    for s in m.sides(): # chime horns
        with m.at((.74, 2.44, 1.30), (0, .20, 0)): m.lathe([(.001, -.17), (.045, -.17), (.050, -.10), (.030, -.05), (.040, .02), (.070, .09), (.118, .14), (.124, .145), (.114, .142), (.062, .08), (.028, .0), (.001, .0)], PINK, seg=26, axis='z'); m.tor(.120, .008, CHROME, (0, 0, .143), axis='z', seg=26, seg2=6); m.tube([(0, -.03, -.10), (0, -.13, -.09)], .016, CHROME, seg=8); m.box(.10, .015, .10, CHROME, (0, -.125, -.09), b=.004)
    # condenser with louvres and a caged fan
    y0 = 2.33; HO = mat(0xdedad0, .42, .15, 0, .9)
    with m.at((0, y0, -1.60)):
        m.box(1.24, .30, .92, HO, (0, .18, 0), b=.055, seg=3, taper=(.95, .94)); m.box(1.30, .04, .98, ALU, (0, .035, 0), b=.01)
        m.box(1.00, .19, .03, GAP, (0, .185, .447), b=0)
        for i in range(6): m.box(1.02, .022, .05, HO, (0, .105 + i * .032, .452), (.65, 0, 0), b=.004)
        for s in m.sides():
            m.box(.02, .17, .60, GAP, (.612, .18, 0), b=0)
            for i in range(5): m.box(.05, .020, .62, HO, (.615, .115 + i * .034, 0), (0, 0, -.6), b=.004)
        m.lathe([(.27, -.03), (.275, .03), (.262, .042), (.250, .03), (.245, -.03), (.001, -.03)], IRON, (0, .345, 0), seg=36); m.cyl(.05, .05, IRON, (0, .345, 0), seg=16)
        for i in range(5):
            with m.at((0, .345, 0), (0, i * TAU / 5, 0)): m.box(.19, .008, .10, STEEL, (.135, 0, 0), (.45, 0, 0), b=.003)
        for r in (.09, .15, .21): m.tor(r, .004, CHROME, (0, .390, 0), seg=30, seg2=5)
        for i in range(3): a = i * TAU / 6; m.tube([(math.cos(a) * .258, .382, math.sin(a) * .258), (math.cos(a) * -.258, .382, math.sin(a) * -.258)], .005, CHROME, seg=5)
        bolts(m, [(sx * .56, .326, sz * .40) for sx in (-1, 1) for sz in (-1, 1)], .012, CHROME, 'y')
        for x, l in ((-.50, .10), (-.42, .06), (-.30, .12), (.34, .08), (.46, .13), (.55, .05)): m.lathe([(.018, 0), (.011, -l * .5), (.001, -l)][::-1], but(LENS, c=0xd8f2ff), (x, .02, .49), seg=8)
    PI = mat(0xbfe6f2, .2, .6)
    for x, e in ((.62, .80), (.70, .72)): m.tube([(.46, 2.42, -1.10), (x, 2.385, -.92), (x, 2.365, -.60), (x, 2.365, .30), (x - .04, 2.36, .52), (x - .12, 2.30, .60)], .022, PI, seg=10, per=4)
    for z in (-.55, -.10, .25): m.box(.22, .025, .04, IRON, (.66, 2.350, z), (0, 0, -.06), b=.005)
    if not m.lod:
        for z in np.arange(-2.2, 1.2, .55):
            for x in (-.90, .90): p, n = C.on('T', x * .96, z); rivets(m, [(p, n)], .007, CREAM)
def cream_cone(m):
    L = lambda q: but(q, layer='part:cone'); WA, WB = L(mat(0xd39a55, .72, 0, 0, .7)), L(mat(0xa8692f, .82, 0, 0, .8)); CR = L(mat(0xf6cfda, .30, 0, 0, .4))
    with m.at((0, 2.36, .25), (.16, 0, .06)):
        # cradle bolted to the roof
        m.lathe([(.001, .0), (.15, .0), (.165, .015), (.165, .05), (.135, .07), (.118, .16), (.128, .17), (.128, .19), (.105, .19)], L(CHROME), (0, -.02, 0), seg=30)
        for i in range(4): a = i * TAU / 4 + .78; m.tube([(math.cos(a) * .30, -.03, math.sin(a) * .30), (math.cos(a) * .30, .02, math.sin(a) * .30), (math.cos(a) * .205, .36, math.sin(a) * .205)], .014, L(CHROME), seg=8, per=3); m.cyl(.035, .014, L(CHROME), (math.cos(a) * .30, -.022, math.sin(a) * .30), seg=12)
        m.tor(.205, .013, L(CHROME), (0, .36, 0), seg=30, seg2=8)
        # waffle: raised lattice of diamonds with sunken floors
        n, M, H = (13, 12, .95) if not m.lod else (9, 7, .95); rad = lambda t: lerp(.100, .355, t); P = lambda i, t, d=0: Vector((math.cos(i * TAU / n) * (rad(t) - d), t * H, math.sin(i * TAU / n) * (rad(t) - d))); a, b = bmesh.new(), bmesh.new(); T = lambda j: (j / M) ** .86
        for j in range(-1, M):
            for i in range(n):
                c = i + (.5 if j % 2 else 0); q = [(c, j), (c + .5, j + 1), (c, j + 2), (c - .5, j + 1)]; q = [(u, w) for u, w in q if 0 <= w <= M]
                if len(q) < 3: continue
                o = [P(u, T(w)) for u, w in q]; cu, cw = sum(u for u, _ in q) / len(q), sum(w for _, w in q) / len(q); g = lambda k, d: [P(cu + (u - cu) * k, T(cw + (w - cw) * k), d) for u, w in q]; R0, R1, R2 = o, g(.80, -.002), g(.66, .020); N = len(q)
                for bm, X, Y in ((a, R0, R1), (a, R1, R2)):
                    U, V = [bm.verts.new(p) for p in X], [bm.verts.new(p) for p in Y]; [bm.faces.new((U[k], V[k], V[(k + 1) % N], U[(k + 1) % N])) for k in range(N)]
                b.faces.new([b.verts.new(p) for p in R2][::-1])
        for bm, q in ((a, WA), (b, WB)): bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); m.add(bm, q)
        m.lathe([(.335, .885), (.362, .89), (.385, .92), (.400, 1.00), (.398, 1.02), (.372, 1.02), (.340, .97)], WA, seg=40)
        if not m.lod:
            for i in range(26): a0 = i * TAU / 26; m.box(.014, .085, .020, WB, (math.cos(a0) * .394, .955, math.sin(a0) * .394), (0, -a0, -.15), b=0)
        # soft cream: one fat rope wound upwards, ridged like the nozzle left it
        N = 96 if not m.lod else 40; turns = 3.35; seg = 16 if not m.lod else 8; bm = bmesh.new(); rows = []; top = 1.86
        def hel(t): a1 = t * turns * TAU; r = .262 * (1 - t) ** .80; return Vector((math.cos(a1) * r, lerp(1.045, top, t ** .92), math.sin(a1) * r))
        tr = lambda t: lerp(.162, .046, t ** 1.05) * (smooth(-.02, .05, t) * .5 + .5) * (1 if t < .95 else lerp(1, .15, (t - .95) / .05))
        for i in range(N + 1):
            t = i / N; p = hel(t); d = (hel(min(1, t + .004)) - hel(max(0, t - .004))).normalized(); u = Vector((0, 1, 0)); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
            rows.append([bm.verts.new(p + (u * math.cos(a2) * 1.20 + w * math.sin(a2)) * tr(t) * (1 + .085 * math.cos(5 * a2 + t * 9))) for a2 in [k * TAU / seg for k in range(seg)]])
        for X, Y in zip(rows, rows[1:]): [bm.faces.new((X[k], X[(k + 1) % seg], Y[(k + 1) % seg], Y[k])) for k in range(seg)]
        bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, CR); m.lathe([(.38, .99), (.392, 1.03)] + [(.262 * (1 - t) ** .80 + tr(t) * .42, hel(t).y) for t in np.linspace(.10, .92, 9)] + [(.001, 1.84)], CR, seg=30)
        for i, (l, w0) in enumerate(((.16, .052), (.09, .040), (.20, .046), (.12, .056), (.07, .040), (.17, .044), (.10, .050))): # drips over the rim
            a3 = i * TAU / 7 + .3; c, s = math.cos(a3), math.sin(a3); m.tube([(c * .34, 1.045, s * .34), (c * .405, 1.03, s * .405), (c * .412, 1.03 - l * .5, s * .412), (c * (.405 - l * .10), 1.03 - l, s * (.405 - l * .10))], [w0, w0, w0 * .8, w0 * .85], CR, seg=10, per=3); m.sph(w0 * .9, CR, (c * (.402 - l * .10), 1.03 - l, s * (.402 - l * .10)), s=(1, 1.15, 1), seg=12)
        # sprinkles, cherry, wafer
        rn = random.Random(7)
        for i in range(70 if not m.lod else 18):
            t = .02 + rn.random() ** 1.3 * .80; p = hel(t); a4 = math.atan2(p.z, p.x); up = rn.uniform(-.1, .95); o = Vector((math.cos(a4) * math.cos(up), math.sin(up), math.sin(a4) * math.cos(up))); d = (hel(t + .004) - hel(t - .004)).normalized(); o = (o - d * o.dot(d)).normalized(); w = d.cross(o); g = rn.uniform(0, 3.1); e = d * math.cos(g) + w * math.sin(g)
            with m.at(p + o * tr(t) * 1.0, Matrix((e, o, e.cross(o))).transposed().to_euler()): m.box(.054, .016, .016, L(mat((0xe4583c, 0x2f86c8, 0xf2c13a, 0x46b060, 0xffffff)[i % 5], .35)), b=0)
        m.sph(.092, L(mat(0xb8122a, .10, 0, 0, .3)), (0, 1.915, 0), s=(1, .95, 1), seg=24); m.tube([(0, 1.985, 0), (.03, 2.09, .01), (.11, 2.17, .03)], .008, L(mat(0x4a6b2a, .6)), seg=6)
        with m.at((.24, 1.50, -.16), (-.25, .4, -.38)):
            for k in (-.052, 0, .052): m.cyl(.026, .62, L(mat(0x8a4f28, .7)), (k, 0, 0), seg=12)
def parts(m):
    AW = lambda q: but(q, layer='part:awning'); a, b = AW(mat(0xf3ecdc, .85, 0, 0, .8)), AW(mat(0xd3436a, .85, 0, 0, .8)); z0, z1, n = .86, -1.06, 12; dz = (z0 - z1) / n; X = [0, .10, .30, .50, .62]
    def aw(x, z): return 1.02 + x * .93, 1.998 - .34 * x - .05 * math.sin(x / .62 * math.pi) * .5 - .014 * (1 - abs(((z0 - z) / dz) % 1 - .5) * 2) * (x / .62) # cloth sagging between its ribs
    for i in range(n):
        zz = [z0 - (i + k / 4) * dz for k in range(5)] if not m.lod else [z0 - i * dz, z0 - (i + 1) * dz]; c = b if i % 2 == 0 else a
        m.grid([[(*aw(x, z), z) for z in zz] for x in X], c, sub=0, thick=.007, flip=True)
        xe, ye = aw(.62, z0); zc = z0 - (i + .5) * dz; h = dz / 2; m.plate([(-h, .008), (h, .008), (h, -.055)] + [(math.cos(t) * h, -.055 - math.sin(t) * .062) for t in np.linspace(0, math.pi, 9)][1:-1] + [(-h, -.055)], .007, c, (xe + .002, ye - .004, zc), (0, math.pi / 2, 0), b=0)
    m.tube([(1.030, 2.008, z0 + .02), (1.030, 2.008, z1 - .02)], .020, AW(CHROME), seg=10); xe, ye = aw(.62, z0); m.tube([(xe - .006, ye - .008, z0 + .01), (xe - .006, ye - .008, z1 - .01)], .012, AW(CHROME), seg=8)
    for z in (z0 - .02, z1 + .02): m.tube([(1.035, 1.62, z), (1.30, 1.735, z), (xe - .01, ye - .015, z)], .012, AW(CHROME), seg=8, straight=True); m.box(.03, .07, .05, AW(CHROME), (1.035, 1.62, z), b=.006); m.cyl(.018, .03, AW(CHROME), (1.30, 1.735, z), axis='z', seg=10)
    cream_cone(m); B = but(CHROME, layer='part:bump')
    for s in m.sides(): m.tube([(0, .46, -2.655), (.45, .46, -2.650), (.80, .46, -2.605), (.99, .46, -2.48), (1.075, .46, -2.28)], .060, B, seg=14, per=5, squash=(1., .5)); m.box(.065, .19, .07, but(RUBBER, layer='part:bump'), (.46, .47, -2.695), b=.018); m.box(.085, .205, .05, B, (.46, .47, -2.670), b=.014)
def wheels(m):
    for n, t in (('wf', F), ('wr', R)):
        with relayer(m, n): # own whitewall: wheel materials are one-sided and wheel(white=True) winds it inwards
            wheel(m, t['r'], t['w'], 'steel', 0xe9a0b4, letters=''); r, h = t['r'], t['w'] / 2; ir = r * .64; m.lathe([(lerp(ir, r, .33), h * 1.0), (lerp(ir, r, .36), h * 1.03 + .005), (lerp(ir, r, .64), h * 1.03 + .005), (lerp(ir, r, .67), h * 1.0)][::-1], mat(0xe4ddcc, .6, 0, 0, .5), seg=36, axis='x')
def make(lod):
    m = Lite('frost', A, lod); LIGHT[0] = lod; C = shell(m); glazing(m, C); shop(m, C); cab(m); nose(m, C); flanks(m, C); rear(m, C); roof(m, C); parts(m); m.bvh = C.bvh
    for a, b in ((.12, .62), (-.70, -.16)): wiper(m, a, b, 1.275, 1.72)
    C.apply(); underbody(m, F, R, .36, 1.0, -2.35, 2.3); L = finish(m, wheels, lod); q = L['part:cone']; q['ao'] = np.maximum(q['ao'], .58); return L # cream scatters light: no black folds
def placed(L): return place(L, F, R)
