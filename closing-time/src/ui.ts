import { isMuted, play, setMuted } from './audio';
import type { Game } from './game';
import { AFFIX, ELEMENT, GRAIL, MAX_UPGRADE, RARITY, affix, gunStats, score, scrapValue, shoeSpeed, upgradeCost, vestHp, type Item } from './loot';
import { icon } from './models';
import { BAG_SIZE, store } from './save';

const $ = <E extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as E;
const text = (el: HTMLElement, s: string) => { if (el.textContent !== s) el.textContent = s; };
type Place = 'gun0' | 'gun1' | 'vest' | 'shoes';

export class Ui {
  private found = 0; private toastT = 0; private sel: number | null = null;
  private map = $<HTMLCanvasElement>('map').getContext('2d')!; private mapAt = 0; private gunKey = '';
  onClose: () => void = () => {};

  constructor(private game: Game) {
    $('bag').addEventListener('click', (e) => {
      const b = (e.target as HTMLElement).closest<HTMLElement>('[data-do]');
      if (b) this.act(b.dataset.do!, Number(b.dataset.id));
    });
    $('found').addEventListener('click', (e) => {
      const b = (e.target as HTMLElement).closest<HTMLElement>('[data-id]');
      if (b) { this.equip(Number(b.dataset.id)); $('found').innerHTML = ''; }
    });
  }

  toast(s: string) { const t = $('toast'); t.textContent = s; t.classList.add('on'); clearTimeout(this.toastT); this.toastT = window.setTimeout(() => t.classList.remove('on'), 1900); }

  /** Which worn item a find would replace: the weaker gun, or an empty holster. */
  private rival(it: Item): { place: Place; item: Item | null } {
    const g = this.game.save.gear;
    if (it.slot !== 'gun') return { place: it.slot, item: g[it.slot] };
    const i = !g.guns[1] || score(g.guns[1]) < score(g.guns[0]) ? 1 : 0;
    return { place: i ? 'gun1' : 'gun0', item: g.guns[i]! };
  }
  private delta(it: Item) { const r = this.rival(it).item; return r ? Math.round((score(it) / score(r) - 1) * 100) : 100; }
  private arrow(d: number) { return d > 0 ? `<em class="up">▲</em>` : d < 0 ? `<em class="down">▼</em>` : ''; }

  loot(it: Item, scrapped: Item | null) {
    if (scrapped) this.toast(`Bag full: scrapped ${scrapped.name}`);
    if (scrapped === it) return;
    const d = this.delta(it), better = d > 0;
    $('found').innerHTML = `<div class="tag" style="--c:${RARITY[it.rarity]!.color}"><img src="${icon(it.slot, it.base)}" alt=""><div><b>${it.name}</b><small class="${better ? 'up' : ''}">${better ? (this.rival(it).item ? `${d}% better` : 'Empty slot') : RARITY[it.rarity]!.name}</small></div>${better ? `<button data-id="${it.id}">Equip</button>` : ''}</div>`;
    clearTimeout(this.found);
    this.found = window.setTimeout(() => { $('found').innerHTML = ''; }, better ? 5000 : 1800);
  }

  private equip(id: number) {
    const s = this.game.save, i = s.bag.findIndex((x) => x.id === id);
    if (i < 0) return;
    const it = s.bag.splice(i, 1)[0]!, r = this.rival(it);
    if (r.item) s.bag.push(r.item);
    if (it.slot === 'gun') { const n = r.place === 'gun1' ? 1 : 0; s.gear.guns[n] = it; this.game.slot = n; } else s.gear[it.slot] = it;
    this.game.refit();
    if (it.slot === 'gun') this.game.fill(this.game.slot);
    play('reload'); store(s);
  }

