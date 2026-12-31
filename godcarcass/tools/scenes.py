"""Backdrops: a far wall, a middle layer with gaps, and a floor strip for each zone.

Far and middle layers are 512 wide and wrap, so they can scroll at different speeds.
"""
from sculpt import *

TAU = np.pi * 2
SW, SH, FH = 512, 330, 76
NOLINE = dict(innerline=6)


def wrap(s, w=SW):
    """Repeat whatever crosses the left or right edge so the layer tiles."""
    for p in list(s.p):
        for d in (-w, w):
            c = p.c[0] + d
            if abs(c) - p.r - 4 < w / 2:
                fn = p.fn
                off = v(d, 0, 0)
                q = Prim(lambda P, fn=fn, off=off: fn(P - off), p.mat, p.k, p.op, p.anchor + off, p.c + off, p.r)
                s.p.append(q)
    return s


def draw(s, w, h, oy=0, **kw):
    """Render in vertical strips, testing only the shapes that can touch each strip."""
    out = Image.new('RGBA', (w, h))
    st = 32
    allp = s.p
    for x in range(0, w, st):
        lo, hi = x - 2 - w / 2, x + st + 2 - w / 2
        for y in range(0, h, 66):
            t = Sculpt()
            yl, yh = h - y - 66 - oy - 3, h - y - oy + 3
            t.p = [p for p in allp if p.c[0] + p.r + p.k + 9 > lo and p.c[0] - p.r - p.k - 9 < hi and p.c[1] + p.r + p.k + 9 > yl and p.c[1] - p.r - p.k - 9 < yh]
            if not t.p:
                continue
            hh = min(66, h - y)
            im = t.render(st + 4, hh + 4, -(lo), oy - (h - y - hh) + 2, zr=80, steps=46, **kw)
            out.paste(im.crop((2, 2, st + 2, hh + 2)), (x, y))
    return out


def grade(im, fog, amt, sky=None, glow=None, sat=1.):
    """Sink a layer into the air: mix toward fog, more so the higher it gets, over an optional sky gradient."""
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    Y, X = np.mgrid[0:h, 0:w]
    bay = BAYER[Y % 4, X % 4]
    f = np.array(rgb(fog), float)
    k = amt if np.isscalar(amt) else amt[0] + (amt[1] - amt[0]) * (Y / h)
    k = np.clip(np.floor((k + bay * .10) * 10) / 10, 0, 1)
    g = a[..., :3].mean(2, keepdims=True)
    c = g + (a[..., :3] - g) * sat
    c = c * (1 - k[..., None]) + f * k[..., None]
    al = a[..., 3:] / 255
    if sky is not None:
        cs = np.array([rgb(q) for q in sky], float)
        t = np.clip(Y / h * (len(cs) - 1) + bay * .55, 0, len(cs) - 1.001)
        i = np.round(t).astype(int)
        base = cs[i]
        c = c * al + base * (1 - al)
        al = np.ones_like(al)
    if glow:
        for gx, gy, r, col, s in glow:
            for ox in (-w, 0, w):
                d = np.hypot(X - gx - ox, (Y - gy))
                q = np.clip(1 - d / r, 0, 1) ** 1.6 * s
                q = np.floor((q + bay * .07) * 9) / 9
                q = np.clip(q, 0, 1)[..., None]
                c = c + (np.array(rgb(col)) - c) * q * .8
    res = np.dstack([np.clip(c, 0, 255), al * 255]).astype(np.uint8)
    return Image.fromarray(res)


