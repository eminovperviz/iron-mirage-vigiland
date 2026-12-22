"""Ağır Çalağan: tandem-rotor transport helicopter, blades sagging, ramp down, right door slid open, troop seats inside."""
from air import *
VIEWS = [((11, 2.4, 15), (0, 2.6, 1), 52), ((-10.5, 2.2, -16.5), (0, 2.6, -2), 52), ((.5, 1.7, -14.5), (0, 1.9, -4), 48), ((-8, 1.7, 7.5), (-.8, 1.9, 3.5), 50), ((4.6, 1.8, 11.2), (.2, 2.2, 6), 48), ((5.5, 5.5, -12), (0, 4.6, -4.5), 52), ((.3, 1.7, -4.8), (0, 1.6, 3), 80), ((19, 2, 0), (0, 3, 0), 60), ((4.6, .9, 7.4), (1.7, .8, 4.2), 40), ((-1.0, 1.9, -13), (-.3, 1.4, -5), 50), ((.1, 2.25, 4.75), (.35, 1.1, 6.5), 95), ((4.4, .8, -8.2), (1.8, .8, -5.3), 45)]
SC = Sec(keys((8, .02), (7.97, .25), (7.85, .52), (7.6, .82), (7.1, 1.18), (6.4, 1.47), (5.4, 1.68), (4.2, 1.75), (-6, 1.75), (-7.4, 1.66), (-8, 1.56)), keys((8, 1.36), (7.97, 1.52), (7.85, 1.70), (7.6, 1.90), (7.15, 2.14), (6.2, 2.98), (5.5, 3.32), (4.4, 3.47), (-8, 3.47)),
         keys((8, 1.33), (6.5, 1.55), (4.5, 1.75), (-8, 1.75)), keys((8, 1.30), (7.97, 1.14), (7.85, .97), (7.6, .76), (7.1, .47), (6.4, .22), (5.2, .07), (4, .03), (-5.6, .03), (-6.6, .45), (-8, 1.30)), keys((8, 2), (7, 2.3), (5.8, 3.2), (4.5, 4.2), (-8, 4.2)), keys((8, 2), (7, 2.4), (5.8, 3.2), (4.5, 4.2), (-8, 4.2)))
SKIN = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=fus_uv(SC, 9.7, -10.3, -20)); SIDE = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=lambda p, n, c: SK.wing_uv('wing', clamp((p[2] + 9) / 20), clamp(.22 + (5.6 - p[1]) * .13)))
END = mat(0xffffff, 1, 1, 0, .9, 'skin:mil', uv=lambda p, n, c: SK.wing_uv('wing', .45 + p[0] * .055, clamp(.9 - p[1] * .2))); OD = mat(0x66654f, .72, .1, 0, .9); GLAZ = mat(0x141a1c, .05, 0, 0, .7, 'glass'); BLADE = mat(0x33342f, .62, .1, 0, .8); WEB = mat(0x8a2f22, .92, 0, 0, .8); QUILT = mat(0xa09c84, .9, 0, 0, .8); FL = .44; HU = mat(0x74766c, .45, .6, 0, .8)
PORT = [(z, 1) for z in (3.2, 1.9, .6, -.7, -2.0, -3.3)] + [(z, -1) for z in (.6, -.7, -2.0, -3.3)]
def cuts():
    C = []; z = lambda x, y: SC.zat(x, y, 4.6, 8)
    for s in (1, -1):
        for P, g in (([(.045, 2.20), (.80, 2.14), (.74, 2.86), (.045, 2.94)], 1), ([(.90, 2.12), (1.26, 2.02), (1.22, 2.62), (.84, 2.80)], 1), ([(.14, .86), (.66, .90), (.74, 1.30), (.14, 1.32)], 1), ([(.10, 3.03), (.62, 2.99), (.56, 3.16), (.10, 3.19)], 1)): M, o = pane(SC, [Vector((s * q.x, q.y, q.z)) for q in (z(*a) for a in P)], .06); C.append(Cut(M, o, .10, BLACK, GLAZ, .12))
        M, o = pane(SC, [(a, b, s) for a, b in ((6.28, 1.62), (5.42, 1.62), (5.42, 2.66), (5.98, 2.66))], .10); C.append(Cut(M, o, .10, BLACK, GLAZ if s > 0 else None, .15))
    for i, (zz, s) in enumerate(PORT): C.append(Cut(SC.fr(zz, 2.08, s), [(math.cos(a) * .215, math.sin(a) * .215) for a in dirs(14)], .10, OD, GLAZ if i not in (2, 7) else None, .15))
    M, o = pane(SC, [(a, b, -1) for a, b in ((3.86, .50), (2.78, .50), (2.78, 2.52), (3.86, 2.52))], .16); C.append(Cut(M, o, .10, OD, None, .2))
    C.append(Cut(basis(Vector((0, 1.62, -5.7)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, -1))), rr(2.86, 2.44, .22, 4), .0, PRIMER, None, 3.2)); return C
