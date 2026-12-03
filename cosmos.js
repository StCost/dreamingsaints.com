import * as THREE from "three";

// A heavenly night sky: Milky Way, light falling from above, banks of clouds,
// classic five-pointed stars and a crown of twelve stars around the title.

const canvas = document.getElementById("cosmos");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
// ?bake-ring=R or ?bake-ring=R,phone: only the ring, radius R px, centred, on nothing (tools/bake_ring.mjs photographs it)
const bake = (() => {
  const v = new URLSearchParams(location.search).get("bake-ring");
  return v ? { R: +v.split(",")[0], narrow: v.includes("phone") } : null;
})();

// The circle around the hero text (kicker, title, text, buttons) in page pixels: the ring goes just outside it.
function heroCircle() {
  const hero = document.querySelector(".hero");
  if (!hero) return null;
  const boxes = [...hero.children].filter((e) => !e.classList.contains("scroll-hint")).map((e) => {
    const r = document.createRange();
    r.selectNodeContents(e);              // the text itself, not the full-width block
    const b = r.getBoundingClientRect();
    return { l: b.left, r: b.right, t: b.top + scrollY, b: b.bottom + scrollY };
  }).filter((b) => b.r > b.l);
  if (!boxes.length) return null;
  const cx = innerWidth / 2;
  const cy = (Math.min(...boxes.map((b) => b.t)) + Math.max(...boxes.map((b) => b.b))) / 2;
  let R = 0;
  for (const b of boxes) for (const x of [b.l, b.r]) for (const y of [b.t, b.b]) R = Math.max(R, Math.hypot(x - cx, y - cy));
  return { cx, cy, R: R + 30 };           // clear space between the text and the ring, plus the crown stars
}

// Without the 3D sky: a photo of the same ring (media/sky/ring*.webp, made by tools/bake_ring.mjs), added onto the still sky.
// The photo is on black and drawn with additive blending, as the 3D ring is. It is drawn in a canvas, not an <img>.
function stillRing() {
  if (canvas.dataset.halo === "off") return;
  const RING = { desk: { src: "media/sky/ring.webp", K: 1.6 }, phone: { src: "media/sky/ring-phone.webp", K: 1.6 } };   // K: as in tools/bake_ring.mjs
  const c = document.createElement("canvas");
  c.className = "still-ring"; c.setAttribute("aria-hidden", "true");
  let img = null, kind = "";
  const draw = () => {
    const h = heroCircle();
    if (!h) return;
    const k = innerWidth < 700 ? "phone" : "desk", r = RING[k];
    if (k !== kind) { kind = k; img = new Image(); img.onload = draw; img.src = r.src; return; }
    if (!img.complete || !img.naturalWidth) return;
    const half = r.K * h.R, px = Math.min(devicePixelRatio, 2);
    c.style.left = h.cx - half + "px"; c.style.top = h.cy - half + "px";
    c.style.width = c.style.height = 2 * half + "px";
    c.width = c.height = Math.round(2 * half * px);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    if (!c.isConnected) document.body.prepend(c);
  };
  draw();
  addEventListener("resize", draw);
  if (document.fonts) document.fonts.ready.then(draw);
}

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: "high-performance" });
} catch {
  canvas.remove(); stillRing(); // the still sky picture behind it (body::before) stays
  throw new Error("WebGL unavailable");
}
{ // no GPU (WebGL drawn by the CPU): the 3D sky would freeze the page for seconds, so keep the still sky
  const gl = renderer.getContext(), info = gl.getExtension("WEBGL_debug_renderer_info");
  const name = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(name)) {
    renderer.dispose(); canvas.remove(); stillRing();
    throw new Error("software WebGL: " + name);
  }
}
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
renderer.autoClear = false;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, 1, 0.1, 400);
camera.position.set(0, 0, 12);

// Seeded random so every visit sees the same sky.
let seed = 7;
const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const gauss = () => (rand() + rand() + rand() - 1.5) / 1.5;