def floor(mat, seed, deco=None, fog='1a0e18', bump=5., pebble=None):
    s = Sculpt()
    r = np.random.RandomState(seed)
    s.box((0, 14, -30), (300, 46, 40), mat, rnd=3)
    for i in range(34):
        x = -256 + i * 512 / 34 + r.rand() * 6
        y = 8 + r.rand() * 46
        s.ball((x, y, 8), (10 + r.rand() * 16, 4 + r.rand() * 4, bump), pebble or mat, 4)
    for i in range(12):
        x = -256 + i * 512 / 12 + r.rand() * 14
        s.ball((x, 59, -6), (22 + r.rand() * 14, 4 + r.rand() * 2.4, 14), mat, 5)
    if deco:
        deco(s, r)
    wrap(s)
    im = draw(s, SW, FH, 2, ambient=.2, rimcol='000000')
    a = np.asarray(im).astype(float)
    Y = np.mgrid[0:FH, 0:SW][0]
    k = np.clip(.08 + (Y / FH) * .75 + BAYER[Y % 4, np.mgrid[0:FH, 0:SW][1] % 4] * .1, 0, 1)
    k = np.floor(k * 10) / 10
    a[..., :3] = a[..., :3] * (1 - k[..., None]) + np.array(rgb(fog)) * k[..., None]
    return Image.fromarray(a.astype(np.uint8))


def z_ribs():
    r = np.random.RandomState(1)
    f = Sculpt()
    for i in range(9):      # spine overhead
        x = -256 + i * 57
        f.ball((x, 300, -10), (25, 17, 18), 'oldbone', 6)
        f.limb((x, 296, 4), (x - 6, 262, 12), 8, 4, 'oldbone', 5)
        for q in (0, 1):
            xx = x + q * 26
            f.curve([(xx, 296, -12), (xx + 16, 230, -4 + q * 6), (xx + 13, 140, 4), (xx - 7, 50, 2), (xx - 16, 0, -4)], [8, 9.4, 10, 8.6, 7], 'oldbone' if q else 'bone', 3)
    for i in range(16):
        x = -250 + i * 32 + r.rand() * 10
        f.curve([(x, 250 - r.rand() * 40, -8), (x + 14, 160 - r.rand() * 40, -14), (x - 6 + r.rand() * 20, 60, -10)], [3, 1.6, 3], 'gore', 2)
    f.box((0, 100, -50), (300, 200, 16), 'gore', rnd=1)
    m = Sculpt()
    for x, hh in ((-190, 330), (40, 330)):
        m.curve([(x - 30, 330, 0), (x + 12, 250, 8), (x + 22, 150, 12), (x + 4, 60, 8), (x - 10, 0, 4)], [15, 17, 18, 16, 19], 'bone', 3)
        for y in (96, 104, 112):
            m.ring((x + 14, y, 10), 17.5, 2.4, 'leather', tilt=1.35)
        m.ball((x + 14, 90, 28), (7, 8, 6), 'bone')
        m.ball((x + 11, 91, 34), 2, 'ink')
        m.ball((x + 17, 91, 34), 2, 'ink')
    for x, y in ((-100, 60), (-88, 60), (-110, 60), (150, 60), (164, 60), (176, 60)):
        h = 10 + (x * 7 % 13)
        m.limb((x, y - 8, 10), (x, y + h, 10), 5, 4.4, 'paper')
        m.ball((x, y + h + 7, 10), (2.6, 5.4, 2.6), 'soul')
    m.curve([(-120, 330, 0), (-60, 292, 4), (0, 300, 4), (70, 284, 4), (130, 330, 0)], [2.6, 2.2, 2.2, 2.2, 2.6], 'leather', 0)
    for x, y in ((-60, 292), (0, 300), (70, 284)):
        m.limb((x, y, 5), (x, y - 26, 5), 1, 1, 'leather')
        m.ball((x, y - 32, 6), (6, 7, 6), 'bone')
        m.ball((x - 2.4, y - 32, 12), 1.7, 'ink')
        m.ball((x + 2.4, y - 32, 12), 1.7, 'ink')

    def deco(s, r):
        for i in range(13):
            x, y = -250 + i * 39 + r.rand() * 12, 14 + r.rand() * 38
            if i % 3 == 0:
                s.ball((x, y, 14), (7, 6.4, 6), 'bone')
                s.ball((x - 2.6, y, 20), 1.8, 'ink')
                s.ball((x + 2.6, y, 20), 1.8, 'ink')
            else:
                a = r.rand() * 3
                s.limb((x, y, 13), (x + 16 * np.cos(a), y + 6 * np.sin(a), 13), 2, 2, 'bone')
                s.ball((x + 16 * np.cos(a), y + 6 * np.sin(a), 13), 3, 'bone')
    return f, m, dict(sky=['2a1020', '3a1626', '4a1c2a'], fog='2b1222', glow=[(152, 246, 80, '4fd0b0', .34), (415, 246, 80, '4fd0b0', .34)]), floor('oldbone', 3, deco, '1a0c16', pebble='leather'), 'ffb27a'


