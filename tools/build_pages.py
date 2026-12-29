# Builds the game sites (one repo each, see REPO and SUB) and the team page (team/index.html).
#   python tools/build_pages.py
# Words come from the Steam pages and the old blog; team data from tools/team.json (tools/team_from_blog.py).
import html, json, os, re, runpy, shutil
from PIL import Image
from font_ranges import css_range
from members import theme_of, description_of   # a member missing there still builds (members.py)

HERE = os.path.dirname(__file__)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BLOG = "https://blog.dreamingsaints.com/"
DISCORD = "https://discord.com/invite/xQwWSFDC8Y"
E = lambda s: html.escape(str(s), quote=True)

SUB = {  # page slug -> its own site (own repo, own subdomain), like mostwantedtogether.dreamingsaints.com
    "collapse-machine": "collapsemachine", "collapse-machine-2d": "collapsemachine2d", "ball-aqua": "ballaqua",
    "whomers-ate-my-lawn": "whomers", "rising-bonevr": "bonevr", "total-overdose-together": "totaloverdosetogether", "dishonored-together": "dishonoredtogether",
}
URL = {s: f"https://{d}.dreamingsaints.com/" for s, d in SUB.items()}
URL["mwt"] = "https://mostwantedtogether.dreamingsaints.com/"
REPO = {s: os.path.normpath(os.path.join(ROOT, "..", f"{s}-site")) for s in SUB}   # sibling repos; GitHub: StCost/<slug>-site

FONTS = {
    "t-cm": None,   # self-hosted, see SELF_FONTS
    "t-cm2d": None,   # self-hosted, see SELF_FONTS
    "t-aqua": "family=Nunito:wght@400;600;700&family=Sora:wght@400;600",
    "t-whom": "family=Pixelify+Sans:wght@500;700&family=Sora:wght@300;400;600",
    "t-bone": None,   # self-hosted, see SELF_FONTS
    "t-tot": None,   # self-hosted, see SELF_FONTS
    "t-dh": "family=Cormorant+Garamond:wght@500;600;700&family=Sora:wght@300;400;600",
    "t-vapor": "family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=VT323&family=Sora:wght@300;400;600",
    "t-cozy": "family=Patrick+Hand&family=Nunito:wght@400;600;700",
    "t-neon": "family=Share+Tech+Mono&family=Sora:wght@300;400;600",
    "t-team": "family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Sora:wght@300;400;600",
}


def blog_url(n):
    """an old blog post by its number (or name), via the blog's own slug list"""
    return BLOG + SLUGS[n] + "/"


def post(n, title):
    """a link to an old blog post by its number"""
    return (n, title, blog_url(n))


SLUGS = {}  # filled from the live sitemap copy kept next to this script
_sm = os.path.join(HERE, "blog_slugs.txt")
for line in open(_sm, encoding="utf-8"):
    slug = line.strip().rstrip("/").rsplit("/", 1)[-1]
    m = re.match(r"(\d+)(?:-|$)", slug)
    if m:
        SLUGS[int(m.group(1))] = slug
SLUGS.update({"design": "game-design", "features": "implemented-collapse-machine-game-features",
              "transit": "collapse-machine-inter-galactic-mass-transit-operation-manual"})


def yt(vid, title, big=False):
    q = "maxresdefault" if big else "hqdefault"
    return (f'<button class="yt" type="button" data-id="{E(vid)}" aria-label="Play: {E(title)}">'
            f'<img src="https://i.ytimg.com/vi/{E(vid)}/{q}.jpg" alt="" loading="lazy"></button>')


# themes whose fonts are served from the site itself (made by tools/web_fonts.py): file -> (family, weight or weights)
SORA = {"sora": ("Sora", (400, 600))}
SELF_FONTS = {
    "t-cm": SORA, "t-cm2d": SORA, "t-bone": SORA,
    "t-tot": {"anton": ("Anton", 400), "barlow-400": ("Barlow", 400), "barlow-600": ("Barlow", 600), "barlow-700": ("Barlow", 700)},
}
FONT_RANGE = css_range()   # the same ranges as tools/web_fonts.py


