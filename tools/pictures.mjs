// The pictures of assets/tex the way the game loads them: assets/tex/s at half size for the start, assets/tex/l in full, fetched while the game already runs (js/placed.js).
//   npm install --prefix /some/dir --no-save sharp@0.35.6          (outside the repo: the game itself has no packages)
//   SHARP=/some/dir node tools/pictures.mjs [--out dir] [name ...]          no name: all of them
// Run it after tools/blender/{textures,skins,signs,plants}.py, whose files in assets/tex stay the originals.
//
// A small picture is exactly the first mip level of the full one: every four pixels make one, colours mixed as light. So the full picture only adds a level on top, and nothing that was
// drawn from the levels below changes when it arrives. The rows are stored bottom first, as WebGL wants them: turning a picture over in the browser costs the main thread a copy of all its pixels.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../assets/tex'), OUT = opt('--out', DIR);
const sharp = createRequire(path.resolve(process.env.SHARP || '.', 'x.js'))('sharp');
// Quality [full, small]. A normal map of rough stuff is all noise and forgives a lot; weak relief on smooth metal is the first thing the encoder drops, so that needs more. The occlusion, roughness
// and metal picture never needed more than half the size of the others: both sets hold it at half of theirs. The asphalt lies on roofs, nobody gets near enough for the full one.
const Q = { d: [75, 76], n: [36, 55], arm: [80, 76], corrugated_n: [50, 72], paintmetal_n: [66, 82], liner_n: [62, 76], liner2_n: [62, 76], mil_n: [62, 76], signs_n: [56, 72], signs_d: [72, 74], plants: [80, 80] };
const SKIN = /^(liner2?|mil|signs)_/, lin = Float32Array.from({ length: 256 }, (_, i) => (i /= 255) <= .04045 ? i / 12.92 : ((i + .055) / 1.055) ** 2.4), gam = v => 255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055);

function half({ w, h, c, px }, light) { // light: a colour picture, where the clear pixels of a plant do not count
  const W = w >> 1, H = h >> 1, out = Buffer.alloc(W * H * c); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const at = [0, 1, w, w + 1].map(d => ((y * 2 * w + x * 2) + d) * c), o = (y * W + x) * c, a = at.map(i => c > 3 ? px[i + 3] + 1e-3 : 1), sum = a[0] + a[1] + a[2] + a[3];
    for (let k = 0; k < 3; k++) { let s = 0; for (let i = 0; i < 4; i++) s += a[i] * (light ? lin[px[at[i] + k]] : px[at[i] + k]); out[o + k] = Math.round(light ? gam(s / sum) : s / sum); }
    if (c > 3) out[o + 3] = Math.round(sum / 4);
  } return { w: W, h: H, c, px: out };
}
const over = ({ w, h, c, px }) => { const out = Buffer.alloc(px.length), n = w * c; for (let y = 0; y < h; y++) px.copy(out, (h - 1 - y) * n, y * n, (y + 1) * n); return { w, h, c, px: out }; };
const write = async (file, { w, h, c, px }, quality, preset) => { fs.mkdirSync(path.dirname(file), { recursive: true }); await sharp(px, { raw: { width: w, height: h, channels: c } }).webp({ quality, preset, effort: 6, smartSubsample: true, exact: true, alphaQuality: 90 }).toFile(file); return fs.statSync(file).size; };

const all = fs.readdirSync(DIR).filter(f => /^(?!sand_|dirt_).*\.webp$/.test(f)).map(f => f.slice(0, -5)), names = args.length ? all.filter(n => args.some(a => n === a || n.startsWith(a + '_'))) : all, sum = [0, 0, 0]; // the game has not used sand and dirt for long
for (const n of names) {
  const src = path.join(DIR, n + '.webp'), { data, info } = await sharp(src).raw().toBuffer({ resolveWithObject: true }), kind = n.split('_')[1] || 'd', q = Q[n] || Q[kind], preset = SKIN.test(n) ? 'photo' : 'default';
  let p = over({ w: info.width, h: info.height, c: info.channels, px: data }); if (kind === 'arm') p = half(p); const b = [fs.statSync(src).size, /^asphalt/.test(n) ? 0 : await write(path.join(OUT, 'l', n + '.webp'), p, q[0], preset), await write(path.join(OUT, 's', n + '.webp'), half(p, kind === 'd'), q[1], preset)];
  b.forEach((v, i) => sum[i] += v); console.log(n.padEnd(15), `${p.w}x${p.h}`.padEnd(10), b.map(v => (v / 1e3).toFixed(0).padStart(6)).join(' '), 'kB');
}
console.log('all'.padEnd(26), sum.map(v => (v / 1e3).toFixed(0).padStart(6)).join(' '), 'kB   (original, full, small)');
