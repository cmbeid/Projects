"""Creatures (48 px), guardians (96 px) and the headmaster. Every picture is a function of a phase t, so idles really move."""
from icons import *

def figure(c, k, t, robe_='cloth', trim='gold', head='hood', face='void', eye='ffe08a', held=None, hr='ember', ghost=False, wide=1., lean=0):
    """A robed standing figure, k times the size of a 48 px one. All the faculty are cut from this cloth."""
    b = sin(t * 2 * pi) * .7 * k; X = lambda x: (24 + (x - 24) * wide) * k; Y = lambda y: y * k + b * max(0, (40 - y) / 30)
    P = lambda *q: [(X(x) + lean * k * (40 - y) / 30, Y(y)) for x, y in q]
    sway = cos(t * 2 * pi) * .8
    hem = [(33 + sway, 45), (30, 43 + sway), (27, 46), (24, 43.5), (21, 46), (18, 43 - sway), (15 + sway, 45)] if ghost else [(34, 45), (14, 45)]
    c.poly(P((20, 15), (28, 15), (32, 22), (33, 34), *hem, (15, 34), (16, 22)), robe_, 6 * k, tex=folds(24 * k, 1.15 / k, .2))
    c.line(P((24, 17), (24.4, 30), (24, 43)), 1.6 * k, trim, bev=.8 * k)
    # sleeves
    c.line(P((17.5, 19), (13, 26), (13 + sway * .4, 32)), 5.2 * k, robe_, 6.6 * k, tex=folds(0, .9 / k, .12)); c.ell(X(13 + sway * .4), Y(34), 2.1 * k, 2.2 * k, 'flesh' if face != 'skull' else 'bone')
    hx, hy = (35, 28) if held else (35, 32)
    c.line(P((30.5, 19), (35, 24), (hx, hy)), 5.2 * k, robe_, 6.6 * k, tex=folds(0, .9 / k, .12))
    if held: held(c, k, X(hx + .5), Y(hy + 1), t, hr)
    c.ell(X(hx + .5), Y(hy + 1.6), 2.2 * k, 2.2 * k, 'flesh' if face != 'skull' else 'bone')
    c.line(P((18, 16.5), (24, 19.5), (30, 16.5)), 3 * k, trim, bev=1.4 * k)
    x, y = X(24) + lean * k, Y(11)
    if head == 'hood': c.poly(curve([(x, y - 9.5 * k), (x - 7.5 * k, y - 3 * k), (x - 8 * k, y + 6 * k), (x, y + 8 * k), (x + 8 * k, y + 6 * k), (x + 7.5 * k, y - 3 * k), (x, y - 9.5 * k)]), robe_, 5 * k)
    if face == 'void': c.ell(x, y + .6 * k, 5 * k, 6 * k, 'null', hi=.35).eyes(x, y + .5 * k, 4.6 * k, eye, max(1, round(k)))
    elif face == 'skull': skullat(c, x, y - .8 * k, .56 * k); c.eyes(x, y, 5 * k, eye, max(1, round(k)))
    elif face == 'blank': c.ell(x, y, 5.4 * k, 6.6 * k, 'flesh')
    else:
        c.ell(x, y, 5.4 * k, 6.6 * k, 'flesh' if face != 'drown' else 'moss', lo=.05, hi=.95)
        for q in (-1, 1): c.ell(x + q * 2.4 * k, y - .2 * k, 1.6 * k, 1.3 * k, 'ink', hi=.3)
        c.eyes(x, y - .2 * k, 4.8 * k, eye, max(1, round(k * .7))).line([(x - 1.8 * k, y + 3.6 * k), (x + 1.8 * k, y + 3.4 * k)], .9 * k, 'ink', sep=False).line([(x, y), (x - .5 * k, y + 1.8 * k)], .8 * k, 'stone', sep=False)
        if face == 'beard': c.poly(curve([(x - 5 * k, y + 1.5 * k), (x - 4 * k, y + 7 * k), (x, y + 13 * k), (x + 4 * k, y + 7 * k), (x + 5 * k, y + 1.5 * k), (x, y + 3.4 * k), (x - 5 * k, y + 1.5 * k)]), 'silver', 4 * k, tex=folds(x, 1.6 / k, .2))
        if face == 'hair': c.poly(curve([(x - 5.6 * k, y + 5 * k), (x - 6.6 * k, y - 4 * k), (x, y - 8.6 * k), (x + 6.6 * k, y - 4 * k), (x + 5.6 * k, y + 5 * k), (x + 4 * k, y - 3.4 * k), (x - 3 * k, y - 4 * k), (x - 5.6 * k, y + 5 * k)]), 'iron', 3 * k)
    if head == 'board': c.poly([(x - 5.6 * k, y - 7 * k), (x + 5.6 * k, y - 7 * k), (x + 5.6 * k, y - 3 * k), (x - 5.6 * k, y - 3 * k)], 'cloth', 2 * k).poly([(x, y - 11 * k), (x + 11 * k, y - 7.4 * k), (x, y - 4 * k), (x - 11 * k, y - 7.4 * k)], 'cloth', 1.4 * k, lo=.15).line([(x, y - 7.5 * k), (x + 8.5 * k, y - 6 * k), (x + 9 * k, y + (1 + sway * .5) * k)], .9 * k, 'gold')
    elif head == 'top': c.rect(x - 5 * k, y - 11.5 * k, 10 * k, 7 * k, 'ink', 3 * k).rect(x - 5 * k, y - 8 * k, 10 * k, 2 * k, trim).ell(x, y - 5 * k, 8 * k, 1.8 * k, 'ink')
    elif head == 'wizard': c.ell(x, y - 4.4 * k, 9 * k, 2.4 * k, robe_).poly(curve([(x - 6 * k, y - 5 * k), (x - 2 * k, y - 9 * k), (x + 5 * k, y - 11 * k), (x + 3.4 * k, y - 8 * k), (x + 6 * k, y - 5 * k), (x - 6 * k, y - 5 * k)]), robe_, 4 * k).line([(x - 5.6 * k, y - 6 * k), (x + 5.4 * k, y - 6 * k)], 1.7 * k, trim)
    elif head == 'straw': c.ell(x, y - 4 * k, 10.5 * k, 2.8 * k, 'gold', tex=noise(3, .7, .3)).paint(c.mell(x, y - 5 * k, 5.4 * k, 5 * k) & c.mrect(0, 0, c.w, y - 4 * k), 'gold', 3 * k, tex=noise(4, .7, .3))
    elif head == 'flowers': [c.ell(x + q * k, y + (-5.6 + abs(q) * .35) * k, 2.4 * k, r=('red', 'amber', 'hollow', 'gold', 'red')[i], lo=.2) for i, q in enumerate((-6, -3, 0, 3, 6))]
    elif head == 'halo': c.paint(c.mell(x, y - 9 * k, 8 * k, 2.6 * k) & ~c.mell(x, y - 9 * k, 6 * k, 1.5 * k), 'gold', 1 * k)
