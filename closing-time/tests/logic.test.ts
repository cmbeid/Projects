import { describe, expect, it } from 'vitest';
import { FLOOR, flow, generate, isBossFloor, setDoors, sight, tileAt } from '../src/level';
import { RARITY, gunStats, rollItem, score, upgradeCost, type GunBase, type Item } from '../src/loot';
import { PERKS, offer, sumMods } from '../src/perks';
import { Rng } from '../src/rng';

describe('levels', () => {
  it('leaves nothing sealed off, whatever the shapes and furniture', () => {
    for (let seed = 1; seed <= 300; seed++) {
      const l = generate(seed, 1 + (seed % 9)), s = l.rooms[0]!;
      const d = flow(l, s.cx, s.cz, { x0: 0, z0: 0, x1: l.w - 1, z1: l.h - 1 });
      let bad = 0;
      for (let i = 0; i < d.length; i++) if (l.tiles[i] === FLOOR && !l.block[i] && d[i]! < 0) bad++;
      expect(bad, `seed ${seed}`).toBe(0);
      for (const r of l.rooms) for (const q of r.doors) expect(d[q.z * l.w + q.x]).toBeGreaterThan(0);
    }
  });
  it('varies: shapes, interiors, events and room counts all turn up', () => {
    const shapes = new Set(), styles = new Set(), events = new Set(), counts = new Set(), maps = new Set();
    for (let seed = 1; seed <= 200; seed++) {
      const l = generate(seed, 4);
      events.add(l.event); counts.add(l.rooms.length); maps.add(l.rooms.map((r) => r.cell.join()).join('|'));
      for (const r of l.rooms) { shapes.add(r.shape); styles.add(r.style); }
    }
    expect([shapes.size, styles.size, events.size]).toEqual([6, 8, 7]);
    expect(counts.size).toBeGreaterThan(3);
    expect(maps.size).toBeGreaterThan(120);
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

describe('perks', () => {
  it('offers different perks and never one that is maxed', () => {
    const rng = new Rng(2), owned: Record<string, number> = {};
    let total = 0;
    for (let picks = offer(rng, owned); picks.length; picks = offer(rng, owned)) {
      expect(new Set(picks).size).toBe(picks.length);
      const x = picks[0]!;
      owned[x.id] = (owned[x.id] ?? 0) + 1; total++;
      expect(owned[x.id]).toBeLessThanOrEqual(x.max);
    }
    expect(total).toBe(PERKS.reduce((a, x) => a + x.max, 0));
    expect(sumMods(owned).hp).toBeCloseTo(0.75);
  });
  it('has unique ids', () => expect(new Set(PERKS.map((x) => x.id)).size).toBe(PERKS.length));
});
