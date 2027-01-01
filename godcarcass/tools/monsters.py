"""Twenty-four things that live in a dead god, and the six that run the place.

Each builder takes t (idle phase, 0..1) and a (attack: negative winds up, 1 is full strike)
and faces left. Zones, in order: Ribs, Lungs, Gut, Marrow, Heart, Skull.
"""
from sculpt import *

TAU = np.pi * 2
W, H = 92, 84
BW, BH = 184, 172


def S1(t, o=0.):
    return np.sin(TAU * (t + o))


def eye(s, x, y, z, r, iris='ichor', look=-.6):
    s.ball((x, y, z), r, 'pearl')
    s.ball((x + look * r * .45, y, z + r * .55), r * .62, iris)
    s.ball((x + look * r * .6, y, z + r * .95), r * .3, 'ink')


def leg(s, a, b, l, r0, r1, mat, bend=1, joint_mat=None):
    k = joint(a, b, l, l, bend)
    s.limb(a, k, r0, (r0 + r1) / 2, mat)
    s.limb(k, b, (r0 + r1) / 2, r1, mat)
    if joint_mat:
        s.ball(k, r0 * .95, joint_mat)


# ------------------------------------------------------------------ the Ribs
def bone_tick(t, a):
    s = Sculpt()
    b = S1(t) * .8
    x = -a * 12
    for i in range(4):
        for z, side in ((-6, -1), (7, 1)):
            ax = x - 8 + i * 6
            ph = S1(t, i * .25 + (z > 0) * .5) * .8
            lift = max(0, -a) * 9 if i == 0 else 0
            fx = x + [-23, -10, 10, 24][i] + ph + side
            leg(s, (ax, 11 + b, z), (fx - lift * .3, lift, z + side * 3), 11 if i in (0, 3) else 8.5, 2, .8, 'oldbone', -1 if i < 2 else 1, None)
    s.ball((x + 4, 15 + b, 0), (17, 12, 12), 'flesh')
    for i in range(5):
        an = .15 + i * .42
        s.ball((x + 5 + np.cos(an) * 12, 17 + b + np.sin(an) * 7.5, 1), (6.5, 5, 10), 'bone', 1.2, rot=an - 1.4)
    for i in range(4):
        an = .5 + i * .55
        s.limb((x + 5 + np.cos(an) * 14, 18 + b + np.sin(an) * 10, 2), (x + 6 + np.cos(an) * 22, 18 + b + np.sin(an) * 17, 1), 2, .3, 'bone', 1)
    s.ball((x - 13, 11 + b, 3), (7, 6, 6), 'gore')
    g = 2 + max(0, a) * 4 - min(0, a) * 4
    for sg in (1, -1):
        s.chain([(x - 16, 11 + b + sg * 2, 6), (x - 22, 11 + b + sg * (3 + g), 6), (x - 28, 11 + b + sg * (.6 + g * .5), 6)], [1.9, 1.5, .4], 'bone')
    for i, (ex, ey) in enumerate(((-16, 15), (-12, 17), (-18, 12.5), (-13, 13))):
        s.ball((x + ex, ey + b, 8.4), 1.5 if i < 2 else 1.1, 'ember')
    return s


def marrowhound(t, a, big=1.):
    s = Sculpt()
    b = S1(t) * .8
    x = -a * 11
    lean = a * 4
    hp, sh = (x + 14, 24 + b, 0), (x - 8, 26 + b - lean * .4, 0)
    for z, m in ((-5, 'oldbone'), (5, 'bone')):
        f = max(0, a) * 7
        leg(s, (hp[0], hp[1] - 2, z), (x + 17 + z * .4 + f, 1.4, z), 13, 3, 1.5, m, 1, m)
        leg(s, (sh[0], sh[1] - 3, z), (x - 9 - z * .5 - f, 1.4 + max(0, -a) * 8 * (z > 0), z), 12.7, 2.8, 1.5, m, -1, m)
        s.ball((x + 15 + z * .4 + f, 1.6, z), (3.6, 1.7, 2.2), m)
        s.ball((x - 11 - z * .5 - f, 1.6 + max(0, -a) * 8 * (z > 0), z), (3.6, 1.7, 2.2), m)
    s.chain([hp, (x + 4, 28 + b, 0), sh], [3, 2.6, 3], 'bone')
    s.ball((x - 3, 21 + b, 0), (8, 6.5, 5), 'ember')
    for i in range(5):
        rx = x - 10 + i * 4.6
        s.chain([(rx, 28 + b, 2), (rx - 2, 22 + b, 7), (rx - 1, 15.5 + b + i * .5, 4)], [1.5, 1.3, .7], 'bone')
    for i in range(6):
        rx = x + 14 - i * 4.4
        s.limb((rx, 27 + b, 0), (rx + 2, 33 + b + (i % 2), 0), 1.5, .3, 'oldbone')
    s.chain([hp, (x + 23, 27 + b + S1(t, .2) * 2, 0), (x + 30, 34 + b + S1(t, .1) * 4, 0)], [2.2, 1.5, .5], 'oldbone')
    hx, hy = x - 19 - lean, 33 + b - lean * .7
    s.chain([sh, (x - 14, 31 + b, 0), (hx, hy, 0)], [4, 3.6, 3], 'gore')
    s.ball((hx - 1, hy + 1, 0), (6.4, 5.4, 5.4), 'bone')
    s.limb((hx - 4, hy, 0), (hx - 14, hy - 1.5, 0), 3.6, 2, 'bone', 1.5)
    jaw = .12 + max(0, -a) * .6 + (.45 if a > .2 else 0)
    je = rotp((hx - 13, hy - 5), jaw, (hx - 1, hy - 3))
    s.limb((hx - 1, hy - 4, 0), (*je, 0), 2.2, 1.3, 'oldbone')
    for i in range(4):
        s.limb((hx - 6 - i * 2.4, hy - 2, 2.4), (hx - 6 - i * 2.4, hy - 5.2, 2.6), .9, .2, 'pearl')
    s.ball((hx - 3.4, hy + 1.6, 5), 1.9, 'ink', 0, '-')
    s.ball((hx - 3.4, hy + 1.6, 3.6), 1.4, 'ember')
    for z in (-3, 3):
        s.limb((hx + 3, hy + 4, z), (hx + 9, hy + 9, z), 1.8, .3, 'oldbone')
    return s


def rib_crawler(t, a):
    s = Sculpt()
    pts = []
    for i in range(9):
        u = i / 8
        px = -12 + u * 38 - a * 12 * (1 - u)
        py = 6 + 28 * np.exp(-((u) * 3.1) ** 2) * (1 + .3 * max(0, -a)) - max(0, a) * 10 * np.exp(-(u * 4) ** 2) + S1(t, u * 1.2) * 1.5
        pts.append((px, py, S1(t, u) * 1.5))
    for i, p in enumerate(pts):
        w = 6.6 - i * .45
        for z in (-1, 1):
            q = S1(t, i * .3) * 1.6
            s.chain([(p[0], p[1], z * 3), (p[0] - 4 + q, p[1] - 1 - w * .3, z * (w + 3)), (p[0] - 5.5 + q * 1.5, max(.5, p[1] - w - 3.5), z * (w + 1))], [1.5, 1.2, .4], 'oldbone')
        s.ball(p, (w * .8, w * .92, w), 'gore', 1)
    for i, p in enumerate(pts):
        w = 6.6 - i * .45
        s.ball((p[0] + .6, p[1] + 2.2, 1), (w * .66, w * .82, w), 'bone')
    h = pts[0]
    s.ball((h[0] - 4, h[1] + 2, 1), (7, 6, 6.5), 'bone')
    s.ball((h[0] - 7, h[1] + 3, 7), 2.2, 'ink', 0, '-')
    s.ball((h[0] - 7, h[1] + 3, 5), 1.7, 'acid')
    s.ball((h[0] - 2, h[1] + 3.4, 7), 1.9, 'ink', 0, '-')
    s.ball((h[0] - 2, h[1] + 3.4, 5.2), 1.4, 'acid')
    o = 3 + max(0, -a) * 6 + max(0, a) * 1
    for z, m in ((3, 1), (-2, -1)):
        s.chain([(h[0] - 8, h[1] - 2, z), (h[0] - 14, h[1] - 3 + o * m, z), (h[0] - 19, h[1] - 6 + o * .3 * m, z)], [2.1, 1.7, .3], 'brass')
    for z in (-3, 3):
        s.chain([(h[0] - 3, h[1] + 7, z), (h[0] - 9, h[1] + 15 + S1(t, .2) * 2, z), (h[0] - 17, h[1] + 17 + S1(t) * 2, z)], [1, .8, .4], 'oldbone')
    return s


def robed(s, x, b, robe, trim, h=44, w=11, flare=15, t=0., ragged=True, z=0):
    pts = [(x - 5, h + b), (x + 5, h + b), (x + w * .8, h * .62 + b), (x + flare * .85, 7)]
    n = 7
    for i in range(n):
        u = i / (n - 1)
        pts.append((x + flare * (1 - 2 * u), (1 if i % 2 else 5) + S1(t, u) * 1.2 if ragged else 1))
    pts += [(x - flare * .85, 7), (x - w * .8, h * .62 + b)]
    s.poly(pts, z - 1, 5.5, robe, bevel=5)
    s.limb((x, h * .75 + b, z), (x, 12, z), w * .72, flare * .62, robe, 4)
    for u in (-.55, .05, .6):
        s.limb((x + u * w * .7, h * .55 + b, z + w * .72), (x + u * flare * 1.2, 5, z + flare * .55), .9, 1.3, robe, 1.4)
    if trim:
        s.limb((x - w * .75, h * .52 + b, z + 3), (x + w * .75, h * .52 + b, z + 3), 1.8, 1.8, trim, 0)


