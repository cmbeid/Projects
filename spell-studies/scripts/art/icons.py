from math import cos, sin, pi
from lib import *

M = {}
def motif(f): M[f.__name__.rstrip('_')] = f; return f
LIGHT = {k: tuple(RAMPS[k][6]) for k in RAMPS}

@motif
def spark(c, r): c.poly(star(16, 16, 4, 13, 3), r, 3).poly(star(16, 16, 4, 6, 2, -pi / 4), 'fire', 2).ell(16, 16, 2, r='fire', lo=.7)
@motif
def flame(c, r):
    c.poly(curve([(16, 2), (20, 9), (25, 15), (25, 23), (16, 29), (7, 23), (7, 16), (11, 13), (12, 8), (16, 2)]), r, 6)
    c.poly(curve([(16, 11), (20, 17), (21, 23), (16, 27), (11, 23), (12, 18), (16, 11)]), 'fire', 4, lo=.2, sep=False).ell(16, 23.5, 2.4, 3, 'fire', lo=.75, sep=False)
@motif
def pyre(c, r):
    for a, b in (((5, 28), (27, 22)), ((27, 28), (5, 22))): c.line([a, b], 4, 'wood')
    c.poly(curve([(16, 1), (19, 8), (24, 9), (25, 17), (21, 23), (11, 23), (7, 17), (9, 10), (12, 11), (16, 1)]), r, 5)
    c.poly(curve([(16, 10), (20, 16), (18, 22), (13, 22), (12, 16), (16, 10)]), 'fire', 3, lo=.3, sep=False)
@motif
def candle(c, r):
    c.rect(12, 14, 8, 14, 'paper', 4).ell(16, 14, 4, 1.6, 'paper', lo=.4).line([(12, 17), (12, 22)], 2, 'paper').ell(16, 28, 9, 2.5, 'gold', 2)
    c.poly(curve([(16, 2), (19, 8), (16, 13), (13, 8), (16, 2)]), 'fire', 3).glow(16, 9, 11, LIGHT[r] if r != 'ember' else 'ffb040', .7)
@motif
def meteor(c, r):
    c.poly([(30, 1), (18, 22), (8, 14)], r, 5, hi=.8).poly([(27, 4), (16, 20), (11, 16)], 'fire', 3, sep=False).ell(12, 20, 8, 8, 'stone', tex=noise(3, 1.2, .3)).glow(12, 20, 9, LIGHT[r], .3).line([(8, 19), (12, 22), (15, 19)], 1.2, 'fire', sep=False)
@motif
def anvil(c, r): c.poly([(3, 9), (27, 9), (27, 14), (20, 17), (20, 21), (25, 26), (7, 26), (12, 21), (12, 17), (6, 14)], 'iron', 3).rect(8, 26, 16, 3, 'wood').poly(star(17, 6, 5, 5, 2), 'fire', 2).glow(17, 8, 10, LIGHT[r], .7)
@motif
def shield(c, r):
    P = [(4, 5), (16, 2), (28, 5), (27, 17), (16, 30), (5, 17)]; c.poly(P, 'iron', 3).poly([(16 + (x - 16) * .76, 15 + (y - 15) * .76) for x, y in P], r, 6, tex=noise(5, 1, .1)); c.line([(16, 7), (16, 24)], 2, 'gold').line([(9, 13), (23, 13)], 2, 'gold')
@motif
def eye(c, r):
    c.poly(curve([(2, 16), (9, 8), (16, 6), (23, 8), (30, 16), (23, 24), (16, 26), (9, 24), (2, 16)]), 'flesh', 7).ell(16, 16, 7, 7, r, lo=.1).ell(16, 16, 3, 4.5, 'ink', hi=.3).px(13, 12, 'ffffff').px(14, 12, 'ffffff').px(13, 13, 'ffffff')
    for i in range(5): c.line([(6 + i * 5, 7 - abs(2 - i) * -1.2), (4 + i * 6, 3 + abs(2 - i))], 1.2, r)
@motif
def sun(c, r):
    c.poly(star(16, 16, 10, 15, 8), r, 3).ell(16, 16, 8.5, r='fire').ell(16, 16, 5.4, r='null', hi=.4)
@motif
def wave(c, r):
    c.poly(curve([(1, 30), (2, 18), (8, 7), (18, 3), (27, 8), (28, 15), (23, 18), (19, 14), (22, 11), (17, 9), (12, 15), (14, 23), (30, 26), (31, 31), (1, 31)]), r, 5, tex=folds(0, .9, .12))
    for x, y in ((24, 4), (28, 7), (21, 20), (29, 21)): c.ell(x, y, 1.3, r='tide', lo=.8)
