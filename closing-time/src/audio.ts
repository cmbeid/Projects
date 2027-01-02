/** Every sound is synthesised here: short effects, plus a loop of off-key mall muzak. */
type Wave = OscillatorType;
let ctx: AudioContext | null = null, out: GainNode, tone: BiquadFilterNode, noise: AudioBuffer;
let muted = false, timer = 0, nextNote = 0, step = 0, heat = 0;
const last = new Map<string, number>();

export function unlock() {
  try {
    if (!ctx) {
      ctx = new AudioContext();
      out = ctx.createGain(); out.gain.value = muted ? 0 : 0.5;
      const limit = ctx.createDynamicsCompressor();
      out.connect(limit).connect(ctx.destination);
      tone = ctx.createBiquadFilter(); tone.type = 'lowpass'; tone.frequency.value = 700; tone.connect(out);
      noise = ctx.createBuffer(1, ctx.sampleRate / 2, ctx.sampleRate);
      const d = noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    // Also brings sound back after iOS suspends it in the background.
    if (ctx.state !== 'running') void ctx.resume().catch(() => {});
    if (!timer) timer = window.setInterval(music, 90);
  } catch { /* no audio on this device; the game plays on silently */ }
}
export const sleep = () => { clearInterval(timer); timer = 0; void ctx?.suspend().catch(() => {}); };
export const isMuted = () => muted;
export function setMuted(v: boolean) { muted = v; if (ctx) out.gain.setTargetAtTime(v ? 0 : 0.5, ctx.currentTime, 0.02); }
/** 0 while browsing, 1 in a fight: opens the muzak up. */
export const setHeat = (v: number) => { heat = v; };

function osc(type: Wave, f0: number, f1: number, dur: number, vol: number, at = 0, dest: AudioNode = out) {
  if (!ctx) return;
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  o.connect(g).connect(dest); o.start(t); o.stop(t + dur);
}
function hiss(freq: number, dur: number, vol: number, at = 0, type: BiquadFilterType = 'bandpass', dest: AudioNode = out) {
  if (!ctx) return;
  const t = ctx.currentTime + at, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noise; f.type = type; f.frequency.value = freq;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  s.connect(f).connect(g).connect(dest); s.start(t, Math.random() * 0.2); s.stop(t + dur);
}

const FX: Record<string, (n: number) => void> = {
  stapler: () => { osc('square', 900, 180, 0.06, 0.16); hiss(2600, 0.05, 0.25); },
  receipt: () => { osc('square', 620 + Math.random() * 120, 300, 0.035, 0.09); hiss(4200, 0.03, 0.14); },
  popcorn: () => { hiss(700, 0.2, 0.6, 0, 'lowpass'); for (let i = 0; i < 4; i++) osc('triangle', 500 + Math.random() * 500, 200, 0.05, 0.16, i * 0.02); },
  scanner: () => { osc('sine', 1900, 1900, 0.07, 0.2); osc('sawtooth', 1400, 90, 0.16, 0.13); },
  gumball: () => osc('sine', 180, 520, 0.12, 0.4),
  hit: () => osc('square', 320, 160, 0.03, 0.06),
  crit: () => { osc('square', 880, 440, 0.06, 0.1); osc('square', 1320, 660, 0.05, 0.06, 0.02); },
  kill: () => { hiss(900, 0.16, 0.35); osc('sawtooth', 260, 50, 0.18, 0.16); },
  boom: () => { hiss(320, 0.45, 0.9, 0, 'lowpass'); osc('sine', 130, 35, 0.35, 0.5); },
  hurt: () => { osc('sawtooth', 220, 70, 0.2, 0.28); hiss(500, 0.12, 0.3); },
  dash: () => hiss(1400, 0.16, 0.35),
  reload: () => { osc('square', 240, 240, 0.03, 0.1); osc('square', 420, 420, 0.04, 0.12, 0.09); },
  coin: () => { osc('square', 1180, 1180, 0.04, 0.06); osc('square', 1760, 1760, 0.08, 0.06, 0.04); },
  heal: () => [520, 660, 780].forEach((f, i) => osc('triangle', f, f, 0.12, 0.2, i * 0.06)),
  loot: (n) => [0, 4, 7, 12, 16].slice(0, n + 2).forEach((s, i) => osc(n > 2 ? 'square' : 'triangle', 440 * 2 ** (s / 12), 440 * 2 ** (s / 12), 0.2, n > 2 ? 0.1 : 0.2, i * 0.07)),
  tell: () => osc('square', 190, 380, 0.25, 0.1),
  shot: () => osc('triangle', 480, 200, 0.09, 0.14),
  shutter: () => { for (let i = 0; i < 5; i++) hiss(500 + i * 60, 0.06, 0.35, i * 0.05); osc('square', 90, 60, 0.2, 0.16, 0.24); },
  clear: () => [0, 4, 7, 11, 14].forEach((s, i) => osc('triangle', 523 * 2 ** (s / 12), 523 * 2 ** (s / 12), 0.3, 0.2, i * 0.08)),
  lift: () => { osc('sine', 880, 880, 0.5, 0.25); osc('sine', 660, 660, 0.7, 0.25, 0.3); },
  level: () => [0, 4, 7, 12, 16, 19].forEach((s, i) => osc('square', 392 * 2 ** (s / 12), 392 * 2 ** (s / 12), 0.16, 0.09, i * 0.06)),
  power: () => { osc('square', 300, 1200, 0.28, 0.1); osc('triangle', 600, 1800, 0.3, 0.2, 0.05); },
  clang: () => { osc('square', 1500, 1300, 0.05, 0.07); hiss(5000, 0.05, 0.15); },
  ui: () => osc('triangle', 700, 900, 0.05, 0.14),
  dead: () => [392, 370, 349, 262].forEach((f, i) => osc('triangle', f, f * 0.97, 0.4, 0.25, i * 0.28)),
};
export function play(name: keyof typeof FX & string, n = 0) {
  if (!ctx || muted || ctx.state !== 'running') return;
  const t = ctx.currentTime;
  if (t - (last.get(name) ?? -1) < 0.035) return; // a shotgun blast is one sound, not seven
  last.set(name, t);
  FX[name]!(n);
}

// Four bars of bossa-flavoured sevenths, played slightly flat.
const CHORDS = [[48, 64, 67, 71], [45, 60, 64, 67], [50, 60, 65, 69], [43, 59, 65, 69]];
const LEAD = [76, 0, 0, 79, 0, 74, 0, 0, 72, 0, 0, 76, 0, 0, 71, 0];
function music() {
  if (!ctx || ctx.state !== 'running' || muted) return;
  const now = ctx.currentTime;
  if (nextNote < now - 0.5) nextNote = now + 0.05;
  tone.frequency.setTargetAtTime(600 + heat * 2600, now, 0.5);
  const hz = (m: number) => 440 * 2 ** ((m - 69.18) / 12);
  while (nextNote < now + 0.2) {
    const at = nextNote - now, s = step % 16, ch = CHORDS[Math.floor(step / 16) % 4]!;
    if (s === 0 || s === 6 || s === 8 || s === 14) osc('triangle', hz(ch[0]! - (s === 6 || s === 14 ? 5 : 0)), hz(ch[0]!), 0.28, 0.3, at, tone);
    if (s === 2 || s === 5 || s === 8 || s === 11) for (const n of ch.slice(1)) osc('triangle', hz(n), hz(n), 0.22, 0.07, at, tone);
    const l = LEAD[(s + (step & 32 ? 5 : 0)) % 16]!;
    if (l && step % 64 > 15) osc('sine', hz(l), hz(l - 0.1), 0.4, 0.09, at, tone);
    if (heat > 0.5) { if (s % 4 === 0) osc('sine', 120, 42, 0.13, 0.4, at); if (s % 2) hiss(7000, 0.03, 0.07, at, 'highpass'); }
    nextNote += 0.135; step++;
  }
}
