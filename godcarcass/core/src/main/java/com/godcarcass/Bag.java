package com.godcarcass;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** The grid you pack. Matching materials that touch raise each other's value. */
public class Bag {
    public int cols, rows, safeW, safeH;
    public ArrayList<Item> items = new ArrayList<>();
    public static final double RESONANCE = .10;

    public Bag() {}

    public Bag(int c, int r, int sw, int sh) { cols = c; rows = r; safeW = Math.min(sw, c); safeH = Math.min(sh, r); }

    public Item at(int cx, int cy) {
        for (Item t : items) {
            int i = cx - t.x, j = cy - t.y;
            if (i >= 0 && j >= 0 && i < t.w() && j < t.h() && t.cell(i, j)) return t;
        }
        return null;
    }

    public boolean fits(Item t, int x, int y) {
        for (int j = 0; j < t.h(); j++)
            for (int i = 0; i < t.w(); i++) {
                if (!t.cell(i, j)) continue;
                int cx = x + i, cy = y + j;
                if (cx < 0 || cy < 0 || cx >= cols || cy >= rows) return false;
                Item o = at(cx, cy);
                if (o != null && o != t) return false;
            }
        return true;
    }

    public boolean place(Item t, int x, int y) {
        if (!fits(t, x, y)) return false;
        t.x = x;
        t.y = y;
        if (!items.contains(t)) items.add(t);
        return true;
    }

    public void remove(Item t) { items.remove(t); t.x = t.y = -1; }

    public boolean isSafe(Item t) {
        for (int j = 0; j < t.h(); j++)
            for (int i = 0; i < t.w(); i++)
                if (t.cell(i, j) && (t.x + i >= safeW || t.y + j >= safeH)) return false;
        return t.x >= 0;
    }

    static int mat(Item t) { return t.kind == Item.TREASURE ? Defs.TREASURES[t.id].mat() : -1; }

    /** How many different neighbours share this item's material. */
    public int links(Item t) {
        int m = mat(t);
        if (m < 0 || t.x < 0) return 0;
        ArrayList<Item> seen = new ArrayList<>();
        for (int j = 0; j < t.h(); j++)
            for (int i = 0; i < t.w(); i++) {
                if (!t.cell(i, j)) continue;
                for (int d = 0; d < 4; d++) {
                    Item o = at(t.x + i + (d == 0 ? 1 : d == 1 ? -1 : 0), t.y + j + (d == 2 ? 1 : d == 3 ? -1 : 0));
                    if (o != null && o != t && mat(o) == m && !seen.contains(o)) seen.add(o);
                }
            }
        return seen.size();
    }

    public double value(Item t) { return t.kind == Item.USE ? 0 : t.sale() * (1 + RESONANCE * links(t)); }

    public double total() {
        double v = 0;
        for (Item t : items) if (t.kind == Item.TREASURE) v += value(t);
        return v;
    }

    /** First spot that works, preferring one that touches its own material. Turns the item if it must. */
    public boolean autoPlace(Item t) {
        int rot0 = t.rot, bx = -1, by = -1, br = 0, best = -1;
        for (int k = 0; k < 4; k++) {
            t.rot = (rot0 + k) & 3;
            for (int y = 0; y < rows; y++)
                for (int x = 0; x < cols; x++) {
                    if (!fits(t, x, y)) continue;
                    t.x = x;
                    t.y = y;
                    int s = links(t) * 8 + edges(t) * 2 + (k == 0 ? 1 : 0) + 1;
                    if (s > best) { best = s; bx = x; by = y; br = t.rot; }
                }
        }
        t.x = t.y = -1;
        t.rot = rot0;
        if (best < 0) return false;
        t.rot = br;
        return place(t, bx, by);
    }

    private int edges(Item t) {     // snugness: filled neighbours and walls
        int n = 0;
        for (int j = 0; j < t.h(); j++)
            for (int i = 0; i < t.w(); i++) {
                if (!t.cell(i, j)) continue;
                for (int d = 0; d < 4; d++) {
                    int cx = t.x + i + (d == 0 ? 1 : d == 1 ? -1 : 0), cy = t.y + j + (d == 2 ? 1 : d == 3 ? -1 : 0);
                    if (cx < 0 || cy < 0 || cx >= cols || cy >= rows) n++;
                    else { Item o = at(cx, cy); if (o != null && o != t) n++; }
                }
            }
        return n;
    }

    /**
     * Repack everything, best value per cell first, along with whatever is on the ground.
     * Whatever doesn't fit is returned to the ground list. Never ends up worth less than it began.
     */
    public void repack(List<Item> ground) {
        ArrayList<Item> all = new ArrayList<>(items), g0 = new ArrayList<>(ground);
        int[][] old = new int[all.size()][];
        for (int i = 0; i < old.length; i++) old[i] = new int[]{all.get(i).x, all.get(i).y, all.get(i).rot};
        double before = worth(items);
        ArrayList<Item> pool = new ArrayList<>(all);
        pool.addAll(ground);
        pool.sort(Comparator.comparingDouble((Item t) -> -density(t)));
        items = new ArrayList<>();
        ground.clear();
        for (Item t : pool) { t.x = t.y = -1; if (!autoPlace(t)) ground.add(t); }
        if (worth(items) + 1e-6 < before) {     // the old arrangement was cleverer; restore it and top up
            items = new ArrayList<>(all);
            for (int i = 0; i < old.length; i++) { Item t = all.get(i); t.x = old[i][0]; t.y = old[i][1]; t.rot = old[i][2]; }
            ground.clear();
            g0.sort(Comparator.comparingDouble((Item t) -> -density(t)));
            for (Item t : g0) if (!autoPlace(t)) ground.add(t);
        }
    }

    static double density(Item t) {
        double v = t.kind == Item.USE ? 1e-3 : t.sale() / t.cells();
        if (t.kind == Item.GEAR && t.rarity >= 3) v *= 3;
        return v;
    }

    private double worth(List<Item> l) {
        double v = 0;
        for (Item t : l) v += t.kind == Item.USE ? 0 : t.kind == Item.GEAR && t.rarity >= 3 ? value(t) * 3 : value(t);
        return v;
    }
}