def pylon_body(m, L):
    """Streamlined pylon from plan sections (y, z front, z back, half width)."""
    n = 14 if m.lod else 26; R = []
    for y, zf, zb, w in L:
        row = []
        for a in dirs(n): c, s = math.cos(a), math.sin(a); t = (1 - s) / 2; row.append((math.copysign(abs(c) ** .8, c) * w * (1 - .30 * max(0, -s) ** 2), y, lerp(zf, zb, t)))
        R.append(row)
    solid(m, R, SIDE)
def onpylon(y, z, s, off=.012):
    """Point and normal on the rear pylon (same shape as pylon_body) for lettering."""
    k = lambda *q: keys(*q)(y); zf = k((4.3, -3.5), (5.1, -4.0), (5.7, -4.35), (5.92, -4.6)); zb = k((4.3, -8.05), (5.1, -8.0), (5.7, -7.7), (5.92, -7.3)); w = k((4.3, .64), (5.1, .50), (5.7, .42), (5.92, .30))
    q = clamp((2 * z - zf - zb) / (zf - zb), -.95, .95); return Vector((s * (math.sqrt(1 - q * q) ** .8 * w * (1 - .30 * max(0, -q) ** 2) + off), y, z)), Vector((s, 0, 0))
def rotor(m, y, z, a0, broken=None):
    with m.at((0, y, z)):
        m.cyl(.17, .75, STEEL, (0, -.38, 0), seg=16); m.lathe([(0, -.16), (.40, -.16), (.42, -.10), (.34, -.04), (.26, .02), (.24, .10), (.12, .16), (0, .17)], HU, seg=20); m.lathe([(0, -.46), (.36, -.46), (.38, -.42), (.38, -.36), (.34, -.33), (0, -.33)], IRON, seg=18)
        for i in range(3):
            with m.at(r=(0, a0 + i * TAU / 3, 0)): # blade runs along +z
                m.box(.20, .15, .62, HU, (0, -.02, .50), b=.04); m.tube([(0, -.02, .72), (0, -.03, 1.30)], .09, HU, seg=12); m.cyl(.055, .26, STEEL, (0, -.02, .62), seg=10); m.tube([(.24, -.42, .16), (.20, -.02, .86)], .025, STEEL, seg=6); m.tube([(-.16, .02, .30), (-.20, 0, 1.0)], .035, OLEO, seg=8); m.box(.30, .10, .34, HU, (0, -.03, 1.38), b=.03)
                L = 8.4 if broken != i else 3.1; R = []; N = 5 if m.lod else 11; sag = lambda q: -1.5 * (q / 8.4) ** 2.1
                for j in range(N + 1):
                    q = lerp(1.42, L, j / N); tw = .16 - .20 * q / 8.4; c = .62 if q > 1.7 else .40; jag = (.25 * n1(3., j) if j == N and broken == i else 0); P = []
                    for x, h in ((-.5, 0), (-.2, -.035), (.2, -.05), (.42, -.035), (.5, 0), (.42, .045), (.2, .07), (-.2, .045)): X = x * c; H = h * c; P.append((X * math.cos(tw) - H * math.sin(tw), sag(q) + X * math.sin(tw) + H * math.cos(tw) - .03, q + jag * (x * 3)))
                    R.append(P)
                solid(m, R, BLADE)
                if broken != i: q = L - .35; m.box(.64, .012, .30, mat(0xb09a4a, .7), (0, sag(q) + .015, q), (.35, 0, -.02), b=0)
