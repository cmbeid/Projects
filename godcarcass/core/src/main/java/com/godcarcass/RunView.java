package com.godcarcass;

import static com.godcarcass.Gfx.*;

import com.badlogic.gdx.utils.Align;
import com.badlogic.gdx.utils.TimeUtils;
import com.godcarcass.Defs.*;
import com.godcarcass.Run.*;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;

/** The descent: a lit scene on top, the bag underneath, and your thumb at the bottom. */
class RunView {
    static final int[] AMBIENT = {0x9a8290, 0x7f7cae, 0x94906e, 0xa07c72, 0xa6727a, 0x8078b4};
    static final int[] GLOW = {0xffb27a, 0x8ff0d8, 0xc8e860, 0xffa850, 0xff7a5a, 0xc89aff};
    static final int[] TIER_RGB = {TEAL, GOLD, 0xff9a3c, 0xff4a3a};

    static class V {            // what a foe looks like, as opposed to what it is
        Foe f;
        float x, y, t = (float) Math.random() * 6, flash, act = -1, dying = -1, lunge, dodge;
        double shown;
    }

    final Godcarcass a;
    final Gfx g;
    final Ui ui;
    final Fx fx = new Fx();
    Run run;
    private final IdentityHashMap<Foe, V> vs = new IdentityHashMap<>();
    private final ArrayList<V> dead = new ArrayList<>();
    private float walk, scroll, t, heroAct = -1, heroHit, heroBrace, deathT, slow, reveal, banner, bannerMax, beatT;
    private float shownHp = 1;
    private String heroAnim = "attack", bannerText = "", bannerSub = "";
    Item drag, sel;
    private boolean fromBag, confirmLeave, confirmOut;
    private int ox, oy, orot, confirmDoor = -1;
    private float grabX, grabY;
    float revealN;
    private int sceneH, panelY, X, CW;
    Meta.Haul haul;
    private float haulT;
    int gridX, gridY, trayY, slashN;
    private float trayScroll;
    private Item noRoom, tapped;                       // and when, for double taps
    private long tappedAt, fullUntil;

    RunView(Godcarcass a) { this.a = a; g = a.g; ui = a.ui; }

    void start(Run r) {
        run = r;
        vs.clear();
        dead.clear();
        fx.clear();
        haul = null;
        drag = sel = null;
        deathT = 0;
        heroAct = -1;
        shownHp = 1;
        confirmDoor = -1;
        confirmLeave = confirmOut = false;
        g.keepBg(Defs.ZONE_KEY[r.zone]);
        a.au.music(Defs.ZONE_KEY[r.zone]);
        if (r.phase == Phase.FIGHT) arrive();
        else { walk = 0; tidyGround(); revealN = 99; }
        banner(Defs.ZONE[r.zone], Defs.ZONE_LINE[r.zone], 4.2f);
    }

    private void banner(String s, String sub, float d) { bannerText = s; bannerSub = sub; banner = bannerMax = d; }

    private int heroX() { return Math.max(58, g.W / 2 - 118); }
    private int ground() { return sceneH - 32; }
    private float slotX(Foe f, int i) { return f.boss() ? g.W - 92 : Math.min(heroX() + 98 + i * 60, g.W - 34); }
    private float slotY(int i) { return (i % 2) * -11; }

    private void arrive() {
        walk = 1.15f;
        a.au.play("door", .8f, 1);
        vs.clear();
        for (int i = 0; i < run.foes.size(); i++) view(run.foes.get(i), i).x += 190;
        run.events.removeIf(e -> { if (e.type() == Ev.BOSS) { boss(e.text()); return true; } return e.type() == Ev.SPAWN; });
    }

    private void boss(String line) {
        banner(Defs.BOSSES[run.zone].name(), line, 3.6f);
        a.au.play("roar");
        a.au.music("boss");
        fx.shake = 7;
        a.buzz(180);
    }

    private V view(Foe f, int i) {
        return vs.computeIfAbsent(f, k -> {
            V v = new V();
            v.f = f;
            v.x = slotX(f, i);
            v.y = slotY(i);
            v.shown = f.hp;
            return v;
        });
    }

    // ---------------------------------------------------------------- time
    void update(float dt) {
        t += dt;
        beatT += dt;
        fx.update(dt);
        if (haul != null) { haulT += dt; return; }
        banner = Math.max(0, banner - dt);
        slow = Math.max(0, slow - dt);
        heroHit = Math.max(0, heroHit - dt);
        heroBrace = Math.max(0, heroBrace - dt);
        if (heroAct >= 0 && (heroAct += dt) > .34f) heroAct = -1;
        shownHp += ((float) (run.hp / run.st.life) - shownHp) * Math.min(1, dt * 9);
        float w = (float) Math.max(0, run.wake);
        a.au.tension(run.phase == Phase.FIGHT ? Math.min(1, .3f + w / 90) : Math.min(1, w / 130));
        if (walk > 0) {
            walk -= dt;
            scroll += dt * 150;
            if ((int) (scroll / 38) != (int) ((scroll - dt * 150) / 38)) a.au.vary("step", .8f);
        } else if (run.phase == Phase.FIGHT) {
            float k = dt * (slow > 0 ? .25f : 1) * a.save.speed;
            for (; k > 0 && run.phase == Phase.FIGHT; k -= 1 / 60f) tick(Math.min(k, 1 / 60f));
        } else if (run.phase == Phase.LOOT && revealN < run.ground.size()) {
            reveal -= dt;
            if (reveal <= 0) {
                Item it = run.ground.get((int) revealN);
                revealN++;
                reveal = .2f + it.rarity * .06f;
                a.au.play("loot" + it.rarity);
                if (it.rarity >= 3) { fx.flash(Defs.RARITY_RGB[it.rarity], .2f + .08f * it.rarity); a.buzz(20 + 20 * it.rarity); }
                if (it.rarity >= 4) banner(Defs.RARITY[it.rarity] + "!", it.title(), 2.6f);
            }
        }
        for (int i = 0; i < run.foes.size(); i++) {
            Foe f = run.foes.get(i);
            if (f.dead) continue;
            V v = view(f, i);
            v.x += (slotX(f, i) - v.x) * Math.min(1, dt * 4.5f);
            v.y += (slotY(i) - v.y) * Math.min(1, dt * 4.5f);
        }
        for (V v : vs.values()) anim(v, dt);
        for (V v : dead) { v.dying += dt; anim(v, dt); }
        dead.removeIf(v -> v.dying > (v.f.boss() ? 2.2f : .5f));
        if (run.phase == Phase.DEAD && (deathT += dt) > 2.4f) finish();
        if (run.phase == Phase.OUT) finish();
        if (Math.random() < dt * 7) fx.ember((float) Math.random() * g.W, ground() + 20, GLOW[run.zone]);
    }

    private void anim(V v, float dt) {
        v.t += dt * (v.f.stun > 0 ? .15f : 1);
        v.flash = Math.max(0, v.flash - dt);
        v.dodge = Math.max(0, v.dodge - dt);
        v.lunge = Math.max(0, v.lunge - dt * 3);
        v.shown += (v.f.hp - v.shown) * Math.min(1, dt * 7);
        if (v.act >= 0 && (v.act += dt) > .42f) v.act = -1;
    }

    private void tick(float dt) {
        List<Foe> before = new ArrayList<>(run.foes);
        run.update(dt);
        listen(before);
    }