@motif
def drop(c, r): c.poly(curve([(16, 2), (20, 11), (25, 19), (22, 27), (16, 30), (10, 27), (7, 19), (12, 11), (16, 2)]), r, 8).ell(12.5, 21, 1.6, 3, r, lo=.9, sep=False)
@motif
def spiral(c, r):
    p = [(16 + cos(a) * (1 + a * .92), 16 + sin(a) * (1 + a * .92)) for a in np.linspace(0, 14.5, 40)]; c.line(p, 1.6, r, 5).ell(16, 16, 2, r=r, lo=.8)
@motif
def heart(c, r): c.poly(curve([(16, 29), (5, 18), (3, 10), (8, 4), (14, 6), (16, 10), (18, 6), (24, 4), (29, 10), (27, 18), (16, 29)]), r, 8).line([(18, 8), (14, 14), (18, 18), (14, 25)], 1.4, 'null', hi=.4)
@motif
def rain(c, r):
    for x, y, q in ((11, 10, 6), (20, 9, 7), (25, 12, 5), (7, 13, 5)): c.ell(x, y, q, q * .8, 'cloth', lo=.15)
    c.rect(4, 12, 25, 5, 'cloth')
    for i, x in enumerate((7, 13, 19, 25)): c.line([(x, 19 + i % 2 * 3), (x - 2, 26 + i % 2 * 3)], 1.8, r, .8, lo=.3)
@motif
def moon(c, r):
    m = c.mell(15, 16, 13) & ~c.mell(21, 13, 10.5); c.paint(m, r, 6, tex=noise(8, 1, .18))
    for x, y in ((23, 10), (27, 20), (20, 17)): c.poly(star(x, y, 4, 3, .8), 'paper', 1)
@motif
def mask(c, r): c.poly(curve([(5, 6), (16, 3), (27, 6), (26, 18), (16, 30), (6, 18), (5, 6)]), 'flesh', 8).ell(10.5, 13, 3, 2.4, 'ink', hi=.3).ell(21.5, 13, 3, 2.4, 'ink', hi=.3).line([(11, 22), (16, 20), (21, 22)], 1.6, 'ink').line([(10, 16), (9, 23)], 1.6, r).line([(22, 16), (23, 23)], 1.6, r)
@motif
def potion(c, r):
    c.ell(16, 20, 10.5, 9.5, 'silver', lo=.1, hi=.6).ell(16, 21.5, 8.6, 7.4, r, lo=.15).rect(13, 5, 6, 8, 'silver', 2, hi=.7).rect(12, 2, 8, 4, 'wood').ell(11.5, 17, 1.3, 2.6, 'paper', lo=.8, sep=False).ell(19, 22, 1.4, r=r, lo=.8, sep=False).ell(16, 25, 1, r=r, lo=.8, sep=False)
@motif
def gate(c, r):
    m = c.mrect(4, 12, 24, 18) | c.mell(16, 13, 12, 11); c.paint(m, 'stone', 3, tex=bricks(5, 4)); n = c.mrect(9, 14, 14, 16) | c.mell(16, 14, 7, 7); c.paint(n, 'null', 2, hi=.4).glow(16, 20, 11, LIGHT[r], .8)
    for x in (12, 16, 20): c.line([(x, 9), (x, 30)], 1, 'iron')
@motif
def brick(c, r):
    for y, xs in ((21, (2, 12, 22)), (13, (7, 17)), (5, (12,))):
        for i, x in enumerate(xs): c.rect(x, y, 9.4, 7.4, r, 2, tex=noise(x + y, .8, .25))
@motif
def rock(c, r): c.poly([(4, 22), (7, 10), (15, 4), (25, 8), (29, 19), (24, 28), (9, 28)], r, 5, tex=noise(2, 1.3, .35)).line([(14, 6), (17, 14), (13, 19), (16, 26)], 1.2, 'ink').line([(17, 14), (25, 17)], 1, 'ink')
@motif
def crystal(c, r):
    for p in ([(16, 1), (21, 9), (19, 28), (12, 28), (11, 9)], [(6, 11), (10, 17), (12, 29), (6, 29), (3, 18)], [(26, 9), (29, 17), (26, 29), (20, 29), (22, 16)]): c.poly(p, r, 2.5, lo=.1).line([p[0], ((p[2][0] + p[3][0]) / 2, 27)], .9, r, lo=.8, sep=False)
