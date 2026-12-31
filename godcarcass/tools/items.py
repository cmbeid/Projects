"""Loot, gear and interface icons. One bag cell is 36 pixels."""
from sculpt import *
from hero import weapon

C = 36
TAU = np.pi * 2


def arc(cx, cy, r, a0, a1, n, z=0, ry=None):
    ry = r if ry is None else ry
    return [(cx + np.cos(t) * r, cy + np.sin(t) * ry, z) for t in np.linspace(a0, a1, n)]


def gem(s, x, y, z, r, mat, sides=6, squash=1.):
    s.poly([(x + np.cos(i / sides * TAU + .3) * r, y + np.sin(i / sides * TAU + .3) * r * squash) for i in range(sides)], z, r * .7, mat, bevel=r * .55)


# ---- treasures: fn(s) sculpts around the centre of the item's bounding box
def dice(s):
    s.box((-3, -4, 0), (8, 8, 8), 'bone', rot=.25, yaw=.6, rnd=2)
    s.box((8, 7, -4), (5.4, 5.4, 5.4), 'oldbone', rot=-.4, yaw=.5, rnd=1.6)
    for x, y, z in ((-7, -1, 9), (-3, -6, 11), (1, -9, 9)):
        s.ball((x, y, z), 1.6, 'gore')
    s.ball((8, 7, 3), 1.4, 'gore')


def gilded_rib(s):
    p = arc(26, 42, 44, np.pi * 1.0, np.pi * 1.45, 9, ry=78)
    s.chain(p, [4, 5, 6, 6.6, 7, 7, 6.6, 6, 5], 'bone', 1)
    for i in (2, 4, 6):
        s.ball(p[i], (8.4, 5, 8.4), 'gold')
    s.ball((p[4][0], p[4][1], 8), 3.2, 'ruby')
    s.ball(p[0], 6, 'gold')


def candle(s):
    s.limb((0, -20, 0), (0, 10, 0), 8, 7.4, 'paper')
    for x, y in ((-6, 2), (5, -4), (2, 6)):
        s.limb((x, y + 6, 5), (x, y - 7, 5), 2, 2.8, 'paper', 1.5)
    s.ball((0, -25, 0), (13, 4, 11), 'brass')
    s.ring((0, -21, 0), 9, 1.6, 'gold', tilt=1.2)
    s.limb((0, 10, 0), (0, 16, 0), .9, .9, 'ink')
    s.ball((0, 21, 0), (4.4, 8, 4.4), 'soul')


def chalice(s):
    s.ball((0, 16, 0), (21, 19, 19), 'gold')
    s.box((0, 28, 0), (30, 9, 30), None, op='-')
    s.ball((0, 19, 0), (17, 5, 16), 'gore')
    s.ring((0, 19, 0), 19, 2.2, 'gold', tilt=1.25)
    s.limb((0, 0, 0), (0, -18, 0), 4, 4, 'gold', 4)
    s.ball((0, -9, 0), (7, 4, 7), 'brass')
    s.ball((0, -25, 0), (16, 6, 14), 'gold', 3)
    for x in (-11, 0, 11):
        s.ball((x, 8, 17 - abs(x) * .4), 3.4, 'ruby')


def vertebra_crown(s):
    for i in range(7):
        a = np.pi + i / 6 * np.pi
        x, z = np.cos(a) * 27, -np.sin(a) * 14
        s.ball((x, -6, z), (6, 6, 5), 'bone', 1)
        s.limb((x, -2, z), (x * 1.08, 9 + (i % 2 == 1) * 4, z), 2.6, .7, 'bone', 1)
    s.ring((0, -9, 0), 27, 2.2, 'gold', tilt=1.1)
    s.ball((0, -6, 19), 3.6, 'ruby')


def skull(s, m='gold'):
    s.ball((0, 6, 0), (23, 21, 20), m)
    s.ball((0, -11, 6), (14, 11, 13), m, 5)
    for x in (-9, 9):
        s.ball((x, 1, 19), (6.6, 6.2, 9), 'ink', op='-')
        s.ball((x, 1, 9), 6, 'ink')
        gem(s, x, 1, 14, 3.6, 'ruby')
    s.poly([(0, -4), (-3, -10), (3, -10)], 18, 6, 'ink', op='-', bevel=0)
    for i in range(6):
        s.limb((-8 + i * 3.2, -15, 17), (-8 + i * 3.2, -21, 15.5), 1.7, 1.2, 'bone')
    s.limb((-12, 20, 14), (12, 20, 14), 2, 2, 'bone')


def bottled(s, liquid='soul', cap='wood'):
    s.ball((0, -9, 0), (13, 16, 12), 'glass')
    s.limb((0, 4, 0), (0, 16, 0), 5, 4.6, 'glass', 4)
    s.ball((0, -11, 6), (9.6, 10.5, 8), liquid)
    s.ring((0, 15, 0), 5, 1.6, 'brass', tilt=1.3)
    s.limb((0, 18, 0), (0, 24, 0), 4, 4.6, cap)
    s.limb((-8, -4, 11), (-8.6, -12, 10.6), 1.2, 1, 'white')


def pearl(s):
    s.ball((0, -2, 0), 12, 'pearl')
    s.ball((-4, 3, 10), 2.4, 'white')
    for a in range(3):
        s.chain(arc(0, -4, 14, 3.6 + a * .1, 5.9, 6, z=3 - a * 2), [1, 2, 2.4, 2.4, 2, 1], 'brass', .5)


