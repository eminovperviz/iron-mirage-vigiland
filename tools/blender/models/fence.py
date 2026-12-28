"""One bay of a snow fence, 4 m long and 1.55 m high: weathered boards on three leaning posts. Breaks; its drift is a model of its own (drift.py). Origin on the ground in the middle, boards along x, windward side +z."""
from snow import *
VIEWS = [((3.2, 1.5, 3.6), (0, .7, 0), 46), ((-3.0, 1.7, -3.4), (0, .7, 0), 46)]
def make(lod):
    m = Model('fence', None, lod); R = random.Random(8); B = [tex('planks', c, 1.3) for c in OLD]; P = tex('planks', 0x9a8c78, 1.3, uv=swap(1.3))
    for x in (-1.8, 0, 1.8): bx(m, .11, 1.62, .10, P, (x, .74, -.07), (0, 0, R.uniform(-.03, .03)), b=.01); bar(m, (x, .05, -.85), (x, 1.05, -.12), .07, .08, P) if not lod else bar(m, (x, .05, -.85), (x, 1.05, -.12), .06, .06, P)
    for i, y in enumerate((.32, .58, .84, 1.10, 1.36)):
        l, o = (4.0, 0) if i != 3 else (2.5, -.75); bx(m, l, .17, .032, B[i % 3], (o, y, 0), (0, 0, R.uniform(-.014, .014)), b=.004)
        if i == 3: bx(m, 1.1, .17, .032, B[1], (1.52, y - .10, .02), (.1, .1, -.24), b=.004) # a broken board
    cap(m, 3.96, .09, .12, (0, 1.44, 0), seed=3, edge=.05, step=.5); cap(m, 2.4, .06, .05, (-.75, 1.18, .02), seed=4, edge=.03, step=.6) if not lod else None
    return m.build(rays=16, reach=.8)
