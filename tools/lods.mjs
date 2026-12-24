// Levels of detail for the models: reads assets/models/<name>.bin, derives coarser levels from the full mesh, writes the file back packed.
//   npm install --prefix /some/dir --no-save meshoptimizer@1.3.0          (outside the repo: the game itself has no packages)
//   MESHOPT=/some/dir node tools/lods.mjs [--force] [--in dir] [--out dir] [name ...]          no name: every model that has no levels yet
// Run it after tools/blender/build.py. The result depends on the full mesh only, so a second run changes nothing.
//
// A level promises: nothing is further off than its error, and drawn at the distance where that error is .65 of a pixel it looks like the full mesh. To keep this every
// connected piece (a bolt, a leg, a plate) is simplified alone in several ways. A way passes when both surfaces stay within the error of each other, measured to faces
// that look the same way, so a leg cannot lose a side; then a small renderer compares full and chosen pieces from all around and sends what a person could see back for more triangles.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { createRequire } from 'node:module'; import { pathToFileURL, fileURLToPath } from 'node:url';

const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, flag = k => { const i = args.indexOf(k); return i >= 0 && !!args.splice(i, 1); };
const DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../assets/models'), IN = opt('--in', DIR), OUT = opt('--out', IN), FORCE = flag('--force'), LOUD = flag('--loud');
const { MeshoptSimplifier: MS, MeshoptEncoder: ME } = await import(pathToFileURL(createRequire(path.resolve(process.env.MESHOPT || '.', 'x')).resolve('meshoptimizer'))); await MS.ready; await ME.ready; MS.useExperimentalFeatures = true;

const CFG = {
  steps: [.003, .005, .008, .013, .022, .036, .06, .1, .16], gain: .75, // errors in metres; a level must have at most this part of the triangles of the one before
  px: .65, far: 1.5, slide: 1.5, thin: .35, rim: .15, fold: .004, // error in pixels where a level is first used; no point may be off by more than `far` errors, no picture by more than `slide`; a rim may go when the rest is within `thin` errors of it and it is not more than this part of the surface; the same for places where a large piece folds
  pixel: .05, shift: 1.2, four: .035, fourJ: .15, sixteen: .012, abs: 2, rel: .0007, big: .00005, sharp: 8, // brightness a pixel, a block of 4 and of 16 may change; what one piece may do wrong in all
  tries: [[.004, 1.4], [.02, 1.4], [.1, 1.4], [.01, 1], [.04, 1], [.15, 1], [.5, 1], [1.5, 1], [.01, .8], [.05, .8], [.2, .8], [.8, .8], [.01, .6], [.05, .6], [.2, .6], [.8, .6], [.02, .42], [.1, .42], [.5, .42], [2, .42], [.1, .25], [1, .25]], few: [[.01, 1.4], [.01, 1], [.1, 1], [.5, 1], [.1, .6], [.5, .6]], fine: [[.3, .25], [.5, .25], [.1, .12], [.3, .12], [1, .12], [.3, .06], [1, .06], [1, .03]], // [weight of the look, part of the error] for most pieces, for tiny ones, and more for large ones
  suns: [1.1, -2.5, -1.1, 2.1], windows: 240, extra: 200, heavy: 8e4, // where the sun stands beside the viewer, from window to window (a bevel in the shade may hide a sunlit edge); how many windows the judge looks at while it searches, how many more at the end (.4 MB of memory each); half of it for a model with this many triangles, or a car takes ten minutes
};

// ---- the file: streams of small differences, because neighbours in the lists are neighbours on the mesh. Reader: js/models.js ----
const COMP = { q: [3, Uint16Array], s: [3, Int16Array], u: [2, Uint16Array], c: [4, Uint8Array], b: [4, Uint8Array] }; // place, normal, uv, colour + occlusion, rough metal glow dirt
class Bits {
  constructor(b, o) { this.b = b; this.o = o; }
  num() { let x = 0, s = 0, c; do { c = this.b[this.o++]; x |= (c & 127) << s; s += 7; } while (c > 127); return x; }
  index(n) { const A = new Uint32Array(n); for (let i = 0, h = 0; i < n; i++) { const d = this.num(); A[i] = h - d; if (!d) h++; } return A; }
  stream(n, c, T) { const A = new T(n * c), b = this.b, w = T.BYTES_PER_ELEMENT; for (let k = 0; k < c; k++, this.o += n * w) for (let i = 0, p = 0, q = k, o = this.o; i < n; i++, q += c) { const d = w > 1 ? b[o + i] | b[o + n + i] << 8 : b[o + i]; A[q] = p += d >> 1 ^ -(d & 1); } return A; }
}
function read(file, raw = fs.readFileSync(file)) {
  const u = zlib.gunzipSync(raw), n = u.readUInt32LE(0), H = JSON.parse(u.subarray(4, 4 + n)), base = 4 + n, buf = u.buffer.slice(u.byteOffset, u.byteOffset + u.length);
  const lods = H.lods.map(L => Object.fromEntries(Object.entries(L).map(([k, m]) => {
    let o = base + m.o; const v = m.v, r = {};
    if (H.packed) { const R = new Bits(u, o), ref = Uint32Array.from({ length: v }, () => R.num()), Q = R.stream(ref.reduce((a, x) => a + !x, 0), 3, Uint16Array), q = r.q = new Uint16Array(v * 3); let k = 0; for (let i = 0; i < v * 3; i += 3) for (let a = 0; a < 3; a++) q[i + a] = ref[i / 3] ? q[i + a - ref[i / 3] * 3] : Q[k++]; for (const x of 'sucb') r[x] = R.stream(v, ...COMP[x]); r.I = R.index(m.i); }
    else { for (const x in COMP) { const [c, T] = COMP[x], l = v * c * T.BYTES_PER_ELEMENT; r[x] = new T(buf.slice(o, o + l)); o += l; } o += -(o - base) & 3; r.I = new Uint32Array(buf.slice(o, o + m.i * 4)); }
    return [k, { ...r, v, lo: m.lo, sz: m.sz, ul: m.ul, us: m.us }]; })));
  return { H, lods };
}
// The same mesh always gets the same order, whoever wrote the file.
function canon(L) {
  const { v, I } = L, K = Array.from({ length: v }, (_, i) => { let s = ''; for (const x in COMP) { const [c, T] = COMP[x], w = T.BYTES_PER_ELEMENT; for (let a = 0; a < c; a++) s += (L[x][i * c + a] & (w > 1 ? 65535 : 255)).toString(16).padStart(w * 2, '0'); } return s; });
  const O = Uint32Array.from(K, (_, i) => i).sort((a, b) => K[a] < K[b] ? -1 : K[a] > K[b] ? 1 : a - b), R = new Uint32Array(v); let n = 0; for (let i = 0; i < v; i++) { const o = O[i], same = i && K[o] === K[O[i - 1]]; R[o] = same ? n - 1 : n; if (!same) O[n++] = o; }
  const r = { ...L, v: n }; for (const x in COMP) { const [c, T] = COMP[x], A = r[x] = new T(n * c); for (let i = 0; i < n; i++) for (let a = 0; a < c; a++) A[i * c + a] = L[x][O[i] * c + a]; }
  const t = []; for (let i = 0; i < I.length; i += 3) { const a = R[I[i]], b = R[I[i + 1]], c = R[I[i + 2]]; if (a !== b && b !== c && a !== c) t.push(a < b && a < c ? [a, b, c] : b < c ? [b, c, a] : [c, a, b]); }
  t.sort((x, y) => x[0] - y[0] || x[1] - y[1] || x[2] - y[2]); r.I = Uint32Array.from(t.flat()); return r;
}
const vint = (o, x) => { while (x > 127) { o.push(x & 127 | 128); x >>>= 7; } o.push(x); }, zz = x => (x << 1 ^ x >> 31) >>> 0;
function stream(o, A, c, pick) { const w = A.BYTES_PER_ELEMENT, n = A.length / c; for (let k = 0; k < c; k++) { const d = []; let p = 0; for (let i = 0; i < n; i++) { if (pick && !pick(i)) continue; const x = A[i * c + k]; d.push(w > 1 ? zz((x - p) << 16 >> 16) & 65535 : zz((x - p) << 24 >> 24) & 255); p = x; } for (const x of d) o.push(x & 255); if (w > 1) for (const x of d) o.push(x >> 8); } }
const index = (o, I) => { let h = 0; for (const i of I) { vint(o, h - i); if (i === h) h++; } }; // distance below the next unused vertex
const order = I => { const J = I.slice(), [R, n] = ME.reorderMesh(J, true, true); return [J, R, n]; }; // few vertex shader runs, vertices in the order of use
const move = (A, c, R, n) => { const B = new A.constructor(n * c); for (let i = 0; i < R.length; i++) if (R[i] !== 0xffffffff) for (let a = 0; a < c; a++) B[R[i] * c + a] = A[i * c + a]; return B; };
function write(file, H, lods, err, levels) { // levels: [{ layer: [corner places, corner looks] in vertices of the full mesh, null: same as the level before }]
  const data = [], head = { packed: 1, lods: [], err, levels: [] }, maps = {}; for (const k in H) if (!(k in head)) head[k] = H[k];
  lods.forEach((L, l) => { const h = {}; for (const k in L) {
    const m = L[k], [J, R, n] = order(m.I), at = data.length, q = move(m.q, 3, R, n), M = new Map(), ref = new Uint32Array(n); maps[k] ||= R;
    for (let i = 0; i < n; i++) { const key = q[i * 3] + 65536 * (q[i * 3 + 1] + 65536 * q[i * 3 + 2]), j = M.get(key); if (j !== undefined) ref[i] = i - j; M.set(key, i); } for (const x of ref) vint(data, x); stream(data, q, 3, i => !ref[i]); // a point that several faces share is stored once
    for (const x of 'sucb') stream(data, move(m[x], COMP[x][0], R, n), COMP[x][0]); index(data, J); h[k] = { v: n, i: J.length, lo: m.lo, sz: m.sz, ...(m.us && { ul: m.ul, us: m.us }), o: at };
  } head.lods.push(h); });
  for (const L of levels) { const h = {}; for (const k in L) {
    if (!L[k]) { h[k] = {}; continue; } const [a, b] = L[k].map(A => A.map(i => maps[k][i])), id = new Map(), P = [], I = a.map((x, i) => { const key = x * 2 ** 26 + b[i]; let j = id.get(key); if (j === undefined) { id.set(key, j = P.length); P.push([x, b[i]]); } return j; }), [J, R, n] = order(I), Q = new Array(n), at = data.length;
    R.forEach((x, i) => { if (x !== 0xffffffff) Q[x] = P[i]; }); let p = 0; for (const [x] of Q) { vint(data, zz(x - p)); p = x; } for (const [x, y] of Q) vint(data, zz(y - x)); index(data, J); h[k] = { v: n, i: J.length, o: at };
  } head.levels.push(h); }
  let j = Buffer.from(JSON.stringify(head)); j = Buffer.concat([j, Buffer.alloc(-(j.length + 4) & 3, 32)]); const n = Buffer.alloc(4); n.writeUInt32LE(j.length); const out = zlib.gzipSync(Buffer.concat([n, j, Buffer.from(data)]), { level: 9 }); const tmp = `${file}.${process.pid}.tmp`; fs.writeFileSync(tmp, out); fs.renameSync(tmp, file); return out.length;
}

