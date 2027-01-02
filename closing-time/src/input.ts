import { screenToGround } from './pixel';

interface Stick { id: number; ox: number; oy: number; x: number; y: number; el: HTMLElement; knob: HTMLElement }
const REACH = 46;

/** Two floating thumb sticks, one per half of the screen, with keyboard and mouse as a fallback. */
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

  constructor(private zone: HTMLElement) {
    const make = (cls: string): Stick => {
      const el = document.createElement('div'), knob = document.createElement('i');
      el.className = `stick ${cls}`; el.append(knob); zone.append(el);
      return { id: -1, ox: 0, oy: 0, x: 0, y: 0, el, knob };
    };
    this.sticks = { left: make('left'), right: make('right') };
    zone.addEventListener('pointerdown', (e) => {
      if (!this.enabled) return;
      if (e.pointerType === 'mouse') { this.mouse = { ...this.local(e), down: true }; return; }
      e.preventDefault();
      const p = this.local(e), s = p.x < zone.clientWidth / 2 ? this.sticks.left : this.sticks.right;
      if (s.id !== -1) return;
      s.id = e.pointerId; s.ox = p.x; s.oy = p.y; s.x = s.y = 0;
      try { zone.setPointerCapture(e.pointerId); } catch { /* the pointer is already gone */ }
      this.show(s);
    });
    zone.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'mouse') { if (this.enabled) this.mouse = { ...this.local(e), down: (e.buttons & 1) === 1 }; return; }
      const s = this.find(e.pointerId);
      if (!s) return;
      const p = this.local(e);
      let dx = p.x - s.ox, dy = p.y - s.oy;
      const d = Math.hypot(dx, dy);
      if (d > REACH) { // the base trails the thumb, so turning back is always instant
        s.ox += dx * (1 - REACH / d); s.oy += dy * (1 - REACH / d);
        dx *= REACH / d; dy *= REACH / d;
      }
      s.x = dx / REACH; s.y = dy / REACH;
      this.show(s);
    });
    const up = (e: PointerEvent) => {
      if (e.pointerType === 'mouse' && this.mouse) this.mouse.down = false;
      const s = this.find(e.pointerId);
      if (s) { s.id = -1; s.x = s.y = 0; s.el.classList.remove('on'); }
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
  private show(s: Stick) {
    s.el.classList.add('on');
    s.el.style.transform = `translate(${s.ox}px,${s.oy}px)`;
    s.knob.style.transform = `translate(${s.x * REACH}px,${s.y * REACH}px)`;
  }
  release() {
    this.keys.clear(); this.mouse = null; this.dash = this.swap = false;
    for (const s of Object.values(this.sticks)) { s.id = -1; s.x = s.y = 0; s.el.classList.remove('on'); }
  }

  /** `px`, `py`: where the player is on the stage, for mouse aim. */
  poll(px: number, py: number) {
    const { left, right } = this.sticks, k = this.keys;
    const has = (...n: string[]) => (n.some((x) => k.has(x)) ? 1 : 0);
    let x = left.x + has('d', 'arrowright') - has('a', 'arrowleft'), y = left.y + has('s', 'arrowdown') - has('w', 'arrowup');
    const len = Math.hypot(x, y);
    if (len < 0.16) this.move = [0, 0];
    else {
      const [gx, gz] = screenToGround(x, y), g = Math.hypot(gx, gz), amt = Math.min(1, (len - 0.1) / 0.7);
      this.move = [(gx / g) * amt, (gz / g) * amt];
    }
    x = right.x; y = right.y;
    let firing = Math.hypot(x, y) > 0.3;
    if (!firing && this.mouse?.down) { x = this.mouse.x - px; y = this.mouse.y - py; firing = Math.hypot(x, y) > 4; }
    if (firing) { const [gx, gz] = screenToGround(x, y), g = Math.hypot(gx, gz); this.aim = [gx / g, gz / g]; } else this.aim = null;
  }
}
