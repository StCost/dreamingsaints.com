# First picture of each home-page project card: the game's Steam capsule (or logo) over its own art, 960x540.
# The old first screenshot moves to the end of that card's set.
#   python tools/make_capsules.py
import os
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITES = os.path.join(ROOT, "..")
CAPS = os.path.join(os.path.dirname(__file__), "capsules")   # Steam capsules (capsule_616x353 where Steam has one, else header)
W, H = 960, 540

GAMES = {  # card id: (capsule or logo file, backdrop file)
    "cm2d": ("cm2d.jpg", "collapse-machine-2d-site/media/p/collapse-machine-2d/bg.jpg"),
    "aqua": ("aqua.jpg", "ball-aqua-site/media/p/ball-aqua/bg.jpg"),
    "whomers": ("whomers.jpg", "whomers-ate-my-lawn-site/media/p/whomers-ate-my-lawn/bg.jpg"),
    "collapse": ("collapse.jpg", "collapse-machine-site/media/p/collapse-machine/bg.jpg"),
    "bone": ("bone.jpg", "rising-bonevr-site/media/p/rising-bonevr/bg.jpg"),
    "tot": ("tot.png", None),
}


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


for g, (cap, back) in GAMES.items():
    games = os.path.join(ROOT, "media", "games")
    n = len([f for f in os.listdir(games) if f.startswith(g + "-") and f.endswith(".jpg")])
    first = os.path.join(games, f"{g}-0.jpg")
    if not os.path.exists(os.path.join(CAPS, ".done-" + g)):   # move the old first screenshot to the end once
        os.replace(first, os.path.join(games, f"{g}-{n}.jpg"))
        open(os.path.join(CAPS, ".done-" + g), "w").close()
        n += 1
    src = Image.open(os.path.join(SITES, back) if back else os.path.join(games, f"{g}-{n - 1}.jpg")).convert("RGB")
    bg = cover(src, W, H).filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    logo = Image.open(os.path.join(CAPS, cap)).convert("RGBA")
    s = min(W / logo.width, H / logo.height)   # as big as fits: touches the card on one side
    logo = logo.resize((round(logo.width * s), round(logo.height * s)), Image.LANCZOS)
    x, y = (W - logo.width) // 2, (H - logo.height) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), (x + 10, y + 14, x + logo.width + 10, y + logo.height + 14))
    out = Image.alpha_composite(bg.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(logo, (x, y))
    out.convert("RGB").save(first, quality=86)
    print(g, "cards:", n)
