"""Shared vehicle parts. Every function takes the Model first and builds under its current transform."""
from lib import *
TYRE = 'BONEYARD' # make of every tyre in the game

def wheel(m, r, w, style='mag', hub=0x9a9da0, off=False, white=False, letters=TYRE, font=None, bolts=5):
    """Wheel around the origin, axle on x, outer face towards +x. styles: mag (5 spoke), steel, truck, wire, multi (10 spoke)."""
    h = w / 2; ir = r * (.55 if off else .64); X = 'x'
    # tyre: bead, bulging sidewall, shoulder, crown with three rain grooves
    g = .010 if not off else .022; crown = [(r * .985, -h * .80), (r, -h * .62)] + ([] if off else [q for x in (-.38, 0, .38) for q in ((r, (x - .075) * h), (r - g, (x - .06) * h), (r - g, (x + .06) * h), (r, (x + .075) * h))]) + [(r, h * .62), (r * .985, h * .80)]
    prof = [(ir - .012, -h * .70), (ir + .004, -h * .86), (lerp(ir, r, .25), -h * .99), (lerp(ir, r, .5), -h * 1.03), (lerp(ir, r, .78), -h * .99), (r * .955, -h * .92)] + (crown if not off else [(r - g, -h * .80), (r - g, h * .80)]) + [(r * .955, h * .92), (lerp(ir, r, .78), h * .99), (lerp(ir, r, .5), h * 1.03), (lerp(ir, r, .25), h * .99), (ir + .004, h * .86), (ir - .012, h * .70)]
    m.lathe(prof, RUBBER, seg=72, axis=X)
    for y in (.30, .74): m.tor(lerp(ir, r, y), .0035, RUBBER, (h * (1.02 if y < .5 else .995), 0, 0), axis=X, seg=72, seg2=6)
    if not m.lod:
        if off: # chunky lugs, alternating, wrapped over the shoulder
            n = 20
            for i in range(n):
                for s in (-1, 1):
                    with m.at(r=((i + (.5 if s > 0 else 0)) / n * TAU, 0, 0)):
                        m.box(w * .40, .044, r * .17, RUBBER, (s * w * .20, r - .008, 0), (0, s * .38, 0), b=.006, seg=1); m.box(w * .13, .040, r * .13, RUBBER, (s * w * .43, r - .016, r * .05), (0, 0, -s * .35), b=.006, seg=1); m.box(.018, r * .17, r * .09, RUBBER, (s * h * 1.0, r * .885, r * .05), (0, 0, 0), b=.005, seg=1)
        else: # shoulder blocks and sipes
            n = 44
            for i in range(n):
                with m.at(r=(i / n * TAU, 0, 0)):
                    for s in (-1, 1): m.box(w * .13, .012, r * .095, RUBBER, (s * w * .355, r - .001, 0), (0, s * .30, 0), b=0); m.box(.010, r * .05, r * .085, RUBBER, (s * h * .925, r * .955, 0), b=0)
                    if i % 2: m.box(w * .10, .009, r * .16, RUBBER, (w * .095, r - .0005, 0), (0, .5, 0), b=0); m.box(w * .10, .009, r * .16, RUBBER, (-w * .095, r - .0005, r * .05), (0, .5, 0), b=0)
        if letters:
            for k in (0, math.pi):
                for i, ch in enumerate(letters):
                    with m.at(r=(k - (i - (len(letters) - 1) / 2) * (.13 if off else .155), 0, 0)): m.text(ch, r * (.105 if off else .13), mat(0xd8d2c4 if not off else 0x26262a, .7, 0, 0, .6), (h * 1.018, lerp(ir, r, .475 if off else .53), 0), (0, math.pi / 2, 0), t=.006, font=font) # below the side lugs
    if white: m.lathe([(lerp(ir, r, .34), h * 1.012), (lerp(ir, r, .36), h * 1.034), (lerp(ir, r, .60), h * 1.036), (lerp(ir, r, .62), h * 1.018)][::-1], mat(0xe4ddcc, .6, 0, 0, .6), seg=72, axis=X)
    # rim barrel with rolled lip
    lip = CHROME if style != 'steel' else mat(hub, .32, .35, 0, .7)
    m.lathe([(ir - .03, -h * .80), (ir + .002, -h * .84), (ir + .004, -h * .74), (ir - .035, -h * .55), (ir - .045, h * .20), (ir - .020, h * .58), (ir - .004, h * .74), (ir + .008, h * .84), (ir + .006, h * .90), (ir - .006, h * .915), (ir - .018, h * .86), (ir - .030, h * .62), (ir - .052, h * .16), (ir - .055, -h * .5), (ir - .04, -h * .78)], lip, seg=80, axis=X)
    H = mat(hub, .30, .85, 0, .6); f = h * .62
    # brake disc and caliper behind the spokes
    if style in ('mag', 'multi', 'wire'):
        m.lathe([(r * .16, -.018), (ir * .80, -.018), (ir * .80, .0), (r * .16, .0)], mat(0x77736e, .35, .9, 0, .5), (h * .02, 0, 0), seg=40, axis=X)
        if not m.lod:
            for i in range(18):
                with m.at(r=(i / 18 * TAU, 0, 0)): m.cyl(.007, .003, GAP, (h * .02 + .001, ir * (.58 + .12 * (i % 2)), 0), axis=X, seg=6, b=0)
        m.box(.07, ir * .34, ir * .55, mat(0xb8281a, .4, .1), (h * .03, 0, -ir * .64), b=.015)
    if style == 'mag':
        for i in range(5):
            with m.at(r=(i / 5 * TAU, 0, 0)):
                rows = []
                for t, ww, d, x in ((.10, .20, .10, .80), (.34, .155, .085, .74), (.62, .150, .075, .66), (.86, .20, .07, .60), (1.0, .30, .08, .56)): y = lerp(0, ir - .018, t); a = ww * ir; z = d * ir; x0 = h * x; rows.append([(x0 - z, y, -a * .8), (x0 - z, y, a * .8), (x0 - z * .15, y, a), (x0 + .004, y, a * .72), (x0 - .010, y, a * .30), (x0 - .010, y, -a * .30), (x0 + .004, y, -a * .72), (x0 - z * .15, y, -a)])
                m.grid(rows, H, close_u=True, sub=1, crease=lambda i, j, d: .6 if d == 'v' and j in (3, 6) else 0)
    if style in ('multi', 'wire'):
        n = 10 if style == 'multi' else 24
        for i in range(n):
            with m.at(r=(i / n * TAU, 0, 0)):
                if style == 'multi': m.box(ir * .10, ir * .86, ir * .13, H, (h * .60, ir * .52, 0), (0, 0, .10), b=.012)
                else: m.tube([(h * (.70 if i % 2 else .3), r * .10, .0), (h * .30, ir - .03, (.05 if i % 4 < 2 else -.05))], .0045, CHROME, seg=6)
    if style == 'steel':
        m.lathe([(r * .10, h * .30), (r * .26, h * .30), (ir * .56, h * .42), (ir * .72, h * .40), (ir * .90, h * .18), (ir - .046, h * .14)][::-1], mat(hub, .32, .35, 0, .7), seg=72, axis=X)
        for i in range(8):
            with m.at(r=((i + .5) / 8 * TAU, 0, 0)): m.lathe([(0, .004), (r * .055, .004), (r * .068, .0065), (r * .074, .0)][::-1], GAP, (h * .335, ir * .80, 0), (0, 0, .68), seg=14, axis=X)
    if style == 'truck':
        m.lathe([(r * .10, h * .55), (ir * .50, h * .55), (ir * .56, h * .46), (ir * .80, h * .18), (ir - .046, h * .10)][::-1], mat(hub, .34, .6, 0, .7), seg=72, axis=X)
        for i in range(10):
            with m.at(r=(i / 10 * TAU, 0, 0)): m.cyl(.017, .034, STEEL, (h * .55 + .014, ir * .44, 0), axis=X, seg=6, b=.004); m.lathe([(0, .004), (r * .045, .004), (r * .058, .008), (r * .066, 0)][::-1], GAP, (h * .325, ir * .68, 0), (0, 0, -.62), seg=14, axis=X)
        m.lathe([(.001, h * .92), (r * .11, h * .90), (r * .135, h * .84), (r * .14, h * .55)][::-1], CHROME, seg=40, axis=X)
    else:
        m.lathe([(.001, h * .86), (r * .075, h * .85), (r * .10, h * .80), (r * .115, h * .66), (r * .155, h * .62), (r * .155, h * .30)][::-1], CHROME if style in ('steel', 'wire') else H, seg=40, axis=X)
        for i in range(bolts):
            with m.at(r=((i + .5) / bolts * TAU, 0, 0)): m.cyl(.011, .022, CHROME, (h * .62 if style != 'steel' else h * .36, r * (.128 if style != 'steel' else .21), 0), axis=X, seg=6, b=.003)
    m.lathe([(.001, -h * .78), (r * .2, -h * .78), (r * .24, -h * .5), (ir * .84, -h * .30), (ir - .05, -h * .30)], IRON, seg=32, axis=X)

