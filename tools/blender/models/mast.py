"""Guyed radio mast: 26 m of red and white three-sided lattice on a porcelain foot, three guy levels to three anchors 9 m out, two drum dishes, dipoles, whips,
red obstruction lights and the equipment hut. Origin on the ground under the mast, hut door towards +z; guys run to the back and to the front left and right."""
from substation import *
VIEWS = [((17, 3.2, 27), (-.4, 11.5, 0), 52), ((-8.5, 2.2, 6.5), (-1.6, 2.1, -.8), 54), ((5.4, 19.6, 6.4), (.1, 20.6, 0), 52), ((3.0, 1.9, 4.6), (-.3, 2.6, 0), 56), ((10.2, 1.5, 9.0), (7.4, 1.2, 4.2), 50), ((1.8, 27.5, 3.6), (0, 26.0, 0), 50)]
WHT = pm(0xf4f1e8, 2.4); RED = pm(0xe0452a, 2.4); SHED = pm(0xd9dfd2, 2.2); TRIM = pm(0x4f8f88, 2.0); DISH = mat(0xe4e2d8, .42, .05, 0, .5); LAMPR = mat(0xff2a14, .2, 0, 6, 0); COAX = mat(0x1b1c1e, .6, 0, 0, .6)
RC = .8 / math.sqrt(3); DIR = [(0., -1.), (math.sin(math.pi / 3), .5), (-math.sin(math.pi / 3), .5)]; Y0, YT, NB = 2.5, 26., 35; BAY = (YT - Y0) / NB
LEVEL = [Y0 + BAY * j for j in (10, 22, 33)]; HOLE = [(-.27, .88), (-.05, 1.00), (.15, 1.04)]; HUT = (-3.15, -1.9)
LR = mat(0xd4301a, .5, .08, 0, .7); LW = mat(0xf6f1e4, .55, .03, 0, .7)   # paint of the thin members, without the coarse chips
colour = lambda y: LR if min(6, max(0, (y - Y0) / BAY // 5)) % 2 == 0 else LW
def cor(k, y, more=0.):
    r = (RC if y >= Y0 else lerp(.13, RC, (y - .97) / (Y0 - .97))) + more; return Vector((DIR[k][0] * r, y, DIR[k][1] * r))
def rod(m, a, b, r, mt, n=4, r1=None):
    """Round bar without ends."""
    M, L = frame_of(a, b); n = 3 if m.lod else n; q = lambda R, z: [M @ Vector((R * math.cos(t), R * math.sin(t), z)) for t in np.arange(n) * TAU / n + .5]; skin(m, q(r, -L / 2), q(r1 or r, L / 2), mt)
def rope(m, P, r, c, n=3):
    """Cable through points, n-sided."""
    P = [Vector(p) for p in P]; bm = bmesh.new(); O = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 1, 0))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); v = u.cross(t); O.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * r) for a in np.arange(n) * TAU / n + math.pi / 2])
    for A, B in zip(O, O[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], B[i], B[j], A[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
def hazard(m, w, h, n=5):
    """Yellow and black slanted stripes on a flat field facing +z."""
    poly(m, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0, YEL_S); s = w / n
    for i in range(-1, n + 1):
        x = -w / 2 + i * s; P = clip([(x, -h / 2), (x + s / 2, -h / 2), (x + s / 2 + h * .8, h / 2), (x + h * .8, h / 2)], -w / 2, -h / 2, w / 2, h / 2)
        if len(P) > 2: poly(m, P, .002, BLK_S)

def slab(turn, du):
    """Concrete for a horizontal slab. The rain streaks of the picture belong on walls: here they are pressed together, and turned from slab to slab."""
    def f(p, n, c):
        a = [abs(q) for q in n]; u, v = (p[0], p[2]) if a[1] >= max(a[0], a[2]) else (p[2] if a[0] > a[2] else p[0], p[1] * .4); u, v = (u, v) if a[1] < max(a[0], a[2]) or not turn else (v, u); return u / 2.6 + du, v / 1.05 + du * .7
    return tex('concrete', 0xddd6c8, uv=f)
# ---- the lattice ----------------------------------------------------------------------------------------------------
def shaft(m):
    for i, (x, z) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1)) if not m.lod else ()): bx(m, 1.545, .20, 1.545, slab(i % 2, .37 * i), (x * .7825, -.066 + .003 * (i % 3), z * .7825), (.003 * z, 0, -.002 * x), b=.014)
    bx(m, 3.08, .16, 3.08, COD, (0, -.045 if m.lod else -.06, 0), b=0); m.box(1.55, .74, 1.55, CO, (0, .36, 0), b=.06, seg=1, taper=(.72, .72)); bx(m, .72, .035, .72, ZN, (0, .745, 0), b=0); bolts(m, (-.28, .77, .28), (.28, .77, .28), 2, .030); bolts(m, (-.28, .77, -.28), (.28, .77, -.28), 2, .030)
    m.lathe([(.15, .76), (.19, .79), (.12, .82), (.18, .85), (.12, .88), (.16, .91), (.12, .935)] if not m.lod else [(.17, .76), (.14, .94)], PORC, seg=22); m.lathe([(.0, .93), (.24, .93), (.24, .965), (.0, .985)], ZN, seg=22 if not m.lod else 8)
    for k in range(3): # legs in pieces, flanges where the colour changes
        cuts = [.97, Y0] + [Y0 + BAY * 5 * i for i in range(1, 8)]; n = 8
        for a, b in zip(cuts, cuts[1:]):
            rod(m, cor(k, a), cor(k, b), .050 if a > 1 else .045, colour(a + .1), n)
            if not m.lod and 2 < b < YT: m.lathe([(.05, -.03), (.088, -.028), (.088, .028), (.05, .03)], colour(a + .1), cor(k, b), seg=12)
        for y in (1.42, 1.95): rod(m, cor(k, y), cor((k + 1) % 3, y), .020, LR)
        for a, b in ((.99, 1.42), (1.42, 1.95), (1.95, Y0)): rod(m, cor(k, a), cor((k + 1) % 3, b), .018, LR) if not m.lod else None
    N = 21 if m.lod else NB; B = (YT - Y0) / N
    for j in range(N):
        y = Y0 + B * j; c = colour(y + B / 2)
        for k in range(3): a, b = (k, (k + 1) % 3) if (j + k) % 2 else ((k + 1) % 3, k); rod(m, cor(k, y), cor((k + 1) % 3, y), .024 if m.lod else .019, c); rod(m, cor(a, y), cor(b, y + B), .024 if m.lod else .019, c)
    for k in range(3): rod(m, cor(k, YT), cor((k + 1) % 3, YT), .03, LR)
    for l, y in enumerate(LEVEL): # stiffened collar with the lugs of the guys
        for k in range(3):
            rod(m, cor(k, y + .10), cor((k + 1) % 3, y + .10), .032, colour(y + .1)); q = cor(k, y)
            with m.at((0, 0, 0), (0, math.atan2(*DIR[k]), 0)): m.plate([(RC, y - .16), (RC + .17, y - .06), (RC + .17, y + .02), (RC, y + .12)], .022, ZN, (0, 0, 0), (0, -math.pi / 2, 0), b=0)
