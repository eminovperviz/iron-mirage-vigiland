"""Petrol station: canopy on four columns around the origin, streamline diner behind it (centre z = -14, front towards +z), roadside pylon at (15, 0, 9).
Pumps are separate (models/pump.py), they stand on the islands at x = +-3.6."""
from build_parts import *
VIEWS = [((-15, 3.2, 22), (1, 3.9, -4), 56), ((-3.5, 1.7, 3.0), (-1.5, 2.4, -11), 66), ((8.5, 1.7, 9.5), (-1, 3.2, -3), 60), ((4.2, 1.7, -4.4), (.4, 1.9, -12), 58), ((-17, 5.5, -26), (-1, 2.4, -14), 50), ((9, 3, 20), (15, 7.5, 9), 50)]
CREAM = pm(0xf4ead2, 2.6); RED = pm(0xc8432c, 2.6); CO = tex('concrete', 0xf6f0e4, 2.3); COD = tex('concrete', 0xc4bdae, 2.3); ROOF = tex('asphalt', 0xc8bfb2, 4); PLA = tex('plaster', 0xfff2dc, 6.5); INW = tex('plaster', 0xe6c890, 5)
CHR = mat(0xcfd2d4, .18, 1, 0, .6); NEON = mat(0xff5a3a, .3, 0, 5, 0); NEONB = mat(0x5ad8ff, .3, 0, 4, 0); SEAT = mat(0x9a2c1c, .35, 0, 0, .3); TBL = mat(0xe2d9c4, .3, 0, 0, .3); BULB = mat(0xffd890, .3, 0, 6, 0); CREAMT = mat(0xe8dcc0, .5, .05)

def rrect(w, d, r, n=6, step=2.0, xs=()):
    """Rounded rectangle, counter-clockwise seen from above starting at the middle of +z: [(x, z, nx, nz)]. xs = extra x cuts along the front."""
    P = []; q = math.pi / 2; X, Z = w / 2 - r, d / 2 - r
    def line(a, b, nn, cuts=()):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); T = sorted({0., *[i / max(1, round(L / step)) for i in range(max(1, round(L / step)))], *cuts}); T = [t for i, t in enumerate(T) if t < .999 and (t in cuts or t == 0 or all(abs(t - c) * L > .5 for c in cuts))]
        P.extend((lerp(a[0], b[0], t), lerp(a[1], b[1], t), *nn) for t in T)
    def arc(cx, cz, a0): P.extend((cx + math.sin(a0 + q * i / n) * r, cz + math.cos(a0 + q * i / n) * r, math.sin(a0 + q * i / n), math.cos(a0 + q * i / n)) for i in range(n))
    line((-X, d / 2), (X, d / 2), (0, 1), [(x + X) / (2 * X) for x in xs]); arc(X, Z, 0); line((w / 2, Z), (w / 2, -Z), (1, 0)); arc(X, -Z, q); line((X, -d / 2), (-X, -d / 2), (0, -1)); arc(-X, -Z, 2 * q); line((-w / 2, -Z), (-w / 2, Z), (-1, 0)); arc(-X, Z, 3 * q); return P
def band(m, path, prof, mt, sel=None, closed=True):
    """Sweeps prof [(out, y)] (upwards) round a path; sel(i) picks path segments."""
    bm = bmesh.new(); V = [[bm.verts.new((x + nx * o, y, z + nz * o)) for o, y in prof] for x, z, nx, nz in path]; n = len(path)
    for i in range(n if closed else n - 1):
        if sel and not sel(i): continue
        A, B = V[i], V[(i + 1) % n]
        for j in range(len(prof) - 1): bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); m.add(bm, mt)
def lid(m, path, y, mt, up=True, inset=0.):
    bm = bmesh.new(); V = [bm.verts.new((x - nx * inset, y, z - nz * inset)) for x, z, nx, nz in path]; f = bm.faces.new(V); f.normal_update()
    if (f.normal.y > 0) != up: f.normal_flip()
    m.add(bm, mt)