// ---- a layer: connected pieces ----
const hyp = Math.hypot, NA = 13; // look of a corner: normal, uv in metres, colour, occlusion, rough, metal, glow, dirt
const area = (p, a, b, c) => { a *= 3; b *= 3; c *= 3; const x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], u = p[c] - p[a], v = p[c + 1] - p[a + 1], w = p[c + 2] - p[a + 2]; return hyp(y * w - z * v, z * u - x * w, x * v - y * u) / 2; };
function prep(L, name) {
  const { v, I } = L, G = { name, N: new Float32Array(v * 3), P: new Float32Array(v * 3), C: new Float32Array(v * 4), B: new Float32Array(v * 4), U: new Float32Array(v * 2), W: new Uint32Array(v) }, { P, N, C, B, U, W } = G, us = L.us || [1, 1];
  for (let i = 0; i < v * 3; i++) { P[i] = L.lo[i % 3] + L.q[i] / 65535 * L.sz[i % 3]; N[i] = L.s[i] / 32767; } for (let i = 0; i < v * 4; i++) { C[i] = L.c[i] / 255; B[i] = L.b[i] / 255; } for (let i = 0; i < v * 2; i++) U[i] = L.u[i] / 65535 * us[i & 1];
  G.uv = /^(body$|tex:|skin:|[rs]\d$)/.test(name); G.even = /^[rs]\d$/.test(name) ? 4 : 1; G.kind = (G.uv && G.even < 2 ? 1 : 0) | (/^(body|glass)$/.test(name) ? 2 : 0) | (/^(body|trim|glass|skin:|part:|n:)/.test(name) ? 0 : 4); // has a picture, shines, has no back. The picture on stones is the same everywhere: it may slide, a livery or a letter may not
  let real = 0, flat = 0; if (G.uv) for (let i = 0; i < I.length; i += 3) { const a = I[i] * 2, b = I[i + 1] * 2, c = I[i + 2] * 2; real += area(P, a / 2, b / 2, c / 2); flat += Math.abs((U[b] - U[a]) * (U[c + 1] - U[a + 1]) - (U[c] - U[a]) * (U[b + 1] - U[a + 1])) / 2; } const k = flat > 1e-9 ? Math.sqrt(real / flat) : 0; for (let i = 0; i < v * 2; i++) U[i] *= k; if (!k) G.uv = false;
  const weld = new Map(); for (let i = 0; i < v; i++) { const h = L.q[i * 3] + 65536 * (L.q[i * 3 + 1] + 65536 * L.q[i * 3 + 2]), j = weld.get(h); if (j === undefined) weld.set(h, i); W[i] = j ?? i; }
  const par = W.map((_, i) => i), find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }; for (let i = 0; i < I.length; i += 3) { const a = find(W[I[i]]); par[find(W[I[i + 1]])] = a; par[find(W[I[i + 2]])] = find(a); }
  const by = new Map(); for (let i = 0; i < I.length; i += 3) { const r = find(W[I[i]]); let t = by.get(r); if (!t) by.set(r, t = []); t.push(I[i], I[i + 1], I[i + 2]); }
  G.pieces = [...by.values()].map(t => {
    const V = [...new Set(t)].sort((a, b) => a - b), loc = new Map(V.map((x, i) => [x, i])), n = V.length, q = { G, V, g: Uint32Array.from(t), I: Uint32Array.from(t, x => loc.get(x)), p: new Float32Array(n * 3), A: new Float32Array(n * NA), glow: 0 }, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], at = new Map();
    V.forEach((x, i) => { for (let a = 0; a < 3; a++) { const y = q.p[i * 3 + a] = P[x * 3 + a]; lo[a] = Math.min(lo[a], y); hi[a] = Math.max(hi[a], y); q.A[i * NA + a] = N[x * 3 + a]; } for (let a = 0; a < 2; a++) q.A[i * NA + 3 + a] = U[x * 2 + a]; for (let a = 0; a < 4; a++) { q.A[i * NA + 5 + a] = C[x * 4 + a]; q.A[i * NA + 9 + a] = B[x * 4 + a]; } q.glow = Math.max(q.glow, B[x * 4 + 2]); let l = at.get(W[x]); if (!l) at.set(W[x], l = []); l.push(i); });
    q.same = V.map(x => at.get(W[x])); q.weld = Uint32Array.from(q.same, l => l[0]); q.size = Math.max(...hi.map((h, a) => h - lo[a])); q.key = Array.from({ length: t.length / 3 }, (_, i) => key(q, q.I[i * 3], q.I[i * 3 + 1], q.I[i * 3 + 2])); q.keys = new Set(q.key); q.area = q.I.reduce((s, _, i, I) => i % 3 ? s : s + 2 * area(q.p, I[i], I[i + 1], I[i + 2]), 0);
    if (G.uv) { // islands of the picture: faces that hang together there
      const far = (i, j) => hyp(q.A[i * NA + 3] - q.A[j * NA + 3], q.A[i * NA + 4] - q.A[j * NA + 4]) > .002, par = V.map((_, i) => i), top = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }; for (let i = 0; i < t.length; i += 3) { par[top(q.I[i + 1])] = top(q.I[i]); par[top(q.I[i + 2])] = top(q.I[i]); } for (const l of at.values()) for (const i of l) for (const j of l) if (i < j && !far(i, j)) par[top(j)] = top(i);
      q.chart = Uint32Array.from(V, (_, i) => top(i)); }
    if (/^(body|skin)/.test(name)) { q.seam = new Uint8Array(n); for (const l of at.values()) if (l.some(i => hyp(q.A[i * NA + 3] - q.A[l[0] * NA + 3], q.A[i * NA + 4] - q.A[l[0] * NA + 4]) > .004)) for (const i of l) q.seam[i] = 2; } // 2: a seam of the painted picture stays a seam
    return q; });
  return G;
}
const key = (q, a, b, c) => { const K = 1e5; a = q.weld[a]; b = q.weld[b]; c = q.weld[c]; return a < b && a < c ? (a * K + b) * K + c : b < c ? (b * K + c) * K + a : (c * K + a) * K + b; };

