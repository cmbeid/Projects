import { Rng } from './rng';

export const FLOOR = 1, WALL = 2;
/** Bits in Level.block: what stands on a floor tile. */
export const TALL = 1, DOOR = 2, LOW = 4;

export type RoomKind = 'start' | 'fight' | 'risk' | 'stock' | 'vend' | 'exit' | 'boss';
export type PropKind = 'planter' | 'bench' | 'kiosk' | 'rack' | 'bin' | 'shelf' | 'pillar' | 'fountain' | 'arcade' | 'sofa' | 'barrel';
export type Shape = 'box' | 'octagon' | 'cross' | 'ell' | 'zed' | 'tee';
export type Style = 'scatter' | 'aisles' | 'pillars' | 'fountain' | 'belts' | 'lounge' | 'depot' | 'open';
export type FloorEvent = 'none' | 'dark' | 'friday' | 'jackpot' | 'gas' | 'rush' | 'moving';
export const EVENTS: Record<FloorEvent, string> = {
  none: '', dark: 'Lights out', friday: 'Black Friday: bigger crowds, more loot', jackpot: 'Payday: triple coins',
  gas: 'Gas leak: mind the canisters', rush: 'Rush hour: fast machines, more experience', moving: 'Moving day: belts everywhere',
};
export interface Room {
  id: number; kind: RoomKind; cell: [number, number]; links: number[]; shape: Shape; style: Style;
  /** Inclusive tile bounds of the floor. Tile (i) spans i-0.5 to i+0.5. */
  x0: number; z0: number; x1: number; z1: number; cx: number; cz: number;
  doors: { x: number; z: number; alongX: boolean }[];
  shop: number; state: 'idle' | 'active' | 'clear'; seen: boolean;
}
export interface Prop { kind: PropKind; x: number; z: number }
export interface Belt { x: number; z: number; dx: number; dz: number }
export interface Level {
  floor: number; w: number; h: number; event: FloorEvent;
  tiles: Uint8Array; block: Uint8Array; rooms: Room[]; props: Prop[]; belts: Map<number, Belt>;
}

