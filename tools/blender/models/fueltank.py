"""Vertical fuel tank, shell radius 3.4, eaves 6.8 high. Origin on the ground in the axis; ladder on +z, pipe on +x. Shell colours are light: tint per instance."""
from build_parts import *
VIEWS = [((7.5, 1.9, 11), (0, 3.4, 0), 54), ((7.5, 1.6, 4.5), (3.4, 1.6, 0), 54), ((-7, 8.5, 9), (0, 5.4, 0), 50)]
R0, H0, H1 = 3.4, .30, 6.8
def cyluv(p, n, c):
    a = math.atan2(p[0], p[2]); b = math.atan2(c[0], c[2]); a += TAU if b - a > math.pi else -TAU if a - b > math.pi else 0; return a * R0 / 2.67, p[1] / 2.67   # 8 repeats round the shell
SH = tex('paintmetal', 0xf4ecda, uv=cyluv); SHR = tex('paintmetal', 0xd06048, uv=cyluv); RF = pm(0xe8e0cc, 2.8); CO = tex('concrete', 0xe8e0d0, 2.3); PIPE = pm(0xcf6a50, 1.6); RAIL = mat(0xc9b27a, .5, .4)
def make(lod):
    m = Model('fueltank', None, lod); n = 24 if lod else 56; S = n * 2 if lod else n
    m.lathe([(R0 + .3, -.05), (R0 + .32, .22), (R0 + .27, .28), (R0 - .1, .30)], CO, seg=S)
    ys = [H0, H0 + 1.62, H0 + 3.25, H0 + 4.87, H1]; bandy = (4.55, 5.25)
    for i, (a, b) in enumerate(zip(ys, ys[1:])): # plate courses, each lapped over the next
        r = R0 + (.012 if i % 2 == 0 else 0); cuts = [a] + [y for y in bandy if a < y < b] + [b]
        for c, d in zip(cuts, cuts[1:]): m.lathe([(r, c), (r, d)], SHR if bandy[0] <= (c + d) / 2 <= bandy[1] else SH, seg=S)
        if not lod: m.lathe([(R0 - .01, b - .02), (r + .016, b - .012), (r + .016, b + .012), (R0 - .01, b + .02)], SH, seg=S)
        if not lod:
            for k in range(6): q = (k + .5 * (i % 2)) * TAU / 6; m.box(.030, b - a, .022, SH, (math.sin(q) * (r + .003), (a + b) / 2, math.cos(q) * (r + .003)), (0, q, 0), b=0)
    m.lathe([(R0 + .10, H0 - .02), (R0 + .11, H0 + .02), (R0 + .012, H0 + .03)], SH, seg=S)
    if not lod: [m.cyl(.022, .05, GALV, (math.sin(q) * (R0 + .065), H0 + .045, math.cos(q) * (R0 + .065)), seg=6, b=0) for q in np.arange(24) * TAU / 24]
    m.lathe([(R0 + .02, H1 - .06), (R0 + .09, H1 - .05), (R0 + .09, H1 + .02), (R0, H1 + .03), (1.6, H1 + .44), (.5, H1 + .62), (.001, H1 + .66)], RF, seg=S)
    if not lod: [bar(m, (math.sin(q) * (R0 - .05), H1 + .055, math.cos(q) * (R0 - .05)), (math.sin(q) * .5, H1 + .635, math.cos(q) * .5), .04, .03, RF) for q in np.arange(16) * TAU / 16]
    # top edge rail (open at the ladder), hatch, vents
    A = [q for q in np.linspace(.13, TAU - .13, 13 if lod else 23)]; railing(m, [(math.sin(q) * (R0 - .06), H1 + .02, math.cos(q) * (R0 - .06)) for q in A], 1.0, 9, RAIL, .022, (.5,), not lod)
    m.lathe([(.36, 0), (.36, .22), (.42, .23), (.42, .27), (.30, .33), (.001, .36)], RF, (1.3, H1 + .48, .9), seg=18); m.tube([(1.0, H1 + .82, .9), (1.3, H1 + .92, .9), (1.6, H1 + .82, .9)], .014, GALV, seg=5); vent(m, (0, H1 + .60, 0), .13, .4, RF); vent(m, (-1.5, H1 + .36, -.9), .09, .35, RF)
    with m.at((0, 0, R0)): ladder(m, (0, .3, 0), H1 + .05, RAIL, w=.5, off=.2, cage=2.2, over=1.0)
    # man-way, drain, level gauge, spray line
    with m.at(r=(0, .62, 0)):
        with m.at((0, 1.05, R0)): m.lathe([(.36, -.02), (.36, .16), (.44, .165), (.44, .21), (.42, .23), (.001, .25)], RF, seg=20, axis='z'); [m.cyl(.02, .04, GALV, (.40 * math.cos(q), .40 * math.sin(q), .235), axis='z', seg=6, b=0) for q in np.arange(12) * TAU / 12] if not lod else None; m.tube([(-.12, .05, .24), (-.12, .05, .32), (.12, .05, .32), (.12, .05, .24)], .014, GALV, seg=5, straight=True)
    with m.at(r=(0, -1.405, 0)):
        bx(m, .22, 5.2, .05, mat(0xf0ead8, .5), (0, 3.6, R0 + .10)); [m.box(.10 if i % 5 else .18, .02, .01, IRON, (0, 1.1 + i * .2, R0 + .13), b=0) for i in range(26)] if not lod else None; m.box(.26, .12, .05, mat(0xc03a20, .4), (0, 4.2, R0 + .14), b=0); m.tube([(.2, H1 + .1, R0 - .1), (.2, H1 + .1, R0 + .14), (.2, .7, R0 + .14)], .012, GALV, seg=5, straight=True)
    for q in (math.pi / 4, -math.pi / 4, math.pi * .75, -math.pi * .75): # warning boards rolled to the shell
        w, h, y, r = 2.6, 1.3, 2.9, R0 + .035; a, b, c, d = signs.uv('caution')
        def f(p, n, cc, q=q): t = (math.atan2(p[0], p[2]) - q + math.pi) % TAU - math.pi; return a + (t * r / w + .5) * c, b + ((p[1] - y) / h + .5) * d
        sheet(m, lambda u, v: (math.sin(q + (u - .5) * w / r) * r, y + (v - .5) * h, math.cos(q + (u - .5) * w / r) * r), 5 if lod else 12, 1, mat(0xffffff, 1, 1, 0, .5, 'skin:signs', uv=f))
    # outlet: nozzle, gate valve with a hand wheel, elbow, line on sleepers
    m.tube([(R0 - .1, .8, 0), (R0 + .35, .8, 0)], .15, PIPE, seg=14); [m.cyl(.24, .05, PIPE, (R0 + x, .8, 0), axis='x', seg=16) for x in (.12, .30, .36, .84, .90)]; bx(m, .40, .36, .34, PIPE, (R0 + .60, .8, 0), b=.05, seg=2); m.cyl(.12, .16, PIPE, (R0 + .60, 1.06, 0), seg=12); m.cyl(.03, .5, GALV, (R0 + .60, 1.35, 0), seg=8); [m.box(.05, .34, .04, PIPE, (R0 + .60 + s * .1, 1.28, 0), b=0) for s in (-1, 1)]; m.tor(.22, .02, YEL, (R0 + .60, 1.55, 0), seg=20, seg2=6); [m.box(.42, .02, .025, YEL, (R0 + .60, 1.55, 0), (0, q, 0), b=0) for q in (0, math.pi / 2)]
    m.tube([(R0 + .88, .8, 0), (R0 + 1.2, .8, 0), (R0 + 1.42, .72, 0), (R0 + 1.5, .5, 0), (R0 + 1.6, .34, 0), (R0 + 1.85, .28, 0), (R0 + 3.0, .28, 0)], .14, PIPE, seg=14, per=4); [m.cyl(.24, .045, PIPE, (R0 + x, .28, 0), axis='x', seg=18) for x in (2.93, 2.985)]; m.lathe([(.15, 0), (.14, .05), (.09, .085), (.001, .10)], PIPE, (R0 + 3.005, .28, 0), seg=16, axis='x'); [m.cyl(.018, .15, GALV, (R0 + 2.957, .28 + .19 * math.sin(q), .19 * math.cos(q)), axis='x', seg=6, b=0) for q in np.arange(8) * TAU / 8] if not lod else None; [bx(m, .2, .16, .7, CO, (R0 + x, .07, 0)) for x in (2.0, 2.7)]
    m.tube([(R0 - .05, .55, -.9), (R0 - .0, .55, -1.0), (R0 + .25, .55, -1.05)], .05, PIPE, seg=8); bx(m, .13, .13, .12, PIPE, (R0 + .20, .55, -1.045), b=.02); m.cyl(.018, .12, GALV, (R0 + .20, .66, -1.045), seg=6); m.box(.22, .02, .035, YEL, (R0 + .27, .72, -1.045), b=0); [m.cyl(.09, .03, PIPE, (R0 + x, .55, -1.05), axis='x', seg=12) for x in (.10, .30, .335)]; m.lathe([(.05, 0), (.03, .03), (.001, .035)], PIPE, (R0 + .35, .55, -1.05), seg=10, axis='x'); bar(m, (R0 + .02, H0 + .1, -.5), (R0 + .45, -.05, -.5), .05, .012, COPPER)
    m.cyl(3.55, 6.9, COL, (0, 3.45, 0), seg=16, b=0); colbox(m, 1.6, 1.1, .5, (R0 + .8, .55, 0))
    return m.build(rays=24)
