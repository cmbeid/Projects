"""A tiny signed-distance sculpting renderer that outputs pixel art.

Shapes are posed in pixel units (x right, y up, z toward the viewer), ray-marched
straight on at one ray per pixel, lit, then quantized to a hand-picked colour ramp
per material with ordered dithering, a rim light, inner contour lines and an outline.
"""
import numpy as np
from PIL import Image

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*hs):
    return np.array([rgb(h) for h in hs], float)


class Mat:
    def __init__(self, r, spec=0.0, gloss=12, bump=0.0, scale=0.35, glow=0.0, rim=1.0, vein=0.0, flat=0.0, stripe=None):
        self.r, self.spec, self.gloss, self.bump, self.scale = r, spec, gloss, bump, scale
        self.glow, self.rim, self.vein, self.flat, self.stripe = glow, rim, vein, flat, stripe


# ---- palette: every ramp runs dark to light and shifts hue as it goes
M = {
    'bone': Mat(ramp('2a1a24', '4b2f36', '7a5449', 'a88264', 'd0b48a', 'ecdcb4', 'fff6dc'), .25, 14, .16, .5),
    'oldbone': Mat(ramp('1f1720', '3a2a32', '5d463f', '836a55', 'a89272', 'cdbd96', 'ebe2c0'), .15, 10, .26, .6),
    'gold': Mat(ramp('3a1520', '6b2a1c', 'a3541b', 'd58a24', 'f6c041', 'ffe88a', 'fffbdc'), .8, 18, .05, .4),
    'brass': Mat(ramp('24141f', '49262a', '754528', 'a06d30', 'c99c49', 'e8cd7c', 'fff3c0'), .5, 14, .12, .5),
    'flesh': Mat(ramp('2b0b1d', '551429', '8a2236', 'ba3d44', 'dc6a5c', 'f2a085', 'ffd6b8'), .45, 16, .14, .4, vein=.25),
    'paleflesh': Mat(ramp('2d1826', '573142', '87505a', 'b57d78', 'd8a898', 'eecdb6', 'fff0dc'), .3, 14, .12, .4, vein=.25),
    'gore': Mat(ramp('1a0514', '3a0a1e', '6b1024', '9c1c2b', 'cb3436', 'ee6650', 'ffb08a'), .7, 22, .16, .5),
    'cloth': Mat(ramp('120c1c', '221629', '382239', '53334a', '74495a', '99666a', 'c08d80'), 0, 8, .10, .7),
    'redcloth': Mat(ramp('19081a', '360d24', '5e142c', '8b2233', 'b53a3a', 'd86549', 'f3a06a'), 0, 8, .10, .7),
    'leather': Mat(ramp('170d17', '2e1a22', '4b2c2a', '6e4433', '94623f', 'ba8a55', 'dcb87c'), .18, 10, .14, .7),
    'steel': Mat(ramp('10121f', '222a3d', '3b4b60', '5d7486', '8aa3ab', 'bfd3cd', 'f4fff2'), .8, 20, .05, .4),
    'darksteel': Mat(ramp('0c0a16', '1a1829', '2d2c42', '48495f', '6a6f82', '97a0a8', 'd2dcd6'), .6, 18, .08, .5),
    'teal': Mat(ramp('08131f', '0d2a38', '12484f', '1f6f68', '3b9c84', '78cba0', 'd0f6cc'), .4, 14, .12, .4, vein=.2),
    'lung': Mat(ramp('1c1230', '3a2148', '643660', '935578', 'c17f92', 'e4b3b0', 'fde6d8'), .35, 14, .14, .4, vein=.3),
    'bile': Mat(ramp('101610', '22301a', '3e5220', '657c25', '96a832', 'cbd456', 'f7f7a2'), .7, 20, .14, .4),
    'marrow': Mat(ramp('200818', '481224', '7d2626', 'b34a28', 'de7f33', 'f8b95a', 'fff0ae'), .4, 14, .14, .4),
    'violet': Mat(ramp('120a24', '261545', '43246c', '683b97', '955fc0', 'c393e0', 'f2d2fb'), .5, 16, .10, .4, vein=.2),
    'mind': Mat(ramp('1c1236', '35245c', '574186', '8066ac', 'ab93ca', 'd4c2e4', 'fcf1fb'), .45, 16, .16, .4, vein=.25),
    'hair': Mat(ramp('100a14', '1e121e', '321e2b', '4b2f38', '6a464a', '8d6560', 'b58f80'), .2, 9, .2, .9),
    'wood': Mat(ramp('180d12', '2f1a1c', '4d2c25', '704330', '94613f', 'b98757', 'dcb581'), 0, 8, .2, .8),
    'glass': Mat(ramp('0b1a2c', '143650', '1f5a78', '3a8aa0', '71bcc0', 'b6e6d8', 'f8fff4'), 1., 26, 0, .4),
    'ruby': Mat(ramp('2a0418', '560a26', '8f1230', 'c8243a', 'f0504c', 'ff927a', 'ffe2cc'), 1., 26, 0, .4),
    'emerald': Mat(ramp('041a1c', '08372e', '0f5f43', '1f8f55', '4bc069', '97e58a', 'eaffce'), 1., 26, 0, .4),
    'amethyst': Mat(ramp('180730', '32105a', '561f8a', '8238b8', 'b162dc', 'd99cf2', 'fbe4ff'), 1., 26, 0, .4),
    'pearl': Mat(ramp('332b46', '5e5472', '8f86a0', 'bcb6c4', 'dcdadd', 'f3f2ec', 'ffffff'), .6, 16, 0, .4),
    'black': Mat(ramp('07050c', '0d0914', '15101f', '21192d', '32283f', '4a3d56', '6d5d74'), .4, 14, .06, .5),
    'ink': Mat(ramp('05030a', '07050c', '0a0710', '0e0a16', '140e1e', '1c1428', '281e36'), 0, 8, 0, .5, rim=0),
    'paper': Mat(ramp('3a2630', '6b4a45', '9d7a5e', 'c8a97c', 'e4cf9f', 'f6e9c4', 'fffbe6'), 0, 8, .08, .8),
    # glowing materials ignore lighting for the most part
    'ichor': Mat(ramp('b5521b', 'e08a26', 'ffbe3d', 'ffdc6a', 'fff0a0', 'fffad2', 'ffffff'), .4, 14, .08, .4, glow=.55, rim=0),
    'ember': Mat(ramp('8a1a1c', 'c4331f', 'f06426', 'ff9a3c', 'ffc862', 'ffeaa0', 'fffbe0'), 0, 8, .06, .4, glow=.6, rim=0),
    'soul': Mat(ramp('126a78', '1e9a98', '3cc9ae', '79ebc0', 'b4fad4', 'e2ffea', 'ffffff'), 0, 8, .06, .4, glow=.6, rim=0),
    'acid': Mat(ramp('4d8a12', '78b81a', 'a8e02c', 'cff65a', 'eaff95', 'f8ffcc', 'ffffff'), 0, 8, .06, .4, glow=.6, rim=0),
    'pink': Mat(ramp('8a1c6a', 'c03488', 'ea5ca6', 'ff8ec2', 'ffbcd8', 'ffe0ec', 'ffffff'), 0, 8, .06, .4, glow=.6, rim=0),
    'white': Mat(ramp('b0a0c0', 'd0c4d8', 'e8e0ea', 'f6f0f4', 'ffffff', 'ffffff', 'ffffff'), 0, 8, 0, .4, glow=.7, rim=0),
}