def climb(m):
    """Ladder on the front face, a locked sheet over its foot, a landing with a rail."""
    z, x = .231 + .17, .175; y0, y1 = 2.95, 25.3
    for s in (-1, 1): strut(m, (s * x, y0, z), (s * x, y1, z), .012 if not m.lod else .03, .045, ZN, (0, 0, 1))
    for y in np.arange(y0 + .15, y1, .30 if not m.lod else .75): rod(m, (-x, y, z), (x, y, z), .012 if not m.lod else .018, ZN, 3)
    if not m.lod:
        for j in range(1, NB, 3): [strut(m, (s * x, Y0 + BAY * j, .23), (s * x, Y0 + BAY * j, z), .012, .035, ZN) for s in (-1, 1)]
    bx(m, .46, 1.9, .012, WHT, (0, 4.05, z + .035), b=0); bx(m, .05, .09, .04, BRASS, (.19, 3.6, z + .05), b=.008)
    with m.at((0, 4.42, z + .043)):
        poly(m, [(-.215, -.30), (.215, -.30), (.215, .30), (-.215, .30)], 0, RED_S); poly(m, [(-.195, -.28), (.195, -.28), (.195, .28), (-.195, .28)], .002, WHT_S); tri(m, .28, (0, .11), .004)
        if not m.lod: label(m, 'DO NOT', .30, (0, -.090, .004), (0, 0, 0), RED_S, hmax=.074); label(m, 'CLIMB', .30, (0, -.194, .004), (0, 0, 0), RED_S, hmax=.094)
    y = LEVEL[1] + BAY; r = 1.10; T = [Vector((d[0] * r, y, d[1] * r)) for d in DIR]; I = [cor(k, y) for k in range(3)]   # landing: a wider triangle around the shaft
    for k in range(3):
        a, b, i, j = T[k], T[(k + 1) % 3], I[k], I[(k + 1) % 3]; strut(m, a, b, .05, .09, WHT); rod(m, i, a, .028, WHT); rod(m, i - Vector((0, .62, 0)), a, .022, WHT)
        for q, fl in ((.0, False), (-.012, True)): P = [tuple(p + Vector((0, q + .045, 0))) for p in (a, i, j, b)]; quad(m, P if ((Vector(P[1]) - Vector(P[0])).cross(Vector(P[2]) - Vector(P[1])).y > 0) != fl else P[::-1], ZN)
        for h in ((.52, 1.02) if not m.lod else (1.02,)): rod(m, a + Vector((0, h, 0)), b + Vector((0, h, 0)), .018, WHT)
        for t in ((0, .33, .67) if not m.lod else (0,)): p = a.lerp(b, t); rod(m, p, p + Vector((0, 1.03, 0)), .018, WHT)

