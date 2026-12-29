import type { Cost, Eff, ItemDef, School, Slot } from './types';

const NEED = [3, 9, 15, 22, 29, 35, 42, 48, 54, 60];
const MATS: Cost[] = [
  { wood: 40, slate: 25 }, { ore: 30, wood: 150 }, { ore: 110, glass: 25 }, { ore: 300, herbs: 220, glass: 70 }, { glass: 240, bones: 80 },
  { bones: 300, ink: 60 }, { ink: 220, silver: 15 }, { silver: 80, ore: 8000 }, { silver: 320, amber: 25 }, { amber: 130, null: 8 },
];
const ESS = [8, 30, 90, 250, 700, 1800, 4500, 11000, 26000, 60000];
const ATK = [3, 6, 11, 19, 33, 57, 98, 170, 290, 500];
const WEIGHT: Record<Slot, number> = { wand: 1.2, robe: 1.1, hat: 0.9, ring: 0.7, charm: 0.8 };

type Row = [id: string, name: string, slot: Slot, tier: number, school: School, eff: Eff, art: string, desc: string];
const ROWS: Row[] = [
  ['twig', 'Hedge Wand', 'wand', 0, 'ember', {}, 'wand', 'A twig from the avenue. The tree did not object. The tree leaned closer.'],
  ['gown', 'Borrowed Gown', 'robe', 0, 'stone', {}, 'robe', 'The name tape in the collar has been unpicked, stitch by stitch.'],
  ['cap', 'Felt Cap', 'hat', 0, 'tide', { study: 0.08 }, 'hat', 'Still warm.'],
  ['ringtin', 'Tin Ring', 'ring', 0, 'gale', { 'prod.coin': 0.08 }, 'ring', 'From the lost property box. There is a great deal in the lost property box.'],
  ['chalk', 'Lucky Chalk', 'charm', 0, 'stone', { 'prod.mat': 0.08 }, 'chalk', 'Writes in someone else\'s hand.'],
  ['iron', 'Fire Iron', 'wand', 1, 'ember', { 'dmg.ember': 0.1 }, 'staff', 'For poking at things that ought to be out.'],
  ['galoshes', 'Oilcloth Coat', 'robe', 1, 'tide', { 'prod.mana': 0.08 }, 'robe', 'Keeps the water on whichever side it was on already.'],
  ['mortar', 'Mortarboard', 'hat', 1, 'gale', { study: 0.12 }, 'mortar', 'Thrown in the air sixty-one times. Caught once.'],
  ['ringiron', 'Iron Band', 'ring', 1, 'stone', { def: 0.15 }, 'ring', 'Does not come off in the bath, or at all.'],
  ['bellclap', 'Bell Clapper', 'charm', 1, 'stone', { ritual: 0.1 }, 'bell', 'Without it the bell should not ring.'],
  ['reed', 'Drowned Reed', 'wand', 2, 'tide', { 'dmg.tide': 0.15 }, 'wand', 'Breathe through it, if you must stay down there.'],
  ['proctorg', 'Proctor\'s Coat', 'robe', 2, 'stone', { def: 0.15 }, 'robe', 'People straighten up as you go past. So do some of the chairs.'],
  ['lantern', 'Lantern Hood', 'hat', 2, 'ember', { 'prod.ember': 0.2 }, 'hood', 'You can see everything in front of you. Do not think about the word "front".'],
  ['ringglass', 'Glass Ring', 'ring', 2, 'ember', { dmg: 0.1 }, 'ring', 'Look through it once. Then put it on, so that you cannot.'],
  ['inkwell', 'Pocket Inkwell', 'charm', 2, 'gale', { 'prod.coin': 0.15 }, 'potion', 'Never empties. Occasionally says a name.'],
  ['vane', 'Weathervane Rod', 'wand', 3, 'gale', { 'dmg.gale': 0.2 }, 'staff', 'Points north, or at whoever is lying.'],
  ['rookcloak', 'Rook-Feather Cloak', 'robe', 3, 'gale', { recharge: 0.1 }, 'cloak', 'They gave you the feathers one at a time, over a winter.'],
  ['crownthorn', 'Thorn Circlet', 'hat', 3, 'verdant', { 'prod.herbs': 0.3, hp: 0.1 }, 'crown', 'It needs watering.'],
  ['ringivy', 'Ivy Ring', 'ring', 3, 'verdant', { hp: 0.15 }, 'ring', 'Tightens in spring.'],
  ['eggeye', 'Unblinking Egg', 'charm', 3, 'gale', { dmg: 0.12 }, 'eye', 'It is about to hatch. It has been about to hatch for thirty years.'],
  ['graft', 'Grafted Switch', 'wand', 4, 'verdant', { 'dmg.verdant': 0.25 }, 'wand', 'Flowers when it has hurt somebody.'],
  ['apron', 'Botanist\'s Apron', 'robe', 4, 'verdant', { 'prod.herbs': 0.3 }, 'robe', 'Sixty brass pins in the pocket.'],
  ['veil', 'Beekeeper\'s Veil', 'hat', 4, 'verdant', { hp: 0.15 }, 'hood', 'There are no bees. You keep the veil on.'],
  ['ringseed', 'Seed Ring', 'ring', 4, 'verdant', { 'prod.essence': 0.12 }, 'ring', 'Do not let it touch soil.'],
  ['mantisjar', 'Mantis in a Jar', 'charm', 4, 'stone', { dmg: 0.15 }, 'jar', 'Praying, or practising.'],
  ['femur', 'Femur', 'wand', 5, 'bone', { 'dmg.bone': 0.3 }, 'bonewand', 'Specimen 14. Specimen 13 is missing.'],
  ['shroud', 'Folded Shroud', 'robe', 5, 'bone', { hp: 0.15 }, 'cloak', 'It fits you exactly. That is what they are for.'],
  ['skullcap', 'Skullcap', 'hat', 5, 'bone', { 'prod.bones': 0.3, study: 0.12 }, 'skull', 'A literal sort of joke, from a literal sort of man.'],
  ['ringknuckle', 'Knuckle Ring', 'ring', 5, 'bone', { dmg: 0.15 }, 'ring', 'It was a ring first and a knuckle second.'],
  ['toothbag', 'Bag of Teeth', 'charm', 5, 'bone', { 'prod.essence': 0.15 }, 'bag', 'All milk teeth. All labelled "paid".'],
  ['fork', 'Tuning Fork', 'wand', 6, 'echo', { 'dmg.echo': 0.3 }, 'fork', 'Strike it. Wait. It answers from the cellar.'],
  ['surplice', 'Choir Surplice', 'robe', 6, 'echo', { ritual: 0.2 }, 'robe', 'One of sixty. The rest are on their hooks, breathing slightly.'],
  ['earhorn', 'Ear Trumpet', 'hat', 6, 'echo', { study: 0.2 }, 'horn', 'Hears yesterday.'],
  ['ringbell', 'Ringing Ring', 'ring', 6, 'echo', { recharge: 0.12 }, 'ring', 'Quiet as long as nobody is thinking about you.'],
  ['musicbox', 'Music Box', 'charm', 6, 'echo', { 'prod.silver': 0.3, 'prod.echo': 0.2 }, 'box', 'It plays the school song, including the verse that nobody sings now.'],
  ['brand', 'The Stoker\'s Brand', 'wand', 7, 'ember', { 'dmg.ember': 0.35, burn: 0.3 }, 'torch', 'He had carried it for so long that it had his handprint.'],
  ['ashcoat', 'Coat of Ash', 'robe', 7, 'ember', { def: 0.25 }, 'cloak', 'Do not brush it. That is most of a library.'],
  ['mask', 'Kiln Mask', 'hat', 7, 'ember', { dmg: 0.18 }, 'mask', 'The eyeholes show the room as it was before.'],
  ['ringash', 'Ash Ring', 'ring', 7, 'ember', { dmg: 0.2 }, 'ring', 'Smudges. Never wears down.'],
  ['page', 'Unburnt Page', 'charm', 7, 'echo', { study: 0.3 }, 'page', 'Half a sentence: "and to bring them back you need only".'],
  ['pen', 'The Registrar\'s Pen', 'wand', 8, 'bone', { 'dmg.bone': 0.35, 'dmg.hollow': 0.2 }, 'quill', 'It has struck out sixty names. The nib is hardly worn.'],
  ['uniform', 'Uniform, New', 'robe', 8, 'gale', { hp: 0.2, 'prod.all': 0.08 }, 'robe', 'Ordered for a class that never collected them.'],
  ['visor', 'Clerk\'s Visor', 'hat', 8, 'bone', { 'prod.ink': 0.4, 'prod.coin': 0.3 }, 'mortar', 'Under it, all faces are the same shade of green.'],
  ['ringseal', 'Seal of the Charter', 'ring', 8, 'stone', { 'prod.all': 0.12 }, 'ring', 'Pressed into wax, it leaves a door.'],
  ['tag', 'Sixty Luggage Tags', 'charm', 8, 'tide', { 'prod.essence': 0.3 }, 'page', 'Blank on both sides. Tied with great care.'],
  ['voidwand', 'The Absent Wand', 'wand', 9, 'hollow', { 'dmg.hollow': 0.4 }, 'voidwand', 'Close your hand. There.'],
  ['nothing', 'Gown of Nothing', 'robe', 9, 'hollow', { hp: 0.3, def: 0.3 }, 'cloak', 'You are quite decent. You are fairly sure you are decent.'],
  ['halo', 'Dark Halo', 'hat', 9, 'hollow', { dmg: 0.25, study: 0.3 }, 'halo', 'It is not dark. It is a ring of everything else being brighter.'],
  ['ringnull', 'The Space for a Ring', 'ring', 9, 'hollow', { dmg: 0.3 }, 'ring', 'The finger beside it feels crowded.'],
  ['register', 'The True Register', 'charm', 9, 'echo', { 'prod.all': 0.2, dmg: 0.2 }, 'book', 'Sixty lines. You are filling it in.'],
];

export const ITEMS: ItemDef[] = ROWS.map(([id, name, slot, tier, school, eff, art, desc]) => {
  const atk = ATK[tier] ?? 0;
  const w = WEIGHT[slot];
  const cost: Cost = Object.fromEntries(Object.entries(MATS[tier] ?? {}).map(([k, v]) => [k, Math.max(1, Math.round(v * w))]));
  cost[school] = Math.round((ESS[tier] ?? 0) * w);
  return {
    id, name, slot, tier, school, eff, cost, art, desc, need: NEED[tier] ?? 0,
    atk: slot === 'wand' ? atk : 0,
    hp: slot === 'robe' ? Math.round(20 * 1.75 ** tier) : slot === 'hat' ? Math.round(9 * 1.75 ** tier) : 0,
    def: slot === 'robe' ? Math.round(3 * 1.85 ** tier) : slot === 'hat' ? Math.round(1.5 * 1.85 ** tier) : 0,
  };
});
