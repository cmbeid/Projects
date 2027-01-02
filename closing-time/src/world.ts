import * as THREE from 'three';
import { DOOR, FLOOR, TALL, WALL, solid, tileAt, type Level, type Room } from './level';
import { drawText, textWidth } from './font';
import { Builder } from './models';
import { Rng } from './rng';

interface Shop { sign: string; neon: string; a: string; b: string; wall: string; trim: string }
const SHOPS: Shop[] = [
  { sign: 'SOLE MATES', neon: '#ff7a5c', a: '#a9b8ae', b: '#8fa39b', wall: '#3f6f73', trim: '#f0c9a0' },
  { sign: 'FRY DADDY', neon: '#ffc530', a: '#d9c8a8', b: '#b5534a', wall: '#8b4a42', trim: '#ffe3a8' },
  { sign: 'DISC JUNGLE', neon: '#63e08a', a: '#7f8c94', b: '#6a7780', wall: '#3d5560', trim: '#a8e6c0' },
  { sign: 'GLAM & HAM', neon: '#ff6fb5', a: '#d8b9b4', b: '#c49a9c', wall: '#85506a', trim: '#ffd5dc' },
  { sign: 'PIXEL PIT', neon: '#45c8ff', a: '#5a6686', b: '#4a5474', wall: '#39466e', trim: '#8fd8ff' },
  { sign: 'BED OR DEAD', neon: '#ffb46b', a: '#b8a58c', b: '#a38f78', wall: '#665a52', trim: '#f3dcb8' },
  { sign: 'FERN & CO', neon: '#9be05a', a: '#a3b093', b: '#8c9c80', wall: '#4c6b4e', trim: '#dff0b8' },
  { sign: 'TIME 4 CLOX', neon: '#7df3ff', a: '#a8a6a4', b: '#8d8b8c', wall: '#5b5560', trim: '#e6dccb' },
  { sign: 'BAGELRY', neon: '#ffb057', a: '#c9b28f', b: '#9c7d5c', wall: '#7a5a3c', trim: '#ffe0b0' },
  { sign: 'VINYL RITES', neon: '#c58bff', a: '#77708c', b: '#605a76', wall: '#4a3f63', trim: '#dcc8ff' },
  { sign: 'SOCK MARKET', neon: '#ff5a6a', a: '#c4c6bf', b: '#7d8b96', wall: '#59414a', trim: '#ffc9c2' },
  { sign: 'H2WOAH', neon: '#4fe0d0', a: '#9fc4c2', b: '#74a5a8', wall: '#2f6470', trim: '#c8fff2' },
  { sign: 'TOY BOYS', neon: '#ffe04a', a: '#8fa8c8', b: '#c98a7a', wall: '#4a5f92', trim: '#fff0a0' },
  { sign: 'CANDLE INC', neon: '#ff9a7a', a: '#a5949c', b: '#8a7a86', wall: '#63454f', trim: '#ffd8c0' },
];
const HALL = { a: '#b7b1a2', b: '#a29d92', wall: '#53646c', trim: '#d8c8aa' };

/** A few floor patterns, so neighbouring shops read as different places. */
const tiled = (x: number, z: number, id: number) => [(x + z) & 1, x & 1, ((x >> 1) + (z >> 1)) & 1, z % 3 ? 1 : 0][id % 4] === 1;

export class World {
  readonly group = new THREE.Group();
  readonly glows: { x: number; z: number; r: number; color: THREE.Color }[] = [];

