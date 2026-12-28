"""One bay of an avalanche barrier, 4.4 m wide and 3.4 m high: a rack of steel beams that leans on two struts. Falls when it is hit hard. Origin on the ground in the middle, the rack faces the slope at +z."""
from snow import *
VIEWS = [((4.6, 2.2, 6.0), (0, 1.5, 0), 46), ((-4.6, 2.0, -5.4), (0, 1.5, 0), 46)]
def make(lod):
    m = Model('avabar', None, lod); S = pm(0x8b6a4a, 1.6); D = tex('rustmetal', 0xa9826a, 1.6); a = -.30; up = lambda t: Vector((0, .1 + t * 3.3 * math.cos(a), .75 + math.sin(a) * t * 3.3)) # leans away from the slope
    for x in (-1.45, 1.45):
        bar(m, up(0) + Vector((x, 0, -.12)), up(1.02) + Vector((x, 0, -.12)), .14, .20, S); bar(m, (x, 0, -1.75), up(.72) + Vector((x, 0, -.2)), .13, .16, D); bar(m, (x, .12, -1.75), (x, .12, .7), .10, .14, D); m.box(.5, .24, .5, CONC, (x, .06, -1.75), b=.03); m.box(.55, .30, .55, CONC, (x, .06, .68), b=.03)
    for i in range(7): t = .10 + i * .145; bar(m, up(t) + Vector((-2.2, 0, .04)), up(t) + Vector((2.2, 0, .04)), .10, .20, S if i % 3 else D); cap(m, 4.3, .17, .10, up(t) + Vector((0, .09, .05)), seed=i, edge=.07, step=.7) if not lod or i > 4 else None
    return m.build(rays=16, reach=1.)