def rod(r='wood', top=None):
    def f(c, k, x, y, t, hr):
        c.line([(x, y + 13 * k), (x + 1 * k, y - 20 * k)], 1.9 * k, r)
        if top: top(c, k, x + 1 * k, y - 22 * k, t, hr)
    return f
def orb(c, k, x, y, t, hr): c.ell(x, y, 3.2 * k, r=hr, lo=.2).glow(x, y, (7 + sin(t * 2 * pi) * 1.4) * k, LIGHT[hr], .7)
def rake(c, k, x, y, t, hr): c.line([(x - 5 * k, y + 2 * k), (x + 5 * k, y + 2 * k)], 1.6 * k, 'iron'); [c.line([(x + i * 2.4 * k, y + 2 * k), (x + i * 2.4 * k, y - 3 * k)], 1 * k, 'iron') for i in (-2, -1, 0, 1, 2)]
def tome(c, k, x, y, t, hr): c.poly([(x - 5 * k, y - 6 * k), (x + 5 * k, y - 7 * k), (x + 6 * k, y + 3 * k), (x - 4 * k, y + 4 * k)], hr, 1.5 * k).poly([(x - 3.6 * k, y - 5 * k), (x + 4 * k, y - 5.8 * k), (x + 4.8 * k, y + 2 * k), (x - 2.8 * k, y + 2.8 * k)], 'paper', 1.4 * k); [c.line([(x - 1.6 * k, y + (i * 2 - 3.4) * k), (x + 2.8 * k, y + (i * 2 - 3.9) * k)], .7 * k, 'ink', sep=False) for i in range(3)]
def saw(c, k, x, y, t, hr): c.poly([(x, y), (x + 3 * k, y - 15 * k), (x + 7 * k, y - 15 * k), (x + 3 * k, y + 1 * k)], 'silver', 1.4 * k).line([(x - .5 * k, y + 3 * k), (x + 1.6 * k, y - 2 * k)], 3 * k, 'wood')
def baton(c, k, x, y, t, hr): a = sin(t * 2 * pi) * .5; c.line([(x, y), (x + (6 + a * 4) * k, y - 13 * k)], 1.5 * k, 'paper', .8 * k).glow(x + 6 * k, y - 12 * k, 5 * k, LIGHT[hr], .6)
def pen(c, k, x, y, t, hr): c.poly(curve([(x, y + 3 * k), (x + 2 * k, y - 8 * k), (x + 9 * k, y - 18 * k), (x + 8 * k, y - 8 * k), (x, y + 3 * k)]), 'bone', 2.4 * k, tex=lambda X, Y: np.where((X + Y) % 3 == 0, -.2, 0)).line([(x - 1 * k, y + 6 * k), (x + 1 * k, y - 1 * k)], 1.2 * k, 'ink')
def shovel(c, k, x, y, t, hr): c.poly([(x - 4 * k, y - 4 * k), (x + 4 * k, y - 4 * k), (x + 3 * k, y + 4 * k), (x, y + 6 * k), (x - 3 * k, y + 4 * k)], 'iron', 2 * k).glow(x, y, 7 * k, LIGHT['ember'], .8)
def bird(c, k, x, y, t, hr): crowat(c, x - 1 * k, y - 5 * k, .52 * k, t)
def crowat(c, x, y, k, t, body='ink'):
    f = sin(t * 2 * pi) * 3
    c.poly([(x - 10 * k, y + 5 * k), (x - 21 * k, y + 13 * k), (x - 8 * k, y + 10 * k)], body, 2 * k).ell(x - 2 * k, y + 4 * k, 11 * k, 8 * k, body, lo=.05)
    c.poly(curve([(x + 2 * k, y - 1 * k), (x - 10 * k, y - (4 + f) * k), (x - 19 * k, y + (3 - f) * k), (x - 12 * k, y + 8 * k), (x + 1 * k, y + 8 * k), (x + 2 * k, y - 1 * k)]), body, 3 * k, tex=lambda X, Y: np.where((X + Y * 2) % 5 == 0, .22, 0))
    c.ell(x + 7 * k, y - 5 * k, 6 * k, 5.6 * k, body, lo=.1).poly([(x + 11 * k, y - 7 * k), (x + 21 * k, y - 3 * k), (x + 11 * k, y - 1.5 * k)], 'amber', 1.6 * k, hi=.7).ell(x + 8.6 * k, y - 6 * k, 1.6 * k, r='red', lo=.6); [c.line([(x + q * k, y + 11 * k), (x + q * k, y + 17 * k), (x + (q + 3) * k, y + 17.5 * k)], 1.2 * k, 'amber', hi=.6) for q in (-3, 2)]

A = {}
def actor(f): A[f.__name__.rstrip('_')] = f; return f
wob = lambda t, a=1., p=0.: sin((t + p) * 2 * pi) * a
@actor
def bramble(c, r, t):
    for i, (x, h) in enumerate(((10, 18), (17, 8), (25, 4), (32, 10), (39, 20))): c.line([(24 + (x - 24) * .3, 45), (x + 3, 34), (x - 3 + wob(t, 1.5, i * .2), 22), (x + wob(t, 2, i * .2), h)], 5, 'wood', 1.6); [c.poly([(x + q, y), (x + q + 4 * (1 if i % 2 else -1), y - 2), (x + q, y + 2.4)], 'bone', 1) for q, y in ((0, 30), (-1, 22))]; c.ell(x + wob(t, 2, i * .2), h + 2, 3.6, 3, r, lo=.1); c.ell(x - 3 + wob(t, 1.5, i * .2), 24, 3.6, 3, r)
    c.ell(24, 33, 11, 10, r, tex=noise(5, .9, .5)).ell(24, 33, 7, 5.5, 'null', hi=.4).eyes(24, 32, 7, 'ffd35a', 2)
