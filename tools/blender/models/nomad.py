"""Nomad: an eighties two-box full-size off-road wagon, lifted and loaded for the desert."""
from parts import *
A = dict(z0=-2.42, z1=2.42, y1=2.12, w=1.12)
F = dict(x=.92, z=1.45, r=.52, w=.38); R = dict(x=.92, z=-1.42, r=.52, w=.38)
VIEWS = [((3.9, 1.9, 5.0), (0, .98, .15), 36), ((-4.1, 2.2, -4.9), (0, 1.0, -.2), 36), ((6.6, 1.2, .0), (0, 1.02, 0), 40), ((1.5, 1.15, 4.6), (.12, .95, 2.0), 32),
         ((2.7, .35, 3.9), (.1, .7, .6), 48), ((1.6, 4.6, 2.2), (0, 1.3, -.5), 46), ((2.9, 1.3, .55), (.9, 1.1, .1), 50), ((-1.5, 1.5, -4.5), (0, 1.15, -2.2), 38)]
RED = mat(0x7a1f1c, .32, .1, 0, .7); CREAM = mat(0xe4d6b8, .38, .05, 0, .7); POWDER = mat(0x1b1c1e, .48, .35, 0, .8); PLASTIC = mat(0x161718, .62, 0, 0, .8); GLOSS = mat(0x0b0b0c, .28, .1, 0, .5); FOG = but(HEADL, c=0xffc23c, E=2.2); ROPE = mat(0x9a8a62, .9)
ARCH = .615; ARCH_Y = {F['z']: .549, R['z']: .537} # wheel-arch radius and centre heights: room for 7 cm of bump travel and 30 degrees of lock
@contextmanager
def light(m):
    """Coarser tessellation for what is only seen through glass or from below."""
    old = m.lod; m.lod = old + 1
    try: yield
    finally: m.lod = old
def thrifty(m):
    """One bevel segment on thin pieces and fewer rings along bent bars: nobody sees the difference, the budget does."""
    box, tube = m.box, m.tube
    m.box = lambda w, h, d, c, p=(0, 0, 0), r=(0, 0, 0), b=None, seg=2, taper=None: box(w, h, d, c, p, r, b, 1 if min(w, h, d) < .05 else seg, taper)
    def bar(pts, rad, c, seg=12, per=8, **k):
        keep = k.pop('keep', False)
        w = max(rad) if isinstance(rad, (list, tuple)) else rad
        if m.lod and not keep and w < .009 and not (len(pts) == 2 and c is CHROME and w > .0075): return # wires vanish in the light build
        if m.lod and len(pts) > 4: k['straight'] = True
        if len(pts) == 2 and (c['c'] >> 8 & 255) > 80: # rings near buried ends, or their occlusion darkens the whole bar
            a, b = Vector(pts[0]), Vector(pts[1]); l = (b - a).length; ra, rb = rad if isinstance(rad, (list, tuple)) else (rad, rad)
            if l > .1: f = min(.3, .035 / l); pts = [a, a.lerp(b, f), a.lerp(b, 1 - f), b]; rad = [ra, lerp(ra, rb, f), lerp(ra, rb, 1 - f), rb]; k['straight'] = True
        tube(pts, rad, c, seg, per if k.get('straight') else max(2, round(per * .6)), **k)
    m.tube = bar
def beam(m, prof, st, c, caps=True, crease=.8):
    """Folded-steel beam: closed (y, z) section swept over stations (x, dz, scale)."""
    cy = sum(p[0] for p in prof) / len(prof); cz = sum(p[1] for p in prof) / len(prof); P = [[(x, cy + (y - cy) * k, cz + (z - cz) * k + dz) for y, z in prof] for x, dz, k in st]
    if caps: P = [[(P[0][0][0], lerp(q[1], cy, .97), lerp(q[2], cz + st[0][1], .97)) for q in P[0]]] + P + [[(P[-1][0][0], lerp(q[1], cy, .97), lerp(q[2], cz + st[-1][1], .97)) for q in P[-1]]]
    n = len(P); m.grid(P, c, close_u=True, sub=1, crease=lambda i, j, d: crease if d == 'v' else (.9 if i in (1, n - 2) else .6))
hw = keys((-2.34, .925), (-2.1, .960), (-1.4, .985), (0, .985), (1.4, .980), (2.0, .958), (2.31, .925))
belt = keys((-2.34, 1.245), (-1.5, 1.255), (.9, 1.252), (1.3, 1.241), (1.9, 1.226), (2.31, 1.195))
low = keys((-2.34, .735), (.9, .735), (2.0, .905), (2.31, .910)); high = keys((-2.34, 1.030), (.9, 1.030), (2.0, 1.150), (2.31, 1.158))
bot = keys((-2.34, .66), (-1.9, .60), (1.9, .60), (2.31, .68))
roof = keys((-2.30, 1.262), (-2.22, 1.56), (-2.13, 1.850), (-2.0, 1.895), (-1.5, 1.920), (-.4, 1.930), (.2, 1.922), (.50, 1.875), (.80, 1.500), (.97, 1.272))
railx = keys((-2.30, .885), (-2.13, .815), (.50, .815), (.97, .885))
Z = [-2.34, -2.30, -2.13, -2.00, -1.50, -.98, -.93, -.88, -.50, -.12, -.07, -.02, .22, .50, .80, .97, 1.05, 1.28, 1.62, 1.98, 2.20, 2.27, 2.31]
def ring(z):
    w, yb, by = hw(z), bot(z), belt(z); L = [(0, yb), (w * .36, yb), (w * .68, yb), (w * .855, yb + .002), (w * .955, yb + .010)]
    a, b = low(z), high(z); S = [(w * .985, yb + .060), (w * 1.004, a), (w * 1.004, b), (w * .984, lerp(b, by, .55)), (w * .958, by)]
    if -2.31 < z < .98:
        h, x = roof(z), railx(z); g = smooth(by + .02, by + .30, h); T = [(x + .022, lerp(by + .010, h - .092, g)), (x - .022, lerp(by + .014, h - .024, g)), (x * .52, h), (0, h + .010 * g)]
    else:
        up = .030 * smooth(1.0, 1.3, z) * smooth(2.36, 2.1, z); T = [(w * .875, by + .008), (w * .60, by + .020), (w * .34, by + .024 + up), (0, by + .030 + up)]
        if z < -2: T = [(w * .84, by + .006), (w * .60, by + .010), (w * .32, by + .012), (0, by + .013)]
    q = []
    for i, (x, yy) in enumerate(L + S + T):
        d = 0; bow = 1 - (x / w) ** 2
        if z > 2.18: d = .035 * bow * smooth(2.18, 2.31, z)
        if z < -2.2: d = -.022 * bow
        if i >= 10 and .2 < z < 1.2: d = .075 * (1 - (x / .9) ** 2) * smooth(.2, .5, z)
        q.append((x, yy, z + d))
    return q
