import * as THREE from 'three';
import { play, setHeat } from './audio';
import { drawText, textWidth } from './font';
import type { Input } from './input';
import { DOOR, LOW, TALL, generate, setDoors, sight, solid, type Level, type Room } from './level';
import { ELEMENT, RARITY, bodyStats, gunStats, rollItem, scrapValue, type Element, type GunBase, type GunStats, type Item } from './loot';
import { COIN, CRATE, ENEMY_MODEL, GUN_MODEL, HERO, PARCEL, PRETZEL, SHUTTER, geo, type EnemyKind } from './models';
import type { PixelView } from './pixel';
import { Pool } from './pool';
import { Rng } from './rng';
import { BAG_SIZE, store, type Save } from './save';
import { World } from './world';

interface Enemy {
  kind: EnemyKind; x: number; z: number; r: number; hp: number; max: number; spd: number; dmg: number;
  yaw: number; t: number; state: string; flash: number; kx: number; kz: number; dx: number; dz: number;
  burn: number; burnDps: number; slow: number; elite: boolean; spawn: number; age: number; detour: number; side: number; n: number;
}
interface Shot {
  x: number; z: number; vx: number; vz: number; life: number; dmg: number; r: number; color: THREE.Color; foe: boolean;
  gun?: GunStats; element?: Element; grail?: string; pierce: number; hit: Enemy[]; blast: number; long: number;
}
interface Bit { x: number; y: number; z: number; vx: number; vy: number; vz: number; life: number; s: number; color: THREE.Color; spin: number }
interface Drop { kind: 'coin' | 'pretzel' | 'item'; x: number; y: number; z: number; vx: number; vy: number; vz: number; t: number; n: number; item?: Item; pull: boolean }
interface Hazard { x: number; z: number; r: number; t: number; dur: number; dmg: number }
interface Label { x: number; y: number; z: number; t: number; s: string; color: string }

export interface Hooks {
  loot(item: Item, scrapped: Item | null): void;
  toast(text: string): void;
  dead(): void;
  floor(n: number): void;
}

