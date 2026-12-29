/** Plays the whole game with a sensible bot and reports the pacing. `npm run sim [-- maxHours]` */
import { AREAS, BUILDINGS, TENURE } from '../src/data/core';
import { ITEMS } from '../src/data/items';
import { SPELLS } from '../src/data/spells';
import { SCHOOLS, SLOTS, type Battle, type School } from '../src/data/types';
import { Game, EN, AR } from '../src/game/engine';
import { newState } from '../src/game/state';
import { writeFileSync } from 'node:fs';

import { TUNE } from '../src/game/engine';
Object.assign(TUNE, JSON.parse(process.env['TUNE'] ?? '{}'));
const maxH = Number(process.argv[2] ?? 60), quiet = process.argv.includes('--quiet');
const g = new Game(newState());
const t = () => `${(g.s.played / 3600).toFixed(2).padStart(6)}h  life ${g.s.life} +${(g.s.lifeT / 3600).toFixed(2)}h`;
const log = (x: string) => { if (!quiet) console.log(t(), x); };
const levels = () => SCHOOLS.map((x) => g.s.lvl[x] ?? 0).join('/');

function bestOrder(area: string): string[] {
  const foes = [...AR[area]!.enemies, AR[area]!.boss].map((id) => EN[id]!), boss = EN[AR[area]!.boss]!;
  const score = (d: Battle) => {
    const f = d.fx, k = foes.reduce((n, e) => n + (e.immune.includes(d.school) ? 0 : e.weak.includes(d.school) ? 1.6 : e.resist.includes(d.school) ? 0.55 : 1), 0) / foes.length * (boss.immune.includes(d.school) ? 0.1 : 1);
    return (g.spellDamage(d.school, (f.dmg ?? 0) * (f.hits ?? 1) + (f.burn ?? 0) * 0.8) * k) / d.cast;
  };
  const known = SPELLS.filter((d): d is Battle => d.kind === 'battle' && g.knows(d.id));
  const hit = known.filter((d) => d.fx.dmg || d.fx.burn).sort((a, b) => score(b) - score(a));
  const guard = known.filter((d) => (d.fx.shield || d.fx.heal) && !d.fx.dmg).sort((a, b) => ((b.fx.shield ?? 0) + (b.fx.heal ?? 0)) - ((a.fx.shield ?? 0) + (a.fx.heal ?? 0)));
  const n = g.slots(), out = hit.slice(0, Math.max(1, n - 1));
  if (guard[0]) out.splice(1, 0, guard[0]);
  const silent = foes.some((e) => e.traits.includes('silencing'));
  if (silent) { const cheap = [...hit].reverse().find((d) => !out.includes(d)) ?? hit[hit.length - 1]; if (cheap) out.unshift(cheap); }
  return [...new Set(out)].slice(0, n).map((d) => d.id);
}
function dress() {
  for (const slot of SLOTS) {
    const own = ITEMS.filter((i) => i.slot === slot && g.s.items[i.id] !== undefined);
    const best = own.sort((a, b) => (b.tier + (g.s.items[b.id] ?? 0) * 0.17) - (a.tier + (g.s.items[a.id] ?? 0) * 0.17))[0];
    if (best && g.s.eq[slot] !== best.id) g.equip(best.id);
  }
}
/** Try an area on a copy; true if it can be cleared. */
function wins(area: string): boolean {
  const c = new Game(structuredClone(g.s));
  c.s.ritual = {}; for (const [k, v] of Object.entries(g.s.ritual)) c.s.ritual[k] = v > 0 ? 1e6 : 0;
  c.s.auto = {}; c.s.study = null; c.s.b = { ...g.s.b }; c.dirty();
  c.explore(area);
  let n = 0;
  while (c.s.explore && n++ < 4500) { c.tick(0.2); c.notes.length = 0; }
  return (c.s.cleared[area] ?? 0) > (g.s.cleared[area] ?? 0);
}

