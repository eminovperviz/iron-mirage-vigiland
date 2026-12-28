"""A drift of snow, 5 m wide and 1.2 m high: steep at z = 0, where it lies against a wall, a fence or a barrier, long and shallow towards +z. Origin on the ground."""
from snow import *
VIEWS = [((4.6, 2.2, 6.0), (0, .5, 1), 46)]
def make(lod):
    m = Model('drift', None, lod); U = np.linspace(-.5, .5, 9 if lod else 17)
    m.grid([[(u * 5.4 * (1 - .10 * z / 3.4), max(-.35, h * (.82 + .55 * mnoise.noise(Vector((u * 4, z * .8, 7)))) * min(1, (max(0, .5 - abs(u)) * 3.4) ** .7 + .02) - .10), z + .5 * abs(u) * (z > 0)) for u in U] for z, h in ((-.62, -.3), (-.40, .35), (-.18, .95), (.08, 1.22), (.45, 1.18), (1.0, .85), (1.7, .48), (2.5, .20), (3.4, -.3))], SNOW, sub=0, flip=False)
    return m.build(rays=12, reach=.8)
