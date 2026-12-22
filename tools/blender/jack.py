"""Shared numbers and pieces of the pumpjack (models/pumpjack_*.py). All z-y plane, metres above the base origin.
Beam pivot O = (0, 5.1, 0). Crank shaft C = (0, 1.9, -2.6), crank radius .70, pitman length LEN, tail bearing on the beam at TAIL (beam space).
drive(phi) gives the exact pose for a crank angle: beam rotation.x, crank pin, pitman rotation.x."""
from build_parts import *
O, C, RAD, TAIL = (5.1, 0.), (1.9, -2.6), .70, (.02, -3.02)   # (y, z)
LEN = math.hypot(O[0] + TAIL[0] - C[0], O[1] + TAIL[1] - C[1])
def drive(phi):
    P = (C[0] + RAD * math.cos(phi), C[1] + RAD * math.sin(phi)); dy, dz = P[0] - O[0], P[1] - O[1]; D = math.hypot(dy, dz); a = math.hypot(*TAIL)
    q = math.atan2(dz, dy) + math.acos((a * a + D * D - LEN * LEN) / (2 * a * D)) - math.atan2(TAIL[1], TAIL[0]); q = (q + math.pi) % TAU - math.pi
    T = (O[0] + TAIL[0] * math.cos(q) - TAIL[1] * math.sin(q), O[1] + TAIL[0] * math.sin(q) + TAIL[1] * math.cos(q)); return q, P, math.atan2(T[1] - P[1], T[0] - P[0]), T
OR = pm(0xd9713f, 2.2); YL = pm(0xe8b840, 2.2); GR = pm(0x7f9a94, 2.2); CO = tex('concrete', 0xe8e0d0, 2.3); STL = mat(0x565d60, .5, .6); BRG = mat(0x3a4144, .45, .6)