def z_lungs():
    r = np.random.RandomState(2)
    f = Sculpt()
    f.box((0, 160, -50), (300, 220, 20), 'violet', rnd=1)
    for i in range(120):
        x, y = -256 + r.rand() * 512, r.rand() * 330
        f.ball((x, y, -24 + r.rand() * 10), 13 + r.rand() * 13, 'lung', 3)
    m = Sculpt()

    def branch(x, y, a, L, w, d):
        x2, y2 = x + np.cos(a) * L, y + np.sin(a) * L
        m.limb((x, y, 4), (x2, y2, 4), w, w * .74, 'paleflesh', 3)
        n = int(L / 9)
        for i in range(n):
            u = (i + .5) / n
            m.ring((x + (x2 - x) * u, y + (y2 - y) * u, 4), w * (1 - .26 * u) + .3, 1.5, 'lung', tilt=1.3, rot=a - np.pi / 2)
        if d:
            branch(x2, y2, a - .35 - r.rand() * .35, L * .68, w * .7, d - 1)
            branch(x2, y2, a + .35 + r.rand() * .35, L * .68, w * .7, d - 1)
        else:
            for i in range(6):
                m.ball((x2 + r.rand() * 20 - 10, y2 + r.rand() * 18 - 9, 6 + r.rand() * 8), 6 + r.rand() * 3, 'lung', 1)
    branch(-150, 340, -1.45, 74, 15, 2)
    branch(110, 345, -1.75, 60, 13, 2)
    for i in range(3):
        x = [-210, 10, 205][i]
        m.curve([(x, 40, 0), (x + 7, 80, 2), (x - 3, 118 + i * 8, 3)], [15, 9, 6], 'lung', 3)
        m.ball((x - 3, 126 + i * 8, 4), 11, 'glass')
        m.ball((x - 3, 126 + i * 8, 8), 8, 'soul')

    def deco(s, r):
        for i in range(60):
            x, y = -256 + i * 8.6, 6 + r.rand() * 52
            s.limb((x, y, 12), (x + 2 + r.rand() * 4, y + 7 + r.rand() * 6, 14), 1.4, .5, 'paleflesh')
    return f, m, dict(sky=['1c1238', '2a1a4a', '3a2456'], fog='1e1840', glow=[(43, 200, 70, '7af0d0', .4), (263, 190, 70, '7af0d0', .4), (458, 182, 70, '7af0d0', .4)]), floor('lung', 4, deco, '140e2a'), '9af4dc'


