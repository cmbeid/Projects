package com.godcarcass;

import static com.godcarcass.Gfx.*;

import com.badlogic.gdx.ApplicationAdapter;
import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.files.FileHandle;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.utils.Align;
import com.badlogic.gdx.utils.Json;
import com.badlogic.gdx.utils.JsonWriter;
import java.util.Random;

public class Godcarcass extends ApplicationAdapter {
    enum Screen { TITLE, CAMP, RUN }

    Gfx g;
    Ui ui;
    Audio au;
    public Save save;
    RunView run;
    CampView camp;
    Screen screen = Screen.TITLE;
    float t, fade = 1, crewTick, storeIn = -1;
    private Runnable next;
    final Random rnd = new Random();
    double awaySec, awayGold;
    boolean loading = true;

    static Json json() {
        Json j = new Json(JsonWriter.OutputType.json);
        j.setIgnoreUnknownFields(true);
        j.setUsePrototypes(false);
        return j;
    }

    @Override public void create() {
        save = load();
        g = new Gfx();
        g.resize(Gdx.graphics.getBackBufferWidth(), Gdx.graphics.getBackBufferHeight());
        au = new Audio(save);
        ui = new Ui(g, au);
        Gdx.input.setInputProcessor(ui);
        Gdx.input.setCatchKey(com.badlogic.gdx.Input.Keys.BACK, true);
        run = new RunView(this);
        camp = new CampView(this);
        welcome();
    }

    private void welcome() {
        double before = save.crewGold;
        double sec = Meta.catchUp(save, System.currentTimeMillis(), rnd);
        if (sec > 120 && save.crewGold - before >= 1) { awaySec = sec; awayGold = save.crewGold - before; }
    }

    // ---- the save file, with the previous one kept in case this one is cut short
    private static FileHandle file(String n) { return Gdx.files.local(n); }

    static Save load() {
        for (String n : new String[]{"save.json", "save.bak"}) {
            FileHandle f = file(n);
            if (!f.exists()) continue;
            try {
                Save s = json().fromJson(Save.class, f);
                if (s != null) return mend(s);
            } catch (RuntimeException e) { Gdx.app.error("save", "could not read " + n, e); }
        }
        return new Save();
    }

    /** Let saves from older versions grow into longer tables. */
    static Save mend(Save s) {
        Save d = new Save();
        s.up = grow(s.up, d.up);
        s.talent = grow(s.talent, d.talent);
        s.stigma = grow(s.stigma, d.stigma);
        s.found = grow(s.found, d.found);
        s.foundBest = grow(s.foundBest, d.foundBest);
        s.powers = grow(s.powers, d.powers);
        s.skills = grow(s.skills, d.skills);
        s.stash.removeIf(i -> i == null);
        return s;
    }

    private static int[] grow(int[] a, int[] d) { return a == null ? d : a.length >= d.length ? a : java.util.Arrays.copyOf(a, d.length); }

    void store() {
        storeIn = -1;
        try {
            FileHandle f = file("save.json"), tmp = file("save.tmp");
            tmp.writeString(json().toJson(save), false, "UTF-8");
            if (f.exists()) f.copyTo(file("save.bak"));
            tmp.moveTo(f);
        } catch (RuntimeException e) { Gdx.app.error("save", "could not write", e); }
    }

    void storeSoon() { if (storeIn < 0) storeIn = 1.5f; }

    Run.Snapshot copy(Run.Snapshot s) { Json j = json(); return j.fromJson(Run.Snapshot.class, j.toJson(s)); }

    void wipe() {
        float m = save.music, x = save.sfx;
        Save s = new Save();
        s.music = m;
        s.sfx = x;
        s.lastSeen = System.currentTimeMillis();
        // other parts hold on to the save object, so refill it rather than replace it
        json().readFields(save, new com.badlogic.gdx.utils.JsonReader().parse(json().toJson(s)));
        store();
    }

    void buzz(int ms) { if (save.buzz) Gdx.input.vibrate(ms); }

    // ---- moving between screens
    void go(Runnable r) { if (next == null) { next = r; } }

    void descend(int zone) {
        go(() -> {
            save.zone = zone;
            run.start(new Run(save, zone, rnd.nextLong()));
            screen = Screen.RUN;
        });
    }

