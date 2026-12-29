import { describe, expect, it } from 'vitest';
import { AREAS, BUILDINGS, ENEMIES, SCHOOL_DEFS } from '../src/data/core';
import { ITEMS } from '../src/data/items';
import { SECRETS } from '../src/data/secrets';
import { SPELLS } from '../src/data/spells';
import atlas from '../src/data/atlas.json';
import { AR, B, EN, Game, IT, R, SC, SP } from '../src/game/engine';
import { decode, encode, revive } from '../src/game/save';
import { newState } from '../src/game/state';
import { num } from '../src/ui/format';

const rich = () => { const g = new Game(newState()); for (const r of ['coin', 'mana', 'wood', 'slate']) g.s.res[r] = 1e9; return g; };

describe('data', () => {
  it('only names things that exist', () => {
    for (const d of BUILDINGS) for (const r of [...Object.keys(d.cost), ...Object.keys(d.make)]) expect(R[r], `${d.id} ${r}`).toBeTruthy();
    for (const d of ITEMS) for (const r of Object.keys(d.cost)) expect(R[r], `${d.id} ${r}`).toBeTruthy();
    for (const d of SPELLS) if (d.kind === 'working') for (const r of [...Object.keys(d.cost), ...Object.keys(d.gain)]) expect(R[r], `${d.id} ${r}`).toBeTruthy();
    for (const a of AREAS) for (const e of [...a.enemies, a.boss]) expect(EN[e], e).toBeTruthy();
    const of: Record<string, Record<string, unknown>> = { res: R, building: B, spell: SP, item: IT, enemy: EN, area: AR, school: SC };
    for (const x of SECRETS) { const [k, id] = x.at.split(':'); expect(of[k!]?.[id!], x.at).toBeTruthy(); }
  });
  it('has 96 spells, 50 items and a picture for everything', () => {
    expect(SPELLS.length).toBe(96); expect(ITEMS.length).toBe(50); expect(new Set(SPELLS.map((x) => x.id)).size).toBe(96);
    const icons = atlas.icons.at as Record<string, number>, b = atlas.buildings.at as Record<string, number>, e = { ...atlas.enemies.at, ...atlas.bosses.at } as Record<string, number>;
    for (const x of SPELLS) expect(icons['s.' + x.id], x.id).toBeDefined();
    for (const x of ITEMS) expect(icons['i.' + x.id], x.id).toBeDefined();
    for (const x of SCHOOL_DEFS) expect(icons['c.' + x.id]).toBeDefined();
    for (const x of BUILDINGS) for (const n of [0, 1, 2]) expect(b[`${x.id}.${n}`], x.id).toBeDefined();
    for (const x of ENEMIES) expect(e[`${x.id}.3`], x.id).toBeDefined();
  });
});
describe('rules', () => {
  it('buying ten at once costs the same as ten in a row', () => {
    const a = rich(), b = rich(); a.build('well', 10); for (let i = 0; i < 10; i++) b.build('well');
    expect(a.has('coin')).toBeCloseTo(b.has('coin'), 0);
  });
  it('never lets storage lock itself: the next store always fits', () => {
    const g = rich();
    for (let i = 0; i < 80; i++) for (const id of ['vault', 'cistern', 'store', 'reliquary']) { expect(g.tooBig(g.cost(id)), `${id} ${i}`).toBe(false); g.s.b[id] = i + 1; g.dirty(); }
  });
  it('keeps going from nothing: a new game can reach its first level', () => {
    const g = new Game(newState());
    for (let i = 0; i < 1500; i++) { g.tap(i % 2 ? 'mana' : 'coin'); if ((g.s.b['well'] ?? 0) < 5) g.build('well'); if (!g.s.study && g.s.b['well']) g.setStudy('ember'); g.tick(0.3); }
    expect(g.s.lvl['ember']).toBeGreaterThan(2); expect(g.s.order).toContain('spark');
  });
  it('earns about the same in one long absence as in short steps', () => {
    const make = () => { const g = rich(); g.build('well', 20); g.build('hall', 20); g.s.res['coin'] = 0; g.s.res['mana'] = 0; g.s.b['vault'] = g.s.b['cistern'] = 15; g.s.study = 'tide'; g.dirty(); return g; };
    const a = make(), b = make(); a.away(3600); for (let i = 0; i < 36000; i++) b.tick(0.1);
    expect(a.has('coin') / b.has('coin')).toBeGreaterThan(0.97); expect(a.has('coin') / b.has('coin')).toBeLessThan(1.03); expect(Math.abs((a.s.lvl['tide'] ?? 0) - (b.s.lvl['tide'] ?? 0))).toBeLessThanOrEqual(1);
  });
  it('limits time away', () => { const g = rich(); expect(g.away(1e9).t).toBe(12 * 3600); });
  it('keeps the right things on retirement', () => {
    const g = rich(); g.s.lvl['ember'] = 40; g.s.best['ember'] = 40; g.s.clearedLife['quad'] = 1; g.s.cleared['quad'] = 1; g.s.secrets['coins'] = 1; g.build('well', 5); const t = g.tenureGain();
    expect(t).toBe(3); expect(g.retire('ember')).toBe(true);
    expect(g.s.tenure).toBe(3); expect(g.s.b['well']).toBeUndefined(); expect(g.s.lvl['ember']).toBeUndefined(); expect(g.s.best['ember']).toBe(40); expect(g.s.secrets['coins']).toBe(1); expect(g.areaOpen('cellars')).toBe(true); expect(g.studyMult('ember')).toBeGreaterThan(3); expect(g.canRetire()).toBe(false);
  });
  it('leaves Hollow off the list until it is found', () => { const g = rich(); g.s.lvl['ember'] = 60; expect(g.schoolOpen('hollow')).toBe(false); g.s.secrets['eighth'] = 1; expect(g.schoolOpen('hollow')).toBe(true); });
});
describe('saves', () => {
  it('survive a round trip', () => { const g = rich(); g.build('well', 3); expect(decode(encode(g.s))).toEqual(g.s); });
  it('refuse nonsense', () => { for (const x of ['', 'hello', 'SS1.%%%', 'SS1.' + btoa('{}')]) expect(() => decode(x)).toThrow(); });
  it('fill in what an older save lacks', () => { const s = JSON.parse(JSON.stringify(newState())); delete s.k; delete s.set.calm; const r = revive(s); expect(r.k.kills).toEqual({}); expect(r.set.calm).toBe(false); });
});
it('writes numbers plainly', () => { expect([0, 0.35, 9.96, 999, 1000, 12345, 999999, 1e6, 2.5e9].map(num)).toEqual(['0', '0.35', '10', '999', '1.00K', '12.3K', '1.00M', '1.00M', '2.50B']); });
