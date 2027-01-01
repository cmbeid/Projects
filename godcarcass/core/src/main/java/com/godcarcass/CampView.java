package com.godcarcass;

import static com.godcarcass.Gfx.*;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.utils.Align;
import com.godcarcass.Defs.*;
import java.util.ArrayList;
import java.util.Comparator;

/** Outside the wound: a fire, five tabs and everything you've carried out so far. */
class CampView {
    final Godcarcass a;
    final Gfx g;
    final Ui ui;
    final Fx fx = new Fx();
    int tab, sub;                    // sub: which page of the current tab
    private float t;
    private int X, CW, top, bodyY, bodyH;
    Item pick;               // the piece of gear being looked at
    Runnable modal;          // draws whatever is on top
    private int codexPick = -1, zone, armed;
    private boolean[] keep = new boolean[6];
    private float armT;
    private int stashSort;

    CampView(Godcarcass a) { this.a = a; g = a.g; ui = a.ui; }

    void enter() {
        tab = 0;
        sub = 0;
        pick = null;
        modal = null;
        zone = Math.min(a.save.zone, a.save.unlocked - 1);
        if (a.awaySec > 0) modal = this::awayBox;
    }

    private static final String[] TABS = {"descend", "looter", "camp", "crew", "codex"};
    private static final String[] TAB_NAME = {"Descend", "Looter", "Camp", "Crew", "Codex"};

    void draw(float dt) {
        Save s = a.save;
        t += dt;
        armT = Math.max(0, armT - dt);
        if (armT == 0) armed = 0;
        fx.update(dt);
        CW = Math.min(g.W, 400);
        X = (g.W - CW) / 2;
        top = g.top;
        boolean live = ui.live;
        Runnable m0 = modal;
        if (m0 != null) ui.live = false;
        int nav = g.H - g.bottom - 52;
        int sceneH = tab == 0 ? Math.max(top + 150, Math.min(330, nav - 330)) : top + 136;
        scene(sceneH);
        header();
        g.patch("panel", X - 4, sceneH, CW + 8, g.H - sceneH + 8);
        bodyY = sceneH + 8;
        bodyH = nav - bodyY - 4;
        switch (tab) {
            case 0 -> descend();
            case 1 -> looter();
            case 2 -> camp();
            case 3 -> crew();
            default -> codex();
        }
        int w = CW / 5;
        for (int i = 0; i < 5; i++) {
            int x = X + i * w;
            boolean locked = i == 3 && s.bossKills[0] == 0;
            g.patch(i == tab ? "btn_gold" : "btn", x + 1, nav, w - 2, 50);
            g.icon(locked ? "lock" : TABS[i], x + w / 2f, nav + 18);
            g.text(g.small, TAB_NAME[i], x + w / 2f, nav + 36, i == tab ? 0xfff0c0 : BONE, Align.center);
            if (badge(i)) { g.rect(x + w - 14, nav + 4, 9, 9, INK, 1); g.rect(x + w - 13, nav + 5, 7, 7, (int) (t * 3) % 2 == 0 ? 0xff5a3a : 0xffb03c, 1); }
            if (ui.hit(x, nav, w, 50)) { tab = i; sub = 0; pick = null; a.au.play("tab"); }
        }
        fx.draw(g);
        fx.drawText(g);
        if (m0 != null) {
            ui.live = live;
            g.rect(0, 0, g.W, g.H, INK, .72f);
            m0.run();
            if (ui.back) { ui.back = false; if (modal == m0) modal = null; }
        } else if (ui.back) {
            if (tab != 0) tab = 0;
            else { a.store(); Gdx.app.exit(); }
        }
    }

    private boolean badge(int i) {
        Save s = a.save;
        return switch (i) {
            case 0 -> Meta.goalReady(s);
            case 1 -> s.talentPoints > 0 || better();
            case 2 -> { for (int u = 0; u < Defs.UPGRADES.length; u++) if (usable(u) && s.up[u] < Defs.UPGRADES[u].max() && s.gold >= Meta.upCost(s, u)) yield true; yield false; }
            case 3 -> s.bossKills[0] > 0 && (!s.crewFinds.isEmpty() || Meta.crewCount(s) == 0 && s.gold >= Defs.CREW[0].cost());
            default -> false;
        };
    }

    private boolean usable(int u) { return u != Defs.U_CREW && u != Defs.U_NIGHT || a.save.bossKills[0] > 0; }
    private boolean better() { for (Item i : a.save.stash) if (Meta.better(a.save, i)) return true; return false; }

    // ---------------------------------------------------------------- the view outside
    private void scene(int h) {
        g.clip(0, 0, g.W, h);
        g.layer("camp_far", 40 + t * 1.5f, h, 1);
        g.layer("camp_mid", 120, h, 1);
        g.layer("camp_floor", 60, h, 1);
        int gy = h - 32, hx = g.W / 2;
        Item w = a.save.worn[0];
        g.sprite(g.reg("fx_shadow"), hx - 62, gy - 7, WHITE, 1);
        g.sprite(g.frame("hero_" + (w == null ? "blade" : w.gear().key()) + "_idle", (int) (t * 6) % 6), hx - 84, gy - 83, WHITE, 1);
        g.sprite(g.frame("fx_fire", (int) (t * 10) % 4), hx + 2, gy - 36, WHITE, 1);
        g.unclip();
        if (Math.random() < .2) fx.ember(hx + 22 + (float) Math.random() * 10 - 5, gy - 22, 0xff9a3c);
        g.lightsBegin(0x82729a);
        float f = (float) (Math.sin(t * 11) * .04 + Math.sin(t * 27) * .03);
        g.light(hx + 22, gy - 16, 170, 0xffa050, .72f + f);
        g.light(hx - 30, gy - 20, 80, 0xffd890, .4f + f);
        g.lightsEnd(h);
    }

    private void header() {
        Save s = a.save;
        int y = top + 4;
        g.rect(0, 0, g.W, y + 41, INK, .55f);
        int x = X + 6;
        x += coin("gold", s.gold, x, y, GOLD);
        x += coin("marrow", s.marrow, x, y, 0xf2a085);
        if (s.beat > 0 || s.ichor > 0) coin("ichor", s.ichor, x, y, 0xffdc6a);
        if (ui.hit(X + CW - 36, y - 2, 34, 32)) { a.au.play("tap"); modal = this::settings; }
        g.icon("gear", X + CW - 19, y + 13);
        g.text(g.small, "Level " + s.level, X + 10, y + 27, BONE, Align.left);
        g.bar(X + 70, y + 26, CW - 112, 11, s.xp / Defs.xpFor(s.level), 0x955fc0);
    }

