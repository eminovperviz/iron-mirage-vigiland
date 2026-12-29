"""Requiem: a long, low coachbuilt hearse of the early sixties with a jet engine between its fins and a chrome coffin behind glass."""
from parts import *
from hornet import Coach, rpoly, rrect, dens, sweep, rivets, FLAT, LIGHT
from simoom import Kit, Panel, upper, bend, shift, facing, seat_on, turned
A = dict(z0=-3.14, z1=2.86, y1=1.50, w=1.02)
F = dict(x=.80, z=1.80, r=.37, w=.27); R = dict(x=.785, z=-1.78, r=.395, w=.35)
ARCH = {1: (F['z'], .380, .412), -1: (R['z'], .405, .440)} # wheel well: z, y of the centre, radius
VIEWS = [((4.9, 1.6, 6.3), (0, .66, .05), 38), ((-4.9, 2.0, -6.3), (0, .72, -.25), 38), ((9.6, .95, -.15), (0, .70, -.15), 40), ((0, 1.25, 8.2), (0, .68, 0), 26), ((2.6, 1.35, .7), (.3, 1.02, -.9), 48), ((1.9, 1.6, -5.6), (0, .95, -2.3), 38),
         ((1.7, .95, 5.0), (.1, .60, 2.2), 38), ((-1.7, 3.7, -6.0), (0, .9, -.8), 40)]
# ---- colours --------------------------------------------------------------------------------------------------------------
GOLD = mat(0xc99a42, .24, .92, 0, .5); LACK = mat(0x140a22, .16, .42, 0, .5); SATIN = mat(0x141318, .48, .25, 0, .7); SMOKE = mat(0x3a3b42, .26, .95, 0, .6); STEELY = mat(0x9da1a6, .28, .95, 0, .6)
HEAT = mat(0x8d7f92, .26, .96, 0, .4); STRAW = mat(0xb39a78, .24, .96, 0, .4); VELVET = mat(0x54208a, .85, 0, .10, .1); PLUM = mat(0x2a0f44, .9, 0, .05, .1); HIDE = mat(0x17121c, .55, .05, 0, .3); WHITE = mat(0xe9e3d3, .55, 0, 0, .35)
SILVER = mat(0xe2e7ea, .15, .86, .10, .2) # the coffin stands in the dark: a little light of its own
TEETH = mat(0xf0f0ec, .10, .97, .025, .2)
def ghost(e, c=0x43f58e, layer='trim'): return mat(c, .25, 0, e, 0, layer)
SIDE, TOP = but(PAINT, region='S'), but(PAINT, region='T'); CLEAR = mat(0x0b0f14, .04, 0, 0, .3, 'glass')

# ---- the body: guide curves over z, one half section = 19 points from the bottom centre round the flank to the top centre ------------
wide = keys((-3.05, .932), (-2.5, .957), (-1.9, .974), (-1.4, .972), (-.8, .957), (0, .946), (.8, .946), (1.4, .956), (1.9, .960), (2.4, .948), (2.79, .926))
low = keys((-3.05, .350), (-2.7, .270), (-2.23, .205), (-1.5, .190), (1.5, .190), (2.2, .210), (2.79, .290))
cresty = keys((-3.1, 1.425), (-2.75, 1.342), (-2.35, 1.222), (-1.95, 1.106), (-1.5, 1.004), (-1.1, .946), (-.7, .918), (-.2, .906), (.4, .908), (1.0, .928), (1.5, .946), (1.9, .950), (2.3, .936), (2.79, .892)) # wing, door, then the fin
crestx = keys((-3.1, .934), (-2.3, .934), (-1.6, .928), (-1.0, .906), (-.2, .894), (.6, .894), (1.8, .902), (2.4, .884), (2.79, .856))
fin = lambda z: smooth(-1.0, -2.40, z)
tz = lambda y: -3.030 - .20 * (y - .90) # the tail leans back, the fins lead it
def nz(x, y): return 2.795 + .030 * smooth(.40, .78, x) - .100 * smooth(.79, .935, x) ** 1.4 - .085 * (1 - smooth(.30, .86, y)) # the face: wing tips first, chin last
def flank(z, w, yb, sh, f):
    """Nine points from the bottom centre to the shoulder; f = how much of a fin stands above."""
    v = lambda x, y: Vector((x, y, z)); sx, sy = sh; return [v(0, yb), v(.42, yb), v(w - .17, yb), v(w - .058, yb + .010), v(w - .018, yb + .075), v(w - .002, .44), v(w, .66), v(w - .010 - .034 * f, .66 + (sy - .66) * .55), v(sx, sy)]
def section(fz, g0, g3, rc, va=None, crown=2.2, bulge=.012):
    """Flank at fz, then crest, valley, side glass g0..g3 and roof up to rc = (y, z)."""
    w, cx, cy, f = wide(fz), crestx(fz), cresty(fz), fin(fz); L = flank(fz, w, low(fz), (cx + lerp(.036, .024, f), cy - lerp(.044, .080, f)), f); ci = (cx - lerp(.026, .040, f), cy + lerp(.005, -.050, f), fz); g = Vector(g0)
    return L + upper((cx, cy, fz), ci, va or (lerp(.858, .846, f), lerp(cy + .006, .975, f), fz), g0, g3, rc, crown, bulge)
def rings():
    S = []
    def deck(z, y, d): return section(z, (.710, y, z), (.52, y + .003, z), (y + .010, z), (.838 - d, y + .012, z), bulge=0)
    for z, y in ((-2.86, .930), (-2.60, .938)): S.append((z, deck(z, y, 0)))
    for z, fz, g0, g3, rc in ((-2.35, -2.34, (.715, .948, -2.31), (.575, .968, -2.275), (.980, -2.365)), (-2.19, -2.17, (.745, .952, -2.16), (.603, 1.092, -2.115), (1.136, -2.195)), (-2.03, -2.00, (.780, .950, -2.01), (.630, 1.248, -1.955), (1.315, -2.025)), (-1.88, -1.84, (.804, .945, -1.87), (.650, 1.374, -1.810), (1.448, -1.860))): S.append((z, section(fz, g0, g3, rc))) # the glass slopes down to the deck
    for z in (-1.66, -1.22, -.78, -.32, .12): S.append((z, section(z, (lerp(.826, .812, smooth(-.8, -1.7, z)), .916 + .024 * smooth(-.7, -1.6, z), z), (lerp(.668, .658, smooth(-.6, -1.7, z)), lerp(1.402, 1.392, smooth(-.8, -1.7, z)), z), (lerp(1.467, 1.462, smooth(-.8, -1.7, z)), z))))
    for z, fz, g0, g3, rc in ((.42, .36, (.827, .916, .34), (.668, 1.398, .40), (1.460, .52)), (.60, .53, (.827, .919, .46), (.700, 1.300, .51), (1.366, .705)), (.80, .68, (.826, .923, .60), (.741, 1.174, .65), (1.236, .925)), (.98, .82, (.824, .928, .745), (.782, 1.044, .79), (1.102, 1.145)), (1.14, .93, (.822, .934, .87), (.808, .948, .90), (.996, 1.320))): S.append((z, section(fz, g0, g3, rc, bulge=.012 * smooth(1.1, .6, z), crown=2.0))) # leaning into the screen
    for z, fz, g0, g3, rc in ((1.36, 1.14, (.760, .932, 1.12), (.660, .962, 1.19), (1.008, 1.46)), (1.60, 1.42, (.690, .915, 1.45), (.565, .968, 1.49), (1.010, 1.63)), (1.86, 1.76, (.650, .906, 1.78), (.518, .966, 1.79), (1.006, 1.86)), (2.14, 2.08, (.622, .896, 2.09), (.494, .953, 2.10), (.993, 2.14)), (2.40, 2.36, (.602, .880, 2.37), (.474, .934, 2.38), (.972, 2.41))): # bonnet between the wings
        cx, cy = crestx(fz), cresty(fz); S.append((z, section(fz, g0, g3, rc, (lerp(cx, g0[0], .78), lerp(cy, g0[1], .62), fz), 2.2, -.008)))
    def out(z): return section(z, (.590, lerp(.868, .850, smooth(2.55, 2.8, z)), z), (.460, lerp(.918, .898, smooth(2.55, 2.8, z)), z), (lerp(.954, .930, smooth(2.55, 2.8, z)), z), (.668, lerp(.880, .862, smooth(2.55, 2.8, z)), z), 2.2, -.006)
    for s, k in ((.24, .55), (.11, .95), (.045, 1)): S.append((2.795 - s, [Vector((p.x, p.y, lerp(p.z, nz(p.x, p.y) - s, k))) for p in out(2.795 - s)]))
    O, P = out(2.79), MOUTH; edge = lambda a, d: [Vector((o.x + (p[0] - o.x) * a, o.y + (p[1] - o.y) * a, nz(o.x + (p[0] - o.x) * a, o.y + (p[1] - o.y) * a) + d)) for o, p in zip(O, P)]
    return S + [(2.79, edge(.10, -.012)), (2.80, edge(.45, .004)), (2.795, edge(.96, .0)), (2.79, edge(1.02, -.014)), (2.60, [p + Vector((0, 0, -.17)) for p in edge(1.03, 0)])]