def base(m):
    bx(m, 2.4, .5, 7.5, CO, (0, .25, 0), b=.07, seg=2); bx(m, 1.2, .4, 1.2, CO, (0, .2, 4.35), b=.05, seg=2)
    for s in (-1, 1): # skid rails, samson post
        ibeam(m, (s * .72, .64, -3.6), (s * .72, .64, 2.6), .28, .2, OR, .02, .014)
        if not m.lod: [m.box(.02, .24, .09, OR, (s * .77, .64, z), b=0) for z in np.arange(-3.3, 2.5, .72)]
        for z, h in ((.95, .28), (-1.15, .28)): channel(m, (s * .86, .72, z), (s * .20, 4.74, z * .08), .2, .09, OR, .012, up=(0, 0, 1)); bx(m, .3, .03, .34, OR, (s * .84, .795, z), b=0); boltrow(m, (s * .84 - .1, .82, z - .12), (s * .84 + .1, .82, z - .12), 2, .02, GALV, 'y'); boltrow(m, (s * .84 - .1, .82, z + .12), (s * .84 + .1, .82, z + .12), 2, .02, GALV, 'y')
        for y0, y1 in ((1.7, 1.7), (3.1, 3.1)): k0 = (y0 - .72) / 4.02; x, zf, zb = lerp(.86, .20, k0), lerp(.95, .08, k0), lerp(-1.15, -.09, k0); angle(m, (s * x, y0, zf), (s * x, y1, zb), .07, OR)
        k0, k1 = (1.7 - .72) / 4.02, (3.1 - .72) / 4.02; bar(m, (s * lerp(.86, .2, k0), 1.7, lerp(.95, .08, k0)), (s * lerp(.86, .2, k1), 3.1, lerp(-1.15, -.09, k1)), .012, .06, OR)
    for z in (-3.5, -1.15, .95, 2.5): bar(m, (-.72, .64, z), (.72, .64, z), .12, .2, OR)
    for y0, y1 in ((1.7, 3.1),): k0, k1 = (y0 - .72) / 4.02, (y1 - .72) / 4.02; [bar(m, (-lerp(.86, .2, k0), y0, lerp(z, z * .08, k0)), (lerp(.86, .2, k1), y1, lerp(z, z * .08, k1)), .06, .012, OR) for z in (.95, -1.15)]; [angle(m, (-lerp(.86, .2, k), y, lerp(z, z * .08, k)), (lerp(.86, .2, k), y, lerp(z, z * .08, k)), .07, OR) for z in (.95, -1.15) for k, y in ((k0, y0), (k1, y1))]
    bx(m, .62, .05, .5, OR, (0, 4.76, 0)); [bx(m, .12, .30, .30, BRG, (s * .27, 4.93, 0), b=.02) for s in (-1, 1)]; m.cyl(.11, .74, BRG, (0, 5.1, 0), axis='x', seg=14); [m.cyl(.16, .13, OR, (s * .27, 5.1, 0), axis='x', seg=18, b=.01) for s in (-1, 1)]; [m.cyl(.05, .03, BRASS, (s * .37, 5.1, 0), axis='x', seg=8) for s in (-1, 1)]
    # ladder up the front legs
    for s in (-1, 1): bar(m, (s * .2 + .0, .72, 1.12), (s * .2, 4.6, .22), .04, .06, YL)
    for i in range(6 if m.lod else 13): t = (i + .6) / (6 if m.lod else 13.4); m.tube([(-.2, lerp(.72, 4.6, t), lerp(1.12, .22, t)), (.2, lerp(.72, 4.6, t), lerp(1.12, .22, t))], .014, YL, seg=5, cap=False)
    # gear reducer on its pedestal
    cz = C[1]; bx(m, 1.05, .42, 1.35, OR, (0, .99, cz), b=.02); [m.box(1.09, .36, .03, OR, (0, .98, cz + z), b=0) for z in (-.45, 0, .45)] if not m.lod else None
    m.grid([[(x, 1.9 + y, cz + z) for z, y in ((.66, -.70), (.70, -.1), (.62, .40), (.30, .66), (-.30, .66), (-.62, .40), (-.70, -.1), (-.66, -.70))] for x in (-.46, -.42, .42, .46)], GR, sub=0 if m.lod else 1, crease=lambda i, j, d: .9 if d == 'v' and j in (0, 7) else .5)
    [m.plate([(z + cz, 1.9 + y) for z, y in ((.66, -.70), (.70, -.1), (.62, .40), (.30, .66), (-.30, .66), (-.62, .40), (-.70, -.1), (-.66, -.70))][::s], .02, GR, (s * .455, 0, 0), (0, -math.pi / 2, 0), b=.004) for s in (-1, 1)]
    bx(m, 1.02, .07, 1.52, GR, (0, 1.88, cz), b=.012); boltrow(m, (.40, 1.93, cz + .68), (-.40, 1.93, cz + .68), 5, .022, GALV, 'y'); boltrow(m, (.40, 1.93, cz - .72), (-.40, 1.93, cz - .72), 5, .022, GALV, 'y'); bx(m, .4, .05, .34, GR, (0, 2.57, cz)); m.cyl(.05, .12, BRASS, (.0, 2.65, cz), seg=8); m.cyl(.11, 1.66, BRG, (0, C[0], cz), axis='x', seg=16); [m.lathe([(.26, 0), (.26, .05), (.2, .07), (.12, .08)], GR, (s * .46, C[0], cz), (0, 0 if s > 0 else math.pi, 0), seg=20, axis='x') for s in (-1, 1)]
    sign(m, 'diqqet', .5, .25, (0, 2.12, cz + .672), (-.18, 0, 0), box=.004, lip=0, back=False)
    # motor, belts behind a guard, brake
    mz = -1.15 - .15; m.lathe([(.001, -.36), (.16, -.35), (.21, -.30), (.21, .30), (.17, .34), (.05, .36), (.05, .46), (.001, .46)], GR, (.02, 1.22, mz), (0, math.pi, 0), seg=20, axis='x'); bx(m, .5, .04, .5, BRG, (.02, .98, mz)); [bx(m, .06, .24, .44, OR, (.02 + q, .86, mz)) for q in (-.2, .2)]; bx(m, .2, .14, .16, GR, (.05, 1.44, mz), b=.012)
    if not m.lod: [m.box(.50, .012, .012, GR, (.02, 1.22 + .215 * math.sin(a), mz + .215 * math.cos(a)), (-a, 0, 0), b=0) for a in np.arange(12) * TAU / 12]
    g = [(mz + .26 * math.cos(a), 1.22 + .26 * math.sin(a)) for a in np.linspace(-math.pi / 2 - .1, math.pi / 2 - .1, 7)] + [(cz + .28 + .40 * math.cos(a), 1.72 + .40 * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)]; m.plate(g, .13, YL, (-.60, 0, 0), (0, -math.pi / 2, 0), b=.015)
    m.tube([(.62, .8, -1.75), (.62, 1.75, -1.62)], .018, YL, seg=6); m.sph(.035, BLACK, (.62, 1.77, -1.62), seg=8); m.tube([(.62, 1.0, -1.72), (.62, 1.2, -2.2)], .012, STL, seg=5)
    # switch cabinet on a post
    m.box(.08, 1.1, .08, STL, (.9, 1.0, 2.9), b=0); bx(m, .5, .7, .26, mat(0x8b9690, .5, .3), (.9, 1.75, 2.9), b=.02); bx(m, .44, .62, .02, mat(0x8b9690, .5, .3), (.9, 1.75, 3.035)); sign(m, 'yangin', .3, .18, (.9, 1.88, 3.05), box=.003, lip=0, back=False); m.cyl(.03, .03, mat(0xff2a14, .3, 0, 5, 0), (.8, 1.60, 3.05), axis='z', seg=8); m.cyl(.03, .03, mat(0x2a6a3a, .3), (.9, 1.60, 3.05), axis='z', seg=8); conduit(m, [(.9, 1.4, 2.8), (.9, .54, 2.7), (.9, .54, -1.0), (.3, .9, -1.1), (.1, 1.4, -1.25)], .018, RUBBER)
    # guard rails beside the cranks
    for s in (-1, 1): railing(m, [(s * 1.16, .5, -1.05), (s * 1.16, .5, .9), (s * 1.16, .5, 2.4)], 1.05, 1.5, YL, .022, (.5,), False)
    # wellhead
    Z = 4.3; m.lathe([(.22, .4), (.22, .46), (.12, .47), (.12, .60), (.21, .61), (.21, .70), (.12, .71), (.12, .80), (.20, .81), (.20, .88), (.11, .89), (.11, 1.06), (.16, 1.07), (.16, 1.12), (.09, 1.14), (.08, 1.30), (.10, 1.31), (.10, 1.38), (.04, 1.41), (.030, 1.42)], pm(0xc04a34, 1.6), (0, 0, Z), seg=20)
    if not m.lod: [m.cyl(.018, .16, GALV, (.18 * math.cos(a), .66, Z + .18 * math.sin(a)), seg=6, b=0) for a in np.arange(8) * TAU / 8]
    RD = pm(0xc04a34, 1.6)
    m.tube([(.1, .98, Z), (.55, .98, Z), (.95, .98, Z), (1.12, .92, Z), (1.15, .75, Z), (1.15, .05, Z)], .065, RD, seg=10, per=3); [m.cyl(.12, .05, RD, (x, .98, Z), axis='x', seg=14) for x in (.22, .60, .86)]; bx(m, .16, .2, .16, RD, (.41, .98, Z), b=.03); m.cyl(.025, .2, GALV, (.41, 1.16, Z), seg=8); m.tor(.11, .013, YL, (.41, 1.26, Z), seg=16, seg2=5); m.box(.22, .012, .014, YL, (.41, 1.26, Z), b=0)
    m.tube([(-.1, .98, Z), (-.45, .98, Z)], .04, RD, seg=8); m.cyl(.07, .05, RD, (-.47, .98, Z), axis='x', seg=12); m.tube([(-.3, .98, Z), (-.3, 1.2, Z)], .014, GALV, seg=5); m.cyl(.06, .03, BRASS, (-.3, 1.26, Z), axis='z', seg=14); m.cyl(.05, .004, PAINTW, (-.3, 1.26, Z + .017), axis='z', seg=14, b=0)
    colbox(m, 2.4, .5, 7.5, (0, .25, 0)); colbox(m, 1.2, .4, 1.2, (0, .2, 4.35)); colbox(m, 1.05, 1.9, 1.5, (0, 1.6, C[1])); colbox(m, .4, 1.4, .4, (0, .7, 4.3)); colbox(m, .8, .8, .6, (0, 1.1, -1.3)); colbox(m, .3, .2, .3, (1.15, .6, 4.3)); colbox(m, .5, 1.6, .3, (.9, 1.3, 2.9))
    for s in (-1, 1): hull(m, [(s * x + d, y, z) for d in (-.08, .08) for x, y, z in ((.86, .5, 1.0), (.86, .5, -1.2), (.2, 5.2, .1), (.2, 5.2, -.1))]); colbox(m, .06, 1.1, 3.4, (s * 1.16, 1.05, .7))
