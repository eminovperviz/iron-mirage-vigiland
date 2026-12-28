"""Crashed ski-plane: a high-wing machine with two turboprops, 15 m long, 19 m span; one wing torn off behind the engine, propellers bent, nose in the snow. It lies as it stopped: origin on the ground under the cabin, nose at +z."""
from air import *
from snow import cap, lump, icicles, SNOW, hull
VIEWS = [((13, 4.2, 15), (0, 2, .5), 48), ((-13, 3.4, 9), (0, 2, 0), 50), ((9, 5, -15), (0, 2.2, -2), 46)]
SC = Sec(keys((7.0, .16), (6.9, .34), (6.4, .62), (5.6, .82), (4.8, .92), (3.8, .96), (-2.6, .96), (-4.4, .72), (-6.6, .34), (-8.0, .12)), keys((7.0, 1.42), (6.9, 1.52), (6.4, 1.70), (5.6, 1.92), (5.1, 2.08), (4.35, 2.74), (3.9, 2.86), (-2.6, 2.86), (-4.4, 2.76), (-6.6, 2.62), (-8.0, 2.52)),
         keys((7.0, 1.28), (4, 1.75), (-2.6, 1.8), (-8.0, 2.36)), keys((7.0, 1.14), (6.9, 1.02), (6.4, .86), (5.6, .76), (4, .72), (-2.6, .72), (-4.4, 1.12), (-6.6, 1.78), (-8.0, 2.18)), 3.0, 3.2)
