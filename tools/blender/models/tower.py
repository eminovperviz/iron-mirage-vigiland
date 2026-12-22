"""Control tower with its annex. Origin on the ground in the middle of the shaft; annex towards -x, front +z. The radar (models/radar.py) stands at (-9, 4.2, -2)."""
from build_parts import *
VIEWS = [((17, 5.5, 26), (-3.5, 9.2, 0), 50), ((-24, 3.0, 17), (-5, 6.5, 0), 52), ((-6, 1.8, 13.5), (-6.5, 2.8, 3), 52), ((8.5, 15.0, 9.5), (0, 17.2, 0), 46), ((13, 2.0, -15), (-1, 8.2, 0), 54), ((-1.5, 1.7, 8.0), (-2.6, 1.9, 3), 50)]
PL = tex('plaster', 0xfff2dc, 7.5); PL2 = tex('plaster', 0xe6e2d0, 7.0); CO = tex('concrete', 0xf6f0e4, 2.3); COD = tex('concrete', 0xc4bdae, 2.3); ROOF = tex('asphalt', 0xc8bfb2, 4); IN = tex('plaster', 0x9fb3a2, 5); TEAL = tex('paintmetal', 0x7fa39c, 2.6); RED = tex('paintmetal', 0xc4553a, 2.6); FRM = mat(0xcfc8b6, .5, .05); FLOOR = mat(0x4a3c30, .7)
O8 = math.pi / 8

def octa(m, prof, mt, p=(0, 0, 0)):
    m.lathe(prof, mt, p, seg=16 if m.lod else 8, a0=O8)
def chair(m, p, a=0., c=mat(0x51402e, .7)):
    if m.lod: return
    with m.at(p, (0, a, 0)):
        bx(m, .44, .06, .42, c, (0, .46, 0), b=.02); bx(m, .42, .42, .04, c, (0, .76, -.20), (-.12, 0, 0), b=.015)
        for x in (-.18, .18):
            for z in (-.17, .17): m.box(.026, .45, .026, DARK, (x, .225, z), b=0)
def desk(m, p, a=0., w=1.4, lamp=True):
    if m.lod: return
    with m.at(p, (0, a, 0)):
        bx(m, w, .05, .65, WOOD, (0, .75, 0)); bx(m, .42, .68, .6, WOOD, (w / 2 - .23, .36, 0)); bx(m, .05, .72, .6, WOOD, (-w / 2 + .05, .36, 0)); bx(m, .3, .02, .22, PAINTW, (-.2, .785, .05), (0, .3, 0), b=0); bx(m, .24, .1, .2, DARK, (.3, .82, -.1), b=.02)
        if lamp and not m.lod: m.tube([(-.5, .78, -.2), (-.5, 1.05, -.24), (-.42, 1.18, -.08)], .010, DARK, seg=5); m.lathe([(.09, -.05), (.04, .03), (.001, .04)], mat(0x3f6a58, .4), (-.42, 1.17, -.06), seg=12)
def cabinet(m, p, a=0., c=mat(0x6d7466, .55, .3), w=.9, h=1.9):
    with m.at(p, (0, a, 0)):
        bx(m, w, h, .42, c, (0, h / 2, 0), b=.015)
        for s in (-1, 1): bx(m, w * .46, h * .94, .02, c, (s * w * .24, h * .5, .215), b=.008); bx(m, .015, .16, .03, GALV, (s * .05, h * .52, .24), b=0)
def tubelamp(m, p, a=0., on=True, l=1.2):
    with m.at(p, (0, a, 0)):
        m.box(l, .05, .16, PAINTW, (0, 0, 0), b=0); [m.box(l * .94, .03, .03, mat(0xeaf4ff, .3, 0, 4.5 if on else 0, 0), (0, -.035, s * .045), b=0) for s in (-1, 1)]

