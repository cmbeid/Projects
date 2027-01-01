package com.godcarcass;

import static com.godcarcass.Defs.*;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** One descent. Pure rules: drawing and sound listen to the event list. */
public class Run {
    public enum Phase { FIGHT, LOOT, BOON, DEAD, OUT }

    public enum Ev { SWING, HIT, CRIT, DODGE, HURT, BLOCKED, PARRY, WARN, STRIKE, ENEMY_DIE, SKILL, HEAL, STIR, BURN, STEAL_ITEM, RETURN_ITEM, SUMMON, FORGET, ENRAGE, DEATHSAVE, CLEAR, DIE, SPAWN, BOSS, LEVEL, SAY }

    public record Event(Ev type, int who, double amount, String text) {}

    public static class Foe {
        public Monster def;
        public int zone, index;                 // index 4 is the zone's boss
        public double hp, max, dmg, timer, period, stun, wind = -1, windMax, burn, burnT, ability = 7;
        public int swings;
        public boolean elite, plated, enraged, dead;
        public Item stolen;
        public double heavyEvery = 4;
        public boolean boss() { return index == 4; }
        public boolean forged() { return boss() && zone == 3; }        // the Foundry Mother
    }

    /** What is written to disk between chambers, so a killed app never costs a haul. */
    public static class Snapshot {
        public int zone, chamber, room;
        public double hp, wake;
        public Bag bag;
        public ArrayList<Item> ground = new ArrayList<>();
        public int[] boons = {};
        public int[] doors = {};
        public boolean refused, oath, cleared;
        public double xp;
        public int kills;
    }

    public final Save s;
    public final Random r;
    public Stats st;
    public Phase phase = Phase.FIGHT;
    public int zone, chamber;                   // chamber counts from 1
    public Room room = Room.FIGHT;
    public double hp, wake, xpGained;
    public Bag bag;
    public ArrayList<Item> ground = new ArrayList<>();
    public ArrayList<Boon> boons = new ArrayList<>();
    public Boon[] offer = {};
    public Room[] doors = {};
    public ArrayList<Foe> foes = new ArrayList<>();
    public ArrayList<Event> events = new ArrayList<>();
    public double[] cd = new double[SKILLS.length];
    public double attack, brace, braceAge = 9, frenzy, poison, poisonT, time;
    public int combo, killed, bossBeaten = -1;
    public boolean refused, oath, chasing, cleared;
    public ArrayList<Item> lost = new ArrayList<>();
    public double soldHere;
    public double hurt, hurtHeavy, began = 1;   // this fight: damage taken, how much of it from heavy blows, and the share of life it began with
    public boolean snapshotDirty;               // the bag was rearranged since the last save

    public Run(Save s, int zone, long seed) {
        this.s = s;
        this.zone = zone;
        r = new Random(seed);
        st = Stats.of(s, boons);
        hp = st.life;
        int[] sw = {2, 2, 3, 3, 4}, sh = {1, 2, 2, 3, 3};
        int q = s.up[U_SAFE];
        bag = new Bag(5 + s.up[U_COLS], 3 + s.up[U_ROWS], sw[q], sh[q]);
        for (int i = 0; i < s.up[U_SUPPLY]; i++) bag.autoPlace(Item.use(i % 2));
        if (st.has(Power.CALM)) wake = -25;
        cd[0] = 0;
        enter(Room.FIGHT);
    }

    public Run(Save s, Snapshot q, long seed) {
        this.s = s;
        zone = q.zone;
        r = new Random(seed);
        for (int b : q.boons) boons.add(Boon.values()[b]);
        st = Stats.of(s, boons);
        chamber = q.chamber;
        room = Room.values()[q.room];
        hp = Math.min(q.hp, st.life);
        wake = q.wake;
        bag = q.bag;
        ground = q.ground;
        doors = new Room[q.doors.length];
        for (int i = 0; i < doors.length; i++) doors[i] = Room.values()[q.doors[i]];
        refused = q.refused;
        oath = q.oath;
        cleared = q.cleared;
        xpGained = q.xp;
        killed = q.kills;
        phase = Phase.LOOT;
    }

