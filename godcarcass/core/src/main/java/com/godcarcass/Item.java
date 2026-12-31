package com.godcarcass;

import java.util.Random;

/** Something that takes up room in the bag. Plain public fields, so it serializes as-is. */
public class Item {
    public static final int TREASURE = 0, GEAR = 1, USE = 2;
    public int kind, id, rarity, level;
    public double worth;
    // gear only
    public int plus, name;
    public int[] affix = {};
    public double[] roll = {};
    public int power = -1;
    public boolean locked;
    // place in the bag; rot counts quarter turns clockwise
    public int x = -1, y = -1, rot;

    public Item() {}

    public String key() {
        return switch (kind) {
            case TREASURE -> "item_" + Defs.TREASURES[id].key();
            case GEAR -> "item_" + Defs.GEARS[id].key() + "_" + look();
            default -> "item_" + Defs.USE_KEY[id];
        };
    }

    public int look() { return rarity >= 4 ? 2 : rarity >= 2 ? 1 : 0; }

    public String title() {
        return switch (kind) {
            case TREASURE -> Defs.TREASURES[id].name();
            case GEAR -> Defs.GEAR_PREFIX[look()][name % 4] + " " + Defs.GEARS[id].name() + (plus > 0 ? " +" + plus : "");
            default -> Defs.USE_NAME[id];
        };
    }

    public Defs.Gear gear() { return Defs.GEARS[id]; }

    private boolean raw(int cx, int cy) {
        if (kind != TREASURE) return true;
        return Defs.TREASURES[id].shape()[cy].charAt(cx) == 'X';
    }

    int rawW() { return kind == TREASURE ? Defs.TREASURES[id].shape()[0].length() : kind == GEAR ? gear().w() : 1; }
    int rawH() { return kind == TREASURE ? Defs.TREASURES[id].shape().length : kind == GEAR ? gear().h() : 1; }
    public int w() { return (rot & 1) == 0 ? rawW() : rawH(); }
    public int h() { return (rot & 1) == 0 ? rawH() : rawW(); }

    /** Is this cell of the rotated shape filled? Rows run downward. */
    public boolean cell(int cx, int cy) {
        int W = rawW(), H = rawH();
        return switch (rot & 3) {
            case 0 -> raw(cx, cy);
            case 1 -> raw(cy, H - 1 - cx);
            case 2 -> raw(W - 1 - cx, H - 1 - cy);
            default -> raw(W - 1 - cy, cx);
        };
    }

    public int cells() {
        int n = 0;
        for (int j = 0; j < h(); j++) for (int i = 0; i < w(); i++) if (cell(i, j)) n++;
        return n;
    }

    // ---- gear numbers
    double q() { return Defs.GEAR_MULT[rarity] * (1 + .08 * plus); }

    public double gearPower() {
        Defs.Gear g = gear();
        return switch (g.slot()) {
            case WEAPON -> Defs.gearPower(level) * q() * g.power();
            case GLOVES -> Defs.gearPower(level) * q() * .22;
            case CHARM -> Defs.gearPower(level) * q() * .14;
            default -> 0;
        };
    }

    public double gearLife() {
        return switch (gear().slot()) {
            case HOOD -> Defs.gearLife(level) * q() * .8;
            case COAT -> Defs.gearLife(level) * q();
            case CHARM -> Defs.gearLife(level) * q() * .4;
            default -> 0;
        };
    }

    public double gearArmor() {
        return switch (gear().slot()) {
            case HOOD -> Defs.gearArmor(level) * q() * .5;
            case COAT -> Defs.gearArmor(level) * q();
            case GLOVES -> Defs.gearArmor(level) * q() * .4;
            default -> 0;
        };
    }

    public double gearLuck() { return gear().slot() == Defs.Slot.LANTERN ? 10 * q() + level * .35 : 0; }

    /** A single number for "is this better", used by the auto-equip hint and the bot. */
    public double score() {
        double s = gearPower() / 4 * gear().speed() + gearLife() / 17 * .9 + gearArmor() / 3.4 * .7 + gearLuck() * .06 * Math.pow(1.118, level);
        double b = 1;
        for (double r : roll) b += r * .012;
        return s * b * (power >= 0 ? 1.35 : 1);
    }

    public double upgradeCost() { return Math.ceil(3 * Math.pow(1.6, plus) * Math.pow(1.07, level) * (1 + rarity * .5)); }
    public double salvage() { return Math.ceil((1 + rarity * rarity) * Math.pow(1.07, level) * (1 + .5 * plus)); }
    public double sale() { return kind == GEAR ? Defs.lootWorth(level) * .8 * Defs.RARITY_MULT[rarity] : worth; }

    // ---- making things
    static int rollRarity(Random r, double luck, double top, int floor) {
        double[] w = Defs.RARITY_W;
        double sum = 0;
        double[] p = new double[6];
        for (int i = 0; i < 6; i++) {
            p[i] = i < floor ? 0 : w[i] * Math.pow(1 + luck, i * .62) * (i >= 4 ? 1 + top : 1);
            sum += p[i];
        }
        double x = r.nextDouble() * sum;
        for (int i = 0; i < 6; i++) if ((x -= p[i]) < 0) return i;
        return floor;
    }

    static Item treasure(Random r, int zone, double L, int rarity) {
        Item t = new Item();
        int n = 0;
        for (Defs.Treasure q : Defs.TREASURES) if (q.zone() == zone) n++;
        int k = r.nextInt(n);
        for (int i = 0; i < Defs.TREASURES.length; i++) if (Defs.TREASURES[i].zone() == zone && k-- == 0) t.id = i;
        t.rarity = rarity;
        t.level = (int) L;
        t.worth = Math.ceil(Defs.lootWorth(L) * Defs.TREASURES[t.id].worth() * Defs.RARITY_MULT[rarity] * (.9 + r.nextDouble() * .2));
        return t;
    }

    static Item gear(Random r, double L, int rarity) {
        Item t = new Item();
        t.kind = GEAR;
        int s = r.nextInt(10);
        t.id = s < 4 ? r.nextInt(4) : 4 + r.nextInt(5);
        t.rarity = rarity;
        t.level = Math.max(1, (int) L);
        t.name = r.nextInt(4);
        t.reroll(r);
        if (rarity == 5) t.power = r.nextInt(Defs.Power.values().length);
        return t;
    }

    void reroll(Random r) {
        int n = Math.min(4, rarity);
        affix = new int[n];
        roll = new double[n];
        boolean[] used = new boolean[Defs.Affix.values().length];
        for (int i = 0; i < n; i++) {
            int a;
            do a = r.nextInt(used.length); while (used[a]);
            used[a] = true;
            Defs.Affix f = Defs.Affix.values()[a];
            affix[i] = a;
            roll[i] = Math.round((f.lo + (f.hi - f.lo) * r.nextDouble()) * (1 + rarity * .12) * 10) / 10.;
        }
    }

    static Item use(int id) {
        Item t = new Item();
        t.kind = USE;
        t.id = id;
        return t;
    }
}