// ---- nearest point of a mesh on a face that looks the same way ----
function tree({ I, p }) {
  const n = I.length / 3, C = new Float32Array(n * 3), F = new Float32Array(n * 3), T = new Uint32Array(n), K = new Float32Array(n), B = new Float32Array(Math.max(6, n * 12)), L = new Int32Array(Math.max(2, n * 4)); let m = 0; // B: boxes, L: [first, count] of a leaf or [-child, -child]
  for (let t = 0; t < n; t++) { T[t] = t; const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3; for (let k = 0; k < 3; k++) C[t * 3 + k] = (p[a + k] + p[b + k] + p[c + k]) / 3; const x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], u = p[c] - p[a], v = p[c + 1] - p[a + 1], w = p[c + 2] - p[a + 2], X = y * w - z * v, Y = z * u - x * w, Z = x * v - y * u, l = Math.sqrt(X * X + Y * Y + Z * Z) || 1; F[t * 3] = X / l; F[t * 3 + 1] = Y / l; F[t * 3 + 2] = Z / l; }
  const node = (s, e) => { const k = m++, o = k * 6; B[o] = B[o + 1] = B[o + 2] = 1e9; B[o + 3] = B[o + 4] = B[o + 5] = -1e9; for (let i = s; i < e; i++) for (let j = 0; j < 3; j++) { const v = I[T[i] * 3 + j] * 3; for (let a = 0; a < 3; a++) { const x = p[v + a]; if (x < B[o + a]) B[o + a] = x; if (x > B[o + 3 + a]) B[o + 3 + a] = x; } } if (e - s <= 3) { L[k * 2] = s; L[k * 2 + 1] = e - s; return k; }
    const dx = B[o + 3] - B[o], dy = B[o + 4] - B[o + 1], dz = B[o + 5] - B[o + 2], ax = dx > dy && dx > dz ? 0 : dy > dz ? 1 : 2; for (let i = s; i < e; i++) K[T[i]] = C[T[i] * 3 + ax]; T.subarray(s, e).sort((a, b) => K[a] - K[b] || a - b); const h = (s + e) >> 1, l = node(s, h), r = node(h, e); L[k * 2] = -l; L[k * 2 + 1] = -r; return k; }; node(0, n); return { T, F, B, L };
}
const _c = [0, 0, 0, 0], ST = new Int32Array(256), SD = new Float64Array(256), HIT = [0, 0, 0, 0, 0];
function closest(p, a, b, c, x, y, z) { // weights of the corners and squared distance (Ericson, Real-Time Collision Detection)
  const abx = p[b] - p[a], aby = p[b + 1] - p[a + 1], abz = p[b + 2] - p[a + 2], acx = p[c] - p[a], acy = p[c + 1] - p[a + 1], acz = p[c + 2] - p[a + 2], apx = x - p[a], apy = y - p[a + 1], apz = z - p[a + 2], d1 = abx * apx + aby * apy + abz * apz, d2 = acx * apx + acy * apy + acz * apz; let u, v, w;
  if (d1 <= 0 && d2 <= 0) { u = 1; v = w = 0; } else { const bpx = x - p[b], bpy = y - p[b + 1], bpz = z - p[b + 2], d3 = abx * bpx + aby * bpy + abz * bpz, d4 = acx * bpx + acy * bpy + acz * bpz, vc = d1 * d4 - d3 * d2;
    if (d3 >= 0 && d4 <= d3) { v = 1; u = w = 0; } else if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3); u = 1 - v; w = 0; } else { const cpx = x - p[c], cpy = y - p[c + 1], cpz = z - p[c + 2], d5 = abx * cpx + aby * cpy + abz * cpz, d6 = acx * cpx + acy * cpy + acz * cpz, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
      if (d6 >= 0 && d5 <= d6) { w = 1; u = v = 0; } else if (vb <= 0 && d2 >= 0 && d6 <= 0) { w = d2 / (d2 - d6); u = 1 - w; v = 0; } else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / (d4 - d3 + d5 - d6); v = 1 - w; u = 0; } else { const q = 1 / (va + vb + vc); v = vb * q; w = vc * q; u = 1 - v - w; } } }
  const dx = p[a] * u + p[b] * v + p[c] * w - x, dy = p[a + 1] * u + p[b + 1] * v + p[c + 1] * w - y, dz = p[a + 2] * u + p[b + 2] * v + p[c + 2] * w - z; _c[0] = u; _c[1] = v; _c[2] = w; _c[3] = dx * dx + dy * dy + dz * dz;
}
function nearest(q, x, y, z, gx, gy, gz, R, ch = -1, face = .3) { // [triangle, weights of its corners, squared distance] or null; ch: only on this island of the picture
  const { T, F, B, L } = q.tree ||= tree(q), { I, p } = q; let best = R * R, t = -1, u = 0, v = 0, w = 0, n = 1; ST[0] = 0; SD[0] = 0; const box = k => { const o = k * 6, dx = x < B[o] ? B[o] - x : x > B[o + 3] ? x - B[o + 3] : 0, dy = y < B[o + 1] ? B[o + 1] - y : y > B[o + 4] ? y - B[o + 4] : 0, dz = z < B[o + 2] ? B[o + 2] - z : z > B[o + 5] ? z - B[o + 5] : 0; return dx * dx + dy * dy + dz * dz; };
  while (n) { const k = ST[--n]; if (SD[n] >= best) continue; const a = L[k * 2], c = L[k * 2 + 1]; if (c > 0) { for (let i = a; i < a + c; i++) { const h = T[i], f = h * 3; if (F[f] * gx + F[f + 1] * gy + F[f + 2] * gz < face || ch >= 0 && q.chart[I[f]] !== ch) continue; closest(p, I[f] * 3, I[f + 1] * 3, I[f + 2] * 3, x, y, z); if (_c[3] < best) { best = _c[3]; t = h; u = _c[0]; v = _c[1]; w = _c[2]; } } continue; }
    const d1 = box(-a), d2 = box(-c); if (d1 < d2) { if (d2 < best) { ST[n] = -c; SD[n++] = d2; } if (d1 < best) { ST[n] = -a; SD[n++] = d1; } } else { if (d1 < best) { ST[n] = -a; SD[n++] = d1; } if (d2 < best) { ST[n] = -c; SD[n++] = d2; } } }
  if (t < 0) return null; HIT[0] = t; HIT[1] = u; HIT[2] = v; HIT[3] = w; HIT[4] = best; return HIT;
}

