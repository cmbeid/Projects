package com.godcarcass;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.graphics.Pixmap;
import com.badlogic.gdx.graphics.PixmapIO;
import com.badlogic.gdx.utils.BufferUtils;
import java.nio.ByteBuffer;
import java.util.Random;

/** Walks through the game by itself and photographs every screen into shots/. Desktop only. */
public class Tour extends Godcarcass {
    private final String tag;
    private int n;

    public Tour(String tag) { this.tag = tag; }

    @Override public void create() {
        super.create();
        while (loading) step(.016f);
    }

    private void run(float sec) { for (float k = 0; k < sec; k += 1 / 30f) step(1 / 30f); }

    private void shot(String name) {
        step(1 / 30f);
        int w = Gdx.graphics.getBackBufferWidth(), h = Gdx.graphics.getBackBufferHeight();
        Pixmap p = Pixmap.createFromFrameBuffer(0, 0, w, h);
        ByteBuffer b = p.getPixels();
        byte[] all = new byte[w * h * 4], out = new byte[w * h * 4];
        b.get(all);
        for (int y = 0; y < h; y++) System.arraycopy(all, y * w * 4, out, (h - 1 - y) * w * 4, w * 4);
        for (int i = 3; i < out.length; i += 4) out[i] = -1;
        b.clear();
        BufferUtils.copy(out, 0, b, out.length);
        PixmapIO.writePNG(Gdx.files.local("../shots/" + tag + "/" + String.format("%02d", n++) + "_" + name + ".png"), p, 1, false);
        p.dispose();
    }

    private void tap(float x, float y, int times) {
        for (int i = 0; i < times; i++) { ui.touchDown((int) (x * g.scale), (int) (y * g.scale), 0, 0); ui.touchUp((int) (x * g.scale), (int) (y * g.scale), 0, 0); step(.01f); step(.01f); }
    }

    private static void want(boolean ok, String what) { if (!ok) throw new IllegalStateException("double tap: " + what); }

    /** Empties the bag onto the ground with double taps, then picks it all up again. */
    private void taps(Run q, Random r) {
        run.sel = null;
        q.ground.clear();
        q.bag.autoPlace(Item.use(0));
        step(.01f);
        int all = q.bag.items.size();
        while (!q.bag.items.isEmpty()) {
            Item t = q.bag.items.get(0);
            int cx = 0, cy = 0;
            for (int i = 0; i < t.w() * t.h(); i++) if (t.cell(i % t.w(), i / t.w())) { cx = i % t.w(); cy = i / t.w(); break; }
            tap(run.gridX + (t.x + cx) * 36 + 18, run.gridY + (t.y + cy) * 36 + 18, 2);
            want(q.ground.contains(t) && !q.bag.items.contains(t) && run.sel == null, "bag to ground");
        }
        want(q.ground.size() == all, "count");
        shot("crowded");
        while (!q.ground.isEmpty()) {
            int n = q.ground.size();
            Item t = q.ground.get(n - 1);
            float x = run.trayX();
            for (int i = 0; i < n - 1; i++) x += q.ground.get(i).w() * 36 + run.trayGap();
            want(x + t.w() * 36 <= g.W + 1, "out of reach");
            tap(x + t.w() * 18, run.trayY + 38, 2);
            want(q.bag.items.contains(t) && q.ground.size() == n - 1, "ground to bag");
        }
        want(q.bag.items.size() == all, "count");
        for (Item t : q.bag.items) if (t.kind == Item.USE) run.sel = t;
        run(.3f);
        shot("poultice");
        Bag kept = q.bag;
        q.bag = new Bag(5, 3, 2, 1);
        while (q.bag.autoPlace(Item.treasure(r, 1, 5, 0))) { }
        do { q.ground.clear(); q.ground.add(Item.gear(r, 9, 1)); } while (q.bag.autoPlace(q.ground.get(0)));
        step(.01f);
        tap(run.trayX() + 18, run.trayY + 38, 2);
        want(q.ground.size() == 1, "no room");
        shot("noroom");
        q.bag = kept;
        run.sel = null;
    }

    private void rich() {
        Save s = save;
        Random r = new Random(4);
        s.gold = 184250; s.marrow = 940; s.ichor = 27; s.level = 23; s.talentPoints = 4; s.xp = 900; s.beat = 2; s.unlocked = 6; s.runs = 41; s.deaths = 12; s.parries = 60; s.goal = 15; s.bestHaul = 40210;
        for (int i = 0; i < 6; i++) { s.bossKills[i] = i < 4 ? 2 : 0; s.best[i] = 12 - i * 2; s.bossThisLife[i] = i < 3; }
        s.up = new int[]{14, 12, 5, 7, 4, 3, 2, 3, 2, 3, 1, 2, 1, 3, 1};
        int[] tl = {5, 3, 2, 1, 0, 4, 1, 0, 0, 0, 2, 0, 0, 0, 0};
        s.talent = tl;
        s.lifeDepth = 39;
        for (int i = 0; i < 36; i++) if (i % 5 != 3) { s.found[i] = 1 + r.nextInt(9); s.foundBest[i] = 1 + r.nextInt(6); }
        for (int i = 0; i < 30; i++) s.kills[i] = i < 22 ? r.nextInt(60) : 0;
        for (int i = 0; i < 400 && s.stash.size() < 30; i++) { Item t = Item.gear(r, 18 + r.nextInt(12), Math.min(5, r.nextInt(3) + r.nextInt(3) + r.nextInt(2))); if (s.worn[t.gear().slot().ordinal()] == null) { t.plus = r.nextInt(5); s.worn[t.gear().slot().ordinal()] = t; } else s.stash.add(t); }
        for (int i = 0; i < 3; i++) { s.hired[i] = true; s.crewLevel[i] = 4 + i; s.crewZone[i] = i; s.crewHaul[i] = .3 * (i + 1); }
        s.crewGold = 5120;
    }

