"""Frames, effects, lights, crew portraits and the launcher icon."""
from sculpt import *

TAU = np.pi * 2


def A(h, w):
    return np.zeros((h, w, 4), np.uint8)


def put(a, x0, y0, x1, y1, c, al=255):
    a[y0:y1, x0:x1] = (*rgb(c), al)


def frame(w, h, out, dark, mid, lite, fill, fill2=None, corner=None, notch=True):
    """A bevelled plate: outline, metal rim lit from the top, and a flat centre."""
    a = A(h, w)
    put(a, 0, 0, w, h, out)
    put(a, 1, 1, w - 1, h - 1, mid)
    a[1, 1:w - 1, :3] = rgb(lite)
    a[1:h - 1, 1, :3] = rgb(lite)
    a[h - 2, 1:w - 1, :3] = rgb(dark)
    a[1:h - 1, w - 2, :3] = rgb(dark)
    put(a, 3, 3, w - 3, h - 3, out)
    put(a, 4, 4, w - 4, h - 4, fill)
    if fill2:
        Y, X = np.mgrid[0:h, 0:w]
        m = (Y >= 4) & (Y < 6) & (X >= 4) & (X < w - 4)     # only the fixed top edge: the middle gets stretched
        a[m, :3] = rgb(fill2)
    if notch:
        for x in (0, w - 1):
            for y in (0, h - 1):
                a[y, x] = 0
    if corner:
        for x in (0, w - 7):
            for y in (0, h - 7):
                put(a, x + 1, y + 1, x + 6, y + 6, out)
                put(a, x + 2, y + 2, x + 5, y + 5, corner[1])
                a[y + 2, x + 2:x + 4, :3] = rgb(corner[2])
                a[y + 4, x + 3:x + 5, :3] = rgb(corner[0])
    return Image.fromarray(a)


def frames():
    o, g = '0b0610', ('6b2a1c', 'd58a24', 'ffe88a')
    b = ('4b2f36', 'a88264', 'ecdcb4')
    f = {}
    f['panel'] = (frame(24, 24, o, '4b2f36', '7a5449', 'a88264', '1b1120', '20152a', b), 8)
    f['panel_gold'] = (frame(24, 24, o, '6b2a1c', 'a3541b', 'f6c041', '1f1220', '2a1826', g), 8)
    f['inset'] = (frame(16, 16, o, '3a2a36', '241828', '120a16', '140c1a', None), 6)
    f['btn'] = (frame(24, 24, o, '2a1a24', '5d463f', 'a89272', '3a2830', '4b343a'), 7)
    f['btn_down'] = (frame(24, 24, o, 'a89272', '4b2f36', '2a1a24', '2a1c26', None), 7)
    f['btn_gold'] = (frame(24, 24, o, '6b2a1c', 'd58a24', 'ffe88a', '8a3f1c', 'a85a22'), 7)
    f['btn_red'] = (frame(24, 24, o, '360d24', '8b2233', 'd86549', '5e142c', '741c30'), 7)
    f['btn_off'] = (frame(24, 24, o, '1a1220', '2e222e', '3e303a', '1e1622', None), 7)
    f['chip'] = (frame(14, 14, o, '2a1a24', '3a2830', '5d463f', '140c1a'), 5)
    f['plate'] = (frame(16, 16, 'ffffff', '777777', 'aaaaaa', 'ffffff', '2c2c2c', '3c3c3c'), 5)   # tinted by rarity
    a = A(12, 12)
    put(a, 0, 0, 12, 12, 'ffffff')
    put(a, 2, 2, 10, 10, 'ffffff', 0)
    a[0, 0] = a[0, 11] = a[11, 0] = a[11, 11] = 0
    f['outline'] = (Image.fromarray(a), 4)
    a = A(4, 4)
    put(a, 0, 0, 4, 4, 'ffffff')
    f['white'] = (Image.fromarray(a), 0)
    for n, c0, c1, c2 in (('cell', '241828', '1a1120', '0f0914'), ('cell_safe', '5a3a18', '3a2416', '24160f')):
        a = A(36, 36)
        put(a, 0, 0, 36, 36, c2)
        put(a, 1, 1, 35, 35, c0)
        put(a, 2, 2, 35, 35, c1)
        Y, X = np.mgrid[0:36, 0:36]
        m = (np.hypot(X - 17.5, Y - 17.5) / 25 + BAYER[Y % 4, X % 4] * .3 < .5) & (X > 1) & (Y > 1) & (X < 35) & (Y < 35)
        a[m, :3] = np.clip(np.array(rgb(c1)) * 1.22, 0, 255).astype(np.uint8)
        if n == 'cell_safe':
            for x, y in ((3, 3), (30, 3), (3, 30), (30, 30)):
                put(a, x, y, x + 3, y + 3, 'a3541b')
                a[y + 1, x + 1, :3] = rgb('f6c041')
        f[n] = (Image.fromarray(a), 0)
    # bars
    a = A(10, 10)
    put(a, 0, 0, 10, 10, o)
    put(a, 1, 1, 9, 9, '4b2f36')
    put(a, 2, 2, 8, 8, '0f0914')
    f['bar'] = (Image.fromarray(a), 3)
    a = A(6, 4)
    for y, c in enumerate(('ffffff', 'dddddd', 'c4c4c4', 'a0a0a0', '888888', '707070')):
        a[y] = (*rgb(c), 255)
    f['fill'] = (Image.fromarray(a), 0)
    return f


