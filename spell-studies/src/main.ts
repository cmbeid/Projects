import '@fontsource/jersey-15/latin-400.css';
import '@fontsource/alegreya-sans/latin-400.css';
import '@fontsource/alegreya-sans/latin-400-italic.css';
import '@fontsource/alegreya-sans/latin-700.css';
import './ui/style.css';
import { App as Native } from '@capacitor/app';
import { Capacitor } from '@capacitor/core';
import { audioState, sleep, wake } from './audio/audio';
import { Game } from './game/engine';
import { load, save } from './game/save';
import { newState } from './game/state';
import { App } from './ui/app';

const old = load();
const game = new Game(old ?? newState(Date.now()));
const app = new App(document.getElementById('app')!, game);
const STEP = 0.1;
let last = Date.now(), beat = 0, ui = 0, frame = performance.now(), hidden = false;

/** Turns a gap in time into progress, however long it was. */
function catchUp() {
  const now = Date.now(), gap = Math.max(0, (now - last) / 1000);
  last = now;
  app.g.s.clock = now;
  if (gap > 20) { const r = app.g.away(gap); app.g.notes = app.g.notes.filter((n) => n.t === 'secret' || n.t === 'journal'); app.welcome(r); }
  else for (let t = gap; t > 0; t -= STEP) app.g.tick(Math.min(t, STEP));
}
if (old) { last = old.clock || Date.now(); catchUp(); } else app.story('start');

setInterval(() => {
  if (hidden) return;
  catchUp();
  if (app.g.notes.length) { app.handle(app.g.notes); app.g.notes = []; }
  if (++ui % 2 === 0) app.refresh();
  if (++beat >= 150) { beat = 0; save(app.g.s); }
}, STEP * 1000);
function draw(now: number) {
  requestAnimationFrame(draw);
  if (now - frame < 45) return; // about 20 pictures a second suits the pixels and the battery
  app.scene.draw(Math.min(0.2, (now - frame) / 1000)); frame = now;
}
requestAnimationFrame(draw);

function hide(on: boolean) { if (on === hidden) return; hidden = on; if (on) save(app.g.s); sleep(on); }
document.addEventListener('visibilitychange', () => hide(document.hidden));
addEventListener('pagehide', () => save(app.g.s));
for (const e of ['pointerdown', 'keydown']) addEventListener(e, wake, { passive: true });
addEventListener('keydown', (e) => { if (e.key === 'Escape') app.back(); });
addEventListener('contextmenu', (e) => { if (!(e.target instanceof HTMLTextAreaElement)) e.preventDefault(); });
if (Capacitor.isNativePlatform()) {
  void Native.addListener('backButton', () => { if (!app.hardBack()) { save(app.g.s); void Native.minimizeApp(); } });
  void Native.addListener('appStateChange', ({ isActive }) => hide(!isActive));
}
// For the interface test only; it changes nothing by itself.
if (new URLSearchParams(location.search).has('test')) Object.assign(window, { spellStudies: { app, audioState } });