const COLS = 4, ROWS = 5, PITCH = 17, SHOP_COUNT = 14;
export const isBossFloor = (floor: number) => floor % 3 === 0;
const SIDES = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;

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
  const want = (boss ? 4 : Math.min(6, 4 + Math.floor(floor / 3))) + (rng.chance(0.3) ? 1 : 0);
  const key = (x: number, z: number) => z * COLS + x;
  const event = floor > 1 && rng.chance(0.55) ? rng.pick(['dark', 'friday', 'jackpot', 'gas', 'rush', 'moving'] as const) : 'none';

  // A self-avoiding walk. How strongly it leans up, left or right changes the silhouette of every floor.
  let path: [number, number][] = [];
  while (path.length < want) {
    const lean = [rng.range(0.5, 4), rng.range(1.5, 4), rng.range(0.5, 4)];
    path = [[rng.int(0, COLS - 1), ROWS - 1]];
    const used = new Set([key(...path[0]!)]);
    while (path.length < want) {
      const [x, z] = path[path.length - 1]!;
      const opts = ([[x - 1, z, lean[0]!], [x, z - 1, lean[1]!], [x + 1, z, lean[2]!]] as const)
        .filter(([a, b]) => a >= 0 && a < COLS && b >= 0 && !used.has(key(a, b)));
      if (!opts.length) break;
      const o = opts[rng.weighted(opts.map((q) => q[2]))]!;
      used.add(key(o[0], o[1]));
      path.push([o[0], o[1]]);
    }
  }

  const rooms: Room[] = [];
  let shops: number[] = [];
  const add = (cell: [number, number], kind: RoomKind) => {
    if (!shops.length) shops = Array.from({ length: SHOP_COUNT }, (_, i) => i);
    const small = kind === 'start' || kind === 'stock' || kind === 'vend';
    const size = () => (kind === 'boss' ? 7 : small ? 4 : kind === 'exit' ? rng.int(5, 6) : rng.int(4, 7));
    let hx = size(), hz = size();
    if (!small && hx + hz < 10) hx = hz = 5;
    const cx = cell[0] * PITCH + 8, cz = cell[1] * PITCH + 8, fight = kind === 'fight' || kind === 'risk';
    const r: Room = {
      id: rooms.length, kind, cell, links: [], cx, cz, x0: cx - hx, x1: cx + hx, z0: cz - hz, z1: cz + hz, doors: [],
      shape: kind === 'boss' ? rng.pick(['box', 'octagon'] as const) : fight || kind === 'exit' ? rng.pick(['box', 'octagon', 'cross', 'ell', 'zed', 'tee'] as const) : 'box',
      style: fight ? rng.pick(['scatter', 'aisles', 'pillars', 'fountain', 'belts', 'lounge', 'depot', 'open'] as const) : kind === 'boss' ? 'open' : 'scatter',
      shop: shops.splice(rng.int(0, shops.length - 1), 1)[0]!,
      state: small ? 'clear' : 'idle', seen: kind === 'start',
    };
    if (fight && event === 'moving' && rng.chance(0.7)) r.style = 'belts';
    rooms.push(r);
    return r;
  };
  const link = (a: Room, b: Room) => { a.links.push(b.id); b.links.push(a.id); };
  path.forEach((c, i) => {
    add(c, i === 0 ? 'start' : i === path.length - 1 ? (boss ? 'boss' : 'exit') : 'fight');
    if (i) link(rooms[i - 1]!, rooms[i]!);
  });
  // Side rooms hang off the route: crates, a vending room, and sometimes a harder fight for a better prize.
  const taken = new Map(rooms.map((r) => [key(...r.cell), r]));
  const sides: RoomKind[] = ['stock', 'vend'];
  if (rng.chance(0.45)) sides.push('risk');
  if (rng.chance(0.25)) sides.push('fight');
  for (const kind of sides) {
    const spots = rooms.filter((r) => r.kind === 'fight').flatMap((r) => SIDES.map(([a, b]) => ({ r, x: r.cell[0] + a, z: r.cell[1] + b })))
      .filter((s) => s.x >= 0 && s.x < COLS && s.z >= 0 && s.z < ROWS && !taken.has(key(s.x, s.z)));
    if (!spots.length) break;
    const s = rng.pick(spots), r = add([s.x, s.z], kind);
    link(s.r, r); taken.set(key(s.x, s.z), r);
  }
  // Now and then two neighbouring shops share a second way through, which makes a loop.
  for (const r of rooms) for (const [a, b] of [[1, 0], [0, 1]] as const) {
    const x = r.cell[0] + a, z = r.cell[1] + b, o = x < COLS ? taken.get(key(x, z)) : undefined;
    if (o && r.kind === 'fight' && o.kind === 'fight' && !r.links.includes(o.id) && rng.chance(0.5)) link(r, o);
  }

  const w = COLS * PITCH, h = ROWS * PITCH;
  const l: Level = { floor, w, h, event, tiles: new Uint8Array(w * h), block: new Uint8Array(w * h), rooms, props: [], belts: new Map() };
  const floorAt = (x: number, z: number) => { l.tiles[z * w + x] = FLOOR; };
  for (const r of rooms) {
    const cut = corners(r, rng);
    for (let z = r.z0; z <= r.z1; z++) for (let x = r.x0; x <= r.x1; x++) if (!cut(x, z)) floorAt(x, z);
  }
  for (const r of rooms) for (const id of r.links) {
    const o = rooms[id]!, dx = Math.sign(o.cx - r.cx), dz = Math.sign(o.cz - r.cz);
    for (let k = -1; k <= 1; k++) {
      const x = dx ? (dx > 0 ? r.x1 + 1 : r.x0 - 1) : r.cx + k;
      const z = dz ? (dz > 0 ? r.z1 + 1 : r.z0 - 1) : r.cz + k;
      r.doors.push({ x, z, alongX: dz !== 0 });
      for (let s = 0; s <= PITCH; s++) floorAt(dx ? r.cx + dx * s : x, dz ? r.cz + dz * s : z);
    }
  }
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    if (l.tiles[z * w + x]) continue;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      if (tileAt(l, x + a, z + b) === FLOOR) l.tiles[z * w + x] = WALL;
    }
  }
  for (const r of rooms) furnish(l, r, rng);
  return l;
}

