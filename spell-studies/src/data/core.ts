import type { AreaDef, BuildingDef, Cost, Eff, EnemyDef, ResDef, School, SchoolDef, TenureDef, Trait } from './types';

export const SCHOOL_DEFS: SchoolDef[] = [
  { id: 'ember', name: 'Ember', color: '#e8743b', unlock: 0, desc: 'Heat, light and what is left afterwards. The scorch marks in the Ember hall are shaped like people sitting down.', perLevel: 'damage, ore and glass', main: 'Ember spells deal 30% more damage and burn longer.', mainEff: { 'dmg.ember': 0.3, burn: 0.3 } },
  { id: 'tide', name: 'Tide', color: '#4a90c8', unlock: 0, desc: 'Water remembers every shape it has held. Some of the shapes in the cellars are still being held.', perLevel: 'mana', main: 'Mana production and maximum mana are 30% higher.', mainEff: { 'prod.mana': 0.3, 'cap.mana': 0.3 } },
  { id: 'stone', name: 'Stone', color: '#a89a86', unlock: 0, desc: 'Patience, weight and foundations. The oldest wall in the academy was built from the inside.', perLevel: 'wood, slate and defence', main: 'Buildings cost 12% less.', mainEff: { cheap: 0.12, 'prod.wood': 0.3, 'prod.slate': 0.3 } },
  { id: 'gale', name: 'Gale', color: '#9fd0c4', unlock: 0, desc: 'Breath and distance. On still days you can hear it reciting.', perLevel: 'coin', main: 'Workings recharge 25% faster and coin income is 25% higher.', mainEff: { recharge: 0.25, 'prod.coin': 0.25 } },
  { id: 'verdant', name: 'Verdant', color: '#6fae4e', unlock: 10, desc: 'Everything that grows, including the things that should have stopped.', perLevel: 'herbs, wood and health', main: 'Health is 30% higher and herbs grow twice as fast.', mainEff: { hp: 0.3, 'prod.herbs': 1 } },
  { id: 'bone', name: 'Bone', color: '#d9cfae', unlock: 16, desc: 'The study of what stays. Not cruel, whatever the townspeople say. Only thorough.', perLevel: 'bone, ink and all essence', main: 'Essence production is 40% higher.', mainEff: { 'prod.essence': 0.4 } },
  { id: 'echo', name: 'Echo', color: '#a98be0', unlock: 22, desc: 'Anything said here is said again later, by something that was listening.', perLevel: 'study speed', main: 'Rituals last 50% longer.', mainEff: { ritual: 0.5 } },
  { id: 'hollow', name: 'Hollow', color: '#c04a78', unlock: 0, desc: 'There are seven schools. There were always seven schools. You are holding the eighth.', perLevel: 'everything you make', main: 'Everything is made 25% faster, and Hollow damage ignores wards.', mainEff: { 'prod.all': 0.25, 'dmg.hollow': 0.25 } },
];