/* ---------- sky: gradient, Milky Way, rays from above, clouds ---------- */
const sky = new THREE.Mesh(
  new THREE.PlaneGeometry(2, 2),
  new THREE.ShaderMaterial({
    depthWrite: false,
    depthTest: false,
    uniforms: {
      uTime: { value: 0 }, uScroll: { value: 0 }, uEnd: { value: 9 }, uAspect: { value: 1 },
      uMouse: { value: new THREE.Vector2() }, uOct: { value: 5 },
    },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }",
    fragmentShader: /* glsl */ `
      precision highp float;
      varying vec2 vUv;
      uniform float uTime, uScroll, uEnd, uAspect;
      uniform vec2 uMouse;
      uniform int uOct;
      // no sin(): the sin hash turns blocky on phone GPUs with weak float precision
      float hash(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
      float noise(vec2 p){
        vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y);
      }
      float fbm(vec2 p){ float v = 0., a = .5; for(int i=0;i<5;i++){ if(i >= uOct) break; v += a*noise(p); p = p*2.03 + 17.1; a *= .5; } return v; }

      void main(){
        vec2 p = (vUv - .5) * vec2(uAspect, 1.) * 2.;
        vec2 m = uMouse * .04;
        float t = uTime;

        // night sky, deep blue above, lavender toward the clouds
        vec3 col = mix(vec3(.10, .08, .22), vec3(.03, .05, .15), smoothstep(0., .55, vUv.y));
        col = mix(col, vec3(.01, .018, .06), smoothstep(.5, 1., vUv.y));

        // the Milky Way, a soft diagonal band with dark lanes
        vec2 q = p + m + vec2(0., uScroll * .35);
        vec2 dir = vec2(.85, .53);
        float across = dot(q, vec2(-dir.y, dir.x)) - .25, along = dot(q, dir);
        float band = exp(-across*across*3.);
        float mw = fbm(vec2(along*1.3, across*3.) + 4.);
        float lanes = smoothstep(.45, .7, fbm(vec2(along*3., across*8.) + 11.));
        col += vec3(.32, .4, .78) * band * mw * .55 * (1. - lanes*.65);
        col += vec3(.95, .85, .7) * exp(-across*across*16.) * mw * .1;

        // light falling from above: a glow and slow god rays
        vec2 d = p - vec2(0., 1.45);
        float ang = atan(d.x, -d.y);
        float rays = smoothstep(.4, .8, fbm(vec2(ang*7. + t*.025, t*.04)));
        float hero = 1. - smoothstep(0., 1.4, uScroll) * .65;
        col += vec3(1., .88, .62) * rays * exp(-length(d)*.95) * .38 * hero;
        col += vec3(1., .86, .62) * exp(-length(d)*1.7) * .3;
        // warm light behind the title
        float r = length((p - vec2(0., .08 + uScroll*2.)) * vec2(.8, 1.));
        col += vec3(1., .84, .55) * .13 * exp(-r*r*2.2);

        // thin high wisps drifting across the page
        float w = fbm(vec2(p.x*.7 + t*.012, (p.y + uScroll*1.2)*3.2 + 3.));
        col += vec3(.55, .6, .9) * smoothstep(.55, .85, w) * .09;

        // banks of clouds: under the hero, sinking as you rise; again at the end of the page
        float base = max(-.58 - uScroll*1.15, -1.3 + (1. - smoothstep(0., 1.1, uEnd)) * .58);
        for (int i = 0; i < 3; i++) {
          float k = float(i);
          float sc = 1.6 - k*.35, sp = .008 + k*.008;
          float b = base + .2 - k*.13;
          vec2 cp = vec2(p.x + m.x*(k+1.) + t*sp, p.y - b);
          float top = .15*fbm(vec2(cp.x*sc*.7, k*5.)) + .06*fbm(vec2(cp.x*sc*2.2, k*5. + 9.));
          float bill = fbm(cp*sc*2.6 + vec2(0., k*7.)) + .35*fbm(cp*sc*7. + vec2(k*3., 1.));
          float dd = top + (bill - .68)*.26 - cp.y;         // > 0 inside the cloud
          float a = smoothstep(0., .035, dd);
          float rim = exp(-max(dd, 0.)*7.);                 // sunlit tops
          float glowX = .6 + .6*exp(-p.x*p.x*.6);           // brightest under the light
          vec3 lit = vec3(1., .93, .82) * glowX;
          vec3 shade = mix(vec3(.32, .32, .58), vec3(.09, .09, .24), smoothstep(0., .45, dd));
          vec3 c = mix(shade, lit, rim*.85);
          c = mix(c, col, .4 - k*.15);                      // back banks fade into the sky
          col = mix(col, c, a * (.7 + k*.12));
        }

        gl_FragColor = vec4(col, 1.);
      }`,
  })
);
const bgScene = new THREE.Scene();
bgScene.add(sky);
const bgCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

