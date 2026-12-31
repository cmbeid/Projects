"""The looter: a hooded carcass-robber with a bone half-mask, lantern and a bulging pack."""
from sculpt import *

W, H = 96, 88


def weapon(s, kind, hand, ang, z):
    """Weapon points along ang from the hand."""
    c, n = np.array([np.cos(ang), np.sin(ang)]), np.array([-np.sin(ang), np.cos(ang)])
    h = np.array(hand[:2])

    def at(a, b=0):
        return tuple(h + c * a + n * b)
    if kind == 'blade':   # curved bone falchion
        s.limb((*at(-5), z), (*at(4), z), 1.2, 1.2, 'leather')
        s.poly([at(4, -2), at(12, -3.2), at(22, -2.6), at(31, 2.5), at(24, 3.4), at(14, 2), at(4, 2)], z, 1.6, 'bone', bevel=2)
        s.limb((*at(4, -4), z), (*at(4, 4), z), 1.4, 1.4, 'gold')
        s.ball((*at(-6), z), 1.9, 'gold')
    elif kind == 'maul':
        s.limb((*at(-9), z), (*at(23), z), 1.4, 1.4, 'wood')
        s.box((*at(23), z), (5, 8.5, 5), 'steel', rot=ang, rnd=1.6)
        s.box((*at(23), z), (5.6, 2.2, 5.6), 'gold', rot=ang, rnd=.8)
        s.ball((*at(23, 9), z), 2.4, 'darksteel')
    elif kind == 'pike':
        s.limb((*at(-17), z), (*at(28), z), 1.2, 1.2, 'wood')
        s.poly([at(27, -3.4), at(33, -2.4), at(43, 0), at(33, 2.4), at(27, 3.4), at(29, 0)], z, 1.5, 'steel', bevel=2)
        s.limb((*at(25), z), (*at(29), z), 2, 2, 'gold')
        s.poly([at(24, 0), at(20, -2), at(12, -5), at(17, 0)], z - 1, .8, 'redcloth')
    elif kind == 'sickle':  # a rib, sharpened
        s.limb((*at(-6), z), (*at(9), z), 1.4, 1.4, 'leather')
        pts = [(*at(9 + 13 * np.sin(t), 14 - 14 * np.cos(t)), z) for t in np.linspace(0, 2.5, 7)]
        s.chain(pts, [2.4, 2.4, 2.2, 2, 1.7, 1.2, .5], 'bone', .5)
        s.limb((*at(8, -2), z), (*at(8, 3), z), 1.6, 1.6, 'gold')


