import * as THREE from 'three';
import type { GunBase, Slot } from './loot';

/** A coloured block: centre x, bottom y, centre z, width, height, depth, colour, optional glow. */
export type Box = [number, number, number, number, number, number, string, number?];

const tint = new THREE.Color();
const FACES: [number[], number[][]][] = [
  [[1, 0, 0], [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]]],
  [[0, 1, 0], [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]]],
  [[0, 0, 1], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]],
  [[-1, 0, 0], [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]]],
  [[0, 0, -1], [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]]],
  [[0, -1, 0], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]],
];

/** Merges blocks into one vertex-coloured geometry, so a whole model or level is one draw call. */
export class Builder {
  private p: number[] = []; private n: number[] = []; private c: number[] = []; private i: number[] = [];
  /** `faces` 3 keeps only the sides the fixed camera can see; 6 is for things that turn. */
  box([x, y, z, w, h, d, hex, glow = 1]: Box, faces = 6) {
    tint.set(hex).multiplyScalar(glow);
    for (let f = 0; f < faces; f++) {
      const [nn, vs] = FACES[f]!, at = this.p.length / 3;
      for (const v of vs) {
        this.p.push(x + (v[0]! - 0.5) * w, y + v[1]! * h, z + (v[2]! - 0.5) * d);
        this.n.push(nn[0]!, nn[1]!, nn[2]!);
        this.c.push(tint.r, tint.g, tint.b);
      }
      this.i.push(at, at + 1, at + 2, at, at + 2, at + 3);
    }
    return this;
  }
  top(x: number, y: number, z: number, hex: string, shade = 1) {
    tint.set(hex).multiplyScalar(shade);
    const at = this.p.length / 3;
    for (const v of FACES[1]![1]) {
      this.p.push(x + v[0]! - 0.5, y, z + v[2]! - 0.5); this.n.push(0, 1, 0); this.c.push(tint.r, tint.g, tint.b);
    }
    this.i.push(at, at + 1, at + 2, at, at + 2, at + 3);
  }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setIndex(this.i);
    return g;
  }
}
export const geo = (boxes: Box[]) => { const b = new Builder(); for (const x of boxes) b.box(x); return b.build(); };

// Every model faces +z.
export const HERO = {
  body: [
    [0, 0.42, 0, 0.5, 0.46, 0.34, '#f2b022'], [0, 0.42, 0, 0.53, 0.09, 0.37, '#39404f'],
    [0, 0.5, 0.18, 0.1, 0.34, 0.03, '#d4452f'], [0, 0.6, -0.24, 0.36, 0.3, 0.16, '#8a3b2b'],
    [0, 0.88, 0, 0.38, 0.34, 0.36, '#d99a6c'], [0, 1.1, -0.02, 0.44, 0.16, 0.42, '#d4452f'],
    [0, 1.1, 0.28, 0.4, 0.05, 0.2, '#a8321f'], [0, 1.16, 0.2, 0.14, 0.08, 0.04, '#fff3d6', 1.4],
    [0.1, 0.98, 0.185, 0.06, 0.09, 0.02, '#231a22'], [-0.1, 0.98, 0.185, 0.06, 0.09, 0.02, '#231a22'],
    [-0.3, 0.5, 0.12, 0.13, 0.15, 0.38, '#d99722'], [0.3, 0.5, 0.14, 0.13, 0.15, 0.42, '#d99722'],
  ] as Box[],
  leg: [[0, -0.34, 0, 0.18, 0.36, 0.2, '#39404f'], [0, -0.42, 0.04, 0.2, 0.12, 0.3, '#fff3d6']] as Box[],
};