/* ---------- particles move aside around the cursor (or the last touch) ---------- */
const push = { uCursor: { value: new THREE.Vector2(9, 9) }, uAspect: { value: 1 }, uPush: { value: 0 } };
const PUSH_GLSL = /* glsl */ `
  uniform vec2 uCursor; uniform float uAspect, uPush;
  vec4 pushAway(vec4 clip){
    vec2 ndc = clip.xy / clip.w;
    vec2 d = (ndc - uCursor) * vec2(uAspect, 1.);   // in screen-shaped units
    // a gentle lens: r -> r * (1 + s * exp(-(r/R)^2)). Nothing moves at the cursor itself, so there is no hole
    // and no hard ring; the area around it just thins out evenly and blends back into the sky by ~2R.
    float R = .2, s = .9 * uPush;
    float q = dot(d, d) / (R * R);
    ndc += d * (s * exp(-q)) / vec2(uAspect, 1.);
    return vec4(ndc * clip.w, clip.zw);
  }`;

/* ---------- tiny round stars (size falls off with distance) ---------- */
function dotMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uPx: { value: renderer.getPixelRatio() }, ...push },
    vertexShader: /* glsl */ `
      attribute float aSize; attribute float aPhase; attribute vec3 aColor;
      uniform float uTime, uPx;
      varying vec3 vColor; varying float vTw;
      ${PUSH_GLSL}
      void main(){
        vec4 mv = modelViewMatrix * vec4(position, 1.);
        vTw = .55 + .45 * sin(uTime * (1.2 + aPhase) + aPhase * 40.);
        vColor = aColor;
        gl_PointSize = aSize * uPx * (60. / -mv.z);
        gl_Position = pushAway(projectionMatrix * mv);
      }`,
    fragmentShader: /* glsl */ `
      varying vec3 vColor; varying float vTw;
      void main(){
        vec2 c = gl_PointCoord - .5;
        float d = length(c);
        float a = (exp(-d*d*60.) + exp(-d*d*12.) * .45) * vTw;
        if (a < .01) discard;
        gl_FragColor = vec4(vColor * a, a);
      }`,
  });
}