function behind(q, x, y, z, gx, gy, gz, R, ch = -1) { // what is seen at this point looking straight at a face; the nearest point would favour the bevels around it
  const { T, F, B, L } = q.tree ||= tree(q), { I, p } = q, lx = Math.min(x - gx * R, x + gx * R), hx = Math.max(x - gx * R, x + gx * R), ly = Math.min(y - gy * R, y + gy * R), hy = Math.max(y - gy * R, y + gy * R), lz = Math.min(z - gz * R, z + gz * R), hz = Math.max(z - gz * R, z + gz * R); let best = R, t = -1, v = 0, w = 0, n = 1; ST[0] = 0;
  while (n) { const k = ST[--n], o = k * 6; if (B[o] > hx || B[o + 3] < lx || B[o + 1] > hy || B[o + 4] < ly || B[o + 2] > hz || B[o + 5] < lz) continue; const a = L[k * 2], c = L[k * 2 + 1]; if (c <= 0) { ST[n++] = -a; ST[n++] = -c; continue; }
    for (let i = a; i < a + c; i++) { const h = T[i], f = h * 3; if (F[f] * gx + F[f + 1] * gy + F[f + 2] * gz < .3 || ch >= 0 && q.chart[I[f]] !== ch) continue; const i0 = I[f] * 3, i1 = I[f + 1] * 3, i2 = I[f + 2] * 3, ex = p[i1] - p[i0], ey = p[i1 + 1] - p[i0 + 1], ez = p[i1 + 2] - p[i0 + 2], dx = p[i2] - p[i0], dy = p[i2 + 1] - p[i0 + 1], dz = p[i2 + 2] - p[i0 + 2], px = gy * dz - gz * dy, py = gz * dx - gx * dz, pz = gx * dy - gy * dx, det = ex * px + ey * py + ez * pz; if (Math.abs(det) < 1e-14) continue;
      const sx = x - p[i0], sy = y - p[i0 + 1], sz = z - p[i0 + 2], b1 = (sx * px + sy * py + sz * pz) / det; if (b1 < 0 || b1 > 1) continue; const qx = sy * ez - sz * ey, qy = sz * ex - sx * ez, qz = sx * ey - sy * ex, b2 = (gx * qx + gy * qy + gz * qz) / det; if (b2 < 0 || b1 + b2 > 1) continue; const d = Math.abs((dx * qx + dy * qy + dz * qz) / det); if (d < best) { best = d; t = h; v = b1; w = b2; } } }
  if (t < 0) return null; HIT[0] = t; HIT[1] = 1 - v - w; HIT[2] = v; HIT[3] = w; HIT[4] = best * best; return HIT;
}