@actor
def crow(c, r, t): crowat(c, 23, 24, 1.12, t); (r == 'gown') and None
@actor
def scarecrow(c, r, t):
    a = wob(t, 1.4); c.line([(24, 47), (24, 12)], 3, 'wood').line([(5, 21 + a), (43, 21 - a)], 3, 'wood')
    c.poly([(8, 18 + a), (40, 18 - a), (41, 25 - a), (33, 25), (34, 39), (29, 36), (24, 40), (19, 36), (14, 39), (15, 25), (7, 25 + a)], 'cloth', 4, tex=folds(24, .9, .2)).poly([(20, 18), (28, 18), (24, 27)], 'paper', 1.5).line([(24, 20), (23, 30)], 2.4, 'red')
    for x, y in ((6, 23 + a), (42, 23 - a)): [c.line([(x, y), (x + i * 2, y + 6)], 1.1, 'gold') for i in (-1, 0, 1)]
    c.ell(24, 11, 7.4, 7.6, 'gold', hi=.75, tex=noise(6, .8, .3)); c.poly([(18, 9), (22, 9), (20, 13)], 'null', 1, hi=.3).poly([(26, 9), (30, 9), (28, 13)], 'null', 1, hi=.3).line([(19, 15), (22, 16), (24, 15), (27, 16), (29, 14.6)], 1, 'null').eyes(24, 10, 8, 'e2662a')
@actor
def slime(c, r, t):
    q = wob(t, 1.6); c.poly(curve([(4, 44), (6, 30 - q), (15, 17 + q), (24, 14 + q), (34, 18 + q), (42, 30 - q), (45, 44), (4, 44)]), r, 12, tex=noise(9, 1.1, .3)); [c.ell(x, y + q * .5, s, r=r, lo=.5) for x, y, s in ((13, 34, 2.4), (36, 37, 3), (33, 24, 1.8))]
    skullat(c, 24, 28 + q * .6, .62); c.eyes(24, 29 + q * .6, 5.8, 'e4ec99', 1); [c.line([(x, y + q), (x + 1, y - 6 + q)], 1.2, 'verdant').ell(x + 1, y - 6 + q, 1.8, r='red') for x, y in ((14, 18), (32, 17), (23, 14))]
@actor
def eel(c, r, t):
    p = [(6, 42), (20, 44), (36, 38), (38, 28), (24, 24), (12, 18 + wob(t)), (16, 8 + wob(t)), (28, 8 + wob(t, 1.5))]; c.line(p, 7, r, 9, tex=noise(3, .8, .3)); c.line([(x, y - 3.4) for x, y in p[1:6]], 1.6, 'gale'); c.ell(32, 9 + wob(t, 1.5), 7.4, 5.6, r).poly([(33, 10 + wob(t, 1.5)), (43, 7 + wob(t, 3)), (43, 14 - wob(t, 3)), (34, 13)], 'red', 1.5, hi=.6)
    for i in range(3): c.poly([(35 + i * 2.6, 8.5), (37 + i * 2.6, 8.3), (36 + i * 2.6, 11.5)], 'bone', 1, lo=.5)
    c.ell(31, 6.6 + wob(t, 1.5), 1.8, r='gold', lo=.7).glow(31, 7, 6, 'ffe08a', .5)
@actor
def drowned(c, r, t): figure(c, 1, t, 'tide', 'moss', 'none', 'drown', 'd6f4ee', None, wide=.95, lean=wob(t, .8)); c.poly(curve([(17, 15), (17, 5), (24, 2), (31, 5), (31, 15), (28, 8), (22, 9), (17, 15)]), 'moss', 2, hi=.6); [c.line([(x, y), (x + wob(t, .6), y + 6)], 1.2, 'verdant') for x, y in ((18, 21), (30, 25), (21, 33))]
@actor
def jelly(c, r, t):
    q = wob(t, 1.4)
    for i, x in enumerate((12, 17, 22, 27, 32, 37)): c.line([(x, 24), (x + wob(t, 2.4, i * .17), 33), (x + wob(t, 3, .3 + i * .17), 44 - i % 2 * 4)], 2, 'echo' if i % 2 else r, .9)
    c.paint(c.mell(24, 22, 17 + q * .6, 16 - q) & c.mrect(0, 0, 48, 26), r, 12, lo=.1); c.ell(24, 17, 6, 6, 'fire', lo=.35).glow(24, 17, 18, 'ffd070', .7); [c.ell(x, 25.4, 3, 1.8, r) for x in (10, 16, 22, 28, 34, 38)]
@actor
def chest(c, r, t):
    o = 3 + wob(t, 1.6); c.rect(6, 25, 36, 19, 'wood', 3, tex=grain(3, .3)).paint(c.mrect(8, 21 - o, 32, 9 + o), 'null', 2, hi=.3).poly([(6, 21 - o), (9, 10 - o), (39, 10 - o), (42, 21 - o)], 'wood', 4, tex=grain(4, .3))
    for x in (6, 21, 37): c.rect(x, 25, 5, 19, 'iron', 1.4).poly([(x, 21 - o), (x + .6, 10 - o), (x + 4.6, 10 - o), (x + 5, 21 - o)], 'iron', 1.4)
    for i in range(7): c.poly([(8 + i * 4.8, 21 - o), (12 + i * 4.8, 21 - o), (10 + i * 4.8, 25 - o)], 'bone', 1, lo=.35).poly([(8 + i * 4.8, 27), (12 + i * 4.8, 27), (10 + i * 4.8, 23)], 'bone', 1, lo=.35)
    c.poly(curve([(20, 25), (24, 27), (30, 28), (29, 37 + wob(t)), (24, 38 + wob(t)), (20, 32), (20, 25)]), 'red', 3).eyes(24, 21 - o * .5, 15, 'fcCf62'.lower(), 2)