def fallen_pilgrim(t, a):
    s = Sculpt()
    b = S1(t) * 1.
    x = -a * 9
    robed(s, x + 2, b, 'cloth', 'leather', t=t)
    hy = 48 + b - max(0, a) * 4
    s.ball((x, hy, 0), (8.6, 9.4, 8.4), 'cloth', 2)
    s.limb((x + 2, hy + 6, 0), (x + 9, hy + 11 + S1(t, .2), 0), 4.4, .8, 'cloth', 3)
    s.ball((x - 4.6, hy - 1, 5), (5, 6.4, 5.6), 'ink', 0, '-')
    s.ball((x - 3, hy - 1.4, 1), (5, 6, 5), 'ink')
    s.ball((x - 4, hy - .6, 3), (3.9, 4.6, 3.4), 'oldbone')
    s.ball((x - 5.8, hy - .2, 6.4), 1.5, 'ink', 0, '-')
    s.ball((x - 1.8, hy - .2, 6.4), 1.4, 'ink', 0, '-')
    s.dot(x - 6, hy, '9fffd0').dot(x - 2, hy, '9fffd0')
    for i in range(3):    # candles growing from the shoulders
        cx, cy = x + 1 + i * 5, 41 + b - i * 1.4
        ch = 7 + (i % 2) * 3
        s.limb((cx + 1, cy, 4 - i), (cx + 1, cy + ch, 4 - i), 1.9, 1.7, 'paper')
        s.ball((cx + 1 + S1(t, i * .3) * .5, cy + ch + 3.2, 4 - i), (1.2, 2.4, 1.2), 'soul')
    ha = (x - 14 - max(0, a) * 9, 30 + b + min(0, a) * -12, 8)
    leg(s, (x - 3, 39 + b, 6), ha, 9, 3.6, 2.2, 'cloth', 1)
    s.ball(ha, 2.6, 'oldbone')
    st = .12 + a * .5
    tip, bot = rotp((ha[0], ha[1] + 26), st, ha[:2]), rotp((ha[0], ha[1] - 28), st, ha[:2])
    s.limb((*bot, 9), (*tip, 9), 1.3, 1.3, 'wood')
    s.ring((*tip, 9), 4.4, 1.1, 'brass')
    s.ball((*tip, 9), 2.4, 'soul')
    return s


# ------------------------------------------------------------------ the Lungs
def sighmoth(t, a):
    s = Sculpt()
    f = S1(t)
    y = 40 + S1(t, .25) * 3 - max(0, a) * 6
    x = -a * 13
    sp = 1 - .28 * f
    for z, m, k in ((-6, 'violet', .92), (-3, 'lung', 1.)):
        up = 12 * f * k
        off = 5 if z == -6 else 0
        s.poly([(x + 2 + off, y + 3), (x + 4 + off, y + 14 + up), (x + 14 + off, y + 27 + up), (x + 27, y + 25 + up * .8), (x + 25, y + 12 + up * .4), (x + 31, y + 5), (x + 14, y - 1)], z, 1.2, m, bevel=1)
        s.poly([(x + 4 + off, y), (x + 22, y - 1), (x + 27, y - 11 * sp), (x + 18, y - 15 * sp), (x + 15, y - 23 * sp), (x + 8 + off, y - 14 * sp)], z - 1, 1.2, m, bevel=1)
        if z == -3:
            s.ball((x + 18, y + 16 + up * .7, -1), (5, 5, 1.6), 'bone')
            s.ball((x + 18, y + 16 + up * .7, .3), (3, 3, 1.4), 'ink')
            s.ball((x + 18, y + 16 + up * .7, 1), (1.3, 1.3, 1.2), 'soul')
            s.ball((x + 17, y - 8 * sp, -1), (3, 3, 1.4), 'bone')
            s.ball((x + 17, y - 8 * sp, .2), (1.6, 1.6, 1.2), 'ink')
            for e in ((13, 24), (25, 23), (28, 6)):
                s.limb((x + 4, y + 3, -2), (x + e[0], y + e[1] + up * (.9 if e[1] > 10 else 0), -2), 1, .4, 'paleflesh')
    s.chain([(x + 1, y + 2, 2), (x + 5, y - 6, 2), (x + 6, y - 14, 2), (x + 3, y - 21, 2)], [5, 4.8, 3.6, 1.2], 'hair', 1.5)
    for i in range(3):
        s.ring((x + 4.6 + i * .7, y - 4 - i * 4, 2), 4.2 - i * .6, .8, 'paleflesh', tilt=1.35)
    s.ball((x - 1, y + 5, 3), (6.4, 5.6, 5.8), 'paper', 1)
    s.ball((x - 5, y + 10, 4), (5, 4.6, 4.8), 'hair', 1)
    s.ball((x - 7.6, y + 11, 6.6), (2.8, 3.2, 2.6), 'soul')
    s.ball((x - 2.6, y + 12.4, 6.6), (1.8, 2.4, 2), 'soul')
    for z in (0, 5):
        s.chain([(x - 5, y + 14, z), (x - 10, y + 22 + f, z), (x - 18, y + 24 + f * 2, z)], [1, .9, .5], 'paper')
        for i in range(4):
            s.limb((x - 9 - i * 2.4, y + 20.5 + i + f, z), (x - 12 - i * 2.4, y + 17 + i + f, z), .6, .3, 'paper')
    for i in range(3):
        s.chain([(x - 2, y + 2 - i, 6), (x - 8 - max(0, a) * 6, y - 3 - i * 2, 7), (x - 7 - max(0, a) * 9, y - 9 - i * 2, 7)], [1, .8, .4], 'black')
    return s


def wheeze(t, a):
    s = Sculpt()
    p = 1 + S1(t) * .06 - a * .12
    x, y = -a * 10, 33 + S1(t, .3) * 2
    for i in range(5):
        ax = x - 9 + i * 5
        s.chain([(ax, y - 11, 2 - i % 2 * 4), (ax + S1(t, i * .2) * 3, y - 20, 1), (ax + S1(t, i * .2 + .2) * 5 + 2, y - 28 - (i % 2) * 3, 0)], [2.2, 1.5, .5], 'lung')
    s.ball((x + 2, y, 0), (19 * p, 17 * p, 16 * p), 'lung')
    for i, (dx, dy, r) in enumerate(((10, 11, 8), (-5, 13, 7), (14, -3, 7), (5, -11, 7), (-9, -8, 6), (4, 5, 9))):
        q = r * (1 + S1(t, i * .17) * .1)
        s.ball((x + 2 + dx * p, y + dy * p, 6 - (i % 3)), q, 'lung', 2)
    for i in range(3):
        s.limb((x + 6 + i * 5, y + 14 - i * 2, 0), (x + 9 + i * 6, y + 25 - i * 4, -1), 2.6, 1.8, 'paleflesh', 1.5)
        s.ball((x + 9 + i * 6, y + 26 - i * 4, 0), (2, 1.5, 2), 'ink')
    m = 3 + max(0, -a) * 3 + max(0, a) * 6
    s.ball((x - 15, y - 3, 7), (5 + m * .4, m + 2.6, 6), 'paleflesh', 1.5)
    s.ball((x - 18, y - 3, 10), (4 + m * .4, m, 7), 'ink', 0, '-')
    s.ball((x - 13, y - 3, 7), (4, m, 4), 'ink')
    if a > .2:
        for i in range(4):
            s.ball((x - 24 - i * 5, y - 3 + (i % 2) * 5 - 2, 6), 3.6 - i * .4, 'soul')
    eye(s, x - 11, y + 8, 13, 3.6, 'soul')
    eye(s, x - 2, y + 10, 14, 2.8, 'soul')
    return s


def cilia_stalker(t, a):
    s = Sculpt()
    b = S1(t) * .9
    x = -a * 10
    for z, d in ((-4, 6), (4, -3)):
        leg(s, (x + 3, 24 + b, z), (x + d + 3, 1.5, z), 13, 3, 1.6, 'lung', 1)
        for i in range(3):
            s.limb((x + d + 3, 2, z), (x + d - 3 + i * 1.5, .8, z + i * 2 - 2), 1.4, .6, 'lung')
    s.chain([(x + 3, 24 + b, 0), (x + 5, 34 + b, 0), (x - 1 - a * 3, 45 + b, 0)], [6, 5.4, 6.4], 'lung', 1)
    for i in range(16):
        u = i / 15
        by = 25 + u * 26 + b
        bx = x + 6 + np.sin(u * 3) * 2 - u * 6
        an = .2 + S1(t, u * .8) * .25 + u * .5
        s.chain([(bx, by, 2 * np.cos(i * 2.4)), (bx + 7 * np.cos(an), by + 7 * np.sin(an), 3 * np.cos(i * 2.4)), (bx + 13 * np.cos(an - .4), by + 13 * np.sin(an - .4) - 1, 3 * np.cos(i * 2.4))], [1.3, .9, .3], 'paper' if i % 3 else 'soul')
    hx, hy = x - 5 - a * 5, 53 + b
    s.ball((hx, hy, 1), (6, 8, 6), 'paleflesh', 2)
    s.ball((hx - 3, hy - 1, 6), (2.6, 5, 3), 'ink', 0, '-')
    s.ball((hx - 2, hy - 1, 3), (2.4, 4.6, 3), 'ink')
    for i in range(3):
        s.ball((hx - 4.4 + i * .6, hy + 5.4 - i * .4, 5.4 - i), 1, 'soul')
    r = max(0, a) * 15
    up = max(0, -a) * 16
    for z in (-6, 7):
        h = (x - 15 - r, 24 + b + up * 1.6 + (r * .7), z)
        leg(s, (x - 1, 44 + b, z * .8), h, 13.5, 2.6, 1.5, 'lung', 1 if up else -1)
        for i in (-1, 0, 1):
            s.limb(h, (h[0] - 9, h[1] - 6 + i * 4.5 + up * .6, z + i), 1.4, .3, 'bone')
    return s


def choir_husk(t, a):
    s = Sculpt()
    b = S1(t) * .8
    x = -a * 5
    for i in range(6):     # organ pipes out of the back
        h = 26 + [6, 14, 20, 15, 9, 3][i] + S1(t, i * .16) * 1.4
        px = x - 1 + i * 4.6
        s.limb((px, 24 + b, -7), (px, 24 + h + b, -7), 2.4, 2.4, 'brass')
        s.ball((px, 25 + h + b, -5), (1.7, 1.2, 3), 'ink')
        s.limb((px - 1.8, 34 + b, -4.6), (px + 1.8, 34 + b, -4.6), .8, .8, 'gold')
    robed(s, x + 3, b, 'violet', 'gold', h=40, w=10, flare=14, t=t)
    hy = 46 + b
    s.ball((x - 1, hy, 1), (6.6, 8, 6.4), 'paleflesh', 1.5)
    m = 3 + abs(a) * 3 + S1(t) * .6
    s.ball((x - 4.6, hy - 3, 6), (2.8, m, 4), 'ink', 0, '-')
    s.ball((x - 3.6, hy - 3, 3), (2.8, m, 3), 'gore')
    for ex in (-5.2, .4):
        s.limb((x + ex - 1.3, hy + 2.4, 6.6), (x + ex + 1.3, hy + 2, 6.8), .9, .9, 'ink')
        s.dot(x + ex, hy + .5, 'c8303c').dot(x + ex, hy - .5, '8a1c30')
    s.poly([(x - 8, hy + 6), (x + 7, hy + 6), (x + 8, hy + 10), (x + 4, hy + 9), (x + 2, hy + 15), (x - 1, hy + 9.4), (x - 4, hy + 15), (x - 5, hy + 9), (x - 9, hy + 10)], 1, 4, 'gold')
    for z, d in ((7, 0), (-6, 4)):
        h = (x - 12 - max(0, a) * 5 + d, 35 + b + abs(a) * 9, z)
        leg(s, (x, 37 + b, z * .8), h, 8.4, 3.6, 2.4, 'violet', -1)
        s.ball(h, 2.4, 'paleflesh')
    if a > .2:
        for i in range(3):
            s.ring((x - 16 - i * 8, hy - 3, 4), 3 + i * 3, .9, 'soul', squash=1.4)
    return s


