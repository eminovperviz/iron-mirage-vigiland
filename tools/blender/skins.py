"""Painted sheets for the boneyard aircraft: python skins.py [liner liner2 mil light] -> assets/tex/<name>_{d,n,arm}.webp (needs numpy, pillow).

Sheet layout, 2048 x 2048: strip A and strip B (768 rows each) hold one flank of the fuselage, front and rear half, belly at the bottom of the
strip and crown at the top; both flanks share them, lettering is real geometry. The last 512 rows hold the wing (left 3/4, root to tip, leading edge
at the top) and the fin (right 1/4, root to tip from left to right)."""
import math, os, sys
S = 2048
ROWS = dict(A=(0, 768), B=(768, 1536), C=(1536, 2048)); PAD = 5; WING_U = .75
QB, VB = .22, .09  # the lowest 22 % of the girth (belly) gets 9 % of the rows
def qmap(q): return q / QB * VB if q < QB else VB + (q - QB) / (1 - QB) * (1 - VB)
def strip_uv(k, u, q):
    a, b = ROWS[k]; a += PAD; b -= PAD; return (PAD + u * (S - 2 * PAD)) / S, 1 - (b - qmap(max(0, min(1, q))) * (b - a)) / S
def wing_uv(area, s, x):
    a, b = ROWS['C']; a += PAD; b -= PAD; u0, u1 = (0, WING_U) if area == 'wing' else (WING_U, 1); p = PAD / S; return u0 + p + s * (u1 - u0 - 2 * p), 1 - (a + x * (b - a)) / S