const r = (id: string, name: string, kind: ResDef['kind'], cap: number, price: number, desc: string): ResDef => ({ id, name, kind, cap, price, desc, art: id });
export const RESOURCES: ResDef[] = [
  r('coin', 'Coin', 'basic', 150, 0, 'Fees, fines, and a little from under the floorboards.'),
  r('mana', 'Mana', 'basic', 120, 0, 'It wells up in the courtyard. It was here before the academy. It may be why there is an academy.'),
  r('ember', 'Ember essence', 'essence', 60, 0, 'Warm through the glass. It leans toward people.'),
  r('tide', 'Tide essence', 'essence', 60, 0, 'Never quite level in the bottle.'),
  r('stone', 'Stone essence', 'essence', 60, 0, 'Heavier each morning than it was the night before.'),
  r('gale', 'Gale essence', 'essence', 60, 0, 'The bottle is stoppered. The bottle is always stoppered. Listen.'),
  r('verdant', 'Verdant essence', 'essence', 60, 0, 'Grows if you talk to it. Grows faster if you do not.'),
  r('bone', 'Bone essence', 'essence', 60, 0, 'Pale, dry and oddly polite.'),
  r('echo', 'Echo essence', 'essence', 60, 0, 'You already read this.'),
  r('hollow', 'Hollow essence', 'essence', 60, 0, 'The jar is empty. The jar weighs more than it did.'),
  r('wood', 'Black timber', 'mat', 100, 0.5, 'Cut from the avenue of trees by the gate. There are always the same number of trees.'),
  r('slate', 'Slate', 'mat', 100, 0.6, 'Roof slate, chalked on one side with sums nobody finished.'),
  r('herbs', 'Night herbs', 'mat', 100, 1.5, 'Picked after dark, because in daylight they are somewhere else.'),
  r('ore', 'Cold ore', 'mat', 100, 2, 'Will not warm in the hand.'),
  r('glass', 'Smoked glass', 'mat', 80, 5, 'Useful for looking at things that object to being looked at.'),
  r('bones', 'Clean bones', 'mat', 80, 6, 'Donated, according to the ledger. The ledger lists the donors by desk number.'),
  r('ink', 'Iron ink', 'mat', 80, 14, 'Used for the register. It does not fade. It can only be taken out.'),
  r('silver', 'Moonsilver', 'mat', 60, 60, 'Shows your reflection a moment late.'),
  r('amber', 'Grave amber', 'mat', 60, 240, 'Each piece has something in it. None of them are insects.'),
  r('null', 'Nullstone', 'mat', 40, 1500, 'A stone-shaped place where there is no stone.'),
];