def interior(m):
    deck(m, SC, FL, -5.75, 4.3, .06, FLOOR, t=.08); G = mat(0x4c5046, .8, .1, 0, .7)
    if not m.lod:
        for x in (-.95, -.32, .32, .95): m.box(.06, .015, 9.8, DULL, (x, FL + .006, -.7), b=0)
        for z in np.arange(-5.2, 4.2, 1.3): [m.tor(.05, .012, STEEL, (x, FL + .012, z), seg=10, seg2=4) for x in (-1.12, 1.12)]
    for z in np.arange(-5.4, 4.3, .75 if not m.lod else 2.25):
        if m.lod: continue
        rib(m, SC, z, -.45 if not 2.7 < z < 3.95 else -.45, math.pi + .45 if not 2.7 < z < 3.95 else math.pi - .55, .09, .10, mt=PRIMER, n=30)
    for i in range(12): # quilted panels between the frames, some gone
        z = -5.36 + i * .75
        for s in (1, -1):
            if (i * 5 + s) % 7 == 3 or m.lod or (s < 0 and 10 <= i): continue
            for y0, y1 in ((.62, 1.70), (2.42, 3.05)): a, b = sorted((SC.ang(z, y0, s), SC.ang(z, y1, s))); patch(m, SC, z + .05, z + .70, a, b, .095, QUILT, 3, 4, .035, i)
    for y in (3.02, 3.12): m.tube([(.55, y, -5.6), (.58, y, 0), (.55, y, 4.3)], .03, RED if y < 3.1 else ALU, seg=6); m.tube([(-.62, y, -5.6), (-.6, y, 4.3)], .025, BLACK, seg=6)
    for s in m.sides(): # folding troop seats
        if m.lod: m.box(.42, .03, 6.6, WEB, (1.39, FL + .42, -1.5), b=0); m.box(.02, .5, 6.6, WEB, (1.6, FL + .72, -1.5), b=0); continue
        for z0, z1 in ((-4.9, -2.7), (-2.6, -.4), (-.3, 1.9)):
            X0, X1, y = 1.18, 1.60, FL + .42; m.tube([(X0, y, z0), (X0, y, z1)], .018, ALU, seg=6); m.tube([(X1, y, z0), (X1, y, z1)], .018, ALU, seg=6); m.tube([(X1, y + .55, z0), (X1, y + .55, z1)], .014, ALU, seg=6); n = 4
            m.grid([[(lerp(X0, X1, j / 3), y + .012 - .05 * math.sin(math.pi * j / 3) * (.6 + .4 * math.cos(i * 3.)), lerp(z0, z1, i / 8)) for j in range(4)] for i in range(9)], WEB, sub=0, thick=.012, flip=True)
            for i in range(n + 1): z = lerp(z0 + .05, z1 - .05, i / n); m.tube([(X0 + .02, y, z), (X0 + .12, FL + .02, z)], .013, ALU, seg=5); m.box(.012, .55, .05, WEB, (X1 - .02, y + .28, z), b=0); m.box(.012, .55, .05, WEB, (X1 - .02, y + .28, min(z + .26, z1)), b=0) if i < n else None
    # flight deck
    for s in m.sides(): m.box(.92, 2.7, .05, G, (1.12, FL + 1.35, 4.35), b=.01)
    m.box(1.4, .62, .05, G, (0, 2.98, 4.35), b=.01); deck(m, SC, .74, 4.35, 7.3, .1, DARKIN, t=.05); m.box(2.1, .55, .34, G, (0, 1.86, 6.75), (.35, 0, 0), b=.06); m.box(.42, .64, 1.5, G, (0, 1.05, 6.05), b=.04); m.box(1.9, .95, .30, G, (0, 1.20, 6.84), b=.03); m.box(.36, .5, .5, G, (0, 1.55, 6.62), (.5, 0, 0), b=.03); m.box(1.0, .10, .9, G, (0, 2.95, 5.35), (-.2, 0, 0), b=.02)
    for s in (1, -1):
        for i in range(0 if m.lod else 3): m.cyl(.07, .01, mat(0x090909, .3), (s * (.25 + i * .22), 1.92, 6.57), (.35, 0, 0), axis='z', seg=12, b=0)
        with m.at((s * .66, .76, 5.35)): soft(m, .5, .14, .5, OD, (0, .52, 0)); soft(m, .5, .85, .12, OD, (0, .98, -.28), (-.10, 0, 0)); m.box(.4, .45, .4, IRON, (0, .24, 0), b=.02); m.tube([(0, 0, .55), (0, .35, .50), (0, .74, .40)], .022, BLACK, seg=8); m.box(.08, .12, .06, BLACK, (0, .76, .40), b=.02); [(m.box(.12, .22, .03, STEEL, (q, .20, 1.02), (.5, 0, 0), b=.008), m.tube([(q, .16, 1.04), (q, -.01, 1.16)], .018, STEEL, seg=6)) for q in (-.13, .13)]; m.tube([(-.2, .02, 1.16), (.2, .02, 1.16)], .022, IRON, seg=8)
