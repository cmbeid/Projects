import { describe, expect, it } from 'vitest';
import { AREAS } from '../src/data/core';
import { SECRETS } from '../src/data/secrets';
import { SCHOOLS, type School } from '../src/data/types';
import { Game, IT, SP } from '../src/game/engine';
import { newState } from '../src/game/state';

/** A well-supplied headmaster. Every secret below is then solved by playing, not by setting it. */
function strong(level = 60, main: School = 'tide', known: string[] = []) {
  const s = newState(new Date(2030, 0, 1, 15).getTime());
  s.main = main; s.life = 6;
  for (const x of SCHOOLS) { s.lvl[x] = level; s.best[x] = level; }
  for (const id of ['eighth', ...known]) s.secrets[id] = 1;
  for (const a of AREAS) s.cleared[a.id] = 1;
  Object.assign(s.b, { store: 34, vault: 34, cistern: 34, reliquary: 34 });
  const g = new Game(s);
  wear(g, 'voidwand', 'nothing', 'halo', 'ringnull', 'register');
  for (const r of ['coin', 'mana', 'wood', 'slate', 'herbs', 'ore', 'glass', 'bones', 'ink', 'silver', 'amber', 'null', ...SCHOOLS]) s.res[r] = g.cap(r) * 0.9;
  return g;
}
/** Fully enchanted, as anyone hunting secrets this late would be. */
function wear(g: Game, ...ids: string[]) { for (const id of ids) { g.s.items[id] = 10; g.s.eq[IT[id]!.slot] = id; } g.dirty(); }
/** Takes everything off, so that a fight can be made to last or be won one particular way. */
const bare = (g: Game, ...only: ('wand' | 'robe' | 'hat' | 'ring' | 'charm')[]) => { for (const s of only.length ? only : (['wand', 'robe', 'hat', 'ring', 'charm'] as const)) if (g.s.eq[s]) g.equip(g.s.eq[s]!); g.dirty(); };
/** Meets one enemy and fights until it is over. `during` may change things mid-fight, as a player can. */
function duel(g: Game, enemy: string, order: string[], during?: (g: Game) => void, limit = 400) {
  const area = AREAS.find((a) => a.boss === enemy || a.enemies.includes(enemy))!, boss = area.boss === enemy;
  g.s.clearedLife = {};
  g.explore(area.id);
  const room = boss ? 8 : area.enemies.indexOf(enemy);
  g.s.explore = (g as unknown as { meet: (a: string, r: number, hp: number) => typeof g.s.explore }).meet(area.id, room, g.stats().hp);
  expect(g.s.explore!.enemy).toBe(enemy);
  g.setOrder(order);
  const before = g.s.k.kills[enemy] ?? 0;
  for (let t = 0; t < limit && g.s.explore && (g.s.k.kills[enemy] ?? 0) === before; t += 0.1) { during?.(g); g.tick(0.1); }
  expect(g.s.k.kills[enemy] ?? 0, `${enemy} was beaten`).toBe(before + 1);
}
const wait = (g: Game, secs: number) => { for (let i = 0; i < secs; i++) g.tick(1); };
const beds = (g: Game, n: number) => { g.s.b['dorm'] = n; g.dirty(); };
const slow = (secs: number, order: string[]) => { let set = false; return (g: Game) => { const x = g.s.explore; if (x && !set && x.time > secs) { set = true; g.setOrder(order); } }; };

