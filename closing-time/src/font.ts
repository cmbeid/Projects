/** A 3x5 pixel alphabet for shop signs and damage numbers. Each digit is one row, as three bits. */
const G: Record<string, string> = {
  A: '25755', B: '65656', C: '34443', D: '65556', E: '74647', F: '74644', G: '34553', H: '55755', I: '72227', J: '11152', K: '55655', L: '44447', M: '57755', N: '65555', O: '25552',
  P: '65644', Q: '25563', R: '65655', S: '34216', T: '72222', U: '55557', V: '55552', W: '55775', X: '55255', Y: '55222', Z: '71247',
  0: '75557', 1: '26227', 2: '71747', 3: '71317', 4: '55711', 5: '74717', 6: '74757', 7: '71122', 8: '75757', 9: '75717', '!': '22202', '+': '02720', '-': '00700', '%': '51245', '&': '25253', "'": '22000',
};
export const textWidth = (s: string) => s.length * 4 - 1;
export function drawText(g: CanvasRenderingContext2D, s: string, x: number, y: number, color: string, outline?: string) {
  x = Math.round(x); y = Math.round(y);
  const pass = (ox: number, oy: number) => {
    for (let i = 0; i < s.length; i++) {
      const rows = G[s[i]!];
      if (!rows) continue;
      for (let r = 0; r < 5; r++) for (let b = 0; b < 3; b++) {
        if (+rows[r]! & (4 >> b)) g.fillRect(x + i * 4 + b + ox, y + r + oy, 1, 1);
      }
    }
  };
  if (outline) { g.fillStyle = outline; pass(1, 0); pass(-1, 0); pass(0, 1); pass(0, -1); }
  g.fillStyle = color; pass(0, 0);
}