/* ---------- classic five-pointed stars (fixed size on screen) ---------- */
function starMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uPx: { value: renderer.getPixelRatio() }, ...push },
    vertexShader: /* glsl */ `
      attribute float aSize; attribute float aPhase; attribute vec3 aColor;
      uniform float uTime, uPx;
      varying vec3 vColor; varying float vTw; varying float vRot;
      ${PUSH_GLSL}
      void main(){
        vec4 mv = modelViewMatrix * vec4(position, 1.);
        vTw = .62 + .38 * sin(uTime * (.7 + aPhase * 1.4) + aPhase * 50.);
        vRot = (aPhase - .5) * .5 + sin(uTime * .25 + aPhase * 9.) * .06;
        vColor = aColor;
        gl_PointSize = aSize * uPx * (.9 + .1 * vTw);
        gl_Position = pushAway(projectionMatrix * mv);
      }`,
    fragmentShader: /* glsl */ `
      varying vec3 vColor; varying float vTw; varying float vRot;
      // signed distance to a five-pointed star (outer radius r, inner/outer ratio rf)
      float star5(vec2 p, float r, float rf){
        const vec2 k1 = vec2(.809016994, -.587785252);
        const vec2 k2 = vec2(-.809016994, -.587785252);
        p.x = abs(p.x);
        p -= 2. * max(dot(k1, p), 0.) * k1;
        p -= 2. * max(dot(k2, p), 0.) * k2;
        p.x = abs(p.x);
        p.y -= r;
        vec2 ba = rf * vec2(-k1.y, k1.x) - vec2(0., 1.);
        float h = clamp(dot(p, ba) / dot(ba, ba), 0., r);
        return length(p - ba * h) * sign(p.y * ba.x - p.x * ba.y);
      }
      void main(){
        vec2 c = (gl_PointCoord - .5) * vec2(1., -1.);
        float s = sin(vRot), co = cos(vRot);
        c = mat2(co, -s, s, co) * c;
        float d = star5(c, .3, .42);
        float body = smoothstep(.02, -.01, d);
        float glow = exp(-max(d, 0.) * 16.) * .5 + exp(-dot(c, c) * 30.) * .3;
        vec3 col = mix(vColor, vec3(1.), body * .55);
        float a = (body + glow * (1. - body)) * vTw;
        if (a < .01) discard;
        gl_FragColor = vec4(col * a, a);
      }`,
  });
}

function cloud(count, place) {
  const pos = new Float32Array(count * 3), col = new Float32Array(count * 3);
  const size = new Float32Array(count), phase = new Float32Array(count);
  const c = new THREE.Color(), p = new THREE.Vector3();
  for (let i = 0; i < count; i++) {
    const s = place(i, p, c);
    pos.set([p.x, p.y, p.z], i * 3);
    col.set([c.r, c.g, c.b], i * 3);
    size[i] = s;
    phase[i] = rand();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
  g.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
  g.setAttribute("aPhase", new THREE.BufferAttribute(phase, 1));
  return g;
}

/* ---------- far star dust ---------- */
const dotTints = [0xffffff, 0xdce6ff, 0xfff0d6, 0xc4d4ff];
const dots = new THREE.Points(
  cloud(6500, (i, p, c) => {
    const u = rand() * 2 - 1, th = rand() * Math.PI * 2, r = 60 + rand() * 120;
    const s = Math.sqrt(1 - u * u);
    p.set(s * Math.cos(th) * r, u * r, s * Math.sin(th) * r - 40);
    c.set(dotTints[(rand() * dotTints.length) | 0]);
    return rand() < 0.03 ? 8 + rand() * 5 : 2.2 + rand() * 3.6;
  }),
  dotMaterial()
);
scene.add(dots);

/* ---------- five-pointed stars scattered over the sky ---------- */
const starTints = [0xfff4d6, 0xf4d58d, 0xffffff, 0xdfe8ff];
const stars = new THREE.Points(
  cloud(70, (i, p, c) => {
    do p.set((rand() - 0.5) * 90, 24 - rand() * 60, -30 - rand() * 10);
    while (Math.abs(p.x) < 19 && Math.abs(p.y) < 12); // keep the hero text clear
    c.set(starTints[(rand() * starTints.length) | 0]);
    const big = rand();
    return big < 0.1 ? 30 + rand() * 12 : big < 0.4 ? 16 + rand() * 8 : 8 + rand() * 6;
  }),
  starMaterial()
);
scene.add(stars);

/* ---------- golden halo and a crown of twelve stars around the title ---------- */
const halo = new THREE.Group();
const gold = new THREE.Color(0xf4d58d), white = new THREE.Color(0xfff8e6);
halo.add(
  new THREE.Points(
    cloud(4200, (i, p, c) => {
      const a = rand() * Math.PI * 2;
      const band = i < 3000;
      const r = band ? 5.2 + gauss() * 0.12 : 5.9 + gauss() * 0.5;
      p.set(Math.cos(a) * r, Math.sin(a) * r, gauss() * (band ? 0.08 : 0.4));
      c.copy(gold).lerp(white, rand() * 0.5);
      if (!band) c.multiplyScalar(0.5);
      return band ? 1.6 + rand() * 2.2 : 1 + rand() * 1.5;
    }),
    dotMaterial()
  )
);
const crown = new THREE.Points(
  cloud(12, (i, p, c) => {
    const a = (i / 12) * Math.PI * 2 + Math.PI / 2;
    p.set(Math.cos(a) * 5.2, Math.sin(a) * 5.2, 0);
    c.set(0xfff0c8);
    return 30;
  }),
  starMaterial()
);
halo.add(crown);
halo.rotation.x = 0.18;
halo.visible = canvas.dataset.halo !== "off"; // subpages can turn the ring off
scene.add(halo);

/* ---------- motes of light rising slowly ---------- */
const motes = new THREE.Points(
  cloud(700, (i, p, c) => {
    p.set((rand() - 0.5) * 40, (rand() - 0.5) * 60, rand() * 10 - 4);
    c.set(rand() < 0.65 ? 0xf4d58d : 0xdfe8ff).multiplyScalar(0.7);
    return 1.2 + rand() * 1.8;
  }),
  dotMaterial()
);
scene.add(motes);

const animated = [dots, stars, motes, ...halo.children];

/* ---------- shooting stars ---------- */
// the comet flies along STREAK_V; its tail points back along the path, bright head fading to a dark tail
const STREAK_V = new THREE.Vector2(-26, -10);
const tail = STREAK_V.clone().normalize().multiplyScalar(-3.4);
const streakGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(tail.x, tail.y, 0)]);
streakGeo.setAttribute("color", new THREE.Float32BufferAttribute([1, 0.95, 0.82, 0, 0, 0], 3));
const streakMat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending });
const streak = new THREE.Line(streakGeo, streakMat);
if (bake) for (const o of [bgScene, dots, stars, motes, streak]) o.visible = false;
streak.position.z = -20;
scene.add(streak);
let streakT = 99, nextStreak = 3;