@actor
def desk(c, r, t):
    q = wob(t, 1.2)
    for x, s in ((8, -1), (40, 1), (15, -1), (33, 1)): c.line([(x, 26), (x + s * 3, 36), (x + s * (1 + q), 45)], 3.4, 'wood', 2); [c.line([(x + s * (1 + q), 44), (x + s * (1 + q) + i * 2.4, 47)], 1.1, 'bone') for i in (-1, 0, 1)]
    c.poly([(5, 17 + q), (43, 17 - q), (46, 23 - q), (2, 23 + q)], 'wood', 2, tex=grain(2, .3)).poly([(5, 23 + q), (43, 23 - q), (41, 33), (7, 33)], 'wood', 2, hi=.75, tex=grain(5, .3)).poly([(11, 25), (37, 25), (35, 31), (13, 31)], 'null', 1, hi=.3)
    for i in range(6): c.poly([(12 + i * 4, 25), (15.4 + i * 4, 25), (13.6 + i * 4, 28.6)], 'bone', 1, lo=.4)
    c.eyes(24, 28, 16, LIGHT[r], 2).poly([(12, 10 + q), (24, 9 + q), (25, 17), (11, 18)], 'paper', 1.4).ell(34, 14 - q, 2.6, 3, 'ink'); [c.line([(17 + i * 2, 19), (17 + i * 2, 21.5)], .8, 'ink') for i in range(5)]
@actor
def ghost(c, r, t):
    q = wob(t, 1.5); tail = [(39, 40 + q), (35, 36), (31, 44 - q), (26, 37), (21, 45 + q), (16, 37), (11, 42 - q)]
    c.poly(curve([(11, 42 - q), (10, 24), (14, 9 + q), (24, 3 + q), (34, 9 + q), (38, 24), (39, 40 + q)]) + tail[1:], r, 9, lo=.12, tex=folds(24, .7, .15)); c.poly(curve([(18, 15 + q), (24, 12 + q), (30, 15 + q), (29, 25 + q), (24, 30 + q), (19, 25 + q), (18, 15 + q)]), 'null', 3, hi=.4).eyes(24, 18 + q, 6, 'fffbe6', 2); c.ell(24, 25 + q, 1.8, 2.8, 'ink')
    for s in (-1, 1): c.line([(24 + s * 12, 20 + q), (24 + s * 18, 27 + q * 2), (24 + s * 14, 32 + q)], 4, r, 2, lo=.1)
@actor
def moth(c, r, t):
    f = 1 - .32 * (.5 + .5 * wob(t * 2))
    for s in (-1, 1): X = lambda x: 24 + s * x * f; c.poly(curve([(X(2), 20), (X(12), 5), (X(22), 7), (X(21), 20), (X(10), 27), (X(2), 24)]), r, 5, tex=noise(4, 1, .3)).poly(curve([(X(2), 25), (X(14), 27), (X(16), 38), (X(8), 41), (X(2), 30)]), r, 4, hi=.8, tex=noise(7, 1, .3)); c.ell(X(14), 15, 4.4 * f, 4.4, 'null').ell(X(14), 15, 2.4 * f, 2.4, 'fire', lo=.4); c.line([(24, 12), (X(4), 5), (X(9), 3)], 1.2, 'bone')
    c.ell(24, 26, 4, 11, 'cloth', lo=.15, tex=lambda X, Y: np.where(Y % 4 == 0, -.25, .05)).ell(24, 14, 4, 3.6, 'cloth').eyes(24, 13, 4, 'de7360')
@actor
def proctor(c, r, t): figure(c, 1, t, 'cloth' if r != 'ember' else 'paper', 'red' if r != 'ember' else 'ink', 'board', 'blank', 'ffffff', rod('wood') if r != 'ember' else pen)
@actor
def harpy(c, r, t):
    f = wob(t, 5)
    for s in (-1, 1): c.poly(curve([(24 + s * 4, 18), (24 + s * 14, 8 - f), (24 + s * 23, 10 - f), (24 + s * 21, 27 - f * .4), (24 + s * 14, 24), (24 + s * 10, 31), (24 + s * 4, 26)]), 'paper', 4, tex=folds(24, .9, .25))
    c.poly(curve([(18, 18), (24, 15), (30, 18), (30, 32), (26, 39), (22, 39), (18, 32), (18, 18)]), 'paper', 5, hi=.85, tex=folds(24, 1, .2)); c.ell(24, 11, 5.6, 6.4, 'flesh').poly([(22.6, 11), (25.4, 11), (24, 17)], 'amber', 1).eyes(24, 10, 5, 'c03f3f', 1); [c.line([(24, 5), (24 + i * 4, 1 + abs(i))], 2, 'iron', 1) for i in (-2, -1, 0, 1, 2)]
    for s in (-1, 1): c.line([(24 + s * 3, 37), (24 + s * 4, 42)], 2, 'amber', hi=.7); [c.line([(24 + s * 4, 42), (24 + s * 4 + i * 3, 46)], 1.2, 'amber', hi=.7) for i in (-1, 0, 1)]
@actor
def eyes(c, r, t):
    if r != 'ember': [c.line([(24 + cos(a) * 20, 38 + sin(a) * 6), (24 + cos(a + 1.6) * 19, 36 + sin(a + 1.6) * 8)], 2, 'wood') for a in np.linspace(0, 6.2, 11)]
    else: c.ell(24, 30, 18, 15, 'flesh', hi=.8, tex=noise(2, 1.4, .3)); [c.line([(24 + q, 42), (24 + q * 1.3 + wob(t, 1.5, q * .1), 47)], 2.4, 'flesh', 1) for q in (-12, -4, 4, 12)]
    for i, (x, y, s) in enumerate(((13, 28, 6.4), (24, 22, 8.4), (36, 28, 6.4), (18, 36, 5), (30, 37, 5.6), (24, 9, 4))):
        o = ((t * 4 + i) % 6) > 1; c.ell(x, y, s, s if o else s * .45, 'flesh', lo=.1)
        if o: a = wob(t, 1.4, i * .16); c.ell(x + a, y, s * .5, r=('ember', 'gale', 'echo', 'gold', 'verdant', 'red')[i], lo=.2).ell(x + a, y, s * .24, r='ink', hi=.2).px(x + a - 1, y - s * .3, 'ffffff')
@actor
def armour(c, r, t):
    q = wob(t, .8); X = 'iron' if r != 'tide' else 'silver'
    for s in (-1, 1): c.line([(24 + s * 5, 32), (24 + s * 6, 44)], 5.4, X).ell(24 + s * 7, 45, 4, 2.4, X); c.line([(24 + s * 11, 20 + q), (24 + s * 15, 27 + q), (24 + s * 12, 34 + q)], 5, X).ell(24 + s * 11, 18 + q, 5, 4.6, X)
    c.poly([(14, 16 + q), (34, 16 + q), (31, 33), (17, 33)], X, 6).line([(24, 17 + q), (24, 32)], 1.2, 'ink').rect(16, 30, 16, 3.4, 'gold').ell(24, 9 + q, 6.6, 7.4, X).rect(18.6, 8 + q, 11, 2.4, 'null', hi=.2).eyes(24, 9 + q, 5, LIGHT[r], 1).line([(24, 2 + q), (18, -1 + q), (13, 5 + q * 2)], 3, 'red', 1.6)
    c.line([(37, 44), (39, 8 + q)], 1.8, 'wood').poly([(39, 1 + q), (43, 9 + q), (39, 12 + q), (35, 9 + q)], 'silver', 1.5)