@motif
def tower(c, r):
    c.poly([(9, 10), (23, 10), (25, 30), (7, 30)], r, 6, tex=bricks(5, 3))
    for x in (7, 14, 21): c.rect(x, 4, 5, 7, r)
    c.rect(14, 15, 4, 6, 'fire', 1).glow(16, 18, 7, 'ffb040', .5)
@motif
def crack(c, r): c.ell(16, 16, 14, 14, r, bev=5, tex=noise(4, 1.5, .3)).line([(14, 2), (18, 9), (13, 14), (19, 20), (15, 30)], 3.4, 'null', 1, hi=.3).line([(13, 14), (5, 17)], 2, 'null', .8, hi=.3).line([(19, 20), (27, 23)], 2, 'null', .8, hi=.3)
@motif
def swirl(c, r):
    for y, x0, x1, k in ((9, 3, 22, 5), (16, 1, 25, 5), (23, 6, 18, 4)): c.line([(x0, y), (x1 - 4, y), (x1, y - 1), (x1 + k - 1, y - 3), (x1 + k - 2, y - 6), (x1 - 1, y - 6)], 1.4, r, 3)
@motif
def feather(c, r): c.poly(curve([(6, 28), (6, 17), (13, 7), (27, 2), (26, 12), (18, 22), (6, 28)]), r, 5, tex=lambda X, Y: np.where((X + Y) % 4 == 0, -.2, .05)).line([(3, 31), (14, 18), (25, 4)], 1.4, 'paper')
@motif
def leaf(c, r): c.poly(curve([(5, 28), (4, 15), (12, 5), (28, 3), (27, 17), (18, 27), (5, 28)]), r, 7).line([(3, 30), (13, 19), (26, 5)], 1.4, 'moss').line([(12, 20), (11, 12)], 1, 'moss').line([(17, 15), (17, 8)], 1, 'moss').line([(12, 20), (20, 21)], 1, 'moss').line([(17, 15), (24, 15)], 1, 'moss')
@motif
def mouth(c, r):
    c.poly(curve([(2, 14), (9, 6), (16, 9), (23, 6), (30, 14), (24, 25), (16, 28), (8, 25), (2, 14)]), 'red', 5).poly(curve([(6, 14), (16, 13), (26, 14), (21, 22), (16, 24), (11, 22), (6, 14)]), 'null', 3, hi=.3)
    for i in range(5): c.rect(8.5 + i * 3.2, 13.6, 2.6, 3.4, 'bone', 1)
    c.ell(16, 22, 4, 2, r)
@motif
def hourglass(c, r): c.poly([(7, 5), (25, 5), (17.5, 16), (25, 27), (7, 27), (14.5, 16)], 'silver', 3, hi=.6).poly([(10, 9), (22, 9), (16.5, 15.5), (15.5, 15.5)], r, 2).poly([(16, 20), (22, 26), (10, 26)], r, 2).rect(5, 2, 22, 4, 'gold').rect(5, 26, 22, 4, 'gold')
@motif
def cog(c, r):
    for i in range(8): c.poly(rot([(13, 1.5), (19, 1.5), (20.5, 9), (11.5, 9)], 16, 16, i * np.pi / 4), r, 2.5, sep=False)
    c.ell(16, 16, 10.5, r=r, bev=4, sep=False).cut(c.mell(16, 16, 4.2))
@motif
def ear(c, r): c.poly(curve([(10, 30), (6, 18), (7, 7), (16, 2), (25, 7), (25, 16), (19, 21), (17, 29), (10, 30)]), 'flesh', 5).line([(11, 17), (11, 9), (17, 6), (21, 11), (17, 16), (14, 19), (15, 24)], 2.6, 'red', hi=.7); [c.line([(27 + i, 24 - 2 * i), (30, 27)], 1, r) for i in range(1)]
@motif
def bolt(c, r): c.poly([(19, 1), (6, 17), (14, 17), (9, 31), (26, 12), (17, 12), (24, 1)], r, 3, lo=.2).poly([(18, 5), (11, 15), (17, 15), (14, 23), (21, 14), (14, 14)], 'paper', 1.5, lo=.5, sep=False)
@motif
def wing(c, r):
    for i in range(6): c.line([(5, 25 - i * 1.5), (14 + i * 1.5, 24 - i * 3.4), (30 - i * .8, 27 - i * 5)], 5, r, 2.4)
    c.ell(6, 22, 4, 5, r)
