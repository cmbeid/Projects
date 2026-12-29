import { AREAS, BUILDINGS, ENEMIES, RESOURCES, SCHOOL_DEFS, TENURE } from '../data/core';
import { ITEMS } from '../data/items';
import { SECRETS, type Secret } from '../data/secrets';
import { SPELLS } from '../data/spells';
import { SCHOOLS, SLOTS, type Battle, type Cost, type Eff, type ItemDef, type Ritual, type School, type SpellDef, type Working } from '../data/types';
import { freshCounters, type Fight, type GameEvent, type State } from './state';

const index = <T extends { id: string }>(xs: T[]): Record<string, T> => Object.fromEntries(xs.map((x) => [x.id, x]));
export const R = index(RESOURCES), B = index(BUILDINGS), SP = index(SPELLS), IT = index(ITEMS), EN = index(ENEMIES), AR = index(AREAS), SC = index(SCHOOL_DEFS), TN = index(TENURE), SE = index(SECRETS);

export const ROOMS = 8;
export const AUTO_AFTER = 3;
export const AFTER_KILL = 0.6;
/** Balance, set from scripts/sim.ts. */
export const TUNE = { hp: 110, hpGrow: 4.35, atk: 6, atkGrow: 2.3, xp: 18, xpGrow: 1.1, bump: [1, 1.1, 1, 0.9, 0.9, 1.3, 1.8, 1.4, 3, 1.1] };

/** What the engine tells the screen about. The rules never depend on who listens. */
export type Note =
  | { t: 'level'; school: School; lvl: number } | { t: 'secret'; secret: Secret } | { t: 'journal'; id: string }
  | { t: 'clear'; area: string; first: boolean } | { t: 'defeat'; area: string } | { t: 'cast'; spell: SpellDef }
  | { t: 'hit'; who: 'enemy' | 'you'; n: number; school?: School } | { t: 'heal'; n: number } | { t: 'miss'; why: string }
  | { t: 'kill'; enemy: string };

// ---- bonuses ---------------------------------------------------------------
type Mods = Record<string, number>;
const LEVEL_KEYS: Record<School, string[]> = {
  ember: ['dmg', 'prod.ore', 'prod.glass'], tide: ['prod.mana'], stone: ['prod.wood', 'prod.slate', 'def'], gale: ['prod.coin'],
  verdant: ['prod.herbs', 'prod.wood', 'hp'], bone: ['prod.bones', 'prod.ink', 'prod.amber', 'prod.essence'], echo: ['study', 'prod.silver'], hollow: ['prod.all', 'prod.null'],
};
const PER_LEVEL: Record<string, number> = { study: 1.015, dmg: 1.012, hp: 1.02, def: 1.02, 'prod.essence': 1.015, 'prod.all': 1.012 };

export class Game {
  s: State;
  notes: Note[] = [];
  private cache: { m: Mods; f: Mods } | null = null;
  private slow = 0;
  constructor(s: State) { this.s = s; this.refresh(); }

  dirty() { this.cache = null; }
  private mods() {
    if (this.cache) return this.cache;
    const s = this.s, m: Mods = {}, f: Mods = {};
    const add = (e: Eff, k = 1) => {
      for (const [key, v] of Object.entries(e)) {
        if (key.endsWith('+')) f[key.slice(0, -1)] = (f[key.slice(0, -1)] ?? 0) + v * k;
        else m[key] = (m[key] ?? 1) * (1 + v * k);
      }
    };
    for (const def of BUILDINGS) {
      const n = s.off[def.id] ? 0 : (s.b[def.id] ?? 0);
      if (!n) continue;
      for (const [key, v] of Object.entries(def.eff)) {
        if (key.startsWith('cap.')) m[key] = (m[key] ?? 1) * (1 + v) ** n;
        else add({ [key]: v }, n);
      }
    }
    for (const sc of SCHOOLS) {
      const l = s.lvl[sc] ?? 0;
      if (!l) continue;
      for (const key of LEVEL_KEYS[sc]) m[key] = (m[key] ?? 1) * (PER_LEVEL[key] ?? 1.03) ** l;
      m[`prod.${sc}`] = (m[`prod.${sc}`] ?? 1) * 1.03 ** l;
    }
    for (const sc of SCHOOLS) { const k = s.students[sc] ?? 0; if (k) add({ [`prod.${sc}`]: 0.1 }, k); }
    for (const [id, left] of Object.entries(s.ritual)) if (left > 0) add((SP[id] as Ritual).eff);
    for (const slot of SLOTS) { const id = s.eq[slot]; if (id && IT[id]) add(IT[id].eff, 1 + 0.1 * (s.items[id] ?? 0)); }
    for (const id of Object.keys(s.secrets)) if (SE[id]) add(SE[id].eff);
    for (const t of TENURE) { const k = s.ranks[t.id] ?? 0; if (k) add(t.eff, k); }
    if (s.main) add(SC[s.main]!.mainEff);
    return (this.cache = { m, f });
  }
  /** Multiplier for a key: 1 when nothing affects it. */
  m(key: string) { return this.mods().m[key] ?? 1; }
  /** Flat amount for a key: 0 when nothing affects it. */
  f(key: string) { return this.mods().f[key] ?? 0; }

