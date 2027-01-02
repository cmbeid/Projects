import { isMuted, play, setMuted } from './audio';
import { BOSS, type Game } from './game';
import { AFFIX, ELEMENT, GRAIL, MAX_UPGRADE, RARITY, affix, gunStats, score, scrapValue, shoeSpeed, upgradeCost, vestHp, type Item } from './loot';
import { icon } from './models';
import { KIND_COLOR, PERK, POWERS, POWER_IDS, xpFor, type Perk } from './perks';
import { BAG_SIZE, store } from './save';

const $ = <E extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as E;
const text = (el: HTMLElement, s: string) => { if (el.textContent !== s) el.textContent = s; };
/** 8x8 pictures for the six kinds of perk, one byte per row. */
const GLYPH: Record<string, string> = { attack: '03070e1cb8706090', guard: '7effffff7e7e3c18', move: '00c0e0f0feff7f00', luck: '18183cffff7e66c3', effect: '10183c767e7e3c18', gadget: '245aff99ffbd7e24' };
const glyph = (kind: string) => { const g = GLYPH[kind]!; let d = ''; for (let y = 0; y < 8; y++) { const row = parseInt(g.slice(y * 2, y * 2 + 2), 16); for (let x = 0; x < 8; x++) if (row & (128 >> x)) d += `M${x} ${y}h1v1h-1z`; } return `<svg viewBox="0 0 8 8" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="${d}"/></svg>`; };
type Place = 'gun0' | 'gun1' | 'vest' | 'shoes';

export class Ui {
  private found = 0; private toastT = 0; private sel: number | null = null;
  private map = $<HTMLCanvasElement>('map').getContext('2d')!; private mapAt = 0; private gunKey = '';
  onClose: () => void = () => {};
  private offers: Perk[] = []; private rerolls = 0; private chips = '';