def pipes(s):
    for i in range(6):
        h = [22, 30, 27, 23, 17, 12][i]
        x = -40 + i * 16
        s.limb((x, -24, 0), (x, h - 4, 0), 6.4, 6.4, 'steel')
        s.ball((x, h + 1, 3), (4.8, 2.4, 5), 'ink')
        s.poly([(x - 3.6, -12), (x + 3.6, -12), (x, -5)], 6, 2, 'ink')
    s.limb((-46, -18, 7), (46, -18, 7), 3.4, 3.4, 'gold')
    s.limb((-46, 2, 7), (46, 0, 7), 2.2, 2.2, 'gold')


def wing(s):
    s.poly([(-26, -26), (-22, 10), (-8, 28), (26, 28), (20, 10), (26, 4), (14, -6), (16, -14), (2, -16), (-4, -26)], 0, 3, 'lung', bevel=2)
    for e in ((26, 27), (24, 4), (14, -14), (-5, -25)):
        s.limb((-22, 8, 4), (*e, 3), 3, 1, 'paleflesh', 1)
    s.limb((-26, -26, 3), (-22, 8, 4), 3, 3.6, 'paleflesh', 1)
    s.ball((3, 12, 4), (7, 7, 2), 'bone')
    s.ball((3, 12, 6), (4, 4, 2), 'ink')
    s.ball((3, 12, 7.6), 1.8, 'soul')


def bell(s):
    s.limb((0, 14, 0), (0, -12, 0), 11, 20, 'gold', 2)
    s.ring((0, -16, 0), 22, 4, 'gold', tilt=1.2)
    s.ball((0, -25, 0), (6, 6, 6), 'darksteel')
    s.ring((0, 27, 0), 4.6, 2, 'brass')
    s.limb((-14, 2, 12), (14, 2, 12), 1.6, 1.6, 'brass')
    s.ball((0, -6, 19), (4, 5, 2), 'ink')


def alveoli(s):
    r = np.random.RandomState(3)
    s.limb((-28, 8, -4), (24, -4, -4), 4, 3, 'paleflesh')
    for i in range(12):
        s.ball((-24 + i * 4.4, -4 + (i % 3 - 1) * 8 + r.rand() * 3, r.rand() * 8), 6 + r.rand() * 2.4, 'lung', 1)


def ring_(s):
    s.ring((0, -4, 0), 10, 3, 'gold', tilt=.5)
    gem(s, 0, 9, 3, 6.4, 'emerald')
    s.ball((-6, 5, 2), 2, 'gold')
    s.ball((6, 5, 2), 2, 'gold')


def bezoar(s):
    s.ball((0, 0, 0), (27, 25, 22), 'marrow')
    s.ball((2, 0, 14), (15, 13, 12), 'ichor')
    s.chain([(-6, -4, 26), (2, 5, 27), (10, 1, 24)], [1.6, 2, 1], 'ink')
    for i in range(4):
        s.limb((2, 3, 26), (-4 + i * 4, 9 - (i % 2) * 14, 25), 1, .5, 'ink')
    s.ball((-13, 14, 14), (5, 3, 3), 'white', rot=.7)


def key(s):
    s.ring((0, 19, 0), 8.6, 3, 'gold')
    s.ball((0, 19, 0), 3.4, 'acid')
    s.limb((0, 10, 0), (0, -28, 0), 3, 2.6, 'gold')
    s.box((6, -25, 0), (5, 2.6, 2.6), 'gold')
    s.box((5, -17, 0), (4, 2.2, 2.4), 'gold')
    s.ring((0, 8, 0), 3, 1.6, 'brass', tilt=1.2)


def coil(s):
    p = [(-46, -18), (-30, -24), (-12, -20), (-4, -8), (-14, 0), (-8, 12), (10, 8), (12, 20), (30, 24), (46, 16)]
    s.chain([(x, y, 4 * np.sin(i)) for i, (x, y) in enumerate(p)], [6, 8.4, 9, 8.4, 8.4, 8.6, 9, 8.6, 8.2, 5], 'flesh', 1.2)
    for x, y in p[1::2]:
        s.ball((x, y + 2, 9), 2.4, 'paleflesh', .6)


def mitre(s):
    s.poly([(-20, -24), (20, -24), (25, 2), (0, 32), (-25, 2)], 0, 10, 'redcloth', bevel=6)
    s.limb((-19, -20, 9), (19, -20, 9), 4, 4, 'gold')
    s.limb((0, -16, 11), (0, 20, 8), 2.4, 2, 'gold')
    s.limb((-13, 2, 10), (13, 2, 10), 2.4, 2.4, 'gold')
    gem(s, 0, 2, 13, 5, 'emerald')


def stone(s):
    s.ball((0, -2, 0), (13, 11, 11), 'bile')
    s.ball((5, 4, 4), (7, 6, 7), 'bile', 3)
    s.ball((-4, -4, 9), 3, 'acid', 1)
    s.ball((5, 3, 10), 2.2, 'acid', 1)


def ingot(s):
    for x, y, z in ((-14, -9, 0), (15, -9, 0), (0, 6, 4)):
        s.poly([(x - 16, y - 6), (x + 16, y - 6), (x + 11, y + 6), (x - 11, y + 6)], z, 9, 'marrow', bevel=3)
        s.box((x, y + 1, z + 9), (5, 2.4, 1), 'ichor')


def jar(s):
    s.limb((0, -20, 0), (0, 6, 0), 13, 13, 'glass')
    s.limb((0, -20, 5), (0, 0, 5), 10.4, 10.4, 'gore')
    s.ball((3, 2, 9), (7, 5, 6), 'ichor', 2)
    s.box((0, 21, 0), (12, 4, 11), 'brass', rnd=2)
    s.ring((0, 16, 0), 11, 1.8, 'wood', tilt=1.3)
    s.ball((0, 26, 0), 3, 'brass')