    private void act(Runnable r) {
        List<Foe> before = new ArrayList<>(run.foes);
        r.run();
        listen(before);
    }

    private V who(List<Foe> l, int i) {
        Foe f = i >= 0 && i < l.size() ? l.get(i) : i >= 0 && i < run.foes.size() ? run.foes.get(i) : null;
        if (f == null) return null;
        if (f.dead && !vs.containsKey(f)) { for (V v : dead) if (v.f == f) return v; return null; }
        return view(f, i);
    }

    private void listen(List<Foe> l) {
        float hx = heroX(), hy = ground() - 34;
        ArrayList<Event> es = new ArrayList<>(run.events);
        run.events.clear();
        for (Event e : es) {
            V v = who(l, e.who());
            float vx = v == null ? 0 : v.x, vy = v == null ? 0 : ground() + v.y - (v.f.boss() ? 74 : 34);
            switch (e.type()) {
                case SWING -> { heroAnim = "attack"; heroAct = .06f; a.au.vary("swing" + (slashN = 1 - slashN), .6f); }
                case HIT, CRIT -> {
                    if (v == null) break;
                    boolean c = e.type() == Ev.CRIT;
                    v.flash = .09f;
                    fx.sprite("fx_hit", 5, vx + fx.r.nextInt(14) - 7, vy + fx.r.nextInt(14) - 7, .24f, WHITE, false);
                    fx.gore(vx, vy, c ? 9 : 4, blood(v.f), ground() - 6);
                    fx.text(Defs.num(e.amount()) + (c ? "!" : ""), vx + fx.r.nextInt(20) - 10, vy - 22, c ? 0xffd84a : 0xfff4e0, c);
                    a.au.vary(c ? "crit" : "hit" + fx.r.nextInt(2), c ? .8f : .6f);
                    if (c) fx.shake = Math.max(fx.shake, 2.5f);
                }
                case DODGE -> { if (v != null) v.dodge = .25f; fx.text("dodge", vx, vy - 20, DIM, false); }
                case STRIKE -> { if (v != null) { v.act = 0.08f; v.lunge = 1; } }
                case HURT -> {
                    heroHit = .22f;
                    fx.text("-" + Defs.num(e.amount()), hx, hy - 34, RED, e.amount() > run.st.life * .2);
                    fx.gore(hx, hy, 5, 0x9c1c2b, ground() - 4);
                    a.au.vary("hurt", .7f);
                    if (e.amount() > run.st.life * .2) { fx.shake = Math.max(fx.shake, 6); fx.flash(0x9c1c2b, .3f); a.buzz(45); }
                }
                case BLOCKED -> { fx.text("-" + Defs.num(e.amount()), hx, hy - 34, 0xbfd3cd, false); fx.burst(hx + 18, hy, 8, 0xbfd3cd, 90); a.au.play("brace", .7f, 1.1f); }
                case PARRY -> {
                    fx.text("PARRY", hx + 26, hy - 44, 0xffe88a, true);
                    fx.burst(hx + 26, hy - 6, 26, 0xffe88a, 170);
                    fx.sprite("fx_ringfx", 5, hx + 26, hy - 6, .32f, 0xffe88a, true);
                    fx.flash(0xffe88a, .28f);
                    fx.shake = 4;
                    slow = .22f;
                    a.au.play("parry");
                    a.buzz(30);
                }
                case WARN -> a.au.play("warn", .9f, 1);
                case ENEMY_DIE -> {
                    if (v == null) break;
                    vs.remove(v.f);
                    v.dying = 0;
                    dead.add(v);
                    fx.gore(vx, vy, v.f.boss() ? 70 : 16, blood(v.f), ground() - 6);
                    fx.sprite("fx_puff", 6, vx, vy + 8, .5f, WHITE, false);
                    a.au.vary(v.f.boss() ? "bossdie" : "die", 1);
                    if (v.f.boss()) { fx.shake = 12; fx.flash(WHITE, .7f); slow = .9f; a.buzz(350); a.au.duck(2.5f); fx.coins(vx, vy, 34); }
                    else fx.coins(vx, vy, 4);
                }
                case SKILL -> skill(e.who(), hx, hy);
                case HEAL -> { a.au.play("heal", .8f, 1); for (int i = 0; i < 10; i++) fx.ember(hx + fx.r.nextInt(36) - 18, hy + 20, e.who() == 1 ? TEAL : GREEN); if (e.amount() > 0) fx.text((e.text() == null ? "" : e.text()) + "+" + Defs.num(e.amount()), hx, hy - 30, GREEN, false); }
                case STIR -> {
                    a.au.play("stir");
                    a.au.duck(1.4f);
                    a.buzz(120);
                    fx.shake = 3 + e.who() * 2;
                    banner(Run.TIER[Math.min(3, e.who())], new String[]{"", "Something in the walls turns over.", "Leave now and something will follow you.", "IT KNOWS. Everything here is elite."}[Math.min(3, e.who())], 2.6f);
                }
                case SAY, STEAL_ITEM, RETURN_ITEM, SUMMON, FORGET, ENRAGE -> {
                    banner(v == null ? "" : v.f.boss() ? v.f.def.name() : "", e.text(), 2f);
                    if (e.type() == Ev.ENRAGE) { a.au.play("roar", .8f, 1.15f); fx.shake = 6; }
                    if (e.type() == Ev.STEAL_ITEM) { a.au.play("drop"); letGo(); }
                    if (e.type() == Ev.FORGET) a.au.play("skill", .8f, .6f);
                }
                case DEATHSAVE -> { banner(e.text(), "Not yet.", 1.8f); fx.flash(GOLD, .6f); a.au.play("shrine"); fx.burst(hx, hy, 40, GOLD, 150); }
                case LEVEL -> { fx.text("LEVEL " + e.who(), hx, hy - 54, 0xffe88a, true); fx.sprite("fx_ringfx", 5, hx, hy, .5f, GOLD, true); a.au.play("level"); }
                case CLEAR -> cleared();
                case DIE -> { deathT = 0; a.au.play("fall"); a.au.duck(4); a.buzz(300); fx.shake = 8; letGo(); }
                default -> {}
            }
        }
    }

    private static int blood(Foe f) { return new int[]{0xcdbd96, 0xc17f92, 0x96a832, 0xde7f33, 0xcb3436, 0xc393e0}[f.zone]; }

    private void skill(int k, float hx, float hy) {
        heroAnim = "attack";
        heroAct = .06f;
        float front = run.front() == null || !vs.containsKey(run.front()) ? hx + 100 : vs.get(run.front()).x;
        switch (k) {
            case 0 -> { heroBrace = 1; heroAct = -1; a.au.play("brace", .5f, 1.2f); fx.sprite("fx_ringfx", 5, hx + 6, hy, .25f, 0xbfd3cd, true); }
            case 1 -> { for (int i = 0; i < 3; i++) fx.sprite("fx_slash", 5, hx + 52 + i * 48, hy - 4 + i * 5, .24f + i * .07f, WHITE, false); a.au.play("skill"); fx.shake = 3; }
            case 2 -> { fx.burst(front, hy, 22, 0xc8243a, 130); a.au.play("skill", .8f, .8f); }
            case 3 -> { fx.flash(0xffe88a, .8f); a.au.play("flare"); fx.sprite("fx_ringfx", 5, hx + 20, hy + 4, .5f, 0xffe88a, true); }
            case 4 -> { fx.burst(hx, hy, 26, 0xf06426, 120); a.au.play("skill", 1, 1.3f); }
            default -> { for (int i = 0; i < 9; i++) fx.burst(front - 20 + i * 5, ground() - i % 3 * 16, 5, 0xecdcb4, 160); a.au.play("spike"); fx.shake = 6; }
        }
    }

