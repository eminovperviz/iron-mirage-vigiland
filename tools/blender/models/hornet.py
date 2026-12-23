"""Hornet: a bonneted American school bus turned war machine. Also holds Coach, the panel cutter that frost.py shares."""
from parts import *

class Lite(Model):
    """Model with cheaper small stuff: one bevel step, no chamfer on bolt-sized cylinders."""
    def box(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), b=None, seg=1, taper=None): super().box(w, h, d, m, p, r, 0 if self.lod and min(w, h, d) < .2 else b, seg, taper)
    def cyl(self, r0, h, m, p=(0, 0, 0), r=(0, 0, 0), r1=None, seg=24, b=None, axis='y', cap=True): super().cyl(r0, h, m, p, r, r1, seg, 0 if max(r0, r1 or 0) < .021 else b, axis, cap)
    def tube(self, pts, rad, m, seg=12, per=8, **k): q = max(rad) if isinstance(rad, (list, tuple)) else rad; super().tube(pts, rad, m, min(seg, 6 if q < .013 else 8 if q < .03 else 10 if q < .05 else 14), min(per, 5 if not self.lod else 2), **k)
    def lathe(self, prof, m, p=(0, 0, 0), r=(0, 0, 0), seg=32, axis='y', arc=TAU, a0=0.): q = max(a for a, _ in prof); super().lathe(prof, m, p, r, min(seg, (14 if q < .11 else 22 if q < .18 else 42) if self.lod else 99, 12 if q < .03 else 18 if q < .08 else 24 if q < .2 else 36 if q < .3 else 48), axis, arc, a0)
    def tor(self, R, r, m, *a, seg=36, seg2=10, **k): (self.lod and r < .005) or super().tor(R, r, m, *a, seg=min(seg, 40) if self.lod else seg, seg2=min(seg2, 5) if self.lod else seg2, **k)
    def text(self, s, size, m, p=(0, 0, 0), r=(0, 0, 0), t=.006, font=None, w=None):
        """In the light build big lettering stays as flat faces, small lettering goes."""
        if not self.lod: return super().text(s, size, m, p, r, t, font, w)
        if size < .13: return
        self.lod = 0; super().text(s, size, m, Vector(p) + eul(r).to_3x3() @ Vector((0, 0, t / 2 + .002)), r, 0, font, w); self.lod = 1
def finish(m, wheels, lod):
    """Like parts.finish with the lighter kit for the wheels too."""
    L = m.build(); L['body']['ao'] = np.maximum(L['body']['ao'], .66) # hidden rims under the mouldings must not bleed into the panels
    for n in ('wf', 'wr'): w = Lite(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25) # one at a time: both sit at the origin and would shade each other black
    return L
def pod(m, x, y, z, r, glow, back=False, hood=0., ring=None):
    """Small round lamp facing +z (or -z), z = its front; hood = length of the visor."""
    with m.at((x, y, z), (0, math.pi if back else 0, 0)):
        ring = ring or mat(0x151516, .5, .1, 0, .8); m.lathe([(r * 1.05, -.06), (r * 1.20, -.045), (r * 1.20, -.004), (r * 1.10, .004), (r * .97, -.018)], ring, seg=20, axis='z'); m.lathe([(r, -.012), (r * .74, r * .16), (r * .38, r * .27), (.001, r * .31)], glow, seg=20, axis='z')
        if hood: m.lathe([(r * 1.20, -.02), (r * 1.22, hood), (r * 1.30, hood), (r * 1.30, -.02)][::-1], ring, seg=22, axis='z', arc=math.pi)
# ---- panel work: openings, panes, frames and shut lines cut into a finished shell ---------------------------
DEL = mat(0x010203, .5, 0, 0, 0, 'body'); LIGHT = [0] # LIGHT[0] = 1 in the light build: coarser corners
def rpoly(pts, r, n=5):
    """Polygon with rounded corners; r = one radius or one per corner."""
    N = len(pts); R = r if isinstance(r, (list, tuple)) else [r] * N; out = []
    for i in range(N):
        a, b, c = (Vector((*pts[(i + d) % N], 0)) for d in (-1, 0, 1)); u, w = (a - b).normalized(), (c - b).normalized(); h = math.acos(clamp(u.dot(w), -1, 1)) / 2
        if R[i] <= 1e-4: out.append((b.x, b.y)); continue
        t = R[i] / math.tan(h); o = b + (u + w).normalized() * (R[i] / math.sin(h)); p, q = b + u * t - o, b + w * t - o; A = p.angle(q); k = max(1, round((n if not LIGHT[0] else 2 if R[i] > .04 else 1) * A / (math.pi / 2)))
        for j in range(k + 1): v = (p * math.sin(A * (1 - j / k)) + q * math.sin(A * j / k)) / math.sin(A) + o; out.append((v.x, v.y))
    return out
def rrect(a0, b0, a1, b1, r, n=5): return rpoly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], r, n)
def dens(pts, step, closed=True):
    out = []; step *= 3 if LIGHT[0] else 1
    for p, q in zip(pts, pts[1:] + (pts[:1] if closed else [])):
        k = max(1, math.ceil(math.dist(p, q) / step - 1e-6)); out += [(lerp(p[0], q[0], i / k), lerp(p[1], q[1], i / k)) for i in range(k)]
    return out if closed else out + [pts[-1]]
def sweep(m, PN, prof, c, closed=True, ref=None):
    """Sweep a closed profile [(outward in the panel, along the normal), ...] along [(point, normal), ...]. ref: point (closed: inside) or direction the profile's first axis turns away from / towards."""
    n = len(PN); P = [p for p, _ in PN]; cen = sum(P, Vector()) / n; bm = bmesh.new(); rows = []; sg = 0; B = []
    for i in range(n):
        a = P[i] - P[i - 1] if closed or i else P[1] - P[0]; b = P[(i + 1) % n] - P[i] if closed or i < n - 1 else P[-1] - P[-2]; a.normalize(); b.normalize(); t = (a + b).normalized(); s = t.cross(PN[i][1]).normalized(); B.append((s / max(.5, t.dot(b)))); sg += s.dot(P[i] - cen) if closed and ref is None else s.dot(Vector(ref or (0, 1, 0)))
    k = 1 if sg >= 0 else -1
    for i in range(n): rows.append([bm.verts.new(P[i] + B[i] * (k * o) + PN[i][1] * h) for o, h in prof])
    for i in range(n if closed else n - 1):
        for j in range(len(prof)): bm.faces.new((rows[i][j], rows[i][(j + 1) % len(prof)], rows[(i + 1) % n][(j + 1) % len(prof)], rows[(i + 1) % n][j]))
    if not closed: bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, c)
