package com.godcarcass;

import static com.godcarcass.Defs.*;

import java.util.ArrayList;
import java.util.Random;
import java.util.function.Predicate;

/** Everything that happens back at camp. */
public final class Meta {
    private Meta() {}
    public static final int STASH = 48;

    public static void earn(Save s, double g) { s.gold += g; s.goldEver += g; }

    static void note(Save s, Item t) {
        if (t.kind == Item.TREASURE) { s.found[t.id]++; s.foundBest[t.id] = Math.max(s.foundBest[t.id], t.rarity + 1); }
        else if (t.kind == Item.GEAR && t.power >= 0) s.powers[t.power]++;
    }

    // ---- coming home
    public static class Haul {
        public boolean died;
        public ArrayList<Item> treasure = new ArrayList<>(), gear = new ArrayList<>(), lost = new ArrayList<>();
        public ArrayList<Double> value = new ArrayList<>();
        public double gold, marrow, xp;
        public int chamber, zone, kills, salvaged;
        public boolean record;
        public String[] fresh = {};
        public java.util.List<Tip> tips = java.util.List.of();
    }

    public static Haul bank(Save s, Run run) {
        Haul h = new Haul();
        h.died = run.phase == Run.Phase.DEAD;
        h.chamber = run.chamber;
        h.zone = run.zone;
        h.kills = run.killed;
        h.xp = run.xpGained;
        h.lost = run.lost;
        ArrayList<String> fresh = new ArrayList<>();
        for (Item t : run.bag.items) {
            if (t.kind == Item.TREASURE) {
                double v = Math.floor(run.bag.value(t) * run.st.worth);
                if (s.found[t.id] == 0) fresh.add(TREASURES[t.id].name());
                note(s, t);
                h.treasure.add(t);
                h.value.add(v);
                h.gold += v;
            } else if (t.kind == Item.GEAR) {
                note(s, t);
                if (t.rarity <= s.autoSalvage && !better(s, t) || !stow(s, t)) { h.marrow += t.salvage(); h.salvaged++; }
                else h.gear.add(t);
            }
        }
        h.fresh = fresh.toArray(new String[0]);
        earn(s, h.gold);
        s.marrow += h.marrow;
        h.record = h.gold > s.bestHaul && s.runs > 0;
        s.bestHaul = Math.max(s.bestHaul, h.gold);
        s.runs++;
        s.run = null;
        if (h.died) h.tips = advice(s, run);
        return h;
    }

    static boolean stow(Save s, Item t) {
        t.x = t.y = -1;
        t.rot = 0;
        if (s.stash.size() >= STASH) return false;
        s.stash.add(t);
        return true;
    }

    // ---- gear
    /** How much better off the looter would be wearing this in place of what is worn there: .1 is 10%, and below 0 is worse. */
    public static double gain(Save s, Item t) {
        int q = t.gear().slot().ordinal();
        Item w = s.worn[q];
        if (w == t) return 0;
        double now = Stats.of(s, null).rating();
        s.worn[q] = t;
        try { return Stats.of(s, null).rating() / now - 1; } finally { s.worn[q] = w; }
    }

    public static boolean better(Save s, Item t) { return gain(s, t) > 1e-6; }

    /** The same, to read: "+12%", or "+0.4%" when it is close. */
    public static String gainText(double v) {
        double p = v * 100;
        return (p >= .05 ? "+" : "") + (Math.abs(p) < 10 ? Defs.one(p) : Long.toString(Math.round(p))) + "%";
    }

    /** Wear whatever helps until nothing in the stash does. One piece can change what another is worth, so go round again. */
    public static boolean wearBest(Save s) {
        boolean any = false, again = true;
        for (int i = 0; i < 20 && again; i++) {
            again = false;
            for (Item t : new ArrayList<>(s.stash)) if (better(s, t)) { equip(s, t); any = again = true; }
        }
        return any;
    }

    public static void equip(Save s, Item t) {
        int q = t.gear().slot().ordinal();
        s.stash.remove(t);
        if (s.worn[q] != null) s.stash.add(s.worn[q]);
        s.worn[q] = t;
    }