def headlamp(m, x, y, z, r, back=False, glow=HEADL, ring=CHROME, tilt=0., deep=.55):
    """Round lamp facing +z: bezel, silvered bowl, bulb, ribbed glass. z is the front of the bezel."""
    with m.at((x, y, z), (tilt, math.pi if back else 0, 0)):
        m.lathe([(r * 1.02, -r * deep), (r * 1.20, -r * .22), (r * 1.22, -r * .06), (r * 1.14, 0), (r * 1.03, -r * .03), (r * .98, -r * .14)], ring, seg=56, axis='z')
        m.lathe([(.001, -r * deep), (r * .40, -r * (deep - .06)), (r * .76, -r * .32), (r * .99, -r * .12)][::-1], but(glow, E=glow['E'] * .10, M=.95, R=.10, c=0xe6eaec) if glow is HEADL else but(glow, E=glow['E'] * .42, M=.2), seg=48, axis='z'); m.sph(r * .20, but(glow, E=min(8, glow['E'] * 2.2)), (0, 0, -r * .36), seg=12)
        m.lathe([(r * .99, -r * .10), (r * .86, -r * .02), (r * .60, r * .07), (r * .30, r * .12), (.001, r * .135)], but(LENS, c=0xf2f6f8 if glow is HEADL else glow['c']), seg=48, axis='z')
        if not m.lod:
            for i in range(-2, 3): q = math.sqrt(max(0, 1 - (i * .3) ** 2)) * r * .9; m.box(.004, q * 2, .004, but(LENS, R=.2), (i * .3 * r, 0, r * .03), b=0)

