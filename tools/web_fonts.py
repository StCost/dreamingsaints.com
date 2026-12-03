# Self-hosted copies of the Google Fonts the pages use: the Latin file of each family and style, cut down to
# Basic Latin, Latin-1 and a few signs, as woff2 in media/fonts/ (all SIL OFL 1.1, notices in LICENSES.txt).
#   python tools/web_fonts.py        (needs fontTools + brotli; downloads from fonts.googleapis.com)
# Variable fonts keep only the weights the pages use. The @font-face rules are in styles.css / pages.css.
import os, re, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "media", "fonts")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
# the unicode-range in the CSS must match this
RANGES = [(0x20, 0x7E), (0xA0, 0xFF), (0x131, 0x131), (0x152, 0x153), (0x2013, 0x2014), (0x2018, 0x201E),
          (0x2022, 0x2022), (0x2026, 0x2026), (0x2032, 0x2033), (0x2122, 0x2122), (0x2190, 0x2193)]

# output name -> (Google Fonts family query, style, weights to keep)
FONTS = {
    "cormorant": ("Cormorant+Garamond:ital,wght@0,500;0,600", "normal", (500, 600)),
    "cormorant-italic": ("Cormorant+Garamond:ital,wght@1,500", "italic", (500, 500)),
    "sora": ("Sora:wght@300;400;600", "normal", (300, 600)),
    "anton": ("Anton", "normal", (400, 400)),
    "barlow-400": ("Barlow:wght@400", "normal", (400, 400)),
    "barlow-600": ("Barlow:wght@600", "normal", (600, 600)),
    "barlow-700": ("Barlow:wght@700", "normal", (700, 700)),
    "barlow-500": ("Barlow:wght@500", "normal", (500, 500)),
    "barlow-condensed-500": ("Barlow+Condensed:wght@500", "normal", (500, 500)),
    "barlow-condensed-600": ("Barlow+Condensed:wght@600", "normal", (600, 600)),
    "barlow-condensed-700": ("Barlow+Condensed:wght@700", "normal", (700, 700)),
}


def latin_url(query, style):
    req = urllib.request.Request(f"https://fonts.googleapis.com/css2?family={query}", headers={"User-Agent": UA})
    css = urllib.request.urlopen(req, timeout=30).read().decode()
    for block in re.findall(r"/\* latin \*/\s*@font-face\s*\{[^}]+\}", css):
        if f"font-style: {style}" in block:
            return re.search(r"url\(([^)]+)\)", block).group(1)
    raise SystemExit(f"no latin {style} file for {query}")


unicodes = [c for lo, hi in RANGES for c in range(lo, hi + 1)]
only = set(__import__('sys').argv[1:])   # names to (re)make; none = all
for name, (query, style, (lo, hi)) in FONTS.items():
    if only and name not in only: continue
    src = os.path.join(OUT, f".{name}.src.woff2")
    urllib.request.urlretrieve(latin_url(query, style), src)
    font = TTFont(src, lazy=False)
    opts = subset.Options(); opts.flavor = "woff2"; opts.name_IDs = ["*"]; opts.notdef_outline = True
    opts.layout_features = ["kern", "liga", "calt", "ccmp", "locl", "mark", "mkmk"]
    s = subset.Subsetter(opts); s.populate(unicodes=unicodes); s.subset(font)
    if "fvar" in font:   # subset first, then pin the weight axis (the other order fails on glyphs without variations)
        font = instancer.instantiateVariableFont(font, {"wght": (lo, hi) if lo != hi else lo})
    dst = os.path.join(OUT, name + ".woff2")
    subset.save_font(font, dst, opts)
    os.remove(src)
    print(name, os.path.getsize(dst))
