// Canvas-painted surface textures: aircraft skins, corrugated iron, signs.
import * as THREE from 'three';
import { rng, TAU, lerp, clamp, finish } from './util.js';

// browsers from before 2022 do not have it, and many televisions have such a one: without it no car would get its paint
CanvasRenderingContext2D.prototype.roundRect ||= function (x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); this.moveTo(x + r, y); this.arcTo(x + w, y, x + w, y + h, r); this.arcTo(x + w, y + h, x, y + h, r); this.arcTo(x, y + h, x, y, r); this.arcTo(x, y, x + w, y, r); this.closePath(); };

const col = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

// Paint colour, roughness/metal and height side by side.
export class Sheet {
  constructor(w, h) { this.w = w; this.h = h; this.c = [0, 1, 2].map(() => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }).map((c, i) => c.getContext('2d', { willReadFrequently: i > 0 })); this.each(g => { g.lineCap = 'butt'; }); this.base({}); }
  each(f) { this.c.forEach(f); }
  static rm(r, m) { return `rgb(255,${clamp(r, 0, 1) * 255 | 0},${clamp(m, 0, 1) * 255 | 0})`; }
  base({ c = '#888', r = .6, m = 0, h = .5 }) { this.set({ c, r, m, h }); this.c.forEach(g => { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillRect(0, 0, this.w, this.h); g.restore(); }); }
  set({ c, r, m = 0, h, a = 1 }) { const [A, B, H] = this.c; this.on = [c !== undefined, r !== undefined, h !== undefined]; if (c) A.fillStyle = A.strokeStyle = c; if (r !== undefined) B.fillStyle = B.strokeStyle = Sheet.rm(r, m); if (h !== undefined) H.fillStyle = H.strokeStyle = `rgb(${h * 255 | 0},${h * 255 | 0},${h * 255 | 0})`; this.each(g => { g.globalAlpha = a; }); return this; }
  fill(p, o) { this.set(o); this.c.forEach((g, i) => { if (!this.on[i]) return; g.beginPath(); p(g); g.fill(o.rule || 'nonzero'); }); this.each(g => { g.globalAlpha = 1; }); return this; }
  line(p, w, o) { this.set(o); this.c.forEach((g, i) => { if (!this.on[i]) return; g.lineWidth = w; g.lineJoin = 'round'; g.beginPath(); p(g); g.stroke(); }); this.each(g => { g.globalAlpha = 1; }); return this; }
  rect(x, y, w, h, o) { return this.fill(g => o.rad ? g.roundRect(x, y, w, h, o.rad) : g.rect(x, y, w, h), o); }
  // colour, and one picture with the normal (xy), metal and roughness: a third less to keep and to read than one picture each. The canvases are let go.
  textures(o) { return finish(this.steps(o)); }
  drop(...L) { for (const g of L.length ? L : this.c) g.canvas.width = g.canvas.height = 0; }
  *steps({ repeat = false, bump = 2, aniso = 8, only = false } = {}) { // only the colours: the light way needs no more
    if (only) { const [A, B, C] = this.c, map = new THREE.CanvasTexture(A.canvas); this.drop(B, C); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = aniso; map.onUpdate = () => this.drop(A); return { map }; }
    const W = this.w, H = this.h, [A, B, C] = this.c, read = g => new Uint32Array(g.getImageData(0, 0, W, H).data.buffer), s = read(C); yield; const q = read(B), d = new Uint8Array(W * H * 4), D = new Uint32Array(d.buffer); yield;
    for (let y = 0; y < H; y++) { // whole pixels at once: height is the lowest byte, metal and roughness are the two in the middle. Most of a car is flat, and there is nothing to work out
      if (y % 256 === 255) yield; const yy = y * W, yu = ((y + H - 1) % H) * W, yd = ((y + 1) % H) * W; let l = s[yy + W - 1] & 255, m = s[yy] & 255;
      for (let x = 0; x < W; x++) { const r = s[x + 1 < W ? yy + x + 1 : yy] & 255, a = l - r, b = (s[yd + x] & 255) - (s[yu + x] & 255), v = q[yy + x], mr = v & 0xff0000 | (v & 0xff00) << 16; l = m; m = r;
        if (!a && !b) { D[yy + x] = 0x8080 | mr; continue; } const nx = a / 255 * bump, ny = b / 255 * bump, k = .5 / Math.sqrt(nx * nx + ny * ny + 1); D[yy + x] = (nx * k + .5) * 255 + .5 | ((ny * k + .5) * 255 + .5) << 8 | mr; }
    }
    this.drop(B, C); const map = new THREE.CanvasTexture(A.canvas), surf = new THREE.DataTexture(d, W, H); map.colorSpace = THREE.SRGBColorSpace; map.onUpdate = () => this.drop(A); surf.flipY = surf.generateMipmaps = surf.needsUpdate = true; surf.magFilter = THREE.LinearFilter; surf.minFilter = THREE.LinearMipmapLinearFilter; surf.onUpdate = () => { surf.image.data = null; };
    for (const t of [map, surf]) { t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; } return { map, normalMap: surf };
  }
  grime(R, n, { c = [70, 45, 28], len = [20, 120], w = [2, 10], a = [.05, .22], x0 = 0, x1 = this.w, y0 = 0, y1 = this.h } = {}) {
    const g = this.c[0], q = this.c[1];
    for (let i = 0; i < n; i++) { const x = R.range(x0, x1), y = R.range(y0, y1), l = R.range(...len), W = R.range(...w), A = R.range(...a); const gr = g.createLinearGradient(0, y, 0, y + l); gr.addColorStop(0, col(...c, A)); gr.addColorStop(1, col(...c, 0)); g.fillStyle = gr; g.fillRect(x, y, W, l); q.globalAlpha = A; q.fillStyle = Sheet.rm(.95, 0); q.fillRect(x, y, W, l * .6); q.globalAlpha = 1; }
  }
  blotch(R, n, { c = [90, 50, 28], r = [4, 40], a = .3, rough = .95, metal = 0, h, x0 = 0, x1 = this.w, y0 = 0, y1 = this.h } = {}) {
    for (let i = 0; i < n; i++) { const x = R.range(x0, x1), y = R.range(y0, y1), rr = R.range(...r) * (R() < .7 ? .4 : 1), k = 7 + R() * 5 | 0, pts = []; for (let j = 0; j < k; j++) { const t = j / k * TAU, q = rr * R.range(.45, 1.1); pts.push([x + Math.cos(t) * q, y + Math.sin(t) * q]); } this.fill(g => { pts.forEach((p, j) => { const n2 = pts[(j + 1) % k], mx = (p[0] + n2[0]) / 2, my = (p[1] + n2[1]) / 2; j ? g.quadraticCurveTo(p[0], p[1], mx, my) : g.moveTo((pts[k - 1][0] + p[0]) / 2, (pts[k - 1][1] + p[1]) / 2), j || g.quadraticCurveTo(p[0], p[1], mx, my); }); }, { c: col(c[0] * R.range(.7, 1.2), c[1] * R.range(.7, 1.2), c[2] * R.range(.7, 1.2), a * R.range(.4, 1)), r: rough, m: metal, h, a: undefined }); }
  }
}

