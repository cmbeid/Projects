"""Buildings (48 px, three stages) and scenes (180 x 120)."""
from actors import *

class P(C):
    def __init__(s, w, h=None, st=1): super().__init__(w, h); s.st = st; s.lights = []
    def win(s, x, y, w=3, h=5, lit=None, round_=True):
        lit = s.st >= 1 if lit is None else lit
        m = s.mrect(x, y, w, h); m = m | s.mell(x + w / 2, y, w / 2, w / 2) if round_ else m
        s.paint(m, 'fire' if lit else 'null', 1.5, lo=.35 if lit else 0, hi=.85 if lit else .35)
        if lit: s.glow(x + w / 2, y + h / 2, w + 5, 'ffb040', .5); s.lights.append((x + w / 2, y + h / 2, w + 5))
        return s
    def wall(s, x, y, w, h, r='stone', bw=5, bh=3, hi=.72, seed=1): return s.rect(x, y, w, h, r, 2, hi=hi, tex=bricks(bw, bh, .26, seed))
    def roof(s, x, y, w, h, r='cloth', over=2): return s.poly([(x - over, y), (x + w / 2, y - h), (x + w + over, y)], r, 3, tex=bricks(4, 2, .25, 3))
    def cone(s, x, y, w, h, r='cloth'): return s.poly([(x - 2, y), (x + w / 2 - .4, y - h), (x + w / 2 + .4, y - h), (x + w + 2, y)], r, w / 2, tex=bricks(4, 2, .22, 5))
    def dr(s, x, y, w=6, h=9, r='wood'): return s.paint(s.mrect(x, y, w, h) | s.mell(x + w / 2, y, w / 2, w / 2), r, 1.4, hi=.6, tex=vgrain(3, .3))
    def ground(s, r='moss'): return s.ell(24, 43, 22, 4, r, tex=noise(3, .8, .4))

B_ = {}
def bld(f): B_[f.__name__.rstrip('_')] = f; return f
def tank(c, x, y, w, h, r, liquid): c.rect(x, y, w, h, r, w / 2.4); c.ell(x + w / 2, y, w / 2, w / 6, r, bev=1).ell(x + w / 2, y, w / 2 - 1.5, w / 6 - .8, liquid, lo=.3)
def vessel(r):
    """Essence houses share a frame: a shrine around a source."""
    def f(c, inner):
        c.ground('stone'); [c.rect(x, 14, 5, 28, 'stone', 2, tex=bricks(5, 4)) for x in (6, 37)]; c.poly([(3, 15), (24, 4), (45, 15), (45, 18), (3, 18)], 'stone', 2, hi=.8); inner(); c.poly(star(24, 12, 4, 3.4, 1.2), r, 1, lo=.4)
        if c.st >= 1: c.glow(24, 30, 15, LIGHT[r], .5); c.lights.append((24, 30, 14))
        if c.st >= 2: [(c.rect(x, 22, 3, 6, 'gold'), c.ell(x + 1.5, 20, 2, 2.6, r, lo=.4)) for x in (7, 38)]
    return f
