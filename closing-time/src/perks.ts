import type { Rng } from './rng';

/** Every perk boils down to adding numbers to these; game.ts reads the totals. */
export type Mod =
  | 'dmg' | 'rate' | 'reload' | 'mag' | 'crit' | 'critDmg' | 'range' | 'pierce' | 'multi' | 'bounce' | 'homing'
  | 'hp' | 'armor' | 'regen' | 'leech' | 'killHeal' | 'block' | 'revive' | 'thorns'
  | 'speed' | 'dash' | 'dashKill' | 'dashBoom' | 'magnet' | 'coins' | 'xp' | 'luck' | 'powerTime' | 'powerDrop'
  | 'burn' | 'chill' | 'arc' | 'shards' | 'killBoom' | 'low' | 'fresh' | 'near' | 'far' | 'boss' | 'first' | 'last' | 'orbit' | 'buddy' | 'reloadRing';
export type Mods = Partial<Record<Mod, number>>;
export type Kind = 'attack' | 'guard' | 'move' | 'luck' | 'effect' | 'gadget';
export interface Perk { id: string; name: string; text: string; max: number; kind: Kind; rare?: boolean; mods: Mods }

export const KIND_COLOR: Record<Kind, string> = { attack: '#ff6b57', guard: '#45b6ff', move: '#63e08a', luck: '#ffc530', effect: '#ff8a3d', gadget: '#ff6fb5' };
const p = (id: string, name: string, kind: Kind, max: number, text: string, mods: Mods, rare = false): Perk => ({ id, name, kind, max, text, mods, rare });

export const PERKS: Perk[] = [
  p('grip', 'Firm Grip', 'attack', 5, '+12% damage', { dmg: 0.12 }),
  p('espresso', 'Double Espresso', 'attack', 5, '+10% fire rate', { rate: 0.1 }),
  p('hands', 'Quick Hands', 'attack', 4, '15% faster reload', { reload: 0.15 }),
  p('bulk', 'Bulk Order', 'attack', 4, '+25% magazine', { mag: 0.25 }),
  p('eye', 'Sharp Eye', 'attack', 5, '+6% crit chance', { crit: 0.06 }),
  p('print', 'Fine Print', 'attack', 4, '+30% crit damage', { critDmg: 0.3 }),
  p('receipt', 'Long Receipt', 'attack', 3, '+15% range', { range: 0.15 }),
  p('punch', 'Hole Punch', 'attack', 2, 'Shots pass through 1 more target', { pierce: 1 }, true),
  p('more', 'Buy One More', 'attack', 2, '+1 projectile, -12% damage', { multi: 1, dmg: -0.12 }, true),
  p('bands', 'Rubber Bands', 'attack', 2, 'Shots bounce off walls once more', { bounce: 1 }),
  p('track', 'Product Tracking', 'attack', 1, 'Shots curve toward targets', { homing: 1 }, true),
  p('space', 'Personal Space', 'attack', 2, '+20% damage to close targets', { near: 0.2 }),
  p('call', 'Long-Distance Call', 'attack', 2, '+20% damage to far targets', { far: 0.2 }),
  p('desk', 'Complaints Desk', 'attack', 3, '+25% damage to bosses and elites', { boss: 0.25 }),
  p('shift', 'Last Shift', 'attack', 2, '+35% damage below 40% health', { low: 0.35 }),
  p('start', 'Fresh Start', 'attack', 2, '+18% damage above 90% health', { fresh: 0.18 }),
  p('open', 'Grand Opening', 'attack', 1, 'First shot of a magazine deals triple', { first: 2 }),
  p('final', 'Everything Must Go', 'attack', 1, 'Last shot of a magazine deals triple', { last: 2 }),
  p('lunch', 'Packed Lunch', 'guard', 5, '+15% max health', { hp: 0.15 }),
  p('wrap', 'Bubble Wrap', 'guard', 4, '6% less damage taken', { armor: 0.06 }),
  p('sofa', 'Staff Room Sofa', 'guard', 3, 'Heal 0.5% health a second', { regen: 0.005 }),
  p('points', 'Loyalty Points', 'guard', 3, '+1% life steal', { leech: 0.01 }),
  p('sample', 'Free Samples', 'guard', 3, 'Heal 1.5% health per kill', { killHeal: 0.015 }),
  p('hat', 'Hard Hat', 'guard', 2, 'Block 1 more hit in every shop', { block: 1 }),
  p('warranty', 'Extended Warranty', 'guard', 1, 'Survive a killing blow once a floor', { revive: 1 }, true),
  p('badge', 'Spiky Badge', 'guard', 3, 'Hurt whatever touches you', { thorns: 1 }),
  p('heelies', 'Wheelie Shoes', 'move', 4, '+7% move speed', { speed: 0.07 }),
  p('wet', 'Wet Floor', 'move', 3, 'Dash recharges 15% faster', { dash: 0.15 }),
  p('momentum', 'Momentum', 'move', 2, 'Kills take 0.4 s off the dash', { dashKill: 0.4 }),
  p('slam', 'Body Slam', 'move', 3, 'Dashes end in a blast', { dashBoom: 1 }),
  p('fridge', 'Fridge Magnet', 'luck', 2, '+50% pickup radius', { magnet: 0.5 }),
  p('tips', 'Tip Jar', 'luck', 3, '+30% coins', { coins: 0.3 }),
  p('learn', 'Fast Learner', 'luck', 3, '+15% experience', { xp: 0.15 }),
  p('discount', 'Staff Discount', 'luck', 3, 'Better loot', { luck: 2 }),
  p('battery', 'Extra Batteries', 'luck', 3, 'Powerups last 30% longer', { powerTime: 0.3 }),
  p('lost', 'Lost Property', 'luck', 2, 'Powerups drop more often', { powerDrop: 0.04 }),
  p('sauce', 'Hot Sauce', 'effect', 3, '+12% chance to set targets alight', { burn: 0.12 }),
  p('aisle', 'Frozen Aisle', 'effect', 3, '+12% chance to slow targets', { chill: 0.12 }),
  p('wiring', 'Bad Wiring', 'effect', 3, '+12% chance to arc to a second target', { arc: 0.12 }),
  p('shred', 'Paper Shredder', 'effect', 3, 'Kills throw out 3 more shards', { shards: 3 }),
  p('event', 'Clearance Event', 'effect', 3, '+15% chance a kill explodes', { killBoom: 0.15 }),
  p('orbit', 'Orbiting Scissors', 'gadget', 3, 'A blade circles you', { orbit: 1 }, true),
  p('buddy', 'Helper Bot', 'gadget', 2, 'A small drone shoots for you', { buddy: 1 }, true),
  p('ring', 'Reload Ring', 'gadget', 2, 'Reloading fires a ring of 6 more shots', { reloadRing: 6 }),
];
export const PERK = new Map(PERKS.map((x) => [x.id, x]));

