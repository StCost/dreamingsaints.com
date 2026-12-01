# One-off import: reads the old blog's About post (100-about.md) and writes tools/team.json,
# which tools/build_pages.py turns into team/index.html. Run again only if the old post changes:
#   python tools/team_from_blog.py [path-to-100-about.md]
import json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else r"C:/Users/taisi/dev/blog/100-about.md"
VOID = {"img", "br", "hr", "meta", "link", "input", "source"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    def cls(self):
        return self.attrs.get("class", "").split()

    def find_all(self, pred):
        for k in self.kids:
            if isinstance(k, Node):
                if pred(k):
                    yield k
                yield from k.find_all(pred)

    def find(self, pred):
        return next(self.find_all(pred), None)

    def text(self):
        return "".join(k if isinstance(k, str) else k.text() for k in self.kids)


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("root", [])

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def has(c):
    return lambda n: c in n.cls()


def tip(trigger):
    """A tooltip trigger -> {label, title, url, art, date, desc, says, img}"""
    t = trigger.find(has("about-tip"))
    label = "".join(k if isinstance(k, str) else (k.text() if k.tag == "span" and not k.cls() else "")
                    for k in trigger.kids if not (isinstance(k, Node) and "about-tip" in k.cls())).strip()
    out = {"label": label}
    chip_img = next((k for k in trigger.kids if isinstance(k, Node) and k.tag == "img"), None)
    if chip_img is not None:
        out["img"] = chip_img.attrs.get("src")
    if t is None:
        return out
    art = t.find(has("about-tip-art"))
    if art is not None:
        m = re.search(r"url\('([^']+)'\)", art.attrs.get("style", ""))
        if m:
            out["art"] = m.group(1)
    a = t.find(has("about-tip-title"))
    if a is not None:
        out["title"], out["url"] = a.text().strip(), a.attrs.get("href")
    for key, c in (("date", "about-tip-date"), ("desc", "about-tip-desc")):
        n = t.find(has(c))
        if n is not None:
            out[key] = n.text().strip()
    note = t.find(has("about-tip-note"))
    if note is not None:
        out["says"] = "".join(k if isinstance(k, str) else ("" if "about-tip-said" in k.cls() else k.text())
                              for k in note.kids).strip()
    return out


def rich(p):
    """A paragraph with inline tips -> list of strings and {tip} parts"""
    parts = []
    for k in p.kids:
        if isinstance(k, str):
            parts.append(k)
        elif "about-tip-trigger" in k.cls():
            parts.append(tip(k))
        elif k.tag == "a":
            parts.append({"label": k.text(), "url": k.attrs.get("href")})
        else:
            parts.append(k.text())
    return parts


raw = open(SRC, encoding="utf-8").read()
raw = re.sub(r"<style.*?</style>", "", raw, flags=re.S)
tree = Tree()
tree.feed(raw)
root = tree.root

studio = root.find(has("about-studio"))
team = {"source": "blog post #100 About", "studio": rich(studio), "people": []}
for person in root.find_all(lambda n: n.tag == "details" and "about-person" in n.cls()):
    wrap = person.find(has("about-avatar-wrap"))
    imgs = [k.attrs["src"] for k in wrap.kids if isinstance(k, Node) and k.tag == "img"]
    p = {
        "id": person.attrs.get("id"),
        "name": person.find(has("about-name")).text().strip(),
        "avatar": imgs[0], "frame": imgs[1] if len(imgs) > 1 else None,
        "roles": [li.text().strip() for li in person.find(has("about-roles")).find_all(lambda n: n.tag == "li")],
        "tops": [tip(c) for c in person.find(has("about-tops")).kids if isinstance(c, Node) and "fav-chip" in c.cls()],
        "sections": [],
    }
    for sec in person.find_all(has("about-section")):
        label = sec.find(has("about-section-label")).text().strip()
        s = {"label": label, "notes": [], "items": [], "colors": []}
        for k in sec.kids:
            if not isinstance(k, Node):
                continue
            if "about-note" in k.cls():
                s["notes"].append(rich(k))
            elif "fav-row" in k.cls():
                s["items"] += [tip(c) for c in k.kids if isinstance(c, Node) and "fav-chip" in c.cls()]
            elif "fav-colors" in k.cls():
                for c in k.kids:
                    if isinstance(c, Node) and "fav-chip" in c.cls():
                        sw = c.find(lambda n: "fav-swatch" in n.cls())
                        t = tip(c)
                        t["swatch"] = [x for x in sw.cls() if x != "fav-swatch"][0]
                        s["colors"].append(t)
        p["sections"].append(s)
    team["people"].append(p)

json.dump(team, open(os.path.join(HERE, "team.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p in team["people"]:
    print(p["name"], p["roles"], len(p["tops"]), [(s["label"], len(s["items"]), len(s["notes"]), len(s["colors"])) for s in p["sections"]])
