/** Lists everything that needs a picture, for scripts/art/bake.py. */
import { writeFileSync } from 'node:fs';
import { AREAS, BUILDINGS, ENEMIES, RESOURCES, SCHOOL_DEFS } from '../src/data/core';
import { ITEMS } from '../src/data/items';
import { SPELLS } from '../src/data/spells';
const boss = new Set(AREAS.map((a) => a.boss));
writeFileSync('scripts/art/manifest.json', JSON.stringify({
  schools: SCHOOL_DEFS.map((x) => x.id), resources: RESOURCES.map((x) => x.id), buildings: BUILDINGS.map((x) => x.id),
  spells: SPELLS.map((x) => ({ id: x.id, art: x.art, school: x.school, kind: x.kind })),
  items: ITEMS.map((x) => ({ id: x.id, art: x.art, school: x.school, tier: x.tier })),
  enemies: ENEMIES.map((x) => ({ id: x.id, art: x.art, boss: boss.has(x.id), weak: x.weak })), areas: AREAS.map((x) => x.id),
}));