    public static void salvage(Save s, Item t) { if (s.stash.remove(t)) s.marrow += t.salvage(); }

    /** Break down everything unlocked, at or below a rarity, that isn't better than what's worn. */
    public static int salvageAll(Save s, int rarity) {
        int n = 0;
        for (Item t : new ArrayList<>(s.stash))
            if (!t.locked && t.rarity <= rarity && !better(s, t)) { salvage(s, t); n++; }
        return n;
    }

    public static boolean forge(Save s, Item t) {
        double c = t.upgradeCost();
        if (t.plus >= 10 || s.marrow < c) return false;
        s.marrow -= c;
        t.plus++;
        return true;
    }

    public static double rerollCost(Item t) { return Math.ceil(t.upgradeCost() * .8 + 5); }

    public static boolean reroll(Save s, Item t, Random r) {
        double c = rerollCost(t);
        if (t.affix.length == 0 || s.marrow < c) return false;
        s.marrow -= c;
        t.reroll(r);
        return true;
    }

    // ---- upgrades, talents, stigmata
    public static double upCost(Save s, int i) { Upgrade u = UPGRADES[i]; return Math.ceil(u.cost() * Math.pow(u.growth(), s.up[i])); }

    public static boolean buyUp(Save s, int i) {
        double c = upCost(s, i);
        if (s.up[i] >= UPGRADES[i].max() || s.gold < c) return false;
        s.gold -= c;
        s.up[i]++;
        if (i == U_AUTO) s.auto = true;
        return true;
    }

    public static int branchPoints(Save s, int b) { int n = 0; for (int i = 0; i < TALENTS.length; i++) if (TALENTS[i].branch() == b) n += s.talent[i]; return n; }
    public static int talentNeed(int i) { return new int[]{0, 0, 5, 5, 15}[i % 5]; }

    public static boolean learn(Save s, int i) {
        if (s.talentPoints < 1 || s.talent[i] >= TALENTS[i].max() || branchPoints(s, TALENTS[i].branch()) < talentNeed(i)) return false;
        s.talentPoints--;
        s.talent[i]++;
        return true;
    }

    public static void unlearn(Save s) { for (int i = 0; i < s.talent.length; i++) { s.talentPoints += s.talent[i]; s.talent[i] = 0; } }

    public static double stigmaCost(Save s, int i) { Stigma g = STIGMATA[i]; return Math.ceil(g.cost() * Math.pow(g.growth(), s.stigma[i])); }

    public static boolean buyStigma(Save s, int i) {
        double c = stigmaCost(s, i);
        if (s.stigma[i] >= STIGMATA[i].max() || s.ichor < c) return false;
        s.ichor -= c;
        s.stigma[i]++;
        if (i == S_TALENT) s.talentPoints += 2;
        return true;
    }

    // ---- the Heartbeat
    public static boolean canBeat(Save s) { return s.bossThisLife[2]; }

    public static final double BEAT_ICHOR = .22;
    static int bosses(Save s) { int n = 0; for (boolean b : s.bossThisLife) if (b) n++; return n; }
    public static double ichorDepth(double d) { return Math.pow(d / 12, 1.8); }

    public static double ichorFor(Save s) {
        return s.lifeDepth < 20 ? 0 : Math.floor(ichorDepth(s.lifeDepth) * (1 + BEAT_ICHOR * s.beat) + bosses(s) * 2);
    }

    /** What one more boss would make of it. Null once all six are down. */
    public static int nextBoss(Save s) { for (int z = 0; z < 6; z++) if (!s.bossThisLife[z]) return z; return -1; }
    public static double ichorWith(Save s, int z) { return Math.floor(ichorDepth(Math.max(s.lifeDepth, z * Run.ZONE_STEP + 10)) * (1 + BEAT_ICHOR * s.beat) + (bosses(s) + 1) * 2); }

    // ---- after a death
    public record Tip(String icon, String text) {}