@motif
def coin(c, r): c.ell(16, 16, 13, r='gold', bev=4).ell(16, 16, 10, r='gold', bev=2, hi=.75).poly([(16, 8), (21, 16), (16, 24), (11, 16)], r, 2.5)
@motif
def vine(c, r):
    c.line([(4, 30), (10, 22), (6, 14), (16, 10), (24, 14), (27, 4)], 3.4, r, 1.4)
    for x, y, a in ((9, 22, 0), (7, 14, 3), (15, 11, -1.4), (22, 13, 1.2), (26, 7, 2.6)): c.poly(rot([(x, y), (x + 4, y - 3), (x + 8, y), (x + 4, y + 3)], x, y, a), r, 2.5, lo=.15)
    for x, y in ((8, 26), (10, 11), (20, 11)): c.poly([(x, y), (x + 3, y - 3), (x + 2, y + 1)], 'bone', 1)
@motif
def mushroom(c, r): c.poly([(13, 16), (19, 16), (21, 29), (11, 29)], 'bone', 4).paint(c.mell(16, 15, 13, 11) & c.mrect(0, 0, 32, 17), r, 8); [c.ell(x, y, q, r='bone', lo=.4, sep=False) for x, y, q in ((11, 9, 2.2), (19, 7, 1.7), (23, 13, 1.8), (15, 13, 1.4))]
@motif
def hand(c, r):
    c.poly([(9, 17), (23, 16), (22, 27), (18, 31), (12, 31), (9, 26)], 'flesh', 5)
    for x, y, a in ((10, 6, 1), (14, 2.5, .3), (18, 3, -.3), (22, 7, -.8)): c.line([(x + a, 18), (x, y + 2)], 3.6, 'flesh', 2.8)
    c.line([(10, 24), (4, 17)], 3.8, 'flesh', 3).ell(16, 22, 3.2, r=r, lo=.3).glow(16, 22, 9, LIGHT[r], .5)
@motif
def skull(c, r): skullat(c, 16, 14, 1); [c.px(x, 15, LIGHT[r]).px(x, 16, tuple(RAMPS[r][4])) for x in (11, 12, 20, 21)]
def skullat(c, x, y, k, ramp_='bone', eye='null'):
    c.rect(x - 5 * k, y + 5 * k, 10 * k, 9 * k, ramp_, 2 * k).ell(x, y, 11 * k, 10 * k, ramp_)
    c.ell(x - 4.5 * k, y + 1.5 * k, 3 * k, 3.2 * k, eye, hi=.35).ell(x + 4.5 * k, y + 1.5 * k, 3 * k, 3.2 * k, eye, hi=.35).poly([(x, y + 5 * k), (x + 1.8 * k, y + 8 * k), (x - 1.8 * k, y + 8 * k)], eye, 1, hi=.3)
    if k > .7: [c.line([(x + i * 2.6 * k, y + 10.5 * k), (x + i * 2.6 * k, y + 14 * k)], .9, eye, hi=.3) for i in (-1, 0, 1)]
@motif
def tree(c, r):
    c.line([(16, 31), (15, 20), (17, 10)], 5, 'wood', 2)
    for p in ([(15, 21), (8, 15), (4, 7)], [(16, 17), (24, 12), (28, 4)], [(16, 13), (12, 7), (13, 1)], [(17, 12), (21, 6), (20, 1)]): c.line(p, 2.8, 'wood', 1)
    for x, y, q in ((6, 8, 4), (26, 7, 4.4), (13, 4, 3.6), (20, 4, 3.4), (10, 13, 3)): c.ell(x, y, q, q * .8, r, tex=noise(x, .7, .5))
@motif
def web(c, r):
    for i in range(8): a = i * pi / 4 + .2; c.line([(16, 16), (16 + cos(a) * 15, 16 + sin(a) * 15)], 1.1, r, lo=.25)
    for q in (5, 9.5, 14): c.line([(16 + cos(i * pi / 4 + .2) * q * (1 if i % 2 else .94), 16 + sin(i * pi / 4 + .2) * q) for i in range(9)], 1, r, lo=.3)
    c.ell(18, 17, 3.4, 4, 'null', lo=.2).eyes(18, 16, 2, LIGHT[r])
@motif
def bone_(c, r):
    c.line([(8, 24), (24, 8)], 5, 'bone')
    for x, y in ((5, 23), (9, 27), (23, 5), (27, 9)): c.ell(x, y, 3.7, r='bone')
    c.line([(14, 16), (17, 19)], 1, r)
