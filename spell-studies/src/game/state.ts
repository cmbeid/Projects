import type { School, Slot } from '../data/types';

export type GameEvent =
  | { t: 'tick' }
  | { t: 'cast'; id: string }
  | { t: 'act' }
  | { t: 'kill'; enemy: string; boss: boolean; area: string; schools: School[]; used: string[]; spells: number; hpFrac: number; time: number; hitsTaken: number };

export interface Fight {
  area: string; room: number; enemy: string; hp: number; ehp: number; emax: number; shield: number;
  idx: number; prog: number; atkT: number; wandT: number; time: number; hits: number;
  burn: number; burnT: number; weakT: number; stunT: number; hasteT: number; stripT: number; wardT: number;
  revived: boolean; last: string; used: string[]; schools: School[]; rest: number; rested: boolean; taken: number;
}

/** Counters that the secret storylines look at. Reset each life. */
export interface Counters {
  tapMana: number; tapCoin: number; sinceTapMana: number; sinceInput: number; noStudy: number; manaFull: number;
  offFor: Record<string, number>; studied: string[]; hist: string[]; castTimes: number[]; hearthChain: number;
  sameRitual: number; lastRitual: string; builtDuring: number; slateEmptied: boolean; capMat: number; capCoin: number; beds: number;
}

export interface State {
  v: 1; clock: number; played: number; life: number; lifeT: number; main: School | null;
  res: Record<string, number>; b: Record<string, number>; off: Record<string, boolean>; steward: Record<string, boolean>;
  lvl: Record<string, number>; xp: Record<string, number>; best: Record<string, number>;
  study: School | null; reserve: number; students: Record<string, number>;
  ritual: Record<string, number>; cd: Record<string, number>; auto: Record<string, boolean>;
  items: Record<string, number>; eq: Record<Slot, string | null>; order: string[];
  loadouts: ({ eq: Record<Slot, string | null>; order: string[] } | null)[];
  explore: Fight | null; again: boolean; cleared: Record<string, number>; clearedLife: Record<string, number>;
  secrets: Record<string, number>; notes: Record<string, true>; seen: Record<string, true>;
  journal: string[]; tenure: number; ranks: Record<string, number>; endings: Record<string, number>;
  c: Counters; k: { casts: Record<string, number>; kills: Record<string, number>; losses: Record<string, number>; sold: Record<string, number> };
  set: { music: number; sfx: number; text: number; calm: boolean; contrast: boolean };
}

export const freshCounters = (): Counters => ({
  tapMana: 0, tapCoin: 0, sinceTapMana: 0, sinceInput: 0, noStudy: 0, manaFull: 0, offFor: {}, studied: [], hist: [], castTimes: [],
  hearthChain: 0, sameRitual: 0, lastRitual: '', builtDuring: 0, slateEmptied: false, capMat: 0, capCoin: 0, beds: 0,
});

export const newState = (clock = 0): State => ({
  v: 1, clock, played: 0, life: 1, lifeT: 0, main: null, res: {}, b: {}, off: {}, steward: {}, lvl: {}, xp: {}, best: {},
  study: null, reserve: 0.1, students: {}, ritual: {}, cd: {}, auto: {}, items: {},
  eq: { wand: null, robe: null, hat: null, ring: null, charm: null }, order: [], loadouts: [null, null, null],
  explore: null, again: false, cleared: {}, clearedLife: {}, secrets: {}, notes: {}, seen: {}, journal: ['start'],
  tenure: 0, ranks: {}, endings: {}, c: freshCounters(), k: { casts: {}, kills: {}, losses: {}, sold: {} },
  set: { music: 0.6, sfx: 0.7, text: 1, calm: false, contrast: false },
});
