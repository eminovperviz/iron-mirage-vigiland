"""Loose airliner wing on the sand, used as a ramp: root end torn open on the ground (x = -5), tip up in the air (x = 7.7, y 2.7)."""
from air import *
VIEWS = [((-9, 2.2, 10), (0, 1.0, 0), 56), ((12, 2.0, 9), (1.5, 1.2, -.5), 56), ((-10.5, 1.6, 2.5), (-4.6, .5, 0), 52), ((5, 1.4, -11), (1.5, 1.3, -1), 60)]
# old shape: chord 6 -> 3 over 13 m, mid chord 3 m further back at the tip, rolled .20 about Z at (-5, .1, 0)
W = Wing(13, keys((0, 3.0), (13, -1.5)), keys((0, 6.), (13, 3.)), 0, .125, Matrix.Translation((-5, .1, 0)) @ Matrix.Rotation(.20, 4, 'Z'), 'wing', .006, smax=16.5, mirror=False)
def make(lod):
    m = Model('wing_ramp', None, lod); w = mat(0xffffff, 1, 1, 0, .9, 'skin:liner', uv=W.uv); J = lambda x: .45 * fbm(x * 4, 2.) + .22 * n1(x * 23)
    D = [(3.2, .9, .75, .05), (5.6, -.4, .9, .06), (8.6, .2, .7, .05), (10.6, -1.4, .6, .04), (2.0, -1.2, .6, .05)] # dents: (span, z, radius, depth)
    def dent(p):
        q = W.I @ p; d = sum(-a * math.exp(-((q.x - s) ** 2 + (q.z - z) ** 2) / r ** 2 * 2.5) for s, z, r, a in D) if q.y > 0 else 0; return p + W.M.to_3x3() @ Vector((0, d, 0))
    with warp(m, dent):
        S = [0, .5, 1, 1.5, 2, 2.6, 3.2, 3.8, 4.4, 5, 5.6, 6.2, 6.8, 7.4, 8, 8.6, 9.2, 9.8, 10.6, 11.4, 12.2, 13][::1 if not lod else 3] + ([13] if lod and 21 % 3 else [])
        # torn end first: build from the tip inwards so that the jagged ring is the root
        wingpart(m, W, 13, .25, 0, .72, w, S=S[::-1][:-1] + [.25], nx=16, jag=lambda x: -.25 + J(x), cap='root')
        wingpart(m, W, .7, 1.5, .71, 1, w, ns=1, nx=4); wingpart(m, W, 1.55, 6.9, .73, 1, w, ns=8, nx=5, rot=.05, shift=.012); wingpart(m, W, 6.95, 7.6, .71, 1, w, ns=1, nx=4); wingpart(m, W, 7.65, 12.2, .73, 1, w, ns=6, nx=5, rot=-.09); wingpart(m, W, 12.25, 12.98, .71, 1, w, ns=1, nx=4)
    WH = mat(0xc4bfb0, .55, .05, 0, .9)
    m.tube([W.pt(.015, 12.95, 1), W.pt(.35, 13.12, 1, -.06), W.pt(.99, 12.98, 1)], [.06, .12, .03], WH, seg=8); m.sph(.05, mat(0xa81c10, .1), W.pt(.06, 13.0, 1, -.04), seg=10); wicks(m, W, (8.4, 9.6, 10.8, 11.8), rot=-.09)
    for s in (2.6, 5.4, 8.8, 11.0): fairing(m, W, s, .50, 1.10, .13, .20, WH)
    TB = [mat(c, .95, 0, 0, 1.2) for c in (0x7a6248, 0x665039, 0x857054)]; R = rng(3) # sleepers stacked under the wing
    for a, s in ((.42, 5.2), (.36, 9.6)):
        p = W.pt(a, s, -1); n = max(1, round((p.y - .02) / .22)); h = (p.y + .10) / n
        for k in range(n):
            for q in (-.42, .42): m.box(*((1.3, h * .96, .26) if k % 2 else (.26, h * .96, 1.3)), TB[R.randrange(3)], (p.x + (0 if k % 2 else q) + R.uniform(-.05, .05), -.10 + h * (k + .5), p.z + (q if k % 2 else 0) + R.uniform(-.05, .05)), (0, R.uniform(-.07, .07), 0), b=.015)
        colbox(m, 1.2, p.y - .02, 1.2, (p.x, (p.y - .02) / 2, p.z))
    # inside of the torn root: three spars, ribs, stringers, fuel pipes, wires
    U = Matrix.Diagonal((-1, 1, 1, 1)); X = W.M @ Matrix.Rotation(math.pi, 4, 'Y'); Q = Wing(4, lambda s: W.ch(0) - W.le(0), W.ch, W.y, W.th, W.M @ U, 'wing', W.cam, mirror=False)
    Q.le = lambda s: W.le(-s); Q.ch = lambda s: W.ch(-s); Q.th = lambda s: W.th(-s); tornwing(m, Q, -.1, .70, PRIMER, 9, .75, (.15, .40, .68), 3)
    if not lod:
        for i, x in enumerate((.24, .32, .48, .56)): # stringers under the upper and lower skin
            for u in (1, -1): a, b = W.pt(x, 2.0, u, -.085), W.pt(x, -.15 + .1 * i, u, -.085); m.tube([a, b], .018, PRIMER2, seg=4)
        m.tube([(W.pt(.28, s, 1) + W.pt(.28, s, -1)) / 2 for s in (2, .4, -.5)], .06, ALU, seg=10); m.tube([(W.pt(.52, s, 1) + W.pt(.52, s, -1)) / 2 + Vector((0, .05, 0)) for s in (2, .3, -.8)], .035, WIRES[1], seg=8)
        for s in np.arange(1.4, 12.4, 1.05): m.cyl(.09, .010, DULL, W.pt(.30, s, 1, .001), (0, 0, .20), seg=12, b=.003)
        for s in np.arange(1.2, 12.6, .9): # patches and doublers on top, flat enough to drive over
            if int(s * 10) % 4 == 1: P = [W.pt(x, s + q, 1, .008) for x, q in ((.44, -.3), (.44, .3), (.54, .3), (.54, -.3))]; solid(m, [P, [p - W.M.to_3x3() @ Vector((0, .012, 0)) for p in P]], ALU)
        letters(m, 'MX-207', 1.35, but(w, c=0x4a4642), W.mapping(.40, 8.2, 1, .010), SAIRA, cut=.25)
        # collision: smooth top, closed body
        wingpart(m, W, 0, 13, 0, 1, COL, ns=3, nx=8)
    return finish(m, bleached)