    /** Put whatever is in hand back exactly where it came from. */
    private void letGo() {
        if (drag != null) { drag.rot = orot; drag.x = ox; drag.y = oy; }
        drag = sel = null;
    }

    private void cleared() {
        if (run.phase == Phase.OUT) return;
        letGo();
        a.au.music(Defs.ZONE_KEY[run.zone]);
        tidyGround();
        revealN = 0;
        reveal = .45f;
        trayScroll = 0;
        confirmDoor = -1;
        confirmLeave = confirmOut = false;
        sel = null;
        if (run.room == Room.CACHE) a.au.play("chest");
        if (run.bossBeaten >= 0) {
            banner("Slain", run.bossBeaten < 5 && a.save.bossKills[run.bossBeaten] == 1 ? Defs.ZONE[run.bossBeaten + 1] + " lies open. So does the way down." : "Deeper still?", 4);
            run.bossBeaten = -1;
        }
        a.save.run = a.copy(run.snapshot());
        a.store();
    }

    /** Lay tall things on their side, so everything on the ground is at most two cells high. */
    private void tidyGround() { for (Item it : run.ground) if (it.h() > 2) it.rot = 1; }

    private void finish() {
        haul = Meta.bank(a.save, run);
        haulT = 0;
        fx.clear();
        a.au.play(haul.died ? "stir" : "escape");
        a.au.tension(0);
        a.store();
    }

    // ---------------------------------------------------------------- drawing
    void draw() {
        CW = Math.min(g.W, 400);
        X = (g.W - CW) / 2;
        int rows = run.bag.rows * 36;
        int need = 18 + 15 + rows + 40 + 78 + 66 + 32 + 10 + g.bottom;
        sceneH = Math.max(180 + g.top, Math.min(330, g.H - need));
        panelY = sceneH;
        float sx = 0, sy = 0;
        if (a.save.shake && fx.shake > .2f) { sx = (float) (Math.random() - .5) * fx.shake * 1.6f; sy = (float) (Math.random() - .5) * fx.shake * 1.6f; }
        g.shift(sx, sy);
        scene();
        g.shift(0, 0);
        overlay();
        panel();
        compareCard();
        if (haul != null) haulBox();
        else if (run.phase == Phase.BOON && walk <= 0) boonBox();
        if (drag != null) dragged();
    }

    /** Between fights the scene is idle, so selected gear is held up against what is worn there. */
    private void compareCard() {
        if (run.phase != Phase.LOOT || walk > 0 || haul != null || sel == null || sel.kind != Item.GEAR || drag != null && ui.moved) return;
        Item w = a.save.worn[sel.gear().slot().ordinal()];
        int x = X + 6, cw = CW - 12, h = Compare.height(g, a.save, sel, w, cw - 24) + 20;
        int y = Math.max(g.top + 2, sceneH - h - 3);
        g.patch("panel_gold", x, y, cw, h);
        Compare.draw(g, a.save, sel, w, "This", x + 12, y + 11, cw - 24);
        if (ui.hit(x, y, cw, h) && ui.py < panelY) { sel = null; a.au.play("tap", .6f, 1.2f); }
    }

    private void scene() {
        String z = Defs.ZONE_KEY[run.zone];
        g.rect(-10, -10, g.W + 20, sceneH + 10, 0x0b0610, 1);
        g.layer(z + "_far", scroll * .25f, sceneH, 1);
        g.layer(z + "_mid", scroll * .6f, sceneH, 1);
        g.layer(z + "_floor", scroll, sceneH, 1);
        int gy = ground();
        ArrayList<V> l = new ArrayList<>(vs.values());
        l.addAll(dead);
        l.sort((p, q) -> Float.compare(p.y, q.y));
        for (V v : l) if (v.y < 0) foe(v, gy);
        hero(gy);
        for (V v : l) if (v.y >= 0) foe(v, gy);
        fx.draw(g);
        // light
        float w = (float) Math.max(0, run.wake) / 100, pulse = (float) Math.pow(Math.max(0, Math.sin(beatT * (3 + w * 3))), 6);
        int amb = mix(AMBIENT[run.zone], 0x7a2a34, Math.min(.75f, w * .55f) * (.6f + .4f * pulse));
        if (run.phase == Phase.DEAD) amb = mix(amb, 0x140610, Math.min(1, deathT));
        g.lightsBegin(amb);
        float fl = (float) (Math.sin(t * 11) * .03 + Math.sin(t * 23) * .02);
        g.light(heroX() + 14, gy - 22, 175, 0xffc27a, .62f + fl);
        g.light(heroX() + 14, gy - 22, 70, 0xfff0c8, .4f + fl);
        for (V v : l) if (v.f.boss() && v.dying < 0) g.light(v.x, gy - 80, 150, GLOW[run.zone], .42f + .12f * pulse);
        for (V v : l) if (!v.f.boss() && v.dying < 0) g.light(v.x, gy - 34, 74, GLOW[run.zone], .26f);
        if (fx.flash > 0) g.light(g.W / 2f, sceneH / 2f, 400, fx.flashRgb, Math.min(1, fx.flash));
        g.lightsEnd(sceneH);
        g.additive(true);
        g.centered(g.reg("fx_glow"), heroX() + 15, gy - 17, 0xffb040, .40f + fl);
        for (V v : l) if (v.dying < 0 && v.f.elite) g.scaled(g.reg("fx_glow"), v.x, gy - 34, 2.2f, 0, 0xc276ff, .16f + .1f * pulse);
        if (fx.flash > 0) g.rect(-10, -10, g.W + 20, sceneH + 10, fx.flashRgb, fx.flash * .3f);
        g.additive(false);
        // a hard edge under the scene
        g.rect(-10, sceneH - 1, g.W + 20, 12, INK, 1);
    }

    private void hero(int gy) {
        Item wpn = a.save.worn[0];
        String k = "hero_" + (wpn == null ? "blade" : wpn.gear().key()) + "_";
        com.badlogic.gdx.graphics.g2d.TextureAtlas.AtlasRegion r;
        if (run.phase == Phase.DEAD) r = g.frame(k + "die", (int) (deathT * 7));
        else if (walk > 0) r = g.frame(k + "walk", (int) (t * 11) % 8);
        else if (heroBrace > 0) r = g.frame(k + "brace", (int) (t * 6) % 2);
        else if (heroAct >= 0) r = g.frame(k + heroAnim, (int) (heroAct / .34f * 6));
        else if (heroHit > 0) r = g.frame(k + "hit", heroHit > .11f ? 0 : 1);
        else r = g.frame(k + "idle", (int) (t * 7) % 6);
        int hx = heroX();
        g.sprite(g.reg("fx_shadow"), hx - 18, gy - 7, WHITE, 1);
        int tint = heroHit > .12f ? 0xff8a7a : run.poisonT > 0 && (int) (t * 8) % 2 == 0 ? 0xb8e878 : run.frenzy > 0 && (int) (t * 12) % 2 == 0 ? 0xffb070 : WHITE;
        g.sprite(r, hx - 40 + (heroAct > .05f && heroAct < .22f ? 6 : 0), gy - 83, tint, 1);
    }