    private int coin(String icon, double v, int x, int y, int c) {
        g.scaled(g.reg("icon_" + icon), x + 12, y + 11, 1, 0, WHITE, 1);
        return 32 + g.text(g.small, Defs.num(v), x + 28, y + 7, c, Align.left) + 8;
    }

    private void pay(String sfx, float x, float y, int c) { a.au.play(sfx); fx.burst(x, y, 12, c, 90); a.storeSoon(); }

    // ---------------------------------------------------------------- Descend
    private void descend() {
        Save s = a.save;
        int y = bodyY;
        // the current goal
        if (s.goal < Meta.GOALS.length) {
            Meta.Goal q = Meta.GOALS[s.goal];
            boolean ok = Meta.goalReady(s);
            g.patch(ok ? "panel_gold" : "inset", X + 6, y, CW - 12, 42);
            g.text(g.small, q.text(), X + 16, y + 8, ok ? 0xffe0a0 : BONE, Align.left);
            StringBuilder r = new StringBuilder();
            if (q.gold() > 0) r.append(Defs.num(q.gold())).append(" gold  ");
            if (q.marrow() > 0) r.append(Defs.num(q.marrow())).append(" marrow  ");
            if (q.ichor() > 0) r.append(Defs.num(q.ichor())).append(" ichor");
            g.text(g.small, r.toString(), X + 16, y + 24, GOLD, Align.left);
            if (ok && ui.button("btn_gold", "Claim", X + CW - 74, y + 7, 58, 28, true)) { Meta.claimGoal(s); a.au.play("level"); fx.coins(X + CW - 46, y + 10, 18); a.storeSoon(); }
            y += 47;
        }
        // the zone
        zone = Math.max(0, Math.min(5, zone));
        int cardH = Math.min(230, bodyY + bodyH - y - 52);
        boolean open = zone < s.unlocked;
        String key = Defs.ZONE_KEY[zone];
        g.patch("panel_gold", X + 6, y, CW - 12, cardH);
        g.clip(X + 10, y + 4, CW - 20, cardH - 8);
        float bot = y + cardH + 34;
        g.b.setColor(1, 1, 1, 1);
        g.keepBg("camp", key);
        g.layer(key + "_far", 60 + t * 3, bot, 1);
        g.layer(key + "_mid", 60 + t * 7, bot, 1);
        g.layer(key + "_floor", 60 + t * 12, bot, 1);
        g.rect(X, y, CW, cardH, INK, open ? .42f : .86f);
        g.rect(X, y, CW, 58, INK, .4f);
        g.unclip();
        g.text(g.title, Defs.ZONE[zone], g.W / 2f, y + 12, open ? 0xffe0a0 : MUTE, Align.center);
        if (open) {
            g.para(g.small, Defs.ZONE_LINE[zone], X + 44, y + 50, CW - 88, BONE, Align.center);
            int my = y + cardH - 16;
            if (cardH > 140) for (int i = 0; i < 4; i++) {
                boolean met = s.kills[zone * 5 + i] > 0;
                var r = g.frame("mon_" + zone + "_" + i + "_idle", (int) (t * 6 + i) % 6);
                g.sprite(r, X + CW / 2f + (i - 1.5f) * 74 - 48, my - 84, met ? WHITE : 0x0b0610, 1);
            }
            if (cardH > 120) {
                g.text(g.small, s.best[zone] > 0 ? "Deepest: " + s.best[zone] : "Untouched", X + 18, y + cardH - 18, DIM, Align.left);
                g.text(g.small, s.bossThisLife[zone] ? "Boss slain" : "Boss at 10", X + CW - 18, y + cardH - 18, s.bossThisLife[zone] ? GREEN : 0xff9a7a, Align.right);
            }
        } else {
            g.icon("lock", g.W / 2f, y + cardH / 2f + 4);
            g.text(g.small, "Slay " + Defs.BOSSES[zone - 1].name() + " to open", g.W / 2f, y + cardH / 2f + 26, DIM, Align.center);
        }
        if (zone > 0 && ui.button("<", X + 12, y + cardH / 2 - 20, 28, 40)) { zone--; }
        if (zone < 5 && ui.button(">", X + CW - 40, y + cardH / 2 - 20, 28, 40)) { zone++; }
        y += cardH + 6;
        if (s.run != null) {
            if (ui.button("btn_gold", "Resume: " + Defs.ZONE[s.run.zone] + " " + s.run.chamber, X + 6, y, CW - 90, 40, true)) { a.au.play("door"); a.resumeRun(); }
            if (ui.button("btn_red", armed == 1 ? "Sure?" : "Abandon", X + CW - 80, y, 74, 40, true)) { if (armed == 1) { s.run = null; armed = 0; a.store(); } else { armed = 1; armT = 3; } }
        } else if (ui.button("btn_gold", open ? "Descend" : "Sealed", X + 6, y, CW - 12, 42, open)) a.descend(zone);
    }

    // ---------------------------------------------------------------- Looter
    private boolean pages(String... n) {
        int w = (CW - 12) / n.length;
        for (int i = 0; i < n.length; i++) {
            if (ui.button(sub == i ? "btn_gold" : "btn", n[i], X + 6 + i * w, bodyY, w - 3, 24, true)) { sub = i; pick = null; }
        }
        return true;
    }

    private void looter() {
        pages("Gear", a.save.talentPoints > 0 ? "Talents (" + a.save.talentPoints + ")" : "Talents", "Skills", "Stats");
        switch (sub) { case 0 -> gear(); case 1 -> talents(); case 2 -> skills(); default -> stats(); }
    }

