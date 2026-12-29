/** Music and effects. Files are fetched once, decoded, and looped without a gap. */
type Track = 'academy' | 'grounds' | 'heights' | 'depths' | 'boss' | 'door' | 'ending';
let ctx: AudioContext | null = null;
let musicBus: GainNode, sfxBus: GainNode;
const bufs = new Map<string, Promise<AudioBuffer | null>>();
let want: Track = 'academy', playing: Track | null = null, layer = 0, vol = { music: 0.6, sfx: 0.7 };
let current: { track: Track; gain: GainNode; srcs: AudioBufferSourceNode[]; upper: GainNode | null }[] = [];
const last = new Map<string, number>();

const load = (name: string) => {
  let p = bufs.get(name);
  if (!p) {
    p = fetch(`./audio/${name}.ogg`).then((r) => r.arrayBuffer()).then((b) => ctx!.decodeAudioData(b)).catch(() => null);
    bufs.set(name, p);
  }
  return p;
};
/** Browsers only allow sound after a touch, so this is called from the first one. */
export function wake() {
  if (!ctx) {
    ctx = new AudioContext({ latencyHint: 'playback' });
    musicBus = ctx.createGain(); sfxBus = ctx.createGain();
    const lim = ctx.createDynamicsCompressor();
    musicBus.connect(lim); sfxBus.connect(lim); lim.connect(ctx.destination);
    volumes(vol.music, vol.sfx);
    void change();
  }
  if (ctx.state === 'suspended' && !document.hidden) void ctx.resume();
}
export function volumes(music: number, sfx: number) {
  vol = { music, sfx };
  if (ctx) { musicBus.gain.setTargetAtTime(music ** 1.5, ctx.currentTime, 0.05); sfxBus.gain.setTargetAtTime(sfx ** 1.5, ctx.currentTime, 0.05); }
}
export function sleep(on: boolean) { if (ctx) void (on ? ctx.suspend() : ctx.resume()); }
/** `level` (0-1) fades in the academy's second layer as the buildings go up. */
export function music(track: Track, level = 0) {
  layer = level;
  if (ctx) for (const c of current) if (c.upper && c.track === playing) c.upper.gain.setTargetAtTime(level, ctx.currentTime, 2);
  if (track !== want) { want = track; if (ctx) void change(); }
}
async function change() {
  const track = want;
  if (!ctx || playing === track) return;
  playing = track;
  const a = await load(track), b = track === 'academy' ? await load('academy_b') : null;
  if (playing !== track || !a) return;
  const now = ctx.currentTime;
  for (const old of current) { old.gain.gain.setTargetAtTime(0, now, 0.7); for (const s of old.srcs) s.stop(now + 4); }
  const gain = ctx.createGain(); gain.gain.value = 0; gain.gain.setTargetAtTime(1, now, track === 'boss' ? 0.3 : 1.2); gain.connect(musicBus);
  const srcs: AudioBufferSourceNode[] = [];
  let upper: GainNode | null = null;
  for (const buf of [a, b]) {
    if (!buf) continue;
    const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true;
    if (buf === b) { upper = ctx.createGain(); upper.gain.value = layer; s.connect(upper).connect(gain); } else s.connect(gain);
    s.start(now + 0.05); srcs.push(s);
  }
  current = [{ track, gain, srcs, upper }];
}
export async function sfx(name: string, gain = 1, minGap = 0.05) {
  if (!ctx || ctx.state !== 'running' || vol.sfx <= 0) return;
  if (ctx.currentTime - (last.get(name) ?? -9) < minGap) return;
  last.set(name, ctx.currentTime);
  const buf = await load(`fx_${name}`);
  if (!buf) return;
  const s = ctx.createBufferSource(), g = ctx.createGain();
  s.buffer = buf; s.playbackRate.value = 0.96 + Math.random() * 0.08; g.gain.value = gain;
  s.connect(g).connect(sfxBus); s.start();
}
export const audioState = () => ({ state: ctx?.state ?? 'none', playing, layers: current.length, loaded: bufs.size });
