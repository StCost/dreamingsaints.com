# Builds the game pages (<slug>/index.html) and the team page (team/index.html).
#   python tools/build_pages.py
# Words come from the Steam pages and the old blog; team data from tools/team.json (tools/team_from_blog.py).
import html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BLOG = "https://blog.dreamingsaints.com/"
DISCORD = "https://discord.com/invite/xQwWSFDC8Y"
E = lambda s: html.escape(str(s), quote=True)

NAV = [  # (label, href from a page one level down, slug)
    ("NFS MW Together", "https://mwt.dreamingsaints.com/", "mwt"),
    ("COLLAPSE MACHINE 2D", "../collapse-machine-2d/", "collapse-machine-2d"),
    ("Ball-Aqua", "../ball-aqua/", "ball-aqua"),
    ("Total Overdose Together", "../total-overdose-together/", "total-overdose-together"),
    ("Whomers", "../whomers-ate-my-lawn/", "whomers-ate-my-lawn"),
    ("COLLAPSE MACHINE", "../collapse-machine/", "collapse-machine"),
    ("RISING BONEvR", "../rising-bonevr/", "rising-bonevr"),
    ("Team", "../team/", "team"),
]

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
    return f'<header class="bar"><div class="wrap"><a class="home" href="../">Dreaming Saints</a><nav aria-label="Projects">{nav}</nav></div></header>'


def foot():
    return ('<footer class="foot"><div class="wrap"><span>Dreaming Saints · independent game studio</span>'
            f'<span><a href="../">Home</a> · <a href="../team/">Team</a> · <a href="{BLOG}">Blog</a> · '
            f'<a href="{DISCORD}">Discord</a> · <a href="mailto:dreamingsaints@gmail.com">dreamingsaints@gmail.com</a></span></div></footer>')


def section(title, inner, sid=None):
    return f'<section class="block"{f" id={sid}" if sid else ""}><div class="wrap"><h2>{E(title)}</h2>{inner}</div></section>'