class Coach:
    """Works on the shell added last. Views: L R (z, y), F B (x, y), T (x, z). mirror: 'S' does L and R, 'P' does (x, .) and (-x, .) of F/B/T."""
    AX = dict(L=(lambda a, b: (9, b, a), (-1, 0, 0)), R=(lambda a, b: (-9, b, a), (1, 0, 0)), F=(lambda a, b: (a, b, 9), (0, 0, -1)), B=(lambda a, b: (a, b, -9), (0, 0, 1)), T=(lambda a, b: (a, 9, b), (0, -1, 0)))
    def __init__(s, m): s.m = m; s.i = len(m.skins) - 1; s.ref = m.skins[-1][1]; s.bm = bmesh.new(); s.bvh = s.ref[0]
    def on(s, v, a, b, lift=0):
        f, d = s.AX[v]; q, n, i, _ = s.bvh.ray_cast(Vector(f(a, b)), Vector(d)); assert q is not None, f'{v} {a:.3f} {b:.3f} misses the shell'
        n = s.m.nearest_n(s.ref, q); n = -n if n.dot(Vector(d)) > 0 else n; return q + n * lift, n
    def path(s, v, pts, closed=True, step=.12): return [s.on(v, *p) for p in dens(pts, step, closed)]
    def _disc(s, v, pts, step, fr=(1, .62, .28)):
        P = dens(pts, step); c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); return [[s.on(v, lerp(c[0], p[0], f), lerp(c[1], p[1], f)) for p in P] for f in fr], s.on(v, *c)
    def _fan(s, bm, rows, c, off, mi):
        V = [[bm.verts.new(p + n * off) for p, n in r] for r in rows]; o = bm.verts.new(c[0] + c[1] * off); N = len(V[0]); F = []
        for A, B in zip(V, V[1:]): F += [bm.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i])) for i in range(N)]
        F += [bm.faces.new((V[-1][i], V[-1][(i + 1) % N], o)) for i in range(N)]
        for f in F: f.material_index = mi; f.smooth = True
        return V[0]
    def opening(s, v, pts, depth=.05, wall=BLACK, floor=None, step=.12, out=.05):
        """Hole through the panel with walls `depth` deep; floor = material for a blind recess."""
        rows, c = s._disc(v, pts, step); w = s.m.slot(wall); A = s._fan(s.bm, rows, c, out, w); B = s._fan(s.bm, rows, c, -depth, s.m.slot(floor or DEL)); N = len(A)
        for i in range(N): f = s.bm.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i])); f.material_index = w
    def groove(s, v, pts, closed=True, w=.010, depth=.014, step=.10, c=GAP):
        if s.m.lod: return
        P = dens(pts, step, closed); n = len(P); rows = []; mi = s.m.slot(c)
        for i in range(n):
            a = Vector(P[i]) - Vector(P[i - 1]) if closed or i else Vector(P[1]) - Vector(P[0]); b = Vector(P[(i + 1) % n]) - Vector(P[i]) if closed or i < n - 1 else Vector(P[-1]) - Vector(P[-2]); a.normalize(); b.normalize(); t = (a + b).normalized(); k = w / 2 / max(.5, t.dot(b)); o = Vector((-t.y, t.x)) * k
            p, q = s.on(v, P[i][0] + o.x, P[i][1] + o.y), s.on(v, P[i][0] - o.x, P[i][1] - o.y); rows.append([s.bm.verts.new(x) for x in (p[0] + p[1] * .02, q[0] + q[1] * .02, q[0] - q[1] * depth, p[0] - p[1] * depth)])
        F = [s.bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[(i + 1) % n][(j + 1) % 4], rows[(i + 1) % n][j])) for i in range(n if closed else n - 1) for j in range(4)] + ([] if closed else [s.bm.faces.new(rows[0]), s.bm.faces.new(rows[-1])])
        for f in F: f.material_index = mi
    def pane(s, v, pts, inset=.015, c=GLASS, step=.12):
        rows, o = s._disc(v, pts, step, (1,) if step > .3 else (1, .62, .28)); bm = bmesh.new(); s._fan(bm, rows, o, -inset, 0); bm.faces.ensure_lookup_table(); bm.normal_update(); f = bm.faces[0]
        if f.normal.dot(o[1]) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        s.m.add(bm, c)
    def frame(s, v, pts, c, w=.022, h=.012, lap=.008, deep=.03, step=.12):
        """Moulding around an opening: w wide, h proud, reaching `lap` into the hole."""
        step *= 2 if s.m.lod else 1; b = min(w, h) * .35; prof = [(-lap, -deep), (-lap, h - b), (-lap + b, h), (w - lap - b, h), (w - lap, h - b), (w - lap, -.006)]; sweep(s.m, s.path(v, pts, True, step), prof if not s.m.lod else [prof[i] for i in (0, 2, 3, 5)], c)
    def rail(s, v, pts, prof, c, step=.14, ref=(0, 1, 0), tol=.0015):
        """Bar along a line on the panel, split until it follows the panel within tol."""
        def fit(a, b, k): # a, b = (uv, point, normal)
            u = (lerp(a[0][0], b[0][0], .5), lerp(a[0][1], b[0][1], .5)); c = (u, *s.on(v, *u)); q = (lerp(a[0][0], b[0][0], .25), lerp(a[0][1], b[0][1], .25)); e = max((c[1] - (a[1] + b[1]) / 2).length, (s.on(v, *q)[0] - a[1].lerp(b[1], .25)).length)
            return [a] if k == 0 or e < tol * (4 if s.m.lod else 1) or math.dist(a[0], b[0]) < .03 else fit(a, c, k - 1) + fit(c, b, k - 1)
        P = [(p, *s.on(v, *p)) for p in pts]; out = [q for a, b in zip(P, P[1:]) for q in fit(a, b, 7)] + [P[-1]]; sweep(s.m, [(p, n) for _, p, n in out], prof, c, False, ref)
    def apply(s):
        """Run all cuts as one boolean."""
        m = s.m; bm, ref, kind = m.skins[s.i]; c = s.bm; bmesh.ops.recalc_face_normals(c, faces=c.faces[:]); me, mc = bpy.data.meshes.new('b'), bpy.data.meshes.new('c'); bm.to_mesh(me); c.to_mesh(mc)
        for i in range(len(m.mats)): q = bpy.data.materials.get(f'M{i}') or bpy.data.materials.new(f'M{i}'); me.materials.append(q); mc.materials.append(q)
        o, oc = bpy.data.objects.new('b', me), bpy.data.objects.new('c', mc)
        for q in (o, oc): bpy.context.collection.objects.link(q)
        k = o.modifiers.new('b', 'BOOLEAN'); k.operation = 'DIFFERENCE'; k.object = oc; k.solver = 'EXACT'; k.material_mode = 'INDEX'
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); out = bmesh.new(); out.from_mesh(e); d = m.slot(DEL); bmesh.ops.delete(out, geom=[f for f in out.faces if f.material_index == d], context='FACES')
        for q in (o, oc): bpy.data.objects.remove(q)
        for q in (me, mc): bpy.data.meshes.remove(q)
        bm.free(); c.free(); m.skins[s.i] = (out, ref, kind); m.body = out
def rivets(m, pn, r=.008, c=STEEL):
    """Dome heads at [(point, normal), ...]: 13 triangles each."""
    if m.lod or not pn: return
    bm = bmesh.new()
    for p, n in pn:
        u = n.orthogonal().normalized(); w = n.cross(u); A = [[bm.verts.new(p + (u * math.cos(i * TAU / 5) + w * math.sin(i * TAU / 5)) * r * k + n * h * r) for i in range(5)] for k, h in ((1, -.1), (.68, .5))]
        for i in range(5): bm.faces.new((A[0][i], A[0][(i + 1) % 5], A[1][(i + 1) % 5], A[1][i]))
        bm.faces.new(A[1])
    m.add(bm, c)
