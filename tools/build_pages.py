# Builds the game sites (one repo each, see REPO and SUB) and the team page (team/index.html).
#   python tools/build_pages.py
# Words come from the Steam pages and the old blog; team data from tools/team.json (tools/team_from_blog.py).
import html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BLOG = "https://blog.dreamingsaints.com/"
DISCORD = "https://discord.com/invite/xQwWSFDC8Y"
E = lambda s: html.escape(str(s), quote=True)

SUB = {  # page slug -> its own site (own repo, own subdomain), like mwt.dreamingsaints.com
    "collapse-machine": "cm", "collapse-machine-2d": "cm2d", "ball-aqua": "ballaqua",
    "whomers-ate-my-lawn": "whomers", "rising-bonevr": "bonevr", "total-overdose-together": "tot",
}
URL = {s: f"https://{d}.dreamingsaints.com/" for s, d in SUB.items()}
URL.update({"mwt": "https://mwt.dreamingsaints.com/", "team": "https://dreamingsaints.com/team/", "home": "https://dreamingsaints.com/"})
REPO = {s: f"C:/Users/taisi/dev/{s}-site" for s in SUB}   # GitHub: StCost/<slug>-site
NAV = [(l, URL[s], s) for l, s in (
    ("NFS MW Together", "mwt"), ("COLLAPSE MACHINE 2D", "collapse-machine-2d"), ("Ball-Aqua", "ball-aqua"),
    ("Total Overdose Together", "total-overdose-together"), ("Whomers", "whomers-ate-my-lawn"),
    ("COLLAPSE MACHINE", "collapse-machine"), ("RISING BONEvR", "rising-bonevr"), ("Team", "team"))]

FONTS = {
    "t-cm": "family=Sora:wght@400;600",
    "t-cm2d": "family=Sora:wght@400;600",
    "t-aqua": "family=Nunito:wght@400;600;700&family=Sora:wght@400;600",
    "t-whom": "family=Pixelify+Sans:wght@500;700&family=Sora:wght@300;400;600",
    "t-bone": "family=Sora:wght@400;600",
    "t-tot": "family=Anton&family=Barlow:wght@400;600;700",
    "t-team": "family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Sora:wght@300;400;600",
}


def post(n, title):
    """a link to an old blog post by its number, via the blog's own slug list"""
    return (n, title, BLOG + SLUGS[n] + "/")


SLUGS = {}  # filled from the live sitemap copy kept next to this script
_sm = os.path.join(os.path.dirname(__file__), "blog_slugs.txt")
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


def head(title, desc, theme, depth=1):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{E(title)}</title>
  <meta name="description" content="{E(desc)}">
  <link rel="icon" href="{up}media/mark-64.png" type="image/png">
  <meta property="og:title" content="{E(title)}">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:type" content="website">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?{FONTS[theme]}&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{up}pages.css">