export type Owned = Record<string, number>;
export function sumMods(owned: Owned): Mods {
  const m: Mods = {};
  for (const [id, n] of Object.entries(owned)) for (const [k, v] of Object.entries(PERK.get(id)?.mods ?? {})) m[k as Mod] = (m[k as Mod] ?? 0) + v * n;
  return m;
}
/** Up to `n` different perks that still have room to grow. */
export function offer(rng: Rng, owned: Owned, n = 3): Perk[] {
  const pool = PERKS.filter((x) => (owned[x.id] ?? 0) < x.max), out: Perk[] = [];
  while (out.length < n && pool.length) out.push(pool.splice(rng.weighted(pool.map((x) => (x.rare ? 4 : 10))), 1)[0]!);
  return out;
}
export const xpFor = (level: number) => Math.round(14 + level * 9 + level ** 1.7);

export interface Power { name: string; tag: string; time: number; color: string }
/** Time 0 means the effect is instant, or lasts until it is used up. */
export const POWERS = {
  double: { name: 'Double Damage', tag: 'DOUBLE', time: 10, color: '#ff6b57' },
  rapid: { name: 'Rapid Fire', tag: 'RAPID', time: 8, color: '#ffc530' },
  triple: { name: 'Triple Shot', tag: 'TRIPLE', time: 9, color: '#ff8a3d' },
  giant: { name: 'Giant Shots', tag: 'GIANT', time: 9, color: '#ff6fb5' },
  ammo: { name: 'Endless Ammo', tag: 'AMMO', time: 9, color: '#fff1d6' },
  homing: { name: 'Homing Shots', tag: 'HOMING', time: 10, color: '#c58bff' },
  vampire: { name: 'Life Steal', tag: 'STEAL', time: 9, color: '#ff4a6a' },
  ghost: { name: 'Untouchable', tag: 'GHOST', time: 5, color: '#7df3ff' },
  speed: { name: 'Sugar Rush', tag: 'SUGAR', time: 10, color: '#63e08a' },
  poppers: { name: 'Party Poppers', tag: 'PARTY', time: 8, color: '#ffe066' },
  freeze: { name: 'Deep Freeze', tag: 'FREEZE', time: 5, color: '#8fc4ff' },
  shield: { name: 'Shield', tag: 'SHIELD', time: 0, color: '#45b6ff' },
  nuke: { name: 'Fire Sale', tag: 'FIRE SALE', time: 0, color: '#ff4a3a' },
  jackpot: { name: 'Jackpot', tag: 'JACKPOT', time: 0, color: '#ffc530' },
} satisfies Record<string, Power>;
export type PowerId = keyof typeof POWERS;
export const POWER_IDS = Object.keys(POWERS) as PowerId[];
