"""python signs.py - paints the sign atlas assets/tex/signs_{d,n,arm}.webp (2048 x 2048) used by layer 'skin:signs'.
CELLS: name -> (x, y, w, h) in pixels from the top left. uv(name) -> (u, v, w, h) in 0..1 with v from the bottom.
Lettering uses the game's own fonts (fonts/*.woff2, needs fonttools and brotli). Models only import CELLS and uv()."""
import io, math, os
S = 2048; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CELLS = dict(
    grave=(0, 0, 1024, 512), tea=(1024, 0, 1024, 512), tyres=(0, 512, 1024, 512), disco=(1024, 512, 1024, 512), fuel=(0, 1024, 1024, 512),   # billboards 2 : 1
    hangar3=(1024, 1024, 1024, 256), hangar8=(1024, 1280, 1024, 256),                                                                          # hangar fronts 4 : 1
    blaze=(0, 1536, 896, 256), motel=(896, 1536, 512, 256), kebab=(1408, 1536, 560, 256), pumpside=(1968, 1536, 80, 256),
    tower=(0, 1792, 640, 256), laststop=(640, 1792, 512, 180), cargo=(640, 1972, 512, 76), caution=(1152, 1792, 320, 160), road=(1472, 1792, 320, 160),
    stripes=(1152, 1952, 320, 96), fire=(1472, 1952, 160, 96), open=(1632, 1952, 160, 96), prices=(1792, 1792, 256, 128), menu=(1792, 1920, 256, 128))
BOARDS = ['grave', 'tea', 'tyres', 'disco', 'fuel']
def uv(n): x, y, w, h = CELLS[n]; return x / S, 1 - (y + h) / S, w / S, h / S

