# Closing Time

A proof of concept for an isometric, pixel-style looter shooter, built with three.js for phones held upright.

You are the last employee in a dead shopping mall. The floor buffers, mannequins, trolleys and vending machines
have gone rogue. Clear each shop, grab what falls out, ride the lift to the next floor. Every third floor is the
arcade, where the Claw waits.

```bash
npm install
npm run dev      # served on your network too, so you can open it on a phone
npm test
npm run build
```

## Playing

| | Touch | Keyboard and mouse |
| --- | --- | --- |
| Move | Left stick | WASD or arrows |
| Aim and fire | Right stick; let go and the gun finds its own targets | Hold the mouse button |
| Dash (brief invulnerability) | Dash button, or tap the right stick | Space |
| Swap gun | Tap the gun | Q |
| Bag (pauses) | Bag button | B |

The controls sit in a deck below the scene, so thumbs never cover the action. One-handed play works: auto-aim fires at the nearest target in sight.

## What is in it

- **Floors** laid out at random: six room shapes, eight interiors (aisles, conveyor belts, fountains, gas canisters and more),
  loops, side rooms for crates and vending, optional Staff Only fights, and events such as Lights Out or Black Friday.
- **17 enemies**, three of them bosses that take turns every third floor. Elites come as bulky, swift or volatile.
- **Loot**: five gun types, vests and shoes in five rarities, with random bonuses, three elements and three Grail effects.
  Anything better than what you wear is green with an up arrow, on the ground, in the pickup banner and in the bag.
- **44 perks**, most of which stack. Pick one of three on each level up, once the shop is clear. They survive death.
- **14 powerups** that drop mid-fight, and vending machines to spend coins on.
- Progress is saved in the browser.

## How it stays fast on a phone

- **Tiny frame.** The scene renders at about 200 pixels wide and CSS scales it up in whole device pixels. That is the pixel
  look, and it also means the GPU fills around 3% of a modern phone's screen pixels.
- **One outline pass.** Depth is linear in an orthographic view, so its second derivative is zero on flat faces. `pixel.ts`
  gets outlines and lit edges from the depth buffer alone, with no normal pass.
- **Steady pixels.** The camera moves in whole chunky pixels and a CSS transform carries the remainder, so nothing shimmers.
- **Few draw calls.** A level is one mesh. Enemies, shots, sparks and loot are instanced and refilled each frame (`pool.ts`).
- **Battery.** Capped at 60 frames a second, stops drawing while the bag is open or the tab is hidden, and steps shadows down
  if the phone cannot keep up.

All models, icons, signs, sounds and music are made in code. The only outside asset is the Jersey 10 font (SIL Open Font License).

`rng.ts`, `loot.ts`, `perks.ts` and `level.ts` are plain logic with tests. Add `#debug` to the address to reach `game`, `view` and `input`
from the console.

## Not here yet

Story, a prestige or difficulty ladder for very long runs, and offline install.
