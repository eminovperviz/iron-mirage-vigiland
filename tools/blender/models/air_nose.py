"""Burnt airliner, nose section (z 3.8 .. 19): torn off ahead of the wing."""
from wreck import *
K = 1.1; Y0 = 2.32; SC = section(K, Y0, 38.); Z0, Z1 = 3.9, 19.0; YF = 1.30; AFT = 12.3
VIEWS = [((15, 2.6, 25), (0, 2.4, 11), 48), ((6.5, 2.0, -5.5), (0, 2.5, 5), 48), ((-15, 1.9, 8), (0, 2.5, 11), 62), ((1.2, 2.6, -.5), (0, 2.5, 8), 62)]
def make(lod):
    m = Model('air_nose', None, lod); q = 2 if lod else 1; sk = skinmat(SC, Z1, 3.4, 'A'); T = tear(3.1, 1.15); B = curl(2.)
    Zs = sorted({Z1 - .012 - 7.2 * (i / (14 // q)) ** 2 for i in range(14 // q + 1)} | set(rows2(Z0, Z1 - 7.212, .55 * q)))
    WZ = [z for z in np.arange(12.2, 5.0, -.565)]; g = glass_cuts(SC, K, Z1); RM = ringmat(sk, SC); WN = (WZ[0], Y0 + .50); [setattr(c, 'glass', None) for c in (g[1], g[6], g[4])]
    dM, dO = pane(SC, [(12.95 + a, Y0 + b, -1) for a, b in ((-.48, -.66), (.48, -.66), (.48, 1.32), (-.48, 1.32))], .14)
    cuts = g + [Cut(dM, dO, .07, ALU)] + wincuts(SC, WZ, Y0 + .50, (1, 4, 7), rim=RM) + [ragged(SC, 8.6, Y0 + 2.3, 1, 2.2, 1.5, 4), ragged(SC, 6.6, Y0 + 1.75, -1, 1.5, 1.2, 8), ragged(SC, 10.6, Y0 - .9, 1, 1.0, .8, 12)]
    fuselage(m, SC, Zs, 72, sk, cuts, jag=(T, None), inner=PRIMER, T=.025, bend=B); bulk(m, SC, 12.36, .06, CREAM, y0=YF, y1=YF + 2.3); structure(m, SC, Z0 + .1, 12.3, (True, False), seed=5, win=WN); petals(m, SC, Z0, -1, sk, 7, 9)
    windows(m, SC, WZ, Y0 + .50, .25, .36, panes=False, frame_m=RM)
    cockpit(m, SC, Z1, K)
    # cabin
    deck(m, SC, YF, Z0 + .5, 13.6, .05, FLOOR); floorbeams(m, SC, YF, Z0 + .2, AFT, seed=3); lining(m, SC, Z0 + .8, AFT - .3, YF, 3, .42, .4, win=WN); bins(m, SC, Z0 + 1.6, AFT - 1, YF, 1, .9); bins(m, SC, Z0 + 2.6, AFT - 1, YF, -1, .0)
    for i, z in enumerate((5.4, 6.35, 7.3, 8.25, 9.2)):
        for s in (1, -1):
            if (i, s) in ((0, -1), (3, 1)): continue
            with m.at((s * 1.42 + (.2 if i == 0 else 0), YF + .02, z), (0, (.35 if i == 0 else .06 * s) * (i < 2), 0)):
                lite = i > 1; old = m.lod; m.lod = m.lod or (1 if lite else 0); seats(m, (0, 0, 0), n=3, c=0x35506a, seed=i * 3 + s, burnt=True, lost=(2,) if i == 1 else ()); m.lod = old
    dangle(m, SC, Z0, -1, 5, 15); loom(m, [(-.5, 4.7, 9), (-.6, 4.4, 6), (-.5, 3.9, 4.4), (-.7, 2.6, 3.6), (-.6, 1.9, 3.5)], 5, .06, 4)
    # the open right door hangs on its lower hinge
    with m.at((-2.78, Y0 + .15, 12.2), (.12, .5, .10)):
        P = [[(.5 * yy * yy * .4, yy, zz) for zz in (.47, 0, -.47)] for yy in np.linspace(-.97, .97, 7)]; m.grid(P, but(sk, uv=lambda p, n, c: SK.strip_uv('A', .4 + p[2] * .001, .5 + (p[1] - Y0) * .118)), sub=0); m.grid([[(x + .1, a, b) for x, a, b in r] for r in P], CREAM, sub=0, flip=True); m.tube([(.05 + .2 * (a / .97) ** 2, a, b) for a, b in rr(1.94, .94, .1, 4)], .055, ALU, seg=6, closed=True, straight=True)
    t = but(sk, c=0x2f6c78); [letters(m, 'MIRAGE', 1.15, t, onskin(SC, 9.9, Y0 + 1.42, s), cut=.15) for s in (1, -1)]
    antenna(m, (0, SC.top(12) - .01, 12), .34, .32)
    for s in (1, -1): pitot(m, SC.fr(15.4, Y0 - .4, s))
    if not lod: colhull(m, SC, [Z0, 7, 12, 15.3, 17.3, 18.4, 18.95], 12)
    return finish(m, sooty((Z0,), 5.5), reach=2.2)
