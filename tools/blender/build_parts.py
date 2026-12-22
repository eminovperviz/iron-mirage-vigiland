"""Shared architecture parts: walls with real openings, windows, doors, ladders, railings, plant, signs.
Every function takes the Model first and builds under its current transform. Walls and what hangs on them face +z."""
from lib import *
from functools import lru_cache
import signs

def tex(name, c=0xffffff, s=3., R=1., M=1., G=.7, uv=None):
    """Tiling photo surface. s = metres per repeat, c tints it."""
    return mat(c, R, M, 0, G, 'tex:' + name, uv=uv or s)
@lru_cache(None)
def swap(s): # box projection turned by 90 degrees: boards that run up, ribs that run along
    def f(p, n, c):
        a = np.abs(n); u, v = (p[2], p[1]) if a[0] > a[1] and a[0] >= a[2] else (p[0], p[2]) if a[1] > a[2] else (p[0], p[1]); return v / s, u / s
    return f
COL = mat(layer='col')
GALV = mat(0x9aa0a2, .45, .8); DARK = mat(0x24272a, .6, .5); PAINTW = mat(0xd9d2c0, .55, .05); PAINTG = mat(0x4c5a58, .55, .2); PAINTR = mat(0x8a3020, .55, .1, 0, 1.1); YEL = mat(0xe0a92a, .55, .1); WOOD = mat(0x7a5a3c, .8); WOODG = mat(0x8d7b66, .88); DIRTY = mat(0x3a3128, .95); LAMP = mat(0xffe3b0, .3, 0, 5, 0); LAMPC = mat(0xe8f2ff, .3, 0, 4, 0)
RUSTY = mat(0x6e4028, .85, .3, 0, 1.2); PANE = mat(0x1b2a2e, .05, 0, 0, .5, 'glass'); GLOW = mat(0x4a3a20, .08, 0, .7, .3, 'glass'); ALU = mat(0xb6b9ba, .35, .9)

# ---- basics --------------------------------------------------------------------------------------------
def bx(m, w, h, d, mt, p=(0, 0, 0), r=(0, 0, 0), b=.012, seg=1):
    """Box with one cheap chamfer; plain when it is a thin strip, and in the light build unless the chamfer is 6 cm or more."""
    m.box(w, h, d, mt, p, r, b=0 if (m.lod and b < .06) or sorted((w, h, d))[1] < .075 else b, seg=seg)
def colbox(m, w, h, d, p=(0, 0, 0), r=(0, 0, 0)):
    m.box(w, h, d, COL, p, r, b=0)
def hull(m, pts, mt=COL):
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m.add(bm, mt)
def frame_of(a, b, up=(0, 1, 0)):
    A, B = Vector(a), Vector(b); z = (B - A).normalized(); u = Vector(up); u = u - z * u.dot(z)
    if u.length < 1e-3: u = Vector((1, 0, 0)) - z * z.x
    y = u.normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (A + B) / 2; return M, (B - A).length
def bar(m, a, b, w, h, mt, up=(0, 1, 0), bev=0, ext=0):
    """Rectangular bar from a to b, h along `up`."""
    M, L = frame_of(a, b, up); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w, h, L + ext * 2, 1)))
    if bev and not m.lod: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=1, affect='EDGES')
    bm.transform(M); m.add(bm, mt)
def section(m, a, b, prof, mt, up=(0, 1, 0), lodbox=None):
    """Rolled steel: closed outline prof [(x, y)] swept from a to b. In the light build a plain box lodbox=(w, h)."""
    if m.lod and lodbox: return bar(m, a, b, *lodbox, mt, up)
    M, L = frame_of(a, b, up); bm = bmesh.new(); A = [bm.verts.new((x, y, -L / 2)) for x, y in prof]; B = [bm.verts.new((x, y, L / 2)) for x, y in prof]; n = len(prof)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(A[::-1]); bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.transform(M); m.add(bm, mt)
def ibeam(m, a, b, h, w, mt, tf=.018, tw=.012, up=(0, 1, 0)):
    H, W, t, f = h / 2, w / 2, tw / 2, tf; section(m, a, b, [(-W, -H), (W, -H), (W, -H + f), (t, -H + f), (t, H - f), (W, H - f), (W, H), (-W, H), (-W, H - f), (-t, H - f), (-t, -H + f), (-W, -H + f)], mt, up, (w, h))
def angle(m, a, b, s, mt, t=.008, up=(0, 1, 0)):
    section(m, a, b, [(0, 0), (s, 0), (s, t), (t, t), (t, s), (0, s)], mt, up, (s * .7, s * .7))
def channel(m, a, b, h, w, mt, t=.01, up=(0, 1, 0)):
    H = h / 2; section(m, a, b, [(0, -H), (w, -H), (w, -H + t), (t, -H + t), (t, H - t), (w, H - t), (w, H), (0, H)], mt, up, (w, h))
def sheet(m, f, nu, nv, front, back=None, t=.02):
    """Surface f(u, v) -> point, u, v in 0..1, front faces du x dv. back = material of the other side, t behind it."""
    G = [[Vector(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    def add(P, mt, flip):
        bm = bmesh.new(); V = [[bm.verts.new(q) for q in r] for r in P]
        for j in range(nv):
            for i in range(nu): q = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]); bm.faces.new(q[::-1] if flip else q)
        m.add(bm, mt)
    add(G, front, False)
    if back:
        O = []
        for j in range(nv + 1):
            r = []
            for i in range(nu + 1): a = G[j][min(i + 1, nu)] - G[j][max(i - 1, 0)]; b = G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]; r.append(G[j][i] - a.cross(b).normalized() * t)
            O.append(r)
        add(O, back, True)
def ripple(m, w, h, mt, back, p=(0, 0, 0), r=(0, 0, 0), pitch=.19, amp=.028, bend=None):
    """A real corrugated sheet, ribs up, centred on p. bend(x, y) -> z curls it."""
    n = max(4, round(w / pitch) * (1 if m.lod else 6)); a = 0 if m.lod else amp; bend = bend or (lambda x, y: 0)
    with m.at(p, r): sheet(m, lambda u, v: ((u - .5) * w, (v - .5) * h, math.cos((u - .5) * w / pitch * TAU) * a / 2 + bend((u - .5) * w, (v - .5) * h)), n, 2 if m.lod else 5, mt, back, .004)