  // ---- resources -------------------------------------------------------------
  has(id: string) { return this.s.res[id] ?? 0; }
  cap(id: string) {
    const r = R[id]!;
    return r.cap * this.m('cap') * this.m(`cap.${r.kind === 'basic' ? id : r.kind}`);
  }
  gain(id: string, n: number) { this.s.res[id] = Math.max(0, Math.min(Math.max(this.cap(id), this.has(id)), this.has(id) + n)); }
  can(cost: Cost, k = 1) { return Object.entries(cost).every(([id, n]) => this.has(id) >= n * k - 1e-9); }
  /** True when storage is simply too small to ever hold the price. */
  tooBig(cost: Cost) { return Object.entries(cost).some(([id, n]) => n > this.cap(id)); }
  private pay(cost: Cost, k = 1) { for (const [id, n] of Object.entries(cost)) this.s.res[id] = Math.max(0, this.has(id) - n * k); }
  prodMult(id: string) {
    const r = R[id]!;
    return this.m('prod.all') * this.m(`prod.${id}`) * (r.kind === 'basic' ? 1 : this.m(r.kind === 'mat' ? 'prod.mat' : 'prod.essence'));
  }
  /** Income per second before study and rituals. */
  income(): Record<string, number> {
    const out: Record<string, number> = {};
    for (const def of BUILDINGS) {
      const n = this.s.off[def.id] ? 0 : (this.s.b[def.id] ?? 0);
      if (n) for (const [id, v] of Object.entries(def.make)) out[id] = (out[id] ?? 0) + n * v;
    }
    for (const id of Object.keys(out)) out[id]! *= this.prodMult(id);
    return out;
  }
  tapGain(id: 'mana' | 'coin') { return Math.max(1, (this.income()[id] ?? 0) * 0.12) * this.m('tap'); }
  tap(id: 'mana' | 'coin') {
    const n = this.tapGain(id);
    this.gain(id, n);
    if (id === 'mana') { this.s.c.tapMana++; this.s.c.sinceTapMana = 0; } else this.s.c.tapCoin++;
    this.act();
    return n;
  }
  /** Sell materials, or give away coin and essence. */
  part(id: string, frac: number) {
    const n = this.has(id) * frac, r = R[id]!;
    this.s.res[id] = frac >= 1 ? 0 : this.has(id) - n;
    if (r.kind === 'mat') {
      this.gain('coin', n * r.price * this.m('prod.coin') ** 0.5);
      this.s.k.sold[id] = (this.s.k.sold[id] ?? 0) + n;
      if (id === 'slate' && this.s.res[id] === 0) this.s.c.slateEmptied = true;
    }
    this.act();
  }

  // ---- buildings -------------------------------------------------------------
  shown(id: string) {
    const d = B[id]!;
    if ((this.s.b[id] ?? 0) > 0) return true;
    if (d.need.hollow && !this.hollow) return false;
    if (Object.entries(d.need).some(([k, v]) => (this.s.lvl[k] ?? 0) < v!)) return false;
    return Object.keys(d.need).length > 0 || Object.keys(d.cost).every((c) => c === 'coin' || c === 'mana' || this.s.res[c] !== undefined);
  }
  cost(id: string, k = 1): Cost {
    const d = B[id]!, n = this.s.b[id] ?? 0, storage = Object.keys(d.eff).some((e) => e.startsWith('cap.'));
    // "cheap" bonuses multiply up, then act as a divisor so prices can never reach zero.
    const sum = (d.grow ** n * (d.grow ** k - 1)) / (d.grow - 1) / (storage ? 1 : this.m('cheap'));
    return Object.fromEntries(Object.entries(d.cost).map(([r, v]) => [r, v * sum]));
  }
  maxBuy(id: string) { let k = 0; while (k < 500 && this.can(this.cost(id, k + 1))) k++; return k; }
  build(id: string, k = 1) {
    const c = this.cost(id, k);
    if (k < 1 || !this.shown(id) || !this.can(c)) return false;
    this.pay(c);
    this.s.b[id] = (this.s.b[id] ?? 0) + k;
    if ((this.s.ritual['foundation'] ?? 0) > 0) this.s.c.builtDuring += k;
    this.dirty();
    if (id === 'dorm') this.tell('dorm');
    this.act();
    return true;
  }
  toggleOff(id: string) { if (this.s.off[id]) delete this.s.off[id]; else this.s.off[id] = true; this.dirty(); this.trimStudents(); this.act(); }

