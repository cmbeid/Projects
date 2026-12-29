"""Draws every picture in the game into public/art. Run with `npm run art`."""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from places import *
OUTD = os.path.join(HERE, '../../public/art'); M_ = json.load(open(os.path.join(HERE, 'manifest.json')))

def jobs():
    seen = {}
    for d in M_['spells']: k = (d['school'], d['art']); yield 'icons', 's.' + d['id'], ('spell', d, seen.get(k, 0)); seen[k] = seen.get(k, 0) + 1
    for d in M_['items']: yield 'icons', 'i.' + d['id'], ('item', d)
    for i in M_['resources']: yield 'icons', 'r.' + i, ('res', i)
    for i, a in zip(M_['schools'], ('flame', 'wave', 'rock', 'swirl', 'leaf', 'bone', 'bell', 'void')): yield 'icons', 'c.' + i, ('motif', a, i)
    for n, a, r in (('build', 'tower', 'stone'), ('study', 'book', 'tide'), ('spells', 'staff', 'echo'), ('items', 'robe', 'echo'), ('explore', 'door', 'gale'), ('secret', 'eye', 'gold'), ('retire', 'hourglass', 'tide'), ('settings', 'cog', 'silver'), ('note', 'quill', 'paper'), ('lock', 'chain', 'red'), ('slot', 'ring', 'cloth')): yield 'icons', 'u.' + n, ('motif', a, r)
    for i in M_['buildings']:
        for st in range(3): yield 'buildings', f'{i}.{st}', ('building', i, st)
    for d in M_['enemies']:
        for f in range(4): yield ('bosses' if d['boss'] else 'enemies'), f"{d['id']}.{f}", ('enemy', d, f / 4)
    for f in range(4): yield 'enemies', f'player.{f}', ('player', f / 4, False); yield 'enemies', f'cast.{f}', ('player', f / 4, True)
    for st in range(5): yield 'scene', f'academy{st}', ('academy', st)
    for i in M_['areas']: yield 'scene', i, ('scene', i)
def draw(j):
    sheet, name, (k, *a) = j; lights = None
    if k == 'spell': im = spell_icon(*a)
    elif k == 'item': im = item_icon(*a)
    elif k == 'res': im = plain(res, a[0])
    elif k == 'motif': im = plain(M[a[0]], a[1])
    elif k == 'building': im = building(*a)
    elif k == 'enemy': im = enemy(*a)
    elif k == 'player': c = C(48); player(c, *a); im = c.outline().img()
    else: c = academy(a[0]) if k == 'academy' else scene(a[0]); im = c.img(); lights = [[round(float(v), 1) for v in l] for l in c.lights]
    return sheet, name, im, lights
if __name__ == '__main__':
    t = time.time(); os.makedirs(OUTD, exist_ok=True); sheets = {}; lights = {}
    with Pool(4) as p:
        for sheet, name, im, li in p.imap(draw, list(jobs()), 4):
            if sheet == 'scene': im.convert('RGB').save(f'{OUTD}/{name}.png', optimize=True); lights[name] = li
            else: sheets.setdefault(sheet, []).append((name, im))
    index = {'lights': lights}
    for sheet, xs in sheets.items():
        s = xs[0][1].width; cols = 16 if s < 96 else 8; rows = -(-len(xs) // cols); im = Image.new('RGBA', (cols * s, rows * s)); index[sheet] = {'size': s, 'cols': cols, 'rows': rows, 'at': {n: i for i, (n, _) in enumerate(xs)}}
        for i, (_, q) in enumerate(xs): im.paste(q, (i % cols * s, i // cols * s))
        im.save(f'{OUTD}/{sheet}.png', optimize=True)
    json.dump(index, open(os.path.join(HERE, '../../src/data/atlas.json'), 'w'), separators=(',', ':'))
    # the app icon: a lit door in the dark
    c = C(48); grad(c, 'night', 0, 48, .1, .5); c.a[:] = True; c.ell(24, 24, 21, r='night', hi=.7, sep=False); c.paint(c.mrect(12, 16, 24, 26) | c.mell(24, 17, 12, 11), 'stone', 3, tex=bricks(5, 4)).paint(c.mrect(16, 18, 16, 24) | c.mell(24, 19, 8, 8), 'null', 2, hi=.4)
    c.paint(c.mrect(20, 18, 12, 24) & c.mrect(20, 0, 12, 48) | (c.mell(24, 19, 8, 8) & c.mrect(20, 0, 20, 48)), 'wood', 2, tex=vgrain(3, .4)).line([(18, 14), (18, 42)], 3, 'fire', lo=.4).glow(18, 30, 22, 'ffb040', .8).ell(23, 31, 1.6, r='gold').poly(star(24, 8, 8, 5, 2), 'hollow', 1.4, lo=.4)
    c.img().save(f'{OUTD}/icon48.png'); c.img().resize((528, 528), Image.NEAREST).resize((512, 512), Image.LANCZOS).save(f'{OUTD}/icon.png')
    print(f'{sum(len(x) for x in sheets.values())} sprites, {len(lights)} scenes in {time.time() - t:.0f}s')
