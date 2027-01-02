import type { Rng } from './rng';

export type Slot = 'gun' | 'vest' | 'shoes';
export type Element = 'spicy' | 'static' | 'frosty';
export type Grail = 'bogo' | 'norefunds' | 'loyalty';
export type GunBase = 'stapler' | 'receipt' | 'popcorn' | 'scanner' | 'gumball';
export type AffixKey =
  | 'dmg' | 'rate' | 'mag' | 'crit' | 'critDmg' | 'leech' | 'pierce' | 'multi'
  | 'hp' | 'regen' | 'armor' | 'speed' | 'dash' | 'magnet';

export interface Item {
  id: number; slot: Slot; base: string; name: string;
  rarity: number; ilvl: number; up: number;
  affixes: { k: AffixKey; v: number }[];
  element?: Element; grail?: Grail;
}

export const RARITY = [
  { name: 'Clearance', color: '#c9bfae', mult: 1 },
  { name: 'Regular', color: '#63d471', mult: 1.12 },
  { name: 'Premium', color: '#45b6ff', mult: 1.27 },
  { name: 'Designer', color: '#ff6fb5', mult: 1.45 },
  { name: 'Grail', color: '#ffc530', mult: 1.7 },
] as const;

export const ELEMENT: Record<Element, { name: string; color: string; text: string }> = {
  spicy: { name: 'Spicy', color: '#ff7a33', text: 'Sets targets alight' },
  static: { name: 'Static', color: '#7df3ff', text: 'Arcs to a nearby target' },
  frosty: { name: 'Frosty', color: '#b9d8ff', text: 'Slows targets' },
};

export const GRAIL: Record<Grail, { name: string; text: string }> = {
  bogo: { name: 'Two-for-One', text: 'Every other shot fires twice' },
  norefunds: { name: 'No Refunds', text: 'Kills explode' },
  loyalty: { name: 'Loyalty Card', text: 'Hitting one target again and again adds up to 80% damage' },
};

export interface GunDef {
  name: string; dmg: number; rate: number; spread: number; speed: number; range: number;
  mag: number; reload: number; pellets: number; pierce: number; blast: number; kick: number;
}
export const GUNS: Record<GunBase, GunDef> = {
  stapler: { name: 'Stapler', dmg: 15, rate: 4, spread: 0.04, speed: 17, range: 9, mag: 14, reload: 0.9, pellets: 1, pierce: 0, blast: 0, kick: 0.5 },
  receipt: { name: 'Receipt Printer', dmg: 6.5, rate: 11, spread: 0.13, speed: 16, range: 8, mag: 40, reload: 1.3, pellets: 1, pierce: 0, blast: 0, kick: 0.3 },
  popcorn: { name: 'Popcorn Cannon', dmg: 7.5, rate: 1.6, spread: 0.3, speed: 15, range: 5.5, mag: 6, reload: 1.3, pellets: 7, pierce: 0, blast: 0, kick: 1.6 },
  scanner: { name: 'Barcode Scanner', dmg: 46, rate: 1.4, spread: 0, speed: 32, range: 12, mag: 6, reload: 1.2, pellets: 1, pierce: 3, blast: 0, kick: 1.2 },
  gumball: { name: 'Gumball Launcher', dmg: 40, rate: 1.3, spread: 0.05, speed: 10, range: 8, mag: 5, reload: 1.5, pellets: 1, pierce: 0, blast: 1.7, kick: 1.3 },
};