def splinter_(s):
    for x, y, a, l, w, z in ((0, -10, .06, 46, 9, 4), (-8, -22, .4, 28, 6, -2), (8, -24, -.36, 32, 6, 0), (3, -32, -.1, 20, 6, 8)):
        c, n = np.array([-np.sin(a), np.cos(a)]), np.array([np.cos(a), np.sin(a)])
        o = np.array([x, y - 8.])
        q = lambda i, j: tuple(o + c * i + n * j)
        s.poly([q(-14, -w * .7), q(-14, w * .7), q(l * .7, w), q(l, 0), q(l * .62, -w)], z, w * .7, 'ruby', bevel=w * .6)


def thumb(s):
    s.chain([(-4, -11, 0), (-1, 0, 0), (3, 8, 0)], [6.4, 6, 5.6], 'marrow', 1)
    s.ball((5, 11, 4), (4, 4.6, 3), 'bone')
    s.ring((-3, -6, 0), 7, 2, 'gold', tilt=1.1, rot=-.25)


def sceptre(s):
    s.limb((0, -46, 0), (0, 26, 0), 4, 5, 'bone')
    for x in (-5, 5):
        s.ball((x, -47, 0), 6, 'bone', 2)
        s.ball((x, 28, 0), 6.4, 'bone', 2)
    for y in (-30, -6, 16):
        s.ring((0, y, 0), 5.4, 2, 'gold', tilt=1.3)
    gem(s, 0, 41, 2, 9, 'ruby')
    for x in (-1, 1):
        s.chain([(x * 6, 32, 0), (x * 11, 40, 0), (x * 6, 50, 0)], [2.4, 2, .8], 'gold')


def geode(s):
    s.ball((0, 0, -4), (28, 26, 20), 'darksteel')
    s.ball((1, 0, 16), (20, 18, 14), None, op='-')
    r = np.random.RandomState(5)
    for i in range(22):
        a, q = i * 2.4, np.sqrt(i / 22) * 17
        x, y = 1 + np.cos(a) * q, np.sin(a) * q * .9
        s.limb((x * 1.1, y * 1.1, 0), (x * .7, y * .7, 9 + r.rand() * 6), 4, .8, 'amethyst')


def clot(s):
    gem(s, 0, -1, 0, 14, 'ruby', 7, .95)
    s.ball((-4, 4, 9), (3, 2, 2), 'white', rot=.6)


def harp(s):
    s.limb((-24, -44, 0), (-20, 34, 0), 5, 4, 'gold')
    s.chain(arc(2, 26, 23, np.pi * .95, .1, 8), [4, 4, 4.4, 4.6, 4.8, 4.4, 4, 4], 'gold', 1)
    s.chain([(25, 27, 0), (20, 4, 0), (4, -22, 0), (-22, -44, 0)], [4.4, 6, 7, 5], 'flesh', 2)
    for i in range(7):
        x = -14 + i * 5.4
        s.limb((x, 45 - abs(i - 2.6) * 1.8, 0), (x, -34 + i * 7.4, 2), .8, .8, 'ruby')
    s.ball((-22, 38, 2), 6, 'gold')
    s.ball((-22, 38, 7), 2.6, 'ruby')


def clock(s):
    s.ball((0, -3, 0), (26, 26, 9), 'gold')
    s.ball((0, -3, 7), (21, 21, 5), 'paper')
    for i in range(12):
        a = i / 12 * TAU
        s.limb((np.cos(a) * 15, -3 + np.sin(a) * 15, 11), (np.cos(a) * 18, -3 + np.sin(a) * 18, 10), 1, 1, 'ink')
    s.limb((0, -3, 13), (-6, 8, 13), 1.4, .8, 'gore')
    s.limb((0, -3, 13), (10, 2, 13), 1.4, .8, 'gore')
    s.ball((0, -3, 13), 2.4, 'ruby')
    s.ring((0, 28, 0), 4, 1.8, 'gold')


def tapestry(s):
    s.limb((-48, 28, 0), (48, 28, 0), 3, 3, 'wood')
    s.ball((-49, 28, 0), 4.4, 'gold')
    s.ball((49, 28, 0), 4.4, 'gold')
    s.poly([(-42, 27), (42, 27), (44, -24), (30, -20), (18, -29), (4, -22), (-12, -30), (-26, -21), (-43, -27)], 0, 2.4, 'redcloth', bevel=1.4)
    for y in (18, -14):
        s.limb((-40, y, 3), (40, y, 3), 1.2, 1.2, 'gold')
    s.ball((0, 3, 3), (12, 9, 2.4), 'pearl')
    s.ball((0, 3, 5), (6, 6, 2.4), 'gore')
    s.ball((0, 3, 7), 2.6, 'ink')
    for i in range(6):
        for q in (-1, 1):
            s.chain([(q * 12, 3, 3), (q * 22, 3 + (i - 2.5) * 4, 3), (q * 36, 3 + (i - 2.5) * 3.4, 3)], [1.4, 1.2, .7], 'gore')


def flower(s):
    for i in range(5):
        a = np.pi * (i / 4) if i else 0
        x, y = np.cos(a) * 28, 8 + np.sin(a) * 13
        s.ball((x, y, 0), (18, 13, 8), 'flesh', 2, rot=a)
        s.ball((x * 1.05, y + 1, 5), (11, 7, 5), 'paleflesh', 2, rot=a)
    s.ball((0, 8, 8), (12, 10, 9), 'gore', 2)
    s.ball((0, 8, 16), 5, 'ichor')
    s.chain([(0, 0, 0), (3, -14, 0), (0, -32, 0)], [5, 4, 3.4], 'gore', 2)


