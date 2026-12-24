// Game and team pages: YouTube players load only on click; screenshots open in a full-screen viewer.
for (const b of document.querySelectorAll("button.yt")) {
  b.addEventListener("click", () => {
    if (b.classList.contains("on")) return;
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.id}?autoplay=1&rel=0`;
    f.title = b.getAttribute("aria-label") || "Video";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    b.classList.add("on");
    b.replaceChildren(f);
  });
}

const links = [...document.querySelectorAll(".gallery a")];
if (links.length) {
  const dlg = document.createElement("dialog");
  dlg.className = "viewer";
  dlg.innerHTML = '<div class="frame"><img alt=""></div><button class="x" type="button" aria-label="Close">×</button>' +
    '<button class="prev" type="button" aria-label="Previous">‹</button><button class="next" type="button" aria-label="Next">›</button><p class="count"></p>';
  document.body.append(dlg);
  const img = dlg.querySelector("img"), count = dlg.querySelector(".count");
  let cur = 0;
  const show = (i) => {
    cur = (i + links.length) % links.length;
    img.src = links[cur].href;
    img.alt = links[cur].querySelector("img").alt;
    count.textContent = `${cur + 1} / ${links.length}`;
    new Image().src = links[(cur + 1) % links.length].href;
  };
  links.forEach((a, i) => a.addEventListener("click", (e) => { e.preventDefault(); show(i); dlg.showModal(); }));
  dlg.querySelector(".x").onclick = () => dlg.close();
  dlg.querySelector(".prev").onclick = () => show(cur - 1);
  dlg.querySelector(".next").onclick = () => show(cur + 1);
  dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.classList.contains("frame")) dlg.close(); });
  dlg.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") show(cur - 1);
    if (e.key === "ArrowRight") show(cur + 1);
  });
  let x0 = null;
  dlg.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  dlg.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
    x0 = null;
  });
}

// team page: on touch screens the first tap on a favourite shows its name and note; the next tap opens the link
const touch = matchMedia("(hover: none)");
for (const li of document.querySelectorAll(".pick")) {
  li.querySelector("a").addEventListener("click", (e) => {
    if (!touch.matches || li.classList.contains("open")) return;
    e.preventDefault();
    document.querySelectorAll(".pick.open").forEach((o) => o.classList.remove("open"));
    li.classList.add("open");
  });
}
document.addEventListener("click", (e) => {
  if (!e.target.closest(".pick")) document.querySelectorAll(".pick.open").forEach((o) => o.classList.remove("open"));
});

// download button: hidden until the GitHub repo has a public release, then it shows the version and links the file
for (const a of document.querySelectorAll("[data-release]")) {
  fetch(`https://api.github.com/repos/${a.dataset.release}/releases/latest`)
    .then((r) => (r.ok ? r.json() : null))
    .then((j) => {
      if (!j) return;
      const f = (j.assets || []).find((x) => x.name === a.dataset.asset);
      if (!f) a.href = j.html_url;
      a.querySelector("[data-ver]").textContent = j.tag_name || "";
      a.hidden = false;
    })
    .catch(() => {});
}

// designed tooltips stay on screen: shift a tip sideways when it would run past an edge
(() => {
  const edgeShift = (l, r, vw, pad) => Math.max(pad - l, 0) - Math.max(r - (vw - pad), 0);   // how far to move [l, r] to fit
  const fit = (el) => requestAnimationFrame(() => {
    el.style.setProperty("--tip-shift", "0px");
    const w = parseFloat(getComputedStyle(el, "::after").width) || 0, r = el.getBoundingClientRect();
    const mid = r.left + r.width / 2, vw = document.documentElement.clientWidth, pad = 8;
    const shift = edgeShift(mid - w / 2, mid + w / 2, vw, pad);
    el.style.setProperty("--tip-shift", shift + "px");
  });
  // pick popups (the "says" notes) get the same treatment, measured once they are shown
  const fitPop = (pick) => requestAnimationFrame(() => {
    const pop = pick.querySelector(".pop"); if (!pop) return;
    pick.style.setProperty("--pop-shift", "0px");
    const r = pop.getBoundingClientRect(); if (!r.width) return;
    const vw = document.documentElement.clientWidth, pad = 8;
    const shift = edgeShift(r.left, r.right, vw, pad);
    pick.style.setProperty("--pop-shift", shift + "px");
  });
  for (const ev of ["pointerenter", "focusin", "touchstart", "click"])
    document.addEventListener(ev, (e) => {
      const t = e.target.closest && e.target;
      if (!t) return;
      const el = t.closest("[data-tip]"); if (el) fit(el);
      const pick = t.closest(".pick"); if (pick) fitPop(pick);
    }, { capture: true, passive: true });
})();

// Living background, like the home page: particles in the game's colours drifting at three depths, a little parallax
// on scroll and with the mouse, the hero picture sliding slower than the page, and the cursor pushing particles aside.
// Weak devices: starts lighter on touch screens, then steps down (fewer particles, lower resolution) while the frame
// rate stays under 45 fps, and remembers the level. Reduced motion: one still frame, no parallax, no cursor effect.
(() => {
  const body = document.body;
  if (body.classList.contains("has-steambg")) return;          // team pages show the member's Steam background instead
  const theme = (body.className.match(/\bt-(\w+)/) || [])[1] || "team";
  const KIND = { aqua: "bubble", cm: "dust", cm2d: "dust", whom: "firefly", bone: "ember", tot: "ember", team: "star" }[theme] || "star";
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const coarse = matchMedia("(pointer: coarse)").matches;
  const cv = document.createElement("canvas");
  cv.className = "fx"; cv.setAttribute("aria-hidden", "true");
  body.prepend(cv);
  const ctx = cv.getContext("2d");
  if (!ctx) { cv.remove(); return; }
  body.classList.add("fx-on");                                 // css drops glass blur over the moving layer (costly)
  const css = getComputedStyle(body);
  const A = css.getPropertyValue("--acc").trim() || "#fff", B = css.getPropertyValue("--acc2").trim() || A;

  const DPR = devicePixelRatio || 1;
  const LEVELS = [{ px: Math.min(DPR, 1.5), n: 1 }, { px: 1, n: 0.7 }, { px: 0.75, n: 0.45 }, { px: 0.5, n: 0.3 }];
  const QKEY = "ds-quality-pages";
  let level = coarse ? 1 : 0, locked = false;
  try { const q = JSON.parse(localStorage.getItem(QKEY)); if (q && q.level >= 0 && q.level < LEVELS.length) ({ level, locked } = q); } catch {}
  const cursorFx = () => !still && !coarse && level < 2;

  let W = 0, H = 0, ps = [];
  const rnd = (a, b) => a + Math.random() * (b - a);
  const wrap = (v, m) => ((v % m) + m) % m;                    // v folded into [0, m)
  const make = (y) => {
    const z = rnd(0.3, 1);                                     // depth: near particles are bigger, faster, move more
    return { x: rnd(0, W), y: y ?? rnd(0, H), z, vx: 0, vy: 0, s: rnd(0.6, 1) * z, c: Math.random() < 0.7 ? A : B,
             ph: rnd(0, 6.28), sp: rnd(0.4, 1) };
  };
  function size() {
    const px = LEVELS[level].px;
    W = innerWidth; H = innerHeight;
    cv.width = Math.round(W * px); cv.height = Math.round(H * px);
    ctx.setTransform(px, 0, 0, px, 0, 0);
    const want = Math.round(Math.min(140, (W * H) / 11000) * LEVELS[level].n);
    while (ps.length < want) ps.push(make());
    ps.length = want;
  }
  addEventListener("resize", size); size();

  const hero = document.querySelector(".hero .bgimg");
  let heroT = "";
  const mouse = { x: -999, y: -999, ex: 0, ey: 0, on: false };
  addEventListener("pointermove", (e) => { if (!cursorFx()) return; mouse.x = e.clientX; mouse.y = e.clientY; mouse.on = true; }, { passive: true });
  document.addEventListener("pointerleave", () => { mouse.on = false; mouse.x = mouse.y = -999; });

  function draw(t, dt) {
    ctx.clearRect(0, 0, W, H);
    const sy = scrollY, mx = mouse.on ? (mouse.x / W - 0.5) : 0, my = mouse.on ? (mouse.y / H - 0.5) : 0;
    mouse.ex += (mx - mouse.ex) * 0.05; mouse.ey += (my - mouse.ey) * 0.05;
    if (hero && !still) {                                        // written only when it changes (mouse and page at rest)
      const tr = `translate3d(${-mouse.ex * 16}px, ${sy * 0.35 - mouse.ey * 12}px, 0) scale(1.08)`;
      if (tr !== heroT) hero.style.transform = heroT = tr;
    }
    if (mouse.on) {                                              // soft light under the cursor
      const g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 160);
      g.addColorStop(0, A); g.addColorStop(1, "transparent");
      ctx.globalAlpha = 0.07; ctx.fillStyle = g; ctx.fillRect(mouse.x - 160, mouse.y - 160, 320, 320);
    }
    for (const p of ps) {
      // drift by kind; depth scales speed
      const k = dt * 0.06 * p.sp;
      if (KIND === "bubble") { p.y -= k * (0.6 + p.z) ; p.x += Math.sin(t * 0.001 + p.ph) * 0.15 * p.z; }
      else if (KIND === "ember") { p.y -= k * (0.4 + p.z * 0.8); p.x += Math.sin(t * 0.0013 + p.ph) * 0.2; }
      else if (KIND === "dust") { p.x += k * (0.5 + p.z); p.y += Math.sin(t * 0.0007 + p.ph) * 0.12; }
      else if (KIND === "firefly") { p.x += Math.cos(t * 0.0005 + p.ph) * 0.25 * p.z; p.y += Math.sin(t * 0.0007 + p.ph * 1.3) * 0.25 * p.z; }
      else { p.y += k * 0.08 * p.z; }
      // parallax: near particles shift more with scroll and the mouse
      let x = p.x - mouse.ex * 40 * p.z, y = p.y - (sy * 0.25 * p.z) % H - mouse.ey * 30 * p.z;
      y = wrap(y, H); x = wrap(x, W);
      // the cursor pushes particles aside
      if (mouse.on) {
        const dx = x - mouse.x, dy = y - mouse.y, d2 = dx * dx + dy * dy;
        if (d2 < 14400 && d2 > 1) { const d = Math.sqrt(d2), f = (1 - d / 120) * 0.9; p.vx += dx / d * f; p.vy += dy / d * f; }
      }
      p.x += p.vx; p.y += p.vy; p.vx *= 0.92; p.vy *= 0.92;
      if (p.y < -40 || p.y > H + 40 || p.x < -40 || p.x > W + 40) { p.x = wrap(p.x, W); p.y = wrap(p.y, H); }
      const tw = KIND === "star" || KIND === "firefly" ? 0.55 + 0.45 * Math.sin(t * 0.002 * p.sp + p.ph) : KIND === "ember" ? 0.6 + 0.4 * Math.sin(t * 0.006 + p.ph) : 1;
      const r = (KIND === "bubble" ? 7 : KIND === "dust" ? 1.6 : 2.2) * (0.5 + p.s);
      ctx.globalAlpha = (KIND === "bubble" ? 0.55 : 0.75) * tw * (0.35 + p.z * 0.65);
      if (KIND === "bubble") {
        ctx.strokeStyle = A; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.22, 0, 6.283); ctx.fill();
      } else {
        ctx.fillStyle = p.c; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
        if (KIND !== "dust" && p.z > 0.7) { ctx.globalAlpha *= 0.25; ctx.beginPath(); ctx.arc(x, y, r * 3, 0, 6.283); ctx.fill(); }
      }
    }
    ctx.globalAlpha = 1;
  }

  if (still) { draw(0, 0); addEventListener("resize", () => draw(0, 0)); return; }

  // frame rate over 2 s windows: under 45 fps, one level down; if that did not help, the screen is capped: go back, stop
  let winStart = 0, frames = 0, prevFps = 0, warm = 0, last = 0;
  function measure(now) {
    if (!winStart) { winStart = now; frames = 0; return; }
    frames++;
    const span = now - winStart; if (span < 2000) return;
    const fps = frames * 1000 / span; winStart = now; frames = 0;
    if (warm++ < 1 || locked) return;
    const was = level;
    if (prevFps && fps < prevFps * 1.1 && fps < 45) { level--; locked = true; }
    else if (fps < 45 && level < LEVELS.length - 1) { prevFps = fps; level++; }
    else { if (fps >= 45) locked = true; prevFps = 0; }
    if (level !== was) { size(); if (!cursorFx()) mouse.on = false; }
    try { localStorage.setItem(QKEY, JSON.stringify({ level, locked })); } catch {}
  }
  function frame(now) {
    const dt = Math.min(50, last ? now - last : 16); last = now;
    if (!document.hidden) { draw(now, dt); measure(now); }
    requestAnimationFrame(frame);
  }
  document.addEventListener("visibilitychange", () => { last = 0; winStart = 0; });
  requestAnimationFrame(frame);
})();