</head>"""


def bar(slug):
    nav = "".join(f'<a href="{E(h)}"{" aria-current=page" if s == slug else ""}>{E(l)}</a>' for l, h, s in NAV)
    return f'<header class="bar"><div class="wrap"><a class="home" href="https://dreamingsaints.com/">Dreaming Saints</a><nav aria-label="Projects">{nav}</nav></div></header>'


def foot():
    return ('<footer class="foot"><div class="wrap"><span>Dreaming Saints · independent game studio</span>'
            f'<span><a href="https://dreamingsaints.com/">Home</a> · <a href="https://dreamingsaints.com/team/">Team</a> · <a href="{BLOG}">Blog</a> · '
            f'<a href="{DISCORD}">Discord</a> · <a href="mailto:dreamingsaints@gmail.com">dreamingsaints@gmail.com</a></span></div></footer>')


def section(title, inner, sid=None):
    return f'<section class="block"{f" id={sid}" if sid else ""}><div class="wrap"><h2>{E(title)}</h2>{inner}</div></section>'


def game_page(g):
    s = g["slug"]
    out = [head(f'{g["name"]} · Dreaming Saints', g["desc"], g["theme"], 0), f'<body class="{g["theme"]}">', bar(s), "<main>"]
    # hero
    bg = f'<img class="bgimg" src="media/p/{s}/{g["bg"]}" alt="" fetchpriority="high">' if g.get("bg") else ""
    if g.get("logo"):
        title = f'<h1><img class="logo" src="media/p/{s}/{g["logo"]}" alt="{E(g["name"])}"></h1>'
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
    out.append(section(g.get("features_title", "The game"), f'<div class="cols">{feats}</div>'))
    # screenshots
    shots = "".join(f'<a href="media/p/{s}/{i:02d}.jpg"><img src="media/p/{s}/{i:02d}-s.jpg" alt="{E(g["name"])} screenshot {i}" loading="lazy" width="560" height="315"></a>'
                    for i in range(1, g["shots"] + 1))
    out.append(section("Screenshots", f'<div class="gallery">{shots}</div>'))
    # developer's words
    if g.get("says"):
        q = "".join(f'<blockquote class="says">{"".join(f"<p>{p}</p>" for p in paras)}<cite>{cite}</cite></blockquote>' for paras, cite in g["says"])
        out.append(section(g.get("says_title", "From the developer"), q))
    for t, inner in g.get("extra", []):
        out.append(section(t, inner))
    # more videos
    if g.get("videos"):
        v = "".join(f'<div class="vid">{yt(i, t)}<p>{t}</p></div>' for i, t in g["videos"])
        out.append(section(g.get("videos_title", "Videos"), f'<div class="vids">{v}</div>'))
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
        out.append(section("From the dev log", f'<ul class="posts">{lis}</ul>'))
    out += ["</main>", foot(), '<script src="pages.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


def ul(items):
    return '<ul class="list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


STEAM = lambda a: f"https://store.steampowered.com/app/{a}/"
SOLIDOS = "https://stcost.github.io/SolidOS/"

GAMES = [
  dict(
    slug="collapse-machine", theme="t-cm", name="COLLAPSE MACHINE", logo="logo.jpg", bg="03.jpg", shots=10,
    status="In development",
    tagline="Tesla-punk co-op open-world immersive sim",
    desc="Scavenge, raid and survive a super-magnetic wasteland with friends.",
    lead="Scavenge, raid and survive a super-magnetic wasteland with friends. Hoard tesla-punk tech, dig through the ground, and live in a truck you can walk around inside while someone drives.",
    buttons=[("Wishlist on Steam", STEAM(2980830)), ("Discord", DISCORD), ("Try the terminal OS", SOLIDOS)],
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
      ("Emporia", '<div class="cols"><div class="panel"><h3 class="h">How it should feel</h3>' + ul([
          "Old, familiar things, rebuilt to run on electricity.",
          "Things you wear or decorate with never run out. What you find is yours.",
          "Guns, medicine and gadgets wear out. Then you find new ones.",
          "The surface is almost safe. Underground is creepy. The sky belongs to the rich.",
          "Every vehicle has a weak spot. Hit it and the doors open.",
          "As little UI as possible. Fun over realism."]) +
        '</div><div class="panel"><h3 class="h">Who lives there</h3>' + ul([
          "<b>ORDER Industries</b>: androids and drones. “We extract light from dead stars.”",
          "<b>MORPHA Organics</b>: people grown in gene farms. “We grow humanity from seed.”",
          "<b>Ratkind</b>: rat people left behind by the labs. “Forgotten, never broken.”",
          "<b>XENOFLORA</b>: the planet itself. “This planet remembers. And it will resist.”"]) +
        f'<p class="muted" style="margin-top:12px">More in <a href="{BLOG}{SLUGS[2]}/">the lore post</a> and <a href="{BLOG}{SLUGS[135]}/">the factions</a>.</p></div></div>'),
      ("Inspired by", '<div class="panel">' + ul([
          "HELLDIVERS 2 for how it moves", "Mad Max and The Long Drive for the long drives",
          "BONEWORKS for doing things your own way", "Fallout and Skyrim for picking up everything",
          "Subnautica for a world that fights back", "Half-Life for never leaving the story",
          "Valheim, Kenshi, NieR: Automata, Generation Zero and more"]) +
        f'<p class="muted" style="margin-top:12px"><a href="{BLOG}{SLUGS[46]}/">COLLAPSE MACHINE is sci-fi Valheim</a></p></div>'),
      ("Terminal OS and arcade", '<div class="cols"><div class="panel feat"><h3>A computer inside the game</h3><p>The menu is a little operating system with windows you drag around. '
        f'It runs in your browser too: <a href="{SOLIDOS}">open SolidOS</a>.</p></div>'
        '<div class="panel feat"><h3>Arcade games inside it</h3><p>Small games to play on the terminal, from space golf to an endless desert runner. '
        f'<a href="{SOLIDOS}?lang=english&amp;window=extras-games&amp;tab=games">Play them in the browser</a>.</p></div></div>'),
    ],
    videos=[("6j_ddb_y47g", "The ocean"), ("f9CM3gjkVMU", "The terminal OS"),
            ("3rK4aWTH0Lg", "Instant photo camera"), ("lI7sCN67doQ", "Trading terminal"), ("LQNONMtrfws", "Trading terminal in action"),
            ("BJaX3iLt5tM", "Camera and mini-games"), ("3ENWSask_q8", "The art"), ("AkrXeSzrQGI", "Menu and loading"),
            ("N-zCMAecTI0", "Waving grass"), ("gg-_3pMDA0I", "Waving mushrooms"), ("n0jKxL-CHQ4", "Lizards"),
            ("OJYigNQ8fgo", "Last Run"), ("ts_cCcOBKy4", "Sector Vector"), ("lZTQsbYYfBE", "Orbital Golf"), ("b8-Iu6Ji45U", "Space Leap"),
            ("p41EqVfEB1o", "Airbot"), ("pNqxOkKFNx0", "Hackout"), ("_b0kXaegaKI", "Deep Collapse"), ("Jfl0jrlC9B8", "Cargo Convoy")],
    facts=[("Status", "In development"), ("Players", "Solo or co-op"), ("Platform", "Windows, Steam"), ("Made with", "Unity, FMOD")],
    tags=["Open World", "Co-op", "PvE", "First-Person", "Shooter", "Sandbox", "Exploration", "Physics", "Atmospheric", "Stylized"],
    links=[
      ("Play and follow", [("Steam", STEAM(2980830), "Wishlist"), ("Discord", DISCORD, "Chat and playtests"),
                           ("SolidOS", SOLIDOS, "The game's terminal in your browser"), ("What's in the game", SOLIDOS + "?window=changelog-content", "")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@COLLAPSEMACHINE", ""), ("Reddit", "https://www.reddit.com/r/COLLAPSEMACHINE", ""),
                    ("Instagram", "https://www.instagram.com/collapsemachine", ""), ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", ""),
                    ("Unity forum", "https://discussions.unity.com/t/collapse-machine-a-tesla-punk-co-op-open-world-imm-sim-sci-fi-sandbox/1586558/5", "")]),
      ("Sound", [("Cargo Convoy", "https://soundcloud.com/stgrikus/cargo-convoy", "Soundtrack by StGrikus"),
                 ("Sector Vector", "https://www.youtube.com/shorts/KNygG5mx61U", "Demo track"),
                 ("Recording the flare gun", "https://youtube.com/shorts/epDMlQNBiwY", ""),
                 ("The truck's sound", "https://youtube.com/shorts/KolYhVTUels", "From a real gearbox and electric motor"),
                 ("Menu sounds", "https://www.youtube.com/watch?v=xhwgQ1_FMSQ", "Finger flicks and coins")]),
    ],
    posts=[post(34, "How COLLAPSE MACHINE came to be"), post(2, "Lore and world"), post(135, "Factions"),
           post(53, "Gameplay inspirations"), post(46, "COLLAPSE MACHINE is sci-fi Valheim"),
           ("·", "Inter-Galactic Mass-Transit manual", BLOG + SLUGS["transit"] + "/"),
           post(5, "Networked physics objects"), post(7, "Inventory icons on the fly"), post(9, "Spawning characters"),
           post(10, "The lightning barrel"), post(51, "Wheel trails"), post(103, "Mirror vs other Unity networking"),
           post(63, "From the sound designer")],
  ),
  dict(
    slug="collapse-machine-2d", theme="t-cm2d", name="COLLAPSE MACHINE 2D", logo="logo.jpg", bg="bg.jpg", shots=6,
    status="In development",
    tagline="Co-op top-down convoy shooter",
    desc="Lead an armed convoy across worn-out alien planets with friends.",
    lead="Lead an armed convoy across worn-out alien planets, looking for loot, tech, power, or a way out. Built on our own engine.",
    buttons=[("Wishlist on Steam", STEAM(5448880)), ("Wiki", "https://wiki.dreamingsaints.com/"), ("Discord", DISCORD)],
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
    facts=[("Status", "In development"), ("Players", "Solo or co-op"), ("Platform", "Windows, Steam"), ("Made with", "Our own engine")],
    tags=["Top-Down Shooter", "Vehicular Combat", "Pixel Graphics", "Co-op", "Post-apocalyptic", "PvE", "Sci-fi"],
    links=[
      ("Play and follow", [("Steam", STEAM(5448880), "Wishlist"), ("Wiki", "https://wiki.dreamingsaints.com/", ""), ("Discord", DISCORD, "")]),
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
    extra=[
      ("Seen by creators", '<div class="vids">' + "".join(f'<div class="vid">{yt(i, t)}<p>{t}</p></div>' for i, t in [
          ("ThKXZ1FEke0", "BVGamesCenter"), ("1fePJ59Xjzw", "chichuki"),
          ("FSZhA-9uikU", "cozy clicks"), ("GakylbZL30c", "ЮНІОРСЬКА ІГРОВА КІМНАТА"),
          ("v4TZpe-XU5g", "miraduel. plays the main theme")]) + "</div>"),
    ],
    videos=[("GnVwJm3G59s", "Adventure"), ("KWeKCYlN3Mo", "Spin Dash"),
            ("TtqNIkhEeYQ", "Party Race"), ("q2tGz_MaAeg", "The balls"), ("GJ-0QLbm35E", "Then and now"),
            ("s6cNTiVqtdE", "Shortcuts"), ("T9NxPA8DNJE", "Demo launch"), ("-A4j29srJRw", "Rolling on glass"),
            ("hcLn9CkAoVE", "The impossible jump"), ("Ldg7MMFYDAQ", "Stunts"), ("yDYauhWg0bw", "Boosting together")],
    facts=[("Status", "Free demo out now"), ("Players", "Solo or online co-op"), ("Platform", "Windows, Steam"), ("Made with", "Unity")],
    tags=["3D Platformer", "Physics", "Online Co-Op", "Racing", "Level Editor", "Precision Platformer", "Collectathon", "Colorful", "Cute", "Party Game"],
    links=[
      ("Play", [("Free demo", STEAM(5011940), "Steam"), ("Full game", STEAM(4967660), "Wishlist on Steam"), ("Discord", DISCORD, "Playtests"),
                ("Press kit", BLOG + SLUGS[96] + "/", "Trailer, screenshots, logos")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@DreamingSaints", ""), ("TikTok", "https://www.tiktok.com/@dreamingsaints", ""),
                    ("X", "https://x.com/DreamingSaints", ""), ("Instagram", "https://www.instagram.com/ball.aqua/", ""),
                    ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", ""),
                    ("Unity forum", "https://discussions.unity.com/t/ball-aqua-multiplayer-tropical-ball-rolling-platforming/1734009", "")]),
      ("Music", [("Digital Serenity", "https://soundcloud.com/stgrikus/digital-serenity", "By StGrikus"),
                 ("Alezya – Dream Island", "https://www.youtube.com/watch?v=3R6beuJQkxM", "Where it started")]),
    ],
    posts=[post(101, "What Ball-Aqua is"), post(96, "Press kit"), post(118, "Then and now"),
           post(110, "Kind reviews"), post(111, "Hard reviews and what we learned"), post(134, "Creators play Ball-Aqua"),
           post(95, "Workshop and credits"), post(94, "Dandelions and the Shatter level"), post(103, "Mirror vs other Unity networking")],
  ),
  dict(
    slug="whomers-ate-my-lawn", theme="t-whom", name="Whomers Ate My Lawn!", logo="logo.jpg", shots=6,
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
    facts=[("Status", "Out now"), ("Players", "Solo"), ("Platform", "Windows, Steam"), ("Made with", "MonoGame, C#")],
    tags=["Life Sim", "Sandbox", "Colony Sim", "Idler", "God Game", "Relaxing", "Pixel Graphics", "Cute"],
    links=[("Play", [("Steam", STEAM(3600250), ""), ("Discord", DISCORD, "")])],
  ),
  dict(
    slug="rising-bonevr", theme="t-bone", name="RISING BONEvR", bg="bg.jpg", shots=11,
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
            "My first real C# game. StTaya made her first 3D models for it. One day we'll come back to it."], "StCost")],
    facts=[("Status", "Free demo"), ("Players", "Solo"), ("Platform", "SteamVR"), ("Made with", "Unity")],
    tags=["VR", "Physics", "Puzzle Platformer", "Climbing", "Dark Humor", "Surreal"],
    links=[("Play", [("Steam", STEAM(1775350), "Free demo"), ("Discord", DISCORD, "")])],
    posts=[post(34, "How COLLAPSE MACHINE came to be, with RISING BONEvR on the way")],
  ),
  dict(
    slug="total-overdose-together", theme="t-tot", name="Total Overdose Together", logo="logo.png", shots=7,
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
]


# ---------------- team page ----------------
NO_AI = [  # the pages carry no mentions of AI tools' agents
    ("AI code editor used to write and ship the games and this site.", "Code editor."),
    (" Extra plus is the agent with a large number of models that always helps bring an idea to life.", ""),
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
        if url.startswith("#"):
            out += f'<a href="{E(url)}">{E(p["label"])}</a>'
            continue
        url = our_page(url) or url
        tip = clean(p.get("says") or p.get("desc") or "")
        out += f'<a href="{E(url)}" title="{E(tip)}">{E(p["label"])}</a>'
    return out


SWATCH = {"orange": "#ff8000", "tiffany": "#0abab5", "black": "#000", "purple": "#8e44ad", "ultramarine": "#120a8f"}


_IM = os.path.join(os.path.dirname(__file__), "team_images.json")
LOCAL = json.load(open(_IM, encoding="utf-8")) if os.path.exists(_IM) else {}


def local(u):
    """the copy in media/team when there is one"""
    return "/media/team/" + LOCAL[u] if u in LOCAL else u   # root path: works from /team/ and /team/<id>/


def pick(it, who):
    """a favourite: just its picture; the name, and the member's own note if any, show on hover or tap"""
    url = our_page(it.get("url")) or clean(it.get("url", ""))
    art = it.get("art") or ""
    src = art if "steamstatic" in art and "/apps/" in art else (it.get("img") or art)   # Steam games: the wide header, logo uncropped
    name = it.get("title") or it["label"]
    says = clean(it.get("says", ""))
    icon = any(k in src for k in ("simpleicons", "favicon", ".ico", "logo", ".svg"))
    note = f'<span class="say"><b>{E(who)} says</b> {E(says)}</span>' if says else ""
    cls = "pick" + (" has-note" if says else "") + (" icon" if icon else "")
    return (f'<li class="{cls}"><a href="{E(url)}"><img src="{E(local(src))}" alt="{E(name)}" loading="lazy" referrerpolicy="no-referrer"></a>'
            f'<span class="pop"><a href="{E(url)}">{E(name)}</a>{note}</span></li>')