    private void foe(V v, int gy) {
        boolean b = v.f.boss();
        boolean at = v.act >= 0 || v.f.wind >= 0;
        String n = "mon_" + v.f.zone + "_" + v.f.index + (at ? "_attack" : "_idle");
        int fr = v.act >= 0 ? 2 + (int) (v.act / .42f * 4) : v.f.wind >= 0 ? v.f.wind < v.f.windMax * .6 ? 1 : 0 : (int) (v.t * 6) % 6;
        var r = g.frame(n, fr);
        float x = v.x - (b ? 98 : 48) - (b ? 10 : 14) * v.lunge + (v.dodge > 0 ? 14 : 0), y = gy + v.y - r.originalHeight + 5;
        if (v.f.wind >= 0) x += Math.sin(t * 60) * 1.5;
        float al = v.dying >= 0 ? 1 - v.dying / (b ? 2.2f : .5f) : 1;
        if (v.dying >= 0) y += v.dying * (b ? 24 : 16);
        g.sprite(g.reg("fx_shadow"), v.x - 20, gy + v.y - 7, WHITE, al);
        int tint = v.f.plated ? 0xa8b8d8 : v.f.stun > 0 ? 0xb8c8ff : v.f.enraged ? mix(WHITE, 0xff7a5a, .35f + .25f * (float) Math.sin(t * 9)) : v.f.burnT > 0 ? 0xffc890 : v.f.elite ? 0xe8d0ff : WHITE;
        if (v.dying >= 0) tint = mix(tint, 0x501020, Math.min(1, v.dying * 2));
        g.sprite(r, x, y, tint, al);
        if (v.flash > 0) { g.additive(true); g.sprite(r, x, y, WHITE, .75f); g.sprite(r, x, y, WHITE, .75f); g.additive(false); }
    }

    private void overlay() {
        int gy = ground();
        for (V v : vs.values()) {
            if (walk > .3f) continue;
            if (v.f.boss()) continue;
            float y = gy + v.y - 78;
            if (v.f.elite) g.text(g.small, "Elite", v.x, y - 13, 0xc276ff, Align.center);
            g.bar(v.x - 22, y, 44, 8, v.shown / v.f.max, v.f.elite ? 0xb162dc : 0xc8243a);
            warn(v, y - 18);
        }
        Foe f = run.front();
        int hy = g.top + 6;
        // place and Wake
        g.text(g.small, Defs.ZONE[run.zone] + "  " + run.chamber, X + 8, hy + 2, BONE, Align.left);
        int bw = 104, bx = X + CW - bw - 40;
        int tier = run.tier();
        g.icon("wake", bx - 9, hy + 7);
        g.bar(bx + 6, hy + 1, bw - 4, 12, Math.max(0, run.wake) / 100, tier == 3 && (int) (t * 5) % 2 == 0 ? WHITE : TIER_RGB[tier]);
        g.text(g.small, Run.TIER[tier], bx + 6 + bw / 2f - 2, hy + 16, TIER_RGB[tier], Align.center);
        if (ui.button("btn", a.save.speed + "x", X + CW - 34, hy - 2, 30, 20, haul == null)) a.save.speed = a.save.speed == 1 ? 2 : a.save.speed == 2 && a.save.beat > 0 ? 3 : 1;
        if (f != null && f.boss() && walk <= 0) {
            V v = vs.get(f);
            int y = hy + 34;
            g.text(g.small, f.def.name() + (!f.forged() ? "" : f.plated ? "  (plated: parry!)" : "  (open: " + (int) Math.ceil(Math.max(0, f.ability)) + ")"), g.W / 2f, y, 0xffd0b0, Align.center);
            g.bar(X + 30, y + 13, CW - 60, 12, v == null ? 0 : v.shown / f.max, f.enraged ? 0xff6a3a : 0xc8243a);
            if (v != null) warn(v, gy - 150);
        }
        fx.drawText(g);
        if (banner > 0 && haul == null) {
            float al = Math.min(1, Math.min(banner * 2, (bannerMax - banner) * 5));
            g.alpha = al;
            int y = Math.max(hy + 62, sceneH / 2 - 52);
            float bh = 34 + g.paraHeight(g.small, bannerSub, CW - 60);
            if (bannerText.isEmpty()) bh -= 24;
            g.rect(0, y - 8, g.W, bh, 0x0b0610, .72f);
            g.rect(0, y - 8, g.W, 1, 0xa3541b, .9f);
            g.rect(0, y - 9 + bh, g.W, 1, 0xa3541b, .9f);
            if (!bannerText.isEmpty()) { g.text(g.mid, bannerText, g.W / 2f, y, 0xffe0a0, Align.center); y += 24; }
            g.para(g.small, bannerSub, X + 30, y, CW - 60, BONE, Align.center);
            g.alpha = 1;
        }
        if (run.phase == Phase.DEAD) g.text(g.title, "You are left behind", g.W / 2f, sceneH / 2f - 10, 0xe85a4a, Align.center, Math.min(1, deathT));
    }

    /** The ring closes on the enemy; it turns gold for as long as a Brace would become a parry. */
    private void warn(V v, float y) {
        if (v.f.wind < 0) {
            if (v.f.stun > 0) g.text(g.small, "stunned", v.x, y + 2, 0xa8c8ff, Align.center);
            return;
        }
        boolean now = v.f.wind < .42;
        float k = (float) (v.f.wind / v.f.windMax);
        int c = now ? 0xffe27a : 0xff5a3a;
        g.scaled(g.frame("fx_ringfx", 4), v.x, ground() + v.y - (v.f.boss() ? 74 : 34), .35f + k * 1.1f, 0, c, .95f);
        g.outlined(g.mid, "!", v.x, y - 4 + (int) (t * 14) % 2, c, 1);
    }

    // ---------------------------------------------------------------- the panel
    private void panel() {
        g.patch("panel", X - 4, panelY, CW + 8, g.H - panelY + 8);
        int y = panelY + 7;
        g.icon("heart", X + 13, y + 7);
        g.bar(X + 24, y, CW - 34, 15, shownHp, run.poisonT > 0 ? 0x7cb83a : 0xc8243a);
        g.text(g.small, Defs.num(Math.max(0, run.hp)) + " / " + Defs.num(run.st.life), X + 24 + (CW - 34) / 2f, y + 3, WHITE, Align.center);
        y += 19;
        int extra = Math.max(0, g.H - g.bottom - y - (15 + run.bag.rows * 36 + 40 + 78 + 66 + 34));
        y += Math.min(10, extra / 3);
        gridX = X + (CW - run.bag.cols * 36) / 2;
        g.text(g.small, "Bag", gridX, y + 1, DIM, Align.left);
        g.text(g.small, Defs.num(Math.floor(run.bag.total() * run.st.worth)) + " gold", gridX + run.bag.cols * 36, y + 1, GOLD, Align.right);
        y += 15;
        gridY = y;
        bag();
        y += run.bag.rows * 36 + 4;
        info(y);
        y += 38;
        trayY = y;
        tray();
        int by = g.H - g.bottom - 34;
        buttons(by);
        int ry = Math.max(y + 78, by - 66 - Math.min(10, extra / 4));
        if (run.phase == Phase.LOOT) doors(ry);
        else skills(ry);
        if (haul == null && run.phase != Phase.DEAD) input();
    }

