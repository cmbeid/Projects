package com.godcarcass;

import java.util.ArrayList;

/** Everything that survives closing the app. */
public class Save {
    public int version = 1;
    public double gold, marrow, ichor;
    public int level = 1, talentPoints;
    public double xp;
    public int[] up = new int[Defs.UPGRADES.length];
    public int[] talent = new int[Defs.TALENTS.length];
    public int[] stigma = new int[Defs.STIGMATA.length];
    public Item[] worn = new Item[6];
    public ArrayList<Item> stash = new ArrayList<>();
    public int[] skills = {1, 2, 3};
    public boolean auto;
    // progress
    public int beat;                              // how many times the heart has beaten
    public int unlocked = 1;                      // zones open this life
    public int[] best = new int[6];               // deepest chamber cleared, this life
    public int[] bossKills = new int[6];          // ever
    public boolean[] bossThisLife = new boolean[6];
    public double lifeDepth;                      // deepest level this life; sets the ichor payout
    public int runs, deaths, parries;
    public double goldEver, bestHaul;
    public int[] found = new int[Defs.TREASURES.length];
    public int[] foundBest = new int[Defs.TREASURES.length];
    public int[] kills = new int[30];             // zone * 5 + index, bosses last
    public int[] powers = new int[Defs.Power.values().length];
    public int goal;                              // next milestone
    // crew
    public boolean[] hired = new boolean[6];
    public int[] crewLevel = new int[6];
    public int[] crewZone = {-1, -1, -1, -1, -1, -1};
    public double[] crewHaul = new double[6];     // 0..1 toward the next find
    public ArrayList<Item> crewFinds = new ArrayList<>();
    public double crewGold;
    public long lastSeen;
    // settings
    public float music = .7f, sfx = .8f;
    public boolean shake = true, buzz = true, autoHeal = true;
    public int speed = 1, autoSalvage = -1;
    public int zone;
    public boolean[] hints = new boolean[16];
    public Run.Snapshot run;                      // a descent in progress, saved between chambers
}
