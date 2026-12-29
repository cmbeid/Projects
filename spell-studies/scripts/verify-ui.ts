/** Plays the built game in a phone-sized browser. `npm run build && npm run verify [-- shotsDir savesDir]` */
import { existsSync, readFileSync } from 'node:fs';
import { chromium, type Page } from 'playwright';
import { preview } from 'vite';
const [shots, saves] = process.argv.slice(2);
const server = await preview({ build: { outDir: process.env['DIST'] ?? 'dist' }, preview: { port: 4179 }, logLevel: 'silent' }), url = 'http://localhost:4179/?test';
const browser = await chromium.launch({ ...(process.env['CHROMIUM'] ? { executablePath: process.env['CHROMIUM'] } : {}), args: ['--autoplay-policy=no-user-gesture-required'] });
let bad = 0; const errors: string[] = [];
const ok = (name: string, x: unknown) => { console.log(`${x ? 'ok  ' : 'FAIL'} ${name}`); if (!x) bad++; };
const shot = async (p: Page, n: string) => { if (shots) await p.screenshot({ path: `${shots}/${n}.png` }); };
async function open(w: number, h: number, save?: string, ago = 0) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const p = await ctx.newPage(); p.setDefaultTimeout(6000);
  p.on('pageerror', (e) => errors.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  p.on('requestfailed', (r) => errors.push('request ' + r.url()));
  if (save) await p.addInitScript(([s, ago]) => { if (!localStorage.getItem('spell-studies')) { const x = JSON.parse(s as string); x.clock = Date.now() - Number(ago) * 1000; localStorage.setItem('spell-studies', JSON.stringify(x)); } }, [save, ago]);
  await p.goto(url); await p.waitForTimeout(500); return p;
}
const fits = (p: Page) => p.evaluate(() => { const w = innerWidth; return [...document.querySelectorAll<HTMLElement>('.page *, .bars .gauge, .tabs *, .card *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > w + 1 || r.left < -1); }).map((e) => e.className).slice(0, 4); });
const small = (p: Page) => p.evaluate(() => [...document.querySelectorAll<HTMLElement>('button')].filter((b) => { const r = b.getBoundingClientRect(); return r.width > 0 && (r.height < 34 || r.width < 36); }).map((b) => b.className + ':' + b.textContent).slice(0, 5));
const closeAll = async (p: Page) => { for (let i = 0; i < 12 && await p.locator('.veil').count(); i++) { await p.waitForTimeout(420); await p.locator('.close').last().tap(); } };

async function fresh() {
  const p = await open(360, 640);
  ok('opening story shows', await p.getByRole('dialog', { name: 'The key' }).isVisible()); await shot(p, '01-start');
  await closeAll(p);
  for (let i = 0; i < 14; i++) { await p.locator('.tap.mana').tap(); await p.locator('.tap.coin').tap(); }
  await p.locator('.row', { hasText: 'Mana Well' }).getByRole('button', { name: 'Build', exact: true }).tap();
  ok('built a well by tapping', await p.evaluate(() => (window as any).spellStudies.app.g.s.b.well) === 1);
  await shot(p, '02-academy');
  await p.locator('.tab', { hasText: 'Study' }).tap(); await p.locator('.school', { hasText: 'Ember' }).getByRole('button', { name: 'Study' }).tap(); await p.waitForTimeout(300); await closeAll(p);
  await p.locator('.tab', { hasText: 'Academy' }).tap(); for (let i = 0; i < 45; i++) await p.locator('.tap.mana').tap(); for (let i = 0; i < 25 && await p.evaluate(() => !(window as any).spellStudies.app.g.s.lvl.ember); i++) { await p.waitForTimeout(1000); await p.locator('.tap.mana').tap({ timeout: 500 }).catch(() => closeAll(p)); } await closeAll(p);
  const lv = await p.evaluate(() => (window as any).spellStudies.app.g.s.lvl.ember ?? 0); ok(`Ember reached a level by play (${lv})`, lv >= 1);
  ok('spells tab appeared', await p.locator('.tab', { hasText: 'Spells' }).isVisible());
  ok('sound is running', await p.evaluate(() => { const a = (window as any).spellStudies.audioState(); return a.state === 'running' && a.layers === 1; }));
  await p.locator('.row', { hasText: 'Mana Well' }).locator('.art').tap(); ok('reading a building leaves a margin note', await p.locator('.margin').isVisible()); await shot(p, '03-note'); await closeAll(p);
  await p.evaluate(() => dispatchEvent(new Event('pagehide'))); await p.reload(); await p.waitForTimeout(400);
  ok('progress survives a reload', await p.evaluate(() => (window as any).spellStudies.app.g.s.b.well) === 1);
  ok('nothing runs off a 360 px screen', (await fits(p)).length === 0);
}
async function later(name: string, w: number, h: number) {
  const f = `${saves}/${name}.json`; if (!saves || !existsSync(f)) return;
  const p = await open(w, h, readFileSync(f, 'utf8')); await closeAll(p); const tag = `${name}-${w}`;
  for (const t of ['Academy', 'Study', 'Spells', 'Items', 'Explore']) {
    await p.locator('.tab', { hasText: t }).tap(); await p.waitForTimeout(150); await closeAll(p); await shot(p, `${tag}-${t}`);
    ok(`${tag} ${t} fits`, (await fits(p)).length === 0 || (console.log(await fits(p)), false)); const s = await small(p); ok(`${tag} ${t} buttons are big enough`, s.length === 0 || (console.log(s), false));
  }
  await p.locator('.tab', { hasText: 'Spells' }).tap(); await p.locator('.seg .btn', { hasText: 'Battle' }).tap(); await shot(p, `${tag}-Battle`);
  await p.locator('.tab', { hasText: 'Explore' }).tap(); await p.locator('.area').first().tap(); await p.locator('.card .btn.go').tap(); await p.waitForTimeout(1500); await closeAll(p);
  ok(`${tag} a fight is under way`, await p.locator('.fight').isVisible()); await shot(p, `${tag}-Fight`);
  await p.evaluate((n) => { const a = (window as any).spellStudies.app, g = a.g, area = g.s.cleared[n] ? n : 'quad'; g.explore(area); g.s.explore.room = 8; const x = g.meet(area, 8, g.stats().hp * 50); g.s.explore = x; x.ehp = x.emax = 1e30; a.refresh(true); }, name); await p.waitForTimeout(1100); await shot(p, `${tag}-Guardian`);
  await p.evaluate(() => (window as any).spellStudies.app.g.leave());
  for (const b of ['Register and journal', 'Retirement', 'Settings']) { await closeAll(p); await p.getByRole('button', { name: b }).tap(); await p.waitForTimeout(120); await shot(p, `${tag}-${b.split(' ')[0]}`); ok(`${tag} ${b} fits`, (await fits(p)).length === 0); }
  await p.getByRole('button', { name: 'Copy my save' }).tap(); await p.waitForTimeout(100); const text = await p.locator('textarea').inputValue(); ok(`${tag} save can be exported`, text.startsWith('SS1.'));
  const lp = p.getByRole('button', { name: /Load pasted|Replaces/ }); await p.locator('textarea').fill('nonsense'); await lp.tap(); await lp.tap(); ok(`${tag} a bad save is refused`, await p.getByText('not a Spell Studies save').isVisible());
  await p.locator('textarea').fill(text); await lp.tap(); await lp.tap(); ok(`${tag} a good save loads`, await p.locator('.veil').count() === 0);
  await p.getByRole('button', { name: 'Retirement' }).tap(); await p.locator('.card .btn.big').tap(); const life = await p.evaluate(() => (window as any).spellStudies.app.g.s.life); await p.locator('.pick', { hasText: 'Tide' }).tap(); await p.waitForTimeout(1300);
  ok(`${tag} retiring starts the next life`, await p.evaluate(() => (window as any).spellStudies.app.g.s.life) === life + 1); await shot(p, `${tag}-Tenure`);
  if (name === 'door') { await p.evaluate(() => { const a = (window as any).spellStudies.app; a.back(true); a.openEndings(); }); await shot(p, 'ending-choice'); await p.locator('.card .btn', { hasText: 'Hold the door' }).tap(); await p.waitForTimeout(200); ok('an ending plays', await p.getByRole('dialog', { name: 'The Closed Gate' }).isVisible()); await shot(p, 'ending'); }
}
async function away() {
  const f = `${saves}/rookery.json`; if (!saves || !existsSync(f)) return;
  const s = JSON.parse(readFileSync(f, 'utf8')); s.set.text = 1.35; s.set.contrast = true; s.set.calm = true; s.clock = 1; s.b.vault = (s.b.vault ?? 0) + 20;
  const p = await open(360, 740, JSON.stringify(s), 7200);
  ok('two hours away are paid out', await p.getByText('2h 0m went by').isVisible()); await shot(p, 'away'); await closeAll(p);
  for (const t of ['Academy', 'Study', 'Spells', 'Items', 'Explore']) { await p.locator('.tab', { hasText: t }).tap(); await p.waitForTimeout(150); await closeAll(p); await shot(p, `big-${t}`); const w = await fits(p); ok(`largest text fits: ${t}`, w.length === 0 || (console.log(w), false)); }
  for (const n of ['Retirement', 'Settings', 'Register and journal']) { await p.getByRole('button', { name: n }).tap(); await p.waitForTimeout(100); const w = await fits(p); ok(`largest text fits: ${n}`, w.length === 0 || (console.log(w), false)); await shot(p, `big-${n.split(' ')[0]}`); await closeAll(p); }
}
await Promise.all([fresh(), away(), later('rookery', 360, 640), later('door', 412, 915)]);
ok('no errors in the console', errors.length === 0); if (errors.length) console.log([...new Set(errors)].slice(0, 6));
await browser.close(); await server.close(); console.log(bad ? `${bad} failed` : 'all good'); process.exit(bad ? 1 : 0);