MOUTH = [(0, .462), (.36, .462), (.68, .462), (.80, .472), (.850, .515), (.862, .59), (.862, .68), (.855, .765), (.838, .822), (.800, .842), (.755, .846), (.70, .843), (.62, .836), (.55, .830), (.49, .826), (.43, .822), (.30, .815), (.15, .811), (0, .809)] # its upper edge falls towards the middle: a frown
NJ = 19; FLOOR = mat(0x0d0e0f, .9, 0, 0, 1)
def hull(m):
    S = rings(); z = -3.0; y = .926; E = section(z, (.710, y, z), (.52, y + .003, z), (y + .010, z), (.838, y + .012, z), bulge=0); pl = lambda d, k: [Vector((lerp(p.x, .90 if j in (7, 8, 9, 10, 11) else p.x * .98, k), lerp(p.y, .75 if p.y < 1 else p.y - .3, k * .12), tz(p.y) + d)) for j, p in enumerate(E)]
    S = [(-3.1, pl(0, .10)), (-3.09, pl(.004, .03)), (-3.08, pl(.030, 0))] + S; zs = [s[0] for s in S]; n = len(S); bm = bmesh.new(); cr = bm.edges.layers.float.new('crease_edge'); V = {}
    for k, (_, P) in enumerate(S):
        for j, p in enumerate(P):
            for s in (1, -1): V[k, j, s] = V[k, j, 1] if s < 0 and j in (0, NJ - 1) else bm.verts.new((p.x * s if 0 < j < NJ - 1 else 0, p.y, p.z))
    def face(q, s, c):
        u = []; [u.append(v) for v in (q if s > 0 else q[::-1]) if v not in u]; f = bm.faces.new(u); f.material_index = m.slot(c); f.smooth = True
    def label(k, j):
        z = zs[k]
        if k < 1: return but(PAINT, region='B')
        if k >= n - 2: return LINING
        if k >= n - 6: return but(PAINT, region='F')
        if j < 3: return FLOOR
        if j < 9 or j < 11 and z < -.9 or 11 <= j < 15 and -2.35 < z < .97: return SIDE
        return TOP
    for k in range(n - 1):
        for j in range(NJ - 1):
            for s in (1, -1): face([V[k, j, s], V[k, j + 1, s], V[k + 1, j + 1, s], V[k + 1, j, s]], s, label(k, j))
    for s in (1, -1): # the tail in strips from the floor to the deck, the ends of the fins on top; the bottom of the mouth in strips as well
        for k, c, q in ((0, but(PAINT, region='B'), -1), (n - 1, LINING, 1)):
            for i in range(7): face([V[k, i, s], V[k, i + 1, s], V[k, 17 - i, s], V[k, 18 - i, s]], s * q, c)
            face([V[k, 7, s], V[k, 8, s], V[k, 10, s], V[k, 11, s]], s * q, c); face([V[k, 8, s], V[k, 9, s], V[k, 10, s]], s * q, c)
    def crease(k, j, d):
        z = zs[k]
        if d == 'v': return .55 if j == 3 else .62 * fin(z) + .15 if j == 9 else .35 if j == 15 and -1.9 < z < .5 else .30 if j == 15 and 1.4 < z < 2.7 else 0
        return 1 if k in (0, n - 1) else .85 if k == 1 else .5 if k == n - 3 else .35 if k in (zs.index(-2.35), zs.index(1.14)) and j >= 15 else 0
    for k in range(n):
        for j in range(NJ):
            for s in (1, -1):
                for d, o in (('u', (k, j + 1)), ('v', (k + 1, j))):
                    e = bm.edges.get((V[k, j, s], V[o[0], o[1], s])) if o[0] < n and o[1] < NJ else None
                    if e: e[cr] = max(e[cr], crease(k, j, d) or 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.sub(bm, 2 - m.lod); bm.verts.ensure_lookup_table(); bm.normal_update(); ref = m.ref(bm); m.bvh = ref[0]
    for q, (z, y, r) in ARCH.items():
        for s in (1, -1):
            bm = m.cut(bm, r, .70, ((1.010 if q > 0 else .945) * s, y, z), LINING, seg=56)
            if q > 0: bm = m.cut(bm, .345, .30, (.620 * s, y - .006, z), LINING, seg=40)
    m.skins.append((bm, ref, 'body')); m.body = bm
class Hearse(Panel):
    """Panel cutter that also knows the lines of the windscreen (W) and of the sloping rear glass (V)."""
    def __init__(s, m): Coach.__init__(s, m); S = dict((round(z, 2), P) for z, P in rings()); g = lambda Q: [[Vector((-p.x, p.y, p.z)) for p in S[z][15:18]] + [p.copy() for p in S[z][:14:-1]] for z in Q]; s.G = g((.42, .60, .80, .98, 1.14)); s.K = g((-1.88, -2.03, -2.19, -2.35))
    def on(s, v, a, b, lift=0):
        if v not in 'WV': return Coach.on(s, v, a, b, lift)
        q = s.along([s.along(P, a * .5 + .5) for P in (s.G if v == 'W' else s.K)], b); p, n, i, _ = s.bvh.find_nearest(q); n = s.m.nearest_n(s.ref, p); return p + n * lift, n if n.y > -.5 else -n
def arches(m, C):
    """Rolled lip round each wheel with a bright bead."""
    for q, (z, y, r) in ARCH.items():
        w, out = .034, .014; a0 = -.29; n = 16 if m.lod else 36; P = []; B = []
        for i in range(n + 1):
            t = lerp(a0, math.pi - a0, i / n); c, s = math.cos(t), math.sin(t); row = []; e = smooth(0, .10, min(i, n - i) / n)
            for rr, o in ((w, -.003), (w * .5, out * .6 * e), (w * .1, out * e), (-.006, out * .8 * e), (-.008, 0)): p, nn = C.on('L', z + c * (r + max(rr, .010)), y + s * (r + max(rr, .010))); row.append(p + nn * o + Vector((0, s, c)) * (min(rr, .010) - .010 if rr < .010 else 0))
            row.append(row[-1] + Vector((-.045, 0, 0))); P.append(row); B.append((row[2].lerp(row[3], .5), Vector((1, 0, 0))))
        for s in m.sides(): m.grid(P, SIDE, sub=0); m.tube([p + v * .002 for p, v in B], .0065, CHROME, seg=7, straight=True)

# ---- openings and glass ----------------------------------------------------------------------------------------------------
SCREEN = [(-.95, .09), (.95, .09), (.93, .90), (-.93, .90)]; BACK = [(-.90, .10), (.90, .10), (.86, .84), (-.86, .84)]
DOORG = [(.715, .955), (.395, 1.366), (-.085, 1.374), (-.085, .950)]; CHAPEL = [(-.215, .950), (-.215, 1.374), (-1.500, 1.368), (-1.500, 1.040), (-1.12, .982), (-.75, .955)]; SKY = [(-.40, -.36), (.40, -.36), (.37, -1.60), (-.37, -1.60)]
GLASSES = [('W', SCREEN, [.10, .10, .14, .14], .13), ('V', BACK, [.08, .08, .10, .10], .12)] + [(v, q, r, .12) for v in 'LR' for q, r in ((DOORG, [.035, .045, .035, .035]), (CHAPEL, [.035, .035, .050, .040, 0, 0]))] + [('T', SKY, [.05] * 4, .16)]
TAILP = rrect(-.725, .520, .725, .862, .060, 6)
def openings(m, C):
    for v, q, r, e in GLASSES: C.opening(v, rpoly(q, r, 4), .032, BLACK, step=e, out=.03)
    C.well('B', TAILP, (0, .15, 1), .075, BLACK, mat(0x0b0b0e, .6, .2), 1., step=.25)
def glazing(m, C):
    for v, q, r, e in GLASSES:
        o = rpoly(q, r, 4); C.pane(v, o, .008, CLEAR, step=e); C.frame(v, o, RUBBER, .014, .0040, .005, .014, e); C.frame(v, shift(o, .009), CHROME if v != 'T' else GOLD, .017, .0085, .0, .004, e)
    # chapel windows: three pointed arches of thin gold in front of the long pane
    a, b, top, N = -.230, -1.488, 1.362, 4; w = (a - b) / N; foot = lambda z: float(np.interp(z, (-1.5, -1.12, -.75, -.215), (1.040, .982, .955, .950))) + .004
    for v in 'LR':
        P = lambda z, y, o=.002: C.on(v, z, y, o)[0]; q = .74; h = w * .866 * q
        for i in range(N): # each side of an arch is struck from the foot of the other
            z0 = a - i * w; L = [(z0 - w * (1 - math.cos(t)), top - h + w * q * math.sin(t)) for t in np.linspace(0, math.pi / 3, 7 if not m.lod else 4)]; m.tube([P(z, y) for z, y in L] + [P(2 * z0 - w - z, y) for z, y in L[-2::-1]], .0052, GOLD, seg=6, straight=True)
        for i in range(1, N): z = a - i * w; m.tube([P(z, foot(z)), P(z, top - h), P(z, top)], [.0085, .0070, .0052], GOLD, seg=7, straight=True); m.sph(.012, GOLD, P(z, top - h), seg=8); m.lod or m.tor(.022, .0040, GOLD, P(z, top - .050), facing(C.on(v, z, top - .05)[1]), axis='z', seg=14, seg2=5)

# ---- behind the glass ------------------------------------------------------------------------------------------------------
BAY = .868 # top of the rollers
def coffin(m):
    """Chrome casket with stepped lid; green light leaks out of the joint."""
    H = [(.205, .040), (.300, -.45), (.300, -.49), (.200, -1.830), (-.200, -1.830), (-.300, -.49), (-.300, -.45), (-.205, .040)]; H = rpoly([(x, z) for x, z in H], [.020, .05, .05, .020, .020, .05, .05, .020], 3)
    def ring(y, d): return [(x, BAY + y, z) for x, z in shift(H, -d)]
    def loft(L, c, **k): m.grid([ring(*q) for q in L], c, close_u=True, sub=0, **k)
    loft([(.004, .006), (.004, -.008), (.016, -.014), (.028, -.012), (.034, .002), (.150, .0), (.156, -.008), (.168, -.012), (.178, -.006), (.180, .008)], SILVER); loft([(.178, .010), (.196, .010)], ghost(5.5)); loft([(.194, .012), (.194, -.008), (.202, -.014), (.216, -.012), (.224, .002), (.236, .010), (.268, .062), (.276, .066), (.284, .070), (.296, .094), (.300, .105)], SILVER)
    top = [Vector(p) for p in ring(.300, .105)]; c = sum(top, Vector()) / len(top); bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in top]); f.normal_update(); f.normal.y < 0 and f.normal_flip(); m.add(bm, SILVER)
    y = BAY + .303; m.grid([[(x * k, y + (.006 if k < 1 else 0), z * k + (1 - k) * -.60) for x, z in ((0, -.10), (.058, -.45), (.034, -1.05), (0, -1.56), (-.034, -1.05), (-.058, -.45))] for k in (1, .86, .001)], GOLD, close_u=True, sub=0)
    for s in m.sides():
        P = [(.284, -.22), (.316, -.47), (.288, -.86), (.256, -1.24), (.227, -1.62)]; Q = [Vector((x + .030, BAY + .100, z)) for x, z in P]; m.tube(Q, .0115, GOLD, seg=9, per=4); [m.sph(.019, GOLD, q, seg=9) for q in (Q[0], Q[-1])]
        for x, z in P: m.tube([(x - .012, BAY + .112, z), (x + .030, BAY + .100, z)], .0075, GOLD, seg=6); m.lod or m.box(.008, .060, .042, GOLD, (x - .002, BAY + .105, z), (0, -.05, 0), b=.003)