# ------------------------------------------------------------------ the Gut
def bile_slug(t, a):
    s = Sculpt()
    q = S1(t)
    x = -a * 11
    pts = [(x - 14 - q, 14 + max(0, -a) * 8, 0), (x - 4, 11 + q, 0), (x + 8, 12 - q, 0), (x + 19 + q, 8, 0), (x + 29 + q * 1.5, 3, 0)]
    s.chain(pts, [9.5, 11, 11.5, 7.5, 2], 'bile', 3)
    s.box((x + 4, 1.5, 0), (27, 1.6, 9), 'bile', k=3)
    for i, (dx, dy, r) in enumerate(((-4, 21, 4), (4, 23, 5.4), (12, 21, 4.4), (0, 15, 4), (17, 14, 3.4), (9, 14, 3.6))):
        s.ball((x + dx, dy + S1(t, i * .15), 5 if dy < 18 else 1), r * (1 + S1(t, i * .21) * .1), 'acid' if i % 2 == 0 else 'bile', 1)
    hx, hy = pts[0][0] - 2, pts[0][1]
    m = 2.4 + abs(a) * 4
    s.ball((hx - 7, hy - 1, 5), (5, m, 5), 'ink', 0, '-')
    s.ball((hx - 3, hy - 1, 3), (4.6, m, 4), 'gore')
    for i in range(4):
        s.limb((hx - 7 + i * 2, hy - 1 + m, 6.4), (hx - 7 + i * 2, hy - 3.6 + m, 6.4), .8, .2, 'pearl')
        s.limb((hx - 6 + i * 2, hy - 1 - m, 6.4), (hx - 6 + i * 2, hy + 1 - m, 6.4), .8, .2, 'pearl')
    for z, d in ((-3, 3), (4, -1)):
        e = (hx + d - 5 + q, hy + 20 + S1(t, .2 * z), z)
        s.chain([(hx + d, hy + 6, z), (hx + d + 1, hy + 13, z), e], [2.4, 1.7, 1.5], 'bile', 1)
        eye(s, *e, 3.1, 'ember')
    for i in range(3):
        s.limb((x - 6 + i * 11, 5, 9.6), (x - 6 + i * 11, 1.4 - (t * 3 + i) % 1, 9.6), 1.3, 1.7, 'acid')
    return s


def tapeworm_priest(t, a):
    s = Sculpt()
    pts, rs = [], []
    n = 15
    for i in range(n):
        u = i / (n - 1)
        px = -4 - a * 13 * (1 - u) ** 1.5 + np.sin(u * 8.5 + TAU * t * .0) * (3 + 12 * u) * u + S1(t, u) * 1.6
        py = 43 * (1 - u) ** 1.25 + 4 - max(0, a) * 12 * (1 - u) ** 3
        pts.append((px, py, 6 * np.cos(u * 9) * u))
        rs.append(6.2 + 2.2 * np.sin(u * 3.0))
    for i in range(n - 1, -1, -1):
        s.ball(pts[i], (rs[i], rs[i] * .62, rs[i] * .8), 'paleflesh', .8)
    hx, hy, hz = pts[0]
    s.ball((hx - 2, hy + 4, 2), (7, 7, 6.6), 'paleflesh', 2)
    m = 3.4 + abs(a) * 1.6
    s.ball((hx - 7, hy + 2.6, 5), (3.6, m, 4.6), 'ink', 0, '-')
    s.ball((hx - 4.6, hy + 2.6, 3), (3.6, m, 3.6), 'gore')
    for i in range(7):
        an = i / 7 * TAU
        s.limb((hx - 6.2 + np.cos(an) * 3.2, hy + 2.6 + np.sin(an) * m, 6.4), (hx - 6.2 + np.cos(an) * 1.2, hy + 2.6 + np.sin(an) * m * .4, 6.6), .9, .2, 'bone')
    s.poly([(hx - 8, hy + 9), (hx + 6, hy + 9), (hx + 8, hy + 18), (hx - 1, hy + 28), (hx - 10, hy + 18)], 2, 4, 'redcloth', bevel=2.5)     # mitre
    s.limb((hx - 8, hy + 10, 6), (hx + 6, hy + 10, 6), 1.6, 1.6, 'gold')
    s.limb((hx - 1, hy + 12, 6.8), (hx - 1, hy + 23, 6), 1.1, 1.1, 'gold')
    s.limb((hx - 5, hy + 18, 6.8), (hx + 3, hy + 18, 6.8), 1.1, 1.1, 'gold')
    s.limb((hx + 5, hy + 9, -2), (hx + 9, hy - 6 + S1(t), -3), 1.8, 1.4, 'redcloth')
    c = pts[3]
    s.poly([(c[0] - 8, c[1] + 6), (c[0] + 8, c[1] + 6), (c[0] + 9, c[1] - 6 + S1(t)), (c[0], c[1] - 12), (c[0] - 9, c[1] - 6 - S1(t))], 6, 2.4, 'redcloth', bevel=1.5)
    s.limb((c[0], c[1] + 4, 9), (c[0], c[1] - 9, 9), 1, 1, 'gold')
    s.ball((c[0], c[1], 9.6), 2.4, 'emerald')
    return s


def acid_toad(t, a):
    s = Sculpt()
    b = S1(t)
    x, y = -a * 13, max(0, a) * 8 - min(0, a) * -4
    for z in (-10, 9):
        s.ball((x + 13, 11 + y, z), (10, 9, 5), 'teal')
        s.limb((x + 15, 5 + y * .6, z), (x + 6, 2 + y * .4, z + 2), 3.4, 2.4, 'teal', 2)
        leg(s, (x - 7, 13 + y, z), (x - 12 - max(0, a) * 7, 2 + y * .5, z + 2), 7, 3.4, 2.4, 'teal', 1)
        for i in (-1, 0, 1):
            s.limb((x + 5, 2 + y * .4, z + 2), (x - 2, 1.4 + y * .4, z + 2 + i * 3), 1.6, 1, 'teal')
            s.limb((x - 13 - max(0, a) * 7, 2 + y * .5, z + 2), (x - 18 - max(0, a) * 7, 1.4 + y * .5, z + 2 + i * 3), 1.5, 1, 'teal')
    s.ball((x + 4, 16 + y + b * .5, 0), (17, 13, 13), 'teal')
    s.ball((x - 7, 12 + y, 2), (12, 9 + b, 11), 'bile', 4)
    s.ball((x - 8, 21 + y, 0), (13, 8, 11), 'teal', 3)
    m = max(0, a) * 6 + max(0, -a) * 1
    s.poly([(x - 24, 17.4 + y + m * .4), (x + 1, 19 + y), (x - 24, 16 + y - m)], 6, 9, 'ink', 0, '-', bevel=0)
    if m > 2:
        s.chain([(x - 6, 17 + y, 5), (x - 20, 17 + y, 7), (x - 31, 20 + y, 7)], [2.4, 2, 3], 'gore')
    for z, dx in ((-6, 3), (7, -3)):
        s.ball((x - 7 + dx, 28 + y, z), 5, 'teal', 2)
        eye(s, x - 9 + dx, 29.4 + y, z + 2.4, 3.8, 'ichor')
    for i, (dx, dy) in enumerate(((6, 27), (13, 24), (10, 17), (18, 17), (3, 21), (15, 11))):
        s.ball((x + dx, dy + y + b * .4, 9 if dy < 25 else 3), 2.7 - (i % 3) * .5 + S1(t, i * .2) * .3, 'acid')
    return s


def gnawer(t, a):
    s = Sculpt()
    b = S1(t) * 1.2
    x = -a * 13
    o = .5 + abs(S1(t)) * .15 + max(0, -a) * .55 - max(0, a) * .35
    for z, d in ((-7, 8), (7, -1)):
        leg(s, (x + 5, 16 + b, z), (x + d + 2 - a * 3, 2, z), 9, 4.4, 2.4, 'flesh', 1)
        s.ball((x + d - .5 - a * 3, 2, z), (5, 2.2, 3.4), 'flesh', 1)
        for i in range(3):
            s.limb((x + d - 4 - a * 3, 2, z + i * 2 - 2), (x + d - 8 - a * 3, .8, z + i * 2.4 - 2), 1.1, .3, 'bone')
    c = (x + 6, 29 + b, 0)
    s.ball(c, (15, 14, 12), 'flesh')
    up = [rotp((x - 18, 33 + b), -o * .5, c[:2]), rotp((x - 18, 28 + b), o * .9, c[:2])]
    s.limb((x + 4, 34 + b, 0), (*up[0], 0), 11, 7, 'flesh', 3)
    s.limb((x + 4, 22 + b, 0), (*up[1], 0), 9, 6, 'flesh', 3)
    s.poly([(x + 7, 28 + b), (up[0][0] - 9, up[0][1] - 5), (up[1][0] - 9, up[1][1] + 4)], 0, 20, 'gore', 0, '-', bevel=0)
    s.ball((x + 3, 28 + b, 0), (7, 6, 7), 'gore')
    s.chain([(x + 3, 26 + b, 1), (x - 8, 25 + b - o * 3, 1), (x - 19 - max(0, a) * 6, 24 + b + S1(t, .3) * 2, 2)], [3.6, 3, 1.4], 'pink')
    for i in range(6):
        u = i / 5
        for z in (-6, 6):
            p = (x + 1 + (up[0][0] - x - 4) * u, 31 + b + (up[0][1] - 6.5 - 31 - b) * u + 1, z * (1 - u * .4))
            s.limb(p, (p[0] - 1, p[1] - 5.4 - (i % 2) * 2, z * (1 - u * .4)), 1.7, .3, 'bone')
            p = (x + 1 + (up[1][0] - x - 4) * u, 26 + b + (up[1][1] + 5.6 - 26 - b) * u - 1, z * (1 - u * .4))
            s.limb(p, (p[0] - 1, p[1] + 5 + (i % 2) * 2, z * (1 - u * .4)), 1.7, .3, 'bone')
    for i, (dx, dy) in enumerate(((3, 45), (11, 42), (17, 36), (-5, 45.5))):
        s.ball((x + dx, dy + b, 4), 2.8 - i * .3, 'pearl', 1)
        s.ball((x + dx - 1, dy + b + .5, 6), 1.3, 'ember')
    return s


