# Projects

A home for several standalone projects. Each lives in its own directory with
its own dependencies and scripts (most have a `package.json`) — there is no shared build and
nothing at the root to install. 

| Project | What it is |
| --- | --- |
| [`alchemy-forge/`](alchemy-forge/) | An element-crafting puzzle game for the phone. 495 elements to find; installs and plays offline when served over HTTPS. |
| [`starseed/`](starseed/) | An idle game about a self-replicating space probe. Three eras and the automation ladder are playable; prestige and offline progress are not built yet. |
| [`storied/`](storied/) | A phone-first reader for branching stories, driven entirely by JSON content in `storied/public/content/`. Seven demo stories ship on the shelf; a story can also be imported straight from a local file or folder, and a story already opened once stays readable with the network off. |
| [`pokefling/`](pokefling/) | An Angry Birds–style slingshot physics game for the phone, themed on Pokémon. Sixty levels in ten Kanto and Johto locations, items, and Pokémon Crystal's music played by a Game Boy–style synth. |
| [`pokedefense/`](pokedefense/) | A Pokémon tower defense game, portrait-first for the phone. Nine regions, Kanto to Paldea, and three side regions — the Orange Islands, Hisui and Kitakami: 108 maps with Gym Leaders and twelve Leagues, twelve endless maps, 178 evolving tower lines (legends included), catching, weather, Mega Evolution, Z-Moves, Dynamax and Terastallizing, a Battle Frontier, items, and music from the games. |
| [`pokeharvest/`](pokeharvest/) | A Pokémon farming game, portrait-first for the phone. Till, plant, water and harvest berries on a walkable farm with a day/night clock, and sell through the shipping bin or the Poké Mart. Pokémon work the farm by type. Befriend more in turn-based battles on Route 1, level them up and evolve them, upgrade your tools at the blacksmith, and pick perks as your skills grow. Send Pokémon to live in the barn and work while you're away, raise livestock, craft machines, cook, fill town requests and play a market that changes daily. Four seasons of berries, weather, a greenhouse, a Pokédex with rewards and Pokémon Crystal's music. A five-chapter story to revive Cobblevale Town, two more routes (a forest and a cave), roaming trainers, a Pokémon Center, crafting stations (Workbench, Furnace, Apricorn Workshop), 94 Pokémon and an on-screen d-pad. |
| [`hollowdeep/`](hollowdeep/) | An incremental mining game, portrait-first for the phone. Dig through five biomes to depth 200. The miner levels up and has stats, skills and a passive tree; there are machines that mine offline, furnaces and a workbench with 23 pieces of gear, a 42-mission story, daily contracts and a prestige layer. The pixel art, sound effects and generative ambient score are all made in code. |
| [`hearthrise/`](hearthrise/) | An incremental city-building game, portrait-first for the phone. Clear the ruins of a drowned city ward by ward and build it back on a grid per district, where every building likes or dislikes its neighbours. There are eight districts with their own hazards and 56 buildings, a Founder with stats, edicts and a passive tree, workshops and a Drafting Hall with 49 pieces of regalia, a 57-mission story with a choice at the top of the Spire, daily petitions, and the Tide as the prestige layer. The pixel art, sound effects and four-channel chiptune score are all made in code. |
| [`epochs/`](epochs/) | An incremental city game through the ages, portrait-first for the phone. One city grows from a Stone Age campfire to the Space Age across eight eras: put citizens to work, build from 14 lines of buildings that each have a style for every era (81 in all) and modernize the old ones in place, research 80 techs, raise 15 wonders, and decide what the city does when the Chronicle asks. Launching the colony ship is the prestige layer: carry Heritage to a new world with its own traits. The pixel art, sound effects and a score that changes ensemble with every era are all made in code. |
| [`voidwake/`](voidwake/) | An RPG space exploration survival game, portrait-first for the phone. Find the pieces of a broken colony ark across six sectors: jump across a star map on fuel and food, answer 70 events with crew stat checks, fight turn-based ship battles against a boss in every sector, and land your crew on nine kinds of world for real-time away missions with a thumb stick. Five crew classes with skill trees and gear, 15 upgradeable ship modules, a fabricator, three factions, a 36-mission story with three endings, and one persistent campaign with station checkpoints. The pixel art, sound effects and generative score are all made in code. |
| [`emberhold/`](emberhold/) | An idle skilling and combat RPG in the spirit of Melvor Idle 1 and 2, portrait-first for the phone. Thirty skills, including the second game's Ranching, Hunting, Beastcrafting, Construction and Enchantment. Mastery guilds replace item mastery. Combat has a triangle and ten damage types that monsters resist or are weak to, plus prayer, spells, slayer, seven dungeons, a stronghold and the Rift. There are farming plots, an agility course, constellations, a survey map with dig sites and a museum, a settlement, a ranch, familiars, 16 quests, 32 pets, a wave raid, and four game modes (Standard, Hardcore, Adventure and Ancient Relics). It keeps playing for up to 24 hours offline. The pixel art and sound are all made in code. |
| [`godcarcass/`](godcarcass/) | An incremental dungeon looter: a native Android game (libGDX), portrait only and offline, installed from an APK. Descend into a dead god through six zones, pack loot into a grid bag, parry, and climb out before the body wakes; dying costs part of the bag. Gear with six rarities, talents, a crew that loots while you're away, and the Heartbeat as the prestige layer. The sprites, sound effects and layered music are all made in code. |
| [`dragonwilds-editor/`](dragonwilds-editor/) | A browser-based character save editor for RuneScape: Dragonwilds. Wears any inventory item, such as the Fire Cape, by moving it into your equipment; the save never leaves your computer. |
| [`melvor2-pocket/`](melvor2-pocket/) | A portrait-mode web rebuild of the Melvor Idle 2 Demo for the phone, with every demo skill, combat, the shop, quests and offline progress. It ships no game data: you build `content.json` from your own Steam install and load it in your own browser. |
| [`simtowerweb/`](simtowerweb/) | A playable remake of SimTower (1994) — elevator scheduling, tenants and star ratings, with a portrait phone layout. It ships GPL-3.0 community sprites so it runs out of the box; the original bitmaps are not redistributable, so it reads them from a copy the player supplies, in the player's own browser. |