export const GUN_MODEL: Record<GunBase, Box[]> = {
  stapler: [[0, 0, 0.1, 0.12, 0.08, 0.6, '#3c4557'], [0, 0.1, 0.08, 0.14, 0.12, 0.58, '#e2402c'], [0, 0.22, 0, 0.1, 0.05, 0.34, '#ff7a5c'], [0, 0.04, 0.42, 0.1, 0.1, 0.06, '#dfe6ea']],
  receipt: [[0, 0, 0.08, 0.24, 0.24, 0.44, '#566378'], [0, 0.24, 0, 0.2, 0.14, 0.2, '#fff6e0'], [0, 0.08, 0.38, 0.16, 0.05, 0.22, '#fff6e0'], [0.06, 0.24, 0.2, 0.08, 0.04, 0.08, '#4be07a', 2]],
  popcorn: [[0, 0, 0.02, 0.28, 0.28, 0.34, '#d63a34'], [0, 0.02, 0.1, 0.3, 0.26, 0.08, '#fff3d6'], [0, 0.28, 0, 0.24, 0.1, 0.24, '#ffd968'], [0, 0.05, 0.38, 0.2, 0.18, 0.34, '#c9cfd4'], [0, 0.03, 0.56, 0.26, 0.22, 0.06, '#8b949c']],
  scanner: [[0, 0.02, 0.12, 0.14, 0.14, 0.7, '#2c3340'], [0, 0.16, 0, 0.1, 0.1, 0.3, '#45b6ff'], [0, 0.04, 0.5, 0.2, 0.18, 0.1, '#dfe6ea'], [0, 0.07, 0.56, 0.14, 0.1, 0.04, '#ff3b4e', 3], [0, -0.12, -0.06, 0.1, 0.16, 0.12, '#2c3340']],
  gumball: [[0, 0, 0, 0.24, 0.1, 0.3, '#c92f4c'], [0, 0.1, 0, 0.3, 0.26, 0.3, '#a9ecf5'], [0.05, 0.14, 0.06, 0.12, 0.12, 0.12, '#ff6fb5'], [-0.06, 0.2, -0.04, 0.12, 0.12, 0.12, '#ffc530'], [0, 0.36, 0, 0.2, 0.06, 0.2, '#c92f4c'], [0, 0.04, 0.34, 0.16, 0.16, 0.4, '#c92f4c'], [0, 0.02, 0.54, 0.22, 0.2, 0.06, '#fff3d6']],
};
const VEST_ICON: Box[] = [[0, 0, 0, 0.1, 0.5, 0.44, '#f2b022'], [0, 0.34, 0.27, 0.1, 0.2, 0.14, '#d99722'], [0, 0.34, -0.27, 0.1, 0.2, 0.14, '#d99722'], [0.1, 0, 0, 0.1, 0.44, 0.06, '#39404f'], [0.1, 0.14, 0, 0.05, 0.07, 0.44, '#fff3d6']];
const SHOE_ICON: Box[] = [[0, 0, 0, 0.1, 0.1, 0.66, '#fff3d6'], [0, 0.1, -0.04, 0.1, 0.16, 0.56, '#33b6a6'], [0, 0.24, -0.18, 0.1, 0.16, 0.28, '#33b6a6'], [0.1, 0.16, 0.04, 0.1, 0.06, 0.2, '#ff6b57'], [0, 0.1, 0.26, 0.11, 0.1, 0.12, '#fff3d6']];

const icons = new Map<string, string>();
/** Item pictures are side views of the same blocks the 3D models use. */
export function icon(slot: Slot, base: string): string {
  const key = slot === 'gun' ? base : slot;
  let url = icons.get(key);
  if (!url) {
    const boxes = slot === 'gun' ? GUN_MODEL[base as GunBase] : slot === 'vest' ? VEST_ICON : SHOE_ICON;
    const c = document.createElement('canvas');
    c.width = 26; c.height = 20;
    const g = c.getContext('2d')!, z0 = Math.min(...boxes.map((b) => b[2] - b[5] / 2)), z1 = Math.max(...boxes.map((b) => b[2] + b[5] / 2));
    const y0 = Math.min(...boxes.map((b) => b[1])), y1 = Math.max(...boxes.map((b) => b[1] + b[4]));
    const s = Math.min(22 / (z1 - z0), 16 / (y1 - y0)), ox = (26 - (z1 - z0) * s) / 2, oy = (20 - (y1 - y0) * s) / 2;
    const rects = [...boxes].sort((a, b) => a[0] + a[3] / 2 - b[0] - b[3] / 2).map((b) => ({
      x: Math.round(ox + (b[2] - b[5] / 2 - z0) * s), y: Math.round(oy + (y1 - b[1] - b[4]) * s),
      w: Math.max(1, Math.round(b[5] * s)), h: Math.max(1, Math.round(b[4] * s)), c: b[6],
    }));
    g.fillStyle = '#17242b';
    for (const r of rects) g.fillRect(r.x - 1, r.y - 1, r.w + 2, r.h + 2);
    for (const r of rects) {
      g.fillStyle = r.c; g.fillRect(r.x, r.y, r.w, r.h);
      g.fillStyle = 'rgba(255,255,255,.3)'; g.fillRect(r.x, r.y, r.w, 1);
      if (r.h > 2) { g.fillStyle = 'rgba(20,10,40,.25)'; g.fillRect(r.x, r.y + r.h - 1, r.w, 1); }
    }
    url = c.toDataURL();
    icons.set(key, url);
  }
  return url;
}