  constructor(private game: Game) {
    $('bag').addEventListener('click', (e) => {
      const b = (e.target as HTMLElement).closest<HTMLElement>('[data-do]');
      if (b) this.act(b.dataset.do!, Number(b.dataset.id));
    });
    $('pick').addEventListener('click', (e) => {
      const b = (e.target as HTMLElement).closest<HTMLElement>('[data-perk],[data-re]');
      if (!b || performance.now() - this.pickAt < 350) return; // a thumb already on its way down must not choose
      if (b.dataset.re) { this.game.save.coins -= this.rerollCost(); this.rerolls++; this.offers = this.game.offers(); play('ui'); this.renderPick(); return; }
      this.game.take(PERK.get(b.dataset.perk!)!); play('power');
      if (this.game.save.picks > 0) this.showPick(); else { $('pick').hidden = true; this.onClose(); }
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
  better(it: Item) { return this.delta(it) > 0; }
  /** The one badge used everywhere: green up for an upgrade, grey for the rest. */
  private badge(it: Item) {
    const d = this.delta(it), fresh = !this.rival(it).item;
    return d > 0 ? `<em class="chip yes">▲${fresh ? 'NEW' : `${Math.min(d, 999)}%`}</em>` : `<em class="chip no">${d < 0 ? `▼${-d}%` : '='}</em>`;
  }

  loot(it: Item, scrapped: Item | null) {
    if (scrapped) this.toast(`Bag full: scrapped ${scrapped.name}`);
    if (scrapped === it) return;
    const d = this.delta(it), better = d > 0, r = this.rival(it).item, tag = $('found');
    // A weaker find never covers an upgrade that is still waiting for a tap.
    if (!better && tag.querySelector('.yes')) return;
    tag.innerHTML = better
      ? `<div class="tag yes"><div class="gain"><b>▲</b>${r ? `+${Math.min(d, 999)}%` : 'NEW'}</div><div class="what"><img src="${icon(it.slot, it.base)}" alt="" style="--c:${RARITY[it.rarity]!.color}"><div><strong>Upgrade</strong><b>${it.name}</b></div></div><button data-id="${it.id}">Equip</button></div>`
      : `<div class="tag no"><img src="${icon(it.slot, it.base)}" alt=""><span>${it.name}</span><span>Weaker</span></div>`;
    clearTimeout(this.found);
    this.found = window.setTimeout(() => { tag.innerHTML = ''; }, better ? 7000 : 1500);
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
    if (what === 'best') for (let n = 0; n < 6; n++) { const top = this.ups().sort((a, b) => this.delta(b) - this.delta(a))[0]; if (!top) break; this.equip(top.id); this.sel = top.id; }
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

  private ups() { return this.game.save.bag.filter((x) => this.delta(x) > 0); }

  get open() { return !$('bag').hidden || !$('pick').hidden; }
  show() { this.sel = this.ups().sort((a, b) => this.delta(b) - this.delta(a))[0]?.id ?? this.game.gun.id; $('found').innerHTML = ''; $('bag').hidden = false; this.render(); play('ui'); }
  private pickAt = 0;
  private rerollCost() { return Math.round(15 * Math.pow(1.15, this.game.save.floor - 1) * (1 + this.rerolls)); }
  showPick() {
    this.offers = this.game.offers(); this.rerolls = 0;
    if (!this.offers.length) { this.game.save.picks = 0; $('pick').hidden = true; this.onClose(); return; }
    this.pickAt = performance.now(); $('pick').hidden = false; this.renderPick();
  }
  private renderPick() {
    const s = this.game.save, cost = this.rerollCost();
    $('pick').innerHTML = `<header><h2>Pick a perk</h2><span class="coin">${s.coins}</span></header><p>Level ${s.level}${s.picks > 1 ? `. ${s.picks} to choose` : ''}</p>
      <div class="perks">${this.offers.map((p) => { const n = s.perks[p.id] ?? 0; return `<button data-perk="${p.id}" style="--c:${KIND_COLOR[p.kind]}"><i>${glyph(p.kind)}</i><span><b>${p.name}</b>${p.text}<u>${p.max > 1 ? Array.from({ length: p.max }, (_, i) => `<s class="${i < n ? 'on' : i === n ? 'next' : ''}"></s>`).join('') : p.rare ? 'Rare' : 'One only'}</u></span></button>`; }).join('')}</div>
      <footer><button data-re="1" ${s.coins < cost ? 'disabled' : ''}>Reroll for ${cost} coins</button></footer>`;
  }
  close() { $('bag').hidden = true; store(this.game.save); this.onClose(); }

  private cell(it: Item | null, name: string, worn: boolean) {
    if (!it) return `<button class="cell" disabled>${name}</button>`;
    return `<button class="cell${!worn ? (this.delta(it) > 0 ? ' better' : ' worse') : ''}${it.id === this.sel ? ' sel' : ''}" style="--c:${RARITY[it.rarity]!.color}" data-do="sel" data-id="${it.id}" aria-label="${it.name}"><img src="${icon(it.slot, it.base)}" alt="">${worn ? '' : this.badge(it)}${it.up ? `<u>+${it.up}</u>` : ''}</button>`;
  }
  private card(it: Item | undefined) {
    if (!it) return `<div class="card"><h4>Nothing selected</h4><p>Tap an item to see what it does.</p></div>`;
    const bag = this.game.save.bag.includes(it), rival = bag ? this.rival(it).item : null, d = this.delta(it), cost = upgradeCost(it);
    const line = (name: string, now: number, was: number | null, show: (v: number) => string) => {
      const up = was === null ? 0 : now - was, cls = Math.abs(up) < 1e-6 ? '' : up > 0 ? 'up' : 'down';
      return `<tr class="${cls}"><td>${name}</td><td>${was === null ? '' : show(was)}</td><td>${was === null ? '' : cls === 'up' ? '▲' : cls === 'down' ? '▼' : '='}</td><td>${show(now)}</td></tr>`;
    };
    const int = (v: number) => String(Math.round(v)), one = (v: number) => v.toFixed(1), pc = (v: number) => `${Math.round(v * 100)}%`;
    let table = '';
    if (it.slot === 'gun') {
      const g = gunStats(it), o = rival && gunStats(rival);
      table = line('Damage/s', g.dps, o && o.dps, int) + line('Per shot', g.dmg * g.pellets, o && o.dmg * o.pellets, int) + line('Shots/s', g.rate, o && o.rate, one) + line('Magazine', g.mag, o && o.mag, int);
    } else if (it.slot === 'vest') table = line('Health', vestHp(it), rival && vestHp(rival), int) + line('Armour', affix(it, 'armor'), rival && affix(rival, 'armor'), pc) + line('Healing/s', affix(it, 'regen'), rival && affix(rival, 'regen'), one);
    else table = line('Speed', shoeSpeed(it), rival && shoeSpeed(rival), pc) + line('Dash', affix(it, 'dash'), rival && affix(rival, 'dash'), pc) + line('Pickup', affix(it, 'magnet'), rival && affix(rival, 'magnet'), pc);
    const rows: string[] = [];
    if (it.element) rows.push(`<li><b>${ELEMENT[it.element].name}:</b> ${ELEMENT[it.element].text.toLowerCase()}</li>`);
    if (it.grail) rows.push(`<li><b>${GRAIL[it.grail].name}:</b> ${GRAIL[it.grail].text.toLowerCase()}</li>`);
    rows.push(...it.affixes.map((a) => `<li>${AFFIX[a.k].label(a.v)}</li>`));
    const verdict = !bag ? '<div class="verdict">Equipped</div>' : d > 0 ? `<div class="verdict yes">▲ ${rival ? `${d}% better` : 'Fills an empty slot'}</div>` : `<div class="verdict no">${d < 0 ? `▼ ${-d}% weaker` : 'About the same'}</div>`;
    return `<div class="card" style="--c:${RARITY[it.rarity]!.color}">${verdict}<h4>${it.name}${it.up ? ` +${it.up}` : ''}</h4><small>${RARITY[it.rarity]!.name}, floor ${it.ilvl}${rival ? `. Replaces ${rival.name}` : ''}</small>
      <div class="acts">${bag ? `<button class="${d > 0 ? 'yes' : ''}" data-do="equip" data-id="${it.id}">Equip</button>` : ''}<button data-do="up" data-id="${it.id}" ${it.up >= MAX_UPGRADE || this.game.save.coins < cost ? 'disabled' : ''}>${it.up >= MAX_UPGRADE ? 'Maxed' : `Improve ${cost}`}</button>${bag ? `<button data-do="scrap" data-id="${it.id}">Scrap +${scrapValue(it)}</button>` : ''}</div><table>${table}</table><ul>${rows.join('')}</ul></div>`;
  }
  private render() {
    const s = this.game.save, g = s.gear, junk = this.junk(), ups = this.ups().length, bag = [...s.bag].sort((a, b) => this.delta(b) - this.delta(a)), perks = Object.entries(s.perks);
    $('bag').innerHTML = `<header><h2>Bag</h2><span class="coin">${s.coins}</span><button data-do="mute">${isMuted() ? 'Sound off' : 'Sound on'}</button></header>
      <h3>Wearing</h3><div class="grid">${this.cell(g.guns[0], 'Gun', true)}${this.cell(g.guns[1], 'Gun', true)}${this.cell(g.vest, 'Vest', true)}${this.cell(g.shoes, 'Shoes', true)}</div>
      <h3>Carrying ${s.bag.length} of ${BAG_SIZE}${ups ? `. <b class="good">${ups} upgrade${ups > 1 ? 's' : ''}</b>` : ''}</h3><div class="grid pack">${Array.from({ length: BAG_SIZE }, (_, i) => this.cell(bag[i] ?? null, '', false)).join('')}</div>
      ${this.card(this.all().find((x) => x.id === this.sel))}
      ${perks.length ? `<h3>Perks</h3><ul class="owned">${perks.map(([id, n]) => { const p = PERK.get(id); return p ? `<li style="--c:${KIND_COLOR[p.kind]}"><i>${glyph(p.kind)}</i><span>${p.name}${n > 1 ? ` ×${n}` : ''}<small>${p.text}</small></span></li>` : ''; }).join('')}</ul>` : ''}
      <footer>${ups ? '<button class="yes" data-do="best">▲ Equip best</button>' : ''}<button data-do="junk" ${junk.length ? '' : 'disabled'}>Scrap ${junk.length} weaker</button><button class="go" data-do="close">Back to work</button></footer>`;
  }

  hud(now: number) {
    const g = this.game, me = g.me;
    $('hp').style.transform = `scaleX(${Math.max(0, me.hp / g.body.maxHp)})`;
    text($('hpText'), `${Math.ceil(me.hp)} / ${g.body.maxHp}`);
    text($('floor'), `Floor ${g.save.floor}, level ${g.save.level}`); text($('coins'), String(g.save.coins)); text($('bagCount'), `${g.save.bag.length}/${BAG_SIZE}`);
    $('xp').style.transform = `scaleX(${Math.min(1, g.save.xp / xpFor(g.save.level))})`;
    const ups = this.ups().length; $('bagUp').hidden = !ups; text($('bagUp'), `▲${ups}`);
    const on = POWER_IDS.filter((k) => g.has(k)), chips = on.join() + (g.guard > 0 ? 'g' : '');
    if (chips !== this.chips) { this.chips = chips; $('powers').innerHTML = on.map((k) => `<span data-p="${k}" style="--c:${POWERS[k].color}">${POWERS[k].name}<i></i></span>`).join(''); }
    for (const el of $('powers').children as unknown as HTMLElement[]) { const k = el.dataset.p as (typeof on)[number]; (el.lastElementChild as HTMLElement).style.transform = `scaleX(${Math.min(1, g.powers[k]! / (POWERS[k].time || 3))})`; }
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
    if (g.boss) text($('bossName'), BOSS[g.boss.kind]!.name);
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
      c.fillStyle = r.state === 'active' ? '#ff6b57' : end && r.seen ? '#63e08a' : r.kind === 'stock' && r.seen ? '#ffc530' : r.kind === 'vend' && r.seen ? '#ff6fb5' : r.kind === 'risk' && r.seen ? '#c58bff' : r.seen ? '#d9ceb4' : '#3c555c';
      for (let d = -3; d <= 3; d++) { const w = 3 - Math.abs(d); c.fillRect(Math.round(ox + pts[n]![0]) - w, Math.round(oy + pts[n]![1]) + d, w * 2 + 1, 1); }
    });
    if (Math.floor(now / 400) % 2) { const p = at(g.me.x, g.me.z); c.fillStyle = '#1c2529'; c.fillRect(Math.round(ox + p[0]) - 1, Math.round(oy + p[1]) - 1, 3, 3); c.fillStyle = '#fff'; c.fillRect(Math.round(ox + p[0]), Math.round(oy + p[1]), 1, 1); }
  }
}
