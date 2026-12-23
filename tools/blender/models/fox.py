"""Desert Fox: a desert sand rail. Fibreglass tub on a tube frame, long-travel suspension, naked flat-four."""
from parts import *
from nomad import thrifty, light, far_lugs
A = dict(z0=-1.95, z1=1.95, y1=1.72, w=.98)
F = dict(x=.84, z=1.30, r=.42, w=.28); R = dict(x=.86, z=-1.20, r=.50, w=.44)
VIEWS = [((3.0, 1.6, 4.0), (0, .78, .15), 36), ((-3.2, 1.8, -3.9), (0, .85, -.25), 36), ((5.4, .95, .0), (0, .85, 0), 38), ((1.3, 1.0, 3.7), (.10, .68, 1.2), 34),
         ((2.3, .28, 3.1), (.1, .55, .6), 46), ((1.3, 3.6, 1.7), (0, .8, -.2), 44), ((2.2, 1.55, .9), (.2, .85, -.1), 46), ((-1.2, 1.25, -3.3), (0, .85, -1.3), 40), ((1.9, 1.1, -2.6), (.2, .75, -1.2), 40)]
CAGE = mat(0x1a1b1d, .30, .45, 0, .7); ARM = mat(0xd8d2c4, .38, .2, 0, .8); ALU = mat(0xa9acae, .36, .85, 0, .8); CAST = mat(0x7f8486, .55, .7, 0, .9); HOT = mat(0xb79c7c, .24, .95); TIN = mat(0xe8dfc8, .30, .15, 0, .7); WELD = mat(0x55585b, .45, .8); ORANGE = mat(0xcf4e14, .30, .15, 0, .6); RD = mat(0xb8281a, .38, .2); HOSE = mat(0x18181a, .7)
hw = keys((-.95, .545), (-.5, .605), (.30, .600), (.80, .505), (1.30, .345), (1.72, .215))
deck = keys((-.95, .850), (-.6, .885), (.30, .910), (.52, .925), (.90, .865), (1.40, .735), (1.72, .635))
keel = keys((-.95, .43), (.60, .41), (1.20, .46), (1.72, .535))
Z = [-.95, -.915, -.80, -.50, -.10, .25, .40, .52, .76, 1.02, 1.28, 1.50, 1.65, 1.72]
def ring(z):
    w, yb, by = hw(z), keel(z), deck(z); y = lambda t: lerp(yb, by, t); up = .055 * smooth(.40, .56, z) * smooth(1.80, 1.2, z)
    k = smooth(.6, 1.2, z); P = [(0, yb), (w * .30, yb), (w * .56, yb), (w * .74, yb + .002), (w * .84, yb + .022), (w * .945, y(.30)), (w * 1.0, y(.60)), (w * .998, y(.79)), (w * .955, y(.94))]
    P += [(w * .88, by), (lerp(.475, w * .66, smooth(.42, .9, z)) if z > -.85 else w * .8, by + .012 + up * .45), (w * .36, by + .014 + up * .85), (0, by + .016 + up)]; q = []
    for x, yy in P: q.append((x, yy, z + (.050 * (1 - (x / w) ** 2) * smooth(1.45, 1.72, z)) - .02 * (1 - (x / w) ** 2) * smooth(-.88, -.95, z)))
    return q
def shell(m):
    WELL = {**mat(0x2b2d2f, .62, .25, 0, .8), 'recess': .40}
    def label(k, j): return WELL if k not in ('F', 'B') and j >= 10 and -.80 <= Z[k] < .40 else PAINT
    def groove(k, j, d):
        if k in ('F', 'B'): return False
        z = Z[k]
        if d == 'u': return (z in (.52, 1.50) and j >= 9) or (z == .52 and 5 <= j < 9)
        return (j == 9 and .52 <= z < 1.50) or (j == 5 and -.80 <= z < .52)
    def crease(k, j, d):
        if k in ('F', 'B'): return .5 if (k == 'B' and (d == 'u' and j[1] in (0, 4))) else 0
        z = Z[k]
        if d == 'v': return .95 if j == 10 and -.80 <= z < .40 else {4: .55, 7: .55, 9: .3}.get(j, 0)
        return .95 if j >= 10 and z in (-.80, .40) else .7 if z == -.95 else .2 if z == 1.72 else 0
    m.shell([ring(z) for z in Z], 4, 8, label, groove, crease)
    y = lambda x, z: m.hit((x, 9, z), (0, -1, 0))[0].y
    # rolled coaming round the cockpit, fasteners round the bonnet
    L = [(.470, -.70), (.470, -.4), (.470, 0), (.468, .30), (.455, .385), (.36, .400), (0, .400), (-.36, .400), (-.455, .385), (-.468, .30), (-.470, 0), (-.470, -.4), (-.470, -.70), (-.455, -.785), (-.36, -.800), (0, -.800), (.36, -.800), (.455, -.785)]
    m.tube([(x, y(x * .999, z) + .008, z) for x, z in L], .019, RUBBER, seg=8, per=4, closed=True)
    if not m.lod:
        for s in m.sides():
            for z in (.60, .84, 1.08, 1.32): x = hw(z) * .80; q, n = m.hit((x, 9, z), (0, -1, 0)); m.lathe([(.001, .006), (.010, .006), (.014, .003), (.015, -.002)][::-1], CHROME, q + n * .001, (0, 0, -.25), seg=12); m.box(.016, .003, .003, IRON, q + n * .008, (0, .6, -.25), b=0)
            for z in (-.72, -.40, -.05, .30): q, n = m.hit((3, .50, z), (-1, 0, 0)); m.cyl(.009, .008, STEEL, (q.x + .002, .50, z), axis='x', seg=8)
        for z in (.70, .78, .86, .94): # bonnet louvres
            for s in m.sides(): q, n = m.hit((.17, 9, z), (0, -1, 0)); m.grid([[(.09, q.y + .004, z + .024), (.17, q.y + .000, z + .026), (.25, q.y - .006, z + .024)], [(.09, q.y + .022, z - .010), (.17, q.y + .020, z - .010), (.25, q.y + .012, z - .010)]], but(PAINT, region='T'), thick=.004, sub=1); m.box(.15, .012, .004, GAP, (.17, q.y + .010, z - .012), (0, 0, -.06), b=0)
    for s in m.sides(): # side louvres below the crease
        for i in range(5): z = .66 + i * .075; q, n = m.hit((3, .70, z), (-1, 0, 0)); m.box(.010, .115 - i * .008, .030, GAP, (q.x + .000, .70 + i * .002, z), (.25, math.atan2(-n.z, n.x) + .0, 0), b=.004); m.box(.016, .120 - i * .008, .012, ORANGE, (q.x + .006, .70 + i * .002, z + .016), (.25, math.atan2(-n.z, n.x) + .5, 0), b=.003)
    m.box(.86, .33, .012, ALU, (0, .645, -.962), b=.004); bolts(m, [(a * .39, .645 + b * .13, -.970) for a in (-1, -.33, .33, 1) for b in (-1, 1)], .010) # firewall
    m.box(.62, .012, 1.5, ALU, (0, .405, -.10), b=.003)
