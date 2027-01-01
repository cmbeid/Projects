package com.godcarcass;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.audio.Music;
import com.badlogic.gdx.audio.Sound;
import java.util.HashMap;

/** Effects by name, and a score in two layers that follows the Wake. */
public class Audio {
    private final HashMap<String, Sound> fx = new HashMap<>();
    private final HashMap<String, Float> last = new HashMap<>();
    private final Save s;
    private Music base, danger, old, oldDanger;
    private String track = "";
    private float fade = 1, tension, want, clock, duck;
    private float oldVol, oldTension;

    Audio(Save s) { this.s = s; }

    /** Loading is spread over the first frames; returns false when nothing is left to do. */
    private static final String[] ALL = {"tap", "back", "tab", "buy", "deny", "equip", "pickup", "drop", "rotate", "coin", "sell", "loot0", "loot1", "loot2", "loot3", "loot4", "loot5",
        "swing0", "swing1", "hit0", "hit1", "crit", "hurt", "warn", "brace", "parry", "die", "roar", "bossdie", "heal", "skill", "flare", "spike", "door", "step", "stir", "level", "chest", "shrine", "fall", "escape", "rebirth"};
    private int loaded;

    boolean load() {
        for (int i = 0; i < 4 && loaded < ALL.length; i++, loaded++) fx.put(ALL[loaded], Gdx.audio.newSound(Gdx.files.internal("sfx/" + ALL[loaded] + ".ogg")));
        return loaded < ALL.length;
    }

    public void play(String n) { play(n, 1, 1); }

    public void play(String n, float vol, float pitch) {
        if (s.sfx <= 0) return;
        Sound q = fx.get(n);
        if (q == null) return;
        Float t = last.get(n);
        if (t != null && clock - t < .035f) return;       // the same sound twice in a frame is just louder and uglier
        last.put(n, clock);
        q.play(vol * s.sfx, pitch, 0);
    }

    public void vary(String n, float vol) { play(n, vol, .92f + (float) Math.random() * .16f); }

    public void music(String n) {
        if (n.equals(track)) return;
        track = n;
        stop(old);
        stop(oldDanger);
        old = base;
        oldDanger = danger;
        oldVol = fade;
        oldTension = tension;
        base = open("music/" + n + ".ogg");
        danger = Gdx.files.internal("music/" + n + "_danger.ogg").exists() ? open("music/" + n + "_danger.ogg") : null;
        fade = 0;
        tension = 0;
        if (base != null) base.play();
        if (danger != null) danger.play();
    }

    private Music open(String f) {
        try {
            Music m = Gdx.audio.newMusic(Gdx.files.internal(f));
            m.setLooping(true);
            m.setVolume(0);
            return m;
        } catch (RuntimeException e) {        // no audio device is not a reason to stop playing
            Gdx.app.error("audio", f, e);
            return null;
        }
    }

    private static void stop(Music m) { if (m != null) { m.stop(); m.dispose(); } }

    /** 0 is calm, 1 is everything at once. */
    public void tension(float t) { want = t; }
    public void duck(float sec) { duck = sec; }

    void update(float dt) {
        clock += dt;
        duck = Math.max(0, duck - dt);
        fade = Math.min(1, fade + dt / 1.2f);
        tension += Math.max(-dt * .5f, Math.min(dt * .7f, want - tension));
        float v = s.music * (duck > 0 ? .35f : 1);
        if (base != null) base.setVolume(v * fade * (1 - .15f * tension));
        if (danger != null) danger.setVolume(v * fade * tension * .9f);
        if (old != null) {
            float o = Math.max(0, oldVol - fade);
            old.setVolume(v * o);
            if (oldDanger != null) oldDanger.setVolume(v * o * oldTension);
            if (fade >= 1) { stop(old); stop(oldDanger); old = oldDanger = null; }
        }
    }

    void dispose() { stop(base); stop(danger); stop(old); stop(oldDanger); for (Sound q : fx.values()) q.dispose(); }
}
