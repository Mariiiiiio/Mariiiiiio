// Renders the space banner's assets from the portfolio repo (its avatar and Earth texture) into assets/fx:
//   avatar.png  the owner's avatar floating in zero g, as pixel-art frames in one strip (transparent)
//   earth.png   the Earth's day map, pixelated to 256x128 for a slowly scrolling globe
//   space.json  frame size, count and fps, for gen.py
// usage: node space.mjs   (PORTFOLIO = the portfolio checkout, default ../Mariiiiiio_portfolio; needs ffmpeg and Chrome)
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { extname, join, resolve } from "node:path";

const ROOT = resolve(process.env.PORTFOLIO ?? "../Mariiiiiio_portfolio");
const { chromium } = await import(join(ROOT, "node_modules/playwright/index.mjs"));
const PH = 84, N = 32, FPS = 8; // 84 px tall (drawn at 2x), a 4 s loop
const TYPES = { ".js": "text/javascript", ".glb": "model/gltf-binary", ".webp": "image/webp" };

// Runs in Chrome: poses the rigged avatar, renders it supersampled, then averages down to PH px with hard alpha.
const PAGE = `<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { loadAvatar, posedBox } from '/src/avatar.js';
const PH = ${PH}, N = ${N}, S = 8; // S = supersampling before the pixel downsample
const tl = new THREE.TextureLoader();
const load = (u) => { const t = tl.load(u); if (u.includes('color')) t.colorSpace = THREE.SRGBColorSpace; return t; };
const av = await loadAvatar({ load });
await new Promise((r) => setTimeout(r, 1500)); // textures
const scene = new THREE.Scene(); scene.add(av.root);
scene.add(new THREE.AmbientLight(0x8fa4c0, 0.9));
const sun = new THREE.DirectionalLight(0xfff1dc, 2.6); sun.position.set(-2.5, 3, 3); scene.add(sun);
const rim = new THREE.DirectionalLight(0x6fe2ff, 5.5); rim.position.set(2.5, 1.2, -3); scene.add(rim);
const earthshine = new THREE.DirectionalLight(0x3f7fd0, 1.4); earthshine.position.set(0.5, -3, 1); scene.add(earthshine);
const bone = (n) => av.root.getObjectByName('mixamorig' + n);
const B = Object.fromEntries(['Spine','Neck','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot'].map((n) => [n, bone(n)]));
av.idle.time = 0; av.mixer.update(0);
const base = Object.fromEntries(Object.entries(B).map(([k, b]) => [k, b.quaternion.clone()]));
const TAU = Math.PI * 2, q = new THREE.Quaternion(), e = new THREE.Euler();
// offsets on top of the idle pose. Mixamo axes (found by test renders): arm x- raises it out to the side,
// forearm x+ bends the elbow, thigh x+ lifts it forward, shin x+ bends the knee.
const add = (k, x, y, z) => { e.set(x, y, z); B[k].quaternion.copy(base[k]).multiply(q.setFromEuler(e)); };
function pose(t) { // t in [0,1): one seamless loop of drifting in zero g
  const s = Math.sin(t * TAU), c = Math.cos(t * TAU), s2 = Math.sin(t * TAU * 2);
  add('LeftArm', -0.95 - 0.15 * s, 0.1, 0.15);
  add('RightArm', -1.15 - 0.15 * c, -0.1, -0.1);
  add('LeftForeArm', 0.55 + 0.15 * c, 0, 0);
  add('RightForeArm', 0.4 + 0.15 * s, 0, 0);
  add('LeftUpLeg', 1.0 + 0.12 * s, 0, -0.15);
  add('RightUpLeg', 0.2 - 0.12 * s, 0, 0.12);
  add('LeftLeg', 1.5 + 0.12 * c, 0, 0);
  add('RightLeg', 0.45 - 0.12 * c, 0, 0);
  add('LeftFoot', 0.35, 0, 0); add('RightFoot', 0.35, 0, 0);
  add('Spine', 0.05 * s2, 0, 0); add('Neck', 0, 0.1 * s, 0); add('Head', -0.12, 0.18 * s, 0.05 * c);
  av.root.rotation.set(0.2, -0.35 + 0.2 * s, 0.32 + 0.07 * c);
}
pose(0);
const box = posedBox(av), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
const H = size.y * 1.25, W = H; // margin for the drift in the other frames
const cam = new THREE.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, 0.1, 100);
cam.position.set(mid.x, mid.y, 20); cam.lookAt(mid.x, mid.y, 0);
const PW = PH;
const r = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
r.setSize(PW * S, PH * S); r.outputColorSpace = THREE.SRGBColorSpace; r.setClearColor(0, 0);
const small = Object.assign(document.createElement('canvas'), { width: PW, height: PH }), sx = small.getContext('2d', { willReadFrequently: true });
const strip = Object.assign(document.createElement('canvas'), { width: PW * N, height: PH }), st = strip.getContext('2d');
for (let i = 0; i < N; i++) {
  pose(i / N); r.render(scene, cam);
  sx.clearRect(0, 0, PW, PH); sx.imageSmoothingQuality = 'high'; sx.drawImage(r.domElement, 0, 0, PW, PH);
  const d = sx.getImageData(0, 0, PW, PH), a = d.data;
  for (let p = 0; p < a.length; p += 4) { // hard pixel edges: un-premultiply, then binary alpha
    if (a[p + 3] < 110) { a[p + 3] = 0; continue; }
    const k = 255 / a[p + 3]; a[p] = Math.min(255, a[p] * k); a[p + 1] = Math.min(255, a[p + 1] * k); a[p + 2] = Math.min(255, a[p + 2] * k); a[p + 3] = 255;
  }
  sx.putImageData(d, 0, 0); st.drawImage(small, i * PW, 0);
}
window.DONE = { url: strip.toDataURL('image/png'), w: PW, h: PH, n: N };
</script></body></html>`;

