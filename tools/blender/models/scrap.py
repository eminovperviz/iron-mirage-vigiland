"""Heap of aircraft scrap, about 4.6 x 3.6 m and 1.9 high. Origin on the ground in the middle."""
from build_parts import *
VIEWS = [((3.6, 1.7, 4.2), (0, .55, 0), 48), ((-4.0, 1.9, -3.4), (0, .55, 0), 48), ((-1.2, 1.3, 3.6), (-.3, .6, 0), 50)]
AL = mat(0xaeb2b0, .42, .9, 0, 1.2); ALD = mat(0x7f8684, .5, .8, 0, 1.2); ZN = mat(0x8a9a5c, .7, .2, 0, 1); OL = pm(0xb4b89a, 2.); WH = pm(0xf0ece0, 2.); BL = pm(0x5f8fae, 2.); RDP = pm(0xc8503a, 2.); RB = RUBBER
def panel(m, R, w, h, p, r, front, bend=.25, curve=.0, ribs=3, torn=True):
    """Skin panel with frames on the back, a rolled torn edge and rivet lines."""
    lod = m.lod; nu, nv = (4, 3) if lod else (8, 6); a, b, c = R.uniform(0, 6), R.uniform(0, 6), R.uniform(-1, 1)
    def f(u, v):
        x, y = (u - .5) * w, (v - .5) * h; z = curve * (1 - (2 * u - 1) ** 2) + bend * max(0, u - .62) ** 2 * 5 * (1 + c * v) - bend * .8 * max(0, .25 - v) ** 2 * 6 + .015 * math.sin(u * 7 + a) * math.sin(v * 6 + b)
        if torn: y += .06 * h * math.sin(u * 13 + a) * max(0, v - .8) * 5; x += .05 * w * math.sin(v * 11 + b) * max(0, u - .85) * 6.6
        return x, y, z
    with m.at(p, r):
        sheet(m, f, nu, nv, front, ZN, .014)
        for i in range(ribs):
            v = (i + .6) / (ribs + .1); P = [Vector(f(u, v)) - Vector((0, 0, .035)) for u in np.linspace(.02, .9, 3 if lod else 5)]
            for q, s in zip(P, P[1:]): bar(m, q, s, .022, .06, ZN)
            if not lod: [m.cyl(.007, .006, AL, Vector(f(u, v)) + Vector((0, 0, .004)), axis='z', seg=5, b=0) for u in np.linspace(.04, .94, 5)]
        if not lod: [bar(m, Vector(f(u, .04)) - Vector((0, 0, .03)), Vector(f(u, .74)) - Vector((0, 0, .03)), .02, .045, ZN) for u in (.2, .6)]
