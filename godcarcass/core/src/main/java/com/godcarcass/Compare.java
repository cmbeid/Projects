package com.godcarcass;

import static com.godcarcass.Gfx.*;

import com.badlogic.gdx.utils.Align;
import com.godcarcass.Defs.*;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** A piece of gear on the left, the one being worn on the right, and every number either of them has in between. */
class Compare {
    /** Values are ready to print, or null where that piece has nothing to show. side is which one is ahead: 1 left, -1 right. */
    record Row(String label, String left, String right, int side) {}

    static List<Row> rows(Save s, Item a, Item w) {
        ArrayList<Row> l = new ArrayList<>();
        number(l, "Damage", a.gearPower(), w == null ? 0 : w.gearPower());
        if (a.gear().slot() == Slot.WEAPON) {
            double p = a.gear().speed(), q = w == null ? 0 : w.gear().speed();
            l.add(new Row("Swing Speed", times(p), w == null ? null : times(q), w == null ? 1 : sign(p - q)));
        }
        number(l, "Life", a.gearLife(), w == null ? 0 : w.gearLife());
        number(l, "Armor", a.gearArmor(), w == null ? 0 : w.gearArmor());
        number(l, "Luck", a.gearLuck(), w == null ? 0 : w.gearLuck());
        for (Affix f : Affix.values()) {
            double p = roll(a, f), q = roll(w, f);
            if (p == 0 && q == 0) continue;
            boolean flat = f == Affix.DAMAGE || f == Affix.LIFE || f == Affix.ARMOR || f == Affix.LUCK;
            l.add(new Row(flat ? "Bonus " + f.label : f.label, percent(p), percent(q), sign(p - q)));
        }
        if (w != null) {
            double d = Meta.gain(s, a);
            l.add(new Row("Overall", Meta.gainText(d), "", Math.abs(d) < .0005 ? 0 : sign(d)));
        }
        return l;
    }

    private static void number(List<Row> l, String n, double p, double q) {
        if (p <= 0 && q <= 0) return;
        String a = p > 0 ? Defs.num(p) : null, b = q > 0 ? Defs.num(q) : null;
        l.add(new Row(n, a, b, a != null && a.equals(b) ? 0 : sign(p - q)));
    }

    static double roll(Item t, Affix f) {
        double v = 0;
        if (t != null) for (int i = 0; i < t.affix.length; i++) if (t.affix[i] == f.ordinal()) v += t.roll[i];
        return v;
    }

    private static int sign(double v) { return v > 1e-9 ? 1 : v < -1e-9 ? -1 : 0; }
    private static String percent(double v) { return v == 0 ? null : "+" + Defs.one(v) + "%"; }
    private static String times(double v) { return String.format(Locale.ROOT, "x%.2f", v); }

    /** What a piece does besides numbers: how its weapon behaves, if the two differ, and its Divine rule. */
    private static String words(Item t, Item other) {
        if (t == null) return "";
        String s = t.gear().slot() == Slot.WEAPON && (other == null || other.id != t.id) ? t.gear().text() : "";
        if (t.power >= 0) s += (s.isEmpty() ? "" : "\n") + Power.values()[t.power].text;
        return s;
    }

    private static int head(Gfx g, Item a, Item w, int half) {
        return Math.max(42, 16 + Math.max(g.paraHeight(g.small, a.title(), half - 46), w == null ? 0 : g.paraHeight(g.small, w.title(), half - 46)) + 12);
    }

    static int height(Gfx g, Save s, Item a, Item w, int width) {
        int half = width / 2 - 4, t = Math.max(textHeight(g, words(a, w), half), textHeight(g, words(w, a), half));
        return head(g, a, w, half) + 4 + rows(s, a, w).size() * 15 + t;
    }

    private static int textHeight(Gfx g, String s, int w) { return s.isEmpty() ? 0 : g.paraHeight(g.small, s, w) + 3; }

    static void draw(Gfx g, Save s, Item a, Item w, String name, int x, int y, int width) {
        int half = width / 2 - 4, rx = x + width - half;
        head(g, a, name, x, y, half);
        if (w != null) head(g, w, "Worn", rx, y, half);
        else { g.patch("plate", rx, y, 40, 40, 0x5d463f, 1); g.text(g.small, "Nothing worn", rx + 46, y + 14, MUTE, Align.left); }
        y += head(g, a, w, half) + 4;
        int i = 0;
        for (Row r : rows(s, a, w)) {
            if (i++ % 2 == 0) g.rect(x - 2, y - 3, width + 4, 15, 0x38232f, .7f);
            g.text(g.small, r.left == null ? "none" : r.left, x + 2, y, r.side > 0 ? GREEN : r.side < 0 ? RED : WHITE, Align.left);
            g.text(g.small, r.label, x + width / 2f, y, r.label.equals("Overall") ? 0xffe0a0 : DIM, Align.center);
            g.text(g.small, r.right == null ? "none" : r.right, x + width - 2, y, r.right == null ? MUTE : BONE, Align.right);
            y += 15;
        }
        g.para(g.small, words(a, w), x, y + 2, half, a.power >= 0 ? 0xffe27a : DIM, Align.left);
        g.para(g.small, words(w, a), rx, y + 2, half, w != null && w.power >= 0 ? 0xffe27a : DIM, Align.left);
    }

    private static void head(Gfx g, Item t, String name, int x, int y, int half) {
        int c = Defs.RARITY_RGB[t.rarity];
        g.patch("plate", x, y, 40, 40, c, 1);
        g.sprite(g.reg(t.key().replace("item_", "thumb_")), x + 3, y + 3, WHITE, 1);
        g.text(g.small, name + ", level " + t.level, x + 46, y, MUTE, Align.left);
        int h = g.para(g.small, t.title(), x + 46, y + 14, half - 46, c, Align.left);
        g.text(g.small, Defs.RARITY[t.rarity], x + 46, y + 14 + h - 3, DIM, Align.left);
    }
}