  // ---- study -----------------------------------------------------------------
  get hollow() { return !!this.s.secrets['eighth']; }
  schoolOpen(id: School) {
    if (id === 'hollow') return this.hollow;
    const need = SC[id]!.unlock;
    return need === 0 || (this.s.best[id] ?? 0) > 0 || SCHOOLS.some((x) => (this.s.lvl[x] ?? 0) >= need);
  }
  need(l: number, id?: School) { return TUNE.xp * (id === 'hollow' ? 8 : 1) * (1 + l) ** 1.35 * TUNE.xpGrow ** l; }
  /** Mana spent on study each second when there is enough of it. */
  studyCost(id: School) { return 0.8 * this.m('rate') * (1 + 0.12 * (this.s.lvl[id] ?? 0)); }
  studyMult(id: School) {
    const l = this.s.lvl[id] ?? 0;
    return this.m('study') * (this.s.main === id ? 2 : 1) * (l < (this.s.best[id] ?? 0) ? 2 * this.m('recall') : 1);
  }
  setStudy(id: School | null) {
    if (id && !this.schoolOpen(id)) return;
    this.s.study = id;
    if (id) { this.s.c.studied = [...this.s.c.studied, id].slice(-8); this.s.c.noStudy = 0; this.tell('study'); }
    this.act();
  }
  private learn(id: School, xp: number) {
    const s = this.s;
    let have = (s.xp[id] ?? 0) + xp, l = s.lvl[id] ?? 0, up = false;
    while (have >= this.need(l, id) && l < 120) { have -= this.need(l, id); l++; up = true; this.notes.push({ t: 'level', school: id, lvl: l });
      // The first few battle spells find their own places, so nobody walks into the quad unarmed.
      for (const d of SPELLS) if (d.kind === 'battle' && d.school === id && d.lvl === l && s.order.length < 3 && !s.order.includes(d.id)) s.order.push(d.id);
    }
    s.xp[id] = have;
    if (up) { s.lvl[id] = l; s.best[id] = Math.max(s.best[id] ?? 0, l); this.dirty(); }
  }
  beds() { return Math.floor(this.f('beds')); }
  freeStudents() { return this.beds() - Object.values(this.s.students).reduce((a, b) => a + b, 0); }
  assign(id: School, d: number) {
    const n = (this.s.students[id] ?? 0) + d;
    if (n < 0 || (d > 0 && this.freeStudents() < d)) return;
    this.s.students[id] = n; this.dirty(); this.act();
  }
  private trimStudents() {
    for (const id of SCHOOLS) while (this.freeStudents() < 0 && (this.s.students[id] ?? 0) > 0) this.s.students[id]!--;
  }

