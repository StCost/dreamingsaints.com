// Game card carousels: one image loads up front; the rest load only when someone reaches for them.
// Lines at the bottom: hover or click to show that image. Columns on the left and right edge: previous / next.
for (const box of document.querySelectorAll(".shots")) {
  const game = box.dataset.game, count = +box.dataset.count;
  const img = box.querySelector("img");
  const src = (i) => `media/games/${game}-${i}.jpg`;
  let cur = 0, warmed = false;

  const lines = document.createElement("div");
  lines.className = "lines";
  for (let i = 0; i < count; i++) {
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-label", `Image ${i + 1} of ${count}`);
    b.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") show(i); });
    b.addEventListener("click", (e) => show(e.pointerType !== "mouse" && i === cur ? (i + 1) % count : i));
    lines.appendChild(b);
  }
  const edge = (cls, step, label) => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "edge " + cls; b.setAttribute("aria-label", label);
    b.addEventListener("click", () => show((cur + step + count) % count));
    return b;
  };
  box.append(edge("prev", -1, "Previous image"), edge("next", 1, "Next image"), lines);

  // preload the other images the first time a pointer or focus comes near this card
  const warm = () => {
    if (warmed) return;
    warmed = true;
    for (let i = 1; i < count; i++) new Image().src = src(i);
  };
  box.addEventListener("pointerenter", warm);
  box.addEventListener("focusin", warm);
  box.addEventListener("touchstart", warm, { passive: true });

  function show(i) {
    warm();
    cur = i;
    img.src = src(i);
    lines.querySelectorAll("button").forEach((b, j) => b.classList.toggle("on", j === i));
  }
  lines.firstChild.classList.add("on");

  // a card with its own page: clicking the picture (not the carousel controls) opens it
  if (box.dataset.href) {
    img.style.cursor = "pointer";
    img.addEventListener("click", () => { location.href = box.dataset.href; });
  }
}