  constructor(readonly level: Level, private material: THREE.Material) {
    const l = level, b = new Builder(), rng = new Rng(l.floor * 7919 + 3);
    const near = (x: number, z: number): Room | undefined =>
      l.rooms.find((r) => x >= r.x0 - 1 && x <= r.x1 + 1 && z >= r.z0 - 1 && z <= r.z1 + 1);
    for (let z = 0; z < l.h; z++) for (let x = 0; x < l.w; x++) {
      const t = tileAt(l, x, z);
      if (!t) continue;
      const room = near(x, z), s = room ? SHOPS[room.shop]! : HALL;
      if (t === FLOOR) {
        // Darker next to walls and props: cheap ambient occlusion baked into the tile colour.
        let open = 0;
        for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (!solid(l, x + dx!, z + dz!, TALL)) open++;
        b.top(x, 0, z, l.belts.has(z * l.w + x) ? '#3a4148' : tiled(x, z, room?.id ?? 0) ? s.a : s.b, (0.5 + open * 0.11) * rng.range(0.94, 1.03));
      } else if (t === WALL) {
        if (this.hides(x, z)) {
          b.box([x, 0, z, 1, 0.42, 1, s.wall], 3).box([x, 0.42, z, 1, 0.08, 1, s.trim, 0.42], 3);
        } else {
          b.box([x, 0, z, 1, 2.3, 1, s.wall], 3).box([x, 2.3, z, 1, 0.14, 1, s.wall, 0.55], 3);
          // Lit shop windows on whichever side faces a room.
          const south = tileAt(l, x, z + 1) === FLOOR, east = tileAt(l, x + 1, z) === FLOOR;
          if (south) { b.box([x, 0, z + 0.5, 1, 0.16, 0.06, s.trim], 3); if (x % 4) b.box([x, 0.5, z + 0.5, 0.86, 0.95, 0.04, room ? '#27464f' : '#3a474d', 1.3], 3); }
          if (east) { b.box([x + 0.5, 0, z, 0.06, 0.16, 1, s.trim], 3); if (z % 4) b.box([x + 0.5, 0.5, z, 0.04, 0.95, 0.86, room ? '#27464f' : '#3a474d', 1.3], 3); }
          if (south && x % 4 && rng.chance(0.4)) b.box([x + rng.range(-0.2, 0.2), 0.5, z + 0.53, 0.26, rng.range(0.3, 0.6), 0.03, rng.pick(['#ffc530', '#ff6b57', '#63d471', '#45b6ff'])], 3);
          if (east && z % 4 && rng.chance(0.4)) b.box([x + 0.53, 0.5, z + rng.range(-0.2, 0.2), 0.03, rng.range(0.3, 0.6), 0.26, rng.pick(['#ffc530', '#ff6b57', '#63d471', '#45b6ff'])], 3);
        }
      }
    }
    for (const p of l.props) if (p.kind !== 'barrel') this.prop(b, p.kind, p.x, p.z, rng);
    const mesh = new THREE.Mesh(b.build(), material);
    mesh.castShadow = mesh.receiveShadow = true;
    this.group.add(mesh);
    for (const r of l.rooms) this.sign(r);
  }

  /** Walls with floor behind them, seen from the camera, are cut down so they never cover the action. */
  private hides(x: number, z: number) {
    for (let a = 0; a <= 2; a++) for (let b = 0; b <= 2; b++) if ((a || b) && tileAt(this.level, x - a, z - b) === FLOOR) return true;
    return false;
  }