@actor
def mushroom(c, r, t):
    q = wob(t, 1.2); c.poly(curve([(17, 24), (31, 24), (33, 40), (30, 45), (18, 45), (15, 40), (17, 24)]), 'bone', 7).paint(c.mell(24, 22 + q, 20, 17) & c.mrect(0, 0, 48, 25 + q), r, 11); [c.ell(x, y + q, s, s * .8, 'bone', lo=.3) for x, y, s in ((13, 16, 3.4), (24, 9, 3), (34, 15, 3.8), (21, 19, 2), (40, 22, 1.8), (7, 22, 1.8))]
    for s in (-1, 1): c.ell(24 + s * 4, 31, 2.4, 3, 'null', hi=.3)
    c.eyes(24, 31, 8, 'e4ec99').poly([(20, 37), (28, 37), (24, 41)], 'null', 1, hi=.3); [c.px((x + int(t * 4) * 3) % 48, (y - int(t * 4) * 2) % 24, 'e4ec99') for x, y in ((4, 9), (15, 3), (43, 11), (30, 2))]
@actor
def mantis(c, r, t):
    q = wob(t, 1.4); G = 'silver' if r == 'glass' else r
    for a, b in (((20, 33), (6, 45)), ((24, 34), (17, 46)), ((28, 33), (37, 46)), ((31, 31), (45, 43))): c.line([a, ((a[0] + b[0]) / 2, 28), b], 1.8, G, 1)
    c.ell(33, 30, 11, 5.4, G, lo=.1, tex=lambda X, Y: np.where(X % 4 == 0, -.2, 0)).line([(26, 28), (19, 18), (17, 11 + q)], 5, G, 3).ell(33, 31, 3, 2, 'red', hi=.7)
    for s in (0, 5): c.line([(20, 19), (10 + s, 13 + q + s), (6 + s, 22 + q + s), (12 + s, 28 + q)], 3, G, 1.4); c.line([(6 + s, 22 + q + s), (12 + s, 28 + q)], 1.2, 'bone')
    c.poly([(9, 6 + q), (24, 5 + q), (18, 14 + q)], G, 3).eyes(17, 7 + q, 11, LIGHT[r] if r in LIGHT else 'ffe08a', 2).line([(14, 5 + q), (8, -1 + q)], 1, G).line([(19, 5 + q), (26, -1 + q)], 1, G)
@actor
def orchid(c, r, t):
    q = wob(t, 1.2); c.line([(24, 46), (22, 36), (25, 26)], 3.4, 'verdant'); [c.poly(curve([(23, 44), (23 + s * 10, 34), (23 + s * 20, 36 + q), (23 + s * 11, 42), (23, 44)]), 'verdant', 3) for s in (-1, 1)]
    for i in range(5): a = -pi / 2 + i * 2 * pi / 5; c.poly(curve([(24, 20), (24 + cos(a - .45) * 13, 20 + sin(a - .45) * 13), (24 + cos(a) * (18 + q), 20 + sin(a) * (18 + q)), (24 + cos(a + .45) * 13, 20 + sin(a + .45) * 13), (24, 20)]), 'hollow', 5, lo=.15, tex=noise(i, .8, .15))
    c.ell(24, 20, 6, 6.6, 'null', hi=.4).eyes(24, 18, 5, 'ffe98e').line([(19, 29), (22, 22), (24, 27), (26, 22), (29, 29)], 2.4, 'paper', 1.6)
@actor
def skeleton(c, r, t):
    q = wob(t, .8); c.line([(24, 18 + q), (24, 32)], 2.6, 'bone')
    for i in range(4): c.line([(17 + i * .6, 20 + i * 3.2 + q), (24, 19 + i * 3.2 + q), (31 - i * .6, 20 + i * 3.2 + q)], 1.5, 'bone')
    c.poly([(18, 31), (30, 31), (27, 36), (21, 36)], 'bone', 2)
    for s in (-1, 1): c.line([(24 + s * 3, 35), (24 + s * 5, 40), (24 + s * 4, 46)], 2.2, 'bone'); c.line([(24 + s * 8, 19 + q), (24 + s * 13, 26 + q * 2), (24 + s * 10, 33 + q * 2)], 2, 'bone'); c.ell(24 + s * 8, 19 + q, 2.2, r='bone').ell(24 + s * 10, 34 + q * 2, 2, r='bone')
    skullat(c, 24, 9 + q, .72); c.eyes(24, 10 + q, 6.5, LIGHT[r]).line([(33, 40), (39, 14 + q * 2)], 2, 'iron').poly([(37, 15), (41, 15), (41, 5 + q * 2), (39, 1 + q * 2), (37, 5 + q * 2)], 'silver', 1.4)
@actor
def spider(c, r, t):
    B_ = 'bone' if r != 'gale' else 'ink'
    for s in (-1, 1):
        for i in range(4): w = wob(t * 2, 1.6, i * .25); c.line([(24 + s * 6, 26), (24 + s * (13 + i * 1.5), 12 + i * 6 + w), (24 + s * (17 + i * 1.6), 30 + i * 4.6 + w)], 2.6 if B_ == 'bone' else 1.6, B_ if B_ == 'bone' else 'paper', 1.2)
    c.ell(24, 26, 9, 10, 'null' if B_ == 'bone' else 'ink', hi=.5)
    if B_ == 'bone': [c.line([(16 + i, 19 + i * 4), (24, 18 + i * 4), (32 - i, 19 + i * 4)], 1.8, 'bone') for i in range(4)]; c.line([(24, 16), (24, 35)], 2, 'bone').glow(24, 26, 9, LIGHT['red'], .4)
    c.ell(24, 14, 6, 5.4, B_).eyes(24, 13, 5, 'de7360', 1).eyes(24, 15.6, 8, 'de7360', 1).line([(21, 18), (20, 22)], 1.4, 'bone').line([(27, 18), (28, 22)], 1.4, 'bone')