@motif
def quill(c, r): feather(c, r); c.line([(4, 31), (8, 25)], 2, 'ink').ell(5, 29, 2.4, 1.6, 'ink')
@motif
def book(c, r): c.poly([(3, 6), (16, 9), (29, 6), (29, 26), (16, 29), (3, 26)], r, 2.5).poly([(5, 5), (16, 8), (16, 26), (5, 23)], 'paper', 3).poly([(27, 5), (16, 8), (16, 26), (27, 23)], 'paper', 3, hi=.85); [c.line([(7, 9 + i * 3.4), (14, 11 + i * 3.4)], .8, 'ink', sep=False).line([(18, 11 + i * 3.4), (25, 9 + i * 3.4)], .8, 'ink', sep=False) for i in range(4)]
@motif
def crown(c, r): c.poly([(3, 9), (10, 16), (16, 4), (22, 16), (29, 9), (26, 26), (6, 26)], 'gold', 3).rect(5, 23, 22, 5, 'gold'); [c.ell(x, y, 2, r=r, lo=.35) for x, y in ((3.5, 9), (16, 4.5), (28.5, 9), (10, 25), (16, 25), (22, 25))]
@motif
def coffin(c, r): c.poly([(11, 1), (21, 1), (27, 10), (21, 31), (11, 31), (5, 10)], 'wood', 3, tex=vgrain(2, .3)).poly([(12, 4), (20, 4), (24, 10), (19.5, 28), (12.5, 28), (8, 10)], 'wood', 1.5, hi=.7, tex=vgrain(4, .3)).line([(16, 7), (16, 20)], 2.4, r).line([(11.5, 11), (20.5, 11)], 2.4, r)
@motif
def ring(c, r): c.paint(c.mell(16, 19, 11, 10.5) & ~c.mell(16, 19, 7.4, 7), 'gold' if r in ('ember', 'gale', 'verdant', 'echo') else 'silver', 2).poly([(16, 1), (22, 6), (16, 12), (10, 6)], r, 3, lo=.1).px(14, 5, 'ffffff')
@motif
def bell(c, r): c.ell(16, 28, 3, r='iron').poly(curve([(14, 4), (18, 4), (23, 10), (24, 20), (29, 26), (3, 26), (8, 20), (9, 10), (14, 4)]), r if r not in ('stone',) else 'gold', 7).rect(4, 23, 24, 2, 'gold', 1).ell(16, 3.5, 2.5, r='gold')
@motif
def void(c, r):
    c.poly(star(16, 16, 7, 15, 9, .2), r, 4).ell(16, 16, 9.5, r='null', hi=.35).paint(c.mell(16, 16, 9.7) & ~c.mell(17, 17, 8.6), r, 1, lo=.6, sep=False)
@motif
def chain(c, r):
    for x, y, h in ((7, 8, 0), (16, 16, 1), (25, 24, 0)): c.paint(c.mell(x, y, 6.6, 5) & ~c.mell(x, y, 3.8, 2.4), 'iron', 2)
    c.line([(13, 21), (20, 10)], 1.6, r, lo=.5)