def shell(m):
    mouth = {**mat(0x0a0a0b, .8, .1, 0, .4), 'recess': .075}
    WIN = [(-2.00, -.98), (-.88, -.12), (-.02, .80)]
    def label(k, j):
        if k == 'F': return mouth if j[1] == 2 and j[0] < 3 else PAINT
        if k == 'B': return PAINT
        z = (Z[k] + Z[k + 1]) / 2
        if j in (11, 12) and (.50 < z < .97 or -2.30 < z < -2.13): return GLASS
        if j == 9 and any(a < z < b for a, b in WIN): return GLASS
        return PAINT
    def groove(k, j, d):
        if k == 'F': return False
        if k == 'B': return (d == 'v' and j[0] == 3 and j[1] >= 1) or (d == 'u' and j[1] == 1 and j[0] < 3)
        z = Z[k]
        if d == 'u': return (z == -.07 and 5 <= j < 11) or (z == -.93 and 6 <= j < 11) or (z == .97 and 5 <= j < 9) or (z in (1.05, 2.27) and j >= 10)
        n = Z[min(k + 1, len(Z) - 1)]; return (j == 5 and -.93 <= z < .97) or (j == 11 and -.93 <= z < .50) or (j == 10 and 1.05 <= z < 2.27)
    def crease(k, j, d):
        if k == 'F': return .9 if (d == 'u' and j[1] in (2, 3) and j[0] < 3) or (d == 'v' and j[0] == 3 and j[1] == 2) else .5 if d == 'u' and j[1] == 5 else 0
        if k == 'B': return .6 if d == 'u' and j[1] == 2 else 0
        z = Z[k]
        if d == 'v':
            if j in (9, 10) and -2.1 < z < .9: return .85
            return {4: .5, 6: .75, 7: .75, 8: .35, 9: .55, 11: .45, 12: .35 if z > 1 else 0}.get(j, 0)
        if z in (-2.34, 2.31): return .55
        if j == 9 and any(z in w for w in WIN): return .85
        if j >= 11 and z in (.50, .97, -2.30, -2.13): return .7
        return 0
    def cap(end, c, r, p):
        x, y, z = p
        if end == 'F' and r == 1: z -= .03
        if end == 'B' and r in (1,): z += .015
        return x, y, z
    m.shell([ring(z) for z in Z], 4, 9, label, groove, crease, cap, cuts=[(t['z'], ARCH_Y[t['z']], ARCH + .014 * bool(m.lod), xi, 1.3) for t, xi in ((F, .44), (R, .66))], gasket=(.0085, CHROME, .002))
    for t in (F, R): fender(m, t)
def fender(m, t, w=.055, out=.095, a0=.10, n=36):
    """Bolt-on rubber wheel-arch extension: flat rim against the flank, rolled lip, inner return."""
    P = []; n = n * 2 // 3 if m.lod else n; ylo = .69; AY = ARCH_Y[t['z']]
    def X(y, z): q, _ = m.hit((3, max(y, ylo), z), (-1, 0, 0)); return q.x if q else .96
    for i in range(n + 1):
        a = lerp(a0, math.pi - a0, i / n); c, s = math.cos(a), math.sin(a); row = []
        for rr, o in ((ARCH + w, -.004), (ARCH + w, .010), (ARCH + w * .62, .016), (ARCH + w * .52, .030), (ARCH + w * .30, out * .80), (ARCH + w * .16, out * .96), (ARCH + .003, out), (ARCH - .008, out - .010), (ARCH - .006, -.05)): k = max(rr, ARCH + .015); row.append((X(AY + s * k, t['z'] + c * k) + o, AY + s * rr, t['z'] + c * rr))
        P.append(row)
    for _ in m.sides():
        m.grid([[r[i] for i in (0, 2, 4, 5, 6, 8)] for r in P] if m.lod else P, PLASTIC, sub=0)
        if m.lod: continue
        for a in np.linspace(.25, math.pi - .25, 9): k = ARCH + w * .80; y, z = AY + math.sin(a) * k, t['z'] + math.cos(a) * k; m.cyl(.010, .012, STEEL, (X(y, z) + .016, y, z), axis='x', seg=6, b=.003)