def bay(m, C):
    y = BAY - .062; m.box(1.52, .02, 2.04, PLUM, (0, y, -.89), b=0); m.box(1.56, .40, .02, PLUM, (0, y - .19, .125), b=0); m.box(1.30, .30, .02, PLUM, (0, y - .02, -1.90), b=0)
    for s in m.sides():
        m.box(.030, .034, 1.84, STEELY, (.40, BAY - .028, -.89), b=.006)
        m.grid([[(x, yy, z) for z in (.10, -.6, -1.3, -1.90)] for x, yy in ((.60, y + .01), (.745, y + .04), (.790, .925))], VELVET, sub=1, thick=.006)
        for i in range(10 if not m.lod else 5): m.cyl(.020, .020, SATIN, (.40, BAY - .020, .0 - i * (.205 if not m.lod else .41)), axis='x', seg=8)
    for i in range(10 if not m.lod else 5): m.cyl(.0195, .78, CHROME, (0, BAY - .020, .0 - i * (.205 if not m.lod else .41)), axis='x', seg=12)
    # velvet at both ends of the long panes, gathered with a gold cord, and a swag along the top
    n = 7 if not m.lod else 3
    for v in 'LR':
        P = lambda z, yy, i, k: (lambda q: q[0] - q[1] * (.050 + (k if i % 2 else -k)))(C.on(v, z, max(yy, .97 if z > -1 else 1.06)))
        for z0, d in ((-.205, -1), (-1.510, 1)):
            f0 = .955 if d < 0 else 1.055; rows = [(1.380, .20), (1.31, .19), (1.235, .150), (1.165, .078), (1.145, .070), (1.12, .085), (f0, .120)]
            R0 = [[P(z0 + d * g * i / (2 * n), yy, i, .010 if g > .08 else .006) for i in range(2 * n + 1)] for yy, g in rows]; flip = (R0[0][1] - R0[0][0]).cross(R0[1][0] - R0[0][0]).dot(C.on(v, -.7, 1.2)[1]) < 0; m.grid(R0, VELVET, sub=0, flip=flip); a, b = R0[4][0], R0[4][-1]; o = C.on(v, z0 + d * .03, 1.145)[1]; m.tube([a + o * .012, a.lerp(b, .5) + o * .016, b + o * .010], .0065, GOLD, seg=6)