# ---- aerials ---------------------------------------------------------------------------------------------------------
def dish(m, y, yaw, r, off, c):
    """Shrouded drum antenna on a vertical pipe; yaw = direction it looks, off = distance of the pipe from the axis of the mast."""
    with m.at((0, y, 0), (0, yaw, 0)):
        rod(m, (0, -r - .12, off), (0, r + .12, off), .045, ZN, 7); d = r * .62; z = off + .16
        for s in (-1, 1): rod(m, (-.02, s * r * .72, off), (0, s * r * .72, .20), .030, ZN); bx(m, .15, .07, .12, ZN, (0, s * r * .35, off + .05), b=0)
        m.lathe([(.0, z - .02), (r * .40, z), (r * .86, z + r * .22), (r, z + r * .30), (r, z + r * .30 + d)], DISH, seg=22, axis='z'); m.lathe([(r * 1.03, z + r * .30 + d - .07), (r * 1.03, z + r * .30 + d + .01), (r * .96, z + r * .30 + d + .02)], c, seg=22, axis='z'); m.lathe([(r * .97, z + r * .30 + d + .015), (r * .60, z + r * .30 + d + .055), (.0, z + r * .30 + d + .075)], WHT, seg=22, axis='z')
        rod(m, (r * .55, r * .30, z + r * .14), (.12, r + .05, off), .014, ZN, 3)
