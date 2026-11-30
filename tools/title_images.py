# Card titles in fonts that may not be served as web fonts, drawn as small images (text stays in alt).
#   python tools/title_images.py
# Whomers Ate My Lawn!: Unispace Bold (Typodermic). Most Wanted Together: the game's own menu font (via GameFont).
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "media", "fonts")
os.makedirs(OUT, exist_ok=True)
INK, GOLD = (236, 232, 220), (231, 196, 120)   # styles.css --ink / --gold


def draw(text, font_path, px, color, name):
    # rendered at 2x for sharp text on hi-dpi screens, shown at half size
    f = ImageFont.truetype(font_path, px * 2)
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=f, fill=color)
    im.save(os.path.join(OUT, name), optimize=True)
    print(name, im.size)


UNI = r"C:/Users/taisi/dev/bot-inbox/fonts/Whomers Ate My Lawn/unispace-bd.ttf"
draw("Whomers Ate My Lawn!", UNI, 24, INK, "whomers-title.png")
draw("A lawn of tiny pets", UNI, 16, GOLD, "whomers-tag.png")

sys.path.insert(0, r"D:/nfsmw-district-map/tools")
from font import GameFont
gf = GameFont()
gf.render("NFS MOST WANTED TOGETHER", 2, (244, 172, 62), ow=0, smooth=False).save(os.path.join(OUT, "mwt-title.png"), optimize=True)
gf.render("CO-OP CAREER FOR NFS MOST WANTED (2005)", 2, INK, ow=0, smooth=False).save(os.path.join(OUT, "mwt-tag.png"), optimize=True)
for n in ("mwt-title.png", "mwt-tag.png"):
    print(n, Image.open(os.path.join(OUT, n)).size)