    private void cells(Item it, float x, float y, float al) {
        int c = it.kind == Item.USE ? 0x9ab8a8 : Defs.RARITY_RGB[it.rarity];
        for (int j = 0; j < it.h(); j++)
            for (int i = 0; i < it.w(); i++) {
                if (!it.cell(i, j)) continue;
                float cx = x + i * 36, cy = y + j * 36;
                g.rect(cx + 1, cy + 1, 35, 35, c, (it.rarity > 0 ? .20f : .10f) * al);
                if (i == 0 || !it.cell(i - 1, j)) g.rect(cx + 1, cy + 1, 1, 34, c, .8f * al);
                if (i == it.w() - 1 || !it.cell(i + 1, j)) g.rect(cx + 34, cy + 1, 1, 34, c, .8f * al);
                if (j == 0 || !it.cell(i, j - 1)) g.rect(cx + 1, cy + 1, 34, 1, c, .8f * al);
                if (j == it.h() - 1 || !it.cell(i, j + 1)) g.rect(cx + 1, cy + 34, 34, 1, c, .8f * al);
            }
    }

    private void bag() {
        Bag b = run.bag;
        for (int j = 0; j < b.rows; j++) for (int i = 0; i < b.cols; i++) g.sprite(i < b.safeW && j < b.safeH ? "ui_cell_safe" : "ui_cell", gridX + i * 36, gridY + j * 36);
        for (Item it : b.items) {
            if (it == drag) continue;
            cells(it, gridX + it.x * 36, gridY + it.y * 36, it == sel ? 1.8f : 1);
            g.item(it, gridX + it.x * 36, gridY + it.y * 36, 1);
        }
        // sparks where like touches like
        float p = .55f + .45f * (float) Math.sin(t * 4);
        for (int j = 0; j < b.rows; j++)
            for (int i = 0; i < b.cols; i++) {
                Item o = b.at(i, j);
                if (o == null || o == drag || Bag.mat(o) < 0) continue;
                for (int d = 0; d < 2; d++) {
                    Item q = d == 0 ? b.at(i + 1, j) : b.at(i, j + 1);
                    if (q == null || q == o || q == drag || Bag.mat(q) != Bag.mat(o)) continue;
                    float cx = gridX + i * 36 + (d == 0 ? 36 : 18), cy = gridY + j * 36 + (d == 0 ? 18 : 36);
                    g.centered(g.reg("fx_spark"), cx, cy, Defs.MATERIAL_RGB[Bag.mat(o)], p);
                    g.centered(g.reg("fx_mote"), cx, cy, WHITE, 1);
                }
            }
        if (drag != null) {
            int[] c = target();
            if (c != null) {
                int r0 = drag.rot;
                drag.rot = c[2];
                for (int j = 0; j < drag.h(); j++) for (int i = 0; i < drag.w(); i++) if (drag.cell(i, j)) {
                    int cx = c[0] + i, cy = c[1] + j;
                    if (cx >= 0 && cy >= 0 && cx < b.cols && cy < b.rows) g.rect(gridX + cx * 36 + 1, gridY + cy * 36 + 1, 35, 35, c[3] == 1 ? 0x7fd36a : 0xe85a4a, .42f);
                }
                drag.rot = r0;
            }
        }
    }

    /** Where the dragged item would land: x, y, rotation, fits. Turns it if that is what it takes. */
    private int[] target() {
        int r0 = drag.rot;
        float cx = ui.px - grabX + drag.w() * 18, cy = ui.py - grabY + drag.h() * 18;
        if (cx < gridX - 20 || cy < gridY - 20 || cx > gridX + run.bag.cols * 36 + 20 || cy > gridY + run.bag.rows * 36 + 20) return null;
        int[] out = null;
        for (int k = 0; k < 4; k++) {
            drag.rot = (r0 + k) & 3;
            int gx = Math.round((cx - drag.w() * 18 - gridX) / 36), gy = Math.round((cy - drag.h() * 18 - gridY) / 36);
            boolean ok = fitsWithout(drag, gx, gy);
            if (k == 0) out = new int[]{gx, gy, drag.rot, ok ? 1 : 0};
            if (ok) { out = new int[]{gx, gy, drag.rot, 1}; break; }
        }
        drag.rot = r0;
        return out;
    }

    private boolean fitsWithout(Item d, int x, int y) {
        boolean had = run.bag.items.remove(d);
        boolean ok = run.bag.fits(d, x, y);
        if (had) run.bag.items.add(d);
        return ok;
    }

    private void input() {
        if (!ui.live) return;
        Bag b = run.bag;
        if (ui.pressed) {
            if (drag != null) letGo();
            Item it = null;
            if (ui.in(gridX, gridY, b.cols * 36, b.rows * 36)) {
                it = b.at((int) (ui.px - gridX) / 36, (int) (ui.py - gridY) / 36);
                fromBag = true;
                if (it != null) { grabX = ui.px - gridX - it.x * 36; grabY = ui.py - gridY - it.y * 36; }
            } else if (run.phase == Phase.LOOT && ui.in(X, trayY, CW, 76)) {
                float x = trayX();
                for (int i = 0; i < Math.min(run.ground.size(), (int) revealN); i++) {
                    Item o = run.ground.get(i);
                    if (ui.px >= x && ui.px < x + o.w() * 36) { it = o; grabX = ui.px - x; grabY = ui.py - trayY - (72 - o.h() * 36) / 2f - 2; }
                    x += o.w() * 36 + trayGap();
                }
                fromBag = false;
            }
            if (it != null) { drag = it; ox = it.x; oy = it.y; orot = it.rot; }
        }
        if (drag != null && !b.items.contains(drag) && !run.ground.contains(drag)) drag = null;      // used up while it was held
        if (drag == null) return;
        if (!ui.down && !ui.released) { letGo(); return; }
        if (ui.secondTap) turnDrag();
        if (ui.moved && ui.down && sel != drag) { sel = drag; a.au.play("pickup"); }
        if (ui.released) {
            Item d = drag;
            if (!ui.moved) {
                d.rot = orot;
                drag = null;
                long now = TimeUtils.millis();
                boolean twice = d == tapped && now - tappedAt < 400 && run.phase == Phase.LOOT;
                tapped = twice ? null : d;
                tappedAt = now;
                if (twice) { across(d); return; }
                sel = sel == d ? null : d;
                a.au.play("tap", .6f, 1.2f);
                return;
            }
            int[] c = target();
            drag = null;
            if (c != null && c[3] == 1) {
                b.items.remove(d);
                run.ground.remove(d);
                d.rot = c[2];
                b.place(d, c[0], c[1]);
                a.au.play("drop");
                if (b.links(d) > 0) { a.au.play("coin", .5f, 1.1f); fx.burst(gridX + (d.x + d.w() / 2f) * 36, gridY + (d.y + d.h() / 2f) * 36, 14, Defs.MATERIAL_RGB[Bag.mat(d)], 90); }
            } else if (c == null && fromBag && run.phase == Phase.LOOT && ui.py > trayY - 10) {
                toGround(d);
            } else { d.rot = orot; d.x = ox; d.y = oy; a.au.play("deny", .5f, 1); }
            run.snapshotDirty = true;
        }
    }

    private void toGround(Item d) {
        run.bag.remove(d);
        d.rot = d.rawH() > 2 ? 1 : 0;
        run.ground.add(d);
        revealN = Math.max(revealN, run.ground.size());
        a.au.play("drop", .7f, .8f);
    }