const b = (id: string, name: string, cost: Cost, grow: number, make: Cost, eff: Eff, need: BuildingDef['need'], desc: string): BuildingDef => ({ id, name, cost, grow, make, eff, need, desc, art: id });
export const BUILDINGS: BuildingDef[] = [
  b('well', 'Mana Well', { coin: 10 }, 1.13, { mana: 0.6 }, {}, {}, 'A ring of stones around a dark that goes down. The water climbs highest when nobody is drawing from it.'),
  b('hall', 'Lecture Hall', { coin: 12, mana: 5 }, 1.13, { coin: 0.5 }, {}, {}, 'Forty desks, and a chalkboard that will not wipe clean. An empty hall still takes attendance.'),
  b('timber', 'Timber Yard', { coin: 25 }, 1.13, { wood: 0.35 }, {}, {}, 'You fell a tree each morning. Nobody has ever seen you replant one.'),
  b('quarry', 'Slate Quarry', { coin: 40, wood: 15 }, 1.13, { slate: 0.3 }, {}, {}, 'The lowest step is worn smooth, by feet that were only ever going down.'),
  b('vault', 'Vault', { coin: 90, wood: 15 }, 1.3, {}, { 'cap.coin': 0.35 }, {}, 'The lock faces inward.'),
  b('cistern', 'Cistern', { mana: 70, slate: 15 }, 1.3, {}, { 'cap.mana': 0.35 }, {}, 'Holds more than it should. Filled to the brim, it goes perfectly still, as if holding its breath.'),
  b('store', 'Storehouse', { wood: 55, slate: 30 }, 1.3, {}, { 'cap.mat': 0.35 }, {}, 'Shelves up to the roof. The highest one is labelled in your handwriting.'),
  b('reliquary', 'Reliquary', { slate: 40, coin: 80 }, 1.3, {}, { 'cap.essence': 0.35 }, { ember: 2 }, 'Rows of stoppered jars. One of them has a name on it.'),
  b('kiln', 'Ember Kiln', { coin: 60, wood: 25 }, 1.13, { ember: 0.12 }, {}, { ember: 1 }, 'It has not gone out since the night the charter was lost. Nobody has fed it either.'),
  b('pool', 'Tide Pool', { coin: 60, slate: 20 }, 1.13, { tide: 0.12 }, {}, { tide: 1 }, 'A square pool, waist deep. Your reflection arrives before you do.'),
  b('circle', 'Standing Stones', { coin: 70, slate: 25 }, 1.13, { stone: 0.12 }, {}, { stone: 1 }, 'Seven stones and a socket where another one stood.'),
  b('loft', 'Gale Loft', { coin: 70, wood: 30 }, 1.13, { gale: 0.12 }, {}, { gale: 1 }, 'Every window is open. Every window was shut.'),
  b('library', 'Library', { wood: 40, coin: 60 }, 1.16, {}, { rate: 0.3 }, { ember: 1 }, 'Read in the order the old spine labels give: fire, water, earth, air.'),
  b('dorm', 'Dormitory', { wood: 80, slate: 50, coin: 150 }, 1.45, {}, { 'beds+': 1 }, { tide: 3 }, 'Sixty narrow beds, all made. One more student will come if you leave a light on. Most of them come anyway.'),
  b('garden', 'Night Garden', { coin: 180, wood: 60 }, 1.13, { herbs: 0.22 }, {}, { verdant: 1 }, 'Walled on four sides. There is a gate on the fifth.'),
  b('smelter', 'Cold Smelter', { coin: 220, slate: 80, ember: 15 }, 1.13, { ore: 0.2 }, {}, { ember: 6 }, 'Burns blue, and takes heat out of the room rather than adding it.'),
  b('bed', 'Verdant Bed', { coin: 260, herbs: 20 }, 1.13, { verdant: 0.12 }, {}, { verdant: 2 }, 'The soil is very good here. You have decided not to dig in it.'),
  b('market', 'Market Stall', { coin: 400, wood: 120 }, 1.28, {}, { 'prod.coin': 0.12 }, { gale: 7 }, 'The townspeople buy quickly, and never touch your hand.'),
  b('infirmary', 'Infirmary', { coin: 500, herbs: 60 }, 1.28, {}, { hp: 0.12 }, { verdant: 5 }, 'The beds are for the living. The nurse was quite clear that she could tell.'),
  b('duel', 'Duelling Hall', { coin: 700, ore: 60 }, 1.28, {}, { dmg: 0.1 }, { ember: 14 }, 'Two chalk marks, twenty paces apart. The far one has been stood on recently.'),
  b('glassworks', 'Glassworks', { coin: 900, ore: 60, ember: 40 }, 1.13, { glass: 0.14 }, {}, { ember: 12 }, 'Every pane made here shows the same room, from the same corner.'),
  b('crypt', 'Bone Crypt', { coin: 1200, slate: 200 }, 1.13, { bone: 0.12, bones: 0.1 }, {}, { bone: 1 }, 'There are thirteen niches. The dead dislike an uneven number less than they dislike being miscounted.'),
  b('bell', 'Bell Tower', { slate: 250, ore: 80, coin: 900 }, 1.32, {}, { ritual: 0.06 }, { stone: 14 }, 'Rings for absent students. The rope was cut years ago, and it rings best when you leave it alone.'),
  b('workshop', 'Workshop', { wood: 300, ore: 100, coin: 1200 }, 1.3, {}, { enchant: 0.06 }, { stone: 10 }, 'Every tool hangs on its own painted outline. One outline has no tool. It is a hand.'),
  b('scriptorium', 'Scriptorium', { coin: 3000, bones: 40, wood: 400 }, 1.13, { ink: 0.08 }, {}, { bone: 5 }, 'Rows of desks where the register was copied out each year. Each copy is shorter.'),
  b('chamber', 'Echo Chamber', { coin: 5000, glass: 80 }, 1.13, { echo: 0.12 }, {}, { echo: 1 }, 'Say nothing in here twice.'),
  b('observatory', 'Observatory', { glass: 120, coin: 6000, ore: 200 }, 1.28, {}, { 'prod.mana': 0.12 }, { echo: 4 }, 'The telescope is bolted in place. It points at the cellar.'),
  b('mint', 'Black Mint', { coin: 20000, ore: 600, ink: 60 }, 1.13, { coin: 40 }, {}, { gale: 30 }, 'The coins have your face on them. You did not sit for it.'),
  b('ley', 'Leyline Tap', { coin: 25000, glass: 400, tide: 400 }, 1.13, { mana: 45 }, {}, { tide: 30 }, 'An iron spike driven into something that flinched.'),
  b('sawmill', 'Drowned Mill', { coin: 22000, wood: 2500, tide: 300 }, 1.13, { wood: 14, slate: 11 }, {}, { stone: 28 }, 'The wheel turns against the river.'),
  b('silvermine', 'Moonsilver Vein', { coin: 60000, ore: 1500, echo: 300 }, 1.13, { silver: 0.1 }, {}, { echo: 18 }, 'It only shows when the lamps are out.'),
  b('amberpress', 'Amber Press', { coin: 400000, silver: 150, bone: 1500 }, 1.13, { amber: 0.06 }, {}, { bone: 34 }, 'It works slowly. It is not squeezing sap.'),
  b('gallery', 'Portrait Gallery', { coin: 600000, silver: 200, ink: 800 }, 1.4, {}, { 'prod.all': 0.08 }, { echo: 30 }, 'Every headmaster since the founding. You keep meaning to look at them closely.'),
  b('hollowroom', 'The Eighth Room', { coin: 500000, amber: 40, echo: 2500 }, 1.13, { hollow: 0.12 }, {}, { hollow: 1 }, 'Smaller on the outside. You furnished it with the chairs nobody could account for.'),
  b('nullvault', 'Null Vault', { coin: 3000000, amber: 200, hollow: 300 }, 1.13, { null: 0.04 }, {}, { hollow: 12 }, 'Contents: none. Quantity: rising.'),
];

