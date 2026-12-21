// Behaviour of anchors.js (the section links shared by every studio site).
// ANCHORS_JS=<path> tests another copy of the script (default: ../../anchors.js).
const { test, expect } = require("@playwright/test");
const fs = require("fs");
const path = require("path");

const SCRIPT = path.resolve(process.env.ANCHORS_JS || path.join(__dirname, "..", "..", "anchors.js"));
const ORIGIN = "http://127.0.0.1:4173";
const PAGE = (inHead) => `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
${inHead ? `<script src="/anchors.js"></script>` : `<script src="/anchors.js" defer></script>`}
<style>body{font:16px system-ui;margin:0;padding:12px}section{margin:0 0 60px}h2{margin:0 0 8px}</style></head>
<body><h1>Test page</h1>
<section id="alpha"><h2>Alpha section</h2><p>Some text here.</p></section>
<section id="beta"><h2>Beta section</h2><p>More text here.</p></section></body></html>`;

test.beforeEach(async ({ page }) => {
  await page.route(`${ORIGIN}/**`, (route) => {
    const p = new URL(route.request().url()).pathname;
    if (p === "/anchors.js") return route.fulfill({ contentType: "text/javascript", body: fs.readFileSync(SCRIPT, "utf8") });
    return route.fulfill({ contentType: "text/html", body: PAGE(p === "/head.html") });
  });
  // records every clipboard write and whether it ran inside the user's gesture (the same task as the click/keydown)
  await page.addInitScript(() => {
    window.__w = []; window.__mode = "ok"; window.__ec = [];
    const flag = () => { window.__g = true; setTimeout(() => { window.__g = false; }, 0); };
    addEventListener("click", flag, true); addEventListener("keydown", flag, true);
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
      writeText: (t) => { window.__w.push({ t, gesture: !!window.__g }); return window.__mode === "reject" ? Promise.reject(new Error("denied")) : Promise.resolve(); } } });
    const orig = document.execCommand.bind(document);
    document.execCommand = (c) => {
      if (c !== "copy" || window.__ec === null) return orig(c);
      window.__ec.push({ active: document.activeElement && document.activeElement.tagName, gesture: !!window.__g });
      return window.__ecResult !== false;
    };
  });
});

const open = async (page, file = "page.html") => {
  await page.goto(`${ORIGIN}/${file}`);
  await expect(page.locator("h2.hl-head").first()).toBeVisible({ timeout: 6000 });
};
const tipText = (page) => page.locator(".hl-tip").textContent();
const writes = (page) => page.evaluate(() => window.__w);

test("a tap copies the section link inside the tap itself", async ({ page }) => {
  await open(page);
  await page.locator("h2", { hasText: "Beta" }).tap();
  await expect.poll(() => writes(page).then((w) => w.length)).toBe(1);
  const [w] = await writes(page);
  expect(w.t).toBe(`${ORIGIN}/page.html#beta`);
  expect(w.gesture, "copy must run in the user's gesture (iOS Safari refuses it later)").toBe(true);
  await expect(page.locator(".hl-tip.on")).toHaveText("Link copied");
  expect(new URL(page.url()).hash).toBe("#beta");
});

test("a double click 400 ms apart selects the word and copies once", async ({ page }) => {
  await open(page);
  const b = await page.locator("h2", { hasText: "Alpha" }).boundingBox();
  const x = b.x + 20, y = b.y + b.height / 2;
  await page.mouse.click(x, y);
  await page.waitForTimeout(400);
  await page.mouse.move(x, y);
  await page.mouse.down({ clickCount: 2 });
  await page.mouse.up({ clickCount: 2 });      // the second click of a double click: detail 2
  await page.waitForTimeout(500);
  expect((await writes(page)).length).toBe(1);
  expect(await page.evaluate(() => String(getSelection()).trim())).not.toBe("");
});

test("a double click at once copies once", async ({ page }) => {
  await open(page);
  await page.locator("h2", { hasText: "Alpha" }).dblclick();
  await page.waitForTimeout(500);
  expect((await writes(page)).length).toBe(1);
});

