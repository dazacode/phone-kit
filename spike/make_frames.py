# Makes 60 test frames (512 x 1024 JPEG): a frame number, a bar that moves one step a frame
# and a colour that turns, so a stuck or skipped frame is easy to see on screen.
import sys, colorsys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
W, H, N = 512, 1024, 60
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 220)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 34)
except OSError:
    font = small = ImageFont.load_default()
for i in range(N):
    r, g, b = (int(c * 255) for c in colorsys.hsv_to_rgb(i / N, 0.55, 0.35))
    im = Image.new("RGB", (W, H), (r, g, b))
    d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 - 60), f"{i:02d}", font=font, fill="white", anchor="mm")
    d.text((W / 2, H / 2 + 110), "phone-kit frame test", font=small, fill=(220, 220, 220), anchor="mm")
    x = int(i / N * (W - 64))
    d.rectangle([x, H - 140, x + 64, H - 100], fill="white")
    for k in range(0, W, 32):  # fine detail so JPEG size is realistic
        d.line([(k, 40), (k + 16, 120)], fill=(255, 255, 255), width=2)
    im.save(out / f"f{i:02d}.jpg", quality=85)
print(N, "frames,", sum(p.stat().st_size for p in out.glob("*.jpg")) // N, "bytes each")