def lampbox(m, w, h, p, glow=TAILL, r=(0, 0, 0), d=.04, ring=CHROME, ribs=3, b=.012):
    """Rectangular lamp facing +z: bright frame, lit block, moulded ribs."""
    with m.at(p, r):
        if ring: m.box(w + .018, h + .018, d * .8, ring, (0, 0, -d * .15), b=b)
        m.box(w, h, d, glow, (0, 0, d * .12), b=min(b, .01))
        if not m.lod:
            for i in range(ribs): m.box(w * .94, .004, .006, but(glow, E=glow['E'] * .6), (0, h * ((i + 1) / (ribs + 1) - .5), d * .62), b=0)

def mirror(m, p, c=0x222222, w=.17, h=.11, arm=(-.10, -.07, .02), square=True):
    """Door mirror for the +x side at p, arm runs to p + arm."""
    a = Vector(p); m.tube([a + Vector(arm), a + Vector(arm) * .45 + Vector((0, .012, 0)), a], .012, CHROME, seg=8, per=4)
    m.cushion(w, h, .085, mat(c, .3, .3), p, (0, .12, 0), k=.30); m.cushion(w * .84, h * .80, .012, BLACK, a + Vector((-.005, 0, -.040)), (0, .12, 0), k=.4); m.cushion(w * .74, h * .68, .012, mat(0xaebcc4, .03, 1, 0, .1), a + Vector((-.005, 0, -.0425)), (0, .12, 0), k=.4)