def z_gut():
    r = np.random.RandomState(3)
    f = Sculpt()
    f.box((0, 160, -50), (300, 220, 20), 'gore', rnd=1)
    for j in range(8):
        y = 20 + j * 44
        pts = [(-300 + i * 512 / 12, y + 9 * np.sin(i / 12 * TAU * 2 + j * 1.3), -22) for i in range(15)]
        f.curve(pts, [19 + 3 * np.sin(i * 1.7 + j) if 0 < i < 14 else 19 for i in range(15)], 'flesh', 3)
        for i in range(12):
            x = -256 + i * 42.7 + j * 11
            f.ball((x, y - 14, -8), (5, 9, 5), 'flesh', 3)
    m = Sculpt()
    for i in range(11):
        x = -240 + i * 47 + r.rand() * 12
        L = 40 + r.rand() * 80
        if i in (3, 4, 8):
            L *= .4
        m.curve([(x, 345, 0), (x + 5, 330 - L * .5, 3), (x - 2, 330 - L, 4)], [15, 11, 8], 'flesh', 4)
        m.ball((x - 2, 326 - L, 6), (9, 10, 8), 'paleflesh', 3)
        m.limb((x - 2, 316 - L, 9), (x - 2, 306 - L, 9), 2.4, 3.4, 'acid')
    for x in (-150, 100):     # acid pustules on stalks, and something half digested
        m.ball((x, 58, 0), (34, 26, 16), 'bile', 4)
        for i in range(5):
            m.ball((x - 22 + i * 11, 74 + (i % 2) * 9, 10), 7 + (i % 3) * 2, 'acid' if i % 2 else 'bile', 2)
    m.ball((205, 66, 4), (20, 19, 16), 'oldbone')
    m.ball((197, 65, 18), 5, 'ink')
    m.ball((211, 65, 18), 5, 'ink')
    m.limb((-40, 50, 4), (-20, 150, 0), 4, 3, 'wood')
    m.limb((-46, 120, 4), (-4, 132, 2), 3, 3, 'wood')
    m.poly([(-44, 118), (-8, 128), (-12, 84), (-24, 92), (-34, 76)], 0, 1.4, 'redcloth')

    def deco(s, r):
        for i in range(9):
            x, y = -240 + i * 57, 14 + r.rand() * 34
            s.ball((x, y, 11), (20, 5.4, 5), 'acid', 1)
            s.ball((x + 6, y + 1, 15), 3.4, 'acid')
    return f, m, dict(sky=['20140e', '2c2010', '3a2c12'], fog='1c1c12', glow=[(106, 250, 90, 'a8e02c', .36), (356, 250, 90, 'a8e02c', .36)]), floor('flesh', 5, deco, '16120a'), 'd6f06a'


def z_marrow():
    r = np.random.RandomState(4)
    f = Sculpt()
    f.box((0, 160, -60), (300, 220, 16), 'ember', rnd=1)
    P = []
    for j in range(8):
        for i in range(9):
            P.append((-256 + (i + (j % 2) * .5) * 512 / 9 + r.rand() * 22 - 11, -10 + j * 50 + r.rand() * 20 - 10))
    P = np.array(P)
    for i, p in enumerate(P):
        d = P - p
        d[:, 0] = (d[:, 0] + 256) % 512 - 256
        for k in np.argsort((d ** 2).sum(1))[1:5]:
            z = -24 + (i % 3) * 7
            f.limb((*p, z), (p[0] + d[k][0], p[1] + d[k][1], z), 9.4, 8, 'marrow' if i % 4 else 'oldbone', 7)
    m = Sculpt()
    for x in (-180, 90):
        m.box((x, 160, 0), (17, 190, 16), 'darksteel', rnd=3)
        for y in range(70, 330, 44):
            m.box((x, y, 4), (21, 5, 18), 'darksteel', rnd=2)
            m.ball((x - 14, y, 22), 2.4, 'gold')
            m.ball((x + 14, y, 22), 2.4, 'gold')
        m.ball((x, 118, 14), (9, 13, 10), 'ink')
        m.ball((x, 116, 18), (6, 10, 8), 'ember')
    for cx in (-60, 200):
        for i in range(9 + (cx > 0) * 3):
            y = 330 - i * 15
            m.ring((cx, y, 4), 6, 2, 'darksteel', squash=1.4, tilt=(i % 2) * 1.2)
        yb = 330 - (9 + (cx > 0) * 3) * 15
        m.limb((cx, yb, 4), (cx, yb - 6, 4), 3, 3, 'steel')
        m.ball((cx, yb - 28, 4), (24, 20, 18), 'darksteel')
        m.ball((cx, yb - 18, 6), (20, 6, 17), 'ember')
        m.limb((cx + 12, yb - 32, 18), (cx + 13, yb - 62, 18), 2.4, 1.6, 'ember')

    def deco(s, r):
        for i in range(8):
            x = -256 + i * 64
            s.box((x + 32, 30, 0), (30, 24, 12), 'darksteel', rnd=2)
            for dx in (6, 58):
                s.ball((x + dx, 48, 13), 2, 'gold')
        for i in range(7):
            x = -250 + i * 74
            s.curve([(x, 10, 13), (x + 14, 22, 13), (x + 10, 36, 13), (x + 26, 50, 13)], [2, 2.4, 1.8, 1], 'ember')
    return f, m, dict(sky=['3a1410', '6a2412', '8a3414'], fog='2c0f16', glow=[(76, 214, 80, 'ffa03c', .42), (346, 214, 80, 'ffa03c', .42), (196, 160, 60, 'ff8a2c', .3), (456, 200, 60, 'ff8a2c', .3)]), floor('marrow', 6, deco, '1c0810'), 'ffc060'


