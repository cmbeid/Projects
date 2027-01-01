package com.godcarcass;

import com.badlogic.gdx.graphics.g2d.BitmapFont;
import java.util.ArrayList;
import java.util.Random;

/** Sparks, numbers, coins and dust. Coordinates are screen art pixels, y down. */
public class Fx {
    static class P { float x, y, vx, vy, g, life, max, size; int rgb, floor = 9999; String sprite; int frames; boolean add; }
    static class T { float x, y, vy, life, max; String s; int rgb; boolean big; }
    private final ArrayList<P> ps = new ArrayList<>();
    private final ArrayList<T> ts = new ArrayList<>();
    final Random r = new Random();
    float shake, flash;
    int flashRgb;

    private P add(float x, float y, float life) {
        P p = new P();
        p.x = x; p.y = y; p.life = p.max = life;
        if (ps.size() < 600) ps.add(p);
        return p;
    }

    void burst(float x, float y, int n, int rgb, float speed) {
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * 6.283;
            float v = speed * (.3f + r.nextFloat());
            P p = add(x, y, .35f + r.nextFloat() * .5f);
            p.vx = (float) Math.cos(a) * v;
            p.vy = (float) Math.sin(a) * v - speed * .4f;
            p.g = 260;
            p.rgb = rgb;
            p.size = 1 + r.nextInt(3);
        }
    }

    void gore(float x, float y, int n, int rgb, int floor) {
        for (int i = 0; i < n; i++) {
            P p = add(x + r.nextInt(20) - 10, y + r.nextInt(24) - 12, .8f + r.nextFloat() * .9f);
            p.vx = r.nextInt(200) - 100;
            p.vy = -40 - r.nextInt(150);
            p.g = 420;
            p.rgb = i % 3 == 0 ? Gfx.mix(rgb, 0x1a0514, .5f) : rgb;
            p.size = 1 + r.nextInt(4);
            p.floor = floor + r.nextInt(14);
        }
    }

    void sprite(String n, int frames, float x, float y, float life, int rgb, boolean add) {
        P p = add(x, y, life);
        p.sprite = n;
        p.frames = frames;
        p.rgb = rgb;
        p.add = add;
    }

    void ember(float x, float y, int rgb) {
        P p = add(x, y, 1.6f + r.nextFloat() * 1.6f);
        p.vx = r.nextInt(16) - 8;
        p.vy = -10 - r.nextInt(22);
        p.rgb = rgb;
        p.size = 1 + r.nextInt(2);
        p.add = true;
    }

    void coins(float x, float y, int n) {
        for (int i = 0; i < n; i++) {
            P p = add(x, y, .7f + r.nextFloat() * .6f);
            p.vx = r.nextInt(180) - 90;
            p.vy = -90 - r.nextInt(150);
            p.g = 520;
            p.sprite = "fx_coin";
            p.frames = 6;
            p.rgb = Gfx.WHITE;
            p.size = -1;
        }
    }

    void text(String s, float x, float y, int rgb, boolean big) {
        for (T o : ts) if (Math.abs(o.x - x) < 26 && Math.abs(o.y - y) < 11 && o.life > o.max * .5f) y -= 11;    // stack rather than overlap
        T t = new T();
        t.s = s; t.x = x; t.y = y; t.rgb = rgb; t.big = big;
        t.vy = -34;
        t.life = t.max = big ? 1.2f : .8f;
        if (ts.size() < 60) ts.add(t);
    }

    void flash(int rgb, float a) { flashRgb = rgb; flash = a; }

    void update(float dt) {
        shake = Math.max(0, shake - dt * 18);
        flash = Math.max(0, flash - dt * 2.4f);
        for (P p : ps) {
            p.life -= dt;
            p.vy += p.g * dt;
            p.x += p.vx * dt;
            p.y += p.vy * dt;
            if (p.y > p.floor) { p.y = p.floor; p.vx = p.vy = p.g = 0; }
        }
        ps.removeIf(p -> p.life <= 0);
        for (T t : ts) { t.life -= dt; t.y += t.vy * dt; t.vy *= 1 - 2.2f * dt; }
        ts.removeIf(t -> t.life <= 0);
    }

    void draw(Gfx g) {
        for (int k = 0; k < 2; k++) {
            if (k == 1) g.additive(true);
            for (P p : ps) {
                if (p.add != (k == 1)) continue;
                float a = Math.min(1, p.life / p.max * 2.2f);
                if (p.sprite != null) {
                    float t = 1 - p.life / p.max;
                    int f = p.size < 0 ? (int) (t * 24) % p.frames : (int) (t * p.frames);
                    g.centered(g.frame(p.sprite, f), p.x, p.y, p.rgb, 1);
                } else g.rect(p.x, p.y, p.size, p.size, p.rgb, a);
            }
        }
        g.additive(false);
    }

    void drawText(Gfx g) {
        for (T t : ts) {
            BitmapFont f = t.big ? g.mid : g.small;
            g.outlined(f, t.s, t.x, t.y, t.rgb, Math.min(1, t.life / t.max * 2.5f));
        }
    }

    void clear() { ps.clear(); ts.clear(); shake = flash = 0; }
}
