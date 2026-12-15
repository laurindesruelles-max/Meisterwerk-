"""Thumbnails 010: KI-Bild (Higgsfield, erlaubt seit 09.12.2026) Damm/Erde, 2 Zeilen weiß/gelb mit dicker Kontur (thumb3-Stil)"""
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
WK = "/home/claude/mw-work/010/thumb"
V = [("ki_a", ["DIESER DAMM", "BREMST DIE ERDE?"], 420), ("ki_b", ["28 MIO. m³", "BETON IM FLUSS"], 40), ("ki_c", ["40 MRD. t WASSER", "BREMSEN DIE ERDE?"], 230)]
for i, (src, lines, y0) in enumerate(V):
    im = Image.open(f"{WK}/{src}.png").convert("RGB").resize((T.W, T.H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12).convert("RGBA")
    size = 118 if len(max(lines, key=len)) <= 12 else 96
    T.text(im, lines, [T.WH, T.Y], 52, y0, size)
    im.convert("RGB").save(f"/home/claude/mw/videos/010-drei-schluchten-damm/Thumbnail_{i + 1}.jpg", quality=92)
print("ok")