ROLL = lambda w, h: [(-w / 2, -.010), (-w / 2, h * .7), (-w * .38, h), (-w * .20, h), (-w * .12, h * .62), (w * .12, h * .62), (w * .20, h), (w * .38, h), (w / 2, h * .7), (w / 2, -.010)] # corrugated rub rail
FLAT = lambda w, h, lo=-.004: [(-w / 2, lo), (-w / 2, h * .6), (-w * .5 + h * .4, h), (w * .5 - h * .4, h), (w / 2, h * .6), (w / 2, lo)]

# ---- the bus ------------------------------------------------------------------------------------------------
A = dict(z0=-3.66, z1=3.66, y1=3.05, w=1.34)
F = dict(x=1.0, z=2.40, r=.54, w=.34); R = dict(x=.96, z=-2.05, r=.54, w=.46)
VIEWS = [((6.0, 2.3, 8.2), (0, 1.35, .4), 38), ((-6.2, 2.6, -8.0), (0, 1.4, -.4), 38), ((9.6, 1.5, -.1), (0, 1.45, -.1), 42), ((2.2, 1.35, 6.4), (.2, 1.25, 3.2), 34)]
YEL = mat(0xd9960f, .40, .05, 0, .8); ALU = mat(0xa9acab, .34, .9, 0, .7); BLK = mat(0x151516, .5, .1, 0, .8); RUST = mat(0x5e3a26, .78, .45, 0, 1.); VINYL = mat(0x34503f, .55, 0, 0, .4); PLATE = mat(0x4a4d4e, .52, .75, 0, 1.)
W = 1.19; ZF = 2.14; ZB = -3.60
rake = keys((.6, 0), (1.62, 0), (2.34, -.085), (2.55, -.135), (2.74, -.24), (2.86, -.40), (2.93, -.56)); rrake = keys((.6, 0), (2.36, 0), (2.6, .04), (2.78, .13), (2.88, .27), (2.93, .42))
def bus_ring(z, s, end):
    """s = distance behind the end face (0 on it), end = +1 front, -1 rear, 0 middle."""
    q = clamp(s / .17); i = (1 - math.sqrt(max(0, 1 - (1 - q) ** 2))) * .13; w = W - i; d = i * .8; r = rake if end > 0 else rrake; fade = 1 - smooth(.2, .95, s)
    P = [(0, .60), (.40, .60), (.80, .60), (1.08 - i, .60), (w - .012, .605), (w, .80), (w, 1.20), (w, 1.62), (w - .016, 2.02), (w - .045, 2.36), (w - .10, 2.585 - d * .3), (w - .29, 2.775 - d * .7), (.56, 2.872 - d), (.28, 2.912 - d), (0, 2.922 - d)]
    return [(x, y, z + (end * r(y) * fade if end > 0 else -end * r(y) * fade if end else 0) - end * (.075 if end > 0 else .03) * (x / 1.06) ** 2 * fade) for x, y in P]
def body_shell(m):
    S = [0, .045, .17, .42, .95]; rings = [bus_ring(ZB + s, s, -1) for s in S] + [bus_ring(z, 9, 0) for z in (-1.9, -.9, .1)] + [bus_ring(ZF - s, s, 1) for s in S[::-1]]
    def cap(end, c, r, p):
        x, y, z = p; return (x, y, ZF + rake(y) - .075 * (x / 1.06) ** 2) if end == 'F' else (x, y, ZB + rrake(y) + .03 * (x / 1.06) ** 2)
    n = len(rings) - 1; UN = mat(0x1a1a1a, .9, .1, 0, .6)
    m.shell(rings, 4, 10, lambda k, j: UN if k not in ('F', 'B') and j < 4 else PAINT, None, lambda k, j, d: .8 if k not in ('F', 'B') and d == 'v' and j == 4 else .8 if k in ('F', 'B') and d == 'u' and j[1] == 0 else 0, cap, cuts=[(R['z'], R['r'] + .01, .64, .58, 1.5), (F['z'], F['r'] + .01, .615, .52, 1.5)])
    return Coach(m)
hood_y = keys((1.98, 1.690), (2.4, 1.680), (3.0, 1.625), (3.35, 1.56), (3.56, 1.50)); hood_w = keys((1.98, .80), (2.6, .71), (3.56, .61)); fend_y = keys((1.98, 1.27), (2.35, 1.335), (2.9, 1.315), (3.3, 1.265), (3.56, 1.20)); fend_w = keys((1.98, 1.185), (2.4, 1.19), (3.0, 1.18), (3.56, 1.12))
def nose_z(x, y): return 3.565 - .15 * smooth(.60, 1.14, abs(x)) - .045 * smooth(1.15, 1.52, y) - .02 * (x / .6) ** 2 * (abs(x) < .6) - .02 * (abs(x) >= .6)
def hood_ring(z, s):
    q = clamp(s / .16); i = (1 - math.sqrt(max(0, 1 - (1 - q) ** 2))) * .13; h, hw, f, fw = hood_y(z) - i * .55, hood_w(z), fend_y(z) - i * .6, fend_w(z) - i
    P = [(0, .66), (.30, .66), (.52, .66), (.62, .66), (.70, .66), (.84, .66), (.98, .66), (fw - .02, .665), (fw, lerp(.66, f, .32)), (fw, lerp(.66, f, .60)), (fw - .008, lerp(.66, f, .80)), (fw - .055, f - .040), (fw - .19, f + .012), (hw + .15, f - .035), (hw + .025, f - .045), (hw - .002, lerp(f, h, .60)), (hw - .085, h - .02), (hw * .5, h + .012), (0, h + .022)]
    k = 1 - smooth(.12, .7, s); return [(x, y, lerp(z, nose_z(x, y) - s, k)) for x, y in P]
def hood_shell(m):
    S = [0, .04, .16, .36, .62]; rings = [hood_ring(z, 9) for z in (1.98, 2.2, 2.45, 2.7)] + [hood_ring(3.565 - s, s) for s in S[::-1]]; UN = mat(0x1a1a1a, .9, .1, 0, .6)
    m.shell(rings, 7, 11, lambda k, j: UN if k not in ('F', 'B') and j < 7 else but(PAINT, region='S') if k not in ('F', 'B') and j in (14, 15) else PAINT, None, lambda k, j, d: 0 if k in ('F', 'B') else .8 if d == 'v' and j == 7 else .35 if d == 'v' and j == 14 else .3 if d == 'v' and j == 16 else 0, lambda end, c, r, p: (p[0], p[1], nose_z(p[0], p[1])) if end == 'F' else p, cuts=[(F['z'], F['r'] + .01, .615, .52, 1.5)])
    return Coach(m)

