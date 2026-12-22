"""python plants.py - renders real 3D desert plants to the card atlas assets/tex/plants.webp (RGBA, 4 cells across) : grass, sage, creosote, tumbleweed."""
import math, os, sys
import numpy as np, bpy
from mathutils import Vector, Matrix
import lib
r = np.random.default_rng(4); V = []; F = []; C = []
def leaf(p, d, n, l, w, c, bend=0.):
    s = d.cross(n).normalized() * w; i = len(V); q = p + d * l * .5 + n * bend * l * .3; e = p + d * l + n * bend * l; V.extend([p - s * .35, p + s * .35, q + s, q - s, e]); F.extend([(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]); C.extend([c] * 5)
def stick(a, b, w0, w1, c):
    d = (b - a).normalized(); n = d.orthogonal().normalized(); t = d.cross(n); i = len(V)
    for k in range(4): x = n * math.cos(k * math.pi / 2) + t * math.sin(k * math.pi / 2); V.extend([a + x * w0, b + x * w1]); C.extend([c, c])
    F.extend([(i + k * 2, i + (k * 2 + 2) % 8, i + (k * 2 + 3) % 8, i + k * 2 + 1) for k in range(4)])
rv = lambda: Vector(r.normal(size=3)).normalized(); U = lambda a, b: float(r.uniform(a, b)); mixc = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)); hx = lambda h: tuple(lib.lin(h))
def grass():
    for i in range(420):
        a = U(0, 6.28); q = abs(r.normal()) * .07; p = Vector((math.cos(a) * q, math.sin(a) * q, 0)); d = Vector((math.cos(a) * U(.05, .75), math.sin(a) * U(.05, .75), 1)).normalized(); l = U(.35, .98); w = U(.0022, .0045); c = mixc(hx(0x8f7f4a), hx(0xe2cf94), U(0, 1)); c = mixc(c, hx(0x7a8448), .5 * (U(0, 1) < .25)); g = Vector((d.x, d.y, 0)) * .32; n = 6; prev = p
        for k in range(1, n + 1): t = k / n; e = p + d * l * t + g * t * t * l + Vector((0, 0, -.28)) * t ** 3 * l * (d.xy.length); stick(prev, e, w * (1.05 - t * .8), w * (1.05 - (t + 1 / n) * .8) if k < n else .0004, c); prev = e
        if i % 9 == 0:
            for j in range(16): leaf(prev - (d * .10) * U(0, 1), (d + rv() * .5).normalized(), rv(), .022, .0035, mixc(c, hx(0xf0dfae), .6))
def branch(p, d, l, w, dep, tip, bark):
    e = p; dd = d.copy(); n = 3
    for k in range(n): dd = (dd + rv() * .16 + Vector((0, 0, .05))).normalized(); q = e + dd * l / n; stick(e, q, w * (1 - k / n * .35), w * (1 - (k + 1) / n * .35), bark()); e = q
    if dep == 0: tip(e, dd, l); return
    for k in range(3 if dep > 1 else 4): branch(e, (dd + rv() * .62).normalized(), l * U(.62, .85), w * .62, dep - 1, tip, bark)
    if dep < 3: tip(e, dd, l)
def sage():
    bark = lambda: mixc(hx(0x5a4a3a), hx(0x8d7c68), U(0, 1))
    def tip(p, d, l):
        for j in range(34): q = p - d * U(-.01, .07); leaf(q, (d * .8 + rv() * .7).normalized(), rv(), U(.018, .034), U(.0028, .005), mixc(hx(0x66705a), hx(0xa7ad8c), U(0, 1)), .2)
    for i in range(15): a = i * 2.4; branch(Vector((0, 0, 0)), Vector((math.cos(a) * U(.4, 1.25), math.sin(a) * U(.4, 1.25), 1)).normalized(), U(.17, .24), .011, 2, tip, bark)
def creosote():
    bark = lambda: mixc(hx(0x4a4038), hx(0x7d6f5f), U(0, 1))
    def tip(p, d, l):
        for j in range(30): q = p - d * U(-.02, .08); leaf(q, (d * .4 + rv()).normalized(), rv(), U(.012, .022), U(.004, .0065), mixc(hx(0x4c5a26), hx(0x93984a), U(0, 1)), .1)
    for i in range(11): a = i * 2.4; branch(Vector((0, 0, 0)), Vector((math.cos(a) * U(.2, .75), math.sin(a) * U(.2, .75), 1)).normalized(), U(.24, .32), .010, 2, tip, bark)
def tumble():
    for i in range(1500):
        p = rv() * U(.10, .42); d = (p.normalized().cross(rv()) + p.normalized() * .35).normalized(); prev = p; c = mixc(hx(0x6b5236), hx(0xc09a68), U(0, 1))
        for k in range(5): d = (d - prev.normalized() * .28 * (prev.length / .4) + rv() * .22).normalized(); e = prev + d * U(.03, .06); stick(prev + Vector((0, 0, .46)), e + Vector((0, 0, .46)), .0026, .0018, c); prev = e
def render(f, out):
    V.clear(); F.clear(); C.clear(); lib.reset(); f(); me = bpy.data.meshes.new('p'); me.from_pydata(V, [], F); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.array(C), np.ones((len(C), 1))], 1).astype('f').ravel()); P = np.array(V); h = P[:, 2].max(); w = np.abs(P[:, 0]).max(); s = max(h, w * 2) * 1.03
    m = bpy.data.materials.new('p'); m.use_nodes = True; nt = m.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .15; nt.links.new(a.outputs[0], b.inputs['Base Color']); me.materials.append(m); sc = bpy.context.scene; sc.collection.objects.link(bpy.data.objects.new('p', me))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85
    su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 1.1; su.data.angle = .6; su.rotation_euler = (.5, .2, 0); sc.collection.objects.link(su); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = s; cam.location = (0, -6, s / 2 - s * .004); cam.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(cam); sc.camera = cam; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print(f.__name__, len(F), 'faces, card is', round(s, 2), 'm')
if __name__ == '__main__':
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    T = os.environ.get('SHOTS', '/tmp'); A = Image.new('RGBA', (4096, 1024)); S = []
    for i, f in enumerate((grass, sage, creosote, tumble)):
        p = f'{T}/plant{i}.png'; render(f, p); q = np.asarray(Image.open(p).convert('RGBA')).copy(); m = q[..., 3] > 100; k = distance_transform_edt(~m, return_indices=True)[1]; q[..., :3] = q[..., :3][k[0], k[1]]; A.paste(Image.fromarray(q), (i * 1024, 0)) # colour bleeds under the transparent texels, so edges stay clean
    A.resize((2048, 512), Image.LANCZOS).save(os.path.join(lib.ROOT, 'assets', 'tex', 'plants.webp'), quality=88, alpha_quality=92, exact=True, method=5)