def hero(kind='blade', lean=0., bob=0., foot1=(-4, 0), foot2=(5, 0), hand=(14, 26), wang=.9, off=(12, 23), cape=0., sway=0.,
         head=0., crouch=0., glow=True):
    s = Sculpt()
    hip = (0 + lean * 2, 20 + bob - crouch, 0)
    ch = (2 + lean * 9, 33 + bob - crouch, 0)
    hd = (5 + lean * 13 + head, 45 + bob - crouch * 1.1, 1)
    # cape and pack behind
    cy = ch[1]
    s.poly([(ch[0] - 1, cy + 6), (ch[0] - 9, cy + 3), (ch[0] - 15 - cape * 6, cy - 14 + cape * 3), (ch[0] - 19 - cape * 11, 6 + cape * 9 + sway),
            (ch[0] - 13 - cape * 8, 9 + cape * 6 - sway), (ch[0] - 9 - cape * 5, 4 + cape * 6 + sway), (ch[0] - 4, 10), (ch[0] + 2, cy - 8)], -9, 1.6, 'redcloth', bevel=1.5)
    s.ball((ch[0] - 10, cy - 1 + sway * .4, -4), (8, 9.5, 7), 'leather', 0, rot=.2)
    s.ball((ch[0] - 11, cy + 8 + sway * .4, -4), (5.5, 4, 5), 'leather', 2)
    s.limb((ch[0] - 17, cy + 9, -3), (ch[0] - 5, cy + 10, -3), 2.4, 2.4, 'cloth')           # bedroll
    s.limb((ch[0] - 15, cy - 5, 3), (ch[0] - 7, cy + 5, 3.5), .8, .8, 'brass')
    s.ball((ch[0] - 14, cy + 1, 2), 1.8, 'gold')
    # legs
    for f, zz, mt in ((foot1, -4, 'cloth'), (foot2, 4, 'cloth')):
        a = (hip[0] + (1 if zz > 0 else -1), hip[1] - 1, zz)
        b = (f[0], f[1] + 4, zz)
        kn = joint(a, b, 9.5, 9, 1)
        s.limb(a, kn, 4, 3.2, mt)
        s.limb(kn, b, 3.2, 2.5, mt)
        s.ball((kn[0] + .8, kn[1], kn[2] + 1.6), 2.6, 'oldbone')
        s.limb((f[0], f[1] + 7, zz), (f[0], f[1] + 3, zz), 3.1, 2.9, 'leather')
        s.ball((f[0] + 2.2, f[1] + 1.9, zz), (4.4, 2.2, 2.9), 'leather', 1)
        s.limb((f[0] - 2.6, f[1] + 7, zz + 1), (f[0] + 2.8, f[1] + 7, zz + 1), 1, 1, 'brass')
    # off arm with the lantern
    sh = (ch[0] - 1, ch[1] + 3, -5)
    ob = (off[0] + lean * 5, off[1] + bob - crouch, -6)
    el = joint(sh, ob, 8, 8, -1)
    s.limb(sh, el, 3.2, 2.8, 'cloth')
    s.limb(el, ob, 2.6, 2.2, 'leather')
    # torso
    s.ball((hip[0], hip[1] + 2, 0), (5.6, 5, 5), 'cloth')
    s.limb((hip[0], hip[1] + 4, 0), (ch[0], ch[1], 0), 5.4, 6.8, 'leather', 2)
    s.poly([(hip[0] - 6, hip[1] + 4), (hip[0] + 6, hip[1] + 4), (hip[0] + 8 + sway * .5, hip[1] - 7), (hip[0] + 2, hip[1] - 5), (hip[0] - 3, hip[1] - 9), (hip[0] - 8 - cape * 2, hip[1] - 6)],
           4.5, 1.8, 'redcloth')
    for j in range(3):     # rib-bone breastplate
        yy = ch[1] + 3 - j * 3.6
        s.limb((ch[0] - 3 + j * .3, yy, 5.6), (ch[0] + 4.5 - j * .5, yy - .8, 6), 1.25, 1.0, 'bone')
    s.limb((ch[0] + .8 - .4, ch[1] + 4, 6.4), (ch[0] - .4, ch[1] - 6, 6), 1, .8, 'bone')
    s.limb((hip[0] - 6, hip[1] + 4.6, 2), (hip[0] + 6, hip[1] + 4.6, 2), 1.7, 1.7, 'leather')
    s.box((hip[0] + 1.5, hip[1] + 4.6, 6.4), (2, 1.9, 1), 'gold', rnd=.5)
    s.ball((hip[0] - 5, hip[1] + 1, 4.5), (2.6, 3, 2), 'leather')
    # scarf + hood
    s.limb((ch[0] - 3, ch[1] + 7, 1), (ch[0] + 5, ch[1] + 6.4, 2), 3.2, 2.9, 'redcloth', 1)
    s.limb((ch[0] - 4, ch[1] + 7, 0), (ch[0] - 12 - cape * 6, ch[1] + 6 + sway + cape * 3, -2), 2, 1, 'redcloth', 1)
    s.ball((hd[0], hd[1], 0), (8.4, 9, 8), 'cloth')
    s.limb((hd[0] - 3, hd[1] + 4, 0), (hd[0] - 9, hd[1] + 6.5 + sway * .3, -1), 5, 1.4, 'cloth', 3)
    s.limb((hd[0] + 1, hd[1] + 7, 1), (hd[0] + 7, hd[1] + 3, 2), 2.8, 1.8, 'cloth', 2)
    s.ball((hd[0] + 5, hd[1] - 1, 4.6), (4.8, 5.8, 5.4), 'ink', 0, '-')
    s.ball((hd[0] + 3, hd[1] - 1.5, 1.5), (5, 5.6, 4.6), 'ink')
    # half mask
    s.ball((hd[0] + 4, hd[1] - 1.8, 3), (4, 5, 3.6), 'bone')
    s.ball((hd[0] + 8.2, hd[1] - 3.6, 4), (1.6, 2.6, 2), 'bone', 1.2)
    s.ball((hd[0] + 3, hd[1] + .2, 7), (1.6, 1.5, 2), 'ink', 0, '-')
    s.ball((hd[0] + 6.6, hd[1] + .2, 6.4), (1.3, 1.4, 2), 'ink', 0, '-')
    if glow:
        for dx in (3, 6.6):
            s.dot(hd[0] + dx - .5, hd[1], 'ffd24a')
            s.dot(hd[0] + dx + .5, hd[1], 'ff9a2a')
    # weapon arm
    sh = (ch[0] + .5, ch[1] + 4, 6)
    hb = (hand[0] + lean * 7, hand[1] + bob - crouch, 9)
    if kind:
        weapon(s, kind, hb, wang, 10)
    el = joint(sh, hb, 8.4, 8.6, -1)
    s.limb(sh, el, 3.4, 2.8, 'cloth')
    s.limb(el, hb, 2.9, 2.3, 'leather')
    s.ball(sh, (4.4, 3.8, 3.8), 'oldbone')
    s.limb((sh[0] - 3, sh[1] - 1, 8), (sh[0] + 4, sh[1] - 1.6, 8), 1, 1, 'gold')
    s.ball(hb, 2.7, 'leather')
    # lantern in front of the off hand
    lx, ly = ob[0] + 3 + sway * .3, ob[1] - 7
    s.ring((lx, ly + 5.5, -6), 2.2, .6, 'brass')
    s.box((lx, ly, -6), (3.2, 3.8, 3), 'ichor', rnd=1)
    for dx in (-3.2, 0, 3.2):
        s.limb((lx + dx, ly - 3.6, -3.4), (lx + dx, ly + 3.6, -3.4), .55, .55, 'brass')
    s.box((lx, ly + 4, -6), (3.8, 1.1, 3.6), 'brass', rnd=.5)
    s.box((lx, ly - 4.2, -6), (3.8, 1.1, 3.6), 'brass', rnd=.5)
    s.ball(ob, 2.4, 'leather')
    return s


