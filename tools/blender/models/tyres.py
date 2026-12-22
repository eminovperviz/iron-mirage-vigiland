"""One worn tyre lying flat: radius .5, height .31, underside at y = 0. Stack step .31."""
from build_parts import *
VIEWS = [((1.1, .8, 1.4), (0, .15, 0), 40), ((.5, 1.3, .6), (0, .15, 0), 44)]
def make(lod): m = Model('tyres', None, lod); tyre(m, .5, .31, 0, 22); m.cyl(.5, .31, COL, (0, .155, 0), seg=12, b=0); return m.build(rays=32)
