# Share pictures (1200x630 PNG): one per team member (media/team/og-<id>.png) and the wiki card
# (collapse-machine-2d-site/wiki/og.png).   python tools/team_cards.py
import json, os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..")
DEV = os.path.join(SITE, "..")
W, H = 1200, 630
F = r"C:\Windows\Fonts"


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def dim(card, b=0.55, blur=2):
    return ImageEnhance.Brightness(card.filter(ImageFilter.GaussianBlur(blur))).enhance(b)


def centered(d, y, text, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def person_card(p, imgs):
    card = dim(cover(Image.open(os.path.join(SITE, "media", "team", f"bg-{p['id']}.jpg")).convert("RGB"), W, H))
    av = Image.open(os.path.join(SITE, "media", "team", imgs[p["avatar"]])).convert("RGB").resize((220, 220), Image.LANCZOS)
    mask = Image.new("L", (880, 880), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 879, 879), fill=255)
    mask = mask.resize((220, 220), Image.LANCZOS)
    ring = Image.new("RGBA", (236, 236), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, 235, 235), fill=(255, 255, 255, 235))
    card.paste(ring, ((W - 236) // 2, 70), ring)
    card.paste(av, ((W - 220) // 2, 78), mask)
    d = ImageDraw.Draw(card)
    centered(d, 322, p["name"], font("georgiab.ttf", 84), (255, 255, 255))
    centered(d, 440, " · ".join(p["roles"][:3]), font("segoeui.ttf", 34), (230, 236, 250))
    centered(d, 540, "DREAMING SAINTS", font("segoeuisl.ttf", 28), (190, 205, 235))
    out = os.path.join(SITE, "media", "team", f"og-{p['id']}.png")
    card.save(out, optimize=True)
    print(out, os.path.getsize(out))


def wiki_card():
    site = os.path.join(DEV, "collapse-machine-2d-site")
    card = dim(cover(Image.open(os.path.join(site, "media", "p", "collapse-machine-2d", "bg.jpg")).convert("RGB"), W, H), 0.5, 3)
    logo = Image.open(os.path.join(site, "wiki", "logo.png")).convert("RGBA")
    s = 700 / logo.width
    logo = logo.resize((700, round(logo.height * s)), Image.LANCZOS)
    card.paste(logo, ((W - logo.width) // 2, 80), logo)
    d = ImageDraw.Draw(card)
    centered(d, 380, "WIKI", font("georgiab.ttf", 96), (255, 255, 255))
    centered(d, 540, "Factions, items, vehicles and mechanics", font("segoeui.ttf", 32), (225, 232, 245))
    out = os.path.join(site, "wiki", "og.png")
    card.save(out, optimize=True)
    print(out, os.path.getsize(out))


imgs = json.load(open(os.path.join(HERE, "team_images.json"), encoding="utf-8"))
for p in json.load(open(os.path.join(HERE, "team.json"), encoding="utf-8"))["people"]:
    person_card(p, imgs)
wiki_card()
