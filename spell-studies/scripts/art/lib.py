"""A tiny pixel-art renderer. Shapes are drawn oversized, given a rounded surface, lit from the
upper left, then reduced to real pixels on a fixed colour ramp with ordered dithering."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, binary_dilation as dil

S = 4
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(s): return np.array([hexc(x) for x in s.split()], float)
RAMPS = {
    'ember': ramp('1c0a12 43121b 7a1f1d b8381f e2662a f6a044 ffe08a'),
    'tide': ramp('0a0f22 13244a 1f4374 2f6da0 4f9cc4 86cbdc d6f4ee'),
    'stone': ramp('14121a 2a2630 453f48 696060 938777 bcae94 e6dcc0'),
    'gale': ramp('0c1720 18323b 2a5557 45807a 74b1a0 abd9c3 ebfae6'),
    'verdant': ramp('0a140f 15291a 254625 3f6b2d 6a9739 a4c255 e4ec99'),
    'bone': ramp('1b1518 3a2e2f 65524b 95806a c2af8c e2d5b0 fbf6dc'),
    'echo': ramp('110c24 281b4a 472e78 6d4ba6 9a78cf c6aae8 f1e2ff'),
    'hollow': ramp('08040d 230a21 4e1238 852050 bf3f70 ea7f98 ffd3cf'),
    'wood': ramp('150d10 2c1a1a 4a2c25 6f4632 976647 bd8e65 e0bf95'),
    'iron': ramp('0d0f17 1e222e 353c4a 545e6c 7c8892 aab4b6 e2e8e0'),
    'gold': ramp('1d1010 432314 754318 a86d22 d59d38 f1cd68 fff4bd'),
    'paper': ramp('241c22 4d3f42 7d6a60 ab9780 d2c19f ece1c2 fffbe6'),
    'flesh': ramp('1a1420 38303f 5f5767 8b8590 b4afb2 d6d2cc f4f1e6'),
    'cloth': ramp('08080f 11121e 1d1f31 2d3047 434763 626784 8c91a8'),
    'ink': ramp('04040a 0a0b16 131526 1f233a 323852 515a75 8791a6'),
    'red': ramp('17070e 380d1a 641626 942330 c03f3f de7360 f6b795'),
    'silver': ramp('10131f 272e44 465272 7283a3 a4b5ca d0dde5 fbffff'),
    'amber': ramp('1e0d0a 4b1f0e 8a4312 c2721b e8a02f fccf62 fff3b4'),
    'null': ramp('050308 0d0813 181022 2a1a38 453055 6e527e a88fb4'),
    'moss': ramp('0c1212 18221d 27362a 3b5038 577049 7c935c aebb80'),
    'night': ramp('05060f 0a0d1c 10152b 18203e 243056 35466f 4e648a'),
    'fire': ramp('5a1214 a32a1a dd5a20 f99232 ffc552 ffe98e fffbe0'),
}
OUT = (7, 6, 14)

class C:
    def __init__(s, w, h=None):
        s.w, s.h = w, h or w
        s.rgb = np.zeros((s.h, s.w, 3)); s.a = np.zeros((s.h, s.w), bool); s.glowl = []
    # ---- masks (drawn at S times size) ----
    def _m(s): return Image.new('L', (s.w * S, s.h * S), 0)
    def mpoly(s, pts):
        m = s._m(); ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=1); return np.array(m, bool)
    def mell(s, x, y, rx, ry=None):
        ry = ry or rx; Y, X = np.mgrid[0:s.h * S, 0:s.w * S] / S + .5 / S
        return ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1
    def mline(s, pts, w0, w1=None):
        w1 = w0 if w1 is None else w1; pts = curve(pts); Y, X = np.mgrid[0:s.h * S, 0:s.w * S] / S + .5 / S
        m = np.zeros(X.shape, bool); n = len(pts) - 1
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy + 1e-9
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1); w = (w0 + (w1 - w0) * (i + t) / n) / 2
            m |= (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2 <= w * w
        return m
    def mrect(s, x, y, w, h): return s.mpoly([(x, y), (x + w - .01, y), (x + w - .01, y + h - .01), (x, y + h - .01)])
    # ---- paint a mask ----
    def paint(s, m, r, bev=3., lo=.0, hi=1., tex=None, sep=True, dith=.55, flat=False):
        r = RAMPS[r] if isinstance(r, str) else r
        d = edt(np.pad(m, 1))[1:-1, 1:-1] / S; b = max(bev, .4)
        q = np.clip(b - d, 0, b); hgt = blur(np.sqrt(np.maximum(b * b - q * q, 0)), .5 * S)
        gy, gx = np.gradient(hgt, 1 / S); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
        lum = np.clip((.52 * gx + .62 * gy) * nz * 1.0 + .58 * nz, 0, 1.1)
        if flat: lum = np.full(m.shape, .6)
        cov = down(m.astype(float)); al = cov >= .47
        lum = down(lum * m) / np.maximum(cov, .01)
        if tex is not None: Y, X = np.mgrid[0:s.h, 0:s.w]; lum = lum + tex(X, Y)
        lum = np.clip(lo + (hi - lo) * lum, 0, 1); n = len(r) - 1
        by = np.tile(BAYER, (s.h // 4 + 1, s.w // 4 + 1))[:s.h, :s.w]
        idx = np.clip(np.floor(lum * n + .5 + (by - .5) * dith), 0, n).astype(int)
        if sep:
            e = dil(al) & ~al & s.a; s.rgb[e] = s.rgb[e] * .42 + np.array(OUT) * .3
        s.rgb[al] = r[idx[al]]; s.a |= al
        return s
    def poly(s, pts, r, bev=3., **k): return s.paint(s.mpoly(pts), r, bev, **k)
    def ell(s, x, y, rx, ry=None, r='stone', bev=None, **k): return s.paint(s.mell(x, y, rx, ry), r, bev or max(rx, ry or rx), **k)
    def line(s, pts, w, r, w1=None, **k): return s.paint(s.mline(pts, w, w1), r, k.pop('bev', max(w, w1 or w) / 2), **k)
    def rect(s, x, y, w, h, r, bev=1.2, **k): return s.paint(s.mrect(x, y, w, h), r, bev, **k)
    def cut(s, m): al = down(m.astype(float)) >= .5; s.a &= ~al; s.rgb[al] = 0; return s
    def dark(s, m, k=.4): al = (down(m.astype(float)) >= .5) & s.a; s.rgb[al] = s.rgb[al] * k + np.array(OUT) * (1 - k) * .6; return s
    def px(s, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h:
            s.rgb[y, x] = col if not isinstance(col, str) else hexc(col); s.a[y, x] = True
        return s
    def eyes(s, x, y, gap, col='ffe08a', big=1):
        for sx in (-1, 1):
            for i in range(big):
                for j in range(big): s.px(x + sx * gap / 2 + i - (big - 1) / 2, y + j, col)
        s.glow(x - gap / 2, y, 2 + big, col, .55); s.glow(x + gap / 2, y, 2 + big, col, .55); return s
    def glow(s, x, y, r, col, a=.6):
        """Dithered light added to pixels that are already painted."""
        Y, X = np.mgrid[0:s.h, 0:s.w]; d = np.sqrt((X - x) ** 2 + (Y - y) ** 2) / r
        k = np.clip(1 - d, 0, 1) * a; by = np.tile(BAYER, (s.h // 4 + 1, s.w // 4 + 1))[:s.h, :s.w]
        k = np.floor(k * 5 + by) / 5; c = np.array(hexc(col) if isinstance(col, str) else col)
        s.rgb = np.where((s.a & (k > 0))[..., None], np.minimum(255, s.rgb * (1 - k[..., None] * .45) + c * k[..., None] * .8), s.rgb); return s
    def outline(s, col=OUT):
        e = dil(s.a) & ~s.a; s.rgb[e] = col; s.a |= e; return s
    def over(s, o, x=0, y=0):
        for j in range(o.h):
            for i in range(o.w):
                if o.a[j, i] and 0 <= y + j < s.h and 0 <= x + i < s.w: s.rgb[y + j, x + i] = o.rgb[j, i]; s.a[y + j, x + i] = True
        return s
    def img(s): return Image.fromarray(np.dstack([np.clip(s.rgb, 0, 255), s.a * 255]).astype('uint8'), 'RGBA')

def down(a): h, w = a.shape; return a.reshape(h // S, S, w // S, S).mean((1, 3))
def curve(pts, k=7):
    """Catmull-Rom through the points."""
    if len(pts) < 3: return pts
    p = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = (np.array(q, float) for q in p[i - 1:i + 3])
        for t in np.linspace(0, 1, k, endpoint=False): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(pts[-1])]
def noise(seed=0, k=2., amp=.2, sx=1.):
    g = np.random.default_rng(seed).random((200, 200)); g = blur(g, (k, k * sx)); g = (g - g.mean()) / (g.std() + 1e-9)
    return lambda X, Y: g[Y % 200, X % 200] * amp * .5
grain = lambda seed=0, amp=.25: noise(seed, .5, amp, 6)
vgrain = lambda seed=0, amp=.25: (lambda X, Y, g=noise(seed, .5, amp, 6): g(Y, X))
def folds(cx, f=1., amp=.22): return lambda X, Y: np.sin((X - cx) * f + np.sin(Y * .15) * .8) * amp
def bricks(w=6, h=3, amp=.3, seed=1):
    g = np.random.default_rng(seed).random((99, 99))
    def t(X, Y): row = Y // h; o = (X + (row % 2) * (w // 2)); return np.where((Y % h == 0) | (o % w == 0), -amp, (g[row % 99, (o // w) % 99] - .5) * amp * .8)
    return t
def star(x, y, n, r0, r1, rot=-np.pi / 2): return [(x + np.cos(rot + i * np.pi / n) * (r0 if i % 2 == 0 else r1), y + np.sin(rot + i * np.pi / n) * (r0 if i % 2 == 0 else r1)) for i in range(2 * n)]
def rot(pts, x, y, a): c, q = np.cos(a), np.sin(a); return [(x + (px - x) * c - (py - y) * q, y + (px - x) * q + (py - y) * c) for px, py in pts]