interface AffixDef { slot: Slot; min: number; max: number; label: (v: number) => string; names: string }
const pct = (v: number) => `${Math.round(v * 100)}%`;
export const AFFIX: Record<AffixKey, AffixDef> = {
  dmg: { slot: 'gun', min: 0.08, max: 0.25, label: (v) => `+${pct(v)} damage`, names: 'Heavy-Duty' },
  rate: { slot: 'gun', min: 0.08, max: 0.22, label: (v) => `+${pct(v)} fire rate`, names: 'Express' },
  mag: { slot: 'gun', min: 0.2, max: 0.6, label: (v) => `+${pct(v)} magazine`, names: 'Family-Size' },
  crit: { slot: 'gun', min: 0.05, max: 0.15, label: (v) => `+${pct(v)} crit chance`, names: 'Precision' },
  critDmg: { slot: 'gun', min: 0.2, max: 0.6, label: (v) => `+${pct(v)} crit damage`, names: 'Savage' },
  leech: { slot: 'gun', min: 0.01, max: 0.03, label: (v) => `${(v * 100).toFixed(1)}% life steal`, names: 'Thirsty' },
  pierce: { slot: 'gun', min: 1, max: 1, label: (v) => `+${v} pierce`, names: 'Piercing' },
  multi: { slot: 'gun', min: 1, max: 1, label: (v) => `+${v} projectile`, names: 'Bonus-Pack' },
  hp: { slot: 'vest', min: 0.1, max: 0.3, label: (v) => `+${pct(v)} vest health`, names: 'Padded' },
  regen: { slot: 'vest', min: 0.4, max: 1.4, label: (v) => `+${v.toFixed(1)} health per second`, names: 'Cozy' },
  armor: { slot: 'vest', min: 0.04, max: 0.12, label: (v) => `-${pct(v)} damage taken`, names: 'Riveted' },
  speed: { slot: 'shoes', min: 0.03, max: 0.08, label: (v) => `+${pct(v)} move speed`, names: 'Brisk' },
  dash: { slot: 'shoes', min: 0.08, max: 0.22, label: (v) => `-${pct(v)} dash cooldown`, names: 'Slippery' },
  magnet: { slot: 'shoes', min: 0.3, max: 0.9, label: (v) => `+${pct(v)} pickup radius`, names: 'Sticky' },
};

const VESTS = ['Mascot Torso', 'Hi-Vis Vest', 'Puffer Jacket'];
const SHOES = ['Food-Court Clogs', 'Display Sneakers', 'Light-Up Trainers'];
export const MAX_UPGRADE = 5;

/** Item power growth per floor. Enemy health grows at a similar pace (see enemies in game.ts). */
export const power = (ilvl: number) => Math.pow(1.2, ilvl - 1);
const scale = (it: Item) => power(it.ilvl) * RARITY[it.rarity]!.mult * (1 + it.up * 0.08);
export const affix = (it: Item | null | undefined, k: AffixKey) =>
  it ? it.affixes.reduce((a, x) => a + (x.k === k ? x.v : 0), 0) : 0;

let nextId = 1;
export const reserveIds = (items: (Item | null)[]) => { for (const i of items) if (i) nextId = Math.max(nextId, i.id + 1); };

export function rollRarity(rng: Rng, floor: number, min = 0): number {
  const f = Math.min(floor, 18);
  const w = [Math.max(6, 46 - f * 3), 32, 15 + f, 5 + f * 0.8, 1.2 + f * 0.35];
  return Math.max(min, rng.weighted(w));
}

