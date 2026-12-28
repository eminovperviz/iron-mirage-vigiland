"""Weather radar: a ball of white triangles, 9.4 m across, on a round concrete house with a gallery. 13.5 m high. Origin on the ground in the middle, door at +z."""
from snow import *
VIEWS = [((13, 5, 19), (0, 6.2, 0), 46), ((-9, 2.2, 13), (0, 5.4, 0), 50)]
R0, H0, RB, CY = 3.7, 4.4, 4.7, 8.55
SKIN = mat(0xdfe4e6, .45, .02, 0, .35); RIB = mat(0x9fabb2, .5, .1, 0, .3)
def make(lod):
    m = Model('radome', None, lod); n = 24
    m.lathe([(R0 + .25, 0), (R0 + .25, .5), (R0, .55), (R0, H0), (R0 + .12, H0), (R0 + .12, H0 + .3), (R0 - .4, H0 + .32), (R0 - .4, H0 + .75), (0, H0 + .75)], CONC, seg=48)
    for i in range(12): # pilasters
        a = (i + .5) / 12 * TAU; m.box(.34, H0 - .5, .22, CONC, (math.sin(a) * (R0 + .06), H0 / 2 + .25, math.cos(a) * (R0 + .06)), (0, a, 0), b=.03)
        if i % 3 == 1:
            b = i / 12 * TAU + TAU / 24 * 2
            with m.at((math.sin(b) * R0 * .985, 0, math.cos(b) * R0 * .985), (0, b, 0)): lit(m, 0, 2.0, 1.0, .9, .06, seed=i, frame=0x46525a)
    with m.at((0, 0, R0 * .99)): bx(m, 1.35, 2.35, .24, CONC, (0, 1.17, .03)); bx(m, 1.05, 2.1, .1, pm(0xb8542c), (0, 1.05, .12)); quad(m, [(-.25, 1.45, .18), (.25, 1.45, .18), (.25, 1.8, .18), (-.25, 1.8, .18)], LITW); bulkhead(m, (0, 2.6, .10)); bx(m, 1.9, .12, 1.0, CONC, (0, 2.95, .4)); cap(m, 1.9, 1.0, .22, (0, 3.0, .42), seed=7, edge=.25, step=.4); icicles(m, (-.9, 2.92, .88), (.9, 2.92, .88), 8, 4, .3)
    # gallery
    y = H0 + .3; m.lathe([(R0 + .1, y - .12), (R0 + 1.15, y - .12), (R0 + 1.15, y), (R0 - .3, y)], mat(0x5a6266, .6, .5), seg=48); P = [(math.sin(a) * (R0 + 1.08), y, math.cos(a) * (R0 + 1.08)) for a in [i / n * TAU for i in range(n)]]; railing(m, P, 1.05, 1.6, GALV, .022, closed=True, kick=False)
    for i in range(12): a = (i + .5) / 12 * TAU; q = lambda r, h: (math.sin(a) * r, h, math.cos(a) * r); bar(m, q(R0, y - 1.0), q(R0 + 1.0, y - .12), .08, .10, GALV)
    m.grid([[(math.sin(i / 40 * TAU) * r, y + h * (1 + .3 * mnoise.noise(Vector((math.sin(i / 40 * TAU) * 3, math.cos(i / 40 * TAU) * 3, 0)))), math.cos(i / 40 * TAU) * r) for i in range(40)] for r, h in ((R0 + .98, 0), (R0 + .9, .13), (R0 + .5, .22), (R0 - .1, .34), (R0 - .4, .42))], SNOW, close_u=True, sub=0)
    icicles(m, (-R0 - .7, y - .12, R0 * .5), (R0 * .3, y - .12, R0 + 1.05), 10, 6, .5)
    # the ball: flat triangles with ribs, cut off below
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2 if lod else 3, radius=RB); bm.transform(Matrix.Rotation(.3, 4, 'X') @ Matrix.Rotation(.4, 4, 'Z')); low = H0 + .45 - CY
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, low, 0), plane_no=(0, 1, 0), clear_inner=True); E = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges]; bm.normal_update()
    if not lod:
        for a, b in E:
            u, v = Vector(a) * 1.004, Vector(b) * 1.004; c = Vector((0, CY, 0)); L = (v - u).length
            if L > .1: k = (v - u).normalized().cross(u.normalized()) * .035; quad(m, [u - k + c, v - k + c, v + k + c, u + k + c], RIB)
    bmesh.ops.split_edges(bm, edges=bm.edges[:]); m.add(bm, SKIN, (0, CY, 0)) # split: every triangle stays flat
    k = 5 if lod else 9; m.grid([[(math.sin(i / 32 * TAU) * r, CY + (RB ** 2 - r * r) ** .5 + h * (1 + .25 * mnoise.noise(Vector((math.sin(i / 32 * TAU) * 2, r, math.cos(i / 32 * TAU) * 2)))), math.cos(i / 32 * TAU) * r) for i in range(32)] for r, h in ((RB * .66 * (1 - j / (k - 1)) + .001, .30 * min(1, j / 1.6) - .03) for j in range(k))], SNOW, close_u=True, sub=0)
    m.tube([(0, CY + RB, 0), (0, CY + RB + 1.3, 0)], .03, IRON, seg=6); m.sph(.12, mat(0xd01208, .2, 0, 4, 0), (0, CY + RB + 1.35, 0), seg=10)
    m.grid([[(math.sin(i / 32 * TAU) * r, h * (1 + .6 * mnoise.noise(Vector((math.sin(i / 32 * TAU) * 1.5, 4, math.cos(i / 32 * TAU) * 1.5)))), math.cos(i / 32 * TAU) * r) for i in range(3, 30)] for r, h in ((R0 + 2.4, -.1), (R0 + 1.5, .2), (R0 + .7, .75), (R0 + .2, 1.1))], SNOW, sub=0)
    hull(m, [(math.sin(i / 14 * TAU) * r, h, math.cos(i / 14 * TAU) * r) for i in range(14) for r, h in ((R0 + .25, 0), (R0 + .1, H0 + .3))]); hull(m, [(math.sin(i / 14 * TAU) * r, h, math.cos(i / 14 * TAU) * r) for i in range(14) for r, h in ((R0 + 1.1, H0 + .15), (R0 + 1.1, H0 + .4), (RB, CY), (RB * .7, CY + RB * .7), (0, CY + RB))])
    return m.build(rays=20, reach=2.)