const PLAY: Record<string, () => Game> = {
  coins: () => { const g = strong(); for (let i = 0; i < 100; i++) g.tap('coin'); return g; },
  well: () => { const g = strong(); g.s.b['well'] = 8; wait(g, 605); return g; },
  bell: () => { const g = strong(); g.s.b['bell'] = 1; g.toggleOff('bell'); wait(g, 65); return g; },
  hall: () => { const g = strong(); beds(g, 3); g.build('hall', 10); return g; },
  library: () => { const g = strong(); for (const x of ['ember', 'tide', 'stone', 'gale'] as const) g.setStudy(x); return g; },
  hearth: () => { const g = strong(); for (let i = 0; i < 3; i++) { g.cast('hearth'); wait(g, 10); } return g; },
  cistern: () => { const g = strong(); g.s.b['well'] = 50; g.s.res['mana'] = g.cap('mana'); wait(g, 125); return g; },
  timber: () => { const g = strong(); g.s.b['timber'] = 10; g.toggleOff('timber'); wait(g, 185); return g; },
  slate: () => { const g = strong(); g.part('slate', 1); g.gain('slate', 1e30); g.tap('mana'); return g; },
  foundation: () => { const g = strong(); g.cast('foundation'); g.build('well', 10); g.build('hall', 5); return g; },
  clean: () => { const g = strong(); for (let i = 0; i < 200; i++) g.tap('mana'); return g; },
  scarecrow: () => { const g = strong(); wear(g, 'gown', 'cap'); duel(g, 'scarecrow', ['fireball']); return g; },
  crow: () => { const g = strong(); for (let i = 0; i < 25; i++) duel(g, 'crow', ['fireball', 'landslide']); return g; },
  ground: () => { const g = strong(); duel(g, 'groundskeeper', ['lastlight']); return g; },
  jelly: () => { const g = strong(); bare(g, 'wand'); duel(g, 'lampjelly', ['landslide']); return g; },
  bursar: () => { const g = strong(); g.gain('coin', 1e30); duel(g, 'bursar', ['thunder']); return g; },
  losses: () => { const g = strong(1);  bare(g); for (let i = 0; i < 3; i++) { g.explore('cellars'); g.setOrder([]); for (let t = 0; t < 9000 && g.s.explore; t++) g.tick(0.1); } return g; },
  empty: () => { const g = strong(); g.part('coin', 1); return g; },
  idle: () => { const g = strong(); wait(g, 305); return g; },
  noon: () => { const g = strong(); g.s.clock = new Date(2030, 0, 1, 12, 30).getTime(); g.explore('quad'); return g; },
  bare: () => { const g = strong(); bare(g); duel(g, 'groundskeeper', ['fireball']); return g; },
  hoard: () => { const g = strong(); for (const r of ['wood', 'slate', 'herbs', 'ore']) g.gain(r, 1e30); g.tap('mana'); return g; },
  wand10: () => { const g = strong(); g.craft('twig'); for (let i = 0; i < 10; i++) g.enchant('twig'); return g; },
  chalk: () => { const g = strong(); duel(g, 'chalkghost', ['gust', 'wave' in SP ? 'wave' : 'drownspell', 'silence', 'abyss']); return g; },
  proctor: () => { const g = strong(); wear(g, 'vane'); duel(g, 'proctor', []); return g; },
  exam: () => { const g = strong(20); bare(g, 'wand'); duel(g, 'examiner', ['spark', 'poultice', 'ward', 'mend', 'gust', 'splash'], slow(12, ['spark', 'abyss', 'gust'])); return g; },
  glasslook: () => { const g = strong(); g.s.b['glassworks'] = 1; wait(g, 2); return g; },
  harpy: () => { const g = strong(); bare(g, 'wand'); duel(g, 'harpy', [], slow(61, ['fireball'])); return g; },
  falcon: () => { const g = strong(); g.cast('tailwind'); duel(g, 'falconer', ['gust', 'tectonic']); return g; },
  sold: () => { const g = strong(); g.part('wood', 1); return g; },
  mEmber: () => { const g = strong(60, 'ember'); bare(g, 'wand'); duel(g, 'groundskeeper', ['fireball', 'lastlight']); return g; },
  mTide: () => { const g = strong(); for (const x of ['highwater', 'draw', 'stillness']) g.cast(x); return g; },
  mStone: () => { const g = strong(60, 'stone'); g.build('well', 80); g.build('hall', 80); g.build('timber', 40); return g; },
  mGale: () => { const g = strong(60, 'gale'); for (let i = 0; i < 30; i++) { g.cast('hearth'); g.tick(1); } return g; },
  mVerdant: () => { const g = strong(60, 'verdant'); g.cast('overgrowth'); g.gain('herbs', 1e30); g.tap('mana'); return g; },
  mBone: () => { const g = strong(60, 'bone'); bare(g); duel(g, 'bramble', ['bloodprice'], (q) => { const x = q.s.explore!, f = x.hp / q.stats().hp; if (f > 0.17) x.ehp = Math.max(x.ehp, x.emax * 1e6); else x.ehp = Math.min(x.ehp, 100); }); return g; },
  mEcho: () => { const g = strong(60, 'echo'); for (let i = 0; i < 3; i++) g.cast('reverb'); return g; },
  mantis: () => { const g = strong(); bare(g, 'wand'); duel(g, 'mantis', ['landslide']); return g; },
  orchid: () => { const g = strong(); bare(g, 'wand'); duel(g, 'orchid', [], slow(91, ['fireball'])); return g; },
  botanist: () => { const g = strong(); wear(g, 'crownthorn', 'ringivy'); duel(g, 'botanist', ['lastlight', 'pyre']); return g; },
  crypt: () => { const g = strong(); g.build('crypt', 13); g.cast('census'); wait(g, 2); return g; },
  skeleton: () => { const g = strong(); wear(g, 'femur'); duel(g, 'skeleton', ['landslide']); return g; },
  gownseat: () => { const g = strong(); for (let i = 0; i < 34; i++) duel(g, 'graverobe', ['lastlight', 'fireball']); return g; },
  anatomist: () => { const g = strong(); wear(g, 'toothbag'); duel(g, 'anatomist', ['wildwood', 'strangle']); return g; },
  allbeds: () => { const g = strong(); beds(g, 8); for (let i = 0; i < 8; i++) g.assign('tide', 1); return g; },
  chorister: () => { const g = strong(); duel(g, 'choirboy', ['again', 'raise', 'lastrites']); return g; },
  chamber: () => { const g = strong(); g.s.b['chamber'] = 1; for (const x of ['hearth', 'highwater', 'draw', 'foundation', 'tailwind', 'patter', 'bedrock', 'overgrowth']) expect(g.cast(x), x).toBe(true); return g; },
  musicbox: () => { const g = strong(); wear(g, 'musicbox'); duel(g, 'choirmaster', ['gust', 'lastrites', 'marrow', 'raise']); return g; },
  eighth: () => { const g = strong(); delete g.s.secrets['eighth']; wait(g, 62); return g; },
  candle: () => { const g = strong(); wear(g, 'vane'); duel(g, 'candle', ['thunder', 'thousand']); return g; },
  kilnoff: () => { const g = strong(); g.s.b['kiln'] = 20; g.toggleOff('kiln'); wait(g, 305); return g; },
  stoker: () => { const g = strong(95); wear(g, 'page', 'uniform', 'fork'); duel(g, 'stoker', ['abyss', 'drownspell', 'wellspring']); return g; },
  ash: () => { const g = strong(); wear(g, 'ashcoat'); g.setStudy('tide'); expect(g.cast('recite')).toBe(true); return g; },
  ledger: () => { const g = strong(95); Object.assign(g.s.b, { well: 3, hall: 3, timber: 2, quarry: 2 }); wear(g, 'fork'); duel(g, 'ledger', ['gust', 'lastlight', 'pyre']); return g; },
  pen: () => { const g = strong(95, 'ember', SECRETS.map((x) => x.id).filter((x) => x !== 'pen').slice(0, 30)); wear(g, 'voidwand', 'nothing', 'halo'); duel(g, 'registrar', ['gust', 'lastlight', 'pyre', 'fireball']); return g; },
  gallery: () => { const g = strong(); expect(g.build('gallery')).toBe(true); return g; },
  naught: () => { const g = strong(); for (const x of ['hollow', 'echo', 'null']) g.part(x, 1); expect(g.cast('unlearn')).toBe(true); return g; },
  mirror: () => { const g = strong(75, 'hollow', ['ground', 'chalk']); wear(g, 'voidwand', 'nothing', 'halo', 'ringnull', 'register'); g.cast('fever'); g.cast('nothingness'); g.s.items = Object.fromEntries(Object.keys(g.s.items).map((k) => [k, 10])); g.dirty(); duel(g, 'mirror', ['lesson', 'strike']); return g; },
  chair: () => { const g = strong(95); wear(g, 'voidwand', 'nothing', 'halo', 'ringnull', 'register'); for (let i = 0; i < 60; i++) duel(g, 'chair', ['lastlight', 'pyre', 'erase']); return g; },
  mHollow: () => { const g = strong(60, 'hollow'); duel(g, 'groundskeeper', ['erase', 'forget']); return g; },
  register: () => { const g = strong(95, 'hollow'); wear(g, 'voidwand', 'nothing', 'halo', 'ringnull', 'register'); duel(g, 'headmaster', ['lesson', 'strike', 'wellspring', 'devour']); return g; },
};

describe('secret storylines', () => {
  for (const x of SECRETS) it(`${x.id}: "${x.title}" can be solved`, () => { const play = PLAY[x.id]; expect(play, 'has a solution').toBeTruthy(); expect(play!().s.secrets[x.id], x.hint).toBeTruthy(); });
  it('has sixty names, all different', () => { const names = SECRETS.filter((x) => x.id !== 'eighth').map((x) => x.student); expect(names.length).toBe(60); expect(new Set(names).size).toBe(60); });
});