def font_links(theme, up):
    if FONTS.get(theme):
        return ('  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
                '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                f'  <link href="https://fonts.googleapis.com/css2?{FONTS[theme]}&display=swap" rel="stylesheet">\n')
    faces = "".join(f'@font-face {{ font-family: "{fam}"; font-weight: {w}; font-display: swap; '
                    f'src: url("{up}media/fonts/{f}.woff2") format("woff2"); unicode-range: {FONT_RANGE}; }}\n'
                    for f, (fam, ws) in SELF_FONTS[theme].items()
                    for w in (ws if isinstance(ws, tuple) else (ws,)))
    return f"  <style>\n{faces}  </style>\n"


CANON = '  <link rel="canonical" href="{c}">\n  <meta property="og:url" content="{c}">\n'


def head(title, desc, theme, depth=1, preload="", og_image="", canon=""):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{E(title)}</title>
  <meta name="description" content="{E(desc)}">
  <link rel="icon" href="{up}media/mark-64.png" type="image/png">
{CANON.format(c=canon) if canon else ""}  <meta property="og:title" content="{E(title)}">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:type" content="website">
{f"""  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og_image}">
""" if og_image else ""}{preload}{font_links(theme, up)}  <link rel="stylesheet" href="{up}pages.css">
</head>"""


def bar():
    return '<header class="bar"><div class="wrap"><a class="home" href="https://dreamingsaints.com/">Dreaming Saints</a></div></header>'


def foot():
    return ('<footer class="foot"><div class="wrap"><span class="mark"><i class="star"></i>Dreaming Saints<i class="star"></i></span>'
            f'<span><a href="https://dreamingsaints.com/">Home</a> · <a href="{BLOG}">Blog</a> · '
            f'<a href="{DISCORD}">Discord</a> · <a href="mailto:contact@dreamingsaints.com">contact@dreamingsaints.com</a></span></div></footer>')


def slug(s):
    """a short, readable id for a section or entry: 'Made by' -> made-by"""
    s = re.sub(r"<[^>]+>", "", str(s)).lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


def section(title, inner, sid=None):
    """a page section; its id (from the title unless given) is what #links point at"""
    return f'<section class="block" id="{E(sid or slug(title))}"><div class="wrap"><h2>{E(title)}</h2>{inner}</div></section>'


with open(os.path.join(HERE, "team.json"), encoding="utf-8") as _f:
    TEAM = json.load(_f)
PEOPLE = {p["id"]: p for p in TEAM["people"]}


def M(pid, role, tracks=()):
    """a studio member for a "Made by" / "Music by" card: their team page and Steam avatar"""
    p = PEOPLE[pid]
    return (p["name"], f"https://dreamingsaints.com/team/{pid}/", p["avatar"], role, list(tracks))


YT3 = lambda k: f"https://yt3.googleusercontent.com/{k}=s176-c-k-c0x00ffffff-no-rj"   # a YouTube channel picture
YT_RGS = "https://www.youtube.com/@raunakgujralsongs9135"
AVA_RGS = YT3("P-Vtd8qEpwOKgxSU4Dxmmvac9844lUIbBiQS8O3ToTANdkxCWUQgNIh4hNuNUAtCVXB92DVHN1A")


def vid_grid(items):
    """small videos with their titles"""
    return '<div class="vids">' + "".join(f'<div class="vid">{yt(i, t)}<p>{t}</p></div>' for i, t in items) + "</div>"


def makers(items):
    """cards: avatar, name (linked when there is a page), role, and an optional list of tracks"""
    out = []
    for n, u, a, r, tr in items:
        face = f'<img src="{E(a)}" alt="" width="88" height="88" loading="lazy" referrerpolicy="no-referrer">' if a else f'<span class="noava">{E(n[0])}</span>'
        head = f'<a href="{E(u)}">{face}<b>{E(n)}</b></a>' if u else f'{face}<b>{E(n)}</b>'
        lis = "".join(f'<li><a href="{E(tu)}">{E(tn)}</a></li>' if tu else f'<li>{E(tn)}</li>' for tn, tu in tr)
        out.append(f'<div class="maker">{head}<span class="role">{E(r)}</span>' + (f"<ul>{lis}</ul>" if lis else "") + "</div>")
    return '<div class="makers">' + "".join(out) + "</div>"


def game_page(g):
    s = g["slug"]
    # a logo with lighter AVIF/WebP copies next to it (in the game's repo) is served as a <picture> and preloaded
    logo, preload = g.get("logo"), ""
    stem = logo.rsplit(".", 1)[0] if logo else ""
    light = [x for x in ("avif", "webp") if logo and os.path.exists(os.path.join(REPO[s], "media", "p", s, stem + "." + x))]
    if light:
        preload = f'  <link rel="preload" href="media/p/{s}/{stem}.{light[0]}" as="image" type="image/{light[0]}" fetchpriority="high">\n'
    out = [head(f'{g["name"]} · Dreaming Saints', g["desc"], g["theme"], 0, preload, f"https://{SUB[s]}.dreamingsaints.com/media/p/{s}/og.png"), f'<body class="{g["theme"]}">', bar(), "<main>"]
    # hero
    bg = f'<img class="bgimg" src="media/p/{s}/{g["bg"]}" alt="" fetchpriority="high">' if g.get("bg") else ""
    if logo:   # its real size: the page keeps the logo's space while it loads (the css still sets the shown size)
        with Image.open(os.path.join(REPO[s], "media", "p", s, logo)) as im:
            size = f' width="{im.width}" height="{im.height}"'
    if light:
        srcs = "".join(f'<source srcset="media/p/{s}/{stem}.{x}" type="image/{x}">' for x in light)
        title = f'<h1><picture>{srcs}<img class="logo" src="media/p/{s}/{logo}" alt="{E(g["name"])}"{size} fetchpriority="high"></picture></h1>'
    elif logo:
        title = f'<h1><img class="logo" src="media/p/{s}/{logo}" alt="{E(g["name"])}"{size}></h1>'
    else:
        title = f'<h1>{E(g["name"])}</h1>'
    btns = "".join(f'<a class="btn{" main" if i == 0 else ""}" href="{E(u)}">{E(l)}</a>' for i, (l, u) in enumerate(g["buttons"]))
    if g.get("release"):   # shown only once the repo has a public release; reads it live, like the MWT page
        repo, asset = g["release"]
        btns = (f'<a class="btn main" hidden data-release="{E(repo)}" data-asset="{E(asset)}" '
                f'href="https://github.com/{E(repo)}/releases/latest/download/{E(asset)}">Download <span data-ver></span></a>') + btns.replace('class="btn main"', 'class="btn"', 1)
    out.append(f'<section class="hero">{bg}<div class="wrap"><p class="pill">{E(g["status"])}</p>{title}'
               f'<p class="tagline">{E(g["tagline"])}</p><p class="lead">{g["lead"]}</p><div class="cta">{btns}</div></div></section>')
    if g["theme"] in ("t-cm", "t-cm2d"):
        out.append('<div class="hazard" aria-hidden="true"></div>')
    # main video
    if g.get("video"):
        vid, vt = g["video"]
        out.append(section("Watch", yt(vid, vt, True)))
    elif g.get("trailer"):
        u, t = g["trailer"]
        out.append(section("Watch", f'<a class="yt" href="{E(u)}" aria-label="{E(t)}"><img src="media/p/{s}/trailer.jpg" alt="" loading="lazy"></a>'
                                    f'<p class="muted" style="margin-top:10px">{E(t)} plays on the Steam page.</p>'))
    # features
    feats = "".join(f'<div class="panel feat"><h3>{E(h)}</h3><p>{t}</p></div>' for h, t in g["features"])
    out.append(section(g.get("features_title", "The game"), f'<div class="cols">{feats}</div>', "features"))
    # screenshots
    shots = "".join(f'<a href="media/p/{s}/{i:02d}.jpg"><img src="media/p/{s}/{i:02d}-s.jpg" alt="{E(g["name"])} screenshot {i}" loading="lazy" width="560" height="315"></a>'
                    for i in range(1, g["shots"] + 1))
    out.append(section("Screenshots", f'<div class="gallery">{shots}</div>'))
    # developer's words
    if g.get("says"):
        q = "".join(f'<blockquote class="says">{"".join(f"<p>{p}</p>" for p in paras)}<cite>{cite}</cite></blockquote>' for paras, cite in g["says"])
        out.append(section(g.get("says_title", "From the developer"), q, "developer"))
    if g.get("team"):
        out.append(section("Made by", makers(g["team"])))
    if g.get("music"):
        out.append(section("Music by", makers(g["music"])))
    for t, inner in g.get("extra", []):
        out.append(section(t, inner))
    # more videos
    if g.get("videos"):
        out.append(section(g.get("videos_title", "Videos"), vid_grid(g["videos"]), "videos"))
    # facts and tags
    facts = "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in g["facts"])
    tags = "".join(f"<li>{E(t)}</li>" for t in g.get("tags", []))
    out.append(section("Details", f'<dl class="facts">{facts}</dl>' + (f'<ul class="tags">{tags}</ul>' if tags else "")))
    # where to find it
    groups = ""
    for gt, items in g["links"]:
        lis = "".join(f'<li><a href="{E(u)}">{E(l)}</a>{f"<span>{n}</span>" if n else ""}</li>' for l, u, n in items)
        groups += f'<div class="panel"><h3>{E(gt)}</h3><ul>{lis}</ul></div>'
    out.append(section("Find it", f'<div class="where">{groups}</div>', "find"))
    if g.get("posts"):
        lis = "".join(f'<li><b>#{n}</b> <a href="{E(u)}">{E(t)}</a></li>' if isinstance(n, int) else f'<li><b>·</b> <a href="{E(u)}">{E(t)}</a></li>'
                      for n, t, u in g["posts"])
        out.append(section("From the dev log", f'<ul class="posts">{lis}</ul>', "dev-log"))
    out += ["</main>", foot(), '<script src="pages.js" defer></script>', '<script src="anchors.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


def ul(items):
    return '<ul class="list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


STEAM = lambda a: f"https://store.steampowered.com/app/{a}/"
NEW_GAME = BLOG + "139-collapse-machine-sneak-peek/"   # the post about the game made from scratch

GAMES = [
  dict(
    slug="collapse-machine", theme="t-cm", name="COLLAPSE MACHINE", logo="logo.jpg", bg="03.jpg", shots=10,
    team=[M("stcost", "Lead developer, code, game design"), M("sttaya", "3D art, animation, level design"), M("stgrikus", "Sound design, music")],
    music=[M("stgrikus", "Composer", [("Cargo Convoy", "https://soundcloud.com/stgrikus/cargo-convoy")])],
    status="In development",
    tagline="Tesla-punk co-op open-world immersive sim",
    desc="Scavenge, raid and survive a super-magnetic wasteland with friends.",
    lead="Scavenge, raid and survive a super-magnetic wasteland with friends. Hoard tesla-punk tech, dig through the ground, and live in a truck you can walk around inside while someone drives.",
    buttons=[("Wishlist on Steam", STEAM(2980830)), ("Discord", DISCORD), ("The new game", NEW_GAME)],
    video=("V0ruW2bT21U", "Cartography and driving"),
    features=[
      ("Open world", "Strange plants, wild animals, old factories to break into."),
      ("Co-op", "Play with friends over Steam or on a home network."),
      ("Hoard everything", "Guns, food, medicine, power cells, gadgets. Things have to really fit in the box you put them in."),
      ("Your vehicle is your home", "A bunker truck, a buggy, a hoverboard, or a zeppelin with a whole crew."),
      ("Swap bodies", "Lose your body and take another one. Meat or metal, your call."),
      ("Dig and build", "Tunnel through the ground, raise walls, pull metal out of the dirt."),
      ("The world remembers", "Cracked rocks, moved plants, the dead. Nothing resets."),
    ],
    says=[
      (["The first idea was to walk around inside the truck's cargo hold while a friend drives it over the dunes. It works: the camera sees the real ride, and everything inside stays put."], "StCost"),
      (["My dream game, one I have never seen anywhere. A planet being settled by androids and people, growing so fast that parts of it already fall apart. Someone raids what is left. That's you."], "StCost"),
    ],
    extra=[
      ("Emporia", '<div class="cols"><div class="panel"><h3>How it should feel</h3>' + ul([
          "Old, familiar things, rebuilt to run on electricity.",
          "Things you wear or decorate with never run out. What you find is yours.",
          "Guns, medicine and gadgets wear out. Then you find new ones.",
          "The surface is almost safe. Underground is creepy. The sky belongs to the rich.",
          "Every vehicle has a weak spot. Hit it and the doors open.",
          "As little UI as possible. Fun over realism."]) +
        '</div><div class="panel"><h3>Who lives there</h3>' + ul([
          "<b>ORDER Industries</b>: androids and drones. “We extract light from dead stars.”",
          "<b>MORPHA Organics</b>: people grown in gene farms. “We grow humanity from seed.”",
          "<b>Ratkind</b>: rat people left behind by the labs. “Forgotten, never broken.”",
          "<b>XENOFLORA</b>: the planet itself. “This planet remembers. And it will resist.”"]) +
        f'<p class="muted" style="margin-top:12px">More in <a href="{blog_url(2)}">the lore post</a> and <a href="{blog_url(135)}">the factions</a>.</p></div></div>'),
      ("Inspired by", '<div class="panel">' + ul([
          "HELLDIVERS 2 for how it moves", "Mad Max and The Long Drive for the long drives",
          "BONEWORKS for doing things your own way", "Fallout and Skyrim for picking up everything",
          "Subnautica for a world that fights back", "Half-Life for never leaving the story",
          "Valheim, Kenshi, NieR: Automata, Generation Zero and more"]) +
        f'<p class="muted" style="margin-top:12px"><a href="{blog_url(46)}">COLLAPSE MACHINE is sci-fi Valheim</a></p></div>'),
      ("Terminal OS and arcade", '<div class="panel"><p>SolidOS, the terminal in the browser, is old and no longer updated. '
        f'We are making a new game from scratch, on a new engine. <a href="{NEW_GAME}">See screenshots</a>.</p></div>'),
    ],
    videos=[("6j_ddb_y47g", "The ocean"), ("f9CM3gjkVMU", "The terminal OS"),
            ("3rK4aWTH0Lg", "Instant photo camera"), ("lI7sCN67doQ", "Trading terminal"), ("LQNONMtrfws", "Trading terminal in action"),
            ("BJaX3iLt5tM", "Camera and mini-games"), ("3ENWSask_q8", "The art"), ("AkrXeSzrQGI", "Menu and loading"),
            ("N-zCMAecTI0", "Waving grass"), ("gg-_3pMDA0I", "Waving mushrooms"), ("n0jKxL-CHQ4", "Lizards"),
            ("OJYigNQ8fgo", "Last Run"), ("ts_cCcOBKy4", "Sector Vector"), ("lZTQsbYYfBE", "Orbital Golf"), ("b8-Iu6Ji45U", "Space Leap"),
            ("p41EqVfEB1o", "Airbot"), ("pNqxOkKFNx0", "Hackout"), ("_b0kXaegaKI", "Deep Collapse"), ("Jfl0jrlC9B8", "Cargo Convoy")],
    facts=[("Status", "In development"), ("Players", "Solo or co-op"), ("Platform", "Windows, Steam")],
    tags=["Open World", "Co-op", "PvE", "First-Person", "Shooter", "Sandbox", "Exploration", "Physics", "Atmospheric", "Stylized"],
    links=[
      ("Play and follow", [("Steam", STEAM(2980830), "Wishlist"), ("Discord", DISCORD, "Chat and playtests"),
                           ("Sneak peek", NEW_GAME, "The new game")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@COLLAPSEMACHINE", ""), ("Reddit", "https://www.reddit.com/r/COLLAPSEMACHINE", ""),
                    ("Instagram", "https://www.instagram.com/collapsemachine", ""), ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", ""),
                    ("Forum thread", "https://discussions.unity.com/t/collapse-machine-a-tesla-punk-co-op-open-world-imm-sim-sci-fi-sandbox/1586558/5", "")]),
      ("Sound", [("Cargo Convoy", "https://soundcloud.com/stgrikus/cargo-convoy", "Soundtrack by StGrikus"),
                 ("Sector Vector", "https://www.youtube.com/shorts/KNygG5mx61U", "Demo track"),
                 ("Recording the flare gun", "https://youtube.com/shorts/epDMlQNBiwY", ""),
                 ("The truck's sound", "https://youtube.com/shorts/KolYhVTUels", "From a real gearbox and electric motor"),
                 ("Menu sounds", "https://www.youtube.com/watch?v=xhwgQ1_FMSQ", "Finger flicks and coins")]),
    ],
    posts=[post(34, "How COLLAPSE MACHINE came to be"), post(2, "Lore and world"), post(135, "Factions"),
           post(53, "Gameplay inspirations"), post(46, "COLLAPSE MACHINE is sci-fi Valheim"),
           ("·", "Inter-Galactic Mass-Transit manual", blog_url("transit")),
           post(5, "Networked physics objects"), post(7, "Inventory icons on the fly"), post(9, "Spawning characters"),
           post(10, "The lightning barrel"), post(51, "Wheel trails"), post(103, "Picking a networking library"),
           post(63, "From the sound designer")],
  ),
  dict(
    slug="collapse-machine-2d", theme="t-cm2d", name="COLLAPSE MACHINE 2D", logo="logo.jpg", bg="bg.jpg", shots=6,
    team=[M("stcost", "Code, art, game design")],
    music=[
      ("Uuriter", "https://freemusicarchive.org/music/Uuriter/", "media/p/collapse-machine-2d/music/uuriter.webp", "CC BY 4.0", [("White Factory", "https://freemusicarchive.org/music/Uuriter/Analog_Fields_1913/07_-_Uuriter_-_White_Factory/"), ("Magnetic Fields", "https://freemusicarchive.org/music/Uuriter/Analog_Fields_1913/02_-_Uuriter_-_Magnetic_Fields/"), ("Years And Years", "https://freemusicarchive.org/music/Uuriter/Analog_Fields_1913/05_-_Uuriter_-_Years_And_Years/"), ("Future Peace", "https://freemusicarchive.org/music/Uuriter/Analog_Fields_1913/09_-_Uuriter_-_Future_Peace/"), ("Standby Mode", "https://freemusicarchive.org/music/Uuriter/Analog_Fields_1913/03_-_Uuriter_-_Standby_Mode/")]),
      ("Stellardrone", "https://stellardrone.bandcamp.com", "media/p/collapse-machine-2d/music/stellardrone.webp", "CC BY 4.0", [("Fermi Paradox", "https://stellardrone.bandcamp.com/track/fermi-paradox"), ("The Earth Is Blue (Live)", "https://stellardrone.bandcamp.com/track/the-earth-is-blue-live"), ("Journey To The Sun", "https://stellardrone.bandcamp.com/track/journey-to-the-sun"), ("The Belt of Orion", "https://stellardrone.bandcamp.com/track/the-belt-of-orion"), ("Millions of Stars", "https://stellardrone.bandcamp.com/track/millions-of-stars"), ("Twilight", "https://stellardrone.bandcamp.com/track/twilight"), ("Endeavour", "https://stellardrone.bandcamp.com/track/endeavour"), ("Galaxies", "https://stellardrone.bandcamp.com/track/galaxies"), ("Light Years", "https://stellardrone.bandcamp.com/track/light-years"), ("In Time", "https://stellardrone.bandcamp.com/track/in-time"), ("Cepheid", "https://stellardrone.bandcamp.com/track/cepheid"), ("Comet Halley", "https://stellardrone.bandcamp.com/track/comet-halley"), ("To The Great Beyond", "https://stellardrone.bandcamp.com/track/to-the-great-beyond"), ("Breathe In The Light", "https://stellardrone.bandcamp.com/track/breathe-in-the-light"), ("Rendezvous With Rama", "https://stellardrone.bandcamp.com/track/rendezvous-with-rama"), ("Northern Lights", "https://stellardrone.bandcamp.com/track/northern-lights"), ("Between The Rings", "https://stellardrone.bandcamp.com/track/between-the-rings"), ("Molecular Clouds", "https://stellardrone.bandcamp.com/track/molecular-clouds"), ("Outrospace", "https://stellardrone.bandcamp.com/track/outrospace"), ("Lights In The Sky", "https://stellardrone.bandcamp.com/track/lights-in-the-sky"), ("Casimir Effect", "https://stellardrone.bandcamp.com/track/casimir-effect")]),
      ("Amarent", "https://freemusicarchive.org/music/amarent", "media/p/collapse-machine-2d/music/amarent.webp", "CC BY 4.0", [("Tuesday Night (Radio Edit)", "https://freemusicarchive.org/music/amarent/free-atmospheric-music/tuesday-night-radio-edit/"), ("Outer Space", "https://freemusicarchive.org/music/amarent/free-atmospheric-music/outer-space/"), ("Tuesday Night", "https://freemusicarchive.org/music/amarent/free-atmospheric-music/tuesday-night/")]),
    ],
    status="In development",
    tagline="Co-op top-down convoy shooter",
    desc="Lead an armed convoy across worn-out alien planets with friends.",
    lead="Lead an armed convoy across worn-out alien planets, looking for loot, tech, power, or a way out. Built on our own engine.",
    buttons=[("Wishlist on Steam", STEAM(5448880)), ("Wiki", "https://collapsemachine2d.dreamingsaints.com/wiki/"), ("Discord", DISCORD)],
    features=[
      ("Armed trucks", "Drive heavy trucks between planets. Swap guns, shields and armor. Fight other drivers, dodge debris, get through storms and canyons."),
      ("Your crew", "Play as anyone in the crew. If you die, the rest keep going."),
      ("Loot", "Weapons, gadgets, food, implants. Steal better trucks."),
      ("Places", "Factories, crystal mines, creepy labs with monsters, raider garages, rich traders' palaces."),
      ("Start a revolt", "Talk people into joining you. If you're good at it, they follow."),
      ("Your ending", "Rule a town, run a farm, or leave the planet for good."),
      ("Co-op", "Friends join over Steam or a home network. One drives, one shoots, one runs the cargo."),
    ],
    says=[(["The corporations are draining these worlds dry. New tech and rot are racing to take what's left. You drive the truck."], "The story")],
    facts=[("Status", "In development"), ("Players", "Solo or co-op"), ("Platform", "Windows, Steam")],
    tags=["Top-Down Shooter", "Vehicular Combat", "Pixel Graphics", "Co-op", "Post-apocalyptic", "PvE", "Sci-fi"],
    links=[
      ("Play and follow", [("Steam", STEAM(5448880), "Wishlist"), ("Wiki", "https://collapsemachine2d.dreamingsaints.com/wiki/", ""), ("Discord", DISCORD, "")]),
      ("Same world", [("COLLAPSE MACHINE", URL["collapse-machine"], "The first-person game")]),
    ],
  ),
  dict(
    slug="ball-aqua", theme="t-aqua", name="Ball-Aqua", logo="logo.jpg", bg="bg.jpg", shots=11,
    status="Free demo out now",
    tagline="Tropical ball-rolling multiplayer",
    desc="A fast physics ball platformer inspired by Sonic Adventure and Ballance. Roll, Spin Dash and grind rails with friends.",
    lead="A fast physics ball platformer inspired by Sonic Adventure and Ballance. Spin Dash, grind rails and roll through sunny islands, glass towers and aquariums. Alone or with friends.",
    buttons=[("Play the free demo", STEAM(5011940)), ("Wishlist on Steam", STEAM(4967660)), ("Discord", DISCORD)],
    video=("duXdrGc2sp8", "Ball-Aqua free demo"),
    features=[
      ("Roll together", "Join friends or strangers. Collect stars, pop bubbles, and try not to push each other off."),
      ("Party modes", "Race on a course everyone builds together, fight for the top of the hill, or play golf with your ball."),
      ("Keep the speed", "Jump gaps, ride rails, hit boosters, smash glass. Beat the clock."),
      ("Build and share", "Make your own levels and ball skins and share them on the Steam Workshop."),
    ],
    says=[
      (["I'd seen lots of ball-rolling games lately, and they all felt slow: thin beams and tiny hops. I wanted to go fast and jump far.",
        'Then I found the album <a href="https://www.youtube.com/watch?v=3R6beuJQkxM">Alezya – Dream Island</a>. That watery music made me want a tropical ball game you play with friends, with a level editor.'], "StCost"),
    ],
    team=[M("stcost", "Team lead, code, game and level design"), M("sttaya", "3D art"), M("stgrikus", "Sound design, music"),
          ("RGS (Raunak)", YT_RGS, AVA_RGS, "Music director", []),
          ("Dameron", "", "", "QA, level design", []), ("Loverita", "", "", "3D art", [])],
    music=[M("stgrikus", "Composer", [("Digital Serenity", "https://soundcloud.com/stgrikus/digital-serenity"),
                                     ("Impossible Dream", "https://soundcloud.com/stgrikus/impossible-dream"),
                                     ("Dreamlike Journey", "https://soundcloud.com/stgrikus/dreamlike-journey")]),
           ("RGS (Raunak)", YT_RGS, AVA_RGS, "Music director", [("Frutiger Funk", "https://www.youtube.com/watch?v=u3fi0VSUyis"),
                                                               ("Live in Aqua", "https://www.youtube.com/watch?v=YvZhyCPRv3A"),
                                                               ("Roll Model (feat. RGS)", "https://www.youtube.com/watch?v=i1aR18FLL_c")]),
           ("miraduel.", "https://www.youtube.com/@Miraduel", YT3("WsUzlJ3oDpwIlEUh87SSdrw_vgJPp5Gm4PsPb0nSmfe9wyEzpllCpMwBSHmsQLfI4-4yIBHf"), "Main theme",
            [("Ball-Aqua", "https://www.youtube.com/watch?v=v4TZpe-XU5g")]),
           ("The GamingLime", "https://www.youtube.com/@TheGamingLime", YT3("aglRqU8kYS8hTbIt8-tWArUjqTjxHFgIwxruspPJSwaYFE5CS34Bumq5XkuxjGgR9F-nDfmmFY0"), "Composer",
            [("Roll Model (feat. RGS)", "https://www.youtube.com/watch?v=i1aR18FLL_c")]),
           ("Oszlop", "", "", "Composer", [("A Bossa Nova das Bolas Redondas", "")])],
    extra=[
      ("Seen by creators", vid_grid([
          ("ThKXZ1FEke0", "BVGamesCenter"), ("1fePJ59Xjzw", "chichuki"),
          ("FSZhA-9uikU", "cozy clicks"), ("GakylbZL30c", "ЮНІОРСЬКА ІГРОВА КІМНАТА"),
          ("v4TZpe-XU5g", "miraduel. plays the main theme")])),
    ],
    videos=[("GnVwJm3G59s", "Adventure"), ("KWeKCYlN3Mo", "Spin Dash"),
            ("TtqNIkhEeYQ", "Party Race"), ("q2tGz_MaAeg", "The balls"), ("GJ-0QLbm35E", "Then and now"),
            ("s6cNTiVqtdE", "Shortcuts"), ("T9NxPA8DNJE", "Demo launch"), ("-A4j29srJRw", "Rolling on glass"),
            ("hcLn9CkAoVE", "The impossible jump"), ("Ldg7MMFYDAQ", "Stunts"), ("yDYauhWg0bw", "Boosting together")],
    facts=[("Status", "Free demo out now"), ("Players", "Solo or online, up to 99 (8 tested together)"), ("Platform", "Windows, Steam")],
    tags=["3D Platformer", "Physics", "Online Co-Op", "Racing", "Level Editor", "Precision Platformer", "Collectathon", "Colorful", "Cute", "Party Game"],
    links=[
      ("Play", [("Free demo", STEAM(5011940), "Steam"), ("Full game", STEAM(4967660), "Wishlist on Steam"), ("Discord", DISCORD, "Playtests"),
                ("Press kit", blog_url(96), "Trailer, screenshots, logos")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@DreamingSaints", ""), ("TikTok", "https://www.tiktok.com/@dreamingsaints", ""),
                    ("X", "https://x.com/DreamingSaints", ""), ("Instagram", "https://www.instagram.com/ball.aqua/", ""),
                    ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", ""),
                    ("Forum thread", "https://discussions.unity.com/t/ball-aqua-multiplayer-tropical-ball-rolling-platforming/1734009", "")]),
    ],
    posts=[post(101, "What Ball-Aqua is"), post(96, "Press kit"), post(118, "Then and now"),
           post(110, "Kind reviews"), post(111, "Hard reviews and what we learned"), post(134, "Creators play Ball-Aqua"),
           post(95, "Workshop and credits"), post(94, "Dandelions and the Shatter level"), post(103, "Picking a networking library")],
  ),
  dict(
    slug="whomers-ate-my-lawn", theme="t-whom", name="Whomers Ate My Lawn!", logo="logo.jpg", shots=6,
    team=[M("stcost", "Code, art, game design")],
    status="Out now",
    tagline="A lawn of tiny pets",
    desc="Grow a colony of tiny pixel creatures from a single egg. Dig, restore the lawn, and watch what happens.",
    lead="Grow a colony of tiny pixel creatures from a single egg. Dig up the lawn or grow it back, move food around, and watch the little ecosystem take off.",
    buttons=[("Buy on Steam", STEAM(3600250)), ("Discord", DISCORD)],
    trailer=(STEAM(3600250), "The trailer"),
    features=[
      ("Start small", "One egg. Food turns into bushes, Whomers lay eggs, and the lawn changes wherever you dig."),
      ("Meet them", "Whomers dig, eat and multiply. Predators hunt the eggs. Golems eat rocks."),
      ("Simple controls", "Click to dig or drag things, right-click to grow the lawn back. Pause whenever you like."),
      ("Your way", "A calm colony, or total lawn chaos."),
    ],
    says=[(["Inspired by RimWorld, I wanted my own little colony to watch. Tiny creatures dig up the lawn, you play God, grow carrots, and help them multiply."], "StCost")],
    facts=[("Status", "Out now"), ("Players", "Solo"), ("Platform", "Windows, Steam")],
    tags=["Life Sim", "Sandbox", "Colony Sim", "Idler", "God Game", "Relaxing", "Pixel Graphics", "Cute"],
    links=[("Play", [("Steam", STEAM(3600250), ""), ("Discord", DISCORD, "")])],
  ),
  dict(
    slug="rising-bonevr", theme="t-bone", name="RISING BONEvR", bg="bg.jpg", shots=11,
    team=[M("stcost", "Code, game design"), M("sttaya", "3D models")],
    status="Free VR demo",
    tagline="A physics climb out of hell",
    desc="A physics VR climb out of hell, with arms and no legs.",
    lead="You wake up at the bottom of hell. Climb out, one circle at a time, with your arms. You have no legs.",
    buttons=[("Get the demo on Steam", STEAM(1775350))],
    trailer=(STEAM(1775350), "The trailer"),
    features=[
      ("Everything moves", "Grab, push and break things. A locked door? Find the key, smash the lock, or climb through a window."),
      ("Circles of hell", "Every circle is a level. Find secrets, odd little stories and things to collect."),
      ("Who were you?", "You don't remember. The higher you climb, the more you find out."),
    ],
    says=[(["Making VR physics like BONEWORKS was hard, and I learned a lot of math. The physics is clunky, but climbing was fun when it worked.",
            "My first real game. StTaya made her first 3D models for it. One day we'll come back to it."], "StCost")],
    facts=[("Status", "Free demo"), ("Players", "Solo"), ("Platform", "SteamVR")],
    tags=["VR", "Physics", "Puzzle Platformer", "Climbing", "Dark Humor", "Surreal"],
    links=[("Play", [("Steam", STEAM(1775350), "Free demo"), ("Discord", DISCORD, "")])],
    posts=[post(34, "How COLLAPSE MACHINE came to be, with RISING BONEvR on the way")],
  ),
  dict(
    slug="total-overdose-together", theme="t-tot", name="Total Overdose Together", logo="logo.png", shots=8,
    team=[M("stcost", "Reverse engineering, netcode")],
    status="Mod · free",
    tagline="Co-op for Total Overdose",
    desc="Play Total Overdose together with a friend.",
    lead="Play the whole of Total Overdose with a friend. You see each other in the game, fight the same enemies, drive the same cars and go through the missions together.",
    buttons=[("Discord", DISCORD)],
    release=("StCost/total-overdose-together", "TotalOverdoseTogether.zip"),
    features=[
      ("Side by side", "Your friend is right there in your game, running and shooting with you."),
      ("Same missions", "When one of you starts a cutscene or a new goal, it starts for both."),
      ("Ride along", "Get in your friend's car and ride as a passenger."),
      ("Together to the end", "Go down together, start again together. Skip a cutscene when you both want to."),
    ],
    facts=[("Players", "Two, over a home network"), ("Game", "Total Overdose, GOG version")],
    links=[("Follow", [("Discord", DISCORD, ""), ("YouTube", "https://www.youtube.com/@DreamingSaints", "")]),
           ("Also by us", [("NFS Most Wanted Together", URL["mwt"], "Co-op for NFS Most Wanted")])],
  ),
  dict(
    slug="dishonored-together", theme="t-dh", name="Dishonored Together", bg="bg.jpg", shots=4,
    team=[M("stcost", "Reverse engineering, netcode")],
    status="Mod · closed alpha",
    tagline="Co-op for Dishonored",
    desc="Two-player online co-op mod for Dishonored: Definitive Edition, in closed alpha testing.",
    lead="Online co-op for two players in Dishonored: Definitive Edition. The host plays the story and the second player joins as a second Corvo. The mod is in closed alpha testing and there is no public download yet.",
    buttons=[("Discord", DISCORD)],
    features_title="What is shared",
    features=[
      ("See each other", "Your partner is in your game as a second Corvo, with a marker."),
      ("Story", "Level changes and the host's loads bring both players. Objectives and many mission events are shared."),
      ("World", "Kills, knockouts, carried bodies, pickups, doors and alarms are shared."),
      ("Bend Time", "Bend Time slows both players."),
    ],
    extra=[
      ("Install", ul(["Close the game.",
                      "Copy the mod files into the game's Binaries\\Win32 folder, next to Dishonored.exe.",
                      "Start DisTogether.exe instead of the game, every time."])),
      ("Play together", ul(["Host: start DisTogether.exe, choose Host a game, then start or continue a campaign.",
                            "Join: start DisTogether.exe, choose Join a game, type the host's address and choose Start co-op.",
                            "The joining player stays on the main menu until brought into the host's level. Joining or changing level takes from a few seconds to a few minutes."])),
      ("When to join", ul(["From Coldridge Prison, the first mission, starting in the cell.",
                           "The opening at Dunwall Tower is not tested in co-op."])),
      ("Alpha testing", ul(["So far tested as two copies on one PC, mostly by scripted runs. No full playthrough by two people yet.",
                            "Some scripted moments are separate for each player.",
                            "Rare crashes and stuck states have been seen.",
                            "The mod uses save slot 40. Other saves are not changed."])),
    ],
    facts=[("Status", "Closed alpha"), ("Players", "Two, each with their own copy of the game"), ("Game", "Dishonored: Definitive Edition, GOG version (tested with build 334700)"),
           ("System", "Windows"), ("Connection", "Same network or a virtual network such as Hamachi, or the host forwards UDP port 47625"),
           ("Mod build", "The same on both PCs")],
    links=[("Follow", [("Discord", DISCORD, ""), ("YouTube", "https://www.youtube.com/@DreamingSaints", "")]),
           ("Also by us", [("Total Overdose Together", URL["total-overdose-together"], "Co-op for Total Overdose"),
                           ("NFS Most Wanted Together", URL["mwt"], "Co-op for NFS Most Wanted")])],
  ),
]


# ---------------- team page ----------------
NO_AI = [  # the pages carry no mentions of AI tools' agents
    ("AI code editor used to write and ship the games and this site.", "Code editor."),
    (" Extra plus is the agent with a large number of models that always helps bring an idea to life.", ""),
    (" Made in 1 month with MonoGame in C#.", " Made in 1 month."),   # no tools named on the site
]
OLD_BLOG = ("https://dreamingsaints.github.io/blog/", BLOG)
GAME_PAGES = {"2980830": URL["collapse-machine"], "4967660": URL["ball-aqua"], "3600250": URL["whomers-ate-my-lawn"], "1775350": URL["rising-bonevr"]}


def clean(s):
    s = s or ""
    for a, b in NO_AI:
        s = s.replace(a, b)
    return s.replace(*OLD_BLOG)


def our_page(url):
    m = re.search(r"store\.steampowered\.com/app/(\d+)", url or "")
    return GAME_PAGES.get(m.group(1)) if m else None


def inline(parts):
    out = ""
    for p in parts:
        if isinstance(p, str):
            out += E(p)
            continue
        url = clean(p.get("url", ""))
        if url.startswith("#"):   # another member of the team: their own page
            out += f'<a href="/team/{E(url[1:])}/">{E(p["label"])}</a>'
            continue
        url = our_page(url) or url
        tip = clean(p.get("says") or p.get("desc") or "")
        out += f'<a href="{E(url)}"{f' data-tip="{E(tip)}"' if tip else ""}>{E(p["label"])}</a>'
    return out


SWATCH = {"orange": "#ff8000", "tiffany": "#0abab5", "black": "#000", "purple": "#8e44ad", "ultramarine": "#120a8f"}


_IM = os.path.join(HERE, "team_images.json")
LOCAL = json.load(open(_IM, encoding="utf-8")) if os.path.exists(_IM) else {}


def local(u):
    """the copy in media/team when there is one"""
    return "/media/team/" + LOCAL[u] if u in LOCAL else u   # root path: works from /team/ and /team/<id>/


def studio_notes():
    return {(our_page(x.get("url")) or x.get("url")): (clean(x["says"]), "StCost") for x in TEAM["studio"] if isinstance(x, dict) and x.get("says")}


STUDIO_NOTES = studio_notes()


def top_src(t):
    """Steam games: the wide header, logo uncropped"""
    art = t.get("art") or ""
    return art if "steamstatic" in art and "/apps/" in art else (t.get("img") or art)


def is_icon(src):
    return any(k in src for k in ("simpleicons", "favicon", ".ico", "logo", ".svg"))


def pick(it, who):
    """a favourite: just its picture; the name, and the member's own note if any, show on hover or tap"""
    url = our_page(it.get("url")) or clean(it.get("url", ""))
    src = top_src(it)
    name = it.get("title") or it["label"]
    says = clean(it.get("says", ""))
    if not says and url in STUDIO_NOTES:
        says, who = STUDIO_NOTES[url]
    icon = is_icon(src)
    note = f'<span class="say"><b>{E(who)} says</b> {E(says)}</span>' if says else ""
    cls = "pick" + (" has-note" if says else "") + (" icon" if icon else "")
    href = f' href="{E(url)}"' if url else ' tabindex="0"'   # no url (the page is gone): picture and name stay, no link
    title = f'<a href="{E(url)}">{E(name)}</a>' if url else f'<b class="nm">{E(name)}</b>'
    return (f'<li class="{cls}"><a{href}><img src="{E(local(src))}" alt="{E(name)}" loading="lazy" referrerpolicy="no-referrer"></a>'
            f'<span class="pop">{title}{note}</span></li>')


STEAM_CACHE = os.path.join(HERE, "steam_look.json")   # last good read, for builds without internet


def steam_look(p):
    """What the member has equipped on Steam right now: animated avatar, frame and background, and their still versions.
    Read from the public profile page at build time; the site loads the files straight from Steam."""
    import urllib.request
    cache = json.load(open(STEAM_CACHE, encoding="utf-8")) if os.path.exists(STEAM_CACHE) else {}
    url = next((u for u in re.findall(r'https://steamcommunity\.com/(?:id|profiles)/[^"\s/]+', json.dumps(p))), None)
    if not url:
        return cache.get(p["id"], {})
    try:
        req = urllib.request.Request(url + "/", headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"})
        h = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print("steam profile not read, using the last one:", p["id"], e)
        return cache.get(p["id"], {})
    look = {}
    i = h.find('class="playerAvatarAutoSizeInner"')
    if i >= 0:
        blk = h[i:h.find("</picture>", h.find("</picture>", i) + 1) + 10]   # the frame and the avatar
        pics = re.findall(r"<picture>(.*?)</picture>", blk, re.S)
        def two(pic):
            still = re.search(r'media="\(prefers-reduced-motion: reduce\)" srcset="([^"]+)"', pic)
            moving = re.search(r'<img (?:src|srcset)="([^"\s]+)', pic)
            return (moving.group(1) if moving else None), (still.group(1) if still else None)
        if 'profile_avatar_frame' in blk and pics:
            look["frame"], look["frame_still"] = two(pics[0])
            pics = pics[1:]
        if pics:
            look["avatar"], look["avatar_still"] = two(pics[0])
    i = h.find('class="profile_animated_background"')
    if i >= 0:
        blk = h[i:h.find("</video>", i)]
        look["bg_poster"] = (re.search(r'poster="([^"]+)"', blk) or [None, None])[1]
        look["bg"] = re.findall(r'<source src="([^"]+)" type="(video/[a-z0-9]+)"', blk)
    if look:
        cache[p["id"]] = look
        json.dump(cache, open(STEAM_CACHE, "w", encoding="utf-8", newline=chr(10)), indent=1)
    return look or cache.get(p["id"], {})


def person(p):
    who = p["name"]
    frame = f'<img class="frame" src="{E(local(p["frame"]))}" alt="" referrerpolicy="no-referrer">' if p.get("frame") else ""
    ava = f'<img src="{E(local(p["avatar"]))}" alt="{E(who)}" referrerpolicy="no-referrer">'
    look = STEAM_LOOK.get(p["id"], {})
    if look.get("avatar"):   # what they wear on Steam, loaded from Steam; the copies here are only the still fallback
        ava = (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{E(look.get("avatar_still") or local(p["avatar"]))}">'
               f'<img src="{E(look["avatar"])}" alt="{E(who)}"></picture>')
    if look.get("frame"):
        frame = (f'<picture class="frame"><source media="(prefers-reduced-motion: reduce)" srcset="{E(look.get("frame_still") or local(p["frame"]))}">'
                 f'<img src="{E(look["frame"])}" alt=""></picture>')
    roles = "".join(f"<li>{E(r)}</li>" for r in p["roles"])
    secs = {s["label"]: s for s in p["sections"]}
    tools = {i["label"] for i in secs.get("Tools", {"items": []})["items"]}
    tops = "".join(pick(t, who) for t in p["tops"] if t["label"] not in tools)
    blocks = ""
    for key in ("About", "Likes", "Coffee"):
        s = secs.get(key)
        if not s:
            continue
        notes = "".join(f"<p>{inline(n)}</p>" for n in s["notes"])
        colors = "".join(f'<span class="swatch"><i style="background:{SWATCH.get(c["swatch"], "#888")}"></i>{E(c["label"])}</span>' for c in s["colors"])
        items = f'<ul class="picks small">{"".join(pick(i, who) for i in s["items"])}</ul>' if s["items"] else ""
        blocks += f'<div class="sec" id="{slug(key)}"><h3>{E(key)}</h3>{notes}{f"<p class=colors>{colors}</p>" if colors else ""}{items}</div>'
    media = secs.get("Media")
    links = "".join(f'<a href="{E(clean(i["url"]))}">{E(i["label"])}</a>' for i in media["items"]) if media else ""
    grids = ""
    for key, title in (("Games", "Games"), ("Music", "Music"), ("Movies/series/cartoons", "Movies, series, cartoons")):
        s = secs.get(key)
        if s and s["items"]:
            grids += f'<details class="grid-sec" id="{slug(title)}"{" open" if key == "Games" else ""}><summary><h3>{E(title)}</h3></summary><ul class="picks k-{key.split("/")[0].lower()}">{"".join(pick(i, who) for i in s["items"])}</ul></details>'
    return f"""<article class="person" id="{E(p["id"])}">
  {PARTNER.get(p["id"], "")}
  <header class="who"><span class="ava">{ava}{frame}</span>
    <div><h1>{E(who)}</h1><ul class="roles">{roles}</ul>{f'<p class="links">{links}</p>' if links else ""}</div></header>
  <div class="tops" id="top-picks"><h3>Top picks</h3><ul class="picks">{tops}</ul></div>
  <div class="secs">{blocks}</div>
  {grids}
</article>"""


ICON = {  # commercial work, hobby projects, study
    "paid": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6.5v11M15 9.2c-.6-.9-1.7-1.4-3-1.4-1.8 0-3 .9-3 2.2 0 3 6 1.6 6 4.6 0 1.3-1.3 2.3-3.1 2.3-1.4 0-2.6-.6-3.2-1.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "hobby": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 8h10a4 4 0 0 1 3.9 4.8l-.9 4.3a2.2 2.2 0 0 1-3.8 1L14 15.8h-4l-2.2 2.3a2.2 2.2 0 0 1-3.8-1l-.9-4.3A4 4 0 0 1 7 8z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8 10.5v3M6.5 12h3" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="15.5" cy="11" r="1.1" fill="currentColor"/><circle cx="17.3" cy="13.2" r="1.1" fill="currentColor"/></svg>',
    "study": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 9 12 4.5 21.5 9 12 13.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M6.5 11v4.2c0 1.5 2.5 2.8 5.5 2.8s5.5-1.3 5.5-2.8V11M21.5 9v5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
}
KIND = {"paid": "Commercial", "hobby": "Hobby", "study": "Study"}

WORK = [  # newest first: (years, kind, name, details html)
    ("2024–2026", "paid", "Business lending platform",
     "<p><b>Senior Frontend Engineer</b> on a fintech platform for business loans, in a fully remote team across the US, India and Ukraine. "
     "I built and ran its web apps: the borrower application, underwriting, partner and funder portals, and an encrypted document vault. "
     "Then I moved the platform from one big React app to micro-frontends on a shared design system.</p><ul class=list>"
     "<li>The new borrower onboarding: a loan application built from backend config, with autosave, pre-filled data to verify, owners, "
     "Plaid bank linking, Persona ID checks, DocuSign, and automated recommendations after review.</li>"
     "<li>Guided in-app tours through the whole application, in English and Spanish, with styles stakeholders could switch.</li>"
     "<li>One sign-in for every product: I turned five different sign-in, SMS-code and invite screens into shared design-system components and moved each app onto them.</li>"
     "<li>The micro-frontend shell, a platform SDK and a mock backend; session handoff between the old and new portals.</li>"
     "<li>A vault where borrowers keep documents encrypted in the browser and share them with lenders by consent.</li>"
     "<li>The legacy borrower app and the underwriter tool kept running: AG Grid dashboards, SpreadJS, payment collection.</li></ul>"
     "<p class=stack>React, TypeScript, Vite, Module Federation, TanStack Query, Tailwind, Radix UI, i18next, Vitest, Playwright, AG Grid, GitHub Actions, AWS</p>"),
    ("2026", "hobby", "Total Overdose Together",
     '<p>Co-op for Total Overdose: two players in the same story, missions, enemies and cars. <a href="https://totaloverdosetogether.dreamingsaints.com/">Site</a></p>'),
    ("2026", "hobby", "NFS Most Wanted Together",
     '<p>A co-op career mod for Need for Speed: Most Wanted (2005): free roam, races, Blacklist rivals and police chases with friends. <a href="https://mostwantedtogether.dreamingsaints.com/">Site</a></p>'),
    ("2026", "hobby", "Ball-Aqua",
     '<p>A tropical ball-rolling platformer with online co-op and a level editor. Free demo on Steam. <a href="https://ballaqua.dreamingsaints.com/">Site</a></p>'),
    ("2025", "hobby", "Whomers Ate My Lawn!",
     '<p>A small colony sim, made in a month. Out on Steam. <a href="https://whomers.dreamingsaints.com/">Site</a></p>'),
    ("2024", "paid", "Insurance arbitration",
     "<p>Sign-in, organisations and users, signed offers and responses, CI/CD and linting rules.</p>"
     "<p class=stack>Next.js, TypeScript, Tailwind, shadcn, NextAuth, Zustand</p>"),
    ("2022", "paid", "Restaurant point of sale",
     "<p>Tablet orders, payments, customer lookup and custom orders.</p><p class=stack>React, TypeScript, Material UI, Redux</p>"),
    ("2022", "paid", "Task manager with rewards",
     "<p>Built from scratch: auth, organisations, teams, invites, CI/CD. Each ticket could pay money, time off or a gift.</p>"
     "<p class=stack>React, TypeScript, Stripe, Plaid, Vercel</p>"),
    ("2021–now", "hobby", "COLLAPSE MACHINE",
     '<p>Our main game: co-op first-person, on the planet Emporia. A new version is in closed alpha. <a href="https://collapsemachine.dreamingsaints.com/">Site</a></p>'),
    ("2021", "hobby", "RISING BONEvR",
     '<p>A physics VR climb out of hell. My first proper game; free demo on Steam. <a href="https://bonevr.dreamingsaints.com/">Site</a></p>'),
    ("2021", "paid", "Atlassian gadgets",
     "<p>Task-time analytics widgets: more filters, fewer clicks, clearer errors.</p><p class=stack>Atlaskit, React, Redux, VictoryCharts, TypeScript</p>"),
    ("2021", "paid", "Factory CRM",
     "<p>A large system of microservices: bugs across service boundaries, docs, internal libraries, a broken PWA, old packages, performance.</p>"
     "<p class=stack>React, Redux, Recoil, Material UI</p>"),
    ("2020", "paid", "Car rental service",
     "<p>UI and UX, maps, tables, charts, an offer cart, unit tests.</p><p class=stack>React, TypeScript, Redux, Tailwind, Leaflet, Jest</p>"),
    ("2020", "paid", "IVF report API",
     "<p>JSON in, PDF out: charts, tables, images, validation and tests.</p><p class=stack>React-pdf, Node, Express, serverless</p>"),
    ("2020", "hobby", "TRP: Text Role Play",
     '<p>A text adventure engine with inventory, perks and stats on a Fallout tabletop ruleset. <a href="https://stcost.github.io/text-roleplay">Play it</a></p>'),
    ("2020", "study", "Bachelor, Software Engineering",
     "<p>C++ terminal games, then FiveM role-play, then React. Most of the useful work was self-taught.</p>"),
    ("2019", "paid", "Analytics widget kit",
     "<p>An npm package of reusable charts: bug fixes, new chart types, smaller bundle, Redux cleanup.</p><p class=stack>React, BizCharts, Ant Design</p>"),
    ("2019", "paid", "Hotel staff UI",
     "<p>From Figma to a working app: reservations, rooms, guests.</p><p class=stack>React, SASS</p>"),
    ("2018", "paid", "Dental clinic admin",
     "<p>A CRM for clients, doctors and appointments, with a tooth-shaped checkbox grid so a doctor can mark which tooth had work.</p>"
     "<p class=stack>React, MobX, TypeScript, Ant Design, GraphQL</p>"),
    ("2018", "paid", "Stripe payments",
     "<p>A one-day job: token, customer, charge, deployed on the client's machine over a shared screen.</p>"),
    ("2018", "hobby", "Lifeinvader",
     '<p>A social network for a GTA 5 role-play server. The server is gone.</p>'),
    ("2016–2018", "hobby", "Mad Max survival server",
     "<p>A Mad Max survival mode for a FiveM role-play server: loot reset every week, cars and tuning saved on the server, a full server most evenings.</p>"),
    ("2016", "hobby", "First games",
     "<p>C++ terminal racing games at university, and a Hotline Miami-like prototype.</p>"),
]


def work_row(years, kind, name, details):
    return (f'<li><details class="job {kind}" id="{slug(name)}"><summary><span class="kind" data-tip="{KIND[kind]}">{ICON[kind]}</span>'
            f'<span class="yrs">{E(years)}</span><span class="nm">{E(name)}</span></summary><div class="job-body">{details}</div></details></li>')


PORTFOLIO = f"""<details class="person extra work" id="work" open>
  <summary><h2>Other work</h2><span class="hint">Hired web work and our own projects, newest first</span></summary>
  <p class="muted">StCost's day job is hired web work; today he is a team lead at <a href="https://theevenstar.net">The Evenstar</a>, a web agency. The games are Dreaming Saints, paid from his own wallet.</p>
  <p class="legend"><span class="paid">{ICON["paid"]} Commercial</span><span class="hobby">{ICON["hobby"]} Hobby</span><span class="study">{ICON["study"]} Study</span></p>
  <ol class="timeline">{"".join(work_row(*w) for w in WORK)}</ol>
  <p class="links"><a href="{blog_url(125)}">Detailed blog post</a><a href="https://github.com/StCost">GitHub</a><a href="https://www.linkedin.com/in/stcost/">LinkedIn</a><a href="https://www.upwork.com/freelancers/~016cc48cc2ef9a2774">Upwork</a></p>
</details>"""


def card(p):
    """short card on /team/: face, name, roles, top picks; the whole card opens the member's own page"""
    frame = f'<img class="frame" src="{E(local(p["frame"]))}" alt="">' if p.get("frame") else ""
    roles = "".join(f"<li>{E(r)}</li>" for r in p["roles"])
    tools = {i["label"] for s in p["sections"] if s["label"] == "Tools" for i in s["items"]}
    tops = "".join(f'<li{" class=icon" if is_icon(top_src(t)) else ""}><img src="{E(local(top_src(t)))}" alt="{E(t.get("title") or t["label"])}" loading="lazy"></li>' for t in p["tops"] if t["label"] not in tools)
    return (f'<a class="member" href="/team/{E(p["id"])}/"><span class="ava"><img src="{E(local(p["avatar"]))}" alt="">{frame}</span>'
            f'<span class="m-body"><b>{E(p["name"])}</b><ul class="roles">{roles}</ul><ul class="m-tops">{tops}</ul>'
            f'<span class="more">Open page →</span></span></a>')


TEAM_REDIRECT = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Team · Dreaming Saints</title>
<link rel="canonical" href="https://dreamingsaints.com/#team"><meta http-equiv="refresh" content="0; url=/#team">
<script>location.replace("/#team")</script></head>
<body><p><a href="/#team">The team is on the home page.</a></p></body></html>
"""

# the engaged couple: each page carries a bar that links to the other
PARTNER = {
    "stcost": '<a class="partner" href="/team/sttaya/"><span class="rings" aria-hidden="true"></span><span>Engaged to</span>'
              '<img src="/media/team/afa2d758296a.jpg" alt=""><b>StTaya</b></a>',
    "sttaya": '<a class="partner" href="/team/stcost/"><span class="rings" aria-hidden="true"></span><span>Engaged to</span>'
              '<img src="/media/team/6cc36612457e.jpg" alt=""><b>StCost</b></a>',
}


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def bgvideo(pid):
    """The Steam profile background as Steam shows it: at its own size, centred at the top, scrolling with the page."""
    look = STEAM_LOOK.get(pid, {})
    if not look.get("bg"):
        return ""
    src = "".join(f'<source src="{E(u)}" type="{t}">' for u, t in look["bg"])
    poster = E(look.get("bg_poster") or f"/media/team/bg-{pid}.jpg")
    return (f'<div class="steambg" aria-hidden="true" style="background-image:url({poster})">'
            f'<video autoplay muted loop playsinline poster="{poster}">{src}</video></div>')


def member_page(pid):
    p = PEOPLE[pid]
    others = "".join(card(o) for k, o in PEOPLE.items() if k != pid)
    th = theme_of(pid)
    out = [head(f'{p["name"]} · Dreaming Saints', f'{description_of(p, pid)} Dreaming Saints.', th, 2, og_image=f"https://dreamingsaints.com/media/team/og-{pid}.png", canon=f"https://dreamingsaints.com/team/{pid}/"),
           f'<body class="t-team {th}{" has-steambg" if STEAM_LOOK.get(pid, {}).get("bg") else ""}">', bgvideo(pid), bar(), "<main>",
           '<section class="block first"><div class="wrap">',
           person(p), PORTFOLIO if pid == "stcost" else "",
           f'<h2 class="also" id="team">Also in the team</h2><div class="members two">{others}</div>',
           "</div></section>", "</main>", foot(), '<script src="/pages.js" defer></script>', '<script src="/anchors.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


# each game site gets its own cursor pair (drawn in media/cursors; CM2D uses the game's own)
CURSOR_FILES = {th: (f"media/cursors/{n}.{x}", f"media/cursors/{n}-pt.{x}") for th, n, x in (
    ("t-aqua", "aqua", "svg"), ("t-cm", "cm", "svg"), ("t-cm2d", "cm2d", "png"),
    ("t-bone", "bone", "svg"), ("t-tot", "tot", "svg"), ("t-whom", "whom", "svg"), ("t-dh", "dh", "svg"))}
SHARED = ("pages.css", "pages.js", "anchors.js", "media/mark-64.png", "media/fonts/LICENSES.txt")
# the heading fonts in pages.css: each theme loads at most one of them, so its site gets only that file
THEME_FONTS = {"t-cm": "3270", "t-cm2d": "3270", "t-aqua": "museo", "t-bone": "liberation"}
for g in GAMES:   # each game is its own site: its repo gets the page, the shared css/js, fonts and a CNAME;
                  # its pictures live in that repo (media/p/<slug>)
    s, d = g["slug"], REPO[g["slug"]]
    if s == "collapse-machine-2d":   # that site and its repo are private and hidden (user, 29 Dec): never write it
        continue
    os.makedirs(d, exist_ok=True)
    # collapsemachine2d.dreamingsaints.com/wiki/ is the CM2D wiki, written by the game repo's wiki-gen/generate.py.
    # This script only writes the files named here and never deletes anything: never touch wiki/.
    if s != "collapse-machine":   # that page is written by hand in its repo (the new game, with its changelog/)
        write(os.path.join(d, "index.html"), game_page(g))
    write(os.path.join(d, "CNAME"), f"{SUB[s]}.dreamingsaints.com\n")
    own = tuple(f"media/fonts/{f}-latin.woff2" for f in [THEME_FONTS.get(g["theme"])] if f)
    for f in SHARED + own + CURSOR_FILES[g["theme"]] + tuple(f"media/fonts/{f}.woff2" for f in SELF_FONTS.get(g["theme"], ())):
        assert not f.startswith("wiki/"), "wiki/ belongs to the game's wiki generator"
        os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, f), os.path.join(d, f))
    print("wrote", d)
os.makedirs(os.path.join(ROOT, "team"), exist_ok=True)
write(os.path.join(ROOT, "team", "index.html"), TEAM_REDIRECT)
STEAM_LOOK = {pid: steam_look(p) for pid, p in PEOPLE.items()}
for pid in PEOPLE:
    os.makedirs(os.path.join(ROOT, "team", pid), exist_ok=True)
    write(os.path.join(ROOT, "team", pid, "index.html"), member_page(pid))
print("wrote team")
runpy.run_path(os.path.join(ROOT, "tools", "inline_css.py"))   # the home page carries styles.css inline
