"""python textures.py [name ...] - tiling surface textures into assets/tex/<name>_{d,n,arm}.webp (needs numpy, scipy, pillow).
d = colour, n = OpenGL normal, arm = occlusion / roughness / metal."""
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
N = 1024; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'tex'); Y, X = np.mgrid[0:N, 0:N] / N
G = lambda a, s: gf(a, s, mode='wrap')
def nz(seed, beta=2., lo=1, hi=N / 2, ax=1., ay=1.):
    """Tiling noise with a 1/f^beta spectrum between lo and hi cycles, 0..1, mean .5. ax/ay stretch it."""
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(N, 1 / N)[:, None] * ay; fx = np.fft.rfftfreq(N, 1 / N)[None] * ax; f = np.hypot(fx, fy); f[0, 0] = 1
    a = f ** (-beta / 2) * (f >= lo) * np.exp(-(f / hi) ** 2); a[0, 0] = 0; h = np.fft.irfft2(a * np.exp(2j * np.pi * r.random(f.shape)), (N, N)); return np.clip(h / h.std() * .17 + .5, 0, 1)
def cells(seed, n, jit=1.):
    """Tiling Voronoi: distance to 1st and 2nd point (in cell units) and a random id per cell."""
    r = np.random.default_rng(seed); g = int(n); p = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + .5 + (r.random((g * g, 2)) - .5) * jit) / g; ids = r.random(g * g); q = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); k = (q > -.3).all(1) & (q < 1.3).all(1); d, i = cKDTree(q[k]).query(np.stack([X.ravel(), Y.ravel()], 1), 2, workers=1)
    return d[:, 0].reshape(N, N) * g, d[:, 1].reshape(N, N) * g, np.tile(ids, 9)[k][i[:, 0]].reshape(N, N)
def warp(a, sx, sy): return map_coordinates(a, [(Y + sy) * N, (X + sx) * N], order=1, mode='grid-wrap')
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 and np.ndim(a) + np.ndim(b) > 0 and (np.ndim(a) in (1, 3) or np.ndim(b) in (1, 3)) else t)
C = lambda *c: np.array(c, float)
def cracks(seed, n, w, wob=.02):
    a, b, i = cells(seed, n); d = warp(b - a, (nz(seed + 1, 2.4, 2, 60) - .5) * wob, (nz(seed + 2, 2.4, 2, 60) - .5) * wob); return ss(0, w, d)
