import { AR, EN, type Game, type Note } from '../game/engine';
import { cell, LIGHTS } from './dom';
import { num } from './format';
import { SC } from '../game/engine';

const W = 180, H = 120, K = 4;
const img = (src: string) => { const i = new Image(); i.src = `./art/${src}.png`; return i; };
const pics = new Map<string, HTMLImageElement>();
const get = (n: string) => { let i = pics.get(n); if (!i) pics.set(n, (i = img(n))); return i; };
interface Float { x: number; y: number; t: number; txt: string; col: string; big: boolean }
interface Mote { x: number; y: number; vx: number; vy: number; c: string; s: number }

const WEATHER: Record<string, { n: number; make: () => Mote }> = {
  rain: { n: 60, make: () => ({ x: Math.random() * 210, y: Math.random() * H, vx: -26, vy: 150 + Math.random() * 50, c: 'rgba(134,170,205,.35)', s: 1 }) },
  dust: { n: 26, make: () => ({ x: Math.random() * W, y: Math.random() * H, vx: 2 - Math.random() * 4, vy: -1 - Math.random() * 2, c: 'rgba(230,214,176,.4)', s: 1 }) },
  spore: { n: 30, make: () => ({ x: Math.random() * W, y: Math.random() * H, vx: 3 - Math.random() * 6, vy: -4 - Math.random() * 4, c: 'rgba(200,230,130,.55)', s: 1 }) },
  ash: { n: 34, make: () => ({ x: Math.random() * W, y: Math.random() * H, vx: 5 - Math.random() * 10, vy: -14 - Math.random() * 14, c: Math.random() < 0.5 ? 'rgba(255,150,60,.8)' : 'rgba(170,150,150,.5)', s: 1 }) },
  void: { n: 24, make: () => ({ x: Math.random() * W, y: Math.random() * H, vx: 0, vy: -3 - Math.random() * 4, c: 'rgba(234,127,152,.5)', s: 1 }) },
};
const MOOD: Record<string, string> = { quad: 'rain', rookery: 'rain', cellars: 'dust', shut: 'dust', glass: 'spore', ossuary: 'dust', vault: 'dust', kiln: 'ash', registry: 'dust', door: 'void' };