def cockpit(m):
    m.box(1.50, .02, 1.20, CLOTH, (0, .225, .62), b=0); m.cushion(1.50, .20, .30, HIDE, (0, .860, 1.000), k=.42, sub=1); m.box(1.44, .30, .02, DASH, (0, .72, .955), b=0); m.cushion(.44, .13, .15, HIDE, (.36, .905, .870), k=.42, sub=1)
    for x, q in ((.445, .040), (.350, .040), (.275, .024)): m.lathe([(q * 1.12, -.01), (q * 1.12, .004), (q, .006), (q * .96, -.001), (0, -.002)], GOLD, (x, .905, .796), (0, math.pi, 0), seg=16, axis='z'); m.cyl(q * .94, .001, ghost(1.1, 0xbfe8cf), (x, .905, .794), axis='z', seg=14, b=0)
    for x in (-.36, .36):
        with m.at((x, .375, .42), (-.06, 0, 0)):
            m.cushion(.62, .16, .50, HIDE, (0, -.02, .02), k=.40, sub=1); m.cushion(.62, .60, .14, HIDE, (0, .29, -.245), (-.16, 0, 0), k=.40, sub=1)
            for q in (-.2, -.1, 0, .1, .2) if not m.lod else (): m.box(.006, .46, .006, VELVET, (q, .30, -.176), (-.16, 0, 0), b=0)
    undertaker(m, (.36, .395, .43))
    for s in m.sides(): m.box(.02, .40, 1.00, PLUM, (.845, .68, .42), b=0)
def undertaker(m, p):
    """The driver: black coat, bone-white helmet, and the hat of his trade on top."""
    driver(m, p, suit=0x15121a, helmet=0xe9e3d2, stripe=0x54208a, wheel=(0, .30, .44), wr=.175, tilt=-.55)
    with m.at((p[0], p[1] + .800, p[2] - .012), (-.10, 0, .10)):
        SILK = mat(0x100d14, .24, .15, 0, .3); m.lathe([(.118, .004), (.186, .008), (.194, .016), (.188, .021), (.126, .016), (.120, .028), (.117, .080), (.124, .132), (.121, .137), (0, .139)], SILK, seg=26); m.lathe([(.1225, .024), (.1215, .052)], VELVET, seg=26)

# ---- the jet engine --------------------------------------------------------------------------------------------------------
JY, JZ, JR = 1.240, -.15, .345
def turbine(m, C):
    """Lies on the deck between the fins. The cowling can be shot off: what burns below it stays."""
    P = lambda q: but(q, layer='part:cowl'); hi = not m.lod
    with m.at((0, JY, JZ)), m.round(40):
        # cowling with bright intake lip, gold hoops
        m.lathe([(.322, -2.640), (JR - .003, -2.632), (JR + .003, -2.52), (JR + .003, -2.36), (JR - .004, -2.250)], P(LACK), seg=48, axis='z')
        m.lathe([(JR - .006, -2.262), (JR + .008, -2.252), (JR + .009, -2.215), (JR + .001, -2.168), (JR - .018, -2.145), (JR - .036, -2.152), (JR - .050, -2.185), (JR - .058, -2.245), (JR - .060, -2.310)], P(CHROME), seg=48, axis='z')
        for z in (-2.300, -2.605): m.lathe([(JR - .002, z - .011), (JR + .0085, z - .009), (JR + .0085, z + .009), (JR - .002, z + .011)], P(GOLD), seg=48, axis='z')
        # compressor
        m.lathe([(.290, -2.320), (0, -2.322)][::-1], SATIN, seg=36, axis='z'); m.lathe([(0, -2.318), (.288, -2.318)][::-1], SATIN, seg=36, axis='z'); m.lathe([(.092, -2.315), (.088, -2.262), (.062, -2.212), (.026, -2.180), (0, -2.174)], CHROME, seg=28, axis='z')
        # hot end: ribs with green fire between them, then the petals of the nozzle
        m.lathe([(.300, -2.880), (.300, -2.640)], ghost(2.6), seg=40, axis='z')
        for z in (-2.660, -2.710, -2.760, -2.810, -2.860): m.lathe([(.296, z - .017), (.318, z - .015), (.322, z), (.318, z + .015), (.296, z + .017)], HEAT if z < -2.8 else STEELY, seg=44, axis='z')
        m.lathe([(.296, -2.880), (.268, -3.000), (.232, -3.120)], ghost(1.5), seg=36, axis='z'); m.lathe([(.226, -3.120), (.262, -3.000), (.288, -2.880)][::-1], ghost(3.2), seg=36, axis='z')
        for r0, r1, e, c in ((0, .100, 8, 0xc9ffe0), (.100, .190, 5.5, 0x6cffab), (.190, .290, 3.2, 0x2fe57e)): m.lathe([(r0, -2.885), (r1, -2.885)], ghost(e, c), seg=36, axis='z')
        for r0 in (.135, .215): m.lathe([(r0 - .010, -2.925), (r0 + .010, -2.925), (r0 + .016, -2.900), (r0 - .016, -2.900), (r0 - .010, -2.925)], SMOKE, seg=36, axis='z')
        m.lathe([(0, -3.055), (.024, -3.035), (.058, -2.96), (.074, -2.888)], HEAT, seg=22, axis='z')
        m.lathe([(.225, -2.70), (.225, -2.32)], IRON, seg=24, axis='z')
    n = 16 if hi else 8
    with m.at((0, JY, JZ)):
        for i in range(n):
            with m.at(r=(0, 0, i / n * TAU)):
                w = math.pi / n * .88; g = lambda r, z, d=0: [(math.sin(a) * (r - (d if abs(a) == w else 0)), math.cos(a) * (r - (d if abs(a) == w else 0)), z) for a in (-w, -w * .82, 0, w * .82, w)]
                m.grid([g(.322, -2.868, .006), g(.318, -2.92, .006), g(.288, -3.035, .006), g(.252, -3.128, .006), g(.242, -3.128, 0)], HEAT if i % 2 else STRAW, sub=0)
        for i in range(8):
            with m.at(r=(0, 0, (i + .5) / 8 * TAU)): m.box(.012, .215, .020, SMOKE, (0, .180, -2.912), b=0)
        b = 16 if hi else 8
        for i in range(b): # fan blades
            with m.at(r=(0, 0, i / b * TAU)): m.grid([[(x * k, y, -2.262 + e * k * .9) for x, e in ((-.030, -.030), (0, .004), (.030, .026))] for y, k in ((.080, .62), (.180, .95), (.283, 1.22))], STEELY, sub=0, thick=.004)
        for i in range(6): # burners under the cowling
            with m.at(r=(0, 0, (i + .5) / 6 * TAU)): m.lathe([(0, -2.62), (.034, -2.60), (.042, -2.54), (.042, -2.42), (.030, -2.37), (0, -2.36)], STEELY if i % 2 else STRAW, (0, .262, 0), seg=10, axis='z'); hi and m.box(.030, .010, .11, ghost(4), (0, .303, -2.48), b=0)
        if hi:
            rivets(m, [(Vector((math.sin(a) * (JR + .002), math.cos(a) * (JR + .002), z)), Vector((math.sin(a), math.cos(a), 0))) for z in (-2.335, -2.572) for a in np.linspace(-2.2, 2.2, 27)], .0055, P(STEELY))
            for a in (-1.05, 1.05): # latches
                with m.at(r=(0, 0, a)): m.box(.030, .012, .070, P(CHROME), (0, JR + .006, -2.455), b=.004); m.box(.012, .012, .050, P(GOLD), (0, JR + .014, -2.455), b=.003)
    # saddle on the deck, struts to the fins, lines
    m.box(.30, .10, .42, SATIN, (0, .915, -2.65), b=.02, taper=(.7, .9)); m.box(.24, .08, .16, SATIN, (0, .915, -2.92), b=.02)
    for s in m.sides():
        for z, y in ((-2.55, 1.165), (-2.89, 1.185)): a, b = Vector((.330 if z > -2.7 else .306, y + .012, z)), Vector((crestx(z) - .058, y - .020, z)); m.tube([a, b], .017, CHROME, seg=10, squash=(.55, 1.5)); m.box(.012, .060, .085, GOLD, b, (0, 0, .1), b=.003); m.box(.014, .060, .085, SMOKE, a, b=.003)
        a = C.on('T', .60, -2.57)[0]; m.tube([a, a + Vector((-.02, .070, 0)), Vector((.470, 1.045, -2.65)), Vector((.318, 1.105, -2.77))], .013, GOLD, seg=8, per=5); m.lathe([(.026, -.004), (.026, .006), (.018, .014), (0, .014)], CHROME, a, seg=12)
        a = C.on('T', .52, -2.90)[0]; m.tube([a, a + Vector((-.01, .06, 0)), Vector((.42, 1.03, -2.85)), Vector((.285, 1.10, -2.838))], .010, COPPER, seg=7, per=4); m.lod or m.lathe([(.020, -.004), (.020, .006), (.014, .012), (0, .012)], CHROME, a, seg=10)