def person(p):
    who = p["name"]
    frame = f'<img class="frame" src="{E(local(p["frame"]))}" alt="" referrerpolicy="no-referrer">' if p.get("frame") else ""
    roles = "".join(f"<li>{E(r)}</li>" for r in p["roles"])
    tops = "".join(pick(t, who) for t in p["tops"])
    secs = {s["label"]: s for s in p["sections"]}
    blocks = ""
    for key in ("About", "Likes", "Coffee"):
        s = secs.get(key)
        if not s:
            continue
        notes = "".join(f"<p>{inline(n)}</p>" for n in s["notes"])
        colors = "".join(f'<span class="swatch"><i style="background:{SWATCH.get(c["swatch"], "#888")}"></i>{E(c["label"])}</span>' for c in s["colors"])
        items = f'<ul class="picks small">{"".join(pick(i, who) for i in s["items"])}</ul>' if s["items"] else ""
        blocks += f'<div class="sec"><h3>{E(key)}</h3>{notes}{f"<p class=colors>{colors}</p>" if colors else ""}{items}</div>'
    media = secs.get("Media")
    links = "".join(f'<a href="{E(clean(i["url"]))}">{E(i["label"])}</a>' for i in media["items"]) if media else ""
    grids = ""
    for key, title in (("Games", "Games"), ("Music", "Music"), ("Movies/series/cartoons", "Movies, series, cartoons"), ("Tools", "Tools")):
        s = secs.get(key)
        if s and s["items"]:
            grids += f'<details class="grid-sec"{" open" if key in ("Games", "Tools") else ""}><summary><h3>{E(title)}</h3></summary><ul class="picks k-{key.split("/")[0].lower()}">{"".join(pick(i, who) for i in s["items"])}</ul></details>'
    return f"""<article class="person" id="{E(p["id"])}">
  <header class="who"><span class="ava"><img src="{E(local(p["avatar"]))}" alt="{E(who)}" referrerpolicy="no-referrer">{frame}</span>
    <div><h2>{E(who)}</h2><ul class="roles">{roles}</ul>{f'<p class="links">{links}</p>' if links else ""}</div></header>
  <div class="tops"><h3>Top picks</h3><ul class="picks">{tops}</ul></div>
  <div class="secs">{blocks}</div>
  {grids}
</article>"""