type EnemyRow = [id: string, name: string, art: string, hp: number, atk: number, speed: number, weak: string, resist: string, immune: string, traits: string, desc: string];
const split = <T extends string>(s: string): T[] => (s ? (s.split(' ') as T[]) : []);
const ROWS: EnemyRow[] = [
  // Overgrown Quad
  ['bramble', 'Walking Bramble', 'bramble', 1, 0.9, 2.4, 'ember', 'verdant', '', '', 'It used to be the hedge. It has kept the shape of someone who hid in it.'],
  ['crow', 'Register Crow', 'crow', 0.8, 0.8, 1.4, 'stone', 'gale', '', 'swift', 'Says a name, waits, and marks somebody absent.'],
  ['scarecrow', 'Lawn Scarecrow', 'scarecrow', 1.2, 1, 2.2, 'ember', 'stone', '', '', 'Wearing a school blazer. The name has been picked out of the collar.'],
  ['mossling', 'Mossling', 'slime', 1.4, 0.7, 2.6, 'ember bone', 'tide', '', 'mending', 'Heals if you give it the time. It has had a great deal of time.'],
  ['groundskeeper', 'The Groundskeeper', 'groundskeeper', 6, 1.2, 2.6, 'ember', 'verdant', '', 'mending', 'Still raking. The leaves are not leaves. Finish it quickly, or it finishes growing back.'],
  // Flooded Cellars
  ['eel', 'Pipe Eel', 'eel', 0.9, 1.1, 1.5, 'gale', 'tide', '', 'swift', 'It came up the plumbing. So did the noise.'],
  ['drowned', 'Drowned Prefect', 'drowned', 1.2, 1, 2.2, 'gale stone', 'tide', '', '', 'Checks your collar and your shoes, in that order, and is disappointed.'],
  ['lampjelly', 'Lamp Jelly', 'jelly', 0.9, 1.2, 2, 'stone', '', 'tide', 'thorned', 'Hurts to touch. Hurts more to touch often.'],
  ['chest', 'Unpaid Chest', 'chest', 1.7, 0.9, 2.6, 'ember', 'gale', '', 'armoured', 'Small blows do nothing. It has been kicked by experts.'],
  ['bursar', 'The Drowned Bursar', 'bursar', 6.5, 1.3, 2.4, 'gale', 'ember', 'tide', 'armoured', 'He counts every scratch, and rounds down. Water cannot hurt him any more.'],
  // Shut Wing
  ['desk', 'Clawed Desk', 'desk', 1.5, 1, 2.4, 'ember', 'stone', '', 'armoured', 'Somebody carved a tally into it. It carved one back.'],
  ['chalkghost', 'Chalk Ghost', 'ghost', 0.8, 1.2, 1.9, 'tide', 'stone bone', '', 'warded', 'The first thing to touch it is wasted. Make it something small.'],
  ['inkmoth', 'Ink Moth', 'moth', 0.7, 1.1, 1.3, 'ember', 'gale', '', 'swift', 'It eats the names first.'],
  ['proctor', 'Faceless Proctor', 'proctor', 1.2, 1.1, 2.1, 'gale', '', '', 'silencing', 'Raises a finger. Your first spell goes unsaid.'],
  ['examiner', 'The Examiner', 'examiner', 7, 1.35, 2.3, 'tide', 'stone', '', 'warded silencing', 'Your opening answer is never accepted. The questions are all about you.'],
  // Rookery
  ['rook', 'Rook Scholar', 'crow', 0.9, 1.2, 1.3, 'stone', 'gale', '', 'swift', 'A gown, a mortarboard, a beak. It passed with honours.'],
  ['harpy', 'Laundry Harpy', 'harpy', 1.1, 1.2, 1.8, 'ember', 'gale', '', 'enraging', 'Bedsheets and talons. It gets worse the longer you stand there.'],
  ['eggs', 'Nest of Eyes', 'eyes', 1.5, 0.9, 2.2, 'bone', '', 'gale', 'mending', 'None of them blink at the same time.'],
  ['weathervane', 'Loose Weathervane', 'armour', 1.4, 1.1, 2.2, 'tide', 'gale stone', '', 'thorned', 'It points at you. It has been pointing at you since the gate.'],
  ['falconer', 'The Falconer', 'falconer', 7.5, 1.4, 1.7, 'stone', 'gale', '', 'swift enraging', 'She whistles for something, and grows impatient when it does not come.'],
  // Glasshouse
  ['sporeling', 'Sporeling', 'mushroom', 1.1, 1, 2, 'ember', 'verdant', '', 'draining', 'Drinks what you lose.'],
  ['vine', 'Strangler Vine', 'bramble', 1.4, 1.1, 2.3, 'ember bone', 'verdant tide', '', 'mending', 'It has grown around a bicycle, a bench, and a question.'],
  ['mantis', 'Glass Mantis', 'mantis', 0.8, 1.5, 1.5, 'stone', '', 'ember', 'swift', 'You can see its lunch.'],
  ['orchid', 'Praying Orchid', 'orchid', 1.2, 1.2, 2.2, 'gale', 'verdant', '', 'warded thorned', 'Beautiful. The first thing that reaches it is always disappointed.'],
  ['botanist', 'The Botanist', 'botanist', 8, 1.4, 2.2, 'ember bone', 'tide', 'verdant', 'draining mending', 'She put herself in the ground so that she could keep an eye on it.'],
  // Ossuary
  ['skeleton', 'Unlabelled Skeleton', 'skeleton', 1.1, 1.1, 1.9, 'stone', 'bone', '', 'undying', 'Gets up once. Everyone here got up once.'],
  ['ribcage', 'Prowling Ribcage', 'spider', 1.2, 1.2, 1.5, 'stone ember', 'bone', '', 'swift', 'It is looking for something to put inside.'],
  ['skullpile', 'Whispering Skulls', 'skulls', 1.5, 1, 2.2, 'verdant', '', 'bone', 'silencing', 'They talk over you.'],
  ['graverobe', 'Empty Gown', 'ghost', 1, 1.3, 2, 'ember', 'stone', '', 'undying', 'Row three, seat four.'],
  ['anatomist', 'The Anatomist', 'anatomist', 8, 1.5, 2, 'verdant', 'ember', 'bone', 'undying armoured', 'He has taken himself apart to see what was missing. Be ready to do it twice.'],
  // Bell Vault
  ['choirboy', 'Late Chorister', 'chorister', 1, 1.2, 1.8, 'bone', 'echo', '', 'mimic', 'Sings back whatever you last sang, and is not harmed by it twice.'],
  ['bellbat', 'Bell Bat', 'bat', 0.8, 1.3, 1.2, 'gale', 'echo', '', 'swift', 'It has learned to hang from the sound.'],
  ['tuningfork', 'Humming Armour', 'armour', 1.6, 1.1, 2.3, 'tide', 'stone', '', 'armoured thorned', 'It is in tune. That is the worst thing about it.'],
  ['earwig', 'Listening Thing', 'eyes', 1.2, 1.3, 1.9, 'ember', '', 'echo', 'silencing', 'Mostly ear.'],
  ['choirmaster', 'The Choirmaster', 'choirmaster', 8.5, 1.5, 2, 'bone', 'gale', '', 'mimic silencing', 'Never give him the same note twice. He taught sixty voices, and keeps leaving gaps for them.'],
  // Kiln Depths
  ['cinder', 'Cinder Child', 'flame', 0.9, 1.5, 1.6, 'tide', 'gale', 'ember', 'enraging', 'Not a child. It has only ever seen their outlines.'],
  ['golem', 'Slag Golem', 'golem', 1.8, 1.2, 2.6, 'tide', 'stone', 'ember', 'armoured', 'Raked out of the kiln one morning, already walking.'],
  ['ashmoth', 'Ash Moth', 'moth', 0.8, 1.4, 1.2, 'gale tide', 'ember', '', 'swift draining', 'It lands on whatever is warmest.'],
  ['candle', 'Vigil Candle', 'candle', 1.2, 1.3, 2, 'gale', 'ember', '', 'undying', 'Blow it out. Blow it out again.'],
  ['stoker', 'The Stoker', 'stoker', 9, 1.6, 2.1, 'tide', 'stone', 'ember', 'enraging armoured', 'Told to keep the fire going until they came back. It gets hotter the longer he waits.'],
  // Registry
  ['clerk', 'Paper Clerk', 'proctor', 1.1, 1.4, 1.8, 'ember', 'bone', '', 'warded', 'Folded from a single form.'],
  ['quill', 'Quill Swarm', 'spider', 0.9, 1.4, 1.1, 'gale', 'tide', '', 'swift draining', 'It is writing something on you.'],
  ['ledger', 'Hungry Ledger', 'book', 1.6, 1.3, 2.2, 'ember', '', 'echo', 'armoured silencing', 'Every line balances. The lines that would not balance are gone.'],
  ['eraser', 'The Blank', 'ghost', 1.2, 1.6, 1.8, 'hollow bone', 'ember tide', '', 'warded undying', 'You are certain there was something here to describe.'],
  ['registrar', 'The Registrar', 'registrar', 10, 1.7, 1.9, 'ember', 'echo', '', 'warded silencing mimic', 'Struck out sixty names in one night, in good clear handwriting. Vary your answers.'],
  // Eighth Door
  ['pupil', 'Pupil Without a Name', 'ghost', 1.2, 1.4, 1.6, 'echo', 'stone', '', 'mimic undying', 'Raises a hand. You do not know what to call them.'],
  ['chair', 'Empty Chair', 'desk', 1.8, 1.4, 2.2, 'ember', 'bone', '', 'armoured thorned', 'Pulled out from the table, as though someone just stood up.'],
  ['door', 'Smaller Door', 'door', 1.6, 1.5, 2.1, 'stone', 'gale', '', 'warded mending', 'It opens onto the corridor you are standing in.'],
  ['mirror', 'Late Reflection', 'mirror', 1.2, 1.8, 1.6, 'hollow gale', 'tide', '', 'mimic swift', 'It does what you did. It is catching up.'],
  ['headmaster', 'The Headmaster', 'headmaster', 12, 1.8, 1.8, 'hollow', '', '', 'undying mimic enraging', 'The portrait was a good likeness. You remember sitting for it now.'],
];
export const ENEMIES: EnemyDef[] = ROWS.map(([id, name, art, hp, atk, speed, weak, resist, immune, traits, desc]) => ({ id, name, art, hp, atk, speed, weak: split<School>(weak), resist: split<School>(resist), immune: split<School>(immune), traits: split<Trait>(traits), desc }));