def weld(m, p, d, r):
    """Bead where a tube of radius r leaves joint p in direction d."""
    if m.lod: return
    v = Vector(d).normalized(); q = v.to_track_quat('Y', 'Z').to_euler()
    with m.at(Vector(p) + v * .0, tuple(q)): m.tor(r + .002, .0055, WELD, seg=12, seg2=4)
def gusset(m, p, a, b, l=.10, t=.006, c=CAGE):
    """Triangular plate with a lightening hole in the corner p between directions a and b."""
    P, u, v = Vector(p), Vector(a).normalized(), Vector(b).normalized(); n = u.cross(v).normalized(); bm = bmesh.new(); pts = [P + u * .015 + v * .015, P + u * l, P + u * l * .9 + v * .03, P + v * l * .9 + u * .03, P + v * l]
    f = bm.faces.new([bm.verts.new(q - n * t / 2) for q in pts]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[x for x in g['geom'] if isinstance(x, bmesh.types.BMVert)], vec=n * t); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
    if not m.lod:
        q = P + (u + v) * l * .34; e = n.to_track_quat('Y', 'Z').to_euler()
        with m.at(q, tuple(e)): m.cyl(l * .13, t + .002, GAP, seg=12, b=0); m.tor(l * .14, .003, c, (0, t / 2, 0), seg=10, seg2=4); m.tor(l * .14, .003, c, (0, -t / 2, 0), seg=10, seg2=4)
def frame(m):
    r = .024; a0, at, bt = (.545, .895, .60), (.455, 1.630, -.02), (.455, 1.645, -.62)
    # windscreen hoop, main hoop: one bent tube each
    half = [a0, (.525, 1.13, .435), (.485, 1.50, .135), (.462, 1.600, .030), (.415, 1.640, -.015), (.25, 1.645, -.02)]; m.tube(half + [(-x, y, z) for x, y, z in half[::-1]], r, CAGE, seg=12, per=5)
    half = [(.585, .40, -.66), (.600, .70, -.66), (.590, 1.02, -.655), (.505, 1.52, -.63), (.480, 1.610, -.625), (.425, 1.655, -.62), (.25, 1.660, -.62)]; m.tube(half + [(-x, y, z) for x, y, z in half[::-1]], r, CAGE, seg=12, per=5)
    m.tube([(-.572, 1.13, -.65), (.572, 1.13, -.65)], .019, CAGE, seg=10); m.tube([(-.56, 1.12, -.65), (.47, 1.60, -.625)], .019, CAGE, seg=10) # harness bar and diagonal
    for s in m.sides():
        m.tube([(.458, 1.625, -.03), (.462, 1.648, -.32), (.462, 1.645, -.61)], .022, CAGE, seg=12, per=5)
        m.tube([(.470, 1.625, -.625), (.475, 1.36, -1.02), (.470, .92, -1.60)], .022, CAGE, seg=12, per=6); m.tube([(.470, .92, -1.60), (.385, .50, -1.66)], .022, CAGE, seg=12); m.tube([(.592, 1.00, -.66), (.52, .97, -1.15), (.470, .92, -1.60)], .019, CAGE, seg=10, per=5); m.tube([(.592, 1.00, -.66), (.475, 1.36, -1.02)], .017, CAGE, seg=10)
        # door bars
        m.tube([(.528, 1.10, .455), (.590, 1.115, .15), (.615, 1.105, -.25), (.588, 1.06, -.645)], .019, CAGE, seg=10, per=5); m.tube([(.600, 1.112, .05), (.590, .93, .02), (.580, .885, .015)], .015, CAGE, seg=8, per=3); m.tube([(.610, 1.105, -.32), (.600, .93, -.34), (.590, .88, -.345)], .015, CAGE, seg=8, per=3)
        # lower rails and nerf bars
        m.tube([(.19, .475, 1.64), (.30, .425, 1.12), (.49, .395, .62), (.565, .385, .30), (.575, .385, -.60), (.44, .41, -.98), (.385, .50, -1.66)], .027, CAGE, seg=12, per=6)
        m.tube([(.545, .39, .46), (.70, .405, .40), (.765, .41, .26), (.77, .41, -.34), (.71, .405, -.50), (.575, .385, -.58)], .024, CAGE, seg=12, per=5); m.tube([(.57, .385, -.04), (.768, .41, -.04)], .018, CAGE, seg=10); m.box(.172, .010, .34, ALU, (.671, .428, .14), (0, 0, .10), b=.003); bolts(m, [(.668 + i * .04, .436 + i * .004, .02 + j * .06) for i in (-1, 0, 1) for j in range(5)], .008, STEEL, 'y')
        # gussets and welds
        gusset(m, (.463, 1.635, -.045), (.06, -.69, .72), (0, 0, -1), .10); gusset(m, (.468, 1.640, -.60), (0, 0, 1), (.10, -1, -.02), .11); gusset(m, (.472, 1.61, -.66), (.06, -1, -.0), (0, -.55, -.82), .10); gusset(m, (.470, .93, -1.57), (0, .62, -.78 + 1.2), (.1, .06, .9), .10); gusset(m, (.44, 1.648, -.62), (-1, 0, 0), (0, 0, 1), .10)
        for p, d, q in (((.462, 1.632, -.05), (0, 0, 1), .022), ((.462, 1.645, -.595), (0, 0, 1), .022), ((.47, 1.605, -.655), (0, .55, .82), .022), ((.592, 1.00, -.685), (.1, .05, 1), .019), ((.590, 1.065, -.62), (0, 0, 1), .019), ((.530, 1.10, .435), (0, 0, 1), .019), ((.598, 1.09, .045), (0, 1, 0), .015), ((.608, 1.085, -.322), (0, 1, 0), .015), ((.548, 1.13, -.65), (1, 0, 0), .019), ((.572, .388, -.04), (1, 0, 0), .018), ((.748, .408, -.04), (1, 0, 0), .018)): weld(m, p, d, q)
        m.lathe([(.055, 0), (.055, .010), (.034, .016), (.028, .034)], CAGE, (.547, .888, .604), (.35, 0, 0), seg=18); bolts(m, [(.547 + .042 * math.cos(a), .902 - .012 * math.sin(a), .604 + .042 * math.sin(a)) for a in (.8, 2.4, 3.9, 5.5)], .007, STEEL, 'y')
    # roof skin with launcher ring
    m.grid([[(x, 1.672 + .012 * (1 - (x / .43) ** 2) - (.012 if z in (-.045, -.600) else 0), z) for x in (-.43, -.41, -.15, .15, .41, .43)] for z in (-.045, -.07, -.32, -.575, -.600)], but(PAINT, region='T'), sub=2, thick=.008, flip=False); bolts(m, [(a * .405, 1.673, z) for a in (-1, -.36, .36, 1) for z in (-.075, -.57)], .009, CHROME, 'y')
    m.cyl(.315, .030, CAGE, (0, 1.705, -.22), seg=40, b=.004); m.lathe([(.315, 0), (.335, 0), (.335, .010), (.315, .016)], CAGE, (0, 1.678, -.22), seg=40)
    # tail lamps and jacking tube
    for s in m.sides(): m.tube([(.470, .915, -1.578), (.53, .912, -1.578), (.576, .90, -1.582)], .013, CAGE, seg=8, per=3); m.lathe([(.001, -.045), (.042, -.040), (.056, -.02), (.058, .0)], CAGE, (.576, .90, -1.60), (0, math.pi, 0), seg=22, axis='z'); headlamp(m, .576, .90, -1.622, .046, back=True, glow=TAILL)