function rivets(S, x0, x1, y, step, r = 1.3) { S.fill(g => { for (let x = x0; x < x1; x += step) { g.moveTo(x + r, y); g.arc(x, y, r, 0, TAU); } }, { c: 'rgba(60,60,64,.55)', h: .72 }); }
function panels(S, R, base, { nx = 14, ny = 6, metal = .75, rough = .42, x0 = 0, y0 = 0, w = S.w, h = S.h, vary = 16, riv = 9 } = {}) {
  const pw = w / nx, ph = h / ny;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const d = R.range(-vary, vary), x = x0 + i * pw, y = y0 + j * ph; S.rect(x, y, pw + 1, ph + 1, { c: col(base[0] + d, base[1] + d, base[2] + d * 1.1), r: clamp(rough + R.range(-.1, .16), 0, 1), m: metal, h: .5 + R.range(-.03, .03) }); }
  S.line(g => { for (let i = 0; i <= nx; i++) { g.moveTo(x0 + i * pw, y0); g.lineTo(x0 + i * pw, y0 + h); } for (let j = 0; j <= ny; j++) { g.moveTo(x0, y0 + j * ph); g.lineTo(x0 + w, y0 + j * ph); } }, 1.6, { c: 'rgba(20,20,22,.6)', r: .9, m: 0, h: .2 });
  if (riv) { for (let j = 0; j <= ny; j++) for (const s of [-5, 5]) rivets(S, x0, x0 + w, y0 + j * ph + s, riv); S.fill(g => { for (let i = 0; i <= nx; i++) for (const s of [-5, 5]) for (let y = y0; y < y0 + h; y += riv) { g.moveTo(x0 + i * pw + s + 1.2, y); g.arc(x0 + i * pw + s, y, 1.2, 0, TAU); } }, { c: 'rgba(60,60,64,.5)', h: .72 }); }
}