/* ---------- input, scroll, resize ---------- */
const mouse = new THREE.Vector2(), mouseEase = new THREE.Vector2();
const cursor = new THREE.Vector2(9, 9), cursorEase = new THREE.Vector2(9, 9);
let pushOn = 0;
const onPointer = (e) => {
  if (!cursorFx()) return;                // no cursor effects with reduced motion, on touch screens or weak machines
  mouse.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  if (!pushOn) cursorEase.copy(mouse);   // first contact: start right there
  cursor.copy(mouse); pushOn = 1;        // a touch stays as the last spot
  if (still) redraw();
};
addEventListener("pointermove", onPointer, { passive: true });
addEventListener("pointerdown", onPointer, { passive: true });
let scroll = 0, toEnd = 9;
const readScroll = () => {
  scroll = scrollY / innerHeight;
  toEnd = (document.documentElement.scrollHeight - scrollY - innerHeight) / innerHeight;
};
addEventListener("scroll", readScroll, { passive: true });

// Size and place the ring so that every line of the hero (kicker, title, text, buttons) sits inside it.
const RING_INNER = 5.05;        // inner edge of the ring band, crown stars included (world units)
let ppu = 1, haloY = 0;         // screen pixels per world unit at the ring's depth
function fitHalo() {
  const h = innerHeight;
  ppu = (h / 2) / (Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.position.z);
  if (!halo.visible) return;
  const hc = bake ? { cy: h / 2, R: bake.R } : heroCircle();
  if (!hc) return;
  const { cy, R } = hc;
  halo.scale.setScalar(R / (RING_INNER * ppu) / 0.96); // 0.96: the ring tilts a little with the mouse
  haloY = -(cy - h / 2) / ppu;
}
if (document.fonts) document.fonts.ready.then(fitHalo);
addEventListener("load", fitHalo);

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = (bake ? bake.narrow : w < 700) ? 75 : 60;
  camera.updateProjectionMatrix();
  sky.material.uniforms.uAspect.value = w / h;
  push.uAspect.value = w / h;
  const narrow = bake ? bake.narrow : w < 700;
  fitHalo();
  const px = renderer.getPixelRatio();
  halo.children[0].material.uniforms.uPx.value = px * (narrow ? 0.5 : 1);
  crown.material.uniforms.uPx.value = px * (narrow ? 0.6 : 1);
  stars.material.uniforms.uPx.value = px * (narrow ? 0.75 : 1);
  readScroll();
}
addEventListener("resize", resize);
resize();

