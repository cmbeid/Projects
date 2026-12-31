package com.godcarcass;

import static com.godcarcass.Defs.*;

import java.util.ArrayList;
import java.util.Random;

/** Plays the way a decent, slightly distracted person would, to see how long things take. */
public class BalanceBot {
    final Save s = new Save();
    final Random r;
    double clock;                  // seconds of play, camp time included
    final double parrySkill;
    final StringBuilder log = new StringBuilder();
    int deathsHere;
    double[] bossAt = new double[6];

    BalanceBot(long seed, double parry) { r = new Random(seed); parrySkill = parry; }

    Run descend(int zone, double nerve) {
        Run run = new Run(s, zone, r.nextLong());
        double dt = .05, fightT = 0;
        boolean plan = false;
        while (run.phase != Run.Phase.DEAD && run.phase != Run.Phase.OUT) {
            switch (run.phase) {
                case FIGHT -> {
                    run.update(dt);
                    clock += dt / 1.35;          // some of it at double speed
                    fightT += dt;
                    if (fightT > 300) { run.hp = 0; run.phase = Run.Phase.DEAD; break; }
                    for (Run.Event e : run.events) if (e.type() == Run.Ev.WARN) plan = r.nextDouble() < parrySkill;
                    run.events.clear();
                    for (Run.Foe f : run.foes) if (f.wind > 0 && f.wind < .3 && plan) run.use(0);
                    for (int k : s.skills) if (run.canUse(k) && (k != 2 || run.hp < run.st.life * .6) && r.nextDouble() < .2) run.use(k);
                    if (run.hp < run.st.life * .35) for (Item t : new ArrayList<>(run.bag.items)) if (t.kind == Item.USE && t.id == 0) { run.useItem(t); break; }
                }
                case BOON -> { run.takeBoon(0); clock += 3; }
                default -> {
                    fightT = 0;
                    clock += 9;
                    run.events.clear();
                    run.bag.repack(run.ground);
                    if (run.room == Room.MERCHANT) run.sellHere();
                    double f = run.hp / run.st.life;
                    boolean bossNext = run.doors[0] == Room.BOSS;
                    if (f < nerve || bossNext && (f < .7 || run.zone * Run.ZONE_STEP + 10 > power()) || run.chamber >= 10 && f < .75) { run.leave(); break; }
                    Room pick = run.doors[0];
                    for (Room q : run.doors) if (f < .65 && q == Room.REST || q == Room.SHRINE || q == Room.CACHE && run.wake < 50) pick = q;
                    if (pick == Room.ELITE && f < .7) for (Room q : run.doors) if (q != Room.ELITE) pick = q;
                    run.enter(pick);
                }
            }
        }
        return run;
    }

    /** Rough guess at the level this character can handle. */
    double power() {
        Stats t = Stats.of(s, null);
        double L = 0;
        while (L < 200) {
            double kill = monsterHp(L + 1) * 6.5 / (t.dps() * 1.5), live = t.life / (monsterDmg(L + 1) * 1.3 * (1 - t.block(monsterDmg(L + 1))) / 2.0 * 1.0);
            if (kill > live * 1.5) break;
            L++;
        }
        return L - s.beat * Run.BEAT_STEP;
    }