const STATS: Record<EnemyKind, { hp: number; spd: number; dmg: number; r: number; cost: number; from: number; coins: number }> = {
  dummy: { hp: 17, spd: 3.5, dmg: 7, r: 0.32, cost: 1, from: 1, coins: 1 },
  buffer: { hp: 36, spd: 2.5, dmg: 11, r: 0.42, cost: 1.6, from: 1, coins: 2 },
  drone: { hp: 25, spd: 2.3, dmg: 9, r: 0.36, cost: 2, from: 1, coins: 2 },
  cart: { hp: 50, spd: 1.9, dmg: 17, r: 0.45, cost: 2.6, from: 2, coins: 3 },
  vendor: { hp: 120, spd: 0.7, dmg: 10, r: 0.55, cost: 4, from: 2, coins: 6 },
  claw: { hp: 1250, spd: 0.9, dmg: 14, r: 1.05, cost: 99, from: 3, coins: 40 },
};
const KINDS = Object.keys(STATS) as EnemyKind[];
const C = (hex: string, k = 1) => new THREE.Color(hex).multiplyScalar(k);
const COL = {
  staple: C('#fff0b8', 1.6), foe: C('#ff4a3a', 2.4), white: C('#ffffff'), hot: C('#ffffff', 5), gold: C('#ffdc7a', 1.9), ice: C('#8fc4ff', 1.5), burn: C('#ff9a55', 1.7),
  spark: C('#ffd06a', 1.7), blood: C('#ff6b57', 1.2), coin: C('#ffc530', 0.28), tell: C('#ff4a3a', 0.85), lift: C('#63e08a', 0.8), target: C('#fff3d6', 0.5), me: C('#ffd99a', 0.2),
};
const ELEMENT_COLOR = { spicy: C(ELEMENT.spicy.color, 2), static: C(ELEMENT.static.color, 1.8), frosty: C(ELEMENT.frosty.color, 1.7) };
const RARITY_COLOR = RARITY.map((r) => C(r.color, 1.15)), BEAM = RARITY.map((r, i) => C(r.color, 0.35 + i * 0.12)), POOL = RARITY.map((r) => C(r.color, 0.4));
const SUB = 1 / 60;
const turn = (a: number, b: number, k: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * Math.min(1, k);

function discTexture(ring: boolean) {
  const n = 32, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d')!, im = g.createImageData(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const d = Math.hypot(x - 15.5, y - 15.5) / 16, v = ring ? (d > 1 ? 0 : d > 0.87 ? 255 : 60) : Math.round(Math.max(0, 1 - d) ** 1.3 * 5) * 51;
    im.data.set([v, v, v, 255], (y * n + x) * 4);
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  return t;
}

export class Game {
  running = false;
  level!: Level;
  rooms: { room: Room; crates: { x: number; z: number; open: boolean }[] }[] = [];
  me = { x: 0, z: 0, yaw: 2.4, hp: 100, iframe: 0, dashT: 0, dashCd: 0, dx: 0, dz: 0, step: 0, dead: false, recoil: 0, moving: false };
  body = bodyStats({ guns: [null as never, null], vest: null, shoes: null });
  slot = 0;
  ammo = [0, 0]; reload = [0, 0]; private cool = [0, 0]; private shots = [0, 0];
  enemies: Enemy[] = [];
  boss: Enemy | null = null;
  kills = 0;
  private bullets: Shot[] = []; private bits: Bit[] = []; private drops: Drop[] = []; private hazards: Hazard[] = []; private labels: Label[] = [];
  private world: World | null = null;
  private stats: (GunStats | null)[] = [null, null];
  private rng = new Rng((Date.now() ^ (Math.random() * 1e9)) >>> 0);
  private active: Room | null = null; private waves = 0; private gap = 0;
  private cam = { x: 0, z: 0 }; private shake = 0; private stop = 0; private hurt = 0; private time = 0; private ride = 0;
  private target: Enemy | null = null; private loyal: { e: Enemy | null; n: number } = { e: null, n: 0 };
  private calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Scene
  private sun = new THREE.DirectionalLight('#ffe2b8', 2.1); private flash = new THREE.PointLight('#ffcf8a', 0, 7, 1.4);
  private lit = new THREE.MeshLambertMaterial({ vertexColors: true });
  private hero = new THREE.Group(); private torso = new THREE.Group(); private legs: THREE.Mesh[] = []; private guns = new Map<string, THREE.Mesh>();
  private pools: Record<EnemyKind | 'shot' | 'bit' | 'coin' | 'pretzel' | 'parcel' | 'crate' | 'shutter' | 'beam' | 'glow' | 'ring', Pool>;

  constructor(private view: PixelView, private overlay: CanvasRenderingContext2D, private input: Input, public save: Save, private hooks: Hooks) {
    const s = view.scene;
    s.background = new THREE.Color('#0b1418');
    this.lit.shadowSide = THREE.FrontSide;
    s.add(new THREE.HemisphereLight('#b9d6e6', '#5b4a52', 1.25), this.sun, this.sun.target, this.flash);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    this.sun.shadow.bias = -0.002; this.sun.shadow.normalBias = 0.03;
    Object.assign(this.sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 60 });

    const mesh = (g: THREE.BufferGeometry) => { const m = new THREE.Mesh(g, this.lit); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; };
    this.torso.add(mesh(geo(HERO.body)));
    for (const [k, v] of Object.entries(GUN_MODEL)) { const m = mesh(geo(v)); m.position.set(0, 0.52, 0.34); m.visible = false; this.guns.set(k, m); this.torso.add(m); }
    for (const x of [-0.13, 0.13]) { const m = mesh(geo(HERO.leg)); m.position.set(x, 0.42, 0); this.legs.push(m); this.hero.add(m); }
    this.hero.add(this.torso); this.hero.scale.setScalar(1.15);
    s.add(this.hero);

    const plain = new THREE.MeshBasicMaterial({ vertexColors: true });
    const add = (map: THREE.Texture | null) => new THREE.MeshBasicMaterial({ map, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false });
    const cube = geo([[0, -0.5, 0, 1, 1, 1, '#ffffff']]), disc = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
    const p: Partial<typeof this.pools> = {};
    for (const k of KINDS) p[k] = new Pool(geo(ENEMY_MODEL[k]), this.lit, k === 'claw' ? 1 : 24, s, true);
    p.crate = new Pool(geo(CRATE), this.lit, 4, s, true);
    p.parcel = new Pool(geo(PARCEL), this.lit, 40, s, true);
    p.coin = new Pool(geo(COIN), this.lit, 90, s);
    p.pretzel = new Pool(geo(PRETZEL), this.lit, 12, s);
    p.shutter = new Pool(geo(SHUTTER), this.lit, 24, s, true);
    p.shot = new Pool(cube, plain, 220, s);
    p.bit = new Pool(cube, plain, 320, s);
    p.glow = new Pool(disc, add(discTexture(false)), 160, s);
    p.ring = new Pool(disc, add(discTexture(true)), 24, s);
    p.beam = new Pool(geo([[0, 0, 0, 0.16, 2.6, 0.16, '#ffffff'], [0, 0, 0, 0.36, 1.2, 0.36, '#555555']]), new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), 40, s);
    this.pools = p as typeof this.pools;
    this.refit();
  }

  /** Re-reads everything that depends on equipped gear. */
  refit() {
    const before = this.body.maxHp;
    this.body = bodyStats(this.save.gear);
    if (this.body.maxHp > before) this.me.hp += this.body.maxHp - before;
    this.me.hp = Math.min(this.me.hp, this.body.maxHp);
    this.stats = this.save.gear.guns.map((g) => (g ? gunStats(g) : null));
    this.stats.forEach((s, i) => { this.ammo[i] = Math.min(this.ammo[i]!, s?.mag ?? 0); });
    if (!this.stats[this.slot]) this.slot = 0;
    for (const [k, m] of this.guns) m.visible = k === this.gun.base;
  }
  get gun() { return this.save.gear.guns[this.slot]!; }
  get gunStat() { return this.stats[this.slot]!; }
  swap() {
    if (!this.save.gear.guns[1]) { this.hooks.toast('Second holster is empty'); return; }
    this.slot = 1 - this.slot; this.cool[this.slot] = Math.max(this.cool[this.slot]!, 0.12);
    this.refit(); play('reload');
  }
  /** Fresh magazine when a different gun goes into a holster. */
  fill(i: number) { this.ammo[i] = this.stats[i]?.mag ?? 0; this.reload[i] = 0; }

  enter(floor: number) {
    this.save.floor = floor; this.save.best = Math.max(this.save.best, floor);
    store(this.save);
    this.level = generate(Math.floor(this.rng.next() * 2 ** 31), floor);
    this.world?.dispose();
    this.world = new World(this.level, this.lit);
    this.view.scene.add(this.world.group);
    this.rooms = this.level.rooms.map((room) => ({ room, crates: room.kind === 'stock' ? [{ x: room.cx - 1, z: room.cz, open: false }, { x: room.cx + 1, z: room.cz, open: false }] : [] }));
    const s = this.level.rooms[0]!;
    Object.assign(this.me, { x: s.cx, z: s.cz, dead: false, dashT: 0, dashCd: 0, iframe: 1 });
    Object.assign(this.cam, { x: s.cx, z: s.cz });
    this.enemies = []; this.bullets = []; this.bits = []; this.drops = []; this.hazards = []; this.labels = [];
    this.boss = this.active = this.target = null; this.loyal = { e: null, n: 0 }; this.ride = 0; this.hurt = 0;
    this.refit(); this.fill(0); this.fill(1);
    this.hooks.floor(floor);
  }
  revive() { this.me.hp = this.body.maxHp; this.enter(this.save.floor); }

  // ---- simulation ----------------------------------------------------------

  update(dt: number) {
    dt = Math.min(dt, 0.05);
    this.time += dt;
    if (!this.running) { this.view.look(this.cam.x, this.cam.z); return; }
    const [px, py] = this.view.project(this.me.x, 0.6, this.me.z);
    this.input.poll((px - 2) * this.view.scale, (py - 2) * this.view.scale);
    if (this.input.swap) { this.input.swap = false; this.swap(); }
    if (this.stop > 0) this.stop -= dt; // hit-stop: a few frozen frames sell a big hit
    else for (let left = dt; left > 1e-4; left -= SUB) this.tick(Math.min(left, SUB));
    const k = 1 - Math.exp(-7 * dt), me = this.me;
    const fx = this.input.aim?.[0] ?? (this.target ? Math.sin(me.yaw) : 0), fz = this.input.aim?.[1] ?? (this.target ? Math.cos(me.yaw) : 0);
    // Sit the player above centre, clear of both thumbs.
    this.cam.x += (me.x + fx * 1.1 + 1.1 - this.cam.x) * k; this.cam.z += (me.z + fz * 1.1 + 1.1 - this.cam.z) * k;
    this.shake = Math.max(0, this.shake - dt * 5); this.hurt = Math.max(0, this.hurt - dt * 2.4);
    const a = this.calm ? 0 : this.shake;
    this.view.look(this.cam.x, this.cam.z, (Math.random() - 0.5) * 2 * a, (Math.random() - 0.5) * 2 * a);
  }

  private tick(dt: number) {
    const me = this.me;
    if (!me.dead) { this.movePlayer(dt); this.shoot(dt); this.flow(dt); }
    for (const e of this.enemies) this.think(e, dt);
    this.enemies = this.enemies.filter((e) => e.hp > 0);
    this.moveShots(dt);
    for (const h of this.hazards) if ((h.t += dt) >= h.dur) this.boom(h.x, h.z, h.r, h.dmg, true);
    this.hazards = this.hazards.filter((h) => h.t < h.dur);
    this.moveDrops(dt);
    for (const b of this.bits) {
      b.life -= dt; b.vy -= 16 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
      if (b.y < 0.05) { b.y = 0.05; b.vy *= -0.4; b.vx *= 0.7; b.vz *= 0.7; }
    }
    this.bits = this.bits.filter((b) => b.life > 0);
    for (const l of this.labels) { l.t += dt; l.y += dt * (1.6 - l.t * 1.6); }
    this.labels = this.labels.filter((l) => l.t < 0.75);
  }

  private blocked(x: number, z: number, r: number, mask: number) {
    for (let a = Math.round(x - r); a <= Math.round(x + r); a++) for (let b = Math.round(z - r); b <= Math.round(z + r); b++) if (solid(this.level, a, b, mask)) return true;
    return false;
  }
  private slide(o: { x: number; z: number }, dx: number, dz: number, r: number, mask: number) {
    let hit = false;
    if (!this.blocked(o.x + dx, o.z, r, mask)) o.x += dx; else hit = true;
    if (!this.blocked(o.x, o.z + dz, r, mask)) o.z += dz; else hit = true;
    return hit;
  }

  private movePlayer(dt: number) {
    const me = this.me, [mx, mz] = this.input.move;
    me.iframe = Math.max(0, me.iframe - dt); me.dashCd = Math.max(0, me.dashCd - dt); me.recoil = Math.max(0, me.recoil - dt * 8);
    me.hp = Math.min(this.body.maxHp, me.hp + this.body.regen * dt);
    me.moving = Math.hypot(mx, mz) > 0.05;
    if (this.input.dash) {
      this.input.dash = false;
      if (me.dashCd <= 0) {
        const l = Math.hypot(mx, mz);
        me.dx = l > 0.05 ? mx / l : Math.sin(me.yaw); me.dz = l > 0.05 ? mz / l : Math.cos(me.yaw);
        me.dashT = 0.2; me.dashCd = this.body.dashCd; me.iframe = Math.max(me.iframe, 0.3);
        play('dash'); navigator.vibrate?.(8);
      }
    }
    if (me.dashT > 0) {
      me.dashT -= dt;
      this.slide(me, me.dx * 15 * dt, me.dz * 15 * dt, 0.28, TALL | LOW | DOOR);
      this.bit(me.x, 0.3, me.z, COL.white, 0.12, 0.6);
    } else this.slide(me, mx * this.body.speed * dt, mz * this.body.speed * dt, 0.28, TALL | LOW | DOOR);
    me.step += Math.hypot(mx, mz) * this.body.speed * dt * 3.4;
  }

  private shoot(dt: number) {
    const me = this.me, aim = this.input.aim, s = this.gunStat;
    for (let i = 0; i < 2; i++) {
      const g = this.stats[i];
      this.cool[i] = Math.max(0, this.cool[i]! - dt);
      if (!g) continue;
      if (this.reload[i]! > 0) { if ((this.reload[i]! -= dt) <= 0) { this.fill(i); if (i === this.slot) play('reload'); } } else if (this.ammo[i]! <= 0) this.reload[i] = g.reload;
    }
    // Auto-aim: nearest visible target; with the aim stick held, only within a narrow cone.
    let best: Enemy | null = null, score = Infinity;
    for (const e of this.enemies) {
      if (e.spawn > 0 || e.hp <= 0) continue;
      const dx = e.x - me.x, dz = e.z - me.z, d = Math.hypot(dx, dz);
      let rank = d - (e === this.target ? 0.8 : 0);
      if (aim) { const c = (dx * aim[0] + dz * aim[1]) / (d || 1); if (c < 0.955) continue; rank = d * 0.3 + (1 - c) * 60; }
      if (rank >= score || d > s.range + 1 || !this.view.onScreen(e.x, e.z, 4) || !sight(this.level, me.x, me.z, e.x, e.z)) continue;
      best = e; score = rank;
    }
    this.target = best;
    let yaw = me.yaw, fire = false;
    if (best) { yaw = Math.atan2(best.x - me.x, best.z - me.z); fire = true; } else if (aim) { yaw = Math.atan2(aim[0], aim[1]); fire = true; } else if (me.moving) yaw = Math.atan2(this.input.move[0], this.input.move[1]);
    me.yaw = fire ? yaw : turn(me.yaw, yaw, dt * 14);
    if (!fire || this.cool[this.slot]! > 0 || this.reload[this.slot]! > 0 || this.ammo[this.slot]! <= 0 || me.dashT > 0) return;
    this.cool[this.slot] = 1 / s.rate; this.ammo[this.slot]!--; this.shots[this.slot]!++;
    const g = this.gun, twice = g.grail === 'bogo' && this.shots[this.slot]! % 2 === 0;
    const color = g.element ? ELEMENT_COLOR[g.element] : COL.staple;
    const count = s.pellets * (twice ? 2 : 1), base = g.base as GunBase;
    for (let i = 0; i < count; i++) {
      // Extra projectiles fan out evenly; a shotgun scatters.
      const fan = base === 'popcorn' ? 0 : (i - (count - 1) / 2) * 0.13;
      const a = yaw + fan + (this.rng.next() - 0.5) * 2 * s.spread, v = s.speed * (base === 'popcorn' ? this.rng.range(0.8, 1.1) : 1);
      this.bullets.push({
        x: me.x + Math.sin(yaw) * 0.45, z: me.z + Math.cos(yaw) * 0.45, vx: Math.sin(a) * v, vz: Math.cos(a) * v, life: s.range / s.speed, dmg: s.dmg, r: base === 'gumball' ? 0.16 : 0.07,
        color, foe: false, gun: s, element: g.element, grail: g.grail, pierce: s.pierce, hit: [], blast: s.blast, long: base === 'scanner' ? 1.5 : base === 'gumball' ? 0.3 : base === 'popcorn' ? 0.16 : 0.42,
      });
    }
    me.recoil = Math.min(1.6, me.recoil + s.kick); this.shake = Math.max(this.shake, s.kick * 0.4);
    this.flash.intensity = 9 + s.kick * 7; this.flash.color.copy(color);
    for (let i = 0; i < 2; i++) this.bit(me.x + Math.sin(yaw) * 0.8, 0.65, me.z + Math.cos(yaw) * 0.8, COL.spark, 0.09, 0.15);
    play(base);
  }

  private spawn(kind: EnemyKind, x: number, z: number, elite = false) {
    const d = STATS[kind], f = this.save.floor, hp = d.hp * Math.pow(1.24, f - 1) * (elite ? 3 : 1);
    const e: Enemy = {
      kind, x, z, r: d.r * (elite && kind !== 'claw' ? 1.15 : 1), hp, max: hp, spd: d.spd * this.rng.range(0.92, 1.08), dmg: d.dmg * Math.pow(1.14, f - 1) * (elite ? 1.3 : 1),
      yaw: this.rng.range(0, 6), t: this.rng.range(0.6, 1.8), state: '', flash: 0, kx: 0, kz: 0, dx: 0, dz: 0, burn: 0, burnDps: 0, slow: 0, elite, spawn: kind === 'claw' ? 1.4 : 0.75, age: this.rng.range(0, 9), detour: 0, side: this.rng.chance(0.5) ? 1 : -1, n: 0,
    };
    this.enemies.push(e);
    return e;
  }

  private wave(r: Room) {
    const f = this.save.floor;
    let budget = (r.id < 2 && f === 1 ? 4 : 5.5) + Math.min(f, 12) * 0.9;
    const kinds = KINDS.filter((k) => k !== 'claw' && STATS[k].from <= f);
    const elite = r.id > 1 && this.waves === 1 && this.rng.chance(0.35 + f * 0.05);
    for (let first = true; budget > 0.9 && this.enemies.length < 22; first = false) {
      const fit = kinds.filter((k) => STATS[k].cost <= budget + 0.2);
      const kind = fit.length ? this.rng.pick(fit) : 'dummy';
      budget -= STATS[kind].cost;
      for (let tries = 0; tries < 30; tries++) {
        const x = this.rng.int(r.x0 + 1, r.x1 - 1), z = this.rng.int(r.z0 + 1, r.z1 - 1);
        if (this.blocked(x, z, 0.6, TALL | LOW | DOOR) || Math.hypot(x - this.me.x, z - this.me.z) < 3.2) continue;
        this.spawn(kind, x, z, first && elite);
        break;
      }
    }
    this.waves--;
  }

  /** Room flow: lock in, send waves, pay out, open up, ride down. */
  private flow(dt: number) {
    const me = this.me, inside = (r: Room, m: number) => me.x > r.x0 + m && me.x < r.x1 - m && me.z > r.z0 + m && me.z < r.z1 - m;
    for (const { room: r, crates } of this.rooms) {
      if (!r.seen && inside(r, -0.4)) r.seen = true;
      if (r.state === 'idle' && !this.active && inside(r, 0.4)) {
        this.active = r; r.state = 'active'; setDoors(this.level, r, true); play('shutter'); setHeat(1);
        if (r.kind === 'boss') { this.boss = this.spawn('claw', r.cx, r.cz - 3); this.waves = 0; this.hooks.toast('The Claw wants a prize'); } else { this.waves = r.id > 2 || this.save.floor > 2 ? 3 : 2; this.wave(r); }
        this.gap = 0.6;
      }
      for (const c of crates) if (!c.open && Math.hypot(c.x - me.x, c.z - me.z) < 1.1) {
        c.open = true;
        this.give(c.x, c.z, 1); this.coins(c.x, c.z, 6); this.burst(c.x, 0.5, c.z, COL.spark, 14, 4); this.shake = 0.8;
      }
      if (r.state === 'clear' && (r.kind === 'exit' || r.kind === 'boss')) {
        if (Math.hypot(me.x - r.cx, me.z - r.cz) < 1.25) {
          if (this.ride === 0) play('lift');
          if ((this.ride += dt) > 1.3) { this.sweep(); this.enter(this.save.floor + 1); return; }
        } else this.ride = 0;
      }
    }
    const a = this.active;
    if (a && !this.enemies.length) {
      if ((this.gap -= dt) > 0) return;
      this.gap = 0.6;
      if (this.waves > 0) { this.wave(a); return; }
      a.state = 'clear'; this.active = null; setDoors(this.level, a, false); setHeat(0);
      play('clear');
      this.hooks.toast(a.kind === 'exit' || a.kind === 'boss' ? 'Lift is open' : 'Shop cleared');
      for (const b of this.bullets) if (b.foe) b.life = 0;
      for (const d of this.drops) d.pull = true;
      store(this.save);
    } else if (a) this.gap = 0.5;
  }

  private think(e: Enemy, dt: number) {
    const me = this.me;
    e.age += dt; e.flash = Math.max(0, e.flash - dt);
    if (e.spawn > 0) { e.spawn -= dt; return; }
    if (e.burn > 0) { e.burn -= dt; e.hp -= e.burnDps * dt; if (Math.random() < dt * 9) this.bit(e.x, 0.9, e.z, COL.burn, 0.1, 0.5); if (e.hp <= 0) { this.kill(e, undefined); return; } }
    e.slow = Math.max(0, e.slow - dt);
    const fly = e.kind === 'drone', mask = fly ? DOOR : TALL | LOW | DOOR, r = Math.min(e.r, 0.45);
    const dx = me.x - e.x, dz = me.z - e.z, d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d;
    const pace = (e.slow > 0 ? 0.5 : 1) * (me.dead ? 0 : 1), box = e.kind === 'claw' ? 1 : r;
    let vx = 0, vz = 0;
    e.t -= dt * pace;
    const chase = (k = 1) => { vx += ux * e.spd * k; vz += uz * e.spd * k; };
    const fire = (a: number, speed = 6) => this.bullets.push({ x: e.x + Math.sin(a) * e.r, z: e.z + Math.cos(a) * e.r, vx: Math.sin(a) * speed, vz: Math.cos(a) * speed, life: 2.6, dmg: e.dmg, r: 0.12, color: COL.foe, foe: true, pierce: 0, hit: [], blast: 0, long: 0.24 });
    const at = Math.atan2(dx, dz);
    if (e.kind === 'cart') {
      if (e.state === 'tell') { e.yaw = turn(e.yaw, at, dt * 6); if (e.t <= 0) { e.state = 'rush'; e.t = 0.85; e.dx = Math.sin(e.yaw); e.dz = Math.cos(e.yaw); } } else if (e.state === 'rush') {
        vx = e.dx * 9.5; vz = e.dz * 9.5;
        if (e.t <= 0) { e.state = ''; e.t = this.rng.range(1, 2); }
      } else if (e.state === 'dizzy') { e.yaw += dt * 3; if (e.t <= 0) { e.state = ''; e.t = 1; } } else {
        chase(); e.yaw = turn(e.yaw, at, dt * 5);
        if (e.t <= 0 && d < 7 && sight(this.level, e.x, e.z, me.x, me.z)) { e.state = 'tell'; e.t = 0.6; play('tell'); }
      }
    } else if (e.kind === 'drone') {
      e.yaw = turn(e.yaw, at, dt * 6);
      const want = d > 4.6 ? 1 : d < 3.2 ? -1 : 0;
      chase(want); vx += -uz * e.side * e.spd * 0.5; vz += ux * e.side * e.spd * 0.5;
      if (e.t <= 0) { if (this.view.onScreen(e.x, e.z, 2) && sight(this.level, e.x, e.z, me.x, me.z)) { fire(at); play('shot'); e.t = this.rng.range(1.5, 2.3); if (this.rng.chance(0.4)) e.side *= -1; } else e.t = 0.3; }
    } else if (e.kind === 'vendor') {
      e.yaw = turn(e.yaw, at, dt * 3); if (d > 3) chase();
      if (e.t <= 0) { if (e.state === 'tell') { e.state = ''; for (let i = -2; i <= 2; i++) fire(e.yaw + i * 0.24, 5); play('shot'); e.t = 2.2; } else if (this.view.onScreen(e.x, e.z, 2)) { e.state = 'tell'; e.t = 0.5; } else e.t = 0.3; }
    } else if (e.kind === 'claw') this.bossTurn(e, d, at, dt, chase, fire);
    else { chase(e.kind === 'dummy' ? 0.55 + 0.75 * Math.max(0, Math.sin(e.age * 3)) : 1); e.yaw = turn(e.yaw, at, dt * 8); }

    // Keep a little space between bodies.
    for (const o of this.enemies) {
      if (o === e || o.spawn > 0) continue;
      const ax = e.x - o.x, az = e.z - o.z, q = Math.hypot(ax, az), gap = e.r + o.r + 0.08;
      if (q < gap && q > 0.001 && e.kind !== 'claw') { vx += (ax / q) * 3 * (1 - q / gap) * 2; vz += (az / q) * 3 * (1 - q / gap) * 2; }
    }
    if (e.detour > 0 && e.state !== 'rush') { e.detour -= dt; const s = e.side; [vx, vz] = [vx * 0.3 - uz * s * e.spd, vz * 0.3 + ux * s * e.spd]; }
    e.kx *= Math.exp(-9 * dt); e.kz *= Math.exp(-9 * dt);
    const wall = this.slide(e, (vx * pace + e.kx) * dt, (vz * pace + e.kz) * dt, box, mask);
    if (wall && e.state === 'rush') { e.state = 'dizzy'; e.t = 1.3; this.shake = Math.max(this.shake, 0.7); this.burst(e.x, 0.4, e.z, COL.spark, 8, 3); } else if (wall && e.detour <= 0 && d > 1.2) { e.detour = 0.45; if (this.rng.chance(0.3)) e.side *= -1; }
    if (d < e.r + 0.34 && !me.dead) {
      if (me.iframe <= 0) { this.wound(e.dmg); e.kx -= ux * 6; e.kz -= uz * 6; }
    }
  }

  private bossTurn(e: Enemy, d: number, at: number, dt: number, chase: (k?: number) => void, fire: (a: number, s?: number) => void) {
    const mad = e.hp < e.max * 0.5;
    e.yaw = turn(e.yaw, at, dt * 2.5);
    if (d > 2.5) chase(mad ? 1.3 : 1);
    if (e.t > 0) return;
    if (e.state === '') { e.state = ['ring', 'rain', 'fan', 'call'][e.n++ % 4]!; e.dx = 0; if (e.state === 'call' && this.enemies.length > 5) e.state = 'ring'; play('tell'); e.t = 0.5; return; }
    const i = e.dx++; // beats into the current attack
    let beats = 0;
    if (e.state === 'ring') { beats = mad ? 4 : 3; const n = 14; for (let k = 0; k < n; k++) fire((k + (i % 2) * 0.5) * ((Math.PI * 2) / n), 4.6); play('shot'); e.t = 0.55; }
    if (e.state === 'fan') { beats = mad ? 8 : 6; for (let k = -1; k <= 1; k++) fire(at + k * 0.3, 7); play('shot'); e.t = 0.24; }
    if (e.state === 'rain') {
      beats = mad ? 7 : 5;
      const a = this.rng.range(0, 6.3), off = i % 2 ? this.rng.range(1, 2.6) : 0;
      this.hazards.push({ x: this.me.x + Math.sin(a) * off, z: this.me.z + Math.cos(a) * off, r: 1.35, t: 0, dur: 1, dmg: e.dmg * 1.5 }); e.t = 0.32;
    }
    if (e.state === 'call') { beats = 3; const a = e.yaw + (i - 1) * 1.2, x = e.x + Math.sin(a) * 2, z = e.z + Math.cos(a) * 2; if (!this.blocked(x, z, 0.5, TALL | LOW | DOOR)) this.spawn('dummy', x, z); e.t = 0.25; }
    if (i + 1 >= beats) { e.state = ''; e.t = mad ? 0.8 : 1.4; }
  }

  private moveShots(dt: number) {
    for (const b of this.bullets) {
      b.life -= dt; b.x += b.vx * dt; b.z += b.vz * dt;
      if (b.foe) {
        if (!this.me.dead && Math.hypot(b.x - this.me.x, b.z - this.me.z) < 0.27 + b.r) { if (this.me.iframe <= 0) { b.life = 0; this.wound(b.dmg); } }
      } else for (const e of this.enemies) {
        if (e.hp <= 0 || e.spawn > 0 || b.hit.includes(e) || Math.hypot(b.x - e.x, b.z - e.z) > e.r + b.r + 0.1) continue;
        b.hit.push(e);
        if (b.blast) { b.life = 0; break; }
        this.strike(e, b, b.dmg, b.vx, b.vz);
        if (b.pierce-- <= 0) { b.life = 0; break; }
      }
      if (b.life > 0 && solid(this.level, Math.round(b.x), Math.round(b.z), TALL | DOOR)) { b.life = 0; for (let i = 0; i < 2; i++) this.bit(b.x - b.vx * dt, 0.6, b.z - b.vz * dt, b.color, 0.08, 0.25); }
      if (b.life <= 0 && b.blast) this.boom(b.x, b.z, b.blast, b.dmg, false, b);
    }
    this.bullets = this.bullets.filter((b) => b.life > 0);
  }

  /** One hit on an enemy, with crit, element and grail effects. `b` is the shot that caused it. */
  private strike(e: Enemy, b: Shot, dmg: number, vx: number, vz: number, arc = false) {
    const s = b.gun!, crit = this.rng.chance(s.crit);
    if (crit) dmg *= s.critMult;
    if (b.grail === 'loyalty') { if (this.loyal.e !== e) this.loyal = { e, n: 0 }; dmg *= 1 + Math.min(0.8, this.loyal.n++ * 0.08); }
    dmg = Math.max(1, dmg * this.rng.range(0.92, 1.08));
    e.hp -= dmg; e.flash = 0.07;
    const v = Math.hypot(vx, vz) || 1, push = (e.kind === 'claw' || e.kind === 'vendor' ? 0.4 : 2.6) * Math.min(2, 0.5 + s.kick * 0.5) / (e.elite ? 2 : 1);
    if (e.state !== 'rush') { e.kx += (vx / v) * push; e.kz += (vz / v) * push; }
    this.label(e.x, 1.2, e.z, `${Math.round(dmg)}${crit ? '!' : ''}`, crit ? '#ffc530' : arc ? '#7df3ff' : '#fff6e0');
    this.bit(e.x, 0.7, e.z, b.color, 0.1, 0.35);
    if (!this.me.dead && s.leech) this.me.hp = Math.min(this.body.maxHp, this.me.hp + dmg * s.leech);
    play(crit ? 'crit' : 'hit');
    if (b.element === 'spicy') { e.burn = 2.5; e.burnDps = Math.max(e.burnDps, dmg * 0.3); }
    if (b.element === 'frosty') e.slow = 1.6;
    if (b.element === 'static' && !arc && this.rng.chance(0.35)) {
      const o = this.enemies.find((q) => q !== e && q.hp > 0 && q.spawn <= 0 && Math.hypot(q.x - e.x, q.z - e.z) < 3.6);
      if (o) { for (let i = 0; i <= 8; i++) { const t = i / 8; this.bits.push({ x: e.x + (o.x - e.x) * t, y: 0.7 + (Math.random() - 0.5) * 0.4, z: e.z + (o.z - e.z) * t, vx: 0, vy: 2, vz: 0, life: 0.14, s: 0.12, color: b.color, spin: 0 }); } this.strike(o, b, dmg * 0.5, 0, 0, true); }
    }
    if (e.hp <= 0) this.kill(e, b);
  }

  private kill(e: Enemy, b: Shot | undefined) {
    if (e.state === 'gone') return;
    e.state = 'gone'; e.hp = 0; this.kills++;
    this.burst(e.x, 0.6, e.z, COL.blood, 8, 4); this.burst(e.x, 0.6, e.z, COL.spark, 6, 5); play('kill');
    this.coins(e.x, e.z, STATS[e.kind].coins + (e.elite ? 6 : 0));
    if (e.kind === 'claw') {
      this.boss = null;
      for (const o of this.enemies) if (o !== e) o.hp = 0;
      for (const o of this.bullets) if (o.foe) o.life = 0;
      this.hazards = [];
      for (let i = 0; i < 4; i++) this.give(e.x, e.z, i ? 2 : 3);
      this.heal(e.x, e.z); this.shake = 2; this.stop = this.calm ? 0 : 0.18; play('boom');
      for (let i = 0; i < 40; i++) this.burst(e.x, 1 + Math.random(), e.z, RARITY_COLOR[i % 5]!, 1, 7);
      return;
    }
    if (e.elite) { this.give(e.x, e.z, 1); this.stop = this.calm ? 0 : 0.06; this.shake = Math.max(this.shake, 1); } else if (this.rng.chance(0.15)) this.give(e.x, e.z, 0);
    // The last one standing always pays out, so every shop is worth clearing.
    if (this.active && this.waves === 0 && !this.enemies.some((o) => o !== e && o.hp > 0)) this.give(e.x, e.z, 0);
    if (this.rng.chance(this.me.hp < this.body.maxHp * 0.45 ? 0.2 : 0.06)) this.heal(e.x, e.z);
    if (b?.grail === 'norefunds') this.boom(e.x, e.z, 1.6, b.dmg * 1.2, false, { ...b, grail: undefined });
  }

  private boom(x: number, z: number, r: number, dmg: number, foe: boolean, b?: Shot) {
    play('boom'); this.shake = Math.max(this.shake, 1.1);
    this.burst(x, 0.3, z, COL.spark, 10, 5); this.burst(x, 0.3, z, b?.color ?? COL.foe, 8, 4);
    this.flash.position.set(x, 1, z); this.flash.intensity = 26;
    if (foe) { if (!this.me.dead && this.me.iframe <= 0 && Math.hypot(x - this.me.x, z - this.me.z) < r) this.wound(dmg); return; }
    for (const e of this.enemies) if (e.hp > 0 && e.spawn <= 0 && Math.hypot(e.x - x, e.z - z) < r + e.r) this.strike(e, b!, dmg, e.x - x, e.z - z);
  }

  private wound(dmg: number) {
    const me = this.me;
    me.hp -= dmg * (1 - this.body.armor); me.iframe = 0.45; this.hurt = 1; this.shake = Math.max(this.shake, 1.2);
    play('hurt'); navigator.vibrate?.(30);
    if (me.hp > 0) return;
    me.hp = 0; me.dead = true; setHeat(0);
    this.burst(me.x, 0.6, me.z, COL.spark, 24, 5); play('dead');
    this.save.coins = Math.floor(this.save.coins * 0.75); store(this.save);
    this.hooks.dead();
  }

  // ---- loot ----------------------------------------------------------------

  private toss(d: Pick<Drop, 'kind' | 'n'> & { item?: Item }, x: number, z: number) {
    const a = this.rng.range(0, 6.3), v = this.rng.range(0.8, 2.4);
    this.drops.push({ ...d, x, y: 0.5, z, vx: Math.sin(a) * v, vy: this.rng.range(4, 6.5), vz: Math.cos(a) * v, t: 0, pull: false });
  }
  private give(x: number, z: number, min: number) {
    const item = rollItem(this.rng, this.save.floor, { min });
    this.toss({ kind: 'item', n: 1, item }, x, z); play('loot', item.rarity);
  }
  private heal(x: number, z: number) { this.toss({ kind: 'pretzel', n: 1 }, x, z); }
  private coins(x: number, z: number, n: number) { const c = Math.min(n, 8), v = (n / c) * Math.pow(1.15, this.save.floor - 1); for (let i = 0; i < c; i++) this.toss({ kind: 'coin', n: v }, x, z); }

  private moveDrops(dt: number) {
    const me = this.me;
    for (const d of this.drops) {
      d.t += dt;
      const dx = me.x - d.x, dz = me.z - d.z, q = Math.hypot(dx, dz);
      if (d.pull && d.t > 1 && !me.dead) { const v = 5 + d.t * 6; d.x += (dx / (q || 1)) * Math.min(q, v * dt); d.z += (dz / (q || 1)) * Math.min(q, v * dt); d.y += (0.5 - d.y) * dt * 6; } else {
        d.vy -= 18 * dt; d.y += d.vy * dt;
        if (d.y < 0) { d.y = 0; d.vy *= -0.35; d.vx *= 0.5; d.vz *= 0.5; }
        this.slide(d, d.vx * dt, d.vz * dt, 0.15, TALL | DOOR);
        if (d.t > 0.5 && q < this.body.magnet && (d.kind !== 'pretzel' || me.hp < this.body.maxHp)) d.pull = true;
        if (d.pull && d.t < 1) d.t = 1;
      }
      if (me.dead || d.t < 0.5 || q > 0.55 || (d.kind === 'pretzel' && me.hp >= this.body.maxHp && !d.pull)) continue;
      this.collect(d); d.t = -1;
    }
    this.drops = this.drops.filter((d) => d.t >= 0);
  }
  private collect(d: Drop) {
    if (d.kind === 'coin') { this.save.coins += Math.max(1, Math.round(d.n)); play('coin'); } else if (d.kind === 'pretzel') {
      const n = this.body.maxHp * 0.25; this.me.hp = Math.min(this.body.maxHp, this.me.hp + n); this.label(this.me.x, 1.4, this.me.z, `+${Math.round(n)}`, '#63e08a'); play('heal');
    } else {
      const bag = this.save.bag; let out: Item | null = null;
      bag.push(d.item!);
      if (bag.length > BAG_SIZE) { // full: the least valuable thing in the bag becomes coins
        out = bag.reduce((a, b) => (scrapValue(b) < scrapValue(a) ? b : a));
        bag.splice(bag.indexOf(out), 1); this.save.coins += scrapValue(out);
      }
      this.hooks.loot(d.item!, out); navigator.vibrate?.(12); play('ui');
    }
  }
  /** Nothing is left behind when the lift goes. */
  private sweep() { for (const d of this.drops) if (d.kind !== 'pretzel') this.collect(d); this.drops = []; }

  // ---- drawing -------------------------------------------------------------

  private bit(x: number, y: number, z: number, color: THREE.Color, s: number, life: number) {
    if (this.bits.length < 320) this.bits.push({ x, y, z, vx: (Math.random() - 0.5) * 4, vy: Math.random() * 3.5, vz: (Math.random() - 0.5) * 4, life, s, color, spin: Math.random() * 9 });
  }
  private burst(x: number, y: number, z: number, color: THREE.Color, n: number, v: number) {
    for (let i = 0; i < n && this.bits.length < 320; i++) {
      const a = Math.random() * 6.3, k = Math.random() * v;
      this.bits.push({ x, y, z, vx: Math.sin(a) * k, vy: 1 + Math.random() * v, vz: Math.cos(a) * k, life: 0.3 + Math.random() * 0.5, s: 0.07 + Math.random() * 0.12, color, spin: Math.random() * 9 });
    }
  }
  private label(x: number, y: number, z: number, s: string, color: string) {
    if (this.labels.length > 40) this.labels.shift();
    this.labels.push({ x: x + (Math.random() - 0.5) * 0.5, y, z, t: 0, s, color });
  }

  draw(dt: number) {
    const me = this.me, p = this.pools, T = this.time;
    for (const k in p) p[k as EnemyKind].begin();

    const h = this.hero;
    h.visible = !me.dead && (me.iframe <= 0 || me.dashT > 0 || Math.floor(T * 18) % 2 === 0 || !this.running);
    h.position.set(me.x, me.moving ? Math.abs(Math.sin(me.step)) * 0.06 : 0, me.z);
    h.rotation.set(me.dashT > 0 ? 0.35 : 0, me.yaw, 0);
    this.torso.rotation.set(me.recoil * -0.08, 0, me.moving ? Math.sin(me.step) * 0.05 : 0);
    this.torso.position.set(0, me.moving ? 0 : Math.sin(T * 3) * 0.012, me.recoil * -0.05);
    const sw = me.moving ? Math.sin(me.step) * 0.8 : 0;
    this.legs[0]!.rotation.x = sw; this.legs[1]!.rotation.x = -sw;
    p.glow.add(me.x, 0.03, me.z, 0, 2.6, 1, 2.6, COL.me);
    if (this.reload[this.slot]! <= 0 && this.flash.intensity > 0.2 && this.cool[this.slot]! > 0) this.flash.position.set(me.x + Math.sin(me.yaw), 0.9, me.z + Math.cos(me.yaw));
    this.flash.intensity *= Math.exp(-16 * dt);

    for (const g of this.world?.glows ?? []) if (this.view.onScreen(g.x, g.z, -50)) p.glow.add(g.x, 0.02, g.z, 0, g.r, 1, g.r, g.color);
    for (const { room: r, crates } of this.rooms) {
      if (this.world!.shut(r)) for (const d of r.doors) p.shutter.add(d.x, 0, d.z, d.alongX ? 0 : Math.PI / 2);
      for (const c of crates) if (!c.open) { p.crate.add(c.x, 0, c.z, 0, 1 + Math.sin(T * 4) * 0.02); p.glow.add(c.x, 0.03, c.z, 0, 1.4, 1, 1.4, POOL[4]); }
      if (r.state === 'clear' && (r.kind === 'exit' || r.kind === 'boss')) { const s = 1.25 + Math.sin(T * 4) * 0.06; p.ring.add(r.cx, 0.03, r.cz, 0, s, 1, s, COL.lift); p.ring.add(r.cx, 0.04, r.cz, 0, Math.max(0.05, (this.ride / 1.3) * 1.25), 1, Math.max(0.05, (this.ride / 1.3) * 1.25), COL.lift); p.beam.add(r.cx, 0, r.cz, 0, 1.4, 1.2, 1.4, COL.lift); }
    }
    for (const e of this.enemies) this.drawEnemy(e, T);
    if (this.target) { const s = this.target.r + 0.3; p.ring.add(this.target.x, 0.03, this.target.z, 0, s, 1, s, COL.target); }
    for (const q of this.hazards) {
      const k = q.t / q.dur;
      p.ring.add(q.x, 0.03, q.z, 0, q.r, 1, q.r, COL.tell); p.ring.add(q.x, 0.04, q.z, 0, q.r * k, 1, q.r * k, COL.tell);
      p.bit.add(q.x, 9 * (1 - k * k) + 0.4, q.z, T * 5, 0.7, 0.7, 0.7, RARITY_COLOR[3]);
    }
    for (const b of this.bullets) {
      const a = Math.atan2(b.vx, b.vz), t = b.foe ? 0.24 : Math.max(0.1, b.r * 1.9);
      p.shot.add(b.x, 0.62, b.z, a, t, t, b.long, b.color);
      if (b.foe || b.blast) p.glow.add(b.x, 0.05, b.z, 0, 0.55, 1, 0.55, b.foe ? COL.tell : b.color);
    }
    for (const b of this.bits) { const s = b.s * Math.min(1, b.life * 4); p.bit.add(b.x, b.y, b.z, b.spin + b.life * 6, s, s, s, b.color); }
    for (const d of this.drops) {
      if (d.kind === 'coin') p.coin.add(d.x, d.y + 0.05, d.z, T * 5 + d.vx * 9);
      else if (d.kind === 'pretzel') { p.pretzel.add(d.x, d.y + 0.15 + Math.sin(T * 4) * 0.06, d.z, T * 2); p.glow.add(d.x, 0.03, d.z, 0, 0.8, 1, 0.8, COL.coin); } else {
        const q = d.item!.rarity; p.parcel.add(d.x, d.y, d.z, T * 1.5 + d.vz, 1, 1, 1, RARITY_COLOR[q]);
        if (d.y < 0.6) { p.beam.add(d.x, 0, d.z, 0, 1, 0.45 + q * 0.25, 1, BEAM[q]); p.glow.add(d.x, 0.03, d.z, 0, 0.9 + q * 0.2, 1, 0.9 + q * 0.2, POOL[q]); }
      }
    }
    for (const k in p) p[k as EnemyKind].end();

    // The shadow box follows in whole-unit steps, which keeps shadow edges from shimmering.
    const sx = Math.round(this.cam.x), sz = Math.round(this.cam.z);
    this.sun.target.position.set(sx, 0, sz); this.sun.position.set(sx + 18, 26, sz + 7);
    this.view.render(this.hurt);
    this.drawOverlay();
  }

  private drawEnemy(e: Enemy, T: number) {
    const grow = e.spawn > 0 ? Math.max(0.01, 1 - e.spawn / (e.kind === 'claw' ? 1.4 : 0.75)) : 1;
    let y = 0, rx = 0, rz = 0, yaw = e.yaw, sy = 1;
    const a = e.age;
    if (e.kind === 'buffer') { rz = Math.sin(a * 22) * 0.05; yaw += Math.sin(a * 5) * 0.25; }
    if (e.kind === 'dummy') { const s = Math.sin(a * 9); y = Math.abs(s) * 0.16; rz = s * 0.16; }
    if (e.kind === 'drone') { y = 0.75 + Math.sin(a * 4) * 0.09; rx = 0.18; rz = Math.sin(a * 2.5) * 0.12; }
    if (e.kind === 'vendor') { const s = Math.abs(Math.sin(a * 5)); y = s * 0.1; sy = e.state === 'tell' ? 0.86 + Math.sin(T * 50) * 0.03 : 0.96 + s * 0.06; rz = Math.sin(a * 5) * 0.06; }
    if (e.kind === 'cart') { if (e.state === 'tell') { rx = -0.25; yaw += Math.sin(T * 60) * 0.08; } else if (e.state === 'rush') rx = 0.1; else y = Math.abs(Math.sin(a * 14)) * 0.03; }
    if (e.kind === 'claw') { rz = Math.sin(a * 2.2) * 0.035; sy = e.state ? 0.95 + Math.sin(T * 30) * 0.03 : 1 + Math.sin(a * 3) * 0.02; }
    const s = grow * (e.elite ? 1.3 : 1), tell = (e.state === 'tell') && Math.floor(T * 16) % 2;
    const c = e.flash > 0 ? COL.hot : tell ? COL.burn : e.slow > 0 ? COL.ice : e.burn > 0 ? COL.burn : e.elite ? COL.gold : COL.white;
    this.pools[e.kind].add(e.x, y * grow, e.z, yaw, s, s * sy, s, c, rx, rz);
    if (e.spawn > 0) this.pools.ring.add(e.x, 0.03, e.z, 0, e.r + 0.35, 1, e.r + 0.35, COL.tell);
  }

  /** Damage numbers, health pips and edge arrows, at the same pixel size as the scene. */
  private drawOverlay() {
    const g = this.overlay, v = this.view;
    g.clearRect(0, 0, v.W, v.H);
    if (!this.running) return;
    for (const e of this.enemies) {
      if (e.spawn > 0) continue;
      const [x, y] = v.project(e.x, e.kind === 'vendor' ? 2 : e.kind === 'drone' ? 1.7 : 1.6, e.z);
      if (!v.onScreen(e.x, e.z, 3)) { this.arrow(e.x, e.z, '#ff5a48'); continue; }
      if (e === this.boss || (e.hp >= e.max && !e.elite)) continue;
      const w = e.elite ? 20 : 13, bx = Math.round(x - w / 2), by = Math.round(y) - 3;
      g.fillStyle = '#1a1620'; g.fillRect(bx - 1, by - 1, w + 2, 4);
      g.fillStyle = e.elite ? '#ffc530' : '#ff5a48'; g.fillRect(bx, by, Math.ceil(w * Math.max(0, e.hp / e.max)), 2);
    }
    for (const l of this.labels) { const [x, y] = v.project(l.x, l.y, l.z); if (l.t < 0.6 || Math.floor(l.t * 30) % 2) drawText(g, l.s, x - textWidth(l.s) / 2, y, l.color, '#1a1620'); }
    if (this.reload[this.slot]! > 0 && !this.me.dead) {
      const [x, y] = v.project(this.me.x, 1.75, this.me.z), k = 1 - this.reload[this.slot]! / this.gunStat.reload, w = 16;
      g.fillStyle = '#1a1620'; g.fillRect(Math.round(x) - w / 2 - 1, Math.round(y) - 1, w + 2, 4); g.fillStyle = '#fff6e0'; g.fillRect(Math.round(x) - w / 2, Math.round(y), Math.round(w * k), 2);
    }
    if (!this.active) { const r = this.goal(); if (r && Math.hypot(r.x - this.me.x, r.z - this.me.z) > 3) this.arrow(r.x, r.z, '#63e08a', true); }
  }

  /** Where to head next: the nearest unopened door along the route, or the lift. */
  private goal(): { x: number; z: number } | null {
    const rs = this.level.rooms, near = rs.reduce((a, b) => (Math.hypot(a.cx - this.me.x, a.cz - this.me.z) <= Math.hypot(b.cx - this.me.x, b.cz - this.me.z) ? a : b));
    const prev = new Map<number, number>([[near.id, -1]]), todo = [near.id];
    while (todo.length) {
      const id = todo.shift()!, r = rs[id]!;
      if (r.state === 'idle' || ((r.kind === 'exit' || r.kind === 'boss') && r.state === 'clear')) {
        let at = id;
        while (prev.get(at) !== near.id && prev.get(at) !== -1) at = prev.get(at)!;
        return { x: rs[at]!.cx, z: rs[at]!.cz };
      }
      for (const n of r.links) if (!prev.has(n)) { prev.set(n, id); todo.push(n); }
    }
    return null;
  }
  private arrow(x: number, z: number, color: string, near = false) {
    const v = this.view, g = this.overlay, [mx, my] = v.project(this.me.x, 0.5, this.me.z), [tx, ty] = v.project(x, 0.5, z);
    const a = Math.atan2(ty - my, tx - mx), dx = Math.cos(a), dy = Math.sin(a);
    let k = near ? 30 : Infinity;
    if (!near) k = Math.min(dx > 0 ? (v.W - 9 - mx) / dx : dx < 0 ? (9 - mx) / dx : Infinity, dy > 0 ? (v.H - 70 - my) / dy : dy < 0 ? (34 - my) / dy : Infinity);
    const px = mx + dx * k, py = my + dy * k + (near ? Math.sin(this.time * 6) : 0);
    for (const [o, c] of [[1, '#1a1620'], [0, color]] as const) {
      g.fillStyle = c;
      for (let i = -3 - o; i <= 3 + o; i++) for (let j = -3 - o; j <= 3 + o; j++) {
        const f = i * dx + j * dy, s = Math.abs(-i * dy + j * dx);
        if (f > -2.5 - o && f < 3.5 + o && s < (3.2 - f) * 0.55 + o) g.fillRect(Math.round(px) + i, Math.round(py) + j, 1, 1);
      }
    }
  }
  /** Lower-cost shadows for phones that cannot hold the frame rate. */
  lowShadows() { const s = this.sun.shadow; s.mapSize.set(512, 512); s.map?.dispose(); s.map = null; }
}