export type EnemyKind = 'buffer' | 'dummy' | 'cart' | 'drone' | 'vendor' | 'claw';
export const ENEMY_MODEL: Record<EnemyKind, Box[]> = {
  // Floor buffer: a low disc of brushes with one angry eye and a handle.
  buffer: [
    [0, 0.02, 0, 0.86, 0.12, 0.86, '#e9e2d0'], [0, 0.12, 0, 0.74, 0.3, 0.74, '#2aa79a'], [0, 0.42, 0, 0.5, 0.16, 0.5, '#1b7d77'],
    [0, 0.2, 0.37, 0.44, 0.14, 0.04, '#1a2226'], [0, 0.22, 0.395, 0.2, 0.1, 0.03, '#ff4a3a', 4],
    [0.16, 0.5, -0.3, 0.06, 0.6, 0.06, '#c9cfd4'], [-0.16, 0.5, -0.3, 0.06, 0.6, 0.06, '#c9cfd4'], [0, 1.08, -0.3, 0.5, 0.08, 0.08, '#2c3340'],
  ],
  dummy: [
    [0, 0.0, 0, 0.3, 0.06, 0.3, '#7d8790'], [0.09, 0.06, 0.05, 0.12, 0.42, 0.14, '#f1dccb'], [-0.09, 0.06, -0.05, 0.12, 0.42, 0.14, '#f1dccb'],
    [0, 0.46, 0, 0.38, 0.42, 0.24, '#ef5d8f'], [0, 0.46, 0, 0.4, 0.08, 0.26, '#7b2f63'],
    [0.25, 0.66, 0.2, 0.1, 0.1, 0.44, '#f1dccb'], [-0.25, 0.74, 0.2, 0.1, 0.1, 0.44, '#f1dccb'],
    [0, 0.9, 0, 0.14, 0.06, 0.14, '#d9bfae'], [0, 0.95, 0.02, 0.28, 0.32, 0.28, '#f6e6d8'], [0, 1.06, 0.165, 0.22, 0.05, 0.02, '#ff4a3a', 4],
  ],
  cart: [
    [0.26, 0, 0.3, 0.08, 0.14, 0.14, '#20262e'], [-0.26, 0, 0.3, 0.08, 0.14, 0.14, '#20262e'], [0.26, 0, -0.3, 0.08, 0.14, 0.14, '#20262e'], [-0.26, 0, -0.3, 0.08, 0.14, 0.14, '#20262e'],
    [0, 0.14, 0, 0.6, 0.06, 0.9, '#9aa6b0'], [0, 0.38, 0.05, 0.64, 0.07, 1.0, '#cfd8de'],
    [0.32, 0.42, 0.05, 0.05, 0.36, 1.0, '#aab6bf'], [-0.32, 0.42, 0.05, 0.05, 0.36, 1.0, '#aab6bf'], [0, 0.42, 0.55, 0.64, 0.3, 0.05, '#cfd8de'], [0, 0.42, -0.45, 0.64, 0.46, 0.05, '#aab6bf'],
    [0, 0.9, -0.52, 0.7, 0.09, 0.1, '#e2402c'], [0.12, 0.45, 0.1, 0.24, 0.42, 0.3, '#ffc530'], [-0.12, 0.45, -0.15, 0.26, 0.34, 0.3, '#63d471'], [-0.1, 0.45, 0.25, 0.2, 0.28, 0.2, '#ff6fb5'],
    [0.15, 0.5, 0.585, 0.12, 0.1, 0.03, '#ff4a3a', 4], [-0.15, 0.5, 0.585, 0.12, 0.1, 0.03, '#ff4a3a', 4],
  ],
  drone: [
    [0, 0, 0, 0.5, 0.3, 0.5, '#f4eee0'], [0, 0.3, 0, 0.34, 0.1, 0.34, '#3a5a8c'], [0, 0.06, 0.26, 0.24, 0.2, 0.08, '#1a2226'], [0, 0.1, 0.31, 0.13, 0.12, 0.03, '#ff4a3a', 4],
    [0.42, 0.14, 0, 0.34, 0.05, 0.1, '#3a5a8c'], [-0.42, 0.14, 0, 0.34, 0.05, 0.1, '#3a5a8c'], [0.56, 0.2, 0, 0.36, 0.04, 0.36, '#9fd4e8'], [-0.56, 0.2, 0, 0.36, 0.04, 0.36, '#9fd4e8'],
  ],
  vendor: [
    [0, 0, 0, 1.0, 0.1, 0.8, '#20262e'], [0, 0.1, 0, 1.0, 1.5, 0.76, '#c93a3a'], [0, 1.6, 0, 1.04, 0.1, 0.8, '#fff3d6'],
    [-0.12, 0.66, 0.37, 0.62, 0.8, 0.05, '#17333d'], [-0.28, 1.16, 0.4, 0.14, 0.2, 0.03, '#ffc530', 1.6], [-0.05, 1.16, 0.4, 0.14, 0.2, 0.03, '#63d471', 1.6],
    [-0.28, 0.78, 0.4, 0.14, 0.2, 0.03, '#45b6ff', 1.6], [-0.05, 0.78, 0.4, 0.14, 0.2, 0.03, '#ff6fb5', 1.6],
    [0.34, 0.95, 0.38, 0.16, 0.3, 0.04, '#ff4a3a', 3], [0, 0.22, 0.38, 0.7, 0.24, 0.05, '#20262e'],
  ],
  claw: [
    [0, 0, 0, 2.2, 0.9, 1.9, '#b03a78'], [0, 0.2, 0.94, 1.7, 0.16, 0.06, '#ffc530', 1.5], [0, 0.5, 0.94, 0.7, 0.3, 0.06, '#1a2226'],
    [0, 0.9, 0, 2.1, 0.1, 1.8, '#fff3d6'], [0, 1.0, 0, 1.7, 0.34, 1.4, '#ff8fc0'], [0.5, 1.2, 0.3, 0.5, 0.4, 0.5, '#63d471'], [-0.5, 1.2, 0.2, 0.5, 0.46, 0.5, '#45b6ff'], [0, 1.2, -0.3, 0.6, 0.4, 0.5, '#ffc530'],
    [0.95, 1.0, 0.8, 0.14, 1.5, 0.14, '#fff3d6'], [-0.95, 1.0, 0.8, 0.14, 1.5, 0.14, '#fff3d6'], [0.95, 1.0, -0.8, 0.14, 1.5, 0.14, '#fff3d6'], [-0.95, 1.0, -0.8, 0.14, 1.5, 0.14, '#fff3d6'],
    [0, 2.5, 0, 2.2, 0.5, 1.9, '#b03a78'], [0, 2.62, 0.96, 1.5, 0.26, 0.05, '#7df3ff', 2],
    [0, 2.0, 0, 0.12, 0.5, 0.12, '#c9cfd4'], [0, 1.85, 0, 0.5, 0.18, 0.5, '#dfe6ea'], [0.24, 1.6, 0, 0.1, 0.3, 0.1, '#dfe6ea'], [-0.24, 1.6, 0, 0.1, 0.3, 0.1, '#dfe6ea'],
    [0.14, 1.9, 0.26, 0.14, 0.1, 0.03, '#ff4a3a', 5], [-0.14, 1.9, 0.26, 0.14, 0.1, 0.03, '#ff4a3a', 5],
  ],
};