  private prop(b: Builder, kind: string, x: number, z: number, rng: Rng) {
    const box = (...v: Parameters<Builder['box']>[0]) => b.box([x + v[0], v[1], z + v[2], v[3], v[4], v[5], v[6], v[7]], 3);
    if (kind === 'planter') {
      box(0, 0, 0, 0.96, 0.5, 0.96, '#c4643f'); box(0, 0.5, 0, 0.8, 0.04, 0.8, '#4a3328'); box(0, 0.5, 0, 0.14, 0.6, 0.14, '#7a5236');
      const g = ['#3f9a54', '#58b85f', '#2f7d4c'];
      for (let i = 0; i < 7; i++) box(rng.range(-0.34, 0.34), 0.8 + rng.range(0, 0.55), rng.range(-0.34, 0.34), rng.range(0.25, 0.5), 0.16, rng.range(0.25, 0.5), g[i % 3]!);
    } else if (kind === 'bench') {
      box(0, 0.26, 0, 0.96, 0.1, 0.9, '#c98f55'); box(0, 0.27, 0.15, 0.97, 0.1, 0.04, '#8a5c33'); box(0, 0.27, -0.2, 0.97, 0.1, 0.04, '#8a5c33');
      box(0.36, 0, 0, 0.1, 0.26, 0.8, '#3a4650'); box(-0.36, 0, 0, 0.1, 0.26, 0.8, '#3a4650');
    } else if (kind === 'kiosk') {
      box(0, 0, 0, 0.9, 0.95, 0.5, '#e9e2d0'); box(0, 0.95, 0, 0.9, 0.7, 0.3, '#2c3a44');
      box(-0.02, 1.02, 0.16, 0.74, 0.54, 0.02, '#39c6c0', 1.8); box(0.14, 1.1, 0.175, 0.2, 0.2, 0.02, '#ff4a3a', 2); box(-0.18, 1.2, 0.175, 0.24, 0.24, 0.02, '#fff3d6', 1.5);
      this.glows.push({ x, z: z + 0.7, r: 1.5, color: new THREE.Color('#39c6c0').multiplyScalar(0.3) });
    } else if (kind === 'rack') {
      box(0.42, 0, 0, 0.06, 1.1, 0.06, '#c9cfd4'); box(-0.42, 0, 0, 0.06, 1.1, 0.06, '#c9cfd4'); box(0, 1.1, 0, 0.94, 0.06, 0.06, '#c9cfd4');
      ['#ef5d8f', '#ffc530', '#45b6ff', '#f4eee0', '#63d471'].forEach((c, i) => box(-0.32 + i * 0.16, 0.34, 0, 0.13, 0.76, 0.56, c));
    } else if (kind === 'shelf') {
      box(0, 0, 0, 1, 0.12, 0.8, '#39414f'); box(0, 0.12, 0, 1, 0.06, 0.74, '#c9cfd4'); box(0, 0.62, 0, 1, 0.06, 0.74, '#c9cfd4'); box(0, 0.18, 0, 1, 0.94, 0.2, '#6d7a86'); box(0, 1.12, 0, 1, 0.06, 0.74, '#dfe6ea');
      const c = ['#ffc530', '#ef5d8f', '#45b6ff', '#63d471', '#ff8a3d', '#f4eee0'];
      for (const y of [0.18, 0.68]) for (const a of [-0.32, 0, 0.32]) { const k = rng.pick(c); box(a, y, 0.22, 0.26, rng.range(0.22, 0.38), 0.26, k); if (y > 0.5) box(a, 1.18, rng.range(-0.1, 0.2), 0.24, rng.range(0.1, 0.24), 0.24, rng.pick(c)); }
    } else if (kind === 'pillar') {
      box(0, 0, 0, 0.94, 0.16, 0.94, '#8f8778'); box(0, 0.16, 0, 0.74, 1.5, 0.74, '#d8cdb8'); box(0, 0.9, 0, 0.78, 0.14, 0.78, '#ff6b57', 1.2); box(0, 1.6, 0, 0.94, 0.14, 0.94, '#a59b88');
    } else if (kind === 'fountain') {
      const l = this.level, mid = [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, c]) => solid(l, x + a!, z + c!, TALL));
      box(0, 0, 0, 1, 0.36, 1, '#c8bda6'); box(0, 0.36, 0, mid ? 1 : 0.86, 0.05, mid ? 1 : 0.86, '#4fd0e0', 1.3);
      if (mid) { box(0, 0.4, 0, 0.36, 0.7, 0.36, '#e3d8c0'); box(0, 1.1, 0, 0.9, 0.12, 0.9, '#c8bda6'); box(0, 1.22, 0, 0.3, 0.3, 0.3, '#8ff0ff', 1.6); this.glows.push({ x, z, r: 3, color: new THREE.Color('#4fd0e0').multiplyScalar(0.3) }); }
    } else if (kind === 'arcade') {
      const c = rng.pick(['#c5378f', '#3a6ea5', '#d4452f']);
      box(0, 0, -0.1, 0.72, 1.5, 0.6, c); box(0, 0.6, 0.25, 0.72, 0.1, 0.34, '#20262e'); box(0, 0.8, 0.21, 0.56, 0.44, 0.03, '#63e08a', 1.8); box(0, 1.28, 0.21, 0.62, 0.16, 0.05, '#ffe066', 2); box(0.12, 0.7, 0.3, 0.1, 0.06, 0.1, '#ff4a3a', 2); box(-0.14, 0.7, 0.3, 0.06, 0.16, 0.06, '#dfe6ea');
      this.glows.push({ x, z: z + 0.8, r: 1.5, color: new THREE.Color('#63e08a').multiplyScalar(0.28) });
    } else if (kind === 'sofa') {
      const c = rng.pick(['#3f9a8e', '#c4643f', '#8a5aa5']);
      box(0, 0.06, 0, 0.98, 0.3, 0.86, c); box(0, 0.36, -0.32, 0.98, 0.28, 0.2, c); box(0, 0.36, 0.08, 0.8, 0.07, 0.54, '#f0dcc0');
    } else {
      box(0, 0, 0, 0.56, 0.6, 0.56, '#4f6b74'); box(0, 0.6, 0, 0.62, 0.1, 0.62, '#8fa9b0'); box(0, 0.25, 0.29, 0.34, 0.16, 0.02, '#63d471');
    }
  }

  private sign(r: Room) {
    const shop = SHOPS[r.shop]!;
    const text = r.kind === 'boss' ? 'GRAND PRIZE' : r.kind === 'stock' ? 'STOCK ROOM' : r.kind === 'vend' ? 'VENDING' : r.kind === 'risk' ? 'STAFF ONLY' : r.kind === 'start' ? 'LIFT LOBBY' : shop.sign;
    const north = !r.doors.some((d) => d.z < r.z0), west = !r.doors.some((d) => d.x < r.x0);
    if (!north && !west) return;
    const w = textWidth(text) + 6, h = 11;
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d')!;
    g.fillStyle = '#1a1620'; g.fillRect(0, 0, w, h);
    g.fillStyle = shop.neon; g.fillRect(0, 0, w, 1); g.fillRect(0, h - 1, w, 1); g.fillRect(0, 0, 1, h); g.fillRect(w - 1, 0, 1, h);
    drawText(g, text, 3, 3, shop.neon);
    const tex = new THREE.CanvasTexture(c);
    tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.colorSpace = THREE.SRGBColorSpace;
    // Sized so that each sign pixel lands on exactly two screen pixels.
    const width = w * 0.1596;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(width, h * 0.1514), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(1.5, 1.5, 1.5) }));
    if (north) m.position.set(r.cx, 1.62, r.z0 - 0.4);
    else { m.position.set(r.x0 - 0.4, 1.62, r.cz); m.rotation.y = Math.PI / 2; }
    this.group.add(m);
    const color = new THREE.Color(shop.neon).multiplyScalar(0.34);
    for (const k of [-1.6, 0, 1.6]) this.glows.push(north ? { x: r.cx + k, z: r.z0 + 0.5, r: 2, color } : { x: r.x0 + 0.5, z: r.cz + k, r: 2, color });
  }

  shut(r: Room) { const d = r.doors[0]; return !!d && (this.level.block[d.z * this.level.w + d.x]! & DOOR) !== 0; }

  dispose() {
    this.group.removeFromParent();
    this.group.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      o.geometry.dispose();
      if (o.material !== this.material) { o.material.map?.dispose(); o.material.dispose(); }
    });
  }
}