def paint():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from fontTools.ttLib import TTFont
    import random
    K = 2; R = random.Random(12); A = Image.new('RGB', (S * K, S * K), '#6d655a'); H = Image.new('L', A.size, 128); X = Image.new('L', A.size, 0)  # colour, relief, metal/bulb mask
    F = {}
    for k, f in dict(R='racing-sans-one-latin{}-400', C='saira-condensed-latin{}-700', c='saira-condensed-latin{}-500', S='saira-stencil-one-latin{}-400').items():
        F[k] = []
        for e in ('', '-ext'):
            t = TTFont(os.path.join(ROOT, 'fonts', f.format(e) + '-normal.woff2')); t.flavor = None; b = io.BytesIO(); t.save(b); F[k].append((b.getvalue(), set(t.getBestCmap())))
    fc = {}
    def font(k, e, s):
        if (k, e, s) not in fc: fc[k, e, s] = ImageFont.truetype(io.BytesIO(F[k][e][0]), s)
        return fc[k, e, s]
    class Cell:
        def __init__(s, n): s.x, s.y, s.w, s.h = CELLS[n]; s.im = Image.new('RGB', (s.w * K, s.h * K)); s.d = ImageDraw.Draw(s.im); s.hm = Image.new('L', s.im.size, 128); s.hd = ImageDraw.Draw(s.hm); s.name = n
        def done(s): A.paste(s.im, (s.x * K, s.y * K)); H.paste(s.hm, (s.x * K, s.y * K))
        def grad(s, a, b, y0=0, y1=1):
            from PIL import ImageColor
            a, b = (np.array(ImageColor.getrgb(q), float) for q in (a, b)); t = np.linspace(0, 1, int((y1 - y0) * s.h * K))[:, None, None]; q = np.repeat(a + (b - a) * t, s.w * K, 1).round().astype('u1'); s.im.paste(Image.fromarray(q), (0, int(y0 * s.h * K)))
        P = staticmethod(lambda p: [(a * K, b * K) for a, b in p])
        def poly(s, p, c): s.d.polygon(s.P(p), fill=c)
        def rect(s, x, y, w, h, c, r=0): s.d.rounded_rectangle([x * K, y * K, (x + w) * K - 1, (y + h) * K - 1], r * K, fill=c)
        def frame(s, m, w, c, r=0): s.d.rounded_rectangle([m * K, m * K, (s.w - m) * K, (s.h - m) * K], r * K, outline=c, width=int(w * K))
        def disc(s, x, y, r, c, ry=None): ry = ry or r; s.d.ellipse([(x - r) * K, (y - ry) * K, (x + r) * K, (y + ry) * K], fill=c)
        def ring(s, x, y, r, w, c): s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=c, width=int(w * K))
        def line(s, p, w, c): s.d.line(s.P(p), fill=c, width=int(w * K), joint='curve')
        def text(s, t, x, y, size, c, f='R', stroke=None, sw=.07, w=None, shadow=None, track=0, raise_=16, align='c'):
            """Centred line of text; glyphs missing in the latin file come from latin-ext. w = widest it may be."""
            size = int(size * K); g = [(ch, 0 if ord(ch) in F[f][0][1] else 1) for ch in t]; adv = lambda z: [font(f, e, z).getlength(ch) + track * K for ch, e in g]
            L = adv(size)
            if w and sum(L) > w * K: size = int(size * w * K / sum(L)); L = adv(size)
            x0 = x * K - (sum(L) / 2 if align == 'c' else 0); asc = size * .36; q = int(size * sw)
            def run(d, dx, dy, col, st):
                p = x0
                for (ch, e), a in zip(g, L): d.text((p + dx, y * K + asc + dy), ch, fill=col, font=font(f, e, size), anchor='ls', stroke_width=st, stroke_fill=col); p += a
            if shadow: run(s.d, size * .06, size * .06, shadow, q if stroke else 0)
            if stroke: run(s.d, 0, 0, stroke, q)
            run(s.d, 0, 0, c, 0); run(s.hd, 0, 0, 128 + raise_, 0); return sum(L) / K
    def dunes(c, y, a, col, f=1., ph=0.): c.poly([(0, c.h)] + [(x, y - a * (math.sin(x / c.w * 5 * f + ph) * .6 + math.sin(x / c.w * 11 * f + ph * 2) * .25)) for x in range(0, c.w + 9, 8)] + [(c.w, c.h)], col)

    import sys; sys.path.append(os.path.join(ROOT, 'tools')); from logo import wreck
    c = Cell('grave'); c.grad('#0b2136', '#c7552a', 0, .55); c.grad('#c7552a', '#f0b45a', .55, .90)
    c.disc(812, 318, 126, '#ffd98a')
    for i in range(6): y = 292 + i * 24; w = math.sqrt(max(0, 125 ** 2 - (y + 4 - 318) ** 2)); c.rect(812 - w, y, 2 * w, 4 + i * 2.4, '#e58a44')
    dunes(c, 412, 26, '#7a3318', 1, .6); hull, tail, fin, tip = wreck(800, 440, 25); c.poly(hull, '#0d1a26'); c.poly(tail, '#0d1a26'); c.poly(fin, '#24414f'); c.poly(tip, '#c4401f')   # the end of the road
    dunes(c, 446, 20, '#4a1d10', 1.4, 2.); c.poly([(530, 512), (794, 434), (814, 434), (752, 512)], '#17130f'); [c.poly([(633 + 169 * a, 512 - 78 * a), (633 + 169 * b, 512 - 78 * b), (651 + 154 * b, 512 - 78 * b), (651 + 154 * a, 512 - 78 * a)], '#ffc24a') for a, b in ((0, .24), (.40, .58), (.70, .81), (.88, .95))]
    c.text('ROAD GRAVE', 440, 104, 150, '#ffc24a', 'R', '#071220', .07, 820, '#071220'); c.text('AIRCRAFT BONEYARD · 1978', 376, 212, 58, '#eef2f2', 'C', None, 0, 650); c.text('GET IN FREE, GET OUT LUCKY', 286, 414, 42, '#ffe2a0', 'C', '#2a0f08', .06, 500); c.done()

    c = Cell('tea'); c.grad('#f3d48c', '#e08a3a')
    for i in range(18): a = i * math.pi / 9; c.poly([(770, 270), (770 + 1100 * math.cos(a), 270 + 1100 * math.sin(a)), (770 + 1100 * math.cos(a + .17), 270 + 1100 * math.sin(a + .17))], '#eeb35c')
    c.disc(770, 270, 214, '#8c2415'); c.disc(770, 270, 200, '#f8ecd0'); c.disc(770, 430, 150, '#b9b2a4', 26); c.disc(770, 424, 142, '#efe9da', 22); c.disc(770, 420, 70, '#c9c1ae', 10)
    g = [(-62, 170), (-66, 190), (-58, 232), (-34, 268), (-32, 292), (-46, 330), (-52, 372), (-40, 402), (-22, 412)]; P = [(770 + x, y) for x, y in g] + [(770 - x, y) for x, y in g[::-1]]; c.poly(P, '#e6cfa6'); g2 = [(-60, 206), (-55, 232), (-32, 268), (-29, 292), (-43, 330), (-48, 372), (-37, 398), (-20, 406)]; c.poly([(770 + x, y) for x, y in g2] + [(770 - x, y) for x, y in g2[::-1]], '#a4300f'); c.disc(770, 206, 60, '#c8511d', 9); c.poly([(728, 226), (736, 226), (752, 270), (748, 276)], '#f0a06a'); c.line(P[:9], 5, '#5b1a0c'); c.line(P[9:], 5, '#5b1a0c'); c.disc(770, 170, 64, '#5b1a0c', 10); c.disc(770, 170, 59, '#f3dfb8', 6); c.line([(724, 414), (816, 414)], 6, '#5b1a0c')
    for i, x in enumerate((-28, 4, 34)): c.line([(770 + x + 12 * math.sin(k * .55 + i), 156 - k * 7) for k in range(13)], 6, '#cfa878')
    c.text('TEA', 300, 112, 220, '#8c2415', 'R', '#fbf2dc', .05, 520, '#5b1a0c'); c.text('5 CENTS', 300, 290, 136, '#3c190d', 'R', '#fbf2dc', .05, 520); c.text('you are not lost yet', 300, 380, 58, '#3c190d', 'C', None, 0, 500); c.text('BLAZE TEA HOUSE · 900 m', 300, 428, 38, '#8c2415', 'C', None, 0, 500); c.done()

    c = Cell('tyres'); c.grad('#8a9757', '#4f5c2c'); c.poly([(0, 380), (1024, 330), (1024, 512), (0, 512)], '#2c3216'); c.poly([(0, 380), (1024, 330), (1024, 344), (0, 394)], '#e9b63a')
    x, y = 214, 262; c.disc(x + 10, y + 14, 208, '#1d2210'); c.disc(x, y, 206, '#17171a')
    for i in range(44): a = i * math.tau / 44; c.poly([(x + r * math.cos(a + q), y + r * math.sin(a + q)) for r, q in ((214, 0), (214, .08), (186, .10), (186, .02))], '#17171a')
    c.ring(x, y, 176, 3, '#3a3a3e'); c.ring(x, y, 128, 4, '#3a3a3e'); c.disc(x, y, 112, '#c9c6bc'); c.disc(x, y, 100, '#8d8b84'); c.disc(x, y, 92, '#b9b6ac')
    for i in range(5): a = i * math.tau / 5 - .3; c.disc(x + 56 * math.cos(a), y + 56 * math.sin(a), 21, '#26261f')
    c.disc(x, y, 24, '#6a6962'); c.disc(x, y, 12, '#26261f')
    for i in range(5): c.disc(x + 32 * math.cos(i * math.tau / 5), y + 32 * math.sin(i * math.tau / 5), 4, '#3a3a34')
    c.text('TYRE', 706, 116, 196, '#f6ecc8', 'R', '#1d230d', .06, 560, '#1d230d'); c.text('WORLD', 706, 262, 150, '#f0c040', 'R', '#1d230d', .06, 560, '#1d230d'); c.text('we buy old ones too', 720, 404, 68, '#f6ecc8', 'C', None, 0, 560); c.done()

    c = Cell('disco'); c.grad('#8a2152', '#2a0c2c'); cx, cy = 770, 230
    for i in range(14): a = i * math.tau / 14 + .1; c.poly([(cx, cy), (cx + 1000 * math.cos(a), cy + 1000 * math.sin(a)), (cx + 1000 * math.cos(a + .14), cy + 1000 * math.sin(a + .14))], ('#a5306a', '#5c2a78', '#b8523c')[i % 3])
    c.line([(cx, 0), (cx, 80)], 6, '#d8c8d8'); c.disc(cx, cy, 158, '#1b1226')
    for j in range(-6, 7):
        for i in range(-9, 10):
            la, lb, l1, l2 = j * .235, (j + .84) * .235, i * .17, (i + .86) * .17; p = [(cx + 154 * math.cos(b) * math.sin(a), cy + 154 * math.sin(b)) for a, b in ((l1, la), (l2, la), (l2, lb), (l1, lb))]
            if abs(l1) < 1.5 and abs(la) < 1.45: v = R.random(); c.poly(p, '#fff3d0' if v > .93 else ('#6a5a86', '#9c86b4', '#c7a8c8', '#4a3f6a', '#e0a05a')[int(v * 5)])
    for x, y, r in ((880, 90, 26), (640, 130, 18), (930, 330, 20), (600, 350, 14)): c.poly([(x, y - r), (x + r * .16, y - r * .16), (x + r, y), (x + r * .16, y + r * .16), (x, y + r), (x - r * .16, y + r * .16), (x - r, y), (x - r * .16, y - r * .16)], '#fff3d0')
    c.text('DISCO', 316, 180, 240, '#ffd35c', 'R', '#2a0720', .06, 540, '#ff5a7a'); c.text('SATURDAY NIGHT', 316, 328, 82, '#ffb9d2', 'C', None, 0, 520); c.text('MIRAGE MOTEL · 23:00 · BRING YOUR OWN BOTTLE', 512, 420, 44, '#ffe9c0', 'C', None, 0, 960); c.done()

    c = Cell('fuel'); c.grad('#efe2c2', '#dcc696'); c.rect(0, 0, 1024, 64, '#b32d18'); c.rect(0, 64, 1024, 12, '#e9b63a'); c.rect(0, 398, 1024, 114, '#1f4a52')
    c.rect(96, 130, 170, 300, '#1c1512', 14); c.rect(90, 122, 170, 300, '#b32d18', 14); c.rect(112, 150, 126, 86, '#f6ecd4', 6); c.line([(130, 218), (175, 176)], 7, '#1c1a18'); c.disc(175, 214, 8, '#1c1a18'); c.rect(112, 256, 126, 12, '#e9b63a'); c.text('O', 175, 336, 110, '#f6ecd4', 'R'); c.rect(78, 410, 196, 26, '#5b1a0c'); c.line([(260, 190), (318, 210), (326, 300), (306, 390), (340, 400), (352, 330), (346, 230), (330, 190)], 11, '#17150f'); c.poly([(300, 170), (346, 170), (352, 200), (318, 214)], '#17150f')
    c.text('NEXT FUEL', 664, 144, 100, '#1c1a18', 'R', None, 0, 580); c.text('312 KM', 664, 284, 190, '#b32d18', 'R', '#f8f0dc', .05, 580, '#5b1a0c'); c.text('FILL UP HERE. WE INSIST.', 690, 430, 50, '#f3e7c8', 'C', None, 0, 610); c.text('BLAZE OIL · BLAZE OIL · BLAZE OIL · BLAZE OIL · BLAZE OIL · BLAZE OIL', 512, 32, 34, '#f3dcb0', 'C', None, 0, 1000); c.done()

    for n, t, k in (('hangar3', 'HANGAR 3', '#2f4a4c'), ('hangar8', 'HANGAR 8', '#6a3a22')):
        c = Cell(n); c.grad(k, k); c.rect(16, 16, 992, 224, '#e2d8bd', 6); c.rect(26, 26, 972, 204, k, 4); c.text(t, 596, 130, 214, '#e9dfc4', 'S', None, 0, 740); c.disc(118, 128, 66, '#e9dfc4'); c.disc(118, 128, 56, k); c.poly([(118, 78), (128, 112), (172, 140), (172, 152), (128, 142), (124, 166), (138, 178), (138, 184), (118, 180), (98, 184), (98, 178), (112, 166), (108, 142), (64, 152), (64, 140), (108, 112)], '#e9dfc4'); c.done()
    c = Cell('blaze'); c.grad('#c8371c', '#96230f'); c.rect(0, 196, 896, 14, '#eebc42'); c.rect(0, 210, 896, 46, '#5b1409')
    for q, k in ((1., '#eebc42'), (.62, '#f8efd4')): c.poly([(94 + x * q, 176 - y * q) for x, y in ((0, 0), (-44, 30), (-50, 74), (-26, 108), (-22, 78), (-4, 104), (2, 150), (34, 112), (50, 66), (38, 24))], k)
    c.text('BLAZE OIL', 520, 104, 160, '#fbf0d2', 'R', '#3a0c05', .05, 700, '#3a0c05'); c.text('OPEN · 24 HOURS · OPEN · 24 HOURS · OPEN · 24 HOURS', 448, 234, 36, '#fbf0d2', 'C', None, 0, 850); c.done()
    c = Cell('motel'); c.grad('#1f6360', '#103a3d'); c.frame(12, 5, '#f2d58a', 12); c.text('MIRAGE', 256, 92, 130, '#f7d98c', 'R', '#0a2022', .06, 440, '#0a2022'); c.text('MOTEL', 256, 176, 62, '#f6ecd4', 'C', None, 0, 440, None, 14); c.text('POOL (EMPTY)', 256, 224, 30, '#f2a24a', 'C', None, 0, 440); c.done()
    c = Cell('kebab'); c.grad('#f3ead6', '#dfcda4'); c.rect(0, 0, 560, 12, '#a92d17'); c.rect(0, 178, 560, 78, '#a92d17')
    c.poly([(470, 24), (510, 24), (524, 60), (520, 130), (500, 164), (482, 164), (462, 130), (458, 60)], '#8a4a20'); [c.rect(458 + abs(i - 3) * 2.4, 36 + i * 18, 66 - abs(i - 3) * 4.8, 9, '#c98a46', 4) for i in range(7)]; c.rect(488, 10, 6, 166, '#4a4a4c')
    c.text('KEBAB', 228, 98, 140, '#b4301a', 'R', '#f7d35a', .06, 420, '#5b1409'); c.text('LAST STOP', 280, 218, 62, '#fbf0d2', 'C', None, 0, 520); c.done()
    c = Cell('pumpside'); c.grad('#b32d18', '#8a1f10'); r = Image.new('RGB', (256 * K, 80 * K)); q = Cell('pumpside'); q.im = r; q.d = ImageDraw.Draw(r); q.hm = Image.new('L', r.size, 128); q.hd = ImageDraw.Draw(q.hm); q.rect(0, 0, 256, 80, '#a82a16'); q.rect(0, 6, 256, 4, '#eebc42'); q.rect(0, 70, 256, 4, '#eebc42'); q.text('BLAZE OIL', 128, 40, 48, '#fbf0d2', 'R', None, 0, 236); c.im = r.transpose(Image.ROTATE_90); c.hm = q.hm.transpose(Image.ROTATE_90); c.done()
    c = Cell('tower'); c.grad('#10314f', '#0a1f35'); c.frame(10, 5, '#f4b13b', 6); c.text('ROAD GRAVE', 320, 92, 112, '#f4b13b', 'R', '#04101c', .06, 570); c.text('AIRCRAFT BONEYARD · 1978', 320, 176, 50, '#dbe6ee', 'C', None, 0, 570); c.text('ALL FLIGHTS CANCELLED', 320, 222, 30, '#e2703c', 'C', None, 0, 500); c.done()
    c = Cell('laststop'); c.grad('#b4301a', '#8a1f10'); c.frame(10, 4, '#fbf0d2', 8); c.text('KEBAB · TEA', 256, 66, 88, '#fbf0d2', 'R', '#3a0c05', .05, 450); c.text('LAST STOP', 256, 138, 48, '#f7d35a', 'C', None, 0, 450); c.done()
    c = Cell('cargo'); c.grad('#e8e0cc', '#e8e0cc'); c.text('DUNE FREIGHT LINES', 256, 38, 62, '#2a2622', 'S', None, 0, 490); c.done()
    c = Cell('caution'); c.grad('#e8dfc8', '#d8ceb4'); c.frame(8, 9, '#b3261a', 4); c.text('DANGER', 160, 56, 66, '#b3261a', 'S', None, 0, 270); c.text('FLAMMABLE', 160, 112, 38, '#1c1a18', 'S', None, 0, 270); c.done()
    c = Cell('road'); c.grad('#e0d8c4', '#d4cab0'); c.disc(70, 80, 54, '#c4401f'); c.rect(30, 68, 80, 24, '#f6ecd4'); c.text('ROAD', 222, 54, 60, '#2a2622', 'S', None, 0, 170); c.text('CLOSED', 218, 112, 44, '#2a2622', 'S', None, 0, 176); c.done()
    c = Cell('stripes'); c.grad('#efbf2a', '#e2ae1c'); [c.poly([(i * 60, 96), (i * 60 + 30, 96), (i * 60 + 126, 0), (i * 60 + 96, 0)], '#1a1712') for i in range(-3, 7)]; c.done()
    c = Cell('fire'); c.grad('#c22a16', '#b02410'); c.frame(4, 3, '#f6ecd4', 3); c.text('FIRE', 80, 32, 36, '#f6ecd4', 'C', None, 0, 136); c.text('NO SMOKING', 80, 68, 24, '#f6ecd4', 'C', None, 0, 140); c.done()
    c = Cell('open'); c.grad('#16302a', '#0e221e'); c.frame(4, 3, '#ff6a3c', 8); c.text('OPEN', 80, 48, 42, '#ff8a4c', 'R', None, 0, 134); c.done()
    c = Cell('prices'); c.grad('#17262a', '#101b1e'); [(c.text(a, 14, 26 + i * 38, 32, '#f3dcb0', 'C', align='l'), c.text(b, 196, 26 + i * 38, 34, '#ffb43c', 'S')) for i, (a, b) in enumerate((('REGULAR', '0.20'), ('SUPER', '0.30'), ('DIESEL', '0.05')))]; c.done()
    c = Cell('menu'); c.grad('#1a1c1a', '#141614'); c.text('MENU', 128, 18, 28, '#f7d35a', 'R'); [(c.text(a, 12, 44 + i * 21, 20, '#efe6d2', 'c', align='l'), c.text(b, 226, 44 + i * 21, 20, '#ffb43c', 'c')) for i, (a, b) in enumerate((('kebab', '1.20'), ('flatbread', '0.40'), ('milkshake', '0.15'), ('tea', '0.05')))]; c.done()

    # ---- weather it: sun fade, grain, chips along edges and around fixings, rust runs, bullet holes
    from scipy.ndimage import gaussian_filter as gf
    import textures as T
    col = np.asarray(A.resize((S, S), Image.LANCZOS), float) / 255; h = np.asarray(H.resize((S, S), Image.LANCZOS), float) / 255; Y, Xx = np.mgrid[0:S, 0:S].astype(float)
    up = lambda a: np.asarray(Image.fromarray(a.astype('f4')).resize((S, S), Image.BICUBIC)); n1, n2, n3, n4, stv = up(T.nz(101, 2.0, 3)), up(T.nz(102, 1.3, 16)), up(T.nz(103, .5, 90)), np.tile(T.nz(104, 1.7, 5), (2, 2)), np.tile(T.nz(105, 1.4, 4, 300, .05, 1.), (2, 2))
    edge = np.full((S, S), 1e3); holes = np.zeros((S, S)); hole_ring = np.zeros((S, S)); dent = np.zeros((S, S)); rng = np.random.default_rng(5); run = np.zeros((S, S)); bolt = np.zeros((S, S)); wear = np.zeros((S, S))
    clean = {'open', 'menu', 'prices'}
    for n, (x, y, w, hh) in CELLS.items():
        sl = np.s_[y:y + hh, x:x + w]; yy, xx = Y[sl] - y, Xx[sl] - x; edge[sl] = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, hh - 1 - yy)) * (1 if min(w, hh) > 200 else 1.8)
        big = w * hh > 1e5; wear[sl] = -.12 if n in clean else 0 if hh > 300 else -.018 if big else -.05; pts = [(a, b) for a in np.linspace(12, w - 12, max(2, w // 128)) for b in (10, hh - 10)] if big else []
        for a, b in pts: d = np.hypot(xx - a, yy - b); bolt[sl] = np.maximum(bolt[sl], T.ss(5, 3.6, d)); edge[sl] = np.minimum(edge[sl], np.maximum(0, d - 3)); run[sl] = np.maximum(run[sl], T.ss(4.5, 0, abs(xx - a)) * np.clip((yy - b) / 6, 0, 1) * np.exp(-np.clip(yy - b, 0, None) / rng.uniform(20, 90)) * .8)
        for _ in range(0 if n in clean else 9 if w > 900 and hh > 400 else 5 if big else 2):
            a, b, r = rng.uniform(16, w - 16), rng.uniform(14, hh - 14), rng.uniform(2.6, 4.2); d = np.hypot(xx - a, yy - b) + (n2[sl] - .5) * 9; holes[sl] = np.maximum(holes[sl], T.ss(r, r - 1.2, d)); hole_ring[sl] = np.maximum(hole_ring[sl], T.ss(r * 3.1, r * 2.5, d)); dent[sl] = np.maximum(dent[sl], np.exp(-(d / (r * 2.4)) ** 2)); run[sl] = np.maximum(run[sl], T.ss(5, 0, abs(xx - a + (n1[sl] - .5) * 8)) * (yy > b) * np.exp(-np.clip(yy - b, 0, None) / rng.uniform(20, 70)) * .9)
    fade = np.clip(.10 + (n1 - .5) * .5 + .14 * (stv - .5), 0, .34)[..., None]; g = col.mean(-1, keepdims=True); col = col * (1 - fade * .55) + g * fade * .35 + np.array([.93, .88, .78]) * fade * .22; col += ((n3 - .5) * .05 + (n2 - .5) * .05)[..., None]
    flake = T.ss(.70, .72, n4 * .55 + n2 * .45 + .30 * np.exp(-edge / 7) + .022 + wear); flake = np.maximum(flake, hole_ring * T.ss(.35, .5, n2 + .15)); halo = np.clip(gf(flake, 3) * 1.6 - flake, 0, 1); rust = T.ss(.38, .62, n1 * .4 + n2 * .6 + .05)
    under = T.mix(np.array([.55, .55, .53]), T.mix(np.array([.24, .12, .07]), np.array([.50, .28, .15]), n2), rust); prim = np.array([.62, .50, .40]); col = T.mix(col, prim, np.clip(halo * .55, 0, 1)); col = T.mix(col, under, flake)
    run = np.clip(run + T.ss(.62, .9, stv) * .4, 0, 1) * (.6 + .5 * n2); col = T.mix(col, np.array([.33, .17, .09]), np.clip(run * .75, 0, .8)); col = T.mix(col, np.array([.45, .33, .22]), np.clip((n1 - .5) * .6, 0, .3)); col = T.mix(col, np.array([.42, .35, .30]), bolt * .9); col = T.mix(col, np.array([.02, .016, .014]), holes)
    relief = .5 + (gf(h, .7) - .5) * .5 - flake * .06 - dent * .30 - holes * .3 + bolt * .25 + (n1 - .5) * .10 + (n3 - .5) * .03; T.N = S
    ao = np.clip(1 - dent * .4, 0, 1); T.save('signs', np.clip(col, 0, 1), relief, np.clip(.46 + flake * .3 * rust + run * .25 + (n2 - .5) * .15 + holes * .4, 0, 1), np.clip(flake * (1 - rust) * .75 * (1 - holes), 0, 1), k=1.1, ao=ao)
    print({n: tuple(round(q, 5) for q in uv(n)) for n in CELLS})
if __name__ == '__main__': paint()