def aerials(m):
    dish(m, LEVEL[1] + 2.42, math.atan2(*DIR[1]), .64, RC + .16, RED_S); dish(m, LEVEL[1] + 4.55, math.atan2(-DIR[1][0], -DIR[1][1]), .50, .42, RED_S); [rod(m, cor(0, LEVEL[1] + 4.55 + s * .36), cor(2, LEVEL[1] + 4.55 + s * .36), .030, ZN) for s in (-1, 1)]
    with m.at((0, 0, 0), (0, math.atan2(DIR[1][0], -.5), 0)): # stacked folded dipoles on the free side
        y0 = LEVEL[0] + 1.6; rod(m, (0, y0 - .3, .95), (0, y0 + 4.5, .95), .030, ZN, 6)
        for yy in (y0, y0 + 2.1, y0 + 4.2): rod(m, (0, yy, .20), (0, yy, .95), .026, ZN)
        for i in range(4 if not m.lod else 3):
            yy = y0 + (.35 + i * 1.14 if not m.lod else .5 + i * 1.6); s = 1 if i % 2 else -1; rod(m, (0, yy, .95), (s * .10, yy, 1.42), .014, ZN, 3); h, w = .46, .045; rod(m, (s * .10 - w, yy, 1.42), (s * .10 + w, yy, 1.42), .016, ZN, 3)
            rope(m, [(s * .10 + w * math.sin(t) * 1.0, yy + math.copysign(abs(math.cos(t)) ** .4, math.cos(t)) * h, 1.42) for t in np.linspace(0, TAU, 13)], .013, ALU, 4) if not m.lod else rod(m, (s * .10, yy - h, 1.42), (s * .10, yy + h, 1.42), .035, ALU)
    with m.at((0, LEVEL[0] - 1.3, 0), (0, .35, 0)): # beam aerial
        rod(m, (0, 0, .24), (0, 0, 2.05), .018, ALU); [rod(m, (-w, 0, z), (w, 0, z), .009 if not m.lod else .02, ALU, 3) for w, z in ((.52, .45), (.48, .80), (.44, 1.15), (.41, 1.50), (.38, 1.85), (.35, 2.02))]
    # head: plate, whips, lightning rod, twin aviation lamp
    bx(m, .74, .03, .66, ZN, (0, YT + .03, -.02), b=0)
    for k, h in ((0, 2.6), (1, 1.9), (2, 2.2)): q = cor(k, YT + .02); m.lathe([(.045, 0), (.045, .22), (.018, .26), (.006, h)], DARK if k else ALU, q, seg=6)
    with m.at((0, YT + .045, 0)):
        m.lathe([(.17, 0), (.17, .05), (.10, .09), (.10, .17), (.215, .20), (.215, .25)], DARK, seg=14); hot = but(LAMPR, E=9)   # code beacon: two ribbed lenses, dark waist
        m.lathe([(.19, .25), (.205, .28), (.185, .32), (.205, .36), (.185, .40), (.19, .43)] if not m.lod else [(.20, .25), (.20, .43)], hot, seg=14); m.lathe([(.215, .43), (.215, .49)], DARK, seg=14); m.lathe([(.19, .49), (.205, .52), (.185, .56), (.20, .60), (.16, .69), (.07, .74)] if not m.lod else [(.20, .49), (.19, .62), (.07, .74)], hot, seg=14); m.lathe([(.075, .735), (.06, .79), (.0, .80)], DARK, seg=8)
        if not m.lod: [strut(m, (.235 * math.cos(a), .22, .235 * math.sin(a)), (.235 * math.cos(a), .60, .235 * math.sin(a)), .02, .012, GALV, (math.cos(a), 0, math.sin(a))) for a in np.arange(3) * TAU / 3 + .4]
    for l, k in ((0, 1), (0, 2), (1, 0), (1, 2)): q = cor(k, LEVEL[l] + .36, .17); m.lathe([(.0, -.06), (.105, -.06), (.105, .0)], DARK, q, seg=8); m.lathe([(.088, .0), (.092, .13), (.045, .20), (.0, .21)], but(LAMPR, E=6), q, seg=8); rod(m, cor(k, q.y - .03), q - Vector((0, .03, 0)), .016, ZN)
def coax(m):
    """Feeders down the face towards the hut, over a tray into its roof."""
    e = Vector((-DIR[1][0], 0, -DIR[1][1])); t = Vector((e.z, 0, -e.x)); H = Vector((HUT[0] + 1.02, 3.02, HUT[1] + .55)); P0 = e * .29
    for i, (y, r) in enumerate(((LEVEL[1] + 4.3, .030), (LEVEL[1] + 2.2, .030), (LEVEL[0] + 1.6, .020), (LEVEL[0] - 1.3, .016)) if not m.lod else ((LEVEL[1] + 4.3, .055),)):
        q = t * (i * .075 - .11 if not m.lod else 0); a = P0 + q; b = H + Vector((0, 0, q.length * (1 if i > 1 else -1)))
        rope(m, [a + Vector((0, y, 0)), a + Vector((0, 3.35, 0)), a + e * .05 + Vector((0, 3.12, 0)), a + e * .28 + Vector((0, 3.04, 0)), b + Vector((.25, .0, 0)), b + Vector((.02, -.04, 0)), b + Vector((-.06, -.20, 0)), b + Vector((-.06, -.50, 0))] if not m.lod else [a + Vector((0, y, 0)), a + Vector((0, 3.1, 0)), b], r, COAX, 5 if not m.lod else 3)
    for j in range(4, 28, 3) if not m.lod else (): c = P0 + Vector((0, Y0 + BAY * j, 0)); strut(m, c - t * .19, c + t * .19, .035, .02, ZN, tuple(e))
    a, b = P0 + e * .10 + Vector((0, 2.96, 0)), H + Vector((.10, -.06, 0)); d = (b - a).normalized(); s = Vector((d.z, 0, -d.x)).normalized() * .19
    for k in (-1, 1): strut(m, a + s * k, b + s * k, .02, .07, ZN)
    if not m.lod: [strut(m, a.lerp(b, u) - s, a.lerp(b, u) + s, .03, .012, ZN) for u in np.linspace(.04, .96, 9)]
    rod(m, e * .225 + Vector((0, Y0, 0)), a.lerp(b, .35), .022, ZN)

