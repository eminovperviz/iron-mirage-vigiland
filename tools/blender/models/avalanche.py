"""Avalanche: a seventies heavy six-wheeler that a mountain rescue station has turned into a snow breaker."""
from parts import *
from tanker import Truck, ogrid, ring, rivets, hexbolts, perf
A = dict(z0=-3.55, z1=3.80, y1=2.80, w=1.52)
F = dict(x=1.13, z=2.0, r=.69, w=.52); R = dict(x=1.13, z=-1.10, r=.69, w=.52); R2 = -2.56
VIEWS = [((6.6, 2.9, 8.9), (0, 1.35, .1), 36), ((-6.4, 3.4, -8.6), (0, 1.35, -.1), 36), ((12.5, 1.7, .1), (0, 1.5, .15), 38), ((2.4, 1.9, 9.6), (0, 1.45, 1.6), 34),
         ((4.4, 2.2, 5.4), (.5, 1.35, 1.9), 40), ((4.2, 6.6, -4.6), (0, 1.9, -.3), 46), ((-1.9, 2.3, -8.6), (0, 1.6, -3.2), 36), ((3.6, 2.6, 2.2), (.4, 1.9, .9), 50)]
ALLOY = mat(0xcfd6da, .20, 1, 0, .4); EDGE = mat(0xa9b4bc, .40, .95, 0, .5); GUN = mat(0x2b3138, .40, .8, 0, .6); GUN2 = mat(0x47505a, .34, .9, 0, .5); CAST = mat(0x5c646c, .48, .85, 0, .6); GOLD = mat(0xc4a868, .30, .92, 0, .4); CH = mat(0x15181c, .45, .5, 0, .8)
DEEP = mat(0x0b2c55, .24, .5, 0, .5); FROST = mat(0xe9f1f5, .30, .15, 0, .5); GLOW = mat(0x8fe2ff, .2, 0, 4.2, 0); DIM = mat(0x6fc8f2, .2, 0, 1.6, 0); COOL = but(HEADL, c=0xe6f3ff); RIM = mat(0xe3ecf2, .34, .08, 0, .5); ICE = mat(0xcfeaf6, .06, .05, 0, 0); TINT = mat(0x5a6f9c, .22, .95, 0, .3)
TOP = but(PAINT, region='T'); SIDE = but(PAINT, region='S'); FRONT = but(PAINT, region='F'); BACK = but(PAINT, region='B')

# ---- helpers ---------------------------------------------------------------------------------------
def hull(m, pts, q, b=.010):
    """Bevelled convex solid through a cloud of points: armour, castings, wedges."""
    bm = bmesh.new(); bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if b and not (m.lod and b < .03): bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
    m.add(bm, q)
