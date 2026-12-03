# The home page carries styles.css inline (no extra request before the first paint).
#   python tools/inline_css.py        (build_pages.py runs it too)
# Edit styles.css, never the <style> block in index.html: this script rewrites it between the markers.
import os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
START, END = "<!-- styles.css, inlined by tools/inline_css.py -->", "<!-- /styles.css -->"

css = open(os.path.join(ROOT, "styles.css"), encoding="utf-8").read()
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)          # comments
css = re.sub(r"\s+", " ", css)                          # runs of whitespace
css = re.sub(r"\s*([{};])\s*", r"\1", css).strip()      # around braces and semicolons only (": " can matter)

p = os.path.join(ROOT, "index.html")
page = open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in page else "\n"
a, b = page.index(START), page.index(END)
page = page[:a] + START + nl + "  <style>" + css + "</style>" + nl + "  " + page[b:]
open(p, "w", encoding="utf-8", newline="").write(page)
print("inlined styles.css:", len(css), "bytes")
