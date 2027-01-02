# Names bent around the watch like the letters of a bezel: every outline is bent, not each letter turned.
# python3 ring.py goblin.woff2 kufam-900.woff2 out.js   (pip install uharfbuzz fonttools brotli)
import sys, io, math, json
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
lat, ara, out = sys.argv[1:4]
NAMES = {'lahda': ('LAHDA', 'لـحـظـة'), 'dqiqa': ('DQIQA', 'دقـيقـة'), 'saa': ('SAA', 'سـاعـة'), 'nhar': ('NHAR', 'نـهـار'), 'chhar': ('CHHAR', 'شـهــر')}
RI, RO = 1.27, 1.90  # inner and outer edge, in radii of the watch
def load(p):
    f = TTFont(p); f.flavor = None; b = io.BytesIO(); f.save(b); return f, hb.Font(hb.Face(b.getvalue()))
F = {'l': load(lat), 'a': load(ara)}
def run(k, s):
    f, h = F[k]; buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(h, buf, {'liga': False, 'dlig': False})
    gs, order, x, segs = f.getGlyphSet(), f.getGlyphOrder(), 0, []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        pen = DecomposingRecordingPen(gs); gs[order[i.codepoint]].draw(pen); ox, oy = x+p.x_offset, p.y_offset; cur = st = None
        P = lambda q: (q[0]+ox, q[1]+oy)
        for op, a in pen.value:
            if op == 'moveTo': cur = st = P(a[0]); segs.append(('M', cur))
            elif op == 'lineTo': segs.append(('L', cur, P(a[0]))); cur = P(a[0])
            elif op == 'qCurveTo':
                pts = [P(q) for q in a]
                for j in range(len(pts)-1):
                    e = pts[j+1] if j == len(pts)-2 else ((pts[j][0]+pts[j+1][0])/2, (pts[j][1]+pts[j+1][1])/2); segs.append(('Q', cur, pts[j], e)); cur = e
            elif op == 'curveTo': c = [P(q) for q in a]; segs.append(('C', cur, *c)); cur = c[2]
            elif op in ('closePath', 'endPath'):
                if cur != st: segs.append(('L', cur, st))
                segs.append(('Z',)); cur = st
        x += p.x_advance
    return segs, x
def bez(s, t):
    if s[0] == 'L': a, b = s[1:]; return tuple(a[i]*(1-t)+b[i]*t for i in (0, 1))
    if s[0] == 'Q': a, b, c = s[1:]; return tuple(a[i]*(1-t)**2+2*b[i]*t*(1-t)+c[i]*t*t for i in (0, 1))
    a, b, c, d = s[1:]; return tuple(a[i]*(1-t)**3+3*b[i]*t*(1-t)**2+3*c[i]*t*t*(1-t)+d[i]*t**3 for i in (0, 1))
def bend(k, s, maxdeg, fat=1.):
    segs, _ = run(k, s); pts = [q for g in segs for q in g[1:] ]; X = [p[0] for p in pts]; Y = [p[1] for p in pts]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y)
    if k == 'l': y0, y1 = 0, max(Y)  # the tail of the Q goes below the line
    R0, R1 = (RI, RO) if k == 'l' else (1.40, 2.04); sc = (R1-R0)/(y1-y0); rm = (R0+R1)/2; deg = min(maxdeg, math.degrees((x1-x0)*sc*fat/rm)); half = math.radians(deg)/2
    def w(p): a = -half+2*half*(p[0]-x0)/(x1-x0); r = R0+(p[1]-y0)*sc; return r*math.sin(a)*100, -r*math.cos(a)*100
    d = ''; f = lambda p: f'{p[0]:.1f} {p[1]:.1f}'
    for g in segs:
        if g[0] == 'M': d += 'M'+f(w(g[1]))
        elif g[0] == 'Z': d += 'Z'
        else:
            n = max(1, math.ceil(math.dist(g[1], g[-1])/((x1-x0)/26)))
            for i in range(n):  # short pieces, each one a curve through its own middle
                a, m, b = w(bez(g, i/n)), w(bez(g, (i+.5)/n)), w(bez(g, (i+1)/n)); c = (2*m[0]-(a[0]+b[0])/2, 2*m[1]-(a[1]+b[1])/2); d += f'Q{f(c)} {f(b)}'
    return d, round(deg, 1)
R = {}
for i, (l, a) in NAMES.items(): R[i] = {'n': bend('l', l, 84)[0], 'w': bend('l', l, 128)[0], 'an': bend('a', a, 86, 1.22)[0], 'aw': bend('a', a, 126, 1.34)[0]}; print(i, bend('l', l, 84)[1], bend('l', l, 128)[1], bend('a', a, 126, 1.34)[1])
open(out, 'w').write('// The names of the watches, bent like the letters of a bezel. n: phone, w: wide screen, a: Arabic. Unit: a hundredth of the radius of the watch.\nexport const RING = '+json.dumps(R, separators=(',', ':'))+';\n')