const b = await chromium.launch({ channel: "chrome" });
const p = await b.newPage();
p.on("pageerror", (err) => console.error("pageerror:", err.message));
await p.route("http://r.local/**", (route) => { // serve the portfolio's files to the page, same origin, no server
  const path = new URL(route.request().url()).pathname;
  if (path === "/") return route.fulfill({ body: PAGE, contentType: "text/html" });
  const f = join(ROOT, path.startsWith("/models/") ? "public" + path : path);
  if (!existsSync(f)) return route.fulfill({ status: 404 });
  route.fulfill({ body: readFileSync(f), contentType: TYPES[extname(f)] ?? "application/octet-stream" });
});
await p.goto("http://r.local/");
const done = await p.waitForFunction(() => window.DONE, null, { timeout: 60000 }).then((h) => h.jsonValue());
await b.close();

const ff = (...a) => { const r = spawnSync("ffmpeg", ["-loglevel", "error", "-y", ...a]); if (r.status !== 0) throw new Error(`ffmpeg: ${r.stderr}`); };
writeFileSync("assets/fx/avatar.raw.png", Buffer.from(done.url.split(",")[1], "base64"));
ff("-i", "assets/fx/avatar.raw.png", "-vf", "split[a][b];[a]palettegen=reserve_transparent=1:max_colors=64[p];[b][p]paletteuse=dither=none:alpha_threshold=128", "assets/fx/avatar.png");
ff("-i", join(ROOT, "public/textures/earth-day-2k.webp"), "-vf", "scale=256:128:flags=area,split[a][b];[a]palettegen=max_colors=24[p];[b][p]paletteuse=dither=none", "assets/fx/earth.png");
spawnSync("rm", ["assets/fx/avatar.raw.png"]);
writeFileSync("assets/fx/space.json", JSON.stringify({ avatar: { w: done.w, h: done.h, n: done.n, fps: FPS }, earth: { w: 256, h: 128 } }));
console.log(`avatar ${done.w}x${done.h} x${done.n} · earth 256x128`);