    /** A double tap sends a thing to the other side: bag to ground, or ground to the best spot in the bag. */
    private void across(Item d) {
        sel = null;
        if (run.bag.items.contains(d)) toGround(d);
        else if (run.bag.autoPlace(d)) { run.ground.remove(d); a.au.play("drop"); }
        else { sel = noRoom = d; a.au.play("deny"); fullUntil = TimeUtils.millis() + 1500; return; }
        run.snapshotDirty = true;
    }

    private void turnDrag() {
        float cx = drag.w() * 18 - grabX, cy = drag.h() * 18 - grabY;
        drag.rot = (drag.rot + 1) & 3;
        grabX = drag.w() * 18 - cx;
        grabY = drag.h() * 18 - cy;
        a.au.play("rotate");
    }

    private void dragged() {
        if (!ui.moved) return;
        g.item(drag, ui.px - grabX + 2, ui.py - grabY + 3, .35f);
        cells(drag, ui.px - grabX, ui.py - grabY, 1);
        g.item(drag, ui.px - grabX, ui.py - grabY, 1);
    }

    float trayX() {
        float w = 0;
        for (Item o : run.ground) w += o.w() * 36 + trayGap();
        return Math.max(X + 8, X + (CW - w + trayGap()) / 2);
    }

    /** Things on the ground huddle up, and overlap if they must, so that none is ever out of reach. */
    float trayGap() {
        float w = 0;
        for (Item o : run.ground) w += o.w() * 36;
        return run.ground.size() < 2 ? 8 : Math.min(8, (CW - 16 - w) / (run.ground.size() - 1));
    }

    private void tray() {
        g.patch("inset", X + 4, trayY - 1, CW - 8, 77);
        if (run.phase == Phase.LOOT) {
            if (run.ground.isEmpty()) g.text(g.small, run.room == Room.REST ? "The pool is clean. You drink deep." : run.room == Room.SHRINE ? "The shrine goes quiet." : "Nothing left on the ground.", X + CW / 2f, trayY + 33, MUTE, Align.center);
            float x = trayX();
            for (int i = 0; i < Math.min(run.ground.size(), (int) revealN); i++) {
                Item o = run.ground.get(i);
                float y = trayY + (72 - o.h() * 36) / 2f + 2, w = o.w() * 36;
                if (o.rarity >= 2) {
                    g.additive(true);
                    var r = g.reg("fx_beam");
                    g.color(Defs.RARITY_RGB[o.rarity], .30f + .1f * o.rarity + .08f * (float) Math.sin(t * 5 + i));
                    g.b.draw(r, x + w / 2 - 14 - o.rarity * 2, g.H - trayY - 74, 28 + o.rarity * 4, 74 + o.rarity * 14);
                    g.additive(false);
                }
                if (o != drag || !ui.moved) { cells(o, x, y, o == sel ? 1.8f : 1); g.item(o, x, y, 1); }
                x += w + trayGap();
            }
            return;
        }
        int y = trayY + 7;
        for (int i = 0; i < Math.min(3, run.foes.size()); i++) {
            Foe f = run.foes.get(i);
            g.text(g.small, f.def.name(), X + 14, y, f.elite ? 0xc276ff : BONE, Align.left);
            String s = f.boss() ? f.def.note() : f.def.trait().text;
            int w = g.width(g.small, f.def.name()) + 24;
            if (f.boss()) { g.para(g.small, s, X + 14, y + 18, CW - 28, DIM, Align.left); break; }
            if (!s.isEmpty()) { int k = s.indexOf(':'); String q = g.width(g.small, s) + w > CW - 20 && k > 0 ? s.substring(0, k) : s; g.text(g.small, q, X + CW - 14, y, DIM, Align.right); }
            y += 22;
        }
    }

    private static final String[] HINT = {
        "Every chamber stirs the Wake: richer loot, worse company.",
        "Drag or double tap loot to move it, or use Pack for me.",
        "Matching materials that touch are worth 10% more each.",
        "Whatever lies wholly on gold cells survives your death."};

    private void info(int y) {
        if (sel != null && !run.bag.items.contains(sel) && !run.ground.contains(sel)) sel = null;
        if (sel == null) {
            String s = run.phase == Phase.FIGHT ? a.save.parries < 3 ? "When the ring turns gold, press Brace to parry." : ""
                : run.room == Room.MERCHANT ? "The fence pays 75%. Your best finds are kept: tap one to sell it anyway." : a.save.runs < 4 ? HINT[run.chamber % 4] : "";
            g.para(g.small, s, X + 14, y + 4, CW - 28, DIM, Align.center);
            return;
        }
        int c = sel.kind == Item.USE ? BONE : Defs.RARITY_RGB[sel.rarity];
        g.text(g.small, sel.title(), X + 10, y + 3, c, Align.left);
        String s;
        if (sel.kind == Item.TREASURE) {
            int k = run.bag.links(sel);
            s = Defs.num(run.bag.value(sel) * run.st.worth) + " gold, " + Defs.MATERIAL[Bag.mat(sel)] + (k > 0 ? "  +" + k * 10 + "%" : "");
        } else if (sel.kind == Item.GEAR) {
            s = "Level " + sel.level + "  " + (a.save.worn[sel.gear().slot().ordinal()] == null ? "nothing worn" : Meta.gainText(Meta.gain(a.save, sel)) + " vs worn");
        } else s = Defs.USE_TEXT[sel.id];
        boolean two = sel.kind != Item.TREASURE, full = sel == noRoom && TimeUtils.millis() < fullUntil && run.ground.contains(sel);
        boolean auto = sel.kind == Item.USE && sel.id == 0 && a.save.up[Defs.U_AUTO] > 0;
        if (full) g.text(g.small, "No room in the bag", X + 10, y + 19, RED, Align.left);
        else if (auto) {
            g.text(g.small, "Heals 40% life", X + 10, y + 19, DIM, Align.left);
            if (ui.button(a.save.autoHeal ? "btn_gold" : "btn", a.save.autoHeal ? "Auto: on" : "Auto: off", X + CW - 128, y + 5, 66, 26, true)) a.save.autoHeal = !a.save.autoHeal;
        } else if (sel.kind == Item.USE) g.para(g.small, s, X + 10, y + 18, CW - 76, DIM, Align.left);
        else g.text(g.small, s, X + 10, y + 19, sel.kind == Item.TREASURE ? GOLD : s.contains("+") ? GREEN : DIM, Align.left);
        if (sel.kind == Item.USE && ui.button("btn_gold", "Use", X + CW - 58, y + 5, 50, 26, true)) { Item u = sel; act(() -> { if (run.useItem(u)) sel = null; else a.au.play("deny"); }); }
        if (sel != null && sel.kind == Item.GEAR && ui.button("btn_gold", "Wear", X + CW - 58, y + 5, 50, 26, true)) wear(sel);
        float bx = X + CW - (two ? 112 : 58);
        if (sel != null && sel.kind != Item.USE && run.bag.items.contains(sel)) {
            if (ui.button("Turn", bx, y + 5, 50, 26)) turn(sel);
            bx -= 54;
        }
        if (sel != null && sel.kind != Item.USE && run.room == Room.MERCHANT && run.phase == Phase.LOOT
            && ui.button("btn_gold", "Sell " + Defs.num(run.fencePrice(sel)), bx - 16, y + 5, 66, 26, true)) sold(run.sellHere(sel));
    }

