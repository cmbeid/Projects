package com.godcarcass;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.graphics.OrthographicCamera;
import com.badlogic.gdx.graphics.Pixmap;
import com.badlogic.gdx.graphics.Texture;
import com.badlogic.gdx.graphics.g2d.BitmapFont;
import com.badlogic.gdx.graphics.g2d.GlyphLayout;
import com.badlogic.gdx.graphics.g2d.NinePatch;
import com.badlogic.gdx.graphics.g2d.SpriteBatch;
import com.badlogic.gdx.graphics.g2d.TextureAtlas;
import com.badlogic.gdx.graphics.g2d.TextureAtlas.AtlasRegion;
import com.badlogic.gdx.graphics.glutils.FrameBuffer;
import com.badlogic.gdx.math.Rectangle;
import com.badlogic.gdx.utils.Align;
import com.badlogic.gdx.utils.Array;
import java.util.HashMap;

/**
 * Drawing in art pixels, y down from the top. The scale is always a whole number, so one art pixel
 * is the same square of screen pixels everywhere.
 */
public class Gfx {
    public final SpriteBatch b = new SpriteBatch(4000);
    final TextureAtlas atlas = new TextureAtlas(Gdx.files.internal("sprites.atlas"));
    private final HashMap<String, Array<AtlasRegion>> regs = new HashMap<>();
    private final HashMap<String, NinePatch> patches = new HashMap<>();
    private final HashMap<String, Texture> bgs = new HashMap<>();
    public final BitmapFont small, mid, title;
    public final OrthographicCamera cam = new OrthographicCamera();
    public int scale = 1, W, H, top, bottom;      // top and bottom: room taken by notches
    private FrameBuffer lights;
    private final GlyphLayout gl = new GlyphLayout();
    private final Color tmp = new Color();
    public float alpha = 1;

    public static final int INK = 0x0b0610, BONE = 0xecdcb4, DIM = 0xa08c86, GOLD = 0xf6c041, RED = 0xe85a4a, GREEN = 0x97d86a, TEAL = 0x79ebc0, WHITE = 0xffffff, MUTE = 0x6e5b60;

    public Gfx() {
        small = font("small");
        mid = font("mid");
        title = font("title");
    }

    private BitmapFont font(String n) {
        BitmapFont f = new BitmapFont(Gdx.files.internal(n + ".fnt"), atlas.findRegion("font_" + n), false);
        f.setUseIntegerPositions(true);
        return f;
    }

    public void resize(int sw, int sh) {
        scale = Math.max(1, Math.min(sw / 320, sh / 600));
        W = (sw + scale - 1) / scale;
        H = (sh + scale - 1) / scale;
        top = (Gdx.graphics.getSafeInsetTop() + scale - 1) / scale;
        bottom = (Gdx.graphics.getSafeInsetBottom() + scale - 1) / scale;
        cam.setToOrtho(false, W, H);
        cam.update();
        if (lights != null) lights.dispose();
        lights = new FrameBuffer(Pixmap.Format.RGBA8888, W, H, false);
        lights.getColorBufferTexture().setFilter(Texture.TextureFilter.Nearest, Texture.TextureFilter.Nearest);
    }

    public void begin() {
        // the last partial art pixel hangs off the right and top edges rather than being squeezed
        Gdx.gl.glViewport(0, Gdx.graphics.getBackBufferHeight() - H * scale, W * scale, H * scale);
        b.setProjectionMatrix(cam.combined);
        b.begin();
    }

    public void end() { b.end(); }

    public void shift(float dx, float dy) {
        b.flush();
        cam.position.set(W / 2f - Math.round(dx), H / 2f + Math.round(dy), 0);
        cam.update();
        b.setProjectionMatrix(cam.combined);
    }