def quad(m, P, mt):
    """One flat face; counter-clockwise seen from its front."""
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in P]); m.add(bm, mt)
def boltrow(m, a, b, n, r=.014, mt=GALV, axis='z'):
    if m.lod: return
    A, B = Vector(a), Vector(b)
    for i in range(n): m.cyl(r, r * .8, mt, A.lerp(B, i / max(1, n - 1)), axis=axis, seg=6, b=0)

# ---- walls ---------------------------------------------------------------------------------------------
def lines(a, b, cuts, cell):
    L = sorted({round(q, 4) for q in [a, b] + [c for c in cuts if a < c < b]}); o = [L[0]]
    for p, q in zip(L, L[1:]): n = max(1, math.ceil((q - p) / cell - .01)); o += [p + (q - p) * i / n for i in range(1, n + 1)]
    return o
def wall(m, w, h, mt, holes=(), t=.25, inner=None, reveal=None, cell=2.0, y0=0, foot=True, back=True):
    """Outer face in the plane z = 0 looking at +z, x -w/2..w/2, y y0..h. holes [(x0, y0, x1, y1)] go right through."""
    cell = cell * (2.2 if m.lod else 1); Xs = lines(-w / 2, w / 2, [q for o in holes for q in (o[0], o[2])], cell); Ys = lines(y0, h, [q for o in holes for q in (o[1], o[3])] + ([y0 + .45] if foot and not m.lod else []), cell)
    inside = lambda x, y: any(o[0] < x < o[2] and o[1] < y < o[3] for o in holes); inner, reveal = inner or mt, reveal or mt
    for z, mm, flip in ((0, mt, False), (-t, inner, True)) if back else ((0, mt, False),):
        bm = bmesh.new(); V = {}
        g = lambda i, j: V.get((i, j)) or V.setdefault((i, j), bm.verts.new((Xs[i], Ys[j], z)))
        for i in range(len(Xs) - 1):
            for j in range(len(Ys) - 1):
                if not inside((Xs[i] + Xs[i + 1]) / 2, (Ys[j] + Ys[j + 1]) / 2): q = (g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)); bm.faces.new(q[::-1] if flip else q)
        m.add(bm, mm)
    bm = bmesh.new(); quad = lambda *q: bm.faces.new([bm.verts.new(p) for p in q])
    for a, b, c, d in holes: quad((a, b, 0), (c, b, 0), (c, b, -t), (a, b, -t)); quad((a, d, -t), (c, d, -t), (c, d, 0), (a, d, 0)); quad((a, b, -t), (a, d, -t), (a, d, 0), (a, b, 0)); quad((c, b, 0), (c, d, 0), (c, d, -t), (c, b, -t))
    if holes: m.add(bm, reveal)
    else: bm.free()
CRACK = mat(0xb8c8c8, .3, 0, 0, .3, 'glass')
def shards(m, w, h, R, mt=PANE, t=.006):
    """What is left of a pane in a w x h frame, centred on the origin."""
    brokenpane(m, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], R, mt)
def brokenpane(m, q, R, mt=PANE):
    """Pane with corners q, shot or kicked in: irregular hole off centre, a few long splinters, part fallen out down to the frame, fine cracks."""
    q = [Vector(p) for p in q]; B = lambda u, v: q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v); c = (R.uniform(.34, .66), R.uniform(.40, .68)); A = [0.]
    while A[-1] < TAU - .55: A.append(A[-1] + R.choice((.26, .38, .55, .8)) * R.uniform(.8, 1.2))
    A = [a / (A[-1] + .45) * TAU + .3 for a in A]; n = len(A); g = R.randrange(n); I, O, F = [], [], []; k = .62
    for i, a in enumerate(A):
        x, y = math.cos(a), math.sin(a); t = min(((1 - c[0]) if x > 0 else c[0]) / max(1e-6, abs(x)), ((1 - c[1]) if y > 0 else c[1]) / max(1e-6, abs(y))); k = min(.93, max(.45, k + R.uniform(-.22, .22))); f = 1. if (i - g) % n < max(2, n // 5) else k * (.58 if R.random() < .2 else 1)
        F.append(f); O.append((c[0] + x * t, c[1] + y * t)); I.append((c[0] + x * t * f, c[1] + y * t * f))
    for i in range(n):
        j = (i + 1) % n
        if F[i] > .99 and F[j] > .99: continue
        w = [O[i]]; a0, a1 = A[i], A[j] + (TAU if j == 0 else 0)
        for C in sorted(((1, 1), (0, 1), (0, 0), (1, 0)), key=lambda C: (math.atan2(C[1] - c[1], C[0] - c[0]) - a0) % TAU):
            if 1e-4 < (math.atan2(C[1] - c[1], C[0] - c[0]) - a0) % TAU < a1 - a0 - 1e-4: w.append(C)
        w += [O[j]] + ([I[j]] if F[j] < .99 else []) + ([I[i]] if F[i] < .99 else [])
        if len(w) > 2: quad(m, [B(*p) for p in w], mt)
        if not m.lod and F[i] < .9 and R.random() < .75:
            p, r = Vector(I[i]), Vector(O[i]); r = p.lerp(r, R.uniform(.5, 1)); d = (r - p).orthogonal().normalized() * .004; quad(m, [B(*(p - d)), B(*(p + d)), B(*r)], CRACK)
def clip(P, x0, y0, x1, y1):
    for ax, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        o = []
        for a, b in zip(P, P[1:] + P[:1]):
            da, db = (a[ax] - v) * s, (b[ax] - v) * s
            if da >= 0: o.append(a)
            if (da > 0) != (db > 0) and da != db: t = da / (da - db); o.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
        P = o
        if len(P) < 3: return []
    return P
RENDER = mat(0xcdbf9f, .95, 0, 0, .6); MORTAR = mat(0x9a8c76, .95, 0, 0, 1); SHADE = mat(0x4e4234, .95, 0, 0, .5); BRICK = [mat(c, .9, 0, 0, 1) for c in (0x9a6248, 0x875444, 0xa67458, 0x7a4c3e, 0x98705a)]
def spall(m, seed, x, y, w, h, box=None, brick=True):
    """Plaster fallen off a wall in the plane z = 0: broken render edge, shaded step, then bricks or bare concrete. box = (x0, y0, x1, y1) limits it (piers, sills, floor bands)."""
    R = random.Random(seed); n = 13 if m.lod else 26; a, b, c = (R.uniform(0, TAU) for _ in range(3)); box = box or (-99, -99, 99, 99)
    rad = [1 + .20 * math.sin(2 * t + a) + .14 * math.sin(3 * t + b) + .09 * math.sin(5 * t + c) + R.uniform(-.09, .09) for t in np.arange(n) * TAU / n]
    P = lambda k, dy=0.: clip([(x + math.cos(i * TAU / n) * r * (w / 2 - k), y + math.sin(i * TAU / n) * r * (h / 2 - k) + dy) for i, r in enumerate(rad)], *box)
    def face(p, z, mt):
        if len(p) > 2 and abs(sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(p, p[1:] + p[:1]))) > 1e-4: quad(m, [(*u, z) for u in p], mt)
    face(P(0), .004, RENDER)
    if m.lod: face(P(.05, -.008), .010, BRICK[0] if brick else tex('concrete', 0xc4b8a2, 1.4)); return
    face(P(.045), .007, SHADE); q = P(.052, -.014); face(q, .010, MORTAR if brick else tex('concrete', 0xc4b8a2, 1.4))
    if brick:
        q = P(.075, -.014); bw, bh = .27, .088
        for j in range(math.floor((y - h) / bh), math.ceil((y + h) / bh)):
            for i in range(math.floor((x - w) / bw) - 1, math.ceil((x + w) / bw) + 1):
                X = (i + .5 * (j % 2)) * bw
                if R.random() > .05: face(clip(q, X + .006, j * bh + .006, X + bw - .006, j * bh + bh - .006), .014, R.choice(BRICK))
