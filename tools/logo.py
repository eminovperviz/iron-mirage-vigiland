"""python tools/logo.py - draws the logo and the icon: docs/logo.svg and docs/icon.svg (needs fonttools and brotli).
index.html holds the same drawing as symbol #logo, index.html and pad.html the icon of the tab; the icon of the iPhone app and assets/ui/cover.jpg are pictures of them.
The A of GRAVE is a road to the horizon. At its end stands an aircraft that went in nose first: hull and tailplane make the cross on the grave."""
import math, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); INK, STEEL, CREAM, AMBER = '#10181a', '#2b3c40', '#ecd6a4', '#f2b33c'

def wreck(x0, y0, k, lean=7, yaw=24, long=9.2):
    """Four outlines (hull, tailplane, fin, painted tip of the fin), the foot at x0, y0. In metres: x along the tailplane, z along the fin, u from the tip of the tail down to the ground; turned by yaw round its own axis."""
    c, n, cy, sy = (f(math.radians(a)) for a in (lean, yaw) for f in (math.cos, math.sin)); q = lambda P: [(x0 + ((x * cy + z * sy) * c + (long - u) * n) * k, y0 - ((long - u) * c - (x * cy + z * sy) * n) * k) for x, z, u in P]
    r = lambda u: (.18 + .80 * (min(u, 7.5) / 7.5) ** .8 + .06 * max(0, u - 7.5)) / cy; us = [0, .5, 1.2, 2.2, 3.4, 4.8, 6.4, 8, long]
    return [q(P) for P in ([(-r(u), 0, u) for u in us] + [(r(u), 0, u) for u in us[::-1]], [(0, 0, 4.1), (-4.7, 0, 2.15), (-5.0, 0, 1.75), (-4.9, 0, 1.05), (0, 0, 1.35), (4.9, 0, 1.05), (5.0, 0, 1.75), (4.7, 0, 2.15)],
        [(0, 0, 5.3), (0, 1.4, 4.2), (0, 4.6, 1.25), (0, 4.75, .75), (0, 4.6, .12), (0, 0, .75)], [(0, 3.55, 2.22), (0, 4.6, 1.25), (0, 4.75, .75), (0, 4.6, .12), (0, 3.55, .27)])]

num = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
def path(fill, *shapes): # every outline the same way round, so that parts of one path may overlap
    turn = lambda P: P[::-1] if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0 else P
    return f'<path d="{"".join("M" + "L".join(f"{num(a)} {num(b)}" for a, b in turn(P)) + "Z" for P in shapes)}" fill="{fill}"/>'
def plane(*at): hull, tail, fin, tip = wreck(*at); return path(INK, hull, tail) + '\n' + path(STEEL, fin) + '\n' + path(CREAM, tip)

def logo(): # 800 x 396
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = TTFont(os.path.join(ROOT, 'fonts/racing-sans-one-latin-400-normal.woff2')); G, C = f.getGlyphSet(), f.getBestCmap(); K = {'RO': -14, 'OA': -44, 'AD': -10, 'GR': -4, 'RA': -26, 'AV': -96, 'VE': -30} # the font brings no kerning
    def word(t, x, y, s, road=None):
        pen = SVGPathPen(G, num)
        for i, c in enumerate(t):
            if i == road: at = x
            else: G[C[ord(c)]].draw(TransformPen(pen, (s / 1000, 0, 0, -s / 1000, x, y)))
            x += (G[C[ord(c)]].width + K.get(t[i:i + 2], 0)) * s / 1000
        return pen.getCommands() if road is None else (pen.getCommands(), at)
    top = word('ROAD', 16, 156, 212); low, x = word('GRAVE', 22, 354, 270, 2); k = .27
    at = lambda t, h: (x + (-47 + 601 * t + (295 - 364 * t) * h) * k, 354 - 635 * h * k) # a place on the A: t across its foot, h up to its flat top
    leg = path('', [at(0, 0), at(0, 1), at(1, 1), at(1, 0)]).split('"')[1]
    return f'''<circle cx="660" cy="150" r="134" fill="url(#lgS)" mask="url(#lmS)"/>
{plane(658, 186, 17.8)}
<g stroke="{INK}" stroke-width="13" paint-order="stroke" stroke-linejoin="round">
<path d="{top}" fill="url(#lgR)"/>
<path d="{low}{leg}" fill="url(#lgG)"/>
</g>
{path(INK, [at(.2, 0), at(.235, .9), at(.765, .9), at(.8, 0)])}
{path(AMBER, *([at(.452, a), at(.445, b), at(.555, b), at(.548, a)] for a, b in ((0, .19), (.31, .475), (.565, .685), (.755, .835))))}'''
fade = lambda n, a, b: f'<linearGradient id="{n}" gradientUnits="userSpaceOnUse" x1="0" y1="{a}" x2="0" y2="{b}"><stop offset="0" stop-color="#fff6dd"/><stop offset=".62" stop-color="{CREAM}"/><stop offset="1" stop-color="#d9a75a"/></linearGradient>'
DEFS = f'''{fade('lgR', 21, 156)}
{fade('lgG', 182, 356)}
<linearGradient id="lgS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2602f"/><stop offset="1" stop-color="#a92a18"/></linearGradient>
<mask id="lmS"><rect width="800" height="396" fill="#fff"/><g fill="#000">{''.join(f'<rect y="{y}" width="800" height="{h}"/>' for y, h in ((112, 4), (129, 6), (146, 8), (164, 10), (184, 13)))}</g></mask>'''

def icon(sky=CREAM, sun='#c5431f'): # 64 x 64, square: whoever shows it rounds the corners
    return f'''<path d="M0 0H64V64H0Z" fill="{sky}"/>
<circle cx="32" cy="31" r="22" fill="{sun}"/>
{plane(30.4, 47.5, 3.75)}
<path d="M0 47H64V64H0Z" fill="{INK}"/>
{path(AMBER, [(30.6, 49), (33.4, 49), (33.9, 52.5), (30.1, 52.5)], [(29.7, 55.5), (34.3, 55.5), (35.3, 64), (28.7, 64)])}'''

if __name__ == '__main__':
    svg = lambda n, w, h, s: open(os.path.join(ROOT, 'docs', n), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n{s}\n</svg>\n')
    svg('logo.svg', 800, 396, f'<defs>\n{DEFS}\n</defs>\n{logo()}'); svg('icon.svg', 64, 64, '''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3d6"/><stop offset=".5" stop-color="#ecd6a4"/><stop offset="1" stop-color="#d9a75a"/></linearGradient>
<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ea6a34"/><stop offset="1" stop-color="#b02c18"/></linearGradient>
</defs>
''' + icon('url(#sky)', 'url(#sun)'))