export class Scene {
  canvas = document.createElement('canvas');
  private c: CanvasRenderingContext2D;
  private floats: Float[] = [];
  private motes: Mote[] = [];
  private mood = '';
  private castT = 0; private hitT = 0; private hurtT = 0; private flash = 0; private flashCol = '#fff';
  private t = 0;
  constructor(private g: () => Game) {
    this.canvas.width = W * K; this.canvas.height = H * K;
    this.canvas.setAttribute('role', 'img');
    this.c = this.canvas.getContext('2d')!;
    for (const n of ['enemies', 'bosses']) get(n);
  }
  stage() { const s = this.g().s, n = Object.values(s.b).reduce((a, b) => a + b, 0); return n >= 160 ? 4 : n >= 80 ? 3 : n >= 35 ? 2 : n >= 12 ? 1 : 0; }
  note(n: Note) {
    if (n.t === 'hit') {
      if (n.who === 'enemy') { this.hitT = 0.16; this.float(132, 52, num(n.n), n.school ? SC[n.school]!.color : '#fff', n.n > 0); }
      else { this.hurtT = 0.18; this.float(46, 62, num(n.n), '#ff7b6b', false); }
    } else if (n.t === 'miss') this.float(132, 52, n.why, '#b4afb2', false);
    else if (n.t === 'heal') this.float(46, 52, '+' + num(n.n), '#a4e27a', false);
    else if (n.t === 'cast' && n.spell.kind === 'battle') { this.castT = 0.45; this.float(58, 44, n.spell.name, SC[n.spell.school]!.color, false); }
    else if (n.t === 'cast' || n.t === 'secret') { this.flash = 0.5; this.flashCol = n.t === 'cast' ? SC[n.spell.school]!.color : '#fff4bd'; }
  }
  private float(x: number, y: number, txt: string, col: string, big: boolean) { if (this.floats.length > 14) this.floats.shift(); this.floats.push({ x: x + Math.random() * 18 - 9, y: y + Math.random() * 8 - 4, t: 0, txt, col, big }); }
  draw(dt: number) {
    const { c } = this, g = this.g(), s = g.s, x = s.explore, calm = s.set.calm;
    this.t += dt;
    const bg = x ? x.area : `academy${this.stage()}`, mood = x ? MOOD[x.area]! : 'rain';
    if (mood !== this.mood) { this.mood = mood; this.motes = Array.from({ length: WEATHER[mood]!.n }, WEATHER[mood]!.make); }
    c.setTransform(K, 0, 0, K, 0, 0); c.imageSmoothingEnabled = false; c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    const shake = !calm && this.hurtT > 0 ? Math.round(Math.sin(this.t * 60) * 1.4) : 0;
    c.translate(shake, 0);
    const back = get(bg);
    if (back.complete && back.naturalWidth) c.drawImage(back, 0, 0); else { c.fillStyle = '#0b0a14'; c.fillRect(0, 0, W, H); }
    // Lamps breathe
    c.globalCompositeOperation = 'lighter';
    for (const [i, [lx, ly, r]] of (LIGHTS[bg] ?? []).entries()) {
      const f = calm ? 0.5 : 0.5 + 0.28 * Math.sin(this.t * (2.1 + (i % 5) * 0.7) + i * 1.9) + 0.2 * Math.sin(this.t * 9.7 + i * 5.1);
      c.globalAlpha = Math.max(0, f) * 0.16; c.fillStyle = bg === 'vault' ? '#c6aae8' : bg === 'door' ? '#ea7f98' : '#ffa850';
      for (const q of [1, 0.66, 0.36]) this.disc(lx, ly, r * q);
    }
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    if (x) this.battle(g);
    for (const m of this.motes) {
      if (!calm) { m.x += m.vx * dt; m.y += m.vy * dt; }
      if (m.y > H || m.y < -4 || m.x < -6 || m.x > 216) { Object.assign(m, WEATHER[mood]!.make()); m.y = m.vy > 0 ? -3 : H; }
      c.fillStyle = m.c; c.fillRect(Math.round(m.x), Math.round(m.y), 1, mood === 'rain' ? 4 : 1);
    }
    if (this.flash > 0) { this.flash -= dt; c.globalAlpha = Math.max(0, this.flash) * (calm ? 0.15 : 0.5); c.fillStyle = this.flashCol; c.fillRect(-4, 0, W + 8, H); c.globalAlpha = 1; }
    c.textAlign = 'center';
    for (const f of this.floats) {
      f.t += dt; const y = f.y - f.t * 22; c.globalAlpha = Math.min(1, 2.6 - f.t * 2.4); if (c.globalAlpha <= 0) continue;
      c.font = `${f.big ? 11 : 9}px "Jersey 15"`; c.fillStyle = '#0b0a14'; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) c.fillText(f.txt, f.x + a * 0.8, y + b * 0.8); c.fillStyle = f.col; c.fillText(f.txt, f.x, y);
    }
    c.globalAlpha = 1; this.floats = this.floats.filter((f) => f.t < 1.05);
    this.castT -= dt; this.hitT -= dt; this.hurtT -= dt;
  }
  private disc(x: number, y: number, r: number) { for (let j = -Math.floor(r); j <= r; j++) { const w = Math.floor(Math.sqrt(r * r - j * j)); this.c.fillRect(Math.round(x) - w, Math.round(y) + j, w * 2, 1); } }
  private shadow(x: number, w: number) { this.c.fillStyle = 'rgba(4,4,10,.5)'; this.c.fillRect(x - w, 111, w * 2, 3); this.c.fillRect(x - w + 4, 110, w * 2 - 8, 5); }
  private battle(g: Game) {
    const { c } = this, x = g.s.explore!, frame = Math.floor(this.t * 5) % 4, e = EN[x.enemy]!, boss = AR[x.area]!.boss === x.enemy;
    this.shadow(42, 15);
    const p = cell('enemies', `${this.castT > 0 ? 'cast' : 'player'}.${frame}`);
    c.drawImage(get('enemies'), p.x, p.y, 48, 48, 18, 65, 48, 48);
    if (x.shield > 0) { c.globalAlpha = 0.35 + 0.15 * Math.sin(this.t * 4); c.strokeStyle = '#86cbdc'; c.lineWidth = 1; c.beginPath(); c.ellipse(42, 90, 22, 27, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    if (x.rest > 0) return;
    const sheet = boss ? 'bosses' : 'enemies', q = cell(sheet, `${e.id}.${frame}`), enter = Math.min(1, x.time * 3), dx = Math.round((1 - enter) * 30 + (this.hitT > 0 ? 3 : 0));
    this.shadow(boss ? 130 : 136, boss ? 30 : 16);
    if (this.hitT > 0) c.filter = 'brightness(1.9)';
    c.globalAlpha = enter;
    c.drawImage(get(sheet), q.x, q.y, q.s, q.s, (boss ? 82 : 112) + dx, boss ? 18 : 65, q.s, q.s);
    c.filter = 'none'; c.globalAlpha = 1;
    if (x.burnT > 0) for (let i = 0; i < 6; i++) { c.fillStyle = i % 2 ? '#f6a044' : '#ffe08a'; const k = (this.t * 1.6 + i / 6) % 1; c.fillRect(Math.round(124 + i * 5 + Math.sin(this.t * 6 + i) * 2), Math.round(108 - k * 32), 1, 2); }
    if (x.stunT > 0) for (let i = 0; i < 3; i++) { c.fillStyle = '#fff4bd'; c.fillRect(Math.round(136 + Math.cos(this.t * 5 + i * 2.1) * 13), Math.round((boss ? 22 : 64) + Math.sin(this.t * 5 + i * 2.1) * 3), 2, 2); }
  }
}