def z_heart():
    r = np.random.RandomState(5)
    f = Sculpt()
    f.box((0, 160, -54), (300, 220, 20), 'gore', rnd=1)
    for i in range(34):
        x = -256 + i * 15.1
        q = 26 * np.sin(i * .9)
        f.curve([(x, 345, -26), (x + q, 230, -20), (x - q * .5, 120, -20), (x + q * .4, -10, -26)], [10, 9, 10, 11], 'flesh' if i % 3 else 'gore', 3)
    m = Sculpt()
    for x, w in ((-170, 25), (70, 30)):
        m.curve([(x - 34, 350, -4), (x - 5, 270, 0), (x + 10, 180, 2), (x - 3, 90, 2), (x - 12, 20, 0)], [w, w * .9, w * .8, w * .9, w * 1.2], 'gore', 4)
        m.curve([(x + 5, 215, 16), (x + 42, 176, 10), (x + 66, 196, 0), (x + 96, 176, -8)], [10, 8, 6, 4], 'violet', 4)
        for y in (140, 240):
            m.ring((x + 3, y, 2), w * .84, 4, 'gold', tilt=1.35)
            for q in (-1, 0, 1):
                m.ball((x + 3 + q * w * .6, y, w * .8), 3, 'ruby')
        m.curve([(x + 8, 200, w * .75), (x - 6, 170, w * .85), (x + 8, 130, w * .8), (x - 4, 80, w * .85)], [2.4, 3, 2.4, 2], 'ruby', 1)
    for i in range(9):     # heartstrings
        x = -70 + i * 13
        m.limb((x, 335, -6), (x * .55 + 10, 70, -6), 1.6, 2.6, 'paleflesh')
    m.ball((2, 64, -4), (40, 15, 14), 'flesh', 5)
    for x in (-250, 178):
        m.limb((x, 50, 6), (x + 22, 120, 6), 3.6, 5.4, 'gold')
        m.ball((x + 24, 125, 6), (12, 6, 10), 'gold')

    def deco(s, r):
        for i in range(7):
            x = -250 + i * 73
            s.curve([(x, 12, 11), (x + 24, 24, 13), (x + 20, 40, 13), (x + 48, 50, 11)], [3.4, 4, 3.4, 2], 'ruby', 2)
    return f, m, dict(sky=['3a0a18', '5a1020', '6a1424'], fog='2a0818', glow=[(256, 130, 150, 'ff5a3c', .34)]), floor('gore', 7, deco, '1a0410'), 'ff8a6a'