# ---- guys and anchors --------------------------------------------------------------------------------------------------
def guys(m):
    for k, (dx, dz) in enumerate(DIR):
        yaw = math.atan2(dx, dz)
        for l, y in enumerate(LEVEL):
            T = Vector((dx * (RC + .13), y - .02, dz * (RC + .13))); zz, yy = HOLE[l]; B = Vector((dx * (9 + zz), yy, dz * (9 + zz))); L = (B - T).length; sag = (.14, .30, .48)[l]; P = lambda t: T.lerp(B, t) - Vector((0, sag * 4 * t * (1 - t), 0)); f = lambda s: P(1 - s / L); n = 4 if m.lod else 9
            rope(m, [P(i / n) for i in range(n + 1)], .013 if not m.lod else .017, WIRE)
            if m.lod: rod(m, f(1.1), f(3.3), .05, YEL_S); rod(m, f(1.8), f(2.5), .056, BLK_S)
            else:
                for i in range(5): rod(m, f(1.15 + i * .44), f(1.15 + (i + 1) * .44), .045, BLK_S if i % 2 else YEL_S, 7)         # sleeve that drivers can see
                rod(m, f(1.09), f(1.15), .014, YEL_S, 7, .045); rod(m, f(3.35), f(3.41), .045, YEL_S, 7, .014)
                for t in (.07, .36, .66)[:2 + (l > 0)]: d = P(t + .01) - P(t); m.lathe([(.0, -.105), (.036, -.092), (.057, -.055), (.063, .0), (.057, .055), (.036, .092), (.0, .105)], PORW, P(t), along(d), seg=11)
                d = (f(.2) - f(.9)).normalized(); u = d.cross(Vector((0, 1, 0))).normalized() * .035; [rod(m, f(.92) + u * s, f(.22) + u * s, .012, GALV, 3) for s in (-1, 1)]; [m.box(.10, .05, .05, GALV, f(s), along(d), b=0) for s in (.22, .92)]   # turnbuckle
            if l == 2: # marker ball
                q = P(.40); [m.lathe([(.23 * math.cos(a), .23 * math.sin(a)) for a in np.linspace(-math.pi / 2 * (1 if c is RED_S else 0), math.pi / 2 * (0 if c is RED_S else 1), 8 if not m.lod else 3)], c, q, seg=30 if not m.lod else 14) for c in (RED_S, WHT_S)]
        with m.at((dx * 9, 0, dz * 9), (0, yaw, 0)):
            bx(m, 1.30, .98, 1.40, CO, (0, .23, .06), b=.05); m.plate([(-.20, .68), (.36, .68), (.26, 1.13), (.06, 1.10), (-.36, .97), (-.36, .82)], .035, ZN, (0, 0, 0), (0, -math.pi / 2, 0), b=0); bx(m, .30, .03, .80, ZN, (0, .735, .06), b=0); bolts(m, (-.10, .76, -.26), (-.10, .76, .38), 2, .026); bolts(m, (.10, .76, -.26), (.10, .76, .38), 2, .026)
            for p, a, w in (((0, .45, .765), 0, 1.16), ((0, .45, -.645), math.pi, 1.16), ((.655, .45, .06), math.pi / 2, 1.26), ((-.655, .45, .06), -math.pi / 2, 1.26)):
                with m.at(p, (0, a, 0)): hazard(m, w, .30, 5)
            if not m.lod: [m.tor(.045, .012, GALV, (0, yy, zz), (0, 0, 0), seg=8, seg2=3, axis='z') for zz, yy in HOLE]