def v(*a):
    return np.array(a, float)


def _hash(ix, iy, iz):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise3(p):
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz)
    return r


class Prim:
    __slots__ = ('fn', 'mat', 'k', 'op', 'anchor', 'c', 'r')

    def __init__(s, fn, mat, k, op, anchor, c, r):
        s.fn, s.mat, s.k, s.op, s.anchor, s.c, s.r = fn, mat, k, op, anchor, c, r


class Sculpt:
    """A pile of primitives. k > 0 melts a shape into whatever came before it."""

    def __init__(self):
        self.p = []
        self.px = []  # hand-placed pixels: (x, y, colour)

    def _add(self, fn, mat, k, op, anchor, r):
        self.p.append(Prim(fn, mat, k, op, np.array(anchor, float), np.array(anchor, float), r))
        return self

    def ball(self, c, r, mat, k=0, op='+', rot=0):
        c = v(*c)
        r = v(r, r, r) if np.isscalar(r) else v(*r)
        cs, sn = np.cos(-rot), np.sin(-rot)
        mn = r.min()

        def fn(P):
            q = P - c
            if rot:
                q = np.stack([q[:, 0] * cs - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * cs, q[:, 2]], 1)
            k0 = np.sqrt(((q / r) ** 2).sum(1))
            k1 = np.sqrt(((q / (r * r)) ** 2).sum(1)) + 1e-9
            return np.where(k0 < 1e-3, -mn, k0 * (k0 - 1) / k1)
        return self._add(fn, mat, k, op, c, r.max())

    def limb(self, a, b, ra, rb, mat, k=0, op='+'):
        a, b = v(*a), v(*b)
        ba = b - a
        L = max((ba @ ba), 1e-6)

        def fn(P):
            t = np.clip(((P - a) @ ba) / L, 0, 1)
            q = P - a - t[:, None] * ba
            return np.sqrt((q * q).sum(1)) - (ra + (rb - ra) * t)
        s = self._add(fn, mat, k, op, a, 0)
        s.p[-1].c = (a + b) / 2
        s.p[-1].r = np.sqrt(L) / 2 + max(ra, rb)
        return s

    def chain(self, pts, rs, mat, k=0):
        for i in range(len(pts) - 1):
            ra = rs[i] if not np.isscalar(rs) else rs
            rb = rs[i + 1] if not np.isscalar(rs) else rs
            self.limb(pts[i], pts[i + 1], ra, rb, mat, k)
        return self

    def curve(self, pts, rs, mat, k=0, sub=4):
        """A chain, rounded off with a Catmull-Rom spline."""
        n = len(pts)
        rs = [rs] * n if np.isscalar(rs) else rs
        q = np.array([(*p, r) for p, r in zip(pts, rs)], float)
        q = np.vstack([q[0] * 2 - q[1], q, q[-1] * 2 - q[-2]])
        o = []
        for i in range(1, n):
            a, b, c, d = q[i - 1:i + 3]
            for t in np.arange(sub) / sub:
                o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        o.append(q[-2])
        return self.chain([p[:3] for p in o], [max(.3, p[3]) for p in o], mat, k)

    def box(self, c, h, mat, rot=0, yaw=0, rnd=1., k=0, op='+'):
        c, h = v(*c), v(*h)
        cs, sn = np.cos(-rot), np.sin(-rot)
        cy, sy = np.cos(-yaw), np.sin(-yaw)

        def fn(P):
            q = P - c
            x, y, z = q[:, 0] * cs - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * cs, q[:, 2]
            x, z = x * cy + z * sy, -x * sy + z * cy
            d = np.stack([np.abs(x) - h[0] + rnd, np.abs(y) - h[1] + rnd, np.abs(z) - h[2] + rnd], 1)
            return np.sqrt((np.maximum(d, 0) ** 2).sum(1)) + np.minimum(d.max(1), 0) - rnd
        return self._add(fn, mat, k, op, c, np.sqrt(h @ h))

    def poly(self, pts, z, h, mat, k=0, op='+', bevel=1.5):
        """Extruded 2D polygon with a bevelled edge: blades, cloth, wings, plates."""
        pts = np.array(pts, float)
        n = len(pts)
        c = v(*pts.mean(0), z)

        def fn(P):
            q = P[:, :2]
            d = ((q - pts[0]) ** 2).sum(1)
            s = np.ones(len(q))
            j = n - 1
            for i in range(n):
                e = pts[j] - pts[i]
                w = q - pts[i]
                b = w - e * np.clip((w @ e) / max(e @ e, 1e-9), 0, 1)[:, None]
                d = np.minimum(d, (b * b).sum(1))
                c1 = q[:, 1] >= pts[i][1]
                c2 = q[:, 1] < pts[j][1]
                c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
                s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
                j = i
            d2 = s * np.sqrt(d)
            dz = np.abs(P[:, 2] - z) - h
            flat = np.maximum(d2, dz)
            return np.maximum(flat, (d2 + dz + bevel) * .7071) if bevel else flat
        return self._add(fn, mat, k, op, c, np.abs(pts - pts.mean(0)).max() * 1.5 + h)

    def ring(self, c, R, r, mat, k=0, tilt=0., rot=0, squash=1., op='+'):
        """Torus facing the viewer; tilt leans it back so it reads as a hoop."""
        c = v(*c)
        ct, st = np.cos(tilt), np.sin(tilt)
        cs, sn = np.cos(-rot), np.sin(-rot)

        def fn(P):
            q = P - c
            x, y, z = q[:, 0] * cs - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * cs, q[:, 2]
            y, z = y * ct - z * st, y * st + z * ct
            y = y / squash
            a = np.sqrt(x * x + y * y) - R
            return np.sqrt(a * a + z * z) - r
        return self._add(fn, mat, k, op, c, R + r)

    def dot(self, x, y, col):
        self.px.append((x, y, col))
        return self

    def dist(self, P, want=False):
        d = np.full(len(P), 1e3)
        m = np.zeros(len(P), int)
        for i, p in enumerate(self.p):
            di = p.fn(P)
            if p.op == '-':
                nd = np.maximum(d, -di)
                if p.k:
                    h = np.clip(.5 - .5 * (d + di) / p.k, 0, 1)
                    nd = d + (-di - d) * h + p.k * h * (1 - h)
                if want and p.mat:
                    m = np.where(-di > d - .8, i, m)
                d = nd
            else:
                if want:
                    m = np.where(di < d, i, m)
                if p.k:
                    h = np.clip(.5 + .5 * (d - di) / p.k, 0, 1)
                    d = d + (di - d) * h - p.k * h * (1 - h)
                else:
                    d = np.minimum(d, di)
        return (d, m) if want else d

    def render(self, w, h, ox=None, oy=6, rimcol='ff9a5a', rimdir=(.75, .35), key=(-.5, .72, .62), outline='0b0610',
               zr=60, steps=34, ambient=.20, dither=.9, innerline=3.2, zoom=1.):
        """ox, oy: where the model's origin lands, measured from the left and bottom edge."""
        ox = w / 2 if ox is None else ox
        X, Y = np.meshgrid((np.arange(w) + .5 - ox) / zoom, (h - np.arange(h) - .5 - oy) / zoom)
        P = np.stack([X.ravel(), Y.ravel(), np.full(w * h, float(zr))], 1)
        # only march rays that can touch something
        act = np.zeros(w * h, bool)
        for p in self.p:
            if p.op == '+':
                act |= (np.abs(P[:, 0] - p.c[0]) < p.r + p.k + 2) & (np.abs(P[:, 1] - p.c[1]) < p.r + p.k + 2)
        hit = np.zeros(w * h, bool)
        idx = np.nonzero(act)[0]
        for _ in range(steps):
            if not len(idx):
                break
            d = self.dist(P[idx])
            P[idx, 2] -= np.clip(d * .92, .06, None)
            done = d < .22
            hit[idx[done]] = True
            idx = idx[~done & (P[idx, 2] > -zr)]
        out = np.zeros((w * h, 4), np.uint8)
        H = np.nonzero(hit)[0]
        if len(H) == 0:
            return Image.fromarray(out.reshape(h, w, 4))
        S = P[H]
        _, mid = self.dist(S, True)
        e = .6
        n = np.zeros_like(S)
        for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            s = np.array(s, float)
            n += s * self.dist(S + s * e)[:, None]
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        ao = np.ones(len(S))
        for r, amt in ((2.5, .5), (6., .5)):
            ao -= amt * np.clip((r - self.dist(S + n * r)) / r, 0, 1)
        ao = np.clip(ao, .15, 1)
        K = v(*key)
        K /= np.linalg.norm(K)
        diff = np.clip((n @ K) * .85 + .15, 0, 1)
        hv = K + v(0, 0, 1)
        hv /= np.linalg.norm(hv)
        sp = np.clip(n @ hv, 0, 1)
        gx, gy = H % w, H // w
        bay = BAYER[gy % 4, gx % 4]
        rd = v(rimdir[0], rimdir[1], -.35)
        rd /= np.linalg.norm(rd)
        rimv = np.clip(n @ rd, 0, 1) * np.clip(1.15 - n[:, 2], 0, 1)
        col = np.zeros((len(S), 3))
        rc = np.array(rgb(rimcol), float)
        for i in np.unique(mid):
            s = mid == i
            p = self.p[i]
            m = M[p.mat] if p.mat else M['ink']
            val = ambient + .82 * diff[s] * ao[s] + m.spec * .55 * sp[s] ** m.gloss - (1 - ao[s]) * .12
            if m.bump or m.vein:
                q = (S[s] - p.anchor)
                if m.bump:
                    nz = noise3(q * m.scale + 50 + i * 7) * .65 + noise3(q * m.scale * 2.3 + 90) * .35
                    val = val + (nz - .5) * 2 * m.bump
                if m.vein:
                    vn = np.abs(noise3(q * m.scale * .62 + 20) - .5)
                    val = val - np.where(vn < .045, m.vein, 0)
            if m.glow:
                val = val * (1 - m.glow) + m.glow * (.16 + .66 * np.clip(n[:, 2][s], 0, 1) ** 1.5)
            k = len(m.r)
            lv = np.clip(np.floor(val * k * .93 + bay[s] * dither * .55), 0, k - 1).astype(int)
            c = m.r[lv]
            if m.rim:
                rr = rimv[s] * m.rim + bay[s] * .12
                c = np.where((rr > .62)[:, None], rc * .8 + c * .2, np.where((rr > .44)[:, None], c * .55 + rc * .45, c))
            col[s] = c
        # depth buffer for contour lines
        Z = np.full(w * h, -1e3)
        Z[H] = S[:, 2]
        Z = Z.reshape(h, w)
        img = np.zeros((h, w, 3))
        img[gy, gx] = col
        A = np.zeros((h, w), bool)
        A[gy, gx] = True
        if innerline:
            nb = np.full((h, w), -1e3)
            nb[1:] = np.maximum(nb[1:], Z[:-1])
            nb[:-1] = np.maximum(nb[:-1], Z[1:])
            nb[:, 1:] = np.maximum(nb[:, 1:], Z[:, :-1])
            nb[:, :-1] = np.maximum(nb[:, :-1], Z[:, 1:])
            ln = A & (nb - Z > innerline / zoom)
            img[ln] = img[ln] * .42 + np.array(rgb(outline)) * .35
        o = np.zeros((h, w), bool)
        o[1:] |= A[:-1]
        o[:-1] |= A[1:]
        o[:, 1:] |= A[:, :-1]
        o[:, :-1] |= A[:, 1:]
        o &= ~A
        img[o] = rgb(outline)
        for x, y, c in self.px:
            px, py = int(np.floor(x * zoom + ox)), int(np.floor(h - 1 - (y * zoom + oy) + .5))
            if 0 <= px < w and 0 <= py < h:
                img[py, px] = rgb(c)
                A[py, px] = True
        res = np.zeros((h, w, 4), np.uint8)
        res[..., :3] = np.clip(img, 0, 255)
        res[..., 3] = np.where(A | o, 255, 0)
        return Image.fromarray(res)


def rotp(p, a, c=(0, 0)):
    x, y = p[0] - c[0], p[1] - c[1]
    r = (x * np.cos(a) - y * np.sin(a) + c[0], x * np.sin(a) + y * np.cos(a) + c[1])
    return r if len(p) == 2 else (*r, p[2])


def joint(a, b, l1, l2, bend=1):
    """Two-bone IK in the picture plane; returns the elbow."""
    a, b = v(*a), v(*b)
    d = b - a
    L = np.hypot(d[0], d[1])
    L = min(max(L, 1e-3), l1 + l2 - .01)
    ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1)
    ang = np.arctan2(d[1], d[0]) + bend * np.arccos(ca)
    return (a[0] + l1 * np.cos(ang), a[1] + l1 * np.sin(ang), (a[2] + b[2]) / 2)


def sheet(imgs, cols, zoom=4, bg=(38, 26, 40)):
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    rows = -(-len(imgs) // cols)
    o = Image.new('RGB', (cols * w, rows * h), bg)
    for i, im in enumerate(imgs):
        o.paste(im, ((i % cols) * w, (i // cols) * h + h - im.height), im)
    return o.resize((o.width * zoom, o.height * zoom), 0)