## Working on one

```bash
cd alchemy-forge
npm install
npm run dev
```

Each project's own README covers the rest.

## Deploying

Each project owns a workflow in [`.github/workflows/`](.github/workflows),
path-filtered so a change to one project never redeploys another. They publish
to the `s3.cmbeid.com` bucket, each under its own prefix.

Access is via a single account-wide IAM role assumed through OIDC, so no AWS
credentials are stored in GitHub and a new repo needs no per-repo setup — see
[`.github/aws/README.md`](.github/aws/README.md).

| Project | Live at |
| --- | --- |
| `alchemy-forge/` | http://s3.cmbeid.com/alchemy-forge/index.html |
| `starseed/` | http://s3.cmbeid.com/starseed/index.html |
| `storied/` | http://s3.cmbeid.com/storied/index.html |

`melvor2-pocket/`, `dragonwilds-editor/`, `simtowerweb/`, `pokefling/`, `pokedefense/`, `pokeharvest/`, `hollowdeep/`, `hearthrise/`, `epochs/`, `voidwake/` and `emberhold/` have no S3 workflow — they publish to Pages only. `godcarcass/` is an Android app and deploys nowhere: its workflow attaches an APK to each run.

### GitHub Pages

[`pages.yml`](.github/workflows/pages.yml) is the exception to the rule above:
it builds every project into one site, so all of them have to pass for any of
them to publish.

| Project | Live at |
| --- | --- |
| `alchemy-forge/` | https://cmbeid.github.io/Projects/alchemy-forge/ |
| `starseed/` | https://cmbeid.github.io/Projects/starseed/ |
| `storied/` | https://cmbeid.github.io/Projects/storied/ |
| `simtowerweb/` | https://cmbeid.github.io/Projects/simtowerweb/ |
| `pokefling/` | https://cmbeid.github.io/Projects/pokefling/ |
| `pokedefense/` | https://cmbeid.github.io/Projects/pokedefense/ |
| `pokeharvest/` | https://cmbeid.github.io/Projects/pokeharvest/ |
| `hollowdeep/` | https://cmbeid.github.io/Projects/hollowdeep/ |
| `hearthrise/` | https://cmbeid.github.io/Projects/hearthrise/ |
| `epochs/` | https://cmbeid.github.io/Projects/epochs/ |
| `voidwake/` | https://cmbeid.github.io/Projects/voidwake/ |
| `emberhold/` | https://cmbeid.github.io/Projects/emberhold/ |
| `dragonwilds-editor/` | https://cmbeid.github.io/Projects/dragonwilds-editor/ |
| `melvor2-pocket/` | https://cmbeid.github.io/Projects/melvor2-pocket/ |

Pages serves from a subdirectory, so a project published there has to resolve
its own assets relatively — `base: './'` in the Vite config, and no
origin-rooted paths at runtime (service worker registration and web manifests
are the usual offenders).

## Adding another

Make a directory, put a `package.json` in it, and add a row to the table above.
Keeping projects independent means one can change its toolchain, or be removed
entirely, without touching any other.

The root `.gitignore` covers the usual build output (`node_modules/`, `dist/`)
at any depth, so a new project generally needs no ignore rules of its own.

To deploy it, copy `deploy-alchemy-forge.yml`, then change the path filter, the
`S3_PREFIX` and the working directory, and set the `AWS_ROLE_ARN` repository
variable. The IAM role behind it is account-wide, so that variable is the only
per-repository step.