@actor
def skulls(c, r, t):
    for i, (x, y, k) in enumerate(((11, 36, .68), (37, 36, .68), (24, 38, .74), (17, 24, .66), (31, 24, .66), (24, 11, .7))): skullat(c, x, y + wob(t, .7, i * .3), k); c.eyes(x, y + 1 + wob(t, .7, i * .3), 6 * k + 1, LIGHT['verdant'] if (int(t * 4) + i) % 3 else 'e2662a')
@actor
def chorister(c, r, t): figure(c, .96, t, 'red', 'paper', 'none', 'hair', LIGHT[r], None, wide=.92); c.poly(curve([(16, 18), (24, 15), (32, 18), (34, 28), (24, 31), (14, 28), (16, 18)]), 'paper', 4, tex=folds(24, 1.1, .2)).ell(23, 15, 1.7, 2.4 + wob(t, .7), 'ink').poly([(14, 32), (24, 35), (24, 26), (14, 23)], 'gold', 1.6).poly([(34, 32), (24, 35), (24, 26), (34, 23)], 'gold', 1.6)
@actor
def bat(c, r, t):
    f = wob(t, 6)
    for s in (-1, 1): c.poly([(24 + s * 3, 20), (24 + s * 10, 11 - f), (24 + s * 22, 10 - f), (24 + s * 23, 26 - f * .4), (24 + s * 17, 23), (24 + s * 14, 30), (24 + s * 10, 25), (24 + s * 6, 32)], r, 3, hi=.75); [c.line([(24 + s * 10, 11 - f), p], 1.1, 'cloth') for p in ((24 + s * 23, 26 - f * .4), (24 + s * 14, 30))]
    c.ell(24, 25, 7, 9, 'cloth', tex=noise(3, .7, .3)).ell(24, 16, 6.4, 5.8, 'cloth').poly([(18, 14), (18, 4), (23, 11)], 'cloth', 1.6).poly([(30, 14), (30, 4), (25, 11)], 'cloth', 1.6).eyes(24, 15, 6, 'ffc552', 1).poly([(21.6, 19), (23.2, 19), (22.4, 23)], 'bone', 1, lo=.5).poly([(24.8, 19), (26.4, 19), (25.6, 23)], 'bone', 1, lo=.5)
@actor
def flame_(c, r, t):
    q = wob(t, 2); c.poly(curve([(24, 1 - q), (30, 11), (39 + q, 16), (39, 33), (32, 44), (16, 44), (9, 33), (9 - q, 18), (17, 13), (24, 1 - q)]), 'ember', 9, lo=.2).poly(curve([(24, 14 + q), (31, 23), (32, 36), (24, 42), (16, 36), (17, 24), (24, 14 + q)]), 'fire', 6, lo=.2, sep=False); [c.ell(24 + s * 4.6, 28, 2.4, 3.4, 'ink', hi=.3) for s in (-1, 1)]; c.ell(24, 36, 3, 2.2 + q * .3, 'ink', hi=.3); [c.px(x, (y - int(t * 4) * 5) % 40, 'ffc552') for x, y in ((6, 30), (42, 12), (13, 6), (36, 4))]
@actor
def golem(c, r, t):
    q = wob(t, .8); K = noise(6, 1.2, .4)
    for s in (-1, 1): c.poly([(24 + s * 3, 33), (24 + s * 12, 33), (24 + s * 13, 46), (24 + s * 3, 46)], 'iron', 3, hi=.7, tex=K)
    c.poly([(9, 14 + q), (39, 14 + q), (36, 35), (12, 35)], 'iron', 6, hi=.75, tex=K)
    for s in (-1, 1): c.ell(24 + s * 17, 17 + q, 6.4, 6, 'iron', hi=.75, tex=K).line([(24 + s * 18, 20 + q), (24 + s * 19, 32 + q)], 7, 'iron', 9, hi=.75, tex=K)
    c.poly([(17, 5 + q), (31, 5 + q), (32, 15 + q), (16, 15 + q)], 'iron', 3, hi=.8, tex=K); [c.line(p, 1.7, 'fire', sep=False) for p in ([(15, 19 + q), (22, 24), (19, 31)], [(33, 17 + q), (28, 22), (31, 30)], [(22, 24), (28, 22)], [(5, 24 + q), (8, 31 + q)], [(41, 22 + q), (43, 30 + q)])]; c.eyes(24, 10 + q, 7, 'ffc552', 2).glow(24, 24, 13, 'ff8030', .55)
@actor
def candle_(c, r, t):
    q = wob(t, 1.4); c.ell(24, 43, 17, 4, 'gold').rect(15, 18, 18, 24, 'paper', 8); [c.line([(x, 19), (x, y)], 3.4, 'paper') for x, y in ((15, 32), (20, 26), (29, 37), (33, 28))]; c.ell(24, 18, 9, 3, 'paper', lo=.4)
    c.poly(curve([(24 + q, 0), (30, 9), (24, 18), (18, 9), (24 + q, 0)]), 'fire', 5).ell(24, 12, 2, 3, 'ember', sep=False); [c.ell(24 + s * 4, 27, 2, 2.8, 'ink', hi=.3) for s in (-1, 1)]; c.eyes(24, 27, 8, 'ffc552').ell(24, 34, 2.6, 1.6 + q * .4, 'ink', hi=.3).glow(24, 10, 24, 'ffb040', .55)
@actor
def book_(c, r, t):
    o = 5 + wob(t, 2.4); c.poly([(5, 27), (43, 27), (41, 43), (7, 43)], 'red', 3, hi=.7).poly([(8, 25), (40, 25), (38, 32), (10, 32)], 'paper', 2, tex=lambda X, Y: np.where(Y % 2 == 0, -.2, 0)).paint(c.mrect(9, 21 - o, 30, 6 + o), 'null', 2, hi=.35).poly([(8, 21 - o), (40, 21 - o), (39, 15 - o), (9, 15 - o)], 'paper', 2, tex=lambda X, Y: np.where(Y % 2 == 0, -.2, 0)).poly([(5, 17 - o), (43, 17 - o), (41, 5 - o * .4), (7, 5 - o * .4)], 'red', 4)
    for i in range(7): c.poly([(9 + i * 4.4, 21 - o), (13 + i * 4.4, 21 - o), (11 + i * 4.4, 25 - o)], 'bone', 1, lo=.4).poly([(9 + i * 4.4, 26), (13 + i * 4.4, 26), (11 + i * 4.4, 22)], 'bone', 1, lo=.4)
    c.eyes(24, 9 - o * .5, 15, 'ffe08a', 2).poly(curve([(22, 25), (27, 25), (31, 34 + wob(t)), (27, 40), (23, 33), (22, 25)]), 'ink', 2.4, lo=.2); [c.ell(x, 40, 2, r='gold') for x in (9, 39)]