    private void thumb(Item it, float x, float y, int sz, boolean on) {
        g.patch("plate", x, y, sz, sz, it == null ? 0x5d463f : Defs.RARITY_RGB[it.rarity], 1);
        if (it == null) return;
        g.sprite(g.reg(it.key().replace("item_", "thumb_")), x + (sz - 34) / 2f, y + (sz - 34) / 2f, WHITE, 1);
        if (it.plus > 0) g.text(g.small, "+" + it.plus, x + sz - 4, y + sz - 13, 0xffe88a, Align.right);
        if (it.locked) g.rect(x + 4, y + 4, 4, 4, GOLD, 1);
        if (on) g.patch("outline", x - 2, y - 2, sz + 4, sz + 4, 0xffe88a, 1);
    }

    private void gear() {
        Save s = a.save;
        int y = bodyY + 30, w = (CW - 12) / 6;
        for (int i = 0; i < 6; i++) {
            float x = X + 6 + i * w + (w - 44) / 2f;
            thumb(s.worn[i], x, y, 44, pick != null && pick == s.worn[i]);
            g.text(g.small, Defs.SLOT_NAME[i], x + 22, y + 47, MUTE, Align.center);
            if (ui.hit(x, y, 44, 58) && s.worn[i] != null) { pick = s.worn[i]; a.au.play("tap"); }
        }
        y += 64;
        g.text(g.small, "Stash " + s.stash.size() + " / " + Meta.STASH, X + 10, y + 7, DIM, Align.left);
        if (ui.button("Wear best", X + CW - 226, y, 72, 24)) {
            if (Meta.wearBest(s)) pay("equip", g.W / 2f, bodyY + 50, GOLD); else a.au.play("deny");
        }
        String[] srt = {"Newest", "Power", "Rarity"};
        if (ui.button(srt[stashSort], X + CW - 151, y, 60, 24)) stashSort = (stashSort + 1) % 3;
        if (ui.button("btn_red", "Break down", X + CW - 88, y, 82, 24, true)) modal = this::breakBox;
        y += 29;
        ArrayList<Item> l = new ArrayList<>(s.stash);
        if (stashSort == 0) java.util.Collections.reverse(l);
        else if (stashSort == 1) l.sort(Comparator.comparingDouble((Item i) -> -Meta.gain(s, i)));
        else l.sort(Comparator.comparingDouble((Item i) -> -i.rarity * 1e6 - i.level));
        int cols = (CW - 14) / 44, h = bodyY + bodyH - y, m = (CW - cols * 44) / 2;
        int rows = Math.max(1, (l.size() + cols - 1) / cols);
        float o = ui.scrollBegin("stash", X, y, CW, h, rows * 44 + 4);
        if (l.isEmpty()) g.para(g.small, "Gear you carry out ends up here.", X + 30, y + 24, CW - 60, MUTE, Align.center);
        for (int i = 0; i < l.size(); i++) {
            float x = X + m + i % cols * 44, yy = y + 2 + i / cols * 44 - o;
            Item it = l.get(i);
            thumb(it, x, yy, 41, it == pick);
            if (Meta.better(s, it)) { g.rect(x + 32, yy + 4, 5, 2, GREEN, 1); g.rect(x + 33, yy + 3, 3, 1, GREEN, 1); g.rect(x + 34, yy + 6, 1, 3, GREEN, 1); }
            if (ui.hit(x, yy, 41, 41)) { pick = it; a.au.play("tap"); }
        }
        ui.scrollEnd();
        if (pick != null) modal = this::gearBox;
    }

    void breakBox() {
        Save s = a.save;
        int h = 216, y = (g.H - h) / 2;
        g.patch("panel_gold", X + 20, y, CW - 40, h);
        g.text(g.mid, "Break down", g.W / 2f, y + 12, 0xffe0a0, Align.center);
        g.para(g.small, "Everything up to a rarity, except locked pieces and upgrades to what you wear.", X + 34, y + 34, CW - 68, DIM, Align.center);
        for (int i = 0; i < 4; i++) {
            int n = 0;
            for (Item it : s.stash) if (!it.locked && it.rarity <= i && !Meta.better(s, it)) n++;
            if (ui.button("btn", "Up to " + Defs.RARITY[i] + "  (" + n + ")", X + 40, y + 70 + i * 27, CW - 80, 25, n > 0)) { double b = s.marrow; Meta.salvageAll(s, i); pay("spike", g.W / 2f, y + 80, 0xf2a085); fx.text("+" + Defs.num(s.marrow - b) + " marrow", g.W / 2f, y - 10, 0xf2a085, true); modal = null; }
        }
        if (ui.button("Close", g.W / 2f - 45, y + h - 34, 90, 26)) modal = null;
    }

    void gearBox() {
        Save s = a.save;
        Item it = pick;
        if (it == null) { modal = null; return; }
        Defs.Gear d = it.gear();
        boolean worn = s.worn[d.slot().ordinal()] == it;
        Item w = worn ? null : s.worn[d.slot().ordinal()];
        int cmp = w == null ? 0 : Compare.height(g, s, it, w, CW - 48);
        int h = w != null ? cmp + 126 : 217 + it.affix.length * 15 + (it.power >= 0 ? 30 : 0), y = Math.max(g.top + 8, (g.H - h) / 2);
        g.patch("panel_gold", X + 12, y, CW - 24, h);
        if (w != null) Compare.draw(g, s, it, w, "This", X + 24, y + 14, CW - 48);
        else {
            int c = Defs.RARITY_RGB[it.rarity];
            thumb(it, X + 24, y + 14, 48, false);
            g.text(g.mid, it.title(), X + 82, y + 16, c, Align.left);
            g.text(g.small, Defs.RARITY[it.rarity] + " " + d.name() + ", level " + it.level, X + 82, y + 38, DIM, Align.left);
            int yy = y + 70;
            yy += g.para(g.small, d.text(), X + 24, yy, CW - 48, DIM, Align.left) + 3;
            yy = stat("Damage", it.gearPower(), yy);
            yy = stat("Life", it.gearLife(), yy);
            yy = stat("Armor", it.gearArmor(), yy);
            yy = stat("Luck", it.gearLuck(), yy);
            for (int i = 0; i < it.affix.length; i++) { g.text(g.small, "+" + Defs.one(it.roll[i]) + "% " + Affix.values()[it.affix[i]].label, X + 24, yy, 0x9ad0ff, Align.left); yy += 15; }
            if (it.power >= 0) yy += g.para(g.small, Power.values()[it.power].text, X + 24, yy, CW - 48, 0xffe27a, Align.left) + 2;
        }
        int by = y + h - 100, bw = (CW - 48 - 6) / 2, bx = X + 24;
        double fc = it.upgradeCost(), rc = Meta.rerollCost(it);
        if (ui.repeater("btn_gold", it.plus >= 10 ? "Fully forged" : "Forge +1: " + Defs.num(fc) + " marrow", bx, by, bw, 28, it.plus < 10 && s.marrow >= fc)) { Meta.forge(s, it); pay("buy", X + 48, y + 38, GOLD); }
        if (ui.button("btn", it.affix.length == 0 ? "Nothing to reroll" : "Reroll: " + Defs.num(rc) + " marrow", bx + bw + 6, by, bw, 28, it.affix.length > 0 && s.marrow >= rc)) { Meta.reroll(s, it, a.rnd); pay("rotate", X + 48, y + 38, 0x9ad0ff); }
        if (!worn) {
            if (ui.button("btn_gold", "Wear", bx, by + 31, bw, 28, true)) { Meta.equip(s, it); pay("equip", X + 48, y + 38, GOLD); }
            if (ui.button("btn_red", "Break: " + Defs.num(it.salvage()) + " marrow", bx + bw + 6, by + 31, bw, 28, !it.locked)) { Meta.salvage(s, it); pay("spike", X + 48, y + 38, 0xf2a085); pick = null; modal = null; }
        } else g.text(g.small, "You're wearing this.", g.W / 2f, by + 40, MUTE, Align.center);
        if (ui.button(it.locked ? "btn_gold" : "btn", it.locked ? "Locked" : "Lock", bx, by + 62, bw, 26, true)) { it.locked = !it.locked; a.storeSoon(); }
        if (ui.button("Close", bx + bw + 6, by + 62, bw, 26) || ui.back) { pick = null; modal = null; ui.back = false; }
    }