# ------------------------------------------------------------------ the Marrow
def armored(t, a, body='darksteel', trim='gold', core='ember', weapon=None, helm=0, wide=1., shield=False, cape=None):
    s = Sculpt()
    b = S1(t) * .8
    x = -a * 8
    ln = a * 5
    if cape:
        s.poly([(x - 2, 45 + b), (x + 10, 44 + b), (x + 20 + S1(t) * 2, 5), (x + 13, 8), (x + 8, 3), (x + 2, 9)], -9, 1.8, cape)
    for z, d in ((-5, 9), (5, -5)):
        d = d - max(0, a) * (6 if z > 0 else -3)
        an = (x + d + 2, 3, z)
        kn = joint((x + 2, 22 + b, z), an, 10.5, 10, -1)
        s.limb((x + 2, 22 + b, z), kn, 5 * wide, 4.4 * wide, body)
        s.limb(kn, an, 4.4 * wide, 3.8 * wide, body)
        s.ball((kn[0] - 1, kn[1], z + 2), 3.4 * wide, trim)
        s.ball((an[0] - 2.4, 2.4, z), (6 * wide, 2.8, 4), body)
    s.ball((x + 2, 23 + b, 0), (7.4 * wide, 5.4, 6), body)
    s.limb((x + 1.5, 27 + b, 0), (x - ln * .6, 38 + b, 0), 7 * wide, 9.4 * wide, body, 2)
    s.ball((x - 2 - ln * .6, 37 + b, 7.6), (3.8, 4.6, 3.6), 'ink', 0, '-')
    s.ball((x - 2 - ln * .6, 37 + b, 5), (3.6, 4.4, 3.4), core)
    s.ring((x - 2 - ln * .6, 37 + b, 8), 4.6, 1.1, trim)
    s.limb((x - 6 * wide, 26 + b, 3), (x + 9 * wide, 26 + b, 3), 2, 2, trim)
    hx, hy = x - 3 - ln, 51 + b - ln * .4
    s.ball((hx, hy, 0), (6.6, 7.2, 6.4), body)
    s.box((hx - 4.4, hy, 5.4), (4, 1.1, 3.4), 'ink', 0, op='-', rnd=.4)
    s.ball((hx - 3.4, hy, 2.4), (3.6, 1.6, 3), core)
    if helm == 0:
        for z in (-4, 4):
            s.chain([(hx + 1, hy + 5, z), (hx + 5, hy + 11, z * 1.7), (hx - 1, hy + 17, z * 1.9)], [2.6, 2, .4], 'bone')
    elif helm == 1:
        s.poly([(hx - 3, hy + 6), (hx + 2, hy + 7), (hx + 13, hy + 11 + S1(t) * 2), (hx + 9, hy + 3), (hx + 5, hy)], 0, 2, 'redcloth')
        s.limb((hx - 6, hy + 5, 1), (hx + 6, hy + 5, 1), 1.3, 1.3, trim)
    else:
        for i in range(5):
            s.limb((hx - 5 + i * 2.6, hy + 5, 2), (hx - 7 + i * 3.6, hy + 12 + (2 if i == 2 else 0), 2), 1.6, .4, trim)
    for z, side in ((-9, 0), (9, 1)):
        if side:
            h = (x - 13 - max(0, a) * 10, 30 + b + max(0, -a) * 26 - max(0, a) * 2, 10)
        else:
            h = (x - 11 + (3 if a else 0), 28 + b, -9)
        sh = (x + 1 - ln * .6 + (-1 if side else 2), 42 + b, z)
        if side and weapon:
            weapon(s, h, a)
        leg(s, sh, h, 9.6 * max(1, wide * .95), 4.2 * wide, 3.6 * wide, body, 1 if (side and a < 0) else -1)
        s.ball((sh[0], sh[1] + 1, z), (6.4 * wide, 5.4 * wide, 5.2), body)
        s.limb((sh[0] - 5 * wide, sh[1] - 2, z + 3), (sh[0] + 5 * wide, sh[1] - 2.4, z + 3), 1.2, 1.2, trim)
        s.ball(h, 3.8 * wide, body)
        if shield and not side:
            s.ball((h[0] - 4, h[1] + 2, 4), (4.6, 15, 11), body)
            s.ring((h[0] - 5, h[1] + 2, 8), 9.4, 1.4, trim, squash=1.5)
            s.ball((h[0] - 6, h[1] + 2, 13), 3, core)
    return s


def red_smith(t, a):
    def w(s, h, a):
        an = np.pi / 2 + .5 + a * 1.3 if a >= 0 else np.pi / 2 - .5
        tip = (h[0] + np.cos(an) * 22, h[1] + np.sin(an) * 22)
        bt = (h[0] - np.cos(an) * 9, h[1] - np.sin(an) * 9)
        s.limb((*bt, 11), (*tip, 11), 1.7, 1.7, 'wood')
        s.box((*tip, 11), (7, 9.5, 7), 'darksteel', rot=an, rnd=1.8)
        s.box((*rotp((tip[0], tip[1] + 9), an, tip), 11), (7.2, 1.6, 6.8), 'ember', rot=an, rnd=.6)
    return armored(t, a, 'marrow', 'darksteel', 'ember', w, 0, 1.22)


def cell_knight(t, a):
    def w(s, h, a):
        an = np.pi * .82 + a * .28 if a >= 0 else np.pi * .5
        c, n = np.array([np.cos(an), np.sin(an)]), np.array([-np.sin(an), np.cos(an)])
        q = lambda i, j: tuple(np.array(h[:2]) + c * i + n * j)
        s.poly([q(3, -2.4), q(24, -2.6), q(31, 0), q(24, 2.6), q(3, 2.4)], 11, 1.7, 'ruby', bevel=2.4)
        s.limb((*q(3, -5), 11), (*q(3, 5), 11), 1.6, 1.6, 'gold')
        s.limb((*q(-6, 0), 11), (*q(2, 0), 11), 1.4, 1.4, 'leather')
    return armored(t, a, 'steel', 'gold', 'ruby', w, 1, .92, True, 'redcloth')


def splinter(t, a):
    s = Sculpt()
    b = S1(t) * 1
    x, y = -a * 11, 23 + b
    for i in range(4):
        for z in (-1, 1):
            up = max(0, -a) * 12 * (i == 0)
            fx = x + [-26, -13, 15, 29][i] + z * 1.6 + S1(t, i * .3 + z * .2)
            kx, ky = x + [-19, -11, 12, 20][i], y + 16 + (i % 3 == 0) * 3 + up * .4
            s.limb((x + (i - 1.5) * 4, y, z * 5), (kx, ky, z * 10), 2.2, 2.5, 'pearl')
            s.limb((kx, ky, z * 10), (fx, 1 + up, z * 13), 2.5, .3, 'ruby' if i in (0, 3) else 'pearl')
    s.ball((x + 6, y + 1, 0), (11, 9, 9), 'marrow')
    rng = np.random.RandomState(4)
    for i in range(9):
        an = .1 + i * .34
        L = 10 + rng.rand() * 9
        o = (x + 7 + np.cos(an) * 7, y + 2 + np.sin(an) * 5)
        e = (o[0] + np.cos(an) * L, o[1] + np.sin(an) * L)
        s.limb((*o, 5 * np.cos(i * 2)), (*e, 8 * np.cos(i * 2)), 3, .3, 'ruby' if i % 2 else 'pearl')
    s.ball((x - 8, y - 1, 3), (7.4, 6, 6.4), 'marrow', 1.5)
    for i, (dx, dy, r) in enumerate(((-13, 1, 2), (-9, 3, 2.3), (-14, -3, 1.4), (-6, 5, 1.4), (-10, -2, 1.7))):
        s.ball((x + dx, y + dy, 8.4), r, 'ichor')
    for z in (0, 5):
        s.limb((x - 13, y - 5, z), (x - 18 - max(0, a) * 4, y - 10, z), 1.8, .3, 'ruby')
    return s


def marrow_leech(t, a):
    s = Sculpt()
    pts, rs = [], []
    for i in range(12):
        u = i / 11
        px = -10 - a * 13 * (1 - u) + 34 * u ** 1.15 + S1(t, u) * 1.5
        py = 9 + 30 * (1 - u) ** 2.2 - max(0, a) * 14 * (1 - u) ** 3 + max(0, -a) * 8 * (1 - u) ** 2 + max(0, S1(t, u * 1.1)) * 3 * u
        pts.append((px, py, 0))
        rs.append(5 + 6.5 * np.sin(min(1, u * 1.15 + .12) * 2.6))
    for p, r in zip(pts[::-1], rs[::-1]):
        s.ball((p[0], max(p[1], r * .8), 0), (r * .8, r, r), 'gore', 1.4)
    for i in range(2, 11, 2):
        p, r = pts[i], rs[i]
        s.ball((p[0], max(p[1], r * .8) + r * .3, r * .78), (2, 2.2, 1.6), 'ichor')
    hx, hy = pts[0][:2]
    d = np.array([-1, .1 - a * .3])
    d = d / np.hypot(*d)
    hx, hy = hx + d[0] * 5, hy + d[1] * 5
    R = 8 + abs(a) * 3
    s.ball((hx, hy, 3), (R * .72, R, R * .9), 'gore', 3)
    s.ball((hx - 5.5, hy, 6), (R * .6, R * .78, R * .8), 'ink', 0, '-')
    s.ball((hx, hy, 3), (R * .4, R * .7, R * .6), 'ink')
    for k, (q, L) in enumerate(((.86, .45), (.56, .25))):
        for i in range(11 - k * 3):
            an = i / (11 - k * 3) * TAU + k * .3
            s.limb((hx - 2.4 + k * 1.5 + np.cos(an) * R * .5 * q, hy + np.sin(an) * R * q, 9 - k * 3), (hx - 2.6 + np.cos(an) * R * .5 * L, hy + np.sin(an) * R * L, 9 - k * 3), 1.2, .2, 'bone')
    return s


