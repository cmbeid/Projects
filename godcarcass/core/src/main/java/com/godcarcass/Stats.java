package com.godcarcass;

import static com.godcarcass.Defs.*;

/** The looter's numbers, worked out from everything worn, learned, bought and remembered. */
public class Stats {
    public double damage, life, armor, speed, crit, critDmg, steal, luck, worth, xp, haste, wake, rest, skillDmg = 1, extraDrop, top, parryLuck, insure;
    public Defs.Gear weapon;
    public boolean[] power = new boolean[Power.values().length];

    public static Stats of(Save s, java.util.List<Boon> boons) {
        Stats t = new Stats();
        double[] a = new double[Affix.values().length];
        double pow = 6 + s.level * .8, hp = 70 + s.level * 7, arm = 2 + s.level * .5, lk = 0;
        t.weapon = GEARS[0];
        for (Item g : s.worn) {
            if (g == null) continue;
            pow += g.gearPower();
            hp += g.gearLife();
            arm += g.gearArmor();
            lk += g.gearLuck();
            for (int i = 0; i < g.affix.length; i++) a[g.affix[i]] += g.roll[i];
            if (g.gear().slot() == Slot.WEAPON) t.weapon = g.gear();
            if (g.power >= 0) t.power[g.power] = true;
        }
        int[] u = s.up, k = s.talent, m = s.stigma;
        double d = 1, h = 1, sp = 1, cr = 5, st = 0, lu = 0, wo = 1, wk = 1, ar = 1, fo = 0, xp = 1;
        if (boons != null) for (Boon b : boons)
            switch (b) {
                case FURY -> d += .25;
                case HASTE -> sp += .15;
                case LEECH -> st += 4;
                case LUCK -> lu += 40;
                case QUIET -> wk *= .7;
                case WORTH -> wo += .25;
                case CRIT -> cr += 12;
                case PLATE -> { ar += .35; h += .10; }
                case FOCUS -> fo += 25;
                case MEND -> {}
            }
        int studied = 0;
        for (int i = 0; i < s.kills.length; i++) if (s.kills[i] >= (i % 5 == 4 ? 3 : 25)) studied++;
        t.damage = pow * d * (1 + .08 * u[U_DMG]) * (1 + .05 * k[T_EDGE]) * (1 + a[Affix.DAMAGE.ordinal()] / 100) * (1 + .25 * m[S_DMG]) * (1 + .01 * studied) * (t.has(Power.GLASS) ? 1.45 : 1);
        t.life = hp * h * (1 + .08 * u[U_HP]) * (1 + .05 * k[T_SCAR]) * (1 + a[Affix.LIFE.ordinal()] / 100) * (1 + .25 * m[S_HP]) * (t.has(Power.GLASS) ? .85 : 1);
        t.armor = arm * ar * (1 + .08 * k[T_PLATE]) * (1 + a[Affix.ARMOR.ordinal()] / 100);
        t.speed = t.weapon.speed() * sp * (1 + .02 * u[U_SPD] + .03 * k[T_MOMENT] + .03 * m[S_HASTE] + a[Affix.SPEED.ordinal()] / 100);
        t.crit = Math.min(85, cr + 2 * k[T_ANAT] + a[Affix.CRIT.ordinal()] + (t.weapon == GEARS[3] ? 8 : 0));
        t.critDmg = 1.6 + a[Affix.CRITDMG.ordinal()] / 100 + .75 * k[T_DISSECT];
        t.steal = Math.min(20, st + .8 * k[T_EXSAN] + a[Affix.STEAL.ordinal()]) / 100;
        t.luck = (lk + lu + 5 * u[U_LUCK] + 5 * k[T_STICKY] + 15 * m[S_LUCK] + a[Affix.LUCK.ordinal()]) / 100;
        int sets = 0, seen = 0;
        for (int z = 0; z < 6; z++) if (zoneSet(s, z)) sets++;
        for (int f : s.found) if (f > 0) seen++;
        t.worth = wo * (1 + .06 * u[U_WORTH]) * (1 + .05 * k[T_EYE] + a[Affix.WORTH.ordinal()] / 100) * (1 + .3 * m[S_WORTH]) * (1 + .01 * seen + .10 * sets) * (t.has(Power.GREED) ? 1.4 : 1);
        t.xp = xp * (1 + .25 * m[S_XP]) * (1 + a[Affix.XP.ordinal()] / 100);
        t.haste = 1 + (fo + 6 * m[S_HASTE] + a[Affix.HASTE.ordinal()]) / 100;
        t.wake = Math.max(.25, wk * (1 - .025 * u[U_HUSH]) * (1 - .03 * k[T_HUSH]) * (1 - .04 * m[S_HUSH]) * (1 - Math.min(40, a[Affix.HUSH.ordinal()]) / 100));
        t.rest = .05 + .01 * u[U_REST] + .02 * k[T_WIND];
        t.extraDrop = .07 * k[T_SCAV] + (t.has(Power.HOARD) ? 1 : 0);
        t.top = .25 * m[S_DIVINE];
        t.parryLuck = .15 * k[T_INST];
        t.skillDmg = t.has(Power.TIDE) ? 1.6 : 1;
        t.insure = Math.max(.2, .70 - .05 * u[U_INSURE]);
        return t;
    }

    public static boolean zoneSet(Save s, int z) {
        for (int i = 0; i < TREASURES.length; i++) if (TREASURES[i].zone() == z && s.found[i] == 0) return false;
        return true;
    }

    public boolean has(Power p) { return power[p.ordinal()]; }

    /** Average damage per second against something unarmored, for the character sheet. */
    public double dps() { return damage * speed * (1 + crit / 100 * (critDmg - 1)); }

    /**
     * One number for the whole looter: hitting, surviving and what comes home. Only ratios of it mean anything.
     * Every part only ever grows with its stat, so gear that is worse in every line can never come out ahead.
     */
    public double rating() {
        double v = dps() * (life + 3.5 * armor) * (1 + 6 * steal);
        v *= Math.pow(1 + luck, .8) * Math.pow(worth, .7) * Math.pow(xp, .5) * Math.pow(haste, .5) * Math.pow(wake, -.7) * Math.pow(skillDmg, .3);
        for (Power p : Power.values()) if (has(p) && p != Power.GLASS && p != Power.GREED && p != Power.TIDE) v *= 1.15;      // those three are in the numbers already
        return v;
    }

    /** Share of a blow that armor turns aside, for a blow of this size. */
    public double block(double hit) { return Math.min(.75, armor / (armor + hit * 2.4)); }
}