def nose(m):
    # bull bar, skid plate and lamps
    for y, z0, x1, r in ((.500, 1.900, .43, .028), (.735, 1.840, .40, .024)): m.tube([(-x1, y - .02, z0 - .17), (-x1 + .03, y, z0 - .06), (-x1 + .13, y, z0), (0, y + .004, z0 + .022), (x1 - .13, y, z0), (x1 - .03, y, z0 - .06), (x1, y - .02, z0 - .17)], r, CAGE, seg=12, per=5)
    for s in m.sides():
        m.tube([(.40, .48, 1.735), (.30, .47, 1.60), (.20, .475, 1.50)], .024, CAGE, seg=10, per=4); m.tube([(.37, .715, 1.675), (.30, .72, 1.56), (.235, .70, 1.44)], .020, CAGE, seg=10, per=4); m.tube([(.30, .50, 1.895), (.285, .735, 1.835)], .018, CAGE, seg=10); m.tube([(.10, .50, 1.915), (.10, .735, 1.855)], .016, CAGE, seg=10)
        for p, q in (((.30, .522, 1.888), .018), ((.286, .715, 1.840), .018), ((.10, .522, 1.910), .016), ((.10, .715, 1.860), .016)): weld(m, p, (0, .97, -.24), q)
        m.tube([(.272, .735, 1.842), (.282, .722, 1.80), (.290, .718, 1.74), (.293, .722, 1.685)], .013, CAGE, seg=10, per=4); m.box(.05, .012, .07, CAGE, (.293, .733, 1.692), b=.003); m.cyl(.016, .05, CAGE, (.294, .752, 1.692), seg=14); m.tor(.017, .005, STEEL, (.294, .741, 1.692), seg=14, seg2=6); headlamp(m, .295, .845, 1.750, .092, ring=CHROME); m.lathe([(.098, -.05), (.094, -.085), (.070, -.120), (.030, -.140), (.001, -.143)][::-1], CHROME, (.295, .845, 1.750), seg=28, axis='z'); m.tube([(.295, .845, 1.61), (.27, .79, 1.56), (.24, .74, 1.55), (.20, .72, 1.53)], .006, HOSE, seg=6)
    m.grid([[(-.17, .50, 1.915), (.17, .50, 1.915)], [(-.24, .455, 1.84), (.24, .455, 1.84)], [(-.27, .41, 1.40), (.27, .41, 1.40)]], ALU, sub=1, thick=.008); bolts(m, [(a * .19, .462, 1.86) for a in (-1, 0, 1)], .010)
    m.tor(.030, .010, RD, (.0, .49, 1.955), (0, 0, 0), seg=20, seg2=8, axis='x')
def coil(m, *a, **k):
    """spring() with a lighter wire."""
    tube = m.tube; m.tube = lambda pts, *b, **q: tube(pts, *b, **({**q, 'seg': 5} if len(pts) > 30 else q)); spring(m, *a, **k); m.tube = tube
def front_end(m):
    # shock hoop across the nose, also carries the gun table
    H = [(.335, .47, 1.20), (.375, .66, 1.20), (.390, .84, 1.195), (.355, .900, 1.19), (.27, .915, 1.19)]; m.tube(H + [(-x, y, z) for x, y, z in H[::-1]], .022, CAGE, seg=12, per=5)
    m.tube([(.36, .885, 1.19), (.44, .895, .86), (.525, .905, .62)], .016, CAGE, seg=8, per=4); m.tube([(-.36, .885, 1.19), (-.44, .895, .86), (-.525, .905, .62)], .016, CAGE, seg=8, per=4)
    m.box(.26, .012, .46, CAGE, (-.42, .905, 1.03), b=.004); m.box(.20, .03, .36, IRON, (-.42, .875, 1.04), b=.006); bolts(m, [(-.42 + a * .11, .915, 1.03 + b * .20) for a in (-1, 1) for b in (-1, 1)], .011, STEEL, 'y')
    for s in m.sides():
        lo, up = (.665, .335, 1.30), (.645, .535, 1.29)
        for z in (1.46, 1.13): m.tube([(.245, .465, z), lo], .021, ARM, seg=10); m.cyl(.026, .06, STEEL, (.245, .465, z), axis='z', seg=14); m.box(.05, .06, .012, CAGE, (.235, .475, z + .036), b=.003); m.box(.05, .06, .012, CAGE, (.235, .475, z - .036), b=.003)
        for z in (1.42, 1.16): m.tube([(.285, .650, z), up], .016, ARM, seg=10); m.cyl(.022, .05, STEEL, (.285, .650, z), axis='z', seg=12); m.box(.11, .055, .010, CAGE, (.25, .652, z + .030), b=.003); m.box(.11, .055, .010, CAGE, (.25, .652, z - .030), b=.003)
        m.tube([(.42, .413, 1.385), (.42, .413, 1.210)], .014, ARM, seg=8)
        # upright, stub axle, brake hose, tie rod
        for p in (lo, up): m.sph(.028, STEEL, p, seg=14); m.lathe([(.020, -.03), (.026, 0), (.018, .03)], RUBBER, p, seg=12)
        m.cushion(.060, .245, .085, CAST, (.690, .435, 1.30), (0, 0, .05), k=.3, sub=1); m.cyl(.045, .10, CAST, (.735, .42, 1.30), axis='x', seg=18); m.tube([(.690, .45, 1.29), (.655, .46, 1.215)], .016, CAST, seg=8)
        m.tube([(.18, .555, 1.12), (.60, .475, 1.205)], .013, STEEL, seg=10); m.sph(.021, STEEL, (.655, .462, 1.215), seg=12); m.tube([(.60, .475, 1.205), (.65, .463, 1.214)], .017, BRASS, seg=8); m.lathe([(.024, 0), (.036, .015), (.026, .03), (.036, .045), (.026, .06), (.034, .075), (.020, .09)], RUBBER, (.27, .538, 1.138), (0, 0, -1.35), seg=14)
        m.tube([(.30, .60, 1.34), (.42, .62, 1.36), (.56, .56, 1.37), (.68, .47, 1.36)], .0065, HOSE, seg=6)
        # coil-over with reservoir
        a, b = (.375, .845, 1.225), (.560, .400, 1.295); coil(m, a, b, r=.050, wire=.0085, turns=8, c=RD, body=BRASS); m.cyl(.018, .07, STEEL, a, axis='z', seg=12); m.box(.035, .05, .012, CAGE, (.38, .852, 1.250), b=.003); m.cyl(.018, .07, STEEL, b, axis='z', seg=12); m.lathe([(.055, 0), (.058, .006), (.055, .014), (.02, .018)], ALU, Vector(a) + (Vector(b) - Vector(a)) * .07, (0, 0, .39 + math.pi), seg=20)
        m.tube([(.395, .74, 1.115), (.395, .58, 1.115)], .024, BRASS, seg=12); m.tube([(.395, .745, 1.115), (.40, .82, 1.13), (.385, .85, 1.18)], .007, STEEL, seg=6)
    m.cyl(.026, .42, ALU, (0, .565, 1.085), axis='x', seg=14)