@bld
def well(c): c.ground(); c.paint(c.mell(24, 37, 15, 7), 'stone', 3, tex=bricks(5, 3)).ell(24, 34, 11, 4.4, 'null', hi=.3).ell(24, 35, 9, 3, 'tide', lo=.2 + .2 * c.st).line([(11, 35), (11, 14)], 3, 'wood').line([(37, 35), (37, 14)], 3, 'wood').roof(8, 17, 32, 12, 'cloth').line([(24, 16), (24, 26)], 1, 'paper').rect(21, 25, 6, 6, 'wood').glow(24, 34, 13, '86cbdc', .25 + .25 * c.st)
@bld
def hall(c): c.ground(); c.wall(5, 22, 38, 21).roof(5, 23, 38, 16); [c.win(x, 28, 4, 7) for x in (8, 15, 30, 37)]; c.dr(21, 32, 7, 11).ell(24, 17, 3.4, r='gold' if c.st else 'null'); c.st > 1 and c.line([(24, 8), (24, 1)], 1, 'wood').poly([(24, 1), (32, 3), (24, 6)], 'red', 1)
@bld
def timber(c): c.ground(); [c.line([(x, 42), (x + 1, 14)], 3, 'wood', 1.4) or c.ell(x + 1, 12, 5, 7, 'moss', hi=.7, tex=noise(x, .8, .4)) for x in (6, 41)]; c.wall(12, 22, 20, 18, 'wood', 20, 3).roof(12, 23, 20, 12, 'wood').dr(18, 30, 8, 11, 'null').win(27, 27, 3, 4); [(c.line([(14 + i * 2, y), (34 + i * 2, y)], 5, 'wood', tex=grain(y, .3)), c.ell(35 + i * 2, y, 2, 2.5, 'bone', hi=.8)) for i, y in ((0, 43), (3, 39))]
@bld
def quarry(c): c.ell(24, 34, 22, 13, 'cloth', bev=4, tex=noise(3, .8, .4)); [c.ell(24, 35 + i * 1.6, 18 - i * 4.6, 9 - i * 2.4, k, bev=2, hi=h) for i, (k, h) in enumerate((('cloth', .7), ('cloth', .5), ('null', .4)))]; c.line([(34, 36), (30, 14), (15, 9)], 2.2, 'wood').line([(15, 9), (15, 27)], 1, 'paper').rect(11, 26, 8, 5, 'cloth', 1, lo=.3); [c.win(38, 20, 2, 3)] if c.st else 0; c.st > 1 and c.wall(34, 14, 10, 12).roof(34, 15, 10, 8).win(37, 18, 3, 5)
@bld
def vault(c): c.wall(4, 10, 40, 33, 'stone', 7, 5).ell(24, 27, 14, r='iron', bev=4).ell(24, 27, 10.5, r='iron', bev=2, hi=.7); [c.line([(24, 27), (24 + cos(a) * 8, 27 + sin(a) * 8)], 2, 'gold') for a in np.linspace(.3, 5.5, 5)]; c.ell(24, 27, 3, r='gold'); [c.ell(24 + cos(a) * 12.4, 27 + sin(a) * 12.4, 1.2, r='gold') for a in np.linspace(0, 5.5, 8)]; c.st and [c.ell(x, 43, 4, 2, 'gold') for x in (8, 12, 39)]; c.st > 1 and [c.ell(x, 40.5, 4, 2, 'gold') for x in (10, 40, 36)]
@bld
def cistern(c): c.ground('stone'); tank(c, 9, 16, 30, 26, 'stone', 'tide'); [c.line([(9, y), (24, y + 3), (39, y)], 1.6, 'iron') for y in (24, 34)]; c.line([(40, 12), (44, 12), (44, 42)], 3, 'iron').glow(24, 16, 14, '86cbdc', .2 + c.st * .25); c.st > 1 and [c.line([(x, 20), (x, 30)], 1.6, 'tide', lo=.3) for x in (14, 31)]
@bld
def store(c): c.ground(); c.wall(5, 18, 38, 25, 'wood', 38, 4).roof(5, 19, 38, 14, 'wood').dr(16, 26, 16, 17, 'wood'); c.line([(16, 27), (32, 42)], 1.4, 'iron').line([(32, 27), (16, 42)], 1.4, 'iron').win(22, 12, 4, 4); [c.rect(x, y, 7, 7, 'wood', 1.4, lo=.15) for x, y in ((3, 37), (38, 37), (5, 30))[:c.st + 1]]
@bld
def reliquary(c): c.wall(6, 8, 36, 35).roof(6, 9, 36, 8); [(c.rect(9, 17 + j * 8.6, 30, 7, 'null', 1, hi=.4), [c.ell(12.5 + i * 5.7, 21 + j * 8.6, 2, 2.4, (['ember', 'tide', 'stone', 'gale', 'verdant', 'bone', 'echo', 'hollow'] * 2)[i + j * 5], lo=.25) for i in range(5) if i + j * 5 < 4 + c.st * 6]) for j in range(3)]; c.st and c.glow(24, 28, 16, 'c6aae8', .3)
@bld
def kiln(c): vessel('ember')(c, lambda: (c.poly(curve([(12, 42), (13, 26), (19, 19), (29, 19), (35, 26), (36, 42)]), 'red', 7, tex=bricks(5, 3, .25), hi=.7), c.paint(c.mell(24, 35, 6, 7), 'null', 1, hi=.3), c.poly(curve([(24, 27), (28, 35), (24, 41), (20, 35), (24, 27)]), 'fire', 3)))
@bld
def pool(c): vessel('tide')(c, lambda: (c.poly([(12, 30), (36, 30), (42, 42), (6, 42)], 'stone', 2), c.poly([(14, 32), (34, 32), (38, 40), (10, 40)], 'tide', 4, lo=.2, tex=folds(0, .8, .12)), c.line([(24, 18), (24, 34)], 2.4, 'tide', 3.4, lo=.4)))
@bld
def circle(c): c.ground(); [c.poly([(x - 3, y), (x - 2.4, y - h), (x + 2, y - h - 1), (x + 3, y)], 'stone', 2.4, tex=noise(x, .9, .35)) for x, y, h in ((13, 34, 17), (24, 32, 20), (35, 34, 17), (7, 39, 18), (41, 39, 18), (16, 44, 15), (32, 44, 15))]; c.ell(24, 38, 6, 2, 'null', hi=.3); c.st and c.glow(24, 36, 17, 'e6dcc0', .4) and c.lights.append((24, 36, 14)); c.st > 1 and [c.line([(x, y), (x, y + 5)], 1.2, 'fire') for x, y in ((13, 21), (24, 17), (35, 21))]
@bld
def loft(c): c.ground(); c.wall(15, 16, 18, 27).cone(15, 17, 18, 15, 'gale'); [c.paint(c.mrect(x, 21, 6, 11) | c.mell(x + 3, 21, 3), 'null', 1, hi=.4) for x in (17, 25)]; [c.line([(x, 23), (x + d, 25), (x + d * 1.6, 31)], 3, 'paper', 1.4) for x, d in ((18, -7), (30, 7))]; c.dr(21, 35, 6, 8).line([(24, 3), (24, 0)], 1, 'iron').line([(20, 1), (29, 1)], 1.2, 'gold'); c.st > 1 and c.line([(2, 14), (9, 13), (12, 9), (9, 7)], 1.3, 'gale').line([(36, 12), (43, 11), (46, 7)], 1.3, 'gale')
@bld
def library(c): c.ground(); c.wall(4, 16, 40, 27).roof(4, 17, 40, 12); [(c.rect(x, 20, 8, 20, 'wood', 1), [c.rect(x + 1 + i * 1.6, 22 + j * 6, 1.5, 4.6, ('red', 'tide', 'gold', 'verdant', 'echo')[(i + j * 2 + x) % 5], .6) for i in range(4) for j in range(3)]) for x in (7, 33)]; c.win(18, 22, 4, 8).win(26, 22, 4, 8).dr(21, 34, 6, 9); c.st > 1 and c.win(22, 9, 4, 4)
@bld
def dorm(c): c.ground(); c.wall(6, 14, 36, 29, 'stone').roof(6, 15, 36, 13, 'red'); [c.win(9 + i * 8.6, 19 + j * 9, 4, 5, (i + j * 4) in ((2,), (0, 2, 5, 7), range(8))[c.st]) for j in range(2) for i in range(4)]; c.dr(21, 36, 6, 7).rect(33, 1, 4, 9, 'stone')
@bld
def garden(c): c.rect(3, 26, 42, 17, 'moss', 3, tex=noise(4, .9, .5)); [c.wall(x, 18, 4, 25) for x in (2, 42)]; [c.line([(x, y), (x + 1, y - 9)], 1.4, 'verdant').ell(x + 1, y - 10, 2.8, 3.4, k, lo=.15) for x, y, k in ((10, 40, 'echo'), (17, 34, 'verdant'), (23, 41, 'hollow'), (30, 34, 'echo'), (36, 40, 'verdant'), (12, 31, 'gale'), (36, 30, 'hollow'))[:4 + c.st * 2]]; c.wall(2, 14, 6, 6).wall(40, 14, 6, 6).line([(6, 16), (24, 8), (42, 16)], 1.6, 'iron').glow(24, 32, 18, 'c6aae8', .15 + .15 * c.st)
@bld
def smelter(c): c.ground('stone'); c.poly([(9, 43), (12, 20), (36, 20), (39, 43)], 'iron', 6, tex=bricks(6, 4)).rect(16, 6, 6, 16, 'iron').rect(28, 2, 6, 20, 'iron').paint(c.mell(24, 36, 7, 6), 'null', 1, hi=.3).poly(curve([(24, 29), (28, 36), (24, 41), (20, 36), (24, 29)]), 'tide', 3, lo=.35).glow(24, 36, 14, '86cbdc', .3 + c.st * .2); c.st > 1 and [c.ell(x, y, s, r='cloth', lo=.3) for x, y, s in ((32, 1, 3), (37, 3, 2))]
@bld
def bed(c): vessel('verdant')(c, lambda: (c.rect(10, 32, 28, 10, 'wood', 2, tex=grain(2, .3)), c.rect(12, 30, 24, 5, 'ink', 2, lo=.2), [c.line([(x, 32), (x + wob(x * .3, 2), h)], 1.8, 'verdant').ell(x + wob(x * .3, 2), h, 3.2, r='verdant', lo=.2) for x, h in ((15, 24), (21, 20), (27, 22), (33, 25))]))
@bld
def market(c): c.ground(); c.rect(6, 30, 36, 12, 'wood', 2, tex=grain(3, .3)); [c.line([(x, 32), (x, 14)], 2, 'wood') for x in (7, 41)]; [c.poly([(4 + i * 6.7, 9), (10.7 + i * 6.7, 9), (11.4 + i * 6.7, 20), (3.4 + i * 6.7, 20)], ('red', 'paper')[i % 2], 2) for i in range(6)]; [c.ell(x, 28, 3, 2.6, k) for x, k in ((12, 'verdant'), (18, 'amber'), (24, 'red'), (31, 'gold'), (37, 'echo'))[:3 + c.st]]; c.st and c.ell(24, 23, 2, 2.6, 'fire', lo=.5).glow(24, 24, 13, 'ffb040', .5)
@bld
def infirmary(c): c.ground(); c.wall(6, 18, 36, 25, 'paper', 6, 4).roof(6, 19, 36, 13, 'cloth'); [c.win(x, 25, 5, 7) for x in (9, 34)]; c.dr(20, 31, 8, 12, 'verdant').rect(22.4, 9.4, 3, 9, 'red').rect(19.4, 12.4, 9, 3, 'red'); c.st > 1 and [c.ell(x, 41, 4, 3, 'verdant') for x in (9, 39)]
@bld
def duel(c): c.ground('stone'); c.wall(4, 20, 40, 23).rect(2, 16, 44, 5, 'stone'); [c.rect(x, 12, 5, 6, 'stone') for x in (3, 12, 21, 30, 40)]; c.paint(c.mrect(17, 28, 14, 15) | c.mell(24, 28, 7), 'null', 2, hi=.4).line([(19, 40), (29, 27)], 1.8, 'silver').line([(29, 40), (19, 27)], 1.8, 'silver'); [c.poly([(x, 22), (x + 6, 22), (x + 6, 36), (x + 3, 33), (x, 36)], k, 1.5) for x, k in ((7, 'red'), (35, 'tide'))[:max(1, c.st + 1)]]; c.st and c.glow(24, 34, 10, 'ffb040', .3)
@bld
def glassworks(c): c.ground(); c.wall(5, 22, 38, 21, 'iron', 6, 4); [c.poly([(5 + i * 12.8, 23), (11 + i * 12.8, 12), (17.6 + i * 12.8, 23)], 'silver', 2, lo=.05, hi=.75) for i in range(3)]; [c.rect(8 + i * 11.6, 27, 9, 10, 'tide' if i != c.st else 'fire', 1.2, lo=.1) .line([(8 + i * 11.6, 32), (17 + i * 11.6, 32)], .9, 'iron') for i in range(3)]; c.rect(38, 4, 5, 16, 'red', 2, tex=bricks(4, 2)).glow(24, 32, 15, 'ffb040', .15 + .2 * c.st)
@bld
def crypt(c): c.ground(); c.wall(8, 18, 32, 25).poly([(4, 19), (24, 7), (44, 19)], 'stone', 3).ell(24, 14, 3, r='null'); [c.rect(x, 20, 4, 23, 'bone', 2) for x in (9, 35)]; c.paint(c.mrect(17, 28, 14, 15) | c.mell(24, 28, 7), 'null', 2, hi=.3); skullat(c, 24, 33, .5); c.st and c.eyes(24, 34, 4.6, 'fbf6dc'); c.line([(24, 7), (24, 0)], 1.6, 'iron').line([(21, 3), (27, 3)], 1.6, 'iron'); c.st > 1 and [c.ell(x, 40, 1.6, 2.4, 'fire', lo=.5).glow(x, 40, 6, 'ffb040', .5) for x in (5, 43)]
@bld
def bell(c): c.ground(); c.wall(14, 16, 20, 27).cone(14, 14, 20, 14).rect(12, 13, 24, 3, 'stone').paint(c.mrect(18, 18, 12, 10) | c.mell(24, 18, 6), 'null', 1, hi=.4).poly(curve([(23, 17), (25, 17), (28, 22), (30, 27), (18, 27), (20, 22), (23, 17)]), 'gold', 3).ell(24, 28, 1.4, r='iron').win(22.5, 32, 3, 5); c.st > 1 and [c.line([(24 + s * 14, 18), (24 + s * 17, 22), (24 + s * 14, 26)], 1.2, 'gold') for s in (-1, 1)]
@bld
def workshop(c): c.ground(); c.wall(5, 22, 38, 21, 'wood', 38, 3).roof(5, 23, 38, 12, 'red').dr(27, 28, 12, 15, 'null').win(9, 28, 5, 6, round_=False).win(17, 28, 5, 6, round_=False).poly(star(24, 17, 8, 5, 3.4), 'iron', 1.4).ell(24, 17, 1.6, r='null'); c.poly([(29, 36), (38, 36), (36, 39), (36, 42), (31, 42), (31, 39)], 'iron', 1.4); c.st > 1 and c.rect(37, 4, 4, 12, 'stone').ell(40, 2, 3, 2, 'cloth', lo=.3)
@bld
def scriptorium(c): c.ground(); c.wall(6, 16, 36, 27, 'paper', 6, 4, hi=.65).roof(6, 17, 36, 12, 'ink'); [c.win(x, 22, 4, 9) for x in (9, 16, 28, 35)]; c.dr(21, 34, 6, 9).poly(curve([(22, 14), (24, 6), (29, 1), (27, 8), (22, 14)]), 'bone', 2); c.st > 1 and [c.poly([(x, y), (x + 5, y - 1), (x + 5, y + 4), (x, y + 5)], 'paper', 1) for x, y in ((3, 36), (40, 37))]
@bld
def chamber(c): vessel('echo')(c, lambda: [c.paint(c.mell(24, 30, q, q) & ~c.mell(24, 30, q - 1.8), 'echo', 1, lo=.15 + i * .15) for i, q in enumerate((12, 8.6, 5.2))] and c.ell(24, 30, 2, r='echo', lo=.7))
@bld
def observatory(c): c.ground(); c.wall(9, 26, 30, 17).paint(c.mell(24, 26, 17, 15) & c.mrect(0, 0, 48, 27), 'iron', 9).poly([(20, 11), (28, 11), (29, 26), (19, 26)], 'null', 1, hi=.4).line([(24, 23), (34, 7)], 5, 'gold', 7).ell(34.6, 6.4, 3.4, 2.6, 'tide', lo=.4).dr(21, 34, 6, 9).win(12, 32, 3, 4).win(33, 32, 3, 4); c.st > 1 and [c.poly(star(x, y, 4, 2.6, .8), 'paper', 1, lo=.5) for x, y in ((8, 6), (43, 14), (14, 3))]
@bld
def mint(c): c.ground('stone'); c.wall(4, 18, 40, 25, 'ink', 6, 4).poly([(2, 19), (24, 6), (46, 19)], 'ink', 3); [c.rect(x, 20, 4, 21, 'stone', 2) for x in (6, 15, 29, 38)]; c.ell(24, 14, 4.4, r='gold').dr(20, 30, 8, 13, 'gold'); [c.ell(x, y, 3.6, 1.8, 'gold') for x, y in ((10, 43), (16, 44), (36, 43), (12, 41), (38, 41), (41, 43))[:c.st * 3]]
@bld
def ley(c): c.ground('stone'); c.poly([(21, 2), (27, 2), (26, 38), (24, 43), (22, 38)], 'iron', 3); [c.paint(c.mell(24, y, 9 - i, 3) & ~c.mell(24, y, 6.4 - i, 1.6), 'gold', 1) for i, y in enumerate((12, 20, 28))]; [c.line([(24, 40), (24 + s * 8, 41 + i), (24 + s * (14 + i * 3), 38 + i * 3)], 1.6, 'tide', .8, lo=.4) for s in (-1, 1) for i in range(2)]; c.glow(24, 34, 22, '86cbdc', .35 + .2 * c.st); c.lights.append((24, 34, 16))
@bld
def sawmill(c): c.ell(24, 44, 23, 4, 'tide', lo=.1, hi=.7); c.wall(4, 18, 24, 24, 'wood', 24, 3).roof(4, 19, 24, 12, 'cloth').win(9, 25, 4, 6).dr(17, 31, 7, 11); c.paint(c.mell(34, 31, 12) & ~c.mell(34, 31, 8.6), 'wood', 2); [c.line([(34, 31), (34 + cos(a) * 12, 31 + sin(a) * 12)], 2, 'wood') for a in np.linspace(0, 5.5, 8)]; c.ell(34, 31, 2.4, r='iron'); c.st > 1 and c.line([(22, 14), (40, 14), (44, 24)], 2, 'tide', lo=.3)
@bld
def silvermine(c): c.poly([(1, 43), (8, 20), (20, 8), (33, 12), (42, 24), (47, 43)], 'cloth', 7, tex=noise(8, 1.3, .4)).paint(c.mrect(15, 28, 18, 15) | c.mell(24, 28, 9, 7), 'null', 2, hi=.3).line([(15, 43), (15, 25), (33, 25), (33, 43)], 3, 'wood'); [c.line(p, 1.8, 'silver', .8, lo=.4) for p in ([(12, 24), (17, 17), (22, 18)], [(31, 16), (36, 22), (38, 30)], [(8, 34), (11, 38)])[:1 + c.st]]; c.poly([(19, 38), (29, 38), (28, 43), (20, 43)], 'iron', 1.4).ell(24, 38, 4.4, 2, 'silver', lo=.3).glow(24, 24, 20, 'd0dde5', .15 + .1 * c.st)
@bld
def amberpress(c): c.ground('stone'); [c.rect(x, 6, 5, 36, 'iron', 2) for x in (7, 36)]; c.rect(5, 5, 38, 6, 'iron', 2).line([(24, 9), (24, 23)], 5, 'silver', tex=lambda X, Y: np.where(Y % 2 == 0, -.2, 0)).rect(13, 22, 22, 6, 'iron', 2).rect(13, 37, 22, 6, 'iron', 2).ell(24, 32.6, 9, 5, 'amber', lo=.2).glow(24, 33, 14, 'fccf62', .3 + .15 * c.st).line([(33, 40), (38, 44)], 1.8, 'amber'); c.st > 1 and c.ell(39, 44, 3, 1.8, 'amber', lo=.4)
@bld
def gallery(c): c.rect(2, 5, 44, 38, 'wood', 2, hi=.5, tex=vgrain(3, .2)); [(c.rect(x, 10, 11, 15, 'gold', 1.4), c.rect(x + 1.6, 11.6, 7.8, 11.8, 'null', 1, hi=.4), c.ell(x + 5.5, 16, 2.2, 2.6, 'flesh'), c.poly([(x + 2, 23), (x + 3.6, 19), (x + 7.4, 19), (x + 9, 23)], 'cloth', 1.4), c.st > i and c.eyes(x + 5.5, 16, 2, 'ea7f98')) for i, x in enumerate((4, 18.5, 33))]; c.rect(2, 32, 44, 11, 'red', 2, hi=.6).rect(2, 30, 44, 3, 'gold')
@bld
def hollowroom(c): vessel('hollow')(c, lambda: (c.paint(c.mrect(14, 24, 20, 18) | c.mell(24, 24, 10, 8), 'null', 3, hi=.35), c.ell(24, 30, 6, 7, 'hollow', lo=.1).ell(24, 30, 4, 5, 'null', hi=.2), [c.rect(x, 36, 4, 6, 'wood', 1).rect(x, 32, 1.4, 5, 'wood', .6) for x in (15, 29)]))
@bld
def nullvault(c): c.wall(4, 8, 40, 35, 'null', 7, 5, hi=.95).poly(star(24, 26, 8, 16, 12), 'iron', 3).ell(24, 26, 10, r='null', hi=.25).paint(c.mell(24, 26, 10.4) & ~c.mell(24.6, 26.6, 9), 'hollow', 1, lo=.4); c.st and c.eyes(24, 25, 6, 'ffd3cf'); c.st > 1 and [c.px(24 + cos(a) * 19, 26 + sin(a) * 15, 'ea7f98') for a in np.linspace(0, 6, 12)]