// ---- coarser versions of one piece. A corner has a place and a look, taken from two vertices of the full mesh ----
const WS_ = [1, 1, 1, 4, 4, 1, 1, 1, 1, .4, .4, 2, .3], WR = [1, 1, 1, .3, .3, 1.2, 1.2, 1.2, .9, .5, .5, 3, .3]; // how much the look counts for the simplifier and for the rating, there uv per error
const grid = n => { const P = []; for (let i = 0; i < n; i++) for (let j = 0; j < n - i; j++) for (const [t, m] of [[1 / 3, n - i], [2 / 3, n - i - 1]]) if (j < m) { const u = (i + t) / n, v = (j + t) / n; P.push([1 - u - v, u, v]); } return P; }, GRIDS = [grid(2), grid(3), grid(4)]; // points in a triangle, evenly
function fit(S, V, T, use) { // least squares: values at the points -> values at the corners
  let a = 0, b = 0, c = 0, d = 0, e = 0, f = 0; for (let s = 0; s < S.length; s++) if (use[s]) { const [u, v, w] = S[s]; a += u * u; b += u * v; c += u * w; d += v * v; e += v * w; f += w * w; } const A = d * f - e * e, B = c * e - b * f, C = b * e - c * d, D = a * A + b * B + c * C; if (D < 1e-5) return false;
  T.fill(0); for (let s = 0; s < S.length; s++) if (use[s]) { const [u, v, w] = S[s], x = (A * u + B * v + C * w) / D, y = (B * u + (a * f - c * c) * v + (b * c - a * e) * w) / D, z = (C * u + (b * c - a * e) * v + (a * d - b * b) * w) / D; for (let j = 0; j < NA; j++) { const k = V[s * NA + j]; T[j] += k * x; T[NA + j] += k * y; T[NA * 2 + j] += k * z; } } return true;
}
function simplify(q, w, e, n = 0) { const W = WS_.map((x, i) => i === 3 || i === 4 ? q.G.uv ? x * w / q.G.even : 0 : x * w), [J] = MS.simplifyWithAttributes(q.I, q.p, 3, q.A, NA, W, q.seam || null, n * 3, e, ['ErrorAbsolute', 'Permissive']); return { n: J.length / 3, J: J.slice(), w }; }
// Gives every corner the look of the surface it now stands for (a box without its bevels gets the flat faces back) and measures how far the candidate is off. False: too far.
function rate(q, c, e) {
  const { I, p, A, same } = q, J = c.J, n = J.length, L = J.slice(), nt = n / 3, w = WR.map((x, i) => (i === 3 || i === 4 ? q.G.uv ? x / e / q.G.even : 0 : x) ** 2), T = new Float64Array(NA * 3), V = new Float64Array(NA * 16), all = new Uint8Array(16).fill(1), face = new Uint8Array(16), now = [0, 0, 0], R = e * CFG.far, mine = new Set(), want = new Float32Array(n * NA), seen = new Array(nt), from = new Array(nt), isle = new Int32Array(nt).fill(-1); let far = 0, off = 0, any = q.G.even > 1 ? -2 : -.7, fold = I.length > 900 ? q.area * (q.G.even > 1 ? .05 : CFG.fold) : 0; // a rock or a car body may fold in a few spots, if the judge does not see it
  const cost = (s, W, O) => { let x = 0; for (let j = 0, a = s * NA; j < NA; j++) { const y = A[a + j] - W[O + j]; x += y * y * w[j]; } return x; };
  for (let i = 0; i < n; i += 3) { // what the full mesh shows where this triangle stands
    const a = J[i] * 3, b = J[i + 1] * 3, d = J[i + 2] * 3, k = key(q, J[i], J[i + 1], J[i + 2]); mine.add(k); if (q.keys.has(k)) continue; // not changed
    let gx = (p[b + 1] - p[a + 1]) * (p[d + 2] - p[a + 2]) - (p[b + 2] - p[a + 2]) * (p[d + 1] - p[a + 1]), gy = (p[b + 2] - p[a + 2]) * (p[d] - p[a]) - (p[b] - p[a]) * (p[d + 2] - p[a + 2]), gz = (p[b] - p[a]) * (p[d + 1] - p[a + 1]) - (p[b + 1] - p[a + 1]) * (p[d] - p[a]); const l = Math.sqrt(gx * gx + gy * gy + gz * gz); if (l < 1e-12) continue; gx /= l; gy /= l; gz /= l;
    const long = Math.max(hyp(p[a] - p[b], p[a + 1] - p[b + 1], p[a + 2] - p[b + 2]), hyp(p[d] - p[b], p[d + 1] - p[b + 1], p[d + 2] - p[b + 2]), hyp(p[a] - p[d], p[a + 1] - p[d + 1], p[a + 2] - p[d + 2])) / e, S = GRIDS[long > 6 ? 2 : long > 2 ? 1 : 0], ns = S.length, src = new Set(), hit = (u, v, h, ch) => { const x = p[a] * u + p[b] * v + p[d] * h, y = p[a + 1] * u + p[b + 1] * v + p[d + 1] * h, z = p[a + 2] * u + p[b + 2] * v + p[d + 2] * h; return behind(q, x, y, z, gx, gy, gz, R, ch) || nearest(q, x, y, z, gx, gy, gz, R, ch); };
    const slim = l < long * e * e * .2; let ch = -1, flat = 0, lost = false; if (q.chart) { const N = hit(1 / 3, 1 / 3, 1 / 3); if (N) ch = isle[i / 3] = q.chart[I[N[0] * 3]]; else lost = true; } // slim: a tenth of a pixel wide, may look anywhere
    for (let s = 0; s < ns && !lost; s++) { const N = hit(...S[s], ch); if (!N) { lost = true; break; } if (N[4] > far) far = N[4]; const t = N[0] * 3, i0 = I[t], i1 = I[t + 1], i2 = I[t + 2], O = s * NA; src.add(i0); src.add(i1); src.add(i2); for (let j = 0; j < NA; j++) V[O + j] = A[i0 * NA + j] * N[1] + A[i1 * NA + j] * N[2] + A[i2 * NA + j] * N[3]; flat += face[s] = V[O] * gx + V[O + 1] * gy + V[O + 2] * gz > .92 ? 1 : 0; }
    if (lost) { if (slim || (fold -= l) > 0 && nearest(q, (p[a] + p[b] + p[d]) / 3, (p[a + 1] + p[b + 1] + p[d + 1]) / 3, (p[a + 2] + p[b + 2] + p[d + 2]) / 3, gx, gy, gz, R, -1, any)) continue; return false; }
    let best = 1e9; for (const use of flat && flat < ns ? [all, face] : [all]) { // what most of the face shows counts: a bevel on its edge must not bend all of it
      if (!fit(S, V, T, use)) continue; for (let k = 0; k < 3; k++) { let be = 1e9; for (const s of src) if (ch < 0 || q.chart[s] === ch) { const x = cost(s, T, k * NA); if (x < be) { be = x; now[k] = s; } } }
      let x = 0; for (let s = 0; s < ns; s++) { const [u, v, h] = S[s]; let r = 0; for (let j = 0; j < NA; j++) { const y = A[now[0] * NA + j] * u + A[now[1] * NA + j] * v + A[now[2] * NA + j] * h - V[s * NA + j]; r += y * y * w[j]; } x += Math.min(r, .15); } if (x < best) { best = x; want.set(T, i * NA); } }
    seen[i / 3] = [S, V.slice(0, ns * NA), l]; from[i / 3] = src;
  }
  const t = { I: J, p }, room = q.area * CFG.rim; let gone = 0; for (const [x, y, z, gx, gy, gz, k, l] of probes(q)) { if (mine.has(k)) continue; let N = nearest(t, x, y, z, gx, gy, gz, R); if (!N) { N = nearest(t, x, y, z, gx, gy, gz, e * CFG.thin, -1, -.7); if (N ? (gone += l) > room : (fold -= l) < 0 || !(N = nearest(t, x, y, z, gx, gy, gz, R, -1, any))) return false; } if (N[4] > far) far = N[4]; } // a plate may lose its rim, a leg or a tube never one of its sides
  const at = new Map(); for (let i = 0; i < n; i++) { const k = q.weld[J[i]]; let l = at.get(k); if (!l) at.set(k, l = []); l.push(i); }
  for (const l of at.values()) { // corners at one place share a look where nobody can tell: fewer vertices
    const looks = new Set(); let rest = []; for (const i of l) { const t = i / 3 | 0; if (!seen[t]) { looks.add(J[i]); continue; } const ch = isle[t]; let be = 1e9, s = -1; for (const S of [same[J[i]], from[t]]) for (const x of S) if (ch < 0 || q.chart[x] === ch) { const y = cost(x, want, i * NA); if (y < be) { be = y; s = x; } } looks.add(s); rest.push([i, be + .012, ch]); }
    while (rest.length) { let top = null, most = 0, sum = 0; for (const s of looks) { let k = 0, x = 0; for (const [i, max, ch] of rest) if (ch < 0 || q.chart[s] === ch) { const y = cost(s, want, i * NA); if (y <= max) { k++; x += y; } } if (k > most || k === most && x < sum) { top = s; most = k; sum = x; } } rest = rest.filter(([i, max, ch]) => { if ((ch < 0 || q.chart[top] === ch) && cost(top, want, i * NA) <= max) { L[i] = top; return false; } return true; }); }
  }
  for (let t = 0; t < nt; t++) if (seen[t]) { const [S, V, l] = seen[t], i = t * 3; let d = 0; for (let s = 0; s < S.length; s++) { let uv = 0; for (let j = 0; j < NA; j++) { const x = A[L[i] * NA + j] * S[s][0] + A[L[i + 1] * NA + j] * S[s][1] + A[L[i + 2] * NA + j] * S[s][2] - V[s * NA + j]; d += x * x * w[j]; if (j === 3 || j === 4) uv += x * x; } if (q.G.uv && uv > (e * CFG.slide * q.G.even) ** 2) return false; } off += d / S.length * l; }
  c.a = Uint32Array.from(J, i => q.V[i]); c.b = Uint32Array.from(L, i => q.V[i]); c.score = hyp(Math.sqrt(far) / e * .15, Math.sqrt(off / q.area)); return true;
}
function probes(q) { // points on the full piece
  if (q.probes) return q.probes; const { I, p } = q, o = [], n = I.length / 3, F = (q.tree ||= tree(q)).F, st = Math.max(1, Math.ceil(n / 2500));
  for (let t = 0; t < n; t += st) { const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3, f = t * 3; if (F[f] || F[f + 1] || F[f + 2]) { const l = area(p, a / 3, b / 3, c / 3) * st / 2; for (const [u, v, w] of [[1 / 3, 1 / 3, 1 / 3], [.9, .05, .05], [.05, .9, .05], [.05, .05, .9]]) o.push([p[a] * u + p[b] * v + p[c] * w, p[a + 1] * u + p[b + 1] * v + p[c + 1] * w, p[a + 2] * u + p[b + 2] * v + p[c + 2] * w, F[f], F[f + 1], F[f + 2], q.key[t], l]); } } return q.probes = o;
}
let heavy = false;
function begin(q, e) { // q.lad: versions from coarse to fine, every one really better than the last; made one by one because most pieces need only the first
  const n = q.I.length / 3, by = new Set(); q.all = []; q.lad = []; q.sel = 0; q.stay = false; q.best = 1e9; q.last = 0; q.mark = 0; q.e = e;
  if (n > 2) for (const [w, f] of (n > 1000 ? [...CFG.tries, ...CFG.fine] : n > 12 ? CFG.tries : CFG.few).filter((_, i) => !heavy || n > 300 || i % 3 < 2)) { const c = simplify(q, w, e * f); if (c.n && c.n < n * .92 && !by.has(c.n)) { by.add(c.n); q.all.push(c); } } if (q.old && !by.has(q.old.n)) q.all.push(q.old); q.all.sort((a, b) => a.n - b.n); // the finer level's choice is good enough here too
  if (q.size <= e && q.glow < .05) q.lad.push({ n: 0, a: new Uint32Array(0), b: new Uint32Array(0) }); else grow(q); // only what is smaller than the error may vanish, and never a lamp
}
function grow(q) {
  for (let c; c = q.all.shift();) if (c.n >= q.last * 1.08 && rate(q, c, q.e) && c.score < q.best * .93) { q.best = c.score; q.last = c.n; return q.lad.push(c); }
  if (!q.lad.at(-1)?.exact) q.lad.push({ n: q.I.length / 3, a: q.g, b: q.g, exact: true });
}
function middle(q) { // a version between the last refused and the accepted one
  const hi = q.lad[q.sel], lo = q.lad[q.sel - 1]; if (hi.n - lo.n < Math.max(12, hi.n * .15)) return false; let best = null;
  for (const w of new Set([hi.w || 1.5, Math.sqrt((lo.w || .01) * (hi.w || 1.5)), lo.w || .05])) { const c = simplify(q, w, q.e * CFG.far, Math.round(Math.sqrt(Math.max(lo.n, 2) * hi.n))); if (c.n > lo.n * 1.05 && c.n < hi.n * .95 && rate(q, c, q.e) && (!best || c.score < best.score)) best = c; }
  if (best) q.lad.splice(q.sel, 0, best); return !!best;
}