# ---- hut ------------------------------------------------------------------------------------------------------------------
def hut(m, R):
    w, d, h = 2.7, 2.3, 2.42
    with m.at((HUT[0], 0, HUT[1])):
        bx(m, w + .5, .46, d + .5, COD, (0, .01, 0), b=.04); m.box(w - .3, h - .1, d - .3, GAP, (0, .24 + h / 2, 0), b=0); bx(m, 1.25, .13, .5, CO, (.45, .065, d / 2 + .47), b=.02)
        for f in range(4):
            W, D = (w, d / 2) if f % 2 == 0 else (d, w / 2)
            with m.at((0, .24, 0), (0, f * math.pi / 2, 0)), m.at((0, 0, D)):
                o = [(0, 0, .92, 2.0)] if f == 0 else []; wall(m, W, h, SHED, [(q[0], q[1], q[2], q[3]) for q in o], t=.10, reveal=TRIM, cell=9, foot=False, back=False)
                for i in range(int(W / .45) + 1 if not m.lod else 2):
                    x = -W / 2 + .02 + i * (W - .04) / (int(W / .45) if not m.lod else 1)
                    if o and o[0][0] - .06 < x < o[0][2] + .06: continue
                    bx(m, .05, h, .035, SHED, (x, h / 2, .015), b=0)
                bx(m, W + .07, .46, .03, RED, (0, h - .25, .035), b=0); [bx(m, b - a, .10, .035, TRIM, ((a + b) / 2, .06, .025), b=0) for a, b in (((-W / 2, W / 2),) if not o else ((-W / 2, 0), (.92, W / 2)))]
                if f == 0:
                    door(m, .46, 0, .92, 2.0, leaf=pm(0x4f8f88, 1.7), frame=ZN, depth=.05); label(m, 'RADIO', 1.55, (0, h - .25, .053), (0, 0, 0), WHT_S, STENCIL, track=.10); louvre(m, .62, .46, (-.72, .55, .03), mt=FEN); danger(m, .66, (-.72, 1.42, .045), sub=False); bulkhead(m, (1.12, 1.62, .03)) ; conduit(m, [(1.12, 1.50, .035), (1.12, .1, .035)], .012)
                if f == 1: bx(m, .46, .66, .20, FEN, (.55, 1.25, .11), b=.015); conduit(m, [(.45, .92, .06), (.45, -.2, .06)], .022); conduit(m, [(.62, .92, .06), (.62, -.2, .06)], .022); tri_plate(m, .24, (.55, 1.30, .22)); louvre(m, .7, .4, (-.45, 1.45, .03), mt=FEN)
                if f == 2: acunit(m, (-.45, .85, .32)); conduit(m, [(.9, -.2, .04), (.9, 1.95, .04)], .02)
                if f == 3: bx(m, 2.02, .58, .022, WHT_S, (0, 1.49, .042), b=.004); label(m, 'RADIO', 1.72, (0, 1.49, .055), (0, 0, 0), RED_S, STENCIL, track=.10)
        y = .24 + h; bx(m, w + .42, .10, d + .42, ZN, (0, y + .05, 0), (.02, 0, 0), b=.02)
        bx(m, .50, .42, .52, ZN, (1.0, y + .28, .55), b=.03); m.lathe([(.12, y + .08), (.12, y + .34), (.20, y + .36), (.20, y + .39), (.0, y + .47)], ZN, (-.85, 0, -.55), seg=10); m.lathe([(.035, 0), (.030, 1.5), (.008, 1.55), (.005, 2.6)], ALU, (-1.1, y + .08, .85), seg=6)
        if not m.lod: # gas bottles behind the door side
            for i in range(2): m.lathe([(.0, .24), (.115, .24), (.125, .28), (.125, 1.18), (.09, 1.27), (.035, 1.30), (.035, 1.40), (.0, 1.40)], mat(0x3f6a72 if i else 0x9a4a28, .45, .2, 0, .9), (-w / 2 - .16, 0, -.45 + i * .30 - .35), seg=18)
            strut(m, (-w / 2 - .29, .95, -1.0), (-w / 2 - .29, .95, -.32), .03, .01, GALV, (1, 0, 0))
def make(lod, only=None):
    m = Model('mast', None, lod); R = random.Random(5); shaft(m); climb(m); aerials(m); coax(m); guys(m); hut(m, R)
    # collision: foot, thin shaft, hut, three anchors. The guys never collide
    colbox(m, 1.55, .74, 1.55, (0, .37, 0)); colbox(m, .5, 26, .5, (0, 13, 0)); colbox(m, 2.84, 2.9, 2.44, (HUT[0], 1.45, HUT[1])); [colbox(m, 1.30, .95, 1.40, (dx * 9, .475, dz * 9), (0, math.atan2(dx, dz), 0)) for dx, dz in DIR]
    return straight(m.build(rays=24))