    void camp() {
        clock += 35;
        Meta.crewWork(s, clock - lastCrew, r);
        lastCrew = clock;
        Meta.collect(s);
        while (Meta.claimGoal(s) != null) { }
        for (Item t : new ArrayList<>(s.stash)) if (t.score() > Meta.wornScore(s, t.gear().slot())) Meta.equip(s, t);
        Meta.salvageAll(s, 5);
        for (int k = 0; k < 40; k++) {
            Item low = null;
            for (Item w : s.worn) if (w != null && w.plus < 10 && (low == null || w.upgradeCost() < low.upgradeCost())) low = w;
            if (low == null || !Meta.forge(s, low)) break;
        }
        int[] order = {T_EDGE, T_SCAR, T_ANAT, T_PLATE, T_EXSAN, T_INST, T_MOMENT, T_WIND, T_DISSECT, T_REFUSE, T_EYE, T_STICKY, T_HUSH, T_SCAV, T_KEY};
        for (int i : order) while (Meta.learn(s, i)) { }
        for (int i = 0; i < 6; i++) Meta.hire(s, i);
        for (int i = 0; i < 6; i++) if (s.hired[i]) { for (int z = 5; z >= 0; z--) if (Meta.crewCanWork(s, z)) { s.crewZone[i] = z; break; } }
        for (int n = 0; n < 400; n++) {
            int best = -1;
            double bc = 1e300;
            for (int i = 0; i < UPGRADES.length; i++) {
                if (s.up[i] >= UPGRADES[i].max()) continue;
                double w = i == U_DMG || i == U_HP ? 1 : i == U_WORTH ? 1.2 : i == U_COLS || i == U_ROWS || i == U_AUTO ? .8 : i == U_CREW && s.bossKills[0] == 0 ? 99 : 2;
                double c = Meta.upCost(s, i) * w;
                if (c < bc) { bc = c; best = i; }
            }
            if (best < 0 || !Meta.buyUp(s, best)) break;
        }
        for (int i = 0; i < 6; i++) while (s.hired[i] && Meta.trainCost(s, i) < s.gold * .2) Meta.train(s, i);
        int[] so = {S_DMG, S_HP, S_WORTH, S_LUCK, S_XP, S_HEIR, S_PURSE, S_HUSH, S_CREW, S_HASTE, S_TALENT, S_DIVINE};
        for (int n = 0; n < 200; n++) {
            int best = -1;
            for (int i : so) if (s.stigma[i] < STIGMATA[i].max() && (best < 0 || Meta.stigmaCost(s, i) < Meta.stigmaCost(s, best))) best = i;
            if (best < 0 || !Meta.buyStigma(s, best)) break;
        }
        for (int i = 0; i < 3; i++) s.skills[i] = new int[][]{{1, 2, 3}, {1, 2, 4}, {5, 2, 4}}[s.level >= 15 ? 2 : s.level >= 10 ? 1 : 0][i];
    }

    double lastCrew;

    static String hm(double t) { return (int) (t / 3600) + "h" + String.format("%02d", (int) (t / 60) % 60); }

    void play(double hours, boolean verbose) {
        int[] wins = new int[6];
        double lifeStart = 0;
        while (clock < hours * 3600) {
            camp();
            int z = s.unlocked - 1;
            double p = power();
            while (z > 0 && z * Run.ZONE_STEP + 3 > p) z--;
            int before = s.bossKills[z];
            Run run = descend(z, .45);
            Meta.Haul h = Meta.bank(s, run);
            if (verbose && s.runs <= 14) log.append(String.format("  run %d z%d ch%d %s gold %s lvl %d wake %.0f t=%s%n", s.runs, z, h.chamber, h.died ? "DIED" : "out", num(h.gold), s.level, run.wake, hm(clock)));
            if (s.bossKills[z] > before && bossAt[z] == 0) { bossAt[z] = clock; log.append(String.format("  %s beaten at %s  run %d  lvl %d  beat %d  deaths %d%n", BOSSES[z].name(), hm(clock), s.runs, s.level, s.beat, s.deaths)); }
            // reset when this life has gone on a while and the payout is decent
            if (Meta.canBeat(s) && clock - lifeStart > (s.beat == 0 ? 60 : 2400) && (s.unlocked < 6 || s.bossThisLife[5] || clock - lifeStart > 7200)) {
                double ich = Meta.ichorFor(s);
                Meta.beat(s, new int[]{0, 3, 2, 5, 1, 4});
                log.append(String.format("  beat %d at %s for %s ichor (life %s)%n", s.beat, hm(clock), num(ich), hm(clock - lifeStart)));
                lifeStart = clock;
            }
        }
    }
}
