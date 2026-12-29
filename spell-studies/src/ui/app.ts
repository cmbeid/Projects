import { AREAS, BUILDINGS, RESOURCES, SCHOOL_DEFS, TENURE } from '../data/core';
import { ITEMS } from '../data/items';
import { SECRETS } from '../data/secrets';
import { SPELLS } from '../data/spells';
import { ENDINGS, JOURNAL } from '../data/story';
import { SCHOOLS, SLOTS, type Battle, type Cost, type ItemDef, type Ritual, type School, type Slot, type Trait, type Working } from '../data/types';
import { AR, AUTO_AFTER, B, EN, Game, IT, R, ROOMS, SC, SP, type Note } from '../game/engine';
import { decode, encode, save, wipe } from '../game/save';
import { newState } from '../game/state';
import { music, sfx, volumes } from '../audio/audio';
import { el, flag, html, pic, text, wide } from './dom';
import { effect, num, time } from './format';
import { Scene } from './scene';

type Tab = 'build' | 'study' | 'spells' | 'items' | 'explore';
const TABS: [Tab, string][] = [['build', 'Academy'], ['study', 'Study'], ['spells', 'Spells'], ['items', 'Items'], ['explore', 'Explore']];
const TRAITS: Record<Trait, string> = {
  armoured: 'Armoured: small blows barely land', warded: 'Warded: the first blow is wasted, and one more every 9 seconds', thorned: 'Thorned: each blow you land hurts you', mending: 'Mending: heals steadily',
  enraging: 'Enraging: hits harder the longer it lasts', mimic: 'Mimic: unharmed by the same spell twice running', undying: 'Undying: gets up once', silencing: 'Silencing: the first spell in your order goes unsaid', swift: 'Swift: attacks quickly, and dodges now and then', draining: 'Draining: heals when it hurts you',
};
const SLOT_NAMES: Record<Slot, string> = { wand: 'Wand', robe: 'Robe', hat: 'Hat', ring: 'Ring', charm: 'Charm' };
const TIPS: [string, (g: Game) => boolean, string][] = [
  ['draw', (g) => !g.s.b['well'], 'Draw mana and search for coin, then build a Mana Well.'],
  ['hall', (g) => !g.s.b['hall'], 'Build a Lecture Hall. Fees come in even when you are away.'],
  ['study', (g) => !SCHOOLS.some((x) => (g.s.best[x] ?? 0) > 0), 'Open Study and pick a school. Studying turns mana into levels.'],
  ['spell', (g) => Object.keys(g.s.k.casts).length === 0, 'You know a spell. Open Spells and cast it.'],
  ['auto', (g) => Object.keys(g.s.auto).length === 0 && g.s.life === 1, `Cast a spell ${AUTO_AFTER} times by hand and it can cast itself.`],
  ['hint', (g) => Object.keys(g.s.notes).length === 0, 'Tap the picture of anything to read about it. Descriptions hide clues.'],
  ['quad', (g) => g.areaOpen('quad') && !g.s.cleared['quad'], 'Set your battle spells under Spells, then explore the Overgrown Quad.'],
  ['retire', (g) => g.canRetire() && g.s.life === 1, 'When progress slows, tap the hourglass to retire. You keep secrets, and come back faster.'],
];

export class App {
  g: Game;
  tab: Tab = 'build';
  scene: Scene;
  private live: (() => void)[] = [];
  private sig = '';
  private page = el('main', 'page');
  private bars = el('header', 'bars');
  private tabs = el('nav', 'tabs');
  private stage = el('section', 'stage');
  private toasts = el('div', 'toasts');
  private layers: { root: HTMLElement; live: (() => void)[]; close?: () => void }[] = [];
  private top: (() => void)[] = [];
  private buyN: 1 | 10 | 0 = 1;
  private spellTab: 'ritual' | 'working' | 'battle' = 'ritual';
  private slot: Slot = 'wand';
  private folded: Record<string, boolean> = {};

  constructor(root: HTMLElement, g: Game) {
    this.g = g;
    this.scene = new Scene(() => this.g);
    root.append(this.bars, this.stage, this.page, this.tabs, this.toasts);
    this.buildTop();
    this.look();
    this.refresh(true);
  }

  // ---- frame -----------------------------------------------------------------
  private look() {
    const r = document.documentElement, s = this.g.s.set;
    r.style.setProperty('--fs', String(s.text)); r.classList.toggle('contrast', s.contrast); r.classList.toggle('calm', s.calm);
    volumes(s.music, s.sfx);
  }
  private buildTop() {
    this.bars.replaceChildren(); this.stage.replaceChildren(); this.tabs.replaceChildren(); this.top = [];
    const main = el('div', 'mains');
    for (const id of ['coin', 'mana']) {
      const b = el('button', `gauge ${id}`, `${pic('r.' + id, 28)}<span class="gv"></span><span class="gr"></span><b class="fill"></b>`, () => this.openRes(id));
      b.setAttribute('aria-label', R[id]!.name);
      const v = b.querySelector<HTMLElement>('.gv')!, r = b.querySelector<HTMLElement>('.gr')!, f = b.querySelector<HTMLElement>('.fill')!;
      this.top.push(() => { text(v, `${num(this.g.has(id))} / ${num(this.g.cap(id))}`); text(r, `${this.net(id) >= 0 ? '+' : ''}${num(this.net(id))}/s`); wide(f, this.g.has(id) / this.g.cap(id)); flag(b, 'full', this.g.has(id) >= this.g.cap(id) * 0.995); });
      main.append(b);
    }
    const strip = el('div', 'strip');
    for (const d of RESOURCES) {
      if (d.kind === 'basic') continue;
      const b = el('button', 'chip', `${pic('r.' + d.id, 22)}<span></span><b class="fill"></b>`, () => this.openRes(d.id));
      b.setAttribute('aria-label', d.name);
      const v = b.querySelector('span')!, f = b.querySelector<HTMLElement>('.fill')!;
      this.top.push(() => { const on = this.g.s.res[d.id] !== undefined; flag(b, 'gone', !on); if (on) { text(v, num(this.g.has(d.id))); wide(f, this.g.has(d.id) / this.g.cap(d.id)); flag(b, 'full', this.g.has(d.id) >= this.g.cap(d.id) * 0.995); } });
      strip.append(b);
    }
    this.bars.append(main, strip);
    const over = el('div', 'over'), tip = el('div', 'tip'), fight = el('div', 'fight');
    const book = el('button', 'round', pic('u.note', 28), () => this.openRegister()), gear = el('button', 'round', pic('u.settings', 28), () => this.openSettings()), hour = el('button', 'round', pic('u.retire', 28), () => this.openRetire());
    book.setAttribute('aria-label', 'Register and journal'); gear.setAttribute('aria-label', 'Settings'); hour.setAttribute('aria-label', 'Retirement');
    over.append(book, hour, gear);
    fight.innerHTML = '<div class="hp you"><b></b><span></span></div><div class="hp them"><b></b><span></span></div><div class="fname"></div><div class="castbar"><b></b></div>';
    const [yb, yt, fb, ft, fnm, cb] = ['.you b', '.you span', '.them b', '.them span', '.fname', '.castbar b'].map((q) => fight.querySelector<HTMLElement>(q)!) as [HTMLElement, HTMLElement, HTMLElement, HTMLElement, HTMLElement, HTMLElement];
    this.top.push(() => {
      const g = this.g, x = g.s.explore;
      flag(hour, 'gone', !g.canRetire() && g.s.life === 1);
      flag(fight, 'gone', !x); flag(this.stage, 'fighting', !!x);
      if (x) {
        const max = g.stats().hp; wide(yb, x.hp / max); text(yt, `${num(Math.max(0, x.hp))}${x.shield > 1 ? ` +${num(x.shield)}` : ''}`);
        wide(fb, x.ehp / x.emax); text(ft, num(Math.max(0, x.ehp)));
        text(fnm, `${x.room >= ROOMS ? 'Guardian' : `Room ${x.room + 1} of ${ROOMS}`}: ${EN[x.enemy]!.name}`);
        const d = SP[g.s.order[x.idx] ?? ''] as Battle | undefined; wide(cb, d ? x.prog / d.cast : 0);
      }
      const t = TIPS.find(([, f]) => f(g));
      flag(tip, 'gone', !t || !!x); if (t) text(tip, t[2]);
      this.scene.canvas.setAttribute('aria-label', x ? `Fighting in ${AR[x.area]!.name}` : 'The academy at night');
    });
    this.stage.append(this.scene.canvas, over, fight, tip);
    for (const [id, name] of TABS) {
      const b = el('button', 'tab', `${pic('u.' + id, 30)}<span>${name}</span><em></em>`, () => this.go(id));
      const dot = b.querySelector('em')!;
      this.top.push(() => { flag(b, 'on', this.tab === id); flag(b, 'gone', !this.tabOpen(id)); flag(dot, 'show', this.wants(id)); });
      this.tabs.append(b);
    }
  }
  private net(id: string) {
    const g = this.g;
    if (g.s.b === undefined) return 0;
    let n = this.inc[id] ?? 0;
    if (id === 'mana') { if (g.s.study && g.has('mana') > g.cap('mana') * g.s.reserve) n -= g.studyCost(g.s.study); for (const k of Object.keys(g.s.auto)) { const d = SP[k]!; if (d.kind === 'ritual' && (g.s.ritual[k] ?? 0) > 0) n -= d.mana / g.ritualTime(d); } }
    return n;
  }
  private inc: Record<string, number> = {};
  private tabOpen(t: Tab) {
    const g = this.g, any = SCHOOLS.some((x) => (g.s.best[x] ?? 0) > 0);
    return t === 'build' || (t === 'study' && (any || (g.s.b['well'] ?? 0) > 0)) || (t === 'spells' && any) || (t === 'items' && (g.s.life > 1 || ITEMS.some((i) => g.itemShown(i)))) || (t === 'explore' && (g.s.life > 1 || g.areaOpen('quad')));
  }
  private wants(t: Tab) {
    const g = this.g;
    if (t === 'study') return !g.s.study || g.freeStudents() > 0;
    if (t === 'items') return ITEMS.some((i) => g.s.items[i.id] === undefined && (g.s.lvl[i.school] ?? 0) >= i.need && g.can(i.cost));
    if (t === 'spells') return g.s.order.length < g.slots() && SPELLS.some((d) => d.kind === 'battle' && g.knows(d.id) && !g.s.order.includes(d.id));
    return false;
  }
  go(t: Tab) { if (this.tab !== t) { this.tab = t; void sfx('ui'); this.refresh(true); this.page.scrollTop = 0; } }