def wiper(m, x0, x1, y0, y1, off=.001):
    """Arm and blade lying on the windscreen between two (x, y) points seen from the front."""
    P = []; y1 = lerp(y0, y1, .3) # parked low
    for t in (0, .3, .55, .8, 1):
        q, n = m.hit((lerp(x0, x1, t), lerp(y0, y1, t), 9), (0, 0, -1))
        if q is None: return
        P.append(q + n * (off + .014))
    m.tube(P[:4], [.010, .008, .006, .005], BLACK, seg=6, per=3); m.tube([p - Vector((0, .010, .004)) for p in P[1:]], .006, RUBBER, seg=5, per=3); m.cyl(.018, .03, IRON, P[0], axis='z', seg=12)

def plate(m, p, text, r=(0, 0, 0), font=None, w=.50, h=.125):
    with m.at(p, r): m.box(w, h, .008, mat(0xece6d4, .45, 0), b=.003); m.box(w + .02, h + .02, .006, IRON, (0, 0, -.004), b=.002); m.text(text, h * .78, mat(0x1a2a5a, .5), (0, -.002, .005), t=.003, font=font, w=w * .88)

def seat(m, p, r=(0, 0, 0), c=LEATHER, stripe=None, w=.48, head=True):
    with m.at(p, r):
        m.cushion(w, .15, .50, c, (0, 0, .02), k=.42); m.cushion(w * .96, .62, .15, c, (0, .33, -.24), (-.20, 0, 0), k=.42)
        for s in (-1, 1): m.cushion(.09, .13, .46, c, (s * w * .47, .06, .03), k=.45); m.cushion(.09, .48, .15, c, (s * w * .45, .33, -.19), (-.20, 0, 0), k=.45)
        if head: [m.tube([(s * w * .13, .55, -.29), (s * w * .13, .68, -.32)], .008, CHROME, seg=6) for s in (-1, 1)]; m.cushion(w * .52, .17, .10, c, (0, .715, -.325), (-.12, 0, 0), k=.42)
        if stripe: m.box(w * .26, .60, .012, stripe, (0, .34, -.163), (-.20, 0, 0), b=.004)

def driver(m, p, suit=0x3c4a56, helmet=0xefe4cc, stripe=0xe2561d, wheel=(0, .32, .46), wr=.17, tilt=-.45):
    """Helmeted driver sitting at p (hip point); steering wheel centre relative to p."""
    S = mat(suit, .85, 0, 0, .3); W = Vector(wheel)
    with m.at(p):
        m.cushion(.39, .50, .25, S, (0, .27, -.03), (-.14, 0, 0), k=.42); m.cushion(.51, .19, .215, S, (0, .425, -.05), (-.14, 0, 0), k=.46); m.cushion(.30, .16, .24, S, (0, .02, .06), k=.42); m.tube([(0, .46, -.05), (0, .60, -.02)], .068, mat(0xb98a68, .7), seg=12); m.lathe([(.10, -.03), (.088, .0), (.082, .035), (.070, .036)], S, (0, .515, -.045), seg=20)
        HM = mat(helmet, .16, .05, 0, .3)
        with m.at((0, .68, 0), (0, 0, 0), (1, 1.08, 1.14)): # helmet, visor and stripe share one squashed sphere
            arc = lambda r, a0, a1, k: [(r * math.cos(lerp(a0, a1, i / k)), r * math.sin(lerp(a0, a1, i / k))) for i in range(k + 1)]
            m.sph(.142, HM, seg=32); m.lathe([(.1405, -.0545), *arc(.1475, -.36, .36, 6), (.1405, .0545)], mat(0x07090c, .05, .4, 0, .1), (0, .008, 0), seg=40, arc=2.3, a0=math.pi / 2 - 1.15); m.lathe([(.138, -.066), (.1475, -.063), (.1475, -.052), (.138, -.049)], HM, (0, .004, 0), seg=40, arc=2.5, a0=math.pi / 2 - 1.25)
            st = arc(.1445, .62, 2.75, 14); m.grid([[(x, y, z) for z, y in st] for x in (-.024, .024)], mat(stripe, .25), sub=0, thick=.003)
            for i in (-1, 0, 1): m.box(.012, .018, .010, BLACK, (i * .022, -.088, .108), (.5, 0, 0), b=.002)
        for s in (-1, 1):
            h = W + Vector((s * wr * .94, .02, -.01)); sh, el = Vector((s * .185, .425, -.045)), Vector((s * .272, .235, .12)); m.tube([sh, sh.lerp(el, .25) + Vector((s * .010, .004, 0)), sh.lerp(el, .6) + Vector((s * .012, 0, 0)), el, el.lerp(h, .55), h - (h - el).normalized() * .02], [.066, .073, .062, .053, .046, .038], S, seg=14, per=5); m.sph(.045, mat(0x17120f, .7), h, seg=10); m.tube([(s * .10, .02, .06), (s * .15, .13, .34), (s * .13, -.08, .60)], [.085, .072, .055], S, seg=10, per=5)
        with m.at(W, (tilt + math.pi / 2, 0, 0)):
            m.tor(wr, .014, BLACK, seg=32, seg2=8); m.cyl(.05, .03, IRON, (0, -.005, 0), seg=16)
            for i in range(3): a = math.pi / 2 + i * TAU / 3; m.box(wr, .006, .022, STEEL, (math.cos(a) * wr / 2, -.006, math.sin(a) * wr / 2), (0, -a, 0), b=.002)
        m.tube([W, W + Vector((0, -.16, .32))], .022, IRON, seg=8)