def windows(m, C):
    def sash(v, z0, z1, y0=1.690, y1=2.272, mid=1.985):
        o = rrect(z0, y0, z1, y1, .045, 4); C.opening(v, o, .055, BLK); C.frame(v, o, ALU, .030, .013, .012, .05, .3); g = .012
        C.pane(v, rrect(z0 + g, mid, z1 - g, y1 - g, .02, 2), .022, step=.4); C.pane(v, rrect(z0 + g, y0 + g, z1 - g, mid + .01, .02, 2), .038, step=.4); C.rail(v, [(z0 + g, mid), (z1 - g, mid)], [(-.017, -.045), (-.017, -.012), (-.010, -.006), (.010, -.006), (.017, -.012), (.017, -.045)][::2 if m.lod else 1], ALU, .5)
        if not m.lod:
            for z in (z0 + .16, z1 - .16): p, n = C.on(v, z, mid - .024); m.box(.02, .018, .05, BLK, p - n * .022, b=0)
    for v in 'LR':
        for i in range(6): z = .98 - i * .74; sash(v, z - .60, z)
    o = rrect(1.10, 1.665, 1.74, 2.272, .05, 4); C.opening('R', o, .055, BLK); C.frame('R', o, ALU, .030, .013, .012, .05, .3); C.pane('R', rrect(1.112, 1.677, 1.43, 2.26, .03, 2), .022, step=.4); C.pane('R', rrect(1.41, 1.677, 1.728, 2.26, .03, 2), .036, step=.4); C.rail('R', [(1.42, 1.68), (1.42, 2.26)], FLAT(.03, .016, -.03), ALU, .5, (0, 0, 1))
    for s in (1, -1): # windscreen halves
        o = rpoly([(.040 * s, 1.745), (.985 * s, 1.745), (.955 * s, 2.375), (.040 * s, 2.375)], [.05, .10, .13, .05], 6); C.opening('F', o, .05, BLK); C.frame('F', o, RUBBER, .034, .012, .014, .03); C.pane('F', o, .016)
        o = rrect(.44 * s, 1.72, .92 * s, 2.30, .06, 5); C.opening('B', o, .05, BLK); C.frame('B', o, RUBBER, .030, .010, .012, .03); C.pane('B', o, .016)
def door(m, C):
    """Folding entrance door on the left flank, two leaves, with the stepwell behind it."""
    z0, z1, y0, y1 = 1.045, 1.735, .70, 2.335; o = rpoly([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], [.02, .02, .06, .06], 4); C.opening('L', o, .07, BLK, step=.3); C.frame('L', o, BLK, .032, .014, .010, .05, .3)
    zm = (z0 + z1) / 2; P = PAINT
    for a, b, s in ((z0 + .012, zm - .006, 1), (zm + .006, z1 - .012, -1)):
        with m.at((1.158, 0, (a + b) / 2), (0, 0, .012)):
            w = b - a
            for z in (-w / 2 + .024, w / 2 - .024): m.box(.034, y1 - y0 - .03, .048, but(P, region='S'), (0, (y0 + y1) / 2, z), b=.007)
            for y, h in ((y0 + .13, .22), (1.55, .075), (y1 - .055, .08)): m.box(.032, h, w - .09, but(P, region='S'), (0, y, 0), b=.007)
            for ya, yb in ((y0 + .24, 1.5125), (1.5875, y1 - .095)): m.grid([[(.0, y, z) for z in (-w / 2 + .04, w / 2 - .04)] for y in (ya - .01, yb + .01)], GLASS, sub=0, flip=True); g = rrect(-w / 2 + .048, ya, w / 2 - .048, yb, .022, 3); sweep(m, [(Vector((.012, y, z)), Vector((1, 0, 0))) for z, y in g], [(-.012, -.012), (-.012, .008), (.0, .012), (.006, .004)], RUBBER)
            m.box(.012, .05, .035, RUBBER, (.019, y0 + .13, 0), b=.003) if not m.lod else None
            for y in (.95, 1.55, 2.1): m.cyl(.013, .10, ALU, (.022, y, s * (-w / 2 + .012)), seg=10)
    m.box(.02, y1 - y0 - .04, .03, RUBBER, (1.166, (y0 + y1) / 2, zm), b=.008)
    for i, y in enumerate((.70, .85, 1.0)): m.box(.36, .03, .66, mat(0x2a2b2c, .8, .3), (1.0 - i * .30, y, 1.39), b=.006); m.box(.02, .17, .66, mat(0x3a3b3a, .7), (.83 - i * .30, y + .07, 1.39), b=0); m.box(.02, .02, .64, YEL, (1.18 - i * .30, y + .012, 1.39), b=.004)
    m.tube([(1.08, 1.05, 1.04), (.98, 1.55, 1.02), (.80, 1.85, 1.02)], .014, ALU, seg=8)
def interior(m):
    FL = mat(0x222426, .85, 0, 0, .8); m.box(1.12, .04, 4.55, FL, (0, .98, -1.22)); [m.box(.56, .04, 1.95, FL, (s * .84, .98, .08)) or m.box(.56, .04, .70, FL, (s * .84, .98, -3.10)) or m.box(.03, .28, 1.35, FL, (s * .565, 1.12, R['z'])) or m.box(.58, .03, 1.35, FL, (s * .85, 1.255, R['z'])) for s in (1, -1)]; m.box(1.55, .04, .95, FL, (-.33, .98, 1.50)); m.box(2.1, .42, .03, DASH, (0, 1.50, 2.01)); m.box(1.02, .32, .03, DASH, (0, 1.14, 2.01)); m.box(.30, .012, 4.4, mat(0x3a3b3a, .7), (0, 1.006, -1.25), b=0)
    m.cushion(1.24, .24, .34, DASH, (-.35, 1.60, 1.90), k=.35, sub=1); m.cushion(.52, .16, .16, DASH, (-.55, 1.74, 1.80), k=.4, sub=1)
    for s in m.sides():
        for i in range(6):
            z = .70 - i * .74
            m.box(.86, .13, .42, VINYL, (.70, 1.40, z), b=.04); m.box(.86, .66, .10, VINYL, (.70, 1.70, z - .24), (-.12, 0, 0), b=.04); m.box(.88, .035, .06, BLK, (.70, 1.33, z - .02), b=.008)
            m.box(.03, .33, .30, IRON, (.36, 1.16, z), b=0)
        m.box(.02, .34, 4.2, mat(0x8a8c84, .6, .3), (1.150, 1.45, -1.15), b=0); m.tube([(.30, 2.62, .9), (.30, 2.62, -3.3)], .013, ALU, seg=8); [m.tube([(.30, 2.62, z), (.30, 2.90, z)], .011, ALU, seg=6) and None for z in np.linspace(.86, -3.24, 6)]
    if m.lod: m.box(.42, .55, .26, mat(0x2f6f9c, .85), (-.56, 1.60, 1.26), b=0); m.sph(.15, mat(0xf3ecd8, .2), (-.56, 2.04, 1.28), seg=16); m.box(.48, .74, .14, LEATHER, (-.56, 1.64, 1.05), b=0); return
    m.tube([(.30, 1.0, .96), (.30, 2.5, .96)], .016, ALU, seg=8); m.box(.9, .75, .03, mat(0x55584f, .6, .3), (.75, 1.40, 1.0), b=.006)
    driver(m, (-.56, 1.32, 1.28), suit=0x2f6f9c, helmet=0xf3ecd8, stripe=0xd23a1c, wheel=(0, .30, .44), wr=.23, tilt=-1.0); m.box(.50, .14, .48, LEATHER, (-.56, 1.24, 1.26), b=.05, seg=2); m.box(.48, .74, .14, LEATHER, (-.56, 1.64, 1.05), (-.12, 0, 0), b=.05, seg=2); m.box(.30, .25, .30, IRON, (-.56, 1.10, 1.24))
