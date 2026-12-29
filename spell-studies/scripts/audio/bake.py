"""Composes and renders all music and effects into public/audio. No samples: every sound is built from
sine waves and noise. The theme has eight notes, and the eighth is silent everywhere but the ending."""
import os, subprocess, sys, time
from multiprocessing import Pool
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/audio')
f = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, order=2):
    if lo: x = sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(order, min(hi, SR * .45), 'low', fs=SR, output='sos'), x)
    return x
def adsr(n, a, r, p=1.):
    e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2)
    e[:a] = np.linspace(0, 1, a) ** p; e[n - r:] *= np.linspace(1, 0, r) ** 1.5; return e
# ---- instruments: (midi, seconds) -> mono
def box(m, d):  # a music box that has been left in a damp room
    d = max(d, 2.4); t = T(d); q = f(m) * (1 + .0012 * np.sin(2 * np.pi * 4.7 * t)); ph = 2 * np.pi * np.cumsum(q) / SR
    return (np.sin(ph) * np.exp(-2.2 * t) + .45 * np.sin(3.98 * ph) * np.exp(-5 * t) + .18 * np.sin(9.1 * ph) * np.exp(-11 * t)) * adsr(len(t), .002, .1) * .5
def bell(m, d): t = T(max(d, 5)); return sum(a * np.sin(2 * np.pi * f(m) * r * t + i) * np.exp(-k * t) for i, (r, a, k) in enumerate(((.5, .5, .5), (1, .7, .7), (1.19, .5, .9), (1.5, .3, 1.2), (2, .4, 1.5), (2.74, .22, 2.4), (3.76, .12, 4)))) * adsr(len(t), .003, .3) * .35
def strings(m, d, bright=1300):
    t = T(d + .9); x = 0
    for det, ph in ((-.06, 0), (.05, 2), (.0, 4)):
        q = f(m + det) * (1 + .003 * np.sin(2 * np.pi * (4.6 + det) * t + ph)); p = np.cumsum(q) / SR + ph * .1; x = x + 2 * (p % 1) - 1
    return filt(x, 60, bright) * adsr(len(t), min(.7, d * .4), .9) * .13
def cello(m, d): t = T(d + .4); q = f(m) * (1 + .005 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t * 1.4 - .3, 0, 1)); p = np.cumsum(q) / SR; x = (2 * (p % 1) - 1) + .5 * np.sin(2 * np.pi * p); return (filt(x, 50, 900) + .5 * filt(x, 1000, 2200)) * adsr(len(t), .12, .4) * .3
def choir(m, d):
    t = T(d + 1.2); g = np.random.default_rng(m); x = 0
    for i in range(4): q = f(m) * (1 + .004 * np.sin(2 * np.pi * (4.2 + g.random()) * t + g.random() * 6) + .003 * (g.random() - .5)); p = np.cumsum(q) / SR + g.random(); x = x + 2 * (p % 1) - 1
    v = sum(a * sosfilt(butter(2, (c * .86, c * 1.16), 'band', fs=SR, output='sos'), x) for c, a in ((370, 1.), (760, .55), (2500, .08))); return v * adsr(len(t), min(.9, d * .45), 1.1) * .22
def organ(m, d): t = T(d + .3); return sum(a * np.sin(2 * np.pi * f(m) * h * t * (1 + .0006 * h)) for h, a in ((.5, .5), (1, 1), (2, .5), (3, .25), (4, .22), (6, .08))) * (1 + .12 * np.sin(2 * np.pi * 3.1 * t)) * adsr(len(t), .05, .3) * .13
def bass(m, d): t = T(d + .3); return (np.sin(2 * np.pi * f(m) * t) + .3 * np.sin(4 * np.pi * f(m) * t)) * adsr(len(t), .05, .4) * .42
def pluck(m, d): t = T(max(d, 1.2)); return sum(np.sin(2 * np.pi * f(m) * h * t) * np.exp(-(3 + h * 1.6) * t) / h for h in range(1, 9)) * adsr(len(t), .002, .1) * .32
def drum(m, d): t = T(.9); return np.sin(2 * np.pi * (f(m) * t + 9 * (1 - np.exp(-22 * t)) / 6)) * np.exp(-6 * t) * .8 + filt(np.random.default_rng(1).normal(size=len(t)), 100, 700) * np.exp(-30 * t) * .4
def tick(m, d): t = T(.09); return filt(np.random.default_rng(2).normal(size=len(t)), 2500) * np.exp(-70 * t) * .3
def breath(m, d): t = T(d); return filt(np.random.default_rng(m).normal(size=len(t)), 200, 900) * np.sin(np.pi * t / d) ** 2 * .22