PORTFOLIO = f"""<article class="person extra" id="work">
  <header class="who"><div><h2>Other work</h2><p class="muted">StCost's day job is hired web work. Games are Dreaming Saints, paid from his own wallet.</p>
  <p class="links"><a href="https://github.com/StCost">GitHub</a><a href="https://www.linkedin.com/in/stcost/">LinkedIn</a><a href="https://www.upwork.com/freelancers/~016cc48cc2ef9a2774">Upwork</a></p></div></header>
  <div class="secs"><div class="sec"><h3>Biggest project: business lending platform</h3>
    <p><b>Senior Frontend Engineer, June 2024 – December 2026.</b> Fintech, fully remote team. The web apps of a large business lending platform:
    borrower application, underwriting, partner, funder and an encrypted document vault, later moved to micro-frontends on a shared design system.</p>
    <ul class="list">
    <li>~3,300 commits across ~19 repositories, about 100 tickets, 8 portals and products.</li>
    <li>New borrower onboarding with Plaid, Persona and DocuSign, and in-app guided tours in English and Spanish.</li>
    <li>One sign-in experience across five apps, built as shared design-system components.</li>
    <li>Helped move the platform to micro-frontends (Module Federation, shared SDK).</li>
    <li>React, TypeScript, Vite, TanStack Query, Tailwind, Radix UI, Vitest, Playwright, AG Grid.</li></ul>
    <p><a href="{BLOG}{SLUGS[125]}/">The full write-up</a></p></div>
  <div class="sec"><h3>Other projects</h3><ul class="list">
    <li><a href="https://github.com/StCost/lifeinvader">Lifeinvader</a>: a social network for a GTA 5 role-play server. The server is gone; the code is public.</li>
    <li><a href="https://stcost.github.io/text-roleplay">TRP: Text Role Play</a>: a text adventure engine (inventory, perks, stats) on a Fallout PnP ruleset.</li>
    <li>A Mad Max survival mode for a FiveM role-play server, 32 players: loot reset weekly, cars and tuning saved on the server.</li>
    <li>Before that: C++ terminal racing games at university, and a Hotline Miami-like Unity prototype.</li></ul></div>
  <details class="grid-sec"><summary><h3>Hired web work</h3></summary><ul class="list">
    <li><b>2018</b> Stripe payments: token, customer, charge, deployed on the client's machine over a shared screen.</li>
    <li><b>2018</b> Dental clinic admin: clients, doctors, appointments, a tooth-shaped checkbox grid. React, MobX, TypeScript, Ant Design, GraphQL.</li>
    <li><b>2019</b> Hotel staff UI from Figma: reservations, rooms, guests. React, SASS.</li>
    <li><b>2019</b> Analytics widget kit: an npm package of charts. React, BizCharts, Ant Design.</li>
    <li><b>2020</b> IVF report API: JSON in, PDF out. React-pdf, Node, Express, serverless.</li>
    <li><b>2020</b> Car rental service: maps, tables, charts, offer cart. React, TypeScript, Redux, Tailwind, Leaflet, Jest.</li>
    <li><b>2021</b> Factory CRM: 10+ microservices, internal libraries, PWA, performance. React, Redux, Recoil, Material UI.</li>
    <li><b>2021</b> Atlassian gadgets: task-time analytics widgets. Atlaskit, React, Redux, VictoryCharts.</li>
    <li><b>2022</b> Task manager with rewards: tickets that pay money, time off or a gift. React, TypeScript, Stripe, Plaid, Vercel.</li>
    <li><b>2022</b> Restaurant point of sale: tablet orders, payments, custom orders.</li>
    <li><b>2024</b> Insurance arbitration: led the frontend team. Next.js, TypeScript, Tailwind, shadcn, NextAuth, Zustand.</li>
    <li><b>2020</b> Bachelor, Software Engineering.</li></ul>
    <p class="muted">Now Team Lead at <a href="https://theevenstar.net">The Evenstar</a>.</p></details></div>
</article>"""