def save(name, col, h, rough, metal=0., k=6., ao=None):
    """h in 0..1 of roughly 2 cm, k = normal strength."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k * N / 256; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k * N / 256; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if ao is None: ao = np.clip(1 - (G(h, 12) - h) * 3.2 - (G(h, 3) - h) * 2.5, .25, 1)
    os.makedirs(OUT, exist_ok=True); u8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); col = col * (.55 + .45 * ao[..., None])
    u8(col).save(f'{OUT}/{name}_d.webp', quality=86, method=5); u8(n * .5 + .5).save(f'{OUT}/{name}_n.webp', quality=90, method=5); u8(np.stack([ao, np.broadcast_to(rough, h.shape), np.broadcast_to(metal, h.shape)], -1)).save(f'{OUT}/{name}_arm.webp', quality=84, method=5); print(name, col.mean((0, 1)).round(2))
def pores(seed, n, r0, dens): a, b, i = cells(seed, n); return ss(r0, r0 * .4, a) * (i < dens)
def streaks(seed): return nz(seed, 1.5, 1.6, 260, .05, 1.) # runs down the wall

def concrete():
    a, b, c = nz(1, 2.2), nz(2, 1.2, 20), nz(3, .4, 120); po = pores(4, 92, .32, .12) + pores(5, 200, .34, .10); cr = cracks(6, 3, .007, .10); cr = np.maximum(cr, ss(.38, .50, nz(7, 2.4, 1, 8))); sp = ss(.76, .84, nz(8, 2.0, 5)); agg_a, agg_b, ag = cells(9, 70)
    h = .6 + (a - .5) * .25 + (b - .5) * .12 + (c - .5) * .07 - np.clip(po, 0, 1) * .10 - (1 - cr) * .25 - sp * (.12 - ss(.5, .1, agg_a) * .06)
    col = mix(C(.60, .575, .53), C(.76, .735, .685), a) + ((b - .5) * .13 + (c - .5) * .09)[..., None]; col = mix(col, C(.42, .36, .29), ss(.55, .85, streaks(10)) * .35); col = mix(col, mix(C(.54, .51, .46), C(.68, .64, .58), ag), sp * .6); col = mix(col, C(.34, .30, .26), (1 - cr) * .8); col *= (1 - np.clip(po, 0, 1) * .10)[..., None]
    save('concrete', col, h, .86 + (b - .5) * .15, k=5)
def plaster():
    a, b, c = nz(11, 2.1), nz(12, 1.4, 14), nz(13, .5, 90); tr = nz(14, 1.7, 6, 200, 1, 3); peel = ss(.90, .925, nz(15, 2.1, 2, 160)); ed = np.clip(G(peel, 3) - peel, 0, 1) * 2; cr = cracks(16, 4, .005, .08); cr = np.maximum(cr, ss(.34, .46, nz(17, 2.4, 1, 8)))
    h = .62 + (a - .5) * .12 + (tr - .5) * .16 + (c - .5) * .06 - peel * .14 - (1 - cr) * .18; col = mix(C(.80, .755, .66), C(.90, .86, .77), a) + ((tr - .5) * .06 + (c - .5) * .04)[..., None]
    col = mix(col, C(.55, .42, .29), ss(.52, .85, streaks(18)) * .28); col = mix(col, C(.62, .53, .41), ss(.56, .80, nz(19, 2.2, 1, 40)) * .22); col = mix(col, mix(C(.52, .47, .40), C(.66, .60, .52), b), peel); col = mix(col, C(.36, .28, .2), np.clip(ed, 0, 1) * .5); col = mix(col, C(.42, .36, .29), (1 - cr) * .75); save('plaster', col, h, .88 + (b - .5) * .1, k=4)
def corrugated():
    w = .5 + .5 * np.cos(X * 2 * np.pi * 14); w = w ** .85; r = nz(21, 1.9, 2); s = streaks(22); rust = ss(.50, .74, r * .55 + s * .5 + .02 * w); seam = np.minimum(np.abs(X - .5), .5 - np.abs(X - .5)); lap = ss(.004, .0, np.abs(Y - .5)) ; sx = np.abs((X * 14 / 2) % 1 - .5) / 7; sy = np.minimum(np.abs(Y - .06), np.abs(Y - .56)); scr = ss(.0075, .0055, np.hypot(sx, sy)); fine = nz(23, .8, 60)
    h = w * .8 + (r - .5) * .05 + (fine - .5) * .03 * (1 + rust) - lap * .2 + scr * .25; base = mix(C(.60, .62, .62), C(.76, .77, .765), nz(24, 1.2, 1, 200, .2, 1)); col = base + (fine - .5)[..., None] * .06; col = mix(col, mix(C(.30, .145, .07), C(.58, .32, .16), nz(25, 1.4, 8)), rust * .92); col = mix(col, C(.22, .13, .08), np.clip(ss(.03, 0, sy) * ss(.004, 0, sx) * (Y % .5 > .06) * .8, 0, 1)); col = mix(col, C(.35, .30, .27), lap * .6)
    save('corrugated', col, h, .42 + rust * .46 + (fine - .5) * .12, .85 * (1 - rust), k=9, ao=np.clip(.5 + w * .5 - lap * .3, 0, 1))
def rustmetal():
    a, b, c, d = nz(31, 2.0), nz(32, 1.5, 10), nz(33, .7, 70), nz(34, 2.2, 3); pit = pores(35, 60, .42, .35); fl = ss(.56, .60, d); h = .55 + (a - .5) * .15 + (b - .5) * .18 + (c - .5) * .16 - pit * .18 + fl * .10; col = mix(C(.23, .115, .065), C(.60, .33, .17), np.clip(a * .5 + b * .7 - .1, 0, 1)); col = mix(col, C(.74, .47, .25), ss(.62, .82, b) * .5); col = mix(col, C(.17, .12, .10), pit * .7); col = mix(col, C(.40, .37, .35), fl * .35) + (c - .5)[..., None] * .12
    save('rustmetal', col, h, .84 + (b - .5) * .2, .22 * (1 - ss(.4, .7, b)), k=5)
def paintmetal():
    a, b, c = nz(41, 2.2), nz(42, 1.6, 12), nz(43, .8, 80); s = streaks(44); chip = ss(.735, .75, nz(45, 1.9, 4, 260) * .8 + b * .2); halo = np.clip(G(chip, 6) * 1.6, 0, 1); dent = nz(46, 3.2, 1, 12); sc = np.zeros((N, N)); r = np.random.default_rng(47)
    from PIL import ImageDraw; im = Image.new('L', (N, N)); dr = ImageDraw.Draw(im)
    for _ in range(90): x, y, l, t = r.random() * N, r.random() * N, 20 + r.random() * 160, (r.random() - .5) * .7; dr.line([x, y, x + l * np.cos(t), y + l * np.sin(t)], fill=int(90 + r.random() * 165), width=1)
    sc = np.asarray(im) / 255.; h = .6 + (dent - .5) * .5 + (c - .5) * .03 - chip * .08 - sc * .06; col = mix(C(.80, .79, .765), C(.90, .89, .865), a) + (c - .5)[..., None] * .03; col = mix(col, C(.52, .34, .2), np.clip(ss(.55, .85, s) * .35 + halo * .45, 0, .8)); col = mix(col, mix(C(.26, .15, .10), C(.46, .27, .16), b), chip); col = mix(col, C(.62, .60, .58), sc * .5 * (1 - chip)); save('paintmetal', col, h, .44 + chip * .42 + halo * .12 + (b - .5) * .16, np.clip(chip * .2 + sc * .4, 0, 1), k=4)
def planks():
    n = 7; r = np.random.default_rng(51); u = Y * n; i = np.floor(u).astype(int) % n; f = u - np.floor(u); off = r.random(n)[i]; tone = r.random(n)[i]; xj = (X + off) % 1; j = np.minimum(np.abs(xj - .5), np.abs(xj)); j = np.minimum(j, 1 - xj); g = nz(52, 1.7, 3, 400, 1, .06); g2 = nz(53, 1.2, 20, 500, 1, .035); g = np.roll(g, 0, 0); e = np.minimum(f, 1 - f); gap = ss(.045, .015, e + (nz(54, 2, 6) - .5) * .02) + ss(.0030, .0015, j); gap = np.clip(gap, 0, 1); kn_a, kn_b, kn = cells(55, 5); knot = ss(.13, .03, kn_a) * (kn < .3); spl = ss(.62, .70, nz(56, 1.6, 6, 300, 1, .03)) * .6; na = ss(.0065, .0045, np.hypot(np.minimum(np.abs(xj - .02), np.abs(xj - .52)), (np.minimum(np.abs(f - .25), np.abs(f - .75))) / n))
    h = .65 + (tone - .5) * .12 + (g - .5) * .22 + (g2 - .5) * .14 - gap * .6 - spl * .2 + knot * .06 - na * .1; col = mix(C(.42, .33, .24), C(.72, .60, .455), np.clip(g * .75 + tone * .5 - .1, 0, 1)); col = mix(col, C(.58, .55, .50), nz(57, 2, 2) * .55); col += (g2 - .5)[..., None] * .16; col = mix(col, C(.25, .16, .10), knot * .8 + spl * .6 * (1 - knot)); col = mix(col, C(.10, .08, .065), gap); col = mix(col, C(.28, .2, .16), na); save('planks', col, h, .82 + (g - .5) * .16, k=5)
def asphalt():
    a, b = nz(61, 2.2), nz(62, 1.1, 30); sa, sb, si = cells(63, 105); ag = ss(.55, .15, sa); cr = np.minimum(cracks(64, 4, .02, .12), np.maximum(cracks(65, 13, .05, .05), ss(.60, .52, nz(66, 2.2, 2, 20)))); tar = ss(.69, .71, nz(67, 2.6, 2, 30)); h = .5 + ag * .26 * (1 - tar * .7) + (b - .5) * .12 + (a - .5) * .10 - (1 - cr) * .5; col = mix(C(.25, .245, .24), C(.36, .35, .34), a) + (ag * (si - .35) * .26)[..., None] + (b - .5)[..., None] * .07; col = mix(col, C(.13, .13, .135), tar * .8); col = mix(col, C(.56, .46, .34), ss(.56, .78, nz(68, 2.0, 3)) * .45); col = mix(col, C(.09, .08, .075), 1 - cr); save('asphalt', col, h, .88 - tar * .25 - ag * .06, k=6)
def rock():
    a, b, c = nz(71, 2.3), nz(72, 1.7, 8), nz(73, .9, 60); w1, w2 = (nz(74, 2.6, 1, 30) - .5) * .07, (nz(75, 2.6, 1, 30) - .5) * .07; ca, cb, ci = cells(76, 6); f1 = warp(cb - ca, w1, w2); id1 = warp(ci, w1, w2); da, db, di = cells(77, 17); f2 = warp(db - da, w2 * .6, w1 * .6); id2 = warp(di, w2 * .6, w1 * .6); st = nz(78, 1.8, 2, 300, 1, .22)
    crack = (.35 + .65 * ss(0, .06, f1)) * (.7 + .3 * ss(0, .10, f2)); h = .35 + id1 * .22 + id2 * .10 + (a - .5) * .4 + (b - .5) * .22 + (c - .5) * .10 + (st - .5) * .22; h *= .45 + .55 * crack; col = mix(C(.50, .40, .315), C(.76, .635, .50), np.clip(a * .6 + st * .5, 0, 1)); col = mix(col, C(.60, .40, .27), ss(.55, .8, b) * .45); col = mix(col, C(.82, .74, .62), ss(.62, .85, h) * .35) + (c - .5)[..., None] * .14; col *= (.45 + .55 * crack)[..., None]; col = np.clip((col * .72 + col.mean(-1, keepdims=True) * .28) * 1.28, 0, 1); save('rock', col, h, .88, k=8)
def sand():
    a, b, c = nz(81, 2.4), nz(82, 1.1, 40), nz(83, .2, 200); w = Y * 26 + (nz(84, 2.6, 1, 14) - .5) * 5.5; w += -np.round((w[-1] - w[0]).mean() / 1) * 0; rip = .5 + .5 * np.sin(2 * np.pi * w); rip = rip ** 1.4 * ss(.35, .62, nz(85, 2.4, 1, 10)); pa, pb, pi = cells(86, 80); peb = np.sqrt(np.clip(1 - (pa / (.20 + pi * .3)) ** 2, 0, 1)) * (pi > .84) * ss(.50, .58, nz(87, 2, 2, 40)); qa, qb, qi = cells(88, 190); grit = np.sqrt(np.clip(1 - (qa / .36) ** 2, 0, 1)) * (qi > .80)
    h = .4 + (a - .5) * .35 + rip * .20 + (b - .5) * .06 + (c - .5) * .07 + peb * .42 + grit * .12; col = mix(C(.72, .575, .42), C(.86, .72, .55), np.clip(a * .6 + rip * .25 + .1, 0, 1)) + ((c - .5) * .14 + (b - .5) * .06)[..., None]; col = mix(col, mix(C(.42, .34, .28), C(.80, .73, .64), (pi - .84) / .16), np.clip(peb * 3, 0, 1) * .9); col = mix(col, mix(C(.40, .30, .22), C(.88, .80, .70), (qi - .8) * 5), np.clip(grit * 2, 0, 1) * .55); save('sand', col, h, .94, k=6)
def dirt():
    a, b, c = nz(91, 2.2), nz(92, 1.3, 20), nz(93, .3, 160); w1, w2 = (nz(94, 2.2, 2, 60) - .5) * .05, (nz(95, 2.2, 2, 60) - .5) * .05; ca, cb, ci = cells(96, 9, .95); f = warp(cb - ca, w1, w2); ii = warp(ci, w1, w2); da, db, di = cells(97, 24, .95); g = warp(db - da, w2, w1); m = ss(.40, .56, nz(98, 2.3, 2, 12)); cr = np.minimum(ss(0, .07, f), 1 - (1 - ss(0, .10, g)) * m); curl = ss(.30, .06, f) * ss(0, .06, f); pa, pb, pi = cells(99, 70); peb = np.sqrt(np.clip(1 - (pa / (.2 + pi * .25)) ** 2, 0, 1)) * (pi > .86)
    h = .35 + cr * .34 + curl * .08 + (ii - .5) * .08 + (a - .5) * .22 + (b - .5) * .08 + (c - .5) * .08 + peb * .25; col = mix(C(.52, .385, .265), C(.74, .585, .425), np.clip(a * .7 + ii * .3, 0, 1)) + ((c - .5) * .12 + (b - .5) * .07)[..., None]; col = mix(col, C(.20, .135, .09), (1 - cr) * .9); col = mix(col, mix(C(.42, .35, .3), C(.72, .66, .58), (pi - .86) * 7), np.clip(peb * 3, 0, 1) * .8); save('dirt', col, h, .93, k=7)
ALL = dict(concrete=concrete, plaster=plaster, corrugated=corrugated, rustmetal=rustmetal, paintmetal=paintmetal, planks=planks, asphalt=asphalt, rock=rock, sand=sand, dirt=dirt)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