    /** What would have helped, most useful first: things already in hand, then how the fight went, then what to buy. */
    static java.util.List<Tip> advice(Save s, Run run) {
        ArrayList<Tip> l = new ArrayList<>();
        int poultices = 0;
        for (ArrayList<Item> from : java.util.List.of(run.bag.items, run.lost)) for (Item t : from) if (t.kind == Item.USE && t.id == 0) poultices++;
        boolean auto = s.up[U_AUTO] > 0, heals = auto && s.auto && s.autoHeal;
        Run.Foe boss = null;
        for (Run.Foe f : run.foes) if (f.boss()) boss = f;

        if (boss != null && boss.plated) l.add(new Tip("sk_brace", boss.def.name() + " shrugs off blows until you parry. Brace when the ring turns gold."));
        if (poultices > 0) l.add(new Tip("rest", "You died with " + (poultices == 1 ? "a poultice" : poultices + " poultices") + " unused. " + (heals ? "Auto waits for 35% life: tap one sooner." : auto ? "Tap one, or let Auto do it." : "Tap one when you're hurt.")));
        if (s.talentPoints > 0) l.add(new Tip("codex", (s.talentPoints == 1 ? "A talent point is" : s.talentPoints + " talent points are") + " waiting. Looter, Talents."));
        boolean stash = false;
        for (Item t : s.stash) stash |= better(s, t);
        if (stash) l.add(new Tip("sword", "Your stash holds better gear. Looter, Wear best."));

        if (run.hurt > 0 && run.hurtHeavy > run.hurt * .45 && (boss == null || !boss.plated))
            l.add(new Tip("sk_brace", "Heavy blows did " + Math.round(run.hurtHeavy / run.hurt * 100) + "% of the harm. Brace when the ring turns gold" + (s.talent[T_INST] < 5 ? ", or learn Instinct." : ".")));
        if (run.began < .55) l.add(new Tip("heart", "You began that fight at " + Math.round(run.began * 100) + "% life. Visit a Pool, or climb out sooner."));
        if (run.wake >= 50) l.add(new Tip("wake", "At " + Math.round(run.wake) + " Wake, foes hit " + Math.round(run.wake * .6) + "% harder. Burn a Censer, or leave earlier."));

        if (canBeat(s) && ichorFor(s) >= 2) l.add(new Tip("beat", "Stuck? A Heartbeat now pays " + Defs.num(ichorFor(s)) + " ichor, for power you keep."));
        int u = s.up[U_HP] <= s.up[U_DMG] ? U_HP : U_DMG;
        if (s.gold < upCost(s, u)) u = U_HP + U_DMG - u;
        if (s.gold >= upCost(s, u)) l.add(new Tip(UPGRADES[u].icon(), "You can afford " + UPGRADES[u].name() + " at Camp: " + UPGRADES[u].text() + "."));
        Item forge = null;
        for (Item t : s.worn) if (t != null && t.plus < 10 && t.upgradeCost() <= s.marrow && (forge == null || t.plus < forge.plus)) forge = t;
        if (forge != null) l.add(new Tip("gear", "You have the marrow to forge your " + forge.gear().name() + ". Tap it under Looter."));
        for (int i = 0; i < 6; i++) if (s.worn[i] == null) { l.add(new Tip("bag", "You wear nothing in your " + SLOT_NAME[i] + " slot. Anything helps.")); break; }
        if (run.zone > 0) l.add(new Tip("gold", "Loot " + ZONE[run.zone - 1] + " for gold and gear, then come back."));
        l.add(new Tip("gold", "Climb out with what you have. Upgrades outlast any one descent."));
        return l;
    }

    public static double startGold(Save s) { return s.stigma[S_PURSE] == 0 ? 0 : 150 * Math.pow(4, s.stigma[S_PURSE]); }