/* ---------- quality: start by device, then step down while the frame rate stays low ---------- */
// px: render resolution, oct: noise octaves in the sky, dots/motes: share of particles drawn, haze: soft glow around the ring
const DPR = devicePixelRatio || 1;
const LEVELS = [
  { px: Math.min(DPR, 1.75), oct: 5, dots: 1, motes: 1, haze: true },
  { px: Math.min(DPR, 1.25), oct: 5, dots: 1, motes: 1, haze: true },
  { px: Math.min(DPR, 1), oct: 4, dots: 0.6, motes: 0.6, haze: true },
  { px: Math.min(DPR, 0.75), oct: 4, dots: 0.4, motes: 0.4, haze: false },
  { px: Math.min(DPR, 0.5), oct: 3, dots: 0.3, motes: 0.3, haze: false },
];
const QKEY = "ds-quality";
const coarse = matchMedia("(pointer: coarse)").matches;
let level = coarse ? 2 : 0, locked = false;
try { const q = JSON.parse(localStorage.getItem(QKEY)); if (q && q.level >= 0 && q.level < LEVELS.length) ({ level, locked } = q); } catch {}
function cursorFx() { return !still && !coarse && level < 3; }
function applyQuality() {
  const q = LEVELS[level];
  if (!cursorFx()) { mouse.set(0, 0); cursor.set(9, 9); pushOn = 0; }
  renderer.setPixelRatio(q.px);
  sky.material.uniforms.uOct.value = q.oct;
  dots.geometry.setDrawRange(0, Math.round(6500 * q.dots));
  motes.geometry.setDrawRange(0, Math.round(700 * q.motes));
  halo.children[0].geometry.setDrawRange(0, q.haze ? 4200 : 3000); // the first 3000 points are the ring band
  resize();
}
applyQuality();

// Frame rate over 2 s windows. Below 45 fps: one level down. If that brought nothing,
// the screen is capped (battery saver at 30 Hz), not overloaded: go back up and stop adjusting.
let winStart = 0, winFrames = 0, prevFps = 0, fps = 0, warm = 0;
function measure(now) {
  if (!winStart) { winStart = now; winFrames = 0; return; }
  winFrames++;
  const span = now - winStart;
  if (span < 2000) return;
  fps = (winFrames * 1000) / span;
  winStart = now; winFrames = 0;
  if (warm++ < 1 || locked) return;          // skip the first window (loading)
  const was = level;
  if (prevFps && fps < prevFps * 1.1 && fps < 45) {
    level--; locked = true;                  // stepping down did not help
  } else if (fps < 45 && level < LEVELS.length - 1) {
    prevFps = fps; level++;
  } else {
    if (fps >= 45) locked = true;
    prevFps = 0;
  }
  if (level !== was) applyQuality();
  try { localStorage.setItem(QKEY, JSON.stringify({ level, locked })); } catch {}
}