    @Override public void render() {
        save.sfx = 0;
        run(1.2f);
        shot("title");
        toCamp();
        run(1);
        shot("camp_new");
        descend(0);
        run(2.2f);
        shot("first_fight");
        // play the first run far enough to see loot
        for (int i = 0; i < 3000 && run.run.phase == Run.Phase.FIGHT; i++) step(1 / 30f);
        run(2.2f);
        shot("first_loot");
        rich();
        for (int z = 0; z < 6; z++) {
            Run q = new Run(save, z, 77 + z);
            q.chamber = 5;
            q.wake = z * 16;
            q.enter(Defs.Room.FIGHT);
            Random r = new Random(z);
            for (int i = 0; i < 9; i++) q.bag.autoPlace(i % 4 == 3 ? Item.gear(r, 20, r.nextInt(6)) : Item.treasure(r, z, 20, r.nextInt(5)));
            for (int i = 0; i < 2; i++) q.bag.autoPlace(Item.use(i));
            run.start(q);
            run(1.9f);
            shot("zone_" + Defs.ZONE_KEY[z]);
            q.chamber = 9;
            run.start(q);
            q.enter(Defs.Room.BOSS);
            run.start(q);
            run(1.5f);
            shot("boss_" + Defs.ZONE_KEY[z]);
            if (z == 3) { Run.Foe f = run.run.foes.get(0); f.plated = false; f.ability = 11.5; run(.1f); shot("boss_open"); }
        }
        Run q = new Run(save, 2, 9);
        q.enter(Defs.Room.SHRINE);
        run.start(q);
        run(1.5f);
        shot("boon");
        q.takeBoon(0);
        Random r = new Random(3);
        q.ground.clear();
        for (int i = 0; i < 4; i++) q.ground.add(i == 2 ? Item.gear(r, 22, 5) : Item.treasure(r, 2, 20, i + 1));
        for (int i = 0; i < 6; i++) q.bag.autoPlace(Item.treasure(r, 2, 20, r.nextInt(4)));
        run.start(q);
        run(4.4f);
        shot("loot");
        run.revealN = 9;
        q.room = Defs.Room.MERCHANT;
        for (int i = 0; i < 2; i++) q.bag.autoPlace(Item.gear(r, 9 + 30 * i, 2));
        run.sel = null;
        run(.3f);
        shot("fence");
        run.sel = q.bag.items.get(q.bag.items.size() - 1);
        run(1);
        shot("merchant");
        taps(q, r);
        for (int i = 0; i < 3; i++) {      // plain, weapon against weapon, and the longest card there is
            Item t;
            do t = Item.gear(r, 22, i == 2 ? 5 : 2 * i); while ((t.gear().slot() == Defs.Slot.WEAPON) != (i > 0));
            Item old = save.worn[t.gear().slot().ordinal()];
            if (i == 2) do save.worn[0] = Item.gear(r, 25, 5); while (save.worn[0].gear().slot() != Defs.Slot.WEAPON || save.worn[0].id == t.id);
            q.ground.clear();
            q.ground.add(t);
            run.sel = t;
            run(.3f);
            shot("compare" + i);
            save.worn[t.gear().slot().ordinal()] = old;
        }
        q.hp = 1;
        q.phase = Run.Phase.DEAD;
        q.lost.addAll(q.ground);
        run(1.2f);
        shot("dead");
        run(4);
        shot("haul");
        for (int i = 0; i < 30; i++) run.haul.lost.add(Item.treasure(r, 2, 20, i % 5));
        run.haul.tips = Meta.advice(save, q).subList(Math.min(3, Meta.advice(save, q).size() - 1), Meta.advice(save, q).size());
        run(.1f);
        shot("haul_full");
        screen = Screen.CAMP;
        toCamp();
        run(1.2f);
        String[] tabs = {"descend", "looter", "camp", "crew", "codex"};
        int[] subs = {1, 4, 2, 1, 3};
        for (int i = 0; i < 5; i++) for (int k = 0; k < subs[i]; k++) { camp.tab = i; camp.sub = k; run(.3f); shot("tab_" + tabs[i] + k); }
        save.stigma[Defs.S_HEIR] = 2;
        camp.tab = 1;
        camp.sub = 0;
        camp.pick = save.stash.stream().max(java.util.Comparator.comparingInt(i -> i.rarity)).get();
        run(.3f);
        shot("modal_gear");
        camp.pick = save.worn[3];
        run(.3f);
        shot("modal_worn");
        camp.pick = null;
        camp.modal = camp::breakBox; run(.2f); shot("modal_break");
        camp.modal = camp::settings; run(.2f); shot("modal_settings");
        camp.modal = camp::beatBox; run(.2f); shot("modal_beat");
        awaySec = 8000; awayGold = 5120;
        camp.modal = camp::awayBox; run(.2f); shot("modal_away");
        Gdx.app.exit();
    }

    @Override public void pause() {}
    @Override public void dispose() {}
    @Override void store() {}
}