    public Snapshot snapshot() {
        Snapshot q = new Snapshot();
        q.zone = zone;
        q.chamber = chamber;
        q.room = room.ordinal();
        q.hp = hp;
        q.wake = wake;
        q.bag = bag;
        q.ground = ground;
        q.boons = boons.stream().mapToInt(Enum::ordinal).toArray();
        q.doors = new int[doors.length];
        for (int i = 0; i < doors.length; i++) q.doors[i] = doors[i].ordinal();
        q.refused = refused;
        q.oath = oath;
        q.cleared = cleared;
        q.xp = xpGained;
        q.kills = killed;
        return q;
    }

    void ev(Ev t, int who, double a) { events.add(new Event(t, who, a, null)); }
    void ev(Ev t, int who, double a, String x) { events.add(new Event(t, who, a, x)); }

    /** How long the Foundry Mother stays open after a parry. Her heavy blows come a little faster than this. */
    public static final double PLATE_TIME = 12;
    public static final int ZONE_STEP = 13, BEAT_STEP = 3;

    /** Difficulty: each zone starts a step above the last one's boss, and keeps climbing past its own. */
    public static double level(Save s, int zone, int chamber) {
        return zone * ZONE_STEP + chamber + Math.max(0, chamber - 10) * .5 + s.beat * BEAT_STEP;
    }

    public double level() { return level(s, zone, chamber); }
    public int tier() { return wake < 30 ? 0 : wake < 60 ? 1 : wake < 100 ? 2 : 3; }
    public static final String[] TIER = {"Still", "Stirring", "Restless", "AWAKE"};
    double wk() { return Math.max(0, wake); }

    public void addWake(double w) {
        int t = tier();
        wake = Math.min(200, w > 0 ? wake + w * st.wake : wake + w);
        if (tier() > t) ev(Ev.STIR, tier(), wake);
    }

    // ---------------------------------------------------------------- rooms
    public void enter(Room q) {
        room = q;
        chamber++;
        cleared = false;
        soldHere = 0;
        foes.clear();
        ground.clear();
        addWake(q.wake);
        switch (q) {
            case FIGHT, ELITE, BOSS -> fight(q);
            case CACHE -> {
                int n = 2 + r.nextInt(2);
                for (int i = 0; i < n; i++) ground.add(drop(0, .22));
                clear();
            }
            case REST -> { heal(st.life * .45); clear(); }
            case SHRINE -> {
                ArrayList<Boon> all = new ArrayList<>(List.of(Boon.values()));
                all.removeAll(boons);
                offer = new Boon[Math.min(3, all.size())];
                for (int i = 0; i < offer.length; i++) offer[i] = all.remove(r.nextInt(all.size()));
                if (offer.length == 0) { heal(st.life * .45); clear(); }
                else phase = Phase.BOON;
            }
            case MERCHANT -> {
                for (int i = 0; i < 2; i++) ground.add(Item.use(r.nextInt(3)));
                clear();
            }
        }
    }

    public void takeBoon(int i) {
        if (phase != Phase.BOON) return;
        double f = hp / st.life;
        boons.add(offer[i]);
        st = Stats.of(s, boons);
        hp = f * st.life;
        clear();
    }

    /** The fence pays three quarters, but it is gold you can't lose. Supplies aren't for sale. */
    public double fencePrice(Item t) {
        if (t.kind == Item.USE) return 0;
        return Math.floor(bag.value(t) * .75 * (t.kind == Item.TREASURE ? st.worth : 1));
    }

    /** Would "Sell spare" take it? All treasure, and gear that is no better than what is worn. Mythic and Divine gear goes one at a time. */
    public boolean spare(Item t) {
        return t.kind == Item.TREASURE || t.kind == Item.GEAR && !t.locked && t.rarity < 4 && !Meta.better(s, t);
    }