def canopy(m):
    p = rrect(16, 9, .7, 3 if m.lod else 6, 2.7)
    band(m, p, [(-.25, 4.93), (-.02, 4.93), (0, 4.95), (0, 5.08)], CREAM); band(m, p, [(0, 5.08), (.05, 5.09), (.06, 5.12), (.06, 5.32), (.05, 5.35), (0, 5.36)], RED); band(m, p, [(0, 5.36), (0, 5.66), (.05, 5.68), (.05, 5.74), (-.12, 5.74), (-.14, 5.52)], CREAM); band(m, p, [(.0, 5.385), (.03, 5.39), (.03, 5.415), (0, 5.42)], CHR); band(m, p, [(.07, 5.20), (.09, 5.205), (.09, 5.235), (.07, 5.24)], NEON)
    sheet(m, lambda u, v: ((u - .5) * 15.5, 4.94, (v - .5) * 8.5), 4 if m.lod else 12, 2 if m.lod else 6, pm(0xe8e2d2, 3)); lid(m, p, 5.56, ROOF, True, .12)
    if not m.lod: # soffit joints
        for i in range(-7, 8): m.box(.02, .012, 8.4, mat(0x6f6a5e, .8), (i, 4.935, 0), b=0)
    for x in (-5, 0, 5):
        for z in (-2, 2):
            on = (x, z) != (0, -2); bx(m, 1.75, .07, .62, CREAMT, (x, 4.91, z), b=.02); m.box(1.6, .02, .48, mat(0xfff0cf, .3, 0, 5 if on else .0, 0), (x, 4.868, z), b=0)
            if not m.lod: [m.box(.012, .03, .5, CREAMT, (x + q, 4.862, z), b=0) for q in (-.4, 0, .4)]
    for x in (-5.5, 5.5):
        for z in (-2.4, 2.4):
            bx(m, .34, 5, .34, CREAM, (x, 2.5, z), b=.035, seg=2); bx(m, .54, .62, .54, CO, (x, .30, z), b=.05, seg=2); bx(m, .36, .5, .36, RED, (x, 1.25, z), b=.03); bx(m, .7, .1, .7, CREAM, (x, 4.88, z), b=.03); m.plate([(.17, 4.9), (.75, 4.9), (.17, 4.35)], .05, CREAM, (x, 0, z), b=.008); m.plate([(-.17, 4.9), (-.75, 4.9), (-.17, 4.35)], .05, CREAM, (x, 0, z), b=.008)
            if not m.lod: boltrow(m, (x - .2, .64, z + .2), (x + .2, .64, z + .2), 2, .02, GALV, 'y'); sign(m, 'pumpside', .24, .77, (x, 2.3, z + .172), box=.004, lip=0, back=False); sign(m, 'pumpside', .24, .77, (x, 2.3, z - .172), (0, math.pi, 0), box=.004, lip=0, back=False)
    m.tube([(-5.28, 4.9, -2.5), (-5.28, .3, -2.5), (-5.28, .15, -2.6)], .04, GALV, seg=8, straight=True)
    for e in (1, -1):
        with m.at((0, 0, e * 4.42), (0, 0 if e > 0 else math.pi, 0)):
            sign(m, 'odlar', 6.6, 1.886, (0, 6.72, .06), box=.22, lip=.07, E=.5, frame=mat(0x6a2015, .5, .3))
            for x in (-2.6, 0, 2.6): bx(m, .08, .3, .1, STEEL, (x, 5.70, -.06)); bar(m, (x, 7.4, -.2), (x, 5.75, -1.2), .05, .05, STEEL)
            if e > 0 and not m.lod: boltrow(m, (-3.25, 7.70, .0), (3.25, 7.70, .0), 23, .045, BULB, 'y')
    for x in (-3.6, 3.6): # islands
        bx(m, 4.4, .22, 2.7, CO, (x, .11, .15), b=.05, seg=2)
        for s in (-1, 1): sign(m, 'stripes', 1.2, .12, (x + s * 1.45, .11, 1.503), box=.004, lip=0, back=False); sign(m, 'stripes', 1.2, .12, (x + s * 1.45, .11, -1.203), (0, math.pi, 0), box=.004, lip=0, back=False)

        with m.at((x + 1.45 * math.copysign(1, x), .22, .15), (0, math.copysign(.0, x), 0)): # oil can rack, water can, bin
            [m.tube([(sx, 0, sz), (sx, 1.25, sz)], .015, CHR, seg=5) for sx in (-.26, .26) for sz in (-.18, .18)]
            for y in (.2, .55, .9):
                bx(m, .56, .02, .4, CREAMT, (0, y, 0)); [m.cyl(.055, .22, mat(c, .35, .4), (dx, y + .12, dz), seg=8, b=0) for dx, c in ((-.18, 0xb03a22), (-.03, 0xd9a32a), (.13, 0x2f5a6a)) for dz in (-.08, .08)] if not m.lod else None
            sign(m, 'dayanacaq', .56, .2, (0, 1.32, .02), box=.02, lip=.015)
        m.lathe([(.001, .02), (.13, .02), (.15, .5), (.16, .52), (.14, .5), (.12, .1)], GALV, (x - 1.75 * math.copysign(1, x), .22, .15), seg=12)