  // ---- spells ----------------------------------------------------------------
  knows(id: string) { const d = SP[id]!; return (this.s.lvl[d.school] ?? 0) >= d.lvl; }
  slots() { return 3 + this.f('slots') + Math.floor(Object.keys(this.s.cleared).length / 3); }
  canAuto(id: string) { return (this.s.k.casts[id] ?? 0) >= AUTO_AFTER; }
  ritualTime(d: Ritual) { return d.dur * this.m('ritual'); }
  workGain(d: Working): Cost {
    const k = 1.03 ** (this.s.lvl[d.school] ?? 0);
    return Object.fromEntries(Object.entries(d.gain).map(([id, v]) => [id, v * k * this.m('prod.all')]));
  }
  recharge(d: Working) { return d.cd / this.m('recharge'); }
  cast(id: string, byHand = true): boolean {
    const d = SP[id]!, s = this.s;
    if (!this.knows(id) || d.kind === 'battle') return false;
    if (d.kind === 'ritual') {
      if (this.has('mana') < d.mana) return false;
      const alive = (s.ritual[id] ?? 0) > 0;
      s.res['mana']! -= d.mana;
      s.ritual[id] = this.ritualTime(d);
      if (id === 'foundation') s.c.builtDuring = 0;
      if (byHand && id === 'hearth') s.c.hearthChain = alive ? s.c.hearthChain + 1 : 1;
      if (byHand) { s.c.sameRitual = s.c.lastRitual === id ? s.c.sameRitual + 1 : 1; s.c.lastRitual = id; }
      if (!alive) this.dirty();
    } else {
      if ((s.cd[id] ?? 0) > 0 || !this.can(d.cost)) return false;
      this.pay(d.cost);
      for (const [r, n] of Object.entries(this.workGain(d))) this.gain(r, n);
      s.cd[id] = this.recharge(d);
    }
    s.k.casts[id] = (s.k.casts[id] ?? 0) + 1;
    s.c.hist = [...s.c.hist, id].slice(-10);
    s.c.castTimes = [...s.c.castTimes, s.played].filter((t) => t > s.played - 60).slice(-60);
    if (byHand) { this.notes.push({ t: 'cast', spell: d }); s.c.sinceInput = 0; }
    this.check({ t: 'cast', id });
    return true;
  }
  toggleAuto(id: string) { if (this.s.auto[id]) delete this.s.auto[id]; else if (this.canAuto(id)) this.s.auto[id] = true; this.act(); }
  setOrder(order: string[]) {
    this.s.order = order.filter((id) => SP[id]?.kind === 'battle' && this.knows(id)).slice(0, this.slots());
    if (this.s.explore) { this.s.explore.idx = 0; this.s.explore.prog = 0; }
    this.act();
  }

  // ---- items -----------------------------------------------------------------
  itemShown(d: ItemDef) { return this.s.items[d.id] !== undefined || (this.s.lvl[d.school] ?? 0) >= d.need - 2; }
  craft(id: string) {
    const d = IT[id]!;
    if (this.s.items[id] !== undefined || (this.s.lvl[d.school] ?? 0) < d.need || !this.can(d.cost)) return false;
    this.pay(d.cost);
    this.s.items[id] = 0;
    if (!this.s.eq[d.slot]) this.s.eq[d.slot] = id;
    this.dirty(); this.act();
    return true;
  }
  enchantCost(id: string): Cost {
    const d = IT[id]!, n = this.s.items[id] ?? 0;
    return Object.fromEntries(Object.entries(d.cost).map(([k, v]) => [k, (v * 0.6 * 1.45 ** n) / this.m('enchant')]));
  }
  enchant(id: string) {
    const n = this.s.items[id];
    if (n === undefined || n >= 10 || !this.can(this.enchantCost(id))) return false;
    this.pay(this.enchantCost(id));
    this.s.items[id] = n + 1;
    this.dirty(); this.act();
    return true;
  }
  equip(id: string) {
    const d = IT[id]!;
    if (this.s.items[id] === undefined) return;
    this.s.eq[d.slot] = this.s.eq[d.slot] === id ? null : id;
    this.dirty(); this.act();
  }
  saveLoadout(i: number) { this.s.loadouts[i] = { eq: { ...this.s.eq }, order: [...this.s.order] }; }
  useLoadout(i: number) {
    const l = this.s.loadouts[i];
    if (!l) return;
    for (const slot of SLOTS) { const id = l.eq[slot]; this.s.eq[slot] = id && this.s.items[id] !== undefined ? id : null; }
    this.dirty(); this.setOrder(l.order);
  }
  private gear(k: 'atk' | 'hp' | 'def') {
    let n = 0;
    for (const slot of SLOTS) { const id = this.s.eq[slot]; if (id && IT[id]) n += IT[id][k] * (1 + 0.1 * (this.s.items[id] ?? 0)); }
    return n;
  }