def plan(H, m):
    """Path of a bumper seen from above, from half of it: [(point, tangent), ...] in even steps, corners rounded."""
    P = np.array([(-x, z) for x, z in H[:0:-1]] + H); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, l[-1], 121); P = np.stack([np.interp(g, l, P[:, i]) for i in (0, 1)], 1)
    for _ in range(26): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; keep = [0]
    for i in range(1, 120):
        if T[i] @ T[keep[-1]] < math.cos(.07 * (1 + 2 * m.lod)) or i == 60: keep.append(i)
    return [(Vector(P[i]), Vector(T[i])) for i in keep + [120]]
# ---- face ------------------------------------------------------------------------------------------------------------------
def tooth(m, x, y0, y1, w, d, z, c=TEETH, k=1.):
    """Bar of the grille: a blade with a ridge, wide at its root y0, a point at y1."""
    rows = []
    for t, q in ((0, 1), (.35, .96), (.70, .70), (.90, .36), (1, .06)) if not m.lod else ((0, 1), (.7, .70), (1, .06)): y = lerp(y0, y1, t); b = -.020 * k * t * t; rows.append([(x - w * q, y, z + b - d * q), (x - w * .55 * q, y, z + b), (x, y, z + b + d * .55 * q), (x + w * .55 * q, y, z + b), (x + w * q, y, z + b - d * q)])
    m.grid(rows, c, sub=0, flip=y1 < y0); m.grid([[r[0], r[-1]] for r in rows], c, sub=0, flip=y1 > y0)
def face(m, C):
    lip = lambda x, y: nz(abs(x), y) - .070; hi = not m.lod; high = lambda x: float(np.interp(abs(x), (0, .15, .30, .49, .62), (.809, .811, .815, .826, .836)))
    for s in m.sides(): # lamps one above the other, on a black plate
        m.box(.215, .350, .012, SATIN, (.742, .646, 2.690), (.10, 0, 0), b=0)
        for y, r in ((.744, .080), (.563, .080)):
            with m.round(32): headlamp(m, .744, y, nz(.744, y) - .006, r, tilt=-.02)
        m.tube([(.640, .478, lip(.64, .48) + .050), (.636, .65, lip(.64, .65) + .050), (.640, .826, lip(.64, .83) + .050)], .011, CHROME, seg=8, per=3, squash=(1, 1.3)); m.lod or m.sph(.020, GOLD, (.744, .654, nz(.744, .654) - .016), seg=10)
        E = [(.640, .770), (.690, .797), (.745, .818), (.805, .834), (.866, .842)]; m.grid([[(x, y + .012, nz(x, .82) - .060) for x, y in E], [(x, y + .010, nz(x, .82) + .012) for x, y in E], [(x, y, nz(x, .82) + .034) for x, y in E], [(x, y - .012, nz(x, .82) + .030) for x, y in E], [(x, y - .010, nz(x, .82) - .040) for x, y in E]], CHROME, sub=0, flip=True)
    for k, e in enumerate((.02, .10, .24, .45, .75)): q = 1 - k * .19; m.box(1.26 * q, .36 * q, .006, mat(0x1c8f50, .7, .1, e, 0), (0, .640 - .012 * k, 2.632 + k * .0035), b=0) # green fire deep in the throat, dying away to the edges
    m.box(1.26, .010, .030, SMOKE, (0, .640, 2.660), b=0)
    n = 15
    for i in range(n): x = (i - (n - 1) / 2) * .0825; y = high(x) + .012; tooth(m, x, y, .565 + .022 * abs(i - 7) / 7, .0265, .026, lip(x, .70) + .045)
    for i in range(n - 1): x = (i - (n - 2) / 2) * .0825; tooth(m, x, .452, .600 + .020 * abs(i - 6.5) / 7, .0215, .022, lip(x, .52) + .038, k=0)
    m.grid([[(x, high(x) + a, lip(x, .80) + b) for x in np.linspace(-.632, .632, 13)] for a, b in ((.014, .012), (.012, .070), (-.010, .078), (-.020, .070), (-.020, .012))], CHROME, sub=0, flip=True); m.grid([[(x, .458 + a, lip(x, .46) + b) for x in np.linspace(-.632, .632, 9)] for a, b in ((-.006, .070), (.012, .076), (.022, .068), (.022, .010))][::-1], CHROME, sub=0, flip=True)
GUNX, GUNY = .405, .372
def bumper(m):
    """Front bumper, one piece round to the wheels. Each of its two bullets hides a gun; the right one is the gun that turns."""
    P = lambda q: but(q, layer='part:bumper'); hi = not m.lod; H = [(0, 2.892), (.40, 2.882), (.62, 2.862), (.78, 2.815), (.90, 2.715), (.975, 2.560), (1.000, 2.400), (.994, 2.262)]; L = plan(H, m)
    PN = [(Vector((p.x, GUNY - .006, p.y)), Vector((-t.y, 0, t.x))) for p, t in L]; prof = [(-.058, -.050), (-.068, -.016), (-.060, .014), (-.034, .030), (0, .035), (.034, .030), (.060, .014), (.068, -.016), (.058, -.050)]
    sweep(m, PN, prof, P(CHROME), False, (0, 1, 0))
    for s in m.sides():
        with m.at((GUNX, GUNY, 0)), m.round(32):
            turned(m, [(.110, 2.800), (.138, 2.812), (.146, 2.850), (.145, 2.890), (.135, 2.950), (.117, 3.010), (.106, 3.034), (.100, 3.037), (.0965, 3.026), (.096, 2.960), (.096, 2.840)], P(CHROME), 36); m.lathe([(.1465, 2.858), (.1500, 2.863), (.1500, 2.877), (.1460, 2.882)], P(GOLD), seg=36, axis='z')
            for i in range(6): a = (i + .5) / 6 * TAU; m.lathe([(.0165, 2.60), (.0165, 2.972), (.0145, 2.976), (.0095, 2.976), (.0090, 2.93)], IRON, (math.cos(a) * .058, math.sin(a) * .058, 0), seg=8, axis='z') # both guns lie still; in battle the turning barrels of the car's gun fill the right one
            m.lathe([(.084, 2.915), (.086, 2.918), (.086, 2.938), (.084, 2.941)], SMOKE, seg=20, axis='z'); m.lathe([(.030, 2.60), (.030, 2.955), (0, 2.957)], SMOKE, seg=10, axis='z'); m.lathe([(0, 2.80), (.096, 2.80)][::-1], GAP, seg=16, axis='z')
        m.box(.06, .05, .22, IRON, (.55, GUNY, 2.73), b=.005)
    # chin: black lip with a green tube below it
    m.grid([[(p.x * k, y, p.y - .075 - q) for p, _ in L if p.y > 2.40] for k, y, q in ((.985, .300, 0), (.985, .215, .01), (.97, .196, .05))], P(SATIN), sub=0, thick=.008)
    X, Y = zip(*((p.x, p.y) for p, _ in L)); spikes(m, [Vector((x, .258, float(np.interp(x, X, Y)) - .078)) for x in (-.84, -.70, -.56, -.21, -.07, .07, .21, .56, .70, .84)], .150, .024, P(CHROME)) # coffin nails
    m.tube([(p.x * .965, .196, p.y - .125) for p, _ in L if p.y > 2.45], .0075, ghost(3.4), seg=6, straight=True)
