"""Burnt airliner, tail section (z -19 .. -4.6): torn at the front, one tailplane broken."""
from wreck import *
K = 1.1; Y0 = 2.32; SC = section(K, Y0, 38.); Z0, Z1 = -19.0, -4.7; YF = 1.30; BH = -11.0
VIEWS = [((13, 2.6, 6), (0, 3.6, -11), 58), ((-13, 2.0, -26), (0, 4.4, -12), 58), ((2.5, 2.2, 1.5), (0, 2.5, -8), 58), ((-17, 2.2, -9), (0, 3.6, -11), 66), ((8.5, 2.2, -5.5), (2.3, 2.7, -7.4), 46), ((9, .9, -8), (0, 1.0, -12), 50)]
def make(lod):
    m = Model('air_tail', None, lod); sk = skinmat(SC, Z1 + 1., Z0, 'B'); T = tear(7.4, 1.15); B = curl(6.)
    Zs = rows2(Z0, Z1, .56 if not lod else 1.1); WZ = [z for z in np.arange(-5.9, -9.4, -.565)] + [z for z in np.arange(-11.5, -12.4, -.565)]
    RM = ringmat(sk, SC); WN = (WZ[0], Y0 + .50)
    dM, dO = pane(SC, [(-10.3 + a, Y0 + b, 1) for a, b in ((-.46, -.42), (.46, -.42), (.46, 1.36), (-.46, 1.36))], .14)
    cuts = [Cut(dM, dO, .07, ALU)] + wincuts(SC, WZ, Y0 + .50, (3, 8), rim=RM) + [ragged(SC, -7.4, Y0 + 2.3, -1, 2.3, 1.5, 34), ragged(SC, -8.6, Y0 - .5, 1, 1.0, .8, 32)]
    fuselage(m, SC, Zs, 72, sk, cuts, jag=(None, T), inner=PRIMER, T=.025, bend=B); structure(m, SC, BH, Z1 - .1, (False, True), seed=15, win=WN, hoops=lambda z: abs(z + 10.3) > .5, doors=[(SC.ang(-10.3, Y0 - .45), SC.ang(-10.3, Y0 + 1.4), -10.8, -9.8)]); petals(m, SC, Z1, 1, sk, 37, 9)
    windows(m, SC, WZ, Y0 + .50, .25, .36, panes=False, frame_m=RM)
    bulk(m, SC, BH, .06, CREAM, y0=YF - .1); m.box(.76, 1.95, .03, mat(0x26241f, .8), (-.1, YF + .98, BH + .02), b=.01)
    if not lod: # aft galley fronts on the bulkhead
        for i in range(4):
            for x in (.62, 1.0, -.82, -1.2): m.box(.35, .42, .06, ALU, (x, YF + .55 + i * .47, BH + .04), b=.012); m.box(.16, .025, .03, STEEL, (x, YF + .68 + i * .47, BH + .085), b=.006)
    deck(m, SC, YF, BH + .1, Z1 - .5, .05, FLOOR); floorbeams(m, SC, YF, BH + .2, Z1 - .1, seed=13); lining(m, SC, -9.7, Z1 - .8, YF, 23, .42, .4, win=WN); bins(m, SC, -9.6, Z1 - 1.4, YF, 1, -.8); bins(m, SC, -9.6, Z1 - 2.2, YF, -1, .0)
    for i, z in enumerate((-6.3, -7.25, -8.2, -9.1)):
        for s in (1, -1):
            if (i, s) in ((0, 1), (3, 1)): continue
            with m.at((s * 1.42 - (.25 if i == 0 else 0), YF + .02, z), (-.0, (-.4 if i == 0 else .05 * s) * (i < 2), 0)): old = m.lod; m.lod = m.lod or (1 if i > 1 else 0); seats(m, (0, 0, 0), n=3, c=0x35506a, seed=i * 5 + s + 9, burnt=True, lost=(0,) if i == 1 else ()); m.lod = old
    dangle(m, SC, Z1, 1, 35, 15); loom(m, [(.5, 4.7, -10), (.6, 4.4, -7), (.5, 3.9, -5.2), (.7, 2.6, -4.4), (.6, 1.9, -4.3)], 5, .06, 14)
    F, S2 = tailwings(Y0, K, 38 / 36); fins(m, SC, 'liner2', F, S2, None, (None, 3.1)); m.lathe([(.27, 0), (.26, .10), (.22, .10), (.20, -.3), (.001, -.3)][::-1], mat(0x2a2521, .7, .6), (0, Y0 + 1.69 * K, Z0 - .02), (0, math.pi, 0), seg=20, axis='z')
    [letters(m, 'MX-204', .6, but(sk, c=0x3a3a3c), onskin(SC, -10.9 if s < 0 else -12.1, Y0 + 1.25, s), SAIRA) for s in (1, -1)]
    if not lod:
        colhull(m, SC, [Z0 + .05, -15, -11.5, -8, Z1], 12); wingpart(m, F, 0, 5.9, 0, 1, COL, ns=1, nx=2)
        for s in m.sides(): wingpart(m, S2, .3, 5.9 if s > 0 else 3.2, 0, 1, COL, ns=1, nx=2)
    return finish(m, sooty((Z1,), 5.5), reach=2.2)