  // ---- fighting --------------------------------------------------------------
  static power(l: number) { return 1.03 ** l * (1 + 0.06 * l); }
  stats() {
    return { atk: this.gear('atk'), hp: Math.round((60 + this.gear('hp')) * this.m('hp')), def: (2 + this.gear('def')) * this.m('def'), gear: 1 + this.gear('atk') / 10 };
  }
  spellDamage(school: School, base: number) { return base * Game.power(this.s.lvl[school] ?? 0) * this.stats().gear * this.m('dmg') * this.m(`dmg.${school}`); }
  enemyStats(id: string, tier: number) { const e = EN[id]!; return { hp: TUNE.hp * TUNE.hpGrow ** tier * TUNE.bump[tier]! * e.hp, atk: TUNE.atk * TUNE.atkGrow ** tier * e.atk }; }
  areaOpen(id: string) { const i = AREAS.findIndex((a) => a.id === id); return i === 0 ? SCHOOLS.some((x) => (this.s.lvl[x] ?? 0) >= 5) : (this.s.cleared[AREAS[i - 1]!.id] ?? 0) > 0; }
  explore(id: string) {
    if (!this.areaOpen(id)) return;
    this.s.explore = this.meet(id, 0, this.stats().hp);
    this.act();
  }
  leave() { this.s.explore = null; this.act(); }
  private meet(area: string, room: number, hp: number): Fight {
    const a = AR[area]!;
    const enemy = room >= ROOMS ? a.boss : a.enemies[(room + (this.s.clearedLife[area] ?? 0)) % a.enemies.length]!;
    const e = this.enemyStats(enemy, a.tier);
    return {
      area, room, enemy, hp, ehp: e.hp, emax: e.hp, shield: 0, idx: 0, prog: 0, atkT: 0, wandT: 0, time: 0, hits: 0, burn: 0, burnT: 0,
      weakT: 0, stunT: 0, hasteT: 0, stripT: 0, wardT: 0, revived: false, last: '', used: [], schools: [], rest: 0, rested: false, taken: 0,
    };
  }
  private strike(x: Fight, school: School, raw: number, spell: string) {
    const e = EN[x.enemy]!, has = (t: string) => e.traits.includes(t as never);
    x.hits++;
    if (!x.schools.includes(school)) x.schools.push(school);
    const strip = x.stripT > 0, pierce = school === 'hollow' && this.s.main === 'hollow';
    if (e.immune.includes(school)) { this.notes.push({ t: 'miss', why: 'immune' }); return 0; }
    if (has('mimic') && spell && spell === x.last) { this.notes.push({ t: 'miss', why: 'repeated' }); return 0; }
    if (has('warded') && x.wardT <= 0 && !strip && !pierce) { x.wardT = 9; this.notes.push({ t: 'miss', why: 'warded' }); return 0; }
    if (has('swift') && x.hits % 6 === 0) { this.notes.push({ t: 'miss', why: 'dodged' }); return 0; }
    let n = raw * (e.weak.includes(school) ? 1.6 : e.resist.includes(school) ? 0.55 : 1) * (strip ? 1.25 : 1);
    if (has('armoured') && !strip) n = Math.max(n * 0.25, n - x.emax * 0.008);
    x.ehp -= n;
    if (has('thorned')) this.hurt(x, this.enemyStats(x.enemy, AR[x.area]!.tier).atk * 0.18, false);
    this.notes.push({ t: 'hit', who: 'enemy', n, school });
    return n;
  }
  private hurt(x: Fight, atk: number, blow = true) {
    const def = this.stats().def;
    let n = (atk * atk) / (atk + def);
    const soak = Math.min(x.shield, n);
    x.shield -= soak; n -= soak;
    x.hp -= n;
    if (blow) { x.taken++; this.notes.push({ t: 'hit', who: 'you', n }); }
    return n;
  }
  private heal(x: Fight, n: number) { const max = this.stats().hp; const h = Math.min(n, max - x.hp); if (h > 0) { x.hp += h; if (h > max * 0.02) this.notes.push({ t: 'heal', n: h }); } }
  private battleCast(x: Fight, d: Battle) {
    const fx = d.fx, src = fx.again ? (SP[x.last] as Battle | undefined) : d;
    if (!x.used.includes(d.id)) x.used.push(d.id);
    this.s.k.casts[d.id] = (this.s.k.casts[d.id] ?? 0) + 1;
    this.notes.push({ t: 'cast', spell: d });
    if (!src) return;
    const f = src.fx, sc = src.school, scale = Game.power(this.s.lvl[sc] ?? 0) ** 0.55 * this.m('hp');
    const tier = 1.45 ** AR[x.area]!.tier;
    if (f.blood) x.hp -= this.stats().hp * f.blood;
    if (f.strip) x.stripT = Math.max(x.stripT, 4);
    if (f.shield) x.shield = Math.max(x.shield, f.shield * scale * tier ** 0.5);
    if (f.heal) this.heal(x, f.heal * scale * tier ** 0.5);
    if (f.weaken) x.weakT = Math.max(x.weakT, f.weaken);
    if (f.stun) x.stunT = Math.max(x.stunT, f.stun);
    if (f.haste) x.hasteT = Math.max(x.hasteT, f.haste);
    // A mimic compares spells, so later hits of the same cast are not repeats.
    const prev = x.last;
    let dealt = 0;
    if (f.dmg) for (let i = 0; i < (f.hits ?? 1) && x.ehp > 0; i++) dealt += this.strike(x, sc, this.spellDamage(sc, f.dmg), prev === src.id ? src.id : '');
    if (f.burn && !EN[x.enemy]!.immune.includes(sc)) {
      if (!x.schools.includes(sc)) x.schools.push(sc);
      x.burn = Math.max(x.burnT > 0 ? x.burn : 0, (this.spellDamage(sc, f.burn) * this.m('burn')) / 5); x.burnT = 5;
    }
    const leech = (f.leech ?? 0) + this.m('leech') - 1;
    if (leech > 0 && dealt > 0) this.heal(x, Math.min(dealt * leech, this.stats().hp * leech * 0.5));
    x.last = src.id;
  }
  private fight(dt: number) {
    const s = this.s, x = s.explore!;
    if (x.rest > 0) {
      x.rest -= dt;
      if (x.rest <= 0) { const next = this.meet(x.area, x.room, x.hp); next.shield = x.shield * 0.5; s.explore = next; }
      return;
    }
    const a = AR[x.area]!, e = EN[x.enemy]!, es = this.enemyStats(x.enemy, a.tier), has = (t: string) => e.traits.includes(t as never), max = this.stats().hp;
    x.time += dt;
    for (const k of ['weakT', 'hasteT', 'stripT', 'wardT'] as const) x[k] = Math.max(0, x[k] - dt);
    if (x.burnT > 0) { x.burnT -= dt; x.ehp -= x.burn * dt; }
    if (has('mending')) x.ehp = Math.min(x.emax, x.ehp + x.emax * 0.012 * dt);
    const speed = x.hasteT > 0 ? 1.6 : 1;
    // Wand
    const w = s.eq.wand ? IT[s.eq.wand]! : null;
    x.wandT += dt * speed;
    if (x.wandT >= 1.6) {
      x.wandT = 0;
      if (w) this.strike(x, w.school, this.stats().atk * Game.power(s.lvl[w.school] ?? 0) * this.m('dmg') * this.m(`dmg.${w.school}`), '');
      else { x.hits++; if (!has('armoured')) x.ehp -= 2; }
    }
    // Spells, in order
    const order = s.order.filter((id) => this.knows(id));
    if (order.length) {
      if (x.idx >= order.length) x.idx = 0;
      if (has('silencing') && x.idx === 0) {
        if (order.length === 1) x.prog = 0;
        else x.idx = 1;
      }
      const d = SP[order[x.idx]!] as Battle;
      if (!(has('silencing') && order.length === 1)) x.prog += dt * speed;
      if (x.prog >= d.cast) { x.prog = 0; this.battleCast(x, d); x.idx = (x.idx + 1) % order.length; }
    }
    // Enemy
    if (x.stunT > 0) x.stunT -= dt;
    else if (x.ehp > 0) {
      x.atkT += dt;
      if (x.atkT >= e.speed) {
        x.atkT = 0;
        const n = this.hurt(x, es.atk * e.speed * 0.5 * (x.weakT > 0 ? 0.6 : 1) * (has('enraging') ? 1 + x.time * 0.025 : 1));
        if (has('draining')) x.ehp = Math.min(x.emax, x.ehp + (n / max) * x.emax * 0.5);
      }
    }
    if (x.ehp <= 0) {
      if (has('undying') && !x.revived) { x.revived = true; x.ehp = x.emax * 0.4; x.burnT = 0; return; }
      return this.won(x);
    }
    if (x.hp <= 0) {
      s.k.losses[x.area] = (s.k.losses[x.area] ?? 0) + 1;
      this.notes.push({ t: 'defeat', area: x.area });
      s.explore = null; s.again = false;
      this.check({ t: 'tick' });
    }
  }
  private won(x: Fight) {
    const s = this.s, a = AR[x.area]!, boss = x.room >= ROOMS, max = this.stats().hp;
    s.k.kills[x.enemy] = (s.k.kills[x.enemy] ?? 0) + 1;
    this.notes.push({ t: 'kill', enemy: x.enemy });
    for (const [id, n] of Object.entries(a.loot)) this.gain(id, n * (boss ? 6 : 1) * this.m('loot') * this.m('prod.all'));
    this.check({ t: 'kill', enemy: x.enemy, boss, area: x.area, schools: [...x.schools], used: [...x.used], spells: x.used.length, hpFrac: x.hp / max, time: x.time, hitsTaken: x.taken });
    this.heal(x, max * 0.35);
    if (boss) {
      const first = !s.cleared[a.id];
      s.cleared[a.id] = (s.cleared[a.id] ?? 0) + 1;
      s.clearedLife[a.id] = (s.clearedLife[a.id] ?? 0) + 1;
      if (first && a.id === 'vault') this.tell('word');
      if (first && a.id === 'door') this.tell('headmaster');
      this.dirty();
      this.notes.push({ t: 'clear', area: a.id, first });
      s.explore = s.again ? this.meet(a.id, 0, max) : null;
      return;
    }
    x.room++; x.rest = AFTER_KILL; x.ehp = 0;
  }