  /** Called several times a second. Rebuilds a page only when what is on it changes. */
  refresh(force = false) {
    const g = this.g;
    this.inc = g.income();
    if (!this.tabOpen(this.tab)) { this.tab = 'build'; force = true; }
    const sig = this.signature();
    if (force || sig !== this.sig) {
      this.sig = sig;
      const y = this.page.scrollTop;
      this.live = []; this.page.replaceChildren(...this[`${this.tab}Page`]());
      this.page.scrollTop = y;
    }
    for (const f of this.top) f();
    for (const f of this.live) f();
    for (const f of this.layers.at(-1)?.live ?? []) f();
    const x = g.s.explore;
    if (x) music(x.area === 'door' ? 'door' : AR[x.area]!.boss === x.enemy ? 'boss' : AR[x.area]!.tier < 3 ? 'grounds' : AR[x.area]!.tier < 6 ? 'heights' : 'depths');
    else if (!this.hold) music('academy', this.scene.stage() / 4);
  }
  private hold = false;
  private signature() {
    const g = this.g, s = g.s;
    switch (this.tab) {
      case 'build': return `b${this.buyN}${JSON.stringify(this.folded)}` + BUILDINGS.map((b) => (g.shown(b.id) ? (s.b[b.id] ?? 0) >= 25 ? 3 : (s.b[b.id] ?? 0) >= 10 ? 2 : 1 : 0)).join('') + Object.keys(s.off) + (g.f('steward') ? JSON.stringify(s.steward) : '');
      case 'study': return 's' + SCHOOLS.map((x) => (g.schoolOpen(x) ? 1 : 0)).join('') + s.study + s.reserve + (g.beds() > 0) + s.main;
      case 'spells': return 'p' + this.spellTab + SPELLS.map((d) => (g.knows(d.id) ? (g.canAuto(d.id) ? 2 : 1) : 0)).join('') + Object.keys(s.auto) + s.order + g.slots();
      case 'items': return 'i' + this.slot + JSON.stringify(s.items) + JSON.stringify(s.eq) + s.loadouts.map((x) => (x ? 1 : 0)) + ITEMS.map((i) => (g.itemShown(i) ? 1 : 0)).join('');
      case 'explore': return 'e' + AREAS.map((a) => (g.areaOpen(a.id) ? 1 : 0) + (s.cleared[a.id] ?? 0)).join() + s.again + s.explore?.area + s.explore?.enemy + (s.k.kills[s.explore?.enemy ?? ''] ? 1 : 0) + g.canRetire();
    }
  }

  // ---- small parts --------------------------------------------------------------
  private costs(cost: () => Cost, live = this.live) {
    const box = el('div', 'costs');
    const draw = () => {
      const c = cost(), g = this.g;
      html(box, Object.entries(c).map(([id, n]) => `<span class="${g.has(id) >= n ? '' : n > g.cap(id) ? 'never' : 'short'}">${pic('r.' + id, 18)}${num(n)}</span>`).join('') + (g.tooBig(c) ? '<span class="never">needs more storage</span>' : ''));
    };
    draw(); live.push(draw);
    return box;
  }
  private btn(label: string, cls: string, on: () => void, ok?: () => boolean, live = this.live) {
    const b = el('button', `btn ${cls}`, label, on);
    if (ok) live.push(() => { const y = ok(); if (b.disabled === y) b.disabled = !y; });
    return b;
  }
  private margin(at: string) {
    return SECRETS.filter((x) => x.at === at && this.g.s.notes[x.id]).map((x) => {
      const done = this.g.s.secrets[x.id];
      return `<div class="margin ${done ? 'done' : ''}">${done ? `<b>${x.title}</b> ${x.id === 'eighth' ? '' : x.student + '. '}${effect(x.eff)}` : x.hint}</div>`;
    }).join('');
  }
  private noteDot(at: string) { return SECRETS.some((x) => x.at === at && !this.g.s.secrets[x.id]) && !this.g.s.seen[at] ? '<em class="new" aria-label="Not read yet"></em>' : ''; }

