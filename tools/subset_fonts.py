# Bake each game's own font down to the few letters its card uses (title + tagline), as tiny woff2 files.
#   python tools/subset_fonts.py        (needs fontTools + brotli)
# Fonts live outside the repo; only the subsets are published (media/fonts/), with their notices in LICENSES.txt.
# Fonts that may not be served as web fonts are drawn as images instead (tools/title_images.py).
import os, re, html
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "media", "fonts")
os.makedirs(OUT, exist_ok=True)
SRC = r"C:/Users/taisi/dev/bot-inbox/fonts"

# data-font key on the card(s) -> font file
FONTS = {
    "3270": SRC + "/COLLAPSE MACHINE/3270-Regular.otf",          # IBM 3270: COLLAPSE MACHINE, COLLAPSE MACHINE 2D (BSD-3-Clause)
    "liberation": SRC + "/RISING BONEvR/LiberationSans.ttf",     # Liberation Sans: RISING BONEvR UI (SIL OFL 1.1)
    "museo": r"D:/UNITY_PROJECTS/ball-aqua/Assets/Fonts/MuseoModerno-ExtraBold.ttf",  # MuseoModerno ExtraBold: Ball-Aqua (SIL OFL 1.1)
}

page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
for key, path in FONTS.items():
    # the cards' titles and taglines, read from the page so the subset always matches it
    cards = re.findall(r'<article[^>]*data-font="%s"[^>]*>(.*?)</article>' % key, page, re.S)
    if not cards: raise SystemExit(f"no card with data-font={key}")
    text = " ".join(html.unescape(re.sub("<[^>]+>", "", t)) for c in cards
                    for pair in re.findall(r'<h3>(.*?)</h3>|<p class="tag">(.*?)</p>', c) for t in pair if t)
    chars = "".join(sorted(set(text + " ")))
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern"]; opts.name_IDs = ["*"]
    opts.notdef_outline = True; opts.hinting = False
    f = subset.load_font(path, opts)
    s = subset.Subsetter(opts); s.populate(text=chars); s.subset(f)
    dst = os.path.join(OUT, f"{key}.woff2")
    subset.save_font(f, dst, opts)
    print(f"{key}: {len(chars)} chars, {os.path.getsize(dst)} bytes")