@motif
def door(c, r): c.rect(5, 1, 22, 30, 'stone', 2, tex=bricks(5, 4)).paint(c.mrect(8, 8, 16, 23) | c.mell(16, 9, 8, 6), 'wood', 2, tex=vgrain(3, .4)).rect(8, 14, 16, 2, 'iron').rect(8, 25, 16, 2, 'iron').ell(21, 20, 1.6, r='gold').line([(8.5, 9), (8.5, 30)], 1.2, r, lo=.6)
@motif
def mirror(c, r): c.rect(14, 23, 4, 8, 'gold').ell(16, 13, 11, 12.5, 'gold', bev=2).ell(16, 13, 8.4, 10, r, lo=.05, hi=.7).poly([(11, 9), (15, 5), (12, 16), (10, 17)], r, 1, lo=.7, sep=False)
# ---- things to wear and carry
@motif
def wand(c, r): c.line([(4, 29), (13, 19), (23, 8)], 3.8, 'wood', 2, tex=grain(3, .3)).line([(5, 28), (9, 24)], 4.6, 'gold').poly(star(25, 6, 4, 6.5, 2, -pi / 4 + .8), r, 2).glow(25, 6, 6, LIGHT[r], .5)
@motif
def staff(c, r): c.line([(6, 31), (16, 18), (24, 9)], 3.2, 'iron', 2.8).line([(24, 9), (29, 9), (28, 3), (22, 3), (20, 8)], 2.4, 'iron', 1.6).ell(24.5, 6, 3, r=r, lo=.2).glow(24.5, 6, 7, LIGHT[r], .5)
@motif
def bonewand(c, r): c.line([(6, 27), (24, 9)], 4, 'bone', 3); [c.ell(x, y, 3, r='bone') for x, y in ((4, 25), (8, 29), (22, 5), (27, 10))]; c.line([(12, 18), (15, 21)], 1.2, 'red').line([(16, 14), (19, 17)], 1.2, 'red')
@motif
def fork(c, r): c.line([(9, 29), (15, 17)], 3, 'silver').line([(15, 17), (13, 11), (20, 1)], 2.6, 'silver').line([(15, 17), (21, 15), (28, 5)], 2.6, 'silver').glow(22, 6, 9, LIGHT[r], .6); [c.line([(20 + i, 6 + i * 2), (24 + i, 8 + i)], .8, r) for i in range(2)]
@motif
def torch(c, r): c.line([(5, 30), (17, 15)], 4, 'wood', 5).rect(13, 12, 9, 3, 'iron').poly(curve([(18, 14), (12, 9), (16, 5), (19, 0), (24, 6), (24, 11), (18, 14)]), r, 4).ell(19, 9, 2.6, 3.4, 'fire', lo=.5, sep=False)
@motif
def voidwand(c, r): c.line([(4, 29), (23, 8)], 4, r, 2).line([(6, 27), (22, 9.5)], 2, 'null', 1, hi=.3, sep=False).ell(25, 6, 5, r=r).ell(25, 6, 3.4, r='null', hi=.3)
def garment(c, r, trim, extra=0):
    c.poly(curve([(11, 4), (3, 12), (2, 21), (7, 22), (9, 16), (7, 30), (25, 30), (23, 16), (25, 22), (30, 21), (29, 12), (21, 4), (16, 6), (11, 4)]), r, 5, tex=folds(16, 1.1, .16)); c.poly([(12, 4), (16, 13), (20, 4), (16, 7)], trim, 1.5).line([(16, 12), (16, 30)], 1.4, trim)