# ------------------------------------------------------------------ the Heart
def pulse_wraith(t, a):
    s = Sculpt()
    b = S1(t) * 2 + 5
    x = -a * 13
    p = 1 + max(0, S1(t, .25)) * .14
    pts = [(x - 6, 47 + b), (x + 6, 47 + b), (x + 12, 34 + b), (x + 15 + S1(t) * 2, 18 + b), (x + 22 + S1(t, .2) * 3, 3 + b), (x + 13 + S1(t, .3) * 2, 11 + b), (x + 10 + S1(t, .4) * 3, -2 + b), (x + 4, 9 + b), (x + S1(t, .6) * 2, 0 + b), (x - 5, 13 + b), (x - 10, 32 + b)]
    s.poly(pts, 0, 5, 'gore', bevel=4)
    for i in range(3):
        s.limb((x - 4 + i * 5, 36 + b, 5), (x + 2 + i * 6 + S1(t, i * .2) * 2, 10 + b, 3), 2, .8, 'redcloth', 1.4)
    s.ball((x, 34 + b, 3), (6, 7, 5), 'ink', 0, '-')
    s.ball((x, 34 + b, 0), (6, 7, 3), 'ink')
    s.ball((x - .6, 34 + b, 4), (4 * p, 4.8 * p, 3.6 * p), 'ember')
    for i in range(3):
        for q in (-1, 1):
            s.chain([(x + q * 7, 40 + b - i * 5, 4), (x + q * 3.4, 38.6 + b - i * 5, 8), (x + q * 1.4, 37.6 + b - i * 5, 8)], [1.3, 1.1, .5], 'bone')
    hy = 52 + b
    s.ball((x - 1, hy, 0), (7.4, 8.4, 7), 'redcloth')
    s.limb((x + 2, hy + 5, 0), (x + 13, hy + 7 + S1(t, .1) * 2, 0), 4, .5, 'redcloth', 3)
    s.ball((x - 3.4, hy - 1, 5), (4.6, 5.6, 4.4), 'ink', 0, '-')
    s.ball((x - 2, hy - 1, 1), (5, 5.6, 4), 'ink')
    for ex in (-5, -.6):
        s.ball((x + ex, hy + .4, 4), (1.5, 1.1, 1), 'ember')
    for z in (-6, 7):
        h = (x - 14 - max(0, a) * 11, 34 + b + max(0, -a) * 20 + z * .4, z)
        leg(s, (x - 2, 43 + b, z), h, 10, 3.6, 2, 'redcloth', 1 if a < 0 else -1)
        for i in (-1, 0, 1):
            s.chain([h, (h[0] - 5, h[1] + i * 3.4, z), (h[0] - 9, h[1] + i * 4 - 3, z)], [1.4, 1.1, .3], 'bone')
    return s


def vein_serpent(t, a):
    s = Sculpt()
    pts, rs = [], []
    n = 22
    for i in range(n):
        u = i / (n - 1)
        an = u * 9.5
        R = 15 * (1 - .15 * u)
        if u < .32:
            w = u / .32
            px = -11 - a * 15 * (1 - w) + w * 4 + np.sin(w * 3.2) * 9 + S1(t, w * .5) * 1.2
            py = 52 - w * 38 - max(0, a) * 16 * (1 - w) + max(0, -a) * 3
            pz = 3
        else:
            w = (u - .32) / .68
            px = 6 + np.cos(-1.9 + w * 9) * 17
            py = 7 + w * 9 + S1(t, w) * .5
            pz = np.sin(-1.9 + w * 9) * -8
        pts.append((px, py, pz))
        rs.append(5.2 + 1.8 * np.sin(min(1, u * 1.4) * 3) - 3 * max(0, u - .8) * 4 * .8)
    s.chain(pts, rs, 'flesh', .6)
    for i in range(0, n - 3):
        p, r = pts[i], rs[i]
        s.ball((p[0] - (2 if i < 7 else 0), p[1] - (0 if i < 7 else r * .3), p[2] + r * .66), (r * .55, r * .5, r * .5), 'paleflesh', .5)
    for i in range(1, 8):
        p, r = pts[i], rs[i]
        s.limb((p[0] + r * .6, p[1] + 1, 1), (p[0] + r + 5, p[1] + 5, 0), 2, .3, 'ruby')
    hx, hy = pts[0][0] - 3, pts[0][1] + 2
    o = 3 + max(0, -a) * 6 + (7 if a > .2 else 0)
    s.limb((hx + 1, hy + 2, 3), (hx - 11, hy + o * .3, 3), 6.4, 3.4, 'flesh', 2)
    s.limb((hx + 1, hy - 2, 3), (hx - 9, hy - 3 - o * .8, 3), 4.4, 2.2, 'flesh', 2)
    s.ball((hx - 8, hy - o * .3 - .4, 6), (6, o * .42 + .3, 7), 'ink', 0, '-')
    for z in (1, 6):
        s.limb((hx - 10, hy - 1 + o * .3, z), (hx - 10.6, hy - 7 + o * .1, z), 1.2, .2, 'pearl')
    s.ball((hx - 3, hy + 5, 8), (2.6, 2, 2), 'ichor')
    s.limb((hx - 3.4, hy + 6.4, 9.4), (hx - 3, hy + 3.8, 9.8), .7, .7, 'ink')
    for z in (-2, 7):
        s.chain([(hx + 3, hy + 6, z), (hx + 9, hy + 12, z), (hx + 16, hy + 12, z)], [2.4, 1.8, .3], 'ruby')
    if a > .2 or t < .34:
        s.chain([(hx - 10, hy - 3, 4), (hx - 17, hy - 4, 4), (hx - 21, hy - 2, 4)], [1, .8, .3], 'pink')
        s.limb((hx - 17, hy - 4, 4), (hx - 21, hy - 7, 4), .8, .3, 'pink')
    return s


def clot_brute(t, a):
    s = Sculpt()
    b = S1(t) * 1
    x = -a * 9
    for z, d in ((-6, 11), (7, -4)):
        leg(s, (x + 5, 21 + b, z), (x + d, 3, z), 10.4, 7.4, 5.6, 'gore', -1)
        s.ball((x + d - 2, 3, z), (7, 3.4, 5), 'gore', 1)
    s.ball((x + 5, 25 + b, 0), (13, 11, 10), 'gore')
    s.ball((x + 2 - a * 3, 40 + b, 0), (17, 14, 12), 'gore', 4)
    rng = np.random.RandomState(9)
    for i in range(13):
        an = rng.rand() * TAU
        q = rng.rand() ** .5
        s.ball((x + 3 + np.cos(an) * 14 * q - a * 2, 37 + b + np.sin(an) * 14 * q, 8 * (1 - q * .7) + 2), 2.8 + rng.rand() * 2.6 + S1(t, i * .13) * .4, 'ruby' if i % 4 == 0 else 'gore', 1)
    hx, hy = x - 12 - a * 5, 45 + b - max(0, a) * 3
    s.ball((hx, hy, 6), (6.4, 6, 6), 'gore', 1.5)
    s.limb((hx - 5, hy + 1.8, 11), (hx + 2, hy + 1, 12), 1.2, 1.2, 'ember')
    s.ball((hx - 3, hy - 3.6, 11), (3, 1.4, 2.6), 'ink')
    for i in range(3):
        s.limb((hx - 5 + i * 2, hy - 4.6, 12.6), (hx - 5 + i * 2, hy - 1.8, 12.8), .8, .2, 'bone')
    for z in (-11, 12):
        up = max(0, -a) * 34
        h = (x - 17 - max(0, a) * 12 + (4 if z < 0 else 0), 13 + b + up - max(0, a) * 4, z)
        leg(s, (x + 1 - a * 3, 44 + b, z * .9), h, 17.5, 7.6, 6.4, 'gore', -1 if not up else 1)
        s.ball(h, (8, 7.6, 7), 'ruby', 2)
        for i in range(3):
            s.ball((h[0] - 6, h[1] - 3 + i * 4, z + 3), 2.5, 'gore', .6)
    for i in range(3):
        s.limb((x + 9 + i * 4, 50 + b - i * 4, -2), (x + 13 + i * 5, 58 + b - i * 5, -3), 3, 2.4, 'paleflesh', 1)
        s.ball((x + 13.3 + i * 5, 59 + b - i * 5, -2), (2, 1.2, 2), 'ink')
    return s


def valve_guard(t, a):
    def w(s, h, a):
        an = np.pi * .53 + max(0, a) * 1.35 - max(0, -a) * .25
        c, n = np.array([np.cos(an), np.sin(an)]), np.array([-np.sin(an), np.cos(an)])
        q = lambda i, j: tuple(np.array(h[:2]) + c * i + n * j)
        s.limb((*q(-24, 0), 11), (*q(24, 0), 11), 1.5, 1.5, 'darksteel')
        s.poly([q(14, 1), q(17, 9), q(24, 13), q(31, 11), q(28, 3), q(38, 0), q(28, -3), q(25, -5), q(14, -1)], 11, 1.7, 'gold', bevel=2)
        s.ball((*q(22, 0), 12.6), 2.6, 'ruby')
    return armored(t, a, 'redcloth', 'gold', 'ember', w, 2, 1.04, False, 'cloth')


# ------------------------------------------------------------------ the Skull
def thought_eel(t, a):
    s = Sculpt()
    pts, rs = [], []
    n = 16
    for i in range(n):
        u = i / (n - 1)
        px = -16 - a * 14 * (1 - u) + u * 48
        py = 36 + np.sin(TAU * (t + u * 1.15)) * (3 + 11 * u) - max(0, a) * 3 * (1 - u)
        pts.append((px, py, 0))
        rs.append(7.4 * (1 - u) ** .55 + .8)
    s.chain(pts, rs, 'mind', .8)
    for i in range(1, n - 1):
        p, r = pts[i], rs[i]
        s.poly([(p[0] - 1, p[1] + r * .7), (p[0] + 5, p[1] + r + 7 + S1(t, i * .2) * 2), (p[0] + 4.6, p[1] + r * .6)], 0, .8, 'pink', bevel=.5)
        s.poly([(p[0] - 1, p[1] - r * .7), (p[0] + 5, p[1] - r - 5 + S1(t, i * .2) * 2), (p[0] + 4.6, p[1] - r * .6)], 0, .8, 'violet', bevel=.5)
        if i % 2:
            s.ball((p[0], p[1], r * .86), (1.6, 1.5, 1.2), 'pink')
    hx, hy = pts[0][:2]
    s.ball((hx - 1, hy, 1), (9.6, 8, 7.6), 'mind', 2)
    for i in range(5):       # exposed convolutions
        s.chain([(hx - 5 + i * 3.2, hy + 4 + (i % 2) * 2, 5), (hx - 3.6 + i * 3.2, hy + 8 - (i % 2), 3), (hx - 2 + i * 3.2, hy + 5, 6)], [2.1, 2.2, 2], 'pink', .3)
    m = 1.6 + abs(a) * 3.6
    s.ball((hx - 9, hy - 3, 4), (6, m, 6), 'ink', 0, '-')
    s.ball((hx - 5, hy - 3, 3), (4, m, 4), 'ink')
    for i in range(4):
        s.limb((hx - 9 + i * 2, hy - 3 + m, 6.4), (hx - 9.4 + i * 2, hy - 6 + m, 6.6), .8, .2, 'white')
    eye(s, hx - 4.4, hy + 2.2, 7.6, 2.6, 'soul')
    for z in (-3, 6):
        s.chain([(hx - 6, hy - 5, z), (hx - 11, hy - 13 + S1(t, .1), z), (hx - 8, hy - 21 + S1(t, .3) * 2, z)], [1.2, .9, .4], 'violet')
    return s