def lerp(a, b, t):
    return a + (b - a) * t


def anims(kind):
    out = {}
    T = np.pi * 2
    ready = {'blade': 1.0, 'maul': 1.15, 'pike': .35, 'sickle': 1.0}[kind]
    out['idle'] = [hero(kind, bob=np.sin(T * i / 6) * .9, sway=np.sin(T * i / 6 + 1) * 1.2, wang=ready + np.sin(T * i / 6) * .05) for i in range(6)]
    wk = []
    for i in range(8):
        a = T * i / 8
        wk.append(hero(kind, lean=.22, bob=abs(np.sin(a)) * 1.8 - .6, foot1=(-1 + 9 * np.cos(a), max(0, 5 * np.sin(a))),
                       foot2=(-1 - 9 * np.cos(a), max(0, -5 * np.sin(a))), cape=.45 + .1 * np.sin(2 * a), sway=np.sin(2 * a) * 1.4,
                       hand=(12 + 2.5 * np.cos(a), 25), wang=ready - .15, off=(12 - 2 * np.cos(a), 23)))
    out['walk'] = wk
    if kind == 'pike':
        keys = [(.0, 6, 27, .25, -4, 0), (-.25, 1, 28, .12, -6, 0), (.35, 17, 29, .0, -7, .5), (.75, 24, 29, -.03, -9, 1), (.6, 21, 28, 0, -8, .8), (.2, 14, 26, .2, -5, .3)]
    else:
        keys = [(-.1, 6, 35, 2.0, -4, 0), (-.35, 0, 42, 2.75, -6, -.2), (.35, 16, 40, 1.0, -7, .6), (.8, 21, 25, -.35, -9, 1), (.65, 17, 17, -1.0, -8, .8), (.25, 14, 22, .2, -5, .3)]
    out['attack'] = [hero(kind, lean=k[0], hand=(k[1], k[2]), wang=k[3], foot1=(k[4], 0), foot2=(6 + k[0] * 6, 0), cape=k[5], crouch=max(0, k[0]) * 3) for k in keys]
    out['brace'] = [hero(kind, lean=-.12, crouch=4 + (i == 0), hand=(13, 33), wang=2.0, foot1=(-9, 0), foot2=(9, 0), sway=i) for i in range(2)]
    out['hit'] = [hero(kind, lean=-.5, hand=(6, 24), wang=.4, foot1=(-8, 0), foot2=(6, 0), cape=-.3, head=-3), hero(kind, lean=-.25, hand=(10, 24), wang=.6, foot1=(-7, 0), foot2=(6, 0))]
    out['die'] = [hero(kind, lean=-.3 + i * .3, crouch=i * 3.6, foot1=(-6 - i, 0), foot2=(7 + i, 0), hand=(12 + i, 22 - i * 1.5), wang=-.2 - i * .1, off=(12, 20), head=i * .8, glow=i < 3) for i in range(5)]
    return out


if __name__ == '__main__':
    import sys
    fr = []
    for k in ('blade', 'maul', 'pike', 'sickle'):
        fr.append(hero(k, wang=1.0 if k != 'pike' else .35).render(W, H, 40, 5))
    a = anims('blade')
    fr += [f.render(W, H, 40, 5) for f in a['walk'][::2] + a['attack'][1:5]]
    sheet(fr, 4, 4).save(sys.argv[1])