  // ---- retirement --------------------------------------------------------------
  tenureGain() {
    const s = this.s;
    const levels = SCHOOLS.reduce((n, x) => n + (s.lvl[x] ?? 0), 0);
    return Math.floor(levels / 20) + AREAS.reduce((n, a) => n + (s.clearedLife[a.id] ? a.tier + 1 : 0), 0);
  }
  canRetire() { return Object.keys(this.s.clearedLife).length > 0; }
  retire(main: School) {
    if (!this.canRetire() || !this.schoolOpen(main)) return false;
    const s = this.s;
    s.tenure += this.tenureGain();
    s.life++; s.lifeT = 0; s.main = main; s.res = {}; s.b = {}; s.off = {}; s.lvl = {}; s.xp = {}; s.study = null; s.students = {};
    s.ritual = {}; s.cd = {}; s.items = {}; s.eq = { wand: null, robe: null, hat: null, ring: null, charm: null };
    s.explore = null; s.again = false; s.clearedLife = {}; s.c = freshCounters(); s.order = [];
    this.dirty();
    this.tell(s.life === 2 ? 'retire1' : s.life === 3 ? 'retire2' : s.life >= 5 ? 'retire4' : '');
    this.grantStart();
    this.refresh();
    return true;
  }
  /** The endowment is worth far more than the empty stores hold, so it is allowed to overfill them. */
  private grantStart(ranks = this.f('start')) {
    if (ranks <= 0) return;
    const n = 60 * 2.6 ** ranks;
    for (const [id, k] of Object.entries({ coin: 1, mana: 0.6, wood: 0.5, slate: 0.35 })) this.s.res[id] = Math.max(this.has(id), n * k);
  }
  rankCost(id: string) { const t = TN[id]!; return t.cost + t.step * (this.s.ranks[id] ?? 0); }
  buyRank(id: string) {
    const t = TN[id]!, n = this.s.ranks[id] ?? 0;
    if (n >= t.max || this.s.tenure < this.rankCost(id)) return false;
    this.s.tenure -= this.rankCost(id);
    this.s.ranks[id] = n + 1;
    this.dirty();
    if (id === 'fund' && this.s.lifeT < 120) this.grantStart();
    return true;
  }
  endingOpen(id: string) {
    if (!this.s.cleared['door']) return false;
    return id !== 'eighth' || (this.names() >= 50 && (this.s.best['hollow'] ?? 0) >= 40);
  }
  /** Students' names restored. "Nobody" is a secret, but is not on the register. */
  names() { return Object.keys(this.s.secrets).filter((id) => id !== 'eighth').length; }