def bar(m, a, b, w, h, q, up=(0, 1, 0), bev=.004):
    """Square bar from a to b, h along `up`, w across."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector(up)).normalized(); u = s.cross(d); hull(m, [p + s * i * w / 2 + u * j * h / 2 for p in (a, b) for i in (-1, 1) for j in (-1, 1)], q, bev)
def lamp(m, x, y, z, r, q=COOL, rim=CHROME, deep=.62, seg=26):
    """Round lamp facing +z: rolled bezel, silvered bowl, bulb and a ribbed glass."""
    m.lathe([(r * .80, -r * deep), (r * 1.14, -r * .34), (r * 1.20, -r * .06), (r * 1.13, .004), (r * 1.02, -r * .04), (r * .99, -r * .16)], rim, (x, y, z), seg=seg, axis='z'); m.lathe([(.001, -r * .50), (r * .42, -r * .46), (r * .78, -r * .30), (r * .99, -r * .12)][::-1], mat(0xdcecf8, .12, .7, min(8, q['E'] * .95), 0), (x, y, z), seg=seg, axis='z')
    m.sph(r * .24, but(q, E=min(8, q['E'] * 2.6)), (x, y, z - r * .30), seg=10); m.lathe([(r * .99, -r * .10), (r * .80, r * .01), (r * .45, r * .09), (.001, r * .12)], but(LENS, c=0xeaf5fc), (x, y, z), seg=seg, axis='z')
    if not m.lod:
        for i in (-1, 0, 1): m.box(.005, r * 1.75 * math.sqrt(1 - (i * .5) ** 2), .005, but(LENS, R=.25), (x + i * .5 * r, y, z + r * (.09 - .05 * abs(i))), b=0)
def crystal(m, r, q, t=.010):
    """Six-armed snow crystal in the xy plane."""
    for i in range(6):
        with m.at(r=(0, 0, i * TAU / 6)):
            m.box(r * .13, r, t, q, (0, r * .5, 0), b=0)
            if m.lod: continue
            for s in (-1, 1):
                for y, l in ((.42, .30), (.70, .24)): m.box(r * .10, r * l, t, q, (s * r * l * .40, r * (y + l * .24), 0), (0, 0, -s * 1.0), b=0)
def tread(m, x0, x1, z0, z1, y, q=GUN2, n=(5, 9)):
    """Chequer plate."""
    m.box(x1 - x0, .014, z1 - z0, q, ((x0 + x1) / 2, y, (z0 + z1) / 2), b=.004)
    if m.lod: return
    for i in range(n[0]):
        for j in range(n[1]): m.box(.008, .006, .046, ALLOY, (lerp(x0, x1, (i + .5) / n[0]), y + .009, lerp(z0, z1, (j + .5) / n[1])), (0, .8 if (i + j) % 2 else -.8, 0), b=0)
def icicles(m, a, b, n, l, seed=1):
    """A row of icicles along the edge from a to b."""
    if m.lod: return
    rnd = random.Random(seed); a, b = Vector(a), Vector(b)
    for i in range(n): p = a.lerp(b, (i + rnd.uniform(.2, .8)) / n); h = l * rnd.uniform(.35, 1); r = .006 + h * .055; m.lathe([(.001, -h), (r * .45, -h * .55), (r * .8, -h * .18), (r * 1.3, .004)], ICE, p, seg=7)

# ---- cab -------------------------------------------------------------------------------------------
CZ = [-.16, -.12, -.03, .05, .40, .74, .88, 1.04, 1.12]; SILL, HEAD = 1.93, 2.38
lean = lambda y: max(0, y - SILL) * .62
def cab(m):
    def rg(z):
        f = smooth(.40, 1.04, z); k = 1 - .030 * smooth(-.06, -.16, z) - .018 * smooth(1.0, 1.12, z); q = []
        L = [(0, .98), (.36, .98), (.70, .98), (.97, .98), (1.045, 1.0)]; S = [(1.075, 1.08), (1.09, 1.40), (1.09, 1.74), (1.075, SILL), (.955, HEAD), (.925, 2.47), (.80, 2.585)]; T = [(.62, 2.612), (.42, 2.625), (.20, 2.630), (0, 2.632)]
        for i, (x, y) in enumerate(L + S + T): q.append((x * k, y - (.02 * smooth(-.06, -.16, z) if i > 10 else 0), z - lean(y) * f + (.06 * (1 - (x / 1.09) ** 2) * smooth(.9, 1.12, z) if i > 11 else 0)))
        return q
    def label(k, j):
        if k == 'F': return GLASS if j[1] == 4 and j[0] < 3 else FRONT
        if k == 'B': return GLASS if j[1] == 4 and j[0] < 2 else TOP
        return GLASS if j == 8 and .05 <= CZ[k] < .74 else PAINT
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        return CZ[k] in (-.03, .88) and 5 <= j < 10 if d == 'u' else -.03 <= CZ[k] < .88 and j in (5, 10)
    def crease(k, j, d):
        if k == 'F': c, r = j; return .8 if d == 'v' and c == 0 and r >= 4 else .85 if r in (4, 5) and d == 'u' and c < 3 else .85 if d == 'v' and c == 3 and r == 4 else 0
        if k == 'B': c, r = j; return .8 if r in (4, 5) and d == 'u' and c < 2 or d == 'v' and c == 2 and r == 4 else 0
        if d == 'v': return {4: .7, 5: .4, 7: .5, 8: .85, 9: .85, 10: .6, 11: .75}.get(j, 0)
        return .85 if j == 8 and CZ[k] in (.05, .74) else .7 if CZ[k] in (-.16, 1.12) else 0
    def cap(end, c, r, p):
        x, y, z = p; w = abs(x) / 1.06; y = [.98, 1.08, 1.40, 1.74, SILL + .03, HEAD + .01, 2.49, 2.59][r] if r else y
        return (x, y, 1.12 - lean(y) + .10 * (1 - w)) if end == 'F' else (x, y, -.16 - .02 * (1 - w ** 2))
    m.shell([rg(z) for z in CZ], 4, 11, label, groove, crease, cap, gasket=(.011, GUN, .003))
    P = []
    for y in (SILL + .02, 2.08, 2.24, HEAD): q, n = m.hit((.002, y, 9), (0, 0, -1)); P.append(q + n * .006)
    m.tube(P, .017, GUN, seg=8, squash=(1, .8)); wiper(m, .12, .56, SILL + .05, 2.20); wiper(m, -.52, -.08, SILL + .05, 2.20)
    # armoured brow over the windscreen, with a lit line below it
    for s in m.sides(): hull(m, [(x, y, z - .10 * (x / .98) ** 2) for x in (0, .5, .90) for y, z in ((2.60, .84), (2.655, .90), (2.575, 1.16), (2.475, 1.20), (2.452, 1.17), (2.49, .92))] + [(.99, y, z - .13) for y, z in ((2.52, .84), (2.55, .90), (2.50, 1.10), (2.44, 1.13), (2.43, 1.10))], TOP, .010)
    for s in m.sides(): bar(m, (.06, 2.466, 1.196), (.86, 2.466, 1.108), .014, .012, GLOW, bev=0); hexbolts(m, [((x, 2.622, 1.02 - .10 * (x / .98) ** 2), (0, 1, .25)) for x in (.16, .46, .76)], GOLD, .013, .010)
    icicles(m, (-.92, 2.436, 1.08), (-.10, 2.460, 1.18), 9, .13, 3); icicles(m, (.20, 2.458, 1.18), (.92, 2.436, 1.08), 7, .10, 5)
    for s in m.sides():
        # drip rail, window bars of the side glass, door plate with bolts, handle, hinges, steps, mirrors
        m.tube([(.945, 2.455, -.10), (.940, 2.462, .30), (.935, 2.455, .60)], .011, GUN2, seg=6, squash=(.7, 1.2))
        q0, q1 = [m.hit((3, y, .40), (-1, 0, 0))[0] for y in (SILL + .015, HEAD - .015)]; m.tube([q0 + Vector((.004, 0, .22)), q1 + Vector((.004, 0, .09))], .012, GUN, seg=6)
        hull(m, [(1.088 + o, y, z) for o in (0, .020) for y, z in ((1.16, .06), (1.16, .80), (1.26, .86), (1.60, .86), (1.68, .78), (1.68, .06), (1.60, .0), (1.24, .0))], SIDE, .006)
        hexbolts(m, [((1.109, y, z), (1, 0, 0)) for y, z in ((1.195, .06), (1.195, .43), (1.195, .78), (1.645, .06), (1.645, .43), (1.645, .77), (1.42, .035), (1.42, .825))], GOLD, .012, .009)
        q, n = m.hit((3, 1.775, .12), (-1, 0, 0)); m.box(.012, .055, .20, GUN, (q.x + .004, 1.775, .12), b=.004); m.tube([(q.x + .008, 1.775, .05), (q.x + .042, 1.777, .065), (q.x + .042, 1.777, .175), (q.x + .008, 1.775, .19)], .011, ALLOY, seg=8, per=3)
        for y in (1.10, 1.79): q, n = m.hit((3, y, .90), (-1, 0, 0)); m.cyl(.017, .10, GUN2, (q.x + .008, y, .882), seg=10); m.box(.012, .05, .12, GUN2, (q.x + .004, y, .81), b=.004)
        m.tube([(1.085, 1.12, -.085), (1.135, 1.15, -.085), (1.135, 1.80, -.085), (1.080, 1.83, -.085)], .014, ALLOY, seg=8, per=3)
        M = Vector((1.36, 2.12, .98)); hull(m, [M + Vector((x, y, z)) for x, y in ((-.095, -.17), (.075, -.19), (.095, -.17), (.095, .17), (.075, .19), (-.075, .19), (-.095, .16)) for z in (-.03, .035)] + [M + Vector((0, y, .06)) for y in (-.10, .10)], GUN, .010); m.box(.155, .31, .006, mat(0xaebcc4, .03, 1, 0, .1), M + Vector((0, 0, -.033)), b=.002); m.box(.012, .30, .012, GLOW, M + Vector((.092, 0, .034)), b=0)
        m.tube([(1.07, 1.88, .92), (1.22, 1.88, .965), (1.36, 1.90, .985), (1.375, 2.12, 1.00), (1.36, 2.35, .985), (1.12, 2.37, .92), (.955, 2.37, .78)], .013, GUN2, seg=8, per=4)
    # roof: hatch, launcher plinth, two blue beacons
    for s in m.sides():
        hull(m, [(x, y, z) for x, y in ((0, 2.61), (.52, 2.60), (.46, 2.72), (0, 2.73)) for z in ((.02, .80) if y < 2.7 else (.07, .72))], GUN, .010)
        m.box(.030, .13, .52, GUN2, (.30, 2.785, .40), b=.006); [m.box(.05, .012, .07, GUN2, (.31, 2.735, z), b=.003) for z in (.18, .62)]
        m.lathe([(.062, 0), (.066, .012), (.060, .024), (.050, .026)], CHROME, (.74, 2.602, .02), seg=20); m.lathe([(.052, .020), (.052, .075), (.040, .108), (.020, .122), (.001, .125)], mat(0x3f9dff, .12, 0, 2.6, 0), (.74, 2.602, .02), seg=18)
    m.box(.82, .032, .66, GUN2, (0, 2.862, .40), b=.010); m.lathe([(.35, 0), (.35, .012), (.30, .016)], ALLOY, (0, 2.876, .40), seg=30); hexbolts(m, [((sx * .36, 2.878, .40 + sz * .28), (0, 1, 0)) for sx in (-1, 1) for sz in (-1, 1)], GOLD, .014)
    m.tube([(-.86, 2.52, -.10), (-.87, 2.9, -.16), (-.88, 3.45, -.30)], [.010, .006, .004], BLACK, seg=5, per=3); m.lathe([(.024, 0), (.022, .05), (.012, .06)], GUN2, (-.86, 2.50, -.10), seg=10)
    # inside
    if m.lod: m.box(1.8, .6, .10, DASH, (0, 1.62, .98)); m.box(1.7, .6, .2, mat(0x16304e, .6, 0, 0, .3), (0, 1.72, .06)); m.sph(.15, FROST, (.48, 2.16, .24), seg=14); m.box(.24, .07, .02, mat(0x07090c, .05, .4), (.48, 2.16, .385)); m.box(.44, .6, .28, mat(0x12385f, .85), (.48, 1.74, .22)); return
    m.box(1.98, .03, 1.02, CLOTH, (0, 1.03, .42)); m.box(1.94, .62, .10, DASH, (0, 1.58, .96), b=.03); m.cushion(1.92, .13, .26, DASH, (0, 1.90, .90), k=.4); m.box(1.84, .85, .02, mat(0x24303c, .8, 0, 0, .3), (0, 1.45, -.12)); m.box(1.60, .02, .60, mat(0x8a97a2, .8, 0, 0, .3), (0, 2.555, .26))
    for x in (-.48, .48): seat(m, (x, 1.44, .22), c=mat(0x16304e, .55, 0, 0, .3), stripe=mat(0xd9e6ee, .5), w=.56)
    driver(m, (.48, 1.44, .24), 0x12385f, 0xf2f6f8, 0x6db9de, wheel=(0, .34, .46), wr=.22, tilt=-.75)
    for x in (.32, .48, .64): m.lathe([(.040, .0085), (.001, .0095)], mat(0x8fdcff, .5, 0, 2.6, 0), (x, 1.79, .895), (0, math.pi, 0), seg=14, axis='z')
    m.box(.70, .014, .012, DIM, (-.40, 1.80, .894), b=0); m.box(.34, .20, .02, mat(0x4fb8ef, .3, 0, 1.1, 0), (-.05, 1.72, .895), b=.004)

# ---- bonnet, grille, blower, turbo --------------------------------------------------------------------
HZ = [1.02, 1.12, 1.18, 1.60, 2.05, 2.55, 2.68, 2.74, 2.78]; hw = keys((1.02, .90), (1.18, .87), (1.6, .755), (2.05, .675), (2.78, .600)); hs = keys((1.02, 1.835), (1.6, 1.825), (2.78, 1.735))
def bonnet(m):
    def rg(z):
        w, s = hw(z), hs(z); d = .022 * smooth(2.70, 2.78, z); w -= d; s -= d
        return [(x, y, z) for x, y in ((0, 1.26), (w * .5, 1.26), (w * .84, 1.26), (w * .90, 1.28), (w * .97, 1.42), (w * 1.01, s - .26), (w * .985, s - .085), (w * .84, s + .015), (w * .60, s + .050), (w * .30, s + .073), (0, s + .080))]
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        return HZ[k] in (1.12, 2.68) and j >= 5 if d == 'u' else j == 5 and 1.12 <= HZ[k] < 2.68
    def crease(k, j, d):
        if k in ('F', 'B'): return 0
        return {3: .5, 6: .8, 7: .8, 9: .4}.get(j, 0) if d == 'v' else .7 if HZ[k] in (1.02, 2.78) else 0
    m.shell([rg(z) for z in HZ], 3, 7, lambda k, j: FRONT if k == 'F' else TOP if k == 'B' or j >= 6 else CH if j < 5 else PAINT, groove, crease); top = lambda z: hs(z) + .080
    for s in m.sides():
        for z in (1.22, 2.60): # rubber hold-downs
            q, n = m.hit((3, hs(z) - .13, z), (-1, 0, 0))
            with m.at(q + n * .008, (0, math.atan2(n.x, n.z), 0)): m.box(.034, .10, .012, GUN, b=.004); m.box(.050, .022, .020, GOLD, (0, .045, 0), b=.004); m.cyl(.008, .05, GOLD, (0, -.036, .008), axis='x', seg=8)
    grille(m); blower(m); turbo(m)
def grille(m):
    O = [(.38, 1.10), (.53, 1.18), (.55, 1.36), (.485, 1.725), (.37, 1.800), (0, 1.812)]; O = [(0, 1.10)] + O + [(-x, y) for x, y in O[:-1]][::-1]; O = O[::-1] if 0 else O
    ring(m, O, [(.026, 2.74), (.030, 2.86), (.018, 2.892), (-.022, 2.898), (-.040, 2.875), (-.040, 2.74)], GUN2, sub=1, crease=lambda i, j, d: .8); m.plate([(x * .94, lerp(1.45, y, .94)) for x, y in O], .02, GAP, (0, 0, 2.795), b=0)
    if not m.lod:
        for i in range(20): m.box(.98 - .16 * smooth(9, 19, i), .005, .012, IRON, (0, 1.15 + i * .032, 2.812), b=0)
    for i in range(13): # upright blades, two of them of light
        x = (i - 6) * .078; y0, y1 = 1.125 + max(0, abs(x) - .36) * .5, 1.785 - max(0, abs(x) - .30) * .55
        if i in (2, 10): m.box(.016, y1 - y0 - .03, .020, GLOW, (x, (y0 + y1) / 2, 2.872), b=0); continue
        hull(m, [(x + a, y, z) for y in (y0, y1) for a, z in ((-.013, 2.83), (.013, 2.83), (-.006, 2.905), (.006, 2.905))], ALLOY if i != 6 else GUN, .003)
    with m.at((0, 1.475, 2.918)): m.lathe([(.001, -.02), (.104, -.02), (.108, -.012), (.104, .004), (.094, .008), (.090, .002), (.001, .002)], GUN, seg=6 if m.lod else 30, axis='z'); m.tor(.098, .007, GOLD, (0, 0, .004), axis='z', seg=32, seg2=6); crystal(m, .080, FROST, .014)
def blower(m):
    """Roots blower standing through the bonnet, belt and pulleys in front. The scoop on top can be shot off."""
    y0 = 1.835; z0, z1 = 1.50, 2.22
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y in ((.27, y0 - .06), (.27, y0 + .03)) for z in (z0 - .05, z1 + .06)], CH, .008)
    for s in m.sides():
        hull(m, [(sx * .05 + .105 + x, y, z) for sx in (0,) for x, y in ((-.13, y0 + .03), (.115, y0 + .03), (.135, y0 + .09), (.135, y0 + .17), (.09, y0 + .235), (-.13, y0 + .235)) for z in (z0, z1)], CAST, .012)
        if not m.lod:
            for i in range(9): z = lerp(z0 + .05, z1 - .05, i / 8); hull(m, [(.105 + x, y, z + d) for x, y in ((.10, y0 + .04), (.152, y0 + .085), (.152, y0 + .175), (.098, y0 + .250), (0, y0 + .250)) for d in (-.010, .010)], ALLOY, .003)
        m.box(.012, .018, z1 - z0 - .10, GLOW, (.248, y0 + .207, (z0 + z1) / 2), (0, 0, .75), b=0)
        hexbolts(m, [((x, y0 + .037, z), (0, 1, 0)) for x in (.245,) for z in np.linspace(z0 - .02, z1 + .03, 6)], GOLD, .011)
    # front case, pulleys, toothed belt down into the bonnet
    m.lathe([(.001, .06), (.10, .055), (.125, .03), (.13, 0)][::-1], CAST, (0, y0 + .13, z1), seg=24, axis='z')
    for y, r in ((y0 + .13, .088), (y0 - .10, .105)): m.lathe([(.001, -.02), (r - .02, -.02), (r + .010, -.042), (r + .010, -.034), (r, -.028), (r, .028), (r + .010, .034), (r + .010, .042), (r - .016, .042), (r - .024, .020), (.040, .016), (.036, .040), (.001, .042)], GOLD, (0, y, z1 + .11), seg=28, axis='z')
    B = [(math.cos(a) * .096, y0 + .13 + math.sin(a) * .096) for a in np.linspace(0, math.pi, 9)] + [(math.cos(a) * .113, y0 - .10 + math.sin(a) * .113) for a in np.linspace(math.pi, TAU, 9)]
    ring(m, B[::-1], [(0, z1 + .084), (.012, z1 + .084), (.012, z1 + .136), (0, z1 + .136)], RUBBER, sub=0)
    if not m.lod: # teeth
        for i in range(8): y = lerp(y0 - .08, y0 + .12, i / 7); [m.box(.010, .012, .050, RUBBER, (s * (lerp(.113, .096, i / 7) + .014), y, z1 + .11), b=0) for s in (-1, 1)]
    S = lambda q: but(q, layer='part:scoop'); y1 = y0 + .235 # injector hat with three round throats
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.17, y1, z0 + .02), (.17, y1, z1 - .02), (.17, y1 + .03, z0 + .02), (.17, y1 + .03, z1 - .02))], S(GUN), .006)
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.14, y1 + .02, z0 + .05), (.15, y1 + .02, z1 - .08), (.17, y1 + .12, z0 + .08), (.255, y1 + .055, z1 + .02), (.255, y1 + .225, z1 + .06), (.19, y1 + .245, z0 + .22), (.255, y1 + .225, z1 - .06), (.15, y1 + .20, z0 + .10))], S(DEEP), .014)
    for x in (-.163, 0, .163): m.lathe([(.060, -.02), (.076, -.02), (.080, .010), (.074, .022), (.064, .014), (.060, -.03)], S(ALLOY), (x, y1 + .143, z1 + .050), (-.20, 0, 0), seg=24, axis='z'); m.lathe([(.062, .0), (.001, .0)], S(mat(0x3aa8e6, .4, .2, 1.8, 0)), (x, y1 + .143, z1 + .034), (-.20, 0, 0), seg=16, axis='z'); m.box(.116, .010, .008, S(GOLD), (x, y1 + .144, z1 + .046), (-.20, 0, .5), b=0)
def turbo(m):
    """Turbocharger on the left wing: snail, inlet with a mesh of light behind it, charge pipe into the bonnet and exhaust to the stack."""
    c = Vector((.84, 1.815, 1.50)); n = 20 if not m.lod else 10; P = []
    for i in range(n + 1): # volute: the tube grows once round
        a = -2.2 + i / n * TAU * .96; r = lerp(.032, .066, i / n); R0 = .135 + r * .5; P.append((c + Vector((0, math.sin(a) * R0, math.cos(a) * R0)), r))
    P.append((c + Vector((0, .20, -.10)), .066)); P = P[:-1]; m.tube([p for p, _ in P], [r for _, r in P], ALLOY, seg=12, straight=True)
    m.lathe([(.001, -.05), (.12, -.05), (.14, -.02), (.12, .03), (.088, .06), (.080, .12), (.094, .135), (.090, .142), (.072, .130), (.066, .06), (.05, .03)], ALLOY, c, seg=28, axis='x'); m.lathe([(.068, .070), (.001, .062)], mat(0x49b8f2, .4, .2, 2.4, 0), c, seg=20, axis='x')
    for i in range(8):
        with m.at(c + Vector((.095, 0, 0)), (i / 8 * TAU, 0, 0)): m.box(.012, .060, .004, GUN2, (0, .036, 0), (0, .5, 0), b=0)
    m.sph(.022, GOLD, c + Vector((.105, 0, 0)), seg=10); m.lathe([(.001, -.17), (.07, -.17), (.085, -.12), (.085, -.05)], mat(0x6e4632, .42, .9, 0, .4), c, seg=20, axis='x')
    m.box(.20, .05, .22, GUN, (.84, 1.60, 1.50), b=.008); m.box(.06, .10, .12, GUN, (.80, 1.66, 1.50), b=.008)
    e = P[-1][0]; m.tube([e, e + Vector((-.02, .03, .07)), c + Vector((-.10, .17, .34)), c + Vector((-.34, .17, .44)), c + Vector((-.62, .15, .45))], .056, ALLOY, seg=14, per=4); m.lathe([(.056, -.030), (.082, -.026), (.086, .0), (.082, .026), (.056, .030)], GUN2, c + Vector((-.545, .155, .448)), seg=20, axis='x'); [m.lathe([(.056, -.022), (.064, -.018), (.064, .018), (.056, .022)], q, p, r, seg=18, axis='z') for q, p, r in ((GOLD, c + Vector((-.08, .165, .34)), (.25, -.5, 0)),)]
    m.tube([c + Vector((-.13, 0, 0)), c + Vector((-.12, .02, -.12)), (.92, 1.78, 1.24), (1.02, 1.72, 1.10)], .055, TINT, seg=14, per=4)

# ---- wings, lamps, bumper, winch ------------------------------------------------------------------------
def guard(m, path, C, xi=.60, xo=1.44, lip=.138, t=.040):
    """Armoured wing: a folded sheet along path [(z, y)], with a skirt on its outer side. C = a point below it."""
    n = len(path); rows = []; sec = [(xi, t), (xi, 0), (lerp(xi, xo, .5), 0), (xo - .085, 0), (xo - .012, .055), (xo, .080), (xo, lip), (xo - .030, lip), (xo - .034, .090), (xo - .11, t), (lerp(xi, xo, .5), t)]
    for i, (z, y) in enumerate(path):
        a, b = Vector(path[max(0, i - 1)]), Vector(path[min(n - 1, i + 1)]); p = Vector((z, y)); d0 = (p - a).normalized() if i else (b - p).normalized(); d1 = (b - p).normalized() if i < n - 1 else d0; d = (d0 + d1).normalized(); q = Vector((-d.y, d.x)); q = -q if q.dot(Vector(C) - p) < 0 else q; k = 1 / max(.5, d.dot(d1)); rows.append([(x, y + q.y * o * k, z + q.x * o * k) for x, o in sec])
    mid = lambda c: min(((Vector((sec[2][0], (Vector(rows[i][0]).y + Vector(rows[i][1]).y) / 2, (Vector(rows[i][0]).z + Vector(rows[i][1]).z) / 2)) - Vector((sec[2][0], c.y, c.z))).length, i) for i in range(n))[1]
    kind = lambda f: SIDE if abs(f.normal.x) > .45 else TOP
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rows]; k = len(sec); cr = bm.edges.layers.float.new('crease_edge')
    for i in range(n - 1):
        for j in range(k): bm.faces.new((V[i][j], V[i][(j + 1) % k], V[i + 1][(j + 1) % k], V[i + 1][j]))
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for e in bm.edges: e[cr] = .72
    m.sub(bm, 1 - m.lod); m.add(bm, kind)
def bolts_along(m, path, C, x, d, step, free, q=GOLD, r=.012):
    """Bolt heads on the skirt of a wing, none where the lettering is (free: z from, to)."""
    L = []; pts = [Vector(p) for p in path]; tot = sum((b - a).length for a, b in zip(pts, pts[1:])); s = step / 2
    while s < tot:
        r0 = s
        for a, b in zip(pts, pts[1:]):
            l = (b - a).length
            if r0 <= l: p = a.lerp(b, r0 / l); n = Vector((-(b - a).y, (b - a).x)).normalized(); n = -n if n.dot(Vector(C) - p) < 0 else n; e = min(r0, l - r0); e > .05 and not free[0] < p.x + n.x * d < free[1] and L.append(((x, p.y + n.y * d, p.x + n.x * d), (1, 0, 0))); break
            r0 -= l
        s += step
    hexbolts(m, L, q, r, .010)
FP = [(2.81, 1.02), (2.83, 1.32), (2.61, 1.565), (1.50, 1.575), (1.23, 1.43), (1.13, 1.06)]; RP = [(-.24, 1.02), (-.29, 1.38), (-.50, 1.565), (-1.83, 1.575), (-3.14, 1.565), (-3.37, 1.36), (-3.42, 1.02)]
def wings(m):
    for s in m.sides():
        guard(m, FP, (2.0, .8)); guard(m, RP, (-1.8, .8)); bolts_along(m, FP, (2.0, .8), 1.441, .115, .17, (1.86, 2.18)); bolts_along(m, RP, (-1.8, .8), 1.441, .115, .185, (-2.50, -1.16))
        # liners: from below one looks at black sheet, not through to the engine
        for x, z0, z1 in ((.515, 1.16, 2.78), (.60, -3.30, -.32)): m.box(.02, .62, z1 - z0, CH, (x, 1.22, (z0 + z1) / 2), b=.004); m.box(.16, .02, z1 - z0, CH, (x + .06, 1.52, (z0 + z1) / 2), b=.004)
        # wedge between the rear wheels with a bracket down to the frame
        hull(m, [(x, y, z) for x in (1.385, 1.428) for z, y in ((-1.60, 1.42), (-2.02, 1.42), (-1.99, 1.34), (-1.83, 1.13), (-1.79, 1.13), (-1.63, 1.34))], SIDE, .006); hexbolts(m, [((1.430, 1.35, z), (1, 0, 0)) for z in (-1.70, -1.92)] + [((1.430, 1.19, -1.81), (1, 0, 0))], GOLD, .012)
        for z in (-.62, -1.81, -3.0): m.tube([(.48, .96, z), (.62, 1.36, z), (.90, 1.50, z)], .020, GUN, seg=8, per=3)
        tread(m, .78, 1.34, -3.02, -.62, 1.568, GUN2, (5, 21)); tread(m, .74, 1.34, 1.60, 1.86, 1.578, GUN2, (6, 3)) if s > 0 else None
        # mud flap
        m.box(.52, .50, .014, RUBBER, (1.12, .72, -3.415), b=.004); m.box(.54, .05, .03, GUN2, (1.12, .985, -3.41), b=.006); m.box(.50, .035, .02, ALLOY, (1.12, .49, -3.422), b=.004)
        # lamp block of the wing: two round lamps behind a guard, a brow and a blade of light under them
        hull(m, [(x, y, z) for x, y, z in ((.66, 1.20, 2.74), (.66, 1.20, 2.90), (.66, 1.555, 2.62), (.66, 1.545, 2.86), (1.44, 1.20, 2.74), (1.40, 1.20, 2.86), (1.44, 1.545, 2.60), (1.40, 1.535, 2.80), (1.45, 1.30, 2.72))], SIDE, .012)
        hull(m, [(x, y, z) for x, y, z in ((.70, 1.265, 2.86), (1.375, 1.265, 2.83), (1.375, 1.500, 2.79), (.70, 1.510, 2.845), (.70, 1.265, 2.915), (1.36, 1.265, 2.880), (1.36, 1.495, 2.850), (.70, 1.505, 2.900))], GUN, .010)
        for x, z, r in ((.865, 2.918, .102), (1.165, 2.900, .102)):
            with m.at((x, 1.385, z), (-.02, .06, 0)): lamp(m, 0, 0, 0, r); [m.tube([(a, -r * 1.05, .020), (a, -r * .5, .050), (a, r * .5, .050), (a, r * 1.05, .020)], .0055, GUN2, seg=6, per=3) for a in (-r * .42, r * .42)]
        bar(m, (.71, 1.236, 2.905), (1.375, 1.236, 2.868), .020, .022, GLOW, bev=0); bar(m, (.70, 1.530, 2.885), (1.385, 1.522, 2.835), .10, .022, GUN2)
        m.box(.046, .215, .03, CHROME, (1.328, 1.383, 2.872), (-.03, .08, 0), b=.006); m.box(.034, .200, .03, AMBER, (1.328, 1.383, 2.880), (-.03, .08, 0), b=.006)
def front(m):
    """Bumper beam, winch and the arms of the plough."""
    for s in m.sides():
        hull(m, [(x, y, z) for x, z in ((0, 2.86), (0, 3.04), (.80, 3.02), (1.30, 2.90), (1.30, 2.80), (.80, 2.84)) for y in (.60, .86)], GUN, .014); hexbolts(m, [((x, .80, z), (0, 0, 1)) for x, z in ((.60, 3.034), (.72, 3.030))], GOLD, .014)
        m.box(.012, .22, .26, GUN2, (.245, .96, 3.00), b=.005); m.cyl(.105, .014, GUN2, (.228, .98, 3.02), axis='x', seg=26); m.cyl(.075, .16, CAST, (.335, .98, 3.02), axis='x', seg=22); m.cyl(.055, .02, GOLD, (.425, .98, 3.02), axis='x', seg=18)
        # push arms, lift cylinders with bright rods
        bar(m, (.46, .72, 2.70), (.46, .46, 3.22), .09, .13, GUN); m.cyl(.034, .16, STEEL, (.46, .50, 3.18), axis='x', seg=14)
        a, b = Vector((.62, .94, 2.96)), Vector((.62, .80, 3.215)); m.tube([a, a.lerp(b, .55)], .042, GUN2, seg=16); m.tube([a.lerp(b, .5), b], .024, CHROME, seg=12); m.lathe([(.044, -.02), (.050, -.016), (.050, .016), (.044, .02)], GOLD, a.lerp(b, .53), (.50, 0, 0), seg=18, axis='z'); m.box(.07, .09, .06, GUN, a, b=.01)
        m.tube([(.62, .97, 3.02), (.56, 1.06, 3.02), (.48, 1.03, 2.94), (.44, .92, 2.86)], .013, RUBBER, seg=7, per=4)
        m.tube([(.985, .60, 3.00), (.985, .55, 3.08), (.985, .47, 3.09), (.985, .45, 3.02)], .020, GOLD, seg=9, per=4) # tow hooks
    m.cyl(.050, .44, STEEL, (0, .98, 3.02), axis='x', seg=16); m.cyl(.105, .014, GUN2, (0, .98, 3.02), axis='x', seg=8) if 0 else None
    if m.lod: m.cyl(.085, .42, BRASS, (0, .98, 3.02), axis='x', seg=14)
    else: m.tube([(-.21 + .42 * (.5 - .5 * math.cos(i / 90 * math.pi * 1)), .98 + .078 * math.sin(i * .9), 3.02 + .078 * math.cos(i * .9)) for i in range(91)], .0125, STEEL, seg=5, straight=True); m.cyl(.072, .42, STEEL, (0, .98, 3.02), axis='x', seg=16)
    m.box(.52, .03, .24, GUN2, (0, .868, 3.00), b=.006)

# ---- plough ------------------------------------------------------------------------------------------
P0, P1 = Vector((0, 0, 3.60)), Vector((1.47, 0, 2.86)); PU = (P1 - P0).normalized(); PN = Vector((-PU.z, 0, PU.x)); PL = (P1 - P0).length
py = lambda s, v: lerp(.15, lerp(1.02, 1.26, s ** 1.4), v); PROF = [(0, .150), (.05, .138), (.16, .075), (.32, .018), (.50, .0), (.68, .012), (.84, .060), (.95, .125), (1.0, .175)]; pd = keys(*PROF)
on = lambda s, v, o=0.: P0 + PU * (PL * s) + PN * (pd(v) + o) + Vector((0, py(s, v), 0))
RB = ((.05, -.05), (.20, -.13), (.36, -.15), (.52, -.15), (.68, -.15), (.82, -.13), (.95, -.05)) # depth of a stiffener over its height
def plough(m):
    S = [0, .02, .25, .5, .75, .98, 1.0]
    for s in m.sides():
        ogrid(m, [[on(a, v) for a in S] for v, _ in PROF], FRONT, lambda c: PN, sub=1, crease=lambda i, j, d: .9 if i in (0, len(PROF) - 1) else 0); ogrid(m, [[on(a, v, -.030) for a in (0, .5, 1)] for v, _ in PROF[::2]], GUN, lambda c: -PN, sub=1 - m.lod)
        # rolled lip, a lit line below it, end plates
        m.tube([on(a, 1.0, -.012) for a in (0, .25, .5, .75, 1)], .026, ALLOY, seg=10, per=3); m.tube([on(a, .955, .010) for a in (.05, .25, .5, .75, .97)], .010, GLOW, seg=5, per=3)
        E = [on(1, v, .004) for v in np.linspace(0, 1, 9)] + [on(1, v, -.10 - .06 * math.sin(v * math.pi)) for v in np.linspace(1, 0, 6)]; bm = bmesh.new(); f = [[bm.verts.new(p + PU * o) for p in E] for o in (0, .030)]; bm.faces.new(f[0]); bm.faces.new(f[1]); [bm.faces.new((f[0][i], f[0][(i + 1) % len(E)], f[1][(i + 1) % len(E)], f[1][i])) for i in range(len(E))]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.lod or bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.005, segments=1, affect='EDGES'); m.add(bm, GUN2)
        hexbolts(m, [(on(1, v, -.045) + PU * .031, PU) for v in (.12, .35, .62, .88)], GOLD, .013)
        # hardened edge in pieces, each with two bolts and ice teeth
        n = 5; q = (Vector((0, .165, 0)) + PN * -.075).normalized(); w = PN * .5 + Vector((0, .3, 0))
        for i in range(n):
            a, b = lerp(.035, 1, i / n) + .004, lerp(.035, 1, (i + 1) / n) - .004; C = [on(t, 0) for t in (a, b)]
            hull(m, [c + PN * d + Vector((0, y, 0)) for c in C for d, y in ((.020, -.055), (-.012, -.055), (.006, .118), (-.072, .118), (-.052, .125), (.030, -.02))], EDGE, .005)
            hexbolts(m, [(on(lerp(a, b, t), 0) + PN * -.012 + Vector((0, .062, 0)), PN + Vector((0, .45, 0))) for t in (.22, .78)], GUN, .015, .012)
            for t in (.2, .5, .8) if not m.lod else (.5,): c = on(lerp(a, b, t), 0); hull(m, [c + PU * d + PN * o + Vector((0, y, 0)) for d, o, y in ((-.050, .012, -.045), (.050, .012, -.045), (-.050, .012, .035), (.050, .012, .035), (0, .105, -.062), (0, .095, -.050))], EDGE, .003)
        # stiffeners, upper and lower beam behind the sheet
        for t in (.12, .34, .56, .78): [hull(m, [on(t, v, o) + PU * d for v, w in ((a, wa), (b, wb)) for d in (-.010, .010) for o in (-.026, w)], GUN2, 0) for (a, wa), (b, wb) in zip(RB, RB[1:])]
        bar(m, on(.03, .30, -.13), on(.97, .30, -.13), .10, .12, GUN); bar(m, on(.03, .80, -.10), on(.97, .80, -.10), .06, .08, GUN)
        # marker poles with a light on top
        c = on(.97, 1.0, -.05); m.tube([c - Vector((0, .20, 0)), c + Vector((.01, .20, -.01)), c + Vector((.03, .56, -.03))], .011, FROST, seg=7, straight=True); [m.cyl(.0135, .06, DEEP, c + Vector((.012 + .018 * k, .23 + .15 * k, -.012 - .018 * k)), (.05, 0, -.05), seg=8, b=0) for k in (0, 1)]; m.sph(.026, GLOW, c + Vector((.031, .58, -.031)), seg=10); m.box(.05, .08, .05, GUN, c - Vector((0, .10, 0)), b=.008)
        icicles(m, on(.10, .90, -.10), on(.92, .90, -.12), 8, .16, 7 + s)
    # stem: forged wedge that joins the two wings and runs out into a spur
    f = lambda v: P0.z + pd(v) * PN.z; V = np.linspace(0, 1, 6)
    hull(m, [(sx * .055, py(0, v), f(v) - .035) for v in V for sx in (-1, 1)] + [(0, py(0, v), f(v) + .062) for v in V[1:]] + [(0, y, z) for y, z in ((.07, 3.86), (.12, 3.88), (.30, 3.80))] + [(sx * .055, .08, 3.70) for sx in (-1, 1)], CAST, .008)
    hull(m, [(sx * x, py(0, v), f(v) + o) for v in V[1:] for sx in (-1, 1) for x, o in ((.105, -.055), (.100, -.040), (.030, .030))], GUN2, .008) if 0 else None
    for v0, v1 in ((.22, .40), (.40, .60), (.60, .80), (.80, 1.02)): hull(m, [(sx * x, py(0, v), f(min(1, v)) + o) for v in (v0 + .008, v1 - .008) for sx in (-1, 1) for x, o in ((.125, -.050), (.120, -.022), (.022, .036))], GUN2, .008)
    hexbolts(m, [((s * .080, py(0, v), f(v) + .008), (s * .45, 0, .9)) for v in (.31, .50, .70, .90) for s in (-1, 1)], GOLD, .013)

# ---- frame, tanks, stacks ------------------------------------------------------------------------------
def chassis(m):
    for s in m.sides():
        for y in (.79, 1.01): m.box(.11, .018, 6.1, CH, (.42, y, -.22), b=.004)
        m.box(.018, .22, 6.1, CH, (.468, .90, -.22), b=.004)
        # armoured tank and step between the wheels
        hull(m, [(x, y, z) for z in (-.24, 1.08) for x, y in ((.50, .98), (1.30, .98), (1.33, .94), (1.33, .66), (1.20, .50), (.50, .50))], SIDE, .014)
        for z0, z1 in ((-.18, .40), (.46, 1.02)): hull(m, [(x, y, z) for x in (1.325, 1.346) for z, y in ((z0 + .05, .70), (z1 - .05, .70), (z1, .75), (z1, .90), (z1 - .03, .93), (z0 + .03, .93), (z0, .90), (z0, .75))], GUN, .005); hexbolts(m, [((1.347, y, z), (1, 0, 0)) for z in (z0 + .06, z1 - .06) for y in (.735, .895)], GOLD, .012)
        bar(m, (1.275, .575, -.20), (1.275, .575, 1.04), .012, .026, GLOW, up=(.65, .75, 0), bev=0); tread(m, .98, 1.31, -.20, 1.04, .986, GUN2, (4, 12))
        m.lathe([(.055, 0), (.066, .004), (.066, .034), (.054, .044), (.001, .046)], GOLD, (1.23, .985, -.10), seg=20)
        for z in (.52, .96): m.box(.03, .20, .03, GUN, (1.22, .42, z), b=.004)
        m.box(.20, .022, .50, GUN2, (1.22, .33, .74), b=.005)
        # stack: elbow out of the frame, riser in a slotted jacket, slashed tip that has turned blue
        x, z = 1.02, -.34; m.tube([(.44, .86, .10), (.62, .88, -.02), (.80, 1.05, -.20), (.96, 1.45, -.33), (x, 1.70, z)], .062, TINT, seg=14, per=4, cap=False)
        m.tube([(x, 1.62, z), (x, 2.78, z)], .078, ALLOY, seg=20, cap=False); perf(m, .112, 1.78, 2.62, GUN2, (x, 0, z), n=18, slots=7)
        for y in (1.78, 2.20, 2.62): m.lathe([(.080, -.018), (.120, -.018), (.120, .018), (.080, .018)], GOLD if y == 2.20 else ALLOY, (x, y, z), seg=26)
        t = [(x, 2.74, z), (x, 2.92, z), (x, 3.06, z)]; m.tube(t, .086, TINT, seg=20, cap=False, straight=True); m.lathe([(.086, 0), (.092, .006), (.088, .012), (.074, .006), (.070, -.10), (.001, -.10)], TINT, (x, 3.06, z), (-.0, 0, 0), seg=20); m.lathe([(.070, 0), (.001, .002)], GAP, (x, 2.99, z), seg=14)
        m.tube([(x - .06, 2.48, z), (.80, 2.40, -.24), (.78, 2.36, -.15)], .014, GUN2, seg=6, per=3)
        if not m.lod: spring(m, (.50, .66, 2.24), (.46, 1.16, 2.18), .062, wire=.011, turns=5, c=GOLD, body=GUN2)
        for z0 in (2.0, -1.12, R2) if not m.lod else (): m.tube([(.52, .60, z0 - .05), (.50, .62, z0 + (-.62 if z0 > 0 else .56))], .030, GUN, seg=8)
        for z0 in (-1.12, R2): m.lathe([(.001, -.07), (.085, -.065), (.10, -.02), (.10, .02), (.085, .065), (.001, .07)], IRON, (.42, .76, z0 - .20), seg=14, axis='z')
    m.cushion(.50, .56, 1.3, IRON, (0, 1.05, 1.95), k=.2, sub=1); m.cushion(.44, .40, .9, IRON, (0, .82, .85), k=.2, sub=1); underbody(m, F, R, .70, .92, -3.2, 2.7, R2)

# ---- rear body, snow gun, cold tanks -----------------------------------------------------------------------
BX = lambda y: lerp(.95, .76, (y - 1.50) / .54)
def bed(m):
    m.box(1.86, .05, 3.0, GUN, (0, 1.53, -1.80), b=.008)
    for s in m.sides():
        hull(m, [(x, y, z) for z in (-.36, -3.20) for x, y in ((0, 1.50), (BX(1.5) - .024, 1.50), (BX(2.03) - .024, 2.03), (0, 2.03))], CH, .006)
        for z0, z1 in ((-.36, -.98), (-.996, -3.20)): # two panels on a black frame, so the joint is real; none runs through the name
            e = .07 if z1 < -3 else 0; f = .07 if z0 > -.5 else 0; hull(m, [(BX(y) + o, y, z + (d if y > 1.8 else 0)) for o in (-.026, 0) for y in (1.535, 2.045) for z, d in ((z0, -f), (z1, e))], SIDE, .007)
            hexbolts(m, [((BX(y) - .001, y, z), (1, .35, 0)) for y in (1.585, 1.995) for z in np.linspace(z0 - .09 - f * .8, z1 + .09 + e * .8, 3 if z0 - z1 < 1.1 else 8)], GUN2, .012)
        for i in range(6): # louvres
            z = -.50 - i * .070; hull(m, [(BX(y) + o, y, z + d) for y in (1.66, 1.92) for o, d in ((-.004, .022), (-.004, -.022), (.026, -.020), (.022, -.026))], GUN2, .003); m.box(.004, .235, .020, GAP, (BX(1.79) + .003, 1.79, z + .024), (0, 0, .34), b=0)
        bar(m, (BX(1.553) + .012, 1.555, -1.02), (BX(1.553) + .012, 1.555, -3.14), .010, .014, GLOW, bev=0)
        m.box(.05, .035, 2.60, GUN2, (.775, 2.055, -1.80), b=.008)
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y in ((BX(1.5) - .03, 1.50), (BX(2.045) - .03, 2.045)) for z in ((-.33, -.40) if y < 1.8 else (-.41, -.45))], TOP, .008) # bulkhead behind the cab
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y in ((BX(1.51), 1.51), (BX(2.045), 2.045)) for z in ((-3.20, -3.235) if y < 1.8 else (-3.13, -3.165))], BACK, .008)
    tread(m, -.75, .75, -3.10, -1.62, 2.045, GUN2, (12, 12))
    gun(m); tanks(m); tail(m)
def gun(m):
    """Snow gun: a ducted fan with a ring of nozzles that looks over the cab."""
    with m.at((0, 2.50, -1.10), (-.46, 0, 0)):
        m.lathe([(.34, -.50), (.405, -.44), (.430, -.30), (.430, .30), (.452, .36), (.500, .47), (.512, .505), (.498, .520), (.470, .505), (.415, .36), (.395, .20), (.395, -.40)], FROST, seg=48, axis='z')
        for z in (-.30, -.02, .30): m.lathe([(.428, -.022), (.446, -.018), (.446, .018), (.428, .022)], GUN2 if z != -.02 else GOLD, (0, 0, z), seg=48, axis='z')
        m.lathe([(.476, .500), (.492, .528), (.500, .522), (.486, .496)][::-1], GLOW, seg=48, axis='z') # ring of light in the mouth
        m.tor(.455, .024, GUN2, (0, 0, .47), axis='z', seg=48, seg2=8)
        for i in range(18 if not m.lod else 0):
            with m.at(r=(0, 0, i / 18 * TAU)): m.lathe([(.016, -.03), (.016, .02), (.009, .035), (.001, .037)], GOLD, (0, .455, .49), seg=8, axis='z')
        for i in range(9): # fan
            with m.at((0, 0, .16), (0, 0, i / 9 * TAU)): m.grid([[(-.050 + a, y, z) for a, z in ((0, -.05), (.05 + y * .10, 0), (.10 + y * .14, .05))] for y in (.10, .25, .388)], ALLOY, sub=1 - m.lod, thick=.006)
        m.lathe([(.12, .06), (.12, .20), (.085, .29), (.035, .34), (.001, .35)], DEEP, seg=28, axis='z'); m.lathe([(.392, .02), (.001, .02)], mat(0x2f9ee0, .5, .1, 1.3, 0), (0, 0, .02), seg=30, axis='z')
        for i in range(3):
            with m.at((0, 0, .30), (0, 0, i / 3 * TAU + .5)): m.box(.018, .40, .05, GUN2, (0, .21, 0), b=.004)
        m.lathe([(.001, -.72), (.09, -.71), (.15, -.66), (.17, -.52), (.17, -.34)], GUN2, seg=26, axis='z'); m.lathe([(.17, -.49), (.34, -.49)], GAP, seg=26, axis='z') # motor and the grille at its back
        for i in range(14 if not m.lod else 7):
            with m.at((0, 0, -.505), (0, 0, i / 14 * TAU * (1 + m.lod))): m.box(.010, .20, .012, GUN2, (0, .255, 0), b=0)
        for q in (.23, .30): m.tor(q, .007, GUN2, (0, 0, -.512), axis='z', seg=30, seg2=5)
        for s in m.sides(): m.cyl(.075, .05, GUN2, (.455, 0, -.02), axis='x', seg=20); m.cyl(.045, .03, GOLD, (.492, 0, -.02), axis='x', seg=6); m.box(.014, .10, .44, GUN2, (.438, .0, .02), b=.004) if 0 else None
    for s in m.sides(): hull(m, [(x, y, z) for x in (.462, .492) for y, z in ((2.03, -.72), (2.03, -1.46), (2.56, -1.03), (2.56, -1.17), (2.46, -.96), (2.46, -1.24))], GUN, .006); hexbolts(m, [((.494, 2.09, z), (1, 0, 0)) for z in (-.82, -1.36)], GOLD, .014)
def tanks(m):
    for s in m.sides():
        x, y, r = .355, 2.345, .262; z0, z1 = -1.80, -2.96; m.lathe([(.001, -.70), (.10, -.69), (.19, -.655), (r - .01, -.585), (r, -.54), (r, .54), (r - .01, .585), (.19, .655), (.10, .69), (.001, .70)], FROST, (x, y, -2.40), seg=40, axis='z')
        for z in (-1.98, -2.40, -2.82): m.lathe([(r - .002, -.028), (r + .010, -.024), (r + .010, .024), (r - .002, .028)], GOLD if z == -2.40 else GUN2, (x, y, z), seg=40, axis='z'); m.box(.36, .22, .05, GUN, (x, 2.13, z), b=.008)
        with m.at((x, y, -2.40), (0, 0, -.62)): # level glass
            m.box(.030, .075, .60, GUN2, (r + .002, 0, -.0), b=.006); m.box(.016, .040, .26, GLOW, (r + .016, 0, .16), b=.004); m.box(.016, .040, .26, DIM, (r + .016, 0, -.16), b=.004)
        with m.at((x, y, -3.10), (0, math.pi, 0)): m.lathe([(.120, -.055), (.150, -.045), (.150, -.020), (.120, -.010)], ALLOY, seg=30, axis='z'); m.lathe([(.060, -.02), (.075, 0), (.075, .02), (.045, .03), (.001, .032)], GOLD, seg=6, axis='z')
        m.lathe([(.045, 0), (.055, .006), (.055, .03), (.030, .036), (.030, .09), (.001, .095)], GOLD, (x, y + r - .008, -1.95), seg=16); m.tube([(x, y + r + .06, -1.95), (x - .02, y + r + .12, -1.86), (x - .08, y + r + .05, -1.70), (x - .12, 2.44, -1.56)], .024, mat(0x9fb6c4, .5, .4), seg=9, per=4)
        m.tor(.048, .008, mat(0x2a6fd0, .35, .3), (x, y + r + .10, -1.95), seg=18, seg2=6)
        # cold pipe along the body to the plough
        m.tor(.026, .010, GUN2, (.66, 2.060, -1.80), seg=14, seg2=6); m.tube([(.66, 1.98, -1.80), (.665, 2.085, -1.78), (.71, 2.125, -1.66), (.79, 2.115, -1.46), (.84, 2.03, -1.1), (.90, 1.86, -.42), (.93, 1.72, -.30)], .020, mat(0x9fb6c4, .5, .4), seg=8, per=4)
def tail(m):
    for s in m.sides():
        hull(m, [(x, y, z) for x in (.80, 1.42) for y, z in ((.98, -3.40), (1.30, -3.40), (1.42, -3.34), (1.30, -3.53), (.98, -3.51))], GUN, .012)
        with m.at((1.11, 1.14, -3.53), (-.03, math.pi, 0)):
            for x, w, g in ((-.215, .13, TAILL), (-.065, .13, TAILL), (.075, .10, AMBER), (.195, .10, but(COOL, E=1.0))): m.box(w + .012, .225, .020, CHROME, (x, 0, -.004), b=.006); m.box(w - .008, .205, .020, g, (x, 0, .006), b=.006); [m.box(w * .88, .006, .006, but(g, E=g['E'] * .6), (x, (k - 1.5) * .045, .018), b=0) for k in range(4)] if not m.lod else 0
        bar(m, (.82, 1.285, -3.538), (1.40, 1.285, -3.538), .012, .018, GLOW, bev=0)
        m.tube([(.42, .64, -3.44), (.42, .60, -3.56), (.42, .52, -3.57), (.42, .50, -3.48)], .020, GOLD, seg=9, per=4)
        for y in (1.62, 1.96): m.box(.16, .05, .10, GUN2, (.62, y, -3.24), b=.008)
        m.tube([(.70, 1.56, -3.20), (.70, 1.60, -3.31), (.70, 1.70, -3.335), (.70, 1.84, -3.325), (.70, 1.93, -3.29), (.70, 1.96, -3.15)], .016, ALLOY, seg=8, per=3)
    hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, z in ((1.20, -3.33), (1.20, -3.47), (.0, -3.49), (0, -3.33)) for y in (.62, .84)], GUN, .014); m.box(.60, .20, .06, GUN2, (0, 1.06, -3.40), b=.010); m.box(.30, .34, .05, GUN, (0, .92, -3.36), b=.008)
    with m.at((0, 0, -.06)): m.lathe([(.001, -.06), (.075, -.06), (.075, .0), (.050, .02), (.050, .06), (.001, .06)], STEEL, (0, .73, -3.46), (0, math.pi, 0), seg=18, axis='z'); m.tube([(0, .76, -3.50), (0, .83, -3.56), (0, .80, -3.64), (0, .70, -3.65), (0, .66, -3.58)], .024, GOLD, seg=10, per=4)
    plate(m, (.0, 1.06, -3.435), 'AVAL 66', (0, math.pi, 0), w=.44, h=.13)
    S = lambda q: but(q, layer='part:spare')
    with m.at((0, 1.80, -3.40), (0, math.pi, 0)): # spare wheel with an armoured lid
        r = .50; m.lathe([(.30, -.13), (r - .06, -.135), (r - .012, -.11), (r, -.07), (r, .07), (r - .012, .11), (r - .06, .135), (.32, .13)], S(RUBBER), seg=44, axis='z')
        for i in range(22 if not m.lod else 0):
            with m.at(r=(0, 0, i / 22 * TAU)): m.box(.075, .040, .24, S(RUBBER), (0, r - .008, 0), (0, .25, 0), b=0)
        m.lathe([(.36, .10), (.38, .135), (.36, .150), (.20, .165), (.001, .170)], S(DEEP), seg=40, axis='z'); m.tor(.372, .012, S(GOLD), (0, 0, .138), axis='z', seg=40, seg2=6); hexbolts(m, [((math.cos(a) * .325, math.sin(a) * .325, .150), (0, 0, 1)) for a in np.arange(12) / 12 * TAU], S(GOLD), .013, .012)
        with m.at((0, 0, .172)): crystal(m, .25, S(FROST), .016)
        m.box(.16, .16, .10, S(GUN), (0, 0, -.14), b=.01)
def lights(m):
    """Bank of six lamps over the windscreen: housing, brackets, lamps. Can be shot off."""
    S = lambda q: but(q, layer='part:lamps')
    class P: pass
    for s in m.sides():
        hull(m, [(x, y, z) for x, y, z in ((0, 2.655, .90), (0, 2.665, 1.03), (0, 2.905, .90), (0, 2.915, .99), (.80, 2.655, .80), (.80, 2.665, .93), (.80, 2.895, .80), (.80, 2.905, .89), (.90, 2.70, .80), (.90, 2.70, .88), (.90, 2.86, .80), (.90, 2.86, .86))], S(GUN), .010)
        for x in (.135, .405, .675):
            z = 1.035 - .10 * x / .8 * 1.05; k = m.slot
            with relayer(m, 'part:lamps'): 
                with m.at((x, 2.785, z), (-.04, .125, 0)): lamp(m, 0, 0, 0, .104, seg=24)
        hexbolts(m, [((x, 2.910, .94 - .10 * x / .8), (0, 1, 0)) for x in (.27, .54)], S(GOLD), .012); bar(m, (.03, 2.925, .955), (.79, 2.915, .86), .016, .012, S(GLOW), bev=0)
    icicles(m, (-.80, 2.66, .90), (-.1, 2.665, 1.0), 0, .1)
def pedestal(m):
    """Seat of the gatling on the right wing."""
    x, z = -1.06, 1.95; m.lathe([(.135, 1.555), (.135, 1.595), (.09, 1.62), (.075, 1.64), (.075, 1.665), (.10, 1.675)], GUN2, (x, 0, z), seg=26); m.box(.25, .022, .36, GUN, (x, 1.685, z), b=.006); hexbolts(m, [((x + .115 * math.cos(a), 1.595, z + .115 * math.sin(a)), (0, 1, 0)) for a in np.arange(8) / 8 * TAU + .2], GOLD); hexbolts(m, [((x + a, 1.696, z + b), (0, 1, 0)) for a in (-.10, .10) for b in (-.14, .14)], GOLD)
    m.tube([(x + .05, 1.62, z - .10), (x + .16, 1.66, z - .30), (x + .26, 1.68, z - .42), (x + .30, 1.60, z - .50)], .022, RUBBER, seg=8, per=4)

# ---- wheels ----------------------------------------------------------------------------------------
def tyre(m, r, w):
    """Lugged tyre under a snow chain, on a deep steel rim with a bolted ring and a reduction hub."""
    h = w / 2; X = 'x'; t = r - .034; ir = .355
    m.lathe([(ir - .012, -h * .70), (ir + .006, -h * .86), (lerp(ir, t, .3), -h * .99), (lerp(ir, t, .6), -h * 1.0), (t * .955, -h * .90), (t, -h * .74), (t, h * .74), (t * .955, h * .90), (lerp(ir, t, .6), h * 1.0), (lerp(ir, t, .3), h * .99), (ir + .006, h * .86), (ir - .012, h * .70)], RUBBER, seg=52, axis=X)
    if not m.lod:
        n = 20
        for i in range(n):
            for s in (-1, 1):
                with m.at(r=((i + (.5 if s > 0 else 0)) / n * TAU, 0, 0)):
                    m.box(w * .45, .046, r * .125, RUBBER, (s * w * .225, t - .002, 0), (0, s * .48, 0), b=.007, seg=1); m.box(w * .12, .050, r * .15, RUBBER, (s * w * .435, t - .014, -r * .072), (0, 0, -s * .40), b=.006, seg=1)
                    m.box(.016, r * .15, r * .075, RUBBER, (s * h * .985, t * .885, -r * .072), b=.004, seg=1)
        for k in (0, math.pi):
            for i, ch in enumerate(TYRE):
                with m.at(r=(k - (i - 3.5) * .15, 0, 0)): m.text(ch, .070, mat(0xb9c4cc, .7, 0, 0, .5), (h * 1.006, .452, 0), (0, math.pi / 2, 0), t=.006)
        for i in range(20): # ice spikes on the shoulder, between the lugs
            with m.at((h * .97, 0, 0), ((i + .02) / 20 * TAU, 0, 0)): m.lathe([(.016, -.012), (.013, .006), (.001, .052)], EDGE, (0, t * .925, 0), (0, 0, .62 - math.pi / 2), seg=6)
    # chain: a ring on both sides, straps of links across
    K = mat(0xaab4bc, .30, .95, 0, .5); rc = .545
    for s in (-1, 1): m.tor(rc, .010, K, (s * h * 1.04, 0, 0), axis=X, seg=40, seg2=6)
    N = 10
    path = [Vector((-h * 1.04, rc)), Vector((-h * 1.02, r - .055)), Vector((-h * .86, r - .010)), Vector((-h * .30, r + .012)), Vector((h * .30, r + .012)), Vector((h * .86, r - .010)), Vector((h * 1.02, r - .055)), Vector((h * 1.04, rc))]; ln = [0]
    for a, b in zip(path, path[1:]): ln.append(ln[-1] + (b - a).length)
    def at(s):
        i = max(k for k in range(len(ln) - 1) if ln[k] <= s + 1e-9); t = (s - ln[i]) / (ln[i + 1] - ln[i]); return path[i].lerp(path[i + 1], t), (path[i + 1] - path[i]).normalized()
    for i in range(N):
        with m.at(r=((i + .25) / N * TAU, 0, 0)):
            if m.lod: m.tube([(p.x, p.y, 0) for p in path], .012, K, seg=5, straight=True); continue
            k = 13; bm = bmesh.new()
            for j in range(k):
                c, d = at(ln[-1] * (j + .5) / k); u = Vector((d.x, d.y, 0)); v = Vector((0, 0, 1)) if j % 2 else Vector((-d.y, d.x, 0)); o = Vector((c.x, c.y, 0)); wv = u.cross(v); rows = []
                for a in np.arange(6) / 6 * TAU:
                    p = o + u * math.cos(a) * .036 + v * math.sin(a) * .020; e = (u * math.cos(a) + v * math.sin(a)).normalized(); rows.append([bm.verts.new(p + (e * math.cos(q) + wv * math.sin(q)) * .0088) for q in np.arange(3) / 3 * TAU])
                for a in range(6):
                    for q in range(3): bm.faces.new((rows[a][q], rows[(a + 1) % 6][q], rows[(a + 1) % 6][(q + 1) % 3], rows[a][(q + 1) % 3]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, K)
    # rim
    m.lathe([(ir - .03, -h * .80), (ir + .004, -h * .86), (ir + .006, -h * .74), (ir - .045, -h * .55), (ir - .055, h * .20), (ir - .030, h * .62), (ir - .012, h * .80)][::-1], GUN2, seg=44, axis=X)
    m.lathe([(ir - .062, h * .74), (ir - .058, h * .98), (ir - .046, h * 1.02), (ir + .012, h * 1.02), (ir + .022, h * .97), (ir + .022, h * .86)][::-1], RIM, seg=48, axis=X)
    for i in range(16 if not m.lod else 0):
        with m.at(r=(i / 16 * TAU, 0, 0)): m.cyl(.013, .016, GOLD, (h * 1.02 + .007, ir - .017, 0), axis=X, seg=6, b=.003)
    # dished disc with eight windows
    n = 48 if not m.lod else 24; q = n // 8; P = ((.10, .52), (.45, .50), (.60, .40), (.80, .22), (.88, .16)); W = (q // 6, q // 2 + 1) if not m.lod else (0, 1); bm = bmesh.new(); D = ir - .045
    V = [[bm.verts.new((h * x, math.cos(i / n * TAU) * D * f, math.sin(i / n * TAU) * D * f)) for i in range(n)] for f, x in P]
    for j in range(len(P) - 1):
        for i in range(n):
            if not (j == 2 and W[0] <= i % q <= W[1]): bm.faces.new((V[j][i], V[j][(i + 1) % n], V[j + 1][(i + 1) % n], V[j + 1][i]))
    bm.normal_update()
    if sum(f.normal.x for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.lod or m.sub(bm, 0, .014); m.add(bm, RIM); m.lathe([(.001, h * .02), (D, h * .02)][::-1], GAP, seg=24, axis=X)
    m.lathe([(.150, h * .48), (.150, h * .66), (.138, h * .74), (.120, h * .78), (.112, h * .96), (.100, h * 1.02), (.060, h * 1.05), (.001, h * 1.06)], GUN, seg=32, axis=X); m.lathe([(.070, h * 1.045), (.074, h * 1.075), (.060, h * 1.10), (.001, h * 1.11)], GOLD, seg=6, axis=X)
    for i in range(10 if not m.lod else 0):
        with m.at(r=((i + .5) / 10 * TAU, 0, 0)): m.cyl(.015, .034, ALLOY, (h * .54, .182, 0), axis=X, seg=6, b=.004); m.cyl(.009, .012, GOLD, (h * .775, .128, 0), axis=X, seg=6, b=0) if i % 2 else None
    m.lathe([(.001, -h * .5), (ir - .06, -h * .30)], IRON, seg=24, axis=X)
def wheels(m):
    with relayer(m, 'wf'): tyre(m, F['r'], F['w'])
    with relayer(m, 'wr'): tyre(m, R['r'], R['w'])
def make(lod):
    m = Truck('avalanche', A, lod); bonnet(m); cab(m); wings(m); front(m); plough(m); chassis(m); bed(m); pedestal(m); lights(m)
    L = m.build()
    for n in ('wf', 'wr'): w = Truck('avalanche_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ao=.8, ground=None, reach=.22) # one at a time, both sit at the origin
    return L
def placed(L): return place(L, F, R, R2)