def ramp(m):
    a = Vector((0, FL - .04, -5.72)); b = Vector((0, .05, -9.5)); d = b - a; L = d.length; r = math.atan2(-d.y, -d.z)
    with m.at((a + b) / 2, (-r, 0, 0)):
        m.box(2.78, .10, L, FLOOR, b=.02); m.box(2.70, .16, L * .9, OD, (0, -.09, .05), b=.03)
        if not m.lod:
            for i in range(13): m.box(2.5, .018, .05, DULL, (0, .058, -L / 2 + .3 + i * .28), b=0)
            for x in (-.95, .95): m.box(.34, .012, L * .96, DULL, (x, .054, 0), b=0)
        for x in (-.9, 0, .9): m.box(.55, .05, .55, OD, (x, -.01, -L / 2 - .20), (-.10, 0, 0), b=.015)
    for s in m.sides():
        t = Vector((1.28, 1.92, -6.55)); b = Vector((1.22, .37, -7.6)); k = t.lerp(b, .52); m.tube([t, k], .055, HU, seg=12); m.tube([k + (t - k) * .06, k], .066, HU, seg=12); m.tube([k, b], .034, OLEO, seg=10)
        m.box(.42, .13, .20, OD, (1.47, 1.95, -6.55), b=.02); m.cyl(.035, .20, STEEL, t, axis='x', seg=10); m.box(.10, .20, .16, STEEL, (1.22, .34, -7.6), (.09, 0, 0), b=.02); m.box(.26, .03, .30, STEEL, (1.22, .285, -7.6), (.093, 0, 0), b=.008)
def leg(m, z, xo, xi, x, d):
    """Fixed gear leg: fairing on the hull, oleo with torque links, axle, drag link towards d (+1 forward), side brace."""
    y = .405; T = mat(0x5d5c4c, .6, .2, 0, .9); n = 8 if m.lod else 16; solid(m, [[(X, cy + math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * h, z + math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * w) for a in dirs(n)] for X, cy, h, w in ((1.60, 1.24, .40, .50), (1.76, 1.24, .32, .38), (x - .04, 1.23, .25, .25), (x + .06, 1.22, .20, .18), (x + .11, 1.21, .11, .10))], OD)
    m.tube([(x, 1.34, z), (x, .80, z)], .072, T, seg=14); m.tube([(x, .84, z), (x, .78, z)], .088, T, seg=14); m.tube([(x, .80, z), (x, y, z)], .046, OLEO, seg=12); m.sph(.075, T, (x, y, z), seg=12)
    m.tube([((xi or x) - .02, y, z), (xo + .06, y, z)], .042, STEEL, seg=10); m.tube([(1.58, .52, z + d * .95), (x - .02, y + .06, z + d * .05)], .040, T, seg=10); m.box(.16, .16, .22, T, (1.60, .52, z + d * .95), b=.03); m.tube([(1.60, .62, z), (x, .86, z)], .032, T, seg=8)
    if not m.lod:
        for e in (-.03, .03): m.tube([(x + e, .80, z - d * .08), (x + e * .6, .62, z - d * .26)], .017, T, seg=6); m.tube([(x + e, .46, z - d * .07), (x + e * .6, .62, z - d * .26)], .017, T, seg=6)
        m.tube([(x + .07, 1.1, z + .05), (x + .10, .75, z + .06), (x + .06, y + .05, z + .05)], .010, BLACK, seg=5)
    with m.at((xo, y, z)): awheel(m, .42, .25, .025)
    if xi:
        with m.at((xi, y, z), (0, math.pi, 0)): awheel(m, .42, .21, .025, detail=False)