def flanks(m, C):
    arch = lambda y, z0, r=.70: math.sqrt(max(0, r * r - (y - .55) ** 2)) if abs(y - .55) < r else 0
    for v in 'LR':
        end = 1.0 if v == 'L' else 1.93; za = R['z']
        for y in (.86, 1.20, 1.535):
            d = arch(y, za, .715); e = 1.76 if y < .9 and v == 'R' else end
            for a, b in ((ZB + .20, za - d), (za + d, e)) if d else ((ZB + .20, e),): C.rail(v, [(a, y), (b, y)], ROLL(.075, .024), BLK, .9)
        for a, b in ((1.76, 1.93),): C.rail('L', [(a, 1.535), (b, 1.535)], ROLL(.075, .024), BLK, .4)
        C.rail(v, [(ZB + .16, 2.41), (1.93, 2.41)], [(-.012, -.010), (-.016, .020), (.004, .034), (.012, .030), (.012, -.010)], BLK, .22) # drip rail
        # riveted panel joints between the windows
        for i in range(7):
            z = 1.015 - i * .74
            if i == 0 and v == 'L': z = 1.012
            rivets(m, [C.on(v, z, y) for y in np.arange(1.70, 2.33, .12)], .0065, but(YEL, G=.9)); rivets(m, [C.on(v, z, y) for y in np.arange(1.28, 1.49, .09)], .0065, YEL)
        rivets(m, [C.on(v, z, 2.445) for z in np.arange(ZB + .3, 1.9, .148)], .0065, YEL); rivets(m, [C.on(v, z, 1.625) for z in np.arange(ZB + .3, 1.0, .148)], .0065, YEL)
        C.groove(v, rrect(-3.42, .93, -2.98, 1.15, .02, 3))
    # wheel-arch lips
    m.bvh = C.bvh; m.flare(R['z'], R['r'] + .01, .64, BLK, w=.055, out=.035, n=20, a0=.15, a1=math.pi - .15)
def armour(m, C):
    for s, v in ((1, 'L'), (-1, 'R')):
        for i, (z, w, c) in enumerate(((.55, .70, 0x55584f), (-.20, .72, 0x4a4d4e), (-.94, .66, 0x5b3b28))):
            armor(m, w, .50, (s * (W + .042), .80, z), (0, s * math.pi / 2, .0), c, .016)
            for a in (-1, 1): m.box(.05, .05, .05, IRON, (s * (W + .018), .80, z + a * w * .36), b=.008)
        # slotted plate over the fifth window, bars over the third, plate over the last
        x = W - .01
        with m.at((s * (x + .040), 1.98, -2.28), (0, s * math.pi / 2, 0)):
            for y in (-.205, .0, .205): m.box(.74, .165, .016, mat(0x55585a, .5, .78), (0, y, 0), b=.004)
            for a in (-.33, 0, .33): m.box(.05, .64, .014, IRON, (a, 0, .012), b=.003); bolts(m, [(a, y, .022) for y in (-.27, -.14, .0, .14, .27)], .012)
            for a in (-.33, .33):
                for y in (-.29, .29): m.box(.05, .05, .06, IRON, (a, y, -.03), b=.006)
        with m.at((s * (x + .035), 1.98, -.80), (0, s * math.pi / 2, 0)):
            for y in np.linspace(-.24, .24, 5): m.tube([(-.36, y, 0), (.36, y, 0)], .013, IRON, seg=8)
            for a in (-.36, .36): m.box(.045, .62, .022, IRON, (a, 0, -.004), b=.005); m.box(.05, .05, .05, IRON, (a, .27, -.03), b=.006); m.box(.05, .05, .05, IRON, (a, -.27, -.03), b=.006); bolts(m, [(a, y, .012) for y in (-.28, .28)], .012)
        with m.at((s * (x + .030), 1.98, -3.02), (0, s * math.pi / 2, 0)):
            [m.box(.05, .05, .07, IRON, (a, y, -.03), b=.006) for a in (-.31, .31) for y in (-.27, .27)]; armor(m, .74, .66, (0, 0, 0), c=0x5b3b28 if s > 0 else 0x55584f, t=.018); m.box(.36, .045, .02, GAP, (0, .06, .004), b=.004); m.box(.40, .016, .03, IRON, (0, .095, .014), b=.004)
    # side guard tubes under the skirt
    for s in m.sides(): m.tube([(W - .02, .55, 1.62), (W + .0, .545, 1.4), (W, .545, -1.2), (W - .02, .55, -1.36)], .038, IRON, seg=10, per=3); m.tube([(W - .02, .55, -2.74), (W, .545, -2.9), (W, .545, -3.45)], .038, IRON, seg=10, per=3); [m.box(.05, .10, .06, IRON, (W - .035, .60, z), b=.008) for z in (1.3, .1, -1.1, -2.9, -3.35)]
def front(m, C):
    # grille: chrome surround, dark slats, emblem
    g = rpoly([(-.50, .83), (.50, .83), (.53, 1.40), (-.53, 1.40)], [.05, .05, .11, .11], 6); C.opening('F', g, .10, BLK, GAP); C.frame('F', g, CHROME, .042, .022, .010, .05)
    zc = nose_z(0, 1.1) - .035
    for i in range(10): y = .875 + i * .054; w = .505 + .02 * i / 9; m.box(w * 2 - .02, .024, .045, mat(0x1d1e20, .35, .6), (0, y, zc), (.35, 0, 0), b=.006)
    for x in (-.26, 0, .26): m.box(.018, .56, .03, mat(0x1d1e20, .35, .6), (x, 1.115, zc - .015), b=.004)
    m.lathe([(.001, 0), (.075, 0), (.092, .012), (.075, .026), (.001, .030)], CHROME, (0, 1.12, zc + .012), seg=28, axis='z'); m.lathe([(.001, .030), (.066, .028), (.070, .020)][::-1], mat(0xe5a313, .3, .1), (0, 1.12, zc + .014), seg=6, axis='z')
    for s in m.sides():
        zs = [C.on('F', .88 + math.cos(a) * .162, 1.10 + math.sin(a) * .162)[0].z for a in np.arange(16) / 16 * TAU]; z1, z0 = max(zs) + .010, min(zs) - .05 # the pod clears the wing all round and reaches back into it
        headlamp(m, .88, 1.10, z1 + .033, .118, deep=.8, ring=CHROME); m.lathe([(.120, z0 - z1), (.158, z0 - z1), (.160, .0), (.150, .018), (.136, .012), (.134, -.04)], BLK, (.88, 1.10, z1), seg=40, axis='z')
        p, n = C.on('T', .99, 3.22); m.box(.07, .03, .12, BLK, p + Vector((0, .012, 0)), b=.01); m.cushion(.085, .065, .13, AMBER, p + Vector((0, .055, 0)), k=.4, sub=1)
    m.bvh = C.bvh; m.flare(F['z'], F['r'] + .01, .615, BLK, w=.05, out=.035, n=20, a0=.24, a1=math.pi - .24)
    # bonnet: side louvres, rubber latches, handles, shut line to the cowl
    for v, s in (('L', 1), ('R', -1)):
        for i in range(6):
            z = 2.62 - i * .072; o = rrect(z - .018, 1.415, z + .018, 1.575, .016, 3); C.opening(v, o, .035, BLK, GAP)
            p, n = C.on(v, z + .012, 1.495); m.box(.022, .165, .030, YEL, p + n * .004, (0, s * .55, 0), b=.006)
        for z in (2.86,): p, n = C.on(v, z, 1.385); m.box(.035, .15, .05, RUBBER, p + n * .012, b=.012); m.cyl(.018, .07, STEEL, p + n * .02 + Vector((0, .07, 0)), axis='z', seg=10)
    p, n = C.on('T', 0, 3.38); m.sph(.045, mat(0x17171a, .2, .6), p + Vector((0, .055, .055)), s=(.9, .9, 1)); m.sph(.042, mat(0xe5a313, .25, .3), p + Vector((0, .06, -.005)), s=(1, 1, 1.1)); m.sph(.045, mat(0x17171a, .2, .6), p + Vector((0, .058, -.085)), (.25, 0, 0), s=(.85, .85, 1.8)); m.box(.05, .02, .16, CHROME, p + Vector((0, .008, -.02)), b=.008)
    for s in m.sides(): m.plate([(0, 0), (.13, .05), (.17, .0), (.12, -.045), (.03, -.03)], .005, CHROME, p + Vector((.02, .095, -.02)), (-math.pi / 2 + .3, 0, -.5), b=.001)
    # cowl grille let into the bonnet's rear edge
    o = rrect(-.66, 2.155, .66, 2.245, .03, 3); X = np.linspace(-.655, .655, 15); [C.pane('T', [(a, 2.158), (b, 2.158), (b, 2.242), (a, 2.242)], -.004, BLK, .5) for a, b in zip(X, X[1:])]; C.frame('T', o, RUBBER, .020, .012, .006, .01)
    if not m.lod:
        for x in np.linspace(-.60, .60, 13): p, n = C.on('T', x, 2.20); [m.box(.062, .010, .012, IRON, p + n * .008 + Vector((0, 0, e)), (0, 0, -math.atan2(n.x, n.y)), b=0) for e in (-.018, .018)]