def diner(m, R):
    W, D = 18., 8.; dx0, dx1 = .12, 1.68; xs = [dx0, dx1]; p = rrect(W, D, 1.15, 3 if m.lod else 7, 1.95, xs); n = len(p); mid = lambda i: ((p[i][0] + p[(i + 1) % n][0]) / 2, (p[i][1] + p[(i + 1) % n][1]) / 2)
    isdoor = lambda i: p[i][3] == 1 and dx0 - .01 <= mid(i)[0] <= dx1 + .01; glass = lambda i: not isdoor(i) and mid(i)[1] > -.2; wallsel = lambda i: not isdoor(i); solid = lambda i: not isdoor(i) and not glass(i)
    band(m, rrect(18.7, 8.7, 1.4, 3 if m.lod else 6, 2.2), [(-.3, 0), (0, 0), (0, .14), (-.04, .18), (-.9, .18)], CO); bx(m, 18.2, .16, 2.0, CO, (0, .08, 4.9), b=.05, seg=2)
    TILE = mat(0xb23c26, .3, 0, 0, .8); lo = [(0, .18), (0, .42)]
    band(m, p, lo, COD, wallsel); band(m, p, [(.02, .42), (.02, .80)], RED, wallsel); band(m, p, [(.02, .80), (.05, .81), (.05, .86), (.02, .87), (.02, .93), (.05, .94), (.05, .99), (.02, 1.0)], CHR, wallsel); band(m, p, [(.02, 1.0), (.02, 1.42), (.0, 1.44)], CREAM, wallsel); band(m, p, [(0, 1.44), (.09, 1.45), (.10, 1.49), (-.12, 1.52)], CHR, glass)
    band(m, p, [(0, 1.44), (0, 3.10)], PLA, solid); band(m, p, [(-.10, 3.08), (.04, 3.09), (.04, 3.15), (0, 3.16)], CHR, glass); band(m, p, [(0, 3.10), (0, 4.05)], PLA)
    inn = [(-q, y) for q, y in ((.18, 4.0), (.18, 3.08))]; band(m, p, inn, INW); band(m, p, [(-.18, 1.52), (-.18, .3)], INW, wallsel); band(m, p, [(-.18, 3.10), (-.18, 1.50)], INW, solid)
    band(m, p, [(-.05, 1.50), (-.05, 3.10)], PANE, glass)
    band(m, p, [(.0, 4.0), (.16, 4.03), (.20, 4.08), (.20, 4.16)], CREAM); band(m, p, [(.20, 4.16), (.22, 4.17), (.22, 4.42), (.20, 4.43)], RED); band(m, p, [(.20, 4.43), (.20, 4.52), (.12, 4.58), (-.12, 4.58), (-.14, 4.34)], CREAM); [band(m, p, [(.21, y), (.24, y + .005), (.24, y + .03), (.21, y + .035)], CHR) for y in (4.15, 4.41)]; band(m, p, [(.23, 4.27), (.25, 4.275), (.25, 4.305), (.23, 4.31)], NEON)
    lid(m, p, 4.36, ROOF, True, .13); lid(m, p, 3.62, mat(0xc8bfa8, .8), False, .15)
    for i in range(n): # chrome mullions
        a = p[i]
        if (glass(i) or glass(i - 1)) and (a[3] in (1, 0) and abs(a[2]) in (0, 1) and (a[3] == 1 or abs(a[2]) == 1)): bx(m, .07, 1.62, .14, CHR, (a[0] - a[2] * .04, 2.29, a[1] - a[3] * .04), (0, math.atan2(a[2], a[3]), 0), b=.008)
    # door
    with m.at((.9, 0, 4.0)):
        for s in (-1, 1):
            bx(m, .10, 2.85, .3, CHR, (s * .78, 1.60, -.08), b=.012)
            with m.at((s * .72, .2, -.02), (0, s * (.0 if s > 0 else .5), 0)): c = -s * .34; bx(m, .66, .5, .05, RED, (c, .27, 0)); [bx(m, .06, 2.4, .055, CHR, (c + q * .31, 1.21, 0), b=.008) for q in (-1, 1)]; bx(m, .66, .07, .055, CHR, (c, 2.38, 0), b=.008); bx(m, .60, .05, .06, CHR, (c, .54, 0)); quad(m, [(c - .29, .55, 0), (c + .29, .55, 0), (c + .29, 2.35, 0), (c - .29, 2.35, 0)], PANE); m.tube([(-s * .58, .9, .03), (-s * .58, .9, .09), (-s * .58, 1.5, .09), (-s * .58, 1.5, .03)], .016, CHR, seg=6, straight=True)
        bx(m, 1.5, .10, .3, CHR, (0, 2.68, -.08)); bx(m, 1.5, .38, .2, RED, (0, 2.91, -.09)); sign(m, 'aciq', .75, .45, (-1.35, 2.2, -.14), box=.03, lip=.015, E=2.2); bx(m, 1.9, .10, .9, CO, (0, .21, .30), b=.03, seg=2)
        bx(m, 1.3, .015, .7, mat(0x3a2f26, .95), (0, .27, .35), b=0)
    # inside
    if not m.lod:
        for i in range(17):
            for j in range(8):
                x, z = -8.5 + i * 1.0, -3.6 + j * .93
                if not (abs(x + .5) > 7.6 and z > 2.6): quad(m, [(x, .285, z + .93), (x + 1, .285, z + .93), (x + 1, .285, z), (x, .285, z)], mat(0xd9cfb8 if (i + j) % 2 else 0x7c2a1c, .3, 0, 0, .5))
    else: quad(m, [(-7.8, .285, 3.8), (7.8, .285, 3.8), (8.6, .285, -3.8), (-8.6, .285, -3.8)], mat(0xa98472, .4))
    bx(m, 17.4, 3.4, .1, INW, (0, 1.95, -2.35), b=0); bx(m, 10.5, .95, .55, RED, (-1.5, .76, -.55), b=.03); bx(m, 10.7, .06, .75, TBL, (-1.5, 1.26, -.5), b=.02); bx(m, 10.6, .05, .04, CHR, (-1.5, 1.19, -.11)); bx(m, 10.6, .12, .06, CHR, (-1.5, .36, -.26))
    if not m.lod:
        for i in range(9): x = -6.2 + i * 1.18; m.lathe([(.001, .29), (.2, .29), (.2, .31), (.03, .34), (.03, .92), (.17, .94), (.18, .97)], CHR, (x, 0, .32), seg=10); m.lathe([(.18, .97), (.19, 1.0), (.17, 1.05), (.001, 1.06)], SEAT, (x, 0, .32), seg=12)
        for s, x0 in ((-1, -7.5), (-1, -5.4), (-1, -3.3), (1, 3.2), (1, 5.3), (1, 7.4)): # booths at the window
            for q in (-1, 1): bx(m, .5, .28, 1.5, SEAT, (x0 + q * .62, .58, 2.85), b=.05, seg=2); bx(m, .14, .9, 1.5, SEAT, (x0 + q * .92, .95, 2.85), b=.05, seg=2); bx(m, .55, .3, 1.45, DARK, (x0 + q * .65, .42, 2.85))
            bx(m, .72, .05, 1.35, TBL, (x0, 1.02, 2.85), b=.015); m.cyl(.04, .72, CHR, (x0, .65, 2.85), seg=8); m.cyl(.035, .16, mat(0xb03a22, .4), (x0 + .1, 1.12, 3.2), seg=8); m.cyl(.035, .13, mat(0xf0ead8, .3), (x0 - .06, 1.11, 3.2), seg=8); m.tube([(x0, 3.6, 2.75), (x0, 2.75, 2.75)], .008, DARK, seg=4); m.lathe([(.22, 2.52), (.20, 2.60), (.06, 2.74), (.001, 2.75)], SEAT, (x0, 0, 2.75), seg=14); m.lathe([(.20, 2.54), (.001, 2.62)][::-1], BULB, (x0, 0, 2.75), seg=14)
        # back bar: shelves, menu, the doner spit, coffee machine, fridge
        for y in (1.7, 2.1): bx(m, 5.0, .03, .28, TBL, (-4.0, y, -2.15)); [m.cyl(.045, R.uniform(.18, .3), mat(R.choice((0x5b7a4a, 0xb0502a, 0xd8c890, 0x3f6a72, 0x8a3020)), .2, .1), (-6.3 + i * .21 + (y > 2) * .06, y + .14, -2.15), seg=7, b=0) for i in range(22)]
        sign(m, 'menyu', 2.4, 1.2, (1.0, 2.55, -2.27), box=.03, lip=.04, back=False, E=1.4); sign(m, 'cay', 2.4, 1.2, (-7.3, 2.6, -2.27), box=.03, lip=.03, back=False); bx(m, 10.4, .9, .5, mat(0xa9acab, .3, .8), (-1.5, .74, -2.05))
        with m.at((2.4, 1.2, -1.95)): bx(m, .7, .05, .5, CHR); bx(m, .7, .9, .06, CHR, (0, .45, -.22)); m.box(.5, .75, .03, mat(0xff5a1a, .5, 0, 4, 0), (0, .45, -.18), b=0); m.lathe([(.001, .08), (.12, .1), (.2, .55), (.17, .74), (.001, .78)], mat(0x8a4a22, .7), (0, 0, .02), seg=14); m.tube([(0, 0, .02), (0, 1.0, .02)], .012, CHR, seg=5)
        bx(m, .7, .5, .45, CHR, (.6, 1.45, -1.95), b=.04); bx(m, .6, .06, .4, SEAT, (.6, 1.72, -1.95)); bx(m, .9, 2.0, .7, CREAMT, (5.0, 1.28, -1.9), b=.05, seg=2); m.box(.74, 1.6, .02, mat(0xcfeaff, .3, 0, 1.6, 0), (5.0, 1.35, -1.54), b=0); [m.box(.72, .02, .04, CHR, (5.0, .8 + i * .35, -1.52), b=0) for i in range(5)]; [m.cyl(.035, .2, mat(R.choice((0x5b7a4a, 0xb0502a, 0xd8c890)), .2), (4.7 + (i % 7) * .1, .92 + (i // 7) * .35, -1.5), seg=6, b=0) for i in range(28)]
        bx(m, .9, 1.6, .7, mat(0x2f6a78, .35, .2), (7.0, 1.1, -1.9), b=.06, seg=2); sign(m, 'disko', .7, .35, (7.0, 1.55, -1.54), box=.01, lip=.02, back=False, E=1.5); m.box(.5, .4, .02, mat(0xffc04a, .3, 0, 2, 0), (7.0, 1.05, -1.54), b=0)
        for x in (-6, -2, 2, 6): bx(m, 1.3, .06, .3, CREAMT, (x, 3.58, -.8)); m.box(1.2, .02, .2, mat(0xfff0d0, .3, 0, 4.5 if x != 2 else .3, 0), (x, 3.54, -.8), b=0)
    else: # light build: what shows through the glass
        for x0 in (-7.5, -5.4, -3.3, 3.2, 5.3, 7.4): [m.box(.16, 1.0, 1.5, SEAT, (x0 + q * .9, .85, 2.85), b=0) for q in (-1, 1)]; m.box(.72, .05, 1.35, TBL, (x0, 1.02, 2.85), b=0); m.box(.4, .16, .4, SEAT, (x0, 2.62, 2.75), b=0)
        [m.box(.34, .10, .34, SEAT, (-6.2 + i * 1.18, 1.0, .32), b=0) for i in range(9)]; [m.box(1.3, .05, .2, mat(0xfff0d0, .3, 0, 4.5, 0), (x, 3.55, -.8), b=0) for x in (-6, -2, 6)]; m.box(5, .3, .2, mat(0x9a6a48, .5), (-4, 1.86, -2.15), b=0); m.box(.9, 2.0, .7, CREAMT, (5, 1.28, -1.9), b=0); m.box(.9, 1.6, .7, mat(0x2f6a78, .35, .2), (7, 1.1, -1.9), b=0); sign(m, 'menyu', 2.4, 1.2, (1.0, 2.55, -2.27), box=.01, lip=0, back=False, E=1.4)
    # striped awnings either side of the door
    for x0, x1 in ((-8.45, -.35), (2.15, 8.45)):
        k = max(1, round((x1 - x0) / .62)); w = (x1 - x0) / k; torn = 4 if x0 < 0 else 7
        for i in range(k):
            c = mat(0xb8432e if i % 2 == 0 else 0xe9dec6, .85, 0, 0, 1.1); a, b = x0 + i * w, x0 + (i + 1) * w; sag = lambda u, v: .03 * math.sin(math.pi * v); L = .55 if i == torn and not m.lod else 1.
            f = lambda u, v: (lerp(a, b, u), lerp(3.32, 3.98, v) - sag(u, v) + (0 if L == 1 else -.10 * (1 - v) * math.sin(u * 9)), lerp(5.55 if L == 1 else 4.95, 4.02, v)); sheet(m, f, 1 if L == 1 else 4, 2 if m.lod else 4, c, but(c, c=0x7a3022 if i % 2 == 0 else 0x9a927e), .012)
            if L == 1: # scalloped valance
                nn = 2 if m.lod else 6; g = lambda u, v: (lerp(a, b, u), lerp(3.10 - .07 * math.sin(math.pi * u), 3.325, v), 5.56); sheet(m, g, nn, 1, c, but(c, c=0x7a3022 if i % 2 == 0 else 0x9a927e), .008)
        for x in (x0 + .05, (x0 + x1) / 2, x1 - .05): m.tube([(x, 3.24, 4.02), (x, 3.29, 5.52), (x, 3.94, 4.02)], .018, GALV, seg=5, straight=True); [m.box(.09, .12, .02, GALV, (x, y, 4.02), b=0) for y in (3.24, 3.94)]
        m.tube([(x0, 3.30, 5.52), (x1, 3.30, 5.52)], .02, GALV, seg=5)
    # roof: the big sign, plant
    with m.at((-4, 6.2, 2.4)):
        sign(m, 'doner', 7.0, 3.2, (0, .05, .05), box=.26, lip=.10, E=.55, frame=mat(0x6a2015, .5, .3))
        if not m.lod: boltrow(m, (-3.4, 1.745, .0), (3.4, 1.745, .0), 18, .045, BULB, 'y'); [boltrow(m, (s * 3.605, -1.45, 0), (s * 3.605, 1.5, 0), 9, .045, BULB, 'x') for s in (-1, 1)]
        for x in (-3, -1, 1, 3): bar(m, (x, -1.85, -.18), (x, 1.5, -.18), .08, .08, STEEL); bar(m, (x, 1.1, -.2), (x, -1.8, -2.0), .06, .06, STEEL); m.box(.3, .1, .3, COD, (x, -1.80, -2.0), b=0)
        for y in (-1, .1, 1.2): bar(m, (-3.4, y, -.15), (3.4, y, -.15), .06, .06, STEEL)
    with m.at((5.5, 4.36, -1)): bx(m, 1.8, 1.1, 1.8, mat(0xa9aa9f, .5, .35), (0, .68, 0), b=.03, seg=2); m.lathe([(.62, 1.23), (.64, 1.34), (.58, 1.34), (.56, 1.25), (.001, 1.25)], DARK, seg=20); [louvre(m, 1.4, .7, (math.sin(a) * .905, .66, math.cos(a) * .905), (0, a, 0), GALV, 6) for a in ((0, -math.pi / 2, math.pi) if not m.lod else (0,))]; [m.box(1.2, .008, .02, GALV, (0, 1.345, 0), (0, i * math.pi / 4, 0), b=0) for i in range(4)] if not m.lod else None; bx(m, 1.7, .14, .2, DIRTY, (0, .07, .6), b=0); bx(m, 1.7, .14, .2, DIRTY, (0, .07, -.6), b=0); m.tube([(-.85, .5, .3), (-1.7, .5, .3), (-1.7, 0, .3)], .16, GALV, seg=8, straight=True)
    vent(m, (3, 4.36, -2), .28, 1.2); vent(m, (1.6, 4.36, -2.6), .14, .7); vent(m, (-6.8, 4.36, -1.2), .12, .5); bx(m, 1., .3, 1., mat(0x7d8379, .6, .2), (-1.2, 4.5, -2.2), b=.03)
    m.cyl(.55, 1.6, mat(0x8a8f8a, .5, .5), (-6.0, 5.3, -2.4), axis='x', seg=18); [bx(m, .1, .6, .9, DARK, (-6 + s * .5, 4.66, -2.4)) for s in (-1, 1)]
    # back and sides
    with m.at((0, 0, -4), (0, math.pi, 0)):
        with m.at((0, 0, .18)): door(m, 3.6, .18, 1.0, 2.2, leaf=DOORS, frame=DARK, panels=1, bar_=True)
        bx(m, 1.4, .16, .8, CO, (3.6, .1, .5), b=.03); barnlamp(m, (3.6, 2.9, .0), reach=.7); acunit(m, (-1, 2.6, .42)); acunit(m, (.8, 2.6, .42)); downpipe(m, -7.3, 3.8, 0); downpipe(m, 7.3, 3.8, 0); louvre(m, .9, .6, (5.6, 2.6, .01)); conduit(m, [(1.9, .3, .03), (1.9, 3.9, .03)], .025, box_=(1.9, 1.5, .06)); bx(m, .5, .7, .2, mat(0x6b7a78, .5, .3), (2.3, 1.6, .1))
        for q in ((81, -5.2, 1.9, 2.6, 1.6, (-7.6, 1.5, 7.6, 3.95)), (82, .3, 3.6, 2.4, 1.1, (-7.6, 1.5, 7.6, 3.95)), (83, 7.2, 1.9, 1.5, 1.8, (4.6, 1.5, 7.75, 3.95)), (84, 1.0, 1.7, 1.5, .8, (-7.6, 1.5, 1.8, 3.95)), (85, 5.0, 3.7, 1.7, .8, (-7.6, 3.0, 7.6, 3.95))): spall(m, *q, brick=q[0] != 82)
        for i in range(3): m.lathe([(.001, .02), (.15, .02), (.16, .05), (.16, .95), (.10, 1.10), (.05, 1.12), (.05, 1.25), (.001, 1.25)], mat((0xb0402a, 0x9a9d98, 0xb0402a)[i], .45, .3), (-3.6 + i * .36, .0, .35), seg=12)
        bx(m, 1.9, 1.1, 1.0, pm(0x7fa08a, 2.2), (-6.0, .68, .95), b=.05, seg=2); bx(m, 2.0, .06, 1.1, pm(0x7fa08a, 2.2), (-6.0, 1.27, .90), (.10, 0, 0), b=.02); [bx(m, .06, .9, .06, pm(0x7fa08a, 2.2), (-6 + q, .7, 1.47)) for q in (-.8, 0, .8)]; [m.cyl(.09, .06, RUBBER, (-6 + a, .09, .95 + b), axis='x', seg=10) for a in (-.7, .7) for b in (-.35, .35)]; drum(m, (.2, 0, .45)); 
        for i in range(3): bx(m, .5, .28, .36, mat((0xa83a28, 0x3f6a72, 0xc09a3a)[i], .6), (6.1, .16 + i * .29, .4), (0, .05 * i, 0))

    with m.at((9, 0, -2.0), (0, math.pi / 2, 0)): sign(m, 'cay', 2.6, 1.3, (0.2, 2.35, .03), box=.02, lip=.03, back=False)
    with m.at((-9, 0, -2.0), (0, -math.pi / 2, 0)): sign(m, 'disko', 2.6, 1.3, (-.2, 2.35, .03), box=.02, lip=.03, back=False); acunit(m, (-1.4, 3.2, .42), w=.8, h=.5)
    # ice chest, bench, bins on the walk
    with m.at((-6.6, .16, 4.62)): bx(m, 1.7, .95, .7, pm(0xd8e2e0, 2.2), (0, .5, 0), b=.05, seg=2); [bx(m, .8, .06, .62, GALV, (s * .42, 1.0, .01), (.06, 0, 0)) for s in (-1, 1)]; m.box(1.3, .3, .01, mat(0x2f6a8a, .4), (0, .62, .355), b=0)
    with m.at((4.6, .16, 4.7)): [bx(m, 1.9, .04, .1, WOODG, (0, .45, q)) for q in (-.15, 0, .15)]; [bx(m, 1.9, .09, .035, WOODG, (0, .7 + q, -.24), (-.15, 0, 0)) for q in (0, .14)]; [m.tube([(s * .75, 0, .2), (s * .75, .43, .18), (s * .75, .43, -.2), (s * .75, .9, -.27)], .02, IRON, seg=5, straight=True) for s in (-1, 1)]
    m.lathe([(.001, .02), (.2, .02), (.23, .7), (.25, .72), (.22, .72), (.2, .1)], RED, (2.6, .16, 4.75), seg=14); [m.lathe([(.001, 0), (.16, 0), (.2, .35), (.22, .36), (.19, .36), (.18, .3), (.001, .3)], tex('concrete', 0xd8b898, 2), (x, .16, 4.55), seg=14) for x in (-.3, 2.1)]
    if not m.lod: [m.tube([(x, .45, 4.55), (x + R.uniform(-.2, .2), .8, 4.55 + R.uniform(-.1, .15)), (x + R.uniform(-.35, .35), 1.0 + R.uniform(0, .2), 4.55 + R.uniform(-.2, .25))], [.012, .01, .004], mat(0x6f7a4a, .9), seg=4, per=3) for x in (-.3, 2.1) for _ in range(6)]

def pylon(m):
    with m.at((15, 0, 9), (0, -.5, 0)):
        for s in (-1, 1): m.cyl(.18, 11.2, CREAM, (s * 1.6, 5.6, 0), r1=.14, seg=16); bx(m, .9, .5, .9, CO, (s * 1.6, .22, 0), b=.05, seg=2); m.lathe([(.32, .47), (.32, .50), (.2, .52), (.19, .7)], STEEL, (s * 1.6, 0, 0), seg=14);
        for y in (1.8, 3.4): bar(m, (-1.55, y, 0), (1.55, y, 0), .07, .07, CREAM)
        bar(m, (-1.55, 1.8, 0), (1.55, 3.4, 0), .05, .05, CREAM); bar(m, (1.55, 1.8, .02), (-1.55, 3.4, .02), .05, .05, CREAM)
        FR = mat(0x6a2015, .45, .3)

        for y0, y1, w in ((8.52, 11.88, 6.55), (6.5, 8.1, 4.45)): q = rrect(w, .56, .2, 2 if m.lod else 4, 9); band(m, q, [(-.12, y0), (0, y0 + .05), (0, y1 - .05), (-.12, y1)], FR); lid(m, q, y1, FR, True, .12); lid(m, q, y0, FR, False, .12); [band(m, q, [(.0, y - .03), (.03, y - .02), (.03, y + .02), (.0, y + .03)], CHR) for y in (y0 + .12, y1 - .12)]
        for a in (0, math.pi):
            with m.at(r=(0, a, 0)):
                sign(m, 'motel', 5.9, 2.95, (0, 10.2, .31), box=.05, lip=.04, E=.7, frame=CHR); sign(m, 'dayanacaq', 3.98, 1.4, (0, 7.3, .31), box=.05, lip=.04, E=.6, frame=CHR); sign(m, 'qiymet', 2.6, 1.3, (0, 5.4, .06), box=.1, lip=.05, E=1.2)
                if not m.lod: m.tube([(-2.7, 11.80, .33), (2.7, 11.80, .33)], .02, NEONB, seg=5); m.tube([(-2.7, 8.60, .33), (2.7, 8.60, .33)], .02, NEONB, seg=5)
        # arrow of bulbs over the top
        with m.at((0, 11.95, 0)): m.plate([(-2.6, 0), (-2.3, .55), (2.0, .55), (2.0, .85), (2.95, .28), (2.0, -.02)], .16, YEL, b=.02); [boltrow(m, (-2.1, .28, s * .10), (2.4, .28, s * .10), 14, .05, BULB) for s in (-1, 1)]

def make(lod):
    m = Model('station', None, lod); R = random.Random(3); canopy(m)
    with m.at((0, 0, -14)): diner(m, R)
    pylon(m)
    for x in (-5.5, 5.5): [colbox(m, .4, 5, .4, (x, 2.5, z)) for z in (-2.4, 2.4)]
    colbox(m, 16.1, .85, 9.1, (0, 5.33, 0)); [colbox(m, 6.7, 2.0, .3, (0, 6.7, s * 4.45)) for s in (-1, 1)]
    for x in (-3.6, 3.6): hull(m, [(x + a * w, y, .15 + b * d) for a in (-1, 1) for b in (-1, 1) for w, d, y in ((2.75, 1.90, 0), (2.15, 1.30, .22))]) # kerbs a car can climb
    P = rrect(18.1, 8.1, 1.15, 2, 99); hull(m, [(x, y, z - 14) for x, z, _, _ in P for y in (0, 4.58)]); hull(m, [(a * w, y, z) for a in (-1, 1) for w, y, z in ((9.75, 0, -8.75), (9.3, .18, -9.15), (9.75, 0, -18.7), (9.3, .18, -18.32))]); hull(m, [(.9 + a * w, y, z) for a in (-1, 1) for w, y, z in ((1.5, .1, -8.70), (.95, .28, -9.25), (.95, .28, -10.0), (1.5, .1, -10.0))]); colbox(m, 7.3, 3.5, .5, (-4, 6.2, -11.6)); colbox(m, 1.9, 1.3, 1.9, (5.5, 5., -15)); colbox(m, 1.9, 1.3, 1.1, (6, .65, -18.95)); colbox(m, 1.7, 1.05, .8, (-6.6, .55, -9.35))
    with m.at((15, 0, 9), (0, -.5, 0)): [colbox(m, .4, 11.5, .4, (s * 1.6, 5.7, 0)) for s in (-1, 1)]; [colbox(m, .9, .45, .9, (s * 1.6, .22, 0)) for s in (-1, 1)]; colbox(m, 6.6, 3.4, .6, (0, 10.2, 0)); colbox(m, 4.4, 1.6, .6, (0, 7.3, 0)); colbox(m, 2.7, 1.4, .3, (0, 5.4, 0))
    return m.build(rays=22, reach=1.6)