def rear_end(m):
    with m.at((0, .515, -1.06)): # transaxle
        m.cushion(.24, .25, .34, CAST, k=.28, sub=1); m.lathe([(.13, -.17), (.15, -.15), (.15, -.13), (.115, -.11), (.10, .16), (.075, .24), (.001, .25)], CAST, seg=24, axis='z')
        for i in range(5): m.box(.250, .012, .30, CAST, (0, -.09 + i * .045, 0), b=.003)
    for s in m.sides():
        # drive shaft with boots, trailing arm, hub, disc
        m.lathe([(.055, 0), (.075, .01), (.075, .055), (.060, .062)], STEEL, (.12, .51, -1.19), seg=20, axis='x'); m.tube([(.20, .51, -1.19), (.56, .50, -1.20)], .017, CHROME, seg=10)
        for x, k in ((.179, 1), (.555, -1)): m.lathe([(.055, 0), (.060, .012), (.046, .022), (.052, .034), (.038, .044), (.042, .056), (.018, .070)] if k > 0 else [(.018, -.070), (.042, -.056), (.038, -.044), (.052, -.034), (.046, -.022), (.060, -.012), (.055, 0)], RUBBER, (x, .51 if k > 0 else .50, -1.19), seg=18, axis='x')
        m.lathe([(.060, 0), (.078, .01), (.078, .07), (.055, .08), (.055, .14)], CAST, (.560, .50, -1.20), seg=22, axis='x')
        m.grid([[(.40, .47, -.60), (.40, .40, -.60), (.52, .40, -.60), (.52, .47, -.60)], [(.44, .50, -.80), (.44, .40, -.80), (.56, .40, -.80), (.56, .50, -.80)], [(.50, .56, -1.06), (.50, .43, -1.06), (.61, .43, -1.06), (.61, .56, -1.06)], [(.53, .565, -1.25), (.53, .435, -1.25), (.62, .435, -1.25), (.62, .565, -1.25)]], ARM, close_u=True, sub=1, flip=True, crease=lambda i, j, d: .7); m.cyl(.034, .20, STEEL, (.46, .435, -.60), axis='x', seg=16)
        a, b = (.500, 1.275, -1.075), (.575, .575, -1.12); coil(m, a, b, r=.056, wire=.0095, turns=11, c=RD, body=BRASS); m.cyl(.019, .08, STEEL, a, axis='x', seg=12); m.cyl(.019, .09, STEEL, b, axis='x', seg=12); m.box(.012, .07, .05, CAGE, (.478, 1.285, -1.075), b=.003); m.box(.03, .05, .05, ARM, (.575, .575, -1.12), b=.006)
        m.tube([(.41, .93, -1.02), (.41, 1.15, -1.02)], .029, BRASS, seg=14); [m.tor(.030, .004, IRON, (.41, y, -1.02), seg=16, seg2=5) for y in (.98, 1.10)]; m.box(.12, .030, .035, CAGE, (.465, 1.10, -1.045), b=.005); m.tube([(.41, 1.13, -1.02), (.415, 1.19, -1.025), (.42, 1.24, -1.04), (.485, 1.255, -1.075)], .007, STEEL, seg=6)
        m.tube([(.36, .52, -.98), (.50, .60, -1.02), (.58, .56, -1.12)], .006, HOSE, seg=6)
    m.tube([(-.385, .50, -1.655), (.385, .50, -1.655)], .022, CAGE, seg=10)
    m.tube([(.38, .47, -1.62), (.40, .47, -1.76), (.33, .48, -1.86), (.18, .485, -1.885), (-.18, .485, -1.885), (-.33, .48, -1.86), (-.40, .47, -1.76), (-.38, .47, -1.62)], .024, CAGE, seg=12, per=5)
    m.grid([[(-.30, .405, -.95), (.30, .405, -.95)], [(-.30, .395, -1.40), (.30, .395, -1.40)], [(-.24, .43, -1.70), (.24, .43, -1.70)]], ALU, sub=1, thick=.008)