    // ---- colour
    public void color(int rgb, float a) {
        tmp.set((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, a * alpha);
        b.setColor(tmp);
    }

    public static int mix(int a, int c, float t) {
        int r = 0;
        for (int s = 16; s >= 0; s -= 8) r |= Math.round((a >> s & 255) * (1 - t) + (c >> s & 255) * t) << s;
        return r;
    }

    // ---- sprites
    public Array<AtlasRegion> frames(String n) {
        Array<AtlasRegion> r = regs.get(n);
        if (r == null) {
            r = atlas.findRegions(n);
            if (r.size == 0) Gdx.app.error("gfx", "missing sprite " + n);
            regs.put(n, r);
        }
        return r;
    }

    public AtlasRegion reg(String n) { Array<AtlasRegion> a = frames(n); return a.size == 0 ? frames("ui_white").first() : a.first(); }

    public AtlasRegion frame(String n, int i) { Array<AtlasRegion> a = frames(n); return a.size == 0 ? reg(n) : a.get(Math.min(Math.max(i, 0), a.size - 1)); }

    /** Top left corner of the untrimmed frame at x, y. */
    public void sprite(AtlasRegion r, float x, float y, int rgb, float a) {
        color(rgb, a);
        b.draw(r, Math.round(x) + r.offsetX, H - Math.round(y) - r.originalHeight + r.offsetY);
    }

    public void sprite(String n, float x, float y) { sprite(reg(n), x, y, WHITE, 1); }
    public void centered(AtlasRegion r, float cx, float cy, int rgb, float a) { sprite(r, cx - r.originalWidth / 2f, cy - r.originalHeight / 2f, rgb, a); }

    public void scaled(AtlasRegion r, float cx, float cy, float s, float rot, int rgb, float a) {
        color(rgb, a);
        float ox = r.originalWidth / 2f - r.offsetX, oy = r.originalHeight / 2f - r.offsetY;
        b.draw(r, cx - ox, H - cy - oy, ox, oy, r.packedWidth, r.packedHeight, s, s, rot);
    }

    /** An item, turned. x, y is the top left of its rotated bounding box. */
    public void item(Item t, float x, float y, float a) {
        AtlasRegion r = reg(t.key());
        float cx = Math.round(x) + t.w() * 18, cy = Math.round(y) + t.h() * 18;
        scaled(r, cx, cy, 1, -90 * t.rot, WHITE, a);
    }

    public void rect(float x, float y, float w, float h, int rgb, float a) {
        color(rgb, a);
        AtlasRegion r = reg("ui_white");
        b.draw(r.getTexture(), Math.round(x), H - Math.round(y) - Math.round(h), Math.round(w), Math.round(h), r.getRegionX() + 1, r.getRegionY() + 1, 1, 1, false, false);
    }

    public void patch(String n, float x, float y, float w, float h, int rgb, float a) {
        NinePatch p = patches.computeIfAbsent(n, k -> atlas.createPatch("ui_" + k));
        color(rgb, a);
        p.draw(b, Math.round(x), H - Math.round(y) - Math.round(h), Math.round(w), Math.round(h));
    }

    public void patch(String n, float x, float y, float w, float h) { patch(n, x, y, w, h, WHITE, 1); }

    public void bar(float x, float y, float w, float h, double f, int rgb) {
        patch("bar", x, y, w, h);
        float q = Math.round((w - 4) * Math.max(0, Math.min(1, f)));
        color(rgb, 1);
        if (q > 0) b.draw(reg("ui_fill"), Math.round(x) + 2, H - Math.round(y) - Math.round(h) + 2, q, Math.round(h) - 4);
    }

    /** An icon, 32 pixels square, centred. */
    public void icon(String n, float cx, float cy) { centered(reg("icon_" + n), cx, cy, WHITE, 1); }

    // ---- text
    public int text(BitmapFont f, String s, float x, float y, int rgb, int align) { return text(f, s, x, y, rgb, align, 1); }

    public int text(BitmapFont f, String s, float x, float y, int rgb, int align, float a) {
        gl.setText(f, s);
        float px = align == Align.center ? Math.round(x - gl.width / 2) : align == Align.right ? Math.round(x - gl.width) : Math.round(x);
        float py = H - Math.round(y);
        f.setColor(.04f, .02f, .06f, a * alpha);
        f.draw(b, s, px + 1, py - 1);
        tmp.set((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, a * alpha);
        f.setColor(tmp);
        f.draw(b, s, px, py);
        return (int) gl.width;
    }

    /** Text with a full outline, for numbers that fly over anything. */
    public void outlined(BitmapFont f, String s, float x, float y, int rgb, float a) {
        gl.setText(f, s);
        float px = Math.round(x - gl.width / 2), py = H - Math.round(y);
        f.setColor(.04f, .02f, .06f, a);
        for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) if (i != 0 || j != 0) f.draw(b, s, px + i, py + j);
        tmp.set((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, a);
        f.setColor(tmp);
        f.draw(b, s, px, py);
    }

    public int width(BitmapFont f, String s) { gl.setText(f, s); return (int) gl.width; }

    /** Wrapped text; returns its height. */
    public int para(BitmapFont f, String s, float x, float y, float w, int rgb, int align) {
        float py = H - Math.round(y);
        f.setColor(.04f, .02f, .06f, alpha);
        gl.setText(f, s, f.getColor(), w, align, true);
        f.draw(b, gl, Math.round(x) + 1, py - 1);
        tmp.set((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, alpha);
        gl.setText(f, s, tmp, w, align, true);
        f.draw(b, gl, Math.round(x), py);
        return (int) gl.height + 5;
    }

    public int paraHeight(BitmapFont f, String s, float w) { gl.setText(f, s, Color.WHITE, w, Align.left, true); return (int) gl.height + 5; }

    // ---- scenery
    public Texture bg(String n) {
        Texture t = bgs.get(n);
        if (t == null) bgs.put(n, t = new Texture(Gdx.files.internal("bg_" + n + ".png")));
        return t;
    }

    /** Keep only one zone's art in memory. */
    public void keepBg(String... zones) {
        bgs.entrySet().removeIf(e -> {
            for (String z : zones) if (e.getKey().startsWith(z + "_")) return false;
            e.getValue().dispose();
            return true;
        });
    }

    public void layer(String n, float scroll, float bottomY, float a) {
        Texture t = bg(n);
        color(WHITE, a);
        int o = Math.floorMod(Math.round(scroll), t.getWidth());
        for (int x = -o; x < W; x += t.getWidth()) b.draw(t, x, H - Math.round(bottomY));
    }

    private final java.util.ArrayDeque<int[]> clips = new java.util.ArrayDeque<>();

    /** Draw only inside this box (and inside any box already set) until unclip(). */
    public void clip(float x, float y, float w, float h) {
        int[] r = {Math.round(x), Math.round(y), Math.round(x + w), Math.round(y + h)}, o = clips.peek();
        if (o != null) r = new int[]{Math.max(r[0], o[0]), Math.max(r[1], o[1]), Math.min(r[2], o[2]), Math.min(r[3], o[3])};
        clips.push(r);
        scissor();
    }

    public void unclip() { clips.pop(); scissor(); }

    private void scissor() {
        b.flush();
        int[] r = clips.peek();
        if (r == null) { Gdx.gl.glDisable(GL20.GL_SCISSOR_TEST); return; }
        Gdx.gl.glEnable(GL20.GL_SCISSOR_TEST);
        // scissors are in screen pixels, measured from the bottom of the window
        Gdx.gl.glScissor(r[0] * scale, Gdx.graphics.getBackBufferHeight() - r[3] * scale, Math.max(0, r[2] - r[0]) * scale, Math.max(0, r[3] - r[1]) * scale);
    }

    // ---- light: darken the scene to an ambient colour, except where something glows
    public void lightsBegin(int ambient) {
        b.end();
        lights.begin();
        Gdx.gl.glClearColor((ambient >> 16 & 255) / 255f, (ambient >> 8 & 255) / 255f, (ambient & 255) / 255f, 1);
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT);
        b.begin();
        b.setBlendFunction(GL20.GL_SRC_ALPHA, GL20.GL_ONE);
    }

    public void light(float cx, float cy, float radius, int rgb, float a) { scaled(reg("fx_light"), cx, cy, radius / 80f, 0, rgb, a); }

    public void lightsEnd(float sceneBottom) {
        b.end();
        lights.end();
        begin();
        b.setBlendFunction(GL20.GL_DST_COLOR, GL20.GL_ZERO);
        b.setColor(Color.WHITE);
        int h = Math.round(sceneBottom);
        b.draw(lights.getColorBufferTexture(), 0, H - h, W, h, 0, H - h, W, h, false, true);
        b.setBlendFunction(GL20.GL_SRC_ALPHA, GL20.GL_ONE_MINUS_SRC_ALPHA);
    }

    public void additive(boolean on) { b.setBlendFunction(GL20.GL_SRC_ALPHA, on ? GL20.GL_ONE : GL20.GL_ONE_MINUS_SRC_ALPHA); }

    public void dispose() {
        b.dispose();
        atlas.dispose();
        small.dispose(); mid.dispose(); title.dispose();
        for (Texture t : bgs.values()) t.dispose();
        if (lights != null) lights.dispose();
    }
}
