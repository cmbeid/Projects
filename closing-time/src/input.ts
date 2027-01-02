import { screenToGround } from './pixel';

interface Stick { id: number; hx: number; hy: number; at: number; ox: number; oy: number; x: number; y: number; el: HTMLElement; knob: HTMLElement }
/** Thumb travel for full tilt, and how far a touch may shift the stick from its resting place. */
const REACH = 34, SLACK = 20;

/** Two thumb sticks that live in the deck below the scene, with keyboard and mouse as a fallback. */
export class Input {
  /** Ground-space direction, length 0 to 1. */
  move: [number, number] = [0, 0];
  /** Ground-space aim, or null when the player leaves aiming to the game. */
  aim: [number, number] | null = null;
  mouse: { x: number; y: number; down: boolean } | null = null;
  dash = false; swap = false; bag = false;
  enabled = false;
  private keys = new Set<string>();
  private sticks: { left: Stick; right: Stick };

  constructor(private zone: HTMLElement, private deck: HTMLElement) {
    const layer = document.createElement('div');
    layer.id = 'sticks'; deck.append(layer);
    const make = (cls: string): Stick => {
      const el = document.createElement('div'), knob = document.createElement('i');
      el.className = `stick ${cls}`; el.append(knob); layer.append(el);
      return { id: -1, hx: 0, hy: 0, at: 0, ox: 0, oy: 0, x: 0, y: 0, el, knob };
    };
    this.sticks = { left: make('left'), right: make('right') };
    zone.addEventListener('pointerdown', (e) => {
      if (!this.enabled) return;
      if (e.pointerType === 'mouse') { this.mouse = { ...this.local(e), down: true }; return; }
      e.preventDefault();
      const p = this.onDeck(e);
      if (p.y < 0) return; // only the deck steers, so thumbs stay off the scene
      const s = p.x < deck.clientWidth / 2 ? this.sticks.left : this.sticks.right;
      if (s.id !== -1) return;
      s.id = e.pointerId; s.at = e.timeStamp;
      // The stick settles slightly toward the thumb, then stays put.
      const dx = p.x - s.hx, dy = p.y - s.hy, k = Math.min(1, SLACK / (Math.hypot(dx, dy) || 1));
      s.ox = s.hx + dx * k; s.oy = s.hy + dy * k;
      try { zone.setPointerCapture(e.pointerId); } catch { /* the pointer is already gone */ }
      this.tilt(s, p);
    });
    zone.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'mouse') { if (this.enabled) this.mouse = { ...this.local(e), down: (e.buttons & 1) === 1 }; return; }
      const s = this.find(e.pointerId);
      if (s) this.tilt(s, this.onDeck(e));
    });
    const up = (e: PointerEvent) => {
      if (e.pointerType === 'mouse' && this.mouse) this.mouse.down = false;
      const s = this.find(e.pointerId);
      if (!s) return;
      if (e.type === 'pointerup' && s === this.sticks.right && e.timeStamp - s.at < 200 && Math.hypot(s.x, s.y) < 0.75) this.dash = true;
      this.rest(s);
    };
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) zone.addEventListener(t, up);
    zone.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('keydown', (e) => {
      const k = e.key.toLowerCase();
      if (e.repeat) return;
      if (k === 'b' || k === 'tab' || k === 'escape') { this.bag = true; if (k === 'tab') e.preventDefault(); }
      if (!this.enabled) return;
      this.keys.add(k);
      if (k === ' ') { this.dash = true; e.preventDefault(); }
      if (k === 'q') this.swap = true;
    });
    addEventListener('keyup', (e) => this.keys.delete(e.key.toLowerCase()));
    addEventListener('blur', () => this.release());
  }

  private local(e: PointerEvent) { const r = this.zone.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  private find(id: number) { return Object.values(this.sticks).find((s) => s.id === id); }
  private onDeck(e: PointerEvent) { const r = this.deck.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  private tilt(s: Stick, p: { x: number; y: number }) {
    const dx = p.x - s.ox, dy = p.y - s.oy, k = 1 / Math.max(REACH, Math.hypot(dx, dy));
    s.x = dx * k; s.y = dy * k;
    s.el.classList.add('on');
    this.show(s);
  }
  private rest(s: Stick) { s.id = -1; s.x = s.y = 0; s.ox = s.hx; s.oy = s.hy; s.el.classList.remove('on'); this.show(s); }
  private show(s: Stick) {
    s.el.style.transform = `translate(${s.ox}px,${s.oy}px)`;
    s.knob.style.transform = `translate(${s.x * REACH}px,${s.y * REACH}px)`;
  }
  /** Call once the deck is visible, and whenever its size changes. */
  layout() {
    const d = this.deck.getBoundingClientRect();
    for (const side of ['left', 'right'] as const) {
      const r = this.deck.querySelector(`.home.${side}`)!.getBoundingClientRect(), s = this.sticks[side];
      s.hx = r.left - d.left + r.width / 2; s.hy = r.top - d.top + r.height / 2;
      if (s.id === -1) this.rest(s);
    }
  }
  release() {
    this.keys.clear(); this.mouse = null; this.dash = this.swap = false;
    for (const s of Object.values(this.sticks)) this.rest(s);
  }

  /** `px`, `py`: where the player is on the stage, for mouse aim. */
  poll(px: number, py: number) {
    const { left, right } = this.sticks, k = this.keys;
    const has = (...n: string[]) => (n.some((x) => k.has(x)) ? 1 : 0);
    let x = left.x + has('d', 'arrowright') - has('a', 'arrowleft'), y = left.y + has('s', 'arrowdown') - has('w', 'arrowup');
    const len = Math.hypot(x, y);
    if (len < 0.2) this.move = [0, 0];
    else {
      const [gx, gz] = screenToGround(x, y), g = Math.hypot(gx, gz), amt = Math.min(1, len / 0.7);
      this.move = [(gx / g) * amt, (gz / g) * amt];
    }
    x = right.x; y = right.y;
    let firing = Math.hypot(x, y) > 0.45;
    if (!firing && this.mouse?.down) { x = this.mouse.x - px; y = this.mouse.y - py; firing = Math.hypot(x, y) > 4; }
    if (firing) { const [gx, gz] = screenToGround(x, y), g = Math.hypot(gx, gz); this.aim = [gx / g, gz / g]; } else this.aim = null;
  }
}
