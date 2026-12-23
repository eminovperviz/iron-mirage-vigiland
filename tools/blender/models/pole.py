"""Wooden power pole, 9.5 m. Origin at the foot. Wires hang from the insulator tops: y 9.05, x +-1.2 and +-.7 (built in code). Cross-arms along x."""
from build_parts import *
VIEWS = [((6, 1.8, 13), (0, 4.8, 0), 48), ((1.8, 7.6, 3.6), (0, 8.4, 0), 46), ((1.5, 1.6, 2.6), (0, 1.2, 0), 50)]
cyl = lambda p, n, c: (math.atan2(p[0], p[2]) / TAU * .5 + (.5 if math.atan2(p[0], p[2]) < -2 and math.atan2(c[0], c[2]) > 1 else -.5 if math.atan2(p[0], p[2]) > 2 and math.atan2(c[0], c[2]) < -1 else 0), p[1] / 2.2)
PW = tex('planks', 0xc8b08c, 2, uv=lambda p, n, c: cyl(p, n, c)[::-1]); ARM = tex('planks', 0xd0bc9c, 1.6); PORC = mat(0x8a4a34, .15, 0, 0, .3); PORG = mat(0x86a89e, .12, 0, 0, .3)
def make(lod):
    m = Model('pole', None, lod); n = 9 if lod else 14
    m.lathe([(r, y) for r, y in ((.185, -.15), (.18, .5), (.175, 1.6), (.165, 3.2), (.152, 4.8), (.142, 6.4), (.13, 8.0), (.12, 9.36))]+ [(.10, 9.46), (.001, 9.50)], PW, seg=n * (2 if lod else 1)); m.lathe([(.36, -.1), (.35, .10), (.30, .15), (.17, .17)], tex('concrete', 0xe8e0d0, 1.6), seg=16)
    m.lathe([(.125, 9.34), (.135, 9.35), (.135, 9.45), (.10, 9.53), (.001, 9.56)], GALV, seg=14)
    for y, w, h in ((8.8, 2.6, .16), (8.0, 1.8, .14)): # arms: bolted through, steel braces
        z = .17; bx(m, w, h, .11, ARM, (0, y, z), b=.012); [m.box(.014, h + .02, .13, GALV, (s * (w / 2 - .05), y, z), b=0) for s in (-1, 1)]
        m.cyl(.014, .5, GALV, (0, y, .02), axis='z', seg=6); m.cyl(.028, .02, GALV, (0, y, .235), axis='z', seg=6); [bar(m, (s * w * .30, y - .02, .235), (s * .02, y - .62, .165), .035, .008, GALV) for s in (-1, 1)]; m.cyl(.02, .04, GALV, (0, y - .60, .17), axis='z', seg=6)
    ins = [(.028, 0), (.028, .02), (.062, .035), (.068, .06), (.036, .075), (.036, .09), (.055, .10), (.058, .125), (.032, .14), (.030, .155), (.042, .165), (.042, .19), (.001, .20)]
    for x in (-1.2, -.7, .7, 1.2): m.cyl(.012, .1, GALV, (x, 8.84, .12), seg=6); m.lathe(ins, PORC if abs(x) > 1 else PORG, (x, 8.86, .12), seg=8 if lod else 11)
    for x in (-.8, .8): m.lathe(ins, PORG, (x, 8.06, .15), seg=8 if lod else 11)
    # transformer can on brackets, cut-out fuses, lamp
    with m.at((0, 6.75, -.40)):
        G = pm(0xaeb6ae, 1.8); m.lathe([(.001, -.45), (.24, -.44), (.25, -.42), (.25, .38), (.27, .39), (.27, .43), (.20, .48), (.001, .50)], G, seg=20); [m.box(.10, .62, .014, G, (s * .28, -.04, z), b=0) for s in (-1, 1) for z in (-.12, -.04, .04, .12)]; [m.lathe([(a * .7, b * .8) for a, b in ins], PORC, (x, .47, 0), seg=10) for x in (-.12, .12)]; sign(m, 'caution', .24, .12, (0, .05, -.262), (0, math.pi, 0), box=.003, lip=0, back=False); [bx(m, .10, .05, .30, GALV, (0, y, .22)) for y in (-.3, .25)]
        m.tube([(-.12, .64, 0), (-.35, 1.0, .2), (-.55, 1.33, .46), (-.7, 2.1, .52)], .009, BLACK, seg=5); m.tube([(.12, .64, 0), (.30, .95, .2), (.55, 1.33, .46), (.7, 2.1, .52)], .009, BLACK, seg=5)
    if not lod: conduit(m, [(.17, 0, -.05), (.165, 3.0, -.04), (.14, 6.3, -.1), (.1, 6.5, -.25)], .02, GALV); bx(m, .26, .36, .16, mat(0x8b9690, .5, .3), (.12, 1.75, .17), b=.012); m.cyl(.06, .03, mat(0xdfe8e8, .1, 0), (.12, 1.82, .26), axis='z', seg=14); [m.tube([(s * .15, y, 0), (s * .30, y, 0), (s * .30, y + .03, 0)], .010, GALV, seg=5) for s in (-1, 1) for y in np.arange(2.6 + (s > 0) * .22, 6.0, .44)]
    sign(m, 'caution', .44, .22, (0, 2.35, .178), box=.006, lip=0, back=False)
    with m.at((0, 5.6, .14)): barnlamp(m, (0, 0, 0), reach=1.0, up=.3)
    colbox(m, .36, 9.5, .36, (0, 4.75, 0)); return m.build(rays=24)