    /** What the whole lot would fetch, priced while like still touches like. */
    public double fenceTotal() {
        double v = 0;
        for (Item t : bag.items) if (spare(t)) v += fencePrice(t);
        return v;
    }

    public double sellHere() {
        double v = fenceTotal();
        for (Item t : new ArrayList<>(bag.items)) if (spare(t)) { Meta.note(s, t); bag.remove(t); }
        return paid(v);
    }

    /** Sell one thing, from the bag or off the ground. */
    public double sellHere(Item t) {
        double v = fencePrice(t);
        if (v <= 0 || !bag.items.contains(t) && !ground.contains(t)) return 0;
        Meta.note(s, t);
        bag.remove(t);
        ground.remove(t);
        return paid(v);
    }

    private double paid(double v) {
        soldHere += v;
        Meta.earn(s, v);
        return v;
    }

    private void fight(Room q) {
        phase = Phase.FIGHT;
        foes.clear();
        hurt = hurtHeavy = 0;
        began = hp / st.life;
        attack = .6;
        poison = 0;
        for (int i = 1; i < cd.length; i++) cd[i] = Math.min(cd[i], SKILLS[i].cd());
        if (q == Room.BOSS) {
            foes.add(foe(4, false));
            ev(Ev.BOSS, 0, 0, BOSS_LINE[zone]);
        } else if (q == Room.ELITE || wake >= 100) {
            foes.add(foe(r.nextInt(4), true));
            if (chamber > 6 && r.nextDouble() < .5) foes.add(foe(r.nextInt(4), false));
        } else {
            int n = chamber < 3 ? 1 + (chamber == 2 ? 1 : 0) : 1 + r.nextInt(chamber > 5 ? 3 : 2);
            for (int i = 0; i < n; i++) foes.add(foe(r.nextInt(4), false));
            double k = n == 1 ? 1.25 : n == 2 ? .78 : .58;
            for (Foe f : foes) { f.max = f.hp = f.max * k; f.dmg *= n == 1 ? 1.1 : n == 2 ? .72 : .55; }
        }
        ev(Ev.SPAWN, foes.size(), 0);
    }

    private Foe foe(int i, boolean elite) {
        Foe f = new Foe();
        f.zone = zone;
        f.index = i;
        f.def = i == 4 ? BOSSES[zone] : MONSTERS[zone][i];
        f.elite = elite;
        double L = level(), w = wk();
        f.max = f.hp = monsterHp(L) * f.def.hp() * (1 + w * .008) * (elite ? 2.5 : 1);
        f.dmg = monsterDmg(L) * f.def.dmg() * (1 + w * .006) * (elite ? 1.3 : 1);
        f.period = f.def.period();
        f.timer = f.period * (.7 + r.nextDouble() * .5);
        f.heavyEvery = f.def.trait() == Trait.BRUTE ? 2 : f.boss() ? (zone == 4 ? 3 : 4) : 4;
        f.plated = f.forged();
        return f;
    }

    // ---------------------------------------------------------------- the fight
    public void update(double dt) {
        if (phase != Phase.FIGHT) return;
        time += dt;
        for (int i = 0; i < cd.length; i++) cd[i] = Math.max(0, cd[i] - dt * (i == 0 ? 1 : st.haste));
        brace = Math.max(0, brace - dt);
        braceAge += dt;
        frenzy = Math.max(0, frenzy - dt);
        if (boons.contains(Boon.MEND)) hp = Math.min(st.life, hp + st.life * .015 * dt);
        if (poisonT > 0) {
            poisonT -= dt;
            hp -= poison * dt;
            hurt += poison * dt;
            if (hp <= 0) { death(); if (phase == Phase.DEAD) return; }
        }
        if (s.auto && s.up[U_AUTO] > 0) autoSkills();
        attack -= dt * st.speed * (frenzy > 0 ? 2 : 1);
        if (attack <= 0) { attack += 1.05; blow(); }
        for (int i = 0; i < foes.size() && phase == Phase.FIGHT; i++) step(foes.get(i), i, dt);
        if (phase == Phase.FIGHT) {
            foes.removeIf(f -> f.dead);
            if (foes.isEmpty()) won();
        }
    }