/** Which corners of the bounding box to leave out. The middle cross is always kept, since doors open onto it. */
function corners(r: Room, rng: Rng): (x: number, z: number) => boolean {
  const ax = rng.int(2, Math.max(2, r.x1 - r.cx - 2)), az = rng.int(2, Math.max(2, r.z1 - r.cz - 2)), turn = rng.int(0, 3);
  const hit = (x: number, z: number, sx: number, sz: number) => (sx > 0 ? x > r.x1 - ax : x < r.x0 + ax) && (sz > 0 ? z > r.z1 - az : z < r.z0 + az);
  const all = [[1, 1], [-1, 1], [-1, -1], [1, -1]] as const;
  if (r.shape === 'octagon') return (x, z) => Math.abs(x - r.cx) - (r.x1 - r.cx) + Math.abs(z - r.cz) - (r.z1 - r.cz) > -2;
  const use = r.shape === 'cross' ? all : r.shape === 'ell' ? [all[turn]!] : r.shape === 'zed' ? [all[turn]!, all[(turn + 2) % 4]!] : r.shape === 'tee' ? [all[turn]!, all[(turn + 1) % 4]!] : [];
  return (x, z) => use.some(([a, b]) => hit(x, z, a, b));
}

function furnish(l: Level, r: Room, rng: Rng) {
  if (r.kind === 'boss' || r.kind === 'vend' || r.kind === 'start') return;
  const placed: Prop[] = [], at = (x: number, z: number) => z * l.w + x;
  const put = (kind: PropKind, x: number, z: number, edge = 1) => {
    if (x < r.x0 + edge || x > r.x1 - edge || z < r.z0 + edge || z > r.z1 - edge || solid(l, x, z, TALL | LOW)) return;
    placed.push({ kind, x, z });
    l.block[at(x, z)] = kind === 'bench' || kind === 'bin' || kind === 'sofa' ? LOW : TALL;
  };
  const scatter = (n: number, kinds: readonly PropKind[]) => {
    for (let tries = 0, done = 0; tries < 60 && done < n; tries++) {
      const x = rng.int(r.x0 + 1, r.x1 - 1), z = rng.int(r.z0 + 1, r.z1 - 1);
      if (Math.abs(x - r.cx) <= 1 || Math.abs(z - r.cz) <= 1 || solid(l, x, z, TALL | LOW)) continue;
      if (l.belts.has(at(x, z)) || placed.some((p) => Math.max(Math.abs(p.x - x), Math.abs(p.z - z)) < 3)) continue;
      put(rng.pick(kinds), x, z); done++;
    }
  };
  const mixed = ['planter', 'planter', 'bench', 'kiosk', 'rack', 'bin', 'arcade'] as const;
  const swap = rng.chance(0.5); // turn the pattern a quarter
  const both = (a: number, b: number, kind: PropKind) => (swap ? put(kind, r.cx + b, r.cz + a) : put(kind, r.cx + a, r.cz + b));
  if (r.style === 'scatter') scatter(r.kind === 'fight' || r.kind === 'risk' ? rng.int(4, 7) : r.kind === 'exit' ? 4 : 2, mixed);
  if (r.style === 'aisles') for (const b of [-3, 3]) for (const a of [-5, -4, -3, 3, 4, 5]) both(a, b, 'shelf');
  if (r.style === 'pillars') { const d = rng.int(3, 4); for (const a of [-d, d]) for (const b of [-3, 3]) both(a, b, 'pillar'); scatter(2, mixed); }
  if (r.style === 'fountain') { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) put('fountain', r.cx + a, r.cz + b); scatter(3, ['planter', 'bench']); }
  if (r.style === 'lounge') { for (const a of [-3, 3]) for (const b of [-3, 3]) { both(a, b, 'sofa'); both(a + Math.sign(a), b, 'sofa'); } scatter(3, ['planter', 'arcade', 'kiosk']); }
  if (r.style === 'depot') scatter(rng.int(4, 6), ['barrel', 'shelf', 'barrel', 'bin']);
  if (r.style === 'open') scatter(2, ['barrel', 'planter']);
  if (r.style === 'belts') {
    for (const side of [-1, 1]) {
      const line = side * rng.int(2, 3), flow = rng.chance(0.5) ? 1 : -1;
      for (let a = -7; a <= 7; a++) {
        const x = swap ? r.cx + line : r.cx + a, z = swap ? r.cz + a : r.cz + line;
        if (x < r.x0 || x > r.x1 || z < r.z0 || z > r.z1 || tileAt(l, x, z) !== FLOOR) continue;
        l.belts.set(at(x, z), { x, z, dx: swap ? 0 : flow, dz: swap ? flow : 0 });
      }
    }
    scatter(3, mixed);
  }
  if ((r.kind === 'fight' || r.kind === 'risk') && (l.event === 'gas' || rng.chance(0.3))) scatter(l.event === 'gas' ? 4 : 1, ['barrel']);

  // If anything ended up sealed off, clear the furniture rather than risk a wave nobody can reach.
  const dist = flow(l, r.cx, r.cz, r, r.style === 'fountain' ? [r.cx, r.cz + 2] : undefined);
  let sealed = false;
  for (let z = r.z0; z <= r.z1; z++) for (let x = r.x0; x <= r.x1; x++) if (!solid(l, x, z, TALL | LOW) && dist[at(x, z)]! < 0) sealed = true;
  if (sealed) for (const p of placed) l.block[at(p.x, p.z)] = 0; else l.props.push(...placed);
}

