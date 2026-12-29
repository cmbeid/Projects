export const SCHOOLS = ['ember', 'tide', 'stone', 'gale', 'verdant', 'bone', 'echo', 'hollow'] as const;
export type School = (typeof SCHOOLS)[number];
/** A bonus: 'prod.mana': 0.1 means +10% mana production. Keys ending in '+' add flat amounts instead. */
export type Eff = Record<string, number>;
export type Cost = Record<string, number>;

export interface SchoolDef { id: School; name: string; color: string; unlock: number; desc: string; perLevel: string; main: string; mainEff: Eff }
export interface ResDef { id: string; name: string; art: string; cap: number; kind: 'basic' | 'essence' | 'mat'; price: number; desc: string }
export interface BuildingDef { id: string; name: string; art: string; cost: Cost; grow: number; make: Cost; eff: Eff; need: Partial<Record<School, number>>; desc: string }

interface SpellBase { id: string; name: string; school: School; lvl: number; art: string; desc: string }
export interface Ritual extends SpellBase { kind: 'ritual'; mana: number; dur: number; eff: Eff }
export interface Working extends SpellBase { kind: 'working'; cost: Cost; gain: Cost; cd: number }
export interface Battle extends SpellBase { kind: 'battle'; cast: number; fx: BattleFx }
export interface BattleFx { dmg?: number; hits?: number; burn?: number; heal?: number; shield?: number; weaken?: number; stun?: number; haste?: number; blood?: number; again?: number; strip?: number; leech?: number }
export type SpellDef = Ritual | Working | Battle;

export type Slot = 'wand' | 'robe' | 'hat' | 'ring' | 'charm';
export const SLOTS: Slot[] = ['wand', 'robe', 'hat', 'ring', 'charm'];
export interface ItemDef { id: string; name: string; slot: Slot; tier: number; school: School; atk: number; hp: number; def: number; eff: Eff; cost: Cost; need: number; art: string; desc: string }

export type Trait = 'armoured' | 'warded' | 'thorned' | 'mending' | 'enraging' | 'mimic' | 'undying' | 'silencing' | 'swift' | 'draining';
export interface EnemyDef { id: string; name: string; art: string; hp: number; atk: number; speed: number; weak: School[]; resist: School[]; immune: School[]; traits: Trait[]; desc: string }
export interface AreaDef { id: string; name: string; tier: number; enemies: string[]; boss: string; loot: Cost; desc: string; intro: string; done: string }
export interface TenureDef { id: string; name: string; desc: string; eff: Eff; max: number; cost: number; step: number }
