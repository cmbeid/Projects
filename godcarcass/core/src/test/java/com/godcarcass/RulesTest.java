package com.godcarcass;

import static org.junit.jupiter.api.Assertions.*;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class RulesTest {
    private static Item t(int id) { Item i = new Item(); i.kind = Item.TREASURE; i.id = id; i.level = 5; i.rarity = 1; return i; }

    private static void sound(Bag b) {
        int cells = 0, seen = 0;
        for (Item i : b.items) { cells += i.cells(); assertTrue(b.fits(i, i.x, i.y), "every packed item fits where it lies"); }
        for (int y = 0; y < b.rows; y++) for (int x = 0; x < b.cols; x++) if (b.at(x, y) != null) seen++;
        assertEquals(cells, seen, "no two items share a cell");
    }

    @Test void packingNeverOverlapsLosesOrWorsens() {
        for (int seed = 0; seed < 200; seed++) {
            Random r = new Random(seed);
            Bag b = new Bag(4 + r.nextInt(5), 3 + r.nextInt(3), 2, 1);
            List<Item> ground = new ArrayList<>();
            for (int i = 0; i < 14; i++) {
                Item q = i % 4 == 0 ? Item.gear(r, 10, r.nextInt(6)) : i % 5 == 0 ? Item.use(r.nextInt(3)) : Item.treasure(r, r.nextInt(6), 10, r.nextInt(6));
                if (i > 8 || !b.autoPlace(q)) ground.add(q);
            }
            sound(b);
            int n = b.items.size() + ground.size();
            double before = b.total();
            boolean gear = b.items.stream().anyMatch(i -> i.kind == Item.GEAR) || ground.stream().anyMatch(i -> i.kind == Item.GEAR && i.rarity >= 3);
            b.repack(ground);
            sound(b);
            assertEquals(n, b.items.size() + ground.size(), "nothing vanishes");
            if (!gear) assertTrue(b.total() + 1e-6 >= before);
        }
    }

    @Test void likeTouchingLikeIsWorthMore() {
        int a = -1, c = -1;
        for (int i = 0; i < Defs.TREASURES.length && c < 0; i++) for (int j = 0; j < Defs.TREASURES.length; j++)
            if (i != j && Defs.TREASURES[i].mat() == Defs.TREASURES[j].mat()) { a = i; c = j; break; }
        Bag b = new Bag(12, 8, 0, 0);
        Item p = t(a), q = t(c);
        assertTrue(b.place(p, 0, 0));
        double alone = b.value(p);
        assertTrue(b.autoPlace(q));
        assertEquals(1, b.links(p));
        assertEquals(alone * 1.1, b.value(p), 1e-9);
        b.remove(q);
        assertTrue(b.place(q, 8, 4));
        assertEquals(alone, b.value(p), 1e-9);
    }

    @Test void goldCellsSurviveDeath() {
        for (int seed = 0; seed < 60; seed++) {
            Save s = new Save();
            Run run = new Run(s, 0, seed);
            run.bag = new Bag(8, 5, 3, 3);
            Random r = new Random(seed);
            for (int i = 0; i < 30; i++) run.bag.autoPlace(Item.treasure(r, 0, 3, 0));
            List<Item> safe = run.bag.items.stream().filter(run.bag::isSafe).toList();
            List<Item> all = new ArrayList<>(run.bag.items);
            run.enter(Defs.Room.FIGHT);
            run.hp = 1e-9;
            for (int i = 0; i < 6000 && run.phase == Run.Phase.FIGHT; i++) { run.hp = Math.min(run.hp, 1e-9); run.foes.forEach(f -> f.hp = f.max); run.update(1 / 30.); }
            assertEquals(Run.Phase.DEAD, run.phase);
            assertTrue(run.bag.items.containsAll(safe), "gold cells keep their contents");
            assertEquals(all.size(), run.bag.items.size() + run.lost.size());
            double g = s.gold;
            Meta.Haul h = Meta.bank(s, run);
            assertTrue(h.died);
            assertEquals(g + h.gold, s.gold, 1e-6);
            assertNull(s.run);
        }
    }

    @Test void saveSurvivesTheRoundTrip() {
        Save s = new Save();
        Random r = new Random(1);
        s.gold = 1.234567890123e18;
        s.level = 42;
        for (int i = 0; i < 6; i++) { Item g = Item.gear(r, 30, 5); s.stash.add(g); s.worn[g.gear().slot().ordinal()] = Item.gear(r, 9, 4); }
        Run run = new Run(s, 0, 5);
        run.bag.autoPlace(Item.treasure(r, 0, 4, 3));
        run.enter(Defs.Room.CACHE);
        s.run = run.snapshot();
        String j = Godcarcass.json().toJson(s);
        Save q = Godcarcass.mend(Godcarcass.json().fromJson(Save.class, j));
        assertEquals(j, Godcarcass.json().toJson(q));
        assertEquals(s.gold, q.gold, s.gold * 1e-12);
        assertEquals(s.stash.get(2).title(), q.stash.get(2).title());
        Run back = new Run(q, q.run, 3);
        assertEquals(Run.Phase.LOOT, back.phase);
        assertEquals(run.chamber, back.chamber);
        assertEquals(Defs.Room.CACHE, back.room);
        assertEquals(run.bag.total(), back.bag.total(), 1e-6);
        assertEquals(run.ground.size(), back.ground.size());
    }

    @Test void olderSavesGrow() {
        Save q = Godcarcass.mend(Godcarcass.json().fromJson(Save.class, "{gold:5,up:[3,1],talent:[2],someday:9}"));
        assertEquals(3, q.up[0]);
        assertEquals(Defs.UPGRADES.length, q.up.length);
        assertEquals(Defs.TALENTS.length, q.talent.length);
    }

    @Test void heartbeatKeepsWhatItPromises() {
        Save s = new Save();
        Random r = new Random(2);
        s.gold = 1e9; s.marrow = 500; s.level = 30; s.up[0] = 9; s.lifeDepth = 40; s.unlocked = 4;
        s.hired[0] = true; s.found[3] = 2; s.stigma[1] = 4; s.stigma[Defs.S_HEIR] = 1; s.ichor = 2;
        assertFalse(Meta.beat(s, new int[0]), "not before the third boss");
        s.bossThisLife[2] = true;
        for (int i = 0; i < 80; i++) { Item g = Item.gear(r, 30, 3); s.worn[g.gear().slot().ordinal()] = g; }
        Item kept = s.worn[0];
        double pay = Meta.ichorFor(s);
        assertTrue(pay >= 1);
        assertTrue(Meta.beat(s, new int[]{0, 1, 2}));
        assertEquals(2 + pay, s.ichor, 1e-9);
        assertSame(kept, s.worn[0]);
        assertNull(s.worn[1], "one heirloom slot keeps one item");
        assertEquals(1, s.level);
        assertEquals(0, s.up[0]);
        assertEquals(0, s.marrow, 0);
        assertEquals(1, s.unlocked);
        assertEquals(4, s.stigma[1]);
        assertTrue(s.hired[0]);
        assertEquals(2, s.found[3]);
        assertFalse(Meta.canBeat(s));
    }

    @Test void timeAwayIsCapped() {
        Save a = new Save(), b = new Save();
        for (Save s : new Save[]{a, b}) { s.bossKills[0] = 1; s.gold = 1e6; assertTrue(Meta.hire(s, 0)); s.lastSeen = 1000; }
        Meta.catchUp(a, 1000 + 1000L * (long) Meta.offlineCap(a), new Random(1));
        Meta.catchUp(b, 1000 + 1000L * 3600 * 24 * 30, new Random(1));
        assertTrue(a.crewGold > 0);
        assertEquals(a.crewGold, b.crewGold, a.crewGold * .01);
        double g = a.crewGold;
        Meta.catchUp(a, 500, new Random(1));
        assertEquals(g, a.crewGold, 1e-9, "a clock set back pays nothing");
    }

    @Test void theFenceEmptiesTheBagOnce() {
        Save s = new Save();
        Run run = new Run(s, 0, 1);
        run.bag.autoPlace(Item.treasure(new Random(1), 0, 4, 2));
        double v = run.sellHere();
        assertTrue(v > 0);
        assertEquals(v, s.gold, 1e-9);
        assertEquals(0, run.sellHere(), 1e-9);
    }

    private static Item coat(int level, int rarity) {
        Item t = new Item();
        t.kind = Item.GEAR;
        for (int i = 0; i < Defs.GEARS.length; i++) if (Defs.GEARS[i].slot() == Defs.Slot.COAT) t.id = i;
        t.level = level;
        t.rarity = rarity;
        return t;
    }

    /** Life after one tick at this share of it, with one poultice and one censer in the bag. */
    private static Run hurt(double share, boolean auto, boolean autoHeal, int... skills) {
        Save s = new Save();
        s.level = 30;
        s.up[Defs.U_AUTO] = 1;
        s.auto = auto;
        s.autoHeal = autoHeal;
        s.skills = skills;
        Run run = new Run(s, 0, 1);
        run.bag = new Bag(5, 3, 0, 0);
        run.bag.autoPlace(Item.use(0));
        run.bag.autoPlace(Item.use(1));
        run.hp = run.st.life * share;
        run.update(.01);
        return run;
    }

    @Test void autoDrinksPoulticesOnlyInNeed() {
        Run low = hurt(.3, true, true, 1, 3, 4);
        assertEquals(1, low.bag.items.size());
        assertEquals(1, low.bag.items.get(0).id, "the censer is left alone");
        assertTrue(low.hp > low.st.life * .6);
        assertEquals(2, hurt(.4, true, true, 1, 3, 4).bag.items.size(), "not hurt enough");
        assertEquals(2, hurt(.3, true, false, 1, 3, 4).bag.items.size(), "switched off");
        assertEquals(2, hurt(.3, false, true, 1, 3, 4).bag.items.size(), "auto is off");
        Run blood = hurt(.3, true, true, 1, 2, 3);
        assertEquals(2, blood.bag.items.size(), "Bloodlet goes first");
        assertTrue(blood.cd[2] > 0);
    }

    @Test void theFenceBuysSpareGear() {
        Save s = new Save();
        s.worn[Defs.Slot.COAT.ordinal()] = coat(10, 2);
        Run run = new Run(s, 0, 1);
        run.bag = new Bag(9, 9, 0, 0);
        Item junk = coat(5, 1), better = coat(20, 2), mythic = coat(1, 4), bandage = Item.use(0);
        for (Item t : List.of(junk, better, mythic, bandage)) assertTrue(run.bag.autoPlace(t));
        double want = run.fencePrice(junk), v = run.sellHere();
        assertTrue(v > 0);
        assertEquals(want, v, 1e-9);
        assertFalse(run.bag.items.contains(junk));
        assertTrue(run.bag.items.containsAll(List.of(better, mythic, bandage)), "upgrades, Mythics and supplies stay");
        assertEquals(0, run.sellHere(bandage), 1e-9);
        double w = run.sellHere(mythic);
        assertTrue(w > 0);
        assertEquals(v + w, s.gold, 1e-9);
        assertEquals(0, run.sellHere(mythic), 1e-9, "sold once is sold");
    }

    /** The pair from a player's screenshot: a level 33 Common lantern was rated +149% over a level 19 Mythic that beat it in every line. */
    @Test void worseInEveryLineIsWorseOverall() {
        Save s = new Save();
        s.level = 15;
        Item a = new Item(), w = new Item();
        a.kind = w.kind = Item.GEAR;
        while (a.gear().slot() != Defs.Slot.LANTERN) a.id = ++w.id;
        a.level = 33;
        w.level = 19;
        w.rarity = 4;
        w.affix = new int[]{Defs.Affix.DAMAGE.ordinal(), Defs.Affix.STEAL.ordinal(), Defs.Affix.XP.ordinal(), Defs.Affix.HASTE.ordinal()};
        w.roll = new double[]{16.7, 2.1, 15, 7};
        s.worn[a.gear().slot().ordinal()] = w;
        System.out.println("    lanterns: " + Meta.gainText(Meta.gain(s, a)));
        assertTrue(Meta.gain(s, a) < -.1);

        Random r = new Random(5);
        int checked = 0;
        for (int i = 0; i < 60000; i++) {
            Item p = Item.gear(r, 1 + r.nextInt(60), r.nextInt(5)), q = Item.gear(r, 1 + r.nextInt(60), r.nextInt(6));
            if (p.gear().slot() != q.gear().slot() || p.gear().slot() == Defs.Slot.WEAPON && p.id != q.id) continue;
            s.worn[q.gear().slot().ordinal()] = q;
            if (Compare.rows(s, p, q).stream().anyMatch(x -> !x.label().equals("Overall") && x.side() > 0)) continue;
            checked++;
            assertTrue(Meta.gain(s, p) <= 1e-9, p.title() + " " + p.level + " against " + q.title() + " " + q.level);
        }
        assertTrue(checked > 500, "only " + checked + " pairs");
    }

    @Test void ichorAddsUp() {
        Save s = new Save();
        assertEquals(0, Meta.ichorFor(s));
        s.bossThisLife[0] = s.bossThisLife[1] = s.bossThisLife[2] = true;
        s.lifeDepth = 36;
        assertEquals(13, Meta.ichorFor(s));
        assertEquals(3, Meta.nextBoss(s));
        double promised = Meta.ichorWith(s, 3);
        assertEquals(20, promised);
        s.bossThisLife[3] = true;
        s.lifeDepth = 49;
        assertEquals(promised, Meta.ichorFor(s), "the promise holds");
    }

    @Test void aDeathComesWithAdvice() {
        Save s = new Save();
        Run run = new Run(s, 0, 1);
        run.bag = new Bag(5, 3, 0, 0);
        run.bag.autoPlace(Item.use(0));
        s.talentPoints = 2;
        run.hp = .001;
        run.foes.get(0).timer = 0;
        for (int i = 0; i < 2000 && run.phase == Run.Phase.FIGHT; i++) { run.hp = Math.min(run.hp, .001); run.update(.05); }
        assertEquals(Run.Phase.DEAD, run.phase);
        assertTrue(run.hurt > 0);
        var tips = Meta.bank(s, run).tips;
        assertTrue(tips.get(0).text().contains("poultice"), tips.toString());
        assertTrue(tips.get(1).text().contains("2 talent points"), tips.toString());
        assertTrue(tips.size() >= 3);

        Save bare = new Save();         // nothing to spend, nothing went wrong: still something to say
        assertFalse(Meta.advice(bare, new Run(bare, 0, 1)).isEmpty());
    }

    @Test void everyTipHasItsIcon() throws Exception {
        var dir = java.nio.file.Path.of("").toAbsolutePath();
        while (!java.nio.file.Files.isDirectory(dir.resolve("assets"))) dir = dir.getParent();
        String atlas;
        try (var l = java.nio.file.Files.list(dir.resolve("assets"))) {
            atlas = l.filter(f -> f.toString().endsWith(".atlas")).map(f -> { try { return java.nio.file.Files.readString(f); } catch (java.io.IOException e) { throw new RuntimeException(e); } }).reduce("", String::concat);
        }
        String code = java.nio.file.Files.readString(dir.resolve("core/src/main/java/com/godcarcass/Meta.java"));
        var m = java.util.regex.Pattern.compile("new Tip\\(\"(\\w+)\"").matcher(code);
        int n = 0;
        for (; m.find(); n++) assertTrue(atlas.contains("icon_" + m.group(1) + "\n"), "no icon_" + m.group(1));
        assertTrue(n > 8, "found " + n);
    }

    /** Seconds of a minute with the Foundry Mother that she spends open, parrying all her heavy blows but the one numbered skip. */
    private static double openTime(int seed, int skip, int[] cracks) {
        Save s = new Save();
        Run run = new Run(s, 3, seed);
        run.chamber = 9;
        run.enter(Defs.Room.BOSS);
        Run.Foe f = run.foes.get(0);
        f.hp = f.max = 1e15;
        double open = 0;
        int blow = 0;
        boolean was = true;
        for (int i = 0; i < 3000; i++) {
            run.st.life = run.hp = 1e12;
            run.update(.02);
            for (Run.Event e : run.events) if (e.type() == Run.Ev.WARN) blow++;
            run.events.clear();
            if (f.wind > 0 && f.wind < .25 && blow != skip) run.use(0);
            if (!f.plated) open += .02;
            if (was && !f.plated) cracks[0]++;
            was = f.plated;
        }
        return open;
    }

    @Test void parryingKeepsTheFoundryMotherOpen() {
        for (int seed = 0; seed < 20; seed++) {
            int[] c = {0}, d = {0};
            assertTrue(openTime(seed, -1, c) > 42, "parry everything and she stays open");
            assertEquals(1, c[0], "cracked once, and never shut again");
            openTime(seed, 2, d);
            assertEquals(2, d[0], "miss one and the plates close");
        }
    }

    @Test void wearBestLeavesNothingBetterBehind() {
        Random r = new Random(8);
        for (int n = 0; n < 30; n++) {
            Save s = new Save();
            for (int i = 0; i < 40; i++) s.stash.add(Item.gear(r, 10 + r.nextInt(20), r.nextInt(6)));
            Meta.wearBest(s);
            for (Item t : s.stash) assertFalse(Meta.better(s, t));
        }
        Save s = new Save();
        for (int i = 0; i < 48; i++) s.stash.add(Item.gear(r, 20, 3));
        for (int k = 0; k < 200; k++) for (Item t : s.stash) Meta.gain(s, t);
        long t0 = System.nanoTime();
        for (int k = 0; k < 200; k++) for (Item t : s.stash) Meta.gain(s, t);
        System.out.printf("    a whole stash: %.3f ms%n", (System.nanoTime() - t0) / 2e8);
    }

    @Test void comparisonShowsBothSides() {
        Item a = new Item(), w = new Item();
        a.kind = w.kind = Item.GEAR;
        a.level = 7;
        w.level = 12;
        a.affix = new int[]{Defs.Affix.CRIT.ordinal()};
        a.roll = new double[]{3};
        w.affix = new int[]{Defs.Affix.LIFE.ordinal()};
        w.roll = new double[]{8};
        Save s = new Save();
        s.worn[0] = w;
        var m = new java.util.HashMap<String, Compare.Row>();
        for (Compare.Row r : Compare.rows(s, a, w)) assertNull(m.put(r.label(), r), "no row appears twice");
        assertEquals(-1, m.get("Damage").side());
        assertEquals(0, m.get("Swing Speed").side());
        assertEquals(1, m.get("Critical Chance").side());
        assertNull(m.get("Critical Chance").right());
        assertEquals(-1, m.get("Bonus Life").side());
        assertNull(m.get("Bonus Life").left());
        assertTrue(m.get("Overall").left().startsWith("-"));
        assertTrue(Compare.rows(s, a, null).stream().noneMatch(r -> r.side() < 0 || r.label().equals("Overall")));
    }
}