def engine(m):
    y, z = .655, -1.42
    m.cushion(.27, .27, .42, CAST, (0, y, z), k=.18, sub=1); m.box(.20, .05, .34, CAST, (0, y - .15, z), b=.01); [m.box(.21, .06, .006, CAST, (0, y - .165, z - .14 + i * .04), b=0) for i in range(8)]; m.box(.012, .285, .44, CAST, (0, y, z), b=.003)
    for s in m.sides():
        for dz in (.115, -.115): # finned barrels and heads
            m.cyl(.062, .22, CAST, (.21, y - .01, z + dz), axis='x', seg=16)
            for i in range(9 if not m.lod else 4): m.lathe([(.05, -.003), (.094, -.003), (.094, .003), (.05, .003)], ALU, (.150 + i * (.0165 if not m.lod else .037), y - .01, z + dz), seg=16, axis='x')
            m.box(.070, .165, .185, ALU, (.325, y - .01, z + dz), b=.014, seg=1)
            for i in range(5): m.box(.074, .006, .195, ALU, (.325, y - .075 + i * .032, z + dz), b=0)
            m.cyl(.009, .05, TIN, (.330, y + .075, z + dz + .035), (0, 0, -.5), seg=8); m.tube([(.345, y + .105, z + dz + .035), (.31, y + .20, z + dz + .03), (.17, y + .19, z + .05 + dz * .4), (.085, y + .19, z + .115 + dz * .06)], .006, mat(0x2a55b8, .5), seg=6)
        m.cushion(.055, .115, .40, TIN, (.385, y - .01, z), k=.32, sub=1); m.tube([(.415, y - .06, z - .06), (.425, y, z - .06), (.415, y, z + .06), (.415, y - .06, z + .06)], .004, CHROME, seg=6)
        # carburettor, manifold, stack with cone filter
        m.tube([(.31, y + .06, z), (.30, y + .13, z), (.265, y + .20, z)], .032, ALU, seg=12, per=4); m.tube([(.31, y + .05, z + .10), (.30, y + .11, z + .03)], .024, ALU, seg=10); m.tube([(.31, y + .05, z - .10), (.30, y + .11, z - .03)], .024, ALU, seg=10)
        m.box(.105, .085, .085, BRASS, (.265, y + .235, z), b=.012); m.box(.06, .05, .05, BRASS, (.265, y + .225, z - .06), b=.010); m.cyl(.045, .014, ALU, (.265, y + .285, z), seg=20)
        m.lathe([(.050, 0), (.058, .006), (.058, .020), (.052, .024), (.040, .115), (.044, .118), (.044, .132), (.036, .140), (.001, .142)], RD, (.265, y + .290, z), seg=24)
        if not m.lod: [m.box(.0035, .090, .006, mat(0x7d1a10, .6), (.265 + math.cos(a) * .0475, y + .360, z + math.sin(a) * .0475), (0, -a, .13), b=0) for a in np.arange(14) * TAU / 14]
        # headers to the stingers
        for i, dz in enumerate((.115, -.115)): m.tube([(.335, y - .085, z + dz), (.350, y - .150, z + dz - .02), (.330, y - .185, z + dz - .10), (.27, y - .15, -1.70 + i * .02), (.205, y - .02, -1.745 + i * .035), (.20, y + .075, -1.785 + i * .02)], .022, HOT, seg=12, per=5); m.lathe([(.022, 0), (.036, .002), (.036, .010), (.022, .012)], STEEL, (.336, y - .092, z + dz), seg=14)
        m.tube([(.20, y + .065, -1.775), (.20, y + .13, -1.800), (.20, y + .165, -1.813)], [.036, .034, .030], HOT, seg=14, per=3); exhaust(m, [(.20, y + .155, -1.808), (.20, 1.10, -1.935)], .034, CHROME); m.tube([(.20, y + .13, -1.795), (.20, y + .16, -1.812)], .040, STEEL, seg=14); m.tube([(.20, .90, -1.835), (.30, .88, -1.72), (.445, .90, -1.60)], .009, STEEL, seg=8)
    # fan shroud: half-round top, wide feet; generator and belts behind
    zs = -1.345; S = [(-.255, .80), (-.255, .88), (-.215, .945), (-.165, 1.00), (-.12, 1.058), (-.06, 1.090), (0, 1.100), (.06, 1.090), (.12, 1.058), (.165, 1.00), (.215, .945), (.255, .88), (.255, .80)]
    m.plate(S, .125, TIN, (0, 0, zs), b=.018); m.tube([(x * .985, yy - .004, zs - .064) for x, yy in S], .006, TIN, seg=6, straight=True); m.box(.36, .045, .16, TIN, (0, .795, zs), b=.012)
    for s in m.sides(): m.tube([(.17, .985, zs - .060), (.175, .90, zs - .066), (.20, .82, zs - .062)], .006, TIN, seg=6); m.tube([(.24, .84, zs + .03), (.33, .80, zs + .06), (.40, .66, zs + .12), (.36, .50, zs + .20)], .028, HOSE, seg=12, per=5)
    m.lathe([(.118, 0), (.128, .010), (.122, .020), (.100, .012), (.080, -.004)], CHROME, (0, .955, zs - .062), (0, math.pi, 0), seg=32, axis='z')
    for i in range(12):
        with m.at((0, .955, zs - .062), (0, 0, i * TAU / 12)): m.box(.022, .055, .004, ALU, (0, .073, .0), (0, .7, 0), b=0)
    m.cyl(.052, .15, IRON, (0, .955, zs - .135), axis='z', seg=22); m.tor(.052, .004, CHROME, (0, .955, zs - .09), seg=20, seg2=5, axis='z')
    P = [(.033, -.012), (.056, -.010), (.044, 0), (.056, .010), (.033, .012)]; pz = zs - .225; m.lathe(P, ALU, (0, .955, pz), seg=24, axis='z'); m.cyl(.034, .030, STEEL, (0, .955, pz), axis='z', seg=18); m.lathe([(.05, -.012), (.092, -.010), (.076, 0), (.092, .010), (.05, .012)], ALU, (0, y - .03, pz), seg=30, axis='z'); m.cyl(.055, .026, STEEL, (0, y - .03, pz), axis='z', seg=20); m.cyl(.020, .034, CHROME, (0, y - .03, pz), axis='z', seg=6)
    a, b = .955, y - .03; B = [(math.cos(t) * .050, a + math.sin(t) * .050, pz) for t in np.linspace(0, math.pi, 9)] + [(math.cos(t) * .084, b + math.sin(t) * .084, pz) for t in np.linspace(math.pi, TAU, 11)]; m.tube(B, .008, RUBBER, seg=6, closed=True, straight=True)
    m.cyl(.034, .06, HOSE, (.07, y + .165, z + .16), seg=16); m.cyl(.030, .03, RD, (.07, y + .205, z + .16), seg=14); m.tube([(.07, y + .22, z + .16), (.0, y + .24, z + .20), (-.10, y + .20, z + .24)], .007, HOSE, seg=6); m.cyl(.032, .12, RD, (-.11, y + .16, z + .17), (0, 0, 1.2), seg=16); m.lathe([(.001, -.06), (.048, -.055), (.052, -.04), (.052, .05), (.040, .06)], mat(0xf0c23a, .4, .1), (-.17, y - .09, z - .20), (math.pi / 2, 0, 0), seg=20)
    m.tube([(.02, y + .14, z - .16), (.02, y + .20, z - .17)], .018, IRON, seg=10); m.lathe([(.022, 0), (.028, .004), (.028, .022), (.001, .026)], BRASS, (.02, y + .20, z - .17), seg=16)
    # fuel cell behind the seats
    m.lathe([(.001, -.36), (.08, -.355), (.115, -.33), (.122, -.30), (.122, .30), (.115, .33), (.08, .355), (.001, .36)], ALU, (0, 1.005, -.845), seg=30, axis='x')
    for x in (-.22, .22): m.tor(.124, .008, IRON, (x, 1.005, -.845), seg=30, seg2=6, axis='x'); m.box(.03, .14, .16, CAGE, (x, .90, -.84), b=.006)
    m.lathe([(.034, 0), (.040, .006), (.040, .022), (.030, .028), (.001, .028)], RD, (.10, 1.118, -.845), seg=20); m.tube([(-.10, .885, -.86), (-.12, .80, -.96), (-.22, .80, -1.18), (-.265, .88, -1.35)], .008, HOSE, seg=6)
