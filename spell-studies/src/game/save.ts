import { newState, type State } from './state';

const KEY = 'spell-studies', BACKUP = 'spell-studies-backup';

/** Fill anything an older save lacks from a fresh state, one level deep. */
export function revive(raw: unknown): State {
  const s = raw as Partial<State>;
  if (!s || typeof s !== 'object' || s.v !== 1 || !s.res || !s.lvl) throw new Error('This is not a Spell Studies save.');
  const base = newState() as unknown as Record<string, unknown>;
  for (const [k, v] of Object.entries(s)) {
    const b = base[k];
    base[k] = v && b && typeof v === 'object' && typeof b === 'object' && !Array.isArray(v) ? { ...b, ...v } : v;
  }
  return base as unknown as State;
}
export const encode = (s: State) => 'SS1.' + btoa(unescape(encodeURIComponent(JSON.stringify(s))));
export function decode(text: string): State {
  const t = text.trim();
  if (!t.startsWith('SS1.')) throw new Error('This is not a Spell Studies save.');
  let raw: unknown;
  try { raw = JSON.parse(decodeURIComponent(escape(atob(t.slice(4))))); } catch { throw new Error('This save is damaged or incomplete.'); }
  return revive(raw);
}
export function save(s: State) {
  s.clock = Date.now();
  const text = JSON.stringify(s), old = localStorage.getItem(KEY);
  if (old) localStorage.setItem(BACKUP, old);
  localStorage.setItem(KEY, text);
}
export function load(): State | null {
  for (const key of [KEY, BACKUP]) {
    const text = localStorage.getItem(key);
    if (!text) continue;
    try { return revive(JSON.parse(text)); } catch { /* fall through to the backup */ }
  }
  return null;
}
export const wipe = () => { localStorage.removeItem(KEY); localStorage.removeItem(BACKUP); };