    private void sold(double v) {
        a.au.play("sell");
        fx.coins(g.W / 2f, sceneH - 40, 30);
        fx.text("+" + Defs.num(v) + " gold", g.W / 2f, sceneH - 70, GOLD, true);
        sel = null;
        a.save.run = a.copy(run.snapshot());
        a.store();
    }

    private void turn(Item it) {
        int r0 = it.rot, x0 = it.x, y0 = it.y;
        for (int k = 1; k < 4; k++) {
            it.rot = (r0 + k) & 3;
            for (int d = 0; d < 9; d++) {
                int x = x0 + d % 3 * (d > 2 ? -1 : 1), y = y0 + d / 3;
                if (fitsWithout(it, x, y)) { it.x = x; it.y = y; a.au.play("rotate"); return; }
            }
        }
        it.rot = r0;
        a.au.play("deny");
    }

    private void wear(Item it) {
        int q = it.gear().slot().ordinal();
        Item old = a.save.worn[q];
        run.bag.remove(it);
        run.ground.remove(it);
        it.rot = 0;
        a.save.worn[q] = it;
        Meta.note(a.save, it);
        if (old != null && !run.bag.autoPlace(old)) {
            if (run.phase == Phase.LOOT) { old.rot = old.rawH() > 2 ? 1 : 0; run.ground.add(old); revealN = Math.max(revealN, run.ground.size()); }
            else if (!Meta.stow(a.save, old)) a.save.marrow += old.salvage();
        }
        double f = run.hp / run.st.life;
        run.st = Stats.of(a.save, run.boons);
        run.hp = f * run.st.life;
        a.au.play("equip");
        run.snapshotDirty = true;
        sel = null;
    }

    private void skills(int y) {
        int[] ks = {0, a.save.skills[0], a.save.skills[1], a.save.skills[2]};
        int w = (CW - 16 - 3 * 6) / 4;
        for (int i = 0; i < 4; i++) {
            int k = ks[i], x = X + 8 + i * (w + 6);
            Skill s = k < 0 ? null : Defs.SKILLS[k];
            boolean known = s != null && a.save.level >= s.level(), ready = known && run.cd[k] <= 0 && run.phase == Phase.FIGHT && walk <= 0;
            boolean hot = false;
            if (i == 0) for (Foe f : run.foes) hot |= f.wind >= 0 && f.wind < .42;
            boolean pr = ready && ui.down && ui.in(x, y, w, 62);
            g.patch(!known ? "btn_off" : pr ? "btn_down" : hot && ready ? "btn_gold" : i == 0 ? "btn_red" : "btn", x, y, w, 62);
            if (known) {
                g.icon("sk_" + s.key(), x + w / 2f, y + 24);
                if (run.cd[k] > 0) {
                    float f = (float) Math.min(1, run.cd[k] / s.cd());
                    g.rect(x + 4, y + 4, w - 8, 54 * f, 0x0b0610, .7f);
                    g.text(g.mid, String.valueOf((int) Math.ceil(run.cd[k] / (k == 0 ? 1 : run.st.haste))), x + w / 2f, y + 18, BONE, Align.center);
                }
                g.text(g.small, g.width(g.small, s.name()) > w - 8 ? s.name().substring(s.name().lastIndexOf(' ') + 1) : s.name(), x + w / 2f, y + 45, ready ? BONE : MUTE, Align.center);
            } else if (s != null) {
                g.icon("lock", x + w / 2f, y + 24);
                g.text(g.small, "Level " + s.level(), x + w / 2f, y + 45, MUTE, Align.center);
            }
            // skills answer to the press, not the release: a parry cannot wait for a finger to lift
            if (ui.live && ui.pressed && ui.in(x, y, w, 62)) { if (ready) act(() -> run.use(k)); else a.au.play("deny", .4f, 1); }
        }
    }

    private void doors(int y) {
        int n = run.doors.length, w = (CW - 16 - (n - 1) * 6) / n;
        for (int i = 0; i < n; i++) {
            Room q = run.doors[i];
            int x = X + 8 + i * (w + 6);
            boolean arm = confirmDoor == i;
            boolean pr = ui.held(x, y, w, 62);
            g.patch(pr ? "btn_down" : arm ? "btn_red" : q == Room.BOSS ? "btn_gold" : "btn", x, y, w, 62);
            g.icon(q.icon, x + w / 2f, y + 18);
            g.text(g.small, arm ? "Leave loot?" : q == Room.BOSS && n == 1 ? Defs.BOSSES[run.zone].name() : q.name, x + w / 2f, y + 33, BONE, Align.center);
            g.text(g.small, "+" + (int) Math.ceil(q.wake * run.st.wake) + " Wake", x + w / 2f, y + 46, q.wake > 8 ? 0xff9a3c : DIM, Align.center);
            if (ui.hit(x, y, w, 62)) {
                boolean good = false;
                for (Item it : run.ground) good |= it.rarity >= 2 || it.kind != Item.USE && fitsSomewhere(it);
                if (good && !arm) { confirmDoor = i; a.au.play("tap"); }
                else { go(q); return; }      // the doors are different ones now
            }
        }
    }

    private boolean fitsSomewhere(Item it) {
        int r0 = it.rot;
        for (int k = 0; k < 4; k++) {
            it.rot = k;
            for (int y = 0; y < run.bag.rows; y++) for (int x = 0; x < run.bag.cols; x++) if (run.bag.fits(it, x, y)) { it.rot = r0; return true; }
        }
        it.rot = r0;
        return false;
    }

    private void go(Room q) {
        a.au.play("tap");
        sel = null;
        confirmDoor = -1;
        run.events.clear();
        run.enter(q);
        arrive();
        run.events.removeIf(e -> e.type() == Ev.CLEAR);
        listen(new ArrayList<>(run.foes));
        if (run.phase == Phase.LOOT) { cleared(); reveal = 1.3f; }
    }

    private void buttons(int y) {
        int w = (CW - 16 - 12) / 3;
        boolean loot = run.phase == Phase.LOOT && walk <= 0;
        if (loot) {
            if (ui.button("Pack for me", X + 8, y, w, 28)) {
                revealN = Math.max(revealN, run.ground.size());
                run.bag.repack(run.ground);
                tidyGround();
                sel = null;
                a.au.play("equip");
                run.snapshotDirty = true;
            }
            if (run.room == Room.MERCHANT) {
                double all = run.fenceTotal();
                if (ui.button("btn_gold", all > 0 ? "Sell spare: " + Defs.num(all) : "Nothing spare", X + 14 + w, y, w, 28, all > 0)) sold(run.sellHere());
            } else g.text(g.small, "+" + Defs.num(run.xpGained) + " xp", X + 14 + w * 1.5f, y + 9, MUTE, Align.center);
            boolean chase = run.wake >= 60;
            if (ui.button(chase ? "btn_red" : "btn_gold", confirmOut ? "Sure?" : "Climb out", X + 20 + 2 * w, y, w, 28, true)) {
                boolean any = false;
                for (Item it : run.ground) any |= fitsSomewhere(it);
                if ((any || chase) && !confirmOut) { confirmOut = true; if (chase) banner("Restless", "Something will follow you up. Beat it, and you're out.", 2.6f); }
                else {
                    confirmOut = false;
                    run.events.clear();
                    if (!run.leave()) { arrive(); banner("Pursued", "One more fight between you and daylight.", 2.4f); }
                }
            }
        } else if (run.phase == Phase.FIGHT) {
            boolean can = a.save.up[Defs.U_AUTO] > 0;
            if (ui.button(can && a.save.auto ? "btn_gold" : "btn", can ? a.save.auto ? "Auto: on" : "Auto: off" : "Auto (camp)", X + 8, y, w, 28, can)) a.save.auto = !a.save.auto;
            StringBuilder b = new StringBuilder();
            int bx = X + 14 + w;
            for (Boon q : run.boons) { if (bx > X + CW - 24) break; g.scaled(g.reg("icon_" + q.icon), bx + 12, y + 14, 1, 0, WHITE, .9f); bx += 28; }
        }
    }

