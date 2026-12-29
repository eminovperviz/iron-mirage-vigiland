"""python pines.py - renders what grows in the snow to the card atlas assets/tex/pines.webp (RGBA, 4 cells across): frosted grass, dwarf pine, a bough of a pine from above with its foot below, a whole pine from the side.
The trees up close are put together from the bough by js/maps/whiteout.js, the whole one stands for them far away. The heaps of snow on them take their white from the middle of the bough."""
import math, os
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix, noise
import lib, plants as P
from plants import U, rv, mixc, hx, stick, leaf
SNOWC = hx(0xf4f8fc); R = P.r
def heap(p, s, seed=0, axis=Vector((0, 0, 1)), n=2):
    """A lump of snow on the side of p that axis points to."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); q = Vector((0, 0, 1)).rotation_difference(axis).to_matrix(); i = len(P.V); o = Vector((seed * 3.1, seed * 1.7, 0))
    for v in bm.verts: c = v.co * (1 + .28 * noise.noise(v.co * 1.6 + o)); c = Vector((c.x * s[0], c.y * s[1], max(-.15, c.z) * s[2])); P.V.append(p + q @ c); P.C.append(mixc(SNOWC, hx(0xdfe9f2), U(0, 1)))
    P.F.extend([tuple(i + v.index for v in f.verts) for f in bm.faces]); bm.free()
def frost(c, k): return mixc(c, hx(0xe6eef5), k)
def grass():
    for i in range(190):
        a = U(0, 6.28); q = abs(R.normal()) * .10; p = Vector((math.cos(a) * q, math.sin(a) * q, 0)); d = Vector((math.cos(a) * U(.05, .8), math.sin(a) * U(.05, .8), 1)).normalized(); l = U(.35, .95); w = U(.004, .007); c = frost(mixc(hx(0x9a8a5e), hx(0xd8c795), U(0, 1)), U(.25, .75)); prev = p; n = 5
        for k in range(1, n + 1): t = k / n; e = p + d * l * t + Vector((0, 0, -.30)) * t ** 3 * l * d.xy.length; stick(prev, e, w * (1.05 - t * .8), w * (1.05 - (t + 1 / n) * .8) if k < n else .001, frost(c, t * .4)); prev = e
        if i % 5 == 0: [leaf(prev - d * .10 * U(0, 1), (d + rv() * .5).normalized(), rv(), .03, .006, hx(0xf0f4f8)) for j in range(12)]
def needles(p, d, n, l, c0=0x16302a, c1=0x47684c, w=.0021, spread=.9):
    for j in range(n): leaf(p + d * U(0, l), (d * U(.35, .9) + rv() * spread).normalized(), rv(), U(.030, .058), w, mixc(mixc(hx(c0), hx(c1), U(0, 1)), hx(0xdce8ee), .55 * (U(0, 1) < .10)))
def dwarf():
    bark = lambda: mixc(hx(0x3a2c22), hx(0x6d5a48), U(0, 1))
    def tip(p, d, l):
        needles(p - d * .12, d, 110, .16, w=.0028)
        if U(0, 1) < .8: heap(p + Vector((0, 0, .015)), (U(.045, .09), U(.045, .08), U(.025, .05)), U(0, 90), n=2)
    for i in range(13): a = i * 2.4; P.branch(Vector((0, 0, 0)), Vector((math.cos(a) * U(.5, 1.5), math.sin(a) * U(.5, 1.5), 1)).normalized(), U(.19, .27), .014, 2, tip, bark)
def bough(up, dens=1., snow=1.):
    """A branch 1 long from the origin along +z, flat in x-z; up = the side that carries the snow."""
    prev = Vector((0, 0, 0)); K = 13
    for k in range(1, K + 1):
        t = k / K; e = Vector((.02 * math.sin(k * 1.3), 0, t)); stick(prev, e, .012 * (1.1 - t), .012 * (1.1 - t - .08) + .001, hx(0x4a382a)); needles(prev, (e - prev).normalized(), int(90 * dens), .1)
        if k < K:
            for s in (-1, 1): # side twigs, the longest a third of the way out
                l = .50 * math.sin(math.pi * min(1, .22 + t * .80)) ** .8 * U(.85, 1.1); d = Vector((s * U(.78, .95), U(-.12, .12), U(.45, .75))).normalized(); q = prev + (e - prev) * U(0, 1); f = q + d * l; stick(q, f, .006, .002, hx(0x5a4634)); needles(q, d, int(330 * dens * l / .4), l * 1.02)
                for j in range(2): g = q + d * l * (.4 + .3 * j); d2 = (d + Vector((-s * .9, 0, .7)) * (1 if j else -.35)).normalized(); needles(g, d2, int(110 * dens), l * .36)
                for j in range(int(6 * snow)): g = q + d * l * U(.1, .92); heap(g + up * .020, (U(.022, .055), U(.022, .05), U(.016, .03)), U(0, 90), up, 1 if snow < 1.2 else 2)
        if snow and k < K: heap(e + up * .026, (U(.045, .075), U(.045, .07), U(.028, .045)), U(0, 90), up, 1 if snow < 1.2 else 2)
        prev = e
def scene(objs, s, out, z0=0.):
    m = bpy.data.materials.new('p'); m.use_nodes = True; nt = m.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .15; nt.links.new(a.outputs[0], b.inputs['Base Color']); sc = bpy.context.scene
    for me, M in objs:
        if not me.materials: me.materials.append(m)
        o = bpy.data.objects.new('p', me); o.matrix_world = M; sc.collection.objects.link(o)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .80
    su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 1.2; su.data.angle = .6; su.rotation_euler = (.6, .2, 0); sc.collection.objects.link(su); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = s; cam.location = (0, -20, z0 + s / 2 - s * .004); cam.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(cam); sc.camera = cam; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
def mesh(f, *a, **k):
    P.V.clear(); P.F.clear(); P.C.clear(); f(*a, **k); me = bpy.data.meshes.new('p'); me.from_pydata(P.V, [], P.F); me.shade_smooth(); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.array(P.C), np.ones((len(P.C), 1))], 1).astype('f').ravel()); print(getattr(f, '__name__', f), len(P.F)); return me
def tree(out):
    """A pine 1 high and .5 wide, grown like the one in js/maps/whiteout.js."""
    lib.reset(); B = [mesh(bough, Vector((0, -1, 0)), .40, 1.15) for _ in range(3)]; H = [mesh(lambda k=k: heap(Vector((0, 0, 0)), (1, 1, 1), k, n=3)) for k in range(4)]; O = []; n = 14; turn = 0 # snow on the side that is up once the bough lies down
    for i in range(n):
        t = i / (n - 1); y = .13 + .83 * t ** .82; L = (.235 * (1 - t) ** .78 + .035) * (1 if i % 2 else .90); k = round(8.4 - 4 * t); turn += 2.1
        for j in range(k):
            a = turn + (j + U(0, .4)) / k * math.tau; fall = .42 - .85 * t * t + U(-.12, .12); l = L * U(.9, 1.15); T = Matrix.Translation((0, 0, y)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-math.atan(fall), 4, 'X')
            O.append((B[(i + j) % 3], T @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Diagonal((l * U(1.05, 1.25), l * 1.6, l, 1))))
            for q, s in ((.35, .30), (.62, .30), (.86, .20)): O.append((H[(i + j) % 4], T @ Matrix.Translation((U(-.06, .06) * l, q * l, .03 * l)) @ Matrix.Rotation(U(0, 6), 4, 'Z') @ Matrix.Diagonal((s * l, s * l, .13 * l, 1))))
    def trunk(): stick(Vector((0, 0, 0)), Vector((0, 0, .97)), .019, .003, hx(0x4a382c))
    O.append((mesh(trunk), Matrix.Identity(4))); scene(O, 1.02, out)
def one(f, out):
    lib.reset(); me = mesh(f); V = np.array(P.V); s = max(V[:, 2].max(), np.abs(V[:, 0]).max() * 2) * 1.03; print('card', round(s, 2), 'm'); scene([(me, Matrix.Identity(4))], s, out)
def branch_(): bough(Vector((0, -1, 0)), 1., 1.4)
if __name__ == '__main__':
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    T = os.environ.get('SHOTS', '/tmp'); A = Image.new('RGBA', (4096, 1024)); ONLY = os.environ.get('ONLY', '0123')
    for i, f in enumerate((lambda o: one(grass, o), lambda o: one(dwarf, o), lambda o: one(branch_, o), tree)):
        p = f'{T}/pine{i}.png'
        if str(i) in ONLY: f(p)
        q = np.asarray(Image.open(p).convert('RGBA')).copy()
        m = q[..., 3] > 100; k = distance_transform_edt(~m, return_indices=True)[1]; q[..., :3] = q[..., :3][k[0], k[1]] # colour bleeds under the transparent texels, so edges stay clean
        A.paste(Image.fromarray(q), (i * 1024, 0))
    A.resize((2048, 512), Image.LANCZOS).save(os.path.join(lib.ROOT, 'assets', 'tex', 'pines.webp'), quality=88, alpha_quality=92, exact=True, method=5)
    bg = Image.new('RGBA', (2048, 512), (120, 135, 150, 255)); bg.alpha_composite(A.resize((2048, 512))); bg.convert('RGB').save(f'{T}/pines.jpg', quality=88)