    public static boolean beat(Save s, int[] keepSlots) {
        if (!canBeat(s)) return false;
        s.ichor += ichorFor(s);
        s.beat++;
        s.gold = startGold(s);
        s.marrow = 0;
        s.level = 1;
        s.xp = 0;
        s.talent = new int[TALENTS.length];
        s.talentPoints = 2 * s.stigma[S_TALENT];
        s.up = new int[UPGRADES.length];
        if (s.beat >= 1) s.up[U_AUTO] = 1;      // muscle memory is remembered
        Item[] w = new Item[6];
        for (int i = 0; i < Math.min(keepSlots.length, s.stigma[S_HEIR]); i++) w[keepSlots[i]] = s.worn[keepSlots[i]];
        s.worn = w;
        s.stash.removeIf(t -> !t.locked || t.rarity < 5);     // locked Divine pieces come along
        s.unlocked = 1;
        s.zone = 0;
        s.best = new int[6];
        s.bossThisLife = new boolean[6];
        s.lifeDepth = 0;
        for (int i = 0; i < 6; i++) { s.crewZone[i] = s.hired[i] ? 0 : -1; s.crewLevel[i] = s.hired[i] ? 1 : 0; s.crewHaul[i] = 0; }
        s.crewGold = 0;
        s.crewFinds.clear();
        s.run = null;
        return true;
    }

    // ---- crew
    public static int crewCount(Save s) { int n = 0; for (boolean b : s.hired) if (b) n++; return n; }
    public static int bunks(Save s) { return s.bossKills[0] > 0 ? 1 + s.up[U_CREW] : 0; }

    /** A bunk is only needed to hire; nobody is evicted when a Heartbeat takes the bunkhouse. */
    public static boolean hire(Save s, int i) {
        if (s.hired[i] || s.gold < CREW[i].cost() || crewCount(s) >= bunks(s)) return false;
        s.gold -= CREW[i].cost();
        s.hired[i] = true;
        s.crewLevel[i] = 1;
        s.crewZone[i] = 0;
        return true;
    }

    public static double trainCost(Save s, int i) { return Math.ceil(60 * (1 + i * 1.5) * Math.pow(1.22, s.crewLevel[i])); }

    public static boolean train(Save s, int i) {
        double c = trainCost(s, i);
        if (!s.hired[i] || s.gold < c) return false;
        s.gold -= c;
        s.crewLevel[i]++;
        return true;
    }

    /** Crew may only work a zone whose boss you've beaten this life; the Ribs are always open. */
    public static boolean crewCanWork(Save s, int z) { return z == 0 || s.bossThisLife[z]; }

    /** Gold per second for one hire. */
    public static double crewRate(Save s, int i) {
        if (!s.hired[i] || s.crewZone[i] < 0) return 0;
        double L = Run.level(s, s.crewZone[i], 6);
        return lootWorth(L) / 48 * CREW[i].pay() * (1 + .18 * (s.crewLevel[i] - 1)) * (1 + .4 * s.stigma[S_CREW]) * (1 + .3 * s.stigma[S_WORTH]);
    }

    public static double crewRate(Save s) { double v = 0; for (int i = 0; i < 6; i++) v += crewRate(s, i); return v; }
    public static final double HAUL_SECONDS = 1500;
    public static final int MAX_FINDS = 12;

    public static void crewWork(Save s, double sec, Random r) {
        for (int i = 0; i < 6; i++) {
            double g = crewRate(s, i);
            if (g <= 0) continue;
            s.crewGold += g * sec;
            s.crewHaul[i] += sec / HAUL_SECONDS * CREW[i].haul();
            while (s.crewHaul[i] >= 1) {
                s.crewHaul[i] -= 1;
                if (s.crewFinds.size() < MAX_FINDS) s.crewFinds.add(Item.gear(r, Run.level(s, s.crewZone[i], 7), Item.rollRarity(r, .4 + .02 * s.crewLevel[i], 0, 0)));
            }
        }
    }

    public static double offlineCap(Save s) { return (4 + s.up[U_NIGHT]) * 3600; }

    /** Returns the seconds credited. A clock set backwards earns nothing and loses nothing. */
    public static double catchUp(Save s, long now, Random r) {
        double sec = s.lastSeen == 0 ? 0 : (now - s.lastSeen) / 1000.;
        s.lastSeen = now;
        if (sec <= 0) return 0;
        sec = Math.min(sec, offlineCap(s));
        crewWork(s, sec, r);
        return sec;
    }