@motif
def robe(c, r): garment(c, r, 'gold'); c.rect(9, 17, 14, 2, 'wood'); [c.px(16, y, 'fff4bd') for y in (14, 21, 25)]
@motif
def cloak(c, r): c.poly(curve([(13, 3), (6, 9), (2, 29), (9, 27), (16, 31), (23, 27), (30, 29), (26, 9), (19, 3), (13, 3)]), r, 6, tex=folds(16, 1., .24)).poly(curve([(12, 10), (16, 4), (20, 10), (18, 16), (14, 16), (12, 10)]), 'null', 2, hi=.35).ell(16, 16, 2, r='gold')
@motif
def hat(c, r): c.ell(16, 25, 14, 4, r).poly(curve([(7, 24), (12, 12), (15, 4), (24, 2), (20, 8), (25, 24), (7, 24)]), r, 6, tex=noise(5, 1, .15)).poly([(8, 20), (24, 20), (25, 24), (7, 24)], 'gold', 1.5).rect(14, 20, 4, 4, 'paper', 1)
@motif
def mortar(c, r): c.poly([(8, 15), (24, 15), (23, 25), (9, 25)], 'cloth', 4).poly([(16, 4), (31, 12), (16, 20), (1, 12)], 'cloth', 2, lo=.15).line([(16, 12), (26, 14), (27, 24)], 1.3, 'gold').poly([(25, 22), (29, 22), (29, 29), (25, 29)], r, 1.5)
@motif
def hood(c, r): c.poly(curve([(16, 2), (6, 9), (4, 21), (2, 30), (30, 30), (28, 21), (26, 9), (16, 2)]), r, 6, tex=folds(16, .8, .15)).ell(16, 17, 7, 9, 'null', hi=.4).glow(16, 17, 7, LIGHT[r], .5)
@motif
def horn(c, r): c.line([(4, 25), (12, 25), (19, 17), (23, 9)], 3, 'gold', 9).ell(24, 8, 6.4, 5, 'gold', bev=2).ell(24.4, 7.6, 4.2, 3, 'null', hi=.4).rect(10, 23, 3, 5, r)
@motif
def halo(c, r): c.paint(c.mell(16, 16, 14, 8) & ~c.mell(16, 15.4, 10.5, 5), r, 2).ell(16, 15.4, 9.5, 4.2, 'null', hi=.25); [c.px(x, y, LIGHT[r]) for x, y in ((3, 7), (28, 24), (16, 3), (8, 27))]
@motif
def chalk(c, r): c.line([(6, 25), (24, 8)], 6.4, 'paper', lo=.2).line([(10, 21), (16, 15.5)], 6.6, 'tide').line([(3, 29), (12, 30), (22, 28)], 1.2, 'paper')
@motif
def jar(c, r): c.rect(7, 8, 18, 22, 'silver', 5, hi=.55).rect(8, 3, 16, 6, 'wood').ell(16, 21, 6, 6, 'verdant').eyes(16, 18, 5, 'ffe08a', 2).line([(12, 24), (9, 16)], 1.5, 'verdant').line([(20, 24), (23, 16)], 1.5, 'verdant')
@motif
def bag(c, r): c.poly(curve([(12, 9), (4, 18), (5, 28), (16, 31), (27, 28), (28, 18), (20, 9), (12, 9)]), 'wood', 8, tex=folds(16, .8, .12)).poly([(9, 3), (23, 3), (20, 9), (12, 9)], 'wood', 2).line([(11, 9), (21, 9)], 2.2, 'gold'); [c.poly([(x, y), (x + 3, y), (x + 2.4, y + 4), (x + .6, y + 4)], 'bone', 1, lo=.4) for x, y in ((10, 18), (15, 21), (19, 17))]
@motif
def box(c, r): c.poly([(3, 14), (24, 14), (24, 29), (3, 29)], 'wood', 2, tex=grain(4, .3)).poly([(24, 14), (30, 10), (30, 25), (24, 29)], 'wood', 1, hi=.5).poly([(3, 13), (9, 4), (30, 3), (24, 13)], r, 2).ell(13, 21, 4, r='gold').line([(26, 20), (31, 20), (31, 16)], 1.5, 'gold')
@motif
def page(c, r): c.poly([(6, 2), (22, 2), (27, 8), (26, 22), (22, 26), (18, 24), (14, 30), (6, 28)], 'paper', 2, tex=noise(9, 1.5, .2)); [c.line([(9, 8 + i * 4), (22 - i * 1.4, 8 + i * 4)], 1, 'ink', sep=False) for i in range(4)]; c.line([(26, 22), (22, 26), (18, 24), (14, 30)], 1.6, 'ember')
# ---- resources
def gem(c, r): c.rect(12, 2, 8, 5, 'wood').rect(13, 6, 6, 5, 'silver', 2, hi=.6).ell(16, 20, 10, 9.5, 'silver', lo=.1, hi=.55).ell(16, 21, 8, 7.4, r, lo=.2).ell(18, 23, 2.4, r=r, lo=.75, sep=False).ell(12, 17, 1.2, 2.6, 'paper', lo=.8, sep=False)
def res(c, i):
    if i == 'coin': [c.ell(16, y, 11, 5, 'gold', 2) for y in (25, 21, 17)]; c.ell(16, 13, 11, 6, 'gold', 3).ell(16, 12.6, 7, 3.4, 'gold', 1.5, hi=.7)
    elif i == 'mana': c.poly(curve([(16, 2), (20, 11), (26, 19), (23, 27), (16, 30), (9, 27), (6, 19), (12, 11), (16, 2)]), 'tide', 8).ell(16, 21, 5.5, 5, 'echo', lo=.35, sep=False).ell(16, 21, 2.4, r='paper', lo=.7, sep=False)
    elif i == 'wood': [(c.line([(x - 9, y + 2), (x + 9, y - 2)], 8, 'wood', tex=grain(int(x + y), .35)), c.ell(x + 9.4, y - 2, 2.8, 3.8, 'bone', hi=.75), c.ell(x + 9.4, y - 2, 1.2, 1.8, 'wood', sep=False)) for x, y in ((13, 24), (18, 16), (13, 9))]
    elif i == 'slate': [c.poly([(3 + o, y), (24 + o, y - 3), (28 + o, y + 3), (7 + o, y + 7)], 'cloth', 1.6, lo=.2, tex=grain(y, .3)) for y, o in ((22, 0), (15, 2), (8, -1))]; c.line([(9, 11), (13, 12), (19, 9)], .9, 'paper')
    elif i == 'herbs': [c.line([(16, 30), (x, y)], 1.6, 'verdant', 1).ell(x, y, 3.4, 4.6, 'echo' if k % 2 else 'verdant') for k, (x, y) in enumerate(((6, 10), (12, 5), (20, 5), (26, 11), (16, 11)))]; c.rect(12, 23, 8, 3, 'wood')
    elif i == 'ore': rock(c, 'iron'); [c.poly(star(x, y, 4, 4, 1.4), 'tide', 1.5, lo=.35) for x, y in ((11, 13), (21, 20), (20, 10))]
    elif i == 'glass': c.poly([(5, 8), (18, 2), (28, 10), (24, 28), (9, 30)], 'silver', 2, lo=.05, hi=.6).poly([(9, 11), (17, 6), (13, 22), (11, 24)], 'silver', 1, lo=.6, sep=False).line([(18, 2), (16, 18), (24, 28)], .9, 'silver')
    elif i == 'bones': bone_(c, 'bone'); c.line([(9, 8), (24, 24)], 4, 'bone'); [c.ell(x, y, 3.2, r='bone') for x, y in ((6, 8), (10, 5), (23, 27), (27, 23))]
    elif i == 'ink': c.poly([(6, 14), (26, 14), (28, 29), (4, 29)], 'silver', 3, hi=.5).poly([(8, 18), (24, 18), (26, 28), (6, 28)], 'ink', 3).rect(11, 8, 10, 7, 'iron').line([(17, 12), (27, 1)], 2, 'bone', 4)
    elif i in ('silver', 'amber', 'null'):
        if i == 'silver': [c.poly([(x, y + 6), (x + 3, y), (x + 15, y), (x + 18, y + 6), (x + 15, y + 9), (x + 3, y + 9)], 'silver', 2.4, lo=.15) for x, y in ((1, 20), (12, 19), (7, 9))]
        elif i == 'amber': c.poly(curve([(8, 6), (18, 2), (28, 10), (27, 22), (17, 30), (6, 25), (3, 14), (8, 6)]), 'amber', 9).ell(16, 17, 2, 5, 'ink', hi=.5, sep=False).line([(11, 12), (16, 16), (21, 11)], 1, 'ink', sep=False).line([(11, 23), (16, 19), (21, 23)], 1, 'ink', sep=False).ell(11, 9, 2.4, 1.6, 'amber', lo=.9, sep=False)
        else: rock(c, 'null'); c.poly([(10, 14), (16, 8), (23, 13), (21, 22), (12, 23)], 'ink', 2, hi=.1).glow(16, 16, 13, 'bf3f70', .45)
    else: gem(c, i)