const firsts = new Set<string>();
let lastTry = -1e9, lastGain = 0, lifeStart = 0, retires = 0;
const bars: number[] = [];
const T0 = Date.now();
/** SAVES=dir writes a save after each first clear, for looking at later parts of the game. */
const saves = process.env['SAVES'];
while (g.s.played < maxH * 3600) {
  const early = g.s.lifeT < 600, dt = early ? 1 : 10;
  if (early) for (let i = 0; i < 3; i++) g.tap(g.has('mana') / g.cap('mana') < g.has('coin') / g.cap('coin') ? 'mana' : 'coin');
  g.tick(dt, true);
  // Build
  for (let pass = 0; pass < 6; pass++) {
    let did = false;
    for (const d of BUILDINGS) {
      if (!g.shown(d.id)) continue;
      const cost = g.cost(d.id), storage = Object.keys(d.eff).find((e) => e.startsWith('cap.'));
      const ratio = Math.max(...Object.entries(cost).map(([r, n]) => n / (g.has(r) + 1e-9)));
      let want = ratio < 0.5 || (ratio <= 1 && (g.s.b[d.id] ?? 0) < 6);
      if (storage) want = ratio <= 1;
      if (want && g.build(d.id)) did = true;
    }
    if (!did) break;
  }
  // Study what is furthest behind, favouring the main school
  if (Math.floor(g.s.played / 60) !== Math.floor((g.s.played - dt) / 60) || !g.s.study) {
    const open = SCHOOLS.filter((x) => g.schoolOpen(x));
    const pick = open.sort((a, b) => ((g.s.lvl[a] ?? 0) - (g.s.main === a ? 6 : 0)) - ((g.s.lvl[b] ?? 0) - (g.s.main === b ? 6 : 0)))[0]!;
    if (g.s.study !== pick) g.setStudy(pick);
    while (g.freeStudents() > 0) g.assign(open[(g.beds() - g.freeStudents()) % open.length]!, 1);
    const mana = g.income()['mana'] ?? 0;
    for (const d of SPELLS) {
      if (d.kind === 'battle' || !g.knows(d.id)) continue;
      const ok = d.kind === 'ritual' ? d.mana / g.ritualTime(d) < mana * 0.08 && d.mana < g.cap('mana') * 0.4 : true;
      if (ok && !g.canAuto(d.id)) g.cast(d.id); else if (ok !== !!g.s.auto[d.id] && g.canAuto(d.id)) g.toggleAuto(d.id);
    }
    for (const i of ITEMS) if (g.itemShown(i)) g.craft(i.id);
    dress();
    for (const slot of SLOTS) { const id = g.s.eq[slot]; if (id && Object.entries(g.enchantCost(id)).every(([r, n]) => n < g.has(r) * 0.5)) g.enchant(id); }
  }
  // Explore
  const next = AREAS.find((a) => !g.s.clearedLife[a.id] && g.areaOpen(a.id));
  if (next && g.s.played - lastTry > 300) {
    lastTry = g.s.played;
    g.setOrder(bestOrder(next.id));
    if (wins(next.id)) {
      const first = !g.s.cleared[next.id];
      g.explore(next.id);
      let n = 0; const at = g.s.played;
      while (g.s.explore && n++ < 4500) { g.tick(0.2); g.notes.length = 0; }
      if (g.s.clearedLife[next.id]) { lastGain = g.s.played; if (first) { log(`FIRST CLEAR ${next.name} (${Math.round(g.s.played - at)}s)  lv ${levels()}  secrets ${g.names()}`); bars.push(g.s.played / 3600); if (saves) writeFileSync(`${saves}/${next.id}.json`, JSON.stringify(g.s)); } }
    }
  }
  if ((g.s.cleared['vault'] ?? 0) && !g.hollow) { g.setStudy(null); for (let i = 0; i < 65; i++) g.tick(1); log('hollow open'); }
  for (const x of g.notes) if (x.t === 'level' && x.lvl % 10 === 0 && !firsts.has(`${x.school}${x.lvl}`)) firsts.add(`${x.school}${x.lvl}`);
  g.notes.length = 0;
  if (g.s.cleared['door']) { log(`FINISHED  lv ${levels()}  secrets ${g.names()}`); break; }
  // Retire when progress stalls
  const gain = g.tenureGain();
  if (g.canRetire() && g.s.played - Math.max(lastGain, lifeStart) > (retires === 0 ? 1200 : 2700) && gain >= 3) {
    log(`retire for ${gain} tenure  lv ${levels()}  wells ${g.s.b['well']}  mana/s ${(g.income()['mana'] ?? 0).toExponential(1)} cap ${g.cap('mana').toExponential(1)}`);
    // Players would find secrets along the way: about five a life.
    const ids = ['coins', 'well', 'bell', 'hall', 'library', 'hearth', 'cistern', 'clean', 'ground', 'timber', 'slate', 'foundation', 'crow', 'bursar', 'idle', 'hoard', 'wand10', 'exam', 'proctor', 'sold', 'harpy', 'mTide', 'mEmber', 'glasslook', 'botanist', 'skeleton', 'crypt', 'chamber', 'allbeds', 'musicbox', 'gallery', 'stoker', 'candle', 'ash', 'pen', 'kilnoff', 'mEcho', 'mGale', 'chorister', 'anatomist'];
    let k = 5; for (const id of ids) if (k > 0 && !g.s.secrets[id]) { g.s.secrets[id] = 1; k--; }
    const mains: School[] = ['tide', 'ember', 'echo', 'tide', 'ember', 'echo'];
    g.retire(g.schoolOpen(mains[retires % 6]!) ? mains[retires % 6]! : 'tide');
    retires++; lifeStart = lastGain = g.s.played;
    for (let go = true; go;) { go = false; for (const x of [...TENURE].sort((a, b) => g.rankCost(a.id) - g.rankCost(b.id))) if (g.buyRank(x.id)) { go = true; break; } }
  }
  if (Date.now() - T0 > 100000) { log('out of real time'); break; }
}
log(`end  lv ${levels()}  mana/s ${(g.income()['mana'] ?? 0).toExponential(1)}`);
console.log('first clears at hours:', bars.map((x) => x.toFixed(1)).join(' '), `| real ${((Date.now() - T0) / 1000).toFixed(0)}s`);