def eye_acolyte(t, a):
    s = Sculpt()
    b = S1(t) * 1.4
    x = -a * 8
    robed(s, x + 3, b, 'black', 'gold', h=38, w=10, flare=15, t=t)
    s.poly([(x - 7, 40 + b), (x + 12, 40 + b), (x + 14, 28 + b), (x + 2, 22 + b), (x - 9, 29 + b)], 5, 3, 'violet', bevel=2)
    s.limb((x - 8, 30 + b, 9), (x + 2, 23.6 + b, 9.4), .9, .9, 'gold')
    s.limb((x + 2, 23.6 + b, 9.4), (x + 13, 29 + b, 8.6), .9, .9, 'gold')
    hx, hy = x - 1 - max(0, a) * 4, 55 + b * 1.4
    for i in range(6):
        s.chain([(hx + 1, hy - 8, -1), (hx - 5 + i * 2.6 + S1(t, i * .2), hy - 15, 0)], [1.8, 1], 'flesh')
    s.ball((hx, hy, 0), 11, 'pearl')
    for i in range(7):
        an = -1.1 + i * .37
        s.chain([(hx + np.cos(an) * 9, hy + np.sin(an) * 9, 4), (hx + np.cos(an + .2) * 6, hy + np.sin(an + .2) * 6, 8.6)], [.9, .3], 'gore')
    s.ball((hx - 4.6, hy - .4, 6), 6.4, 'amethyst')
    s.ball((hx - 6.4, hy - .4, 9), 4 - max(0, a) * 1.2, 'ink')
    s.ball((hx - 7.4, hy + 2, 12.6), 1.1, 'white')
    s.ring((hx, hy, -5), 15.5, 1, 'gold')
    for i in range(12):
        an = i / 12 * TAU + t * TAU / 12
        s.limb((hx + np.cos(an) * 16, hy + np.sin(an) * 16, -5), (hx + np.cos(an) * (20 if i % 2 else 22), hy + np.sin(an) * (20 if i % 2 else 22), -5), 1.3, .3, 'gold')
    for z in (-7, 9):
        h = (x - 12 - max(0, a) * 6, 34 + b + abs(a) * 7 + z * .3, z)
        leg(s, (x + 1, 36 + b, z), h, 8, 3.8, 3, 'black', -1)
        s.ball(h, 2.3, 'paleflesh')
    if abs(a) > .2:
        s.ball((x - 17 - max(0, a) * 10, 40 + b, 8), 3 + abs(a) * 1.8, 'pink')
    return s