def shaft(m, R):
    bx(m, 7.0, .5, 7.0, COD, (0, .22, 0), b=.08, seg=2)
    for f in range(4): # 0 front, 1 +x, 2 back, 3 -x (annex)
        with m.at((0, 0, 0), (0, f * math.pi / 2, 0)), m.at((0, 0, 3.2)):
            H, W = [], []
            for i in range(4):
                y = 3.4 * i + 1.25
                if f == 2: xs = [(1.55, 1.3)] if i else []
                else: xs = [(1.3, 1.5), (-1.3, 1.5)]
                if f == 3 and i == 0: xs = []
                if f == 0 and i == 0: xs = [(1.3, 1.5)]
                for x, w in xs: W.append((x, y, w, 1.4, i)); H.append((x - w / 2, y, x + w / 2, y + 1.4))
            if f == 0: H.append((-2.15, .47, -.55, 2.85))
            wall(m, 6.4, 14.95, PL, H, t=.32, inner=IN, reveal=CO, cell=1.8, y0=.3)
            for x, y, w, h, i in W:
                bo = (f, i) in ((1, 0), (3, 2)); window(m, x, y, w, h, R, frame=FRM, cols=2 if f != 2 else 1, rows=2, sill=CO, broken=.10 if i < 2 else .16, blind=.45, boards=bo, depth=.15)
                if i: bx(m, w, .62, .05, TEAL, (x, y - .52, .0), b=.02)      # painted spandrel under the sill
            if f == 0:
                door(m, -1.35, .47, 1.6, 2.38, leaf=DOORR, frame=PAINTG, depth=.14, leaves=2, lite=True)
                bx(m, 2.5, .14, 1.35, CO, (-1.35, 3.0, .66), (.03, 0, 0), b=.03, seg=2); bx(m, 2.56, .05, .06, GALV, (-1.35, 2.99, 1.35))
                for x in (-2.45, -.25): m.tube([(x, 3.08, 1.2), (x, 3.95, .02)], .016, GALV, seg=6)
                for i, d in ((0, 1.0), (1, .55)): bx(m, 2.3 - i * .3, .2, d, CO, (-1.35, .12 + i * .2, d / 2 + .2), b=.03, seg=2)
                bulkhead(m, (-.25, 2.6, .02)); conduit(m, [(-.25, 2.72, .02), (-.25, 3.7, .02), (.05, 3.7, .02), (.05, 14.9, .02)], .014, box_=(.05, 5.2, .05))
            if f == 1:
                downpipe(m, -2.0, 14.6, 0, .055); acunit(m, (.0, 4.4, .42)); acunit(m, (.0, 11.2, .42)); louvre(m, .6, .4, (0, 1.6, .01))
                conduit(m, [(.55, .4, .03), (.55, 9.0, .03), (.2, 9.3, .03), (.2, 14.9, .03)], .02, box_=(.55, 1.7, .06)); conduit(m, [(.63, 1.75, .03), (.63, 6.2, .03)], .014)
            if f == 2:
                ladder(m, (-.7, 0, .0), 14.95, w=.5, off=.2, cage=2.6); bx(m, 1.0, .06, 1.0, GALV, (-.7, 14.92, .6))
                bx(m, .9, 1.3, .28, mat(0x6b7a78, .5, .3), (1.55, 1.3, .14), b=.02); [bx(m, .4, 1.2, .02, mat(0x64726f, .5, .3), (1.55 + s * .21, 1.3, .285)) for s in (-1, 1)]; sign(m, 'yangin', .3, .18, (1.55, 1.6, .30), box=.004, lip=0, back=False); conduit(m, [(1.3, 1.95, .1), (1.3, 3.2, .05), (.6, 3.2, .05), (.6, 14.9, .05)], .025); conduit(m, [(1.45, 1.95, .1), (1.45, 3.5, .05), (.7, 3.5, .05), (.7, 14.9, .05)], .018)
            B = lambda i, x0=-2.46, x1=2.46: (x0, 3.4 * i + .14, x1, 3.4 * i + 3.26)
            for q in {0: [(11, 1.5, .62, 2.6, 1.3, (-.5, .47, 2.46, 1.20)), (12, -.1, 5.7, 1.0, 2.0, B(1, -.5, .5)), (13, -1.9, 13.2, 2.2, .9, (-2.46, 12.90, 2.46, 13.46)), (14, 1.7, 14.4, 1.7, 1.2, (-2.46, 13.75, 2.46, 14.9)), (15, 1.5, 9.75, 2.0, .8, (.3, 9.52, 2.46, 10.05))],
                      1: [(21, -1.4, .7, 2.6, 1.6, (-2.46, .47, 2.46, 1.20)), (22, 2.3, 2.9, 2.0, 1.4, (.35, 2.70, 2.46, 3.26)), (23, .1, 8.9, 1.0, 2.2, B(2, -.5, .5)), (24, -1.7, 14.5, 1.9, 1.3, (-2.46, 13.75, 2.46, 14.9))],
                      2: [(31, -1.9, 1.0, 1.7, 2.6, (-2.46, .47, -1.05, 3.26)), (32, -1.9, 8.4, 1.3, 2.4, B(2, -2.46, -1.05)), (33, 1.9, 13.2, 1.8, 1.0, (.8, 12.9, 2.46, 13.46)), (34, .3, 5.0, .9, 1.9, B(1, -.2, .55)), (35, 1.2, .5, 2.2, 1.0, (-.3, .47, 2.46, .64))],
                      3: [(41, -.0, 5.6, 1.0, 1.7, B(1, -.5, .5)), (42, 1.6, 9.8, 2.2, .9, (.3, 9.52, 2.46, 10.05)), (43, -1.8, 14.3, 2.0, 1.4, (-2.46, 13.75, 2.46, 14.9))]}[f]: spall(m, *q, brick=q[0] not in (13, 22, 35, 42))
            if f == 3: acunit(m, (0, 7.75, .42)); downpipe(m, 2.0, 14.6, 0, .055, y0=4.5)
    for x in (-1, 1): # corner piers
        for z in (-1, 1): bx(m, .84, 14.7, .84, CO, (x * 2.88, 7.6, z * 2.88), b=.05, seg=2)
    for i in range(1, 5):
        y = 3.4 * i; [bx(m, 5.0, .26, .16, CO, (math.sin(a) * 3.24, y, math.cos(a) * 3.24), (0, a, 0), b=.03) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
        if i < 4: m.box(5.7, .2, 5.7, FLOOR, (0, y - .1, 0), b=0); bx(m, 1.6, 3.2, 1.6, IN, (-.3, y + 1.7, -.2), b=0); [tubelamp(m, (x, y + 3.05, z), a, R.random() < .4) for x, z, a in ((1.6, 1.2, 0), (-1.8, 1.4, .1))]
    if not m.lod: desk(m, (1.5, 3.4, 1.9), math.pi); chair(m, (1.4, 3.4, 1.2), .3); cabinet(m, (-1.6, 6.8, 1.6), 1.2); desk(m, (1.8, 6.8, -1.2), math.pi / 2); cabinet(m, (1.9, 10.2, .4), -1.57); desk(m, (-1.7, 10.2, 2.0), math.pi)

def deck(m, R):
    y = 15.2
    for t, fl in ((y - .25, True), (y + .25, False)): sheet(m, lambda u, v: ((u - .5) * 8.96, t, (.5 - v) * 8.96 * (-1 if fl else 1)), 3 if m.lod else 8, 3 if m.lod else 8, COD if fl else CO)
    for a in range(4):
        with m.at(r=(0, a * math.pi / 2, 0)):
            bx(m, 9.0 if a % 2 == 0 else 8.42, .5, .3, CO, (0, y, 4.35), b=.04, seg=2)
            for x in (-2.7, 0, 2.7): m.plate([(3.18, y - .27), (4.35, y - .27), (4.35, y - .42), (3.18, y - 1.15)], .30, CO, (x, 0, 0), (0, -math.pi / 2, 0), b=.02)
            if a != 2 and not m.lod: bulkhead(m, (1.35, y - .27, 3.85), (math.pi / 2, 0, 0))
    c = 4.38; railing(m, [(-c, y + .25, c), (c, y + .25, c), (c, y + .25, -c), (-c, y + .25, -c)], 1.05, 1.46, GALV, .024, (.36, .68), True, True)
    # horn loudspeakers, searchlight, gear on the deck
    for x, a in ((3.9, .6), (-3.9, -.6)):
        with m.at((x, y + 1.45, 3.9), (.12, a, 0)): m.lathe([(.05, -.28), (.06, -.10), (.10, .06), (.20, .20), (.23, .22), (.215, .22), (.09, .06), (.001, -.05)], mat(0xa9a898, .5, .3), seg=14, axis='z'); m.tube([(0, 0, -.2), (0, -.35, -.15)], .018, GALV, seg=6)
    with m.at((-3.6, y + .25, -1.2), (0, -2.2, 0)):
        m.tube([(0, 0, 0), (0, .95, 0)], .04, DARK); m.cyl(.16, .02, DARK, (0, .01, 0))
        with m.at((0, 1.15, 0), (-.25, 0, 0)): m.lathe([(.001, -.24), (.15, -.22), (.24, -.05), (.26, .16), (.24, .17), (.22, .12)], mat(0x4c5a58, .5, .3), seg=22, axis='z'); m.lathe([(.23, .12), (.001, .13)][::-1], LAMPC, seg=22, axis='z'); m.tor(.29, .015, DARK, seg=20, seg2=6, r=(math.pi / 2, 0, 0))
    acunit(m, (3.7, y + .33, -2.6), (0, math.pi / 2, 0), bracket=False, pipe=0); bx(m, .5, .4, .4, mat(0x6e7466, .6, .2), (-3.9, y + .45, 1.6)); m.tube([(3.4, y + .28, -2.4), (2.6, y + .3, -2.7), (2.2, y + .5, -2.65)], .03, DARK, seg=6)

def cab(m, R):
    y0, y1, y2 = 15.45, 16.3, 18.72; r0, r1 = 3.72, 4.66; cs, sn = math.cos(O8), math.sin(O8)
    octa(m, [(3.6, y0 + .02), (2., y0 + .02), (.3, y0 + .02)], FLOOR)
    octa(m, [(.3, y2 - .06), (1.2, y2 - .06), (2.6, y2 - .06), (4.6, y2 - .06)], PAINTW)     # ceiling
    m.cyl(.38, 3.3, IN, (0, y0 + 1.6, 0), seg=16, b=0)
    P = lambda a, t, off=0.: (math.sin(a) * (lerp(r0, r1, t) + off), lerp(y1, y2, t), math.cos(a) * (lerp(r0, r1, t) + off))
    MU = mat(0x56625f, .45, .3); BLINDC = mat(0x3f5a34, .7, 0, 0, .4)
    for i in range(8):
        a = i * math.pi / 4; d = i == 4
        with m.at(r=(0, a, 0)):
            z, hw = r0 * cs, r0 * sn
            if d: # door to the deck
                [bx(m, hw - .45, y1 - y0, .14, TEAL, (s * (hw + .45) / 2, (y0 + y1) / 2, z - .07)) for s in (-1, 1)]
                with m.at((0, y0, z)): bx(m, .84, .80, .06, PAINTR, (0, .42, -.08)); [bx(m, .05, .8, .09, MU, (s * .44, .42, -.07)) for s in (-1, 1)]; m.tube([(.3, .7, -.05), (.3, .7, .03), (.2, .7, .03)], .012, GALV, seg=6)
            else: bx(m, 2 * hw - .03, y1 - y0, .14, TEAL, (0, (y0 + y1) / 2, z - .07), b=.02); bx(m, 2 * hw * .8, .04, .02, MU, (0, y0 + .22, z + .005)); boltrow(m, (-hw * .8, y0 + .62, z + .004), (hw * .8, y0 + .62, z + .004), 7, .014)
            bx(m, 2 * hw + .06, .07, .30, CO, (0, y1 - .02, z - .02), b=.02)
            zt, ht = r1 * cs, r1 * sn; G = lambda x, t: (lerp(hw, ht, t) * x, lerp(y1 + .02, y2 - .03, t), lerp(z, zt, t) - .02)
            up = (0, .37, -1)
            bar(m, G(-.98, 0.02), G(.98, .02), .09, .08, MU, up, .012); bar(m, G(-.98, .98), G(.98, .98), .09, .08, MU, up, .012); bar(m, G(0, .02), G(0, .98), .07, .10, MU, (0, 0, 1), .010)
            if not d: bar(m, G(-.98, .30), G(.98, .30), .05, .06, MU, up, .008)
            for k in (0, 1):
                for u, v in ((.03, .29), (.31, .97)):
                    q = [G(k - .97 if k == 0 else .03, u), G(-.03 if k == 0 else .97, u), G(-.03 if k == 0 else .97, v), G(k - .97 if k == 0 else .03, v)]; br = (i, k, u < .1) in ((1, 0, False), (6, 1, False), (7, 0, True))
                    if br: brokenpane(m, q, R)
                    elif not br: bm = bmesh.new(); bm.faces.new([bm.verts.new(w) for w in q]); m.add(bm, PANE)
                if (i * 3 + k * 5) % 7 < 3: # sun blinds rolled down inside
                    l = .75 - .3 * ((i + k) % 3) / 2; I = Vector((0, 0, -.14)); A, B, C, D = (Vector(G(x, t)) + I for x, t in ((k - .94, l), (k - .06, l), (k - .06, .97), (k - .94, .97))); bm = bmesh.new(); bm.faces.new([bm.verts.new(w) for w in (A, B, C, D)]); m.add(bm, BLINDC); bm = bmesh.new(); bm.faces.new([bm.verts.new(w) for w in (D, C, B, A)]); m.add(bm, BLINDC); m.tube([A, B], .018, PAINTW, seg=5)
            if i in (0, 1, 2, 6, 7): # console ring
                bx(m, 2 * hw * .84, .06, .66, WOOD, (0, y0 + .80, z - .52)); bx(m, 2 * hw * .84, .74, .05, mat(0x5d6a62, .6, .1), (0, y0 + .40, z - .30)); bx(m, 2 * hw * .78, .34, .22, mat(0x717d74, .5, .2), (0, y0 + .98, z - .34), (-.35, 0, 0), b=.02)
                if not m.lod:
                    for j in range(4): x = (j - 1.5) * hw * .38; m.cyl(.06, .012, mat((0x5affa0, 0xffb84a, 0x20302a, 0x5affa0)[j], .3, 0, (1.4, 1.2, 0, 1.4)[(j + i) % 4], 0), (x, y0 + 1.028, z - .478), (-.35 + math.pi / 2, 0, 0), seg=10, b=0)
        a2 = a + O8; bar(m, P(a2, -.02), P(a2, 1.02), .13, .13, MU, (math.sin(a2), 0, math.cos(a2)), .015)
    for x, z, a in ((.8, 2.2, math.pi), (-1.7, 1.5, 2.2), (2.1, .6, -1.9)): chair(m, (x, y0 + .02, z), a)
    for k in range(4): a = k * math.pi / 2 + .5; m.cyl(.28, .06, mat(0xfff0d0, .4, 0, 3.6, 0), (math.sin(a) * 2, y2 - .10, math.cos(a) * 2), seg=14); m.lathe([(.28, 0), (.33, .02), (.33, .06)], MU, (math.sin(a) * 2, y2 - .13, math.cos(a) * 2), seg=16)
    # roof: soffit, red fascia with a drip edge, gravel tray, ribbed cone, gear
    octa(m, [(4.55, 18.70), (4.98, 18.74), (4.98, 18.80)], PAINTW); octa(m, [(4.98, 18.78), (5.13, 18.80), (5.13, 18.88), (5.08, 18.90), (5.08, 19.24), (5.15, 19.26), (5.15, 19.36), (4.90, 19.36), (4.88, 19.22)], RED); octa(m, [(4.90, 19.24), (3.9, 19.28), (.001, 19.30)], ROOF); octa(m, [(4.02, 19.26), (4.02, 19.36), (3.95, 19.40), (1.62, 20.08), (1.60, 20.14), (.001, 20.18)], tex('paintmetal', 0xb9b3a2, 3))
    for k in range(8 if m.lod else 24): a = O8 + (k + .5) * TAU / (8 if m.lod else 24); q = cs / math.cos((a - O8 + 1e-6) % (math.pi / 4) - O8); bar(m, (math.sin(a) * 3.96 * q, 19.41, math.cos(a) * 3.96 * q), (math.sin(a) * 1.66 * q, 20.09, math.cos(a) * 1.66 * q), .03, .05, tex('paintmetal', 0xa9a392, 3))
    c = 4.75; [m.tube([(math.sin(a) * c, 19.3, math.cos(a) * c), (math.sin(a) * c, 19.95, math.cos(a) * c)], .02, GALV, seg=5) for a in (O8 + k * math.pi / 4 for k in range(8))]; [m.tube([(math.sin(O8 + k * math.pi / 4) * c, 19.36 + h, math.cos(O8 + k * math.pi / 4) * c) for k in range(8)], .014, GALV, seg=5, straight=True, closed=True) for h in (.3, .58)]
    for a in (.35, -.9):
        with m.at((math.sin(a) * 4.6, 19.75, math.cos(a) * 4.6), (.35, a, 0)): bx(m, .5, .34, .2, DARK, b=.03); bx(m, .42, .27, .02, LAMP, (0, 0, .105)); m.tube([(-.28, 0, -.02), (-.28, -.3, -.12), (.28, -.3, -.12), (.28, 0, -.02)], .015, GALV, seg=5, straight=True)
    # lattice mast with the red beacon
    X = 1.0; T = [(X + .20 * math.cos(k * TAU / 3), .20 * math.sin(k * TAU / 3)) for k in range(3)]; MR, MW = mat(0xb23a22, .5, .2), mat(0xe2dccb, .5, .2); H0, H1 = 19.9, 25.2; n = 6 if m.lod else 12
    for k in range(3):
        for s in range(6): u, v = lerp(H0, H1, s / 6), lerp(H0, H1, (s + 1) / 6); m.tube([(T[k][0], u, T[k][1]), (T[k][0], v, T[k][1])], .022, MR if s % 2 else MW, seg=5)
        A, B = T[k], T[(k + 1) % 3]
        for s in range(n): u, v = lerp(H0, H1, s / n), lerp(H0, H1, (s + 1) / n); m.tube([(A[0], u, A[1]), (B[0], v, B[1])] if s % 2 else [(B[0], u, B[1]), (A[0], v, A[1])], .010, GALV, seg=4, cap=False)
    bx(m, .55, .1, .55, DARK, (X, 20.1, 0)); bx(m, .5, .03, .5, GALV, (X, 25.2, 0)); m.cyl(.05, .3, DARK, (X, 25.35, 0), seg=10); m.sph(.15, mat(0xff2a14, .2, 0, 8, 0), (X, 25.62, 0), s=(1, 1.15, 1), seg=16); m.lathe([(.16, 25.50), (.17, 25.52), (.05, 25.54)], DARK, (X, 0, 0), seg=14)
    for k in range(3): a = k * TAU / 3 + .5; m.tube([(X + .2 * math.cos(a), 24.2, .2 * math.sin(a)), (4.6 * math.cos(a), 19.4, 4.6 * math.sin(a))], .007, DARK, seg=4)
    # whip, yagi, anemometer
    m.tube([(-1.2, 19.9, .7), (-1.2, 21.4, .7), (-1.2, 24.0, .7)], [.05, .035, .012], GALV, seg=7, straight=True); m.cyl(.07, .25, BRASS, (-1.2, 21.4, .7), seg=10)
    with m.at((X, 23.3, 0), (0, .7, 0)): m.tube([(.2, 0, 0), (2.1, 0, 0)], .018, GALV, seg=5); [m.tube([(.45 + i * .3, 0, -.55 + i * .06), (.45 + i * .3, 0, .55 - i * .06)], .009, GALV, seg=4) for i in range(6)]
    with m.at((-2.0, 19.9, -1.3)): m.tube([(0, 0, 0), (0, 1.9, 0)], .025, GALV, seg=6); [(m.tube([(0, 1.9, 0), (.28 * math.cos(q), 1.9, .28 * math.sin(q))], .008, DARK, seg=4), m.sph(.06, DARK, (.28 * math.cos(q), 1.9, .28 * math.sin(q)), seg=8)) for q in (0, 2.1, 4.2)]; m.tube([(-.35, 1.5, 0), (.4, 1.5, 0)], .012, GALV, seg=5); m.plate([(-.62, 1.38), (-.3, 1.46), (-.3, 1.54), (-.62, 1.66)], .01, MR)
    with m.at((-3.0, 19.95, 1.9), (0, -.8, 0)): m.tube([(0, -.5, 0), (0, .5, 0)], .035, GALV, seg=6); m.lathe([(.42, .16), (.30, .06), (.14, .01), (.001, 0)][::-1], PAINTW, (0, .4, .06), (-.3, 0, 0), seg=20, axis='z'); m.lathe([(.42, .16), (.43, .15), (.30, .04), (.001, -.02)], PAINTW, (0, .4, .06), (-.3, 0, 0), seg=20, axis='z'); m.tube([(0, .4, .08), (0, .52, .42)], .012, DARK, seg=5)

def annex(m, R):
    X = -9.0; W, D, H = 11.8, 7.0, 3.98; bx(m, 12.3, .42, 7.3, COD, (X, .17, 0), b=.06, seg=2)
    wins = [(-4.2, 1.7), (-1.5, 1.7), (1.2, 1.7)]
    with m.at((X, 0, 3.5)):
        wall(m, W, H, PL2, [(x - w / 2, 1.4, x + w / 2, 2.75) for x, w in wins] + [(3.7, .4, 5.1, 2.9)], t=.3, inner=IN, reveal=CO, y0=.3)
        for i, (x, w) in enumerate(wins): window(m, x, 1.4, w, 1.35, R, frame=FRM, cols=3, rows=2, sill=CO, broken=.10, blind=.7 if i != 1 else 0, depth=.14)
        door(m, 4.4, .4, 1.4, 2.5, leaf=DOORG, frame=PAINTW, leaves=2, lite=True, panels=2)
        bx(m, 2.6, .16, 1.5, CO, (4.4, 3.12, .74), (.03, 0, 0), b=.04, seg=2); [m.tube([(4.4 + s * 1.15, 3.2, 1.3), (4.4 + s * 1.15, 3.85, .02)], .018, GALV, seg=6) for s in (-1, 1)]; [bx(m, 2.4 - i * .3, .2, 1.15 - i * .42, CO, (4.4, .1 + i * .19, (1.15 - i * .42) / 2 + .1), b=.03, seg=2) for i in (0, 1)]
        bulkhead(m, (3.35, 2.55, .02)); bulkhead(m, (-5.45, 3.1, .02)); conduit(m, [(-5.45, 3.22, .02), (-5.45, 3.6, .02), (3.35, 3.6, .02), (3.35, 2.68, .02)], .013, box_=(.0, 3.6, .04)); downpipe(m, 2.55, 3.75, 0); acunit(m, (-2.85, 2.95, .42), w=.86, h=.56)
        for x in (-5.55, 2.85): bx(m, .5, 3.6, .1, CO, (x, 2.1, .03), b=.02)
        sign(m, 'yangin', .42, .25, (3.385, 1.75, .02), box=.01, lip=0, back=False)
        bx(m, 1.7, .06, .4, WOODG, (-1.5, .62, .75), b=.015); bx(m, 1.7, .06, .12, WOODG, (-1.5, .95, .52), (-.2, 0, 0)); [bx(m, .06, .6, .4, DARK, (-1.5 + s * .7, .32, .72)) for s in (-1, 1)]    # bench
        for q in ((51, -4.6, .6, 2.0, 1.4, (-5.3, .4, 1.9, 1.32)), (52, .1, .45, 1.6, .7, (-5.3, .4, 1.9, 1.32)), (53, 1.7, 3.5, 2.2, 1.1, (-5.3, 2.8, 2.4, 3.78)), (54, -.15, 2.1, .9, 1.4, (-.6, 1.36, .30, 3.5)), (55, 5.5, 3.3, .9, 1.4, (5.12, 1.9, 5.55, 3.78))): spall(m, *q)
    with m.at((X, 0, -3.5), (0, math.pi, 0)):
        bw = [(-3.6, 1.4), (-.6, 1.4), (2.0, 1.4)]
        wall(m, W, H, PL2, [(x - w / 2, 1.5, x + w / 2, 2.7) for x, w in bw] + [(3.6, .4, 4.6, 2.6)], t=.3, inner=IN, reveal=CO, y0=.3)
        for i, (x, w) in enumerate(bw): window(m, x, 1.5, w, 1.2, R, frame=FRM, cols=2, rows=2, sill=CO, broken=.25, blind=.3, boards=i == 1, depth=.14)
        door(m, 4.1, .4, 1.0, 2.2, leaf=DOORS, frame=DARK, panels=1, bar_=True); bx(m, 1.3, .2, .7, CO, (4.1, .16, .4), b=.03); barnlamp(m, (4.1, 2.95, 0), reach=.7); downpipe(m, -4.9, 3.75, 0); downpipe(m, 5.4, 3.75, 0); acunit(m, (.7, 2.75, .42)); acunit(m, (-2.1, 1.0, .42)); louvre(m, .7, .5, (3.0, 3.1, .01)); drum(m, (-4.2, 0, .55)); drum(m, (-3.5, 0, .5), 0x9a4a2a)
        conduit(m, [(2.9, .3, .03), (2.9, 2.0, .03), (3.3, 2.4, .03), (3.3, 3.9, .03)], .02, box_=(2.9, 1.3, .06))
        for q in ((61, .3, .7, 2.8, 1.3, (-5.3, .4, 3.1, 1.42)), (62, -5.0, 1.6, 1.4, 2.6, (-5.45, .4, -4.35, 3.78)), (63, -1.6, 3.5, 2.2, 1.2, (-5.3, 2.75, 5.3, 3.78)), (64, 5.1, 1.0, 1.0, 1.9, (4.65, .4, 5.45, 3.78))): spall(m, *q, brick=q[0] != 63)
    with m.at((X - 5.9, 0, 0), (0, -math.pi / 2, 0)):
        wall(m, D, H, PL2, [(-2.4, 1.4, -.8, 2.75), (.8, 1.4, 2.4, 2.75)], t=.3, inner=IN, reveal=CO, y0=.3); window(m, -1.6, 1.4, 1.6, 1.35, R, frame=FRM, cols=2, rows=2, sill=CO, broken=.1, blind=.6, depth=.14); window(m, 1.6, 1.4, 1.6, 1.35, R, frame=FRM, cols=2, rows=2, sill=CO, broken=.2, depth=.14, boards=True)
        for q in ((71, -2.4, .6, 2.0, 1.5, (-3.2, .4, 3.2, 1.32)), (72, 1.9, 3.5, 2.2, 1.1, (-3.2, 2.85, 3.2, 3.78))): spall(m, *q)
        sign(m, 'diqqet', 1.1, .55, (0, 2.2, .03), box=.02, lip=.02); m.tube([(2.9, .3, .1), (2.9, 1.1, .1), (2.9, 1.1, .0)], .05, mat(0xb23a22, .5, .2), seg=8, straight=True)
    for x in (-5.85, 5.75): # corner piers
        for z in (-3.45, 3.45): bx(m, .5, 3.7, .5, CO, (X + x, 2.05, z), b=.04, seg=2)
    # rooms
    m.box(11.6, .1, 6.8, FLOOR, (X, .38, 0), b=0); m.box(11.6, .1, 6.8, PAINTW, (X, 3.78, 0), b=0); m.box(11.6, 3.4, .12, IN, (X, 2.1, -.6), b=0); m.box(.12, 3.4, 6.6, IN, (X + 2.6, 2.1, 0), b=0); m.box(.12, 3.4, 2.7, IN, (X - 2.9, 2.1, 2.0), b=0)
    for x, on in ((-4.2, True), (-.4, True), (4.0, False)): tubelamp(m, (X + x, 3.68, 1.6), 0, on)
    if not m.lod: desk(m, (X - 4.2, .43, 2.5), math.pi); chair(m, (X - 4.2, .43, 1.8)); cabinet(m, (X - 5.0, .43, -.3)); cabinet(m, (X - .3, .43, -.3), c=mat(0x7a5a3c, .7)); desk(m, (X + 1.2, .43, 2.4), math.pi); chair(m, (X + 1.0, .43, 1.6), .4); sign(m, 'demir', 1.6, .8, (X + 1.2, 2.2, -.53), box=.02, lip=0, back=False); cabinet(m, (X - 3.6, .43, -.3)); desk(m, (X - 3.6, .43, -2.4)); cabinet(m, (X + .5, .43, -.9), math.pi)
    # flat roof behind a coped parapet
    sheet(m, lambda u, v: (X + (u - .5) * 11.8, 3.92, (.5 - v) * 6.9), 3 if m.lod else 8, 2 if m.lod else 5, ROOF)
    for z in (-3.5, 3.5): bx(m, 12.4, .16, .44, CO, (X, 4.16, z), b=.03, seg=2); bx(m, 11.9, .32, .3, PL2, (X, 3.94, z), b=0)
    for x in (-5.95, 5.72): bx(m, .44, .16, 6.7, CO, (X + x, 4.165, 0), b=.03, seg=2); bx(m, .3, .32, 6.6, PL2, (X + x, 3.94, 0), b=0)
    bx(m, 1.9, .28, 1.9, CO, (X, 4.05, -2.0), b=.04, seg=2); boltrow(m, (X - .7, 4.2, -1.3), (X + .7, 4.2, -1.3), 4, .03, GALV, 'y')
    with m.at((X - 4.3, 3.92, 1.0)): bx(m, 1.4, .95, 1.4, mat(0xa9aa9f, .5, .35), (0, .60, 0), b=.03, seg=2); m.lathe([(.5, 1.07), (.52, 1.16), (.47, 1.16), (.45, 1.09), (.001, 1.09)], DARK, seg=24); [louvre(m, 1.1, .6, (math.sin(a) * .705, .58, math.cos(a) * .705), (0, a, 0), GALV, 6) for a in ((0, -math.pi / 2, math.pi) if not m.lod else (0,))]; [m.box(.96, .006, .02, GALV, (0, 1.165, 0), (0, i * math.pi / 4, 0), b=0) for i in range(4)]; m.box(1.5, .14, .2, DIRTY, (0, .06, .5), b=0); m.box(1.5, .14, .2, DIRTY, (0, .06, -.5), b=0); m.tube([(.7, .3, .3), (1.2, .3, .3), (1.2, .02, .3)], .1, GALV, seg=8, straight=True)
    vent(m, (X + 3.6, 3.92, 1.6)); vent(m, (X + 4.5, 3.92, -1.8), .12, .5); vent(m, (X - 2.0, 3.92, 2.2), .1, .45); bx(m, 1.0, .35, 1.0, mat(0x7d8379, .6, .2), (X + 2.4, 4.1, -.4), b=.03)
    # the big sign on its frame
    Z = 3.2; sign(m, 'qulle', 7.4, 2.96, (X, 6.1, Z + .12), box=.10, lip=.10, E=.25); S = mat(0x596063, .5, .5)
    for x in (-3, 0, 3): channel(m, (X + x, 4.1, Z - .06), (X + x, 7.6, Z - .06), .12, .08, S, up=(0, 0, 1)); angle(m, (X + x, 7.0, Z - .1), (X + x, 4.0, Z - 1.9), .07, S); angle(m, (X + x, 5.4, Z - .1), (X + x, 4.75, Z - 1.4), .05, S)
    for y in (4.9, 6.1, 7.3): angle(m, (X - 3.6, y, Z - .05), (X + 3.6, y, Z - .05), .06, S)
    for x in (-2.6, 0, 2.6): barnlamp(m, (X + x, 7.62, Z + .1), reach=.9, up=.4, glow=LAMP)

def make(lod):
    m = Model('tower', None, lod); R = random.Random(8); shaft(m, R); deck(m, R); cab(m, R); annex(m, R)
    colbox(m, 6.6, 15, 6.6, (0, 7.5, 0)); hull(m, [(x * k, y, z * k) for x in (-1, 1) for z in (-1, 1) for k, y in ((3.62, 0), (3.5, .30), (3.36, .47))]); colbox(m, 9, .5, 9, (0, 15.2, 0)); hull(m, [(math.sin(O8 + i * math.pi / 4) * r, y, math.cos(O8 + i * math.pi / 4) * r) for i in range(8) for r, y in ((3.75, 15.4), (4.7, 18.75))]); hull(m, [(math.sin(O8 + i * math.pi / 4) * r, y, math.cos(O8 + i * math.pi / 4) * r) for i in range(8) for r, y in ((5.1, 18.8), (5.1, 19.35), (1.6, 20.1))]); colbox(m, .5, 5.6, .5, (1, 22.8, 0))
    colbox(m, 12.2, 4.22, 7.2, (-9, 2.11, 0)); colbox(m, 7.6, 3.2, .2, (-9, 6.1, 3.2)); colbox(m, 1.5, 1.1, 1.5, (-13.3, 4.7, 1.0)); colbox(m, 2.4, .2, 1.2, (-4.6, .1, 4.1)); colbox(m, 2.3, .22, 1.1, (-1.35, .11, 3.8)); colbox(m, 2.6, .2, 1.5, (-4.6, 3.12, 4.24)); colbox(m, 2.5, .16, 1.35, (-1.35, 3.0, 3.85))
    return m.build(rays=24, reach=1.8)