def spikes(m, pts, l=.14, r=.026, c=STEEL, d=(0, 0, 1)):
    ax = 'z'; f = d[2]
    for p in pts: m.lathe([(r * 1.45, -.012), (r * 1.45, .004), (r, .010), (r * .55, l * .55), (.001, l)], c, p, (0, 0, 0) if f > 0 else (0, math.pi, 0), seg=14, axis='z')
def bolts(m, pts, r=.010, c=STEEL, axis='z'):
    if m.lod: return
    for p in pts: m.cyl(r, r * .9, c, p, axis=axis, seg=6, b=r * .2)
def armor(m, w, h, p, r=(0, 0, 0), c=0x4a4d4e, t=.016):
    """Bolted steel plate with a rolled edge and stiffening ribs."""
    with m.at(p, r):
        k = min(w, h) * .14; m.plate([(-w / 2 + k, -h / 2), (w / 2 - k, -h / 2), (w / 2, -h / 2 + k), (w / 2, h / 2 - k), (w / 2 - k, h / 2), (-w / 2 + k, h / 2), (-w / 2, h / 2 - k), (-w / 2, -h / 2 + k)], t, mat(c, .52, .75), b=.004)
        n = max(2, int(w / .22)); bolts(m, [(x, s * (h / 2 - .028), t / 2 + .003) for s in (-1, 1) for x in np.linspace(-w / 2 + .05, w / 2 - .05, n)])
        m.box(w * .7, .018, .012, mat(c, .52, .75), (0, 0, t / 2 + .004), b=.004)
def exhaust(m, pts, r, c=CHROME, tip=True, per=6):
    """Pipe with a hollow, slightly flared tip."""
    m.tube(pts, r, c, seg=16, per=per, cap=False); a, b = Vector(pts[-2]), Vector(pts[-1]); d = (b - a).normalized()
    if tip: m.tube([b - d * .06, b, b + d * .012], [r * 1.05, r * 1.16, r * 1.20], c, seg=18, cap=False, straight=True); m.tube([b + d * .012, b - d * .05], [r * 1.14, r * .92], GAP, seg=18, cap=False, straight=True); m.tube([b - d * .05, b - d * .052], r * .95, GAP, seg=12, straight=True)