// Fuselage sheets: x = nose..tail, y = angle from the belly up one side, over the top and down (seam at belly).
export function airlinerSkin({ seed = 3, stripe = '#a8401f', stripe2 = '#d99a2b', name = 'DUNE AIRWAYS', burnt = .5, W = 2048, H = 1024, windows = true, base = [196, 194, 188] } = {}) {
  const S = new Sheet(W, H), R = rng(seed); panels(S, R, base, { nx: 22, ny: 10, metal: .62, rough: .4 });
  const side = (y, f) => { f(y, 1); };
  // white crown over the top third
  S.rect(0, H * .335, W, H * .33, { c: 'rgba(226,220,206,.93)', r: .45, m: .05 });
  for (const s of [0, 1]) { // both flanks; angle .25 = one side, .75 = the other
    const Y = s ? H * .75 : H * .25, d = s ? 1 : -1; // d: +1 means canvas down = world down
    const b = (o, h, c) => S.rect(0, d > 0 ? Y + o : Y - o - h, W, h, { c, r: .4, m: .05 });
    b(-14, 30, stripe); b(20, 10, stripe2); b(36, 5, stripe);
    if (windows) for (let x = W * .13; x < W * .86; x += 27) { if (Math.abs(x - W * .5) < 16) continue; const br = R() < .3; S.rect(x, Y - 12, 14, 21, { rad: 6, c: '#b9b4a8', r: .5, m: .6, h: .62 }); S.rect(x + 2, Y - 10, 10, 17, { rad: 4, c: br ? '#070707' : '#1a222b', r: br ? .95 : .12, m: 0, h: .28 }); }
    for (const x of [W * .115, W * .5, W * .875]) S.line(g => g.roundRect(x - 17, d > 0 ? Y - 40 : Y - 32, 34, 74, 7), 2.6, { c: 'rgba(24,22,20,.85)', r: .8, h: .15 });
    S.c.forEach((g, i) => { if (i === 2) return; g.save(); g.translate(W * .36, d > 0 ? Y - 66 : Y + 66); if (d < 0) g.scale(1, -1); if (s === 0) { g.scale(-1, 1); } g.font = '400 58px "Racing Sans One", "Saira Condensed", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = i ? Sheet.rm(.45, 0) : stripe; g.fillText(name, 0, 0); g.restore(); });
  }
  cockpit(S);
  S.grime(R, 260, { len: [30, 170], w: [2, 14], a: [.04, .2] }); S.blotch(R, 70, { r: [6, 46], a: .5 }); S.blotch(R, 24, { c: [120, 120, 124], r: [10, 60], a: .5, rough: .55, metal: .8 });
  if (burnt) for (let i = 0; i < 40; i++) { const g = S.c[0], x = R() < .5 ? R.range(0, W * .12) : R.range(W * .85, W), y = R() * H, r = R.range(40, 170); const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, col(14, 12, 11, .55 * burnt)); q.addColorStop(1, col(14, 12, 11, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  return S.textures({ bump: 2.2 });
}
export function militarySkin({ seed = 8, base = [104, 108, 88], camo = [[84, 74, 54], [66, 78, 58]], W = 2048, H = 1024, mark = '08' } = {}) {
  const S = new Sheet(W, H), R = rng(seed); panels(S, R, base, { nx: 24, ny: 10, metal: .2, rough: .62, vary: 9 });
  for (const c of camo) for (let i = 0; i < 16; i++) { const x = R() * W, y = R() * H, p = []; for (let k = 0; k < 9; k++) { const a = k / 9 * TAU; p.push([x + Math.cos(a) * R.range(60, 240), y + Math.sin(a) * R.range(30, 120)]); } S.fill(g => { p.forEach((q, j) => { const n = p[(j + 1) % 9]; j ? g.quadraticCurveTo(q[0], q[1], (q[0] + n[0]) / 2, (q[1] + n[1]) / 2) : g.moveTo((p[8][0] + q[0]) / 2, (p[8][1] + q[1]) / 2); if (!j) g.quadraticCurveTo(q[0], q[1], (q[0] + n[0]) / 2, (q[1] + n[1]) / 2); }); }, { c: col(...c, .78) }); }
  panelsLines(S, 24, 10);
  for (const s of [0, 1]) S.c.slice(0, 1).forEach(g => { g.save(); g.translate(W * .7, s ? H * .72 : H * .28); g.scale(s ? 1 : -1, s ? 1 : -1); g.font = '400 120px "Saira Stencil One"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(222,210,180,.75)'; g.fillText(mark, 0, 0); g.restore(); });
  S.grime(R, 320, { len: [30, 200], w: [2, 14], a: [.05, .24] }); S.blotch(R, 110, { r: [5, 44], a: .55 }); S.blotch(R, 60, { c: [150, 150, 150], r: [4, 26], a: .5, rough: .5, metal: .8 });
  return S.textures({ bump: 2.2 });
}
function cockpit(S) { const H = S.h, W = S.w; for (let i = -3; i < 3; i++) S.fill(g => { const y = H * .5 + i * H * .052 + 4, h = H * .052 - 8, a = Math.abs(i + .5) * 5; g.moveTo(W * .040 + a, y); g.lineTo(W * .066 + a, y - 2); g.lineTo(W * .066 + a, y + h + 2); g.lineTo(W * .040 + a, y + h); g.closePath(); }, { c: '#10161c', r: .1, m: .1, h: .3 }); }
function panelsLines(S, nx, ny) { S.line(g => { for (let i = 0; i <= nx; i++) { g.moveTo(i * S.w / nx, 0); g.lineTo(i * S.w / nx, S.h); } for (let j = 0; j <= ny; j++) { g.moveTo(0, j * S.h / ny); g.lineTo(S.w, j * S.h / ny); } }, 1.4, { c: 'rgba(16,16,14,.45)' }); }

export function panelTile() { const S = new Sheet(1024, 1024), R = rng(5); panels(S, R, [186, 186, 184], { nx: 6, ny: 5, metal: .72, rough: .38, vary: 5, riv: 11 }); S.grime(R, 90, { len: [30, 200], a: [.04, .16] }); S.blotch(R, 40, { r: [6, 40], a: .4 }); return S.textures({ repeat: true, bump: 2 }); }
export function corrTile() {
  const S = new Sheet(1024, 1024), R = rng(6); S.base({ c: '#a8a49a', r: .55, m: .55, h: .5 });
  for (let i = 0; i < 6; i++) { const d = R.range(-16, 12); S.rect(i * 1024 / 6, 0, 1024 / 6 + 1, 1024, { c: col(168 + d, 163 + d, 152 + d), r: .55 + R() * .15, m: .5 }); }
  const g = S.c[2], a = S.c[0]; for (let x = 0; x < 1024; x++) { const v = .5 + .5 * Math.sin(x / 1024 * TAU * 32); g.fillStyle = `rgb(${v * 200 | 0},${v * 200 | 0},${v * 200 | 0})`; g.fillRect(x, 0, 1, 1024); a.fillStyle = `rgba(0,0,0,${(1 - v) * .28})`; a.fillRect(x, 0, 1, 1024); }
  S.grime(R, 260, { c: [112, 56, 24], len: [80, 480], w: [4, 22], a: [.06, .34] }); S.blotch(R, 46, { c: [118, 58, 26], r: [10, 90], a: .5 });
  S.line(k => { for (const y of [4, 516]) { k.moveTo(0, y); k.lineTo(1024, y); } }, 4, { c: 'rgba(20,16,12,.6)', h: .1 }); for (const y of [16, 500, 528, 1010]) S.fill(k => { for (let x = 16; x < 1024; x += 64) { k.moveTo(x + 4, y); k.arc(x, y, 4, 0, TAU); } }, { c: 'rgba(70,40,26,.8)', h: .95 });
  return S.textures({ repeat: true, bump: 1.6 });
}
export function woodTile() {
  const S = new Sheet(512, 512), R = rng(4); for (let i = 0; i < 6; i++) { const y = i * 512 / 6, d = R.range(-22, 22); S.rect(0, y, 512, 86, { c: col(134 + d, 106 + d, 76 + d), r: .85, h: .55 }); for (let k = 0; k < 40; k++) { const yy = y + R() * 84; S.line(g => { g.moveTo(0, yy); g.bezierCurveTo(170, yy + R.range(-4, 4), 340, yy + R.range(-4, 4), 512, yy); }, R.range(.6, 2), { c: `rgba(52,36,22,${R.range(.1, .4)})`, h: R.range(.35, .6) }); } S.rect(0, y, 512, 3, { c: '#1a120b', h: .05 }); S.fill(g => { for (const x of [14, 250, 498]) for (const o of [20, 64]) { g.moveTo(x + 3, y + o); g.arc(x, y + o, 3, 0, TAU); } }, { c: '#2a2320', h: .8 }); }
  S.grime(R, 60, { a: [.05, .25] }); return S.textures({ repeat: true, bump: 2 });
}

// ---- signs ---------------------------------------------------------------
export function signAtlas() { // 2048x1024, cells 512x256
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const g = c.getContext('2d'), R = rng(12);
  const cell = (i, f) => { g.save(); g.translate((i % 4) * 512, (i / 4 | 0) * 256); g.beginPath(); g.rect(0, 0, 512, 256); g.clip(); f(); for (let k = 0; k < 26; k++) { const x = R() * 512, y = R() * 256, l = R.range(20, 110), q = g.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, `rgba(80,42,20,${R.range(.1, .4)})`); q.addColorStop(1, 'rgba(80,42,20,0)'); g.fillStyle = q; g.fillRect(x, y, R.range(2, 9), l); } for (let k = 0; k < 14; k++) { g.fillStyle = `rgba(110,60,30,${R.range(.2, .7)})`; g.beginPath(); g.ellipse(R() * 512, R() * 256, R.range(2, 12), R.range(2, 9), R() * 3, 0, TAU); g.fill(); } for (let k = 0; k < 7; k++) { const x = R() * 512, y = R() * 256; g.fillStyle = 'rgba(190,180,165,.8)'; g.beginPath(); g.arc(x, y, 6, 0, TAU); g.fill(); g.fillStyle = '#0a0806'; g.beginPath(); g.arc(x, y, 3.4, 0, TAU); g.fill(); } g.restore(); };
  const bg = (a, b) => { const q = g.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, a); q.addColorStop(1, b || a); g.fillStyle = q; g.fillRect(0, 0, 512, 256); };
  const T = (s, x, y, size, color, font = 'Racing Sans One', stroke, w = 500) => { g.font = `400 ${size}px "${font}", "Saira Condensed", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; if (stroke) { g.lineWidth = size * .14; g.lineJoin = 'round'; g.strokeStyle = stroke; g.strokeText(s, x, y, w); } g.fillStyle = color; g.fillText(s, x, y, w); };
  cell(0, () => { bg('#b8321a', '#8a1f10'); g.fillStyle = '#e8b23a'; g.fillRect(0, 196, 512, 14); T('BLAZE OIL', 256, 96, 88, '#f7e9c8', undefined, '#3a0c05', 480); T('OPEN 24 HOURS', 256, 233, 30, '#f7e9c8', 'Saira Condensed'); });
  cell(1, () => { bg('#e9c67a', '#d9873c'); g.fillStyle = '#5b2310'; g.beginPath(); g.moveTo(0, 256); g.lineTo(120, 150); g.lineTo(210, 220); g.lineTo(330, 120); g.lineTo(512, 256); g.fill(); T('TEA 5 CENTS', 256, 76, 78, '#7a1d10', undefined, '#f8ecd0', 480); T('you are not lost yet', 256, 138, 30, '#3c190d', 'Saira Condensed'); });
  cell(2, () => { bg('#1f5d5a', '#123b3d'); T('MIRAGE', 256, 88, 110, '#f2d58a', undefined, '#0a2022'); T('MOTEL · POOL (EMPTY)', 256, 190, 38, '#f0e6cf', 'Saira Condensed'); });
  cell(3, () => { bg('#e4dcc6'); g.strokeStyle = '#b3261a'; g.lineWidth = 16; g.strokeRect(14, 14, 484, 228); T('DANGER', 256, 84, 92, '#b3261a', 'Saira Stencil One'); T('FLAMMABLE', 256, 176, 52, '#1c1a18', 'Saira Stencil One'); });
  cell(4, () => { bg('#2a2d33'); T('HANGAR 3', 256, 130, 118, '#e6d9b8', 'Saira Stencil One'); });
  cell(5, () => { bg('#2a2d33'); T('HANGAR 8', 256, 130, 118, '#e6d9b8', 'Saira Stencil One'); });
  cell(6, () => { bg('#f0c22c'); g.fillStyle = '#17150f'; for (let i = -2; i < 10; i++) { g.beginPath(); g.moveTo(i * 80, 256); g.lineTo(i * 80 + 40, 256); g.lineTo(i * 80 + 200, 0); g.lineTo(i * 80 + 160, 0); g.fill(); } });
  cell(7, () => { bg('#efe6d2', '#d9c9a4'); T('KEBAB', 256, 100, 128, '#a92d17', undefined, '#f7d35a'); T('LAST STOP', 256, 206, 46, '#2b1a10', 'Saira Condensed'); });
  cell(8, () => { bg('#0e2f4e', '#0a1f35'); T('ROAD GRAVE', 256, 92, 84, '#f4b13b', undefined, '#04101c', 480); T('AIRCRAFT BONEYARD · 1978', 256, 186, 36, '#dbe6ee', 'Saira Condensed'); });
  cell(9, () => { bg('#d8d2c2'); g.fillStyle = '#c4551f'; g.beginPath(); g.arc(120, 128, 84, 0, TAU); g.fill(); T('8', 120, 134, 130, '#f6ecd4', 'Saira Stencil One'); T('ROAD', 350, 86, 86, '#2a2622', 'Saira Stencil One'); T('CLOSED', 350, 170, 62, '#2a2622', 'Saira Stencil One', undefined, 280); });
  cell(10, () => { bg('#7d8a53', '#55622f'); T('TYRE WORLD', 256, 96, 74, '#f3e7c0', undefined, '#22290f', 480); T('we buy old ones too', 256, 180, 38, '#f3e7c0', 'Saira Condensed'); });
  cell(11, () => { bg('#7c1f4a', '#3b1034'); T('DISCO', 256, 98, 124, '#ffd35c', undefined, '#2a0720'); T('saturday night', 256, 200, 42, '#ffb9d2', 'Saira Condensed'); });
  for (let i = 12; i < 16; i++) cell(i, () => bg('#6d655a'));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const signUV = i => [(i % 4) / 4, 1 - ((i / 4 | 0) + 1) / 4, 1 / 4, 1 / 4];