    private int stat(String n, double v, int y) {
        if (v <= 0) return y;
        g.text(g.small, n, X + 24, y, BONE, Align.left);
        g.text(g.small, Defs.num(v), X + 110, y, WHITE, Align.left);
        return y + 15;
    }

    private int tSel = 0;

    private void talents() {
        Save s = a.save;
        int y = bodyY + 32, w = (CW - 12) / 3;
        int rowH = Math.max(46, Math.min(62, (bodyH - 32 - 96) / 5));
        for (int b = 0; b < 3; b++) {
            float cx = X + 6 + b * w + w / 2f;
            g.text(g.small, Defs.BRANCH[b] + "  " + Meta.branchPoints(s, b), cx, y, Defs.BRANCH_RGB[b], Align.center);
            for (int i = 0; i < 5; i++) {
                int k = b * 5 + i;
                Talent q = Defs.TALENTS[k];
                boolean open = Meta.branchPoints(s, b) >= Meta.talentNeed(k);
                float yy = y + 14 + i * rowH;
                if (i > 0) g.rect(cx - 1, yy - rowH + 42, 2, rowH - 42, open ? Defs.BRANCH_RGB[b] : 0x3a2830, 1);
                g.patch("plate", cx - 21, yy, 42, 42, s.talent[k] >= q.max() ? 0xffd86a : s.talent[k] > 0 ? Defs.BRANCH_RGB[b] : open ? 0x8a7468 : 0x3a2c34, 1);
                g.centered(g.reg("icon_" + q.icon()), cx, yy + 19, open ? WHITE : 0x5a4a54, 1);
                g.text(g.small, s.talent[k] + "/" + q.max(), cx + 25, yy + 16, s.talent[k] > 0 ? BONE : MUTE, Align.left);
                if (tSel == k) g.patch("outline", cx - 23, yy - 2, 46, 46, 0xffe88a, 1);
                if (ui.hit(cx - 30, yy, 60, 44)) { tSel = k; a.au.play("tap"); }
            }
        }
        Talent q = Defs.TALENTS[tSel];
        int dy = bodyY + bodyH - 66;
        g.patch("inset", X + 6, dy, CW - 12, 64);
        g.text(g.small, q.name(), X + 16, dy + 8, Defs.BRANCH_RGB[q.branch()], Align.left);
        g.para(g.small, q.text() + (q.max() > 1 ? " a rank" : ""), X + 16, dy + 24, CW - 120, BONE, Align.left);
        int need = Meta.talentNeed(tSel);
        boolean open = Meta.branchPoints(s, q.branch()) >= need;
        if (!open) g.text(g.small, "Needs " + need + " points in " + Defs.BRANCH[q.branch()], X + 16, dy + 50, RED, Align.left);
        if (ui.repeater("btn_gold", s.talent[tSel] >= q.max() ? "Mastered" : "Learn", X + CW - 90, dy + 6, 78, 26, s.talentPoints > 0 && open && s.talent[tSel] < q.max())) { Meta.learn(s, tSel); pay("buy", X + 6 + q.branch() * w + w / 2f, y + 34 + tSel % 5 * rowH, Defs.BRANCH_RGB[q.branch()]); }
        if (ui.button("Unlearn all", X + CW - 90, dy + 34, 78, 24)) { Meta.unlearn(s); a.au.play("back"); a.storeSoon(); }
    }

    private void skills() {
        Save s = a.save;
        int y = bodyY + 32, h = bodyH - 32;
        float o = ui.scrollBegin("skills", X, y, CW, h, skillsH);
        g.text(g.small, "Brace is always ready. Choose three more.", g.W / 2f, y + 2 - o, DIM, Align.center);
        float yy = y + 18 - o;
        for (int k = 0; k < 6; k++) {
            Skill q = Defs.SKILLS[k];
            int rh = Math.max(66, 32 + g.paraHeight(g.small, q.text(), CW - 142));
            boolean on = k == 0, known = s.level >= q.level();
            for (int e : s.skills) on |= e == k;
            g.patch(on ? "panel_gold" : "panel", X + 6, yy, CW - 14, rh);
            g.icon(known ? "sk_" + q.key() : "lock", X + 30, yy + 28);
            g.text(g.small, Defs.one(q.cd()) + "s", X + 30, yy + 50, MUTE, Align.center);
            g.text(g.small, q.name(), X + 54, yy + 9, known ? 0xffe0a0 : MUTE, Align.left);
            g.para(g.small, known ? q.text() : "Unlocks at level " + q.level() + ".", X + 54, yy + 24, CW - 142, known ? BONE : MUTE, Align.left);
            if (k > 0 && known && ui.button(on ? "btn_red" : "btn_gold", on ? "Drop" : "Take", X + CW - 74, yy + 22, 58, 28, true)) {
                if (on) { for (int i = 0; i < 3; i++) if (s.skills[i] == k) s.skills[i] = -1; }
                else {
                    int free = -1;
                    for (int i = 0; i < 3; i++) if (s.skills[i] < 0 || s.level < Defs.SKILLS[s.skills[i]].level()) { free = i; break; }
                    s.skills[free < 0 ? 2 : free] = k;
                }
                a.storeSoon();
            }
            yy += rh + 3;
        }
        skillsH = (int) (yy + o - y) + 4;
        ui.scrollEnd();
    }

