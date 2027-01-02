import { describe, expect, it } from 'vitest';
import { FLOOR, LOW, TALL, generate, isBossFloor, setDoors, sight, solid, tileAt } from '../src/level';
import { RARITY, gunStats, rollItem, score, upgradeCost, type GunBase, type Item } from '../src/loot';
import { Rng } from '../src/rng';

describe('levels', () => {
  it('always connects every room, around the props', () => {
    for (let seed = 1; seed <= 300; seed++) {
      const l = generate(seed, 1 + (seed % 9));
      const s = l.rooms[0]!;
      const seen = new Uint8Array(l.w * l.h), todo = [[s.cx, s.cz]];
      seen[s.cz * l.w + s.cx] = 1;
      while (todo.length) {
        const [x, z] = todo.pop()!;
        for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const nx = x! + a!, nz = z! + b!, i = nz * l.w + nx;
          if (seen[i] || solid(l, nx, nz, TALL | LOW)) continue;
          seen[i] = 1; todo.push([nx, nz]);
        }
      }
      for (const r of l.rooms) expect(seen[r.cz * l.w + r.cx], `seed ${seed} room ${r.id}`).toBe(1);
      // Nothing walkable is sealed off in a pocket, or a wave could never be cleared.
      for (let i = 0; i < seen.length; i++) if (l.tiles[i] === FLOOR && !l.block[i]) expect(seen[i]).toBe(1);
    }
  });
  it('keeps the floor inside the map and ends in the right kind of room', () => {
    for (let f = 1; f <= 9; f++) {
      const l = generate(f * 77, f);
      for (let x = 0; x < l.w; x++) { expect(tileAt(l, x, 0)).not.toBe(FLOOR); expect(tileAt(l, x, l.h - 1)).not.toBe(FLOOR); }
      expect(l.rooms.some((r) => r.kind === (isBossFloor(f) ? 'boss' : 'exit'))).toBe(true);
    }
  });
  it('doors block sight only while shut', () => {
    const l = generate(5, 1), r = l.rooms[1]!, d = r.doors[1]!;
    const a = d.alongX ? [d.x, d.z - 1, d.x, d.z + 1] : [d.x - 1, d.z, d.x + 1, d.z];
    expect(sight(l, a[0]!, a[1]!, a[2]!, a[3]!)).toBe(true);
    setDoors(l, r, true);
    expect(sight(l, a[0]!, a[1]!, a[2]!, a[3]!)).toBe(false);
  });
});

describe('loot', () => {
  const avg = (floor: number, rarity: number) => {
    const rng = new Rng(9);
    let t = 0;
    for (let i = 0; i < 300; i++) t += score(rollItem(rng, floor, { slot: 'gun', rarity }));
    return t / 300;
  };
  it('gets better with rarity and with floor', () => {
    for (let r = 1; r < RARITY.length; r++) expect(avg(3, r)).toBeGreaterThan(avg(3, r - 1));
    expect(avg(6, 1)).toBeGreaterThan(avg(3, 1) * 1.5);
  });
  it('keeps base guns within reach of each other', () => {
    const plain = (['stapler', 'receipt', 'popcorn', 'scanner', 'gumball'] as GunBase[])
      .map((base) => gunStats(rollItem(new Rng(1), 1, { base, rarity: 0 })).dps);
    expect(Math.max(...plain) / Math.min(...plain)).toBeLessThan(1.8);
  });
  it('rolls affixes that fit the slot, without repeats, and survives a JSON round trip', () => {
    const rng = new Rng(3);
    for (let i = 0; i < 500; i++) {
      const it: Item = rollItem(rng, 4);
      const ks = it.affixes.map((a) => a.k);
      expect(new Set(ks).size).toBe(ks.length);
      expect(!!it.grail).toBe(it.slot === 'gun' && it.rarity === 4);
      expect(score(JSON.parse(JSON.stringify(it)))).toBe(score(it));
      expect(upgradeCost({ ...it, up: 2 })).toBeGreaterThan(upgradeCost(it));
    }
  });
});
