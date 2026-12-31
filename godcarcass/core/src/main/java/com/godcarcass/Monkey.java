package com.godcarcass;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.Input;
import java.util.EnumMap;
import java.util.Random;

/** Pokes at everything, badly, for hours of game time. Looks for crashes and for items that go missing. Desktop only. */
public class Monkey extends Godcarcass {
    private final Random r;
    private final int minutes;
    private float fromX, fromY, toX, toY;
    private int phase, taps;
    private String was = "";
    private final EnumMap<Screen, Integer> where = new EnumMap<>(Screen.class);

    public Monkey(long seed, int minutes) { r = new Random(seed); this.minutes = minutes; }

    @Override public void create() {
        super.create();
        while (loading) step(.016f);
    }

    @Override public void render() {
        long t0 = System.nanoTime();
        int w = Gdx.graphics.getBackBufferWidth(), h = Gdx.graphics.getBackBufferHeight();
        for (int i = 0; i < minutes * 60 * 20; i++) {
            if (i % 4000 == 0) System.out.printf("monkey: frame %d, %.0f s, %s zone %d%n", i, (System.nanoTime() - t0) / 1e9, screen, save.zone);
            if (i % 4000 == 2000) {        // hand it progress it would never earn, so it sees the rest of the game
                int k = i / 4000;
                save.gold += 1e5 * Math.pow(30, k);
                save.marrow += 1e4;
                save.ichor += 40;
                save.level += 8;
                save.talentPoints += 8;
                save.up[Defs.U_AUTO] = 1;
                save.auto = true;
                save.bossKills[0] = Math.max(1, save.bossKills[0]);
                save.unlocked = Math.max(save.unlocked, Math.min(6, 2 + k));
                save.zone = r.nextInt(save.unlocked);
                for (int z = 0; z < 6; z++) save.bossThisLife[z] |= z <= k;
                for (int j = 0; j < 12; j++) { Item q = Item.gear(r, 14 * k + 14, 3 + r.nextInt(3)); if (q.score() > Meta.wornScore(save, q.gear().slot())) save.worn[q.gear().slot().ordinal()] = q; }
            }
            if (screen == Screen.RUN && run.haul == null && run.run.phase == Run.Phase.FIGHT && r.nextInt(5) > 0) { step(.05f); check(); continue; }
            switch (phase) {
                case 0 -> { fromX = r.nextFloat() * w; fromY = r.nextFloat() * h; toX = r.nextInt(3) == 0 ? r.nextFloat() * w : fromX; toY = toX == fromX ? fromY : r.nextFloat() * h; ui.touchDown((int) fromX, (int) fromY, 0, 0); }
                case 1 -> ui.touchDragged((int) (fromX + toX) / 2, (int) (fromY + toY) / 2, 0);
                case 2 -> { ui.touchDragged((int) toX, (int) toY, 0); if (r.nextInt(4) == 0) { ui.touchDown(5, 5, 1, 0); ui.touchUp(5, 5, 1, 0); } }
                default -> { ui.touchUp((int) toX, (int) toY, 0, 0); taps++; }
            }
            phase = (phase + 1) % 4;
            if (r.nextInt(900) == 0 && !(screen == Screen.CAMP && camp.modal == null && camp.tab == 0) && screen != Screen.TITLE) ui.keyDown(Input.Keys.BACK);
            step(.05f);
            check();
        }
        System.out.printf("monkey: %d taps, %d descents, %d deaths, best %s, gold %s, stash %d, beat %d, seen %s, %.1f ms a frame%n", taps, save.runs, save.deaths, java.util.Arrays.toString(save.best), Defs.num(save.goldEver), save.stash.size(), save.beat, where, (System.nanoTime() - t0) / 1e6 / (minutes * 1200.));
        Gdx.app.exit();
    }

    private void check() {
        where.merge(screen, 1, Integer::sum);
        if (save.gold < 0 || save.marrow < 0 || save.ichor < 0 || Double.isNaN(save.gold) || save.talentPoints < 0) throw new IllegalStateException("impossible purse");
        if (save.stash.size() > Meta.STASH + 1) throw new IllegalStateException("overfull stash");
        if (screen != Screen.RUN || run.run == null || run.haul != null) return;
        Bag b = run.run.bag;
        for (Item i : b.items) if (run.drag == null && !b.fits(i, i.x, i.y)) {
            StringBuilder q = new StringBuilder("overlap at frame phase " + phase + ", was " + was + ", now");
            for (Item k : b.items) q.append(' ').append(k == i ? "*" : "").append(k.title()).append('@').append(k.x).append(',').append(k.y).append('r').append(k.rot);
            throw new IllegalStateException(q.toString());
        }
        StringBuilder q = new StringBuilder(run.run.phase + "" + run.drag);
        for (Item k : b.items) q.append(' ').append(k.title()).append('@').append(k.x).append(',').append(k.y).append('r').append(k.rot);
        was = q.toString();
        for (Item i : run.run.ground) if (b.items.contains(i)) throw new IllegalStateException("in two places: " + i.title());
        if (run.run.hp > run.run.st.life * 1.001 || Double.isNaN(run.run.hp)) throw new IllegalStateException("life " + run.run.hp);
    }

    @Override public void pause() {}
    @Override public void dispose() {}
    @Override void store() {}
}
