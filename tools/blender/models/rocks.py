"""Boulders of unit radius for the rim of the arena and the scattered stones: layers r0..r4, all with the tiling rock texture."""
import numpy as np, bmesh, bpy
from mathutils import Vector, noise
from lib import *
VIEWS = [((7, 3.2, 7), (0, .1, 0), 40), ((2.5, .8, 5), (-1.2, .2, 0), 38)]
def rock(m, seed, squash, planes, tris):
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    N = r.normal(size=(planes, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; D = r.uniform(.60, .98, planes); off = Vector(r.random(3) * 50)
    for v in bm.verts:
        d = v.co.normalized(); n = np.array(d); k = N @ n; t = np.where(k > .05, D / np.maximum(k, .05), 9.); s = np.sort(t); q = min(1.12, s[0]); q -= .035 * max(0, 1 - (s[1] - s[0]) / .05) # worn edges
        p = d * q; w = noise.fractal(p * 1.1 + off, 1, 2, 4) * .10; led = (p.y * 3.1 + noise.noise(p * .9 + off) * 1.1) % 1; w += (.035 if led < .82 else -.05 * (1 - abs(led - .91) / .09)) - .02; rid = abs(noise.noise(p * 2.3 + off)); w -= max(0, .10 - rid) * .7; w += noise.fractal(p * 6 + off, 1, 2.1, 3) * .018
        c = d * (q + w); v.co = Vector((c.x, max(-.62, c.y * squash), c.z))
    if tris: # light versions keep the ledges of the full one
        me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / 5120; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); bm = bmesh.new(); bm.from_mesh(ev.to_mesh()); bpy.data.objects.remove(o)
    m.add(bm, mat(0xffffff, 1, 1, 0, 1, 'tex:rock', uv=.9))
def make(lod):
    out = {}
    for i, (sd, sq, pl) in enumerate([(3, .82, 13), (8, .66, 11), (21, 1.05, 12), (34, .5, 10), (55, .74, 16)]):
        for k, t in (('r', 0),) if not lod else (("r", 1500), ("s", 150)): m = Model('r', lod=0); rock(m, sd, sq, pl, t); L = m.build(ao=1., ground=-.35, rays=28, reach=.9); out[f'{k}{i}'] = L['tex:rock']
    return out
def placed(L): # contact sheet only
    A = []
    for i in range(5): d = dict(L[f'r{i}']); d['pos'] = d['pos'] + [(i - 2) * 2.3, .35, 0]; A.append(d)
    return {'tex:rock': {k: np.concatenate([a[k] for a in A]) for k in A[0] if k != 'fine'}, **{f'r{i}': {k: v[:3] if k != 'fine' else v for k, v in L[f'r{i}'].items()} for i in range(5)}}