# ================================================ painting ====================================================================
if __name__ == '__main__':
    import numpy as np
    from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def hexc(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255.
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Sheet:
    """Colour, roughness, metal, height and cavity for one rectangle of the sheet, painted in metres. fx(X), fy(q) give pixels."""
    def __init__(s, w, h, L, G, seed, qm=True):
        s.w, s.h, s.L, s.G = w, h, L, G; s.R = np.random.default_rng(seed); s.c = np.zeros((h, w, 3)); s.r = np.full((h, w), .5); s.m = np.zeros((h, w)); s.z = np.zeros((h, w)); s.ao = np.ones((h, w))
        s.fx = lambda x: x / L * w; s.fy = (lambda q: h - qmap(q) * h) if qm else (lambda q: q * h)
        v = 1 - (np.arange(h) + .5) / h; s.q = (np.where(v < VB, v / VB * QB, QB + (v - VB) / (1 - VB) * (1 - QB)) if qm else 1 - v)[:, None].repeat(w, 1); s.x = ((np.arange(w) + .5) / w * L)[None].repeat(h, 0); s.py = h * (1 - VB) / (1 - QB) / G if qm else h / G; s.px = w / L
    def noise(s, cell, o=4, ay=1.):
        """Fractal noise around 0.5; cell in metres, ay stretches vertically."""
        a = np.zeros((s.h, s.w)); t = 0
        for i in range(o):
            c = cell / 2 ** i; nx, ny = max(2, min(s.w, int(s.L / c) + 2)), max(2, min(s.h, int(s.G / c / ay) + 2)); g = s.R.random((ny, nx)).astype('f'); a += np.asarray(Image.fromarray(g).resize((s.w, s.h), Image.BICUBIC)) / 2 ** i; t += 1 / 2 ** i
        return a / t
    def mask(s, f, k=2):
        im = Image.new('L', (s.w * k, s.h * k), 0); f(ImageDraw.Draw(im), k); return np.asarray(im.resize((s.w, s.h), Image.BOX)) / 255.
    def mix(s, M, c=None, r=None, m=None, z=None):
        if c is not None: s.c += (np.asarray(c) - s.c) * M[..., None]
        if r is not None: s.r += (r - s.r) * M
        if m is not None: s.m += (m - s.m) * M
        if z is not None: s.z += z * M
    def drip(s, src, dec):
        """Smear a source mask downwards (decay length in metres; may be an array per column)."""
        k = np.exp(-1 / (np.asarray(dec) * s.py)); o = np.zeros_like(src); a = np.zeros(s.w)
        for i in range(s.h): a = np.maximum(a * k, src[i]); o[i] = a
        return o
    def panels(s, xs, qs, tint=.03, rv=.09, stag=True):
        """Sheet-metal panels between frame lines xs and lap joints qs; returns the joint mask."""
        lines = []
        for j, (a, b) in enumerate(zip(qs, qs[1:])):
            X = [0] + [x + (s.R.choice((-.52, .52)) if stag and s.R.random() < .15 else 0) for x in xs if s.R.random() < .74] + [s.L]; ya, yb = sorted((int(round(s.fy(a))), int(round(s.fy(b)))))
            for x0, x1 in zip(X, X[1:]): i0, i1 = int(s.fx(x0)), int(s.fx(x1)); d = s.R.normal(0, tint); s.c[ya:yb, i0:i1] *= 1 + d; s.c[ya:yb, i0:i1, 2] *= 1 + s.R.normal(0, tint * .4); s.r[ya:yb, i0:i1] += s.R.normal(0, rv) * .6; lines.append((x1, a, b))
        def f(d, k):
            for x, a, b in lines: d.line([(s.fx(x) * k, s.fy(a) * k), (s.fx(x) * k, s.fy(b) * k)], fill=255, width=int(1.5 * k))
            for q in qs[1:-1]: d.line([(0, s.fy(q) * k), (s.w * k, s.fy(q) * k)], fill=255, width=int(1.5 * k))
        J = s.mask(f); s.lines, s.qs = lines, qs; return J
    def rivets(s, frame=.52, pitch=.055, strg=.036, faint=.45, r=1.15):
        def dots(d, k, P):
            for x, y in P: d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=255)
        A, B = [], []; o = .035
        for x, a, b in s.lines:
            y0, y1 = sorted((s.fy(a), s.fy(b))); A += [(s.fx(x + e), y) for e in (-o, o) for y in np.arange(y0 + 3, y1 - 2, pitch * s.py)]
        for q in s.qs[1:-1]: A += [(x, s.fy(q) + e) for e in (-o * s.py, o * s.py) for x in np.arange(2, s.w, pitch * s.px)]
        for x in np.arange(frame, s.L, frame): B += [(s.fx(x), y) for y in np.arange(4, s.h, pitch * 1.5 * s.py)]
        for q in np.arange(.02, 1, strg): B += [(x, s.fy(q)) for x in np.arange(3, s.w, pitch * 1.5 * s.px)]
        a, b = s.mask(lambda d, k: dots(d, k, A)), s.mask(lambda d, k: dots(d, k, B)); s.z += a * .9 + b * .6 * faint; s.mix(a * .22 + b * .16 * faint, (.10, .09, .08)); return a
    def cans(s, frame=.52, strg=.036, amp=1.):
        """Skin quilting between frames and stringers: what makes flat metal reflections wobble."""
        i, j = (s.x / frame).astype(int), (s.q / strg).astype(int); T = s.R.normal(.6, .5, (int(1 / strg) + 3, int(s.L / frame) + 3)); s.z += T[j, i] * np.sin(np.pi * s.x / frame) ** 2 * np.sin(np.pi * s.q / strg) ** 2 * amp
    def groove(s, J, dark=.62, z=-2.2): s.z += J * z; s.mix(J * dark, (.06, .055, .05), r=.85); s.ao *= 1 - J * .45
    def boxes(s, B, wd=1.5):
        """Doors and hatches: (x, q, width m, height m, corner radius m)."""
        def f(d, k):
            for x, q, w, h, r in B: cx, cy = s.fx(x), s.fy(q); d.rounded_rectangle([(cx - w / 2 * s.px) * k, (cy - h / 2 * s.py) * k, (cx + w / 2 * s.px) * k, (cy + h / 2 * s.py) * k], r * s.px * k, outline=255, width=int(wd * k))
        return s.mask(f)
    def weather(s, J, chips=.5, streak=.5, bare=(.66, .66, .65), primer=(.47, .47, .455), oil=(.17, .12, .08), topchips=.0, prim=1.):
        n = s.noise(.5, 6) * .55 + s.noise(.09, 3) * .45; e = np.asarray(Image.fromarray((J * 255).astype('u1')).resize((s.w // 6, s.h // 6), Image.BOX).resize((s.w, s.h), Image.BICUBIC)) / 255.; big = s.noise(3.5, 3)
        t = .745 - .16 * chips - e * .34 * chips - (big - .5) * .34 - topchips * st(.80, 1, s.q) * .07; a, b = st(t - .012, t + .004, n), st(t + .010, t + .022, n); s.mix(a * prim, primer, r=.75, m=.05, z=-.25); s.mix(b if prim else a, np.asarray(bare) * (.9 + .2 * s.noise(.25, 3))[..., None], r=.42, m=.85, z=-.25); s.chip = a
        # streaks below joints, rivets and chips
        w = np.clip(s.R.random(s.w) ** 26 * 1.6, 0, 1); w = np.convolve(w, [.15, .4, .7, .9, .7, .4, .15], 'same').clip(0, 1); w2 = np.convolve((s.R.random(s.w) ** 60) * 2, np.hanning(9), 'same').clip(0, 1)
        D = s.drip(J * w[None] * st(.42, .6, s.noise(1.1, 3)), .25 + s.R.random(s.w) * .9) + s.drip(J * w2[None] * st(.45, .62, s.noise(1.9, 3)), .6 + s.R.random(s.w) * 1.6) * .9; D *= .55 + .7 * s.noise(.2, 3, 8); s.mix(np.clip(D * streak, 0, .8), oil, r=.8)
    def dust(s, a=.35, c=(.62, .50, .37), low=(.05, .42)):
        n = s.noise(1.6, 5); s.mix(np.clip((1 - st(*low, s.q)) * a * (.4 + 1.2 * n), 0, .9), c, r=.92, m=0); s.mix(st(.90, 1, s.q) * a * .5 * n, c, r=.92)
    def soot(s, at, n=1.):
        """Fire damage: at(x, q) -> 0..1 where it burnt. Soot, blistered paint, rust and heat-greyed metal."""
        k = np.clip(at(s.x, s.q) * 1.15 + (s.noise(1.6, 5) - .5) * 1.5 * np.clip(at(s.x, s.q) * 3, 0, 1), 0, 1); b = s.noise(.16, 4); s.mix(st(.35, .7, k) * st(.42, .52, b), (.36, .33, .30), r=.75, m=.35, z=-.3); s.mix(st(.55, .9, k) * st(.52, .6, s.noise(.4, 4)), (.34, .19, .11), r=.92, m=.2)
        s.mix(np.clip(st(.12, .85, k) * (.62 + .5 * s.noise(.5, 4)), 0, .95) * n, (.050, .045, .042), r=.93, m=.02); s.z *= 1 - .45 * st(.4, .8, k); s.z += st(.4, .8, k) * (st(.60, .66, s.noise(.22, 4)) * .5 + (s.noise(.5, 2) - .5) * .8) # a few blisters, otherwise a flat film
def sheet_out(name, parts, strength=.9):
    C = np.zeros((S, S, 3)); R = np.full((S, S), .6); M = np.zeros((S, S)); N = np.zeros((S, S, 3)); N[..., 2] = 1; A = np.ones((S, S))
    for s, (x0, y0) in parts: # painted rectangles sit inside their cell; the margin repeats the border pixels
        z = np.pad(s.z, 1, mode='edge'); gx = (z[1:-1, 2:] - z[1:-1, :-2]) * .5; gy = (z[2:, 1:-1] - z[:-2, 1:-1]) * .5; n = np.stack([-gx * strength, gy * strength, np.ones_like(gx)], 2); n /= np.linalg.norm(n, axis=2)[..., None]; cell = (slice(y0 - PAD, y0 + s.h + PAD), slice(x0 - PAD, x0 + s.w + PAD))
        for T, v in ((C, s.c), (R, s.r), (M, s.m), (N, n), (A, s.ao)): T[cell] = np.pad(v, ((PAD, PAD), (PAD, PAD)) + ((0, 0),) * (v.ndim - 2), mode='edge')
    d = os.path.join(ROOT, 'assets', 'tex'); os.makedirs(d, exist_ok=True); b = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1')
    for suf, a, q in (('d', b(C), 86), ('n', b(N * .5 + .5), 88), ('arm', b(np.stack([A, R.clip(.06, 1), M], 2)), 80)): f = os.path.join(d, f'{name}_{suf}.webp'); Image.fromarray(a).save(f, quality=q, method=5); print(f, os.path.getsize(f) // 1024, 'KB')
W2 = S - 2 * PAD
def strip(L, G, seed): return Sheet(W2, 768 - 2 * PAD, L, G, seed)
QS = [0, .10, .22, .315, .41, .505, .625, .73, .845, .945, 1]
def frames(s, step=2.35): return list(np.cumsum(s.R.uniform(step * .75, step * 1.25, 40)))[:max(1, int(s.L / step))]
def cheat(s, top=(.80, .775, .72), belly=(.60, .60, .585), c1=0x8f3a22, c2=0xc98a35, bleach=.35):
    """White crown, two-tone line through the windows, bare grey belly. The colours have gone chalky."""
    s.c[:] = belly; s.r[:] = .46; s.m[:] = .55; e = .0018; fade = s.noise(2.2, 5); W = st(.475 - e, .475 + e, s.q); s.mix(W, top, r=.52, m=.02)
    for a, b, c in ((.512, .612, c1), (.488, .502, c2), (.462, .478, c1)): k = st(a - e, a + e, s.q) * (1 - st(b - e, b + e, s.q)); s.mix(k, hexc(c) * (1 - bleach) + np.array([.72, .62, .54]) * bleach, r=.58, m=.02)
    s.mix(W * np.clip((fade - .45) * 1.3, 0, .35), (.88, .85, .79), r=.72); s.mix(W * st(.52, .7, s.noise(.9, 5)) * .18, (.60, .55, .47), r=.7)
def liner_strips(seed, L, G, doorsA, doorsB, burn=None, **k):
    o = []
    for i, dd in enumerate((doorsA, doorsB)):
        s = strip(L, G, seed + i); cheat(s, **k); J = s.panels(frames(s), QS); D = s.boxes(dd)
        if i == 0: J *= s.x > 1.15; D *= s.x > 1.15; J = np.maximum(J, s.mask(lambda d, q: d.line([(s.fx(1.15) * q, 0), (s.fx(1.15) * q, s.h * q)], fill=255, width=3)))
        s.cans(amp=1.5); s.rivets(); s.weather(np.maximum(J, D), chips=.45 if not burn else .7, streak=.42, topchips=.5); s.groove(np.maximum(J, D)); s.dust(.42)
        if i == 0: # radome: one plain moulding with scuffs, no panels
            o_ = s.x < 1.14; f = s.noise(.4, 5); s.c[o_] = (np.array([.60, .585, .55]) * (.94 + .12 * f[..., None]))[o_]; s.r[o_] = .62; s.m[o_] = 0; s.z[o_] = 0
        if burn: s.soot(burn[i])
        o.append(s)
    return o
def wing_sheet(seed, base, span=16.5, le=True, rough=.5, metal=.45, chips=.45, w=None, burn=None, step=None, noise=(.05, .05, .05), slats=True, primer=(.47, .47, .455), pre=None):
    s = Sheet(int(S * WING_U) - 2 * PAD, 512 - 2 * PAD, span, 4.4, seed, False); s.c[:] = base; s.r[:] = rough; s.m[:] = metal; pre and pre(s); q = [0, .075, .20, .46, .705, .86, 1]; J = s.panels(frames(s, 2.6), q, .022); s.cans(.55, .06, 1.2); s.rivets(.55, .05, .06, .5)
    if slats: s.mix(st(.922, .932, s.q), (.70, .70, .69), r=.34, m=.92)
    s.weather(J, chips, .16, primer=primer); s.groove(J, .5); B = s.boxes([(x, y, .34, .24, .10) for x in np.arange(1.6, span - 1, 2.1) for y in (.39,)]); s.groove(B, .5)
    if slats: # walkway edge
        k = s.mask(lambda d, k: d.line([(0, s.fy(.60) * k), (s.w * .6 * k, s.fy(.60) * k)], fill=255, width=5)); s.mix(k * .7 * (s.noise(.2, 3) > .4), (.10, .09, .09))
    s.mix(st(.52, .70, s.noise(1.1, 5)) * .30, (.80, .78, .73), r=.72, m=.05); s.mix(st(.55, .74, s.noise(.45, 6)) * .17, (.27, .24, .21), r=.8) # chalked paint, grime
    n = s.noise(1.9, 5); s.mix(np.clip((n - .48) * 1.4, 0, .34), (.60, .51, .40), r=.92, m=.05)
    if burn: s.soot(burn)
    return s
def fin_sheet(seed, base, paint, span=5.9, burn=None, edge=True, **k):
    s = Sheet(S - int(S * WING_U) - 2 * PAD, 512 - 2 * PAD, span, 4.2, seed, False); s.c[:] = base; s.r[:] = .52; s.m[:] = .05; paint(s); J = s.panels(frames(s, 1.3), [0, .07, .22, .40, .56, .70, 1], .02); s.cans(.45, .06, 1.); s.rivets(.45, .05, .07, .5); s.mix(st(.935, .945, s.q) * edge, (.70, .70, .69), r=.36, m=.9); s.weather(J, .42, .4, **k); s.groove(J); s.mix(np.clip((s.noise(1.2, 5) - .5) * 1.3, 0, .35), (.62, .52, .42), r=.9)
    if burn: s.soot(burn)
    return s
def emblem(le0, le1, c0, c1, span, a, b, sun=(3.35, -15.05, 1.12)):
    """Fin livery: colour sweeping up from the root, a sun sinking into its mirage."""
    def f(s):
        ch = c0 + (c1 - c0) * s.x / span; z = le0 + (le1 - le0) * s.x / span - (1 - s.q) * ch; e = .02; g = s.x - (z - le1) * .22; k = st(1.0 - e, 1.0 + e, g); s.mix(k, a, r=.56); s.mix(st(.72 - e, .72 + e, g) * (1 - st(.92 - e, .92 + e, g)), b, r=.56); D = 1 - st(sun[2] - e, sun[2] + e, np.hypot(s.x - sun[0], z - sun[1]))
        for i in range(4): y = sun[0] - .12 - i * .27; t = .04 + i * .014; D *= 1 - st(y - t - e, y - t + e, s.x) * (1 - st(y + t - e, y + t + e, s.x)) # gaps in the lower half
        s.mix(D, (.90, .80, .58), r=.55); s.mix(st(.45, .75, s.noise(1.5, 5)) * .28, (.78, .68, .60), r=.7)
    return f
def liner():
    a = [(5.8, .555, .92, 1.88, .15), (9.6, .335, 1.5, 1.15, .14), (3.1, .26, .7, .5, .08), (6.9, .43, .42, .3, .05), (13.4, .40, .5, .36, .05), (2.2, .43, .34, .28, .05), (16.4, .30, .6, .4, .05)]; b = [(9.6, .555, .86, 1.8, .15), (6.2, .335, 1.4, 1.1, .14), (12.2, .42, .5, .4, .05), (3.4, .30, .6, .4, .05), (14.6, .36, .45, .5, .08)]
    A, B = liner_strips(11, 18, 7.6, a, b); w = wing_sheet(21, (.63, .63, .615)); f = fin_sheet(31, (.80, .775, .72), emblem(-10.7, -16.55, 6.1, 2.35, 5.9, (.60, .30, .20), (.80, .60, .32)))
    sheet_out('liner', [(A, (PAD, PAD)), (B, (PAD, 768 + PAD)), (w, (PAD, 1536 + PAD)), (f, (int(S * WING_U) + PAD, 1536 + PAD))])
def liner2():
    """The burnt airliner. Strip A: nose section (torn end on the right), strip B: tail section and mid section (torn end on the left)."""
    def fa(x, q): return np.clip(st(9.5, 14.6, x) * .95 + st(.62, .86, q) * st(5.6, 9.5, x) * .62 + st(.57, .66, q) * (1 - st(.66, .95, q)) * (.5 - .5 * np.cos((x - 6.52) / .565 * 2 * np.pi)) * .30 * st(6, 9, x), 0, 1)
    def fb(x, q): return np.clip(1 - st(.6, 6.5, x) + st(12.6, 14.4, x) * .55 + st(.60, .80, q) * (1 - st(5, 11, x)) * .6, 0, 1)
    a = [(5.8, .555, .92, 1.88, .15), (9.6, .335, 1.5, 1.15, .14), (3.1, .26, .7, .5, .08), (6.9, .43, .42, .3, .05)]; b = [(6.0, .555, .86, 1.8, .15), (3.2, .335, 1.4, 1.1, .14), (9.2, .42, .5, .4, .05)]
    A, B = liner_strips(41, 15, 8.4, a, b, burn=(fa, fb), c1=0x1d5560, c2=0xcf9636, bleach=.25); w = wing_sheet(51, (.60, .60, .585), chips=.6, burn=lambda x, q: 1 - st(.5, 7, x)); f = fin_sheet(61, (.78, .755, .70), emblem(-10.7, -16.55, 6.1, 2.35, 5.9, (.17, .34, .37), (.80, .60, .32)), burn=lambda x, q: .55 * (1 - st(.2, 3.4, x)))
    sheet_out('liner2', [(A, (PAD, PAD)), (B, (PAD, 768 + PAD)), (w, (PAD, 1536 + PAD)), (f, (int(S * WING_U) + PAD, 1536 + PAD))])
def camo(s, base=(.435, .425, .325), c=((.40, .335, .235), (.285, .31, .215)), belly=None):
    s.c[:] = base; s.r[:] = .68; s.m[:] = .04
    for i, q in enumerate(c): s.mix(st(.52, .532, s.noise(4.2, 4)) * .92, q, r=.70)
    s.mix(st(.40, .75, s.noise(1.8, 5)) * .34, (.60, .56, .45), r=.80)
    if belly: s.mix(1 - st(.265, .275, s.q + (s.noise(3., 2) - .5) * .03), belly, r=.6)
def mil():
    """Faded three-tone bomber; the helicopter borrows strip A and the wing area."""
    o = []; W = dict(primer=(.47, .46, .27), bare=(.60, .60, .58))
    for i, dd in enumerate(([(4.6, .40, .8, 1.0, .1), (7.4, .50, .5, .4, .05), (9.7, .62, .45, .35, .05), (13.2, .42, .9, .5, .08), (16.4, .55, .5, .7, .08), (2.4, .45, .5, .4, .05)], [(2.2, .48, .8, .5, .08), (6.4, .58, .5, .4, .05), (9.8, .40, 1.0, .7, .1), (13.0, .56, .5, .5, .05), (16.6, .44, .5, .4, .05)])):
        s = strip(20, 6.3, 71 + i); camo(s, belly=(.50, .51, .49)); J = s.panels(frames(s, 1.9), QS, .04); D = s.boxes(dd); s.cans(amp=1.7); s.rivets(); s.weather(np.maximum(J, D), .60, .50, topchips=.6, **W); s.groove(np.maximum(J, D)); s.dust(.40)
        if i == 0: o_ = s.x < 1.25; f = s.noise(.4, 5); s.c[o_] = (np.array([.17, .17, .165]) * (.9 + .25 * f[..., None]))[o_]; s.r[o_] = .7; s.m[o_] = 0; s.z[o_] = 0
        o.append(s)
    w = wing_sheet(91, (.4, .4, .3), 20, metal=.05, rough=.7, chips=.62, slats=False, primer=W['primer'], pre=camo); f = fin_sheet(95, (.4, .4, .3), camo, 7.6, primer=W['primer'], edge=False)
    sheet_out('mil', [(o[0], (PAD, PAD)), (o[1], (PAD, 768 + PAD)), (w, (PAD, 1536 + PAD)), (f, (int(S * WING_U) + PAD, 1536 + PAD))])
if __name__ == '__main__':
    for n in sys.argv[1:] or ('liner', 'liner2', 'mil'): globals()[n]()
