import type { Eff } from '../data/types';
const UNITS = ['', 'K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc'];
export function num(n: number): string {
  if (!Number.isFinite(n)) return '0';
  if (n < 0) return '-' + num(-n);
  if (n < 10) return n === Math.floor(n) ? String(n) : n < 1 ? n.toFixed(2).replace(/0$/, '') : n.toFixed(1).replace(/\.0$/, '');
  if (n < 1000) return String(Math.floor(n));
  let i = Math.min(UNITS.length - 1, Math.floor(Math.log10(n) / 3 + 1e-9)), v = n / 1000 ** i;
  if (v >= 999.5 && i < UNITS.length - 1) { v = Math.max(1, v / 1000); i++; }
  const p = v < 10 ? 100 : v < 100 ? 10 : 1;
  return (Math.floor(v * p) / p).toFixed(p === 100 ? 2 : p === 10 ? 1 : 0) + UNITS[i];
}
export function time(s: number): string {
  if (!Number.isFinite(s) || s > 86400 * 99) return 'a very long time';
  s = Math.ceil(s);
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s / 60)}m ${s % 60}s`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`;
  return `${Math.floor(s / 86400)}d ${Math.floor((s % 86400) / 3600)}h`;
}
const NAMES: Record<string, string> = {
  'prod.all': 'everything you make', 'prod.mat': 'all materials', 'prod.essence': 'all essence', 'prod.coin': 'coin', 'prod.mana': 'mana', 'prod.wood': 'black timber', 'prod.slate': 'slate',
  'prod.herbs': 'night herbs', 'prod.ore': 'cold ore', 'prod.glass': 'smoked glass', 'prod.bones': 'clean bones', 'prod.ink': 'iron ink', 'prod.silver': 'moonsilver', 'prod.amber': 'grave amber', 'prod.null': 'nullstone',
  'cap.mana': 'mana storage', 'cap.coin': 'coin storage', 'cap.mat': 'material storage', 'cap.essence': 'essence storage', cap: 'all storage', study: 'study speed', rate: 'mana put into study', recall: 'relearning speed',
  dmg: 'damage', hp: 'health', def: 'defence', ritual: 'ritual length', recharge: 'working recharge speed', enchant: 'enchanting value', burn: 'burn damage', loot: 'spoils from exploring', tap: 'gathering by hand', leech: 'of damage dealt returned as health',
  beds: 'student', slots: 'battle spell slot', offline: 'hours of progress while away', start: 'rank of starting supplies', steward: 'steward',
};
export function effect(e: Eff, k = 1): string {
  return Object.entries(e).map(([key, raw]) => {
    const v = raw * k;
    if (key.endsWith('+')) { const n = key.slice(0, -1); return `+${num(v)} ${NAMES[n] ?? n}${v !== 1 && (n === 'beds' || n === 'slots') ? 's' : ''}`; }
    const p = `${v > 0 ? '+' : ''}${Math.round(v * 1000) / 10}%`;
    if (key === 'cheap') return `buildings cost less (${p})`;
    if (key === 'leech') return `${p.slice(1)} ${NAMES['leech']}`;
    const school = key.match(/^(dmg|prod)\.(ember|tide|stone|gale|verdant|bone|echo|hollow)$/);
    if (school) { const s = school[2]!; return `${p} ${s[0]!.toUpperCase()}${s.slice(1)} ${school[1] === 'dmg' ? 'damage' : 'essence'}`; }
    return `${p} ${NAMES[key] ?? key}`;
  }).join(', ');
}