class Song:
    """A loop: tails that run past the end wrap round to the beginning, so it never clicks or gaps."""
    def __init__(s, bpm, beats): s.b = 60 / bpm; s.n = int(round(beats * s.b * SR)); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2))
    def add(s, ins, m, at, dur, g=.5, pan=0., wet=.4):
        x = ins(m, dur * s.b) * g; i = int(at * s.b * SR); L, R_ = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        idx = (i + np.arange(len(x))) % s.n
        for c, k in ((0, L), (1, R_)): np.add.at(s.dry[:, c], idx, x * k * (1 - wet * .5)); np.add.at(s.wet[:, c], idx, x * k * wet)
    def mix(s, size=3.2, level=.8):
        g = np.random.default_rng(9); t = T(size); ir = np.stack([filt(g.normal(size=len(t)), 150, 4200) * np.exp(-t * 5.5 / size) * np.minimum(1, t * 60) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); out = s.dry.copy()
        for c in (0, 1): w = fftconvolve(np.tile(s.wet[:, c], 2), ir[:, c])[s.n:2 * s.n]; out[:, c] += w * .9
        return out / np.abs(out).max() * level

THEME = [62, 65, 69, 67, 65, 64, 61, None]  # the missing note is 62
def chords(s, prog, ins, each, g, lo=0, wet=.5):
    for i, ch in enumerate(prog):
        for j, m in enumerate(ch): s.add(ins, m + lo, i * each, each, g, (j - 1) * .5, wet)
Dm, Bb, Gm, A, F, C_, Edim, Asus = [50, 57, 62, 65], [46, 53, 58, 62], [43, 55, 58, 62], [45, 52, 57, 61], [41, 53, 57, 60], [48, 55, 60, 64], [40, 52, 55, 58], [45, 52, 57, 62]
def academy(layer):
    s = Song(58, 64); prog = [Dm, Bb, Gm, A, Dm, F, Edim, A, Dm, Gm, Bb, Asus, Gm, Bb, Edim, A]
    if layer == 0:
        chords(s, [c[1:] for c in prog], strings, 4, .5); [s.add(bass, c[0] - 12, i * 4, 3.4, .5, 0, .2) for i, c in enumerate(prog)]
        for bar in (0, 8): [s.add(box, m + 12, bar * 4 + i * 2, 2, .5, .2 * (-1) ** i, .6) for i, m in enumerate(THEME) if m]
        g = np.random.default_rng(7)
        for bar in (5, 6, 7, 12, 13, 14): [s.add(box, int(g.choice(prog[bar][1:])) + 24, bar * 4 + b, 1, .22, g.uniform(-.7, .7), .8) for b in (0, 1.5, 3) if g.random() < .8]
        [s.add(breath, i, i * 8, 7, .35, (-1) ** i * .6, .7) for i in range(8)]; s.add(bell, 50, 62, 4, .16, .3, .9)
    else:
        chords(s, [c[2:] for c in prog], choir, 4, .5, 12)
        for at, m, d in ((0, 50, 3), (3, 52, 1), (4, 53, 4), (8, 55, 3), (11, 53, 1), (12, 52, 4), (16, 50, 2), (18, 57, 2), (20, 60, 4), (24, 58, 3), (27, 55, 1), (28, 49, 4), (32, 50, 4), (36, 55, 4), (40, 58, 3), (43, 57, 1), (44, 57, 4), (48, 55, 4), (52, 53, 4), (56, 52, 3), (59, 50, 1), (60, 49, 4)): s.add(cello, m, at, d, .55, -.3, .5)
        for bar in range(16): [s.add(pluck, m + 12, bar * 4 + i, 1, .16, .4, .6) for i, m in enumerate((prog[bar] + prog[bar][1:])[1:5])]
    return s.mix(3.8, .72)
def grounds():
    s = Song(76, 64); prog = [Dm, Dm, Bb, A, Gm, Dm, Edim, A] * 2; chords(s, [c[1:] for c in prog], strings, 4, .36)
    for i, c in enumerate(prog): [s.add(pluck, c[k] + (12 if k else 0), i * 4 + b, .5, .4 if b % 2 == 0 else .26, -.2, .35) for b, k in ((0, 0), (1, 2), (1.5, 1), (2, 3), (3, 2), (3.5, 1))]; s.add(bass, c[0] - 12, i * 4, 2, .5, 0, .1); s.add(drum, 33, i * 4, 1, .4, 0, .3); s.add(drum, 38, i * 4 + 2.5, 1, .2, .2, .4); [s.add(tick, 0, i * 4 + b, 1, .22, .5, .4) for b in (1, 3)]
    [s.add(cello, m, 16 + i * 2, 1.9, .5, .25, .5) for i, m in enumerate(THEME) if m]; [s.add(box, m + 12, 48 + i, 1, .4, .3, .6) for i, m in enumerate(THEME * 2) if m]; return s.mix(2.6, .78)
def heights():
    s = Song(66, 64); prog = [[52, 59, 64, 67], [48, 55, 60, 67], [45, 57, 60, 64], [47, 54, 59, 63]] * 4; chords(s, [c[1:] for c in prog], choir, 4, .42, 0, .7); chords(s, [c[1:3] for c in prog], strings, 4, .32)
    for i, c in enumerate(prog): s.add(bass, c[0] - 12, i * 4, 3.6, .5, 0, .2); [s.add(box, c[(b * 2) % 3 + 1] + 12 + (12 if b in (3, 6) else 0), i * 4 + b * .5, .5, .24, np.sin(b) * .7, .7) for b in range(8) if (b + i) % 5 != 4]; i % 2 == 0 and s.add(breath, i + 3, i * 4, 8, .6, .5 * (-1) ** (i // 2), .7)
    [s.add(cello, m + 2, 32 + i * 4, 3.8, .55, -.2, .6) for i, m in enumerate(THEME) if m]; return s.mix(4.4, .75)
def depths():
    s = Song(54, 48); prog = [[38, 50, 53, 57], [38, 50, 53, 56], [37, 49, 52, 56], [37, 49, 53, 56]] * 3; chords(s, [c[1:] for c in prog], strings, 4, .4, 0, .6); chords(s, [c[2:] for c in prog], choir, 4, .4, 12, .8)
    for i, c in enumerate(prog): s.add(organ, c[0], i * 4, 4, .7, 0, .4); s.add(drum, 28, i * 4, 1, .6, 0, .5); s.add(drum, 28, i * 4 + .75, 1, .36, 0, .5); i % 3 == 1 and s.add(bell, c[1] + 12, i * 4 + 2, 4, .3, .5, .9)
    [s.add(bell, m, 16 + i * 2, 2, .2, .3 * (-1) ** i, .9) for i, m in enumerate(THEME) if m]; return s.mix(5, .75)
def boss():
    s = Song(116, 64); prog = [Dm, Bb, Edim, A, Dm, Gm, Bb, A] * 2; chords(s, [c[1:] for c in prog], strings, 4, .42, 0, .3); chords(s, [c[2:] for c in prog[:8]] , choir, 8, .34, 12, .6)
    for i, c in enumerate(prog):
        [s.add(cello, c[0] + (12 if b in (3, 6) else 0), i * 4 + b * .5, .42, .5, -.2, .2) for b in range(8)]; s.add(organ, c[0] - 12, i * 4, 4, .4, 0, .3); [s.add(drum, 33 + (b == 2.5) * 5, i * 4 + b, 1, .62, 0, .2) for b in (0, 1.5, 2.5)]; [s.add(tick, 0, i * 4 + b * .5, 1, .32 if b % 2 else .16, .3, .3) for b in range(8)]
    [s.add(organ, m + 12, st + i * 2, 1.9, .5, .2, .5) for st in (0, 32) for i, m in enumerate(THEME) if m]; [s.add(bell, 62, b, 4, .3, 0, .7) for b in (0, 32)]; return s.mix(2.2, .82)
def door():
    s = Song(48, 48); [s.add(strings, m, i * 8, 8, .4, (j - 1) * .6, .8) for i in range(6) for j, m in enumerate(([50, 57, 64], [49, 57, 63], [48, 55, 63])[i % 3])]; [s.add(choir, m, i * 12, 11, .5, (j - .5), .9) for i in range(4) for j, m in enumerate(([62, 69], [61, 68], [60, 67], [61, 69])[i])]
    [s.add(drum, 26, b + q, 1, g, 0, .6) for b in range(0, 48, 3) for q, g in ((0, .6), (.5, .4))]; [s.add(box, m + 12, 8 + i * 1.5, 1, .42, 0, .9) for i, m in enumerate(THEME) if m]; [s.add(box, m, 32 + i * 1.5, 1, .34, .5, .95) for i, m in enumerate(THEME) if m]; [s.add(breath, i * 3, i * 12, 10, .7, .4 * (-1) ** i, .9) for i in range(4)]; return s.mix(5.5, .74)
def ending():
    s = Song(56, 48); prog = [Dm, Bb, F, C_, Gm, Dm, Bb, C_, F, C_, [46, 53, 58, 62], [50, 57, 62, 66]]; chords(s, [c[1:] for c in prog], strings, 4, .45); chords(s, [c[2:] for c in prog], choir, 4, .3, 12, .7); [s.add(bass, c[0] - 12, i * 4, 3.6, .45, 0, .2) for i, c in enumerate(prog)]
    [s.add(box, m + 12, 0 + i * 2, 2, .5, 0, .6) for i, m in enumerate(THEME) if m]; [s.add(cello, m, 16 + i * 2, 1.9, .5, -.2, .5) for i, m in enumerate(THEME) if m]; full = THEME[:7] + [62]; [s.add(box, m + 12, 32 + i * 1.75, 2, .55, 0, .6) or s.add(choir, m + 12, 32 + i * 1.75, 1.7, .3, .3, .7) for i, m in enumerate(full)]; s.add(bell, 62, 32 + 7 * 1.75, 4, .35, 0, .8); return s.mix(4, .75)

# ---- effects ---------------------------------------------------------------------------
def room(x, size=.9, wet=.35): g = np.random.default_rng(3); t = T(size); ir = filt(g.normal(size=len(t)), 200, 5000) * np.exp(-t * 6 / size); ir /= np.sqrt((ir ** 2).sum()); y = np.pad(x, (0, len(ir))); y[:len(x) + len(ir) - 1] += fftconvolve(x, ir) * wet; return y
nz = lambda d, lo, hi, k, s=0: filt(np.random.default_rng(s).normal(size=int(d * SR)), lo, hi) * np.exp(-k * T(d))
def sweep(a, b, d, k=4, shape=np.sin): t = T(d); return shape(2 * np.pi * np.cumsum(a * (b / a) ** (t / d)) / SR) * np.exp(-k * t) * adsr(len(t), .003, .03)
def seq(ins, notes, gap, g=.6): x = np.zeros(int((len(notes) * gap + 5.2) * SR)); [np.add.at(x, int(i * gap * SR) + np.arange(len(y)), y * g) for i, m in enumerate(notes) if m is not None for y in [ins(m, .5)]]; return x[:int((len(notes) * gap + 1.8) * SR)] * adsr(int((len(notes) * gap + 1.8) * SR), .001, .8)
def pad(*xs): n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
FX = {
    'tap_mana': lambda: room(pad(sweep(420, 980, .11, 14), sweep(900, 1500, .05, 30) * .3), .5), 'tap_coin': lambda: room(pad(nz(.05, 3000, 9000, 80), box(96, .2)[:int(.35 * SR)] * .6), .4),
    'ui': lambda: room(nz(.04, 900, 4000, 90) + sweep(300, 240, .04, 30) * .5, .25, .15), 'page': lambda: room(np.concatenate([nz(.12, 1500, 7000, 14, 4) * .5, nz(.2, 1000, 6000, 18, 5)]), .4, .2),
    'build': lambda: room(pad(sweep(150, 70, .22, 14), nz(.12, 200, 1600, 32), np.concatenate([np.zeros(int(.09 * SR)), nz(.1, 500, 2600, 45, 2) * .7])), .7), 'level': lambda: seq(box, [74, 77, 81], .09), 'craft': lambda: room(pad(sweep(1900, 1850, .5, 9), sweep(2870, 2830, .4, 11) * .5, nz(.05, 1500, 8000, 60)), 1.), 'enchant': lambda: seq(box, [86, 93, 98, 105], .06, .45),
    'hit': lambda: room(pad(sweep(240, 60, .16, 18), nz(.12, 300, 3000, 30)), .4, .2), 'hurt': lambda: room(pad(sweep(120, 45, .28, 12), nz(.2, 80, 700, 18)), .5, .3), 'miss': lambda: room(nz(.2, 1200, 5000, 12) * adsr(int(.2 * SR), .06, .1), .4, .2), 'kill': lambda: room(pad(sweep(320, 40, .5, 7), nz(.45, 100, 1800, 9)), 1.2, .5),
    'secret': lambda: seq(bell, [62, 65, 69, 67, 65, 64, 61], .16, .5), 'clear': lambda: room(pad(seq(organ, [50, 57, 62, 66], .14, 1.), seq(bell, [62, None, None, 74], .14, .7)), 1.6, .4), 'defeat': lambda: room(pad(seq(cello, [57, 56, 53, 49], .28, .9), sweep(80, 35, 1.4, 2.4) * .6), 1.6, .5), 'retire': lambda: room(seq(bell, [50, None, 45, None, 50], .55, 1.), 2., .5), 'journal': lambda: room(np.concatenate([nz(.25, 1500, 7000, 9, 6) * .4, box(69, 1.)]), .8, .3),
    'ember': lambda: room(pad(nz(.6, 200, 2600, 6) * adsr(int(.6 * SR), .05, .2), sweep(90, 220, .4, 6) * .5), .7), 'tide': lambda: room(pad(*(np.concatenate([np.zeros(int(i * .07 * SR)), sweep(300 + i * 130, 700 + i * 190, .12, 14) * .6]) for i in range(5)), nz(.6, 300, 1400, 6) * .4), .9), 'stone': lambda: room(pad(sweep(95, 42, .5, 8), nz(.5, 80, 900, 9), np.concatenate([np.zeros(int(.12 * SR)), nz(.3, 200, 1500, 16, 3) * .6])), .8), 'gale': lambda: room(nz(.7, 700, 3800, 2.5, 7) * np.sin(np.pi * np.linspace(0, 1, int(.7 * SR))) ** 2 * 1.4, 1., .4),
    'verdant': lambda: room(pad(*(np.concatenate([np.zeros(int(i * .05 * SR)), nz(.06, 700 + i * 200, 5000, 60, i) * .7]) for i in range(7)), pluck(50, .4) * .7), .7), 'bone': lambda: room(pad(*(np.concatenate([np.zeros(int(q * SR)), sweep(p, p * .92, .07, 45)]) for q, p in ((0, 900), (.07, 1150), (.13, 780), (.22, 1320), (.27, 690)))), .9, .4), 'echo': lambda: room(pad(*(np.concatenate([np.zeros(int(i * .16 * SR)), box(81, .4)[:int(.6 * SR)] * .55 ** i]) for i in range(5))), 1.4, .5), 'hollow': lambda: room(pad((choir(49, .5) + choir(55, .5)) * 1.4, sweep(700, 60, .9, 3) * .35)[::-1] * adsr(len(choir(49, .5)), .02, .25), 1.6, .6),
}
SONGS = {'academy': lambda: academy(0), 'academy_b': lambda: academy(1), 'grounds': grounds, 'heights': heights, 'depths': depths, 'boss': boss, 'door': door, 'ending': ending}
def write(name, x, q):
    if x.ndim == 1: x = x[:np.max(np.nonzero(np.abs(x) > np.abs(x).max() * .003)) + 1]; x = x / np.abs(x).max() * .8; x[-400:] *= np.linspace(1, 0, 400)
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes(); ch = '1' if x.ndim == 1 else '2'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', ch, '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), '-fflags', '+bitexact', '-flags:a', '+bitexact', f'{OUT}/{name}.ogg'], input=pcm, check=True); return name, len(x) / SR, float(np.sqrt((x ** 2).mean()))
def job(n): return write(n, SONGS[n](), 3) if n in SONGS else write('fx_' + n, FX[n](), 3)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); t = time.time()
    with Pool(4) as p:
        for n, d, r in p.imap(job, sys.argv[1:] or [*SONGS, *FX]): print(f'{n:14} {d:5.1f}s  rms {r:.3f}')
    print(f'{time.time() - t:.0f}s')