def nail(s):
    s.limb((0, 34, 0), (0, -48, 0), 6, 1, 'gold')
    s.ball((0, 40, 0), (14, 7, 13), 'gold')
    s.ring((0, 24, 0), 5.6, 2, 'brass', tilt=1.2)
    s.chain([(4, -20, 4), (3, -34, 4), (5, -44, 3)], [2.4, 3, 1.6], 'gore', 1)


def thought(s):
    s.ball((0, 0, 0), (12, 11, 11), 'mind')
    for i in range(7):
        a = i * 2.4
        s.chain([(np.cos(a) * 8 - 2, np.sin(a) * 7, 8), (np.cos(a) * 6, np.sin(a) * 5 + 2, 10), (np.cos(a) * 7 + 2, np.sin(a) * 7, 8)], [2.4, 2.6, 2.4], 'pink', .3)
    s.ball((0, 0, 11), 3, 'white')


def eyelid(s):
    s.ball((0, 0, 0), (32, 15, 12), 'gold')
    s.chain([(-28, 0, 8), (-14, -7, 13), (0, -9, 14), (14, -7, 13), (28, 0, 8)], 1.4, 'ink')
    for i in range(7):
        x = -24 + i * 8
        s.limb((x, -8 + abs(x) * .2, 11), (x * 1.12, -15 + abs(x) * .25, 12), 1.4, .6, 'brass')
    s.chain([(-24, 6, 8), (0, 11, 9), (24, 6, 8)], [1, 1.6, 1], 'brass')


def prism(s):
    s.poly([(-26, -22), (26, -22), (0, 27)], 0, 10, 'glass', bevel=8)
    s.limb((-34, -2, 12), (-8, 0, 14), 1.4, 1.4, 'white')
    for i, m in enumerate(('ruby', 'ichor', 'acid', 'soul', 'amethyst')):
        s.limb((6, 1, 14), (33, 8 - i * 6, 13), 1, 2, m)


def molar(s):
    s.ball((0, 9, 0), (24, 17, 18), 'bone')
    for x in (-11, 11):
        s.ball((x, 21, 4), (11, 8, 11), 'bone', 4)
        s.chain([(x, 0, 0), (x * 1.3, -16, 0), (x * .9, -30, 0)], [9.4, 7, 2.4], 'bone', 5)
    s.limb((-20, 4, 13), (20, 4, 13), 2.4, 2.4, 'gold')
    s.ball((5, 12, 17), (5, 4, 3), 'gold', 1)


def cage(s):
    s.ball((0, -6, 0), 13, 'pink')
    s.ball((0, -6, 8), 6, 'white')
    for i in range(7):
        a = np.pi * i / 6
        x, z = np.cos(a) * 27, np.sin(a) * 18
        s.chain([(0, 40, 0), (x * .75, 32, z * .75), (x, 16, z), (x, -36, z)], [1.6, 1.7, 1.8, 1.8], 'gold', .4)
    s.ring((0, -38, 0), 27, 3.6, 'gold', tilt=1.15)
    s.ring((0, 14, 0), 27, 1.8, 'gold', tilt=1.15)
    s.ring((0, 46, 0), 4.4, 1.9, 'brass')


def tongue(s):
    s.chain([(-44, 2, 0), (-20, 5, 0), (8, 1, 0), (32, 5, 0), (46, 9, 0)], [10, 12, 11.4, 9, 5], 'pink', 3)
    s.chain([(-40, 5, 9), (-10, 6, 12), (20, 4, 10), (40, 8, 6)], 1, 'gore')
    for i in range(6):
        s.limb((-32 + i * 12, -3, 11.4 - i * .7), (-29 + i * 12, -8, 10 - i * .7), .9, .9, 'ichor')
        s.limb((-29 + i * 12, -3, 11.4 - i * .7), (-32 + i * 12, -7, 10 - i * .7), .9, .9, 'ichor')
    s.ball((-46, 1, 0), (6, 11, 9), 'gore', 2)


TREASURE = [  # name, w, h, sculptor
    ('dice', 1, 1, dice), ('gilded_rib', 2, 3, gilded_rib), ('candle', 1, 2, candle), ('chalice', 2, 2, chalice), ('vertebra_crown', 2, 1, vertebra_crown), ('skull', 2, 2, skull),
    ('bottled', 1, 2, bottled), ('pearl', 1, 1, pearl), ('pipes', 3, 2, pipes), ('wing', 2, 2, wing), ('bell', 2, 2, bell), ('alveoli', 2, 1, alveoli),
    ('ring', 1, 1, ring_), ('bezoar', 2, 2, bezoar), ('key', 1, 2, key), ('coil', 3, 2, coil), ('mitre', 2, 2, mitre), ('stone', 1, 1, stone),
    ('ingot', 2, 1, ingot), ('jar', 1, 2, jar), ('splinter', 1, 3, splinter_), ('thumb', 1, 1, thumb), ('sceptre', 1, 3, sceptre), ('geode', 2, 2, geode),
    ('clot', 1, 1, clot), ('harp', 2, 3, harp), ('clock', 2, 2, clock), ('tapestry', 3, 2, tapestry), ('flower', 3, 2, flower), ('nail', 1, 3, nail),
    ('thought', 1, 1, thought), ('eyelid', 2, 1, eyelid), ('prism', 2, 2, prism), ('molar', 2, 2, molar), ('cage', 2, 3, cage), ('tongue', 3, 1, tongue),
]

# ---- gear, three looks each: scavenged, anointed, divine
LOOK = [dict(m='bone', t='leather', g='ember', c='cloth'), dict(m='steel', t='gold', g='ichor', c='redcloth'), dict(m='gold', t='amethyst', g='pink', c='violet')]