    private int skillsH = 500, upsH = 700, stigH = 700;

    private void stats() {
        Save s = a.save;
        Stats q = Stats.of(s, null);
        String[][] r = {{"Damage", Defs.num(q.damage)}, {"Attacks per second", Defs.one(q.speed / 1.05)}, {"Damage per second", Defs.num(q.dps() / 1.05)}, {"Critical chance", Defs.one(q.crit) + "%"}, {"Critical damage", Math.round(q.critDmg * 100) + "%"},
            {"Life", Defs.num(q.life)}, {"Armor", Defs.num(q.armor)}, {"Life steal", Defs.one(q.steal * 100) + "%"}, {"Restored each chamber", Math.round(q.rest * 100) + "%"}, {"Skill haste", "+" + Math.round(q.haste * 100 - 100) + "%"},
            {"Luck", "+" + Math.round(q.luck * 100) + "%"}, {"Treasure value", "+" + Math.round(q.worth * 100 - 100) + "%"}, {"Experience", "+" + Math.round(q.xp * 100 - 100) + "%"}, {"Wake gained", Math.round(q.wake * 100) + "%"}, {"Chance to lose an item on death", Math.round(q.insure * 100) + "%"},
            {"", ""}, {"Descents", "" + s.runs}, {"Deaths", "" + s.deaths}, {"Parries", "" + s.parries}, {"Best haul", Defs.num(s.bestHaul)}, {"Gold ever earned", Defs.num(s.goldEver)}, {"Heartbeats", "" + s.beat}};
        int y = bodyY + 32;
        float o = ui.scrollBegin("stats", X, y, CW, bodyH - 32, r.length * 19 + 8);
        for (int i = 0; i < r.length; i++) {
            float yy = y + 5 + i * 19 - o;
            if (i % 2 == 0) g.rect(X + 8, yy - 4, CW - 18, 19, 0x2a1a28, .7f);
            g.text(g.small, r[i][0], X + 16, yy, BONE, Align.left);
            g.text(g.small, r[i][1], X + CW - 20, yy, 0xffe0a0, Align.right);
        }
        ui.scrollEnd();
    }

    // ---------------------------------------------------------------- Camp
    private void camp() {
        pages("Upgrades", "Heartbeat");
        if (sub == 0) upgrades(); else heart();
    }

    private void upgrades() {
        Save s = a.save;
        int y = bodyY + 30, h = bodyH - 30;
        float o = ui.scrollBegin("up", X, y, CW, h, upsH), yy = y + 2 - o;
        for (int i = 0; i < Defs.UPGRADES.length; i++) {
            if (!usable(i)) continue;
            Upgrade u = Defs.UPGRADES[i];
            boolean max = s.up[i] >= u.max();
            double c = Meta.upCost(s, i);
            int rh = Math.max(47, 29 + g.paraHeight(g.small, u.text(), CW - 158));
            if (yy > y - rh && yy < y + h) {
                g.patch("panel", X + 6, yy, CW - 14, rh);
                g.icon(u.icon(), X + 28, yy + 23);
                g.text(g.small, u.name() + (u.max() == 1 ? "" : "  " + s.up[i] + (u.max() < 100 ? "/" + u.max() : "")), X + 50, yy + 8, 0xffe0a0, Align.left);
                g.para(g.small, u.text(), X + 50, yy + 22, CW - 158, BONE, Align.left);
                if (ui.repeater("btn_gold", max ? "Done" : Defs.num(c), X + CW - 96, yy + 9, 80, 29, !max && s.gold >= c)) { Meta.buyUp(s, i); pay("buy", X + 28, yy + 23, GOLD); }
            }
            yy += rh + 2;
        }
        upsH = (int) (yy + o - y) + 4;
        ui.scrollEnd();
    }

