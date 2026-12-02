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
  const fit = (el) => requestAnimationFrame(() => {
    el.style.setProperty("--tip-shift", "0px");
    const w = parseFloat(getComputedStyle(el, "::after").width) || 0, r = el.getBoundingClientRect();
    const mid = r.left + r.width / 2, vw = document.documentElement.clientWidth, pad = 8;
    const shift = Math.max(pad - (mid - w / 2), 0) - Math.max(mid + w / 2 - (vw - pad), 0);
    el.style.setProperty("--tip-shift", shift + "px");
  });
  for (const ev of ["pointerenter", "focusin", "touchstart"])
    document.addEventListener(ev, (e) => { const el = e.target.closest && e.target.closest("[data-tip]"); if (el) fit(el); }, { capture: true, passive: true });
})();