const a = (id: string, name: string, tier: number, enemies: string, boss: string, loot: Cost, desc: string, intro: string, done: string): AreaDef => ({ id, name, tier, enemies: enemies.split(' '), boss, loot, desc, intro, done });
export const AREAS: AreaDef[] = [
  a('quad', 'The Overgrown Quad', 0, 'bramble crow scarecrow mossling', 'groundskeeper', { wood: 12, herbs: 5 }, 'Four paths and a sundial. The grass is waist high, and parted in lines, as if by people walking to class.', 'The front door opened for your key. The door to the quad opened by itself.', 'The Groundskeeper leans on the rake and looks at you for a long moment. "Oh," he says. "It is you again." Then there is only the rake.'),
  a('cellars', 'The Flooded Cellars', 1, 'eel drowned lampjelly chest', 'bursar', { slate: 25, ore: 8 }, 'Three floors down, two of them under water. The accounts were kept here, where it was dry.', 'The steps go down into black water, and carry on.', 'In the Bursar\'s ledger the fees for sixty students are refunded on a single date. The payee column says: nobody.'),
  a('shut', 'The Shut Wing', 2, 'desk chalkghost inkmoth proctor', 'examiner', { glass: 8, ore: 20 }, 'Boarded up from the corridor side. The boards are newer than the dust.', 'You take down the boards. You find that you know where each nail is.', 'The Examiner marks your paper before it falls. Question one: how many schools are there? You wrote seven. It has been marked wrong.'),
  a('rookery', 'The Rookery', 3, 'rook harpy eggs weathervane', 'falconer', { gale: 40, herbs: 60 }, 'The bell stair, the attics, and the roof above them. Something has been lining its nests with timetables.', 'There are too many stairs. You count them, and do not count them again.', '"I sent the birds after them," the Falconer says. "Every one came back with nothing. I do not mean that they came back empty."'),
  a('glass', 'The Glasshouse', 4, 'sporeling vine mantis orchid', 'botanist', { herbs: 150, glass: 40 }, 'Warm, wet and very green. The labels give the date each specimen was planted. They are all the same date.', 'The door sticks. Then something on the other side stops holding it.', 'Under the Botanist\'s roots are sixty small brass plaques, blank. She had been leaving room for the names, in case somebody remembered.'),
  a('ossuary', 'The Ossuary', 5, 'skeleton ribcage skullpile graverobe', 'anatomist', { bones: 80, bone: 120 }, 'The teaching collection. Everything is numbered. The numbers skip.', 'It is a tidy place. That is somehow worse.', '"No bodies," says the Anatomist, coming to pieces quite gently. "Sixty of them, and no bodies. You cannot study that. I did try."'),
  a('vault', 'The Bell Vault', 6, 'choirboy bellbat tuningfork earwig', 'choirmaster', { echo: 200, silver: 8 }, 'Under the tower, where the sound goes afterwards.', 'The bell is above you. The ringing is below.', 'As he falls, the Choirmaster gives you the note he had been holding. It is a word. It is the name of a school of magic, and it is not one of the seven.'),
  a('kiln', 'The Kiln Depths', 7, 'cinder golem ashmoth candle', 'stoker', { ore: 900, silver: 25 }, 'The first kiln, the one the rest were lit from. It was lit to burn a certain set of books.', 'Heat comes up the shaft like a held breath let go.', '"You told me to burn the lot," the Stoker says, "so nobody could do it twice. You wept, sir. Do you not remember? No. You did say you would not."'),
  a('registry', 'The Registry', 8, 'clerk quill ledger eraser', 'registrar', { ink: 500, amber: 12 }, 'A cabinet for each year, and a drawer for each student. One year\'s cabinet has been turned to face the wall.', 'You sign in. Your signature is already there, forty times, up the page.', 'The Registrar sets down the pen. "I only struck out what was already gone. It was you who taught them the eighth lesson, Headmaster. And then you taught it to yourself."'),
  a('door', 'The Eighth Door', 9, 'pupil chair door mirror', 'headmaster', { amber: 60, null: 4 }, 'At the end of the corridor there is a wall. It has a handle.', 'You put your hand where the handle is. It is warm. Somebody is holding it on the other side.', 'He has your face, and he looks tired. "They are all still in there," he says. "I could not hold the door and remember them as well. So. What will you do this time?"'),
];