/** Steps from a tile to everywhere walkable inside the bounds (-1 when unreachable). Enemies walk downhill on it. */
export function flow(l: Level, tx: number, tz: number, b: { x0: number; z0: number; x1: number; z1: number }, from?: [number, number], out = new Int16Array(l.w * l.h)) {
  out.fill(-1);
  const [sx, sz] = from ?? [tx, tz], queue = [sz * l.w + sx];
  out[queue[0]!] = 0;
  for (let i = 0; i < queue.length; i++) {
    const at = queue[i]!, x = at % l.w, z = (at - x) / l.w;
    for (const [a, c] of SIDES) {
      const nx = x + a, nz = z + c, n = nz * l.w + nx;
      if (nx < b.x0 || nx > b.x1 || nz < b.z0 || nz > b.z1 || out[n]! >= 0 || solid(l, nx, nz, TALL | LOW | DOOR)) continue;
      out[n] = out[at]! + 1; queue.push(n);
    }
  }
  return out;
}

export function setDoors(l: Level, r: Room, shut: boolean) {
  for (const d of r.doors) {
    const i = d.z * l.w + d.x;
    l.block[i] = shut ? l.block[i]! | DOOR : l.block[i]! & ~DOOR;
  }
}

/** Straight-line test. With TALL | DOOR it is sight; add LOW to ask whether something can walk it. */
export function sight(l: Level, ax: number, az: number, bx: number, bz: number, mask = TALL | DOOR) {
  const n = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.25);
  for (let i = 1; i < n; i++) {
    const t = i / n;
    if (solid(l, Math.round(ax + (bx - ax) * t), Math.round(az + (bz - az) * t), mask)) return false;
  }
  return true;
}
