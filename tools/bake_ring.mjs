// Photographs the 3D gold ring for browsers without a GPU (they show the still sky; cosmos.js stillRing() adds this photo).
//   cd tools && npm install && node bake_ring.mjs        -> ../media/sky/ring.webp, ring-phone.webp
// Needs Chrome and a GPU. Run it again after changing the ring or the hero text size.
import puppeteer from "puppeteer-core";
import * as cl from "chrome-launcher";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const K = 1.6;   // the photo spans K * R from the centre each way (the outer haze ends near 1.35 R); same K as in cosmos.js
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".webp": "image/webp", ".avif": "image/avif", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml" };
const server = http.createServer((req, res) => {
  const f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/\/$/, "/index.html"));
  if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}/`;
const chrome = await cl.launch({ chromeFlags: ["--headless=new", "--no-first-run", "--ignore-gpu-blocklist"] });
try {
  const b = await puppeteer.connect({ browserURL: `http://127.0.0.1:${chrome.port}` });
  const p = await b.newPage();
  // the ring as the real page sizes it: desktop 1280x900, phone 375x812
  for (const [name, w, h, phone, dpr] of [["ring", 1280, 900, false, 1.25], ["ring-phone", 375, 812, true, 2]]) {
    await p.setViewport({ width: w, height: h, isMobile: phone, hasTouch: phone });
    await p.goto(base, { waitUntil: "networkidle0" });
    await p.evaluate(() => document.fonts.ready);
    const R = await p.evaluate(() => {   // the same measure as heroCircle() in cosmos.js
      const boxes = [...document.querySelector(".hero").children].filter((e) => !e.classList.contains("scroll-hint")).map((e) => {
        const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
        return { l: b.left, r: b.right, t: b.top + scrollY, b: b.bottom + scrollY };
      }).filter((b) => b.r > b.l);
      const cx = innerWidth / 2, cy = (Math.min(...boxes.map((b) => b.t)) + Math.max(...boxes.map((b) => b.b))) / 2;
      let R = 0;
      for (const b of boxes) for (const x of [b.l, b.r]) for (const y of [b.t, b.b]) R = Math.max(R, Math.hypot(x - cx, y - cy));
      return Math.round(R + 30);
    });
    const S = Math.ceil(2 * K * R);
    await p.setViewport({ width: S, height: S, deviceScaleFactor: dpr, isMobile: false });
    await p.goto(`${base}?bake-ring=${R}${phone ? ",phone" : ""}`, { waitUntil: "networkidle0" });
    await p.addStyleTag({ content: "body::before, main, .foot, .bar { display: none !important; } html, body { background: #000 !important; }" });
    await new Promise((r) => setTimeout(r, 2500));   // the canvas fades in
    const ok = await p.evaluate(() => document.getElementById("cosmos")?.classList.contains("on"));
    if (!ok) throw new Error("the 3D sky did not start (no GPU?)");
    await p.screenshot({ path: path.join(root, "media", "sky", name + ".webp"), type: "webp", quality: 90 });
    console.log(name, "R =", R, "px, photo", S, "px at", dpr, "x");
  }
  await b.disconnect();
} finally { server.close(); try { await chrome.kill(); } catch {} }   // Windows may keep the temp profile locked a moment