def vents(m, C):
    """Two rows of gills in the bonnet, green light below their bright lips."""
    for s in m.sides():
        for i in range(7 if not m.lod else 4):
            with seat_on(m, C.on('T', .330 - .004 * i, (2.18 - i * .105) if not m.lod else (2.15 - i * .19))): m.box(.200, .044, .003, GAP, b=0); m.box(.186, .013, .004, ghost(2.4), (0, -.008, .0025), b=0); m.box(.206, .020, .006, CHROME, (0, .012, .010), (-.32, 0, 0), b=.002)
def mascot(m, C):
    """Gold figure on the bonnet: a pair of folded wings over a drop of green glass."""
    p, n = C.on('T', 0, 2.560)
    with seat_on(m, (p, n)): m.lathe([(.040, -.004), (.040, .004), (.026, .010), (.016, .022)], CHROME, seg=18, axis='z')
    q = p + Vector((0, .034, .015)); m.lathe([(0, -.150), (.008, -.110), (.018, -.040), (.022, .010), (.016, .050), (.006, .075), (0, .080)], GOLD, q, (.05, 0, 0), seg=12, axis='z'); m.sph(.017, ghost(3.2), q + Vector((0, .016, .044)), seg=10)
    W = [(.030, -.006), (.004, .020), (-.040, .052), (-.100, .082), (-.172, .098), (-.236, .100), (-.196, .080), (-.206, .072), (-.158, .058), (-.166, .049), (-.116, .038), (-.122, .028), (-.074, .018), (-.070, .004), (-.020, -.010)] # (along, up): feathers in three steps
    for s in m.sides():
        with m.at(q + Vector((.012, .002, -.010)), (0, -math.pi / 2, 0)), m.at(r=(.30, .24, 0)): m.plate(W, .0065, GOLD, b=.002)


# ---- tail ------------------------------------------------------------------------------------------------------------------
def stacks(m):
    """Three bullets above each other at the end of each fin, in a bright housing."""
    for s in m.sides():
        x = .897; tilt = math.atan(.20); W = lambda y: float(np.interp(y, (.68, .80, 1.12, 1.30, 1.405), (.046, .064, .062, .046, .010))); X = lambda y: float(np.interp(y, (.7, 1.1, 1.42), (.892, .897, .932)))
        E = [.675, .69, .74, .80, .90, 1.0, 1.1, 1.2, 1.30, 1.37, 1.408]; P = lambda y, a, d: Vector((X(y) + a, y, tz(y) - d))
        rows = [[P(y, -W(y) * 1.0, -.030), P(y, -W(y) * 1.06, .010), P(y, -W(y) * .84, .026), P(y, -W(y) * .60, .018), P(y, W(y) * .60, .018), P(y, W(y) * .84, .026), P(y, W(y) * 1.06, .010), P(y, W(y) * 1.0, -.030)] for y in E]; m.grid(rows, CHROME, sub=0, flip=True)
        for y, r in ((.800, .045), (.962, .045), (1.122, .043)):
            with m.at((X(y), y, tz(y) - .016), (-tilt, math.pi, 0)), m.round(30): m.lathe([(r + .006, -.004), (r + .009, .010), (r + .004, .018), (r - .003, .012)], CHROME, seg=28, axis='z'); m.lathe([(r, .006), (r * .95, .022), (r * .74, .042), (r * .40, .054), (0, .058)], TAILL, seg=24, axis='z'); m.lod or m.lathe([(r * .97, .018), (r * 1.0, .021), (r * .93, .026)], CHROME, seg=24, axis='z')
        with m.at((X(1.272), 1.272, tz(1.272) - .016), (-tilt, math.pi, 0)): m.lathe([(.030, -.004), (.031, .010), (.025, .014)], GOLD, seg=16, axis='z'); m.lathe([(.024, .008), (.018, .026), (0, .038)], ghost(3.4), seg=14, axis='z')
def tail(m, C):
    C.frame('B', TAILP, CHROME, .022, .012, .004, .02, .3); hi = not m.lod; Z = lambda y: tz(y) + .042
    for i in range(23 if hi else 13):
        x = (i - (11 if hi else 6)) * (.0595 if hi else .109)
        if abs(x) > .225: m.grid([[(x + a * k, y, Z(y) - b * k) for a, b in ((-.017, -.012), (-.009, .006), (0, .016), (.009, .006), (.017, -.012))] for y, k in ((.852, 1), (.70, .9), (.60, .6), (.545, .1))], CHROME, sub=0)
    m.box(1.42, .012, .014, GOLD, (0, .690, Z(.69) - .004), b=0) if hi else None
    plate(m, (0, .690, Z(.690) - .024), 'SIX FEET', (.20, math.pi, 0), w=.39, h=.115); m.box(.42, .020, .040, CHROME, (0, .765, Z(.765) - .020), b=.006)
    # bumper with two more bullets
    L = plan([(0, -3.095), (.40, -3.088), (.64, -3.068), (.80, -3.020), (.91, -2.930), (.980, -2.780), (1.005, -2.595), (.996, -2.395)], m)
    sweep(m, [(Vector((p.x, .425, p.y)), Vector((t.y, 0, -t.x))) for p, t in L], [(-.055, -.045), (-.064, -.014), (-.052, .016), (-.022, .030), (.022, .030), (.052, .016), (.064, -.014), (.055, -.045)], CHROME, False, (0, 1, 0))
    for s in m.sides():
        with m.at((.44, .425, -3.103), (0, math.pi, 0)), m.round(32): m.lathe([(.082, -.03), (.088, .000), (.082, .030), (.060, .075), (.030, .108), (0, .118)], CHROME, seg=30, axis='z'); m.lathe([(.0885, -.004), (.0915, .002), (.0905, .012), (.0868, .014)], GOLD, seg=30, axis='z')
        m.box(.06, .05, .20, IRON, (.55, .425, -2.97), b=.005)
    m.tube([(p.x * .95, .300, p.y + .100) for p, _ in L if p.y < -2.7], .0075, ghost(3.0), seg=6, straight=True)

# ---- flanks ----------------------------------------------------------------------------------------------------------------
def lantern(m, C, v):
    """Carriage lantern on the pillar between the panes."""
    s = 1 if v == 'L' else -1; P = (lambda q: but(q, layer='part:lantern')) if v == 'L' else (lambda q: q); p, n = C.on(v, -.150, 1.215); q = Vector((s * .945, 1.170, -.150)); hi = not m.lod
    m.lathe([(.034, -.004), (.034, .005), (.022, .010), (.012, .018)], P(GOLD), p, facing(n), seg=16, axis='z'); m.tube([p + n * .01, p + Vector((s * .050, .030, 0)), p + Vector((s * .105, .070, 0)), Vector((q.x, q.y + .165, q.z))], .0085, P(GOLD), seg=8, per=4); m.tube([C.on(v, -.150, 1.060)[0], Vector((q.x - s * .06, 1.035, q.z)), q + Vector((0, -.130, 0))], .0070, P(GOLD), seg=7, per=4)
    with m.at(q):
        m.lathe([(.0365, -.090), (.0480, .085)], ghost(2.7, layer=P(GOLD)['layer']), seg=6); m.lathe([(0, -.150), (.012, -.142), (.018, -.126), (.012, -.114), (.030, -.104), (.050, -.096), (.050, -.086), (.036, -.084)], P(GOLD), seg=6); m.lathe([(.048, .080), (.064, .084), (.066, .094), (.048, .108), (.026, .135), (.018, .142), (.024, .152), (.018, .163), (.006, .170), (0, .205)], P(GOLD), seg=6)
        for i in range(6): a = i / 6 * TAU; c, d = math.cos(a), math.sin(a); m.tube([(c * .0385, -.090, d * .0385), (c * .0500, .086, d * .0500)], .0048, P(GOLD), seg=5)
        if hi: m.lathe([(.0415, -.034), (.0445, -.032), (.0445, -.024), (.0420, -.022)], P(GOLD), seg=6)