@actor
def door_(c, r, t):
    q = 1.5 + wob(t, 1.5); c.paint(c.mrect(8, 12, 32, 34) | c.mell(24, 13, 16, 11), 'stone', 3, tex=bricks(6, 4)); c.paint(c.mrect(12, 14, 24, 32) | c.mell(24, 15, 12, 9), 'null', 2, hi=.35).glow(24, 28, 16, 'bf3f70', .5).eyes(17 , 24, 5, 'ffd3cf', 1)
    for i in range(3): c.line([(16, 30 + i * 4), (22 + q, 31 + i * 4)], 1.6, 'flesh', 1)
    c.paint((c.mrect(20 + q, 14, 16 - q, 32) | c.mell(24, 15, 12, 9)) & c.mrect(20 + q, 0, 30, 48), 'wood', 2, tex=vgrain(3, .4)).rect(20 + q, 18, 16 - q, 2.4, 'iron').rect(20 + q, 38, 16 - q, 2.4, 'iron').ell(24 + q, 30, 2, r='gold')
@actor
def mirror_(c, r, t):
    c.poly([(14, 40), (34, 40), (38, 46), (10, 46)], 'gold', 2).ell(24, 22, 16, 21, 'gold', bev=3).ell(24, 22, 12.6, 17.4, 'tide', lo=0, hi=.55); q = wob(t, .8)
    c.poly(curve([(16, 39), (17, 27), (24, 24), (31, 27), (32, 39)]), 'cloth', 5, sep=False).ell(24, 18 + q, 5.4, 6.4, 'flesh', sep=False).eyes(24, 17 + q, 5, 'ea7f98', 1).line([(21, 21 + q), (24, 23 + q), (27, 21 + q)], 1.1, 'ink', sep=False).line([(32, 30), (38 + q, 25), (42 + q, 27)], 3, 'flesh', 2.4).line([(15, 13), (21, 7)], 1.4, 'paper', sep=False).line([(28, 5), (25, 14), (31, 21), (28, 31)], .9, 'paper', sep=False)

# ---- guardians, 96 px
@actor
def groundskeeper(c, r, t): figure(c, 2, t, 'moss', 'wood', 'straw', 'beard', 'e4ec99', rod('wood', rake), wide=1.08); [c.line([(x, 92), (x + wob(t, 2, x), 82 - x % 7)], 2, 'verdant', 1) for x in range(18, 80, 5)]; [c.ell(x, y, 3.4, 2.4, k) for x, y, k in ((30, 90, 'ember'), (44, 92, 'gold'), (62, 91, 'red'), (70, 88, 'ember'))]
@actor
def bursar(c, r, t):
    figure(c, 2, t, 'tide', 'gold', 'top', 'drown', 'd6f4ee', tome, 'red', wide=1.2); c.paint(c.mell(26, 78, 13, 11), 'wood', 6, tex=noise(2, 1, .2)).line([(18, 68), (34, 68)], 3, 'gold'); [c.ell(x, y, 3, 2, 'gold') for x, y in ((18, 90), (28, 91), (38, 90), (64, 90), (72, 91))]
    [c.line([(x, y), (x + wob(t, 2, x), y + 11)], 2.2, 'verdant', 1) for x, y in ((34, 42), (60, 50), (50, 66), (42, 32))]
@actor
def examiner(c, r, t):
    figure(c, 2, t, 'cloth', 'red', 'board', 'face', 'fffbe0', pen, wide=1.05); [c.paint(c.mell(x, 22, 5.6) & ~c.mell(x, 22, 4), 'gold', 1) for x in (43, 53)]
    for i, (x, y) in enumerate(((14, 26), (80, 60), (10, 58), (84, 20))): y += wob(t, 3, i * .25); c.poly(rot([(x - 6, y - 8), (x + 6, y - 8), (x + 6, y + 8), (x - 6, y + 8)], x, y, .2 * (-1) ** i), 'paper', 1.4); [c.line([(x - 3, y - 4 + q * 3), (x + 3, y - 4 + q * 3)], .9, 'ink', sep=False) for q in range(3)]; c.line([(x - 4, y + 5), (x, y + 6), (x + 4, y)], 1.3, 'red', sep=False)
@actor
def falconer(c, r, t):
    for s in (-1, 1): c.poly(curve([(48 + s * 12, 32), (48 + s * 32, 16 - wob(t, 4)), (48 + s * 44, 34 - wob(t, 4)), (48 + s * 38, 66), (48 + s * 26, 60), (48 + s * 16, 74)]), 'gale', 7, hi=.75, tex=lambda X, Y: np.where((X * s + Y) % 6 == 0, -.25, .04))
    figure(c, 2, t, 'cloth', 'gale', 'none', 'hair', 'abd9c3', bird, wide=.95); c.line([(38, 28), (32, 44), (34, 58)], 4, 'iron', 2)
@actor
def botanist(c, r, t):
    for i, x in enumerate((8, 20, 34, 62, 76, 90)): c.line([(48, 74), ((48 + x) / 2, 84), (x, 94)], 7, 'wood', 2.4); c.line([(x * .5 + 24, 82), (x, 68 + wob(t, 3, i * .2)), (x + (6 if i % 2 else -6), 52 + wob(t, 4, i * .2))], 4, 'verdant', 1.6); c.ell(x + (6 if i % 2 else -6), 50 + wob(t, 4, i * .2), 5, 5, ('hollow', 'red', 'amber')[i % 3], lo=.15).ell(x + (6 if i % 2 else -6), 50 + wob(t, 4, i * .2), 2, r='gold')
    figure(c, 2, t, 'verdant', 'wood', 'flowers', 'face', 'e4ec99', saw, wide=1.); [c.line([(48 + s * 3, 40), (48 + s * 12, 56), (48 + s * 5, 72), (48 + s * 14, 86)], 2.6, 'moss', 1.4) for s in (-1, 1)]