// ---- the judge: draws full and chosen pieces in small windows from all around and blames pieces for what a person could see ----
const BACK = [[.62, .55, .45], [.55, .68, .82], [.2, .19, .18]], VIEWS = [...Array(8).keys()].map(i => [i * 45 + 10, 12]).concat([[33, 45], [123, 45], [213, 45], [303, 45], [20, 84], [70, -30], [250, -35]]).map(([a, l], i) => { // sand, sky, shade: an outline must hold against all of them
  const A = a * Math.PI / 180, E = l * Math.PI / 180, d = [Math.sin(A) * Math.cos(E), Math.sin(E), Math.cos(A) * Math.cos(E)], r = [Math.cos(A), 0, -Math.sin(A)], u = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]], s = i % 2 ? 1 : -1; return { d, r, u, bg: BACK[i % 3], suns: CFG.suns.map(t => { const L = [Math.sin(A + s * t) * .814, .581, Math.cos(A + s * t) * .814], h = d.map((x, k) => x + L[k]), hl = hyp(...h); return [L, h.map(x => x / hl)]; }) }; });
const SS = 4, WP = 96, WS = WP * SS, WN = WS * WS, Zb = new Float32Array(WN), Tb = new Int32Array(WN), Ob = new Uint16Array(WN), SHIFT = [[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]]; // windows of 96 pixels with 4x4 samples: depth, triangle, piece
function draw(list, get, { X, Y, Z }, x0, y0) {
  Zb.fill(-1e9); Ob.fill(0); for (const q of list) { const a = get(q).ga, id = q.id, one = q.G.kind & 4; for (let i = 0; i < a.length; i += 3) {
    const i0 = a[i], i1 = a[i + 1], i2 = a[i + 2], ax = X[i0] - x0, ay = Y[i0] - y0, bx = X[i1] - x0, by = Y[i1] - y0, cx = X[i2] - x0, cy = Y[i2] - y0, xb = Math.min(WS - 1, Math.floor((ax > bx ? ax > cx ? ax : cx : bx > cx ? bx : cx) - .5)); if (xb < 0) continue; const yb = Math.min(WS - 1, Math.floor((ay > by ? ay > cy ? ay : cy : by > cy ? by : cy) - .5)); if (yb < 0) continue;
    const xa = Math.max(0, Math.ceil((ax < bx ? ax < cx ? ax : cx : bx < cx ? bx : cx) - .5)), ya = Math.max(0, Math.ceil((ay < by ? ay < cy ? ay : cy : by < cy ? by : cy) - .5)); if (xa > xb || ya > yb) continue; const D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (D === 0 || one && D < 0) continue;
    const k = 1 / D, z0 = Z[i0], z1 = Z[i1] - z0, z2 = Z[i2] - z0, ux = (cy - ay) * k, uy = (ax - cx) * k, vx = (ay - by) * k, vy = (bx - ax) * k, wx = -ux - vx, zx = z1 * ux + z2 * vx; for (let y = ya; y <= yb; y++) {
      const dx = xa + .5 - ax, dy = y + .5 - ay, u = dx * ux + dy * uy, v = dx * vx + dy * vy, w = 1 - u - v; let l = 0, h = xb - xa; // the part of the row inside of all three edges
      if (ux > 0) { if (u < 0) l = Math.max(l, Math.ceil(-u / ux)); } else if (ux < 0) h = Math.min(h, Math.floor(-u / ux)); else if (u < 0) continue; if (vx > 0) { if (v < 0) l = Math.max(l, Math.ceil(-v / vx)); } else if (vx < 0) h = Math.min(h, Math.floor(-v / vx)); else if (v < 0) continue; if (wx > 0) { if (w < 0) l = Math.max(l, Math.ceil(-w / wx)); } else if (wx < 0) h = Math.min(h, Math.floor(-w / wx)); else if (w < 0) continue;
      for (let o = y * WS + xa + l, e = o + h - l, z = z0 + u * z1 + v * z2 + l * zx; o <= e; o++, z += zx) if (z > Zb[o]) { Zb[o] = z; Tb[o] = i; Ob[o] = id; } }
  } }
}
const TONE = Float32Array.from({ length: 4097 }, (_, i) => { const c = i / 4096, x = Math.max(0, Math.min(1, (Math.log2(Math.max(c / (1.0001 - c) * .784, 1e-10)) + 12.47393) / 16.5)), a = x * x, y = Math.min(1, Math.max(0, 15.5 * a * a * a - 40.14 * a * a * x + 31.96 * a * a - 6.868 * a * x + .4298 * a + .1191 * x - .00232) ** 1.22 * 1.045); return y * .72 + y * y * (3 - 2 * y) * .28; }), tone = c => TONE[c / (c + .7) * 4096 | 0]; // the curve of the game's last pass: steep in the dark, where occlusion shows
const Cb = new Float32Array(WN * 3), near = new Float64Array(5 * 16); // colour per sample; the triangles met in this pixel with their colours
function shade(pcs, get, F, { X, Y, f }, x0, y0, wave, bins) { // sun, sky, a horizon to mirror and a woven picture on layers with uv, once per triangle and pixel; bins: pixel sums for the grid itself and shifted by half a pixel
  const { N, C, B, U, K } = F, [dx, dy, dz] = f.d, [[lx, ly, lz], [hx, hy, hz]] = f.suns[(x0 + 2 * y0) / WS & 3], [b0, b1, b2] = f.bg, k = 1 / (SS * SS), many = bins.length > 1, R = bins[0]; let last = 0, a, b;
  for (let Y1 = 0, P = 0; Y1 < WP; Y1++) for (let X1 = 0; X1 < WP; X1++, P += 3) { let m = 0, s0 = 0, s1 = 0, s2 = 0; for (let j = 0; j < SS; j++) for (let i = 0, y = Y1 * SS + j, x = X1 * SS, o = y * WS + x; i < SS; i++, x++, o++) {
    const id = Ob[o]; let c0 = b0, c1 = b1, c2 = b2; if (id) {
      const t = Tb[o]; let h = m - 5; while (h >= 0 && (near[h] !== id || near[h + 1] !== t)) h -= 5; if (h >= 0) { c0 = near[h + 2]; c1 = near[h + 3]; c2 = near[h + 4]; } else {
        if (id !== last) { const c = get(pcs[id - 1]); a = c.ga; b = c.gb; last = id; } const i0 = a[t], i1 = a[t + 1], i2 = a[t + 2], ax = X[i0] - x0, ay = Y[i0] - y0, ex = X[i1] - x0 - ax, ey = Y[i1] - y0 - ay, gx = X[i2] - x0 - ax, gy = Y[i2] - y0 - ay, D = ex * gy - gx * ey, px = x + .5 - ax, py = y + .5 - ay, v = (px * gy - py * gx) / D, w = (py * ex - px * ey) / D, u = 1 - v - w, j0 = b[t], j1 = b[t + 1], j2 = b[t + 2], n0 = j0 * 3, n1 = j1 * 3, n2 = j2 * 3, p0 = j0 * 4, p1 = j1 * 4, p2 = j2 * 4;
        let nx = N[n0] * u + N[n1] * v + N[n2] * w, ny = N[n0 + 1] * u + N[n1 + 1] * v + N[n2 + 1] * w, nz = N[n0 + 2] * u + N[n1 + 2] * v + N[n2 + 2] * w; const back = D < 0, l = (back ? -1 : 1) / (Math.sqrt(nx * nx + ny * ny + nz * nz) || 1); nx *= l; ny *= l; nz *= l;
        let r = C[p0] * u + C[p1] * v + C[p2] * w, g = C[p0 + 1] * u + C[p1 + 1] * v + C[p2 + 1] * w, bl = C[p0 + 2] * u + C[p1 + 2] * v + C[p2 + 2] * w; const ao = C[p0 + 3] * u + C[p1 + 3] * v + C[p2 + 3] * w, ro = B[p0] * u + B[p1] * v + B[p2] * w, me = B[p0 + 1] * u + B[p1 + 1] * v + B[p2 + 1] * w, em = (B[p0 + 2] * u + B[p1 + 2] * v + B[p2 + 2] * w) * 6, kind = K[j0]; r *= r; g *= g; bl *= bl;
        if (kind & 1) { const s = .5 * Math.sin((U[j0 * 2] * u + U[j1 * 2] * v + U[j2 * 2] * w) * wave) * Math.sin((U[j0 * 2 + 1] * u + U[j1 * 2 + 1] * v + U[j2 * 2 + 1] * w) * wave); r *= .7 + .5 * s; g *= .7 + .4 * s; bl *= .7 - .3 * s; } if (back) { r *= .1; g *= .1; bl *= .1; }
        const nv = Math.max(.02, nx * dx + ny * dy + nz * dz), nl = Math.max(0, nx * lx + ny * ly + nz * lz), ry = 2 * nv * ny - dy, rough = kind & 2 ? .12 : ro > .12 ? ro : .12, nh = Math.max(0, nx * hx + ny * hy + nz * hz), al = rough * rough * rough * rough, dn = nh * nh * (al - 1) + 1, spec = nl > 0 ? Math.min(6, al / (dn * dn) * .25) * nl * 1.6 : 0, e = 1 - nv, fr = e * e * e * e * e, wd = .06 + rough * .8, tt = ry <= -wd ? 0 : ry >= wd ? 1 : (ry + wd) / (2 * wd), sky = ry > 0 ? 1.05 - .65 * Math.sqrt(ry) : 1.05, E = (.30 + tt * tt * (3 - 2 * tt) * (sky - .30)) * ao, dif = (1 - me) * (1.7 * nl * (.55 + .45 * ao) + (.42 + .1 * ny) * ao * (.8 + .2 * ao)) + me * (spec + E) + em, S = (1 - me) * (.04 + .96 * fr * (1 - rough * .7)) * (spec + E);
        c0 = tone(r * dif + S); c1 = tone(g * dif + S); c2 = tone(bl * dif + S); near[m] = id; near[m + 1] = t; near[m + 2] = c0; near[m + 3] = c1; near[m + 4] = c2; m += 5; } }
    s0 += c0; s1 += c1; s2 += c2; if (many) { const q = o * 3; Cb[q] = c0; Cb[q + 1] = c1; Cb[q + 2] = c2; } }
  R[P] = s0 * k; R[P + 1] = s1 * k; R[P + 2] = s2 * k; }
  for (let s = 1; s < bins.length; s++) { const [sx, sy] = SHIFT[s], Q = bins[s]; for (let y = 0; y < WS; y++) { const Y2 = y + sy; if (Y2 < 0 || Y2 >= WS) continue; const row = (Y2 >> 2) * WP; for (let x = Math.max(0, -sx), q = (y * WS + x) * 3, e = Math.min(WS, WS - sx); x < e; x++, q += 3) { const p = (row + (x + sx >> 2)) * 3; Q[p] += Cb[q] * k; Q[p + 1] += Cb[q + 1] * k; Q[p + 2] += Cb[q + 2] * k; } } }
}
function block(D, J, n, step, t, k, Q) { const N = n * n; for (let y = 0; y + n <= WP; y += step) for (let x = 0; x + n <= WP; x += step) { let a = 0, b = 0, c = 0, g = 0; for (let j = 0; j < n; j++) for (let i = 0, o = (y + j) * WP + x; i < n; i++, o++) { a += D[o * 3]; b += D[o * 3 + 1]; c += D[o * 3 + 2]; g += J[o]; } const m = Math.max(Math.abs(a), Math.abs(b), Math.abs(c)) / N - t - k * g / N; if (m > 0) for (let j = 0; j < n; j++) for (let i = 0, o = (y + j) * WP + x; i < n; i++, o++) Q[o] += m * Math.min(1, (Math.abs(D[o * 3]) + Math.abs(D[o * 3 + 1]) + Math.abs(D[o * 3 + 2])) * 20); } } // many small changes in the same direction show up in the mean