def z_skull():
    r = np.random.RandomState(6)
    f = Sculpt()
    f.box((0, 160, -60), (300, 220, 16), 'black', rnd=1)
    for i in range(70):
        x, y = -256 + r.rand() * 512, 40 + r.rand() * 280
        a = r.rand() * 3
        f.curve([(x - 18 * np.cos(a), y - 14 * np.sin(a), -40), (x + 8 * np.sin(a), y + 6, -34), (x + 18 * np.cos(a), y + 14 * np.sin(a), -40)], [9, 10, 9], 'mind', 1)
    for x in (-130, 120):       # sockets: windows on the stars
        f.ball((x, 205, -30), (62, 54, 30), 'oldbone', 4)
        f.ball((x, 205, -4), (47, 40, 40), 'ink', 0, '-')
        f.ball((x, 205, -34), (48, 41, 10), 'ink')
        for i in range(26):
            a, q = r.rand() * TAU, r.rand() ** .5
            f.ball((x + np.cos(a) * 42 * q, 205 + np.sin(a) * 35 * q, -23), .8 + r.rand() * .9, 'white' if i % 3 else 'pink')
    m = Sculpt()

    def dend(x, y, a, L, w, d):
        pts = [(x, y, 0)]
        for i in range(3):
            a += r.rand() * .7 - .35
            x, y = x + np.cos(a) * L / 3, y + np.sin(a) * L / 3
            pts.append((x, y, r.rand() * 8))
        m.curve(pts, [w, w * .85, w * .72, w * .6], 'violet', 2)
        if d:
            for q in (-.6, .5):
                dend(x, y, a + q + r.rand() * .3, L * .7, w * .58, d - 1)
        else:
            m.ball((x, y, 4), 3.4, 'pink')
    for x, y, a in ((-200, 40, 1.4), (20, 345, -1.4), (200, 40, 1.8), (-110, 345, -1.9)):
        dend(x, y, a, 96, 10, 2)
        m.ball((x, y + (12 if y < 100 else -8), 2), (20, 16, 14), 'mind', 4)

    def deco(s, r):
        for i in range(44):
            x, y = -256 + i * 11.8, 8 + r.rand() * 46
            a = r.rand() * 3
            s.curve([(x - 8 * np.cos(a), y - 4 * np.sin(a), 9), (x, y + 2, 11), (x + 8 * np.cos(a), y + 4 * np.sin(a), 9)], [4, 4.4, 4], 'mind', .6)
    return f, m, dict(sky=['0e0a24', '1a1236', '281a4a'], fog='150f30', glow=[(126, 125, 110, '9a7aff', .3), (376, 125, 110, 'ff8ad0', .28)]), floor('mind', 8, deco, '0e0a20'), 'e0b0ff'