    private void heart() {
        Save s = a.save;
        int y = bodyY + 30, h = bodyH - 30;
        float o = ui.scrollBegin("heart", X, y, CW, h, stigH);
        float yy = y + 2 - o;
        String how = "One beat, and the body grows back: richer, and worse. You lose gold, marrow, gear, levels and camp upgrades. Ichor, stigmata, the crew and the codex stay.";
        int next = Meta.nextBoss(s), th = 40 + g.paraHeight(g.small, how, CW - 100), ph = th + 20 + 15 * (3 + (s.beat > 0 ? 1 : 0) + (next >= 0 ? 1 : 0));
        g.patch("panel_gold", X + 6, yy, CW - 14, ph + 38);
        float p = (float) Math.pow(Math.max(0, Math.sin(t * 3)), 8);
        g.additive(true);
        g.scaled(g.reg("fx_glow"), X + 38, yy + 44, 1.4f + p * .5f, 0, 0xff4a3a, .3f + p * .3f);
        g.additive(false);
        g.scaled(g.reg("icon_beat"), X + 38, yy + 44, p > .5f ? 2 : 2, 0, WHITE, 1);
        g.text(g.mid, "The Heart Beats", X + 76, yy + 12, 0xffe0a0, Align.left);
        g.para(g.small, how, X + 76, yy + 32, CW - 100, BONE, Align.left);
        boolean can = Meta.canBeat(s);
        float ry = yy + th + 2;
        double deep = Meta.ichorDepth(s.lifeDepth);
        ry = ichorRow("Deepest chamber: depth " + Defs.one(s.lifeDepth), "+" + Defs.one(deep), ry, BONE);
        if (s.beat > 0) ry = ichorRow("Past Heartbeats: +" + Math.round(Meta.BEAT_ICHOR * 100 * s.beat) + "% of that", "+" + Defs.one(deep * Meta.BEAT_ICHOR * s.beat), ry, BONE);
        int slain = Meta.bosses(s);
        ry = ichorRow("Bosses this life: " + slain + " x 2", "+" + slain * 2, ry, BONE);
        ry = ichorRow("Ichor, rounded down", Defs.num(Math.floor(deep * (1 + Meta.BEAT_ICHOR * s.beat) + slain * 2)), ry, 0xffdc6a);
        if (next >= 0) ichorRow("After " + Defs.BOSSES[next].name(), Defs.num(Meta.ichorWith(s, next)), ry, TEAL);
        if (ui.button("btn_red", can ? "Let it beat: +" + Defs.num(Meta.ichorFor(s)) + " ichor" : "Slay the Hunger to reach the pulse", X + 18, yy + ph, CW - 38, 28, can)) { keep = new boolean[6]; int k = s.stigma[Defs.S_HEIR]; for (int i : new int[]{0, 3, 2, 5, 1, 4}) if (k > 0 && s.worn[i] != null) { keep[i] = true; k--; } modal = this::beatBox; }
        yy += ph + 44;
        for (int i = 0; i < Defs.STIGMATA.length; i++) {
            Stigma q = Defs.STIGMATA[i];
            boolean max = s.stigma[i] >= q.max();
            double c = Meta.stigmaCost(s, i);
            int rh = Math.max(47, 29 + g.paraHeight(g.small, q.text(), CW - 158));
            if (yy > y - rh && yy < y + h) {
                g.patch("panel", X + 6, yy, CW - 14, rh);
                g.icon(q.icon(), X + 28, yy + 23);
                g.text(g.small, q.name() + "  " + s.stigma[i] + "/" + q.max(), X + 50, yy + 8, 0xffdc6a, Align.left);
                g.para(g.small, q.text(), X + 50, yy + 22, CW - 158, BONE, Align.left);
                if (ui.repeater("btn_gold", max ? "Done" : Defs.num(c) + " ichor", X + CW - 96, yy + 9, 80, 29, !max && s.ichor >= c)) { Meta.buyStigma(s, i); pay("shrine", X + 28, yy + 23, 0xffdc6a); }
            }
            yy += rh + 2;
        }
        stigH = (int) (yy + o - y) + 4;
        ui.scrollEnd();
    }

    private float ichorRow(String n, String v, float y, int c) {
        g.text(g.small, n, X + 20, y, c == BONE ? DIM : c, Align.left);
        g.text(g.small, v, X + CW - 24, y, c, Align.right);
        return y + 15;
    }

    void beatBox() {
        Save s = a.save;
        int slots = s.stigma[Defs.S_HEIR], h = slots > 0 ? 262 : 184, y = (g.H - h) / 2;
        g.patch("panel_gold", X + 14, y, CW - 28, h);
        g.text(g.title, "Again", g.W / 2f, y + 10, RED, Align.center);
        g.para(g.small, "The Ribs will close behind you. Everything inside will be " + Run.BEAT_STEP + " levels stronger, and so will its treasure. You gain " + Defs.num(Meta.ichorFor(s)) + " ichor.", X + 30, y + 50, CW - 60, BONE, Align.center);
        int used = 0;
        for (boolean k : keep) if (k) used++;
        if (slots > 0) {
            g.text(g.small, "Heirlooms: keep " + used + " of " + slots, g.W / 2f, y + 110, 0xffe88a, Align.center);
            for (int i = 0; i < 6; i++) {
                float x = X + CW / 2f - 141 + i * 47;
                thumb(s.worn[i], x, y + 128, 44, keep[i]);
                if (ui.hit(x, y + 128, 44, 44) && s.worn[i] != null) { if (keep[i]) keep[i] = false; else if (used < slots) keep[i] = true; else a.au.play("deny"); }
            }
        }
        if (s.run != null) g.text(g.small, "Your unfinished descent will be lost.", g.W / 2f, y + h - 62, RED, Align.center);
        if (ui.button("Not yet", X + 26, y + h - 42, (CW - 60) / 2, 32)) modal = null;
        if (ui.button("btn_red", "Let it beat", X + 34 + (CW - 60) / 2, y + h - 42, (CW - 60) / 2, 32, true)) {
            int n = 0, k = 0;
            for (boolean b : keep) if (b) n++;
            int[] ks = new int[n];
            for (int i = 0; i < 6; i++) if (keep[i]) ks[k++] = i;
            if (Meta.beat(s, ks)) { a.au.play("rebirth"); a.au.duck(5); a.buzz(400); fx.flash(RED, 1); fx.burst(g.W / 2f, g.H / 2f, 120, 0xffdc6a, 260); zone = 0; a.store(); }
            modal = null;
        }
    }

