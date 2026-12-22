"""The burnt airliner in three pieces: shared parts of air_nose, air_mid and air_tail."""
from airliner import *
GONE = mat(0x2a2624, .9, .1)
def skinmat(sec, a, b, strip, flip=False): return mat(0xffffff, 1, 1, 0, .9, 'skin:liner2', uv=one_strip(sec, a, b, strip, flip))
def one_strip(sec, a, b, k, flip):
    def uv(p, n, c): m = sec.mid(p[2]); h = (sec.top(p[2]) - m) if p[1] > m else (m - sec.bot(p[2])); u = clamp((a - p[2]) / (a - b)); return SK.strip_uv(k, 1 - u if flip else u, math.atan2((p[1] - m) / max(h, 1e-3), abs(p[0]) / max(1e-3, sec.w(p[2]))) / math.pi + .5)
    return uv
def tear(seed, amp=1.):
    """Ragged edge: long tongues, short teeth."""
    def f(a): c, s = math.cos(a), math.sin(a); return amp * (.75 * n1(c * 1.7 + seed, s * 1.7, seed) + .45 * n1(c * 4.3, s * 4.3 + seed, seed) + .42 * n1(c * 14 + seed, s * 14, seed * 2.))
    return f
def curl(seed, amp=.30):
    return lambda a, z: max(-.02, amp * .12 + amp * n1(math.cos(a) * 3.1 + seed, math.sin(a) * 3.1, z * .3 + seed) + .10 * n1(math.cos(a) * 11, math.sin(a) * 11 + seed, z))
def ragged(sec, z, y, side, w, h, seed, n=16):
    """Burn-through hole with an irregular outline."""
    R = rng(seed); return Cut(sec.fr(z, y, side), [(math.cos(i / n * TAU) * w / 2 * R.uniform(.62, 1.1), math.sin(i / n * TAU) * h / 2 * R.uniform(.62, 1.1)) for i in range(n)], .06, GONE, None, .6)
PITCH = .565 # window pitch: frames stand halfway between two windows
def bay0(z0, wz): return wz + PITCH * (math.ceil((z0 - wz) / PITCH - .5) + .5)
_soot = []
def ringmat(sk, sec):
    """Window rings as sooty as the skin picture around them."""
    if not _soot:
        from PIL import Image
        _soot.append(np.asarray(Image.open(os.path.join(SK.ROOT, 'assets', 'tex', 'liner2_d.webp')).convert('L')) / 255.)
    I = _soot[0]
    def f(z, y, side):
        L = []
        for a in dirs(10): p = sec.at(z + math.cos(a) * .27, y + math.sin(a) * .33, side); u, v = sk['uv'](p, None, p); L.append(I[int(clamp(1 - v) * 2047), int(clamp(u) * 2047)])
        k = round(clamp((sorted(L)[4] - .15) / .28) * 8) / 8; g = lerp(.03, .42, k); return mat(int(g * 255) * 0x10000 + int(g * 250) * 256 + int(g * 240), lerp(.95, .55, k), lerp(0, .7, k), 0, .8)
    return f
def wincuts(sec, Z, y, glass=(), k=1., rim=None):
    return [Cut(sec.fr(z, y, s), [(x * k, yy * k) for x, yy in rr(.25, .36, .11, 3)], .07, rim(z, y, s) if rim else ALU, GLAZ if (i * 7 + (s > 0) * 3) % 10 in glass else None, .2) for s in (1, -1) for i, z in enumerate(Z)]
def structure(m, sec, z0, z1, ends, step=PITCH, seed=1, skip=lambda z, a: False, nstr=30, off=.02, hoops=None, doors=(), n=34, win=None):
    """Frames, stringers that stick out of the torn ends, broken hoops at the edge. ends = (first torn, last torn)."""
    R = rng(seed); f0 = bay0(z0, win[0]) if win else z0; N = int((z1 - f0) / step)
    for i in range(N + 1 if not m.lod else 0):
        z = f0 + i * step
        if hoops and not hoops(z): continue
        e = min(z - z0 if ends[0] else 9, z1 - z if ends[1] else 9)
        if e < .4:
            for q in range(3): a = R.uniform(-1.2, 4); rib(m, sec, z, a, a + R.uniform(.5, 1.3), off + .01, n=n)
        else: rib(m, sec, z, off=off, n=n)
    for i in range(0 if m.lod else nstr):
        a = -.55 + (math.pi + 1.1) * i / (nstr - 1); l0 = R.uniform(-.35, .95) if ends[0] else -.05; l1 = R.uniform(-.35, .95) if ends[1] else -.05; d = R.uniform(-.25, .5)
        if win and abs(math.cos(a)) > .5: # no stringer behind the windows: they pass above and below
            s = math.copysign(1, math.cos(a)); y = sec.p((z0 + z1) / 2, a).y; d2 = y - win[1]
            if abs(d2) < .27: a = sec.ang((z0 + z1) / 2, win[1] + math.copysign(.28, d2), s)
        def droop(z): q = max(0, (z0 - z) if ends[0] else 0, (z - z1) if ends[1] else 0); return Vector((0, -q * q * d, 0))
        S = [z0 - l0, z1 + l1]
        for a0, a1, za, zb in doors:
            if a0 < a < a1: S = [S[0], za, zb, S[1]]
        for q in range(0, len(S), 2): stringer(m, sec, a, S[q], S[q + 1], off, droop=droop, step=1.5)