// ---- one level of the layers that are seen together ----
function level(group, e, most = 1e9) { // most: give up when more triangles than this are certain
  const px = e / CFG.px / SS, pcs = group.flatMap(G => G.pieces), nq = pcs.length + 1, count = () => pcs.reduce((a, q) => a + q.lad[q.sel].n, 0); pcs.forEach((q, i) => { q.id = i + 1; begin(q, e); }); const floor = count(); if (floor > most) return null;
  const F = { n: 0 }; for (const G of group) { G.at = F.n; F.n += G.P.length / 3; } for (const [k, c] of [['P', 3], ['N', 3], ['C', 4], ['B', 4], ['U', 2]]) { F[k] = new Float32Array(F.n * c); for (const G of group) F[k].set(G[k], G.at * c); } F.K = new Uint8Array(F.n); for (const G of group) F.K.fill(G.kind, G.at, G.at + G.P.length / 3);
  const glob = (q, c) => { if (!c.ga) { c.ga = c.a.map(i => i + q.G.at); c.gb = c.b.map(i => i + q.G.at); } return c; }, full = q => q.full, cur = q => glob(q, q.lad[q.sel]), wave = 2 * Math.PI / (px * SS * 6), seen = new Float64Array(nq); for (const q of pcs) q.full = glob(q, { a: q.g, b: q.g });
  let wins = []; for (const f of VIEWS) {
    const n = F.n, X = new Float32Array(n), Y = new Float32Array(n), Z = new Float32Array(n), P = F.P, V = { X, Y, Z, f }, by = new Map(); let x0 = 1e9, y0 = 1e9; for (let i = 0, o = 0; i < n; i++, o += 3) { X[i] = (P[o] * f.r[0] + P[o + 1] * f.r[1] + P[o + 2] * f.r[2]) / px; Y[i] = (P[o] * f.u[0] + P[o + 1] * f.u[1] + P[o + 2] * f.u[2]) / px; Z[i] = P[o] * f.d[0] + P[o + 1] * f.d[1] + P[o + 2] * f.d[2]; if (X[i] < x0) x0 = X[i]; if (Y[i] < y0) y0 = Y[i]; } x0 -= 8.37; y0 -= 8.21; for (let i = 0; i < n; i++) { X[i] -= x0; Y[i] -= y0; }
    for (const q of pcs) { const a = q.full.ga; let l = -1; for (let i = 0; i < a.length; i += 3) { const p = a[i], r = a[i + 1], s = a[i + 2], xa = Math.floor((Math.min(X[p], X[r], X[s]) - 6) / WS), xb = Math.floor((Math.max(X[p], X[r], X[s]) + 6) / WS), ya = Math.floor((Math.min(Y[p], Y[r], Y[s]) - 6) / WS), yb = Math.floor((Math.max(Y[p], Y[r], Y[s]) + 6) / WS); for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) { const k = y * 65536 + x; if (k === l) continue; l = k; let w = by.get(k); if (!w) by.set(k, w = { V, x: x * WS, y: y * WS, list: new Set() }); w.list.add(q); } } } wins.push(...by.values());
  }
  let rest = []; if (wins.length > CFG.windows / (heavy ? 2 : 1)) { const seen = new Uint16Array(nq), all = wins.map((w, i) => [Math.imul(i + 1, 0x9e3779b1) >>> 0, w]).sort((a, b) => a[0] - b[0]), pick = max => { const out = []; for (const turn of [1, 2, 4, 8, 16, 1e4]) for (const p of all) { if (out.length >= max) break; if (!p[1]) continue; let need = false; for (const q of p[1].list) if (seen[q.id] < turn) { need = true; break; } if (need) { for (const q of p[1].list) seen[q.id]++; out.push(p[1]); p[1] = null; } } return out; }; wins = pick(CFG.windows / (heavy ? 2 : 1)); rest = pick(CFG.extra / (heavy ? 2 : 1)); } // a big building close by: a sample in which every piece turns up
  const T0 = performance.now(); let runs = 0, cost = 0, bad = 0; const D = new Float32Array(WP * WP * 3), C = new Float32Array(WP * WP * 3), Q = new Float32Array(WP * WP);
  const ref = w => { draw(w.list, full, w.V, w.x, w.y); const bins = SHIFT.map(() => new Float32Array(WP * WP * 3)); shade(pcs, full, F, w.V, w.x, w.y, wave, bins); const R = bins[0], J = new Float32Array(WP * WP); for (let i = 0; i < J.length; i++) { let m = 0; for (let b = 1; b < 5; b++) for (let c = 0; c < 3; c++) m = Math.max(m, Math.abs(bins[b][i * 3 + c] - R[i * 3 + c])); J[i] = m; } if (!w.done) for (const i of Ob) seen[i]++; w.done = true; return { R, J, id: Ob.slice() }; };
  const judge = () => { // what every piece is blamed for; windows without a change keep their verdict
    runs++; const blame = new Float64Array(nq); let tot = 0; bad = 0; for (const w of wins) {
      let dirty = !w.blame; if (!dirty) for (const q of w.list) if (q.mark > w.run) { dirty = true; break; } if (dirty) {
        cost++; const r = w.ref || ref(w), B = w.blame = new Map(), add = (i, x) => i && B.set(i, (B.get(i) || 0) + x); if (!w.late) w.ref = r; w.run = runs; w.bad = w.tot = 0; draw(w.list, cur, w.V, w.x, w.y); shade(pcs, cur, F, w.V, w.x, w.y, wave, [C]); for (let i = 0; i < D.length; i++) D[i] = C[i] - r.R[i];
        for (let i = 0; i < Q.length; i++) { const m = Math.max(Math.abs(D[i * 3]), Math.abs(D[i * 3 + 1]), Math.abs(D[i * 3 + 2])) - CFG.pixel - CFG.shift * r.J[i]; Q[i] = Math.max(0, m); if (m > 0) w.bad++; } block(D, r.J, 4, 2, CFG.four, CFG.fourJ, Q); block(D, r.J, 16, 8, CFG.sixteen, .03, Q);
        for (let y = 0; y < WP; y++) for (let x = 0; x < WP; x++) { const e = Q[y * WP + x]; if (!e) continue; w.tot += e; for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) { const o = (y * SS + j) * WS + x * SS + i, a = r.id[o], b = Ob[o]; if (a !== b) { add(a, e); add(b, e); } else add(a, e * (.3 + CFG.sharp * e)); } } }
      bad += w.bad; tot += w.tot; for (const [i, x] of w.blame) blame[i] += x; } if (LOUD) console.log(`   ${(e * 1000).toFixed()} mm: ${count()} triangles, ${bad} bad pixels, sum ${tot.toFixed(1)}, ${cost} of ${wins.length} windows, ${((performance.now() - T0) / 1000).toFixed(1)} s`); return blame; };
  const lim = q => CFG.abs + Math.min(seen[q.id], 16e3) * CFG.rel + seen[q.id] * CFG.big, set = (q, i) => { q.sel = i; q.mark = runs + .5; }; let blame;
  const raise = n => { while (n--) { blame = judge(); let up = 0; for (const q of pcs) if (!q.lad[q.sel].exact && blame[q.id] > lim(q)) { for (let j = blame[q.id] > .05 * seen[q.id] + 20 ? 2 : 1; j-- && !q.lad[q.sel].exact;) { if (q.sel === q.lad.length - 1) grow(q); set(q, q.sel + 1); } up++; } if (!up) return; } };
  raise(8); if (count() * .9 > most) return null;
  const base = blame.slice(), test = T => { // keeps a coarser version if its piece is within the limit or was blamed for a neighbour all along
    if (!T.length) return; const old = blame; blame = judge(); let back = 0; for (const q of T) if (blame[q.id] > lim(q) && blame[q.id] > Math.min(old[q.id], base[q.id]) + lim(q) * .3) { set(q, q.sel + 1); q.stay = true; back++; } if (back) blame = judge(); };
  for (let k = 0; k < 2; k++) { const T = pcs.filter(q => q.sel && !q.stay && (q.id * 7 + (q.id >> 3) + k & 1)); for (const q of T) set(q, q.sel - 1); test(T); } // half of the pieces at a time
  for (const min of [0, 500]) { const T = pcs.filter(q => q.sel && q.lad[q.sel].n > min && middle(q)); for (const q of T) set(q, q.sel); test(T); } // large pieces are worth a second go
  if (rest.length && count() * .97 <= most) { for (const w of rest) w.late = true; wins.push(...rest); raise(4); }
  const out = {}; for (const G of group) { const L = pcs.filter(q => q.G === G).map(q => q.lad[q.sel]), join = k => { const A = new Uint32Array(L.reduce((n, c) => n + c.n * 3, 0)); let o = 0; for (const c of L) { A.set(c[k], o); o += c.n * 3; } return A; }; out[G.name] = [join('a'), join('b')]; }
  for (const q of pcs) { const c = q.lad[q.sel]; if (c.J && c.n > 300) q.old = { n: c.n, J: c.J, w: c.w }; q.full = q.all = q.lad = null; } return { layers: out, n: Object.values(out).reduce((s, l) => s + l[0].length / 3, 0), floor, runs, cost, wins: wins.length, bad };
}

