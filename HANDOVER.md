# Handover: studio websites

## 1. dreamingsaints.com redesign

- Repo: `StCost/dreamingsaints.com`, local `C:\Users\taisi\dev\dreamingsaints.com`.
- Branch: `cosmic-redesign`, cut from `main` at `a162648`. Not pushed. `main` still serves the old marble page.
- State: the page is rebuilt from scratch in a cosmic and sacred style. The redesign files are uncommitted in the working tree. Only this handover is committed.
  - `index.html`: hero, studio blurb with 4 facts, 6 game cards, blog block, socials.
  - `styles.css`: new design tokens (void, gold, violet, teal), glass cards, responsive down to 390 px.
  - `cosmos.js`: Three.js 0.160.0 from jsDelivr (import map). Draws an fbm nebula shader, 5k twinkling stars, a 22k-particle spiral galaxy, a gold particle halo with 12 bright points, drifting dust and shooting stars. It follows the mouse and the scroll, pauses when the tab is hidden, and shows one still frame under `prefers-reduced-motion`. `<canvas data-halo="off">` turns the ring off.
  - Removed: `dream.js` and the marble and ornament assets (staged with `git rm`).
  - Added: `media/cm2d-capsule.jpg` (Steam header 5448880) and `media/mwt-logo.png`. The png is 800 KB; use the webp from the mod page instead.
- Games listed: COLLAPSE MACHINE, COLLAPSE MACHINE 2D, Ball-Aqua, Whomers Ate My Lawn!, RISING BONEvR, NFS Most Wanted Together. The list matches the user's GitHub profile README.
- Wording to confirm with the user: the studio blurb ("a small team ... since 2017") and the facts row (2017, 5 games on Steam, 1 co-op mod, 30+ languages).

## 2. NFS Most Wanted Together subpage

- Repo: `StCost/most-wanted-together-site` (private, created empty on GitHub), local `C:\Users\taisi\dev\most-wanted-together-site`. Nothing is committed or pushed yet.
- Meant to live at `dreamingsaints.com/most-wanted-together/` (canonical set in the page).
- Files:
  - `index.html`: hero with the banner and a Download button for the latest `MWTogether.zip` (it reads the version tag from the GitHub API), a screenshot reel, 6 feature cards, the 4 install steps, requirements, download mirrors (GitHub, Nexus, NFSMods, source), community links, and the EA trademark note.
  - `mwt.css`: page extras, including the red and blue siren glow.
  - `styles.css` and `cosmos.js`: copies of the studio site's files. Keep them in step with the studio site, or serve them from the root once both are on one host.
  - `media/`: webp screenshots and logo.
- Content comes from the mod repo's README (`StCost/nfs-most-wanted-together`). Check facts with the nfsmw bot.

## Waiting for the user

- An ok on both previews. Screenshots were sent in chat; they were taken at 1440x900 and 390x844 with headless Edge.
- Cloudflare access for dreamingsaints.com, its subdomains and hosted pages, and later the COLLAPSE MACHINE wiki (`StCost/wiki-collapse-machine-2d`).
- Hosting choice for the subpage. A private repo cannot use GitHub Pages on the free plan, so Cloudflare Pages is the likely route.

## Next steps

1. After the user's ok, commit the redesign on `cosmic-redesign`, review it, merge it to `main` and push. The live site changes only with the user's yes.
2. Commit and push the mod page.
3. Swap `media/mwt-logo.png` on the studio site for the webp, and point the NFS card to `/most-wanted-together/` once it is live.
4. Set up Cloudflare (DNS for dreamingsaints.com, Pages for the subpage) when access exists.

## How to preview

Serve the folder (`python -m http.server 8765 --bind 127.0.0.1 --directory <site>`). `file://` does not work because of the ES module. Screenshots worked with `playwright-core@1.48.2` driving the installed Edge (`channel: 'msedge'`, args `--use-angle=swiftshader --enable-unsafe-swiftshader`). Edge's own `--screenshot` flag hangs on the animation loop and has a 500 px minimum width. Stop the server and browser afterwards.

## Rules

- Short English replies, with a status circle at the end.
- No mention of AI, bots or assistants in commits, PRs, pages or docs. The user is the only author.
- Publishing or deploying needs the user's yes (Butler relays it).
- Never type passwords.
- On battery at 50% or less, no heavy jobs.
- Close every process you start.
- Do not work inside `collapse-machine-2d`; it belongs to the CM2D bot.