def g_weapon(kind):
    def f(s, L):
        o = {'blade': ((-4, -38), 1.45), 'maul': ((-12, -30), 1.2), 'pike': ((-3, -34), 1.53), 'sickle': ((-15, -20), .95)}[kind]
        t = Sculpt()
        weapon(t, kind, (0, 0), o[1], 0)
        k = {'blade': 2.15, 'maul': 2., 'pike': 1.65, 'sickle': 1.7}[kind]
        mp = {'bone': L['m'], 'steel': L['m'], 'gold': L['t'] if L['m'] == 'gold' else 'gold', 'darksteel': L['t'], 'wood': 'wood', 'leather': 'leather', 'redcloth': L['c']}
        for p in t.p:       # scale the hand-held model up to icon size
            fn = p.fn
            s._add(lambda P, fn=fn: fn((P - v(*o[0], 0)) / k) * k, mp.get(p.mat, p.mat), p.k * k, p.op, (*o[0], 0), 80)
            s.p[-1].c = p.c * k + v(*o[0], 0)
        gem(s, *(np.array(o[0]) + (0, 1)), 6, 4, {'bone': 'ruby', 'steel': 'emerald', 'gold': 'amethyst'}[L['m']])
    return f


def g_lantern(s, L):
    s.ring((0, 25, 0), 6, 2, L['m'])
    s.limb((0, 13, 0), (0, 18, 0), 10, 5, L['m'])
    s.ball((0, -5, 0), (11, 14, 10), L['g'])
    for a in (-1, -.35, .35, 1):
        s.chain([(a * 11, 12, 6), (a * 14, -4, 8 - abs(a) * 5), (a * 11, -21, 6)], 1.6, L['m'])
    s.box((0, -24, 0), (13, 4, 11), L['m'], rnd=2)
    s.box((0, 12, 0), (12, 2.4, 10), L['t'], rnd=1)


def g_hood(s, L):
    s.ball((0, 2, 0), (25, 26, 20), L['c'])
    s.limb((4, 20, 0), (18, 29, -4), 12, 3, L['c'], 6)
    s.ball((-3, -5, 16), (16, 18, 14), 'ink', op='-')
    s.ball((-3, -5, 4), (16, 18, 8), 'ink')
    s.ball((-4, -6, 10), (12, 15, 9), L['m'])
    for x in (-9, 1):
        s.ball((x, -2, 19), (3.6, 3, 4), 'ink', op='-')
        s.ball((x, -2, 15.4), (3, 2.4, 2), L['g'])
    s.limb((-20, -21, 6), (18, -21, 6), 6, 6, L['c'], 3)
    s.ball((-2, -21, 13), 4, L['t'])


def g_coat(s, L):
    s.poly([(-14, 44), (14, 44), (22, 14), (28, -44), (12, -38), (0, -47), (-13, -38), (-28, -44), (-22, 14)], 0, 9, L['c'], bevel=6)
    for x in (-1, 1):
        s.limb((x * 15, 36, 0), (x * 29, 4, 2), 9, 7, L['c'], 2)
        s.ball((x * 18, 38, 3), (12, 9, 11), L['m'])
        s.ball((x * 30, 0, 3), (6, 7, 6), 'leather')
        s.limb((x * 10, 32, 11), (x * 22, 33, 11), 1.5, 1.5, L['t'])
    s.ball((0, 22, 5), (16, 18, 9), 'leather')
    for i in range(4):
        for x in (-1, 1):
            s.limb((0, 32 - i * 7, 15), (x * (12 - i), 34 - i * 7, 12), 2.4, 1.8, L['m'])
    s.limb((-19, -1, 9), (19, -1, 9), 3.6, 3.6, 'leather')
    s.box((0, -1, 13), (5, 4.6, 2), L['t'] if L['t'] != 'leather' else 'brass', rnd=1)
    s.ring((0, 45, 2), 9, 3.4, L['c'], tilt=1)


def g_gloves(s, L):
    for x in (-17, 17):
        q = np.sign(x)
        s.limb((x, -14, 0), (x, -2, 0), 9.4, 8, 'leather')
        s.ball((x, 3, 2), (9.4, 8.4, 7), 'leather', 2)
        for i in range(4):
            s.limb((x - 7 + i * 4.6, 6, 3), (x - 8 + i * 5.2, 14 - abs(i - 1.5) * 1.6, 5), 2.5, 2, 'leather', .5)
        s.limb((x + q * 8, 0, 3), (x + q * 13, 5, 6), 2.7, 2.2, 'leather', 1)
        s.ball((x, 3, 8), (7.4, 5, 3), L['m'], 1)
        s.ring((x, -11, 0), 9, 2.2, L['t'] if L['t'] != 'leather' else 'brass', tilt=1.3)


def g_charm(s, L):
    s.chain(arc(0, 9, 10, .1, np.pi - .1, 9, ry=8), 1.1, 'brass')
    s.ball((0, -3, 0), (11, 11, 5), L['m'])
    gem(s, 0, -3, 5, 7, {'bone': 'ruby', 'steel': 'emerald', 'gold': 'amethyst'}[L['m']], 6)
    for i in range(3):
        a = -np.pi / 2 + (i - 1) * .75
        s.limb((np.cos(a) * 11, -3 + np.sin(a) * 11, 0), (np.cos(a) * 15, -3 + np.sin(a) * 15, 0), 1.8, .6, L['m'])


GEAR = [('blade', 1, 3, g_weapon('blade')), ('maul', 2, 3, g_weapon('maul')), ('pike', 1, 3, g_weapon('pike')), ('sickle', 2, 2, g_weapon('sickle')),
        ('lantern', 1, 2, g_lantern), ('hood', 2, 2, g_hood), ('coat', 2, 3, g_coat), ('gloves', 2, 1, g_gloves), ('charm', 1, 1, g_charm)]


