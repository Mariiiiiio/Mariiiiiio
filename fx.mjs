// Renders the pixelfx effects the README uses into assets/fx/<name>.png: one horizontal strip of
// frames on the slot colour, plus assets/fx/fx.json (frame size, count, fps) and the pixelfx bitmap font.
// gen.py embeds the strips in the SVGs and steps through them with CSS. Run after changing EFFECTS:
//   npm i && node fx.mjs && python3 gen.py
import { mkdirSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { loadEffect, renderFrames } from "./node_modules/pixelfx/tools/lib/fxlib.mjs";
import { encodePNG } from "./node_modules/pixelfx/tools/lib/png.mjs";
import { FONTS, composite } from "pixelfx";

// the site's signal cyan as a dark-to-bright ramp
const CYAN = ["#04121a", "#08283a", "#0f4a62", "#1a7590", "#2fa3c2", "#4fc1dc", "#6fe2ff", "#c8f6ff", "#ffffff"];
const FPS = 12; // ponytail: 12 fps keeps strips small; pixel art reads fine on 12 fps steps
// Sprites sit in solid "screen" tiles of this colour (gen.py's SCREEN), so they're composited opaque onto it:
// glow blends correctly and the strip quantizes to 256 colours (~60% smaller than RGBA).
const SCREEN = 0x0c0b0b; // #0b0b0c, bytes are r | g << 8 | b << 16

export const EFFECTS = {
  // project cards
  palm: ["scifi/hologram", { palette: CYAN }],
  core: ["scifi/energy-core", { palette: CYAN }],
  plasma: ["lightning/plasma-ball", { palette: CYAN }],
  runes: ["arcane/rune-circle", { palette: CYAN }],
  coin: ["pickups/coin-spin", { palette: CYAN }],
  crystal: ["ice/ice-crystal", { palette: CYAN }],
  // banner and section headers
  pad: ["scifi/teleporter-pad", { palette: CYAN }],
  star: ["pickups/power-star", { palette: CYAN }],
  gem: ["pickups/gem-spin", { palette: CYAN }],
  orb: ["pickups/xp-orb", { palette: CYAN }],
  key: ["pickups/key-glint", { palette: CYAN }],
};

mkdirSync("assets/fx", { recursive: true });
const meta = {};
for (const [name, [id, options]] of Object.entries(EFFECTS)) {
  const fx = await loadEffect(id);
  const r = renderFrames(fx, { fps: FPS, options, bg: "none", actor: false });
  // trim to the box every frame fits in (effects ship with roomy canvases), then lay frames side by side
  const flat = r.frames.map((f) => composite({ w: r.w, h: r.h, color: f.raw, light: f.light }, new Uint8ClampedArray(r.w * r.h * 4), SCREEN));
  let x0 = r.w, y0 = r.h, x1 = 0, y1 = 0;
  for (const f of flat) for (let y = 0; y < r.h; y++) for (let x = 0; x < r.w; x++) {
    const i = (y * r.w + x) * 4;
    if (Math.abs(f[i] - 0x0b) + Math.abs(f[i + 1] - 0x0b) + Math.abs(f[i + 2] - 0x0c) > 6) (x0 = Math.min(x0, x), y0 = Math.min(y0, y), x1 = Math.max(x1, x), y1 = Math.max(y1, y));
  }
  const w = x1 - x0 + 1, h = y1 - y0 + 1, n = r.n, strip = new Uint8ClampedArray(w * n * h * 4);
  flat.forEach((f, i) => {
    for (let y = 0; y < h; y++) strip.set(f.subarray(((y + y0) * r.w + x0) * 4, ((y + y0) * r.w + x1 + 1) * 4), (y * w * n + i * w) * 4);
  });
  const file = `assets/fx/${name}.png`;
  writeFileSync(file, encodePNG(w * n, h, strip));
  const q = spawnSync("ffmpeg", ["-loglevel", "error", "-y", "-i", file, "-vf", "split[a][b];[a]palettegen=stats_mode=full:reserve_transparent=0[p];[b][p]paletteuse=dither=none", "-pred", "mixed", file + ".q.png"]);
  if (q.status !== 0) throw new Error(`ffmpeg quantize failed: ${q.stderr}`);
  spawnSync("mv", [file + ".q.png", file]);
  meta[name] = { id, w, h, n, fps: FPS };
  console.log(`${name.padEnd(8)} ${id.padEnd(24)} ${w}x${h} x${n}`);
}
const font = Object.fromEntries(Object.entries(FONTS).map(([k, F]) => [k, {
  h: F.h, space: F.space, gap: F.gap,
  glyphs: Object.fromEntries(Object.entries(F.glyphs).map(([c, g]) => [c, g.rows.map((row) => row.map((b) => (b ? "#" : ".")).join(""))])),
}]));
writeFileSync("assets/fx/fx.json", JSON.stringify({ effects: meta, font }));