    // ---------------------------------------------------------------- Crew
    private void crew() {
        Save s = a.save;
        if (s.bossKills[0] == 0) {
            g.icon("lock", g.W / 2f, bodyY + 60);
            g.para(g.small, "Word gets around when somebody kills something big. Slay the Ossuary and people will come looking for work.", X + 40, bodyY + 90, CW - 80, DIM, Align.center);
            return;
        }
        int y = bodyY;
        g.patch("panel_gold", X + 6, y, CW - 12, 56);
        g.icon("gold", X + 28, y + 28);
        int gw = g.text(g.mid, Defs.num(s.crewGold), X + 50, y + 9, GOLD, Align.left);
        double rate = Meta.crewRate(s);
        String sec = rate < 100 ? String.format(java.util.Locale.ROOT, "%.2f", rate) : Defs.num(rate);
        g.text(g.small, "+" + sec + " gold/sec", X + 60 + gw, y + 13, GREEN, Align.left);
        g.text(g.small, Defs.num(rate * 60) + " a minute, up to " + Math.round(Meta.offlineCap(s) / 3600) + "h away", X + 50, y + 34, DIM, Align.left);
        String f = s.crewFinds.isEmpty() ? "Collect" : "Collect +" + s.crewFinds.size();
        if (ui.button("btn_gold", f, X + CW - 96, y + 12, 80, 32, s.crewGold >= 1 || !s.crewFinds.isEmpty())) {
            int best = -1;
            for (Item i : s.crewFinds) best = Math.max(best, i.rarity);
            double v = Meta.collect(s);
            a.au.play("sell");
            if (best >= 0) a.au.play("loot" + best);
            fx.coins(X + CW - 56, y + 20, 24);
            fx.text("+" + Defs.num(v), X + 90, y - 6, GOLD, true);
            a.storeSoon();
        }
        y += 60;
        int bunks = Meta.bunks(s), used = Meta.crewCount(s);
        g.text(g.small, "Bunks " + used + " / " + Math.max(bunks, used) + (used >= bunks && used < 6 ? "   Build more at Camp: Bunkhouse" : ""), X + 12, y + 2, used >= bunks ? 0xff9a7a : DIM, Align.left);
        y += 15;
        float o = ui.scrollBegin("crew", X, y, CW, bodyY + bodyH - y, 6 * 91 + 4);
        for (int i = 0; i < 6; i++) {
            Crew c = Defs.CREW[i];
            float yy = y + 2 + i * 91 - o;
            boolean on = s.hired[i];
            g.patch(on ? "panel_gold" : "panel", X + 6, yy, CW - 14, 88);
            g.patch("inset", X + 12, yy + 8, 66, 70);
            g.sprite(g.reg("crew_" + c.key()), X + 15, yy + 12, on ? WHITE : 0x6a5a68, 1);
            g.text(g.small, c.name() + ", " + c.role(), X + 86, yy + 9, on ? 0xffe0a0 : BONE, Align.left);
            if (on) {
                g.text(g.small, "Level " + s.crewLevel[i] + "   " + Defs.num(Meta.crewRate(s, i) * 60) + "/min", X + 86, yy + 24, GOLD, Align.left);
                g.bar(X + 86, yy + 38, CW - 112, 9, s.crewHaul[i], TEAL);
                int bw = (CW - 112 - 4) / 2;
                double tc = Meta.trainCost(s, i);
                if (ui.button("btn", Defs.ZONE[Math.max(0, s.crewZone[i])], X + 86, yy + 51, bw, 28, true)) { int z = s.crewZone[i]; do z = (z + 1) % 6; while (!Meta.crewCanWork(s, z)); s.crewZone[i] = z; a.storeSoon(); }
                if (ui.repeater("btn_gold", "Train " + Defs.num(tc), X + 90 + bw, yy + 51, bw, 28, s.gold >= tc)) { Meta.train(s, i); pay("buy", X + 45, yy + 40, GOLD); }
            } else {
                g.para(g.small, c.text(), X + 86, yy + 24, CW - 112, DIM, Align.left);
                boolean ok = s.gold >= c.cost() && used < bunks;
                if (ui.button("btn_gold", used >= bunks ? "No free bunk" : "Hire: " + Defs.num(c.cost()), X + 86, yy + 57, CW - 112, 24, ok) && Meta.hire(s, i)) { pay("level", X + 45, yy + 40, GOLD); }
            }
        }
        ui.scrollEnd();
    }

    // ---------------------------------------------------------------- Codex
    private void codex() {
        pages("Treasures", "Creatures", "Writings");
        Save s = a.save;
        int y = bodyY + 30, h = bodyH - 30;
        if (sub == 0) {
            int cell = Math.min(60, (CW - 20) / 6);
            float o = ui.scrollBegin("cx0", X, y, CW, h - 62, 6 * (cell + 24) + 24);
            g.text(g.small, "Each new find: +1% treasure value. A full set: +10%.", g.W / 2f, y + 3 - o, DIM, Align.center);
            for (int z = 0; z < 6; z++) {
                float yy = y + 20 + z * (cell + 24) - o;
                boolean set = Stats.zoneSet(s, z);
                g.text(g.small, Defs.ZONE[z] + (set ? "   complete" : ""), X + 12, yy, set ? GREEN : BONE, Align.left);
                int k = 0;
                for (int i = 0; i < Defs.TREASURES.length; i++) {
                    if (Defs.TREASURES[i].zone() != z) continue;
                    float x = X + 10 + k++ * cell;
                    boolean got = s.found[i] > 0;
                    g.patch("plate", x, yy + 14, cell - 3, cell - 3, got ? Defs.RARITY_RGB[Math.max(0, s.foundBest[i] - 1)] : 0x3a2c34, 1);
                    g.centered(g.reg("thumb_" + Defs.TREASURES[i].key()), x + (cell - 3) / 2f, yy + 14 + (cell - 3) / 2f, got ? WHITE : 0x0b0610, got ? 1 : .8f);
                    if (codexPick == i) g.patch("outline", x - 2, yy + 12, cell + 1, cell + 1, 0xffe88a, 1);
                    if (ui.hit(x, yy + 14, cell - 3, cell - 3)) { codexPick = i; a.au.play("tap"); }
                }
            }
            ui.scrollEnd();
            int dy = bodyY + bodyH - 58;
            g.patch("inset", X + 6, dy, CW - 12, 56);
            if (codexPick >= 0 && codexPick < Defs.TREASURES.length) {
                Treasure q = Defs.TREASURES[codexPick];
                boolean got = s.found[codexPick] > 0;
                g.text(g.small, got ? q.name() : "Not found yet", X + 16, dy + 7, got ? 0xffe0a0 : MUTE, Align.left);
                g.text(g.small, got ? "x" + s.found[codexPick] : "", X + CW - 18, dy + 7, DIM, Align.right);
                g.para(g.small, got ? q.text() : "Somewhere in " + Defs.ZONE[q.zone()].replace("The", "the") + ".", X + 16, dy + 22, CW - 32, BONE, Align.left);
            } else g.text(g.small, "Tap a treasure to read about it.", g.W / 2f, dy + 22, MUTE, Align.center);
        } else if (sub == 1) {
            float o = ui.scrollBegin("cx1", X, y, CW, h, 30 * 84 + 20);
            g.text(g.small, "Study a creature (25 kills, 3 for bosses): +1% damage.", g.W / 2f, y + 3 - o, DIM, Align.center);
            for (int i = 0; i < 30; i++) {
                float yy = y + 18 + i * 84 - o;
                if (yy < y - 84 || yy > y + h) continue;
                int z = i / 5, m = i % 5, need = m == 4 ? 3 : 25;
                Monster q = m == 4 ? Defs.BOSSES[z] : Defs.MONSTERS[z][m];
                boolean met = s.kills[i] > 0;
                g.patch(s.kills[i] >= need ? "panel_gold" : "panel", X + 6, yy, CW - 14, 81);
                g.clip(X + 10, yy + 4, 96, 73);
                var r = g.frame("mon_" + z + "_" + m + "_idle", (int) (t * 6) % 6);
                g.sprite(r, m == 4 ? X - 38 : X + 10, m == 4 ? yy - 30 : yy - 6, met ? WHITE : 0x120a18, 1);
                g.unclip();
                g.text(g.small, met ? q.name() : "???", X + 114, yy + 10, met ? 0xffe0a0 : MUTE, Align.left);
                g.text(g.small, Math.min(s.kills[i], 9999) + (s.kills[i] < need ? "/" + need : ""), X + CW - 20, yy + 10, s.kills[i] >= need ? GREEN : DIM, Align.right);
                if (met) g.para(g.small, q.note() + (m < 4 && !q.trait().text.isEmpty() ? "\n" + q.trait().text : ""), X + 114, yy + 26, CW - 138, BONE, Align.left);
                else g.text(g.small, Defs.ZONE[z], X + 114, yy + 26, MUTE, Align.left);
            }
            ui.scrollEnd();
        } else {
            float o = ui.scrollBegin("cx2", X, y, CW, h, 6 * 92 + 4);
            for (int i = 0; i < 6; i++) {
                float yy = y + 2 + i * 92 - o;
                boolean got = s.bossKills[i] > 0;
                g.patch(got ? "panel_gold" : "panel", X + 6, yy, CW - 14, 89);
                g.text(g.small, got ? Defs.ZONE[i] : "A page is missing", X + 18, yy + 10, got ? 0xffe0a0 : MUTE, Align.left);
                g.para(g.small, got ? Defs.LORE[i] : Defs.BOSSES[i].name() + " has it.", X + 18, yy + 28, CW - 40, got ? BONE : MUTE, Align.left);
            }
            ui.scrollEnd();
        }
    }

