"""Thumbnails 007: dunkel, dramatisch, EIN Motiv, 2 Zeilen weiß/gelb mit dicker Kontur"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
WK = "/home/claude/mw-work/007"; F = "/usr/share/fonts/opentype/inter/"
W, H = 1280, 720; Y = (255, 214, 0); WH = (255, 255, 255)
def sparks(im, xy, n=140, seed=3, spread=380):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); r = random.Random(seed)
    for i in range(n):
        a = r.uniform(-math.pi, 0); L = r.uniform(20, 200); x = xy[0] + math.cos(a) * r.uniform(20, spread); y = xy[1] + math.sin(a) * r.uniform(10, spread * .6)
        d.line((x, y, x + math.cos(a) * L * .25, y + math.sin(a) * L * .25 + L * .08), fill=(255, r.randint(150, 220), 60, r.randint(150, 255)), width=r.choice([2, 3, 4]))
    g = ov.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(g); im.alpha_composite(ov)
def text(im, lines, cols, x, y, size):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(F + "InterDisplay-Black.otf", size)
    for l, c in zip(lines, cols):
        d.text((x, y), l, font=f, fill=c, stroke_width=int(size * .09), stroke_fill=(0, 0, 0)); y += int(size * 1.02)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (0, 0), lay.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(sh, (8, 10)); im.alpha_composite(lay)
def base(p, bright=1.0, crop=None, warm=False):
    im = Image.open(p).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.35); im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Brightness(im).enhance(bright)
    v = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(v)
    for i in range(40): dv.ellipse((-W * .25 + i * 12, -H * .3 + i * 8, W * 1.25 - i * 12, H * 1.3 - i * 8), fill=int(255 * i / 40))
    v = v.filter(ImageFilter.GaussianBlur(60)); dark = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(im, dark, v)
    return im.convert("RGBA")
import glob
def frame(d, pos=0.5):
    fs = sorted(glob.glob(f"{WK}/r/{d}/f_*.png")); return fs[min(len(fs) - 1, int(len(fs) * pos))]
# 1: Element schwimmt in der Dämmerung, Ponton + Schlepper
im = base(frame("000_meer_hook", 0.95), 0.85, crop=(80, 60, 880, 510))
text(im, ["73.000 TONNEN"], [WH], 40, 30, 118); text(im, ["SCHWIMMEN?!"], [Y], 40, 560, 130)
im.convert("RGB").save(f"{WK}/Thumbnail_1.jpg", quality=92)
# 2: Unter Wasser: Laser zwischen den Elementen beim Andocken (Geld-Schockzahl + Frage, s. Video-Log 002)
im = base(frame("061_unter_laser", 0.6), 0.9, crop=(120, 60, 900, 500))
text(im, ["AUF 0,5 CM GENAU"], [WH], 40, 30, 112); text(im, ["VERSENKT?!"], [Y], 40, 560, 140)
im.convert("RGB").save(f"{WK}/Thumbnail_2.jpg", quality=92)
# 3: Offene Stirnseite, die Röhren leuchten
im = base(frame("031_fabrik_offen", 0.98), 0.9, crop=(0, 120, 760, 548))
text(im, ["18 KM TUNNEL"], [WH], 40, 30, 124); text(im, ["UNTER DER OSTSEE?!"], [Y], 40, 585, 100)
im.convert("RGB").save(f"{WK}/Thumbnail_3.jpg", quality=92)
o = Image.new("RGB", (1280 * 3 + 40, 720), "white")
for i in range(3): o.paste(Image.open(f"{WK}/Thumbnail_{i + 1}.jpg"), (i * 1300, 0))
o.resize((1980, 360)).save(f"{WK}/thumbs.jpg")
