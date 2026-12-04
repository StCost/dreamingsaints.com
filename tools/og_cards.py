# Share pictures (og:image, 1200x630 PNG) for the game pages and the team pages.
#   python tools/og_cards.py        -> <game>-site/media/p/<slug>/og.png and media/og.png here
# Game card: the page background (or the first screenshot) with the Steam header capsule, or the
# transparent logo, in the middle. Team card: the night sky wallpaper (blog post #137).
import os
from PIL import Image, ImageEnhance, ImageFilter

DEV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
W, H = 1200, 630
BG = {"collapse-machine": "01.jpg"}           # its bg.jpg is the logo itself
GAMES = ["collapse-machine", "collapse-machine-2d", "ball-aqua", "whomers-ate-my-lawn", "rising-bonevr", "total-overdose-together"]


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def game_card(slug):
    d = os.path.join(DEV, f"{slug}-site", "media", "p", slug)
    name = BG.get(slug) or ("bg.jpg" if os.path.exists(os.path.join(d, "bg.jpg")) else "01.jpg")
    bg = os.path.join(d, name)
    card = cover(Image.open(bg).convert("RGB"), W, H)
    card = ImageEnhance.Brightness(card.filter(ImageFilter.GaussianBlur(2))).enhance(0.6)
    png = os.path.join(d, "logo.png")
    if os.path.exists(png):                      # transparent title art
        logo = Image.open(png).convert("RGBA")
        s = min(900 / logo.width, 330 / logo.height)
        logo = logo.resize((round(logo.width * s), round(logo.height * s)), Image.LANCZOS)
        card.paste(logo, ((W - logo.width) // 2, (H - logo.height) // 2), logo)
    else:                                        # Steam header capsule (460x215): a framed picture
        logo = Image.open(os.path.join(d, "logo.jpg")).convert("RGB")
        s = 640 / logo.width
        logo = logo.resize((640, round(logo.height * s)), Image.LANCZOS)
        x, y = (W - logo.width) // 2, (H - logo.height) // 2
        shadow = Image.new("RGBA", (logo.width + 60, logo.height + 60), (0, 0, 0, 0))
        shadow.paste((0, 0, 0, 170), (30, 30, 30 + logo.width, 30 + logo.height))
        shadow = shadow.filter(ImageFilter.GaussianBlur(14))
        card.paste(shadow, (x - 30, y - 22), shadow)
        card.paste(logo, (x, y))
    out = os.path.join(d, "og.png")
    card.save(out, optimize=True)
    print(out, os.path.getsize(out))


for g in GAMES:
    game_card(g)
team = os.path.join(DEV, "dreamingsaints.com", "media", "og.png")
cover(Image.open(os.path.join(DEV, "dreamingsaints-blog", "posts", "137", "dreaming-saints-1920x1080.png")).convert("RGB"), W, H).save(team, optimize=True)
print(team, os.path.getsize(team))
