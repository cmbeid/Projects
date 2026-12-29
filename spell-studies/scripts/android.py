"""Makes the launcher icons and the splash picture from public/art/icon.png. Run after `npm run art`."""
from pathlib import Path
from PIL import Image, ImageDraw
root = Path(__file__).resolve().parent.parent; res = root / 'android/app/src/main/res'
icon = Image.open(root / 'public/art/icon.png').convert('RGBA')
for name, k in (('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
    d = res / f'mipmap-{name}'; n = int(48 * k); big = int(108 * k)
    small = icon.resize((n, n), Image.BOX); small.save(d / 'ic_launcher.png')
    m = Image.new('L', (n * 4, n * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    r = small.copy(); r.putalpha(m.resize((n, n), Image.LANCZOS)); r.save(d / 'ic_launcher_round.png')
    # Launchers crop an adaptive icon to its middle two thirds, so the door is drawn at 72 of 108.
    fore = Image.new('RGBA', (big, big), (10, 13, 32, 255)); s = int(76 * k)
    fore.paste(icon.resize((s, s), Image.NEAREST), ((big - s) // 2, (big - s) // 2)); fore.save(d / 'ic_launcher_foreground.png')
(res / 'drawable-nodpi').mkdir(exist_ok=True)
s = Image.new('RGBA', (512, 512))
m = Image.new('L', (320, 320), 0); ImageDraw.Draw(m).ellipse((0, 0, 319, 319), fill=255)
door = icon.resize((320, 320), Image.LANCZOS); door.putalpha(m); s.paste(door, (96, 96), door); s.save(res / 'drawable-nodpi/splash_icon.png')