def band(m, pts, w, c, t=.004):
    """Webbing: a flat strip through (x, y, z) points, its width along x."""
    P = [Vector(p) for p in pts]; C = [P[i].lerp(P[i + 1], k / 4) for i in range(len(P) - 1) for k in range(4)] + [P[-1]]; C = [C[0]] + [(C[i - 1] + C[i] * 2 + C[i + 1]) / 4 for i in range(1, len(C) - 1)] + [C[-1]]
    m.grid([[p - Vector((w / 2, 0, 0)), p + Vector((w / 2, 0, 0))] for p in C], c, sub=0, thick=t)
def pilot(m, p, wheel, suit, wr=.145, tilt=-.55):
    """Driver in the open: race suit, off-road helmet with peak and goggles, gloves on the wheel."""
    S = mat(suit, .82, 0, 0, .5); SH = mat(0xefe4cc, .18, .05, 0, .4); GL = mat(0x15110e, .75); AC = mat(0xcf4e14, .30, .05, 0, .4); W = Vector(wheel)
    with m.at(p):
        m.grid([[(math.cos(a) * w, y, z + math.sin(a) * d) for a in np.arange(12) * TAU / 12] for y, w, d, z in ((-.02, .165, .125, .03), (.10, .160, .115, .0), (.24, .175, .120, -.025), (.37, .195, .120, -.045), (.455, .185, .100, -.055), (.500, .115, .075, -.050), (.520, .065, .062, -.040))], S, close_u=True, sub=1, flip=True)
        m.cushion(.33, .17, .26, S, (0, .02, .06), k=.42, sub=1); m.tube([(0, .47, -.045), (0, .60, -.012)], .070, GL, seg=14); m.lathe([(.060, -.022), (.098, -.018), (.108, 0), (.104, .018), (.082, .030), (.060, .030)], AC, (0, .520, -.034), (.14, 0, 0), seg=24) # padded race collar
        m.box(.09, .05, .006, SH, (-.09, .36, .072), (-.10, 0, 0), b=.002); m.tube([(0, .12, .113), (0, .30, .097), (0, .44, .056)], .004, STEEL, seg=5)
        for s in (-1, 1):
            h = W + Vector((s * wr * .93, .030, -.012)); sh, el = Vector((s * .185, .425, -.05)), Vector((s * .265, .235, .13)); m.sph(.072, S, sh, seg=16); m.tube([sh, sh.lerp(el, .5) + Vector((s * .012, .0, .0)), el, el.lerp(h, .55), h - (h - el).normalized() * .055], [.066, .058, .050, .046, .036], S, seg=12, per=5); m.tube([h - (h - el).normalized() * .075, h - (h - el).normalized() * .040], [.043, .040], AC, seg=12)
            m.cushion(.062, .085, .075, GL, h, (.5, 0, s * .3), k=.4, sub=1); [m.tube([h + Vector((s * .030, .032 - j * .021, .015)), h + Vector((s * .010, .036 - j * .021, .040)), h + Vector((-s * .022, .030 - j * .021, .034))], .0105, GL, seg=6, per=2) for j in range(4)] if not m.lod else 0
            m.tube([(s * .09, .02, .06), (s * .13, .13, .33), (s * .12, .02, .52)], [.085, .072, .055], S, seg=12, per=5)
        with m.at(W, (tilt + math.pi / 2, 0, 0)):
            m.tor(wr, .014, mat(0x1b1a19, .75), seg=32, seg2=8); m.cyl(.045, .03, IRON, (0, -.005, 0), seg=16); m.cyl(.022, .01, AC, (0, .014, 0), seg=14)
            for i in range(3): a = math.pi / 2 + i * TAU / 3; m.box(wr, .006, .024, ALU, (math.cos(a) * wr / 2, -.006, math.sin(a) * wr / 2), (0, -a, 0), b=.002)
        m.tube([W, W + Vector((0, -.16, .32))], .022, IRON, seg=8)
        # helmet: ellipsoid by azimuth (0 = ahead) and elevation, chin bar pulled forward
        c = Vector((0, .688, .008))
        def e(az, el, k=1.):
            chin = smooth(-.10, -.55, el) * smooth(1.25, .35, abs(az)) * .042; q = Vector((math.sin(az) * math.cos(el) * .137, math.sin(el) * .150, math.cos(az) * math.cos(el) * .158)) * k
            return c + q + Vector((0, -chin * .15, chin))
        E = [-1.05, -.85, -.62, -.38, -.12, .15, .45, .78, 1.12, 1.40]; m.grid([[e(i / 20 * TAU, el) for i in range(20)] for el in E] + [[e(i / 20 * TAU, 1.565) for i in range(20)]], SH, close_u=True, sub=1); m.grid([[e(i / 20 * TAU, -1.05, k) for i in range(20)] for k in (.86, 1)], GL, close_u=True, sub=1)
        AZ = np.linspace(-.98, .98, 9); hi, lo = (lambda a: .30 - .05 * a * a), (lambda a: -.22 - .05 * math.cos(a * 4))
        m.grid([[e(a, lerp(lo(a), hi(a), t), 1.055) for a in AZ] for t in (0, .33, .66, 1)], mat(0x6a2c10, .06, .85, 0, .15), sub=1, thick=.004); m.tube([e(a, hi(a), 1.05) for a in AZ] + [e(1.04, .04, 1.03)] + [e(a, lo(a), 1.05) for a in AZ[::-1]] + [e(-1.04, .04, 1.03)], .0095, GL, seg=8, per=3, closed=True)
        m.grid([[e(a, el, 1.022) for a in np.linspace(1.02, TAU - 1.02, 15)] for el in (-.10, .13)], AC, sub=0, thick=.004)
        m.grid([[e(0 if el < math.pi / 2 else math.pi, el if el < math.pi / 2 else math.pi - el, 1.012) + Vector((x, 0, 0)) for x in (-.024, .024)] for el in np.linspace(.50, 2.75, 12)], AC, sub=0, thick=.003)
        m.grid([[e(a, .56 - .16 * a * a, .99) + Vector((0, t * .006 - t * .012 * a * a, t * (.105 - .040 * a * a))) for a in np.linspace(-1.0, 1.0, 9)] for t in (0, .5, 1)], AC, sub=1, thick=.012) # peak
        for i in range(5): m.box(.010, .024, .008, GAP, e((i - 2) * .16, -.52, .945), (.35, (i - 2) * .16, 0), b=.002)