def beam(m):
    y = .33; ibeam(m, (0, y, -3.25), (0, y, 3.5), .52, .34, OR, .03, .02); bx(m, .46, .14, .6, BRG, (0, .06, 0), b=.02) ; [bx(m, .16, .1, .3, OR, (s * .0, -.05, 0)) for s in (1,)]
    if not m.lod:
        for z in (-2.9, -2.2, -1.4, -.6, 0, .6, 1.4, 2.2, 2.9): [m.box(.15, .46, .018, OR, (s * .085, y, z), b=0) for s in (-1, 1)]
        boltrow(m, (.13, y + .27, -.25), (.13, y + .27, .25), 3, .025, GALV, 'y'); boltrow(m, (-.13, y + .27, -.25), (-.13, y + .27, .25), 3, .025, GALV, 'y')
    for s in (-1, 1): sign(m, 'odlar', 1.5, .43, (s * .18, y, 1.0), (0, s * math.pi / 2, 0), box=.008, lip=0, back=False)
    # tail bearing
    ty, tz = TAIL; bx(m, .34, .1, .5, OR, (0, .06 + .0, tz)); bx(m, .3, .22, .3, BRG, (0, ty, tz), b=.03)
    bx(m, .3, .3, .12, BRG, (0, y, -3.28), b=.02); m.tube([(0, y + .26, -2.6), (0, y + .42, -2.6), (0, y + .42, -2.42), (0, y + .26, -2.42)], .02, OR, seg=6, straight=True)
    # horse head: two cheeks and a rolled face of radius 4.3 round the pivot
    R0 = 4.3; A = np.linspace(-.40, .33, 7 if m.lod else 15); arc = [(R0 * math.cos(a), R0 * math.sin(a)) for a in A]; back = [(3.55, 1.20), (3.02, .72), (3.02, -.02), (3.35, -.55)]
    for s in (-1, 1): m.plate(arc + back, .022, YL, (s * .17, 0, 0), (0, -math.pi / 2, 0), b=.005)
    sheet(m, lambda u, v: ((.5 - u) * .46, (R0 + .012) * math.sin(lerp(A[0], A[-1], v)), (R0 + .012) * math.cos(lerp(A[0], A[-1], v))), 1, len(A) - 1, YL, YL, .03)
    P = [(p[0], p[1]) for p in (arc[-1], *back, arc[0])]; [bar(m, (0, a[1], a[0]), (0, b[1], b[0]), .34, .025, YL, (0, .3, 1)) for a, b in zip(P, P[1:])]
    if not m.lod:
        for a in (-.2, .0, .18): bar(m, (0, 3.45 * math.tan(a) if a else .1, 3.45), (0, R0 * math.sin(a), R0 * math.cos(a)), .33, .02, YL, (0, 1, 0))
        [boltrow(m, (s * .185, .62, 3.15), (s * .185, .05, 3.15), 4, .024, GALV, 'x') for s in (-1, 1)]; [boltrow(m, (s * .185, .62, 3.4), (s * .185, .05, 3.4), 4, .024, GALV, 'x') for s in (-1, 1)]
    for s in (-1, 1): m.tube([(s * .08, (R0 + .035) * math.sin(a), (R0 + .035) * math.cos(a)) for a in np.linspace(.31, -.02, 5 if m.lod else 12)], .018, IRON, seg=5, straight=True)
    bx(m, .3, .1, .12, BRG, (0, (R0 + .05) * math.sin(.31), (R0 + .05) * math.cos(.31)), (-.31, 0, 0))