def game_page(g):
    s = g["slug"]
    out = [head(f'{g["name"]} · Dreaming Saints', g["desc"], g["theme"]), f'<body class="{g["theme"]}">', bar(s), "<main>"]
    # hero
    bg = f'<img class="bgimg" src="../media/p/{s}/{g["bg"]}" alt="" fetchpriority="high">' if g.get("bg") else ""
    if g.get("logo"):
        title = f'<h1><img class="logo" src="../media/p/{s}/{g["logo"]}" alt="{E(g["name"])}"></h1>'
    else:
        title = f'<h1>{E(g["name"])}</h1>'
    btns = "".join(f'<a class="btn{" main" if i == 0 else ""}" href="{E(u)}">{E(l)}</a>' for i, (l, u) in enumerate(g["buttons"]))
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
        out.append(section("Watch", f'<a class="yt" href="{E(u)}" aria-label="{E(t)}"><img src="../media/p/{s}/trailer.jpg" alt="" loading="lazy"></a>'
                                    f'<p class="muted" style="margin-top:10px">{E(t)} plays on the Steam page.</p>'))
    # features
    feats = "".join(f'<div class="panel feat"><h3>{E(h)}</h3><p>{t}</p></div>' for h, t in g["features"])
    out.append(section(g.get("features_title", "The game"), f'<div class="cols">{feats}</div>'))
    # screenshots
    shots = "".join(f'<a href="../media/p/{s}/{i:02d}.jpg"><img src="../media/p/{s}/{i:02d}-s.jpg" alt="{E(g["name"])} screenshot {i}" loading="lazy" width="560" height="315"></a>'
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
    out += ["</main>", foot(), '<script src="../pages.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


def ul(items):
    return '<ul class="list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


STEAM = lambda a: f"https://store.steampowered.com/app/{a}/"
SOLIDOS = "https://stcost.github.io/SolidOS/"

GAMES = [
  dict(
    slug="collapse-machine", theme="t-cm", name="COLLAPSE MACHINE", logo="logo.jpg", bg="03.jpg", shots=10,
    status="In development · since Sep 2023",
    tagline="Tesla-punk co-op open-world immersive sim",
    desc="Scavenge, raid and survive a super-magnetic wasteland in co-op. Tesla-punk tech, voxel terrain, a bunker truck you can walk inside.",
    lead="Scavenge, raid and survive a super-magnetic wasteland in co-op PvE. Hoard tesla-punk tech, mine voxel terrain, run a mobile vehicle base through shifting seasons, intercept rivals and siege their factories.",
    buttons=[("Wishlist on Steam", STEAM(2980830)), ("Discord", DISCORD), ("Try the terminal OS", SOLIDOS)],
    video=("V0ruW2bT21U", "Cartography and driving"),
    features=[
      ("Open world", "Explore a super-magnetic wasteland. Hunt unique flora, gather local fauna, explore every biome, breach points of interest."),
      ("Multiplayer", "Play with friends over Steam or LAN."),
      ("Hoard", "High-tech tesla-punk gear and the necessities: food, medicine, guns, metals, meat, power cells, devices and tools."),
      ("Physical inventory", "Objects must actually fit inside each box."),
      ("Vehicles", "A bunker cargo truck with an interior you walk in, a one-seat buggy, a pocket hoverboard, or a zeppelin with a full crew and supplies."),
      ("Characters", "Creatures you can trade with, befriend or rob. Pick up small animals as items: easy pets or emergency snacks."),
      ("Respawn", "Swap bodies after death or damage beyond repair. Your shell is replaceable. Meat or metal is your call."),
      ("Voxel terrain", "Dig tunnels or raise walls. Extract metals from dirt, or lay siege to hives."),
      ("All memorized", "The world remembers everything: cracked rock, moved plants, dead characters, half-used pills."),
    ],
    says=[
      (["The first idea was to walk around freely in co-op inside the cargo hangar of a vehicle while a friend drives it over desert dunes. Solved it by hiding static colliders while the visuals render near the car. The camera sees real movement, while the physics of the objects inside stays stable."], "StCost"),
      (["My magnum opus. My dream of a game I have never seen. I want an open world, networked multiplayer, voxel terrain, driving vehicles far away, NPCs, a grand open planet for your adventures.",
        "The idea: a super-magnetic planet being colonized by androids and humans, spreading new DNA and tech on a fresh planet. It grows so fast that other things already decay. Someone raids that for their own gain. You are one of them."],
       f'StCost, <a href="{BLOG}{"{}"}">#34 COLLAPSE MACHINE stages</a>'),
    ],
    extra=[
      ("Emporia", '<div class="cols"><div class="panel"><h3 class="h">Design rules</h3>' + ul([
          "A super-magnetic planet named Emporia. Most of the super tech is tesla-punk.",
          "Cassette futurism: take old, classic real objects; design new ones with electricity in mind.",
          "Decorative and self-expression items are infinite. If you found it, it is yours.",
          "Items with a gameplay effect (damage, healing, movement) have limited uses that never refill. Find a new one.",
          "The surface feels almost safe, underground is creepy, the sky is royal, the north is cold, the south is hot.",
          "Every vehicle has a weak spot. Disable it and the doors simply open.",
          "Minimum UI. Fun over realism."]) +
        '</div><div class="panel"><h3 class="h">The industries</h3>' + ul([
          "<b>ORDER Industries</b>: “We extract light from dead stars.” Androids, drones, synthetic logic.",
          "<b>MORPHA Organics</b>: “We grow humanity from seed.” Gene farms, printed people, living armor.",
          "<b>Ratkind</b>: “We are the ones beneath. Forgotten, never broken.” Rat-human castoffs of the corporate labs.",
          "<b>XENOFLORA Division</b>: “This planet remembers. And it will resist.” The planet's own flora and fauna."]) +
        f'<p class="muted" style="margin-top:12px">More in <a href="{BLOG}{SLUGS[2]}/">Lore, industries and world design</a> and <a href="{BLOG}{SLUGS[135]}/">Factions concept v2</a>.</p></div></div>'),
      ("Inspirations", '<div class="panel">' + ul([
          "HELLDIVERS 2: the character controller", "Mad Max, The Long Drive: long trips by vehicle",
          "BONEWORKS: free will and an interactive world", "Cube World: nothing holds you in one place",
          "Borderlands: a growing planet that people already decay", "Fallout, Skyrim: hoarding everything lying around",
          "NieR: Automata: a world run mostly by androids", "Subnautica: an alien world whose nature tries to bring you down",
          "Prey, Deus Ex: factories with keys, doors and vents to get in uninvited", "Half-Life: a seamless world, always in character, physics puzzles",
          "Generation Zero, Forever Skies, Raft, The Signal From Tölva, Kenshi, Valheim"]) +
        f'<p class="muted" style="margin-top:12px">Side by side with Valheim: <a href="{BLOG}{SLUGS[46]}/">COLLAPSE MACHINE is sci-fi Valheim</a>.</p></div>'),
      ("Terminal OS and arcade", '<div class="cols"><div class="panel feat"><h3>Perfect Interface</h3><p>The game menu is a terminal operating system with windows, resizing and 144 Hz animations. '
        f'It runs in the browser too: <a href="{SOLIDOS}">open SolidOS</a>.</p></div>'
        '<div class="panel feat"><h3>Arcade games inside</h3><p>Sector Vector, Orbital Golf, Space Leap, Airbot, Hackout, Deep Collapse, Cargo Convoy and Last Run, an infinite apocalyptic runner. '
        f'<a href="{SOLIDOS}?lang=english&amp;window=extras-games&amp;tab=games">Play them in the browser</a>.</p></div></div>'),
    ],
    videos=[("6j_ddb_y47g", "Ocean: water reacts to objects, with sound"), ("f9CM3gjkVMU", "Perfect Interface"),
            ("3rK4aWTH0Lg", "Instant photo camera"), ("lI7sCN67doQ", "Trading terminal"), ("LQNONMtrfws", "Trading terminal in action"),
            ("BJaX3iLt5tM", "Updated camera and mini-games"), ("3ENWSask_q8", "The art"), ("AkrXeSzrQGI", "Menu, loading and localization"),
            ("N-zCMAecTI0", "HDRP waving grass"), ("gg-_3pMDA0I", "Waving mushrooms"), ("n0jKxL-CHQ4", "More lizards"),
            ("OJYigNQ8fgo", "Last Run"), ("ts_cCcOBKy4", "Sector Vector"), ("lZTQsbYYfBE", "Orbital Golf"), ("b8-Iu6Ji45U", "Space Leap"),
            ("p41EqVfEB1o", "Airbot"), ("pNqxOkKFNx0", "Hackout"), ("_b0kXaegaKI", "Deep Collapse"), ("Jfl0jrlC9B8", "Cargo Convoy")],
    extra2=None,
    facts=[("Status", "In development, release to be announced"), ("Players", "Single player, online and LAN co-op"), ("Platform", "Windows, Steam"),
           ("Engine", "Unity, FMOD"), ("Languages", "30+"), ("First code", "14 Nov 2021")],
    tags=["Open World", "Co-op", "PvE", "First-Person", "Shooter", "Sandbox", "Exploration", "Physics", "Atmospheric", "Stylized", "RPG", "Action-Adventure"],
    links=[
      ("Play and follow", [("Steam", STEAM(2980830), "Wishlist"), ("Discord", DISCORD, "Studio chat and playtests"),
                           ("SolidOS", SOLIDOS, "The game's terminal OS in the browser"), ("Features list", SOLIDOS + "?window=changelog-content", "Everything implemented so far")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@COLLAPSEMACHINE", "@COLLAPSEMACHINE"), ("Reddit", "https://www.reddit.com/r/COLLAPSEMACHINE", "r/COLLAPSEMACHINE"),
                    ("Instagram", "https://www.instagram.com/collapsemachine", "@collapsemachine"), ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", "collapsemachine.bsky.social"),
                    ("Unity forum", "https://discussions.unity.com/t/collapse-machine-a-tesla-punk-co-op-open-world-imm-sim-sci-fi-sandbox/1586558/5", "Dev thread")]),
      ("Sound", [("Cargo Convoy", "https://soundcloud.com/stgrikus/cargo-convoy", "Soundtrack by StGrikus, SoundCloud"),
                 ("Sector Vector demo track", "https://www.youtube.com/shorts/KNygG5mx61U", "YouTube"),
                 ("Recording the flare gun", "https://youtube.com/shorts/epDMlQNBiwY", "YouTube"),
                 ("New vehicle sound", "https://youtube.com/shorts/KolYhVTUels", "DIY GAZ-AA transmission, a real electric motor, relay clicks"),
                 ("Menu sounds", "https://www.youtube.com/watch?v=xhwgQ1_FMSQ", "Made from finger flicks and coins")]),
    ],
    posts=[post(34, "COLLAPSE MACHINE stages"), post(2, "Lore, industries and world design"), post(135, "Factions concept v2"),
           post(53, "Gameplay inspirations"), post(46, "COLLAPSE MACHINE is sci-fi Valheim"),
           ("·", "Inter-Galactic Mass-Transit operation manual", BLOG + SLUGS["transit"] + "/"),
           post(5, "Networked lazy rigidbody system"), post(7, "Dynamic inventory icons at runtime"), post(9, "Procedural agent spawning"),
           post(10, "Lightning-powered barrel charging"), post(51, "WheelTrailRenderer"), post(103, "Mirror vs other Unity networking"),
           post(63, "Message from the sound designer"), post(33, "Roadmap to Early Access")],
  ),
  dict(
    slug="collapse-machine-2d", theme="t-cm2d", name="COLLAPSE MACHINE 2D", logo="logo.jpg", bg="bg.jpg", shots=6,
    status="In development",
    tagline="Co-op top-down convoy shooter",
    desc="PvE multiplayer top-down adventure. Lead an armed convoy across industrialized alien planets in search of treasure, tech, power, or escape.",
    lead="PvE multiplayer top-down adventure. Lead an armed convoy across industrialized alien planets in search of treasure, tech, power, or escape. Built on our own .NET engine.",
    buttons=[("Wishlist on Steam", STEAM(5448880)), ("Wiki", "https://wiki.dreamingsaints.com/"), ("Discord", DISCORD)],
    features=[
      ("Hoard hi-tech", "Gather thousands of weapons, tools, gadgets, food and implants for your crew. Steal trucks, get better gear, grow the crew."),
      ("Armed trucks", "Travel in heavy armed trucks across alien planets. Swap modules for combat or protection. Fight other drivers, dodge debris, survive weather and canyons."),
      ("Play any crew member", "The crew continues your journey if you die."),
      ("Places", "Multi-floor factories, deep crystal mines, creepy DNA labs with monsters, raiders' garages and rich traders' palaces."),
      ("Become a menace", "You are a rebel. Talk people into the revolt; if you are good at it, they follow you."),
      ("Fulfil the wish", "Become a local dictator, find a farm to export from, or leave the planet. Everyone has a place in these worlds."),
      ("Power", "Power moves the trucks and pays for everything. Raid factories or trade and barter for crew and vehicles. Food and drugs change how a raid goes."),
      ("Modules", "Guns, energy shield, armor, med-station and radar. They break in combat; broken trucks can be repaired unless shredded."),
      ("Co-op", "Friends join over Steam or LAN. One drives, one works a gun, one walks a factory, one runs the cargo. No set player count."),
    ],
    says=[(["These corps are drying worlds out. The planets are industrialized but already decaying. Rot and new tech are racing to fill what is left. You drive the armed truck, gather other rebels to follow you, or order the crew to lead the convoy."], "From the Steam page")],
    facts=[("Status", "In development, release to be announced"), ("Players", "Single player, online and LAN co-op"), ("Platform", "Windows, Steam"),
           ("Engine", "Our own, .NET"), ("Languages", "30+"), ("Controls", "Keyboard, mouse, full controller support")],
    tags=["Top-Down Shooter", "Vehicular Combat", "Pixel Graphics", "Co-op", "Post-apocalyptic", "PvE", "Sci-fi", "Procedural Generation", "Resource Management"],
    links=[
      ("Play and follow", [("Steam", STEAM(5448880), "Wishlist"), ("Wiki", "https://wiki.dreamingsaints.com/", "Items, trucks and places"), ("Discord", DISCORD, "Studio chat and playtests")]),
      ("Same universe", [("COLLAPSE MACHINE", "../collapse-machine/", "The first-person game")]),
    ],
  ),
  dict(
    slug="ball-aqua", theme="t-aqua", name="Ball-Aqua", logo="logo.jpg", bg="bg.jpg", shots=11,
    status="Full game 25 Feb 2027 · free demo out now",
    tagline="Tropical ball-rolling multiplayer",
    desc="A speedy physics ball platformer inspired by Sonic Adventure and Ballance. Spin Dash, grind rails and roll through a sunny Frutiger Aero world, solo or in online co-op.",
    lead="A speedy physics ball platformer inspired by Sonic Adventure and Ballance. Build momentum, Spin Dash, grind rails and roll through grass islands, beaches, glass towers, aquariums and airships. Solo or with friends in online co-op.",
    buttons=[("Play the free demo", STEAM(5011940)), ("Wishlist on Steam", STEAM(4967660)), ("Discord", DISCORD)],
    video=("duXdrGc2sp8", "Ball-Aqua Free Demo is live in Steam Next Fest"),
    features=[
      ("Roll together", "Host or join public and friend lobbies. Explore alone or side by side, collect stars, pop bubbles and drop checkpoints. Don't push your friends off the ledges."),
      ("Race, golf, or rule the hill", "In Race every player places a piece, then everyone charges the course they built. King of the Hill: hold the highest ground. Golf: a Spin Dash launch is the only way to move."),
      ("Master the roll", "Build speed and keep it. Jump gaps, ride rails, hit boosters, dodge fans, smash fragile glass. Beat target times on the leaderboards."),
      ("Build and share", "Make courses in the level editor, playtest on the spot, publish to the Steam Workshop. Paint ball skins and trails and share those too."),
      ("Adventure", "4 Adventure Hubs and 18 Action Stages. Hidden stars, easy and secret paths."),
      ("Also in the game", "Unlockable skins and trails, achievements and leaderboards, keyboard, mouse and controller with full rebinding, 31 languages, optional ray tracing."),
    ],
    says=[
      (["I've seen many ball-rolling games recently, but all of them had terrible movement and platforms: just thin beams. I wanted to speed and jump forward, not make short hops on thin platforms.",
        'That day I stumbled on the Frutiger Aero water album <a href="https://www.youtube.com/watch?v=3R6beuJQkxM">Alezya – Dream Island</a>. Such hydrated music inspired me to make a water-themed ball-rolling multiplayer with a level editor and freedom.',
        "About a month went into a playable version for the demo, then a few more months of polish and levels for the full release."], "StCost"),
      (["The first 3 days laid the whole foundation: HTML UI, level editor, roll physics, multiplayer. About 2 months went into sounds, content, visuals and the tropical feel, then Freeroam and Party Race. The third month followed feedback: easier levels, harder challenges, more decorations, a lot of optimization, a new UI, better-feeling balls."],
       f'StCost, <a href="{BLOG}{SLUGS[118]}/">#118 3 days vs 3 months of work</a>'),
    ],
    extra=[
      ("Seen by creators", '<div class="vids">' + "".join(f'<div class="vid">{yt(i, t)}<p>{t}</p></div>' for i, t in [
          ("ThKXZ1FEke0", "BVGamesCenter: Indie Spotlight #001"), ("1fePJ59Xjzw", "chichuki: Keep Rollin!"),
          ("FSZhA-9uikU", "cozy clicks: demo gameplay (ASMR)"), ("GakylbZL30c", "ЮНІОРСЬКА ІГРОВА КІМНАТА: review (UA)"),
          ("v4TZpe-XU5g", "miraduel.: Main Theme, live performance")]) + "</div>"),
    ],
    videos=[("GnVwJm3G59s", "4 Adventure Hubs and 18 Action Stages"), ("KWeKCYlN3Mo", "Sonic Adventure + Ballance, with Spin Dash"),
            ("TtqNIkhEeYQ", "Party Race"), ("q2tGz_MaAeg", "Volumetric balls"), ("GJ-0QLbm35E", "3 days vs 3 months of work"),
            ("s6cNTiVqtdE", "The best (and worst) shortcuts"), ("T9NxPA8DNJE", "Demo release"), ("-A4j29srJRw", "Rolling on glass"),
            ("hcLn9CkAoVE", "This 2nd jump is impossible"), ("Ldg7MMFYDAQ", "Cunning stunts"), ("yDYauhWg0bw", "Multiplayer boosting")],
    facts=[("Full game", "25 Feb 2027"), ("Demo", "Free, out since 20 Aug 2026"), ("Players", "Single player, online co-op"),
           ("Platform", "Windows, Steam"), ("Engine", "Unity"), ("Languages", "31")],
    tags=["3D Platformer", "Physics", "Online Co-Op", "Racing", "Level Editor", "Precision Platformer", "Time Attack", "Collectathon", "Colorful", "Cute", "Party Game", "Family Friendly"],
    links=[
      ("Play", [("Free demo", STEAM(5011940), "Steam"), ("Full game", STEAM(4967660), "Wishlist on Steam"), ("Discord", DISCORD, "Playtests and free keys"),
                ("Press kit", BLOG + SLUGS[96] + "/", "Trailer, screenshots, capsules, fonts")]),
      ("Channels", [("YouTube", "https://www.youtube.com/@DreamingSaints", "@DreamingSaints"), ("TikTok", "https://www.tiktok.com/@dreamingsaints", "@dreamingsaints"),
                    ("X", "https://x.com/DreamingSaints", "@DreamingSaints"), ("Instagram", "https://www.instagram.com/ball.aqua/", "@ball.aqua"),
                    ("Bluesky", "https://bsky.app/profile/collapsemachine.bsky.social", "Studio account"),
                    ("Unity forum", "https://discussions.unity.com/t/ball-aqua-multiplayer-tropical-ball-rolling-platforming/1734009", "Dev thread")]),
      ("Music", [("Digital Serenity", "https://soundcloud.com/stgrikus/digital-serenity", "First track, by StGrikus, SoundCloud"),
                 ("Alezya – Dream Island", "https://www.youtube.com/watch?v=3R6beuJQkxM", "The album that started it")]),
    ],
    posts=[post(101, "Multiplayer tropical ball-rolling platforming"), post(96, "Press kit"), post(118, "3 days vs 3 months of work"),
           post(110, "“Recommending” reviews"), post(111, "“Not recommending” reviews: lessons learned"), post(134, "Creators discover Ball-Aqua"),
           post(95, "Workshop, previews, credits"), post(94, "Puffy dandelions and the Shatter level"), post(103, "Mirror vs other Unity networking")],
  ),
  dict(
    slug="whomers-ate-my-lawn", theme="t-whom", name="Whomers Ate My Lawn!", logo="logo.jpg", shots=6,
    status="Released 6 Apr 2025",
    tagline="A lawn of tiny pets",
    desc="Grow a living pixel ecosystem from a single egg into a colony of 1,000+ Whomers. Dig and restore terrain, move food and obstacles.",
    lead="Grow a living pixel ecosystem from a single egg into a colony of 1,000+ Whomers. Dig through 64 layers of terrain, restore the lawn, move food and obstacles, and watch predators, golems and bushes change the balance.",
    buttons=[("Buy on Steam", STEAM(3600250)), ("Discord", DISCORD)],
    trailer=(STEAM(3600250), "The trailer"),
    features=[
      ("Start small, grow wild", "Begin with one egg. Food becomes bushes, Whomers lay eggs, and the lawn grows differently depending on where you dig, restore and place things."),
      ("Meet the Whomers", "Whomers explore, dig, eat and reproduce. Predators hunt eggs. Golems eat boulders and reshape the lawn."),
      ("Control the ecosystem", "Left-click to dig or drag creatures and objects, right-click to restore terrain. Move food, eggs, boulders and walls. Pause any time."),
      ("Play your way", "A thriving colony, achievements, creature combinations, or total lawn chaos. Simple controls, surprising chain reactions."),
    ],
    says=[(["Inspired by RimWorld, I wanted my own small semi-AFK villager manager. Made small creatures that dig the lawn. You, as God, restore it or dig more. Grow plants for more carrots. All to grow the population of Whomers.",
            "Made in one month with MonoGame in C#."], "StCost")],
    facts=[("Released", "6 Apr 2025"), ("Price", "$0.59"), ("Players", "Single player"), ("Platform", "Windows, Steam"), ("Engine", "MonoGame, C#"), ("World", "64 × 64 lawn, 64 layers deep")],
    tags=["Life Sim", "Sandbox", "Colony Sim", "Idler", "God Game", "Creature Collector", "Relaxing", "Pixel Graphics", "Cute", "Top-Down"],
    links=[("Play", [("Steam", STEAM(3600250), "Achievements, Steam Cloud"), ("Discord", DISCORD, "Studio chat")])],
  ),
  dict(
    slug="rising-bonevr", theme="t-bone", name="RISING BONEvR", bg="bg.jpg", shots=11,
    status="VR demo · first level since 7 Nov 2021",
    tagline="A physics climb out of hell",
    desc="Physics-based VR puzzle about climbing out of deep hell without any legs. SteamVR.",
    lead="You ended up at the very bottom of hell, with a chance to climb out through every circle. Each circle is a level: climb as high as you can, at any cost. You have arms, and no legs.",
    buttons=[("Get the demo on Steam", STEAM(1775350))],
    trailer=(STEAM(1775350), "The gameplay trailer"),
    features=[
      ("Physical world", "Everything reacts to your hands. Most tasks have several solutions: to pass a closed door, find the key, break the padlock, smash a nearby window, or find the underpass."),
      ("Circles of hell", "Each circle is a level. Haron takes you to the next one. Find funny or creepy secrets, pieces of the story and collectibles."),
      ("Who were you?", "You do not know what kind of person you were. Climbing higher, you learn about the world around you and your role in it. Is it worth coming back at all?"),
    ],
    says=[(["Quite a challenge to implement VR physics like BONEWORKS. Learned more math, vectors, matrices. The level design is terrible and the physics clunky, but the gameplay was fun when it works.",
            "My first proper C# game, and StTaya helped by making her first 3D models in Blender. Some day we'll continue: we have learned many new lessons since then."], "StCost")],
    facts=[("Status", "Demo, first level"), ("Players", "Single player"), ("Platform", "Windows, SteamVR, VR only"), ("Engine", "Unity"), ("Inspired by", "BONEWORKS")],
    tags=["VR", "Physics", "Puzzle Platformer", "Climbing", "Dark Fantasy", "Dark Humor", "Surreal", "Exploration"],
    links=[("Play", [("Steam", STEAM(1775350), "Free demo, achievements"), ("Discord", DISCORD, "Studio chat")])],
    posts=[post(34, "COLLAPSE MACHINE stages (stage 4: RISING BONEvR)")],
  ),
  dict(
    slug="total-overdose-together", theme="t-tot", name="Total Overdose Together", logo="logo.png", shots=7,
    status="Mod · early test · not public yet",
    tagline="Two-player co-op for Total Overdose (2005)",
    desc="An early two-player LAN co-op mod for Total Overdose (2005), GOG version.",
    lead="Play the 2005 classic together: each of you runs your own game over LAN, sees the partner in the level, shares mission progress, cars and cutscenes.",
    buttons=[("Discord", DISCORD)],
    features=[
      ("Your partner in the level", "The other player is an extra character in Tommy's looks: moves, aims and shoots as they do."),
      ("Shared missions", "When one of you starts a cutscene, a new objective or an enemy wave, it happens in the other game too."),
      ("Shared enemies", "Hits and deaths are passed between the games; an enemy far from where the host has it is moved there."),
      ("Cars together", "The car one of you drives moves in the other game too. Get into your partner's car to ride along as a passenger."),
      ("Together to the end", "When one of you dies, so does the other, and you both start again together. Skip a shared cutscene when both vote."),
      ("Partner status", "Distance and health of your partner in the top left corner. F6 takes you to them."),
    ],
    says_title="Where it stands",
    says=[(["Early test version: two players on one local network, each with their own GOG copy. Tested through the whole prologue, and driving and riding along near the farm after it. Saves and pickups are not shared yet."], "Total Overdose Together, early test")],
    facts=[("Status", "Early test, not public yet"), ("Players", "2, LAN"), ("Game", "Total Overdose (2005), GOG version"), ("Network", "UDP port 47624"), ("Made with", "C++, 32-bit")],
    links=[("Follow", [("Discord", DISCORD, "Ask for a test build"), ("YouTube", "https://www.youtube.com/@DreamingSaints", "@DreamingSaints")]),
           ("Also by us", [("NFS Most Wanted Together", "https://mwt.dreamingsaints.com/", "Co-op career for NFS Most Wanted (2005)")])],
  ),
]
# the second quote on COLLAPSE MACHINE links to post 34
GAMES[0]["says"][1] = (GAMES[0]["says"][1][0], f'StCost, <a href="{BLOG}{SLUGS[34]}/">#34 COLLAPSE MACHINE stages</a>')


# ---------------- team page ----------------
NO_AI = [  # the pages carry no mentions of AI tools' agents
    ("AI code editor used to write and ship the games and this site.", "Code editor."),
    (" Extra plus is the agent with a large number of models that always helps bring an idea to life.", ""),
]
OLD_BLOG = ("https://dreamingsaints.github.io/blog/", BLOG)
GAME_PAGES = {"2980830": "../collapse-machine/", "4967660": "../ball-aqua/", "3600250": "../whomers-ate-my-lawn/", "1775350": "../rising-bonevr/"}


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
    return "../media/team/" + LOCAL[u] if u in LOCAL else u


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
            grids += f'<details class="grid-sec"{" open" if key in ("Games", "Tools") else ""}><summary><h3>{E(title)}</h3><span>{len(s["items"])}</span></summary><ul class="picks k-{key.split("/")[0].lower()}">{"".join(pick(i, who) for i in s["items"])}</ul></details>'
    return f"""<article class="person" id="{E(p["id"])}">
  <header class="who"><span class="ava"><img src="{E(local(p["avatar"]))}" alt="{E(who)}" referrerpolicy="no-referrer">{frame}</span>
    <div><h2><a href="#{E(p["id"])}">{E(who)}</a></h2><ul class="roles">{roles}</ul>{f'<p class="links">{links}</p>' if links else ""}</div></header>
  <div class="tops"><h3>Top picks</h3><ul class="picks">{tops}</ul></div>
  <div class="secs">{blocks}</div>
  {grids}
</article>"""


PORTFOLIO = f"""<article class="person extra" id="work">
  <header class="who"><div><h2>Other work</h2><p class="muted">StCost's day job is hired web work. Games are Dreaming Saints, paid from his own wallet.</p>
  <p class="links"><a href="https://github.com/StCost">GitHub</a><a href="https://www.linkedin.com/in/stcost/">LinkedIn</a><a href="https://www.upwork.com/freelancers/~016cc48cc2ef9a2774">Upwork</a></p></div></header>
  <div class="secs"><div class="sec"><h3>Other projects</h3><ul class="list">
    <li><a href="https://github.com/StCost/lifeinvader">Lifeinvader</a>: a social network for a GTA 5 role-play server. The server is gone; the code is public.</li>
    <li><a href="https://stcost.github.io/text-roleplay">TRP: Text Role Play</a>: a text adventure engine (inventory, perks, stats) on a Fallout PnP ruleset.</li>
    <li>A Mad Max survival mode for a FiveM role-play server, 32 players: loot reset weekly, cars and tuning saved on the server.</li>
    <li>Before that: C++ terminal racing games at university, and a Hotline Miami-like Unity prototype.</li></ul></div>
  <details class="grid-sec"><summary><h3>Hired web work, 2018–2024</h3><span>12</span></summary><ul class="list">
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


def team_page():
    t = json.load(open(os.path.join(os.path.dirname(__file__), "team.json"), encoding="utf-8"))
    people = {p["id"]: p for p in t["people"]}
    story = inline(t["studio"])
    out = [head("Team · Dreaming Saints", "The people of Dreaming Saints and what they like: games, music, films, tools.", "t-team"),
           '<body class="t-team">', bar("team"), "<main>",
           '<section class="hero"><div class="wrap"><p class="kicker">Dreaming Saints</p><h1>The <em>team</em></h1>'
           f'<p class="lead">{story}</p></div></section>',
           '<section class="block"><div class="wrap">',
           f'<div class="couple">{person(people["stcost"])}<p class="engaged" title="Engaged"><span>engaged</span></p>{person(people["sttaya"])}</div>',
           person(people["stgrikus"]), PORTFOLIO,
           "</div></section>", "</main>", foot(), '<script src="../pages.js" defer></script>', "</body>", "</html>"]
    return "\n".join(out)


for g in GAMES:
    d = os.path.join(ROOT, g["slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(game_page(g))
    print("wrote", g["slug"])
os.makedirs(os.path.join(ROOT, "team"), exist_ok=True)
open(os.path.join(ROOT, "team", "index.html"), "w", encoding="utf-8", newline="\n").write(team_page())
print("wrote team")