def z_camp():
    """Outside the wound: the body on the horizon, a sky that has no opinion."""
    r = np.random.RandomState(7)
    f = Sculpt()
    f.ball((20, 92, -50), (330, 40, 30), 'flesh', 0)
    for i in range(8):
        x = -170 + i * 43
        h = 120 + 60 * np.sin((i + .6) / 8 * np.pi)
        f.curve([(x + 50, 80, -40), (x + 38, 80 + h * .55, -34), (x + 8, 80 + h, -30), (x - 26, 80 + h * 1.08, -28)], [10, 9, 6.4, 2], 'oldbone', 3)
    f.ball((-205, 120, -36), (54, 47, 34), 'oldbone', 4)
    f.ball((-222, 88, -22), (32, 24, 26), 'oldbone', 9)
    f.ball((-220, 124, 2), (13, 12, 20), 'ink', 0, '-')
    f.ball((-220, 124, -16), (13, 12, 8), 'ink')
    f.ball((-186, 126, 2), (12, 12, 20), 'ink', 0, '-')
    f.ball((-186, 126, -16), (12, 12, 8), 'ink')
    f.ball((-186, 126, -7), 3, 'ichor')
    f.limb((-215, 100, 2), (-212, 107, 0), 3, 2, 'ink')
    for i in range(6):
        f.limb((-243 + i * 9, 82, -1), (-243 + i * 9, 73, -2), 3.2, 2, 'bone')
    m = Sculpt()
    for x, mt, z in ((-128, 'redcloth', 0), (176, 'cloth', -6)):
        m.poly([(x - 58, 42), (x, 138), (x + 58, 42)], z, 16, mt, bevel=11)
        m.poly([(x - 16, 42), (x + 2, 104), (x + 20, 42)], z + 16, 3, 'ink')
        m.poly([(x - 16, 42), (x + 2, 104), (x - 5, 42)], z + 18, 2, mt)
        m.limb((x, 134, z), (x, 156, z), 2, 1.6, 'wood')
        m.poly([(x, 156), (x + 26, 150), (x, 144)], z, 1, 'gold', bevel=.5)
        for q in (-1, 1):
            m.limb((x + q * 34, 90, z + 6), (x + q * 76, 44, z + 6), .9, .9, 'leather')
    m.box((40, 56, 0), (24, 14, 13), 'wood', rnd=2)
    m.box((40, 72, 0), (26, 3.4, 15), 'wood', rnd=1)
    m.ball((32, 81, 4), (7, 7, 7), 'gold')
    m.ball((48, 79, 4), (6, 5, 6), 'ruby')
    m.box((76, 52, 4), (13, 10, 10), 'wood', rot=.1, rnd=1)
    for x in (-218, 96):
        m.limb((x, 40, 4), (x, 124, 4), 2.6, 2.2, 'wood')
        m.limb((x, 120, 4), (x + 15, 122, 4), 2, 1.6, 'wood')
        m.limb((x + 14, 122, 4), (x + 14, 114, 4), .8, .8, 'brass')
        m.box((x + 14, 105, 4), (6, 8, 6), 'ichor', rnd=2)
        m.box((x + 14, 114, 4), (8, 2, 8), 'brass')
        m.box((x + 14, 96, 4), (8, 2, 8), 'brass')

    def deco(s, r):
        for i in range(12):
            s.ball((-250 + i * 43, 14 + r.rand() * 34, 10), (6, 4, 4), 'darksteel')
    return f, m, dict(sky=['0a0c22', '101434', '1c1c46', '3a2452', '6a3052', 'a04a48', 'd07a4a'], fog='2a1c3e', glow=[(140, 225, 60, 'ffb03c', .3)]), floor('leather', 9, deco, '120a18'), 'ffc080'


SCENES = dict(ribs=z_ribs, lungs=z_lungs, gut=z_gut, marrow=z_marrow, heart=z_heart, skull=z_skull, camp=z_camp)


def make(name):
    f, m, g, fl, rim = SCENES[name]()
    far = grade(draw(wrap(f), SW, SH, rimcol='000000', ambient=.16, innerline=5), g['fog'], (.66, .42) if name != 'camp' else (.34, .5), sky=g['sky'], glow=g['glow'], sat=.9)
    if name == 'camp':      # stars
        a = np.array(far)
        r = np.random.RandomState(1)
        raw = np.asarray(draw(f, SW, SH, rimcol='000000'))[..., 3]
        for _ in range(130):
            x, y = r.randint(SW), int(r.rand() ** 1.6 * 200)
            if raw[y, x] == 0:
                a[y, x, :3] = [(255, 240, 210), (170, 180, 230), (120, 110, 180)][r.randint(3)]
        far = Image.fromarray(a)
    mid = grade(draw(wrap(m), SW, SH, rimcol=rim, ambient=.16), g['fog'], (.34, .16))
    return name, far.convert('RGB'), mid, fl


def compose(far, mid, fl, w=360):
    o = Image.new('RGB', (w, SH))
    o.paste(far.crop((70, 0, 70 + w, SH)), (0, 0))
    q = mid.crop((70, 0, 70 + w, SH))
    o.paste(q, (0, 0), q)
    q = fl.crop((70, 0, 70 + w, FH))
    o.paste(q, (0, SH - FH), q)
    return o


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    with Pool(4) as p:
        r = p.map(make, list(SCENES))
    ims = [compose(*x[1:]).convert('RGBA') for x in r]
    sheet(ims, 4, 1).save(sys.argv[1])
