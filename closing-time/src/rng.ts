/** Small seeded generator (mulberry32), so levels and loot are reproducible in tests. */
export class Rng {
  private s: number;
  constructor(seed: number) { this.s = seed >>> 0; }
  next(): number {
    this.s = (this.s + 0x6d2b79f5) >>> 0;
    let t = this.s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  range(a: number, b: number) { return a + (b - a) * this.next(); }
  /** Integer in [a, b], both ends included. */
  int(a: number, b: number) { return a + Math.floor(this.next() * (b - a + 1)); }
  chance(p: number) { return this.next() < p; }
  pick<V>(list: readonly V[]): V { return list[Math.floor(this.next() * list.length)]!; }
  weighted(weights: readonly number[]): number {
    let roll = this.next() * weights.reduce((a, b) => a + b, 0);
    for (let i = 0; i < weights.length; i++) if ((roll -= weights[i]!) < 0) return i;
    return weights.length - 1;
  }
}