def team_json():
    t = json.load(open(os.path.join(os.path.dirname(__file__), "team.json"), encoding="utf-8"))
    return t, {p["id"]: p for p in t["people"]}


def top_src(t):
    art = t.get("art") or ""
    return art if "steamstatic" in art and "/apps/" in art else (t.get("img") or art)


def card(p):
    """short card on /team/: face, name, roles, top picks; the whole card opens the member's own page"""
    frame = f'<img class="frame" src="{E(local(p["frame"]))}" alt="">' if p.get("frame") else ""
    roles = "".join(f"<li>{E(r)}</li>" for r in p["roles"])
    tops = "".join(f'<li{" class=icon" if any(k in top_src(t) for k in ("simpleicons", "favicon", ".ico", "logo", ".svg")) else ""}><img src="{E(local(top_src(t)))}" alt="{E(t.get("title") or t["label"])}" loading="lazy"></li>' for t in p["tops"])
    return (f'<a class="member" href="/team/{E(p["id"])}/"><span class="ava"><img src="{E(local(p["avatar"]))}" alt="">{frame}</span>'
            f'<span class="m-body"><b>{E(p["name"])}</b><ul class="roles">{roles}</ul><ul class="m-tops">{tops}</ul>'
            f'<span class="more">Open page →</span></span></a>')