def poultice(s):
    s.ball((0, -3, 0), (12, 11, 10), 'paper')
    s.limb((-3, 8, 0), (3, 13, 0), 3, 4, 'paper', 2)
    s.ring((0, 7, 0), 4, 1.6, 'redcloth', tilt=1.2)
    s.limb((-5, -4, 10), (5, -4, 10), 2, 2, 'gore')
    s.limb((0, -9, 10), (0, 1, 10), 2, 2, 'gore')


def incense(s):
    s.ball((0, -6, 0), (12, 9, 10), 'brass')
    s.ball((0, -1, 0), (9, 4, 8), 'ember')
    for i in (-1, 0, 1):
        s.limb((i * 8, -12, 3), (i * 10, -16, 3), 2, 1.4, 'brass')
    s.chain([(0, 2, 0), (4, 7, 0), (-3, 11, 0), (1, 16, 0)], [2, 2.4, 2, .8], 'soul', 1)


def smoke(s):
    s.ball((0, -4, 0), 11, 'darksteel')
    s.limb((0, 5, 0), (0, 9, 0), 4, 4, 'brass')
    s.chain([(0, 9, 0), (4, 13, 0), (8, 13, 0)], 1, 'wood')
    s.ball((9, 13, 1), 2.4, 'ember')
    s.ball((-1, -4, 9), (4.4, 5, 3), 'bone')
    for x in (-3, 1):
        s.ball((x, -3, 12), 1.2, 'ink')


USE = [('poultice', 1, 1, poultice), ('incense', 1, 1, incense), ('smoke', 1, 1, smoke)]


# ---- small icons, 30 pixels square
def ic(name):
    def deco(f):
        ICONS.append((name, f))
        return f
    return deco


ICONS = []


@ic('gold')
def _(s):
    for i, (x, y) in enumerate(((-3, -8), (3, -4), (-2, 0), (2, 4))):
        s.ball((x, y, i * 2), (10, 5, 8), 'gold')
        s.ring((x, y + 1, i * 2 + 1), 6, .8, 'brass', tilt=1.1)


@ic('marrow')
def _(s):
    s.limb((-6, -6, 0), (6, 6, 0), 5, 5, 'bone')
    for x, y in ((-10, -6), (-6, -10), (10, 6), (6, 10)):
        s.ball((x, y, 0), 4, 'bone', 2)
    s.limb((-4, -3, 4), (3, 4, 4), 2, 2, 'ember')


@ic('ichor')
def _(s):
    s.ball((0, -4, 0), (9, 9, 8), 'ichor')
    s.limb((0, 0, 0), (0, 12, 0), 6, .6, 'ichor', 3)


@ic('wake')
def _(s):
    s.ball((0, 0, 0), (14, 9, 6), 'redcloth')
    s.ball((0, 0, 3), (11, 6.4, 5), 'pearl')
    s.ball((0, 0, 7), (5, 5.4, 3), 'ember')
    s.ball((0, 0, 9), (1.6, 4.6, 2.4), 'ink')


@ic('heart')
def _(s):
    s.ball((-5, 3, 0), 7, 'ruby')
    s.ball((5, 3, 0), 7, 'ruby', 2)
    s.limb((0, 0, 0), (0, -10, 0), 8, 1.4, 'ruby', 4)


@ic('sword')
def _(s):
    weapon(s, 'blade', (-8, -8), .78, 0)


@ic('shield')
def _(s):
    s.poly([(-11, 11), (0, 13), (11, 11), (10, -3), (0, -13), (-10, -3)], 0, 4, 'steel', bevel=3)
    s.limb((0, 9, 5), (0, -8, 5), 1.4, 1.4, 'gold')
    s.limb((-7, 3, 5), (7, 3, 5), 1.4, 1.4, 'gold')


@ic('speed')
def _(s):
    s.poly([(2, 14), (-9, -2), (-1, -2), (-3, -14), (9, 3), (1, 3)], 0, 3, 'ichor', bevel=2)


@ic('crit')
def _(s):
    s.poly([p for i in range(8) for p in [(np.cos(i / 8 * TAU) * 14, np.sin(i / 8 * TAU) * 14), (np.cos((i + .5) / 8 * TAU) * 6, np.sin((i + .5) / 8 * TAU) * 6)]], 0, 3, 'ember', bevel=2)
    s.ball((0, 0, 4), 4, 'white')


@ic('luck')
def _(s):
    for i in range(4):
        a = i * TAU / 4 + TAU / 8
        s.ball((np.cos(a) * 6.4, np.sin(a) * 6.4 + 1, 0), 5.8, 'emerald', 1)
    s.limb((0, -2, -2), (4, -13, -2), 1.4, 1, 'emerald')


@ic('bag')
def _(s):
    s.ball((0, -4, 0), (12, 10, 9), 'leather')
    s.limb((-4, 6, 0), (4, 6, 0), 4, 4, 'leather', 3)
    s.limb((-6, 3, 6), (6, 3, 6), 1.4, 1.4, 'gold')
    s.ball((0, -4, 8), 3, 'gold')


@ic('lock')
def _(s):
    s.ring((0, 4, 0), 6, 2, 'steel')
    s.box((0, -5, 0), (9, 7, 5), 'gold', rnd=1.6)
    s.ball((0, -4, 5), 2, 'ink')
    s.limb((0, -4, 5), (0, -8, 5), 1, 1, 'ink')


@ic('gear')
def _(s):
    for i in range(8):
        a = i / 8 * TAU
        s.limb((np.cos(a) * 7, np.sin(a) * 7, 0), (np.cos(a) * 12, np.sin(a) * 12, 0), 2.6, 2.2, 'steel')
    s.ring((0, 0, 0), 7, 3.2, 'steel')