  // ---- Academy ---------------------------------------------------------------------
  buildPage(): HTMLElement[] {
    const g = this.g, out: HTMLElement[] = [];
    const taps = el('div', 'taps');
    for (const [id, label, fx] of [['mana', 'Draw mana', 'tap_mana'], ['coin', 'Search for coin', 'tap_coin']] as const) {
      const b = el('button', `btn tap ${id}`, `${pic('r.' + id, 32)}<span>${label}</span><small></small>`);
      b.addEventListener('pointerdown', (e) => {
        const n = this.g.tap(id); void sfx(fx, 0.6, 0.03);
        const p = el('span', 'pop', '+' + num(n)), r = b.getBoundingClientRect();
        p.style.left = `${e.clientX - r.left}px`; p.style.top = `${e.clientY - r.top}px`; b.append(p); setTimeout(() => p.remove(), 700);
      });
      b.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { this.g.tap(id); void sfx(fx, 0.6); } });
      const s = b.querySelector('small')!; this.live.push(() => text(s, '+' + num(this.g.tapGain(id))));
      taps.append(b);
    }
    out.push(taps);
    const multi = el('div', 'seg', '<span>Build</span>');
    for (const n of [1, 10, 0] as const) multi.append(this.btn(n ? `×${n}` : 'Max', this.buyN === n ? 'on' : '', () => { this.buyN = n; void sfx('ui'); this.refresh(true); }));
    out.push(multi);
    const groups: [string, (id: string) => boolean][] = [['Works', (id) => Object.keys(B[id]!.make).length > 0], ['Storage', (id) => Object.keys(B[id]!.eff).some((k) => k.startsWith('cap.'))], ['Halls', (id) => !Object.keys(B[id]!.make).length && !Object.keys(B[id]!.eff).some((k) => k.startsWith('cap.'))]];
    for (const [name, is] of groups) {
      const list = BUILDINGS.filter((d) => is(d.id) && g.shown(d.id));
      if (!list.length) continue;
      const h = el('button', `head ${this.folded[name] ? 'shut' : ''}`, `${name}<small>${list.length}</small>`, () => { this.folded[name] = !this.folded[name]; this.refresh(true); });
      out.push(h);
      if (!this.folded[name]) for (const d of list) out.push(this.buildingRow(d.id));
    }
    const next = BUILDINGS.filter((d) => !g.shown(d.id) && Object.keys(d.need).length && !(d.need.hollow && !g.hollow)).sort((a, b) => Math.max(...Object.values(a.need)) - Math.max(...Object.values(b.need)))[0];
    if (next) out.push(el('p', 'dim', `Next: ${next.name}, at ${Object.entries(next.need).map(([k, v]) => `${SC[k]!.name} level ${v}`).join(' and ')}.`));
    return out;
  }
  private buildingRow(id: string) {
    const d = B[id]!, n0 = this.g.s.b[id] ?? 0, row = el('div', `row ${this.g.s.off[id] ? 'off' : ''}`);
    const art = el('button', 'art', pic(`${id}.${n0 >= 25 ? 2 : n0 >= 10 ? 1 : 0}`, 56, 'buildings') + this.noteDot('building:' + id), () => this.openBuilding(id));
    art.setAttribute('aria-label', `About ${d.name}`);
    const mid = el('div', 'mid', `<div class="nm">${d.name} <b></b></div><div class="fx"></div>`);
    const cnt = mid.querySelector('b')!, fx = mid.querySelector<HTMLElement>('.fx')!;
    const k = () => this.buyN || Math.max(1, this.g.maxBuy(id));
    this.live.push(() => { text(cnt, String(this.g.s.b[id] ?? 0)); html(fx, this.buildingFx(id)); });
    mid.append(this.costs(() => this.g.cost(id, k())));
    const buy = this.btn('Build', 'go', () => { if (this.g.build(id, k())) { void sfx('build', 0.8); this.refresh(); } }, () => this.g.can(this.g.cost(id, k())));
    if (this.buyN === 0) this.live.push(() => text(buy, `×${this.g.maxBuy(id) || 1}`));
    row.append(art, mid, buy);
    return row;
  }
  private buildingFx(id: string) {
    const d = B[id]!, n = this.g.s.b[id] ?? 0, make = Object.entries(d.make).map(([r, v]) => `${pic('r.' + r, 16)}+${num(v * this.g.prodMult(r))}/s each`).join(' ');
    if (this.g.s.off[id]) return 'Shut down';
    return make || `${effect(d.eff)} each${n && !Object.keys(d.eff).some((k) => k.startsWith('cap.')) && n > 1 ? `, ${effect(d.eff, n)} in all` : ''}`;
  }
  private openBuilding(id: string) {
    const d = B[id]!, fresh = this.g.look('building:' + id);
    if (fresh) void sfx('page'); else void sfx('ui');
    this.modal(d.name, (box, live) => {
      const n = this.g.s.b[id] ?? 0;
      box.append(el('div', 'hero', pic(`${id}.${n >= 25 ? 2 : n >= 10 ? 1 : 0}`, 144, 'buildings')), el('p', 'lore', d.desc));
      box.insertAdjacentHTML('beforeend', this.margin('building:' + id));
      const st = el('p', 'fx'); live.push(() => html(st, `You have ${this.g.s.b[id] ?? 0}. ${this.buildingFx(id)}`)); box.append(st);
      const b = this.btn('', '', () => { this.g.toggleOff(id); void sfx('ui'); }, () => (this.g.s.b[id] ?? 0) > 0, live);
      live.push(() => text(b, this.g.s.off[id] ? 'Open it again' : 'Shut it down for now')); box.append(b);
      if (this.g.f('steward')) { const a = this.btn('', '', () => { if (this.g.s.steward[id]) delete this.g.s.steward[id]; else this.g.s.steward[id] = true; void sfx('ui'); }, undefined, live); live.push(() => text(a, this.g.s.steward[id] ? 'Steward is building these: stop' : 'Let the steward build these')); box.append(a); }
    });
  }
  private openRes(id: string) {
    const d = R[id]!; void sfx(this.g.look('res:' + id) ? 'page' : 'ui');
    this.modal(d.name, (box, live) => {
      box.append(el('div', 'hero', pic('r.' + id, 128)), el('p', 'lore', d.desc)); box.insertAdjacentHTML('beforeend', this.margin('res:' + id));
      const p = el('p', 'fx'); live.push(() => text(p, `${num(this.g.has(id))} of ${num(this.g.cap(id))}, ${this.net(id) >= 0 ? 'gaining' : 'losing'} ${num(Math.abs(this.net(id)))} a second.`)); box.append(p);
      const parts = (label: string, f: number) => this.btn(label, '', () => { this.g.part(id, f); void sfx('tap_coin'); }, () => this.g.has(id) > 0, live);
      const r = el('div', 'btns');
      if (d.kind === 'mat') { const v = el('p', 'dim'); live.push(() => text(v, `Sells for ${num(d.price * this.g.m('prod.coin') ** 0.5)} coin each.`)); r.append(parts('Sell a tenth', 0.1), parts('Sell half', 0.5), parts('Sell all', 1)); box.append(v); }
      else if (id === 'coin') r.append(this.confirmBtn('Give it all to the town', () => this.g.part(id, 1)));
      else r.append(this.confirmBtn('Pour it all away', () => this.g.part(id, 1)));
      box.append(r);
    });
  }
  private confirmBtn(label: string, on: () => void, sure = 'Tap again if you are sure') {
    let armed = 0; const b = el('button', 'btn', label);
    b.addEventListener('click', () => { if (armed) { clearTimeout(armed); armed = 0; b.textContent = label; b.classList.remove('warn'); on(); } else { b.textContent = sure; b.classList.add('warn'); armed = window.setTimeout(() => { armed = 0; b.textContent = label; b.classList.remove('warn'); }, 3000); } });
    return b;
  }

  // ---- Study ---------------------------------------------------------------------------
  studyPage(): HTMLElement[] {
    const g = this.g, out: HTMLElement[] = [];
    const seg = el('div', 'seg', '<span>Keep mana</span>');
    for (const v of [0, 0.1, 0.25, 0.5]) seg.append(this.btn(`${v * 100}%`, g.s.reserve === v ? 'on' : '', () => { g.s.reserve = v; void sfx('ui'); this.refresh(true); }));
    out.push(seg);
    if (g.beds() > 0) { const p = el('p', 'dim'); this.live.push(() => text(p, `${this.g.freeStudents()} of ${this.g.beds()} students free. Each one studies without mana, and adds 10% essence.`)); out.push(p); }
    for (const d of SCHOOL_DEFS) {
      if (!g.schoolOpen(d.id)) continue;
      const id = d.id, on = g.s.study === id, row = el('div', `row school ${on ? 'on' : ''}`); row.style.setProperty('--sc', d.color);
      const art = el('button', 'art', pic('c.' + id, 48) + this.noteDot('school:' + id), () => this.openSchool(id)); art.setAttribute('aria-label', `About ${d.name}`);
      const mid = el('div', 'mid', `<div class="nm">${d.name} <b></b>${g.s.main === id ? '<i class="tag">main</i>' : ''}</div><div class="bar"><b></b></div><div class="fx"></div>`);
      const lv = mid.querySelector<HTMLElement>('.nm b')!, bar = mid.querySelector<HTMLElement>('.bar b')!, fx = mid.querySelector<HTMLElement>('.fx')!;
      this.live.push(() => {
        const g = this.g, l = g.s.lvl[id] ?? 0, need = g.need(l, id), have = g.s.xp[id] ?? 0, best = g.s.best[id] ?? 0, cost = g.studyCost(id), mult = g.studyMult(id);
        const flow = Math.min(cost, g.has('mana') > g.cap('mana') * g.s.reserve + cost ? cost : Math.max(0, (this.inc['mana'] ?? 0)));
        text(lv, String(l)); wide(bar, have / need);
        text(fx, on ? `${time((need - have) / Math.max(1e-9, flow * mult))} left, using ${num(flow)} mana/s${flow < cost * 0.95 ? ` of ${num(cost)}` : ''}` : `${num(Math.floor(have))} / ${num(need)}${l < best ? `, best ${best}` : ''}`);
      });
      const acts = el('div', 'acts');
      acts.append(this.btn(on ? 'Stop' : 'Study', on ? '' : 'go', () => { this.g.setStudy(on ? null : id); void sfx('page'); this.refresh(true); }));
      if (g.beds() > 0) {
        const st = el('div', 'step'), n = el('span');
        this.live.push(() => text(n, String(this.g.s.students[id] ?? 0)));
        const less = this.btn('−', 'sm', () => { this.g.assign(id, -1); void sfx('ui'); }, () => (this.g.s.students[id] ?? 0) > 0), more = this.btn('+', 'sm', () => { this.g.assign(id, 1); void sfx('ui'); }, () => this.g.freeStudents() > 0);
        less.setAttribute('aria-label', `Take a student out of ${d.name}`); more.setAttribute('aria-label', `Send a student to ${d.name}`);
        st.append(less, n, more); acts.append(st);
      }
      row.append(art, mid, acts); out.push(row);
    }
    const shut = SCHOOL_DEFS.find((d) => d.id !== 'hollow' && !g.schoolOpen(d.id));
    if (shut) out.push(el('p', 'dim', `${shut.name} opens when any school reaches level ${shut.unlock}.`));
    return out;
  }
  private openSchool(id: School) {
    const d = SC[id]!; void sfx(this.g.look('school:' + id) ? 'page' : 'ui');
    this.modal(d.name, (box) => {
      box.append(el('div', 'hero', pic('c.' + id, 128)), el('p', 'lore', d.desc)); box.insertAdjacentHTML('beforeend', this.margin('school:' + id));
      box.append(el('p', '', `Each level improves ${d.perLevel}, and ${d.name} essence.`), el('p', '', `As your main school: study is twice as fast. ${d.main}`));
      const l = this.g.s.lvl[id] ?? 0, best = this.g.s.best[id] ?? 0;
      box.append(el('div', 'ladder', SPELLS.filter((x) => x.school === id).map((x) => (x.lvl <= Math.max(l, best) + 6 ? `<div class="${x.lvl <= l ? '' : 'dim'}">${pic(x.lvl <= Math.max(l, best) ? 's.' + x.id : 'u.lock', 26)}<b>${x.lvl}</b> ${x.lvl <= Math.max(l, best) ? x.name : 'Not learned'}</div>` : '')).join('')));
    });
  }

  // ---- Spells ------------------------------------------------------------------------------
  spellsPage(): HTMLElement[] {
    const g = this.g, out: HTMLElement[] = [], seg = el('div', 'seg');
    for (const [k, n] of [['ritual', 'Rituals'], ['working', 'Workings'], ['battle', 'Battle']] as const) seg.append(this.btn(n, this.spellTab === k ? 'on' : '', () => { this.spellTab = k; void sfx('ui'); this.refresh(true); this.page.scrollTop = 0; }));
    out.push(seg);
    const known = SPELLS.filter((d) => d.kind === this.spellTab && g.knows(d.id)).sort((a, b) => a.lvl - b.lvl);
    if (this.spellTab === 'battle') {
      const box = el('div', 'order', '<h3>Battle order</h3>');
      box.append(el('p', 'dim', `Cast one after another, then again from the start. Your wand strikes on its own.`));
      const list = el('div', 'slots');
      for (let i = 0; i < g.slots(); i++) {
        const id = g.s.order[i];
        if (!id) { list.append(el('div', 'slot empty', `<span>${i + 1}</span>`)); continue; }
        const move = (d: number) => { const o = [...this.g.s.order], [x] = o.splice(i, 1); o.splice(i + d, 0, x!); this.g.setOrder(o); void sfx('ui'); this.refresh(true); };
        const s = el('div', 'slot'); const face = el('button', 'face', `${pic('s.' + id, 44)}<span>${i + 1}</span>`, () => this.openSpell(id)); face.setAttribute('aria-label', SP[id]!.name);
        const L = this.btn('‹', 'sm', () => move(-1)), X = this.btn('×', 'sm', () => { this.g.setOrder(this.g.s.order.filter((q) => q !== id)); void sfx('ui'); this.refresh(true); }), Rr = this.btn('›', 'sm', () => move(1));
        L.disabled = i === 0; Rr.disabled = i >= g.s.order.length - 1; L.setAttribute('aria-label', 'Earlier'); X.setAttribute('aria-label', 'Remove'); Rr.setAttribute('aria-label', 'Later');
        const c = el('div', 'ctl'); c.append(L, X, Rr); s.append(face, c); list.append(s);
      }
      box.append(list); out.push(box);
    }
    if (!known.length) out.push(el('p', 'dim', 'You do not know any of these yet. Study a school to learn them.'));
    for (const d of known) {
      const row = el('div', 'row spell'); row.style.setProperty('--sc', SC[d.school]!.color);
      const art = el('button', 'art', pic('s.' + d.id, 48) + this.noteDot('spell:' + d.id), () => this.openSpell(d.id)); art.setAttribute('aria-label', `About ${d.name}`);
      const mid = el('div', 'mid', `<div class="nm">${d.name}</div><div class="fx">${this.spellFx(d.id)}</div>`), acts = el('div', 'acts');
      if (d.kind === 'battle') {
        const at = g.s.order.indexOf(d.id);
        acts.append(this.btn(at >= 0 ? `No. ${at + 1}` : 'Add', at >= 0 ? 'on' : 'go', () => { const o = this.g.s.order; this.g.setOrder(at >= 0 ? o.filter((q) => q !== d.id) : [...o, d.id]); void sfx('ui'); this.refresh(true); }, () => at >= 0 || this.g.s.order.length < this.g.slots()));
      } else {
        const bar = el('div', 'bar thin', '<b></b>'), fill = bar.firstElementChild as HTMLElement;
        if (d.kind === 'ritual') { mid.append(this.costs(() => ({ mana: d.mana })), bar); this.live.push(() => { wide(fill, (this.g.s.ritual[d.id] ?? 0) / this.g.ritualTime(d)); flag(row, 'lit', (this.g.s.ritual[d.id] ?? 0) > 0); }); }
        else { mid.append(this.costs(() => d.cost), bar); const fx = mid.querySelector<HTMLElement>('.fx')!; this.live.push(() => { wide(fill, (this.g.s.cd[d.id] ?? 0) / this.g.recharge(d)); html(fx, this.spellFx(d.id)); }); }
        const ready = () => (d.kind === 'ritual' ? this.g.has('mana') >= d.mana : !((this.g.s.cd[d.id] ?? 0) > 0) && this.g.can(d.cost));
        acts.append(this.btn('Cast', 'go', () => { if (this.g.cast(d.id)) this.refresh(); }, ready));
        if (g.canAuto(d.id)) { const a = this.btn('Auto', `auto ${g.s.auto[d.id] ? 'on' : ''}`, () => { this.g.toggleAuto(d.id); void sfx('ui'); this.refresh(true); }); a.setAttribute('aria-pressed', String(!!g.s.auto[d.id])); acts.append(a); }
        else { const s = el('small', 'dim'); this.live.push(() => text(s, `Auto in ${AUTO_AFTER - (this.g.s.k.casts[d.id] ?? 0)}`)); acts.append(s); }
      }
      row.append(art, mid, acts); out.push(row);
    }
    return out;
  }
  private spellFx(id: string): string {
    const d = SP[id]!, g = this.g;
    if (d.kind === 'ritual') return `${effect(d.eff)} for ${time(g.ritualTime(d as Ritual))}`;
    if (d.kind === 'working') return `Makes ${Object.entries(g.workGain(d as Working)).map(([r, n]) => `${pic('r.' + r, 16)}${num(n)}`).join(' ')}, every ${time(g.recharge(d as Working))}`;
    const f = d.fx, out: string[] = [], dmg = (n: number) => num(g.spellDamage(d.school, n));
    if (f.dmg) out.push(`${dmg(f.dmg)} damage${f.hits ? ` ×${f.hits}` : ''}`);
    if (f.burn) out.push(`${dmg(f.burn)} burn over 5s`);
    const scale = Game.power(g.s.lvl[d.school] ?? 0) ** 0.55 * g.m('hp');
    if (f.heal) out.push(`heals ${num(f.heal * scale)}+`);
    if (f.shield) out.push(`shield of ${num(f.shield * scale)}+`);
    if (f.weaken) out.push(`weakens for ${f.weaken}s`);
    if (f.stun) out.push(`stuns for ${f.stun}s`);
    if (f.haste) out.push(`you act 60% faster for ${f.haste}s`);
    if (f.strip) out.push('strips armour and wards for 4s');
    if (f.leech) out.push(`returns ${f.leech * 100}% as health`);
    if (f.blood) out.push(`costs ${f.blood * 100}% of your health`);
    if (f.again) out.push('repeats the spell before it');
    return `${out.join(', ')}. ${d.cast}s to cast`;
  }
  private openSpell(id: string) {
    const d = SP[id]!; void sfx(this.g.look('spell:' + id) ? 'page' : 'ui');
    this.modal(d.name, (box) => { box.append(el('div', 'hero', pic('s.' + id, 128)), el('p', 'lore', d.desc)); box.insertAdjacentHTML('beforeend', this.margin('spell:' + id)); box.append(el('p', 'fx', this.spellFx(id)), el('p', 'dim', `${SC[d.school]!.name}, level ${d.lvl}. Cast ${num(this.g.s.k.casts[id] ?? 0)} times.`)); });
  }

  // ---- Items -----------------------------------------------------------------------------------
  itemsPage(): HTMLElement[] {
    const g = this.g, out: HTMLElement[] = [], st = el('p', 'stats');
    this.live.push(() => { const x = this.g.stats(); html(st, `<span>Health <b>${num(x.hp)}</b></span><span>Defence <b>${num(x.def)}</b></span><span>Wand <b>${num(x.atk)}</b></span><span>Spells <b>×${num(x.gear * this.g.m('dmg'))}</b></span>`); });
    const seg = el('div', 'gear');
    for (const s of SLOTS) { const id = g.s.eq[s], b = el('button', `gslot ${this.slot === s ? 'on' : ''}`, `${pic(id ? 'i.' + id : 'u.slot', 44, 'icons', id ? '' : 'ghost')}<span>${SLOT_NAMES[s]}${id && g.s.items[id] ? ` +${g.s.items[id]}` : ''}</span>`, () => { this.slot = s; void sfx('ui'); this.refresh(true); }); seg.append(b); }
    const lo = el('div', 'seg', '<span>Loadout</span>');
    for (let i = 0; i < 3; i++) {
      const b = el('button', `btn ${g.s.loadouts[i] ? 'on' : ''}`, `${'ABC'[i]}`); b.setAttribute('aria-label', `Loadout ${'ABC'[i]}`);
      b.addEventListener('click', () => { void sfx('ui'); this.openLoadout(i); }); lo.append(b);
    }
    out.push(st, seg, lo);
    const list = ITEMS.filter((i) => i.slot === this.slot && g.itemShown(i)).reverse();
    if (!list.length) out.push(el('p', 'dim', 'Nothing to make here yet. Raise your schools to find patterns.'));
    for (const i of list) out.push(this.itemRow(i));
    return out;
  }
  private itemRow(i: ItemDef) {
    const g = this.g, own = g.s.items[i.id], on = g.s.eq[i.slot] === i.id, row = el('div', `row ${on ? 'on' : ''}`); row.style.setProperty('--sc', SC[i.school]!.color);
    const art = el('button', 'art', pic('i.' + i.id, 48) + this.noteDot('item:' + i.id), () => { void sfx(this.g.look('item:' + i.id) ? 'page' : 'ui'); this.modal(i.name, (box) => { box.append(el('div', 'hero', pic('i.' + i.id, 128)), el('p', 'lore', i.desc)); box.insertAdjacentHTML('beforeend', this.margin('item:' + i.id)); box.append(el('p', 'fx', this.itemFx(i)), el('p', 'dim', `Made with ${SC[i.school]!.name}, level ${i.need}. Each enchantment improves it by a tenth.`)); }); });
    art.setAttribute('aria-label', `About ${i.name}`);
    const mid = el('div', 'mid', `<div class="nm">${i.name}${own ? ` <b>+${own}</b>` : ''}</div><div class="fx">${this.itemFx(i)}</div>`), acts = el('div', 'acts');
    if (own === undefined) {
      const lvl = (g.s.lvl[i.school] ?? 0) >= i.need;
      if (lvl) mid.append(this.costs(() => i.cost)); else mid.append(el('div', 'dim', `Needs ${SC[i.school]!.name} level ${i.need}`));
      this.live.push(() => { if (!lvl && (this.g.s.lvl[i.school] ?? 0) >= i.need) this.sig = ''; });
      acts.append(this.btn('Make', 'go', () => { if (this.g.craft(i.id)) { void sfx('craft'); this.refresh(true); } }, () => (this.g.s.lvl[i.school] ?? 0) >= i.need && this.g.can(i.cost)));
    } else {
      acts.append(this.btn(on ? 'Worn' : 'Wear', on ? 'on' : 'go', () => { this.g.equip(i.id); void sfx('ui'); this.refresh(true); }));
      if (own < 10) { mid.append(this.costs(() => this.g.enchantCost(i.id))); acts.append(this.btn(`+${own + 1}`, '', () => { if (this.g.enchant(i.id)) { void sfx('enchant'); this.refresh(true); } }, () => this.g.can(this.g.enchantCost(i.id)))); }
    }
    row.append(art, mid, acts); return row;
  }
  private itemFx(i: ItemDef) { const k = 1 + 0.1 * (this.g.s.items[i.id] ?? 0), o: string[] = []; if (i.atk) o.push(`${num(i.atk * k)} wand power`); if (i.hp) o.push(`+${num(i.hp * k)} health`); if (i.def) o.push(`+${num(i.def * k)} defence`); if (Object.keys(i.eff).length) o.push(effect(i.eff, k)); return o.join(', '); }
  private openLoadout(i: number) {
    this.modal(`Loadout ${'ABC'[i]}`, (box) => {
      const l = this.g.s.loadouts[i];
      box.append(el('p', '', l ? [...SLOTS.map((s) => l.eq[s]).filter(Boolean).map((id) => pic('i.' + id, 36)), ...l.order.map((id) => pic('s.' + id, 36))].join(' ') || 'Saved with nothing on.' : 'Nothing saved. A loadout remembers what you wear and your battle order.'));
      const r = el('div', 'btns'); if (l) r.append(this.btn('Use it', 'go', () => { this.g.useLoadout(i); void sfx('craft'); this.back(); this.refresh(true); }));
      r.append(this.btn(l ? 'Replace with current' : 'Save current', '', () => { this.g.saveLoadout(i); void sfx('ui'); this.back(); this.refresh(true); })); box.append(r);
    });
  }

  // ---- Explore ------------------------------------------------------------------------------------
  explorePage(): HTMLElement[] {
    const g = this.g, out: HTMLElement[] = [], x = g.s.explore;
    if (x) {
      const e = EN[x.enemy]!, known = (g.s.k.kills[x.enemy] ?? 0) > 0, box = el('div', 'foe', `<button class="art" aria-label="About ${e.name}">${pic(`${e.id}.0`, 72, AR[x.area]!.boss === e.id ? 'bosses' : 'enemies')}${this.noteDot('enemy:' + e.id)}</button><div class="mid"><div class="nm">${e.name}</div><p class="lore">${e.desc}</p>${this.foeFacts(e.id, known)}</div>`);
      box.querySelector('button')!.addEventListener('click', () => this.openEnemy(e.id)); out.push(box);
      const r = el('div', 'btns'); r.append(this.btn(g.s.again ? 'Going round again' : 'Stop after this', g.s.again ? 'on' : '', () => { this.g.s.again = !this.g.s.again; void sfx('ui'); this.refresh(true); }), this.btn('Leave', '', () => { this.g.leave(); void sfx('ui'); this.refresh(true); })); out.push(r);
    }
    if (!g.s.order.length) out.push(el('p', 'warnbox', 'You have no battle spells set. Choose some under Spells, Battle.'));
    if (g.s.cleared['door']) { const b = el('button', 'btn ending', `${pic('s.vacancy', 36)}<span>The last door is waiting</span>`, () => this.openEndings()); out.push(b); }
    for (const a of AREAS) {
      if (!g.areaOpen(a.id)) { out.push(el('p', 'dim', a.tier === 0 ? 'Reach level 5 in any school to open the door to the quad.' : `Beyond ${AREAS[a.tier - 1]!.name}, there is somewhere else.`)); break; }
      const n = g.s.cleared[a.id] ?? 0, here = x?.area === a.id, row = el('button', `area ${here ? 'on' : ''}`, `<img src="./art/${a.id}.png" alt="" width="108" height="72"><div class="mid"><div class="nm">${a.name}</div><div class="fx">${n ? `Cleared ${n} time${n > 1 ? 's' : ''}` : 'Not cleared yet'}${this.noteDot('area:' + a.id)}</div><div class="costs">${Object.keys(a.loot).map((r) => pic('r.' + r, 20)).join('')}</div></div>`, () => this.openArea(a.id));
      out.push(row);
    }
    return out;
  }
  private foeFacts(id: string, known: boolean) {
    const e = EN[id]!, list = (xs: School[]) => xs.map((s) => `${pic('c.' + s, 20)}${SC[s]!.name}`).join(' ');
    if (!known) return '<p class="dim">Beat it once to learn its weaknesses.</p>';
    return `<div class="facts">${e.weak.length ? `<div>Weak to ${list(e.weak)}</div>` : ''}${e.resist.length ? `<div>Resists ${list(e.resist)}</div>` : ''}${e.immune.length ? `<div>Unharmed by ${list(e.immune)}</div>` : ''}${e.traits.map((t) => `<div>${TRAITS[t]}</div>`).join('')}</div>`;
  }
  private openEnemy(id: string) {
    const e = EN[id]!, boss = AREAS.some((a) => a.boss === id); void sfx(this.g.look('enemy:' + id) ? 'page' : 'ui');
    this.modal(e.name, (box) => { box.append(el('div', 'hero', pic(`${id}.0`, boss ? 192 : 144, boss ? 'bosses' : 'enemies')), el('p', 'lore', e.desc)); box.insertAdjacentHTML('beforeend', this.margin('enemy:' + id) + this.foeFacts(id, (this.g.s.k.kills[id] ?? 0) > 0)); box.append(el('p', 'dim', `Beaten ${this.g.s.k.kills[id] ?? 0} times.`)); });
  }
  private openArea(id: string) {
    const a = AR[id]!; void sfx(this.g.look('area:' + id) ? 'page' : 'ui');
    this.modal(a.name, (box) => {
      const n = this.g.s.cleared[id] ?? 0;
      box.append(el('img', 'wideart'), el('p', 'lore', a.desc)); (box.querySelector('img') as HTMLImageElement).src = `./art/${id}.png`;
      box.insertAdjacentHTML('beforeend', this.margin('area:' + id)); box.append(el('p', '', n ? a.done : a.intro));
      const met = [...a.enemies, a.boss].filter((e) => this.g.s.k.kills[e]); const row = el('div', 'met'); for (const e of met) { const b = el('button', 'art', pic(`${e}.0`, 52, e === a.boss ? 'bosses' : 'enemies') + this.noteDot('enemy:' + e), () => this.openEnemy(e)); b.setAttribute('aria-label', EN[e]!.name); row.append(b); } box.append(row);
      box.append(this.btn(n ? 'Go in again' : 'Go in', 'go big', () => { this.g.explore(id); void sfx('page'); this.back(); this.go('explore'); this.refresh(true); }));
    });
  }

  // ---- Register, journal ---------------------------------------------------------------------------
  private regTab: 'names' | 'notes' | 'journal' = 'names';
  openRegister() {
    void sfx('page');
    this.modal('The register', (box) => {
      const g = this.g, seg = el('div', 'seg');
      for (const [k, n] of [['names', `Names ${g.names()}/60`], ['notes', 'Margins'], ['journal', 'Journal']] as const) seg.append(this.btn(n, this.regTab === k ? 'on' : '', () => { this.regTab = k; this.back(true); this.openRegister(); }));
      box.append(seg);
      if (this.regTab === 'names') {
        box.append(el('p', 'dim', g.names() ? 'Each secret you solve gives a name back, and its bonus is yours in every life.' : 'Sixty lines, all ruled out in black ink.'));
        for (const x of SECRETS) if (g.s.secrets[x.id]) box.append(el('button', 'line', `<b>${x.student}</b><span>${x.title}</span>`, () => this.openSecret(x.id)));
        box.append(el('div', 'struck', Array.from({ length: 60 - g.names() }, (_, i) => `<i style="width:${38 + ((i * 37) % 47)}%"></i>`).join('')));
      } else if (this.regTab === 'notes') {
        const open = SECRETS.filter((x) => g.s.notes[x.id] && !g.s.secrets[x.id]);
        box.append(el('p', 'dim', open.length ? 'Notes you have found and not yet answered.' : 'No unanswered notes. Tap the picture of a thing to read about it.'));
        for (const x of open) box.append(el('div', 'margin', `<b>${this.where(x.at)}</b> ${x.hint}`));
      } else for (const id of [...g.s.journal].reverse()) { const e = JOURNAL.find((j) => j.id === id); if (e) box.append(el('h3', '', e.title), el('p', 'story', e.text)); }
    });
  }
  private where(at: string) { const [k, id] = at.split(':') as [string, string]; return (({ res: R, building: B, spell: SP, item: IT, enemy: EN, area: AR, school: SC }) as Record<string, Record<string, { name: string }>>)[k]?.[id]?.name ?? ''; }
  private openSecret(id: string) { const x = SECRETS.find((q) => q.id === id)!; this.modal(x.title, (box) => { if (id !== 'eighth') box.append(el('p', 'name', x.student)); box.append(el('p', 'story', x.text), el('p', 'gain', effect(x.eff)), el('p', 'dim', this.where(x.at))); }); }

  // ---- Retirement --------------------------------------------------------------------------------------
  openRetire() {
    void sfx('ui');
    this.modal('Retirement', (box, live) => {
      const g = this.g;
      if (g.canRetire()) {
        const p = el('p'); live.push(() => html(p, `Hang up the gown now for <b>${this.g.tenureGain()} tenure</b>.`));
        box.append(p, el('p', 'dim', 'You lose levels, buildings, stores and equipment. You keep names, notes, tenure and loadouts, and relearn faster up to your best levels.'), this.btn('Choose a main school and retire', 'go big', () => { this.back(); this.openMain(); }));
      } else box.append(el('p', '', 'Clear an area in this life before you retire again.'));
      const h = el('h3'); live.push(() => text(h, `Tenure: ${this.g.s.tenure}`)); box.append(h);
      for (const t of TENURE) {
        const row = el('div', 'row plain'), mid = el('div', 'mid', `<div class="nm">${t.name} <b></b></div><div class="fx">${t.id === 'fund' || t.id === 'steward' || t.id === 'slot' || t.id === 'beds' || t.id === 'offline' || t.id === 'enchant' ? t.desc : `${t.desc} ${effect(t.eff)} a rank.`}</div>`), n = mid.querySelector('b')!;
        const b = this.btn('', 'go', () => { if (this.g.buyRank(t.id)) void sfx('enchant'); else void sfx('miss'); }, () => (this.g.s.ranks[t.id] ?? 0) < t.max && this.g.s.tenure >= this.g.rankCost(t.id), live);
        live.push(() => { const k = this.g.s.ranks[t.id] ?? 0; text(n, `${k}/${t.max}`); text(b, k >= t.max ? 'Full' : String(this.g.rankCost(t.id))); });
        row.append(mid, b); box.append(row);
      }
    });
  }
  private openMain() {
    this.modal('Your next life', (box) => {
      box.append(el('p', 'dim', 'Your main school is studied twice as fast. Some secrets belong to one school alone.'));
      for (const d of SCHOOL_DEFS) if (this.g.schoolOpen(d.id)) {
        const b = el('button', 'row pick', `${pic('c.' + d.id, 44)}<div class="mid"><div class="nm">${d.name}</div><div class="fx">${d.main}</div></div>`, () => {
          this.back(true); void sfx('retire'); this.stage.classList.add('fade'); setTimeout(() => { this.g.retire(d.id); save(this.g.s); this.tab = 'build'; this.stage.classList.remove('fade'); this.refresh(true); this.openRetire(); }, this.g.s.set.calm ? 50 : 900);
        }); b.style.setProperty('--sc', d.color); box.append(b);
      }
    });
  }
  private openEndings() {
    void sfx('page');
    this.modal('What will you do this time?', (box) => {
      box.append(el('p', 'story', JOURNAL.find((j) => j.id === 'headmaster')!.text));
      for (const e of ENDINGS) { const ok = this.g.endingOpen(e.id), b = this.btn(`${e.button}${this.g.s.endings[e.id] ? ' (seen)' : ''}`, 'go big', () => this.playEnding(e.id)); b.disabled = !ok; box.append(b); if (!ok) box.append(el('p', 'dim', e.need)); }
    });
  }
  private playEnding(id: string) {
    const e = ENDINGS.find((x) => x.id === id)!; this.g.s.endings[id] ??= this.g.s.played; save(this.g.s); this.back(true); this.hold = true; music('ending');
    this.modal(e.name, (box) => { box.append(el('p', 'story big', e.text), el('p', 'dim', `Life ${this.g.s.life}, ${time(this.g.s.played)} of study, ${this.g.names()} names. The academy is still here if you want to go on.`), this.btn('Back to the academy', 'go big', () => this.back())); }, () => { this.hold = false; });
  }

  // ---- Settings -----------------------------------------------------------------------------------------
  openSettings() {
    void sfx('ui');
    this.modal('Settings', (box) => {
      const s = this.g.s.set;
      const slider = (name: string, k: 'music' | 'sfx' | 'text', lo: number, hi: number, step: number) => { const l = el('label', 'opt', `<span>${name}</span>`), i = el('input'); i.type = 'range'; i.min = String(lo); i.max = String(hi); i.step = String(step); i.value = String(s[k]); i.addEventListener('input', () => { s[k] = Number(i.value); this.look(); }); i.addEventListener('change', () => { if (k === 'sfx') void sfx('level'); }); l.append(i); box.append(l); };
      slider('Music', 'music', 0, 1, 0.05); slider('Effects', 'sfx', 0, 1, 0.05); slider('Text size', 'text', 0.9, 1.35, 0.05);
      const check = (name: string, k: 'calm' | 'contrast') => { const l = el('label', 'opt', `<span>${name}</span>`), i = el('input'); i.type = 'checkbox'; i.checked = s[k]; i.addEventListener('change', () => { s[k] = i.checked; this.look(); }); l.append(i); box.append(l); };
      check('Less motion', 'calm'); check('High contrast', 'contrast');
      box.append(el('h3', '', 'Your save'), el('p', 'dim', 'The game saves itself. Copy this text somewhere safe before you uninstall or change phone.'));
      const ta = el('textarea'); ta.rows = 3; ta.spellcheck = false; ta.setAttribute('aria-label', 'Save text'); const msg = el('p', 'dim'), r = el('div', 'btns');
      r.append(this.btn('Copy my save', 'go', () => { ta.value = encode(this.g.s); ta.select(); void (navigator.clipboard?.writeText(ta.value) ?? Promise.reject()).then(() => text(msg, 'Copied.'), () => { text(msg, document.execCommand('copy') ? 'Copied.' : 'Could not copy. Select the text above by hand.'); }); }));
      r.append(this.confirmBtn('Load pasted save', () => { try { this.replace(new Game(decode(ta.value))); } catch (e) { text(msg, (e as Error).message); } }, 'Replaces this game. Tap again'));
      box.append(ta, r, msg, this.confirmBtn('Erase everything', () => { wipe(); this.replace(new Game(newState(Date.now()))); }, 'Erase it all? Tap again'));
      box.append(el('p', 'dim', `Spell Studies 1.0. Life ${this.g.s.life}, played for ${time(this.g.s.played)}.`));
    });
  }
  private replace(g: Game) { this.g = g; save(g.s); this.back(true); this.tab = 'build'; this.look(); this.refresh(true); }

  // ---- Layers and messages ----------------------------------------------------------------------------------
  modal(title: string, fill: (box: HTMLElement, live: (() => void)[]) => void, close?: () => void) {
    const surprise = this.surprise;
    const root = el('div', 'veil'), card = el('div', 'card'), box = el('div', 'body'), live: (() => void)[] = [];
    card.setAttribute('role', 'dialog'); card.setAttribute('aria-modal', 'true'); card.setAttribute('aria-label', title);
    const x = el('button', 'close', '×', () => { void sfx('ui'); this.back(); }); x.setAttribute('aria-label', 'Close');
    const head = el('div', 'chead'); head.append(el('h2', '', title), x); card.append(head, box); root.append(card);
    root.addEventListener('click', (e) => { if (e.target === root) this.back(); });
    fill(box, live); for (const f of live) f();
    // A card can arrive while somebody is tapping quickly. Do not let that tap close it.
    const born = performance.now();
    root.addEventListener('click', (e) => { if (surprise && performance.now() - born < 400) { e.stopPropagation(); e.preventDefault(); } }, true);
    this.layers.push(close ? { root, live, close } : { root, live }); document.body.append(root); x.focus({ preventScroll: true });
  }
  /** Closes the top layer (or all of them). False when there was nothing to close. */
  back(all = false): boolean {
    if (!this.layers.length) return false;
    do { const l = this.layers.pop()!; l.root.remove(); l.close?.(); } while (all && this.layers.length);
    if (!this.layers.length) this.pump();
    return true;
  }
  /** Android's Back button. Returns false when the app itself should step aside. */
  hardBack(): boolean { if (this.back()) return true; if (this.tab !== 'build') { this.go('build'); return true; } return false; }
  private queue: (() => void)[] = [];
  private surprise = false;
  private pump() { const f = this.queue.shift(); if (f) { this.surprise = true; f(); this.surprise = false; } }
  /** Important messages wait for whatever is open to be closed. */
  later(f: () => void) { this.queue.push(f); if (!this.layers.length) this.pump(); }
  toast(icon: string, msg: string, cls = '') { const t = el('div', `toast ${cls}`, `${icon}<span>${msg}</span>`); t.setAttribute('role', 'status'); this.toasts.append(t); while (this.toasts.children.length > 3) this.toasts.firstElementChild!.remove(); setTimeout(() => t.remove(), 3200); }
  story(id: string) { const e = JOURNAL.find((j) => j.id === id); if (e) this.later(() => { void sfx('journal'); this.modal(e.title, (box) => box.append(el('p', 'story', e.text), this.btn('Go on', 'go big', () => this.back()))); }); }
  welcome(r: { t: number; gained: Record<string, number>; levels: Record<string, number> }) {
    if (r.t < 60) return;
    this.later(() => this.modal('While you were away', (box) => {
      box.append(el('p', 'lore', `${time(r.t)} went by. Somebody kept the lamps lit.`), el('div', 'costs large', Object.entries(r.gained).map(([id, n]) => `<span>${pic('r.' + id, 24)}+${num(n)}</span>`).join('') || 'The stores are as you left them.'));
      for (const [id, n] of Object.entries(r.levels)) box.append(el('p', '', `${pic('c.' + id, 22)} ${SC[id]!.name} rose ${n} level${n > 1 ? 's' : ''}.`));
      box.append(this.btn('Go on', 'go big', () => this.back()));
    }));
  }
  handle(notes: Note[]) {
    const levels: Record<string, number> = {};
    for (const n of notes) {
      this.scene.note(n);
      switch (n.t) {
        case 'level': levels[n.school] = n.lvl; break;
        case 'cast': void sfx(n.spell.school, n.spell.kind === 'battle' ? 0.45 : 0.75, 0.25); break;
        case 'hit': void sfx(n.who === 'enemy' ? 'hit' : 'hurt', n.who === 'enemy' ? 0.3 : 0.4, 0.12); break;
        case 'miss': void sfx('miss', 0.3, 0.3); break;
        case 'kill': void sfx('kill', 0.5); break;
        case 'defeat': void sfx('defeat', 0.8); this.toast(pic('u.explore', 26), `Beaten back from ${AR[n.area]!.name}. Nothing was lost but time.`); break;
        case 'clear': {
          void sfx('clear', 0.8); const a = AR[n.area]!;
          if (n.first) this.later(() => this.modal(`${EN[a.boss]!.name}`, (box) => box.append(el('div', 'hero', pic(`${a.boss}.1`, 192, 'bosses')), el('p', 'story', a.done), el('p', 'dim', a.tier < 9 ? `${AREAS[a.tier + 1]!.name} is open.` : 'There is only one thing left to decide.'), this.btn('Go on', 'go big', () => this.back()))));
          else this.toast(pic(`${a.boss}.0`, 30, 'bosses'), `${a.name} cleared.`);
          break;
        }
        case 'journal': this.story(n.id); break;
        case 'secret': {
          const x = n.secret; void sfx('secret', 0.8);
          this.later(() => this.modal(x.title, (box) => { if (x.id !== 'eighth') box.append(el('p', 'name', x.student)); box.append(el('p', 'story', x.text), el('p', 'gain', effect(x.eff)), el('p', 'dim', x.id === 'eighth' ? 'There is no name for this one.' : `${this.g.names()} of 60 names restored.`), this.btn('Go on', 'go big', () => this.back())); }));
        }
      }
    }
    for (const [id, l] of Object.entries(levels)) {
      void sfx('level', 0.4, 1);
      const got = SPELLS.filter((d) => d.school === id && d.lvl === l);
      this.toast(pic(got[0] ? 's.' + got[0].id : 'c.' + id, 26), got[0] ? `${SC[id]!.name} ${l}: you learned ${got[0].name}.` : `${SC[id]!.name} is now level ${l}.`);
    }
  }
}
