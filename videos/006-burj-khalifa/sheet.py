"""Kontaktbogen der Testbilder: python3 sheet.py <muster> <out.jpg>"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
fs = sorted(glob.glob(sys.argv[1])); f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 22)
cols = 3; w, h = 480, 270; S = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * h))
for i, p in enumerate(fs):
    im = Image.open(p).convert("RGB").resize((w, h)); d = ImageDraw.Draw(im); n = p.split("/")[-2]
    d.rectangle((0, 0, 10 + d.textlength(n, font=f), 30), fill=(0, 0, 0)); d.text((5, 2), n, font=f, fill=(255, 200, 0))
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(sys.argv[2], quality=85)