def team_page():
    t, people = team_json()
    story = inline(t["studio"])
    out = [head("Team · Dreaming Saints", "The people of Dreaming Saints.", "t-team"),
           '<body class="t-team">', bar("team"), "<main>",
           '<section class="hero"><div class="wrap"><p class="kicker">Dreaming Saints</p><h1>The <em>team</em></h1>'
           f'<p class="lead">{story}</p></div></section>',
           '<section class="block"><div class="wrap members">',
           card(people["stcost"]), '<p class="engaged" title="Engaged"><span>engaged</span></p>', card(people["sttaya"]), card(people["stgrikus"]),
           "</div></section>", "</main>", foot(), "</body>", "</html>"]
    return "\n".join(out)


def member_page(pid):
    t, people = team_json()
    p = people[pid]
    others = "".join(card(o) for k, o in people.items() if k != pid)
    out = [head(f'{p["name"]} · Dreaming Saints', f'{p["name"]}: {", ".join(p["roles"])}. Dreaming Saints.', "t-team", 2),
           '<body class="t-team">', bar("team"), "<main>",
           '<section class="block first"><div class="wrap"><p class="back"><a href="/team/">← The team</a></p>',
           person(p), PORTFOLIO if pid == "stcost" else "",
           f'<h2 class="also">Also in the team</h2><div class="members two">{others}</div>',
           "</div></section>", "</main>", foot(), '<script src="/pages.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


import shutil
for g in GAMES:   # each game is its own site: its repo gets the page, the shared css/js, fonts and a CNAME;
                  # its pictures live in that repo (media/p/<slug>)
    s, d = g["slug"], REPO[g["slug"]]
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(game_page(g))
    open(os.path.join(d, "CNAME"), "w", encoding="utf-8", newline="\n").write(f"{SUB[s]}.dreamingsaints.com\n")
    for f in ("pages.css", "pages.js", "media/mark-64.png", "media/fonts/LICENSES.txt",
              "media/fonts/3270-latin.woff2", "media/fonts/liberation-latin.woff2", "media/fonts/museo-latin.woff2"):
        os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, f), os.path.join(d, f))
    print("wrote", d)
os.makedirs(os.path.join(ROOT, "team"), exist_ok=True)
open(os.path.join(ROOT, "team", "index.html"), "w", encoding="utf-8", newline="\n").write(team_page())
for pid in team_json()[1]:
    os.makedirs(os.path.join(ROOT, "team", pid), exist_ok=True)
    open(os.path.join(ROOT, "team", pid, "index.html"), "w", encoding="utf-8", newline="\n").write(member_page(pid))
print("wrote team")