def petals(m, sec, z, d, sk, seed, n=9, a0=-.7, a1=math.pi + .7):
    """Torn strips of skin bent away from the edge at z; d = +1 / -1 direction out of the section."""
    if m.lod: return
    R = rng(seed)
    for i in range(n):
        a = lerp(a0, a1, (i + R.uniform(.1, .9)) / n); w = R.uniform(.05, .15); l = R.uniform(.3, .8); c = R.choice((1, 1, -1)) * R.uniform(.3, 1.2); P = []; e = [R.uniform(-.12, .16) for _ in range(5)]; sh = R.uniform(-.12, .12)
        for j in range(6):
            t = j / 5; row = []
            for q in range(5):
                u = q / 2 - 1; tt = t * (1 + e[q] * 1.6); th = c * tt; aa = a + u * w * (1 - .35 * t) + sh * t; N = sec.n(z, aa); k = max(abs(c), .2)
                row.append(sec.p(z - d * .4, aa) + Vector((0, 0, d * (math.sin(min(abs(th), 1.5)) / k * l + .4 * tt))) + N * (math.copysign(1 - math.cos(th), c) / k * l + .03 * n1(u * 3, t * 4, seed + i)))
            P.append(row)
        f = d < 0; m.grid(P, sk, sub=0, flip=f); m.grid([[p - sec.n(z, a) * .014 for p in r] for r in P], GONE, sub=0, flip=not f)
def lining(m, sec, z0, z1, yf, seed, cover=.5, ins=.35, step=PITCH, win=None):
    """What is left on the walls between frames: quilted insulation, sidewall panels."""
    R = rng(seed); wy = win[1] if win else yf + .92; y1 = wy + .62; z0 = bay0(z0, win[0]) if win else z0
    for i in range(int((z1 - z0) / step)):
        z = z0 + i * step
        for s in (1, -1):
            A = lambda y: sec.ang(z, y, s); q = R.random()
            if q < cover and not m.lod: a, b = sorted((A(yf + .05), A(wy - .29))); patch(m, sec, z + .01, z + step - .01, a, b, .15, CREAM, 1, 4, thick=.012); a, b = sorted((A(wy + .29), A(y1))); patch(m, sec, z + .01, z + step - .01, a, b, .15, CREAM, 1, 3, thick=.012)
            elif q < cover + ins:
                a, b = sorted((A(yf + R.uniform(-.7, .1)), A(min(yf + .6, wy - .3)))); patch(m, sec, z + .06, z + step - .06, a, b, .05, INSUL if R.random() < .7 else INSUL2, 4, 5, .07, seed)
            if R.random() < .75: # crown blankets, some hanging
                a, b = sorted((A(yf + 2.1), math.pi / 2 - s * R.uniform(.0, .3))); patch(m, sec, z + .05, z + step - .05, a, b, .05, INSUL2 if R.random() < .3 else INSUL, 4, 6, .08, seed + 3, sag=R.choice((0, 0, 0, .5, .9)))
def bins(m, sec, z0, z1, yf, side, drop=0., c=CREAM):
    n = max(1, round((z1 - z0) / 1.1)); R = []; dr = lambda z: drop * clamp((z1 - z) / (z1 - z0)) ** 2 if drop >= 0 else -drop * clamp((z - z0) / (z1 - z0)) ** 2
    for z in rows2(z0, z1, (z1 - z0) / 4): w = abs(sec.shrink(.16).at(z, yf + 1.62).x); v = abs(sec.shrink(.16).at(z, yf + 2.16).x); d = dr(z); R.append([(side * x, y - d, z) for x, y in ((w, yf + 1.62), (w - .62, yf + 1.66), (w - .72, yf + 1.78), (w - .66, yf + 2.05), (w - .5, yf + 2.18), (v, yf + 2.18))])
    solid(m, R, c)
    if not m.lod:
        for i in range(n + 1): z = lerp(z0, z1, i / n); w = abs(sec.shrink(.16).at(z, yf + 1.62).x); m.box(.03, .34, .02, GAP, (side * (w - .70), yf + 1.90 - dr(z), z), (0, 0, side * .17), b=0); m.box(.02, .03, .12, DULL, (side * (w - .735), yf + 1.80 - dr(z), min(z + .5, z1 - .1)), b=0) if i < n else None