export function rollItem(rng: Rng, floor: number, opts: { min?: number; luck?: number; slot?: Slot; base?: GunBase; rarity?: number } = {}): Item {
  const slot = opts.slot ?? (opts.base ? 'gun' : (['gun', 'vest', 'shoes'] as const)[rng.weighted([62, 20, 18])]!);
  const rarity = opts.rarity ?? rollRarity(rng, floor + (opts.luck ?? 0), opts.min);
  const base = slot === 'gun' ? opts.base ?? (rng.pick(Object.keys(GUNS)) as GunBase)
    : rng.pick(slot === 'vest' ? VESTS : SHOES);
  const pool = (Object.keys(AFFIX) as AffixKey[]).filter((k) => AFFIX[k].slot === slot);
  const affixes: Item['affixes'] = [];
  for (let n = Math.min(rarity, pool.length); n > 0; n--) {
    const k = pool.splice(rng.int(0, pool.length - 1), 1)[0]!;
    affixes.push({ k, v: AFFIX[k].min + (AFFIX[k].max - AFFIX[k].min) * rng.next() });
  }
  const it: Item = { id: nextId++, slot, base, rarity, ilvl: floor, up: 0, affixes, name: '' };
  const parts: string[] = [];
  if (slot === 'gun') {
    if (rarity > 0 && rng.chance(0.2 + rarity * 0.15)) it.element = rng.pick(['spicy', 'static', 'frosty'] as const);
    if (rarity === 4) it.grail = rng.pick(['bogo', 'norefunds', 'loyalty'] as const);
  }
  if (it.grail) parts.push(GRAIL[it.grail].name);
  else if (rarity === 0) parts.push(rng.pick(['Dented', 'Returned', 'Open-Box']));
  else parts.push(AFFIX[affixes[0]!.k].names);
  if (it.element) parts.push(ELEMENT[it.element].name);
  parts.push(slot === 'gun' ? GUNS[base as GunBase].name : base);
  it.name = parts.join(' ');
  return it;
}

export interface GunStats extends GunDef { crit: number; critMult: number; leech: number; dps: number }
export function gunStats(it: Item): GunStats {
  const d = GUNS[it.base as GunBase];
  const s: GunStats = {
    ...d,
    dmg: d.dmg * scale(it) * (1 + affix(it, 'dmg')),
    rate: d.rate * (1 + affix(it, 'rate')),
    mag: Math.round(d.mag * (1 + affix(it, 'mag'))),
    pellets: d.pellets + affix(it, 'multi'),
    pierce: d.pierce + affix(it, 'pierce'),
    crit: 0.05 + affix(it, 'crit'),
    critMult: 1.75 + affix(it, 'critDmg'),
    leech: affix(it, 'leech'),
    dps: 0,
  };
  const burst = s.dmg * s.pellets * s.rate * (1 + s.crit * (s.critMult - 1));
  const empty = s.mag / s.rate;
  s.dps = burst * (empty / (empty + s.reload)) * (it.element ? 1.15 : 1) * (it.grail ? 1.3 : 1);
  return s;
}

export const vestHp = (it: Item) => 32 * scale(it) * (1 + affix(it, 'hp'));
export const shoeSpeed = (it: Item) => 0.04 * RARITY[it.rarity]!.mult * (1 + it.up * 0.08) + affix(it, 'speed');

/** One comparable number per slot; only meaningful between items in the same slot. */
export function score(it: Item): number {
  if (it.slot === 'gun') return gunStats(it).dps;
  if (it.slot === 'vest') return vestHp(it) * (1 + affix(it, 'armor') * 2) + affix(it, 'regen') * 12;
  return 100 * (shoeSpeed(it) * 5 + affix(it, 'dash') + affix(it, 'magnet') * 0.2);
}

export const scrapValue = (it: Item) => Math.round((4 + it.rarity * 6) * Math.pow(1.15, it.ilvl - 1) * (1 + it.up * 0.5));
export const upgradeCost = (it: Item) => Math.round((12 + it.rarity * 9) * Math.pow(1.15, it.ilvl - 1) * (1 + it.up * 0.7));

export interface Loadout { guns: [Item, Item | null]; vest: Item | null; shoes: Item | null }
export function bodyStats(l: Loadout) {
  return {
    maxHp: Math.round(100 + (l.vest ? vestHp(l.vest) : 0)),
    regen: affix(l.vest, 'regen'),
    armor: affix(l.vest, 'armor'),
    speed: 4.5 * (1 + (l.shoes ? shoeSpeed(l.shoes) : 0)),
    dashCd: 2 * (1 - affix(l.shoes, 'dash')),
    magnet: 1.7 * (1 + affix(l.shoes, 'magnet')),
  };
}