def rod(m):
    for x in (-.08, .08): m.tube([(x, .1, .03), (x, -2.52, .03)], .018, IRON, seg=6)
    bx(m, .44, .13, .15, YL, (0, -2.6, .02), b=.015); [m.cyl(.035, .12, GALV, (x, -2.5, .03), seg=8) for x in (-.08, .08)]; bx(m, .12, .1, .12, BRG, (0, -2.48, .0), b=.01); m.cyl(.06, .08, BRASS, (0, -2.39, 0), seg=8); m.tube([(0, -2.3, 0), (0, -4.8, 0)], .030, mat(0xc4c8ca, .15, 1, 0, .3), seg=8)
def crank(m):
    m.cyl(.13, 1.94, BRG, seg=16, axis='x')
    for s in (-1, 1):
        x = s * .90; q = [(-1.16, -.2), (-.50, -.2), (.2, -.17), (.86, -.12), (.92, 0), (.86, .12), (.2, .17), (-.50, .2), (-1.16, .2)]; m.plate([(z, y) for y, z in q], .13, OR, (x, 0, 0), (0, -math.pi / 2, 0), b=.02); m.lathe([(.001, .0), (.2, 0), (.22, -.02), (.22, -.16)][::-1], OR, (x + s * .10, 0, 0), (0, 0 if s > 0 else math.pi, 0), seg=18, axis='x')
        for k in (-1, 1): # counterweights bolted to both sides of the arm, opposite the pin
            W = [(-.62 - .56 * math.cos(a), k * (.205 + .42 * math.sin(a) ** .8)) for a in np.linspace(0, math.pi, 6 if m.lod else 11)]; m.plate([(z, y) for y, z in W], .20, YL, (x, 0, 0), (0, -math.pi / 2, 0), b=.025)
        boltrow(m, (x + s * .11, -.45, .36), (x + s * .11, -.95, .30), 2, .035, GALV, 'x'); boltrow(m, (x + s * .11, -.45, -.36), (x + s * .11, -.95, -.30), 2, .035, GALV, 'x'); m.cyl(.075, .34, BRG, (s * .98, RAD, 0), axis='x', seg=14); m.cyl(.045, .03, BRASS, (s * 1.16, RAD, 0), axis='x', seg=8)
def pitman(m):
    for s in (-1, 1):
        x = s * 1.06; ibeam(m, (x, .1, 0), (x, LEN - .06, 0), .16, .10, OR, .012, .010, up=(0, 0, 1)); m.lathe([(.075, -.06), (.17, -.06), (.17, .06), (.075, .06)], BRG, (x, 0, 0), seg=18, axis='x'); m.cyl(.12, .11, OR, (x, 0, 0), axis='x', seg=16); bx(m, .13, .24, .24, BRG, (x, LEN - .05, 0), b=.02)
    ibeam(m, (-1.12, LEN, 0), (1.12, LEN, 0), .2, .16, OR, .018, .014); bx(m, .36, .26, .26, BRG, (0, LEN, 0), b=.03); m.cyl(.09, .5, GALV, (0, LEN, 0), axis='x', seg=12)
def assembled(phi=.9):
    """Every part in place, for the preview: name -> (part, position, rotation.x)."""
    q, P, r, T = drive(phi); return dict(base=(base, (0, 0, 0), 0), beam=(beam, (0, 5.1, 0), q), rod=(rod, (0, 5.2 - math.sin(q) * 4.3, 4.3), 0), crank=(crank, (0, *C), phi), pitman=(pitman, (0, *P), r))