    public Foe front() { for (Foe f : foes) if (!f.dead) return f; return null; }

    private void step(Foe f, int i, double dt) {
        if (f.dead) return;
        if (f.burnT > 0) {
            f.burnT -= dt;
            f.hp -= f.burn * dt;
            if (f.hp <= 0) { kill(f, i); return; }
        }
        if (f.stun > 0) { f.stun -= dt; return; }
        double q = f.enraged ? 1.3 : 1;
        if (f.boss()) {
            f.ability -= dt * q;
            if (f.ability <= 0 && f.wind < 0) ability(f, i);
        }
        if (f.wind >= 0) {          // a heavy blow is on its way
            double before = f.wind;
            f.wind -= dt;
            if (before > .16 && f.wind <= .16 && braceAge > 1 && cd[0] <= 0 && r.nextDouble() < st.parryLuck) doBrace();
            if (f.wind < 0) {
                f.timer = f.period;
                strike(f, i, true);
            }
            return;
        }
        // enemies in the back row wait their turn a little longer
        f.timer -= dt * q * (i == 0 ? 1 : .8);
        if (f.timer <= 0) {
            f.swings++;
            if (f.swings % f.heavyEvery == 0) {
                f.wind = f.windMax = f.boss() ? .95 : 1.05;
                ev(Ev.WARN, i, f.wind);
            } else {
                f.timer += f.period;
                strike(f, i, false);
            }
        }
    }

    private void strike(Foe f, int i, boolean heavy) {
        ev(Ev.STRIKE, i, heavy ? 1 : 0);
        double d = f.dmg * (heavy ? 2.6 : 1) * (.92 + r.nextDouble() * .16);
        if (heavy && f.def.trait() == Trait.SCREAM) { addWake(1.5); }
        if (heavy && braceAge < .45) {
            s.parries++;
            ev(Ev.PARRY, i, 0);
            f.stun = f.boss() ? 1.6 : 2.4;
            if (f.forged()) {          // every parry buys the full time, so parrying them all keeps her open
                f.ability = PLATE_TIME;
                if (f.plated) { f.plated = false; ev(Ev.SAY, i, 0, "The plates crack! Hit her now."); }
            }
            if (st.has(Power.MEND)) heal(st.life * .15);
            hurt(f, i, st.damage * 2.5, false, true);
            return;
        }
        d *= 1 - st.block(d);
        if (brace > 0) { d *= .2; ev(Ev.BLOCKED, i, d); }
        else ev(Ev.HURT, i, d);
        hp -= d;
        hurt += d;
        if (heavy) hurtHeavy += d;
        switch (f.def.trait()) {
            case VENOM -> { poison = Math.max(poison, d * .16); poisonT = 3; }
            case LEECH -> f.hp = Math.min(f.max, f.hp + d * 1.1);
            default -> {}
        }
        if (hp <= 0) death();
    }

    private void ability(Foe f, int i) {
        switch (zone) {
            case 0 -> {
                f.ability = 13;
                if (foes.size() < 3) {
                    Foe k = foe(r.nextInt(3), false);
                    k.max = k.hp = k.max * .4;
                    k.dmg *= .45;
                    foes.add(k);
                    ev(Ev.SUMMON, foes.size() - 1, 0, "It shakes something loose!");
                }
            }
            case 1 -> { f.ability = 8; addWake(4); ev(Ev.SAY, i, 0, "It sighs. The Wake rises."); }
            case 2 -> {
                f.ability = 11;
                Item best = null;
                if (f.stolen == null) for (Item t : bag.items) if (t.kind != Item.USE && !bag.isSafe(t) && (best == null || bag.value(t) > bag.value(best))) best = t;
                if (best != null) {
                    bag.remove(best);
                    f.stolen = best;
                    ev(Ev.STEAL_ITEM, i, 0, "It swallows your " + best.title() + "!");
                } else { f.hp = Math.min(f.max, f.hp + f.max * .04); ev(Ev.SAY, i, 0, "It chews on itself and heals."); }
            }
            case 3 -> { f.ability = PLATE_TIME; if (!f.plated) { f.plated = true; ev(Ev.SAY, i, 0, "She hammers her plates shut."); } }
            case 4 -> { f.ability = 9; f.wind = f.windMax = .85; ev(Ev.WARN, i, f.wind); }
            default -> {
                f.ability = 10;
                for (int k = 1; k < cd.length; k++) cd[k] = Math.max(cd[k], 4);
                ev(Ev.FORGET, i, 0, "What were you about to do?");
            }
        }
    }

