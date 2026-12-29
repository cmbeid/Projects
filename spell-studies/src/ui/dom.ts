import atlas from '../data/atlas.json';
type Sheet = { size: number; cols: number; rows: number; at: Record<string, number> };
const sheets = atlas as unknown as Record<'icons' | 'buildings' | 'enemies' | 'bosses', Sheet>;
export const LIGHTS = atlas.lights as unknown as Record<string, [number, number, number][]>;
export function cell(sheet: keyof typeof sheets, name: string) {
  const s = sheets[sheet], i = s.at[name] ?? 0;
  return { x: (i % s.cols) * s.size, y: Math.floor(i / s.cols) * s.size, s: s.size };
}
/** An icon as HTML. `px` is its size on screen. */
export function pic(name: string, px = 32, sheet: keyof typeof sheets = 'icons', cls = '') {
  const s = sheets[sheet], i = s.at[name] ?? 0, k = px / s.size;
  return `<i class="pic ${cls}" aria-hidden="true" style="width:${px}px;height:${px}px;background-image:url(./art/${sheet}.png);background-size:${s.cols * s.size * k}px ${s.rows * s.size * k}px;background-position:${-(i % s.cols) * px}px ${-Math.floor(i / s.cols) * px}px"></i>`;
}
export function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = '', html = '', on?: (e: Event) => void): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html) e.innerHTML = html;
  if (on) e.addEventListener('click', on);
  return e;
}
/** Setters that skip the DOM when nothing changed: these run several times a second. */
export const text = (e: HTMLElement, t: string) => { if (e.textContent !== t) e.textContent = t; };
export const html = (e: HTMLElement & { _h?: string }, t: string) => { if (e._h !== t) { e._h = t; e.innerHTML = t; } };
export const flag = (e: HTMLElement, c: string, on: boolean) => { if (e.classList.contains(c) !== on) e.classList.toggle(c, on); };
export const wide = (e: HTMLElement, f: number) => { const w = `scaleX(${Math.max(0, Math.min(1, f)).toFixed(3)})`; if (e.style.transform !== w) e.style.transform = w; };