    private void boonBox() {
        g.rect(0, 0, g.W, g.H, 0x0b0610, .6f);
        int h = 62 + run.offer.length * 58, y = (g.H - h) / 2;
        g.patch("panel_gold", X + 14, y, CW - 28, h);
        g.text(g.mid, "Choose a boon", g.W / 2f, y + 14, 0xffe0a0, Align.center);
        g.text(g.small, "It lasts until you climb out, or don't.", g.W / 2f, y + 36, DIM, Align.center);
        for (int i = 0; i < run.offer.length; i++) {
            Boon q = run.offer[i];
            int by = y + 54 + i * 58, bw = CW - 48;
            boolean pr = ui.held(X + 24, by, bw, 52);
            g.patch(pr ? "btn_down" : "btn", X + 24, by, bw, 52);
            g.icon(q.icon, X + 48, by + 26);
            g.text(g.small, q.name, X + 72, by + 12, BONE, Align.left);
            g.text(g.small, q.text, X + 72, by + 29, TEAL, Align.left);
            if (ui.hit(X + 24, by, bw, 52)) {
                a.au.play("shrine");
                fx.burst(heroX(), ground() - 34, 40, TEAL, 130);
                run.events.clear();
                run.takeBoon(i);
                run.events.clear();
                cleared();
                return;
            }
        }
    }

    // ---------------------------------------------------------------- counting it out
    private void haulBox() {
        g.rect(0, 0, g.W, g.H, 0x0b0610, Math.min(.8f, haulT * 2));
        int n = haul.treasure.size() + haul.gear.size(), cols = (CW - 44) / 40, rows = Math.max(1, (n + cols - 1) / cols), lr = haul.died && !haul.lost.isEmpty() ? (haul.lost.size() + cols - 1) / cols : 0;
        int room = g.H - 20 - g.top, rest = 196 + rows * 40 + (haul.fresh.length > 0 ? 20 : 0), tips = 0, tipH = 0;
        // the advice matters more than the full list of what is gone
        if (!haul.tips.isEmpty()) while (lr > 1 && rest + 22 + lr * 40 + 22 + tipHeight(0) > room) lr--;
        rest += lr > 0 ? 22 + lr * 40 : 0;
        while (tips < Math.min(3, haul.tips.size()) && rest + 22 + tipH + tipHeight(tips) <= room) tipH += tipHeight(tips++);
        int h = Math.min(room, rest + (tips > 0 ? 22 + tipH : 0)), y = (g.H - h) / 2;
        g.patch("panel_gold", X + 8, y, CW - 16, h);
        g.text(g.title, haul.died ? "Left behind" : "Daylight", g.W / 2f, y + 12, haul.died ? RED : 0xffe0a0, Align.center);
        g.text(g.small, Defs.ZONE[haul.zone] + ", chamber " + haul.chamber + "   " + haul.kills + " slain   +" + Defs.num(haul.xp) + " xp", g.W / 2f, y + 48, DIM, Align.center);
        int yy = y + 66, i = 0, shown = (int) (haulT * 9);
        double sum = 0;
        for (int k = 0; k < haul.treasure.size() && i < shown; k++, i++) { slot(haul.treasure.get(k), X + 22 + i % cols * 40, yy + i / cols * 40, 1); sum += haul.value.get(k); }
        for (int k = 0; k < haul.gear.size() && i < shown; k++, i++) slot(haul.gear.get(k), X + 22 + i % cols * 40, yy + i / cols * 40, 1);
        int before = (int) ((haulT - com.badlogic.gdx.Gdx.graphics.getDeltaTime()) * 9);
        if (before != shown && shown <= n && shown > 0) a.au.play("coin", .6f, .9f + shown * .03f);
        if (n == 0) g.text(g.small, haul.died ? "It kept everything." : "Empty pockets, full lungs.", g.W / 2f, yy + 14, MUTE, Align.center);
        yy += rows * 40 + 4;
        if (lr > 0) {
            g.text(g.small, haul.lost.size() > lr * cols ? "Lost to the body: " + haul.lost.size() + " things" : "Lost to the body", g.W / 2f, yy + 2, RED, Align.center);
            yy += 18;
            for (int k = 0; k < Math.min(haul.lost.size(), lr * cols); k++) slot(haul.lost.get(k), X + 22 + k % cols * 40, yy + k / cols * 40, .35f);
            yy += lr * 40 + 4;
        }
        if (haul.fresh.length > 0) { g.text(g.small, "New to the codex: " + (haul.fresh.length > 2 ? haul.fresh.length + " treasures" : String.join(", ", haul.fresh)), g.W / 2f, yy + 2, TEAL, Align.center); yy += 20; }
        g.icon("gold", g.W / 2f - 46, yy + 16);
        g.text(g.mid, Defs.num(shown >= haul.treasure.size() ? haul.gold : sum), g.W / 2f - 22, yy + 8, GOLD, Align.left);
        String s = haul.record ? "Best haul yet!" : haul.salvaged > 0 ? haul.salvaged + " broken down for " + Defs.num(haul.marrow) + " marrow" : "";
        g.text(g.small, s, g.W / 2f, yy + 34, haul.record ? 0xffe88a : DIM, Align.center);
        if (tips > 0) {
            yy += 52;
            g.text(g.small, "To get further", g.W / 2f, yy, 0xffe0a0, Align.center);
            yy += 18;
            for (int k = 0; k < tips; k++) {
                g.icon(haul.tips.get(k).icon(), X + 32, yy + tipHeight(k) / 2f - 2);
                g.para(g.small, haul.tips.get(k).text(), X + 50, yy + (tipHeight(k) - 4 - g.paraHeight(g.small, haul.tips.get(k).text(), CW - 76)) / 2, CW - 76, BONE, Align.left);
                yy += tipHeight(k);
            }
        }
        if (ui.button("btn_gold", "Back to camp", g.W / 2f - 75, y + h - 48, 150, 34, true) || ui.back) { ui.back = false; a.toCamp(); }
    }

    private int tipHeight(int k) { return Math.max(26, g.paraHeight(g.small, haul.tips.get(k).text(), CW - 76)) + 6; }

    private void slot(Item it, float x, float y, float al) {
        g.patch("plate", x, y, 38, 38, it.kind == Item.USE ? 0x9ab8a8 : Defs.RARITY_RGB[it.rarity], al);
        g.sprite(g.reg(it.key().replace("item_", "thumb_")), x + 2, y + 2, WHITE, al);
    }

    void bannerBack() { if (haul == null) banner("No way back", "Finish the chamber, then climb out.", 1.6f); }
}