export const TENURE: TenureDef[] = [
  { id: 'fund', name: 'Endowment', desc: 'Start each life with more coin, mana, timber and slate.', eff: { 'start+': 1 }, max: 5, cost: 1, step: 1 },
  { id: 'recall', name: 'Muscle Memory', desc: 'Study faster below the highest level you have ever reached in a school.', eff: { recall: 0.6 }, max: 5, cost: 1, step: 1 },
  { id: 'study', name: 'Good Lamps', desc: 'Study speed.', eff: { study: 0.12 }, max: 10, cost: 1, step: 1 },
  { id: 'steward', name: 'Steward', desc: 'Buildings can be set to buy themselves.', eff: { 'steward+': 1 }, max: 1, cost: 2, step: 0 },
  { id: 'mana', name: 'Deeper Wells', desc: 'Mana production.', eff: { 'prod.mana': 0.12 }, max: 10, cost: 1, step: 1 },
  { id: 'coin', name: 'Old Debts', desc: 'Coin income.', eff: { 'prod.coin': 0.12 }, max: 10, cost: 1, step: 1 },
  { id: 'mats', name: 'Honest Labour', desc: 'Material production.', eff: { 'prod.mat': 0.12 }, max: 10, cost: 1, step: 1 },
  { id: 'essence', name: 'Clean Glassware', desc: 'Essence production.', eff: { 'prod.essence': 0.12 }, max: 10, cost: 1, step: 1 },
  { id: 'cap', name: 'Bigger Keys', desc: 'All storage.', eff: { cap: 0.15 }, max: 8, cost: 2, step: 1 },
  { id: 'dmg', name: 'Steady Hand', desc: 'Damage.', eff: { dmg: 0.12 }, max: 10, cost: 2, step: 1 },
  { id: 'hp', name: 'Thicker Skin', desc: 'Health.', eff: { hp: 0.12 }, max: 10, cost: 2, step: 1 },
  { id: 'slot', name: 'Longer Breath', desc: 'One more spell in your battle order.', eff: { 'slots+': 1 }, max: 3, cost: 4, step: 4 },
  { id: 'beds', name: 'Spare Beds', desc: 'One more student.', eff: { 'beds+': 1 }, max: 5, cost: 2, step: 2 },
  { id: 'ritual', name: 'Long Candles', desc: 'Rituals last longer.', eff: { ritual: 0.15 }, max: 5, cost: 2, step: 1 },
  { id: 'offline', name: 'Night Staff', desc: 'Four more hours of progress while you are away.', eff: { 'offline+': 4 }, max: 3, cost: 2, step: 2 },
  { id: 'enchant', name: 'Fine Tools', desc: 'Enchanting costs less.', eff: { enchant: 0.12 }, max: 5, cost: 2, step: 1 },
];