    private void blow() {
        Foe f = front();
        if (f == null) return;
        int i = foes.indexOf(f);
        ev(Ev.SWING, i, 0);
        combo++;
        boolean twin = st.has(Power.TWIN) && combo % 5 == 0;
        hit(f, i, st.damage, false);
        if (twin && !f.dead) hit(f, i, st.damage, false);
        if (!f.dead && st.weapon == GEARS[1] && r.nextDouble() < .15) f.stun = Math.max(f.stun, f.boss() ? .4 : .9);
        if (st.weapon == GEARS[2]) for (int j = i + 1; j < foes.size(); j++) if (!foes.get(j).dead) { hit(foes.get(j), j, st.damage * .5, false); break; }
    }

    private void hit(Foe f, int i, double d, boolean skill) {
        if (!skill && f.stun <= 0 && f.def.trait() == Trait.EVASIVE && r.nextDouble() < (f.boss() ? .15 : .25)) { ev(Ev.DODGE, i, 0); return; }
        boolean c = r.nextDouble() * 100 < st.crit;
        hurt(f, i, d * (c ? st.critDmg : 1), c, skill);
    }

    private void hurt(Foe f, int i, double d, boolean crit, boolean skill) {
        d *= .9 + r.nextDouble() * .2;
        if (skill) d *= st.skillDmg;
        if (f.forged()) d *= (f.plated ? .35 : 1) * (skill ? 1.2 : 1);      // her plates are all the armor she has
        else if (f.def.trait() == Trait.ARMORED) d *= skill ? 1.2 : .72;
        f.hp -= d;
        ev(crit ? Ev.CRIT : Ev.HIT, i, d);
        if (st.steal > 0) hp = Math.min(st.life, hp + Math.min(d, f.max * .2) * st.steal);
        if (!skill && f.def.trait() == Trait.THORNS) { hp -= Math.min(st.life * .012, f.dmg * .12); if (hp <= 0) { death(); if (phase == Phase.DEAD) return; } }
        if (st.has(Power.EMBER)) { f.burn = d * .4 / 3; f.burnT = 3; }
        if (f.boss() && !f.enraged && f.hp < f.max * .5 && f.hp > 0) { f.enraged = true; ev(Ev.ENRAGE, i, 0, "It is angry now."); }
        if (f.hp <= 0 || st.has(Power.EXECUTE) && !f.boss() && f.hp < f.max * .15) kill(f, i);
    }

    private void kill(Foe f, int i) {
        if (f.dead) return;
        f.dead = true;
        f.hp = 0;
        killed++;
        s.kills[f.zone * 5 + f.index]++;
        ev(Ev.ENEMY_DIE, i, f.boss() ? 1 : 0);
        double x = 7 * Math.pow(1.072, level()) * (f.boss() ? 9 : f.elite ? 3 : 1) * (1 + wk() * .004);
        gainXp(x);
        if (f.stolen != null) { ground.add(f.stolen); ev(Ev.RETURN_ITEM, i, 0, "You get your " + f.stolen.title() + " back."); f.stolen = null; }
        if (f.boss()) {
            s.bossKills[zone]++;
            s.bossThisLife[zone] = true;
            bossBeaten = zone;
            if (zone < 5 && s.unlocked < zone + 2) s.unlocked = zone + 2;
            for (Foe o : foes) if (!o.dead) { o.dead = true; ev(Ev.ENEMY_DIE, foes.indexOf(o), 0); }
        }
    }