def make(lod):
    m = Model('chopper', None, lod); q = 2 if lod else 1
    Zs = sorted({7.985 - 3.6 * (i / (16 // q)) ** 1.8 for i in range(16 // q + 1)} | set(rows2(4.385, -8, .8 * q))); fuselage(m, SC, Zs, 56, SKIN, cuts(), inner=mat(0x7d7f6a, .8, .1, 0, .8), T=.07, end=END); interior(m); ramp(m)
    pylon_body(m, [(3.0, 6.3, 1.9, 1.22), (3.42, 6.15, 2.3, 1.06), (3.9, 5.95, 2.95, .82), (4.3, 5.75, 3.6, .58), (4.5, 5.6, 4.0, .44), (4.58, 5.4, 4.3, .25)]); pylon_body(m, [(3.2, -2.3, -7.95, 1.18), (3.6, -2.9, -8.0, .92), (4.3, -3.5, -8.05, .64), (5.1, -4.0, -8.0, .50), (5.7, -4.35, -7.7, .42), (5.92, -4.6, -7.3, .30)])
    rotor(m, 5.15, 5.0, .52, None); rotor(m, 6.55, -5.1, 1.25, 2)
    for s in m.sides():
        # sponson with fuel cap, gear legs
        N = 8 if lod else 14; R = []
        for z, k in ((1.45, .30), (1.32, .62), (1.0, .88), (.4, 1), (-3.8, 1), (-4.5, .92), (-4.85, .66), (-4.98, .34)): R.append([(1.70 + .30 * k + math.copysign(abs(math.cos(a)) ** .6, math.cos(a)) * .34 * k, .74 + math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) * .50 * k, z) for a in dirs(N)])
        solid(m, R, SIDE); m.cyl(.10, .03, DULL, (2.345, .86, -.6), axis='x', seg=14); m.box(.02, .30, .5, OD, (2.345, .74, -2.4), b=.008)
        leg(m, 4.35, 2.21, 1.78, 2.0, -1); leg(m, -5.35, 2.16, None, 1.93, 1)
        # engine on the pylon root: screened intake, short exhaust
        with m.at((1.36, 3.98, -5.3)):
            turbojet(m, .42, 2.3, but(SIDE)); m.sph(.36, mat(0x4e4f47, .6, .5), (0, 0, 1.12), (math.pi / 2, 0, 0), (1, .8, 1), seg=16, cut=math.pi / 2)
            for i in range(0 if lod else 4): m.tor(.36 * math.cos(i * .36), .010, OD, (0, 0, 1.13 + .29 * math.sin(i * .36)), axis='z', seg=18, seg2=4)
        m.box(.55, .34, 1.1, OD, (.98, 3.92, -5.2), b=.06)
        m.tube([(1.62, 3.05, 4.2), (1.60, 3.12, 0), (1.60, 3.12, -5.6)], .018, DULL, seg=5); 
        with frame(m, SC.fr(-4.6, 2.75, 1)): m.box(.9, .4, .05, OD, b=.015); [m.box(.82, .02, .03, GAP, (0, -.14 + i * .07, .025), b=0) for i in range(5) if not lod]
        for zz in (4.6, -7.0): p = SC.at(zz, 2.6, 1); m.sph(.05, mat(0xa81c10 if s > 0 else 0x14803a, .1), p, seg=10)
        if not lod: pitot(m, SC.fr(7.35, 1.62, 1))
    for i, (z, s) in enumerate(PORT): # porthole rims with bolts
        with frame(m, SC.fr(z, 2.08, s)):
            m.lathe([(.215, -.03), (.212, .012), (.235, .022), (.275, .014), (.282, -.01)][::-1], OD, seg=20, axis='z')
            if not lod: [m.cyl(.009, .012, DULL, (math.cos(a) * .255, math.sin(a) * .255, .022), axis='z', seg=5, b=0) for a in dirs(8)]
    # the right door, slid back on its rails
    M = SC.fr(1.98, 1.51, -1, .085)
    with frame(m, M): m.plate(rr(1.12, 2.06, .16, 3 if lod else 5), .05, but(SIDE), b=.012); m.lathe([(.19, .0), (.20, .035), (.27, .035), (.28, .0)][::-1], OD, (0, .57, .0), seg=20, axis='z'); m.lathe([(.20, 0), (0, 0)], mat(0x0b1012, .06, .2), (0, .57, .030), seg=16, axis='z'); m.box(.05, .20, .05, STEEL, (.42, -.1, .045), b=.012); [m.box(.8, .05, .02, OD, (0, y, .028), b=.006) for y in (-.35, -.75)]
    for y in (2.58, .46): q = [SC.at(z, y, -1, .05) for z in (3.9, 2.6, 1.4)]; m.tube(q, .025, STEEL, seg=6)
    # aerials, wipers, hoist, lamp
    antenna(m, (0, 3.45, 1.0), .34, .30, OD); antenna(m, (.3, 3.45, -1.2), .26, .24, OD); beacon(m, (0, 5.92, -6.2)); beacon(m, (0, .03, 1.5), flip=True); m.tube([(-1.75, 2.9, 3.4), (-2.05, 3.05, 3.4), (-2.3, 2.95, 3.4)], .05, OD, seg=8); m.cyl(.10, .3, OD, (-2.05, 2.92, 3.4), axis='z', seg=14); m.tube([(-2.3, 2.95, 3.4), (-2.3, 1.7, 3.4)], .008, STEEL, seg=4)
    m.sph(.16, STEEL, (0, .42, 7.0), (math.pi, 0, 0), seg=16); m.lathe([(.12, 0), (0, .01)], mat(0xd8dcd8, .1, .2), (0, .30, 7.10), (.5, 0, 0), seg=14, axis='z')
    for s in m.sides():
        if not lod: a, b = SC.zat(.10, 2.22, 5, 8), SC.zat(.52, 2.74, 5, 8); m.tube([a + Vector((0, .02, .03)), b + Vector((0, .03, .03))], .010, BLACK, seg=5); m.cyl(.022, .04, IRON, a + Vector((0, 0, .02)), axis='z', seg=8)
    t = mat(0xcfc6a6, .75, 0, 0, .9)
    for i, no in enumerate(('31', '17', '44', '26')): # layers n:0 .. n:3, the game shows one of them per copy
        tn = mat(0xcfc6a6, .75, 0, 0, .9, f'n:{i}')
        for s in (1, -1):
            letters(m, no, .8, tn, onskin(SC, -.05, 2.70, s), STENCIL, cut=.2, res=2)
            letters(m, no, .74, tn, lambda x, h, s=s: onpylon(5.34 + h, -6.0 - s * x, s), STENCIL, cut=.2, res=2)
    stencils(m, SC, [(-4.9, 1.75, 'DİQQƏT · RAMPA'), (5.0, 1.40, 'XİLAS · KƏS'), (-1.4, 1.52, 'BURAYA BASMA')], t, .12)
    if not lod: # collision: hollow cabin with a drivable floor and ramp
        colbox(m, 3.4, .44, 10.1, (0, .22, -.7)); colbox(m, 3.4, .22, 12.4, (0, 3.38, -1.8)); [colbox(m, .16, 2.9, 12.3, (s * 1.66, 1.95, -1.8)) for s in (1, -1)]; colhull(m, SC, [4.3, 5.4, 6.4, 7.2, 7.9], 10)
        pts = [(1.39, FL, -5.70), (1.39, .03, -9.85), (1.39, -.25, -9.85), (1.39, FL - .25, -5.70)]; solid(m, [pts, [(-x, y, z) for x, y, z in pts]], COL)
        for s in m.sides(): m.box(.66, 1.0, 6.3, COL, (2.0, .74, -1.75), b=0); [m.box(.5, .84, .84, COL, (2.05, .42, z), b=0) for z in (4.35, -5.35)]; m.box(.84, .84, 2.4, COL, (1.36, 3.98, -5.3), b=0)
        solid(m, [[(-1.0, 3.4, 6.1), (1.0, 3.4, 6.1), (1.0, 3.4, 2.2), (-1.0, 3.4, 2.2)], [(-.35, 4.9, 5.5), (.35, 4.9, 5.5), (.35, 4.9, 4.2), (-.35, 4.9, 4.2)]], COL); solid(m, [[(-.95, 3.4, -2.7), (.95, 3.4, -2.7), (.95, 3.4, -8), (-.95, 3.4, -8)], [(-.35, 6.4, -4.5), (.35, 6.4, -4.5), (.35, 6.4, -7.4), (-.35, 6.4, -7.4)]], COL)
    return finish(m, bleached, reach=1.2)