    void resumeRun() { go(() -> { run.start(new Run(save, copy(save.run), rnd.nextLong())); screen = Screen.RUN; }); }

    void toCamp() {
        go(() -> {
            screen = Screen.CAMP;
            g.keepBg("camp");
            au.music("camp");
            au.tension(0);
            camp.enter();
        });
    }

    @Override public void render() {
        float dt = Math.min(.1f, Gdx.graphics.getDeltaTime());
        step(dt);
    }

    void step(float dt) {
        t += dt;
        au.update(dt);
        crewTick += dt;
        if (crewTick > 1) { Meta.crewWork(save, crewTick, rnd); crewTick = 0; save.lastSeen = System.currentTimeMillis(); }
        if (storeIn > 0 && (storeIn -= dt) <= 0) store();
        if (next != null) {
            fade = Math.min(1, fade + dt * 5);
            if (fade >= 1) { Runnable r = next; next = null; r.run(); }
        } else if (!loading) fade = Math.max(0, fade - dt * 3);
        ui.live = next == null;
        ui.frame(dt);
        if (screen == Screen.RUN) {
            run.update(dt);
            if (run.run.snapshotDirty && run.run.phase == Run.Phase.LOOT) { run.run.snapshotDirty = false; save.run = copy(run.run.snapshot()); storeSoon(); }
        }
        Gdx.gl.glClearColor(.043f, .024f, .063f, 1);
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT);
        g.begin();
        switch (screen) {
            case TITLE -> title(dt);
            case CAMP -> camp.draw(dt);
            case RUN -> { run.draw(); if (ui.back) { run.bannerBack(); } }
        }
        if (fade > 0) g.rect(-2, -2, g.W + 4, g.H + 4, INK, (float) Math.ceil(fade * 6) / 6);
        g.end();
        ui.endFrame();
    }

    private void title(float dt) {
        if (loading) { loading = au.load(); if (!loading) au.music("camp"); }
        int H = g.H, sb = Math.min(H, 330 + Math.max(0, (H - 330) / 2) + 60);
        g.rect(0, 0, g.W, H, 0x0a0c22, 1);
        g.layer("camp_far", 40 + t * 2, sb, 1);
        g.layer("camp_mid", 150, sb, 1);
        g.layer("camp_floor", 60, sb, 1);
        g.rect(0, sb, g.W, H - sb, 0x120a18, 1);
        int gy = sb - 34, hx = g.W / 2;
        g.sprite(g.reg("fx_shadow"), hx - 38, gy - 7, WHITE, 1);
        g.sprite(g.frame("hero_blade_idle", (int) (t * 6) % 6), hx - 60, gy - 83, WHITE, 1);
        g.sprite(g.frame("fx_fire", (int) (t * 10) % 4), hx + 26, gy - 36, WHITE, 1);
        g.lightsBegin(0x8a7898);
        float f = (float) (Math.sin(t * 11) * .04 + Math.sin(t * 27) * .03);
        g.light(hx + 46, gy - 16, 190, 0xffa050, .75f + f);
        g.light(hx - 6, gy - 20, 80, 0xffd890, .4f + f);
        g.lightsEnd(sb);
        int ty = Math.max(g.top + 30, sb - 330 - 8);
        g.text(g.title, "Godcarcass", g.W / 2f + 2, ty + 3, 0x5e142c, Align.center);
        g.text(g.title, "Godcarcass", g.W / 2f, ty, 0xffe0a0, Align.center);
        g.text(g.small, "It died. You brought a bag.", g.W / 2f, ty + 42, BONE, Align.center);
        if (!loading) {
            int by = sb + Math.max(16, (H - sb) / 3);
            if ((int) (t * 1.6) % 3 != 2) g.text(g.mid, "Tap to begin", g.W / 2f, by, GOLD, Align.center);
            if (ui.released) { au.play("shrine", .7f, 1); toCamp(); }
        }
        if (ui.back) Gdx.app.exit();
    }

    @Override public void resize(int w, int h) { if (w > 0 && h > 0) g.resize(Gdx.graphics.getBackBufferWidth(), Gdx.graphics.getBackBufferHeight()); }

    @Override public void pause() { save.lastSeen = System.currentTimeMillis(); store(); }

    @Override public void resume() { welcome(); }

    @Override public void dispose() { store(); au.dispose(); g.dispose(); }
}
