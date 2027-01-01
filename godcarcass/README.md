# Godcarcass

An incremental dungeon looter for Android, portrait only and fully offline. A god died. You go
in through the ribs with a lantern and a bag, and carry out whatever fits.

The hero fights by itself. You decide when to raise a guard, which skills to spend, what earns a
place in the bag, which door to take next, and when to climb out.

## How it plays

- **The descent.** Six places inside the body, each with four creatures, a boss at chamber 10, and
  its own music. After each chamber you choose between two or three doors: a fight, an elite, a
  cache, a healing pool, a shrine, a fence who buys treasure and gear on the spot, or the boss.
- **The bag.** Loot has a shape and has to be packed. Matching materials that touch are worth 10%
  more each. **Pack for me** does a decent job if you'd rather not.
- **The Wake.** Every chamber stirs the body. More Wake means better loot and worse company. Past
  60 something chases you on the way out; at 100 everything is elite.
- **Moving loot.** Drag it, or double tap to send it between the bag and the ground.
- **Auto.** Bought at camp. It uses skills when ready and drinks a poultice in a fight below 35% life.
- **Comparing gear.** Tap a piece of gear between fights, or in the stash at camp, to see it side by side
  with what you are wearing.
- **Death.** You lose part of the bag, never your gear. Whatever lies wholly on gold cells is safe.
  The summary then suggests what would have helped.
- **Parrying.** A closing ring marks a heavy blow. Press Brace once it turns gold.
- **Between descents.** Six gear slots, six rarities, random properties and ten powers for
  Divine gear; forging and rerolling; three talent branches; six skills; camp upgrades; a crew of
  six that keeps looting while the app is closed (for a few hours); a codex of 36 treasures.
- **The Heartbeat.** After the third boss you can let the heart beat: the body grows back stronger
  and you start again with permanent stigmata.

By simulation the first boss falls after 10 to 30 minutes of play, the first Heartbeat comes at
around an hour, and the last boss after six to ten hours.

## Install

Copy the APK to a phone with Android 7.0 or newer, open it, and allow installs from that source.
CI also attaches an APK to every run of the **Godcarcass** workflow.

The app asks for no permission except vibration. It has no network access, ads or purchases.

### The signing key

`android/sideload.keystore` is committed on purpose, password `android`, so that any build
installs over the last one and keeps the save. That means **anyone can sign an update with it**: only
install builds you made or trust, and never use this key for a store. Set `GODCARCASS_KEYSTORE`,
`GODCARCASS_KEYSTORE_PASSWORD`, `GODCARCASS_KEY_ALIAS` and `GODCARCASS_KEY_PASSWORD` to sign with a private one.

## Build

Needs JDK 17 or newer, and for the APK an Android SDK with platform 36 (`ANDROID_HOME`, or `local.properties`).

```bash
./gradlew :android:assembleRelease   # android/build/outputs/apk/release/android-release.apk
./gradlew :desktop:run               # the same game in a window; R turns a held item
./gradlew :core:test                 # rules, saves, and bots that play 30 hours to check the pacing
```

Two more desktop modes help when changing things:

```bash
./gradlew :desktop:run --args="--tour 1080x2400"         # photographs every screen into shots/
./gradlew :desktop:run --args="--monkey 320x640 1 20"   # random taps: seed, minutes of game time
```

## Where things are

| Path | What |
| --- | --- |
| `core/.../Defs.java` | Every table and curve: items, creatures, talents, upgrades, costs |
| `core/.../Run.java`, `Meta.java`, `Bag.java`, `Stats.java` | The rules, with no drawing in them |
| `core/.../RunView.java`, `CampView.java` | The two big screens |
| `tools/build_art.py` | Sculpts every sprite and backdrop as a small 3D model and renders it to pixel art |
| `tools/build_audio.py` | Synthesizes the music and sound effects |

The generated art and audio are committed, so building the game doesn't need Python. To remake them:
`pip install numpy pillow` and have `ffmpeg` on the path, then run the two scripts from `tools/`.

The lettering is Jersey 10, Jersey 15 and Jacquard 24, under the SIL Open Font License
(`assets/FONT-LICENSES.txt`).
