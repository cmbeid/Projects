# Spell Studies

A finite, story-led incremental game for Android phones, held in portrait. You
are the new headmaster of an academy of magic that shut one night and will not
say why. Study its eight schools, cast, craft, explore, retire, and give sixty
struck-out students their names back.

An unofficial tribute to the study/cast/explore/retire style of *Magic Research*.
It is not connected with that game or its developer; the world, writing, art,
music and numbers here are original. See [DESIGN.md](DESIGN.md).

## Run it

```sh
npm install
npm run dev        # in a browser
npm test           # rules, saves, and every secret solved by playing
npm run sim        # a bot plays the whole game and prints its pace
npm run build && npm run verify   # plays the built game in a phone-sized browser
```

`verify` takes two optional folders: one for screenshots, and one of saves made by
`SAVES=folder npm run sim`, which let it check the later game too. Set `CHROMIUM`
to use a browser other than Playwright's own.

## Build the APK

Needs Node 24 or newer, Java 21, and the Android SDK (platform 37) with
`ANDROID_HOME` set.

```sh
npm run apk        # android/app/build/outputs/apk/debug/app-debug.apk
```

Debug builds are signed with the key of the machine that made them. Android will
not install one over a copy signed with a different key: copy your save from
Settings, uninstall, install, and paste it back. For builds that update in place,
make a release key and **keep it out of this public repository**.

## Art and sound

Everything is made by scripts, with no outside files. They need Python with
numpy, scipy and Pillow, and `ffmpeg` for sound.

```sh
npm run art        # public/art, src/data/atlas.json
npm run audio      # public/audio
python3 scripts/android.py   # launcher icons and splash, after the art
```

## Where things are

| Folder | What it holds |
| --- | --- |
| `src/data/` | Spells, buildings, items, enemies, secrets, story |
| `src/game/` | The rules, with no screen code, and saving |
| `src/ui/`, `src/audio/` | Screens, the animated scene, sound |
| `scripts/` | Simulator, interface check, art and audio |
| `android/` | The Capacitor app |