// ---- one model ----
const solo = /^(glass|w[fr]|part:.*|n:.*|[rs]\d|gat|bar|base|head_.*|pick_.*|missile|rocket|bee|shell|slug|mine|bomb|jet)$/; // seen through, turning, lost or drawn alone: nothing else hides a part of it
function build(name) {
  const file = path.join(IN, name + '.bin'), t0 = Date.now(), raw = fs.readFileSync(file), { H, lods } = read(file, raw), before = raw.length; for (const L of lods) for (const k in L) L[k] = canon(L[k]);
  const far = lods[1] || {}, keep = Object.keys(far).some(k => !(k in lods[0])), base = Object.entries(lods[0]).filter(([k]) => k !== 'col'), extra = keep ? Object.entries(far).filter(([k]) => !(k in lods[0])) : []; // rocks: the small stones are only in the hand-made far level, and its shapes are what the wheels touch
  const sets = L => { const G = L.map(([k, m]) => prep(m, k)), all = G.filter(g => !solo.test(g.name)); return [...(all.length ? [all] : []), ...G.filter(g => solo.test(g.name)).map(g => [g])]; }, main = sets(base), more = sets(extra), tris = L => L.reduce((n, [, m]) => n + m.I.length / 3, 0), err = [0], levels = [], counts = [tris(base)], log = [];
  let last = counts[0], prev = null; heavy = last > CFG.heavy; for (const e of CFG.steps) {
    const L = {}; let n = 0, ok = true, info = ''; for (const g of main) { const r = level(g, e, last * CFG.gain - n); if (!r) { ok = false; break; } Object.assign(L, r.layers); n += r.n; info += ` ${g[0].name}:${r.n}(${r.floor}) x${(r.cost / r.wins).toFixed(1)}/${r.wins}`; }
    if (LOUD) console.log(`${name} ${(e * 1000).toFixed()} mm ${ok ? n : 'too many'}${info} ${((Date.now() - t0) / 1000).toFixed()} s`); if (!ok || n > last * CFG.gain) continue;
    for (const g of more) { const r = level(g, e); for (const k in r.layers) L[k] = r.layers[k][0].length ? r.layers[k] : prev?.[k] || [far[k].I, far[k].I]; }
    const at = {}; for (const k in L) if (L[k][0].length) { const p = prev ? prev[k] : k in lods[0] ? [lods[0][k].I, lods[0][k].I] : [far[k].I, far[k].I], same = p && [0, 1].every(i => p[i].length === L[k][i].length && p[i].every((x, j) => x === L[k][i][j])); at[k] = same ? null : L[k]; }
    levels.push(at); err.push(e); counts.push(n); last = n; prev = L; if (n < 60) break;
  }
  if (!fs.readFileSync(file).equals(raw)) return build(name); // a new version came in the meantime
  const after = write(path.join(OUT, name + '.bin'), H, keep || !levels.length ? lods : lods.slice(0, 1), err, levels); return { name, counts, err, before, after, time: (Date.now() - t0) / 1000 };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const done = n => { try { return read(path.join(IN, n + '.bin')).H.packed; } catch { return false; } }, names = args.length ? args : fs.readdirSync(IN).filter(f => f.endsWith('.bin')).map(f => f.slice(0, -4)).filter(n => FORCE || !done(n));
  for (const n of names) { const r = build(n); console.log(`${r.name.padEnd(16)} ${(r.before / 1024).toFixed()} -> ${(r.after / 1024).toFixed()} KB  ${r.err.map((e, i) => `${(e * 1000).toFixed()}mm:${r.counts[i]}`).join(' ')}  ${r.time.toFixed()} s`); }
}