def flanks(m, C):
    hi = not m.lod; LANCE = [(2.660, .840), (1.80, .862), (.90, .850), (0, .836), (-1.05, .850), (-1.80, .900), (-2.45, .975), (-3.000, 1.055)]
    for v, s in (('L', 1), ('R', -1)):
        # bright spear from lamp to lamp, a gold thread inside it; sill with ribs
        C.rail(v, LANCE, [(-.017, -.004), (-.017, .003), (-.009, .012), (-.004, .013), (.004, .013), (.009, .012), (.017, .003), (.017, -.004)] if hi else [(-.017, -.004), (-.009, .012), (.009, .012), (.017, -.004)], CHROME, step=.12, tol=.003); hi and C.rail(v, LANCE, [(-.0045, .010), (-.0045, .0152), (.0045, .0152), (.0045, .010)], GOLD, step=.12, tol=.003)
        C.rail(v, [(1.360, .262), (-1.320, .262)], [(-.052, -.004), (-.052, .006), (-.044, .012), (-.020, .012), (-.016, .008), (.008, .008), (.012, .012), (.036, .012), (.044, .006), (.044, -.004)] if hi else [(-.052, -.004), (-.044, .012), (.036, .012), (.044, -.004)], CHROME, step=.3, tol=.003)
        C.rail(v, [(2.205, .300), (2.560, .345)], FLAT(.060, .012), CHROME, step=.2); C.rail(v, [(-2.235, .305), (-2.780, .372)], FLAT(.060, .012), CHROME, step=.2)
        # drip rail over the panes, bright edge along the fin
        C.rail(v, [(.440, 1.394), (.30, 1.412), (-.4, 1.416), (-1.2, 1.410), (-1.78, 1.392)], [(-.008, -.006), (-.010, .012), (.004, .018), (.009, .012), (.009, -.006)], CHROME, step=.14, tol=.003)
        E = [(z, crestx(z)) for z in np.linspace(-1.08, -3.06, 13 if hi else 7)]; m.tube([(lambda q: q[0] + q[1] * .001)(C.on('T', s * x, z)) for z, x in E], [.003] + [.0085] * (len(E) - 1), CHROME, seg=8, per=2)
        # landau iron: an S with a rosette, both ends rolled up
        K = [(z - .215, y + .020) for z, y in ((-1.392, 1.262), (-1.372, 1.285), (-1.385, 1.316), (-1.425, 1.322), (-1.480, 1.292), (-1.560, 1.232), (-1.640, 1.176), (-1.700, 1.150), (-1.742, 1.160), (-1.752, 1.188), (-1.728, 1.206))]; q = [C.on(v, z, y, .020)[0] for z, y in K]; m.tube(q, [.006, .008, .009, .010, .013, .016, .013, .010, .009, .008, .006], GOLD, seg=8, per=4 if hi else 2)
        for z, y in (K[0], K[-1]): m.sph(.012, GOLD, C.on(v, z, y, .020)[0], seg=9)
        for z, y in (K[3], K[7]): p, n = C.on(v, z, y); m.tube([p - n * .004, p + n * .020], .006, GOLD, seg=6)
        with seat_on(m, C.on(v, *K[5])): m.lathe([(.036, -.002), (.036, .020), (.030, .030), (.022, .028), (.018, .034), (.008, .040), (0, .041)], GOLD, seg=20, axis='z'); m.lathe([(.011, .036), (.008, .0445), (0, .047)], ghost(2.6), seg=10, axis='z')
        lantern(m, C, v)
        # handles, hinge of the bay door, filler
        for z, y in ((-.010, .768), (-.330, .768)):
            with seat_on(m, C.on(v, z, y)): m.box(.040, .150, .003, SATIN, b=0); m.box(.020, .150, .014, CHROME, (.002, 0, .020), b=.006); [m.box(.026, .018, .022, CHROME, (.001, q, .010), b=.003) for q in ((-.062, .062) if hi else ())]
        # header pipes out of the wing, one long side pipe in a slotted shield
        for i in range(4): z = 1.310 - i * .088; p, n = C.on(v, z, .520); m.tube([p - n * .04, p + n * .030, Vector((s * 1.000, .420, z - .045)), Vector((s * 1.004, .290, z - .160))], .0245, CHROME, seg=10, per=4); hi and m.lathe([(.025, 0), (.038, .003), (.038, .009), (.026, .012)], GOLD, p - n * .001, facing(n), seg=14, axis='z')
        x = s * 1.004; m.lathe([(0, .045), (.030, .038), (.044, .018), (.047, 0)][::-1], CHROME, (x, .268, 1.205), seg=14, axis='z'); m.tube([(x, .268, 1.21), (x, .268, -1.03)], .047, CHROME, seg=14, straight=True, cap=False); m.tube([(x, .268, -1.02), (x + s * .012, .268, -1.10), (x + s * .055, .268, -1.230)], [.047, .047, .050], CHROME, seg=14, per=4, cap=False)
        d = Vector((s * .33, 0, -1)).normalized()
        with m.at((x + s * .055, .268, -1.230), facing(d)): m.lathe([(.047, -.03), (.052, -.005), (.057, .010), (.056, .015), (.051, .013), (.045, -.04), (0, -.042)], CHROME, seg=20, axis='z'); m.lathe([(.0475, .0), (.044, -.055), (0, -.056)], GAP, seg=16, axis='z')
        with m.at((x, .268, 0)):
            for i in range(17 if hi else 0): m.box(.010, .030, .058, GAP, (s * .0435, .004, .84 - i * .102), (0, 0, 0), b=0)
            for z in (.95, .06, -.83): m.lathe([(.0480, z - .014), (.0530, z - .011), (.0530, z + .011), (.0480, z + .014)], GOLD, seg=18, axis='z')
        m.tube([(s * .905, .186, 1.30), (s * .905, .186, -1.26)], .0085, ghost(3.8), seg=6, straight=True) # ghost light under the sill
        # mirror on the door
        q, n = C.on(v, .610, .905); h = Vector((s * 1.030, 1.035, .640)); m.tube([q - n * .01, q + n * .03 + Vector((0, .02, 0)), h - Vector((s * .02, .035, 0))], [.013, .0085, .0085], CHROME, seg=8, per=4)
        with m.at(h, (0, -.10 * s, 0)), m.round(28): m.lathe([(.046, -.036), (.052, -.030), (.050, .006), (.040, .048), (.020, .080), (0, .092)], CHROME, seg=26, axis='z'); m.lathe([(0, -.0335), (.0465, -.0335)], mat(0xaebcc4, .03, 1, 0, .1), seg=24, axis='z')