def uvb(p, n, c): return SK.strip_uv('B', .06 + (8.2 - p[2]) * .044, clamp(.655 + (p[1] - .7) * .13, .65, .94))
WH = mat(0xf2efe6, .7, 0, 0, .8, 'skin:liner', uv=uvb); OR = but(WH, c=0xd24a1c); NAVY = mat(0x24384a, .5, .05, 0, .6); GLZ = mat(0x141d22, .05, 0, 0, .4, 'glass'); SKI = mat(0xc9ccca, .4, .4, 0, .9)
def wmat(W, c=0xf2efe6): return mat(c, .7, 0, 0, .8, 'skin:liner', uv=lambda p, n, k: (lambda q: SK.strip_uv('B', .08 + clamp(q.x / 10.) * .5, .93 - .26 * clamp((W.le(q.x) - q.z) / W.ch(q.x))))(W.I @ Vector((abs(p[0]) if W.mir else p[0], p[1], p[2]))))
def mk(*a, mir=True, **k): w = Wing(*a, mirror=mir, **k); w.mir = mir; return w
W = mk(9.5, 1.55, 1.98, keys((0, 2.92), (9.5, 3.18)), .15, camber=.02)
FIN = mk(2.7, keys((0, -5.5), (.7, -5.95), (2.7, -6.6)), keys((0, 2.4), (.7, 1.95), (2.7, 1.35)), 0, .11, Matrix.Translation((0, 2.5, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'fin', 0, mir=False)
TP = mk(3.1, -6.3, keys((0, 1.35), (3.1, 1.15)), 3.45, .11, None, 'wing', 0)
def prop(m, p, bent=0, a0=.3, n=3):
    with m.at(p):
        rev(m, [(.001, .42), (.10, .38), (.17, .20), (.19, 0), (.02, -.01)], mat(0xc9c6bc, .3, .5), 16)
        for k in range(n):
            with m.at((0, 0, .08), (0, 0, a0 + k * TAU / n)):
                L = lambda t: Vector((.10 * t * t * bent, lerp(.12, 1.28, t) - .25 * bent * t ** 3, -.75 * bent * t * t)); m.grid([[L(t) + Vector((q * lerp(.10, .13, min(1, t * 3)), 0, q * .10 * (1 - t))) for q in (-1, 1)] for t in np.linspace(0, .88, 3 if m.lod else 7)], mat(0x2c2e30, .45, .4, 0, .6), sub=0, thick=.03); m.grid([[L(t) + Vector((q * .13, 0, .01 * q)) for q in (-1, 1)] for t in (.88, 1)], mat(0xe0b030, .5), sub=0, thick=.03)
def nacelle(m, x, bent, a0):
    y = W.y(x) - .02; N = Sec(keys((3.25, .22), (3.0, .33), (2.0, .37), (.4, .34), (-.9, .10)), keys((3.25, y + .20), (3.0, y + .30), (2.0, y + .33), (-.9, y + .12)), y, keys((3.25, y - .24), (3.0, y - .40), (2.0, y - .44), (.4, y - .34), (-.9, y - .02)), 2.3, 2.3)
    m.grid([[N.p(z, a) + Vector((x, 0, 0)) for a in dirs(10 if m.lod else 18)] for z in (3.25, 3.15, 3.0, 2.5, 2.0, 1.2, .4, -.4, -.9)], OR, close_u=True, sub=0, flip=False); m.lathe([(.001, 0), (.22, 0)], BLACK, (x, y, 3.24), axis='z', seg=12)
    for s in (-1, 1): m.tube([(x + s * .30, y - .10, 2.6), (x + s * .46, y - .12, 2.45), (x + s * .50, y - .12, 2.15)], .085, mat(0x4a3a30, .7, .5), seg=8)
    prop(m, (x, y, 3.27), bent, a0); cap(m, .5, 2.2, .16, (x, y + .28, 1.9), seed=int(x * 3) + 9, edge=.2, step=.4)
def ski(m, p, r, l=2.7, w=.44):
    with m.at(p, r):
        m.grid([[(q * w * k, h, z * l / 2) for q in (-.5, .5)] for z, h, k in ((-1, .02, .8), (-.7, 0, 1), (.55, 0, 1), (.82, .10, .9), (.97, .30, .6))], SKI, sub=0, thick=.05); m.box(.12, .16, l * .5, SKI, (0, .10, -.1), b=.02); m.box(.16, .24, .4, STEEL, (0, .22, 0), b=.02)
def body(m):
    lod = m.lod; q = 2 if lod else 1; C = []
    def cut(P, r, s=None): M, o = pane(SC, P, r); C.append(Cut(M, o, .06, BLACK, GLZ, .2))
    T = lambda z, x: Vector((x, SC.mid(z) + (SC.top(z) - SC.mid(z)) * (1 - min(.999, abs(x) / SC.w(z)) ** SC.pt(z)) ** (1 / SC.pt(z)), z))
    for s in (-1, 1): cut([T(4.98, s * .05), T(4.93, s * .60), T(4.48, s * .55), T(4.46, s * .05)], .06); cut([(4.62, 2.02, s), (3.98, 1.98, s), (3.98, 2.48, s), (4.30, 2.47, s)], .06)
    door = [(-1.2, 1.02, -1), (-2.35, 1.02, -1), (-2.35, 2.5, -1), (-1.2, 2.5, -1)]; M, o = pane(SC, door, .10); C.append(Cut(M, o, .06, PRIMER, None, .3)) # the cargo door is gone
    Zs = sorted({7.0, 6.97, 6.9, 6.7, 6.4, -8.0} | set(rows2(6.0, 4.0, .28 * q)) | set(rows2(3.6, -2.6, .5 * q)) | set(rows2(-3, -7.6, .55 * q)))
    fuselage(m, SC, Zs, 40, WH, C, inner=mat(0x6d7468, .85, 0, 0, .7), T=.05, izs=(-3.4, 5.0), icut=C)
    deck(m, SC, .95, -3.2, 4.8, .06, mat(0x4e4a42, .9, 0, 0, .8), t=.03); bulk(m, SC, -3.35, .06, PRIMER, y0=.8, y1=2.8); bulk(m, SC, 5.0, .06, IRON, y0=.8, y1=2.0)
    for x in (-.42, .42): soft(m, .46, .14, .46, mat(0x5a3a28, .8), (x, 1.32, 4.1)); soft(m, .46, .66, .12, mat(0x5a3a28, .8), (x, 1.66, 3.85), (-.14, 0, 0))
    m.box(1.5, .3, .3, mat(0x2a2b2a, .7), (0, 1.92, 4.92), b=.05); lump(m, (-.5, .95, -1.7), (.75, .45, .8), 3)
    windows(m, SC, [3.0, 2.1, 1.2, .3, -.6], 1.98, .42, .44, frame_m=mat(0xd24a1c, .5), seed=6)
    for s in (1, -1): # orange nose, band and tail over the white, navy line below the windows
        for a, b, y0, y1, c, st in ((6.88, 5.05, None, None, OR, .3), (-3.0, -7.9, None, None, OR, .5), (5.0, -2.95, 1.48, 1.60, NAVY, .5)):
            Z = rows2(a, b, st * q); Y = lambda z: [lerp(SC.bot(z) + .004, SC.top(z) - .002, t) for t in ((0, .02, .08, .2, .35, .5, .65, .8, .92, .985, 1))] if y0 is None else [y0, (y0 + y1) / 2, y1]
            if y0 is None and s > 0: # goes all the way round
                m.grid([[SC.p(z, t, .012 if lod else .006) for t in dirs(20 if lod else 40)] for z in Z], c, close_u=True, sub=0, flip=True) if a < 0 else m.grid([[SC.p(z, t, .012 if lod else .006) for t in np.linspace(-math.pi / 2 - 2.2, -math.pi / 2 + 2.2, 14 if lod else 30)] for z in Z], c, sub=0, flip=True)
            elif y0: m.grid([[SC.at(z, y, s, .012 if lod else .006) for y in Y(z)] for z in Z], c, sub=0, flip=s > 0)
        letters(m, 'RESCUE', .38, NAVY, onskin(SC, 1.2, 2.44, s, .012), SAIRA, cut=.12); letters(m, 'R-27', .55, WH, onskin(SC, -4.1, 2.02, s, .014), RACING, cut=.12)
def make(lod):
    m = Model('skiplane', None, lod); up = Matrix.Translation((0, -.42, 0)) @ Matrix.Rotation(.075, 4, 'X') @ Matrix.Rotation(-.10, 4, 'Z') # nose down, leaning on the broken side
    if True: # built level; at the end everything is laid down, what lies on the ground was turned the other way before
        body(m); w, wo = wmat(W), wmat(W, 0xd24a1c)
        for s in m.sides():
            e = 9.4 if s > 0 else 3.9; J = (lambda x: .55 * n1(x * 9, 3) + .25 * n1(x * 25, 1)) if s < 0 else None
            wingpart(m, W, 0, e if s < 0 else 7.6, 0, .72, w, ns=4, nx=11, jag=J)
            if s > 0: wingpart(m, W, 7.6, 9.4, 0, .72, wo, ns=2, nx=11); wingpart(m, W, 5.6, 9.3, .735, 1, wo, ns=2, nx=4, rot=.25); wingpart(m, W, .95, 5.5, .735, 1, w, ns=2, nx=4, rot=.55, shift=.03)
            else: tornwing(m, W, 3.9, .7, seed=5, out=1.2); wingpart(m, W, .95, 3.4, .735, 1, w, ns=2, nx=4, rot=.95, shift=.05, drop=.03)
            solid(m, [[Vector((x, y, .75)) + Vector((-.45 * math.sin(a) * .04, .9 * math.sin(a) * .04, math.cos(a) * .14)) for a in dirs(8)] for x, y in ((.92, 1.0), (3.4, W.y(3.4) - .12))], WH) if s > 0 else m.tube([(.92, 1.0, .75), (1.5, .9, .8), (1.9, .55, .9)], .05, SKI, seg=6)
            nacelle(m, 2.75, 1 if s < 0 else .45, .3 if s > 0 else 1.1)
            wingpart(m, TP, .05, 3.0, 0, .6, w, ns=2, nx=8); wingpart(m, TP, .12, 3.0, .62, 1, wo, ns=2, nx=4, rot=.3)
        wingpart(m, FIN, 0, 2.7, 0, .62, wmat(FIN, 0xd24a1c), ns=4, nx=8); wingpart(m, FIN, .1, 2.6, .64, 1, wmat(FIN), ns=3, nx=4, rot=.3); beacon(m, (0, 5.25, -7.2))
        cap(m, 6.6, 1.35, .34, (4.6, 3.24, .82), (.10, 0, .027), seed=3, edge=.4, step=.6); cap(m, 1.35, 5.8, .34, (0, 2.80, .4), seed=5, edge=.45, step=.6, droop=.12); cap(m, 5.6, 1.1, .20, (0, 3.52, -6.95), seed=6, edge=.25, step=.6); cap(m, 1.0, 2.6, .22, (0, 2.68, -4.0), (.05, 0, 0), seed=7, edge=.3, step=.5, droop=.1)
        icicles(m, (1.2, 2.82, -.40), (7.4, 3.0, -.40), 18, 5, .45)
    # skis: one still on its leg, one flung away; the front wheel gave way
    down = frame(m, up.inverted()); down.__enter__(); m.tube([(.8, .55, .4), (1.45, .30, .45)], .08, SKI, seg=8); ski(m, (1.55, .06, .5), (0, .05, .06)); ski(m, (-4.6, .12, 3.4), (.25, .9, .5))
    # snow pushed up by nose and belly, the furrow's banks
    lump(m, (0, -.12, 7.0), (1.7, 1.15, 1.2), 4, 3); lump(m, (-1.3, -.15, 5.6), (1.2, .7, 1.9), 7, 3); lump(m, (1.2, -.15, 5.0), (.9, .5, 2.2), 2, 3); lump(m, (-1.5, -.12, 0), (1.3, .6, 4.2), 9, 3); lump(m, (1.0, -.12, -3), (.8, .35, 3.0), 12, 2)
    R = rng(4)
    for i in range(6 if lod else 14): a = R.uniform(0, 6.28); d = R.uniform(2.5, 6.5); m.box(R.uniform(.2, .8), .03, R.uniform(.2, .6), mat(R.choice((0xc8481c, 0xd8d4c8, 0x9aa0a2)), .5, .2), (-2.5 + math.cos(a) * d * .6, .08, 2 + math.sin(a) * d), (R.uniform(-.5, .5), a, R.uniform(-.5, .5)), b=0)
    if not lod:
        hull(m, [(x, y, z) for z, w_ in ((8, .6), (6.4, 1.7), (-3, 1.6)) for x, y in ((-w_, 0), (w_, 0), (0, 1.1))])
    down.__exit__(None, None, None)
    if not lod:
        colhull(m, SC, [6.95, 5.6, 4.4, 1, -2.6], 8); colhull(m, SC, [-2.6, -5, -7.9], 8)
        for s in m.sides(): wingpart(m, W, 0, 9.4 if s > 0 else 4.2, 0, 1, COL, ns=1, nx=3); m.cyl(.42, 4.0, COL, (2.75, 2.95, 1.2), axis='z', seg=8, b=0); wingpart(m, TP, 0, 3.0, 0, 1, COL, ns=1, nx=3)
        wingpart(m, FIN, 0, 2.7, 0, 1, COL, ns=1, nx=3)
    L = finish(m, reach=1.4); T = np.array(up)
    for v in L.values(): v['pos'] = v['pos'] @ T[:3, :3].T + T[:3, 3]; v['nor'] = v['nor'] @ T[:3, :3].T
    return L
