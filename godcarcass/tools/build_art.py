"""Render every sprite and pack the lot. Run from anywhere:  python3 tools/build_art.py"""
import os
from multiprocessing import Pool
import numpy as np
from PIL import Image
import hero, items, monsters, scenes, ui

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
RES = os.path.join(OUT, '..', 'android', 'src', 'main', 'res')
PAGE = 2048


def one(j):
    k = j[0]
    if k == 'hero':
        _, w, an, i = j
        return hero.anims(w)[an][i].render(hero.W, hero.H, 40, 5)
    if k == 'mon':
        _, z, m, t, a = j
        q = monsters.ZONES[z]
        return monsters.render(q[2] if m == 4 else q[1][m], t, a, q[3], m == 4)
    if k == 'item':
        return items.run(j[1])
    if k == 'thumb':
        return items.thumb(j[1])
    if k == 'crew':
        return ui.crew(j[1])
    if k == 'scene':
        return scenes.make(j[1])


def trim(im):
    bb = im.getchannel('A').getbbox() or (0, 0, 1, 1)
    return im.crop(bb), bb, im.size


class Atlas:
    def __init__(self, name):
        self.name, self.items = name, []

    def add(self, name, im, idx=-1, split=0):
        im = im.convert('RGBA')
        if split:
            self.items.append((name, idx, im, (0, 0, *im.size), im.size, split))
        else:
            c, bb, sz = trim(im)
            self.items.append((name, idx, c, bb, sz, 0))

    def save(self):
        self.items.sort(key=lambda t: (-t[2].height, -t[2].width, t[0], t[1]))
        pages, rows = [], []
        for it in self.items:
            w, h = it[2].width + 2, it[2].height + 2
            for r in rows:        # first shelf it fits on
                if h <= r[2] and r[3] + w <= PAGE:
                    break
            else:
                p = next((i for i, y in enumerate(pages) if y + h <= PAGE), None)
                if p is None:
                    pages.append(0)
                    p = len(pages) - 1
                r = [p, pages[p], h, 0]
                pages[p] += h
                rows.append(r)
            it_pos = (r[0], r[3] + 1, r[1] + 1)
            r[3] += w
            rows_out.setdefault(self.name, []).append((it, it_pos))
        txt = ''
        for p, used in enumerate(pages):
            ph = 1
            while ph < used:
                ph *= 2
            sheet = Image.new('RGBA', (PAGE, ph))
            fn = f'{self.name}{p or ""}.png'
            txt += f'\n{fn}\nsize: {PAGE},{ph}\nformat: RGBA8888\nfilter: Nearest,Nearest\nrepeat: none\n'
            for it, (pg, x, y) in rows_out[self.name]:
                if pg != p:
                    continue
                name, idx, im, bb, sz, sp = it
                sheet.paste(im, (x, y))
                txt += f'{name}\n  rotate: false\n  xy: {x}, {y}\n  size: {im.width}, {im.height}\n'
                if sp:
                    txt += f'  split: {sp}, {sp}, {sp}, {sp}\n'
                txt += f'  orig: {sz[0]}, {sz[1]}\n  offset: {bb[0]}, {sz[1] - bb[3]}\n  index: {idx}\n'
            sheet.save(os.path.join(OUT, fn), optimize=True)
            print(fn, sheet.size, os.path.getsize(os.path.join(OUT, fn)) // 1024, 'KB')
        open(os.path.join(OUT, self.name + '.atlas'), 'w').write(txt)


rows_out = {}


def main():
    os.makedirs(OUT, exist_ok=True)
    at = Atlas('sprites')
    jobs, names = [], []
    for w in ('blade', 'maul', 'pike', 'sickle'):
        for an, fr in hero.anims(w).items():
            for i in range(len(fr)):
                jobs.append(('hero', w, an, i))
                names.append((f'hero_{w}_{an}', i))
    for z, q in enumerate(monsters.ZONES):
        for m in range(5):
            for i in range(6):
                jobs.append(('mon', z, m, i / 6, 0.))
                names.append((f'mon_{z}_{m}_idle', i))
            for i, a in enumerate(monsters.ATT):
                jobs.append(('mon', z, m, 0., a))
                names.append((f'mon_{z}_{m}_attack', i))
    for j in items.jobs():
        jobs.append(('item', j))
        names.append((f'icon_{j[1]}' if j[0] == 'icon' else f'item_{j[1]}' + ('' if j[2] is None else f'_{j[2]}'), -1))
        if j[0] != 'icon':
            jobs.append(('thumb', j))
            names.append((f'thumb_{j[1]}' + ('' if j[2] is None else f'_{j[2]}'), -1))
    for c in ui.CREW:
        jobs.append(('crew', c))
        names.append((f'crew_{c}', -1))
    sc = [('scene', n) for n in scenes.SCENES]
    with Pool() as p:
        r1 = p.map_async(one, jobs, chunksize=4)
        r2 = p.map_async(one, sc, chunksize=1)
        for (n, i), im in zip(names, r1.get()):
            at.add(n, im, i)
        for name, far, mid, fl in r2.get():
            far.quantize(96, dither=0).save(f'{OUT}/bg_{name}_far.png', optimize=True)
            mid.save(f'{OUT}/bg_{name}_mid.png', optimize=True)
            fl.save(f'{OUT}/bg_{name}_floor.png', optimize=True)
    for n, (im, sp) in ui.frames().items():
        at.add('ui_' + n, im, split=sp)
    for n, ims in ui.effects().items():
        for i, im in enumerate(ims):
            at.add('fx_' + n, im, i if len(ims) > 1 else -1)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
    chars = ''.join(chr(c) for c in range(32, 127)) + '×•’—…'
    for file, size, n in (('jersey-10', 1400 / 75, 'small'), ('jersey-15', 27, 'mid'), ('jacquard-24', 43, 'title')):
        im, fnt = ui.font(f'{here}/{file}.ttf', size, n, chars)
        # keep fonts on the shared page so text never breaks a batch
        at.items.append(('font_' + n, -1, im, (0, 0, *im.size), im.size, 0))
        open(f'{OUT}/{n}.fnt', 'w').write(fnt)
    at.save()
    # launcher icons: whole-number scaling only, so the pixels stay square
    fg = ui.launcher(108)
    bg = Image.new('RGBA', (108, 108), (43, 13, 30, 255))
    gl = ui.radial(150, 1.2, 10, (156, 28, 43)).crop((21, 21, 129, 129))
    bg.alpha_composite(gl)
    for d, k in (('mdpi', 1), ('hdpi', 2), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
        p = f'{RES}/mipmap-{d}'
        os.makedirs(p, exist_ok=True)
        fg.resize((108 * k,) * 2, 0).save(f'{p}/ic_fg.png')
        bg.resize((108 * k,) * 2, 0).save(f'{p}/ic_bg.png')
        full = bg.copy()
        full.alpha_composite(fg)
        full.crop((12, 12, 96, 96)).resize((84 * k,) * 2, 0).save(f'{p}/ic_launcher.png')
    p = f'{RES}/mipmap-anydpi-v26'
    os.makedirs(p, exist_ok=True)
    open(f'{p}/ic_launcher.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@mipmap/ic_bg" />\n    <foreground android:drawable="@mipmap/ic_fg" />\n</adaptive-icon>\n')


if __name__ == '__main__':
    main()
