import { Rng } from './rng';

export const FLOOR = 1, WALL = 2;
/** Bits in Level.block: what stands on a floor tile. */
export const TALL = 1, DOOR = 2, LOW = 4;

export type RoomKind = 'start' | 'fight' | 'stock' | 'exit' | 'boss';
export type PropKind = 'planter' | 'bench' | 'kiosk' | 'rack' | 'bin';
export interface Room {
  id: number; kind: RoomKind; cell: [number, number]; links: number[];
  /** Inclusive tile bounds of the floor. Tile (i) spans i-0.5 to i+0.5. */
  x0: number; z0: number; x1: number; z1: number; cx: number; cz: number;
  doors: { x: number; z: number; alongX: boolean }[];
  shop: number; state: 'idle' | 'active' | 'clear'; seen: boolean;
}
export interface Prop { kind: PropKind; x: number; z: number }
export interface Level {
  floor: number; w: number; h: number;
  tiles: Uint8Array; block: Uint8Array; rooms: Room[]; props: Prop[];
}

const COLS = 4, ROWS = 5, PITCH = 17;
export const isBossFloor = (floor: number) => floor % 3 === 0;

export function tileAt(l: Level, x: number, z: number) {
  return x < 0 || z < 0 || x >= l.w || z >= l.h ? 0 : l.tiles[z * l.w + x]!;
}
/** True when the tile stops something whose mask includes the block bits. */
export function solid(l: Level, x: number, z: number, mask: number) {
  return tileAt(l, x, z) !== FLOOR || (l.block[z * l.w + x]! & mask) !== 0;
}

export function generate(seed: number, floor: number): Level {
  const rng = new Rng(seed);
  const boss = isBossFloor(floor);
  const want = boss ? 4 : Math.min(7, 4 + Math.floor(floor / 2));
  const key = (x: number, z: number) => z * COLS + x;

  // A self-avoiding walk that leans toward -x/-z, which is up the screen.
  let path: [number, number][] = [];
  while (path.length < want) {
    path = [[rng.int(2, COLS - 1), ROWS - 1]];
    const used = new Set([key(...path[0]!)]);
    while (path.length < want) {
      const [x, z] = path[path.length - 1]!;
      const opts = ([[x - 1, z, 3], [x, z - 1, 3], [x + 1, z, 1]] as const)
        .filter(([a, b]) => a >= 0 && a < COLS && b >= 0 && !used.has(key(a, b)));
      if (!opts.length) break;
      const o = opts[rng.weighted(opts.map((q) => q[2]))]!;
      used.add(key(o[0], o[1]));
      path.push([o[0], o[1]]);
    }
  }

  const rooms: Room[] = [];
  const shops = [0, 1, 2, 3, 4, 5, 6, 7];
  const add = (cell: [number, number], kind: RoomKind) => {
    const size = () => kind === 'boss' ? 7 : kind === 'start' || kind === 'stock' ? 4 : rng.int(5, 6);
    const hx = size(), hz = size();
    const cx = cell[0] * PITCH + 8, cz = cell[1] * PITCH + 8;
    const r: Room = {
      id: rooms.length, kind, cell, links: [], cx, cz,
      x0: cx - hx, x1: cx + hx, z0: cz - hz, z1: cz + hz, doors: [],
      shop: shops.splice(rng.int(0, shops.length - 1), 1)[0] ?? rng.int(0, 7),
      state: kind === 'start' || kind === 'stock' ? 'clear' : 'idle', seen: kind === 'start',
    };
    rooms.push(r);
    return r;
  };
  const link = (a: Room, b: Room) => { a.links.push(b.id); b.links.push(a.id); };
  path.forEach((c, i) => {
    add(c, i === 0 ? 'start' : i === path.length - 1 ? (boss ? 'boss' : 'exit') : 'fight');
    if (i) link(rooms[i - 1]!, rooms[i]!);
  });
  // One side room with crates, hung off the middle of the route.
  const taken = new Set(rooms.map((r) => key(...r.cell)));
  const hosts = rooms.filter((r) => r.kind === 'fight');
  const spots = hosts.flatMap((r) => [[1, 0], [-1, 0], [0, 1], [0, -1]]
    .map(([a, b]) => ({ r, x: r.cell[0] + a!, z: r.cell[1] + b! })))
    .filter((s) => s.x >= 0 && s.x < COLS && s.z >= 0 && s.z < ROWS && !taken.has(key(s.x, s.z)));
  if (spots.length) { const s = rng.pick(spots); link(s.r, add([s.x, s.z], 'stock')); }

  const w = COLS * PITCH, h = ROWS * PITCH;
  const l: Level = { floor, w, h, tiles: new Uint8Array(w * h), block: new Uint8Array(w * h), rooms, props: [] };
  const floorAt = (x: number, z: number) => { l.tiles[z * w + x] = FLOOR; };
  for (const r of rooms) {
    for (let z = r.z0; z <= r.z1; z++) for (let x = r.x0; x <= r.x1; x++) floorAt(x, z);
    for (const id of r.links) {
      const o = rooms[id]!, dx = Math.sign(o.cx - r.cx), dz = Math.sign(o.cz - r.cz);
      for (let k = -1; k <= 1; k++) {
        const x = dx ? (dx > 0 ? r.x1 + 1 : r.x0 - 1) : r.cx + k;
        const z = dz ? (dz > 0 ? r.z1 + 1 : r.z0 - 1) : r.cz + k;
        r.doors.push({ x, z, alongX: dz !== 0 });
        for (let s = 0; s <= PITCH; s++) floorAt(dx ? r.cx + dx * s : x, dz ? r.cz + dz * s : z);
      }
    }
  }
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    if (l.tiles[z * w + x]) continue;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      if (tileAt(l, x + a, z + b) === FLOOR) l.tiles[z * w + x] = WALL;
    }
  }
  // Props keep two clear tiles between each other and off the walls, so they can never seal a room.
  for (const r of rooms) {
    if (r.kind === 'boss') continue;
    const n = r.kind === 'fight' ? rng.int(4, 7) : r.kind === 'exit' ? 4 : 2;
    const placed: Prop[] = [];
    for (let tries = 0; tries < 60 && placed.length < n; tries++) {
      const x = rng.int(r.x0 + 1, r.x1 - 1), z = rng.int(r.z0 + 1, r.z1 - 1);
      if (Math.abs(x - r.cx) <= 1 || Math.abs(z - r.cz) <= 1) continue;
      if (placed.some((p) => Math.max(Math.abs(p.x - x), Math.abs(p.z - z)) < 3)) continue;
      const kind = rng.pick(['planter', 'planter', 'bench', 'kiosk', 'rack', 'bin'] as const);
      placed.push({ kind, x, z });
      l.block[z * w + x] = kind === 'bench' || kind === 'bin' ? LOW : TALL;
    }
    l.props.push(...placed);
  }
  return l;
}

export function setDoors(l: Level, r: Room, shut: boolean) {
  for (const d of r.doors) {
    const i = d.z * l.w + d.x;
    l.block[i] = shut ? l.block[i]! | DOOR : l.block[i]! & ~DOOR;
  }
}

/** Straight-line sight test used by auto-aim and enemy fire. */
export function sight(l: Level, ax: number, az: number, bx: number, bz: number) {
  const n = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.25);
  for (let i = 1; i < n; i++) {
    const t = i / n;
    if (solid(l, Math.round(ax + (bx - ax) * t), Math.round(az + (bz - az) * t), TALL | DOOR)) return false;
  }
  return true;
}