def backdrop(c, r, battle):
    """Spell tile: a dark panel in the school's colour, with a cut corner frame."""
    R = RAMPS[r]; Y, X = np.mgrid[0:32, 0:32]; d = np.sqrt((X - 15.5) ** 2 + (Y - 15.5) ** 2) / 22; by = np.tile(BAYER, (8, 8))
    k = np.clip((1 - d) * 2.2 + by - .5, 0, 2).astype(int); c.rgb[:] = R[k] * .8; c.a[:] = True
    e = (X == 0) | (Y == 0) | (X == 31) | (Y == 31); c.rgb[e] = R[3]; c.rgb[(X == 1) & (Y > 0) & (Y < 31) | (Y == 1) & (X > 0) & (X < 31)] = R[2]
    for x, y in ((0, 0), (31, 0), (0, 31), (31, 31)): c.rgb[y, x] = 0; c.a[y, x] = False
    if battle:
        for x, y in ((2, 2), (29, 2), (2, 29), (29, 29)): c.rgb[y, x] = R[5]
def spell_icon(d, copy=0):
    """`copy` tells apart spells that share a picture: 1 is mirrored inside a halo, 2 is a cluster."""
    c = C(32); backdrop(c, d['school'], d['kind'] == 'battle'); f = C(32); M[d['art']](f, d['school'])
    base = c.img()
    if copy == 1:
        h = C(32); h.paint(h.mell(16, 16, 14) & ~h.mell(16, 16, 12.4), d['school'], 1, lo=.35); [h.poly(star(x, y, 4, 3.4, 1), d['school'], 1, lo=.6) for x, y in ((16, 2.5), (29, 16), (16, 29), (3, 16))]
        base.alpha_composite(h.img()); im = f.outline().img().transpose(Image.FLIP_LEFT_RIGHT); base.alpha_composite(im.crop((3, 3, 29, 29)), (3, 3))
    elif copy >= 2:
        s = f.img().resize((17, 17), Image.BOX); a = np.array(s); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); s = Image.fromarray(a)
        for x, y in ((8, 1), (1, 13), (14, 14)):
            o = C(19); q = np.array(s); o.rgb[1:18, 1:18] = q[..., :3]; o.a[1:18, 1:18] = q[..., 3] > 0; o.rgb[~o.a] = 0; base.alpha_composite(o.outline().img(), (x - 1, y - 1))
    else: base.alpha_composite(f.outline().img())
    return base
def item_icon(d):
    c = C(32); M[d['art']](c, d['school'])
    return c.outline().img()
def plain(f, *a): c = C(32); f(c, *a); return c.outline().img()
