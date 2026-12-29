# Spell Studies: design

A finite, story-led incremental game for Android phones, held in portrait.
You reopen a shut-down academy of magic, study its schools, and find out why it
closed. It is inspired by the study/cast/explore/retire style of text-based
magic incrementals; the world, names, writing, art, music and numbers are all original.

**Status: design only. Nothing is built yet.** Numbers are starting points for
the balance simulator, not final values.

## Principles

1. **Knowledge is the best upgrade.** Secrets solved by the player beat raw waiting.
2. **Only cost limits you.** No land cap, energy or ads.
3. **Automation arrives early.** Auto-cast by minute 10, bulk buy from the start.
4. **One new system at a time.** Each tab appears when it is first useful.
5. **It ends.** Three endings, about 25-40 hours for the full game.

## Loop

1. Tap to gather mana and coin; buildings take over.
2. Study a school. Study turns mana into school XP; levels unlock spells,
   buildings and recipes, and each level adds 2% to that school's output.
3. Cast spells to boost production, make items or fight.
4. Transmute and enchant equipment, then explore.
5. Beat the area's guardian, or hit a wall, and retire for permanent bonuses.

| Time | What opens |
| --- | --- |
| 0 min | Gathering, first building |
| 2 min | Study, first spells |
| 10 min | Auto-cast |
| 20 min | Transmutation, equipment |
| 35 min | Exploration |
| 60 min | Secrets page, if none has been found yet |
| 2-3 h | First guardian and retirement |

## Schools

Choose a main school each life: double study speed, its signature spell, and
storylines only it can start. Every school can be studied in every life.

| School | Role | Signature spell |
| --- | --- | --- |
| Ember | Damage, smelting | Kindle: damage that builds each second |
| Tide | Mana, healing | High Water: raises maximum mana |
| Stone | Buildings, defence | Foundation: next building costs less |
| Gale | Speed, selling | Tailwind: shortens other spells' cooldowns |
| Verdant | Herbs, potions | Overgrowth: herbs multiply while idle |
| Bone | Sacrifice, summons | Tithe: trade health for power |
| Echo | Repetition | Again: recasts the last spell for free |
| Hollow | Secret; not listed in the game until found | Unlearn |

The first four are in the first version. The game always claims there are seven.

## Spells

- **Rituals** last a while and boost production.
- **Workings** are instant: make, transmute, enchant.
- **Battle spells** are cast during exploration, in the order you set.

Auto-cast has a mana floor per spell, so automation never starves study.
Spell and equipment loadouts are saved and swapped with one tap.

## Resources and buildings

Coin, mana, one essence per school, and materials (wood, ore, herbs, glass, bone).
A building costs `base * 1.12^owned` (1.15 for storage). Storage caps are
generous and rise with the buildings that need them.

First version: Lecture Hall, Mana Well, Ember Kiln, Tide Cistern, Stone Yard,
Gale Loft, Library, Dormitory, Workshop, Storehouse, Vault, Market Stall,
Observatory, Infirmary, Bell Tower.

## Exploration

Automatic fights, visible as an animated pixel scene. Preparation decides them:
equipment, battle spell order, and reading the enemy. Each enemy has a trait that
its description hints at. Defeat costs time, never items.

| Area | Guardian | Lesson |
| --- | --- | --- |
| Overgrown Quad | The Groundskeeper | Equipment matters |
| Flooded Cellars | The Drowned Bursar | Elements matter |
| The Shut Wing | The Examiner | Spell order matters |

## Equipment

Wand, robe, hat, ring and charm. Transmute from materials, then enchant from +1
to +10. Quality comes from the levels of the schools involved. No random drops
are needed for progress.

## Secret storylines

About 60 in the full game, 10 in the first version. Each is a riddle hinted at in
descriptions, solved by doing something unusual, and rewarded permanently.

- Hints appear as handwritten **margin notes** beside the thing they concern.
- The Secrets page shows how many are found, never how to solve the rest.
- Nothing can be missed for good: any storyline can be done in a later life.

Example: the Bell Tower's description says it "rings for absent students".
Leave it unpowered for a full minute, and it rings anyway; the Dormitory gains
a resident, and every later life starts with one.

## Retirement

- Lost: levels, buildings, resources, equipment.
- Kept: storylines, margin notes, loadouts, settings.
- Gained: **Tenure**, from total levels and guardians beaten, spent on a small
  tree (start resources, study speed, auto-buy, longer offline time).

The second life should reach the first guardian about four times faster.

## Story

The academy lost its charter one night and nobody will say why. You are its new
headmaster, and its only member of staff. Guardians are former faculty who
stayed. Endings: win the charter back, close the academy for good, or teach the
eighth school. *(The last needs Hollow.)*

## Screen

Portrait, 360x640 dp minimum, one-handed. Dark theme.

- **Top:** resources, with rates.
- **Upper third:** an animated scene. The academy visibly repairs itself as you
  build; exploration plays here.
- **Middle:** the current tab's list.
- **Bottom:** tabs for Academy, Study, Spells, Items, Explore.

Touch targets are at least 48 dp. The Back button closes panels. Body text uses
a readable font, with pixel lettering for headings. Options for text size,
reduced motion and high contrast.

## Pixel art

All original and generated by scripts in the project, so any sprite can be rebuilt.

- One master palette of 64 colours, with a ramp for each school.
- Icons 32x32; characters 48x48; guardians 96x96; scenes 180x120.
- Selective outlines, light from the upper left, hand-placed dithering, and
  integer scaling only so pixels stay square.
- Animation: 4-frame idles, 6-frame casts, candle flicker, rain, drifting dust.

First version: about 30 spell icons, 25 items, 15 buildings with 3 stages each,
12 enemies, 3 guardians, 4 scenes, the headmaster, and the app icon.

## Sound

Generated by the project's own synth; no samples or outside files.

- **Music:** a calm academy theme, one variation for each area, a guardian theme
  and a retirement piece. Layers fade in as the academy grows.
- **Effects:** tap, build, level up, a cast sound per school, hits, secret found,
  retirement.
- Separate music and effects sliders. Audio stops when the app is in the background.

## Technical plan

- TypeScript and Vite; canvas for scenes, DOM for lists. No game engine.
- Game rules are pure functions, separate from the screen, so a simulator can
  play whole runs to check pacing.
- Capacitor wraps the build as an Android app. No internet permission needed.
- Offline progress up to 12 hours. Saves are versioned, with a backup copy and
  export/import as text.
- A debug-signed APK is enough to install by hand. A lasting release key must
  stay out of this public repository.

## Build order

1. Rules, data and simulator
2. Screens and saving
3. Art
4. Sound
5. Exploration, secrets and retirement
6. APK, checks on small and large phone sizes, balance pass
