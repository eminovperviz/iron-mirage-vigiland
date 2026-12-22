"""Burnt airliner, centre section (z -8 .. 6.4): both ends torn, floor gone, cars drive through. Clear tunnel |x| < 2.05, y < 3.6."""
from wreck import *
Y0 = 2.75; SC = Sec(3.04, Y0 + 3.08, Y0, Y0 - 3.1); Z0, Z1 = -7.9, 6.3; YF = 2.25
VIEWS = [((8, 2.2, 19), (0, 2.6, 2), 46), ((-15, 2.6, 13), (-2.5, 2.2, 0), 56), ((.6, 1.9, 9.5), (0, 2.4, 0), 66), ((-7, 1.5, 9), (-3.2, 1.2, 1.5), 60), ((-15, 3.0, -9), (-5, 1.6, 0), 52)]
WG = Wing(9.35, keys((2.4, 4.3), (6.2, 2.0), (9.35, .1)), keys((2.4, 6.5), (6.2, 4.9), (9.35, 4.0)), keys((2.4, 1.16), (9.35, .62)), keys((2.4, .115), (5, .10), (9.35, .085)), smax=16)
WR = Wing(4.2, keys((2.4, 4.3), (4.2, 3.2)), keys((2.4, 6.5), (4.2, 5.6)), 1.16, .125, smax=16)
def make(lod):
    m = Model('air_mid', None, lod); sk = skinmat(SC, Z1 + 1.2, Z0 - 1.2, 'B'); T0, T1 = tear(5.2, 1.0), tear(9.7, 1.0); B = curl(4.)
    Zs = rows2(Z0, Z1, .56 if not lod else 1.1); WZ = [z for z in np.arange(5.2, -7.0, -.565) if abs(z + .4) > .4]
    RM = ringmat(sk, SC); WN = (WZ[0], Y0 + .62)
    cuts = wincuts(SC, WZ, Y0 + .62, (2,), rim=RM) + [ragged(SC, 1.5, Y0 + 2.6, 1, 2.6, 1.8, 14), ragged(SC, -4.2, Y0 + 2.0, -1, 1.7, 1.5, 18), ragged(SC, -3.4, Y0 - .7, 1, 1.2, 1.0, 22), ragged(SC, 3.9, Y0 + 2.7, -1, 1.2, 1.0, 5)]
    fuselage(m, SC, Zs, 72, sk, cuts, jag=(T0, T1), inner=PRIMER, T=.025, bend=B); structure(m, SC, Z0 + .1, Z1 - .1, (True, True), seed=9, win=WN, nstr=34); petals(m, SC, Z0, -1, sk, 17, 9); petals(m, SC, Z1, 1, sk, 27, 9)
    windows(m, SC, WZ, Y0 + .62, .25, .36, panes=False, frame_m=RM)
    # what is left of the floor: ragged side strips on beam stubs, single seats still bolted down
    edge = lambda z, s: 2.28 + .22 * n1(z * 1.3, s * 4.) + .10 * n1(z * 5, s); deck(m, SC, YF, Z0 + 1.0, Z1 - .8, .05, FLOOR, n=26, x0=edge); floorbeams(m, SC, YF, Z0 + .7, Z1 - .5, seed=6, gap=lambda z, s: 2.16)
    lining(m, SC, Z0 + .7, Z1 - .8, YF, 13, .30, .45, win=WN); bins(m, SC, -5.4, 1.2, YF - .1, 1, -.35); bins(m, SC, -2.0, 4.6, YF - .1, -1, .30)
    for z, s in ((3.4, 1), (2.45, 1), (-1.6, -1), (-2.55, -1), (-4.6, 1)): seats(m, (s * 2.60, YF + .02, z), (0, 0, 0), n=1, c=0x35506a, seed=int(z * 7), burnt=True)
    dangle(m, SC, Z1, 1, 15, 11, .5, (.5, 1.5)); dangle(m, SC, Z0, -1, 25, 11, .5, (.5, 1.5))
    for x, sd in ((-.7, 3), (.5, 8), (1.1, 12)): loom(m, [(x, 5.55, 5.6), (x * 1.1, 5.2, 3.2), (x, 5.5, .8), (x * .8, 4.95, -1.8), (x, 5.45, -4.2), (x * 1.2, 5.1, -7)], 4, .06, sd, (.008, .016))
    m.tube([(1.5, 5.25, 6.6), (1.55, 5.2, 2), (1.5, 5.25, -3.2), (1.6, 4.6, -5.2), (1.7, 4.1, -5.9)], .11, INSUL, seg=10); m.tube([(1.5, 5.25, -7.9), (1.5, 5.22, -5.6)], .11, INSUL, seg=10)
    # -X: broken wing with its engine; +X: only the root stub
    w = wsk(WG, 'liner2'); jag = lambda x: .7 * fbm(x * 4, 3.) + .25 * n1(x * 23)
    with warp(m, onwall(SC, .07)):
      for s in m.sides():
        if s < 0:
            wingpart(m, WG, 2.35, 9.3, 0, .70, w, ns=8, nx=14, jag=jag, cap=False); wingpart(m, WG, 2.35, 3.6, .69, 1, w, ns=1, nx=5); wingpart(m, WG, 3.65, 6.9, .715, 1, w, ns=3, nx=6, rot=.30, shift=.004, drop=.004); wingpart(m, WG, 6.95, 8.9, .69, 1, w, ns=2, nx=5, jag=lambda x: .8 * fbm(x * 5, 6.) + .3 * n1(x * 31), cap='root')
            tornwing(m, WG, 9.3, .68, seed=4, out=1.3, nr=3); fairing(m, WG, 4.4, .52, 1.10, .15, .26, DULL); fairing(m, WG, 6.7, .52, 1.10, .15, .26, DULL)
        else: wingpart(m, WR, 2.35, 3.5, 0, .70, wsk(WR, 'liner2'), ns=2, nx=12, jag=lambda x: .35 * fbm(x * 5, 8.) + .15 * n1(x * 27), cap=False); tornwing(m, WR, 3.5, .68, seed=11, out=.75, nr=2)
    with m.at((-6.2, .72, 2.6), (.05, .06, -.05)): turbofan(m, .95, 3.4, but(w, uv=lambda p, n, c: SK.wing_uv('wing', .25 + (p[2] - 1) * .06, .32 + .22 * math.sin(math.atan2(p[1] - .72, abs(p[0] + 6.2))))), lip=mat(0x8d8a86, .4, .9), missing=(2, 3, 4, 9, 15, 16, 21))
    with m.at((-6.2, 0, 0)): pylon(m, [(3.9, 1.5), (3.0, 1.5), (1.7, 1.25), (.4, .85), (-.6, .8)], [(3.8, 1.60), (2.9, 1.66), (1.5, 1.34), (.4, 1.10), (-.6, .95)], .36, DULL)
    t = but(sk, c=0x2f6c78); letters(m, 'AERO', 1.3, t, onskin(SC, 1.2, Y0 + 1.72, -1), cut=.15); letters(m, 'AERO', 1.3, t, onskin(SC, 1.2, Y0 + 1.72, 1), cut=.15)
    if not lod: # collision: a thick shell with an open tunnel, the wing, the engine
        n = 14; A = [-.80 + (math.pi + 1.6) * i / n for i in range(n + 1)]
        for a, b in zip(A, A[1:]): solid(m, [[SC.p(z, a), SC.p(z, b), SC.p(z, b, -.30), SC.p(z, a, -.30)] for z in (Z0, Z1)], COL)
        with m.at(s=(-1, 1, 1)): wingpart(m, WG, 2.7, 9.6, 0, 1, COL, ns=2, nx=3)
        m.lathe([(0, -1.8), (.6, -1.6), (.98, -.2), (.92, 1.65), (0, 1.7)], COL, (-6.2, .72, 2.6), seg=8, axis='z'); wingpart(m, WR, 2.7, 3.8, .05, .7, COL, ns=1, nx=2)
    return finish(m, sooty((Z0, Z1), 4.0), reach=2.2)