def radial(n, p=1.7, bands=14, col=(255, 255, 255)):
    Y, X = np.mgrid[0:n, 0:n]
    d = np.hypot(X - n / 2 + .5, Y - n / 2 + .5) / (n / 2)
    q = np.clip(1 - d, 0, 1) ** p
    q = np.clip(np.floor(q * bands + BAYER[Y % 4, X % 4] * .9 + .5) / bands, 0, 1)
    a = A(n, n)
    a[..., :3] = col
    a[..., 3] = q * 255
    return Image.fromarray(a)


def effects():
    f = {}
    f['light'] = [radial(160)]
    f['glow'] = [radial(48, 1.4, 8)]
    ims = []
    for k in range(5):       # slash: a crescent that thins as it travels
        n = 72
        Y, X = np.mgrid[0:n, 0:n]
        x, y = X - 22, Y - 36
        r = np.hypot(x, y)
        an = np.arctan2(y, x)
        t = k / 4
        R, w = 36, [5, 9, 8, 5, 2.4][k]
        lo, hi = -1.5 + [0, 0, .7, 1.4, 1.9][k], [-.3, 1., 1.4, 1.5, 1.55][k]
        u = np.clip((an - lo) / max(hi - lo, .01), 0, 1)
        th = w * np.sin(u * np.pi) ** .6
        m = (an > lo) & (an < hi) & (r < R) & (r > R - th)
        a = A(n, n)
        a[m] = (255, 226, 150, 255)
        a[m & (r > R - th * .55)] = (255, 255, 255, 255)
        a[m & (r < R - th * .8)] = (240, 100, 38, 255)
        ims.append(Image.fromarray(a))
    f['slash'] = ims
    ims = []
    for k in range(5):
        n = 48
        a = A(n, n)
        Y, X = np.mgrid[0:n, 0:n]
        rr = np.random.RandomState(3)
        for i in range(9):
            an = i / 9 * TAU + rr.rand() * .4
            L = (6 + k * 4.4) * (.7 + rr.rand() * .5)
            s = max(0, L - 11 + k)
            for u in np.linspace(s, L, 24):
                px, py = int(24 + np.cos(an) * u), int(24 + np.sin(an) * u)
                q = 1 if k < 3 else 0
                a[max(0, py - q):py + 1, max(0, px - q):px + 1] = (*rgb(['ffffff', 'fff0a0', 'ffbe3d', 'f06426', '9c1c2b'][k]), 255)
        if k < 2:
            m = np.hypot(X - 24, Y - 24) < 7 - k * 2
            a[m] = (255, 255, 255, 255)
        ims.append(Image.fromarray(a))
    f['hit'] = ims
    ims = []
    for k in range(6):
        s = Sculpt()
        rr = np.random.RandomState(8)
        for i in range(8):
            an = i / 8 * TAU
            q = 5 + k * 2.6
            r = (7 - k * 1.0) * (.7 + rr.rand() * .6)
            if r > .8:
                s.ball((np.cos(an) * q, np.sin(an) * q * .7 + k, rr.rand() * 4), r, 'cloth', 2)
        ims.append(s.render(48, 48, 24, 20, rimcol='c08d80'))
    f['puff'] = ims
    ims = []
    for k in range(6):       # spinning coin
        s = Sculpt()
        c = abs(np.cos(k / 6 * np.pi))
        s.ball((0, 0, 0), (max(1.2, 5 * c), 5, 2.4), 'gold')
        ims.append(s.render(14, 14, 7, 7))
    f['coin'] = ims
    for n, c in (('spark', 'ffffff'),):
        a = A(5, 5)
        for x, y in ((2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (0, 2), (1, 2), (3, 2), (4, 2)):
            a[y, x] = (*rgb(c), 255)
        f[n] = [Image.fromarray(a)]
    a = A(3, 3)
    a[:] = (255, 255, 255, 255)
    a[0, 0] = a[0, 2] = a[2, 0] = a[2, 2] = 0
    f['mote'] = [Image.fromarray(a)]
    n = 96
    Y, X = np.mgrid[0:n, 0:n]
    ims = []
    for k in range(5):
        r = np.hypot(X - 48, Y - 48)
        R, w = 14 + k * 8, 6 - k
        a = A(n, n)
        a[(r < R) & (r > R - w)] = (255, 255, 255, 255)
        a[(r <= R - w) & (r > R - w - 2) & ((X + Y) % 2 == 0)] = (255, 255, 255, 160)
        ims.append(Image.fromarray(a))
    f['ringfx'] = ims
    a = A(128, 28)
    X = np.arange(28)
    q = np.clip(1 - abs(X - 13.5) / 14, 0, 1)
    for y in range(128):
        k = np.floor(np.clip(q ** 1.3 * (y / 128) ** .8 + BAYER[y % 4, X % 4] * .12, 0, 1) * 7) / 7
        a[y, :, :3] = 255
        a[y, :, 3] = k * 255
    f['beam'] = [Image.fromarray(a)]
    a = A(12, 40)
    Y, X = np.mgrid[0:12, 0:40]
    a[((X - 19.5) / 20) ** 2 + ((Y - 5.5) / 6) ** 2 < 1] = (0, 0, 0, 120)
    f['shadow'] = [Image.fromarray(a)]
    ims = []
    for k in range(4):
        s = Sculpt()
        s.ball((0, 6 + (k % 2), 0), (7, 8 + (k % 2) * 2, 6), 'ember')
        s.limb((0, 9, 0), ([-2, 2, 3, -3][k], 24 + [0, 3, -1, 2][k], 0), 5.4, .6, 'ember', 4)
        s.limb((3, 6, 2), (6, 16 + [2, 0, 3, 1][k], 1), 3.4, .5, 'ember', 3)
        s.limb((-3, 6, 2), (-6, 14 + [0, 3, 1, 2][k], 1), 3.4, .5, 'ember', 3)
        s.ball((0, 5, 6), (3.4, 5, 3), 'white')
        for i in (-1, 1):
            s.limb((i * 11, 0, 3), (-i * 6, 4, 5), 2, 2, 'wood')
        ims.append(s.render(40, 40, 20, 4))
    f['fire'] = ims
    return f


# ---- the crew
def bust(coat, trim):
    s = Sculpt()
    s.ball((0, -20, -2), (24, 17, 13), coat)
    s.limb((-9, -8, 6), (2, -22, 13), 3, 3, trim, 1)
    s.limb((9, -8, 6), (0, -22, 13), 3, 3, trim, 1)
    return s


def c_osk():
    s = bust('leather', 'wood')
    s.limb((0, -8, 0), (0, 0, 0), 6, 6, 'paleflesh')
    s.ball((0, 6, 0), (12, 14, 12), 'paleflesh')
    s.ball((-3, 3, 12), (3.4, 3.6, 4), 'paleflesh', 2)
    s.ball((0, -6, 6), (11, 9, 8), 'pearl', 2)
    s.limb((-8, 0, 9), (4, 0, 10), 2.6, 2.6, 'pearl', 1)
    s.ball((0, 14, 0), (14, 9, 13), 'leather')
    s.limb((-13, 10, 6), (11, 11, 8), 2.6, 2.6, 'leather', 1)
    for x in (-7, 2):
        s.ball((x, 7, 10), (2.4, 1.8, 2), 'pearl')
        s.dot(x - .4, 7, '0a0710')
        s.limb((x - 3, 10, 11), (x + 2, 10, 11), 1.2, 1.2, 'pearl')
    s.limb((16, -26, 6), (22, 24, -4), 1.7, 1.7, 'wood')
    s.poly([(17, 14), (27, 16), (27, 26), (22, 31), (18, 26)], -3, 1.4, 'steel')
    return s


def c_pell():
    s = bust('black', 'paper')
    s.ball((0, 5, -2), (16, 19, 13), 'black')
    s.ball((0, 4, 6), (12, 15, 9), 'paper')
    s.ball((-1, 3, 9), (9.4, 12, 8), 'pearl')
    for x in (-5.4, 3.4):
        s.ball((x, 4, 16), (2.6, 1.8, 3), 'ink')
        s.limb((x, 1, 16), (x, -5, 14), .8, .4, 'ruby')
    s.limb((-3, -4, 16), (1, -4, 16), .9, .9, 'gore')
    s.ring((0, 6, -10), 21, 1.4, 'gold')
    s.limb((0, 17, 11), (0, 11, 14), 1.2, 1.2, 'gold')
    s.limb((-2.4, 15, 12), (2.4, 15, 12), 1.1, 1.1, 'gold')
    return s


def c_quill():
    s = bust('teal', 'leather')
    s.ball((0, 6, 0), (13, 14, 12), 'leather')
    s.curve([(-4, 4, 9), (-14, 1, 12), (-23, -8, 12)], [7, 5, 1], 'oldbone', 3)
    s.ball((-7, 9, 12), 4.4, 'brass')
    s.ball((-7.6, 9, 14.6), 3, 'acid')
    s.ball((4, 9, 11), 4.4, 'brass')
    s.ball((4, 9, 13.6), 3, 'acid')
    s.ball((1, 17, 0), (20, 3.4, 15), 'black')
    s.limb((1, 18, 0), (3, 26, 0), 11, 9, 'black', 1)
    s.limb((-10, 19, 7), (12, 19, 7), 1.6, 1.6, 'redcloth')
    s.curve([(11, 19, 5), (19, 26, 3), (17, 32, 0)], [1.8, 2.4, .5], 'pearl')
    return s


def c_bram():
    s = bust('darksteel', 'gold')
    for x in (-19, 19):
        s.ball((x, -13, 3), (10, 9, 9), 'steel')
        s.ball((x, -13, 11), 2, 'gold')
    s.ball((0, 5, 0), (15, 17, 14), 'steel')
    s.box((-2, 6, 13), (10, 2, 5), 'ink', op='-', rnd=.5)
    s.box((-2, 6, 9), (10, 2, 2), 'ink')
    s.dot(-7, 6, 'ffd24a').dot(-6, 6, 'ff9a2a').dot(3, 6, 'ffd24a').dot(4, 6, 'ff9a2a')
    s.limb((-2, 22, 4), (-2, -9, 13), 1.6, 1.6, 'gold')
    for i in range(3):
        s.ball((-7, -1 - i * 3.4, 13 - i), .9, 'ink')
        s.ball((4, -1 - i * 3.4, 13 - i), .9, 'ink')
    for x in (-1, 1):
        s.curve([(x * 13, 12, 0), (x * 22, 16, 0), (x * 23, 27, 0)], [4, 3.2, .6], 'bone')
    return s


def c_nettle():
    s = bust('bile', 'leather')
    s.ball((0, 3, 0), (14, 14, 12), 'cloth')
    s.ball((-2, 1, 7), (10, 10, 8), 'oldbone')
    s.limb((-4, -2, 11), (-12, -6, 14), 5, 2.2, 'oldbone', 3)
    s.ball((-13.4, -6, 16), 2, 'pink')
    for x in (-7, 3):
        s.ball((x, 4, 13), (2.6, 2.8, 3), 'ink')
        s.dot(x - .5, 4, 'cff65a').dot(x + .4, 5, 'ffffff')
    for x in (-1, 1):
        s.ball((x * 13, 17, 0), (9, 10, 3.4), 'oldbone')
        s.ball((x * 13, 17, 3), (6, 7, 2), 'pink')
    for i in range(3):
        s.limb((-11, -5 - i, 15), (-21, -2 - i * 4, 13), .5, .4, 'white')
    s.limb((-9, -9, 13), (-9, -13, 13), 1.4, 1, 'pearl')
    return s


def c_undertaker():
    s = bust('violet', 'gold')
    s.limb((0, -9, 0), (0, -2, 0), 4, 5, 'bone')
    s.ball((0, 7, 0), (12.4, 12, 12), 'bone')
    s.ball((-2, -1, 5), (8, 7, 8), 'bone', 3)
    for x in (-6, 3.4):
        s.ball((x, 6, 12), (3.6, 3.6, 5), 'ink', op='-')
        s.ball((x, 6, 6), (3.4, 3.4, 2), 'ink')
        s.ball((x, 6, 8), 1.5, 'soul')
    s.poly([(-2, 2), (-4, -2), (0, -2)], 11, 5, 'ink', op='-', bevel=0)
    for i in range(4):
        s.limb((-6 + i * 2.6, -3.4, 12.4), (-6 + i * 2.6, -7, 11.6), 1.2, .9, 'pearl')
    s.ball((0, 15, 0), (19, 3, 14), 'black')
    s.limb((0, 17, 0), (0, 28, 0), 11, 12, 'black')
    s.limb((-10, 18.4, 7), (10, 18.4, 7), 1.8, 1.8, 'ruby')
    return s


CREW = dict(osk=c_osk, pell=c_pell, quill=c_quill, bram=c_bram, nettle=c_nettle, undertaker=c_undertaker)
CREW_RIM = dict(osk='ffb070', pell='ffd8a0', quill='a8e0c0', bram='ffb070', nettle='d8f05a', undertaker='a0ffe0')


def crew(n):
    return CREW[n]().render(60, 62, 30, 28, rimcol=CREW_RIM[n], zr=60)


def launcher(size=108):
    """The mask in the dark, with one gold eye looking up out of it."""
    s = Sculpt()
    s.ball((0, 0, -6), (34, 35, 20), 'gold')
    s.ball((0, -19, 4), (22, 17, 16), 'gold', 8)
    for x in (-13.5, 13.5):
        s.ball((x, 0, 18), (10, 9.4, 16), 'ink', op='-')
        s.ball((x, 0, 2), (10, 9.4, 8), 'ink')
    s.ball((-13.5, 0, 9), 5.4, 'ember')
    s.ball((13.5, 0, 9), 5.4, 'ember')
    s.poly([(0, -8), (-5, -17), (5, -17)], 14, 9, 'ink', op='-', bevel=0)
    for i in range(6):
        s.limb((-12.5 + i * 5, -25, 16), (-12.5 + i * 5, -34, 13), 2.7, 2, 'bone')
    for i in range(5):
        a = np.pi * (.18 + i * .16)
        s.limb((np.cos(a) * 30, 6 + np.sin(a) * 26, -6), (np.cos(a) * 42, 6 + np.sin(a) * 38, -8), 4, .8, 'bone')
    s.curve([(-8, 34, 9), (-3, 22, 14), (-10, 12, 15)], [1.6, 2, 1], 'ink')
    return s.render(size, size, size / 2, size / 2 + 2, rimcol='ff6a4a', zr=60)


def font(path, size, name, chars):
    from PIL import ImageFont, ImageDraw
    f = ImageFont.truetype(path, size)
    asc, desc = f.getmetrics()
    gl = []
    x = 1
    im = Image.new('RGBA', (512, 256), (255, 255, 255, 0))
    y, rowh = 1, 0
    for c in chars:
        w = int(f.getlength(c) + 2 + size * .3)
        g = Image.new('1', (w + 4, asc + desc + 4))
        d = ImageDraw.Draw(g)
        d.fontmode = '1'
        d.text((2, 2), c, 1, font=f)
        bb = g.getbbox()
        adv = int(round(f.getlength(c)))
        if not bb:
            gl.append((ord(c), 0, 0, 0, 0, 0, 0, adv))
            continue
        g = g.crop(bb)
        if x + g.width + 1 > 512:
            x, y, rowh = 1, y + rowh + 1, 0
        a = np.zeros((g.height, g.width, 4), np.uint8)
        a[..., :3] = 255
        a[..., 3] = np.asarray(g) * 255
        im.paste(Image.fromarray(a), (x, y))
        gl.append((ord(c), x, y, g.width, g.height, bb[0] - 2, bb[1] - 2, adv))
        x += g.width + 1
        rowh = max(rowh, g.height)
    im = im.crop((0, 0, 512, y + rowh + 1))
    cap = [g for g in gl if g[0] == ord('M')][0]
    base = cap[6] + cap[4]
    L = [f'info face="{name}" size={int(round(size))} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=0 padding=0,0,0,0 spacing=1,1',
         f'common lineHeight={asc + desc} base={base} scaleW={im.width} scaleH={im.height} pages=1 packed=0', f'page id=0 file="{name}.png"', f'chars count={len(gl)}']
    L += [f'char id={g[0]} x={g[1]} y={g[2]} width={g[3]} height={g[4]} xoffset={g[5]} yoffset={g[6]} xadvance={g[7]} page=0 chnl=0' for g in gl]
    return im, '\n'.join(L) + '\n'