def floorbeams(m, sec, yf, z0, z1, step=.56, seed=2, gap=None):
    R = rng(seed)
    for z in np.arange(z0, z1, step * (2 if m.lod else 1)):
        w = abs(sec.shrink(.05).at(z, yf - .23).x)
        if gap is None: m.box(w * 2, .16, .05, PRIMER, (0, yf - .14, z), b=0); 
        else:
            for s in (1, -1): l = w - gap(z, s) + R.uniform(-.1, .12); m.box(l, .16, .05, PRIMER, (s * (w - l / 2), yf - .14 - R.uniform(0, .05), z), (0, 0, -s * R.uniform(0, .12)), b=0)
    if gap is None and not m.lod:
        for x in (-1.6, -.9, .9, 1.6): # seat rails, only where the floor is wide enough
            Z = [z for z in rows2(z0, z1, .3) if abs(sec.at(z, yf - .05).x) > abs(x) + .12]; m.box(.06, .05, Z[-1] - Z[0], DULL, (x, yf + .012, (Z[0] + Z[-1]) / 2), b=0)
def dangle(m, sec, z, d, seed, n=12, y0=.2, l=(.6, 2.2)):
    """Cables and hoses hanging out of a torn end."""
    R = rng(seed)
    for i in range(n if not m.lod else 3):
        a = R.uniform(y0, math.pi - y0); s = sec.shrink(R.uniform(.12, .5)); p = s.p(z - d * R.uniform(.2, 1.3), a); L = min(R.uniform(*l), p.y - .1); o = d * R.uniform(.0, .5); x = R.uniform(-.3, .3); r = R.choice((.006, .008, .010, .014, .022)); c = R.choice([BLACK, BLACK, WIRES[3], WIRES[1], DULL, WIRES[0]])
        for q in range(1 if r > .012 else 3): e = Vector((R.uniform(-.07, .07), 0, R.uniform(-.07, .07))); L2 = L * R.uniform(.7, 1.05); m.tube([s.p(z - d * 2.4, a), p + Vector((0, -.03, 0)), p + Vector((x * .3, -L2 * .22, o * .6)) + e, p + Vector((x * .8, -L2 * .62, o)) + e * 2, p + Vector((x * 1.1, -L2, o * 1.1)) + e * 3], r, c, seg=5, per=3)
def debris(m, pts, seed, sk=ALU):
    """Bent sheet scraps lying at the torn end."""
    R = rng(seed)
    for x, y, z, s in pts:
        k = R.uniform(-.5, .5); m.grid([[(x + (u - .5) * s * 1.3, y + abs(u - .5) * k * s + .06 * n1(u * 5, v * 5, x), z + (v - .5) * s) for u in (0, .35, .7, 1)] for v in (0, .5, 1)], sk, sub=1, thick=.015)
def sooty(ends, reach=5., cy=2.5):
    """Smoke on everything near the torn ends, dust on what faces up."""
    def f(P, N, k):
        d = np.min([np.abs(P[:, 2] - e) for e in ends], 0) if ends else np.full(len(P), 99.); mot = 1 + .30 * noise3(P, 1.3, 21) + .16 * noise3(P, 5.5, 13) if not k.startswith('skin') else 1; q = noise3(P, .8, 4) * .5 + noise3(P, 2.6, 9) * .3; t = np.clip(d / reach + q * .9 + .10, 0, 1); t = t * t * (3 - 2 * t); o = (.48 + .52 * t) if not k.startswith('skin') else .62 + .38 * t; o = (o * mot)[:, None] * np.ones((1, 3)); up = np.clip(N[:, 1] - .3, 0, 1)[:, None] * np.clip(.7 + q, 0, 1)[:, None] * (0 if k.startswith('skin') else .35); return o * (1 - up) + np.array([1.05, .9, .72]) * up * 1.2
    return f
def onwall(sec, off=.0):
    """warp() function: whatever reaches into the cabin is pushed back to the wall, so wing roots meet the hull without showing inside."""
    def f(p):
        if not sec.bot(p.z) < p.y < sec.top(p.z): return p
        w = abs(sec.at(p.z, p.y).x) + off; return p if abs(p.x) >= w else Vector((math.copysign(w, p.x), p.y, p.z))
    return f