    private void gainXp(double x) {
        x *= st.xp;
        xpGained += x;
        s.xp += x;
        while (s.xp >= xpFor(s.level)) {
            s.xp -= xpFor(s.level);
            s.level++;
            s.talentPoints++;
            double f = hp / st.life;
            st = Stats.of(s, boons);
            hp = Math.min(st.life, f * st.life + st.life * .25);
            ev(Ev.LEVEL, s.level, 0);
        }
    }

    public void heal(double a) { heal(a, ""); }

    private void heal(double a, String from) {
        if (a <= 0) return;
        hp = Math.min(st.life, hp + a);
        ev(Ev.HEAL, 0, a, from);
    }

    private void death() {
        if (!oath && st.has(Power.OATH)) { oath = true; hp = st.life * .5; poisonT = 0; ev(Ev.DEATHSAVE, 0, 0, "Oathbound"); return; }
        if (!refused && s.talent[T_REFUSE] > 0) { refused = true; hp = st.life * .35; poisonT = 0; ev(Ev.DEATHSAVE, 0, 0, "You refuse"); return; }
        hp = 0;
        phase = Phase.DEAD;
        ev(Ev.DIE, 0, 0);
        for (Foe f : foes) if (f.stolen != null) lost.add(f.stolen);
        for (Item t : new ArrayList<>(bag.items)) {
            if (bag.isSafe(t)) continue;
            if (r.nextDouble() < st.insure) { bag.remove(t); lost.add(t); }
        }
        s.deaths++;
    }

    // ---------------------------------------------------------------- skills and pockets
    public boolean canUse(int skill) { return phase == Phase.FIGHT && cd[skill] <= 0 && s.level >= SKILLS[skill].level(); }

    private void doBrace() { cd[0] = SKILLS[0].cd(); brace = 1.0; braceAge = 0; ev(Ev.SKILL, 0, 0); }

    public boolean use(int k) {
        if (!canUse(k)) return false;
        if (k == 0) { doBrace(); return true; }
        cd[k] = SKILLS[k].cd();
        ev(Ev.SKILL, k, 0);
        Foe f = front();
        ArrayList<Foe> l = new ArrayList<>(foes);
        double d = st.damage;
        switch (k) {
            case 1 -> { for (Foe o : l) if (!o.dead) hit(o, foes.indexOf(o), d * 1.8, true); }
            case 2 -> { if (f != null) hit(f, foes.indexOf(f), d * 1.2, true); heal(st.life * .22); }
            case 3 -> { for (Foe o : l) if (!o.dead) { hit(o, foes.indexOf(o), d * 1.3, true); o.stun = Math.max(o.stun, o.boss() ? 1.2 : 2.5); if (!o.boss()) o.wind = -1; } }
            case 4 -> frenzy = 5;
            default -> { if (f != null) hurt(f, foes.indexOf(f), d * 4.2 * st.critDmg, true, true); }
        }
        return true;
    }

    private void autoSkills() {
        Foe f = front();
        if (f == null) return;
        if (hp < st.life * .35) {           // in trouble: Bloodlet comes back, a poultice doesn't
            for (int k : s.skills) if (k == 2 && canUse(k)) { use(k); return; }
            if (s.autoHeal) for (Item t : bag.items) if (t.kind == Item.USE && t.id == 0) { useItem(t); return; }
        }
        for (int k : s.skills) {
            if (k <= 0 || !canUse(k)) continue;
            if (k == 2 && hp > st.life * .62) continue;
            use(k);
            return;
        }
    }

    public boolean useItem(Item t) {
        if (t.kind != Item.USE || phase == Phase.DEAD || phase == Phase.OUT) return false;
        if (t.id == 0) { if (hp >= st.life) return false; heal(st.life * .4, "Poultice "); }
        else if (t.id == 1) { if (wake <= 0) return false; addWake(-20); if (wake < 0) wake = 0; ev(Ev.HEAL, 1, 0); }
        else { if (phase != Phase.FIGHT) return false; for (Foe f : foes) { f.stun = Math.max(f.stun, 4); f.wind = -1; } ev(Ev.SKILL, 3, 0); }
        bag.remove(t);
        ground.remove(t);
        return true;
    }

