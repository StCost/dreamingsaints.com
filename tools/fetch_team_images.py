# Copies the team page's pictures (avatars, covers, logos) into media/team, small, so the page needs no other sites.
#   python tools/fetch_team_images.py      -> media/team/*.jpg|png and tools/team_images.json
import hashlib, io, json, os, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "media", "team")
os.makedirs(OUT, exist_ok=True)
team = json.load(open(os.path.join(HERE, "team.json"), encoding="utf-8"))
urls = set()
def walk(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("img", "art", "avatar", "frame") and isinstance(v, str) and v.startswith("http"): urls.add(v)
            else: walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
walk(team)
mapping = {}
mp = os.path.join(HERE, "team_images.json")
if os.path.exists(mp): mapping = json.load(open(mp, encoding="utf-8"))
for u in sorted(urls):
    if u in mapping and os.path.exists(os.path.join(OUT, mapping[u])): continue
    if "wikimedia" in u: __import__("time").sleep(4)
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "DreamingSaintsSite/1.0 (image cache)"})
        data = urllib.request.urlopen(req, timeout=20).read()
        im = Image.open(io.BytesIO(data))
        frames = getattr(im, "n_frames", 1)
        name = hashlib.sha1(u.encode()).hexdigest()[:12]
        if u.endswith(".png") and "community_assets" in u:      # animated Steam avatar frames: keep the first frame, with alpha
            im.seek(0); im = im.convert("RGBA"); im.thumbnail((224, 224)); name += ".png"; im.save(os.path.join(OUT, name), optimize=True)
        else:
            im = im.convert("RGBA")
            bg = Image.new("RGBA", im.size, (11, 18, 48, 255)); bg.alpha_composite(im); im = bg.convert("RGB")
            im.thumbnail((224, 224)); name += ".jpg"; im.save(os.path.join(OUT, name), quality=80, optimize=True)
        mapping[u] = name
    except Exception as e:
        print("FAIL", u, e)
json.dump(mapping, open(mp, "w", encoding="utf-8"), indent=0)
print(len(mapping), "of", len(urls))