def make(lod):
    m = Model('scrap', None, lod); R = random.Random(21)
    panel(m, R, 3.4, 1.35, (.1, .10, .25), (-1.50, .04, .22), WH, .10, .05, 4); panel(m, R, 2.0, 1.2, (-1.1, .09, -.9), (-1.52, .02, -.5), OL, .16)
    # fuselage barrel section: half ring with frames and window cut-outs, leaning
    with m.at((-.55, .10, -.35), (.0, .35, .22)):
        r = .95; N = 8 if lod else 18
        for j, (z0, z1) in enumerate(((-.9, -.3), (-.3, .3), (.3, .9))):
            f = lambda u, v, z0=z0, z1=z1: (math.cos(.05 + u * 2.7) * r, math.sin(.05 + u * 2.7) * r, lerp(z1, z0, v) + (.05 * math.sin(u * 21) if j == 2 and v < .1 else 0)); sheet(m, lambda u, v: f(1 - u, v), N, 1, WH if j != 1 else BL, ZN, .016)
        for z in (-.88, -.3, .3, .84): P = [(math.cos(a) * (r - .06), math.sin(a) * (r - .06), z) for a in np.linspace(.05, 2.75, N // 2 + 1)]; [bar(m, a, b, .03, .07, ZN, (a[0], a[1], 0)) for a, b in zip(P, P[1:])]
        for a in (.5, 1.1, 1.7, 2.3): bar(m, (math.cos(a) * (r - .035), math.sin(a) * (r - .035), -.9), (math.cos(a) * (r - .035), math.sin(a) * (r - .035), .88), .03, .03, ZN)
        for z in (-.6, 0, .6): # windows
            with m.at((math.cos(.72) * (r + .006), math.sin(.72) * (r + .006), z), (0, math.pi / 2, .72)): q = [(.10 * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), .15 * math.copysign(abs(math.sin(t)) ** .6, math.sin(t))) for t in np.arange(12) * TAU / 12]; m.plate([(1.25 * x, 1.2 * y) for x, y in q], .018, AL, b=0); m.plate(q, .022, GAP, b=0)
    panel(m, R, 1.6, .95, (-.05, .30, 1.30), (-1.12, -.25, .10), RDP, .25); panel(m, R, 1.5, .9, (.55, .95, -.55), (-1.25, -.4, .25), OL, .22); panel(m, R, 1.3, .9, (-1.75, .36, .55), (-.8, -1.0, .1), AL, .2); panel(m, R, 1.1, .8, (1.75, .30, -.75), (-1.3, 1.1, 0), WH, .25)
    # rudder standing in the heap
    with m.at((.35, .25, -.15), (-.18, -.5, -.34)):
        m.plate([(-.42, 0), (.40, .05), (.34, 1.25), (.10, 1.58), (-.16, 1.52)], .09, WH, b=.03); m.plate([(-.36, .55), (.375, .57), (.36, .85), (-.29, .83)], .095, RDP, b=0); [m.box(.70 - i * .06, .012, .098, ALD, (0, .22 + i * .30, 0), b=0) for i in range(4)] if not lod else None; [m.cyl(.03, .12, ALD, (-.40 + y * .17, y, 0), seg=7) for y in (.15, .7, 1.3)]
    # engine cowling ring with a bent propeller
    with m.at((1.12, .50, .15), (-.30, .55, .2)):
        m.lathe([(.33, -.30), (.42, -.28), (.46, -.05), (.45, .15), (.40, .28), (.34, .30), (.31, .22), (.36, .05), (.33, -.28)], ALD, seg=24, axis='z'); m.lathe([(.001, .30), (.06, .29), (.09, .20), (.10, .05), (.001, .05)], AL, seg=14, axis='z')
        for k in range(5): a = k * TAU / 5; m.cyl(.065, .22, IRON, (math.cos(a) * .20, math.sin(a) * .20, 0), (0, 0, a - math.pi / 2), seg=9); 
        for k in range(3):
            a = k * TAU / 3 + .4; bnd = (.5, .1, .8)[k]; W = [(.05, .05), (.25, .075), (.5, .08), (.8, .07), (1.0, .035)]
            fr = lambda u, v, a=a, bnd=bnd: (lambda s, w, z: (math.cos(a) * s - math.sin(a) * w, math.sin(a) * s + math.cos(a) * w, .20 + z))(u * .98 * (1 - bnd * .25 * u), (v - .5) * 2 * float(np.interp(u, [w[0] for w in W], [w[1] for w in W])), -bnd * .5 * u ** 3 + (v - .5) * .08 * (1 - u)); sheet(m, fr, 3 if lod else 7, 1, IRON, IRON, .018); 
    # seats, wheel, tubes, struts, wire
    for p, r, c in (((-1.35, .34, 1.15), (.35, -.5, .15), 0x4a5a48), ((-1.75, .28, -.75), (-1.2, 2.2, .1), 0x6a3a2a)):
        with m.at(p, r): S = mat(c, .85, 0, 0, 1); bx(m, .46, .11, .46, S, (0, .0, 0), b=.04, seg=2); bx(m, .46, .62, .11, S, (0, .34, -.22), (-.12, 0, 0), b=.04, seg=2); [bar(m, (s * .20, -.05, .18), (s * .20, -.30, -.15), .025, .025, ALD) for s in (-1, 1)]; [m.tube([(s * .24, .05, -.18), (s * .25, .22, -.18), (s * .25, .22, .14)], .014, ALD, seg=5, straight=True) for s in (-1, 1)]; m.box(.06, .008, .5, mat(0xb8a878, .8), (.05, .06, .0), (0, .3, 0), b=0) if not lod else None
    tyre(m, .33, .16, 0, 0, p=(1.95, .18, .85), rot=(.35, 0, .25), seg=20); m.lathe([(.18, .02), (.19, .14), (.10, .11), (.05, .15), (.001, .15)], ALD, (1.95, .18, .85), (.35, 0, .25), seg=14)
    for a, b, r in (((-2.2, .06, .3), (-.2, .75, 1.2), .03), ((1.9, .05, -1.4), (-.2, 1.15, -.5), .035), ((-.8, .05, -1.6), (1.2, .55, -1.1), .022), ((.2, .05, 1.7), (1.9, .5, 1.1), .025), ((-2.3, .05, -.3), (-1.5, 1.1, -.5), .02)): m.tube([a, b], r, R.choice((ALD, IRON, COPPER)), seg=7)
    for _ in range(3 if lod else 9): x, z = R.uniform(-2.2, 2.2), R.uniform(-1.6, 1.6); bar(m, (x, .08, z), (x + R.uniform(-.6, .6), .12 + R.uniform(0, .25), z + R.uniform(-.5, .5)), .05, .012, R.choice((AL, ZN, ALD)))
    if not lod:
        for k in range(4): c = Vector((R.uniform(-1, 1.6), .7, R.uniform(.2, 1.2))); m.tube([c, c + Vector((R.uniform(.1, .4), .2, .2)), c + Vector((R.uniform(.2, .6), -.25, .4)), c + Vector((R.uniform(.2, .8), -.62, .6))], .009, R.choice((BLACK, mat(0xb03a22, .6), mat(0x3a5a8a, .6))), seg=4)
        litter(m, R, 26, (-2.4, -1.8, 2.4, 1.9), (0x8c9290, 0x8a9a5c, 0xb8bcb8), (.03, .12))
    hull(m, [(-2.0, 0, -1.3), (2.1, 0, -1.3), (2.1, 0, 1.3), (-2.0, 0, 1.3), (-1.3, 1.0, -.8), (.9, 1.2, -.7), (1.2, .8, .7), (-1.2, .9, .5)]); return m.build(rays=30)