@ic('lantern')
def _(s):
    s.ring((0, 11, 0), 3.4, 1.2, 'brass')
    s.box((0, -3, 0), (7, 8, 6), 'ichor', rnd=2)
    for x in (-7, 0, 7):
        s.limb((x, -10, 5), (x, 5, 5), 1.1, 1.1, 'brass')
    s.box((0, 6, 0), (9, 2, 8), 'brass')
    s.box((0, -11, 0), (9, 2, 8), 'brass')


@ic('fight')
def _(s):
    weapon(s, 'blade', (-9, -10), .85, 3)
    t = Sculpt()
    weapon(t, 'blade', (-9, -10), .85, -3)
    for p in t.p:
        fn = p.fn
        s._add(lambda P, fn=fn: fn(P * v(-1, 1, 1)), p.mat, 0, '+', (0, 0, 0), 60)


@ic('elite')
def _(s):
    s.ball((0, 2, 0), (11, 10, 9), 'bone')
    s.ball((0, -7, 2), (6, 5, 6), 'bone', 2)
    for x in (-4.4, 4.4):
        s.ball((x, 0, 9), (3.4, 3, 5), 'ink', op='-')
        s.ball((x, 0, 4), (2.6, 2.4, 2), 'ember')
        s.chain([(x * 1.8, 7, 0), (x * 3, 11, 0), (x * 2.4, 16, 0)], [2.6, 2, .5], 'gold')
    for i in range(3):
        s.limb((-3 + i * 3, -9, 7), (-3 + i * 3, -12, 6), 1, .8, 'pearl')


@ic('cache')
def _(s):
    s.box((0, -5, 0), (13, 7, 8), 'wood', rnd=1)
    s.limb((-12, 3, 0), (12, 3, 0), 6, 6, 'wood')
    for x in (-10, 10):
        s.box((x, -3, 1), (2, 9, 9), 'gold', rnd=1)
    s.limb((-13, 1, 8), (13, 1, 8), 1.4, 1.4, 'gold')
    s.box((0, -1, 9), (3, 3.4, 2), 'gold', rnd=1)
    s.ball((0, -1, 11), 1.2, 'ink')


@ic('shrine')
def _(s):
    s.box((0, -12, 0), (12, 2.4, 8), 'oldbone', rnd=1)
    s.box((0, -7, 0), (8, 4, 6), 'oldbone', rnd=1)
    s.ball((0, 5, 0), (6, 8, 6), 'soul')
    s.chain(arc(0, 3, 12, -.3, np.pi + .3, 9), 1.4, 'gold')


@ic('rest')
def _(s):
    s.ball((0, -5, 0), (13, 8, 9), 'gore')
    s.ball((0, -3, 4), (10, 5, 7), 'ink', op='-')
    s.ball((0, -5, 1), (10, 5, 6), 'ichor')
    s.ball((0, 6, 0), (3, 4, 3), 'ichor')
    s.limb((0, 8, 0), (0, 14, 0), 2, .5, 'ichor', 1)


@ic('boss')
def _(s):
    s.ball((0, 3, 0), (13, 11, 10), 'gold')
    s.ball((0, -7, 3), (8, 6, 8), 'gold', 2)
    for x in (-5, 5):
        s.ball((x, 1, 10), (4, 3.6, 6), 'ink', op='-')
        s.ball((x, 1, 4), (3, 3, 2), 'ruby')
    for i in range(5):
        x = -10 + i * 5
        s.limb((x, 9, 0), (x * 1.2, 15 - abs(i - 2) * 1, 0), 2, .5, 'ruby')
    for i in range(4):
        s.limb((-5 + i * 3.4, -9, 9), (-5 + i * 3.4, -13, 8), 1.2, .8, 'bone')


@ic('merchant')
def _(s):
    s.ball((0, 1, 0), (10, 11, 8), 'violet')
    s.ball((0, -1, 7), (6.6, 7, 6), 'ink', op='-')
    s.ball((0, -1, 1), (7, 7, 5), 'ink')
    for x in (-2.6, 2.6):
        s.ball((x, 0, 6), 1.4, 'soul')
    s.ball((8, -9, 5), (5, 5, 3), 'gold')


@ic('leave')
def _(s):
    for x in (-6, 6):
        s.limb((x, -14, 0), (x, 14, 0), 1.7, 1.7, 'wood')
    for i in range(5):
        s.limb((-6, -10 + i * 5, 2), (6, -10 + i * 5, 2), 1.4, 1.4, 'paper')


@ic('descend')
def _(s):
    s.poly([(-5, 14), (5, 14), (5, 0), (12, 0), (0, -14), (-12, 0), (-5, 0)], 0, 4, 'redcloth', bevel=3)
    s.ball((0, 3, 5), 3, 'gold')


@ic('looter')
def _(s):
    s.ball((0, 0, 0), (12, 13, 9), 'cloth')
    s.ball((0, -2, 7), (8, 9, 7), 'ink', op='-')
    s.ball((0, -2, 0), (8, 9, 6), 'ink')
    s.ball((0, -3, 3), (6, 7, 5), 'bone')
    for x in (-2.6, 2.8):
        s.ball((x, -1, 8), (1.8, 1.6, 2), 'ink')
        s.dot(x - .5, -1, 'ffd24a')


@ic('camp')
def _(s):
    s.poly([(-14, -11), (0, 13), (14, -11)], 0, 6, 'redcloth', bevel=4)
    s.poly([(-5, -11), (0, 3), (5, -11)], 7, 3, 'ink')
    s.limb((0, 10, 0), (0, 15, 0), 1.2, 1.2, 'wood')
    s.ball((0, -8, 9), (2.6, 3.4, 2), 'ember')