  private act(what: string, id: number) {
    const s = this.game.save, it = this.all().find((x) => x.id === id);
    if (what === 'close') return this.close();
    if (what === 'mute') { s.muted = !isMuted(); setMuted(s.muted); store(s); }
    if (what === 'sel') this.sel = id;
    if (what === 'equip') this.equip(id);
    if (what === 'scrap' && it && s.bag.includes(it)) { s.bag.splice(s.bag.indexOf(it), 1); s.coins += scrapValue(it); this.sel = null; play('coin'); }
    if (what === 'up' && it && it.up < MAX_UPGRADE && s.coins >= upgradeCost(it)) { s.coins -= upgradeCost(it); it.up++; this.game.refit(); play('loot', 1); }
    if (what === 'junk') {
      const junk = this.junk();
      for (const j of junk) s.coins += scrapValue(j);
      s.bag = s.bag.filter((x) => !junk.includes(x)); this.sel = null; play('coin');
    }
    if (what === 'sel' || what === 'mute') play('ui');
    store(s); this.render();
  }
  private all() { const s = this.game.save; return [...s.gear.guns, s.gear.vest, s.gear.shoes, ...s.bag].filter((x): x is Item => !!x); }
  /** Bag items that are weaker than what they would replace, Designer and Grail excepted. */
  private junk() { return this.game.save.bag.filter((x) => x.rarity < 3 && this.delta(x) <= 0); }

  get open() { return !$('bag').hidden; }
  show() { this.sel = this.game.save.bag.at(-1)?.id ?? this.game.gun.id; $('found').innerHTML = ''; $('bag').hidden = false; this.render(); play('ui'); }
  close() { $('bag').hidden = true; store(this.game.save); this.onClose(); }

  private cell(it: Item | null, name: string, worn: boolean) {
    if (!it) return `<button class="cell" disabled>${name}</button>`;
    return `<button class="cell${it.id === this.sel ? ' sel' : ''}" style="--c:${RARITY[it.rarity]!.color}" data-do="sel" data-id="${it.id}" aria-label="${it.name}"><img src="${icon(it.slot, it.base)}" alt="">${worn ? '' : this.arrow(this.delta(it))}${it.up ? `<u>+${it.up}</u>` : ''}</button>`;
  }
  private card(it: Item | undefined) {
    if (!it) return `<div class="card"><h4>Nothing selected</h4><p>Tap an item to see what it does.</p></div>`;
    const bag = this.game.save.bag.includes(it), rows: string[] = [];
    let big = '';
    if (it.slot === 'gun') {
      const g = gunStats(it);
      big = `${Math.round(g.dps)} damage/s`;
      rows.push(`${g.dmg.toFixed(g.dmg < 10 ? 1 : 0)}${g.pellets > 1 ? ` × ${g.pellets}` : ''} a shot, ${g.rate.toFixed(1)} shots/s, ${g.mag} rounds`);
      if (it.element) rows.push(`${ELEMENT[it.element].name}: ${ELEMENT[it.element].text.toLowerCase()}`);
      if (it.grail) rows.push(`${GRAIL[it.grail].name}: ${GRAIL[it.grail].text.toLowerCase()}`);
    } else if (it.slot === 'vest') big = `+${Math.round(vestHp(it))} health`;
    else big = `+${Math.round((shoeSpeed(it) - affix(it, 'speed')) * 100)}% move speed`;
    rows.push(...it.affixes.map((a) => AFFIX[a.k].label(a.v)));
    const d = this.delta(it), cost = upgradeCost(it), rival = this.rival(it).item;
    const cmp = !bag ? 'Equipped' : rival ? `<span class="${d >= 0 ? 'up' : 'down'}">${d >= 0 ? '+' : ''}${d}%</span>` : 'Empty slot';
    return `<div class="card" style="--c:${RARITY[it.rarity]!.color}"><h4>${it.name}${it.up ? ` +${it.up}` : ''}</h4><small>${RARITY[it.rarity]!.name}, floor ${it.ilvl}</small>
      <div class="big"><b>${big}</b><span>${cmp}</span></div><ul>${rows.map((r) => `<li>${r}</li>`).join('')}</ul>
      <div class="acts">${bag ? `<button class="go" data-do="equip" data-id="${it.id}">Equip</button>` : ''}<button data-do="up" data-id="${it.id}" ${it.up >= MAX_UPGRADE || this.game.save.coins < cost ? 'disabled' : ''}>${it.up >= MAX_UPGRADE ? 'Maxed' : `Upgrade ${cost}`}</button>${bag ? `<button data-do="scrap" data-id="${it.id}">Scrap +${scrapValue(it)}</button>` : ''}</div></div>`;
  }
  private render() {
    const s = this.game.save, g = s.gear, junk = this.junk();
    $('bag').innerHTML = `<header><h2>Bag</h2><span class="coin">${s.coins}</span><button data-do="mute">${isMuted() ? 'Sound off' : 'Sound on'}</button></header>
      <h3>Wearing</h3><div class="grid">${this.cell(g.guns[0], 'Gun', true)}${this.cell(g.guns[1], 'Gun', true)}${this.cell(g.vest, 'Vest', true)}${this.cell(g.shoes, 'Shoes', true)}</div>
      ${this.card(this.all().find((x) => x.id === this.sel))}
      <h3>Carrying ${s.bag.length} of ${BAG_SIZE}</h3><div class="grid">${Array.from({ length: BAG_SIZE }, (_, i) => this.cell(s.bag[i] ?? null, '', false)).join('')}</div>
      <footer><button data-do="junk" ${junk.length ? '' : 'disabled'}>Scrap weaker (${junk.length})</button><button class="go" data-do="close">Back to work</button></footer>`;
  }

