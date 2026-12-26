"""Recadre les rendus du Mac et fabrique la forme floue des vagues."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

src, out = Path(sys.argv[1]), Path(__file__).parent
K = 2904 / 1341.7
box = [round(v * K) for v in (20, 10, 1322, 1070)]
for name in ("macbook", "macbook-lit"):
    im = Image.open(src / f"{name}.webp").convert("RGBA").crop(box)
    if name == "macbook-lit":
        im = im.crop((0, round(690 * K), im.width, im.height))
    im.resize((round(im.width * 0.62), round(im.height * 0.62)), Image.LANCZOS).save(out / f"{name}.webp", quality=80)

m = Image.new("L", (400, 260))
d = ImageDraw.Draw(m)
d.polygon([(210, -20), (165, 60), (235, 120), (180, 190), (110, 280), (250, 280), (285, 190), (290, 120), (270, 60), (310, -20)], fill=255)
d.polygon([(110, -20), (90, 70), (125, 130), (70, 280), (100, 280), (155, 130), (125, 70), (140, -20)], fill=120)
m = m.filter(ImageFilter.GaussianBlur(22))
w = Image.new("RGBA", m.size, (255, 255, 255, 0))
w.putalpha(m)
w.save(out / "wave.webp", quality=70)