def spring(m, a, b, r=.05, wire=.008, turns=7, c=mat(0xc9281a, .35, .2), body=mat(0xe8c22e, .35, .3)):
    A, B = Vector(a), Vector(b); d = B - A; u = d.normalized().orthogonal().normalized(); w = d.normalized().cross(u); m.tube([A, B], r * .42, body, seg=10); m.tube([A + d * .5, B], r * .22, CHROME, seg=8); n = turns * (6 if m.lod else 12)
    m.tube([A + d * (.08 + .84 * i / n) + (u * math.cos(i / n * turns * TAU) + w * math.sin(i / n * turns * TAU)) * r for i in range(n + 1)], wire, c, seg=6, straight=True)
def underbody(m, front, rear, y, half, z0, z1, extra=None):
    """Floor pan ribs, ladder frame, axles, diff, prop shaft, tank. front/rear = dict(x, z, r)."""
    ax = [front, rear] + ([{**rear, 'z': extra}] if extra else [])
    for t in ax:
        m.tube([(-t['x'] + .10, t['r'], t['z']), (t['x'] - .10, t['r'], t['z'])], .045, IRON, seg=12)
        for s in m.sides(): m.tube([(t['x'] - .16, t['r'] + .02, t['z']), (t['x'] * .62, y + .10, t['z'] + .02)], .028, IRON, seg=8); m.lathe([(.07, -.03), (.10, 0), (.10, .10), (.07, .12)], IRON, (t['x'] - .20, t['r'], t['z']), seg=16, axis='x')
    for t in ax[1:]: m.sph(.15, IRON, (0, t['r'], t['z']), s=(1, .95, 1.1), seg=20)
    m.tube([(0, rear['r'], rear['z'] + .1), (0, y + .02, (front['z'] + rear['z']) / 2), (0, y + .06, front['z'] - .5)], .036, STEEL, seg=10, straight=True); m.cushion(.34, .26, .60, IRON, (0, y + .04, front['z'] - .35), k=.2, sub=1)
    for s in m.sides(): m.box(.07, .10, z1 - z0, IRON, (half * .45, y + .01, (z0 + z1) / 2), b=.01)
    if not m.lod:
        for z in np.arange(z0 + .3, z1 - .2, .45): m.box(half * .9, .05, .06, IRON, (0, y + .02, z), b=.008)
    m.cushion(half * .8, .16, .44, mat(0x4a4d50, .5, .7), (0, y + .02, rear['z'] - .5 if not extra else front['z'] - 1.4), k=.3, sub=1)
def jerry(m, p, r=(0, 0, 0), c=0x5b6b3a):
    C = mat(c, .5, .25)
    with m.at(p, r):
        m.box(.165, .44, .34, C, b=.035, seg=3)
        for s in (-1, 1): m.box(.176, .036, .36, C, (0, 0, 0), (s * .86, 0, 0), b=.010); 
        m.cyl(.032, .05, IRON, (0, .235, .10), seg=14)
        for x in (-.05, 0, .05): m.tube([(x, .215, -.12), (x, .27, -.08), (x, .27, .0), (x, .215, .045)], .010, C, seg=8, per=4)

# ---- vehicle assembly -------------------------------------------------------------------------------
@contextmanager
def relayer(m, name):
    """Everything built inside goes to layer `name` (wheels)."""
    old = m.slot; m.slot = lambda q: old(but(q, layer=name)); add = m.add
    def add2(bm, q, *a, **k): return add(bm, but(q, layer=name), *a, **k)
    m.add = add2
    try: yield
    finally: del m.slot, m.add
def finish(m, wheels, lod):
    """Body and wheels are occluded separately: wheels turn."""
    L = m.build()
    for n in ('wf', 'wr'): w = Model(m.name + '_w', None, lod); wheels(w); w.hard = {n: w.hard[n]}; L |= w.build(ground=None, reach=.25) # one at a time: both sit at the origin and would shade each other
    return L
def place(L, F, R, extra=None):
    o = {}
    for i, (n, t, z, s) in enumerate([(n, t, z, s) for n, t, zs in (('wf', F, [F['z']]), ('wr', R, [R['z']] + ([extra] if extra else []))) for z in zs for s in (1, -1)]): q = L[n]; k = np.array([s, 1, s]); o[f'w{i}'] = {**q, 'pos': q['pos'] * k + np.array([s * t['x'], t['r'], z]), 'nor': q['nor'] * k}
    return o