def roof(m, C):
    """Low gallery rail with finials along both edges, like the fence of a graveyard; blades over the screen."""
    hi = not m.lod; zs = np.linspace(-.20, -1.70, 13)
    for s in m.sides():
        T = lambda z, o=0: C.on('T', .575, z)[0] + Vector((0, o, 0)); m.tube([T(z, .034) for z in np.linspace(-.13, -1.77, 8)], .0070, GOLD, seg=7, per=2)
        for z in zs if hi else zs[::3]: p = T(z); m.lathe([(.0075, -.006), (.0055, .020), (.0055, .044), (.0095, .052), (.0055, .060), (.0085, .070), (.0040, .088), (0, .100)], GOLD, p, seg=6)
        for z in (-.13, -1.77): m.sph(.0125, GOLD, T(z, .034), seg=9); m.tube([T(z, -.004), T(z, .034)], .008, GOLD, seg=7)
    W = lambda a, b, h: (lambda q: q[0] + q[1] * h)(C.on('W', a, b))
    for a0, a1 in ((.10, .52), (-.46, -.04)): m.cyl(.015, .030, SATIN, W(a0, .055, .010), seg=10); m.tube([W(a0, .055, .024), W(lerp(a0, a1, .35), .13, .024), W(lerp(a0, a1, .6), .200, .013)], [.0075, .006, .0050], CHROME, seg=6, per=3); m.sph(.0095, SATIN, W(lerp(a0, a1, .6), .200, .012), seg=8); m.tube([W(a0 + .06, .175, .008), W(lerp(a0, a1, .6), .20, .008), W(a1 + .06, .185, .008)], .0055, RUBBER, seg=5, per=3)

# ---- wheels ----------------------------------------------------------------------------------------------------------------
def turbine_wheel(m, r, w, dish):
    """Broad whitewall on a chrome rim with swept blades and a gold spinner. Axle x, outside +x."""
    h = w / 2; ir = r * .60; X = 'x'; hi = not m.lod; at = lambda t: lerp(ir, r, t); wall = lambda t: h * float(np.interp(t, (0, .10, .28, .50, .72, .90), (.80, .95, 1.03, 1.055, 1.03, .945))); xd = h - dish
    cr = [(r * .984, -h * .84), (r, -h * .68)] + ([q for x in (-.34, 0, .34) for q in ((r, x * h - .007), (r - .007, x * h), (r, x * h + .007))] if hi else []) + [(r, h * .68), (r * .984, h * .84)]; side = [(at(t), wall(t)) for t in (.80, .90)][::-1]
    with m.round(72):
        m.lathe([(ir - .004, -h * .80), (at(.28), -h * 1.02), (at(.72), -h * 1.03), (at(.90), -h * .945)] + cr + side, RUBBER, seg=52 if hi else 44, axis=X); k = lambda t, e=0: (at(t), wall(t) + e)
        m.lathe([k(t, e) for t, e in ((.80, 0), (.785, .003), (.66, .0035), (.50, .0035), (.34, .0035), (.215, .003), (.20, 0))], WHITE, seg=52 if hi else 44, axis=X); m.lathe([k(.20), k(.10), (ir - .004, h * .80)], RUBBER, seg=52 if hi else 40, axis=X)
        m.lathe([(ir - .030, -h * .80), (ir + .006, -h * .84), (ir + .006, h * .76), (ir + .012, h * .87), (ir + .008, h * .925), (ir - .004, h * .935), (ir - .014, h * .88), (ir - .020, h * .70), (ir - .026, xd - .02), (ir - .034, -h * .6), (ir - .030, -h * .80)], CHROME, seg=52 if hi else 40, axis=X)
    n = 20 if hi else 12; rh = ir * .40; re = ir - .018
    for i in range(n): # blades set like those of a compressor
        with m.at(r=(i / n * TAU, 0, 0)):
            rows = []
            for t in (0, .5, 1) if hi else (0, 1): q = lerp(rh, re, t); a = lerp(.50, .34, t) * TAU / n; tw = lerp(.034, .020, t); b = .20 * t; rows.append([(xd + .024 * (1 - t) - tw + .006, q * math.cos(-a + b), q * math.sin(-a + b)), (xd + .024 * (1 - t) + .010, q * math.cos(b), q * math.sin(b)), (xd + .024 * (1 - t) + .004, q * math.cos(a * 1.15 + b), q * math.sin(a * 1.15 + b))])
            m.grid(rows, CHROME, sub=0, thick=.004, flip=False)
    with m.round(40):
        m.lathe([(rh * 1.10, xd - .02), (rh * 1.12, xd + .022), (rh * 1.02, xd + .036), (rh * .86, xd + .038)], CHROME, seg=32, axis=X); m.lathe([(rh * .88, xd + .034), (rh * .86, xd + .044), (rh * .62, xd + .056), (rh * .42, xd + .074), (rh * .20, xd + .104), (0, xd + .112)], GOLD, seg=28, axis=X)
    for i in range(3 if hi else 0): # ears of the nut
        with m.at(r=(i / 3 * TAU + .3, 0, 0)): m.box(.012, rh * .70, .022, GOLD, (xd + .064, rh * .62, 0), (0, 0, -.35), b=.004)
    m.lathe([(r * .16, xd - .078), (ir * .86, xd - .078), (ir * .86, xd - .060), (r * .16, xd - .060)], mat(0x5a5560, .35, .9, 0, .5), seg=30, axis=X); m.lathe([(0, -h * .70), (r * .2, -h * .70), (r * .24, -h * .55), (ir * .84, -h * .48), (ir - .036, -h * .48)], IRON, seg=24, axis=X)
def wheels(m):
    with relayer(m, 'wf'): turbine_wheel(m, F['r'], F['w'], .055)
    with relayer(m, 'wr'): turbine_wheel(m, R['r'], R['w'], .085)

# ---- assembly --------------------------------------------------------------------------------------------------------------
def seams(m):
    """Shut lines. Cutters of one pass must not touch, so every view gets its own pass."""
    if m.lod: return
    C = Hearse(m); C.groove('T', rpoly([(.640, 1.225), (.545, 2.50), (-.545, 2.50), (-.640, 1.225)], [.06] * 4, 5), True, .0075, .012, .07); C.apply()
    for v in 'LR': # front door, then the door of the bay
        C = Hearse(m); C.groove(v, bend([(.905, .905), (.935, .80), (.935, .325), (-.120, .325), (-.120, .898)], .06), False, .0075, .012, .10); C.groove(v, bend([(-.215, .898), (-.215, .325), (-1.160, .325), (-1.270, .58), (-1.330, .86), (-1.330, .930)], .06), False, .0075, .012, .10); C.apply()
def lighten(m):
    """The black floor needs no fine mesh."""
    bm, ref, kind = m.skins[-1]; i = m.slot(FLOOR); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(6), use_dissolve_boundaries=False, verts=[], edges=[e for e in bm.edges if len(e.link_faces) == 2 and all(f.material_index == i for f in e.link_faces)])
def make(lod):
    LIGHT[0] = lod; m = Kit('requiem', A, lod); hull(m); C = Hearse(m); arches(m, C); openings(m, C); C.apply(); seams(m); lighten(m); C = Hearse(m)
    glazing(m, C); bay(m, C); coffin(m); cockpit(m); turbine(m, C); face(m, C); bumper(m); vents(m, C); mascot(m, C); stacks(m); tail(m, C); flanks(m, C); roof(m, C); underbody(m, F, R, .205, .84, -2.4, 2.3)
    L = m.build(); L['body']['ao'] = np.maximum(L['body']['ao'], .66) # hidden rims under the mouldings must not bleed into the panels
    for n in ('wf', 'wr'): w = Kit('requiem_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25) # one at a time: both sit at the origin and would shade each other black
    p, a = L['trim']['pos'], L['trim']['ao']; k = (np.abs(p[:, 0]) < .80) & (p[:, 1] > .60) & (p[:, 2] > -1.75) & (p[:, 2] < 1.0); a[k] = np.maximum(a[k], .74) # daylight falls through the panes: coffin and driver must be seen
    for v in L.values(): # slivers without a normal get the one of their face
        b = np.nonzero(~(np.linalg.norm(v['nor'], axis=1) > .5))[0]
        for i in b: t = i // 3 * 3; n = np.cross(v['pos'][t + 1] - v['pos'][t], v['pos'][t + 2] - v['pos'][t]); v['nor'][i] = n / max(1e-12, np.linalg.norm(n)); v['ao'][i] = min(v['ao'][i], .5)
    return L
def placed(L): return place(L, F, R)
