"""Synthesize the score and every sound effect.  python3 tools/build_audio.py [--check]

Music is rendered into a circular buffer, so notes and reverb that run past the end wrap
to the start and the loop has no seam. Each zone has two stems of equal length: a base
layer, and a danger layer the game fades in as the god stirs.
"""
import os, subprocess, sys, tempfile, wave
from multiprocessing import Pool
import numpy as np

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
TAU = 2 * np.pi


def hz(m):
    return 440. * 2 ** ((m - 69) / 12)


def env(n, a, d, s=0., r=0., hold=None):
    """Attack, exponential fall to s, release at the end; times in seconds."""
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4)))
    k = min(n, int(max(r, .004) * SR))
    e[-k:] *= np.linspace(1, 0, k)
    return e


def lp(x, fc, q=0):
    """Zero-phase spectral low-pass; cheap, and good enough for short sounds."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4) ** .5, len(x))


def bp(x, f0, w):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * np.exp(-((f - f0) / w) ** 2), len(x))


def T(d):
    return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- instruments
def saw(f, t, n=14, ph=0.):
    n = max(1, min(n, int(SR * .42 / f)))
    return sum(np.sin(TAU * f * k * t + ph * k) / k for k in range(1, n + 1)) * .6


def choir(m, d, rng, vowel='a'):
    """Additive voices through vowel formants, slightly out with each other."""
    t = T(d)
    F = dict(a=((700, 130, 1), (1150, 150, .5), (2600, 260, .18)), o=((430, 100, 1), (820, 120, .4), (2500, 260, .08)), u=((330, 80, 1), (700, 110, .2), (2300, 260, .05)))[vowel]
    x = np.zeros(len(t))
    for v in range(4):
        f0 = hz(m) * 2 ** (rng.normal(0, 7) / 1200)
        vib = .0035 * np.sin(TAU * (4.6 + rng.rand()) * t + rng.rand() * 6) * np.minimum(1, t / 1.2)
        ph = TAU * np.cumsum(f0 * (1 + vib)) / SR
        for k in range(1, int(min(26, 3600 / f0)) + 1):
            f = f0 * k
            g = sum(a * np.exp(-((f - c) / (w * 1.5)) ** 2) for c, w, a in F) + .05 / k
            x += g * np.sin(ph * k + rng.rand() * 6)
    return x * .16 * env(len(t), min(.7, d * .3), 99, 1, min(1., d * .35))


def strings(m, d, rng, trem=0.):
    t = T(d)
    x = sum(saw(hz(m) * 2 ** (c / 1200), t, 12, rng.rand() * 6) for c in (-8, 0, 7))
    x = lp(x, 1500) * .25
    if trem:
        x *= .55 + .45 * np.sin(TAU * trem * t) ** 2
    return x * env(len(t), min(.25, d * .3), 99, 1, min(.4, d * .4))


def brass(m, d, rng):
    t = T(d)
    f = hz(m)
    b = np.minimum(1, t / .12)
    x = sum(np.sin(TAU * f * k * t) / k * b ** (k * .35) * np.exp(-k * .11) for k in range(1, 12) if f * k < 12000)
    return x * .42 * env(len(t), .05, 1.4, .55, .16)


def pluck(m, d, rng, bright=.5):
    """Karplus-Strong, one period at a time."""
    n = int(d * SR)
    p = max(2, int(round(SR / hz(m))))
    b = rng.uniform(-1, 1, p)
    for _ in range(int(3 - 2 * bright)):
        b = .5 * (b + np.roll(b, 1))
    out = np.zeros(n + p)
    for i in range(0, n, p):
        out[i:i + p] = b
        b = (.5 * (b + np.roll(b, 1))) * .996
    return out[:n] * env(n, .002, d * .5, 0, .05) * .7


def mallet(m, d, rng, wood=True):
    t = T(d)
    f = hz(m)
    if wood:
        x = np.sin(TAU * f * t) * np.exp(-t * 7) + .45 * np.sin(TAU * f * 3.93 * t) * np.exp(-t * 26) + .2 * np.sin(TAU * f * 9.2 * t) * np.exp(-t * 60)
        x[:200] += rng.uniform(-1, 1, 200) * np.linspace(.4, 0, 200)
    else:
        x = np.sin(TAU * f * t + 1.6 * np.exp(-t * 5) * np.sin(TAU * f * 3.5 * t)) * np.exp(-t * 2.3)
    return x * env(len(t), .001, 9, 1, .05) * .55


def bell(m, d, rng):
    t = T(d)
    f = hz(m)
    x = sum(a * np.sin(TAU * f * r * t + rng.rand() * 6) * np.exp(-t * k) for r, a, k in ((.5, .5, .7), (1, 1, 1.), (1.19, .5, 1.4), (1.5, .32, 1.9), (2, .5, 2.2), (2.74, .24, 3.6), (4.07, .14, 5)))
    return x * env(len(t), .002, 99, 1, .3) * .32


def reed(m, d, rng):
    """A low, nasal double reed for the Gut."""
    t = T(d)
    f = hz(m)
    ph = TAU * f * t + .04 * np.sin(TAU * 5.4 * t) * np.minimum(1, t * 3)
    x = sum(np.sin(ph * k) * g for k, g in ((1, .5), (2, .8), (3, 1), (4, .7), (5, .4), (6, .3), (7, .15)))
    return x * .2 * env(len(t), .03, .8, .6, .08)


def bass(m, d, rng):
    t = T(d)
    x = np.sin(TAU * hz(m) * t + .9 * np.exp(-t * 6) * np.sin(TAU * hz(m) * 2 * t)) + .25 * saw(hz(m), t, 5)
    return x * .55 * env(len(t), .008, d * .7, .25, .06)


def drone(m, d, rng):
    t = T(d)
    x = sum(saw(hz(m) * 2 ** (c / 1200), t, 9, rng.rand() * 6) * (.7 + .3 * np.sin(TAU * t * round(d * s) / d)) for c, s in ((-5, .07), (4, .11), (1202, .05)))
    return lp(x, 420) * .35


def drum(f0, d, rng, noise=.2, drop=2.2, k=9):
    t = T(d)
    f = f0 * (1 + drop * np.exp(-t * 32))
    x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t * k)
    nz = lp(rng.normal(0, 1, len(t)), 2200) * np.exp(-t * 40)
    return (x + noise * nz) * env(len(t), .001, 99, 1, .03)


def heartbeat(rng):
    a, b = drum(46, .5, rng, .05, 1.4, 8), drum(40, .5, rng, .04, 1.2, 9) * .75
    o = np.zeros(int(.9 * SR))
    o[:len(a)] += a
    k = int(.26 * SR)
    o[k:k + len(b)] += b
    return o


def hat(d, rng, f=6500):
    n = int(d * SR)
    return bp(rng.normal(0, 1, n), f, 2600) * np.exp(-np.arange(n) / SR * 34) * .8


def anvil(rng, m=79):
    t = T(1.1)
    return sum(a * np.sin(TAU * hz(m) * r * t) * np.exp(-t * k) for r, a, k in ((1, .7, 5), (1.48, .5, 7), (2.63, .5, 8), (3.9, .4, 12), (5.3, .3, 18))) * .5 + np.pad(rng.normal(0, .5, 300) * np.linspace(1, 0, 300), (0, len(t) - 300))


# ---------------------------------------------------------------- the tape
class Tape:
    def __init__(self, bpm, beats, seed=1):
        self.b = 60 / bpm
        self.n = int(round(beats * self.b * SR))
        self.x = np.zeros((self.n, 2))
        self.w = np.zeros((self.n, 2))
        self.r = np.random.RandomState(seed)

    def at(self, beat, s, g=1., pan=0., wet=.3):
        i = (int(round(beat * self.b * SR)) + np.arange(len(s))) % self.n
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        q = np.stack([s * l, s * r], 1) * g
        np.add.at(self.x, i, q * (1 - wet * .5))
        np.add.at(self.w, i, q * wet)

    def mix(self, room=2.4, dark=3600, peak=.85):
        """Circular convolution with a noise tail: the reverb wraps with the loop."""
        m = int(room * SR)
        t = np.arange(m) / SR
        out = self.x.copy()
        f = np.fft.rfftfreq(self.n, 1 / SR)
        for c in range(2):
            ir = np.zeros(self.n)
            ir[:min(m, self.n)] = (self.r.normal(0, 1, m) * np.exp(-t * 6.9 / room) * np.minimum(1, t / .02))[:self.n]
            H = np.fft.rfft(ir) / (1 + (f / dark) ** 2)
            H /= np.sqrt((np.abs(H) ** 2).mean()) + 1e-9
            out[:, c] += np.fft.irfft(np.fft.rfft(self.w[:, c]) * H, self.n) * .8
        out = out - out.mean(0)
        out = np.tanh(out / (np.percentile(np.abs(out), 99.7) + 1e-9) * .8)
        return out * peak


def scale_note(root, sc, deg):
    return root + sc[deg % len(sc)] + 12 * (deg // len(sc))


MODES = dict(aeolian=(0, 2, 3, 5, 7, 8, 10), dorian=(0, 2, 3, 5, 7, 9, 10), phrygian=(0, 1, 3, 5, 7, 8, 10), lydian=(0, 2, 4, 6, 7, 9, 11), harmonic=(0, 2, 3, 5, 7, 8, 11), locrian=(0, 1, 3, 5, 6, 8, 10))


def danger(bpm, bars, bpb, root, sc, prog, seed, hits, div=2, inst='strings'):
    """The shared idea of danger: pulse, ostinato, tremolo. Meter and hits differ per zone."""
    t = Tape(bpm, bars * bpb, seed)
    r = t.r
    for b in range(bars):
        d = prog[b % len(prog)]
        lo = scale_note(root - 12, sc, d)
        for i in range(int(bpb * div)):
            n = lo + (0, 12, 0, 7, 0, 12, 1, 7)[i % 8]
            t.at(b * bpb + i / div, bass(n if n < 58 else n - 12, t.b / div * .92, r), .6 if i % div == 0 else .4, 0, .12)
        for h, g in hits:
            t.at(b * bpb + h, drum(58, .6, r, .3), .95 * g, -.15, .35)
        for i in range(int(bpb * 2)):
            t.at(b * bpb + i / 2, hat(.12, r, 5200), .10 + .08 * (i % 2), .4, .3)
        ch = [scale_note(root + 12, sc, d + k) for k in (0, 2, 4)]
        for k, n in enumerate(ch):
            t.at(b * bpb, strings(n, bpb * t.b * 1.02, r, trem=2 / t.b), .17, (-.5, 0, .5)[k], .4)
        if b % 4 == 3:
            for i in range(4):
                t.at(b * bpb + bpb - 1 + i / 4, drum(84 - i * 6, .4, r, .4), .4 + i * .12, .3 - i * .2, .4)
    return t.mix(1.6, 3000)


def melody(t, inst, notes, root, sc, g, pan=0., wet=.45, oct=0, start=0.):
    """notes: (degree or None, beats)"""
    p = start
    for d, L in notes:
        if d is not None:
            t.at(p, inst(scale_note(root + 12 * oct, sc, d), L * t.b * 1.25 + .2, t.r), g * (.9 + t.r.rand() * .2), pan, wet)
        p += L
    return p


def camp():
    sc, root = MODES['dorian'], 50
    t = Tape(72, 64, 11)
    prog = [0, 0, 3, 0, 5, 3, 4, 0, 0, 2, 3, 0, 5, 6, 4, 0]
    for b, d in enumerate(prog):
        ch = [scale_note(root, sc, d + k) for k in (0, 4, 7, 9)]
        for i, k in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            t.at(b * 4 + i / 2 + t.r.rand() * .02, pluck(ch[k], 1.9, t.r, .3), .42 if i else .55, -.3 + k * .12, .35)
        t.at(b * 4, choir(scale_note(root - 12, sc, d), 4.6 * t.b, t.r, 'u'), .5, 0, .6)
        t.at(b * 4, choir(scale_note(root, sc, d + 4), 4.6 * t.b, t.r, 'o'), .22, .3, .6)
    A_ = [(7, 1.5), (8, .5), (9, 1), (7, 1), (4, 3), (None, 1), (7, 1), (9, 1), (10, 1), (9, 1), (7, 3), (None, 1)]
    B_ = [(11, 1.5), (10, .5), (9, 1), (7, 1), (8, 2), (9, 1), (8, 1), (7, 1), (6, 1), (4, 1), (3, 1), (4, 3), (None, 1)]
    p = melody(t, lambda m, d, r: pluck(m, d + .8, r, 1), A_, root, sc, .55, .25)
    p = melody(t, lambda m, d, r: pluck(m, d + .8, r, 1), B_, root, sc, .55, .25, start=p)
    p = melody(t, lambda m, d, r: bell(m + 12, d + 1.5, r), A_, root, sc, .3, -.2, .7, start=p)
    melody(t, lambda m, d, r: pluck(m, d + .8, r, 1), B_, root, sc, .55, .25, start=p)
    for _ in range(150):     # the fire
        t.at(t.r.rand() * 64, hat(.03 + t.r.rand() * .04, t.r, 2500 + t.r.rand() * 4000), .06 + t.r.rand() * .12, t.r.rand() * .8 - .4, .1)
    return t.mix(2.6), None


def ribs():
    sc, root = MODES['phrygian'], 49
    t = Tape(84, 64, 21)
    prog = [0, 0, 1, 0, 0, 5, 1, 0] * 2
    for b, d in enumerate(prog):
        for k, v, g in ((0, 'o', .5), (4, 'o', .34), (7, 'a', .2)):
            t.at(b * 4, choir(scale_note(root - (12 if k < 7 else 12), sc, d + k), 4.4 * t.b, t.r, v), g, (k - 4) * .1, .65)
        for i, k in enumerate((0, 4, 7, 4, 8, 7, 4, 2) if b % 2 == 0 else (0, 4, 7, 9, 8, 4, 2, 1)):
            if t.r.rand() < .9:
                t.at(b * 4 + i / 2, mallet(scale_note(root + 12, sc, d + k), .9, t.r), .34 if i % 4 else .46, .35 - i * .09, .4)
        t.at(b * 4, drum(50, .8, t.r, .1), .5, 0, .5)
        t.at(b * 4 + 2.5, mallet(root + 36, .3, t.r), .16, -.6, .6)
    melody(t, lambda m, d, r: choir(m, d, r, 'a'), [(None, 16), (7, 3), (8, 1), (7, 2), (5, 2), (4, 6), (None, 2), (None, 12), (9, 2), (8, 2), (7, 3), (5, 1), (4, 4), (1, 2), (0, 6)], root, sc, .5, .1, .75)
    return t.mix(3.4), danger(84, 16, 4, root, sc, prog, 22, [(0, 1), (.75, .6), (2, .9), (3.5, .6)])


def lungs():
    sc, root = MODES['lydian'], 53
    t = Tape(66, 48, 31)
    prog = [0, 1, 0, 4, 5, 1, 2, 1, 0, 1, 5, 4]
    for b, d in enumerate(prog):
        for k in (0, 4, 6, 9):
            t.at(b * 4, choir(scale_note(root - 12, sc, d + k), 4.8 * t.b, t.r, 'u' if k < 6 else 'o'), .3, (k - 5) * .14, .75)
        n = int(4 * t.b * SR)         # one breath a bar
        q = np.sin(np.linspace(0, np.pi, n // 2)) ** 1.5
        br = np.concatenate([q, q * .75, np.zeros(n - 2 * (n // 2))])
        nz = t.r.normal(0, 1, n)
        air = bp(nz, 700, 420) * np.concatenate([q, np.zeros(n - n // 2)]) + bp(nz, 420, 300) * np.concatenate([np.zeros(n // 2), q * .8, np.zeros(n - 2 * (n // 2))])
        t.at(b * 4, air, .8, np.sin(b) * .3, .5)
        for i in range(5):
            k = (9, 11, 13, 14, 16, 18)[t.r.randint(6)]
            t.at(b * 4 + i * .75 + .5, bell(scale_note(root, sc, d + k), 2.6, t.r), .10 + .05 * t.r.rand(), t.r.rand() * 1.6 - .8, .8)
    melody(t, lambda m, d, r: mallet(m, d + 1.6, r, False), [(None, 4), (11, 2), (9, 2), (10, 3), (7, 1), (8, 4), (None, 4), (12, 2), (11, 1), (9, 1), (8, 3), (6, 1), (7, 4), (None, 4), (9, 2), (10, 2), (11, 3), (8, 1), (7, 4)], root, sc, .4, 0, .8)
    return t.mix(4.2, 4600), danger(66, 12, 4, root, sc, prog, 32, [(0, 1), (1.5, .6), (3, .8)], 3)


def gut():
    sc, root = MODES['locrian'], 48
    t = Tape(96, 60, 41)
    prog = [0, 0, 3, 1, 0, 0, 5, 4, 3, 3, 1, 0]
    for b, d in enumerate(prog):        # five beats to the bar, digestion keeps its own time
        for i, k in enumerate((0, 4, 2, 0, 3)):
            t.at(b * 5 + i, reed(scale_note(root - 12, sc, d + k), t.b * .62, t.r), .5 if i in (0, 3) else .34, -.15, .25)
        for i in (.5, 1.5, 2.5, 4.5):
            t.at(b * 5 + i, pluck(scale_note(root + 12, sc, d + (0, 2, 4)[int(i * 3) % 3]), .5, t.r, .6), .26, .4, .3)
        t.at(b * 5, bass(scale_note(root - 24, sc, d), t.b * 2.6, t.r), .6, 0, .2)
        for _ in range(3):          # drips
            f = 300 + t.r.rand() * 700
            q = T(.16)
            t.at(b * 5 + t.r.rand() * 5, np.sin(TAU * np.cumsum(f * (1 + 6 * q)) / SR) * np.exp(-q * 32), .24, t.r.rand() * 1.4 - .7, .7)
        if b % 4 == 0:
            q = T(1.2)
            t.at(b * 5 + 3, np.sin(TAU * np.cumsum(50 + 26 * np.sin(q * 17) + 12 * np.sin(q * 41)) / SR) * np.sin(q / 1.2 * np.pi), .45, .2, .4)
    melody(t, reed, [(None, 5), (7, 1.5), (8, .5), (7, 1), (4, 2), (5, 1), (4, 1), (3, 3), (None, 5), (9, 1.5), (8, .5), (7, 1), (6, 2), (7, 5), (None, 5), (4, 1), (5, 1), (7, 3), (10, 2), (9, 1), (8, 2), (7, 5), (None, 5), (3, 2), (1, 1), (0, 2)], root, sc, .42, .15, .45)
    return t.mix(1.7, 2800), danger(96, 12, 5, root, sc, prog, 42, [(0, 1), (1.5, .6), (3, 1), (4, .5)])


def marrow():
    sc, root = MODES['aeolian'], 45
    t = Tape(104, 64, 51)
    prog = [0, 0, 5, 6, 0, 0, 3, 4, 5, 5, 6, 6, 3, 4, 0, 0]
    for b, d in enumerate(prog):
        for i in range(8):
            t.at(b * 4 + i / 2, bass(scale_note(root - 12, sc, d + (0, 0, 7, 0, 4, 0, 7, 4)[i]), t.b * .46, t.r), .5, 0, .12)
        for i, m in ((1, 79), (3, 79), (3.5, 86)):
            t.at(b * 4 + i, anvil(t.r, m), .16 if m == 79 else .10, .45 if m == 79 else -.45, .5)
        t.at(b * 4, drum(55, .5, t.r, .3), .7, 0, .3)
        t.at(b * 4 + 2, drum(62, .4, t.r, .3), .5, 0, .3)
        for k in (0, 4):
            t.at(b * 4, choir(scale_note(root, sc, d + k), 4.3 * t.b, t.r, 'o'), .3, (k - 2) * .15, .5)
        if b % 2 == 0:
            n = int(1.4 * SR)
            t.at(b * 4 + 2.5, bp(t.r.normal(0, 1, n), 1700, 1200) * np.linspace(0, 1, n) ** 2 * np.linspace(1, 0, n) ** .3, .22, -.4, .3)
    M_ = [(7, 1.5), (6, .5), (7, 1), (9, 1), (8, 3), (7, 1), (5, 1.5), (6, .5), (7, 2), (6, 4)]
    p = melody(t, brass, [(None, 16)] + M_, root, sc, .55, -.1, .45)
    melody(t, brass, [(9, 1.5), (8, .5), (9, 1), (11, 1), (10, 3), (9, 1), (8, 1.5), (7, .5), (6, 2), (8, 4), (5, 2), (6, 2), (8, 2), (6, 2), (7, 6), (None, 2)], root, sc, .55, -.1, .45, start=p)
    return t.mix(1.9, 4200), danger(104, 16, 4, root, sc, prog, 52, [(0, 1), (1, .5), (1.5, .8), (2.5, .6), (3, .9)], 4)


def heart():
    sc, root = MODES['harmonic'], 50
    t = Tape(76, 64, 61)
    prog = [0, 0, 3, 3, 5, 4, 0, 4, 0, 2, 3, 5, 3, 4, 0, 0]
    for b, d in enumerate(prog):
        for i in (0, 2):
            t.at(b * 4 + i, heartbeat(t.r), .95, 0, .25)
        for k, g in ((0, .3), (2, .2), (4, .24), (7, .15)):
            t.at(b * 4, strings(scale_note(root, sc, d + k), 4.2 * t.b, t.r), g, (k - 3) * .18, .5)
            t.at(b * 4, choir(scale_note(root, sc, d + k), 4.4 * t.b, t.r, 'a'), g * .8, (3 - k) * .15, .65)
        t.at(b * 4, bass(scale_note(root - 24, sc, d), 4 * t.b, t.r), .4, 0, .2)
        for i in range(8):
            t.at(b * 4 + i / 2, pluck(scale_note(root + 12, sc, d + (0, 2, 4, 7, 4, 2, 4, 2)[i]), 1., t.r, .7), .2, .5 - i * .1, .4)
    melody(t, lambda m, d, r: strings(m, d, r) * 1.2, [(None, 8), (9, 3), (8, 1), (7, 4), (6, 2), (7, 2), (8, 4), (7, 3), (6, 1), (4, 4), (None, 4), (11, 3), (10, 1), (9, 4), (8, 2), (9, 1), (8, 1), (7, 4), (6, 3), (8, 1), (7, 8)], root, sc, .6, .1, .55, 1)
    return t.mix(2.8), danger(76, 16, 4, root, sc, prog, 62, [(0, 1), (.5, .5), (2, 1), (2.5, .5), (3.5, .7)], 4)


def skull():
    sc, root = MODES['lydian'], 56
    t = Tape(58, 48, 71)
    prog = [0, 5, 1, 4, 0, 2, 5, 1, 3, 1, 4, 0]
    for b, d in enumerate(prog):
        t.at(b * 4, drone(scale_note(root - 24, sc, d), 4.4 * t.b, t.r) * env(int(4.4 * t.b * SR), 1, 99, 1, 1.2), .4, 0, .4)
        for k in (4, 6, 8, 11):
            t.at(b * 4 + t.r.rand() * .4, choir(scale_note(root - 12, sc, d + k), 4.4 * t.b, t.r, 'u'), .24, (k - 7) * .16, .8)
        s = bell(scale_note(root + 12, sc, d + 4), 3, t.r)[::-1]      # a thought arriving before it is had
        t.at(b * 4 + 1, s, .16, np.cos(b * 1.7) * .7, .8)
    box = lambda m, d, r: mallet(m + 12, 2.2, r, False) + .5 * mallet(m + 12.09, 2.2, r, False)
    N = [(7, 1), (9, 1), (11, 1), (10, 1), (8, 2), (7, 1), (None, 1), (6, 1), (8, 1), (10, 1), (9, 1), (7, 3), (None, 1)]
    p = 0
    for tr in (0, 2, -1):
        p = melody(t, box, [(None if a is None else a + tr, L) for a, L in N], root, sc, .34, -.15, .7, start=p)
    return t.mix(4.6, 5200), danger(58, 12, 4, root, sc, prog, 72, [(0, 1), (1.75, .5), (2.5, .8)], 3)


def boss():
    sc, root = MODES['harmonic'], 48
    t = Tape(140, 96, 81)
    prog = [0, 0, 5, 4, 0, 0, 3, 4, 5, 5, 6, 6, 3, 3, 4, 4, 0, 0, 5, 4, 3, 2, 4, 4]
    for b, d in enumerate(prog):
        for i in range(16):
            k = (0, 0, 7, 0, 0, 5, 0, 4, 0, 0, 7, 0, 8, 7, 5, 4)[i]
            t.at(b * 4 + i / 4, strings(scale_note(root, sc, d + k), t.b * .3, t.r), .40 if i % 4 == 0 else .27, -.3, .2)
        for i, g in ((0, 1), (.75, .6), (1.5, .8), (2.5, .7), (3, .9), (3.5, .6)):
            t.at(b * 4 + i, drum(54, .5, t.r, .4), g * .9, .1, .3)
        t.at(b * 4 + 1, drum(120, .25, t.r, 1.2, 1, 16), .45, -.2, .35)
        t.at(b * 4 + 3, drum(120, .25, t.r, 1.2, 1, 16), .45, .2, .35)
        for i in range(8):
            t.at(b * 4 + i / 2, hat(.09, t.r, 7000), .14, .5, .2)
            t.at(b * 4 + i / 2, bass(scale_note(root - 12, sc, d), t.b * .42, t.r), .5, 0, .1)
        st = (0, 1.5, 3) if b % 4 != 3 else (0, .75, 1.5, 2.25, 3)
        for k in (0, 2, 4, 7):
            for i in st:
                t.at(b * 4 + i, choir(scale_note(root, sc, d + k), t.b * 1.1, t.r, 'a'), .4, (k - 3) * .16, .45)
    M_ = [(7, 3), (8, 1), (9, 2), (7, 2), (9, 3), (8, 1), (8, 4), (7, 3), (8, 1), (9, 2), (11, 2), (10, 3), (9, 1), (8, 4)]
    p = melody(t, brass, M_, root, sc, .5, .1, .4)
    p = melody(t, brass, [(12, 4), (11, 2), (9, 2), (13, 4), (12, 2), (10, 2), (10, 4), (9, 2), (7, 2), (8, 4), (11, 4)], root, sc, .5, .1, .4, start=p)
    melody(t, brass, M_[:7] + [(10, 3), (9, 1), (8, 2), (9, 2), (11, 4), (8, 4)], root, sc, .5, .1, .4, start=p)
    return t.mix(1.7, 4200, .88), None


MUSIC = dict(camp=camp, ribs=ribs, lungs=lungs, gut=gut, marrow=marrow, heart=heart, skull=skull, boss=boss)


# ---------------------------------------------------------------- sound effects
def cat(*parts):
    """(offset seconds, signal) pairs laid over each other."""
    n = max(int(o * SR) + len(s) for o, s in parts)
    x = np.zeros(n)
    for o, s in parts:
        i = int(o * SR)
        x[i:i + len(s)] += s
    return x


def nz(d, r, f, w, k, a=.001):
    n = int(d * SR)
    return bp(r.normal(0, 1, n), f, w) * env(n, a, 1 / k, 0, .01) * 3


def sweep(d, f0, f1, k=0., shape='sin'):
    t = T(d)
    f = f0 * (f1 / f0) ** (t / d)
    p = TAU * np.cumsum(f) / SR
    x = np.sin(p) if shape == 'sin' else sum(np.sin(p * i) / i for i in range(1, 9))
    return x * np.exp(-t * k) * env(len(t), .003, 99, 1, .02)


def growl(d, f, r, k=0.):
    t = T(d)
    p = TAU * np.cumsum(f * (1 + .18 * np.sin(TAU * 5 * t)) * np.linspace(1.25, .7, len(t))) / SR
    x = sum(np.sin(p * i + r.rand() * 6) / i ** .7 for i in range(1, 16))
    x = np.tanh(x * (1 + .8 * np.sin(TAU * 31 * t))) * (1 + .6 * lp(r.normal(0, 1, len(t)), 60) * 4)
    return lp(x, 1500) * np.sin(np.linspace(0, np.pi, len(t))) ** .6 * np.exp(-t * k)


def sfx(r):
    ch = lambda ms, inst=bell, gap=.07, d=1.: cat(*[(i * gap, inst(m, d, r)) for i, m in enumerate(ms)])
    S = {}
    S['tap'] = (cat((0, mallet(76, .12, r) * .8), (0, nz(.03, r, 2600, 1200, 90) * .3)), .5)
    S['back'] = (cat((0, mallet(69, .12, r)), (.05, mallet(64, .14, r))), .5)
    S['tab'] = (cat((0, nz(.12, r, 1500, 900, 30) * .5), (.03, mallet(72, .2, r))), .5)
    S['buy'] = (cat((0, anvil(r, 84) * .4), (.07, anvil(r, 91) * .5), (.0, nz(.08, r, 3000, 1500, 50) * .4)), .6)
    S['deny'] = (cat((0, sweep(.12, 150, 120, 5, 'saw')), (.14, sweep(.18, 120, 90, 6, 'saw'))), .45)
    S['equip'] = (cat((0, nz(.12, r, 1100, 700, 26) * .7), (.09, anvil(r, 80) * .5), (.09, drum(110, .2, r, .4) * .5)), .65)
    S['pickup'] = (cat((0, nz(.07, r, 1800, 900, 45) * .5), (.02, sweep(.09, 330, 560, 12))), .5)
    S['drop'] = (cat((0, drum(130, .2, r, .5, 1, 22)), (0, nz(.06, r, 900, 500, 45) * .5)), .6)
    S['rotate'] = (nz(.13, r, 2300, 800, 24, .03), .4)
    S['coin'] = (cat((0, bell(96, .35, r)), (.045, bell(101, .5, r))), .45)
    S['sell'] = (cat(*[(i * .05 + r.rand() * .02, bell(93 + r.randint(9), .4, r) * (.5 + r.rand() * .5)) for i in range(9)]), .6)
    for i, ms in enumerate(([76], [76, 81], [76, 81, 85], [73, 80, 85, 88], [69, 76, 81, 85, 88], [64, 71, 76, 80, 83, 88, 92])):
        x = ch(ms, bell, .075, .7 + i * .28)
        if i >= 3:
            x = cat((0, x), (0, choir(ms[0] - 12, 1. + i * .28, r, 'a') * .8), (0, choir(ms[1] - 12, 1. + i * .28, r, 'a') * .6))
        if i == 5:
            x = cat((0, x), (0, drum(48, 1.2, r, .2, 2, 4) * 1.2), (.3, choir(ms[2] - 12, 2.2, r, 'a')))
        S[f'loot{i}'] = (x, .5 + i * .06)
    for i in range(2):
        S[f'swing{i}'] = (nz(.2, r, 900 + i * 350, 600, 14, .05), .4)
        S[f'hit{i}'] = (cat((0, drum(120 - i * 20, .2, r, 1.2, 1.4, 20)), (0, nz(.1, r, 1500 + i * 500, 1100, 34) * .8)), .7)
    S['crit'] = (cat((0, drum(80, .4, r, 1.3, 2.4, 10)), (0, nz(.2, r, 2800, 2000, 20)), (.01, anvil(r, 88) * .6)), .85)
    S['hurt'] = (cat((0, drum(95, .3, r, .7, 1, 12)), (0, nz(.16, r, 600, 380, 18)), (.01, sweep(.2, 230, 120, 9, 'saw') * .35)), .75)
    S['warn'] = (cat((0, strings(74, .45, r, 11)), (0, strings(75, .45, r, 11)), (0, sweep(.4, 300, 620, 1) * .25)), .6)
    S['brace'] = (cat((0, anvil(r, 67) * .5), (0, drum(90, .3, r, .6, 1, 14) * .7)), .6)
    S['parry'] = (cat((0, anvil(r, 86)), (.02, anvil(r, 93) * .8), (0, drum(70, .5, r, .5, 2, 9)), (.05, bell(88, 1.1, r) * .8)), .9)
    S['die'] = (cat((0, nz(.4, r, 700, 500, 9)), (0, sweep(.42, 260, 55, 5, 'saw') * .5), (.12, drum(70, .4, r, .6))), .65)
    S['roar'] = (cat((0, growl(1.7, 58, r)), (0, growl(1.7, 87, r) * .5), (0, drum(40, 1.2, r, .3, 1, 4))), .95)
    S['bossdie'] = (cat((0, growl(1.6, 70, r, 1)), (.2, drum(45, 1.4, r, .8, 2, 3)), (.7, drum(40, 1.6, r, .8, 2, 3)), (.9, ch([57, 64, 69, 73, 76], bell, .1, 2.4))), .95)
    S['heal'] = (cat((0, ch([69, 74, 78, 81], lambda m, d, q: mallet(m, d, q, False), .07, .9)), (0, nz(.6, r, 2500, 1400, 5, .2) * .25)), .6)
    S['skill'] = (cat((0, nz(.36, r, 1200, 900, 8, .08)), (.04, drum(75, .4, r, .8)), (.02, strings(57, .4, r) * .8)), .75)
    S['flare'] = (cat((0, nz(.6, r, 3200, 2200, 6, .02)), (0, bell(81, 1.2, r)), (0, sweep(.5, 200, 900, 3) * .5)), .7)
    S['spike'] = (cat(*[(i * .06, drum(150 + i * 40, .16, r, 1.4, 1, 22)) for i in range(4)], (0, nz(.4, r, 1900, 1200, 9))), .75)
    S['door'] = (cat((0, growl(.7, 44, r) * .5), (0, nz(.7, r, 380, 240, 4, .2) * .6), (.6, drum(55, .5, r, .5, 1, 9))), .7)
    S['step'] = (cat((0, drum(95, .09, r, .8, .6, 40)), (0, nz(.05, r, 700, 500, 60) * .4)), .28)
    S['stir'] = (cat((0, heartbeat(r)), (.05, choir(37, 1.6, r, 'u') * .7)), .95)
    S['level'] = (cat((0, ch([62, 66, 69, 74, 78, 81], brass, .08, .5) * .7), (.45, ch([74, 78, 81], choir, .0, 1.4)), (.45, bell(86, 1.8, r))), .75)
    S['chest'] = (cat((0, nz(.4, r, 500, 260, 6, .2) * .7), (.3, drum(85, .3, r, .6)), (.34, ch([74, 78, 81, 86], bell, .05, 1.1))), .7)
    S['shrine'] = (cat((0, ch([57, 64, 69, 76], choir, .05, 1.8)), (.1, bell(81, 2., r) * .7)), .7)
    S['fall'] = (cat((0, drum(50, 1.4, r, .4, 2, 3)), (.1, ch([64, 60, 57, 52], choir, .32, 1.3)), (.1, sweep(1.3, 220, 45, 1.4, 'saw') * .3)), .85)
    S['escape'] = (cat((0, ch([57, 64, 69, 73, 76], brass, .11, .7) * .7), (.5, ch([69, 73, 76, 81], bell, .04, 1.6))), .75)
    S['rebirth'] = (cat((0, heartbeat(r) * 1.4), (1., heartbeat(r) * 1.6), (1.7, drum(38, 2.4, r, .6, 3, 1.8) * 1.5), (1.7, ch([45, 52, 57, 61, 64, 69], choir, .06, 3.2)), (1.9, ch([69, 73, 76, 81, 85], bell, .16, 2.4))), .95)
    return S


def write(name, x, q):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = x[:, None]
    with tempfile.NamedTemporaryFile(suffix='.wav') as f:
        with wave.open(f.name, 'wb') as w:
            w.setnchannels(x.shape[1])
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f.name, '-c:a', 'libvorbis', '-q:a', str(q), f'{OUT}/{name}.ogg'], check=True)


def one(n):
    if n == 'sfx':
        rep = []
        for i, (k, (x, g)) in enumerate(sfx(np.random.RandomState(5)).items()):
            x = x / (np.abs(x).max() + 1e-9) * g
            write('sfx/' + k, x, 3)
            rep.append(f'{k} {len(x) / SR:.2f}s')
        return 'sfx: ' + ', '.join(rep)
    a, b = MUSIC[n]()
    write(f'music/{n}', a, 3)
    s = f'{n}: {len(a) / SR:.1f}s rms {np.sqrt((a ** 2).mean()):.3f} seam {np.abs(a[0] - a[-1]).max():.3f} (typical step {np.abs(np.diff(a, axis=0)).max():.3f})'
    if b is not None:
        assert len(a) == len(b), (n, len(a), len(b))
        write(f'music/{n}_danger', b, 2)
        s += f' danger rms {np.sqrt((b ** 2).mean()):.3f}'
    X = np.abs(np.fft.rfft(a.mean(1))) ** 2
    f = np.fft.rfftfreq(len(a), 1 / SR)
    return s + f' centroid {(X * f).sum() / X.sum():.0f}Hz'


if __name__ == '__main__':
    for d in ('music', 'sfx'):
        os.makedirs(f'{OUT}/{d}', exist_ok=True)
    with Pool() as p:
        for s in p.imap_unordered(one, ['boss', 'marrow', 'heart', 'gut', 'ribs', 'lungs', 'skull', 'camp', 'sfx']):
            print(s, flush=True)
