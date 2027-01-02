import { reserveIds, rollItem, type Item, type Loadout } from './loot';
import type { Owned } from './perks';
import { Rng } from './rng';

export interface Save { v: 1; level: number; xp: number; picks: number; perks: Owned; floor: number; best: number; coins: number; gear: Loadout; bag: Item[]; muted: boolean }
const KEY = 'closing-time-v1';
export const BAG_SIZE = 12;

export function fresh(): Save {
  const gun = rollItem(new Rng(1), 1, { base: 'stapler', rarity: 0 });
  return { v: 1, level: 1, xp: 0, picks: 0, perks: {}, floor: 1, best: 1, coins: 0, gear: { guns: [gun, null], vest: null, shoes: null }, bag: [], muted: false };
}
export function load(): Save | null {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Save | null;
    if (s?.v !== 1 || !s.gear?.guns?.[0] || !Array.isArray(s.bag)) return null;
    reserveIds([...s.gear.guns, s.gear.vest, s.gear.shoes, ...s.bag]);
    // Saves from before levels and perks existed.
    return { ...s, level: s.level ?? 1, xp: s.xp ?? 0, picks: s.picks ?? 0, perks: s.perks ?? {} };
  } catch { return null; }
}
export function store(s: Save) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* private mode: play on without saving */ } }