export const CRATE: Box[] = [[0, 0, 0, 0.95, 0.5, 0.7, '#3a6ea5'], [0, 0.5, 0, 1.0, 0.18, 0.75, '#5b93cc'], [0, 0, 0, 0.16, 0.7, 0.78, '#ffc530'], [0, 0.36, 0.38, 0.2, 0.18, 0.06, '#fff3d6', 2]];
/** White so the instance colour can carry the rarity. */
export const PARCEL: Box[] = [[0, 0, 0, 0.42, 0.34, 0.42, '#ffffff'], [0, 0, 0, 0.45, 0.36, 0.1, '#3a2a35'], [0, 0, 0, 0.1, 0.36, 0.45, '#3a2a35']];
export const COIN: Box[] = [[0, 0, 0, 0.2, 0.2, 0.07, '#ffc530', 1.3]];
export const PRETZEL: Box[] = [[0, 0, 0, 0.4, 0.1, 0.1, '#b9682c'], [0, 0.3, 0, 0.4, 0.1, 0.1, '#d98742'], [0.17, 0.05, 0, 0.1, 0.3, 0.1, '#c97735'], [-0.17, 0.05, 0, 0.1, 0.3, 0.1, '#c97735'], [0, 0.05, 0, 0.1, 0.3, 0.1, '#d98742'], [0.1, 0.38, 0, 0.05, 0.05, 0.05, '#fff6e0']];
export const SHUTTER: Box[] = [[0, 0, 0, 1, 1.15, 0.24, '#8795a1'], [0, 0.25, 0, 1, 0.08, 0.3, '#5e6b77'], [0, 0.6, 0, 1, 0.08, 0.3, '#5e6b77'], [0, 1.0, 0, 1, 0.16, 0.32, '#ff4a3a', 1.6]];