    // ---------------------------------------------------------------- after the fight
    Item drop(int floor, double gearChance) {
        double luck = st.luck + wk() * .012;
        int q = Item.rollRarity(r, luck, st.top, floor);
        double L = level();
        if (r.nextDouble() < gearChance) return Item.gear(r, L, q);
        if (r.nextDouble() < .07) return Item.use(r.nextInt(3));
        // deeper zones still hold older things
        int z = zone > 0 && r.nextDouble() < .2 ? r.nextInt(zone) : zone;
        Item t = Item.treasure(r, z, L, q);
        t.worth = Math.ceil(t.worth * (1 + wk() * .006));
        return t;
    }

    private void won() {
        if (chasing) { phase = Phase.OUT; ev(Ev.CLEAR, 0, 0); return; }
        int n = room == Room.BOSS ? 4 : room == Room.ELITE ? 2 : 1 + (r.nextDouble() < .55 ? 1 : 0);
        if (r.nextDouble() < st.extraDrop) n++;
        for (int i = 0; i < n; i++) {
            int fl = room == Room.BOSS && i == 0 ? 3 : room == Room.ELITE && i == 0 ? 2 : room == Room.BOSS ? 1 : 0;
            ground.add(drop(fl, room == Room.BOSS && i < 2 ? 1 : room == Room.ELITE && i == 0 ? .6 : .3));
        }
        clear();
    }

    private void clear() {
        phase = Phase.LOOT;
        cleared = true;
        poisonT = 0;
        foes.clear();
        if (room == Room.FIGHT || room == Room.ELITE || room == Room.BOSS) hp = Math.min(st.life, hp + st.life * st.rest);
        s.best[zone] = Math.max(s.best[zone], chamber);
        s.lifeDepth = Math.max(s.lifeDepth, level() - s.beat * BEAT_STEP);
        doors = rollDoors();
        ev(Ev.CLEAR, 0, 0);
    }

    private Room[] rollDoors() {
        if ((chamber + 1) % 10 == 0) return new Room[]{Room.BOSS};
        int n = 2 + (r.nextDouble() < .5 ? 1 : 0) + s.talent[T_KEY];
        ArrayList<Room> pool = new ArrayList<>();
        for (int i = 0; i < 5; i++) pool.add(Room.FIGHT);
        for (int i = 0; i < 3; i++) pool.add(Room.ELITE);
        for (int i = 0; i < 2; i++) pool.add(Room.CACHE);
        pool.add(Room.SHRINE); pool.add(Room.SHRINE);
        pool.add(Room.REST); pool.add(Room.REST);
        if (chamber > 3) pool.add(Room.MERCHANT);
        Room[] d = new Room[n];
        for (int i = 0; i < n; i++) {
            Room q;
            do q = i == 0 ? r.nextDouble() < .7 ? Room.FIGHT : Room.ELITE : pool.get(r.nextInt(pool.size())); while (has(d, i, q) || q != Room.FIGHT && q != Room.ELITE && q == room);
            d[i] = q;
        }
        return d;
    }

    private static boolean has(Room[] d, int n, Room q) { for (int i = 0; i < n; i++) if (d[i] == q) return true; return false; }

    /** Restless gods send something after you. Returns true if you simply got away. */
    public boolean leave() {
        if (phase != Phase.LOOT) return false;
        ground.clear();
        if (wake >= 60 && !chasing) {
            chasing = true;
            room = Room.ELITE;
            phase = Phase.FIGHT;
            foes.clear();
            foes.add(foe(r.nextInt(4), true));
            attack = .6;
            ev(Ev.SPAWN, 1, 0);
            ev(Ev.SAY, 0, 0, "Something follows you up.");
            return false;
        }
        phase = Phase.OUT;
        return true;
    }
}
