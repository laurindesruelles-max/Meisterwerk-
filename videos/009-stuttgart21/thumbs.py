"""Thumbnails 009: KI-Bild (Higgsfield, erlaubt seit 09.12.2026) der Kelch-Halle, 2 Zeilen weiß/gelb mit dicker Kontur (thumb3-Stil)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F = "/usr/share/fonts/opentype/inter/"; W, H = 1280, 720; Y = (255, 214, 0); WH = (255, 255, 255)
# text() aus engine/thumb3.py (Meisterwerk-Thumbnail-Stil)
def text(im, lines, cols, x, y, size, rot=0):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for l,c in zip(lines,cols):
        f=ImageFont.truetype(F+"InterDisplay-Black.otf",size)
        d.text((x,y),l,font=f,fill=c,stroke_width=int(size*.09),stroke_fill=(0,0,0))
        y+=int(size*1.02)
    if rot: lay=lay.rotate(rot,resample=Image.BICUBIC,center=(x,y))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,170),(0,0),lay.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14))
    im.paste(sh,(8,10),sh); im.paste(lay,(0,0),lay)
class T: pass
T.W, T.H, T.WH, T.Y, T.text = W, H, WH, Y, text
WK = "/home/claude/mw-work/009/thumb"
V = [("ki_0", ["14,5 MRD. €", "NOCH KEIN ZUG"]), ("ki_1", ["DACH STEHT.", "ZUG ERST 2031?"]), ("ki_2", ["BAHNHOF", "UNTER DER STADT"])]
for i, (src, lines) in enumerate(V):
    im = Image.open(f"{WK}/{src}.png").convert("RGB").resize((T.W, T.H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12).convert("RGBA")
    size = 118 if len(max(lines, key=len)) <= 12 else 96
    T.text(im, lines, [T.WH, T.Y], 52, 200, size)
    im.convert("RGB").save(f"/home/claude/meisterwerk-/videos/009-stuttgart21/Thumbnail_{i + 1}.jpg", quality=92)
print("ok")
