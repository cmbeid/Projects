package com.godcarcass;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.InputAdapter;
import com.badlogic.gdx.utils.Align;
import java.util.ArrayDeque;
import java.util.HashMap;

/** Immediate-mode widgets: draw it and ask whether it was pressed, in one call. */
public class Ui extends InputAdapter {
    final Gfx g;
    final Audio au;
    private record Tap(int type, int x, int y) {}
    private final ArrayDeque<Tap> queue = new ArrayDeque<>();
    public float px, py, downX, downY;
    public boolean down, pressed, released, moved, secondTap, back;
    public boolean live = true;             // false while something is drawn on top
    private Object scrolling;
    private float scrollFrom, lastY, velocity;
    private final HashMap<Object, float[]> scroll = new HashMap<>();
    private float cx0 = -1e9f, cy0 = -1e9f, cx1 = 1e9f, cy1 = 1e9f;
    private float hold;
    private float repeat;

    Ui(Gfx g, Audio a) { this.g = g; au = a; }

    @Override public boolean touchDown(int x, int y, int p, int b) { if (p == 0) queue.add(new Tap(0, x, y)); else if (p == 1) queue.add(new Tap(3, x, y)); return true; }
    @Override public boolean touchDragged(int x, int y, int p) { if (p == 0) queue.add(new Tap(1, x, y)); return true; }
    @Override public boolean touchUp(int x, int y, int p, int b) { if (p == 0) queue.add(new Tap(2, x, y)); return true; }
    @Override public boolean touchCancelled(int x, int y, int p, int b) { return touchUp(x, y, p, b); }
    @Override public boolean keyDown(int k) {
        if (k == com.badlogic.gdx.Input.Keys.BACK || k == com.badlogic.gdx.Input.Keys.ESCAPE) { back = true; return true; }
        if (k == com.badlogic.gdx.Input.Keys.R) { queue.add(new Tap(3, 0, 0)); return true; }
        return false;
    }

    /** Take events up to and including one press or release, so a fast tap spans two frames. */
    void frame(float dt) {
        pressed = released = secondTap = false;
        if (down) hold += dt;
        while (!queue.isEmpty()) {
            Tap t = queue.poll();
            float x = t.x / (float) g.scale, y = t.y / (float) g.scale;
            if (t.type == 3) { secondTap = true; break; }
            px = x;
            py = y;
            if (t.type == 0) { down = pressed = true; moved = false; hold = repeat = 0; downX = x; downY = y; break; }
            if (Math.abs(x - downX) + Math.abs(y - downY) > 7) moved = true;
            if (t.type == 2) { down = false; released = true; break; }
        }
    }

    void endFrame() { back = false; if (!down) scrolling = null; }

    public boolean in(float x, float y, float w, float h) {
        return live && px >= x && px < x + w && py >= y && py < y + h && px >= cx0 && px < cx1 && py >= cy0 && py < cy1;
    }

    private boolean startedIn(float x, float y, float w, float h) { return downX >= x && downX < x + w && downY >= y && downY < y + h; }

    /** A bare touch area. */
    public boolean hit(float x, float y, float w, float h) { return released && !moved && in(x, y, w, h) && startedIn(x, y, w, h); }
    public boolean held(float x, float y, float w, float h) { return down && !(moved && scrolling != null) && in(x, y, w, h) && startedIn(x, y, w, h); }

    public boolean button(String style, String label, float x, float y, float w, float h, boolean on) {
        boolean pr = on && held(x, y, w, h);
        g.patch(on ? pr ? "btn_down" : style : "btn_off", x, y, w, h);
        g.text(g.small, label, x + w / 2, y + (h - 10) / 2 + (pr ? 1 : 0), on ? style.equals("btn_gold") ? 0xfff0c0 : Gfx.BONE : Gfx.MUTE, Align.center);
        if (hit(x, y, w, h)) { au.play(on ? "tap" : "deny"); return on; }
        return false;
    }

    public boolean button(String label, float x, float y, float w, float h) { return button("btn", label, x, y, w, h, true); }

    /** Fires on tap, and keeps firing faster and faster while held. */
    public boolean repeater(String style, String label, float x, float y, float w, float h, boolean on) {
        boolean pr = on && held(x, y, w, h);
        g.patch(on ? pr ? "btn_down" : style : "btn_off", x, y, w, h);
        g.text(g.small, label, x + w / 2, y + (h - 10) / 2 + (pr ? 1 : 0), on ? 0xfff0c0 : Gfx.MUTE, Align.center);
        if (pr && !moved && hold > .4f && hold > repeat) { repeat = Math.max(hold, .4f) + Math.max(.035f, .16f - hold * .03f); return true; }
        if (hit(x, y, w, h) && hold < .4f) { if (!on) au.play("deny"); return on; }
        return false;
    }

    /** Begin a vertical scroll area; returns the offset to subtract from content y. */
    public float scrollBegin(Object id, float x, float y, float w, float h, float content) {
        float[] s = scroll.computeIfAbsent(id, k -> new float[2]);
        float max = Math.max(0, content - h);
        if (live && pressed && in(x, y, w, h)) { s[1] = 0; scrollFrom = s[0]; lastY = py; velocity = 0; }
        if (live && down && moved && scrolling == null && startedIn(x, y, w, h) && max > 0) scrolling = id;
        float dt = Math.min(.05f, Gdx.graphics.getDeltaTime());
        if (scrolling == id && down) {
            s[0] = scrollFrom + downY - py;
            if (dt > 0) velocity = velocity * .6f + (lastY - py) / dt * .4f;
            lastY = py;
            s[1] = velocity;
        } else if (Math.abs(s[1]) > 4) { s[0] += s[1] * dt; s[1] *= Math.pow(.04, dt); }
        if (s[0] < 0) { s[0] = scrolling == id ? s[0] * .5f : 0; s[1] = 0; }
        if (s[0] > max) { s[0] = scrolling == id ? max + (s[0] - max) * .5f : max; s[1] = 0; }
        g.clip(x, y, w, h);
        cx0 = x; cy0 = y; cx1 = x + w; cy1 = y + h;
        if (max > 0) {
            float k = Math.max(16, h * h / content);
            g.rect(x + w - 2, y + (h - k) * Math.min(1, Math.max(0, s[0] / max)), 2, k, 0x7a5449, .8f);
        }
        return Math.round(s[0]);
    }

    public void scrollEnd() { g.unclip(); cx0 = cy0 = -1e9f; cx1 = cy1 = 1e9f; }
    public void scrollTo(Object id, float v) { scroll.computeIfAbsent(id, k -> new float[2])[0] = v; }

    public boolean slider(float x, float y, float w, float v, float[] out) {
        g.bar(x, y + 4, w, 10, v, Gfx.GOLD);
        g.patch("btn", x + v * (w - 14), y, 14, 18);
        if (live && down && startedIn(x - 6, y - 6, w + 12, 30)) { out[0] = Math.max(0, Math.min(1, (px - x - 7) / (w - 14))); return true; }
        return false;
    }
}