@actor
def anatomist(c, r, t):
    figure(c, 2, t, 'paper', 'red', 'none', 'skull', 'de7360', saw, wide=1.05); c.poly([(37, 40), (59, 40), (57, 62), (39, 62)], 'null', 3, hi=.4); [c.line([(38, 43 + i * 5), (48, 41 + i * 5), (58, 43 + i * 5)], 2.4, 'bone') for i in range(4)]; c.line([(48, 38), (48, 64)], 2.6, 'bone').ell(52, 49, 4 + wob(t * 2, .8), 4.6, 'red').glow(52, 49, 12, 'c03f3f', .5)
    for x, y, a in ((14, 34, .4), (82, 74, -.5), (12, 70, 1.2)): y += wob(t, 3, a); p = rot([(x - 9, y), (x + 9, y)], x, y, a); c.line(p, 4, 'bone'); [c.ell(u + d, v, 3, r='bone') for u, v in p for d in (-1.6, 1.6)]
@actor
def choirmaster(c, r, t):
    for i in range(5): a = pi + (i + .5) * pi / 5; c.rect(48 + cos(a) * 38 - 4, 50 + sin(a) * 40, 8, 50, 'gold', 3, hi=.8).ell(48 + cos(a) * 38, 50 + sin(a) * 40 + 12, 2.4, 2, 'null')
    figure(c, 2, t, 'echo', 'gold', 'halo', 'face', 'f1e2ff', baton, 'echo', wide=1.05); c.ell(48, 30, 3, 4 + wob(t, 1.4), 'ink', hi=.3)
    for i, (x, y) in enumerate(((14, 26), (80, 16), (10, 58), (86, 66))): y += wob(t, 4, i * .25); c.ell(x, y, 3.6, 2.8, 'echo', lo=.4).line([(x + 3, y), (x + 3, y - 11), (x + 8, y - 8)], 1.4, 'echo', lo=.5)
@actor
def stoker(c, r, t):
    figure(c, 2, t, 'ink', 'ember', 'none', 'face', 'ffc552', rod('iron', shovel), wide=1.3); c.poly(curve([(36, 40), (48, 36), (60, 40), (59, 62), (48, 68), (37, 62), (36, 40)]), 'iron', 3).poly(curve([(41, 46), (48, 42), (55, 46), (54, 58), (48, 62), (42, 58), (41, 46)]), 'fire', 4, lo=.1); [c.line([(x, 43), (x, 62)], 1.6, 'iron') for x in (44, 48, 52)]; c.glow(48, 52, 24, 'ff8030', .75)
    c.poly(curve([(38, 18), (40, 8), (45, 13 - wob(t, 2)), (48, 2 - wob(t, 3)), (52, 12 + wob(t, 2)), (57, 6), (59, 18), (48, 14), (38, 18)]), 'ember', 4, lo=.25).poly(curve([(43, 15), (48, 7 - wob(t, 2)), (53, 15), (48, 13), (43, 15)]), 'fire', 2, lo=.4)
@actor
def registrar(c, r, t):
    for i, a in enumerate(np.linspace(-1.1, 1.1, 6)): x, y = 48 + sin(a) * 41, 44 - cos(a) * 34 + wob(t, 2.4, i * .17); c.poly(rot([(x - 7, y - 9), (x + 7, y - 9), (x + 7, y + 9), (x - 7, y + 9)], x, y, a * .6), 'paper', 1.5); [c.line(rot([(x - 4, y - 5 + q * 3.4), (x + 4, y - 5 + q * 3.4)], x, y, a * .6), 1.5, 'ink', sep=False) for q in range(4)]
    figure(c, 2, t, 'ink', 'paper', 'hood', 'void', 'fffbe6', pen, wide=1.1); c.poly([(34, 66), (62, 66), (64, 80), (32, 80)], 'red', 2).poly([(35, 64), (48, 67), (61, 64), (62, 77), (48, 79), (34, 77)], 'paper', 2); [c.line([(37, 67 + i * 3), (46, 68.6 + i * 3)], 1, 'ink', sep=False).line([(50, 68.6 + i * 3), (59, 67 + i * 3)], 1, 'ink', sep=False) for i in range(3)]
@actor
def headmaster(c, r, t):
    c.paint(c.mrect(12, 2, 72, 92) & ~c.mrect(18, 8, 60, 80), 'gold', 3).paint(c.mrect(18, 8, 60, 80), 'null', 2, hi=.45, tex=noise(3, 3, .3)).glow(48, 30, 40, 'bf3f70', .45); [c.ell(x, y, 6, r='gold') for x, y in ((14, 4), (82, 4), (14, 91), (82, 91))]
    figure(c, 2, t, 'hollow', 'gold', 'wizard', 'beard', 'ffd3cf', rod('wood', orb), 'hollow', wide=1.05)

def player(c, t, cast=False): figure(c, 1, t, 'cloth', 'gold', 'wizard', 'beard', 'd6f4ee', rod('wood', orb), 'tide' if not cast else 'fire', lean=2.2 if cast else 0)

def enemy(d, t):
    c = C(96 if d['boss'] else 48); r = {'moth': 'ink', 'ghost': 'gale', 'slime': 'moss', 'eel': 'moss', 'jelly': 'tide', 'bat': 'echo', 'mushroom': 'hollow', 'bramble': 'verdant', 'desk': 'amber', 'mantis': 'silver', 'spider': 'bone', 'skeleton': 'tide', 'armour': 'stone', 'eyes': 'gale'}.get(d['art'], 'ember')
    r = {'ashmoth': 'ember', 'graverobe': 'cloth', 'eraser': 'paper', 'pupil': 'hollow', 'vine': 'moss', 'tuningfork': 'tide', 'earwig': 'ember', 'quill': 'gale', 'clerk': 'ember', 'proctor': 'echo', 'chair': 'hollow', 'chalkghost': 'paper'}.get(d['id'], r)
    A[d['art']](c, r, t)
    if d['id'] == 'rook': c.poly([(29, 9), (37, 12), (29, 15), (21, 12)], 'cloth', 1, lo=.2).line([(29, 12), (36, 13), (36, 18)], 1, 'gold')
    if d['id'] == 'chair': c.rect(8, -2, 5, 22, 'wood', 1.6).rect(35, -2, 5, 22, 'wood', 1.6).rect(8, 1, 32, 5, 'wood', 1.6)
    return c.outline().img()