test("Enter on a focused heading copies; holding it does not repeat", async ({ page }) => {
  await open(page);
  await page.locator("h2", { hasText: "Alpha" }).focus();
  await page.keyboard.press("Enter");
  await expect.poll(() => writes(page).then((w) => w.length)).toBe(1);
  expect((await writes(page))[0].gesture).toBe(true);
  await page.evaluate(() => { window.__w = []; });
  await page.locator("h2", { hasText: "Alpha" }).dispatchEvent("keydown", { key: "Enter", repeat: true, bubbles: true });
  await page.waitForTimeout(300);
  expect((await writes(page)).length).toBe(0);
});

test("when the clipboard API refuses, the fallback copies and keeps keyboard focus", async ({ page }) => {
  await open(page);
  await page.evaluate(() => { window.__mode = "reject"; });
  const h = page.locator("h2", { hasText: "Alpha" });
  await h.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator(".hl-tip.on")).toHaveText("Link copied");
  const ec = await page.evaluate(() => window.__ec);
  expect(ec.length).toBe(1);
  expect(ec[0].active).toBe("TEXTAREA");
  expect(await page.evaluate(() => document.activeElement.textContent.trim())).toBe("Alpha section");
});

test("when nothing can copy, a failure note shows", async ({ page }) => {
  await open(page);
  await page.evaluate(() => { window.__mode = "reject"; window.__ecResult = false; });
  await page.locator("h2", { hasText: "Beta" }).tap();
  await expect(page.locator(".hl-tip.on")).toContainText(/couldn.t copy/i);
});

test("the script loads clean in <head> without defer", async ({ page }) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await open(page, "head.html");
  await page.locator("h2", { hasText: "Alpha" }).tap();
  await expect(page.locator(".hl-tip.on")).toHaveText("Link copied");
  expect(errors).toEqual([]);
});

test("only the visible heading takes clicks, not the whole row", async ({ page }) => {
  await open(page);
  const h = page.locator("h2", { hasText: "Alpha" });
  const box = await h.boundingBox(), text = await h.evaluate((e) => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().width; });
  expect(box.width).toBeLessThanOrEqual(text + 2);
  await page.mouse.click(page.viewportSize().width - 20, box.y + box.height / 2);
  expect(await writes(page)).toHaveLength(0);
});

test("a centred heading stays centred, and a heading drawn as a full-width plate keeps its width", async ({ page }) => {
  await page.route(`${ORIGIN}/plates.html`, (r) => r.fulfill({ contentType: "text/html",
    body: PAGE(false).replace("</style>", "#alpha h2{text-align:center}#beta h2{border-bottom:1px solid;}</style>") }));
  await open(page, "plates.html");
  const vw = page.viewportSize().width;
  const a = await page.locator("#alpha h2").boundingBox();
  expect(a.width).toBeLessThan(vw / 2 + 60);
  expect(Math.abs(a.x + a.width / 2 - vw / 2)).toBeLessThanOrEqual(2);
  expect((await page.locator("#beta h2").boundingBox()).width).toBeGreaterThan(vw - 40);
});

test("copies of the script in the other repos match this one", async () => {
  const dev = path.resolve(__dirname, "..", "..", "..");
  const names = ["ball-aqua-site", "rising-bonevr-site", "total-overdose-together-site", "whomers-ate-my-lawn-site",
    "collapse-machine-site", "collapse-machine-2d-site", "most-wanted-together-site"].map((r) => path.join(dev, r, "anchors.js"))
    .concat(path.join(dev, "dreamingsaints-blog", "theme", "anchors.js"));
  const norm = (f) => fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n");
  const want = norm(path.join(__dirname, "..", "..", "anchors.js"));
  const found = names.filter((f) => fs.existsSync(f));
  test.skip(!found.length, "sibling repos not checked out here");
  for (const f of found) expect(norm(f), f).toBe(want);
});