/* ---------- ?perf: frame rate, quality and page timings on screen ---------- */
let firstFrame = 0;
if (/[?&]perf\b/.test(location.search)) {
  const box = document.createElement("pre");
  box.style.cssText = "position:fixed;left:8px;bottom:8px;z-index:99;margin:0;padding:6px 8px;font:12px/1.35 monospace;color:#fff;background:rgba(0,0,0,.7);pointer-events:none";
  document.body.append(box);
  const ms = (v) => (v ? Math.round(v) + " ms" : "-");
  let fcp = 0, lcp = 0;
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.name === "first-contentful-paint") fcp = e.startTime; }).observe({ type: "paint", buffered: true }); } catch {}
  try { new PerformanceObserver((l) => { const e = l.getEntries(); lcp = e[e.length - 1].startTime; }).observe({ type: "largest-contentful-paint", buffered: true }); } catch {}
  const show = () => {
    const n = performance.getEntriesByType("navigation")[0] || {};
    box.textContent = [
      `fps ${fps ? fps.toFixed(0) : "…"}${still ? " (reduced motion: draws on touch only)" : ""}`,
      `quality ${level}/${LEVELS.length - 1}${locked ? " fixed" : ""}  px ${renderer.getPixelRatio()}  ${canvas.width}x${canvas.height}`,
      `server ${ms(n.responseStart)}  first paint ${ms(fcp)}  largest ${ms(lcp)}`,
      `page ready ${ms(n.domContentLoadedEventEnd)}  loaded ${ms(n.loadEventEnd)}  sky ${ms(firstFrame)}`,
      `reset quality: ?perf&reset`,
    ].join("\n");
  };
  if (/[?&]reset\b/.test(location.search)) { try { localStorage.removeItem(QKEY); } catch {} }
  setInterval(show, 500); show();
}

/* ---------- loop ---------- */
const clock = new THREE.Clock();
let t = 0;
let pending = 0;
function redraw() { if (!pending) pending = requestAnimationFrame(() => { pending = 0; frame(); }); }
function frame(now) {
  if (!firstFrame) { firstFrame = performance.now(); requestAnimationFrame(() => canvas.classList.add("on")); } // fade in over the still sky
  if (now && !still) measure(now);
  const dt = Math.min(clock.getDelta(), 0.05);
  t += dt;
  if (bake) t = 0;   // the ring at rest
  if (still) mouseEase.copy(mouse); else mouseEase.lerp(mouse, 0.04);
  cursorEase.lerp(cursor, still ? 1 : 0.18);
  push.uCursor.value.copy(cursorEase);
  push.uPush.value += (pushOn - push.uPush.value) * (still ? 1 : 0.06);

  const u = sky.material.uniforms;
  u.uTime.value = t;
  u.uScroll.value = scroll;
  u.uEnd.value = toEnd;
  u.uMouse.value.copy(mouseEase);
  for (const o of animated) o.material.uniforms.uTime.value = t;

  halo.rotation.z = t * 0.04;
  halo.rotation.y = mouseEase.x * 0.25;
  // the ring scrolls away with the hero text (the camera also sinks 1.5 units per screen)
  halo.position.y = haloY + scroll * (innerHeight / ppu - 1.5);
  motes.position.y = (t * 0.15 + scroll * 6) % 30 - 15;
  dots.rotation.y = t * 0.003;

  camera.position.x = mouseEase.x * 0.8;
  camera.position.y = mouseEase.y * 0.5 - scroll * 1.5;
  camera.lookAt(0, -scroll * 1.5, 0);

  streakT += dt;
  if (streakT > nextStreak) {
    streakT = 0;
    nextStreak = 4 + Math.random() * 7;
    // high in the sky, above the hero text
    streak.position.set(8 + Math.random() * 14, 16 + Math.random() * 4 - scroll * 1.5, -20);
  }
  streakMat.opacity = streakT < 0.9 ? Math.sin((streakT / 0.9) * Math.PI) * 0.8 : 0;
  streak.position.x += dt * STREAK_V.x;
  streak.position.y += dt * STREAK_V.y;

  renderer.clear();
  renderer.render(bgScene, bgCam);
  renderer.render(scene, camera);
}

if (still) {
  frame();
  addEventListener("resize", redraw);
  addEventListener("scroll", redraw, { passive: true });
} else {
  renderer.setAnimationLoop(frame);
  document.addEventListener("visibilitychange", () => {
    renderer.setAnimationLoop(document.hidden ? null : frame);
    clock.getDelta(); winStart = 0;          // don't count the time spent hidden
  });
}
