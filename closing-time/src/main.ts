import '@fontsource/jersey-10';
import './style.css';
import { play, setMuted, sleep, unlock } from './audio';
import { Game } from './game';
import { Input } from './input';
import { PixelView } from './pixel';
import { EVENTS, isBossFloor } from './level';
import { fresh, load, store } from './save';
import { Ui } from './ui';

const $ = <E extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as E;
const overlay = $<HTMLCanvasElement>('overlay'), input = new Input($('zone'), $('deck'));

function boot() {
  let view: PixelView;
  try { view = new PixelView($<HTMLCanvasElement>('scene'), overlay, $('view')); } catch {
    $('title').querySelector('p')!.textContent = 'This browser cannot start WebGL 2, which the game needs. Try an up-to-date Chrome, Safari or Firefox.';
    return;
  }
  const saved = load();
  let ui: Ui;
  const game = new Game(view, overlay.getContext('2d')!, input, saved ?? fresh(), {
    loot: (i, s) => ui.loot(i, s), toast: (s) => ui.toast(s), better: (i) => ui?.better(i) ?? false,
    pick: () => { input.enabled = false; input.release(); ui.showPick(); },
    dead: () => {
      input.enabled = false; input.release();
      setTimeout(() => { if (!game.me.dead) return; $('overText').textContent = `Floor ${game.save.floor}. You keep your gear, but a quarter of your coins went to the cleaning bill.`; $('over').hidden = false; }, 1100);
    },
    floor: (n) => { const w = $('wipe'); w.classList.add('on'); requestAnimationFrame(() => requestAnimationFrame(() => w.classList.remove('on'))); if (game.running) ui.toast(EVENTS[game.level.event] || (isBossFloor(n) ? `Floor ${n}: something big is here` : `Floor ${n}`)); },
  });
  ui = new Ui(game);
  setMuted(game.save.muted);
  game.enter(game.save.floor);

  const play_ = () => { game.running = true; input.enabled = true; $('title').hidden = $('over').hidden = true; $('hud').hidden = $('deck').hidden = false; input.layout(); };
  const start = (again: boolean) => {
    unlock();
    if (!again) { game.save = fresh(); game.slot = 0; store(game.save); game.refit(); }
    game.running = true; game.revive(); play_(); play('lift');
  };
  const acts = $('titleActs'), button = (label: string, cls: string, fn: () => void) => { const b = document.createElement('button'); b.textContent = label; b.className = cls; b.onclick = fn; acts.append(b); };
  if (saved) { button(`Continue on floor ${saved.floor}`, 'go', () => start(true)); button('New game', '', () => start(false)); } else button('Start shift', 'go', () => start(false));
  $('again').onclick = () => { game.revive(); play_(); };
  const openBag = () => { if (!ui.open) { input.enabled = false; input.release(); ui.show(); } };
  ui.onClose = () => { if (!game.me.dead) input.enabled = true; };
  $('bagBtn').onclick = $('overBag').onclick = openBag;
  // pointerdown, not click: a second finger lands while the first is steering.
  const tap = (id: string, fn: () => void) => $(id).addEventListener('pointerdown', (e) => { e.preventDefault(); if (input.enabled) fn(); });
  tap('dashBtn', () => { input.dash = true; }); tap('gunBtn', () => { input.swap = true; });

  for (const t of ['pointerup', 'keydown'] as const) addEventListener(t, () => { if (!document.hidden && game.running) unlock(); });
  // iOS ignores user-scalable=no.
  for (const t of ['gesturestart', 'dblclick'] as const) document.addEventListener(t, (e) => e.preventDefault());
  new ResizeObserver(() => { view.resize(); input.layout(); }).observe($('view'));

  let last = 0, raf = 0, slow = 0, measured = 0, tier = 0;
  const frame = (now: number) => {
    raf = requestAnimationFrame(frame);
    // 60 is plenty for chunky pixels, and capping a 120 Hz phone there saves its battery.
    if (now - last < 15) return;
    const dt = last ? (now - last) / 1000 : 0.016;
    last = now;
    if (input.bag) { input.bag = false; if (!$('pick').hidden) return; if (ui.open) ui.close(); else if (game.running && !game.me.dead) openBag(); }
    if (ui.open) return; // the bag pauses the game and the GPU
    game.update(dt); game.draw(Math.min(dt, 0.05));
    if (game.running) ui.hud(now);
    // Two bad seconds in a row: halve the shadow map, then draw shadows only every third frame.
    if (dt < 0.25) { measured++; if (dt > 0.024) slow++; }
    if (measured >= 120) { if (slow > 70 && tier < 2) { tier++; if (tier === 1) game.lowShadows(); else view.gl.shadowMap.autoUpdate = false; } measured = slow = 0; }
    if (tier === 2 && measured % 3 === 0) view.gl.shadowMap.needsUpdate = true;
  };
  raf = requestAnimationFrame(frame);
  document.addEventListener('visibilitychange', () => {
    cancelAnimationFrame(raf);
    if (document.hidden) { store(game.save); sleep(); input.release(); } else { last = 0; raf = requestAnimationFrame(frame); if (game.running) unlock(); }
  });
  if (import.meta.env.DEV || location.hash === '#debug') Object.assign(window, { game, view, input });
}
boot();
