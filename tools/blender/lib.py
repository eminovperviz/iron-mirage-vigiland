"""Iron Mirage model kit: builds game meshes in Blender (bpy) and writes the compact files the game loads.

Coordinates are the game's: X side (+X = car's left flank "L"), Y up, Z forward, metres. Nothing is converted.
A Model collects geometry in named layers. Every face carries a material (see mat()); normals, livery UVs and
ambient occlusion are computed on export. Build with lod=0 for the full mesh and lod=1 for the light one.
"""
import bpy, bmesh, gzip, json, math, os, random, struct, sys
import numpy as np
from mathutils import Matrix, Vector, Euler, noise as mnoise
from mathutils.bvhtree import BVHTree
from contextlib import contextmanager

TAU = math.tau
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'models')
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def smooth(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def keys(*kv):
    """Piecewise smooth curve through (x, y) pairs: keys((0,1),(2,3))(x). Monotone cubic, no overshoot."""
    kv = sorted(kv); X = [k[0] for k in kv]; Y = [k[1] for k in kv]; n = len(X)
    d = [(Y[i + 1] - Y[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]] if n > 1 else [0]
    def f(x):
        if x <= X[0]: return Y[0]
        if x >= X[-1]: return Y[-1]
        i = max(k for k in range(n - 1) if X[k] <= x); h = X[i + 1] - X[i]; t = (x - X[i]) / h
        return Y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h * t * t * (t - 1)
    return f

def mat(c=0x808080, R=.5, M=0., E=0., G=1., layer='trim', region=None, uv=None):
    """c sRGB hex, R roughness, M metalness, E emission 0..8, G how much grime/dust it takes 0..1.
    layer: trim (vertex colours) | body (painted: uses the livery atlas, c multiplies it) | glass | anything else = separate mesh.
    layer 'tex:<name>' uses the tiling photo texture assets/tex/<name>_{d,n,arm}.webp: c, R and M multiply it, uv = metres per repeat
    (box projected) or a function uv(p, n, c) -> (u, v) with p the corner, n the face normal, c the face centre.
    layer 'skin:<name>' is the same for a one-off (non tiling) picture. layer 'col' is the invisible collision mesh.
    region (body only): S flank, T top, F front, B back of the livery atlas; None = pick from the face normal."""
    return dict(c=c, R=R, M=M, E=E, G=G, layer=layer, region=region, uv=uv)
def but(m, **k): return {**m, **k}
PAINT = mat(0xffffff, 1, 1, 0, .8, 'body')
GLASS = mat(0x10161a, .04, 0, 0, .35, 'glass')
CHROME = mat(0xdcdee0, .12, 1, 0, .4); STEEL = mat(0x8a8f93, .38, .9); IRON = mat(0x2c2f33, .5, .75); BLACK = mat(0x111214, .55, .1)
RUBBER = mat(0x141416, .88, 0); GAP = mat(0x050506, .95, 0, 0, .1); LINING = mat(0x0c0c0d, .95, 0, 0, .15); COPPER = mat(0xb8683a, .28, .95); BRASS = mat(0xc79a45, .28, .95)
LEATHER = mat(0x2a201a, .6, 0, 0, .3); CLOTH = mat(0x3a3d40, .92, 0, 0, .3); DASH = mat(0x17181a, .7, 0, 0, .3)
HEADL = mat(0xfff1d0, .15, 0, 3.4, .1); TAILL = mat(0xd01208, .18, 0, 1.6, .1); AMBER = mat(0xff8a1a, .18, 0, 1.3, .1); LENS = mat(0xe8f0f4, .05, 0, 0, .1, 'glass')

def lin(h): # sRGB hex -> linear rgb
    v = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255.; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)

def eul(r): return Euler(r, 'XYZ').to_matrix().to_4x4()

class Model:
    def __init__(self, name, atlas=None, lod=0):
        self.name, self.atlas, self.lod = name, atlas, lod
        self.M = Matrix.Identity(4); self.mats = []; self.key = {}
        self.hard = {}      # layer -> bmesh of hard-surface pieces (normals from angle + face weight)
        self.skins = []     # (object mesh, reference bvh data) for subdivided bodies
        self.body = None; self.col = []

    # ---- transforms ------------------------------------------------------------------------------
    @contextmanager
    def at(self, p=(0, 0, 0), r=(0, 0, 0), s=1):
        old = self.M; sc = Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1))
        self.M = old @ Matrix.Translation(p) @ eul(r) @ sc
        try: yield self
        finally: self.M = old
    def sides(self):
        """for s in m.sides(): everything added is built on +X and mirrored for s = -1."""
        old = self.M
        for s in (1, -1): self.M = old @ Matrix.Diagonal((s, 1, 1, 1)); yield s
        self.M = old

    # ---- materials -------------------------------------------------------------------------------
    def slot(self, m):
        k = (m['c'], m['R'], m['M'], m['E'], m['G'], m['layer'], m['region'], m.get('recess'), m.get('uv'))
        if k not in self.key: self.key[k] = len(self.mats); self.mats.append(m)
        return self.key[k]

    # ---- hard-surface pieces ----------------------------------------------------------------------
    def add(self, bm, m, p=(0, 0, 0), r=(0, 0, 0), s=1, keepmat=False):
        """Bake a bmesh into the model with material m at p / r / s below the current transform."""
        sc = Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1)); X = self.M @ Matrix.Translation(p) @ eul(r) @ sc
        if not keepmat:
            i = self.slot(m)
            for f in bm.faces: f.material_index = i
        bm.transform(X)
        if X.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        T = self.hard.setdefault(m['layer'] if not keepmat else 'trim', bmesh.new()); me = bpy.data.meshes.new('t'); bm.to_mesh(me); T.from_mesh(me); bpy.data.meshes.remove(me); bm.free()
    def seg(self, n): return max(5, n // 2) if self.lod else n

    def box(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), b=None, seg=2, taper=None):
        """Bevelled box; taper=(tx,tz) scales the top face."""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w, h, d, 1)))
        if taper:
            for v in bm.verts:
                if v.co.y > 0: v.co.x *= taper[0]; v.co.z *= taper[1]
        b = min(.02, min(w, h, d) * .2) if b is None else min(b, min(w, h, d) * .48)
        if b > 0 and not (self.lod and b < .03): bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1 if self.lod else seg, profile=.5, affect='EDGES')
        self.add(bm, m, p, r)
    def cyl(self, r0, h, m, p=(0, 0, 0), r=(0, 0, 0), r1=None, seg=24, b=None, axis='y', cap=True):
        """Cylinder along axis (x, y or z), chamfered rims. r1 = far end radius."""
        r1 = r0 if r1 is None else r1; b = min(.012, min(r0, r1) * .12, h * .2) if b is None else b
        P = [(r0 - b, -h / 2), (r0, -h / 2 + b), (r1, h / 2 - b), (r1 - b, h / 2)] if b > 0 and not self.lod else [(r0, -h / 2), (r1, h / 2)]
        if cap: P = [(0, -h / 2)] + P + [(0, h / 2)]
        self.lathe(P, m, p, r, seg, axis)
    def lathe(self, prof, m, p=(0, 0, 0), r=(0, 0, 0), seg=32, axis='y', arc=TAU, a0=0.):
        """Revolve [(radius, height), ...] about axis. Outside faces out when height increases."""
        bm = bmesh.new(); n = self.seg(seg); full = abs(arc - TAU) < 1e-6; rows = []
        for rad, y in prof:
            if rad < 1e-6: rows.append([bm.verts.new((0, y, 0))] * (n + 1)); continue
            row = [bm.verts.new((math.cos(a0 + arc * i / n) * rad, y, math.sin(a0 + arc * i / n) * rad)) for i in range(n if full else n + 1)]
            rows.append(row + [row[0]] if full else row)
        for A, B in zip(rows, rows[1:]):
            for i in range(n):
                q = [A[i], B[i], B[i + 1], A[i + 1]]; u = []
                for v in q:
                    if v not in u: u.append(v)
                if len(u) > 2: bm.faces.new(u)
        X = {'y': Matrix.Identity(4), 'x': Matrix.Rotation(-math.pi / 2, 4, 'Z'), 'z': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]; bm.transform(X); self.add(bm, m, p, r)
    def sph(self, rad, m, p=(0, 0, 0), r=(0, 0, 0), s=1, seg=24, cut=math.pi):
        """Sphere, or a dome cut at polar angle `cut` (opens downwards)."""
        k = max(4, self.seg(seg) // 2)
        with self.at(p, r, s): self.lathe([(math.sin(cut * i / k) * rad if 0 < i < k or cut < math.pi - 1e-3 and i else 0, math.cos(cut * i / k) * rad) for i in range(k, -1, -1)], m, seg=seg)
    def tor(self, R, r0, m, p=(0, 0, 0), r=(0, 0, 0), s=1, seg=36, seg2=10, axis='y'):
        k = self.seg(seg2)
        with self.at(p, r, s): self.lathe([(R + math.cos(a) * r0, math.sin(a) * r0) for a in [-math.pi + TAU * i / k for i in range(k + 1)]], m, seg=seg, axis=axis)
    def tube(self, pts, rad, m, seg=12, per=8, cap=True, closed=False, straight=False, squash=None):
        """Round bar through points (Catmull-Rom unless straight). rad may be a list. squash=(a,b) for flat bars."""
        P = [Vector(p) for p in pts]; n = len(P); per = max(2, per // 2) if self.lod else per; seg = max(5, seg // 2) if self.lod else seg; C, Rr = [], []
        rr = rad if isinstance(rad, (list, tuple)) else [rad] * n
        if straight or n == 2: C, Rr = P[:], list(rr)
        else:
            for i in range(n if closed else n - 1):
                g = (lambda k: P[k % n]) if closed else (lambda k: P[k] if 0 <= k < n else P[0] * 2 - P[1] if k < 0 else P[-1] * 2 - P[-2]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
                for j in range(per):
                    t = j / per; C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); Rr.append(lerp(rr[i], rr[(i + 1) % n], t))
            if not closed: C.append(P[-1]); Rr.append(rr[-1])
        N = len(C); T = [((C[(i + 1) % N] - C[i - 1]) if closed else (C[min(i + 1, N - 1)] - C[max(i - 1, 0)])).normalized() for i in range(N)]
        u = T[0].orthogonal().normalized(); bm = bmesh.new(); rows = []
        if squash: u = (Vector((0, 1, 0)) - T[0] * T[0].y); u = u.normalized() if u.length > 1e-3 else T[0].orthogonal().normalized()
        for i in range(N):
            u = (u - T[i] * u.dot(T[i])).normalized(); w = T[i].cross(u); k = 1.
            if 0 < i < N - 1 and (straight or n == 2): k = 1 / max(.5, math.cos(T[i].angle(C[i + 1] - C[i])))
            a, b = squash or (1, 1); rows.append([bm.verts.new(C[i] + (u * math.cos(TAU * j / seg) * a + w * math.sin(TAU * j / seg) * b) * Rr[i] * k) for j in range(seg)])
        for i in range(N if closed else N - 1):
            A, B = rows[i], rows[(i + 1) % N]
            for j in range(seg): bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))
        if cap and not closed: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        self.add(bm, m)
    def plate(self, pts, t, m, p=(0, 0, 0), r=(0, 0, 0), b=.004, holes=()):
        """Flat sheet from an outline [(x, y), ...] extruded t along z, bevelled."""
        bm = bmesh.new(); area = sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(pts, pts[1:] + pts[:1])); q = pts if area > 0 else pts[::-1]
        f = bm.faces.new([bm.verts.new((x, y, t / 2)) for x, y in q]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, -t)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if b and not self.lod: bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=min(b, t * .45), segments=1, affect='EDGES')
        self.add(bm, m, p, r)
    def text(self, s, size, m, p=(0, 0, 0), r=(0, 0, 0), t=.006, font=None, w=None):
        """Raised lettering facing +z, centred. w = squeeze to this width."""
        if self.lod: return
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = t / 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
        if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        X = [v.co.x for v in bm.verts]; k = min(1, w / (max(X) - min(X))) if w else 1; self.add(bm, m, p, r, (k, 1, 1)); bpy.data.objects.remove(o)
    def grid(self, P, m, close_u=False, close_v=False, sub=1, crease=None, thick=0, flip=False, p=(0, 0, 0), r=(0, 0, 0)):
        """Surface through a control grid P[row][col] of points, Catmull-Clark subdivided `sub` times.
        crease(i, j, 'u'|'v') -> 0..1 for the edge leaving point (i, j) along the columns (u) or rows (v). thick solidifies."""
        bm = bmesh.new(); V = [[bm.verts.new(q) for q in row] for row in P]; ni, nj = len(P), len(P[0]); cr = bm.edges.layers.float.new('crease_edge')
        for i in range(ni if close_v else ni - 1):
            for j in range(nj if close_u else nj - 1):
                q = (V[i][j], V[i][(j + 1) % nj], V[(i + 1) % ni][(j + 1) % nj], V[(i + 1) % ni][j]); bm.faces.new(q[::-1] if flip else q)
        if crease:
            for i in range(ni):
                for j in range(nj):
                    for d, a in (('u', (i, (j + 1) % nj)), ('v', ((i + 1) % ni, j))):
                        e = bm.edges.get((V[i][j], V[a[0]][a[1]])) if V[i][j] is not V[a[0]][a[1]] else None
                        if e: e[cr] = max(e[cr], crease(i, j, d) or 0)
        self.sub(bm, max(0, sub - self.lod), thick); self.add(bm, m, p, r)
    def blob(self, bm, m, sub=2, p=(0, 0, 0), r=(0, 0, 0), s=1):
        """Subdivide any bmesh cage (cushions, tanks, sculpted lumps) and add it."""
        self.sub(bm, max(0, sub - self.lod)); self.add(bm, m, p, r, s)
    def cushion(self, w, h, d, m, p=(0, 0, 0), r=(0, 0, 0), k=.35, sub=2):
        """Soft box: seats, sacks, padding. k = edge softness."""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w, h, d, 1))); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(w, h, d) * k, segments=1, affect='EDGES'); self.blob(bm, m, sub, p, r)
    @staticmethod
    def sub(bm, n, thick=0):
        me = bpy.data.meshes.new('s'); bm.to_mesh(me); [me.materials.append(None) for _ in range(max([f.material_index for f in bm.faces], default=0) + 1)]; o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o)
        if thick: q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = thick; q.offset = -1
        if n: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = n
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm.clear(); bm.from_mesh(e); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)

    # ---- subdivided bodies -------------------------------------------------------------------------
    def shell(self, S, a, b, label=None, groove=None, crease=None, cap=None, cuts=(), levels=2, gap=.0045, depth=.014, rim=.03, glass_in=.010, gasket=None, recess=None):
        """The coachwork: a closed box-shaped cage of rings, subdivided, with real shut lines, glass and wheel wells.

        S      list of rings back to front. Ring = [(x, y, z), ...] HALF profile: 0 = bottom centre ... a = bottom corner ... b = shoulder ... last = top centre.
               The number of points above the shoulder must equal a (so that the end caps are quads): len = b + a + 1.
        label  f(k, j) -> material for the cell between rings k, k+1 and points j, j+1. Default PAINT. Cap cells: k = 'F'/'B', j = (col, row).
        groove f(k, j, d) -> True for a shut line on the edge leaving (k, j) along the ring (d='u') or along the car (d='v').
        crease same signature -> 0..1.   cap  f(end, col, row, p) -> p to shape the end caps.
        cuts   [(z, y, radius, x_inner, x_outer)] wheel wells.   recess {material slot dict id: depth} via mat key 'recess'.
        """
        nj = len(S[0]); assert nj == b + a + 1, f'ring has {nj} points, needs b+a+1={b + a + 1}'; nk = len(S); label = label or (lambda k, j: PAINT)
        bm = bmesh.new(); cr = bm.edges.layers.float.new('crease_edge'); V = {}
        for k in range(nk):
            for j in range(nj):
                for s in (1, -1):
                    if s < 0 and (j == 0 or j == nj - 1): V[k, j, s] = V[k, j, 1]
                    else: V[k, j, s] = bm.verts.new((abs(S[k][j][0]) * s if 0 < j < nj - 1 else 0, S[k][j][1], S[k][j][2]))
        def face(q, s, m, reg):
            q = q if s > 0 else q[::-1]; u = []
            for v in q:
                if v not in u: u.append(v)
            f = bm.faces.new(u); f.material_index = self.slot(but(m, region=reg) if m['layer'] == 'body' and not m['region'] else m); f.smooth = True
        for k in range(nk - 1):
            for j in range(nj - 1):
                for s in (1, -1): face([V[k, j, s], V[k, j + 1, s], V[k + 1, j + 1, s], V[k + 1, j, s]], s, label(k, j), 'S' if a <= j < b + 1 else 'T')
        for end, k in (('B', 0), ('F', nk - 1)):
            G = {}; R = S[k]; nr = b - a
            for s in (1, -1):
                for c in range(a + 1):
                    for r in range(nr + 1):
                        if r == 0: G[c, r, s] = V[k, c, s]; continue
                        if r == nr: G[c, r, s] = V[k, nj - 1 - c, s]; continue
                        if c == a: G[c, r, s] = V[k, a + r, s]; continue
                        if c == 0 and s < 0: G[c, r, s] = G[c, r, 1]; continue
                        t = r / nr; lo, hi, sd = Vector(R[c]), Vector(R[nj - 1 - c]), Vector(R[a + r]); fx = lerp(R[c][0] / max(1e-6, R[a][0]), R[nj - 1 - c][0] / max(1e-6, R[b][0]), t); ty = clamp((sd.y - R[a][1]) / max(1e-6, R[b][1] - R[a][1]))
                        p = (sd.x * fx, lerp(lo.y, hi.y, ty), lerp(lerp(lo.z, hi.z, ty), sd.z, fx ** 3)); p = cap(end, c, r, p) if cap else p; G[c, r, s] = bm.verts.new((p[0] * s if c else 0, p[1], p[2]))
                for c in range(a):
                    for r in range(nr):
                        q = [G[c, r, s], G[c + 1, r, s], G[c + 1, r + 1, s], G[c, r + 1, s]]; face(q if end == 'F' else q[::-1], s, label(end, (c, r)), end)
            for s in (1, -1):
                for c in range(a + 1):
                    for r in range(nr + 1):
                        for d, o in (('u', (c + 1, r)), ('v', (c, r + 1))):
                            if o[0] <= a and o[1] <= nr:
                                e = bm.edges.get((G[c, r, s], G[o[0], o[1], s]))
                                if e:
                                    if crease: e[cr] = max(e[cr], crease(end, (c, r), d) or 0)
                                    if groove and groove(end, (c, r), d): e.seam = True
        for k in range(nk):
            for j in range(nj):
                for s in (1, -1):
                    for d, o in (('u', (k, j + 1)), ('v', (k + 1, j))):
                        if o[0] < nk and o[1] < nj:
                            e = bm.edges.get((V[k, j, s], V[o[0], o[1], s]))
                            if e:
                                if crease: e[cr] = max(e[cr], crease(k, j, d) or 0)
                                if groove and groove(k, j, d): e.seam = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); self.sub(bm, levels - self.lod); bm.verts.ensure_lookup_table(); bm.normal_update()
        ref = self.ref(bm); self.bvh = ref[0]
        # shut lines: split the seam edges into a thin strip and sink it
        E = [e for e in bm.edges if e.seam]
        if E and not self.lod:
            r = bmesh.ops.bevel(bm, geom=E, offset=gap, segments=1, affect='EDGES', clamp_overlap=True, material=self.slot(GAP)); F = [f for f in r['faces'] if f.is_valid]
            bmesh.ops.inset_region(bm, faces=F, thickness=.0006, depth=-depth, use_even_offset=False, use_boundary=False); gi = self.slot(GAP)
            for f in F:
                for e in f.edges:
                    for g in e.link_faces:
                        if g.is_valid and ref[0].find_nearest(g.calc_center_median())[3] > .002: g.material_index = gi
        elif self.lod:
            pass
        # wheel wells
        for z, y, rad, xi, xo in cuts:
            for s in (1, -1): bm = self.cut(bm, rad, abs(xo - xi), ((xi + xo) / 2 * s, y, z), LINING)
        # recessed areas (grilles, intakes): materials with a 'recess' key
        for i, m in enumerate(self.mats):
            if m.get('recess'):
                F = [f for f in bm.faces if f.material_index == i]
                if F: bmesh.ops.inset_region(bm, faces=F, thickness=0, depth=-m['recess'], use_even_offset=False, use_boundary=True)
        # glazing: lift the panes out, give the openings a rim and a gasket
        gl = [i for i, m in enumerate(self.mats) if m['layer'] == 'glass']; F = [f for f in bm.faces if f.material_index in gl]
        if F:
            g2 = bm.copy(); bmesh.ops.delete(g2, geom=[f for f in g2.faces if f.material_index not in gl], context='FACES')
            for v in g2.verts: v.co -= v.normal * glass_in
            bmesh.ops.delete(bm, geom=F, context='FACES'); B = [e for e in bm.edges if e.is_boundary]
            if gasket: self.loops(B, gasket)
            r = bmesh.ops.extrude_edge_only(bm, edges=B); ri = self.slot(BLACK)
            for f in r['geom']:
                if isinstance(f, bmesh.types.BMFace): f.material_index = ri
            for v in r['geom']:
                if isinstance(v, bmesh.types.BMVert):
                    v.co -= Vector(self.nearest_n(ref, v.co)) * rim
            self.skins.append((g2, ref, 'glass'))
        self.skins.append((bm, ref, 'body')); self.body = bm
    def loops(self, edges, gasket):
        """Sweep a bar along boundary loops: window rubbers and bright trim. gasket = (radius, material, lift)."""
        rad, m, lift = gasket; left = set(edges); link = {}
        for e in edges:
            for v in e.verts: link.setdefault(v, []).append(e)
        while left:
            e = left.pop(); a, v = e.verts; L = [a.co + a.normal * lift, v.co + v.normal * lift]
            while True:
                nx = [q for q in link[v] if q in left]
                if not nx: break
                e = nx[0]; left.discard(e); v = e.other_vert(v); L.append(v.co + v.normal * lift)
            if len(L) <= 6: continue
            shut = (L[0] - L[-1]).length < 1e-4; L = L[:-1] if shut else L; self.tube(self.trim(L, rad) if shut and not self.lod else L, rad, m, seg=6 if self.lod else 8, closed=shut, straight=True)
    @staticmethod
    def trim(L, rad):
        """Closed run of a window frame: true corners get a tight bend, everything between them runs as a curve through the points."""
        n = len(L); d = [(L[(i + 1) % n] - L[i]) for i in range(n)]; hard = {i for i in range(n) if d[i - 1].angle(d[i], 0) > .55}; C = []
        for i in range(n):
            j = (i + 1) % n; a, b, l = L[i], L[j], d[i].length; r0, r1 = (min(rad * 2.2, l * .45) if k in hard else 0 for k in (i, j)); u = d[i].normalized()
            if i in hard: # bend: leaves the last straight at r before the corner, joins the next one at r after it
                p, q = a - d[i - 1].normalized() * min(rad * 2.2, d[i - 1].length * .45), a + u * r0; C += [p.lerp(a, s).lerp(a.lerp(q, s), s) for s in (0, .25, .5, .75, 1)]
            else: C.append(a)
            ta = u * l if i in hard else (b - L[i - 1]) * .5; tb = u * l if j in hard else (L[(j + 1) % n] - a) * .5   # one-sided at corners, so nothing swings out
            for s in (.25, .5, .75):
                if r0 / l + .06 < s < 1 - r1 / l - .06: C.append(a * (2 * s ** 3 - 3 * s ** 2 + 1) + ta * (s ** 3 - 2 * s ** 2 + s) + b * (3 * s ** 2 - 2 * s ** 3) + tb * (s ** 3 - s ** 2))
        i = 0
        while i < len(C) and len(C) > 12: # points that lie on the line between their neighbours carry nothing
            a, b, c = C[i - 1], C[i], C[(i + 1) % len(C)]; e = c - a
            if e.length < .25 and e.length > 1e-6 and (b - a).cross(e).length / e.length < 2.5e-4: C.pop(i)
            else: i += 1
        return C
    def cut(self, bm, rad, w, p, m, seg=48):
        """Boolean a cylinder (axis x) out of a closed bmesh."""
        me = bpy.data.meshes.new('b'); bm.to_mesh(me); o = bpy.data.objects.new('b', me); c = bmesh.new(); n = seg // (2 if self.lod else 1)
        bmesh.ops.create_cone(c, cap_ends=True, segments=n, radius1=rad, radius2=rad, depth=w, matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); i = self.slot(m)
        for f in c.faces: f.material_index = i
        mc = bpy.data.meshes.new('c'); c.to_mesh(mc); c.free(); oc = bpy.data.objects.new('c', mc)
        for i in range(len(self.mats)): q = bpy.data.materials.get(f'M{i}') or bpy.data.materials.new(f'M{i}'); me.materials.append(q); mc.materials.append(q)
        for q in (o, oc): bpy.context.collection.objects.link(q)
        k = o.modifiers.new('b', 'BOOLEAN'); k.operation = 'DIFFERENCE'; k.object = oc; k.solver = 'EXACT'; k.material_mode = 'INDEX'
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); out = bmesh.new(); out.from_mesh(e); bpy.data.objects.remove(o); bpy.data.objects.remove(oc); bpy.data.meshes.remove(me); bpy.data.meshes.remove(mc); bm.free(); return out
    @staticmethod
    def ref(bm):
        t = bm.copy(); bmesh.ops.triangulate(t, faces=t.faces[:]); t.normal_update(); t.verts.ensure_lookup_table(); t.faces.ensure_lookup_table()
        return BVHTree.FromBMesh(t), [[v.co.copy() for v in f.verts] for f in t.faces], [[v.normal.copy() for v in f.verts] for f in t.faces]
    @staticmethod
    def nearest_n(ref, p):
        q, n, i, d = ref[0].find_nearest(p)
        if i is None: return n
        a, b, c = ref[1][i]; A = ((b - a).cross(c - a)).length
        if A < 1e-12: return n
        u = ((b - q).cross(c - q)).length / A; v = ((c - q).cross(a - q)).length / A; w = max(0, 1 - u - v); N = ref[2][i]; return (N[0] * u + N[1] * v + N[2] * w).normalized()
    def hit(self, o, d):
        """First point of the coachwork along a ray: hit((x, y, 9), (0, 0, -1)) -> (point, normal) or (None, None). Use it to seat lamps, badges, wipers."""
        p, n, i, t = self.bvh.ray_cast(Vector(o), Vector(d).normalized()); return p, n
    def flare(self, z, y, R, m=PAINT, w=.05, out=.03, a0=-.15, a1=math.pi + .15, inn=.03, n=28):
        """Wheel-arch lip that follows the flank at the well (z, y, radius R)."""
        P = []; n = n // (2 if self.lod else 1); last = None
        for i in range(n + 1):
            t = lerp(a0, a1, i / n); row = []
            for rr, o in ((R + w, .0), (R + w * .6, out * .55), (R + w * .18, out), (R - .004, out * .9), (R - .010, out * .4), (R - .006, -inn)):
                q, nn = self.hit((3, y + math.sin(t) * max(rr, R + .012), z + math.cos(t) * max(rr, R + .012)), (-1, 0, 0)); x = q.x if q else last; last = x
                row.append((x + o - (.004 if rr == R + w else 0), y + math.sin(t) * rr, z + math.cos(t) * rr))
            P.append(row)
        for s in self.sides(): self.grid(P, but(m, region='S') if m['layer'] == 'body' else m, sub=1)

    # ---- export --------------------------------------------------------------------------------------
    def uvof(self, reg, p, n):
        """Livery atlas coordinates, the same layout as class Livery in js/vehicles.js."""
        d = self.atlas; H, W, L = d['y1'], d['w'] * 2, d['z1'] - d['z0']; s1 = min(1 / L, 1 / (3 * H + W)); s2 = min(1 / (L + W + .1), 1 / (2 * H + W)); side = s2 > s1; s = s2 if side else s1
        o = dict(L=(0, 0), R=(0, H * s), T=(0, 2 * H * s), F=((L + .1) * s, 0) if side else (0, (2 * H + W) * s), B=((L + .1) * s, H * s) if side else (W * s, (2 * H + W) * s)); x, y, z = p
        if reg is None: q = np.abs(n); reg = 'S' if q[0] >= q[1] and q[0] >= q[2] else 'T' if q[1] >= q[2] else 'F' if n[2] > 0 else 'B'
        if reg == 'S': reg = 'L' if (x if abs(x) > .02 else n[0]) > 0 else 'R'
        a, b = dict(L=(d['z1'] - z, H - y), R=(z - d['z0'], H - y), T=(d['z1'] - z, x + d['w']), F=(x + d['w'], H - y), B=(d['w'] - x, H - y))[reg]; return o[reg][0] + a * s, 1 - (o[reg][1] + b * s)
    def corners(self, bm, ref=None, angle=38):
        """-> P, N, material per triangle corner."""
        me = bpy.data.meshes.new('x')
        if ref is None:
            for f in bm.faces: f.smooth = True
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY'); bm.to_mesh(me); 
        for _ in self.mats: me.materials.append(None)
        me.set_sharp_from_angle(angle=math.radians(angle)); o = bpy.data.objects.new('x', me); bpy.context.collection.objects.link(o); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); nl = len(e.loops); vi = np.empty(nl, 'i'); e.loops.foreach_get('vertex_index', vi); co = np.empty(len(e.vertices) * 3, 'f'); e.vertices.foreach_get('co', co); N = np.empty(nl * 3, 'f'); e.corner_normals.foreach_get('vector', N); mi = np.empty(len(e.polygons), 'i'); e.polygons.foreach_get('material_index', mi)
        P = co.reshape(-1, 3)[vi]; N = N.reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        A = np.linalg.norm(np.cross(P[1::3] - P[::3], P[2::3] - P[::3]), axis=1); ok = A > 1e-9; k = np.repeat(ok, 3); P, N, mi = P[k], N[k], mi[ok]
        if ref is not None: # coachwork keeps the normals of the smooth surface, so cuts and shut lines leave no dents in the reflections
            C = P.reshape(-1, 3, 3).mean(1); fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fn /= np.linalg.norm(fn, axis=1)[:, None]
            for t in range(len(mi)):
                q, n, i, d = ref[0].find_nearest(C[t])
                if d is not None and d < .003 + (.012 if self.mats[mi[t]]['layer'] == 'glass' else 0) and abs(n.dot(Vector(fn[t]))) > .7:
                    for c in range(3):
                        nn = self.nearest_n(ref, Vector(P[t * 3 + c]))
                        if nn.dot(Vector(fn[t])) < 0: nn = -nn
                        N[t * 3 + c] = nn
        return P, N, np.repeat(mi, 3)
    def build(self, ao=1., ground=0., rays=40, reach=1.6):
        """Collect layers: {name: dict(pos, nor, uv, col, pbr, ao)} per corner."""
        parts = [self.corners(b) for b in self.hard.values()] + [self.corners(b, r) for b, r, _ in self.skins]
        P = np.concatenate([p[0] for p in parts]); N = np.concatenate([p[1] for p in parts]); mi = np.concatenate([p[2] for p in parts]); N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
        C = np.array([lin(m['c']) for m in self.mats])[mi]; B = np.array([(m['R'], m['M'], m['E'] / 8, m['G']) for m in self.mats])[mi]; lay = np.array([m['layer'] for m in self.mats], object)[mi]; U = np.zeros((len(P), 2)); body = np.nonzero(lay == 'body')[0]
        if self.atlas and len(body):
            fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fn /= np.maximum(1e-12, np.linalg.norm(fn, axis=1))[:, None]
            for i in body: t = i // 3; c = P[t * 3:t * 3 + 3].mean(0); n = fn[t]; U[i] = self.uvof(self.mats[mi[i]]['region'], P[i] if abs(c[0]) > .02 or self.mats[mi[i]]['region'] != 'S' else P[i], n if abs(c[0]) < .02 else np.array([c[0], n[1], n[2]]) if self.mats[mi[i]]['region'] == 'S' else n)
        fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fn /= np.maximum(1e-12, np.linalg.norm(fn, axis=1))[:, None]; cen = P.reshape(-1, 3, 3).mean(1)
        for i, m in enumerate(self.mats):
            if not m.get('uv'): continue
            k = np.nonzero(mi == i)[0]; n, p = fn[k // 3], P[k]
            if callable(m['uv']): U[k] = [m['uv'](a, b, c) for a, b, c in zip(p, n, cen[k // 3])]; continue
            q = np.abs(n); x = (q[:, 0] > q[:, 1]) & (q[:, 0] >= q[:, 2]); y = ~x & (q[:, 1] > q[:, 2]); U[k] = np.stack([np.where(x, p[:, 2], p[:, 0]), np.where(y, p[:, 2], p[:, 1])], 1) / m['uv']
        A = np.ones(len(P)); solid = np.array([l != 'glass' and l != 'col' for l in lay])
        if ao: A = self.occlusion(P, N, solid, ground, rays, reach, ao)
        return {n: dict(pos=P[k], nor=N[k], uv=U[k], col=C[k], pbr=B[k], ao=A[k], fine=n in ('body', 'glass')) for n in dict.fromkeys(lay) for k in [lay == n]}
    def occlusion(self, P, N, solid, ground, rays, reach, k):
        T = P[np.repeat(solid[::3], 3)]; bvh = BVHTree.FromPolygons(T.tolist(), np.arange(len(T)).reshape(-1, 3).tolist()); rng = np.random.default_rng(3); n = 16 if self.lod else rays; g = (np.arange(n) + .5) / n; phi = np.pi * (1 + 5 ** .5) * np.arange(n); D = np.stack([np.sqrt(g) * np.cos(phi), np.sqrt(g) * np.sin(phi), np.sqrt(1 - g)], 1)
        # corners of big faces are often buried in a neighbour, which would blacken the whole face: sample those further in, then average per vertex
        cen = np.repeat(P.reshape(-1, 3, 3).mean(1), 3, 0); d = np.linalg.norm(cen - P, axis=1); w = np.clip((d - .12) / .5, 0, 1); w = w * w * (3 - 2 * w); Q = P + (cen - P) * (w * .42)[:, None]
        key = lambda A: np.unique(np.round(np.concatenate([A * 400, N * 6], 1)).astype('i8'), axis=0, return_index=True, return_inverse=True)
        _, f, inv = key(Q); out = np.empty(len(f)); cast = bvh.ray_cast
        for j, i in enumerate(f):
            nn = N[i]; t = np.array([0, 1, 0]) if abs(nn[1]) < .9 else np.array([1, 0, 0]); u = np.cross(t, nn); u /= np.linalg.norm(u); v = np.cross(nn, u); dirs = D[:, :1] * u + D[:, 1:2] * v + D[:, 2:] * nn; o = Vector(Q[i] + nn * .004); occ = 0.
            for d in dirs.tolist():
                h = cast(o, d, reach)[3]
                if h is not None: occ += 1 - (h / reach) ** .7 * .6
                elif ground is not None and d[1] < 0 and (o.y - ground) / -d[1] < reach * 1.5: occ += .55
            out[j] = 1 - k * occ / n
        a = out[inv.ravel()]; _, f2, i2 = key(P); i2 = i2.ravel(); return np.clip(np.bincount(i2, a) / np.bincount(i2), .06, 1)[i2]

def pack(L):
    """Index and quantise one layer -> (meta, bytes)."""
    p = L['pos']; lo = p.min(0); sz = np.maximum(p.max(0) - lo, 1e-6); q = np.zeros((len(p), 3), 'u2'); q[:] = np.round((p - lo) / sz * 65535)
    n = np.round(np.clip(L['nor'], -1, 1) * 32767).astype('i2'); ul = np.minimum(L['uv'].min(0), 0); us = np.maximum(L['uv'].max(0) - ul, 1); uv = np.round((L['uv'] - ul) / us * 65535).astype('u2'); c = np.round(np.sqrt(np.clip(np.concatenate([L['col'], (L['ao'] ** 2)[:, None]], 1), 0, 1)) * 255).astype('u1'); b = np.round(np.clip(L['pbr'], 0, 1) * 255).astype('u1')
    rec = np.zeros(len(p), dtype=[('p', 'u2', 3), ('n', 'i2', 3), ('u', 'u2', 2), ('c', 'u1', 4), ('b', 'u1', 4)]); n = n if L.get('fine') else (np.round(n / 256.) * 256).clip(-32767, 32767).astype('i2'); rec['p'], rec['n'], rec['u'], rec['c'], rec['b'] = q, (np.round(n / 256.) * 256).clip(-32767, 32767).astype('i2'), uv, c, b
    U, first, inv = np.unique(rec, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); idx = rank[inv.ravel()].astype('u4'); V = rec[first[order]]; V['n'] = n[first[order]]; t = idx.reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    out = b''.join(V[k].tobytes() for k in 'pnucb'); out += b'\0' * (-len(out) % 4) + t.tobytes()  # planar streams compress better
    return dict(v=len(V), i=int(t.size), lo=lo.tolist(), sz=sz.tolist(), **({} if us.max() <= 1 and ul.min() >= 0 else dict(ul=ul.tolist(), us=us.tolist()))), out
def col_only(L):
    return {**L, 'nor': L['nor'] * 0, 'uv': L['uv'] * 0, 'col': L['col'] * 0, 'pbr': L['pbr'] * 0, 'ao': L['ao'] * 0}
def write(name, lods, extra=None):
    """assets/models/<name>.bin: gzip( u32 header length, JSON header, data ). lods = [layers, layers]."""
    head, data, off = dict(lods=[], **(extra or {})), [], 0
    for L in lods:
        h = {}
        for k, v in L.items():
            if k == 'col' and head['lods']: continue # one collision mesh is enough
            m, d = pack(col_only(v) if k == 'col' else v); m['o'] = off; h[k] = m; data.append(d); off += len(d)
        head['lods'].append(h)
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, name + '.bin')
    with open(f, 'wb') as fh: fh.write(gzip.compress(struct.pack('<I', len(j)) + j + b''.join(data), 9, mtime=0))
    for i, h in enumerate(head['lods']): print(f'{name} lod{i}:', ' '.join(f"{k}={m['i'] // 3}t/{m['v']}v" for k, m in h.items()), 'total', sum(m['i'] for m in h.values()) // 3)
    print(f, os.path.getsize(f) // 1024, 'KB')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def preview(layers, path, views, size=(880, 540), samples=8, livery=None, ground=True):
    """Quick Cycles render of the exported data. views = [(eye, target, fov_deg), ...] -> one contact sheet."""
    sc = bpy.context.scene; bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles'); sc.render.engine = 'CYCLES'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.use_persistent_data = True; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising = False; sc.cycles.samples = samples * 3
    sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = 'AgX'
    for o in list(sc.objects): bpy.data.objects.remove(o)
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5); rmp = nt.nodes.new('ShaderNodeValToRGB'); e = rmp.color_ramp.elements; e[0].color = (.32, .22, .14, 1); e[0].position = .47; e[1].color = (.10, .22, .5, 1); q = e.new(.505); q.color = (1.1, .9, .72, 1); q = e.new(.62); q.color = (.35, .5, .75, 1)
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], rmp.inputs[0]); nt.links.new(rmp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8
    Y2Z = Matrix.Rotation(math.pi / 2, 4, 'X'); su = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); su.data.energy = 4.5; su.data.angle = .02; su.data.color = (1, .86, .68); su.rotation_euler = (Y2Z @ Matrix.Rotation(math.radians(35), 4, 'Y') @ Matrix.Rotation(math.radians(-42), 4, 'X')).to_euler(); sc.collection.objects.link(su)
    gp = bpy.data.meshes.new('g'); gp.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', gp); sc.collection.objects.link(go); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .27, .19, 1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; gp.materials.append(gm)
    for name, L in layers.items():
        if name == 'col' or name[:2] == 'n:' and name != 'n:0': continue # n:* are alternatives, show the first
        n = len(L['pos']); me = bpy.data.meshes.new(name); me.from_pydata(L['pos'].tolist(), [], np.arange(n).reshape(-1, 3).tolist()); me.normals_split_custom_set(L['nor'].tolist())
        for an, dat in (('col', np.concatenate([L['col'], np.ones((n, 1))], 1)), ('pbr', L['pbr'])): at = me.color_attributes.new(an, 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', dat.astype('f').ravel())
        uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', L['uv'].astype('f').ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; b = nt.nodes.new('ShaderNodeVertexColor'); b.layer_name = 'pbr'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(b.outputs[0], sp.inputs[0]); nt.links.new(a.outputs[0], bs.inputs['Base Color'])
        if name == 'body':
            bs.inputs['Coat Weight'].default_value = 1; bs.inputs['Coat Roughness'].default_value = .05; bs.inputs['Roughness'].default_value = .35; bs.inputs['Metallic'].default_value = .3
            if livery:
                im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(livery); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(im.outputs[0], mx.inputs[6]); nt.links.new(a.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
            else: bs.inputs['Base Color'].default_value = (.03, .05, .09, 1); nt.links.remove(bs.inputs['Base Color'].links[0])
        elif name.split(':')[0] in ('tex', 'skin'):
            for suf in ('d', 'n', 'arm'):
                f = os.path.join(ROOT, 'assets', 'tex', f"{name.split(':')[1]}_{suf}.webp")
                if not os.path.exists(f): continue
                im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f, check_existing=True)
                if suf == 'd': mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(im.outputs[0], mx.inputs[6]); nt.links.new(a.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
                else: im.image.colorspace_settings.name = 'Non-Color'
                if suf == 'n': nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
                if suf == 'arm':
                    s2 = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs[0], s2.inputs[0])
                    for o, i, n2 in ((1, 0, 'Roughness'), (2, 1, 'Metallic')): ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; nt.links.new(s2.outputs[o], ml.inputs[0]); nt.links.new(sp.outputs[i], ml.inputs[1]); nt.links.new(ml.outputs[0], bs.inputs[n2])
        elif name == 'glass': bs.inputs['Transmission Weight'].default_value = 0; bs.inputs['Alpha'].default_value = .45; bs.inputs['Roughness'].default_value = .03
        else:
            nt.links.new(sp.outputs[0], bs.inputs['Roughness']); nt.links.new(sp.outputs[1], bs.inputs['Metallic']); ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 8; nt.links.new(sp.outputs[2], ml.inputs[0]); nt.links.new(ml.outputs[0], bs.inputs['Emission Strength']); nt.links.new(a.outputs[0], bs.inputs['Emission Color'])
        me.materials.append(m); o = bpy.data.objects.new(name, me); o.matrix_world = Y2Z; sc.collection.objects.link(o)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; fs = []
    for i, (eye, tgt, fov) in enumerate(views):
        E, T = Y2Z @ Vector(eye), Y2Z @ Vector(tgt); cam.location = E; cam.rotation_euler = (T - E).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); cam.data.clip_start = .02; sc.render.filepath = f'{path}.{i}.png'; bpy.ops.render.render(write_still=True); fs.append(sc.render.filepath)
    from PIL import Image
    I = [Image.open(f).convert('RGB') for f in fs]; nc = 2 if len(I) > 1 else 1; w, h = size; S = Image.new('RGB', (w * nc, h * -(-len(I) // nc)))
    for i, q in enumerate(I): S.paste(q, (i % nc * w, i // nc * h))
    S.save(path, quality=90); [os.remove(f) for f in fs]