def ram(m):
    """V-plough: two curved mouldboards, cutting edge, ribs, teeth, push frame."""
    prof = [(.20, .055), (.27, .0), (.40, -.055), (.56, -.075), (.72, -.055), (.86, .0), (.94, .06)]; C = mat(0x43474a, .46, .8, 0, 1.)
    zc = lambda x: 3.93 - .30 * (x / 1.25) ** 1.15
    X = [0, .16, .45, .80, 1.12, 1.27]; blade = [[(x, y, zc(x) + o) for y, o in prof] for x in X]; tm = Lite('t', None, m.lod); tm.grid(blade, C, sub=1, thick=.022); face = BVHTree.FromBMesh(tm.hard['trim'])
    for s in m.sides():
        m.grid(blade, C, sub=1, thick=.022)
        for i in range(6): # hazard stripes laid on the blade by ray, inside its edge
            x0 = .075 + i * .180; Y = np.linspace(.37, .75, 7 if not m.lod else 4); m.grid([[face.ray_cast(Vector((x0 + u + (y - .37) * .30, y, 9)), Vector((0, 0, -1)))[0] + Vector((0, 0, .006)) for y in Y] for u in (0, .045, .09)], mat(0xd9960f, .5, .1, 0, 1.2), sub=0, flip=True)
        a = Vector((0, 0, zc(0))); b = Vector((1.27, 0, zc(1.27))); d = (b - a); L = d.length; an = -math.atan2(d.z, d.x)
        with m.at((a + b) / 2, (0, an, 0)):
            m.box(L, .13, .024, mat(0x8a8f93, .34, .95), (0, .215, .068), (-.55, 0, 0), b=.006); bolts(m, [(x, .222, .083) for x in np.linspace(-L / 2 + .07, L / 2 - .07, 9)], .014)
            m.tube([(-L / 2, .955, .065), (L / 2, .955, .065)], .030, IRON, seg=12)
            for x in np.linspace(-L / 2 + .12, L / 2 - .10, 6): m.box(.022, .66, .10, IRON, (x, .56, -.15), b=.006)
            for y in (.36, .76): m.box(L * .96, .05, .07, IRON, (0, y, -.14), b=.01)
            for i, x in enumerate(np.linspace(-L / 2 + .16, L / 2 - .06, 5)): m.lathe([(.042, 0), (.040, .03), (.026, .05), (.018, .13), (.001, .21)], STEEL, (x, .97, .07), (.55, 0, 0), seg=12)
        # push arms: chassis rail to blade, with a brace and a clevis plate
        zb = zc(.55) - .075; m.box(.10, .11, zb - 3.02, IRON, (.55, .54, (zb + 3.02) / 2), b=.012); m.tube([(.55, .57, 3.16), (.55, .76, zb + .01)], .032, IRON, seg=10); m.box(.17, .50, .05, IRON, (.55, .56, zb - .02), (0, .20, 0), b=.010); bolts(m, [(.55 + a, .54, 3.16 + b) for a in (-.056, .056) for b in (0, .10)], .016, STEEL, 'x')
        spring(m, (.30, .62, 3.38), (.30, .58, zc(.30) - .06), r=.045, wire=.009, turns=6, body=IRON, c=mat(0xc9961a, .4, .2))
    m.box(.07, .80, .05, mat(0x8a8f93, .34, .95), (0, .57, 3.945), b=.012); m.box(1.3, .11, .10, IRON, (0, .60, 3.38), b=.015)
def lamps(m, C):
    def cluster(v, z, back):
        sg = -1 if back else 1
        for s in m.sides():
            p, n = C.on(v, .815, 2.585)
            pl = rrect(.62, 2.50, .985, 2.672, .06, 4); q = C.path(v, pl, True, .14); sweep(m, q, [(-.02, -.02), (-.02, .012), (.0, .016), (.004, -.01)], BLK); C.pane(v, pl, -.010, BLK, .14 if not m.lod else .4)
            for x, c in ((.715, AMBER), (.905, TAILL)): p, n = C.on(v, x, 2.585); pod(m, x, 2.585, p.z + sg * .045, .068, but(c, E=2.2), back, .10)
    cluster('F', 2.0, False); cluster('B', -3.6, True)
    for v, y0, y1 in (('F', 2.50, 2.695), ('B', 2.50, 2.695)):
        o = rrect(-.545, y0, .545, y1, .03, 4); C.pane(v, o, -.014, but(PAINT, region=v), .1); C.frame(v, o, BLK, .022, .026, .004, .01)
    for s in m.sides(): # roof edge markers
        for z in (1.62, -3.28): p, n = C.on('T', .93, z); m.cushion(.05, .04, .10, AMBER if z > 0 else TAILL, p + n * .015, (0, 0, -.7), k=.4, sub=1)
    for x in (-.16, 0, .16): p, n = C.on('F', x, 2.775); m.cushion(.085, .035, .05, AMBER, p + n * .014, (-.6, 0, 0), k=.4, sub=1)