def cockpit(m):
    SEAT = mat(0x211a16, .62, 0, 0, .5); BELT = mat(0xb02a1c, .8, 0, 0, .4); gx, gz = .235, -.24
    for s in (-1, 1):
        with light(m): seat(m, (gx * s, .585, gz), c=SEAT, stripe=mat(0xcf4e14, .7, 0, 0, .4), w=.36)
        for e in (-1, 1): # harness
            if s < 0: band(m, [(gx * s + e * .06, 1.13, -.655), (gx * s + e * .06, 1.155, -.54), (gx * s + e * .06, 1.10, -.425), (gx * s + e * .058, .90, -.345), (gx * s + e * .050, .72, -.265), (gx * s + e * .05, .675, -.14)], .046, BELT)
            else: band(m, [(gx + e * .085, 1.13, -.655), (gx + e * .085, 1.155, -.46), (gx + e * .085, 1.172, -.27), (gx + e * .083, 1.135, -.175), (gx + e * .078, 1.03, -.112), (gx + e * .066, .88, -.090), (gx + e * .035, .76, -.075)], .046, BELT)
        m.box(.055, .05, .016, CHROME, (gx * s, .690 if s < 0 else .750, -.15 if s < 0 else -.070), (-.9 if s < 0 else 0, 0, 0), b=.005)
    pilot(m, (gx, .655, -.21), (0, .335, .43), 0x3c4a56)
    # dash, gauges, levers, extinguisher, deflector
    m.cushion(.84, .13, .12, BLACK, (0, .855, .375), k=.3, sub=1); m.box(.30, .11, .02, ALU, (gx, .925, .335), (.25, 0, 0), b=.008)
    for i, (x, r) in enumerate(((-.085, .034), (0, .046), (.085, .034))): m.lathe([(r * .86, .004), (r, .010), (r * 1.08, .004), (r * 1.08, -.01)][::-1], CHROME, (gx + x, .930, .318), (.25, math.pi, 0), seg=22, axis='z'); m.cyl(r * .9, .004, mat(0xe9e2cc, .4), (gx + x, .930, .322), (.25, 0, 0), axis='z', seg=20, b=0); m.box(.003, r * .8, .002, RD, (gx + x + .006, .934, .318), (.25, 0, .7), b=0)
    for i in range(4): m.cyl(.008, .02, RD if i == 0 else CHROME, (-.12 - i * .05, .885, .318), axis='z', seg=10)
    m.tube([(0, .52, .05), (.01, .70, .02), (.015, .80, -.02)], .010, CHROME, seg=8, per=4); m.sph(.026, BLACK, (.015, .815, -.02), seg=14); m.lathe([(.055, 0), (.042, .03), (.048, .045), (.030, .07), (.014, .085)], RUBBER, (0, .515, .05), seg=16)
    for x in (-.035, .035): m.tube([(x - .02, .53, -.10), (x - .02, .70, -.02)], .009, STEEL, seg=8); m.tube([(x - .02, .69, -.025), (x - .02, .77, .012)], .014, RD, seg=8)
    m.lathe([(.001, 0), (.045, .004), (.048, .015), (.048, .26), (.030, .30), (.016, .31), (.016, .335), (.001, .337)], RD, (-.42, .52, .10), (0, 0, .06), seg=20); m.box(.05, .02, .03, IRON, (-.435, .855, .10), b=.005)
    X = np.linspace(-1, 1, 9); f = lambda u, t: (u * lerp(.440, .385, t), lerp(.945 + .030 * (1 - u * u), 1.125 - .02 * u * u, t), lerp(.545 - .045 * u * u, .445 - .075 * u * u, t))
    m.grid([[f(u, t) for u in X] for t in (0, .5, 1)], but(GLASS, c=0x2a2018, R=.05), sub=1); m.tube([f(u, 1) for u in X], .008, BLACK, seg=8, per=3); m.tube([(lambda p: (p[0], p[1] - .006, p[2] + .004))(f(u, 0)) for u in X], .009, RUBBER, seg=8, per=3)
    for s in m.sides(): m.tube([f(1, 0), f(1, .5), f(1, 1)], .008, BLACK, seg=8, per=3); m.tube([(.24, .965, .56), (.23, 1.05, .515), (.225, 1.11, .44)], .006, STEEL, seg=6, per=3)
    for x in (-.36, -.12, .12, .36): p = f(x / .44, .06); m.cyl(.009, .012, CHROME, p, axis='z', seg=8)
    q = m.hit((.13, 9, .60), (0, -1, 0))[0]
    mirror(m, (0, 1.555, .050), 0x17181a, w=.26, h=.07, arm=(0, .080, -.060)); m.box(.05, .035, .05, CAGE, (0, 1.632, -.012), b=.008)