def synapse_spider(t, a):
    s = Sculpt()
    b = S1(t) * 1.2
    x, y = -a * 12, 27 + b
    for i in range(4):
        for z in (-1, 1):
            up = max(0, -a) * 14 * (i == 0)
            fx = x + [-29, -15, 17, 31][i] + z * 2
            kx, ky = x + [-20, -12, 13, 22][i], y + 14 + (i % 3 == 0) * 4 + S1(t, i * .3 + z * .25)
            s.chain([(x + (i - 1.5) * 4, y, z * 5), (kx, ky, z * 10), ((kx + fx) / 2 - 1, (ky + 1 + up) / 2, z * 12), (fx, 1.4 + up, z * 13)], [1.7, 1.3, 1.1, .6], 'violet')
            s.ball((kx, ky, z * 10), 2.2, 'pink')
            s.ball((fx, 1.6 + up, z * 13), 1.5, 'pink')
    s.ball((x + 5, y + 5, 0), (15, 12, 12), 'mind')
    s.limb((x - 9, y + 9, 10), (x + 19, y + 13, 5), 1, 1, 'ink', 0, '-')
    rng = np.random.RandomState(2)
    for i in range(13):
        px, py = x - 6 + (i % 5) * 5.6 + rng.rand() * 2, y + 1 + (i // 5) * 6 + rng.rand() * 2
        z = 11.5 - ((px - x - 5) / 15) ** 2 * 9 - ((py - y - 5) / 12) ** 2 * 7
        an = rng.rand() * 3
        s.chain([(px - 3 * np.cos(an), py - 3 * np.sin(an), z), (px + 1.5 * np.sin(an), py, z + 1), (px + 3 * np.cos(an), py + 3 * np.sin(an), z)], [1.9, 2.1, 1.8], 'mind', .4)
    for i in range(3):
        k = int(t * 6 + i * 2) % 6
        s.ball((x - 3 + k * 4, y + 12 - abs(k - 2.5), 9), 1.7, 'pink')
    s.ball((x - 11, y - 1, 4), (6.4, 5.6, 6), 'violet', 1.5)
    for i, (dx, dy, r) in enumerate(((-15, 1, 2.1), (-11, 2.6, 2.1), (-16, -3, 1.3), (-8, 3.4, 1.4))):
        s.ball((x + dx, y + dy, 9.4), r, 'soul')
    for z in (3, 8):
        s.limb((x - 14, y - 4, z), (x - 17 - max(0, a) * 5, y - 11, z), 1.7, .3, 'white')
    return s


def dream_twin(t, a):
    import hero as hm
    keys = dict(bob=S1(t) * .9, sway=S1(t, .15) * 1.2, wang=1.)
    if a < 0:
        keys = dict(lean=-.35, hand=(0, 42), wang=2.75, foot1=(-6, 0), foot2=(5, 0))
    elif a > .5:
        keys = dict(lean=.8, hand=(21, 25), wang=-.35, foot1=(-9, 0), foot2=(11, 0), cape=1)
    elif a > 0:
        keys = dict(lean=.35, hand=(15, 24), wang=.3, foot1=(-6, 0), foot2=(8, 0), cape=.4)
    s = hm.hero('sickle', **keys)
    remap = {'cloth': 'black', 'redcloth': 'violet', 'leather': 'darksteel', 'bone': 'gold', 'oldbone': 'gold', 'ichor': 'pink', 'gold': 'pearl', 'brass': 'pearl'}
    for p in s.p:
        p.mat = remap.get(p.mat, p.mat)
    s.px = [(x, y, 'ff8ec2' if i % 2 else 'ffe0ec') for i, (x, y, c) in enumerate(s.px)]
    s.mirror = True
    return s


# ------------------------------------------------------------------ the bosses
def ossuary(t, a):
    """Every skeleton in the Ribs, wearing itself."""
    s = Sculpt()
    b = S1(t) * 1.6
    x = -a * 14
    for z, d in ((-13, 22), (13, -12)):
        leg(s, (x + 8, 48 + b, z), (x + d, 7, z), 24, 9, 7, 'bone', -1, 'oldbone')
        s.ball((x + d - 5, 5, z), (14, 6, 9), 'oldbone')
        for i in range(3):
            s.limb((x + d - 14, 5, z + i * 6 - 6), (x + d - 23, 2, z + i * 6 - 6), 3, .6, 'bone')
    s.ball((x + 8, 50 + b, 0), (18, 10, 13), 'oldbone')
    s.chain([(x + 8, 52 + b, -3), (x + 11, 70 + b, -4), (x + 4 - a * 4, 92 + b, -3)], [7, 6.4, 7], 'oldbone', 1)
    s.ball((x + 1 - a * 3, 76 + b, 0), (13 + S1(t) * 1, 15 + S1(t), 10), 'soul')
    for i in range(6):
        y = 91 - i * 7 + b
        w = [20, 24, 25, 24, 21, 16][i]
        cx = x + 5 - a * 4 * (1 - i / 6)
        for q in (-1, 1):
            s.chain([(cx + 3, y + 3, -8), (cx + q * w, y + 1, -1), (cx + q * w * .86, y - 5, 10), (cx + q * 5 - 3, y - 8, 15)], [3, 3, 2.7, 1.6], 'bone')
    s.limb((x - a * 4, 86 + b, 15), (x + 2, 50 + b, 14), 3, 2, 'oldbone')
    for z in (-22, 24):
        up = max(0, -a) * 52
        sh = (x + 6 - a * 5 + (-2 if z > 0 else 6), 95 + b, z)
        h = (x - 31 - max(0, a) * 22 + (12 if z < 0 else 0), 34 + b + up - max(0, a) * 12, z)
        leg(s, sh, h, 34, 7.4, 6, 'bone', 1 if up else -1, 'oldbone')
        s.ball(h, (9, 9, 8), 'oldbone')
        for i in range(4):
            ex = (h[0] - 10, h[1] + 7 - i * 5, z + 4)
            s.chain([h, ex, (ex[0] - 11, ex[1] - 6, z + 5)], [3, 2.7, .5], 'bone')
        for i in range(3):    # skulls for a pauldron
            c = (sh[0] - 9 + i * 9, sh[1] + 5 - abs(i - 1) * 4, z + 3)
            s.ball(c, (6.4, 6.4, 6), 'bone')
            s.ball((c[0] - 2.6, c[1], c[2] + 6), 1.7, 'ink')
            s.ball((c[0] + 1.6, c[1], c[2] + 6), 1.7, 'ink')
            s.limb((c[0] - 2.4, c[1] - 4, c[2] + 5), (c[0] + 1.6, c[1] - 4, c[2] + 5), .8, .8, 'ink')
    hx, hy = x - 8 - a * 10, 113 + b * 1.3 - max(0, a) * 7
    s.chain([(x + 4 - a * 4, 95 + b, 0), (hx + 3, hy - 6, 2)], [7, 6], 'oldbone')
    s.ball((hx, hy + 5, 4), (17, 16, 16), 'bone')
    s.ball((hx - 7, hy - 5, 8), (11, 8, 11), 'bone', 4)
    jw = 4 + abs(a) * 7
    s.limb((hx + 5, hy - 8 - jw * .3, 6), (hx - 13, hy - 12 - jw, 10), 5, 4.4, 'oldbone')
    for i in range(6):
        s.limb((hx - 16 + i * 3.4, hy - 9, 17 - i * .4), (hx - 16 + i * 3.4, hy - 13.4, 17 - i * .4), 1.6, .8, 'pearl')
        s.limb((hx - 15 + i * 3.2, hy - 10 - jw, 14 - i * .5), (hx - 15 + i * 3.2, hy - 6.6 - jw, 14 - i * .5), 1.4, .6, 'pearl')
    for dx, r in ((-10, 4.8), (3, 5.2)):
        s.ball((hx + dx, hy + 3, 18), (r, r * 1.05, 7), 'ink', 0, '-')
        s.ball((hx + dx, hy + 3, 11), (r * .9, r, 5), 'ink')
        s.ball((hx + dx - .8, hy + 3, 15), 2.4, 'soul')
    s.ball((hx - 7, hy - 3.6, 20), (2, 3, 4), 'ink', 0, '-')
    for i in range(7):     # crown of ribs
        an = 2.75 - i * .41
        p0 = (hx + np.cos(an) * 13, hy + 7 + np.sin(an) * 12)
        L = 15 + 7 * np.sin(i / 6 * np.pi)
        s.chain([(*p0, 2), (p0[0] + np.cos(an) * L * .6, p0[1] + np.sin(an) * L * .6, 2), (p0[0] + np.cos(an - .35) * L, p0[1] + np.sin(an - .2) * L, 2)], [3.4, 2.6, .5], 'gold')
    return s


def last_breath(t, a):
    s = Sculpt()
    b = S1(t) * 4
    x, y = -a * 16, 100 + b
    p = 1 + S1(t, .25) * .05 - a * .07
    s.ball((x, y, 0), (45 * p, 36 / p, 34 * p), 'lung')
    s.ball((x, y - 30, 0), (46, 22, 40), None, 5, '-')
    for i in range(11):
        u = i / 10
        ax = x - 34 + u * 68
        L = 74 + 14 * np.sin(i * 2.1)
        pts = [(ax + S1(t, u + j * .16) * (2 + j * 2.6) - max(0, a) * j * 6 * (1 - u), y - 4 - L * j / 6, (i % 3 - 1) * 9) for j in range(7)]
        s.chain(pts, [3.4, 3, 2.6, 2.2, 1.7, 1.2, .5], 'lung' if i % 2 else 'violet')
        if i % 2 == 0:
            s.ball(pts[4], 2.4, 'soul')
    for i in range(9):
        an = np.pi * (i + .5) / 9
        s.chain([(x + np.cos(an) * 44 * p, y - 9, np.sin(an) * 16), (x + np.cos(an) * 34, y + 18, 14 + np.sin(an) * 12), (x + np.cos(an) * 9, y + 33 / p, 8)], [3.4, 2.4, 1], 'paleflesh', 2)
        s.ball((x + np.cos(an) * 45 * p, y - 13 + S1(t, i * .15) * 1.5, np.sin(an) * 18), 4.4, 'paleflesh', 1.5)
    for i in range(3):      # chimneys that exhale
        s.limb((x + 8 + i * 12, y + 27 - i * 6, 0), (x + 13 + i * 15, y + 46 - i * 8, -2), 5, 3.8, 'lung', 3)
        s.ball((x + 13.5 + i * 15, y + 48 - i * 8, -1), (3.4, 2, 4), 'ink')
    # porcelain mask hanging beneath the bell
    mx, my = x - 20 - a * 6, y - 14
    s.ball((mx, my, 26), (17, 22, 12), 'pearl')
    s.ball((mx - 7, my + 4, 39), (4.6, 2.6, 6), 'ink', 0, '-')
    s.ball((mx + 6.4, my + 4, 39), (4.6, 2.6, 6), 'ink', 0, '-')
    s.ball((mx - 7, my + 4, 32.4), (4.4, 2.4, 3), 'soul')
    s.ball((mx + 6.4, my + 4, 32.4), (4.4, 2.4, 3), 'soul')
    m = 3 + abs(a) * 5 + S1(t) * .8
    s.ball((mx - 1, my - 10, 38), (4.4, m, 7), 'ink', 0, '-')
    s.ball((mx - 1, my - 10, 30), (4.4, m, 3), 'ink')
    s.limb((mx - 1, my + 1, 37.6), (mx - 1.6, my - 4, 39.4), 1.2, 1.9, 'pearl', 1)
    for q in (-7, 6.4):
        s.limb((mx + q, my, 36.4), (mx + q, my - 13, 34), .9, .5, 'gold')
    s.ring((mx, my + 1, 24), 19, 1.7, 'gold', squash=1.24)
    for i in range(7):
        an = .35 + i * .41
        s.limb((mx + np.cos(an) * 19, my + 1 + np.sin(an) * 23, 24), (mx + np.cos(an) * 27, my + 1 + np.sin(an) * 32, 24), 2, .4, 'gold')
    return s


def hunger(t, a):
    s = Sculpt()
    b = S1(t) * 2
    x = -a * 15
    for i in range(6):
        ax = x + 12 + (i % 3) * 18
        s.chain([(ax, 18, -20 + i * 7), (ax + 14, 8 + S1(t, i * .2) * 2, -22 + i * 8), (ax + 28, 5, -20 + i * 7)], [10, 8, 4], 'flesh', 2)
    s.ball((x + 22, 48 + b * .5, 0), (45, 44, 34), 'flesh')
    s.ball((x + 40, 30, 0), (34, 28, 30), 'flesh', 8)
    for i, (dx, dy, r) in enumerate(((36, 84, 13), (56, 66, 14), (12, 90, 10), (62, 42, 12), (45, 55, 13), (52, 24, 12))):
        s.ball((x + dx, dy + b * .5, 10 + (i % 2) * 12), r + S1(t, i * .17), 'flesh' if i % 2 else 'bile', 4)
    c = (x - 8, 52 + b)
    o = 25 + S1(t) * 2 + max(0, -a) * 7 - max(0, a) * 9
    s.ball((*c, 12), (27, o + 11, 27), 'gore', 4)
    s.ball((c[0] - 6, c[1], 26), (23, o, 27), None, 0, '-')
    s.ball((c[0] + 4, c[1], 4), (22, o, 12), 'ink')
    for q, L, mt, r in ((1., .62, 'bone', 3.4), (.74, .42, 'oldbone', 2.8)):
        n = 15 if q == 1. else 11
        for i in range(n):
            an = i / n * TAU + (q < 1) * .2
            p0 = (c[0] - 4 + np.cos(an) * 22 * q, c[1] + np.sin(an) * (o + 1) * q, 27 + np.cos(an) * -8 - (1 - q) * 34)
            s.limb(p0, (c[0] - 7 + np.cos(an) * 22 * L, c[1] + np.sin(an) * o * L, p0[2] + 4), r, .4, mt)
    tx = max(0, a) * 24
    s.chain([(c[0] + 4, c[1] - 8, 12), (c[0] - 10, c[1] - o * .7, 27), (c[0] - 25 - tx, c[1] - o * .8 - 6 + tx * .5, 30), (c[0] - 37 - tx * 1.4, c[1] - o * .5 - 9 + S1(t) * 4 + tx * .5, 30)], [8, 7.6, 6, 2.4], 'pink')
    for i, (dx, dy, r) in enumerate(((4, 98, 6), (20, 102, 5), (-10, 91, 4.6), (34, 97, 4), (12, 90, 3.6), (48, 84, 5))):
        eye(s, x + dx, dy + b * .6, 14 - i, r, 'acid' if i % 2 else 'ichor')
    for z in (-26, 30):
        h = (x - 34 - max(0, a) * 10 + (10 if z < 0 else 0), 8 + max(0, -a) * 26, z)
        leg(s, (x + 16, 32, z), h, 28, 7, 4.6, 'flesh', 1)
        for i in range(4):
            s.chain([h, (h[0] - 8, h[1] + 3 - i, z + i * 4 - 6), (h[0] - 15, 1.6 + max(0, -a) * 22, z + i * 5 - 6)], [2.8, 2.4, 1], 'flesh')
    # a fork through the crown, never removed
    s.limb((x + 28, 88 + b * .5, 6), (x + 43, 124 + b * .5, 0), 2.4, 2.4, 'steel')
    s.ball((x + 44, 127 + b * .5, 0), (4.4, 5, 3), 'gold')
    return s


def foundry(t, a):
    s = Sculpt()
    b = S1(t) * 1.4
    x = -a * 12
    for z in (-1, 1):
        for i in range(3):
            fx = x - 26 + i * 30 + z * 4
            leg(s, (x + 4 + i * 8, 34 + b, z * 16), (fx, 3, z * 24), 23, 6.4, 4, 'darksteel', 1 if i == 0 else -1, 'gold')
            s.ball((fx - 1, 3, z * 24), (7, 3.4, 6), 'darksteel')
    s.ball((x + 14, 46 + b, 0), (36, 28, 28), 'marrow')
    s.box((x + 12, 34 + b, 0), (32, 5, 27), 'darksteel', rnd=3)
    for i in range(6):
        s.ball((x - 14 + i * 10.4, 34 + b, 27), 2.1, 'gold')
    # furnace belly
    s.ball((x + 2, 51 + b, 26), (14, 12, 12), 'ink', 0, '-')
    s.ball((x + 2, 51 + b, 14), (14, 12, 8 + S1(t)), 'ember')
    s.ring((x + 2, 51 + b, 24), 14.6, 2.5, 'darksteel', squash=.88)
    for i in range(4):
        s.limb((x - 7 + i * 6, 41 + b, 25), (x - 7 + i * 6, 61 + b, 25), 1.4, 1.4, 'darksteel')
    for i in range(4):     # chimneys
        cx, h = x + 20 + i * 9, [40, 52, 44, 30][i]
        s.limb((cx, 60 + b, -6 + i), (cx + 2 + i * 2, 60 + h + b, -8 + i), 6, 4.8, 'darksteel')
        s.ring((cx + 2 + i * 2, 60 + h + b, -8 + i), 4.6, 1.8, 'gold', tilt=1.2)
        s.ball((cx + 2 + i * 2, 63 + h + b + S1(t, i * .2) * 1.4, -8 + i), (3.4, 5, 3), 'ember')
    # upper body
    s.limb((x + 2, 66 + b, 0), (x - 4 - a * 5, 91 + b, 0), 13, 14, 'marrow', 4)
    for i in range(4):
        s.limb((x - 14 - a * 4, 92 - i * 6 + b, 12 - i), (x + 9 - a * 4, 91 - i * 6 + b, 12 - i), 2, 2, 'darksteel')
    hx, hy = x - 9 - a * 8, 111 + b
    s.ball((hx, hy, 2), (10, 12, 10), 'pearl')
    s.ball((hx + 4, hy + 4, -2), (12, 13, 11), 'darksteel')
    for q in (-6, 1):
        s.ball((hx + q, hy + 1, 13), (2.6, 1.7, 4), 'ink', 0, '-')
        s.ball((hx + q, hy + 1, 9.6), (2.6, 1.7, 2), 'ember')
        s.limb((hx + q, hy - 1.6, 11.4), (hx + q, hy - 10, 9), .9, .6, 'ember')
    s.limb((hx - 5, hy - 6, 11), (hx, hy - 6, 11.6), .9, .9, 'gore')
    for i in range(7):
        an = 2.7 - i * .38
        s.limb((hx + 2 + np.cos(an) * 11, hy + 5 + np.sin(an) * 10, 2), (hx + 2 + np.cos(an) * 20, hy + 5 + np.sin(an) * (19 + (i == 3) * 6), 2), 2.4, .5, 'gold')
    for z, k in ((-17, 0), (18, 1)):
        up = max(0, -a) * 40 if k else 6
        h = (x - 33 - max(0, a) * 14 * k + (0 if k else 10), 66 + b + up - max(0, a) * 30 * k, z)
        sh = (x - 3 - a * 5, 97 + b, z * .85)
        leg(s, sh, h, 22, 7, 5.4, 'marrow', 1 if up > 10 else -1, 'darksteel')
        s.ball(sh, (9.4, 8.4, 7), 'darksteel')
        s.ball(h, 6, 'darksteel')
        if k:
            an = np.pi * .62 + a * 1.1 if a >= 0 else np.pi * .4
            tp = (h[0] + np.cos(an) * 30, h[1] + np.sin(an) * 30)
            s.limb((h[0] - np.cos(an) * 12, h[1] - np.sin(an) * 12, z + 2), (*tp, z + 2), 2.6, 2.6, 'wood')
            s.box((*tp, z + 2), (10, 16, 10), 'darksteel', rot=an, rnd=2.6)
            s.box((*rotp((tp[0], tp[1] + 15), an, tp), z + 2), (10.6, 2.6, 9.6), 'ember', rot=an, rnd=1)
            s.box((*tp, z + 2), (10.8, 3, 10.8), 'gold', rot=an, rnd=1)
        else:
            for i in (-1, 1):
                s.chain([h, (h[0] - 8, h[1] + i * 7, z), (h[0] - 18, h[1] + i * 3, z)], [3, 2.6, 1.4], 'steel')
            s.ball((h[0] - 18, h[1], z), (6, 5, 5), 'ember')
    return s


def unstopped(t, a):
    s = Sculpt()
    beat = max(0, np.sin(TAU * t)) ** 2 * .09 + max(0, np.sin(TAU * t + 2.2)) ** 3 * .04 + abs(a) * .05
    p = 1 + beat
    x, y = -a * 16, 72 + S1(t, .1) * 2
    for i in range(7):     # hanging, grabbing veins
        ax = x - 24 + i * 9
        r = max(0, a) * (28 if i < 3 else 6)
        s.chain([(ax * .8, y - 24, (i % 3 - 1) * 12), (ax + S1(t, i * .2) * 4 - r * .5, y - 46, (i % 3 - 1) * 14), (ax * 1.3 + S1(t, i * .2 + .2) * 7 - r, y - 66 + r * .4, (i % 3 - 1) * 14)], [5, 3.4, 1], 'gore')
    s.ball((x - 2, y + 2, 0), (33 * p, 33 * p, 28 * p), 'flesh')
    s.ball((x - 7, y - 20, 2), (22 * p, 24 * p, 20 * p), 'flesh', 12)
    s.ball((x + 17, y + 13, 3), (19 * p, 20 * p, 19 * p), 'gore', 7)
    s.ball((x - 20, y + 19, 4), (15 * p, 14 * p, 15 * p), 'gore', 6)
    s.chain([(x - 4, y + 24, 0), (x - 8, y + 44, 0), (x + 4, y + 57, -2), (x + 20, y + 52, -4), (x + 27, y + 38, -5)], [11, 10, 9.4, 9, 8], 'paleflesh', 5)
    for i, (dx, L) in enumerate(((-7, 17), (3, 21), (13, 17))):
        s.limb((x + dx, y + 55, -2), (x + dx - 3 + i * 3, y + 58 + L, -3), 4.4, 3.6, 'paleflesh', 3)
        s.ball((x + dx - 3 + i * 3, y + 62 + L, -2), (2.7, 1.5, 3), 'ink')
    s.limb((x - 22, y + 30, -3), (x - 38, y + 45, -4), 7, 5.6, 'violet', 4)
    s.limb((x + 30, y + 20, -3), (x + 46, y + 27, -4), 7, 5.4, 'violet', 4)
    for pts in ([(-30, 12), (-14, 5), (-11, -14), (-2, -34)], [(8, 28), (6, 10), (15, -6), (8, -24)], [(6, 10), (-3, 0)], [(-11, -14), (-23, -20)], [(15, -6), (27, -8)]):
        q = [(x + u * p, y + w * p, 26 * p * np.sqrt(max(.02, 1 - (u / 37) ** 2 - (w / 46) ** 2))) for u, w in pts]
        s.chain(q, [3] * len(q), 'ruby', 1.4)
    # the wound that watches
    o = 9 + max(0, -a) * 4 + a * 2
    s.ball((x - 11, y + 1, 25 * p), (16, o + 5, 9), 'gore', 3)
    s.ball((x - 12, y + 1, 37 * p), (14, o, 14), None, 0, '-')
    s.ball((x - 11, y + 1, 22 * p), (13, 13, 12), 'pearl')
    s.ball((x - 16, y + 1, 29 * p), (7, 7.4, 7), 'ichor')
    s.ball((x - 18.6, y + 1, 33 * p), (2, 5.6, 4), 'ink')
    for i in range(5):       # nails driven in by people who thought that would do it
        an = [2.2, .75, .15, -.55, -2.6][i]
        r0, r1 = 28 * p, 43 * p
        s.limb((x + np.cos(an) * r0, y + np.sin(an) * r0, 10), (x + np.cos(an) * r1, y + np.sin(an) * r1, 13), 2, 2.3, 'gold')
        s.ball((x + np.cos(an) * r1, y + np.sin(an) * r1, 13), (4.6, 4.6, 3), 'gold')
    return s


def dreaming_mind(t, a):
    s = Sculpt()
    b = S1(t) * 3
    x, y = -a * 13, 100 + b
    for i in range(9):
        u = i / 8
        ax = x + 2 + (u - .5) * 44
        pts = [(ax * (1 - j * .06) + S1(t, u + j * .13) * j * 2 - max(0, a) * j * 5 * (1 - u), y - 24 - j * 12, (i % 3 - 1) * 8) for j in range(7)]
        s.chain(pts, [3, 2.6, 2.2, 1.9, 1.5, 1.1, .5], 'violet' if i % 2 else 'mind')
        s.ball(pts[5], 2, 'pink')
    s.chain([(x + 6, y - 20, -4), (x + 9, y - 42, -4), (x + 5 + S1(t) * 2, y - 64, -4)], [8, 6, 3], 'mind', 3)
    s.ball((x + 2, y + 6, 0), (46, 34, 32), 'mind')
    s.ball((x + 25, y - 12, -4), (19, 15, 18), 'violet', 4)
    rng = np.random.RandomState(12)
    for i in range(46):
        an, q = i * 2.39996, np.sqrt((i + .5) / 46) * .95
        u, w = np.cos(an) * q, np.sin(an) * q
        z = 32 * np.sqrt(max(0, 1 - q * q))
        cx, cy = x + 2 + u * 44, y + 6 + w * 32
        if (cx - x + 18) ** 2 + (cy - y + 3) ** 2 < 230:
            continue
        d = an + 1.3 + rng.rand() * .8
        l = 5.4
        r = 4.1 + S1(t, i * .07) * .25
        s.chain([(cx - np.cos(d) * l, cy - np.sin(d) * l, z - 1), (cx + np.sin(d) * 2.4, cy - np.cos(d) * 2.4, z + .8), (cx + np.cos(d) * l, cy + np.sin(d) * l, z - 1)], [r, r, r * .9], 'pink' if (i + int(t * 6) * 7) % 23 == 0 else 'mind', .5)
    s.limb((x - 2, y + 40, 6), (x + 7, y + 38, 14), 1.4, 1.4, 'ink', 0, '-')
    # one patient eye, and the closed ones
    c = (x - 18, y - 3)
    s.ball((*c, 26), (17, 14, 9), 'violet', 3)
    o = 8.4 + max(0, a) * 3.6 - (6 if t > .8 and a == 0 else 0)
    s.ball((c[0] - 1, c[1], 39), (14, o, 13), None, 0, '-')
    s.ball((*c, 24), (13, 12, 12), 'pearl')
    s.ball((c[0] - 4.6, c[1], 31), (7.6, 7.6, 7), 'amethyst')
    s.ball((c[0] - 6.4, c[1], 35), 3.8 + max(0, -a) * 1.4, 'ink')
    s.ball((c[0] - 8.6, c[1] + 3, 38), 1.4, 'white')
    for i in range(3):
        cx, cy = x + 10 + i * 12, y + 1 - abs(i - 1) * -5 - i * 2
        s.ball((cx, cy, 29 - i * 4), (6.4, 5, 5), 'violet', 1)
        s.chain([(cx - 5, cy, 34 - i * 4), (cx, cy - 2, 35.4 - i * 4), (cx + 5, cy, 33 - i * 4)], [.9, .9, .9], 'ink')
    s.ring((x + 2, y + 47, -2), 27, 2.1, 'gold', tilt=1.15)
    for i in range(9):
        an = np.pi * (i + .5) / 9
        s.limb((x + 2 + np.cos(an) * 27, y + 47 + np.sin(an) * 9, -4), (x + 2 + np.cos(an) * 33, y + 53 + np.sin(an) * 15, -4), 2, .4, 'gold')
    return s


ZONES = [
    ('ribs', [bone_tick, marrowhound, rib_crawler, fallen_pilgrim], ossuary, 'ff9a5a'),
    ('lungs', [sighmoth, wheeze, cilia_stalker, choir_husk], last_breath, '8ff0d0'),
    ('gut', [bile_slug, tapeworm_priest, acid_toad, gnawer], hunger, 'd8f05a'),
    ('marrow', [red_smith, cell_knight, splinter, marrow_leech], foundry, 'ffb03c'),
    ('heart', [pulse_wraith, vein_serpent, clot_brute, valve_guard], unstopped, 'ff6a5a'),
    ('skull', [thought_eel, eye_acolyte, synapse_spider, dream_twin], dreaming_mind, 'ff9ae0'),
]
ATT = [-.4, -1, .5, 1, .6, .2]


def render(fn, t, a, rim, boss=False):
    s = fn(t, a)
    w, h, ox = (BW, BH, 98) if boss else (W, H, 48)
    if getattr(s, 'mirror', False):
        from PIL import ImageOps
        return ImageOps.mirror(s.render(w, h, w - ox, 5, rimcol=rim, rimdir=(-.75, .35), key=(.5, .72, .62)))
    return s.render(w, h, ox, 5, rimcol=rim, zr=70 if boss else 60, steps=44 if boss else 34)


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    if sys.argv[2] == 'boss':
        jobs = [(z[2], 0., a, z[3], True) for z in ZONES for a in (0,)]
        cols, zm = 3, 3
    else:
        jobs = [(m, 0.1, a, z[3], False) for z in ZONES for a in (0, 1) for m in z[1]]
        cols, zm = 8, 2
    with Pool(4) as p:
        im = p.starmap(render, jobs)
    sheet(im, cols, zm).save(sys.argv[1])