    // ---------------------------------------------------------------- things on top
    void awayBox() {
        int h = 150, y = (g.H - h) / 2;
        g.patch("panel_gold", X + 24, y, CW - 48, h);
        g.text(g.mid, "While you were away", g.W / 2f, y + 14, 0xffe0a0, Align.center);
        int m = (int) (a.awaySec / 60);
        g.text(g.small, "The crew worked for " + (m >= 60 ? m / 60 + "h " : "") + m % 60 + "m", g.W / 2f, y + 40, DIM, Align.center);
        g.text(g.mid, "+" + Defs.num(a.awayGold) + " gold", g.W / 2f, y + 60, GOLD, Align.center);
        g.text(g.small, a.save.crewFinds.isEmpty() ? "" : "and " + a.save.crewFinds.size() + " finds waiting", g.W / 2f, y + 84, TEAL, Align.center);
        if (ui.button("btn_gold", "Collect", g.W / 2f - 60, y + h - 42, 120, 30, true)) { Meta.collect(a.save); a.au.play("sell"); fx.coins(g.W / 2f, y + 50, 40); a.awaySec = 0; modal = null; a.storeSoon(); }
        else if (ui.back) a.awaySec = 0;
    }

    private final float[] v = new float[1];

    void settings() {
        Save s = a.save;
        boolean auto = s.up[Defs.U_AUTO] > 0;
        int h = auto ? 386 : 352, y = (g.H - h) / 2, w = CW - 48, x = X + 24, bot = y + h;
        g.patch("panel_gold", x, y, w, h);
        g.text(g.mid, "Settings", g.W / 2f, y + 12, 0xffe0a0, Align.center);
        g.text(g.small, "Music", x + 16, y + 48, BONE, Align.left);
        if (ui.slider(x + 90, y + 42, w - 110, s.music, v)) s.music = v[0];
        g.text(g.small, "Sound", x + 16, y + 78, BONE, Align.left);
        if (ui.slider(x + 90, y + 72, w - 110, s.sfx, v)) { s.sfx = v[0]; if (ui.pressed) a.au.play("coin"); }
        if (ui.button(s.shake ? "btn_gold" : "btn", s.shake ? "Shake: on" : "Shake: off", x + 14, y + 104, (w - 34) / 2, 28, true)) s.shake = !s.shake;
        if (ui.button(s.buzz ? "btn_gold" : "btn", s.buzz ? "Vibrate: on" : "Vibrate: off", x + 20 + (w - 34) / 2, y + 104, (w - 34) / 2, 28, true)) { s.buzz = !s.buzz; a.buzz(40); }
        if (auto) {
            if (ui.button(s.autoHeal ? "btn_gold" : "btn", s.autoHeal ? "Auto uses poultices: on" : "Auto uses poultices: off", x + 14, y + 138, w - 28, 28, true)) s.autoHeal = !s.autoHeal;
            y += 34;
        }
        g.text(g.small, "Break down gear on the way home", x + 16, y + 144, BONE, Align.left);
        String[] n = {"Never", "Common", "Uncommon", "Rare", "Epic"};
        if (ui.button("btn", s.autoSalvage < 0 ? n[0] : "Up to " + n[s.autoSalvage + 1], x + 14, y + 158, w - 28, 28, true)) s.autoSalvage = s.autoSalvage >= 3 ? -1 : s.autoSalvage + 1;
        g.para(g.small, "Never touches anything better than what you wear.", x + 16, y + 191, w - 32, MUTE, Align.left);
        g.para(g.small, "Fonts: Jersey and Jacquard by the Soft Type Project, under the Open Font License. Everything else was sculpted and synthesized by code.", x + 16, y + 230, w - 32, MUTE, Align.left);
        if (ui.button("btn_red", armed == 2 ? "Really erase it all?" : "Erase save", x + 14, bot - 42, (w - 34) / 2, 30, true)) {
            if (armed == 2) { a.wipe(); armed = 0; modal = null; zone = 0; a.au.play("fall"); } else { armed = 2; armT = 3; }
        }
        if (ui.button("btn_gold", "Done", x + 20 + (w - 34) / 2, bot - 42, (w - 34) / 2, 30, true) || ui.back) { modal = null; a.storeSoon(); }
    }
}