def strip(m, pts, w, t, c, sub=0):
    """Moulding that lies on the flank through (z, y) points."""
    P = []
    for i, (z, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = (-d.y, d.x); row = []
        for k, o in ((-.5, -.003), (-.5, t * .55), (-.28, t), (.28, t), (.5, t * .55), (.5, -.003)): q, _ = m.hit((3, y + n[1] * k * w, z + n[0] * k * w), (-1, 0, 0)); row.append(((q.x if q else .95) + o, y + n[1] * k * w, z + n[0] * k * w))
        P.append(row)
    m.grid(P, c, sub=sub)
    for e in (0, -1): m.grid([P[e][:3], P[e][:2:-1]], c, sub=0)
def cabin(m):
    m.box(1.77, .03, 1.52, CLOTH, (0, .74, .03)); m.box(1.28, .03, 1.52, CLOTH, (0, .74, -1.46)); m.box(.84, .44, .03, DASH, (0, .95, .98)); m.box(1.70, .07, .03, DASH, (0, 1.20, .98)); m.box(1.66, .5, .03, DASH, (0, 1.0, -2.22))
    m.cushion(1.66, .20, .30, DASH, (0, 1.20, .82), k=.35); m.cushion(.46, .13, .16, DASH, (.40, 1.29, .72), k=.35); m.box(.36, .20, .03, mat(0x4a2c16, .4), (-.36, 1.17, .672), b=.01); m.box(.26, .22, .8, DASH, (0, .86, .25), b=.04)
    for x in (.33, .47): m.lathe([(.001, .0), (.045, .0), (.05, .006), (.055, 0)][::-1], CHROME, (x, 1.295, .646), (0, math.pi, 0), seg=20, axis='z')
    SEAT = mat(0x5a4632, .7, 0, 0, .3)
    for x in (-.42, .42): m.box(.40, .10, .36, IRON, (x, .80, .02), b=.02); seat(m, (x, .90, .02), c=SEAT, w=.54)
    m.box(1.20, .14, .42, IRON, (0, .81, -.88), b=.02); m.cushion(1.28, .17, .50, SEAT, (0, .92, -.86), k=.4); m.cushion(1.28, .52, .16, SEAT, (0, 1.20, -1.12), (-.22, 0, 0), k=.4)
    driver(m, (.42, .92, .04), suit=0x6a5a3e, helmet=0xe4d6b8, stripe=0x7a1f1c, wheel=(0, .33, .50), tilt=-.75)
    for s in m.sides(): m.box(.03, .48, 1.50, DASH, (.885, .98, .02), b=.008)
    m.cushion(.60, .40, .60, mat(0x6b6a4a, .9), (-.33, .935, -1.62), k=.3); m.box(.56, .42, .5, mat(0x6d4e2c, .8), (.34, .96, -1.60), b=.02); m.cushion(.5, .22, .34, mat(0x7b2f22, .9), (.34, 1.26, -1.60), k=.45)
    m.box(.24, .06, .05, DASH, (0, 1.78, .52), b=.02); q = m.hit((0, 9, .44), (0, -1, 0))[0]; m.tube([(0, 1.79, .51), (0, q.y - .004, .44)], .009, DASH, seg=8) # inside mirror
def marker(m, w, h, o, d, glow, ribs=4):
    """Lamp seated on the panel hit by the ray o, d: rubber pad, bright frame, moulded lens standing in it."""
    q, n = m.hit(o, d)
    with m.at(q, (-math.asin(clamp(n.y, -1, 1)), math.atan2(n.x, n.z), 0)):
        m.box(w + .030, h + .030, .024, RUBBER, (0, 0, -.006), b=.006); m.box(w + .020, h + .020, .022, CHROME, (0, 0, .003), b=.006); m.box(w, h, .016, glow, (0, 0, .011), b=.005)
        if not m.lod: [m.box(w * .86 if w > h else .004, .004 if w > h else h * .92, .004, but(glow, E=glow['E'] * .6), (0, h * ((i + 1) / (ribs + 1) - .5), .019) if w > h else (w * ((i + 1) / (ribs + 1) - .5), 0, .019), b=0) for i in range(ribs)]
def face(m):
    zf = 2.335 # plane of the grille
    # stamped cream grille with upright slots between two lamp dishes
    m.box(1.10, .054, .034, CREAM, (0, 1.134, zf - .012), b=.012); m.box(1.10, .046, .034, CREAM, (0, .928, zf - .012), b=.012); n = 12
    for i in range(n + 1): x = (i / n - .5) * 1.03; m.box(.036, .20, .030, CREAM, (x, 1.031, zf - .014), b=.010, seg=1)
    m.box(1.08, .22, .01, GAP, (0, 1.031, zf - .050), b=0)
    for i in range(5): m.box(1.04, .004, .02, IRON, (0, .965 + i * .032, zf - .040), b=0)
    m.box(.22, .034, .010, GLOSS, (0, 1.134, zf + .008), b=.004); m.text('NOMAD', .030, CHROME, (0, 1.133, zf + .014), t=.004)
    for s in m.sides():
        m.box(.265, .252, .034, CREAM, (.670, 1.031, zf - .030), b=.012); m.lathe([(.122, -.03), (.130, .004), (.138, .010), (.146, .004), (.150, -.02)][::-1], CREAM, (.655, 1.036, zf - .006), seg=36, axis='z'); headlamp(m, .655, 1.036, zf + .016, .104)
        marker(m, .046, .185, (.862, 1.030, 9), (0, 0, -1), AMBER, 2)
    # winch bumper: folded steel with a well, tow points and hoops
    SEC = [(.800, 2.300), (.812, 2.440), (.786, 2.492), (.640, 2.500), (.606, 2.466), (.600, 2.300)]
    beam(m, SEC, [(-1.0, -.170, .90), (-.985, -.155, .97), (-.68, -.012, 1), (-.62, 0, 1), (.62, 0, 1), (.68, -.012, 1), (.985, -.155, .97), (1.0, -.170, .90)], POWDER)
    for s in m.sides():
        m.box(.10, .13, .34, IRON, (.44, .70, 2.27), b=.01); m.box(.014, .16, .24, POWDER, (.16, .735, 2.56), b=.004)
        # shackle
        m.box(.030, .085, .13, POWDER, (.70, .69, 2.525), b=.012); m.tube([(.70 - .036, .695, 2.560), (.70 - .042, .655, 2.585), (.70, .620, 2.600), (.70 + .042, .655, 2.585), (.70 + .036, .695, 2.560)], .013, mat(0xb8281a, .35, .2), seg=10, per=5); m.cyl(.014, .105, STEEL, (.70, .697, 2.560), axis='x', seg=10)
        bolts(m, [(.56, .755, 2.499), (.56, .650, 2.501)], .013)
        # hoops
        m.tube([(.43, .80, 2.48), (.43, .98, 2.545), (.42, 1.13, 2.545), (.36, 1.215, 2.535), (.24, 1.232, 2.535), (0, 1.235, 2.538)], .030, POWDER, seg=11, per=6)
        m.tube([(.90, .80, 2.385), (.925, .98, 2.405), (.920, 1.12, 2.405), (.86, 1.195, 2.425), (.72, 1.212, 2.47), (.55, 1.195, 2.52), (.428, 1.135, 2.545)], .025, POWDER, seg=12, per=7)
        m.tube([(.43, .955, 2.542), (.66, .905, 2.500), (.924, .955, 2.402)], .017, POWDER, seg=10, per=6)
        for x, y, z in ((.43, .80, 2.48), (.90, .79, 2.375)): m.lathe([(.052, -.004), (.052, .008), (.034, .014), (.030, .030)], POWDER, (x, y + .012, z), seg=18)
        # yellow spots on the bar
        m.box(.05, .016, .07, POWDER, (.22, 1.020, 2.53), b=.004); m.cyl(.012, .05, STEEL, (.22, 1.040, 2.53), seg=8); headlamp(m, .22, 1.130, 2.595, .082, glow=FOG, ring=CHROME)
        m.sph(.086, GLOSS, (.22, 1.130, 2.560), (-math.pi / 2, 0, 0), s=(1, .9, 1), seg=28, cut=math.pi / 2); m.tube([(.22, 1.130, 2.49), (.25, 1.05, 2.48), (.30, .99, 2.49), (.40, .94, 2.52)], .006, RUBBER, seg=6)
    m.tube([(-.43, 1.015, 2.545), (.43, 1.015, 2.545)], .018, POWDER, seg=10)
    # winch in its well
    for s in m.sides(): m.cyl(.078, .05, POWDER, (.185, .745, 2.585), axis='x', seg=24); m.cyl(.066, .13, IRON, (.275, .745, 2.585), axis='x', seg=20); [m.cyl(.070, .008, IRON, (.235 + i * .022, .745, 2.585), axis='x', seg=20, b=.002) for i in range(5)]; m.box(.028, .11, .03, POWDER, (.16, .745, 2.64), b=.006); m.cyl(.012, .11, CHROME, (.125, .745, 2.655), seg=10)
    m.cyl(.045, .34, STEEL, (0, .745, 2.585), axis='x', seg=16); m.tube([(-.155 + .31 * (i / 56 if i <= 56 else 1), .745 + .060 * math.sin(i * .9), 2.585 + .060 * math.cos(i * .9)) for i in range(57)], .0105, BRASS, seg=5, straight=True) if not m.lod else m.cyl(.066, .31, BRASS, (0, .745, 2.585), axis='x', seg=12)
    for y in (.695, .795): m.cyl(.012, .30, CHROME, (0, y, 2.655), axis='x', seg=10)
    m.tube([(.04, .70, 2.64), (.10, .69, 2.665), (.30, .66, 2.62), (.655, .665, 2.605)], .009, BRASS, seg=6); m.tor(.022, .008, mat(0xb8281a, .35, .2), (.655, .655, 2.612), seg=16, seg2=8)
    m.box(.50, .022, .16, POWDER, (0, .66, 2.58), b=.006)
    m.grid([[(-w, y, z), (-w + .05, y - .012, z), (w - .05, y - .012, z), (w, y, z)] for w, y, z in ((.60, .625, 2.470), (.60, .575, 2.450), (.58, .500, 2.330), (.55, .465, 2.200), (.52, .455, 1.900))], IRON, thick=.012, sub=0) # skid plate bolted under the bumper
    for x in (-.36, -.12, .12, .36): m.tube([(x, .555, 2.442), (x, .484, 2.330), (x, .449, 2.200), (x, .440, 1.920)], .012, IRON, seg=6, straight=True)
    bolts(m, [(x, .590, 2.468) for x in (-.48, -.24, 0, .24, .48)], .011)
def tail(m):
    for s in m.sides():
        with m.at((.862, 0, -2.342), (0, math.pi - .12, 0)): m.box(.118, .400, .035, CHROME, (0, 1.045, 0), b=.012); [m.box(.096, h, .040, g, (0, y, .012), b=.010) for y, h, g in ((1.185, .085, AMBER), (1.052, .165, TAILL), (.900, .088, mat(0xe8e4dc, .15, 0, .25, .2)))]; [m.box(.074, .004, .005, but(TAILL, E=.9), (0, .987 + i * .026, .0325), b=0) for i in range(6)] if not m.lod else 0
        m.box(.10, .13, .30, IRON, (.44, .68, -2.28), b=.01); m.box(.30, .014, .11, mat(0x3a3d40, .8, .3), (.76, .745, -2.41), b=.003)
        if not m.lod: [m.cyl(.008, .006, STEEL, (.64 + i * .04, .755, -2.38 - j * .05), seg=6) for i in range(7) for j in (0, 1)]
        exhaust(m, [(.36, .52, -1.0), (.42, .74, -1.42), (.48, .60, -1.92), (.72, .52, -2.10), (.95, .50, -2.34)], .036, STEEL)
        m.box(.012, .27, .30, RUBBER, (.90, .50, -2.055), (0, math.pi / 2, 0), b=.003) # mud flap
        m.box(.012, .27, .30, RUBBER, (.90, .50, .805), (0, math.pi / 2, 0), b=.003)
        for y in (.86, 1.14): m.cyl(.015, .09, POWDER, (.785, y, -2.350), seg=12)
    m.plate([(-.96, .62), (.96, .62), (.98, .68), (.96, .74), (-.96, .74), (-.98, .68)], .02, POWDER, (0, 0, -2.47), b=.007); m.box(1.90, .02, .16, POWDER, (0, .735, -2.40), b=.005); m.box(1.86, .02, .14, POWDER, (0, .625, -2.40), b=.005)
    for s in m.sides(): m.box(.02, .12, .15, POWDER, (.955, .68, -2.40), b=.005)
    m.box(.07, .07, .16, IRON, (0, .60, -2.44), b=.006); m.box(.05, .02, .14, STEEL, (0, .60, -2.55), b=.005); m.sph(.030, CHROME, (0, .655, -2.58), seg=16); m.cyl(.014, .04, CHROME, (0, .62, -2.58), seg=10)
    plate(m, (-.47, .855, -2.382), 'NOMAD 80', (0, math.pi, 0), w=.44, h=.115); m.box(.30, .035, .05, CHROME, (-.47, .935, -2.385), b=.012)
    q = m.hit((-.05, 1.225, -9), (0, 0, 1))[0]; m.cyl(.022, .05, BLACK, (-.05, 1.225, q.z - .012), axis='z', seg=14, b=.006); m.tube([(-.05, 1.225, q.z - .030), (-.12, 1.270, q.z - .026), (-.40, 1.40, -2.305)], [.009, .008, .006], BLACK, seg=6) # rear wiper
def flanks(m):
    for s in m.sides():
        for z in (.185, -.70): # door handles in dished pans
            q, n = m.hit((3, 1.125, z), (-1, 0, 0)); m.box(.008, .050, .185, CHROME, (q.x + .001, 1.125, z), (0, 0, .09), b=.003); m.box(.022, .022, .150, CHROME, (q.x + .022, 1.132, z), b=.008); [m.box(.026, .024, .020, CHROME, (q.x + .010, 1.132, z + e), b=.006) for e in (-.066, .066)]; m.cyl(.010, .008, STEEL, (q.x + .006, 1.095, z - .06), axis='x', seg=12)
        # bright frame round the wood, broken at the shut lines and the arches
        off = lambda y: math.sqrt((ARCH + .064) ** 2 - (y - .545) ** 2) # where the flare ends at height y
        for y in (1.020, .748):
            for a, b in ((min(.955, F['z'] - off(y)), -.060), (-.080, max(-.915, R['z'] + off(y))), (R['z'] - off(y), -2.27)): strip(m, [(lerp(a, b, t), y) for t in np.linspace(0, 1, 5)], .020, .011, CHROME)
        strip(m, [(-2.268, .75), (-2.268, .88), (-2.268, 1.02)], .020, .011, CHROME)
        for z, y0, y1 in ((.955, 1.06, 1.10), (-.055, .70, .74), (-.055, 1.08, 1.12)): q, n = m.hit((3, y0, z), (-1, 0, 0)); m.cyl(.011, .055, IRON, (q.x + .004, (y0 + y1) / 2, z + .002), seg=10)
        # gutter, vent-window bar, cowl hinge
        m.tube([(railx(z) + .012, roof(z) - .050, z) for z in (-2.08, -1.5, -.8, 0, .46)], .011, CREAM, seg=8, per=4); m.tube([m.hit((3, lerp(1.256, 1.768, t), lerp(.53, .47, t)), (-1, 0, 0))[0] + Vector((.002, 0, 0)) for t in np.linspace(0, 1, 7)], .010, CHROME, seg=8, per=2)
        p = Vector((1.115, 1.42, .66)) # two-legged mirror standing on the door skin
        for i, z in enumerate((.735, .575)):
            q, n = m.hit((3, 1.205, z), (-1, 0, 0)); m.lathe([(.026, -.004), (.026, .006), (.016, .012), (.001, .013)], CHROME, q, tuple(n.to_track_quat('Y', 'Z').to_euler()), seg=16)
            if i == 0: mirror(m, p, 0x1c1d1f, w=.19, h=.15, arm=q - p)
            else: m.tube([q, q.lerp(p, .45) + Vector((0, .012, 0)), p], .011, CHROME, seg=8, per=4)
        # rock slider with steps
        m.tube([(.62, .60, .74), (.92, .545, .725), (1.055, .525, .60), (1.085, .52, .42), (1.085, .52, -.36), (1.055, .525, -.54), (.92, .545, -.665), (.62, .60, -.68)], .036, POWDER, seg=11, per=5); m.tube([(.90, .54, .70), (.90, .54, -.64)], .026, POWDER, seg=10)
        for z in (.52, .20, -.14, -.46): m.tube([(.50, .60, z), (1.08, .525, z)], .024, POWDER, seg=10)
        for z in (.36, -.30):
            m.box(.17, .014, .40, STEEL, (.995, .556, z), b=.004)
            if not m.lod: [m.cyl(.012, .012, STEEL, (.95 + i * .045, .566, z - .15 + j * .075), seg=6, b=0) for i in range(3) for j in range(5)]
        marker(m, .095, .034, (3, .875, 2.185), (-1, 0, 0), AMBER, 2)
    # fuel flap, snorkel and fender badge
    q, n = m.hit((3, 1.12, -2.13), (-1, 0, 0)); m.lathe([(.001, .014), (.045, .014), (.056, .008), (.064, -.004)][::-1], CHROME, (q.x, 1.130, -2.13), (0, 0, .08), seg=28, axis='x'); m.box(.012, .016, .07, CHROME, (q.x + .016, 1.130, -2.13), b=.004)
    m.cushion(.060, .115, .30, PLASTIC, (.980, 1.185, 1.13), (0, 0, .10), k=.3); m.tube([(.975, 1.195, 1.20), (.995, 1.225, 1.08), (.995, 1.33, .955), (.958, 1.60, .752), (.925, 1.83, .582), (.916, 1.94, .540), (.915, 2.00, .540)], [.034, .042, .040, .038, .038, .041, .044], PLASTIC, seg=16, per=6)
    for t in ((.99, 1.43, .872, .915), (.94, 1.74, .643, .86)): m.box(.10, .035, .05, PLASTIC, (t[0] - .035, t[1], t[2]), (-.6, 0, 0), b=.010)
    q = lambda w, y0, y1, z: [(.915 - w, y0, z), (.915 + w, y0, z), (.915 + w, y1, z), (.915 - w, y1, z)]
    m.grid([q(.01, 2.03, 2.05, .478), q(.046, 1.985, 2.092, .480), q(.054, 1.972, 2.104, .53), q(.060, 1.980, 2.106, .635)], PLASTIC, close_u=True, sub=2, crease=lambda i, j, d: .8 if i == 3 and d == 'u' else .4 if d == 'v' else 0); m.box(.108, .112, .01, GAP, (.915, 2.043, .622), b=.02); [m.box(.108, .007, .012, PLASTIC, (.915, 2.008 + i * .023, .630), b=0) for i in range(4)]
def bonnet(m):
    y = lambda x, z: m.hit((x, 9, z), (0, -1, 0))[0].y
    # gun table on the right wing of the bonnet
    x, z = -.60, 1.33; h = y(x, z); m.box(.34, .024, .50, POWDER, (x, h + .012, z), (.03, 0, 0), b=.006); bolts(m, [(x + a * .145, h + .024 - b * .0066, z + b * .22) for a in (-1, 1) for b in (-1, 0, 1)], .012, STEEL, 'y'); m.box(.20, .03, .38, IRON, (x, h + .030, z), b=.006)
    for i in range(7): m.box(.60, .006, .012, GAP, (0, y(0, 1.10 + i * .0) + .001, 1.105 + i * .020), b=0) if i < 4 else None # cowl vents
    for x in (.10, -.66): m.cyl(.020, .055, IRON, (x, 1.312, .984), seg=12) # wiper spindles in the cowl
    wiper(m, .10, .62, 1.33, 1.66); wiper(m, -.66, -.14, 1.33, 1.66)
    for s in m.sides():
        m.box(.020, .012, .10, PLASTIC, (.70, y(.70, 2.12) + .006, 2.12), b=.004); m.box(.030, .035, .05, RUBBER, (.70, y(.70, 2.20) + .010, 2.215), b=.008); m.tube([(.70, y(.7, 2.12) + .02, 2.12), (.70, y(.7, 2.2) + .032, 2.215)], .006, STEEL, seg=6) # rubber bonnet catches
        m.cyl(.016, .010, BLACK, (.34, y(.34, 1.16) + .004, 1.16), seg=12)
    m.box(.05, .012, .16, CHROME, (0, y(0, 2.16) + .005, 2.16), b=.005); m.lathe([(.024, 0), (.018, .012), (.010, .030), (.016, .046), (.001, .062)], CHROME, (0, y(0, 2.16) + .008, 2.18), seg=18)
def chassis(m):
    underbody(m, F, R, .60, .86, -2.2, 2.2)
    m.sph(.14, IRON, (-.22, F['r'], F['z']), s=(1, 1, 1.1), seg=20); m.lathe([(.09, 0), (.12, .02), (.12, .05), (.09, .07)], IRON, (-.22, F['r'], F['z'] + .10), seg=18, axis='z')
    for t in (F, R):
        for s in m.sides():
            for i in range(4): e = .58 - i * .10; m.tube([(.45, .635 - i * .020 + .10 * (e / .58) ** 2 * 1.0 - .10 * 0, t['z'] + e), (.45, .540 - i * .017, t['z']), (.45, .635 - i * .020 + .10 * (e / .58) ** 2, t['z'] - e)], .034, IRON, seg=8, per=6, squash=(.26, 1))
            m.box(.10, .11, .12, STEEL, (.45, .525, t['z']), b=.01); spring(m, (.565, .53, t['z'] + .10), (.545, .96, t['z'] + .14), r=.046, turns=5, wire=.007 if m.lod > 1 else .008); [m.cyl(.056, .012, IRON, (.565 - k * .02, .53 + k * .43, t['z'] + .10 + k * .04), seg=14, b=.002) for k in (.055, .945)]; m.box(.18 if t is R else .16, .05, .07, IRON, (.57 if t is R else .50, .965, t['z'] + .14), b=.01); m.box(.05, .09, .10, IRON, (.565, .525, t['z'] + .06), b=.008)
    m.tube([(-.60, .47, F['z'] + .15), (.60, .47, F['z'] + .15)], .020, STEEL, seg=8); m.tube([(-.55, .49, F['z'] + .19), (.38, .58, F['z'] + .24)], .018, STEEL, seg=8)
def pedestal(m):
    x, y, z = 0, 2.10, .20; h = 1.928; m.box(.34, .03, .34, POWDER, (0, h + .008, z), b=.008); m.cyl(.13, y - h - .02, IRON, (0, (y + h) / 2 - .01, z), seg=24); m.cyl(.315, .024, POWDER, (0, y - .012, z), seg=40); bolts(m, [(a * .14, h + .026, z + b * .14) for a in (-1, 1) for b in (-1, 1)], .014, STEEL, 'y')
    for i in range(6):
        with m.at((0, 0, z), (0, i * TAU / 6 + .5, 0)): m.plate([(.12, h + .03), (.17, h + .03), (.30, y - .03), (.12, y - .03)], .012, POWDER, b=.002)
def crate(m, w, h, d, p, r=(0, 0, 0), c=0x8a6a42, L='part:rack', text=None):
    W = mat(c, .78, 0, 0, .7, L); D = mat(lerp_hex(c, .8), .8, 0, 0, .7, L); S = but(IRON, layer=L)
    with m.at(p, r):
        if m.lod: m.box(w + .01, h + .02, d + .01, W, b=0); return
        m.box(w - .03, h - .02, d - .03, D, b=0); n = max(2, round(h / .11)); k = h / n
        for i in range(n):
            y = -h / 2 + (i + .5) * k
            for s in (-1, 1): m.box(w, k - .007, .016, W, (0, y, s * (d / 2 - .010)), b=.003, seg=1); m.box(.016, k - .007, d - .03, W, (s * (w / 2 - .010), y, 0), b=.003, seg=1)
        nd = max(3, round(d / .11)); kd = (d + .02) / nd
        for i in range(nd): m.box(w + .02, .018, kd - .006, W, (0, h / 2 + .005, -d / 2 - .01 + (i + .5) * kd), b=.003, seg=1)
        for s in (-1, 1):
            for e in (-1, 1): m.box(.05, h, .016, W, (s * (w / 2 - .035), 0, e * (d / 2 + .004)), b=.003, seg=1); m.box(.022, .05, .05, S, (s * (w / 2 - .004), -h / 2 + .025, e * (d / 2 - .014)), b=.002, seg=1)
        for s in (-1, 1): m.tube([(s * w * .27, -h / 2, d / 2 + .010), (s * w * .27, h / 2 + .010, d / 2 + .010), (s * w * .27, h / 2 + .020, d / 2 - .01), (s * w * .27, h / 2 + .020, -d / 2 + .01), (s * w * .27, h / 2 + .01, -d / 2 - .010), (s * w * .27, -h / 2, -d / 2 - .010)], .016, S, seg=6, straight=True, squash=(.2, 1))
        if text: m.text(text, h * .26, mat(0x1c1610, .8, layer=L), (0, 0, -d / 2 - .004), (0, math.pi, 0), t=.003)
def lerp_hex(c, k): return sum(int(((c >> s) & 255) * k) << s for s in (16, 8, 0))
def rack(m):
    L = 'part:rack'; T = but(POWDER, layer=L); z0, z1, x = -2.02, .56, .73
    lo, hi = 2.015, 2.150
    for y, r in ((lo, .020), (hi, .017)): m.tube([(-x + .05, y, z1), (x - .05, y, z1), (x, y, z1 - .05), (x, y, z0 + .05), (x - .05, y, z0), (-x + .05, y, z0), (-x, y, z0 + .05), (-x, y, z1 - .05)], r, T, seg=10, closed=True, straight=True)
    for s in m.sides():
        for z in np.linspace(z1 - .10, z0 + .10, 7): m.cyl(.011, hi - lo, T, (x, (lo + hi) / 2, z), seg=8, b=0)
        for z in (.36, -.42, -1.20, -1.94): xg = railx(z) + .018; m.tube([(x - .02, lo, z), (x + .04, lo - .03, z), (xg, roof(z) - .020, z)], .013, T, seg=8, per=4); m.box(.045, .055, .075, T, (xg + .004, roof(z) - .042, z), b=.008); m.cyl(.007, .03, but(STEEL, layer=L), (xg + .030, roof(z) - .036, z), axis='x', seg=6, b=0)
    for px in (-.50, -.17, .17, .50): m.cyl(.011, hi - lo, T, (px, (lo + hi) / 2, z1), seg=8, b=0); m.cyl(.011, hi - lo, T, (px, (lo + hi) / 2, z0), seg=8, b=0)
    for z in np.arange(z0 + .10, -.16, .115): m.box(2 * x - .03, .012, .050, T, (0, lo + .004, z), b=.003, seg=1)
    for px in (-.45, .45): m.box(.03, .016, 2.5, T, (px, lo - .009, -.73), b=.003, seg=1)
    # lamp row
    for i in range(4):
        px = -.54 + i * .36; m.box(.03, .055, .012, T, (px, 2.060, z1 + .022), b=.003); q = but(FOG, layer=L); r = .066; y = 2.118
        with m.at((px, y, z1 + .080)):
            m.lathe([(.001, -r * 1.05), (r * .6, -r * .95), (r * .98, -r * .5), (r * 1.10, -r * .1), (r * 1.10, .006), (r * .98, .010), (r * .94, 0)], but(CHROME, layer=L), seg=30, axis='z'); m.lathe([(r * .95, 0), (r * .6, r * .10), (.001, r * .16)], q, seg=26, axis='z')
            if not m.lod: [m.box(.003, r * 1.7 * math.sqrt(1 - (j * .3) ** 2), .004, but(q, E=1.2), (j * .3 * r, 0, r * .12), b=0) for j in range(-2, 3)]
    # rolled canvas across the front of the load
    C = mat(0x8c7a50, .95, 0, 0, .8, L); r = .108; y, z = lo + .012 + r, -.60
    P = []
    for i, xx in enumerate(np.linspace(-.62, .62, 15)): k = 1 + .04 * math.sin(i * 2.1) - (.10 if i in (4, 10) else 0); P.append([(xx, y + math.sin(a) * r * k * (1 + .02 * math.sin(3 * a + i)), z + math.cos(a) * r * k * 1.04) for a in np.arange(14) * TAU / 14])
    m.grid(P, C, close_u=True, sub=1, flip=True)
    for s in m.sides(): m.grid([[(.62, y + math.sin(a) * r * k, z + math.cos(a) * r * k * 1.04) for a in np.arange(14) * TAU / 14] for k in (1, .5, .02)], but(C, c=0x6f6040), close_u=True, sub=0, flip=False); m.tube([(.628, y + math.sin(a) * r * .11 * a / 2.2, z + math.cos(a) * r * .11 * a / 2.2) for a in np.linspace(2, 18, 46)], .0055, C, seg=5, straight=True)
    for xx in (-.27, .27): m.tube([(xx, y + math.sin(a) * r * .95, z + math.cos(a) * r * .98) for a in np.arange(20) * TAU / 20], .017, mat(0x4a2e1a, .7, layer=L), seg=8, closed=True, straight=True, squash=(.35, 1)); m.box(.045, .012, .045, but(BRASS, layer=L), (xx, y + r * .98, z + .015), b=.004)
    # jerry cans, crates, kit bag
    with relayer(m, L):
        for i, c in enumerate((0x5b6b3a, 0x7d2a1c, 0x5b6b3a)): jerry(m, (.60 - i * .195, lo + .235, -.98), (0, 0, 0), c)
        m.tube([(.71, lo + .33, -.80), (.10, lo + .33, -.80)], .012, STEEL, seg=6, straight=True); m.tube([(.71, lo + .05, -.80), (.71, lo + .33, -.80)], .012, STEEL, seg=6); m.tube([(.71, lo + .33, -.80), (.71, lo + .33, -1.17), (.10, lo + .33, -1.17), (.10, lo + .33, -.80)], .012, STEEL, seg=6, straight=True)
        m.cushion(.58, .24, .34, mat(0x5f6b4c, .95), (.36, lo + .13, -1.44), (0, .05, 0), k=.42); [m.box(.03, .25, .35, mat(0x33291c, .8), (.36 + a, lo + .13, -1.44), (0, .05, 0), b=.01) for a in (-.16, .16)]; m.tube([(.24, lo + .225, -1.44), (.30, lo + .31, -1.44), (.42, lo + .31, -1.44), (.48, lo + .225, -1.44)], .010, mat(0x33291c, .8), seg=6)
        m.box(.56, .20, .30, mat(0x46503a, .55, .3), (-.38, lo + .11, -1.72), b=.012); m.box(.575, .05, .315, mat(0x4d583f, .55, .3), (-.38, lo + .215, -1.72), b=.010); [m.box(.05, .07, .012, STEEL, (-.38 + a, lo + .185, -1.722 - .16), b=.004) for a in (-.17, .17)]; m.tube([(-.658, lo + .15, -1.78), (-.70, lo + .15, -1.76), (-.70, lo + .15, -1.68), (-.658, lo + .15, -1.66)], .008, STEEL, seg=6); m.text('7.62', .075, mat(0xd8c88a, .7), (-.38, lo + .10, -1.872), (0, math.pi, 0), t=.003)
    crate(m, .60, .33, .52, (-.36, lo + .175, -1.12), (0, .03, 0), text='NOMAD')
    if not m.lod: # lashing
        RP = but(ROPE, layer=L); hitch = lambda x, z: [m.tor(.0245, .0075, RP, (x, hi, z + e), (0, .12, 0), axis='z', seg=16, seg2=6) for e in (-.008, .008)] # two turns round the rail
        for zz in (-1.00, -1.23): # over the crate, round a slat
            m.tube([(-.73, hi + .024, zz), (-.665, lo + .36, zz), (-.36, lo + .378, zz), (-.05, lo + .36, zz), (0.0, lo + .024, zz), (.01, lo + .016, zz)], .008, RP, seg=5, per=3); hitch(-.73, zz)
            m.tube([(.012, lo + .016, zz - .033), (.012, lo - .009, zz - .033), (.012, lo - .009, zz + .033), (.012, lo + .017, zz + .033)], .008, RP, seg=5, closed=True, straight=True)
        m.tube([(-.73, hi + .024, -1.62), (-.67, lo + .245, -1.62), (-.38, lo + .255, -1.62), (-.08, lo + .24, -1.60), (.10, lo + .23, -1.48), (.36, lo + .275, -1.46), (.62, lo + .22, -1.46), (.73, hi + .024, -1.45)], .008, RP, seg=5, per=3); hitch(-.73, -1.62); hitch(.73, -1.45)
def spare(m):
    L = 'part:spare'; x, y, z = .27, 1.22, -2.52
    with relayer(m, L):
        box = m.box; m.box = lambda *a, **k: box(*a, **{**k, 'b': 0})
        with m.at((x, y, z), (0, math.pi / 2, 0)): rim(m, .47, .24)
        m.box = box
        m.tube([(.80, .80, -2.44), (.62, .84, -2.44), (.27, 1.02, -2.425), (x, y, -2.42)], .026, POWDER, seg=10, per=5); m.tube([(.80, 1.16, -2.44), (.55, 1.19, -2.43), (x, y, -2.42)], .022, POWDER, seg=10, per=5); m.cyl(.028, .50, POWDER, (.80, .98, -2.44), seg=16); m.cyl(.034, .05, STEEL, (.80, .76, -2.44), seg=14); m.lathe([(.001, 0), (.10, 0), (.10, .012), (.04, .02), (.04, .06), (.001, .06)], POWDER, (x, y, -2.44), seg=20, axis='z'); m.tube([(x, y, -2.42), (-.02, 1.0, -2.425), (-.08, .80, -2.44)], .020, POWDER, seg=10)
def dish(m):
    L = 'part:dish'; S = but(STEEL, layer=L); I = but(POWDER, layer=L); W = mat(0xd8d2c0, .42, .2, 0, .7, L); zb = -2.10
    # mast clamped to the gutter, whip with beacon
    m.box(.06, .09, .07, I, (-.835, 1.855, -2.0), b=.008); m.tube([(-.835, 1.86, -2.0), (-.845, 2.0, -2.0), (-.845, 2.24, -2.0)], .016, I, seg=10); m.box(.13, .03, .035, I, (-.785, 2.150, -1.985), b=.006); m.lathe([(.012, 0), (.030, 0), (.034, .01), (.034, .07), (.020, .09), (.016, .16), (.001, .165)], I, (-.845, 2.22, -2.0), seg=18)
    m.cyl(.012, .03, I, (-.850, 3.335, -2.02), seg=10); m.tube([(-.845, 2.36, -2.0), (-.845, 2.80, -2.0), (-.850, 3.36, -2.02)], [.008, .006, .004], S, seg=6, keep=True); m.lathe([(.014, -.02), (.034, 0), (.036, .012), (.030, .05), (.001, .066)], mat(0xff3418, .3, 0, 5, 0, L), (-.850, 3.35, -2.02), seg=18); m.lathe([(.012, -.035), (.036, -.025), (.038, .002), (.030, .004)], I, (-.850, 3.35, -2.02), seg=18)
    # dish on a tripod
    c = (.47, 2.42, -1.96); top = lambda x, z: m.hit((x, 9, z), (0, -1, 0))[0].y; f = top(.47, -1.99); m.tube([(.47, f, -1.99), (.47, 2.36, -1.99)], .020, I, seg=12); m.lathe([(.075, -.012), (.075, .010), (.03, .018), (.022, .05)], I, (.47, f, -1.99), seg=20); m.tube([(.60, top(.60, -1.90) - .004, -1.90), (.475, 2.20, -1.985)], .010, I, seg=8); m.tube([(.34, top(.34, -1.90) - .004, -1.90), (.465, 2.20, -1.985)], .010, I, seg=8)
    with m.at((.47, 2.42, -1.99), (-.75, .35, 0)):
        R0 = .27; prof = [(R0 * k, .30 * R0 * k * k + .03) for k in (.02, .2, .4, .6, .8, .97, 1.0)]; m.lathe([(r, y - .010) for r, y in prof], W, seg=40, axis='z'); m.lathe(prof[::-1], W, seg=40, axis='z'); m.tor(R0, .008, W, (0, 0, .30 * R0 + .026), seg=40, seg2=8, axis='z')
        for i in range(8):
            with m.at(r=(0, 0, i * TAU / 8)): m.box(.012, R0 * .86, .012, S, (0, R0 * .50, .035), (.20, 0, 0), b=.002)
        for i in range(3): a = i * TAU / 3 + .5; m.tube([(math.cos(a) * R0 * .92, math.sin(a) * R0 * .92, .10), (math.cos(a) * .02, math.sin(a) * .02, .27)], .006, S, seg=6, keep=True)
        m.lathe([(.001, .25), (.030, .252), (.034, .27), (.034, .31), (.022, .33), (.001, .332)], but(BRASS, layer=L), seg=20, axis='z'); m.box(.09, .10, .08, I, (0, 0, -.015), b=.012)
def far_lugs(m, r, w):
    """The light tyre is slick in parts.wheel: a few plain blocks keep the off-road outline."""
    for i in range(20 if m.lod else 0):
        for s in (-1, 1):
            with m.at(r=((i + (.5 if s > 0 else 0)) / 20 * TAU, 0, 0)): m.box(w * .52, .050, r * .16, RUBBER, (s * w * .25, r - .010, 0), (0, s * .30, 0), b=0)
def rim(m, r, w):
    wheel(m, r, w, 'steel', 0xd8cfb8, off=True)
def wheels(m):
    for n, t in (('wf', F), ('wr', R)):
        with relayer(m, n): rim(m, t['r'], t['w']); far_lugs(m, t['r'], t['w'])
def make(lod):
    m = Model('nomad', A, lod); thrifty(m); shell(m); face(m); tail(m); flanks(m); bonnet(m)
    cabin(m)
    with light(m): chassis(m)
    pedestal(m); rack(m); spare(m); dish(m); return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