  hud(now: number) {
    const g = this.game, me = g.me;
    $('hp').style.transform = `scaleX(${Math.max(0, me.hp / g.body.maxHp)})`;
    text($('hpText'), `${Math.ceil(me.hp)} / ${g.body.maxHp}`);
    text($('floor'), `Floor ${g.save.floor}`); text($('coins'), String(g.save.coins)); text($('bagCount'), `${g.save.bag.length}/${BAG_SIZE}`);
    const key = `${g.gun.id}|${g.save.gear.guns[1 - g.slot]?.id}`;
    if (key !== this.gunKey) {
      this.gunKey = key;
      $<HTMLImageElement>('gunIcon').src = icon('gun', g.gun.base);
      $('gunBtn').style.setProperty('--c', RARITY[g.gun.rarity]!.color);
      $('swapHint').textContent = g.save.gear.guns[1] ? 'Tap to swap' : '';
    }
    text($('ammo'), g.reload[g.slot]! > 0 ? '…' : String(g.ammo[g.slot]));
    ($('dashBtn').firstElementChild as HTMLElement).style.transform = `scaleY(${me.dashCd / g.body.dashCd})`;
    $('boss').hidden = !g.boss;
    if (g.boss) ($('boss').querySelector('i') as HTMLElement).style.transform = `scaleX(${Math.max(0, g.boss.hp / g.boss.max)})`;
    if (now - this.mapAt > 200) { this.mapAt = now; this.drawMap(now); }
  }
  /** Rooms as diamonds, turned the same way as the camera. */
  private drawMap(now: number) {
    const c = this.map, g = this.game, rs = g.level.rooms;
    const at = (x: number, z: number): [number, number] => [(x - z) * 0.3, (x + z) * 0.3];
    const pts = rs.map((r) => at(r.cx, r.cz)), xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const ox = 23 - (Math.min(...xs) + Math.max(...xs)) / 2, oy = 23 - (Math.min(...ys) + Math.max(...ys)) / 2;
    c.clearRect(0, 0, 46, 46);
    const known = (r: (typeof rs)[number]) => r.seen || r.links.some((i) => rs[i]!.seen);
    c.fillStyle = '#5d7a80';
    for (const r of rs) for (const i of r.links) if (i > r.id && known(r) && known(rs[i]!)) for (let k = 0; k <= 8; k++) { const t = k / 8, a = pts[r.id]!, b = pts[i]!; c.fillRect(Math.round(ox + a[0] + (b[0] - a[0]) * t), Math.round(oy + a[1] + (b[1] - a[1]) * t), 1, 1); }
    rs.forEach((r, n) => {
      if (!known(r)) return;
      const end = r.kind === 'exit' || r.kind === 'boss';
      c.fillStyle = r.state === 'active' ? '#ff6b57' : end && r.seen ? '#63e08a' : r.kind === 'stock' && r.seen ? '#ffc530' : r.seen ? '#d9ceb4' : '#3c555c';
      for (let d = -3; d <= 3; d++) { const w = 3 - Math.abs(d); c.fillRect(Math.round(ox + pts[n]![0]) - w, Math.round(oy + pts[n]![1]) + d, w * 2 + 1, 1); }
    });
    if (Math.floor(now / 400) % 2) { const p = at(g.me.x, g.me.z); c.fillStyle = '#1c2529'; c.fillRect(Math.round(ox + p[0]) - 1, Math.round(oy + p[1]) - 1, 3, 3); c.fillStyle = '#fff'; c.fillRect(Math.round(ox + p[0]), Math.round(oy + p[1]), 1, 1); }
  }
}