def rear(m, C):
    zb = ZB
    # emergency door: shut line, two windows, hinges, lever
    d = rpoly([(-.36, .80), (.36, .80), (.36, 2.40), (-.36, 2.40)], [.03, .03, .08, .08], 5); C.groove('B', d, w=.013)
    for y0, y1 in ((1.66, 2.30), (.98, 1.18)):
        o = rrect(-.27, y0, .27, y1, .05, 5)
        if y0 > 1.5: C.opening('B', o, .05, BLK); C.pane('B', o, .016); C.frame('B', o, RUBBER, .030, .010, .012, .03)
    for y in (1.0, 1.55, 2.2): p, n = C.on('B', -.37, y); m.box(.16, .05, .016, IRON, (-.33, y, p.z - .004), b=.003); m.cyl(.014, .09, IRON, (-.385, y, p.z - .014), seg=10)
    p, n = C.on('B', .25, 1.52); m.box(.05, .11, .02, CHROME, (.27, 1.50, p.z - .010), b=.006); m.tube([(.27, 1.52, p.z - .03), (.20, 1.525, p.z - .055), (.06, 1.525, p.z - .055)], .013, but(TAILL, E=0, c=0xb01c12), seg=8, per=4)
    for y in (.90, 1.24):
        for a, b in ((-1.05, -.39), (.39, 1.05)): C.rail('B', [(a, y), (b, y)], ROLL(.07, .022), BLK, .4)
    for s in m.sides():
        p, n = C.on('B', .95, 1.20)
        lampbox(m, .20, .13, (.86, 1.075, p.z - .012), TAILL, (0, math.pi, 0), d=.05, ring=CHROME)
        p, n = C.on('B', .78, 1.42); pod(m, .80, 1.42, p.z - .03, .075, TAILL, True, 0, CHROME); p, n = C.on('B', .57, 1.42); pod(m, .57, 1.42, p.z - .025, .055, AMBER, True, 0, CHROME)
    m.box(2.42, .24, .10, IRON, (0, .60, zb - .09), b=.03, seg=3); m.box(2.36, .05, .02, mat(0xd9960f, .5, .1, 0, 1.2), (0, .60, zb - .145), b=.006)
    for s in m.sides(): m.box(.10, .16, .24, IRON, (.62, .60, zb + .05), b=.01); m.box(.09, .20, .06, RUBBER, (.80, .60, zb - .155), b=.015); m.tor(.045, .013, STEEL, (.38, .53, zb - .17), (0, 0, 0), axis='x', seg=20, seg2=8)
    for x in (-1.02, -.44, .44, 1.02): bolts(m, [(x, y, zb - .145) for y in (.53, .67)], .016)
    p, n = C.on('B', -.60, .80); plate(m, (-.60, .80, p.z - .006), 'BUZZ 008', (0, math.pi, 0)); m.box(.62, .03, .16, STEEL, (0, .728, zb - .10), b=.006)
    exhaust(m, [(-.80, .50, -2.75), (-1.0, .47, -3.1), (-1.06, .46, -3.5), (-1.06, .46, -3.80)], .058, mat(0x6b5a4a, .4, .9))
def roof(m, C):
    RIB = PAINT # roof bows, riveted
    for i in range(7):
        z = 1.015 - i * .74; side = [(2.445, 2.52, 2.585)] if not m.lod else [(2.445, 2.56)]; pn = [C.on('R', z, y) for y in side[0]] + [C.on('T', x, z) for x in np.linspace(-1.02, 1.02, 27 if not m.lod else 7)] + [C.on('L', z, y) for y in side[0][::-1]]; sweep(m, pn, FLAT(.055, .017, -.022)[::2 if m.lod else 1], PAINT, False, (0, 0, 1))
        rivets(m, [C.on('T', x, z + e, .016) for x in np.linspace(-.95, .95, 11) for e in (-.016, .016)], .006, mat(0xd8d3c4, .5, .1))
    HA = mat(0xcfcabb, .5, .1, 0, .9)
    for z in (-.38, -1.45): # escape hatches
        y = 2.93; m.box(.78, .05, .70, IRON, (0, y, z), b=.012); m.box(.70, .07, .62, HA, (0, y + .045, z), b=.03, seg=3, taper=(.86, .84))
        for x in (-.2, .2): m.box(.07, .03, .10, IRON, (x, y + .035, z - .34), b=.006)
        m.tube([(-.10, y + .070, z + .22), (-.10, y + .12, z + .22), (.10, y + .12, z + .22), (.10, y + .070, z + .22)], .009, BLK, seg=8, per=3)
    # launcher plinth
    m.lathe([(.001, .02), (.33, .02), (.36, .0), (.38, -.05), (.40, -.10)][::-1], IRON, (0, 2.955, .90), seg=36); bolts(m, [(math.cos(a) * .345, 2.975, .90 + math.sin(a) * .345) for a in np.arange(10) * TAU / 10], .014, CHROME, 'y')
    # roof rack rails with a few stores
    for s in m.sides():
        x = .80; m.tube([(x, 2.76, .32), (x, 2.90, .22), (x, 2.925, .10), (x, 2.925, -2.05), (x, 2.90, -2.17), (x, 2.76, -2.27)], .019, IRON, seg=10, per=4)
        for z in (-.38, -.92, -1.45): m.tube([(x, 2.72, z), (x, 2.925, z)], .015, IRON, seg=8)
        m.box(.09, .02, .09, IRON, (x, 2.765, -.92), (0, 0, -.45), b=.004)
    # air horns
    for x, l in ((-.62, .42), (-.72, .34)): p, n = C.on('T', x, 1.42); m.lathe([(.016, 0), (.018, l * .5), (.032, l * .85), (.058, l), (.054, l - .004), (.014, l * .6)], CHROME, (x, 2.845, 1.22), seg=20, axis='z'); m.box(.05, .14, .05, CHROME, (x, 2.79, 1.30), b=.008); m.sph(.030, CHROME, (x, 2.845, 1.22), seg=12)
def mirrors(m, C, H):
    for s in m.sides():
        m.tube([(1.10, 2.30, 1.99), (1.32, 2.29, 2.05), (1.40, 2.24, 2.06), (1.40, 1.78, 2.06), (1.32, 1.71, 2.05), (1.13, 1.66, 2.02)], .015, CHROME, seg=10, per=5)
        with m.at((1.40, 2.06, 2.06), (0, -.10, 0)): m.box(.22, .33, .055, BLK, b=.022, seg=3); m.box(.19, .30, .006, mat(0xaebcc4, .03, 1, 0, .1), (0, 0, -.028), b=.002); m.sph(.075, CHROME, (.0, -.255, .01), s=(1, .75, .5)); m.sph(.068, mat(0xaebcc4, .03, 1, 0, .1), (0, -.255, -.008), s=(1, .75, .42))
        for y in (2.29, 1.70): m.box(.06, .07, .05, IRON, (1.115, y, 2.0), b=.008)
    # crossover mirror on the door side only: the gun fires past the other fender
    p, n = H.on('T', .98, 3.02); q, n = H.on('T', 1.05, 3.28)
    m.tube([p, p + Vector((.05, .25, .03)), (1.06, 1.72, 3.17)], .011, CHROME, seg=8, per=5); m.tube([q, q + Vector((.0, .22, -.02)), (1.06, 1.72, 3.17)], .011, CHROME, seg=8, per=5)
    m.sph(.115, CHROME, (1.06, 1.80, 3.17), s=(1, 1, .36), seg=20); m.sph(.105, mat(0xaebcc4, .03, 1, 0, .1), (1.06, 1.80, 3.157), s=(1, 1, .36), seg=20)
    for a in (p, q): m.cyl(.03, .015, CHROME, a, seg=14)
