# Game pages use each game's own font for headings and labels: Basic Latin plus a few signs, as woff2.
#   python tools/subset_page_fonts.py        (needs fontTools + brotli)
import os
from fontTools import subset

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = r"C:/Users/taisi/dev/bot-inbox/fonts"
FONTS = {
    "3270-latin": SRC + "/COLLAPSE MACHINE/3270-Regular.otf",
    "liberation-latin": SRC + "/RISING BONEvR/LiberationSans.ttf",
    "museo-latin": r"D:/UNITY_PROJECTS/ball-aqua/Assets/Fonts/MuseoModerno-ExtraBold.ttf",
}
chars = "".join(chr(c) for c in range(32, 127)) + "–—‘’“”…·×→←↗•°"
for key, path in FONTS.items():
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern"]; opts.name_IDs = ["*"]
    opts.notdef_outline = True; opts.hinting = False
    f = subset.load_font(path, opts)
    s = subset.Subsetter(opts); s.populate(text=chars); s.subset(f)
    dst = os.path.join(ROOT, "media", "fonts", key + ".woff2")
    subset.save_font(f, dst, opts)
    print(key, os.path.getsize(dst))