  // ---- secrets and journal -----------------------------------------------------
  /** Opening the page of a thing writes any hint attached to it in the margin. */
  look(at: string) { let found = false; for (const x of SECRETS) if (x.at === at && !this.s.notes[x.id]) { this.s.notes[x.id] = true; found = true; } this.s.seen[at] = true; return found; }
  tell(id: string) { if (id && !this.s.journal.includes(id)) { this.s.journal.push(id); this.notes.push({ t: 'journal', id }); } }
  private act() { this.s.c.sinceInput = 0; this.refresh(); this.check({ t: 'act' }); }
  private refresh() { const c = this.s.c; c.capMat = this.cap('wood'); c.capCoin = this.cap('coin'); c.beds = this.beds(); }
  check(e: GameEvent) {
    for (const x of SECRETS) {
      if (this.s.secrets[x.id] || !x.when(this.s, e)) continue;
      this.s.secrets[x.id] = this.s.played || 1;
      this.s.notes[x.id] = true;
      this.dirty();
      this.notes.push({ t: 'secret', secret: x });
      const n = this.names();
      if (x.id === 'eighth') this.tell('hollow');
      else if (n >= 1) this.tell('names');
      if (n >= 30) this.tell('names30');
      if (n >= 50) this.tell('names50');
    }
  }