@ic('crew')
def _(s):
    for x, m, z in ((-7, 'violet', -4), (7, 'teal', -4), (0, 'cloth', 4)):
        s.ball((x, 2, z), (6.4, 7, 6), m)
        s.ball((x, -11, z), (8, 7, 6), m, 2)
        s.ball((x, 0, z + 4), (4, 4.4, 4), 'ink')
        s.dot(x - 2, 1, 'ffd24a').dot(x + 1, 1, 'ffd24a')


@ic('codex')
def _(s):
    s.box((0, 0, 0), (11, 13, 4), 'leather', rot=.1, rnd=1.4)
    s.box((1.6, -.6, .4), (10, 12, 3), 'paper', rot=.1, rnd=.6)
    s.box((-.6, 0, 3), (10.6, 13, 2), 'redcloth', rot=.1, rnd=1)
    s.ball((-1, 1, 5), (5, 3.6, 2), 'gold')
    s.ball((-1, 1, 7), 1.8, 'ruby')


@ic('beat')
def _(s):
    s.ball((-2, 0, 0), (10, 11, 9), 'flesh')
    s.limb((-2, -4, 0), (3, -13, 0), 7, 2, 'flesh', 4)
    s.chain([(0, 8, 0), (2, 14, 0), (8, 12, 0)], [3.6, 3, 2.6], 'paleflesh', 2)
    s.chain([(-6, 6, 8), (-3, 0, 9), (0, -8, 7)], 1.2, 'ruby')


# skills
@ic('sk_cleave')
def _(s):
    p = arc(-4, -4, 14, -.7, 2.2, 9)
    s.chain(p, [.6, 2, 3, 3.6, 4, 3.6, 3, 2, .6], 'ember', 1)
    s.chain(arc(-5, -5, 8, -.4, 1.9, 7), [.4, 1.4, 2, 2.2, 2, 1.4, .4], 'white', 1)


@ic('sk_brace')
def _(s):
    s.chain(arc(3, 0, 12, 1.9, 4.4, 8), 4, 'steel', 1)
    s.chain(arc(5, 0, 7, 2.1, 4.2, 6), 1.8, 'soul', 1)
    s.ball((8, 0, 0), 3.6, 'gold')


@ic('sk_bloodlet')
def _(s):
    s.ball((0, -4, 0), (9, 9, 8), 'ruby')
    s.limb((0, 0, 0), (0, 13, 0), 6, .5, 'ruby', 3)
    s.limb((-4, -4, 8), (4, -4, 8), 1.6, 1.6, 'white')
    s.limb((0, -8, 8), (0, 0, 8), 1.6, 1.6, 'white')


@ic('sk_flare')
def _(s):
    s.ball((0, 0, 0), 7, 'ichor')
    for i in range(8):
        a = i / 8 * TAU
        s.limb((np.cos(a) * 9, np.sin(a) * 9, 0), (np.cos(a) * 14, np.sin(a) * 14, 0), 2, .6, 'ember')


@ic('sk_frenzy')
def _(s):
    for i in range(3):
        s.poly([(-13 + i * 8, 12), (-8 + i * 8, 12), (-3 + i * 8, 0), (-8 + i * 8, -12), (-13 + i * 8, -12), (-8 + i * 8, 0)], 0, 2.4, 'gore' if i < 2 else 'ember', bevel=1.4)


@ic('sk_marrowspike')
def _(s):
    for x, h, z in ((-9, 8, 0), (0, 15, 3), (9, 5, 0), (-4, 0, 5), (5, -2, 5)):
        s.limb((x, -13, z), (x * 1.1, h, z), 3.6, .5, 'bone')
    s.ball((0, -13, 0), (14, 3, 6), 'gore')


GLYPH = {'up_blade': 'sword', 'up_hide': 'shield', 'up_haste': 'speed'}


def job(a):
    kind, name, w, h, fn, look = a
    s = Sculpt()
    fn(s) if look is None else fn(s, LOOK[look])
    return s.render(w, h, w / 2, h / 2, rimcol='ffb070' if kind != 'icon' else 'ffd8a0', ambient=.24, zr=70, steps=40)


def thumb(a):
    """The same sculpture, modelled again at 34 pixels instead of squashed."""
    fn, w, h = _get(*a)
    s = Sculpt()
    fn(s) if a[2] is None else fn(s, LOOK[a[2]])
    return s.render(34, 34, 17, 17, rimcol='ffb070', ambient=.26, zr=70, steps=40, zoom=min(1, 34 / max(w, h)))


def _get(kind, name, look):
    src = {'loot': TREASURE + USE, 'gear': GEAR}.get(kind)
    if kind == 'icon':
        return dict(ICONS)[name], 32, 32
    e = next(t for t in src if t[0] == name)
    return e[3], e[1] * C, e[2] * C


def run(a):
    fn, w, h = _get(*a)
    return job((a[0], a[1], w, h, fn, a[2]))


def jobs():
    return [('loot', t[0], None) for t in TREASURE + USE] + [('gear', g[0], k) for g in GEAR for k in range(3)] + [('icon', n, None) for n, _ in ICONS]


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    j = jobs()
    with Pool(4) as p:
        im = p.map(run, j)
    big = [i for i, q in zip(im, j) if q[0] != 'icon']
    sm = [i for i, q in zip(im, j) if q[0] == 'icon']
    sheet(big, 14, 1).save(sys.argv[1])
    a, b = sheet(big, 11, 1), sheet(sm, 13, 2)
    o = Image.new('RGB', (max(a.width, b.width), a.height + b.height))
    o.paste(a, (0, 0)); o.paste(b, (0, a.height))
    o.resize((int(o.width * 1.4), int(o.height * 1.4)), 0).save(sys.argv[1])