    public static double collect(Save s) {
        double g = Math.floor(s.crewGold);
        s.crewGold -= g;
        earn(s, g);
        for (Item t : s.crewFinds) if (!stow(s, t)) s.marrow += t.salvage();
        s.crewFinds.clear();
        return g;
    }

    // ---- goals, one at a time: a tutorial at first, then a direction to walk in
    public record Goal(String text, Predicate<Save> done, double gold, double marrow, double ichor) {}

    static int worn(Save s) { int n = 0; for (Item i : s.worn) if (i != null) n++; return n; }
    static int seen(Save s) { int n = 0; for (int f : s.found) if (f > 0) n++; return n; }

    public static final Goal[] GOALS = {
        new Goal("Descend, and climb out alive", s -> s.runs - s.deaths > 0, 60, 0, 0),
        new Goal("Buy any upgrade at camp", s -> { for (int u : s.up) if (u > 0) return true; return s.beat > 0; }, 60, 0, 0),
        new Goal("Parry a heavy blow with Brace", s -> s.parries > 0, 100, 5, 0),
        new Goal("Wear two pieces of gear", s -> worn(s) >= 2 || s.beat > 0, 120, 10, 0),
        new Goal("Clear 5 chambers of the Ribs", s -> s.best[0] >= 5 || s.beat > 0, 250, 0, 0),
        new Goal("Spend a talent point", s -> { for (int t : s.talent) if (t > 0) return true; return s.beat > 0; }, 200, 10, 0),
        new Goal("Forge a piece of gear", s -> { for (Item i : s.worn) if (i != null && i.plus > 0) return true; for (Item i : s.stash) if (i.plus > 0) return true; return s.beat > 0; }, 300, 0, 0),
        new Goal("Defeat the Ossuary", s -> s.bossKills[0] > 0, 1000, 30, 0),
        new Goal("Hire someone for the crew", s -> crewCount(s) > 0, 1500, 0, 0),
        new Goal("Find 9 different treasures", s -> seen(s) >= 9, 2500, 40, 0),
        new Goal("Defeat the Last Breath", s -> s.bossKills[1] > 0, 12e3, 80, 0),
        new Goal("Parry 25 heavy blows", s -> s.parries >= 25, 20e3, 0, 0),
        new Goal("Reach level 20", s -> s.level >= 20 || s.beat > 0, 30e3, 100, 0),
        new Goal("Defeat the Hunger", s -> s.bossKills[2] > 0, 60e3, 150, 2),
        new Goal("Let the heart beat once", s -> s.beat > 0, 500, 20, 3),
        new Goal("Find 20 different treasures", s -> seen(s) >= 20, 5e4, 100, 3),
        new Goal("Defeat the Foundry Mother", s -> s.bossKills[3] > 0, 1e6, 500, 5),
        new Goal("Hire three looters", s -> crewCount(s) >= 3, 1e6, 0, 5),
        new Goal("Defeat the Unstopped Heart", s -> s.bossKills[4] > 0, 1e7, 2000, 8),
        new Goal("Let the heart beat 5 times", s -> s.beat >= 5, 1e6, 0, 15),
        new Goal("Find something Divine", s -> { for (int p : s.powers) if (p > 0) return true; for (int f : s.foundBest) if (f == 6) return true; return false; }, 1e7, 1000, 10),
        new Goal("Defeat the Dreaming Mind", s -> s.bossKills[5] > 0, 1e9, 1e4, 25),
        new Goal("Complete the treasure codex", s -> seen(s) == TREASURES.length, 1e10, 0, 40),
        new Goal("Let the heart beat 15 times", s -> s.beat >= 15, 1e12, 0, 100)};

    public static boolean goalReady(Save s) { return s.goal < GOALS.length && GOALS[s.goal].done.test(s); }

    public static Goal claimGoal(Save s) {
        if (!goalReady(s)) return null;
        Goal g = GOALS[s.goal++];
        earn(s, g.gold);
        s.marrow += g.marrow;
        s.ichor += g.ichor;
        return g;
    }
}
