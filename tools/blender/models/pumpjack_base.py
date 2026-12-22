"""Pumpjack base, see jack.py for the pivots and the linkage."""
from jack import *
VIEWS = [((7, 2.2, 8), (0, 2.8, 0), 48), ((-6, 1.8, -8), (0, 2.8, -.6), 46)]
def make(lod): m = Model('pumpjack_base', None, lod); base(m); return m.build(ground=0., rays=24)