  // ---- time ----------------------------------------------------------------------
  tick(dt: number, away = false) {
    const s = this.s, c = s.c;
    s.played += dt; s.lifeT += dt;
    // Rituals: count down, and keep the automatic ones lit.
    for (const id of Object.keys(s.ritual)) {
      const left = s.ritual[id]!;
      if (left <= 0) continue;
      if (left > dt) { s.ritual[id] = left - dt; continue; }
      const d = SP[id] as Ritual, need = Math.ceil((dt - left) / this.ritualTime(d) + 1e-9), price = d.mana * need;
      if (s.auto[id] && this.has('mana') - price >= 0) {
        s.res['mana']! -= price;
        s.ritual[id] = left + need * this.ritualTime(d) - dt;
        c.hist = [...c.hist, id].slice(-10);
      } else { s.ritual[id] = 0; this.dirty(); if (id === 'hearth') c.hearthChain = 0; }
    }
    for (const id of Object.keys(s.auto)) {
      const d = SP[id]!;
      if (!this.knows(id)) continue;
      if (d.kind === 'ritual' && !((s.ritual[id] ?? 0) > 0) && this.has('mana') - d.mana >= this.cap('mana') * 0.05) this.cast(id, false);
      if (d.kind === 'working' && !((s.cd[id] ?? 0) > dt) && Object.keys(d.gain).some((r) => this.has(r) < this.cap(r) * 0.995)) {
        const times = Math.max(1, Math.floor(dt / this.recharge(d)));
        // Automatic workings leave a tenth of the store alone.
        for (let i = 0; i < times; i++) {
          if (!Object.entries(d.cost).every(([r, n]) => this.has(r) - n >= this.cap(r) * 0.1)) break;
          s.cd[id] = 0;
          if (!this.cast(id, false)) break;
        }
      }
    }
    for (const id of Object.keys(s.cd)) s.cd[id] = Math.max(0, s.cd[id]! - dt);
    const inc = this.income();
    for (const id of Object.keys(inc)) this.gain(id, inc[id]! * dt);
    // Study
    if (s.study) {
      const want = this.studyCost(s.study) * dt;
      const spare = Math.max(0, this.has('mana') - this.cap('mana') * s.reserve);
      const use = Math.min(want, spare);
      if (use > 0) { s.res['mana']! -= use; this.learn(s.study, use * this.studyMult(s.study)); }
      c.noStudy = 0;
    } else c.noStudy += dt;
    for (const id of SCHOOLS) { const k = s.students[id] ?? 0; if (k > 0) this.learn(id, k * 0.06 * this.studyCost(id) * this.studyMult(id) * dt); }
    // Counters
    c.sinceTapMana += dt; c.sinceInput += dt;
    c.manaFull = this.has('mana') >= this.cap('mana') * 0.995 ? c.manaFull + dt : 0;
    for (const id of Object.keys(s.b)) { if (s.off[id]) c.offFor[id] = (c.offFor[id] ?? 0) + dt; else if (c.offFor[id]) delete c.offFor[id]; }
    if (s.explore && !away) this.fight(dt);
    this.slow += dt;
    if (this.slow >= 1) {
      this.slow = 0;
      this.refresh();
      if (this.f('steward') > 0) for (const id of Object.keys(s.steward)) if (s.steward[id] && this.shown(id)) {
        const cost = this.cost(id);
        const storage = Object.keys(B[id]!.eff).some((e) => e.startsWith('cap.'));
        if (Object.entries(cost).every(([r, n]) => this.has(r) * (storage ? 1 : 0.5) >= n)) { const quiet = c.sinceInput; this.build(id); c.sinceInput = quiet; }
      }
      this.check({ t: 'tick' });
    }
  }
  awayLimit() { return (12 + this.f('offline')) * 3600; }
  /** Catch up after time away. Exploration waits for you. */
  away(secs: number) {
    const t = Math.min(secs, this.awayLimit()), before = { ...this.s.res }, lv = { ...this.s.lvl };
    const steps = Math.min(3000, Math.max(1, Math.ceil(t / 5)));
    for (let i = 0; i < steps; i++) this.tick(t / steps, true);
    const gained: Record<string, number> = {};
    for (const [id, n] of Object.entries(this.s.res)) if (n - (before[id] ?? 0) > 0.5) gained[id] = n - (before[id] ?? 0);
    const levels: Record<string, number> = {};
    for (const [id, n] of Object.entries(this.s.lvl)) if (n > (lv[id] ?? 0)) levels[id] = n - (lv[id] ?? 0);
    return { t, gained, levels };
  }
}