def window(m, x, y, w, h, R, depth=.13, frame=PAINTW, cols=2, rows=2, sill=None, pane=PANE, broken=.0, blind=.0, boards=False, f=.055):
    """Fills an opening of wall() whose lower edge is centred on (x, y)."""
    if m.lod: # frame, cross bars, one sheet of glass
        with m.at((x, y + h / 2, -depth)):
            for s in (-1, 1): quad(m, [(s * w / 2 - (f if s > 0 else 0), -h / 2, .03), (s * w / 2 + (0 if s > 0 else f), -h / 2, .03), (s * w / 2 + (0 if s > 0 else f), h / 2, .03), (s * w / 2 - (f if s > 0 else 0), h / 2, .03)], frame); y0 = s * h / 2 - (f if s > 0 else 0); quad(m, [(-w / 2, y0, .03), (w / 2, y0, .03), (w / 2, y0 + f, .03), (-w / 2, y0 + f, .03)], frame)
            for i in range(1, cols): q = -w / 2 + i * w / cols; quad(m, [(q - f / 2, -h / 2, .025), (q + f / 2, -h / 2, .025), (q + f / 2, h / 2, .025), (q - f / 2, h / 2, .025)], frame)
            for j in range(1, rows): q = -h / 2 + j * h / rows; quad(m, [(-w / 2, q - f / 2, .025), (w / 2, q - f / 2, .025), (w / 2, q + f / 2, .025), (-w / 2, q + f / 2, .025)], frame)
            quad(m, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], pane); quad(m, [(-w / 2, -h / 2, -.5), (w / 2, -h / 2, -.5), (w / 2, h / 2, -.5), (-w / 2, h / 2, -.5)], mat(0x1a1c1a, .95))
            if boards: [m.box(w * 1.12, .17, .028, WOODG, (0, (i - 1) * h * .3, depth + .02), (0, 0, (i - 1) * .1), b=0) for i in range(3)]
        if sill: m.box(w + .22, .07, .26, sill, (x, y - .028, .05), b=0)
        return
    with m.at((x, y + h / 2, -depth)):
        for s in (-1, 1): bx(m, f, h, .07, frame, (s * (w - f) / 2, 0, 0)); bx(m, w - f * 2, f, .07, frame, (0, s * (h - f) / 2, 0))
        iw, ih = (w - f * 2) / cols, (h - f * 2) / rows
        for i in range(1, cols): m.box(f * .8, h - f * 2, .05, frame, (-w / 2 + f + i * iw, 0, 0), b=0)
        for j in range(1, rows): m.box(w - f * 2, f * .7, .045, frame, (0, -h / 2 + f + j * ih, 0), b=0)
        for i in range(cols):
            for j in range(rows):
                p = (-w / 2 + f + (i + .5) * iw, -h / 2 + f + (j + .5) * ih, 0)
                if R.random() < broken:
                    if not m.lod and R.random() < .8:
                        with m.at(p): shards(m, iw, ih, R, pane)
                else: quad(m, [(p[0] + a * iw / 2, p[1] + b * ih / 2, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], pane)
        if cols > 1: m.box(.02, .11, .03, GALV, (-w / 2 + f + iw + f * .3, -.05, .045), b=0); m.box(.07, .016, .014, GALV, (-w / 2 + f + iw, -.05, .065), b=0)
        if R.random() < blind and not boards: # venetian blind, half down and crooked
            q = R.uniform(.35, .95) * h; k = R.uniform(-.06, .06); n = max(4, int(q / .075)); bx(m, w - .06, .05, .05, PAINTW, (0, h / 2 - .07, -.10))
            for i in range(n): c, a = h / 2 - .11 - (i + .5) / n * (q - .1), k * i / n; W = w / 2 - .05; quad(m, [(-W, c - .026 - a * W, -.082), (W, c - .026 + a * W, -.082), (W, c + .026 + a * W, -.118), (-W, c + .026 - a * W, -.118)], mat(0xcfc6ae, .6))
        if boards:
            for i in range(3): bx(m, w * 1.12, .17, .028, WOODG, (R.uniform(-.03, .03), (i - 1) * h * .3 + R.uniform(-.05, .05), depth + .02), (0, 0, R.uniform(-.14, .14)), b=.006)
    if sill: bx(m, w + .22, .07, .26, sill, (x, y - .028, .05), (.05, 0, 0), b=.015, seg=2)
def pm(c, s=2.2, **k):
    """Painted, chipped steel."""
    return tex("paintmetal", c, s, **k)
DOORR = pm(0xb04a34, 1.7); DOORG = pm(0x5f8a80, 1.7); DOORS = pm(0x8b9488, 1.7)
def door(m, x, y, w, h, leaf=DOORR, frame=PAINTG, depth=.12, leaves=1, lite=False, ajar=0., panels=2, bar_=False):
    """Fills a door opening whose threshold is centred on (x, y)."""
    with m.at((x, y, -depth)):
        f = .07
        for s in (-1, 1): bx(m, f, h, .12, frame, (s * (w - f) / 2, h / 2, 0))
        bx(m, w - f * 2, f, .12, frame, (0, h - f / 2, 0)); bx(m, w, .03, .22, GALV, (0, .015, .03), b=.008)
        lw = (w - f * 2) / leaves - .008; lh = h - f - .03
        for i in range(leaves):
            s = -1 if i == 0 else 1
            with m.at((s * (w / 2 - f), .025, .02), (0, s * -ajar if i == 0 or leaves == 1 else 0, 0)):
                c = -s * lw / 2; bx(m, lw, lh, .045, leaf, (c, lh / 2, 0), b=.008)
                ph = lh / panels
                for k in range(panels):
                    top = k == panels - 1
                    if lite and top: bx(m, lw * .66, ph * .74, .056, frame, (c, ph * (k + .47), 0), b=.006); m.box(lw * .56, ph * .64, .066, PANE, (c, ph * (k + .47), 0), b=0); m.box(lw * .55, ph * .63, .058, GAP, (c, ph * (k + .47), 0), b=0)
                    elif not m.lod: bx(m, lw * .72, ph * .72, .062, leaf, (c, ph * (k + .5), 0), b=.014)
                hx = -s * (lw - .09)
                if not m.lod:
                    for z in (1, -1): bx(m, .045, .20, .012, GALV, (hx, 1.02, z * .032), b=.004); m.tube([(hx, 1.04, z * .03), (hx, 1.04, z * .075), (hx + s * .11, 1.04, z * .078)], .010, GALV, seg=7, straight=True); m.cyl(.012, .012, BRASS, (hx, .97, z * .038), axis='z', seg=8)
                    for yy in (.22, lh / 2, lh - .22): m.cyl(.012, .11, GALV, (0, yy, .03), seg=6, b=0)
                    bx(m, lw * .9, .17, .052, GALV, (c, .13, 0), b=.004)
                    if bar_: m.tube([(c - lw * .32, 1.0, .03), (c - lw * .32, 1.0, .09), (c + lw * .32, 1.0, .09), (c + lw * .32, 1.0, .03)], .014, GALV, seg=8, straight=True)

# ---- fittings ------------------------------------------------------------------------------------------
def railing(m, pts, h=1.05, step=1.5, mt=GALV, r=.022, mid=(.5,), kick=True, closed=False):
    """Posts with foot flanges, top rail, knee rails, toe board along pts (the walking level)."""
    P = [Vector(p) for p in pts]; seg = 5 if m.lod else 6; L = P + [P[0]] if closed else P
    for a, b in zip(L, L[1:]):
        d = (b - a).length; n = max(1, round(d / step))
        for i in range(n + (0 if (closed or b is not L[-1]) else 1)):
            q = a.lerp(b, i / n); m.tube([q, q + Vector((0, h, 0))], r * .9, mt, seg=seg, cap=False)
            if not m.lod: m.cyl(r * 2.4, .012, mt, q + Vector((0, .006, 0)), seg=8, b=0)
        if kick: bar(m, a + Vector((0, .07, 0)), b + Vector((0, .07, 0)), .008, .11, mt)
        for k in mid: m.tube([a + Vector((0, h * k, 0)), b + Vector((0, h * k, 0))], r * .7, mt, seg=seg, cap=False)
    m.tube([q + Vector((0, h, 0)) for q in P], r, mt, seg=seg, straight=True, closed=closed)
def ladder(m, p, y1, mt=GALV, w=.46, off=.20, cage=2.3, over=0., step=.30, foot=0.):
    """Up a wall that faces +z: p = foot on the wall, y1 = height of the landing, over = how far the stiles rise above it."""
    x, y0, z = p; zz = z + off
    for s in (-1, 1):
        m.box(.05, y1 + over - y0 - foot, .014, mt, (x + s * w / 2, (y1 + over + y0 + foot) / 2, zz), b=0)
        for y in np.arange(y0 + foot + .5, y1, 2.2): m.box(.045, .014, off, mt, (x + s * w / 2, y, z + off / 2), b=0)
    for y in np.arange(y0 + foot + .28, y1 + over * .4, step * (2 if m.lod else 1)): m.tube([(x - w / 2, y, zz), (x + w / 2, y, zz)], .012, mt, seg=6, cap=False)
    if cage and y1 - y0 > cage + 1:
        rr = .38; A = np.linspace(-.35, math.pi + .35, 6 if m.lod else 11); ring = lambda y: [(x + rr * math.cos(a), y, zz + .28 + rr * math.sin(a)) for a in A]
        top = y1 + over * .95; Y = np.linspace(y0 + cage, top, max(3, int((top - y0 - cage) / (1.8 if m.lod else .85)) + 1))
        for y in Y: m.tube([(x - w / 2, y, zz)] + ring(y) + [(x + w / 2, y, zz)][::1], .022, mt, seg=4, straight=True, squash=(1, .22), cap=False)
        for k in range(0, len(A), 2): c = ring(0)[k]; m.box(.035, Y[-1] - Y[0], .006, mt, (c[0], (Y[0] + Y[-1]) / 2, c[2]), (0, math.pi / 2 - A[k], 0), b=0)
def downpipe(m, x, y1, z=0, r=.05, mt=GALV, y0=.18, out=.09):
    """Hopper, swan neck, pipe with sleeves and brackets, shoe."""
    bx(m, r * 4, .18, r * 3.4, mt, (x, y1, z + out + .03), b=.02)
    if m.lod: return m.tube([(x, y1 - .08, z + out), (x, y0, z + out)], r, mt, seg=10, cap=False)
    m.tube([(x, y1 - .08, z + out + .03), (x, y1 - .22, z + out), (x, y0 + .15, z + out), (x, y0 + .03, z + out + .03), (x, y0 - .03, z + out + .12)], r, mt, seg=6 if m.lod else 10, straight=True)
    if not m.lod:
        for y in np.arange(y0 + .6, y1 - .4, 1.7): m.cyl(r * 1.18, .07, mt, (x, y, z + out), seg=10, b=0); bx(m, .03, .03, out, mt, (x, y, z + out / 2), b=0)
def gutter(m, a, b, r=.075, mt=GALV):
    """Half round gutter hung from the line a-b."""
    A, B = Vector(a), Vector(b); d = (B - A).normalized(); s = d.cross(Vector((0, 1, 0))).normalized(); n = 4 if m.lod else 8; g = lambda k: [q + s * math.cos(t) * k + Vector((0, math.sin(t) * k, 0)) for q in (A, B) for t in [math.pi + math.pi * i / n for i in range(n + 1)]]
    for k, fl in ((r, False), (r * .88, True)):
        bm = bmesh.new(); V = [bm.verts.new(q) for q in g(k)]
        for i in range(n): q = (V[i], V[i + 1], V[n + 2 + i], V[n + 1 + i]); bm.faces.new(q if fl else q[::-1])
        m.add(bm, mt)
    if not m.lod:
        for i in range(int((B - A).length / .9) + 1): q = A + d * min((B - A).length - .02, .02 + i * .9); m.tube([q + s * math.cos(t) * r * 1.06 + Vector((0, math.sin(t) * r * 1.06, 0)) for t in np.linspace(math.pi, TAU, 7)], .008, mt, seg=4, straight=True)
def conduit(m, pts, r=.016, mt=GALV, box_=None):
    if m.lod: return
    m.tube(pts, r, mt, seg=5 if m.lod else 7, straight=True)
    if box_ is not None and not m.lod: bx(m, .16, .2, .09, mt, box_, b=.012); boltrow(m, (box_[0] - .055, box_[1] + .075, box_[2] + .048), (box_[0] + .055, box_[1] + .075, box_[2] + .048), 2, .007)
def acunit(m, p, r=(0, 0, 0), w=.92, h=.62, d=.36, bracket=True, pipe=.7):
    """Outdoor unit of a split air conditioner, fan towards +z."""
    c = mat(0xd4cfbf, .5, .1)
    with m.at(p, r):
        bx(m, w, h, d, c, (0, h / 2, 0), b=.025, seg=2); q = h * .40
        if m.lod: m.lathe([(q, .01), (.001, .01)], DARK, (-w * .16, h / 2, d / 2), seg=16, axis='z'); return
        m.lathe([(q * 1.06, 0), (q * 1.02, .024), (q * .94, .024), (q * .92, .004), (.001, .004)], DARK, (-w * .16, h / 2, d / 2), seg=22, axis='z')
        if 1:
            for i in range(4): m.box(q * .62, .10, .006, mat(0x5b5f5e, .6, .1), (-w * .16 + q * .45 * math.cos(i * TAU / 4 + .4), h / 2 + q * .45 * math.sin(i * TAU / 4 + .4), d / 2 - .012), (.5, 0, i * TAU / 4 + .4), b=0)
            for k in (.35, .62, .88): m.lathe([(q * k + .005, .026), (q * k - .005, .026)], GALV, (-w * .16, h / 2, d / 2), seg=18, axis='z')
            for i in range(6): m.box(q * 1.9, .006, .005, GALV, (-w * .16, h / 2, d / 2 + .024), (0, 0, i * math.pi / 6), b=0)
            for i in range(7): x0, x1, yy = w * .26, w * .46, h * .2 + i * h * .095; quad(m, [(x0, yy, d / 2 + .002), (x1, yy, d / 2 + .002), (x1, yy + .026, d / 2 + .002), (x0, yy + .026, d / 2 + .002)], DARK)
        for s in (-1, 1):
            if bracket: m.box(.04, .04, d + .3, GALV, (s * w * .34, -.02, -.12), b=0); bar(m, (s * w * .34, -.04, d * .4), (s * w * .34, -.38, -d / 2 - .24), .03, .03, GALV)
            else: bx(m, .09, .08, d + .08, DIRTY, (s * w * .34, -.03, 0))
        if pipe: m.tube([(w * .42, .12, -.1), (w * .55, .10, -.16), (w * .55, -.2, -.24), (w * .52, -pipe, -.27)], .022, mat(0xb9b09a, .8), seg=7)
def bulkhead(m, p, r=(0, 0, 0), glow=LAMP, s=1.):
    """Caged round wall lamp facing +z."""
    if m.lod: return m.box(.16 * s, .16 * s, .09, glow, p, r, b=0)
    with m.at(p, r, s):
        m.lathe([(.12, -.02), (.125, .02), (.105, .035), (.001, .035)], DARK, seg=14, axis='z'); m.sph(.09, glow, (0, 0, .03), s=(1, 1, .8), seg=12)
        if not m.lod:
            for a in (0, math.pi / 2): m.tube([(.11 * math.cos(t) * math.cos(a), .11 * math.cos(t) * math.sin(a), .03 + .095 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], .006, GALV, seg=4, straight=True, cap=False)
def barnlamp(m, p, r=(0, 0, 0), reach=.9, up=.35, shade=mat(0x2f4a46, .4, .2), glow=LAMP, s=1.):
    """Swan-neck shop lamp on a wall that faces +z."""
    with m.at(p, r, s):
        if m.lod: y = up * .45; m.lathe([(.265, y - .27), (.075, y - .045), (.001, y + .035)], shade, (0, 0, reach), seg=14); m.lathe([(.25, y - .25), (.001, y - .24)][::-1], but(glow, E=glow['E'] * .4), (0, 0, reach), seg=14); m.box(.03, .03, reach, shade, (0, up * .7, reach / 2), (-.1, 0, 0), b=0); return
        m.cyl(.07, .03, shade, (0, 0, .015), axis='z', seg=10, b=0); m.tube([(0, 0, .02), (0, up * .7, reach * .22), (0, up, reach * .6), (0, up * .75, reach * .93), (0, up * .45, reach)], .017, shade, seg=6, per=3); y = up * .45
        m.lathe([(.265, y - .27), (.272, y - .262), (.25, y - .20), (.17, y - .10), (.075, y - .045), (.055, y + .03), (.001, y + .035)], shade, (0, 0, reach), seg=16); m.lathe([(.262, y - .268), (.235, y - .20), (.155, y - .105), (.001, y - .07)][::-1], PAINTW, (0, 0, reach), seg=16); m.sph(.062, glow, (0, y - .17, reach), seg=8)
def vent(m, p, r=.16, h=.7, mt=GALV):
    """Roof pipe with a flashing and a rain cap."""
    with m.at(p): m.lathe([(r * 1.9, 0), (r * 1.7, .03), (r * 1.05, .12), (r, .14), (r, h)], mt, seg=16); m.lathe([(r * 1.6, h + .10), (r * 1.62, h + .12), (r * .9, h + .21), (.001, h + .25)], mt, seg=16); m.lathe([(r * 1.58, h + .10), (.001, h + .16)][::-1], DARK, seg=16); [bx(m, .02, .16, .006, mt, (r * math.cos(a), h + .05, r * math.sin(a)), (0, -a, 0), b=0) for a in (.3, 2.4, 4.5)]
def louvre(m, w, h, p, r=(0, 0, 0), mt=GALV, n=7):
    with m.at(p, r):
        if m.lod: return quad(m, [(-w / 2, -h / 2, .02), (w / 2, -h / 2, .02), (w / 2, h / 2, .02), (-w / 2, h / 2, .02)], but(mt, c=0x4a4e50))
        for s in (-1, 1): bx(m, .04, h, .06, mt, (s * w / 2, 0, .02)); bx(m, w, .04, .06, mt, (0, s * h / 2, .02))
        m.box(w, h, .01, GAP, (0, 0, -.004), b=0); [m.box(w - .04, .008, .07, mt, (0, h * ((i + .5) / n - .5), .015), (.6, 0, 0), b=0) for i in range(n)]
def drum(m, p, c=0x3f6a72, r=.29, h=.88, rot=(0, 0, 0)):
    with m.at(p, rot): m.lathe([(.001, .02), (r * .93, .02), (r, 0), (r, h * .32), (r * 1.05, h * .34), (r, h * .36), (r, h * .64), (r * 1.05, h * .66), (r, h * .68), (r, h), (r * .94, h - .02), (.001, h - .02)], mat(c, .5, .3, 0, 1), seg=16); m.cyl(.035, .03, GALV, (r * .55, h - .01, 0), seg=10)
def sign(m, cell, w, h, p=(0, 0, 0), r=(0, 0, 0), box=.06, frame=mat(0x3a4043, .55, .5), E=0., layer='skin:signs', lip=.05, back=True):
    """Painted sheet facing +z with a folded frame. cell = name in signs.CELLS, or None for uv 0..1 (then give layer)."""
    with m.at(p, r):
        I = m.M.inverted(); a, b, c, d = signs.uv(cell) if cell else (0, 0, 1, 1)
        def f(q, n, cc): v = I @ Vector(q); return a + (v.x / w + .5) * c, b + (v.y / h + .5) * d
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); m.add(bm, mat(0xffffff, 1, 1, E, .5, layer, uv=f))
        if back: m.box(w, h, box, frame, (0, 0, -box / 2 - .004), b=0)
        if lip:
            for s in (-1, 1): bx(m, lip, h + lip * 2, box + .05, frame, (s * (w + lip) / 2, 0, -box / 2 + .02), b=.01); bx(m, w, lip, box + .05, frame, (0, s * (h + lip) / 2, -box / 2 + .02), b=.01)
# ---- workshop things -----------------------------------------------------------------------------------
def tyre(m, r=.5, w=.31, y=0, lugs=22, p=(0, 0, 0), rot=(0, 0, 0), seg=36):
    """One bare tyre lying flat, its lower side at y = 0 of p."""
    with m.at(p, rot), m.at((0, y + w / 2, 0)):
        h = w / 2; ir = r * .56; m.lathe([(ir + .035, -h * .80), (ir + .01, -h * .92), (ir + .03, -h * .99), (lerp(ir, r, .45), -h), (r * .90, -h * .97), (r * .965, -h * .82), (r, -h * .60), (r, h * .60), (r * .965, h * .82), (r * .90, h * .97), (lerp(ir, r, .45), h), (ir + .03, h * .99), (ir + .01, h * .92), (ir + .035, h * .80), (r * .86, h * .72), (r * .90, 0), (r * .86, -h * .72), (ir + .035, -h * .80)], RUBBER, seg=seg)
        if m.lod: lugs = min(lugs, 11)
        for i in range(lugs):
            for s in (-1, 1):
                with m.at(r=(0, (i + (.5 if s > 0 else 0)) / lugs * TAU, 0)):
                    m.box(r * .14, w * .40, .11 if m.lod else .045, RUBBER, (r - .004, s * w * .21, 0), (s * .40, 0, 0), b=0)
                    if seg > 30 and not m.lod: m.box(.05, .035, .05, RUBBER, (r * .935, s * h * .90, .02), (0, 0, s * .8), b=0)
def workbench(m, p, a=0., w=3.0):
    """Long side on x, front towards +z."""
    with m.at(p, (0, a, 0)):
        bx(m, w, .07, .8, WOOD, (0, .95, 0), b=.015); bx(m, w, .05, .7, WOODG, (0, .25, 0)); bx(m, .55, .5, .65, PAINTG, (w / 2 - .42, .66, 0)); [bx(m, .48, .13, .03, PAINTG, (w / 2 - .42, .50 + i * .16, .335), b=.008) for i in range(3)]
        for x in (-w / 2 + .1, 0, w / 2 - .1):
            for z in (-.32, .32): angle(m, (x, 0, z), (x, .92, z), .06, DARK, up=(0, 0, 1))
        with m.at((-w / 2 + .45, .985, .28)): bx(m, .2, .05, .16, IRON, (0, .02, 0)); bx(m, .16, .16, .1, mat(0x2f5a6a, .45, .5), (0, .12, -.03), b=.015); bx(m, .16, .13, .05, mat(0x2f5a6a, .45, .5), (0, .13, .10), b=.01); m.cyl(.016, .22, GALV, (0, .1, .2), axis='z', seg=8); m.cyl(.009, .2, GALV, (0, .1, .3), axis='x', seg=6)
        if m.lod: return
        for x, c, s in ((-.35, 0x8a3020, (.4, .18, .2)), (.25, 0x6d705c, (.3, .22, .22)), (.7, 0xc0a040, (.12, .2, .12))): bx(m, *s, mat(c, .5, .3), (x, .985 + s[1] / 2, -.12), (0, x, 0), b=.012)
        m.tube([(-.35 - .13, 1.17, -.12), (-.35, 1.24, -.12), (-.35 + .13, 1.17, -.12)], .010, GALV, seg=5); drum(m, (.1, .28, 0), 0x3f6a72, .13, .35); drum(m, (-.4, .28, .05), 0x8d8a80, .15, .3); bx(m, .5, .3, .4, WOOD, (-1.0, .43, 0))
        # tool board
        bx(m, w, 1.0, .03, mat(0x5f6a58, .8), (0, 1.65, -.42)); T = random.Random(3)
        for i in range(12): x = -w / 2 + .2 + i * (w - .4) / 11; l = T.uniform(.18, .42); m.box(.028, l, .012, GALV, (x, 2.02 - l / 2, -.40), b=0); m.box(.05 if i % 3 else .16, .05, .02, (GALV, DARK, WOOD)[i % 3], (x, 2.02 - (l if i % 2 else 0), -.395), b=0)
def toolchest(m, p, a=0., c=mat(0xa22e1c, .4, .2)):
    with m.at(p, (0, a, 0)):
        bx(m, 1.2, .85, .62, c, (0, .62, 0), b=.02, seg=2); bx(m, 1.1, .42, .5, c, (0, 1.27, -.04), b=.02, seg=2); [m.cyl(.07, .05, RUBBER, (x, .07, z), axis='x', seg=10) for x in (-.5, .5) for z in (-.22, .22)]
        for i in range(5): h = (.10, .12, .15, .17, .20)[i]; y = 1.0 - (0, .12, .26, .43, .63)[i] - h / 2; bx(m, 1.12, h, .02, c, (0, y, .315), b=.006); m.box(1.0, .018, .025, GALV, (0, y + h / 2 - .02, .335), b=0)
        for i in range(3): bx(m, 1.02, .11, .02, c, (0, 1.40 - i * .13, .215), b=.006); m.box(.9, .016, .025, GALV, (0, 1.44 - i * .13, .23), b=0)
        m.tube([(.62, .85, .25), (.70, .85, .25), (.70, .85, -.25), (.62, .85, -.25)], .014, GALV, seg=6, straight=True)
def rack(m, p, a=0., w=2.4, h=2.3, d=.6, seed=1):
    """Steel shelving with boxes and tins."""
    R = random.Random(seed)
    with m.at(p, (0, a, 0)):
        for x in (-w / 2, w / 2):
            for z in (-d / 2, d / 2): m.box(.05, h, .05, mat(0x3f5a6a, .5, .4), (x, h / 2, z), b=0)
        for i in range(4):
            y = .15 + i * (h - .25) / 3; bx(m, w, .04, d, mat(0x8b8f88, .5, .5), (0, y, 0)); x = -w / 2 + .1
            while x < w / 2 - .22 and not m.lod: # cartons with tape and labels, crates, tins and cans, a tyre now and then
                k = R.random(); Y = y + .02; top = .55 if i < 3 else 1.
                if k < .10 and x < w / 2 - .66 and i < 3: tyre(m, .30, .17, 0, 0, (x + .31, Y, 0), seg=12); tyre(m, .29, .16, 0, 0, (x + .33, Y + .17, .02), seg=12); x += .68; continue
                if k < .45:
                    s, h_, d_ = R.uniform(.24, .46), R.uniform(.16, .36), R.uniform(.3, .46); C = mat(R.choice((0xa8845a, 0x9a7850, 0xb8946a, 0x8c6c48)), .9)
                    for l in range(2 if h_ < .22 and R.random() < .6 else 1):
                        with m.at((x + s / 2, Y + l * h_, R.uniform(-.03, .03)), (0, R.uniform(-.12, .12), 0)):
                            m.box(s, h_ - .004, d_, C, (0, h_ / 2, 0), b=0); m.box(.05, h_ + .002, d_ + .004, mat(0xcdb88c, .5), (0, h_ / 2, 0), b=0); quad(m, [(-s * .44, h_ * .30, d_ / 2 + .002), (-s * .10, h_ * .30, d_ / 2 + .002), (-s * .10, h_ * .72, d_ / 2 + .002), (-s * .44, h_ * .72, d_ / 2 + .002)], mat(0xe6dec8, .8)); quad(m, [(-s * .41, h_ * .56, d_ / 2 + .004), (-s * .13, h_ * .56, d_ / 2 + .004), (-s * .13, h_ * .66, d_ / 2 + .004), (-s * .41, h_ * .66, d_ / 2 + .004)], mat(R.choice((0xa83a28, 0x2f5a6a, 0x3a3a34)), .8))
                    x += s + R.uniform(.02, .10)
                elif k < .58: # open wooden tray with parts
                    s = R.uniform(.36, .5); m.box(s, .02, .4, WOOD, (x + s / 2, Y + .01, 0), b=0); [m.box(s, .15, .02, WOODG, (x + s / 2, Y + .08, q * .2), b=0) for q in (-1, 1)]; [m.box(.02, .15, .38, WOODG, (x + s / 2 + q * (s / 2 - .01), Y + .08, 0), b=0) for q in (-1, 1)]; [m.cyl(.05, .12, R.choice((IRON, GALV, COPPER)), (x + s * R.uniform(.2, .8), Y + .11, R.uniform(-.12, .12)), (R.uniform(0, 1.5), R.uniform(0, 3), 0), seg=8, b=0) for _ in range(4)]; x += s + .05
                else: # rows of tins
                    r, h_ = R.choice(((.055, .13), (.075, .19), (.10, .25), (.085, .11))); C = mat(R.choice((0xb8b4a8, 0xa9ada8, 0x9a3a28, 0xc09a3a, 0x3f6a72, 0x5b6a4a)), .4, .5); L = mat(R.choice((0xe2d8bc, 0xd0a23a, 0xa83a28, 0x2f5a6a)), .7)
                    for a in range(R.randint(2, 4)):
                        if x + r * 2 > w / 2 - .03: break
                        m.cyl(r, h_, C, (x + r, Y + h_ / 2, .12), seg=8, b=0); m.lathe([(r * 1.03, h_ * .2), (r * 1.03, h_ * .82)], L, (x + r, Y, .12), seg=8); m.lathe([(r * 1.06, h_ - .012), (r * 1.06, h_ + .004), (r * .9, h_ + .004)], C, (x + r, Y, .12), seg=8)
                        if a % 2: m.cyl(r, h_, L, (x + r, Y + h_ / 2, -.10), seg=8, b=0)
                        x += r * 2 + R.uniform(.01, .04)
                    x += .04
def compressor(m, p, a=0.):
    C = mat(0x3f6a5a, .45, .3)
    with m.at(p, (0, a, 0)):
        m.lathe([(.001, -.75), (.16, -.73), (.26, -.66), (.29, -.56), (.29, .56), (.26, .66), (.16, .73), (.001, .75)], C, (0, .48, 0), seg=20, axis='x'); bx(m, .7, .04, .34, DARK, (0, .80, 0)); [bx(m, .06, .22, .4, DARK, (x, .11, 0)) for x in (-.5, .5)]
        bx(m, .28, .3, .24, mat(0x7a7d78, .4, .7), (-.18, .97, 0), b=.02); [m.cyl(.075, .24, mat(0x9a9d98, .4, .8), (-.18 + s * .07, 1.2, 0), (0, 0, -s * .3), seg=12) for s in (-1, 1)]; m.cyl(.12, .3, mat(0x4a5560, .4, .4), (.2, .95, 0), axis='x', seg=14); m.cyl(.2, .04, DARK, (-.18, .98, .19), axis='z', seg=18); m.cyl(.07, .04, DARK, (.2, .95, .19), axis='z', seg=12); bar(m, (-.18, 1.16, .19), (.2, 1.01, .19), .03, .02, RUBBER); bar(m, (-.18, .79, .19), (.2, .89, .19), .03, .02, RUBBER); m.tube([(-.1, 1.3, 0), (.1, 1.38, 0), (.45, 1.1, 0), (.45, .75, 0)], .014, COPPER, seg=6)
def fireboard(m, p, r=(0, 0, 0)):
    """The red shield with buckets, shovel, hook and extinguisher."""
    RR = pm(0xc4402c, 2.)
    with m.at(p, r):
        bx(m, 1.6, 1.2, .04, RR, (0, 1.55, 0)); sign(m, 'yangin', .8, .2, (0, 2.05, .03), box=.005, lip=0, back=False)
        for x in (-.55, .55): m.lathe([(.001, -.16), (.05, -.12), (.15, .13), (.155, .14), (.14, .13), (.001, .06)], RR, (x, 1.4, .18), seg=14); m.tube([(x - .15, 1.53, .18), (x, 1.72, .12), (x + .15, 1.53, .18)], .008, GALV, seg=5)
        m.tube([(-.2, .95, .06), (-.2, 1.9, .06)], .018, WOOD, seg=6); m.box(.2, .28, .012, IRON, (-.2, .92, .06), b=0); m.tube([(.2, .95, .06), (.2, 1.9, .06)], .018, WOOD, seg=6); m.tube([(.2, .98, .06), (.2, .85, .06), (.27, .82, .06), (.3, .9, .06)], .014, IRON, seg=5)
        m.lathe([(.001, 0), (.085, 0), (.09, .02), (.09, .42), (.06, .50), (.03, .52), (.03, .58), (.001, .58)], mat(0xa82a1a, .35, .2), (0, .75, .14), seg=14)
def aeroengine(m, p, a=0.):
    """Radial engine on a wheeled stand."""
    with m.at(p, (0, a, 0)):
        for s in (-1, 1): bar(m, (s * .5, .15, -.6), (s * .5, .15, .6), .08, .08, YEL); bar(m, (s * .5, .15, -.5), (s * .32, 1.1, 0), .06, .06, YEL); bar(m, (s * .5, .15, .5), (s * .32, 1.1, 0), .06, .06, YEL); [m.cyl(.09, .05, RUBBER, (s * .5, .09, z), axis='x', seg=12) for z in (-.55, .55)]
        for z in (-.6, .6): bar(m, (-.5, .15, z), (.5, .15, z), .08, .08, YEL)
        with m.at((0, 1.25, 0)):
            m.lathe([(.001, -.45), (.22, -.42), (.30, -.2), (.30, .12), (.18, .22), (.10, .34), (.05, .36), (.04, .62), (.001, .62)], mat(0x6f7678, .4, .7), seg=20, axis='z'); n = 9
            for i in range(n):
                with m.at(r=(0, 0, i * TAU / n)):
                    m.cyl(.085, .30, mat(0x54585a, .5, .7), (0, .42, 0), seg=10, b=0)
                    if not m.lod: [m.lathe([(.10, y - .008), (.105, y), (.10, y + .008), (.08, y)], mat(0x7a7e80, .4, .8), seg=8) for y in (.33, .40, .47)]
                    bx(m, .15, .09, .17, mat(0x7c8082, .4, .8), (0, .61, 0), b=.02); m.tube([(.03, .58, .08), (.03, .3, .17)], .010, GALV, seg=5); m.tube([(-.03, .58, .08), (-.03, .3, .17)], .010, GALV, seg=5); m.tube([(0, .58, -.09), (0, .45, -.25), (.12, .3, -.3)], .022, COPPER, seg=6, per=3)
def litter(m, R, n, area, c=(0x8a8272, 0x6f6656, 0x9b9484), s=(.05, .18)):
    """Rubble: small broken lumps on the floor of area (x0, z0, x1, z1)."""
    if m.lod: return
    for _ in range(n):
        k = R.uniform(*s); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=k / 2)
        for v in bm.verts: v.co *= R.uniform(.7, 1.15); v.co.y *= .6
        m.add(bm, mat(R.choice(c), .95), (R.uniform(area[0], area[2]), k * .2, R.uniform(area[1], area[3])), (R.random(), R.random() * 6, 0))