def gun_post(m, H):
    p, n = H.on('T', -.95, 2.5); y = p.y; m.lathe([(.15, 0), (.15, .018), (.075, .035), (.062, .06), (.060, 1.50 - y), (.11, 1.515 - y), (.12, 1.54 - y), (.001, 1.54 - y)], IRON, (-.95, y - .012, 2.5), seg=24); bolts(m, [(-.95 + math.cos(a) * .118, y + .012, 2.5 + math.sin(a) * .118) for a in np.arange(6) * TAU / 6], .012, STEEL, 'y')
    for a in (.4, 2.5, 4.6): m.tube([(-.95 + math.cos(a) * .13, y, 2.5 + math.sin(a) * .13), (-.95 + math.cos(a) * .05, y + .14, 2.5 + math.sin(a) * .05)], .012, IRON, seg=6)
def parts(m):
    def P(q, n): return but(q, layer='part:' + n)
    # stop sign on its swing arm
    with m.at((1.28, 1.42, 1.0), (0, math.pi / 2 - .5, 0)):
        O = lambda r: [(math.cos(math.pi / 8 + i * TAU / 8) * r, math.sin(math.pi / 8 + i * TAU / 8) * r) for i in range(8)]; RED = P(mat(0xb81a10, .4, .05, 0, .8), 'stop'); WH = P(mat(0xe9e2d2, .45, 0, 0, .8), 'stop')
        m.plate(O(.27), .014, P(BLK, 'stop'), (.33, 0, 0)); m.plate(O(.262), .020, WH, (.33, 0, 0)); m.plate(O(.238), .026, RED, (.33, 0, 0))
        for k in (0, math.pi): m.text('STOP', .135, WH, (.33, 0, .013 if not k else -.013), (0, k, 0), t=.006, w=.40)
        for y in (-.17, .17):
            for z in (1, -1): m.lathe([(.028, 0), (.027, .010), (.012, .020), (.001, .022)][::1], P(but(TAILL, E=2.2), 'stop'), (.33, y, .013 * z), (0, 0 if z > 0 else math.pi, 0), seg=12, axis='z')
        for y in (-.10, .10): m.box(.36, .030, .022, P(IRON, 'stop'), (.0, y, -.020), b=.005); m.cyl(.018, .06, P(STEEL, 'stop'), (-.17, y, -.015), seg=10)
        m.box(.07, .32, .11, P(BLK, 'stop'), (-.20, 0, -.03), b=.015); bolts(m, [(x, y, -.006) for x in (.12, ) for y in (-.10, .10)], .010, P(STEEL, 'stop'))
    # the hive: honeycomb launcher
    H = 'hive'; DK = P(mat(0x232323, .5, .6), H); Y = P(mat(0xe0a010, .38, .1), H)
    with m.at((0, 2.95, -2.75), (-.35, 0, 0)):
        m.box(1.30, .50, .70, DK, (0, .27, -.03), b=.045, seg=3)
        for x in (-.66, .66): m.box(.035, .54, .62, Y, (x, .27, -.03), b=.012); m.box(.02, .10, .64, DK, (x * 1.022, .27, -.03), b=.006)
        for x in (-.42, 0, .42): m.box(.06, .53, .74, Y, (x, .27, -.04), b=.012) if x else None
        m.box(1.36, .05, .10, Y, (0, .53, .30), b=.012); m.box(1.36, .05, .10, Y, (0, .01, .30), b=.012)
        hx = lambda r, a=math.pi / 6: [(math.cos(a + i * TAU / 6) * r, math.sin(a + i * TAU / 6) * r) for i in range(6)]
        for j in range(3):
            for i in range(5 if j % 2 == 0 else 4):
                x = (i - (2 if j % 2 == 0 else 1.5)) * .232; y = .27 + (j - 1) * .170 * 1.0
                with m.at((x, y, .325)):
                    pr = hx(.098); bm = bmesh.new(); rows = [[bm.verts.new((px * k, py * k, z)) for px, py in pr] for k, z in ((1.0, -.02), (1.0, .055), (.93, .072), (.78, .060), (.74, -.04))[::2 if m.lod else 1]]
                    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[q], a[(q + 1) % 6], b[(q + 1) % 6], b[q])) for q in range(6)]
                    m.add(bm, Y); m.plate(hx(.076), .01, P(GAP, H), (0, 0, -.03), b=0); m.lod or m.lathe([(.056, -.03), (.056, -.005), (.050, .0)], P(BRASS, H), seg=14, axis='z'); m.lathe([(.050, -.03), (.052, .005), (.040, .035), (.018, .062), (.001, .070)], P(mat(0xc8321a, .35, .1), H), seg=14, axis='z')
        for s in m.sides(): m.box(.10, .34, .26, P(IRON, H), (.46, -.06, -.02), (.35, 0, 0), b=.015); m.tube([(.30, .02, -.36), (.30, .0, -.50), (.12, -.06, -.52), (.10, -.10, -.36)], .018, P(RUBBER, H), seg=8)
        for x in (-.25, .25): m.cyl(.07, .05, P(STEEL, H), (x, .30, -.40), axis='z', seg=18)
    # the sting: striped abdomen and a steel spike
    S = 'sting'
    with m.at((0, 1.32, -3.62), (-.10, math.pi, 0)):
        m.lathe([(.001, 0), (.30, 0), (.30, .02), (.25, .035), (.24, .05)], P(IRON, S), seg=32, axis='z'); bolts(m, [(math.cos(a) * .272, math.sin(a) * .272, .030) for a in np.arange(8) * TAU / 8], .014, P(STEEL, S))
        for i in range(5):
            r, r2, z = .235 - i * .030, .235 - (i + 1) * .030, .04 + i * .105; m.lathe([(r * .90, z - .005), (r * 1.02, z + .018), (r * 1.03, z + .05), (r2 * 1.06, z + .098), (r2 * .86, z + .112)], P(mat(0xe0a010, .3, .1) if i % 2 == 0 else mat(0x141414, .28, .3), S), seg=30, axis='z')
        m.lathe([(.085, .55), (.080, .60), (.055, .70), (.034, .85), (.016, 1.02), (.001, 1.14)], P(CHROME, S), seg=20, axis='z'); m.tor(.082, .014, P(BRASS, S), (0, 0, .575), axis='z', seg=24, seg2=8)
        for a in (.6, 2.54): m.tube([(math.cos(a) * .24, math.sin(a) * .24, .03), (math.cos(a) * .27, math.sin(a) * .27, .22), (math.cos(a) * .12, math.sin(a) * .12, .55)], .014, P(COPPER, S), seg=8)
def wheels(m):
    with relayer(m, 'wf'): wheel(m, F['r'], F['w'], 'truck', 0x1f1f20, letters='BUZZ')
    with relayer(m, 'wr'): wheel(m, R['r'], R['w'], 'truck', 0x1f1f20, letters='BUZZ')
def make(lod):
    m = Lite('hornet', A, lod); LIGHT[0] = lod; C = body_shell(m); windows(m, C); door(m, C); interior(m); flanks(m, C); armour(m, C); lamps(m, C); rear(m, C); roof(m, C)
    H = hood_shell(m); front(m, H); ram(m); mirrors(m, C, H); gun_post(m, H); parts(m)
    m.bvh = C.bvh
    for a, b in ((.10, .72), (-.86, -.24)): wiper(m, a + .06, b, 1.735, 2.10)
    C.apply(); H.apply(); underbody(m, F, R, .53, 1.14, -3.4, 3.3); return finish(m, wheels, lod)
def placed(L): return place(L, F, R)