def building(i, st):
    c = P(48, st=st); B_[i](c)
    if st == 0:
        g = noise(sum(map(ord, i)), 1.6, 1.); Y, X = np.mgrid[0:48, 0:48]; m = c.a & (g(X, Y) > .62) & (Y > 14); c.rgb[m] = c.rgb[m] * .45 + RAMPS['moss'][3] * .55
        c.rgb = c.rgb * .86
    return c.outline().img()

# ---- scenes ---------------------------------------------------------------------
def grad(c, r, y0, y1, a=0., b=1., amp=.9):
    R = RAMPS[r]; Y, X = np.mgrid[0:c.h, 0:c.w]; k = np.clip((Y - y0) / (y1 - y0), 0, 1); by = np.tile(BAYER, (c.h // 4 + 1, c.w // 4 + 1))[:c.h, :c.w]
    i = np.clip(np.floor((a + (b - a) * k) * 6 + .5 + (by - .5) * amp), 0, 6).astype(int); m = (Y >= y0) & (Y < y1); c.rgb[m] = R[i[m]]; c.a[m] = True; return c
def sky(c, moon_=True, x=140, y=26):
    grad(c, 'night', 0, 86, .05, .72)
    rng = np.random.default_rng(4); [c.px(rng.integers(0, c.w), rng.integers(0, 60), ('4e648a', '8c91a8', 'd0dde5')[rng.integers(0, 3)]) for _ in range(46)]
    if moon_: c.ell(x, y, 13, r='bone', tex=noise(5, 1.8, .35), sep=False); Y, X = np.mgrid[0:c.h, 0:c.w]; d = np.sqrt((X - x) ** 2 + (Y - y) ** 2); by = np.tile(BAYER, (30, 45)); m = (d > 13) & (d < 30) & ((30 - d) / 30 > by); c.rgb[m] = c.rgb[m] * .7 + np.array([90, 100, 125]) * .3
    for px, py, w in ((30, 30, 30), (112, 40, 36), (165, 48, 30), (70, 18, 22)): [c.ell(px + q * w * .3, py + abs(q) * 1.4, w * .34, 3.4 - abs(q) * .8, 'night', lo=.35, hi=.85, sep=False) for q in (-1.6, -.8, 0, .8, 1.6)]
def deadtree(c, x, y, h, s=1, r='ink'):
    c.line([(x, y), (x + s, y - h * .5), (x - s * 2, y - h)], h * .09, r, 1, hi=.7)
    for k, d, l in ((.4, 1, .34), (.55, -1, .36), (.7, 1, .26), (.82, -1, .2)): p = (x + s * .4, y - h * k); c.line([p, (p[0] + d * h * l * .6, p[1] - h * .1), (p[0] + d * h * l, p[1] - h * .26)], h * .045, r, .8, hi=.7); c.line([(p[0] + d * h * l * .6, p[1] - h * .1), (p[0] + d * h * l * .9, p[1] - h * .04)], h * .03, r, .7, hi=.7)
def vign(c, k=.6):
    Y, X = np.mgrid[0:c.h, 0:c.w]; d = np.sqrt(((X - c.w / 2) / (c.w * .62)) ** 2 + ((Y - c.h * .52) / (c.h * .72)) ** 2); by = np.tile(BAYER, (c.h // 4 + 1, c.w // 4 + 1))[:c.h, :c.w]
    q = np.floor(np.clip(d - .55, 0, 1) * 1.7 * 5 + by) / 5; c.rgb = c.rgb * (1 - np.clip(q, 0, 1)[..., None] * k); return c
def floor(c, y, r='stone', w=22, seed=3, hi=.7):
    grad(c, r, y, c.h, hi * .55, hi * .3, .8); n = 0; yy = y; rows = []
    while yy < c.h: rows.append(yy); yy += 3 + n * 2; n += 1
    g = np.random.default_rng(seed)
    for i, yy in enumerate(rows):
        h = 3 + i * 2; c.rgb[yy, :] *= .55
        k = (yy - y + 14) / 30 * w
        for j in range(-8, 9):
            x = c.w / 2 + (j + (i % 2) * .5) * k
            for q in range(h):
                xx = int(x + (x - c.w / 2) * q * .016)
                if 0 <= xx < c.w and yy + q < c.h: c.rgb[yy + q, xx] *= .6
            if g.random() < .3: x0, x1 = int(max(0, x + 1)), int(min(c.w, x + k)); c.rgb[yy + 1:yy + h, x0:x1] *= 1.16
    return c
def torchlight(c, x, y): c.rect(x - 1.5, y, 3, 7, 'iron').poly(curve([(x, y - 9), (x + 3, y - 3), (x, y + 1), (x - 3, y - 3), (x, y - 9)]), 'fire', 2.4).glow(x, y - 3, 26, 'ff9a40', .5); c.lights.append((x, y - 3, 22))
def arch(c, x, y, w, h, r='stone', inner='null', hi=.7): c.paint(c.mrect(x, y, w, h) | c.mell(x + w / 2, y, w / 2, w * .5), r, 3, hi=hi, tex=bricks(6, 4)); c.paint(c.mrect(x + 5, y + 2, w - 10, h - 2) | c.mell(x + w / 2, y + 2, w / 2 - 5, w * .5 - 5), inner, 3, hi=.4); return c

def academy(st):
    c = P(180, 120, st=st); sky(c); c.poly(curve([(-5, 84), (30, 66), (70, 74), (110, 62), (150, 72), (186, 64)]) + [(186, 120), (-5, 120)], 'night', 6, hi=.55, sep=False)
    [deadtree(c, x, 88, h, s) for x, h, s in ((8, 44, 1), (170, 50, -1), (156, 30, 1))]
    c.poly(curve([(-5, 92), (40, 84), (90, 82), (140, 84), (186, 92)]) + [(186, 121), (-5, 121)], 'moss', 9, hi=.55, tex=noise(5, 1.4, .3)); W = lambda q: c.st >= q
    # wings go up as the academy grows; before that, only their footings show
    if st >= 3: c.wall(24, 34, 15, 56, seed=2, hi=.6).cone(24, 35, 15, 20); [c.win(30, y, 3, 5, W(3)) for y in (42, 55, 68)]
    else: c.wall(24, 74 - st * 6, 15, 14 + st * 6, seed=2, hi=.5).poly([(24, 76 - st * 6), (28, 70 - st * 6), (33, 75 - st * 6), (39, 71 - st * 6), (39, 80), (24, 80)], 'stone', 2, hi=.5)
    if st >= 4: c.wall(139, 22, 13, 68, seed=4, hi=.6).cone(139, 23, 13, 21, 'echo'); [c.win(144, y, 3, 5) for y in (30, 44, 58, 72)]
    else: c.wall(139, 76, 13, 12, seed=4, hi=.45)
    if st >= 1: c.wall(36, 56, 34, 34, hi=.62).roof(36, 57, 34, 13); [c.win(x, 66, 4, 8, W(1)) for x in (41, 50, 59)]
    else: c.wall(36, 70, 34, 20, hi=.5).poly([(36, 72), (40, 62), (48, 71), (57, 66), (64, 72), (70, 64), (70, 80), (36, 80)], 'stone', 2, hi=.5, tex=bricks(5, 3)); [c.win(x, 76, 4, 7, False) for x in (42, 58)]
    if st >= 2: c.wall(108, 56, 34, 34, seed=6, hi=.62).roof(108, 57, 34, 13); [c.win(x, 66, 4, 8, W(2)) for x in (114, 123, 132)]
    else: c.wall(108, 74, 34, 16, seed=6, hi=.48).poly([(108, 76), (113, 69), (122, 75), (130, 70), (142, 76), (142, 82), (108, 82)], 'stone', 2, hi=.48, tex=bricks(5, 3))
    # the great hall and clock
    c.wall(68, 46, 42, 46, seed=8, hi=.68)
    if st: c.roof(68, 47, 42, 19)
    else: c.poly([(66, 48), (78, 38), (84, 44), (91, 34), (97, 45), (112, 48)], 'cloth', 3, tex=bricks(4, 2, .25, 3)).poly([(84, 40), (90, 36), (95, 47), (85, 47)], 'null', 1, hi=.3)
    c.wall(82, 22, 14, 32, seed=9, hi=.7).cone(82, 23, 14, 17); c.ell(89, 31, 4.6, r='gold' if st else 'iron').ell(89, 31, 3.2, r='paper' if st else 'stone').line([(89, 31), (89, 28.6)], .8, 'ink', sep=False).line([(89, 31), (91, 32)], .8, 'ink', sep=False)
    [c.win(x, 58, 5, 11, W(1)) for x in (73, 100)]; c.paint(c.mrect(82, 72, 14, 20) | c.mell(89, 72, 7), 'stone', 2, hi=.9).dr(84, 74, 10, 17, 'wood').line([(89, 72), (89, 91)], .8, 'ink')
    c.poly([(84, 92), (94, 92), (112, 121), (66, 121)], 'stone', 3, hi=.5, tex=bricks(7, 3))
    # well, gate posts, students' light
    c.paint(c.mell(50, 104, 11, 5), 'stone', 2, tex=bricks(4, 2)).ell(50, 102, 8, 3, 'tide', lo=.2 + .1 * st).glow(50, 102, 16, '86cbdc', .35 + .06 * st); c.lights.append((50, 102, 13))
    for x in (6, 164): c.wall(x, 88, 10, 30, seed=x, hi=.75).rect(x - 1, 85, 12, 4, 'stone').ell(x + 5, 82, 3.6, r='stone')
    [c.line([(x, 94), (x, 116)], 1.2, 'ink') for x in (18, 22, 26, 155, 159)]; c.line([(16, 97), (28, 97)], 1.2, 'ink').line([(153, 97), (164, 97)], 1.2, 'ink')
    if st >= 2:
        for x in (74, 104): c.line([(x, 108), (x, 95)], 1.6, 'iron').ell(x, 93, 2.4, 3, 'fire', lo=.4).glow(x, 93, 14, 'ffb040', .5); c.lights.append((x, 93, 12))
    if st == 0: [c.line([(x, y), (x + 3, y - 9), (x + 1, y - 17)], 1.4, 'verdant', .8, hi=.7) for x, y in ((70, 91), (76, 90), (104, 91), (109, 88), (39, 89), (118, 89))]
    return vign(c, .55)

SCN = {}
def scn(f): SCN[f.__name__] = f; return f
@scn
def quad(c):
    sky(c, x=36); [arch(c, x, 48, 26, 42, hi=.5) for x in (-4, 24, 52, 80, 108, 136, 164)]; c.rect(-1, 30, 184, 12, 'stone', 3, hi=.55, tex=bricks(7, 4)); [c.win(x, 33, 3, 5, x in (62, 146)) for x in range(6, 180, 28)]
    c.poly([(-2, 86), (182, 86), (182, 121), (-2, 121)], 'moss', 8, hi=.6, tex=noise(3, 1.2, .5)).poly([(70, 86), (100, 86), (128, 121), (36, 121)], 'stone', 3, hi=.5, tex=bricks(8, 4)); c.rect(83, 74, 10, 16, 'stone', 3).ell(88, 74, 9, 3, 'stone').line([(88, 74), (92, 66)], 1.6, 'gold')
    g = np.random.default_rng(3); [c.line([(x, y), (x + g.uniform(-2, 2), y - h)], 1.3, 'verdant', .6, hi=.35 + (y - 86) / 60) for x, y, h in sorted(((g.uniform(0, 180), g.uniform(92, 120), g.uniform(6, 13)) for _ in range(110)), key=lambda q: q[1]) if abs(x - 86) > 20 + (y - 86)]; deadtree(c, 164, 100, 74, -1)
@scn
def cellars(c):
    c.rect(-1, -1, 183, 90, 'cloth', 3, hi=.4, tex=bricks(9, 5)); [arch(c, x, 34, 46, 60, 'stone', 'null', .5) for x in (-10, 38, 96, 144)]
    for x in (31, 88, 140): c.rect(x, 0, 10, 92, 'stone', 4, hi=.65, tex=bricks(6, 5)).rect(x - 2, 10, 14, 5, 'stone')
    c.line([(0, 18), (60, 20), (62, 34), (180, 32)], 4, 'iron'); c.line([(62, 34), (62, 92)], 1.6, 'tide', lo=.3); torchlight(c, 36, 40); torchlight(c, 145, 40)
    c.poly([(-1, 88), (181, 88), (181, 121), (-1, 121)], 'tide', 6, hi=.5, tex=lambda X, Y: np.sin(X * .35 + Y * 1.7) * .1 + np.where((Y % 4 == 0) & (np.sin(X * .2 + Y) > .3), .25, 0)); [c.line([(x - w, y), (x + w, y)], 1, 'tide', lo=.55, sep=False) for x, y, w in ((36, 96, 8), (145, 97, 9), (62, 94, 5), (90, 110, 12))]; [c.rect(x, y, 14, 9, 'wood', 2, hi=.7) for x, y in ((8, 90), (160, 94))]
@scn
def shut(c):
    c.rect(-1, -1, 183, 94, 'cloth', 2, hi=.5, tex=lambda X, Y: np.where(X % 9 == 0, -.2, 0)); c.rect(-1, 62, 183, 30, 'wood', 2, hi=.55, tex=vgrain(3, .25)).rect(-1, 60, 183, 3, 'wood')
    c.rect(46, 16, 88, 38, 'wood', 2).rect(49, 19, 82, 32, 'verdant', 2, hi=.3, tex=noise(4, 3, .3)); [c.line([(54 + i * 11, 26 + j * 7), (61 + i * 11, 25.4 + j * 7)], 1, 'paper', hi=.7, sep=False) for i in range(7) for j in range(3) if (i * j + i) % 4]
    for x in (8, 146): c.rect(x, 12, 26, 42, 'wood', 2).rect(x + 3, 15, 20, 36, 'night', 1, lo=.4); [c.line([(x - 2, y), (x + 28, y + d)], 4, 'wood', hi=.8, tex=grain(y, .3)) for y, d in ((20, 5), (34, -4), (46, 3))]; c.glow(x + 13, 32, 22, '8c91a8', .35)
    floor(c, 92, 'wood', 24); [c.rect(x, 80, 18, 5, 'wood', 2, lo=.1).line([(x + 2, 85), (x, 98)], 2, 'wood').line([(x + 16, 85), (x + 18, 98)], 2, 'wood') for x in (4, 34, 128, 158)]; c.lights.append((21, 32, 20)); c.lights.append((159, 32, 20))
@scn
def rookery(c):
    sky(c, x=92, y=30); [c.line([(90, -6), (x, 60 + abs(x - 90) * .1)], 5, 'wood', 7, hi=.55) for x in (-20, 30, 150, 200)]; c.rect(-1, 56, 183, 8, 'wood', 3, hi=.6, tex=grain(3, .3)); [c.rect(x, 30, 7, 66, 'wood', 3, hi=.6, tex=vgrain(x, .3)) for x in (12, 56, 118, 160)]
    c.rect(-1, 64, 183, 30, 'wood', 2, hi=.35, tex=lambda X, Y: np.where(X % 11 == 0, -.25, 0)); [(c.ell(x, y, 13, 5, 'wood', tex=noise(x, .5, .8)), [c.ell(x - 5 + i * 5, y - 3, 2.6, 3.2, 'gale', hi=.9) for i in range(3)]) for x, y in ((36, 54), (140, 54), (92, 60))]; floor(c, 92, 'wood', 26, 5)
    [crowat(c, x, y, .42, q) for x, y, q in ((74, 50, 0), (166, 52, .3), (18, 24, .5))]; [c.poly([(x, y), (x + 7, y + 1), (x + 6, y + 6), (x - 1, y + 5)], 'paper', 1) for x, y in ((50, 100), (112, 108), (30, 112), (150, 101))]; c.lights.append((92, 30, 24))
@scn
def glass(c):
    grad(c, 'moss', 0, 94, .55, .25); c.glow(120, 24, 60, 'aebb80', .5); [c.line([(90, -20), (x, 40), (x, 96)], 2.4, 'iron', hi=.6) for x in (-2, 28, 58, 90, 122, 152, 182)]; [c.line([(0, y), (180, y)], 1.8, 'iron', hi=.6) for y in (26, 48, 70)]
    g = np.random.default_rng(6)
    for x, h in ((10, 60), (40, 40), (146, 44), (172, 64)): c.line([(x, 98), (x + 2, 98 - h * .5), (x - 1, 98 - h)], 3, 'verdant', 1.4, hi=.6); [c.poly(curve([(x, 98 - h * k), (x + s * 9, 90 - h * k), (x + s * 20, 97 - h * k), (x + s * 9, 99 - h * k), (x, 98 - h * k)]), 'verdant', 3, hi=.65) for k, s in ((.98, 1), (.98, -1), (.75, 1), (.7, -1), (.45, 1), (.4, -1))]
    [c.line([(x, -2), (x + g.uniform(-3, 3), h * .5), (x, h)], 1.6, 'verdant', .8, hi=.6) or c.ell(x, h, 2.6, 3, 'hollow', lo=.2) for x, h in ((24, 34), (66, 22), (112, 28), (134, 18), (158, 30))]; floor(c, 94, 'moss', 22, 4, .6); [(c.poly([(x, 92), (x + 14, 92), (x + 12, 103), (x + 2, 103)], 'red', 3), c.ell(x + 7, 87, 8, 6, 'verdant', tex=noise(x, .8, .5)), c.ell(x + 5, 84, 2.4, r='amber', lo=.2)) for x in (24, 142)]
@scn
def ossuary(c):
    c.rect(-1, -1, 183, 96, 'bone', 2, hi=.22, tex=bricks(8, 5))
    for x in range(8, 180, 42):
        c.paint(c.mrect(x, 20, 32, 66) | c.mell(x + 16, 20, 16, 12), 'null', 3, hi=.35)
        for j in range(4): c.rect(x - 1, 34 + j * 15, 34, 3, 'stone', 1, hi=.6); [skullat(c, x + 5.5 + i * 7, 27 + j * 15, .3) for i in range(4) if (i + j + x) % 7]
    floor(c, 92, 'bone', 24, 8, .55); [c.ell(x, 91, 2, r='paper').rect(x - 2, 84, 4, 8, 'paper').ell(x, 81, 1.6, 2.6, 'fire', lo=.4).glow(x, 81, 24, 'ffb040', .5) for x in (4, 88, 176)]; c.lights += [(4, 81, 18), (88, 81, 18), (176, 81, 18)]; c.poly([(76, 98), (104, 98), (108, 104), (72, 104)], 'stone', 2, hi=.7)
@scn
def vault(c):
    c.rect(-1, -1, 183, 96, 'echo', 2, hi=.3, tex=bricks(9, 5)); [c.paint(c.mell(90, 40, q, q * .9) & ~c.mell(90, 40, q - 2, q * .9 - 2), 'echo', 1, hi=h, sep=False) for q, h in ((88, .45), (70, .55), (54, .65))]
    c.poly(curve([(84, -4), (96, -4), (112, 16), (116, 44), (128, 58), (52, 58), (64, 44), (68, 16), (84, -4)]), 'gold', 16, hi=.7, tex=noise(5, 1.6, .2)).rect(53, 52, 74, 4, 'gold', 2).ell(90, 60, 7, 6, 'iron').line([(76, 10), (72, 30), (80, 48)], 1.6, 'null'); c.glow(90, 60, 50, 'c6aae8', .4); c.lights.append((90, 58, 34))
    [c.line([(x, -2), (x + 1, 40), (x, 74 + (x % 9))], 1.2, 'paper', hi=.6) for x in (16, 28, 40, 142, 154, 166)]; [c.rect(x, 24, 10, 70, 'stone', 4, hi=.55, tex=bricks(6, 5)) for x in (-3, 173)]; floor(c, 92, 'echo', 24, 6, .5)
@scn
def kiln(c):
    c.rect(-1, -1, 183, 96, 'ember', 2, hi=.3, tex=bricks(8, 5)); arch(c, 54, 30, 72, 66, 'iron', 'null', .55); c.poly(curve([(62, 94), (64, 62), (74, 70), (80, 44), (90, 62), (99, 40), (106, 66), (116, 58), (118, 94)]), 'ember', 9, lo=.2, sep=False).poly(curve([(68, 94), (74, 76), (82, 82), (90, 60), (98, 82), (108, 74), (112, 94)]), 'fire', 7, lo=.2, sep=False); c.glow(90, 74, 90, 'ff7a30', .65); c.lights.append((90, 72, 60))
    [c.line([(x, 34), (x, 94)], 3, 'iron', hi=.6) for x in (66, 78, 90, 102, 114)]; [c.line([(x, -2), (x, 40), (x2, 56)], 6, 'iron', hi=.6) for x, x2 in ((16, 50), (164, 130))]; floor(c, 94, 'iron', 24, 5, .55); c.glow(90, 98, 60, 'ff7a30', .55); [c.poly([(x, 104), (x + 5, 94), (x + 14, 92), (x + 22, 104)], 'ink', 3, tex=noise(x, .8, .5)) for x in (2, 154)]
@scn
def registry(c):
    c.rect(-1, -1, 183, 96, 'wood', 2, hi=.3)
    for i, x in enumerate(range(-6, 180, 27)):
        if i == 4: c.rect(x, 8, 25, 86, 'wood', 2, hi=.35, tex=vgrain(3, .3)); continue
        c.rect(x, 6, 25, 88, 'wood', 2, hi=.65); [(c.rect(x + 2 + q * 10.6, 9 + j * 9.4, 10, 8.4, 'wood', 1.6, hi=.8, tex=grain(i * j, .2)), c.rect(x + 5 + q * 10.6, 11 + j * 9.4, 4, 2.4, 'paper', .6), c.ell(x + 7 + q * 10.6, 15.6 + j * 9.4, .9, r='gold')) for q in range(2) for j in range(9)]
    floor(c, 92, 'ink', 24, 4, .8); [c.poly([(x, y), (x + 8, y - 1), (x + 9, y + 4), (x + 1, y + 5)], 'paper', 1, hi=.85) for x, y in ((20, 97), (48, 108), (120, 100), (150, 111), (84, 114), (100, 97))]; c.line([(44, -2), (44, 14)], 1, 'iron').poly([(36, 22), (40, 14), (48, 14), (52, 22)], 'verdant', 3).glow(44, 26, 44, 'ffd070', .5); c.lights.append((44, 26, 34))
@scn
def door(c):
    for i in range(7): k = 1 - i * .12; w, h = 184 * k, 124 * k; c.rect(90 - w / 2, 50 - h * .45, w, h, 'null' if i % 2 else 'hollow', 4, hi=.55 - i * .05 if i % 2 else .3)
    c.poly([(66, 76), (114, 76), (190, 121), (-10, 121)], 'red', 4, hi=.45, tex=lambda X, Y: np.where((np.abs(X - 90) < 6 + (Y - 76) * 1.4) & (np.abs(X - 90) > 3 + (Y - 76) * 1.25), .25, 0)); c.rect(72, 24, 36, 53, 'gold', 2, hi=.7).rect(75, 27, 30, 50, 'null', 3, hi=.5, tex=vgrain(3, .4)); [c.rect(78 + x * 13, 31 + y * 21, 11, 17, 'null', 2, lo=.2, hi=.7) for x in (0, 1) for y in (0, 1)]; c.ell(101, 54, 2.4, r='gold').glow(101, 54, 16, 'ffd070', .8).glow(90, 76, 46, 'ea7f98', .5); c.line([(75, 77), (105, 77)], 1.4, 'hollow', lo=.8); c.lights += [(90, 74, 34), (101, 54, 10)]
    for s in (-1, 1): [(c.poly([(90 + s * x, y), (90 + s * (x + w), y - w * .3), (90 + s * (x + w), y + h + w * .3), (90 + s * x, y + h)], 'gold', 1.4, hi=.7), c.poly([(90 + s * (x + w * .2), y + 2), (90 + s * (x + w * .8), y - w * .16 + 2), (90 + s * (x + w * .8), y + h + w * .16 - 2), (90 + s * (x + w * .2), y + h - 2)], 'cloth', 2, hi=.6), c.ell(90 + s * (x + w / 2), y + h * .4, w * .17, h * .15, 'flesh', hi=.8)) for x, y, w, h in ((30, 36, 9, 18), (46, 32, 13, 26), (68, 26, 18, 38))]
def scene(i): c = P(180, 120); SCN[i](c); vign(c, .62); return c