def whip(m):
    L = 'part:whip'; B = but(BLACK, layer=L); pts = [(-.515, 1.30, -1.03), (-.520, 1.62, -1.06), (-.525, 2.20, -1.20), (-.55, 2.62, -1.38), (-.585, 2.92, -1.60)]
    m.box(.055, .07, .05, but(CAGE, layer=L), (-.497, 1.305, -1.03), b=.006); m.lathe([(.018, -.03), (.022, 0), (.022, .05), (.014, .06), (.018, .07), (.014, .08), (.018, .09), (.014, .10), (.018, .11), (.009, .13)], but(STEEL, layer=L), (-.515, 1.30, -1.03), seg=14); m.tube(pts, [.009, .008, .007, .006, .005], B, seg=8, per=7)
    # fox tail: tufts of fur laid along a hanging curve
    rng = random.Random(4); C = [Vector(p) for p in ((-.584, 2.90, -1.59), (-.592, 2.80, -1.66), (-.605, 2.66, -1.76), (-.615, 2.50, -1.85), (-.62, 2.34, -1.90), (-.618, 2.20, -1.92))]; rad = [.022, .060, .092, .100, .074, .012]; col = lambda t: 0xf3ead6 if t > .76 else 0xb84e16 if t > .1 else 0x6a2c10
    def at(t): u = min(4.999, t * 5); i = int(u); return C[i].lerp(C[i + 1], u - i), (C[i + 1] - C[i]).normalized(), lerp(rad[i], rad[i + 1], u - i)
    for a, b, c in ((0, .76, 0xa8461a), (.74, 1, 0xf0e6d2)):
        T = np.linspace(a, b, 7); m.tube([at(t)[0] for t in T], [at(t)[2] * .78 for t in T], mat(c, .95, 0, 0, .3, L), seg=12, per=2)
    if m.lod: return
    n = 165
    for i in range(n):
        t = (i / n) ** .9 * .95; p, d, r = at(t); a = i * 2.39996; u = d.orthogonal().normalized(); v = d.cross(u); o = (u * math.cos(a) + v * math.sin(a)); w = (d * 1.0 + o * .34 + Vector((rng.uniform(-.15, .15), rng.uniform(-.15, .1), rng.uniform(-.15, .15)))).normalized(); q = w.to_track_quat('Y', 'Z').to_euler(); l = .10 + .04 * rng.random()
        c = col(t + rng.uniform(-.04, .04)); c = lerp_c(c, rng.uniform(.78, 1.12))
        with m.at(p + o * r * .62, tuple(q)): m.lathe([(.011, -.01), (.0165, l * .35), (.001, l)], mat(c, .95, 0, 0, .3, L), seg=5)
def lerp_c(c, k): return sum(min(255, int(((c >> s) & 255) * k)) // 12 * 12 << s for s in (16, 8, 0))
def fan(m):
    L = 'part:fan'; T = but(TIN, layer=L); S = but(ALU, layer=L); I = but(CAGE, layer=L)
    with m.at((0, 1.475, -1.33), (.20, math.pi, 0)): # faces the rear
        m.lathe([(.292, -.10), (.300, .02), (.322, .085), (.345, .100), (.352, .085), (.336, .02), (.328, -.10), (.318, -.115), (.300, -.112), (.292, -.10)][::-1], T, seg=48, axis='z'); m.tor(.330, .006, I, (0, 0, -.03), seg=44, seg2=6, axis='z')
        for i in range(9): # twisted blades
            with m.at(r=(0, 0, i * TAU / 9)): m.grid([[(-.030, .055, -.030), (.0, .055, .004), (.030, .055, .030)], [(-.048, .160, -.030), (.004, .165, .004), (.050, .155, .028)], [(-.055, .278, -.022), (.010, .284, .002), (.066, .268, .020)]], S, sub=1, thick=.006)
        m.lathe([(.075, -.05), (.078, .02), (.060, .055), (.030, .075), (.001, .080)], but(ORANGE, layer=L), seg=28, axis='z'); m.cyl(.085, .10, I, (0, 0, -.085), axis='z', seg=24)
        for i in range(6): a = i * TAU / 6 + .26; m.tube([(math.cos(a) * .05, math.sin(a) * .05, .098), (math.cos(a) * .20, math.sin(a) * .20, .108), (math.cos(a) * .338, math.sin(a) * .338, .096)], .0055, I, seg=6, per=3, keep=True); m.tube([(math.cos(a) * .08, math.sin(a) * .08, -.09), (math.cos(a) * .305, math.sin(a) * .305, -.09)], .010, I, seg=8)
        for r, z in ((.05, .098), (.115, .104), (.180, .108), (.245, .106), (.300, .100)): m.tor(r, .0045, I, (0, 0, z), seg=36, seg2=6, axis='z')
        for a in np.arange(8) * TAU / 8: m.cyl(.008, .010, S, (math.cos(a) * .337, math.sin(a) * .337, .098), axis='z', seg=6)
    for s in m.sides(): m.tube([(.325, 1.48, -1.30), (.40, 1.42, -1.18), (.462, 1.375, -1.03)], .014, I, seg=8, per=4); m.tube([(.255, 1.27, -1.38), (.36, 1.16, -1.36), (.462, 1.09, -1.38)], .014, I, seg=8, per=4); m.box(.045, .05, .05, I, (.470, 1.375, -1.02), b=.006); m.box(.045, .05, .05, I, (.470, 1.09, -1.385), b=.006)
    m.tube([(.07, 1.45, -1.25), (.20, 1.32, -1.16), (.34, 1.22, -1.05), (.46, 1.20, -1.10)], .007, but(HOSE, layer=L), seg=6)
def number_plate(m):
    L = 'part:plate'; W, H = .145, .095
    with relayer(m, L):
        with m.at((0, .618, 1.918), (-.24, 0, 0)): # small painted board hung between the two bars, the nose shows above it
            o = lambda k, c=.035: [(-W + c, -H - k), (W - c, -H - k), (W + k, -H + c), (W + k, H - c), (W - c, H + k), (-W + c, H + k), (-W - k, H - c), (-W - k, -H + c)]
            m.plate(o(0), .010, mat(0xcf4e14, .32, 0, 0, .3), b=.003); m.plate(o(-.012), .006, mat(0xf2e8d2, .35, 0, 0, .3), (0, 0, .005), b=.002)
            for s in (-1, 1): m.box(.03, .05, .06, CAGE, (s * .085, .085, -.030), b=.006); m.box(.03, .05, .05, CAGE, (s * .085, -.085, -.020), b=.006)
            bolts(m, [(a * .118, b * .068, .010) for a in (-1, 1) for b in (-1, 1)], .008); lod = m.lod; m.lod = 0 # lettering in both builds
            m.text('3', .185, mat(0x17181a, .5, 0, 0, .2), (0, .012, .009), t=.003); m.text('FOX', .036, mat(0xb8420f, .5, 0, 0, .2), (0, -.066, .009), t=.003); m.lod = lod
def wheels(m):
    for n, t in (('wf', F), ('wr', R)):
        with relayer(m, n):
            wheel(m, t['r'], t['w'], 'mag', 0xd8d2c4, off=True, letters=None); far_lugs(m, t['r'], t['w']); h = t['w'] / 2; ir = t['r'] * .55 # beadlock ring
            m.lathe([(ir - .012, h * .84), (ir + .000, h * .97), (ir + .022, h * 1.01), (ir + .034, h * .99), (ir + .036, h * .90)][::-1], ORANGE, seg=48, axis='x')
            if not m.lod:
                for i in range(18):
                    with m.at(r=(i / 18 * TAU, 0, 0)): m.cyl(.0075, .012, CHROME, (h * 1.0 + .003, ir + .012, 0), axis='x', seg=6, b=0)
def make(lod):
    m = Model('fox', A, lod); thrifty(m); shell(m); frame(m); nose(m); front_end(m); rear_end(m); engine(m); cockpit(m); whip(m); fan(m); number_plate(m); return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
