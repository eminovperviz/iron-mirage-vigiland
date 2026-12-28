// Packs the models for the game: reads assets/models/<name>.bin (made by tools/blender/build.py and tools/lods.mjs), writes assets/mesh/<name>.bin, two fifths of the size. Reader: js/mesh.js.
//   npm install --prefix /some/dir --no-save meshoptimizer@1.3.0          (outside the repo, as for tools/lods.mjs; it only puts the triangles in order)
//   MESHOPT=/some/dir node tools/pack.mjs [--in dir] [--out dir] [name ...]          no name: every model. The last step for a model that was built again
// What may change: places by half a step (.13 mm on cars and weapons, .25 mm in the arena), normals by .6 degrees (.1 on paint and glass), occlusion by 2 %. The same file gives the same result.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { createRequire } from 'node:module'; import { pathToFileURL, fileURLToPath } from 'node:url';
import { ROWS, DARK_STEP, TINT_STEP, NORMAL_STEP, smooth, turn, flips, across, pieces } from '../js/mesh.js';
const { MeshoptEncoder: ME } = await import(pathToFileURL(createRequire(path.resolve(process.env.MESHOPT || '.', 'x')).resolve('meshoptimizer'))); await ME.ready;

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), FINE = new Set(['wolf', 'nomad', 'hornet', 'fox', 'tanker', 'frost', 'simoom', 'camel', 'ibex', 'hedgehog', 'cosmos', 'avalanche', 'requiem', 'weapons']); // seen from near: steps of a quarter of a millimetre, half a one for the arena
const PER_TRI = 3.6, WORTH = 14; // bits that a triangle of a coarser version costs, bits that a triangle less to draw may cost

// ---- the old file ----
class Bytes {
  constructor(b, o) { this.b = b; this.o = o; }
  num() { let x = 0, s = 0, c; do { c = this.b[this.o++]; x |= (c & 127) << s; s += 7; } while (c > 127); return x; }
  index(n) { const A = new Uint32Array(n); for (let i = 0, h = 0; i < n; i++) { const d = this.num(); A[i] = h - d; if (!d) h++; } return A; }
  stream(n, c, T) { const A = new T(n * c), b = this.b, w = T.BYTES_PER_ELEMENT; for (let k = 0; k < c; k++, this.o += n * w) for (let i = 0, p = 0, q = k, o = this.o; i < n; i++, q += c) { const d = w > 1 ? b[o + i] | b[o + n + i] << 8 : b[o + i]; A[q] = p += d >> 1 ^ -(d & 1); } return A; }
}
export function read(file) { // { H, lods: [{ layer: { v, q, s, u, c, b, I, lo, sz, ul, us } }], levels: [{ layer: null (as before) or [corner places, corner looks] }] }, all in vertices of the full mesh
  const u = zlib.gunzipSync(fs.readFileSync(file)), n = u.readUInt32LE(0), H = JSON.parse(u.subarray(4, 4 + n)), base = 4 + n; if (!H.packed) throw new Error(`${file} has no levels yet: run tools/lods.mjs first`);
  const lods = H.lods.map(L => Object.fromEntries(Object.entries(L).map(([k, m]) => {
    const v = m.v, r = {}, R = new Bytes(u, base + m.o), ref = Uint32Array.from({ length: v }, () => R.num()), Q = R.stream(ref.reduce((a, x) => a + !x, 0), 3, Uint16Array), q = r.q = new Uint16Array(v * 3); let j = 0;
    for (let i = 0; i < v * 3; i += 3) for (let a = 0; a < 3; a++) q[i + a] = ref[i / 3] ? q[i + a - ref[i / 3] * 3] : Q[j++];
    r.s = R.stream(v, 3, Int16Array); r.u = R.stream(v, 2, Uint16Array); r.c = R.stream(v, 4, Uint8Array); r.b = R.stream(v, 4, Uint8Array); r.I = R.index(m.i); return [k, { ...r, v, lo: m.lo, sz: m.sz, ul: m.ul, us: m.us }]; })));
  const levels = (H.levels || []).map(L => Object.fromEntries(Object.entries(L).map(([k, t]) => { if (!t.v) return [k, null]; const R = new Bytes(u, base + t.o), A = new Uint32Array(t.v); for (let i = 0, p = 0; i < t.v; i++) { const d = R.num(); A[i] = p += d >>> 1 ^ -(d & 1); } const B = A.map(a => { const d = R.num(); return a + (d >>> 1 ^ -(d & 1)); }), J = R.index(t.i); return [k, [J.map(i => A[i]), J.map(i => B[i])]]; })));
  return { H, lods, levels };
}

// ---- a layer and its connected pieces ----
const hyp = Math.hypot, turn3 = (a, b, c) => { while (a > b || a > c) [a, b, c] = [b, c, a]; return a + ',' + b + ',' + c; }, eye = c => Math.round(Math.sqrt(c / 255) * 255); // occlusion in the scale of the eye
function layer(name, l, q, far, snap) { // far: what the file has for each coarser level: undefined nothing left, null as before
  const { v, I } = q, X = new Float64Array(v * 3), N = new Float64Array(v * 3), U = new Float64Array(v * 2), dark = Uint8Array.from({ length: v }, (_, i) => eye(q.c[i * 4 + 3])), W = new Uint32Array(v), weld = new Map();
  for (let i = 0; i < v; i++) { const l = hyp(q.s[i * 3], q.s[i * 3 + 1], q.s[i * 3 + 2]) || 1, h = q.q[i * 3] + 65536 * (q.q[i * 3 + 1] + 65536 * q.q[i * 3 + 2]), j = weld.get(h); for (let a = 0; a < 3; a++) { X[i * 3 + a] = q.lo[a] + q.q[i * 3 + a] / 65535 * q.sz[a]; N[i * 3 + a] = q.s[i * 3 + a] / l; } for (let a = 0; a < 2; a++) U[i * 2 + a] = q.us ? q.ul[a] + q.u[i * 2 + a] / 65535 * q.us[a] : q.u[i * 2 + a] / 65535; if (j === undefined) weld.set(h, i); W[i] = j ?? i; }
  const grid = Math.max(...q.sz) / 65535, Q = snap(X, W, grid), L = { name, l, q, X, N, U, dark, Q, grid, far: far.length > 0, pic: q.u.some(x => x), pieces: [] };
  // pieces: triangles that hang together and are of one stuff. Where grime lies over them the colour may change from corner to corner, on rust the surface too
  const stuff = i => q.b[i * 4] + 256 * (q.b[i * 4 + 1] + 256 * (q.b[i * 4 + 2] + 256 * q.b[i * 4 + 3])), split = key => { const ids = new Map(), par = [], node = Uint32Array.from(I, (v, i) => { const k = key(v, i); let x = ids.get(k); if (x === undefined) { ids.set(k, x = par.length); par.push(x); } return x; }), find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }; for (let i = 0; i < I.length; i += 3) { const a = find(node[i]); par[find(node[i + 1])] = a; par[find(node[i + 2])] = find(a); } return node.map(find); };
  const rough = split(v => W[v] + ' ' + stuff(v)), mixed = new Set(); for (let i = 0; i < I.length; i += 3) if (mark(L, I[i]) !== mark(L, I[i + 1]) || mark(L, I[i]) !== mark(L, I[i + 2])) mixed.add(rough[i]); const fine = split((v, i) => W[v] + ' ' + stuff(v) + (mixed.has(rough[i]) ? '' : ' ' + mark(L, v)));
  const by = new Map(), all = [], home = new Int32Array(v); I.forEach((v, i) => { const r = fine[i]; if (!by.has(r)) by.set(r, all.push({ L, id: new Map(), pts: [], x: [], lv: [] }) - 1); home[v] = by.get(r); });
  const point = (p, v) => { v *= 3; const k = Q[v] + ',' + Q[v + 1] + ',' + Q[v + 2]; let x = p.id.get(k); if (x === undefined) { x = p.pts.length; p.pts.push([Q[v], Q[v + 1], Q[v + 2]]); p.x.push([X[v], X[v + 1], X[v + 2]]); p.id.set(k, x); } return x; }; // from n0 on: places of other pieces, which a coarser version uses
  const cut = (A, B) => { const m = new Map(); for (let i = 0; i < A.length; i += 3) { const p = all[home[B[i]]], t = [0, 1, 2].map(j => A[i + j] * 3), same = (a, b) => Q[a] === Q[b] && Q[a + 1] === Q[b + 1] && Q[a + 2] === Q[b + 2]; if (same(t[0], t[1]) || same(t[1], t[2]) || same(t[0], t[2])) continue; const T = [0, 1, 2].map(j => point(p, A[i + j])); if (T[0] === T[1] || T[1] === T[2] || T[0] === T[2]) continue; let l = m.get(p); if (!l) m.set(p, l = { T: [], C: [] }); l.T.push(...T); l.C.push(B[i], B[i + 1], B[i + 2]); } return m; }; // T: points of the piece, C: looks, vertices of the full mesh
  const full = cut(I, I); L.pieces = all.filter(p => full.has(p)); for (const p of L.pieces) { p.lv[0] = full.get(p); p.n0 = p.pts.length; } let was = full;
  far.forEach((t, l) => { const now = t === undefined ? new Map() : t ? cut(...t) : was; for (const p of L.pieces) p.lv[l + 1] = now.get(p) || null; was = now; });
  for (const { lv } of L.pieces) for (let l = lv.findLastIndex(Boolean); --l > 0;) lv[l] ||= { T: [], C: [] }; // gone at one level and back at a coarser one: empty in between
  for (const p of L.pieces) { // one colour, or one that is lighter here and darker there (then its scale does not matter: the largest part is 240), or any
    const C = [...new Set(p.lv[0].C)], c = C[0], g = [0, 1, 2].map(a => C.reduce((s, i) => s + q.c[i * 4 + a], 0) / C.length), m = Math.max(...g), t = g.indexOf(m), f = g.map(x => m ? Math.round(x / m * 60) * 4 : 0), off = i => Math.max(...f.map((x, a) => Math.abs(x * q.c[i * 4 + t] / 240 - q.c[i * 4 + a])));
    p.tint = C.every(i => mark(L, i) === mark(L, c) && stuff(i) === stuff(c)) ? 0 : m && C.every(i => stuff(i) === stuff(c) && off(i) < 5) ? 1 : 2; p.col = [...p.tint === 1 ? f : q.c.subarray(c * 4, c * 4 + 3), ...q.b.subarray(c * 4, c * 4 + 4)]; }
  return L;
}
const mark = (L, i) => L.q.c[i * 4] << 16 | L.q.c[i * 4 + 1] << 8 | L.q.c[i * 4 + 2];
// Places in steps. What was one place before the old file rounded it, on two layers perhaps, stays one: no cracks.
function snapper(step) {
  const M = new Map(), c = Math.max(step, .0008), key = (a, b, d) => a + ',' + b + ',' + d; return (X, W, grid) => {
    const n = X.length / 3, Q = new Int32Array(n * 3), tol = grid * 1.3; for (let i = 0; i < n; i++) { if (W[i] !== i) { for (let a = 0; a < 3; a++) Q[i * 3 + a] = Q[W[i] * 3 + a]; continue; }
      const x = X[i * 3], y = X[i * 3 + 1], z = X[i * 3 + 2], a = Math.floor(x / c), b = Math.floor(y / c), d = Math.floor(z / c); let best = null, bd = tol; for (let u = -1; u < 2; u++) for (let v = -1; v < 2; v++) for (let w = -1; w < 2; w++) { const l = M.get(key(a + u, b + v, d + w)); if (l) for (const e of l) { const D = Math.max(Math.abs(e[0] - x), Math.abs(e[1] - y), Math.abs(e[2] - z)); if (D < bd) { bd = D; best = e; } } }
      if (!best) { best = [x, y, z, ...[x, y, z].map(x => Math.sign(x) * Math.round(Math.abs(x) / step)), 0]; const k = key(a, b, d), l = M.get(k); if (l) l.push(best); else M.set(k, [best]); } best[6]++; for (let a = 0; a < 3; a++) Q[i * 3 + a] = best[3 + a]; }
    return Q; };
}

// ---- ways into a picture: most are flat, u = place along an axis * scale + offset ----
function ways(L) {
  const { q, X, U } = L, I = q.I, tol = i => .0004 + (q.us ? q.us[i] : 1) / 65535, H = new Map(), left = new Uint8Array(I.length / 3).fill(1), maps = [];
  const axes = t => { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, e = [0, 1, 2].map(i => X[b + i] - X[a + i]), f = [0, 1, 2].map(i => X[c + i] - X[a + i]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]].map(Math.abs); return n[0] > n[1] && n[0] >= n[2] ? [2, 1] : !(n[0] > n[1] && n[0] >= n[2]) && n[1] > n[2] ? [0, 2] : [0, 1]; };
  const fit = (T, j, x) => { let n = 0, sx = 0, sy = 0, xx = 0, xy = 0; const x0 = X[I[T[0]] * 3 + x]; for (const t of T) for (let k = 0; k < 3; k++) { const v = I[t + k], p = X[v * 3 + x] - x0, u = U[v * 2 + j]; n++; sx += p; sy += u; xx += p * p; xy += p * u; } const d = n * xx - sx * sx; if (d < 1e-9) return null; const s = (n * xy - sx * sy) / d; return [x, s, (sy - s * sx) / n - s * x0]; };
  const ok = (m, t) => { for (let k = 0; k < 3; k++) { const v = I[t + k]; if (Math.abs(X[v * 3 + m[0]] * m[1] + m[2] - U[v * 2]) > tol(0) || Math.abs(X[v * 3 + m[3]] * m[4] + m[5] - U[v * 2 + 1]) > tol(1)) return false; } return true; };
  const T = []; for (let t = 0; t < I.length; t += 3) T.push(t); const size = new Map(T.map(t => { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3; return [t, hyp(X[b] - X[a], X[b + 1] - X[a + 1], X[b + 2] - X[a + 2]) + hyp(X[c] - X[a], X[c + 1] - X[a + 1], X[c + 2] - X[a + 2])]; })); const seeds = T.slice().sort((a, b) => size.get(b) - size.get(a) || a - b); let misses = 0;
  for (const t of seeds) { if (!left[t / 3]) continue; if (maps.length > 60 || misses > 400) break; const [a, b] = axes(t); let m = [fit([t], 0, a), fit([t], 1, b)]; if (!m[0] || !m[1] || !ok(m.flat(), t)) { misses++; continue; }
    for (let r = 0; r < 3; r++) { const S = T.filter(s => left[s / 3] && ok(m.flat(), s)); if (!S.length) break; const n = [fit(S, 0, a), fit(S, 1, b)]; if (n[0] && n[1]) m = n; } m = m.flat(); const S = T.filter(s => left[s / 3] && ok(m, s)); if (S.length < 6) { misses++; continue; } for (const s of S) left[s / 3] = 0; maps.push(m); }
  return maps;
}

// ---- pieces that are there already: moved, turned, mirrored ----
const AXES = [], PERMS = []; for (let w = 0; w < 48; w++) { const M = turn(w); PERMS.push(M); if (!(w & 7)) AXES.push([0, 1, 2].map(a => [0, 1, 2].findIndex(b => M[a * 3 + b]))); } PERMS.order = [...Array(48).keys()].sort((a, b) => (a === 0 ? -2 : a === 1 ? -1 : 0) - (b === 0 ? -2 : b === 1 ? -1 : 0) || a - b);
const mul = (M, x, y, z) => [M[0] * x + M[1] * y + M[2] * z, M[3] * x + M[4] * y + M[5] * z, M[6] * x + M[7] * y + M[8] * z], det = M => M[0] * (M[4] * M[8] - M[5] * M[7]) - M[1] * (M[3] * M[8] - M[5] * M[6]) + M[2] * (M[3] * M[7] - M[4] * M[6]);
function measure(p) { // middle, spread, and numbers that no movement changes
  const n = p.n0, c = [0, 0, 0]; for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) c[a] += p.x[i][a] / n; const V = new Float64Array(9); for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) V[a * 3 + b] += (p.x[i][a] - c[a]) * (p.x[i][b] - c[b]) / n;
  p.c = c; p.V = V; const t = V[0] + V[4] + V[8], m = V[0] * V[4] - V[1] * V[1] + V[0] * V[8] - V[2] * V[2] + V[4] * V[8] - V[5] * V[5]; p.inv = [Math.sqrt(t), Math.sqrt(Math.sqrt(Math.max(0, m)))]; p.r = p.x.slice(0, n).map(x => hyp(x[0] - c[0], x[1] - c[1], x[2] - c[2]));
  const g = p.cell = .002, H = p.hash = new Map(); for (let i = 0; i < n; i++) { const k = Math.floor(p.x[i][0] / g) + ',' + Math.floor(p.x[i][1] / g) + ',' + Math.floor(p.x[i][2] / g), l = H.get(k); if (l) l.push(i); else H.set(k, [i]); }
}
function nearest(p, x, y, z, tol) { const g = p.cell, H = p.hash, a0 = Math.floor((x - tol) / g), a1 = Math.floor((x + tol) / g), b0 = Math.floor((y - tol) / g), b1 = Math.floor((y + tol) / g), c0 = Math.floor((z - tol) / g), c1 = Math.floor((z + tol) / g); let best = -1, bd = tol; for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) for (let c = c0; c <= c1; c++) { const l = H.get(a + ',' + b + ',' + c); if (l) for (const i of l) { const q = p.x[i], d = hyp(q[0] - x, q[1] - y, q[2] - z); if (d < bd) { bd = d; best = i; } } } return best; }
function same(A, B, M, tol, shared, step, lim) { // is B = M * A? -> { pm: point of A -> point of B, cm: corner of A -> look of B, at }
  const n = A.n0, pm = new Int32Array(n), used = new Uint8Array(n); for (let i = 0; i < n; i++) { const [x, y, z] = mul(M, A.x[i][0] - A.c[0], A.x[i][1] - A.c[1], A.x[i][2] - A.c[2]), j = nearest(B, x + B.c[0], y + B.c[1], z + B.c[2], tol); if (j < 0 || used[j]) return null; used[j] = 1; pm[i] = j; }
  const { T, C } = A.lv[0], b = B.lv[0], flip = det(M) < 0, cm = new Int32Array(T.length).fill(-1); if (!B.tri) { B.tri = new Map(); for (let i = 0; i < b.T.length; i += 3) B.tri.set(turn3(b.T[i], b.T[i + 1], b.T[i + 2]), i); } let odd = 0;
  for (let i = 0; i < T.length; i += 3) { const x = pm[T[i]], y = pm[T[i + 1]], z = pm[T[i + 2]], t = B.tri.get(flip ? turn3(x, z, y) : turn3(x, y, z)); if (t === undefined) { odd++; continue; } for (let j = 0; j < 3; j++) { const p = pm[T[i + j]]; cm[i + j] = b.C[t + (b.T[t] === p ? 0 : b.T[t + 1] === p ? 1 : 2)]; } }
  const like = (a, v) => { const N = A.L.N, K = B.L.N, [x, y, z] = mul(M, N[a * 3], N[a * 3 + 1], N[a * 3 + 2]); return x * K[v * 3] + y * K[v * 3 + 1] + z * K[v * 3 + 2]; };
  if (odd) { // a flat four-sided face may be cut the other way when its middle stays as light
    const mine = new Map(), { dark } = B.L, tri = (a, b, c) => B.tri.get(flip ? turn3(pm[a], pm[c], pm[b]) : turn3(pm[a], pm[b], pm[c])), look = (t, p) => b.C[t + (b.T[t] === pm[p] ? 0 : b.T[t + 1] === pm[p] ? 1 : 2)]; for (let i = 0; i < T.length; i += 3) if (cm[i] < 0) for (let j = 0; j < 3; j++) mine.set(T[i + j] + ',' + T[i + (j + 1) % 3], i);
    for (let i = 0; i < T.length; i += 3) if (cm[i] < 0) { let good = false; for (let j = 0; j < 3 && !good; j++) { const u = T[i + j], v = T[i + (j + 1) % 3], w = T[i + (j + 2) % 3], o = mine.get(v + ',' + u); if (o === undefined) continue; const x = [T[o], T[o + 1], T[o + 2]].find(p => p !== u && p !== v), s = tri(u, x, w), t = tri(x, v, w); if (s === undefined || t === undefined || look(s, x) !== look(t, x) || look(s, w) !== look(t, w) || Math.abs(dark[look(s, u)] + dark[look(t, v)] - dark[look(s, w)] - dark[look(s, x)]) > DARK_STEP * 2) continue;
        const [P, R, S, Y] = [u, v, w, x].map(p => A.x[p]), e = sub(R, P), c = cross(e, sub(S, P)), h = sub(Y, P), l = hyp(...c); if (l && Math.abs(c[0] * h[0] + c[1] * h[1] + c[2] * h[2]) / l < 4e-4) { good = true; cm[i + j] = look(s, u); cm[i + (j + 1) % 3] = look(t, v); cm[i + (j + 2) % 3] = look(s, w); } } if (!good) return null; } }
  const seen = new Map(); for (let i = 0; i < T.length; i++) { if (like(C[i], cm[i]) < lim) return null; const v = cm[i], w = seen.get(C[i]); if (w === undefined) seen.set(C[i], v); else if (v !== w && !alike(B.L, v, w)) return null; } // what looks the same there looks the same here
  return { pm, cm, M, flip };
}
function rotation(A, B, pm) { // the best turn that brings A to B, by quaternions (Horn)
  const S = new Float64Array(9); for (let i = 0; i < A.n0; i++) for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) S[a * 3 + b] += (A.x[i][a] - A.c[a]) * (B.x[pm[i]][b] - B.c[b]); return S;
}
const quat = S => { // eigenvector of the largest eigenvalue
  const [a, b, c, d, e, f, g, h, i] = S, K = [[a + e + i, f - h, g - c, b - d], [f - h, a - e - i, b + d, g + c], [g - c, b + d, e - a - i, f + h], [b - d, g + c, f + h, i - a - e]], s = Math.max(...K.flat().map(Math.abs)) * 4 || 1; let best = null, bv = -1e99;
  for (let j = 0; j < 4; j++) { let q = [0, 0, 0, 0]; q[j] = 1; q[(j + 1) % 4] = .3; for (let n = 0; n < 400; n++) { const r = K.map((R, i) => R[0] * q[0] + R[1] * q[1] + R[2] * q[2] + R[3] * q[3] + s * q[i]), l = hyp(...r); q = r.map(x => x / l); } const v = K.reduce((v, R, i) => v + q[i] * (R[0] * q[0] + R[1] * q[1] + R[2] * q[2] + R[3] * q[3]), 0); if (v > bv) { bv = v; best = q; } } return best[0] < 0 ? best.map(x => -x) : best; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], unit = a => { const l = hyp(...a) || 1; return a.map(x => x / l); };
const frame = (a, b, c) => { const x = unit(sub(b, a)), z = unit(cross(x, sub(c, a))); return [x, cross(z, x), z]; };
function move(A, B, step, shared) { // -> the movement that makes B out of A, or null
  const tol = step * .6 + A.L.grid + B.L.grid, lim = /^(body|glass)$/.test(B.L.name) ? .999995 : .9994; if (A.tint !== B.tint || Math.abs(A.inv[0] - B.inv[0]) > tol || Math.abs(A.inv[1] - B.inv[1]) > tol) return null;
  const good = (r, way) => r && place(A, B, r, way, step, shared, lim), e = tol * 2 * (A.inv[0] + tol) * 1.5;
  for (const w of PERMS.order) { const M = PERMS[w], ax = AXES[w >> 3]; let ok = true; for (let a = 0; a < 3 && ok; a++) for (let b = a; b < 3; b++) if (Math.abs(A.V[ax[a] * 3 + ax[b]] * ((w >> a ^ w >> b) & 1 ? -1 : 1) - B.V[a * 3 + b]) > e) { ok = false; break; } if (!ok) continue; const r = good(same(A, B, M, tol, shared, step, lim), w); if (r) return r; }
  // any other turn: the points furthest out must find their places
  const ca = A.c, cb = B.c; let i0 = 0; A.r.forEach((r, i) => { if (r > A.r[i0] + 1e-5) i0 = i; }); let i1 = -1, best = 1e-3; const u = unit(sub(A.x[i0], ca)); for (let i = 0; i < A.n0; i++) { const h = hyp(...cross(u, sub(A.x[i], ca))); if (h > best + 1e-5) { best = h; i1 = i; } } if (i1 < 0) return null;
  const D = hyp(...sub(A.x[i0], A.x[i1])), Fa = frame(ca, A.x[i0], A.x[i1]); let n = 0; for (let j0 = 0; j0 < B.n0; j0++) { if (Math.abs(B.r[j0] - A.r[i0]) > tol * 2) continue; for (let j1 = 0; j1 < B.n0; j1++) { if (Math.abs(B.r[j1] - A.r[i1]) > tol * 2 || Math.abs(hyp(...sub(B.x[j0], B.x[j1])) - D) > tol * 2) continue; if (n++ > 200) return null; const Fb = frame(cb, B.x[j0], B.x[j1]);
    for (const s of [1, -1]) { const M = new Float64Array(9); for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) M[a * 3 + b] = Fb[0][a] * Fa[0][b] + Fb[1][a] * Fa[1][b] + Fb[2][a] * Fa[2][b] * s; const r = same(A, B, M, tol * 1.6, shared, step, lim); if (r) { const g = good(r, 48 + (s < 0)); if (g) return g; } } } }
  return null;
}
function place(A, B, r, way, step, shared, lim) { // in whole steps, as the reader will do it: no point further off than a step, and what touches another piece exactly right
  let q; if (way > 47) { const S = rotation(A, B, r.pm), s = way & 1 ? -1 : 1, k = quat(S.map(x => x * s)); q = [1, 2, 3].map(i => Math.round(k[i] * 32767)); r.M = turn(way, q); }
  if (way > 47) for (let i = 0; i < r.cm.length; i++) { const v = A.lv[0].C[i] * 3, w = r.cm[i] * 3, n = mul(r.M, A.L.N[v], A.L.N[v + 1], A.L.N[v + 2]); if (n[0] * B.L.N[w] + n[1] * B.L.N[w + 1] + n[2] * B.L.N[w + 2] < lim) return null; }
  const M = r.M, n = A.n0, p0 = A.pts[A.lv[0].T[0]], d = [new Map(), new Map(), new Map()], O = []; for (let i = 0; i < n; i++) { const o = mul(M, A.pts[i][0] - p0[0], A.pts[i][1] - p0[1], A.pts[i][2] - p0[2]).map(x => Math.floor(x + .5)); O.push(o); for (let a = 0; a < 3; a++) { const x = B.pts[r.pm[i]][a] - o[a]; d[a].set(x, (d[a].get(x) || 0) + 1); } }
  const at = d.map(m => [...m].sort((a, b) => b[1] - a[1] || a[0] - b[0])[0][0]); for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) { const e = Math.abs(at[a] + O[i][a] - B.pts[r.pm[i]][a]); if (e > (shared(B.pts[r.pm[i]]) ? 0 : 1)) return null; }
  return { of: A, pm: r.pm, cm: r.cm, way, q, shift: mul(M, ...p0).map((x, a) => at[a] - Math.floor(x + .5)), M, flip: r.flip };
}

// ---- which versions a piece and its twins get ----
function rim({ T }, p, touch) { // where the edge of a version lies on other pieces
  const at = p.tw?.pm, E = new Map(), on = a => a >= p.n0 || touch(p.pts[at ? at[a] : a]); if (at && T.some(a => a >= p.n0)) return null; for (let i = 0; i < T.length; i++) { const a = T[i], b = T[after(i)], k = a < b ? a * 1048576 + b : b * 1048576 + a; E.set(k, !E.get(k)); }
  return [...E.keys()].filter(k => E.get(k) && on(k % 1048576) && on(Math.floor(k / 1048576))).sort((a, b) => a - b).join();
}
function plan(A, err, touch) { // A.vers: [{ l, T, C, by }] in points and looks of A, run of every member: number of the version at each level, -1 nothing
  const nl = err.length, size = 2 * Math.max(...A.r), G = [A, ...A.twins], V = A.vers = [{ l: 0, T: A.lv[0].T, n: A.lv[0].T.length / 3 }], rims = new Map(), edge = (v, i) => { let m = rims.get(v); if (!m) rims.set(v, m = []); return m[i] ??= rim(v, G[i], touch); }, back = p => p === A ? null : (p.inv_ ||= (() => { const m = new Int32Array(p.n0); p.tw.pm.forEach((b, a) => m[b] = a); return m; })()); for (const p of G) { p.run = new Array(nl).fill(-1); p.run[0] = 0; p.of = new Map(); p.mine = new Map(); A.lv[0].C.forEach((c, i) => { const x = p.tw ? p.tw.cm[i] : c; if (!p.of.has(x)) p.of.set(x, c); if (!p.mine.has(c)) p.mine.set(c, x); }); } // of: a look of the member -> of A, mine: back
  for (let l = 1; l < nl; l++) {
    const want = G.map(p => p.lv[l] && (p.lv[l] === p.lv[l - 1] && p.want ? p.want : p.want = (() => { const { T } = p.lv[l], m = back(p), C = p.lv[l].C.map(c => p.of.get(c) ?? p.of.get(closest(p.L, c, p.of))); if (!m) return { l, T, C, by: p, n: T.length / 3 }; const t = Array.from(T, x => m[x]), c = C; if (p.tw.flip) for (let i = 0; i < t.length; i += 3) { [t[i + 1], t[i + 2]] = [t[i + 2], t[i + 1]]; [c[i + 1], c[i + 2]] = [c[i + 2], c[i + 1]]; } return { l, T: t, C: c, by: p, n: t.length / 3 }; })()));
    const lit = (i, v) => { if (!v.l || size < err[l] * 40) return true; const p = G[i], { T, C } = p.lv[l], at = new Map(); T.forEach((t, j) => { const a = at.get(t); if (a) a.push(C[j]); else at.set(t, [C[j]]); }); return v.T.every((t, j) => { const a = at.get(p.tw ? p.tw.pm[t] : t), x = p.mine.get(v.C[j]); return !a || Math.min(...a.map(c => unlike(p.L, c, x))) < 1.5; }); }; // is it as light there as the member itself? Asked of pieces that are some 26 points wide where the level is shown (its error is .65 of a point there)
    const may = (i, v) => v === want[i] || v.n >= want[i].n * .93 && edge(v, i) === edge(want[i], i) && lit(i, v), left = [...G.keys()].filter(i => want[i] && G[i].run[l - 1] >= 0), least = i => { let b = -1; for (let j = G[i].run[l - 1]; j < V.length; j++) if ((b < 0 || V[j].n < V[b].n) && may(i, V[j])) b = j; return b; }, now = G.map(() => 1e9); for (const i of left) now[i] = V[least(i)]?.n ?? 1e9; // a twin may take over a version that has the same edge as its own towards other pieces, or there would be a gap
    for (;;) { // a new version comes when somebody needs it, or when it saves enough triangles, or bits, in all of them together
      let best = null, bg = 0; const seen = new Set(V.map(v => v.T.join())); for (const j of left) { const v = want[j], k = v.T.join(); if (seen.has(k) && now[j] < 1e9) continue; seen.add(k); let g = -PER_TRI * v.n - 15; for (const i of left) if (v.n < now[i] && may(i, v)) g += (now[i] - v.n) * WORTH; if (g > bg) { bg = g; best = v; } }
      if (!best) break; best.l = l; V.push(best); for (const i of left) if (best.n < now[i] && may(i, best)) now[i] = best.n;
    }
    for (const i of left) G[i].run[l] = least(i);
  }
}

// ---- the rows of js/mesh.js ----
const after = i => i % 3 === 2 ? i - 2 : i + 1, before = i => i % 3 ? i - 1 : i + 2, zz = x => (x << 1 ^ x >> 31) >>> 0, clamp = x => x < 0 ? 0 : x > 255 ? 255 : x;
const LIM = [.0105, .0035, .0012]; // a normal may stay where the faces look when it is no further off, in radians: dull things, polished metal, paint and glass
function order(t) { // triangles in the order that makes the graphics card and the file happy; every look counts as a vertex
  const ids = new Map(), J = new Uint32Array(t.T.length); for (let i = 0; i < J.length; i++) { const k = t.T[i] * 4194304 + t.C[i]; let x = ids.get(k); if (x === undefined) ids.set(k, x = i); J[i] = x; } if (!J.length) return t; const K = J.slice(), [R] = ME.reorderMesh(K, true, true), back = new Uint32Array(J.length); R.forEach((x, i) => { if (x !== 0xffffffff) back[x] = i; }); return { ...t, T: Array.from(K, x => t.T[back[x]]), C: Array.from(K, x => t.C[back[x]]) };
}
class Rows {
  constructor(lo) { this.S = Object.fromEntries(ROWS.map(r => [r, []])); this.lo = lo; this.P = []; this.at = []; this.ring = []; this.as = []; this.born = []; this.cur = []; this.I = []; this.dark = []; this.uv = []; this.rgb = []; this.map = []; this.np = this.nw = 0; this.last = [0, 0, 0]; this.shift = [0, 0, 0]; }
  count(r, v) { if (v < 255) this.S[r].push(v); else { if (v >= 2 ** 24) throw new Error(`${v} is too large`); this.S[r].push(255); this.S.big.push(v & 255, v >> 8 & 255, v >> 16); } }
  num(r, v) { this.count(r, zz(v)); }
  two(a, b, v) { v = zz(v << 16 >> 16) & 65535; this.S[a].push(v & 255); this.S[b].push(v >> 8); }
  other(l, key) { // the look that is wanted, seen from the one that is expected. When it is that one, the reader does not even look, so it does not count as used
    let w = this.looks.get(key), k = 0; const { ring, at } = this; if (w === undefined) { w = this.nw++; at[w] = at[l]; ring[w] = ring[l]; ring[l] = w; this.looks.set(key, w); if (this.full) this.as[w] = w; else { const s = this.copy(key); this.num('copy', s - this.src); this.as[w] = this.src = s; } this.cur[at[w]] = w; return [1, w]; }
    for (let j = l; j !== w; j = ring[j]) if (++k > 999) throw new Error('a look of another point'); if (k) this.cur[at[w]] = w; if (k > 1) this.count('far', k); return [k > 1 ? 3 : k * 2, w];
  }
  corner(t, key) {
    const p = this.id[t], { V } = this; let v = 0; if (p >= 0 && this.used.has(p)) { for (v = 1; v < 15 && !(v <= this.nv && V[this.nv - v & 15] === p); v++); if (v < 15) { const [r, w] = this.other(this.cur[p], key); return [v, r, w]; } this.count('far', this.list.length - 1 - this.list.lastIndexOf(p)); V[this.nv++ & 15] = p; const [r, w] = this.other(this.cur[p], key); return [15, r, w]; }
    let q = p; if (!this.full) { if (p < 0) q = this.np; this.num('use', q - this.near); this.near = q; } if (p < 0) { this.id[t] = q = this.np++; const x = this.pts[t]; for (let a = 0; a < 3; a++) { this.two('low', 'high', x[a] - this.last[a]); this.P.push(x[a]); } this.last = x; const w = this.nw++; this.at[w] = q; this.ring[w] = this.cur[q] = this.as[w] = w; if (!this.full) { const s = this.copy(key); this.num('copy', s - this.src); this.as[w] = this.src = s; } this.looks.set(key, w); }
    this.used.add(q); this.list.push(q); V[this.nv++ & 15] = q; const [r, w] = this.other(this.cur[q], key); return [0, r, w];
  }
  version(T, K, full) { // T: points of the piece, K: names of the looks
    const { I, at, S } = this, E = new Int32Array(16); this.V = new Int32Array(16); this.full = full; this.used = new Set(); this.list = []; this.nv = 0; let ne = 0; const start = I.length;
    for (let i = 0; i < T.length; i += 3) { const n = I.length; let e = 0, j = 0, f, found = false; // the last edge that this triangle lies on
      for (; e < 15 && e < ne && !found; e++) { f = E[ne - 1 - e & 15]; const a = at[I[f]], b = at[I[after(f)]]; for (j = 0; j < 3; j++) if (this.id[T[i + j]] === b && this.id[T[i + (j + 1) % 3]] === a) { found = true; break; } }
      if (found) { e--; const [t0, t1, t2] = [0, 1, 2].map(k => i + (j + k) % 3), a = I[f], b = I[after(f)], A = at[a] * 3, B = at[b] * 3, D = at[I[before(f)]] * 3, { P } = this; if (full && !this.used.has(this.id[T[t2]])) this.last = [0, 1, 2].map(k => P[A + k] + P[B + k] - P[D + k]); const [r0, x] = this.other(b, K[t0]), [r1, y] = this.other(a, K[t1]), [v, r2, z] = this.corner(T[t2], K[t2]); I.push(x, y, z); S.tri.push(e << 4 | v); S.look.push(r0 | r1 << 2 | r2 << 4); }
      else { const c = [0, 1, 2].map(k => { const c = this.corner(T[i + k], K[i + k]); I.push(c[2]); return c; }); S.tri.push(240 | c[0][0], c[1][0] | c[2][0] << 4); S.look.push(c[0][1] | c[1][1] << 2 | c[2][1] << 4); E[ne++ & 15] = n; }
      E[ne++ & 15] = n + 2; E[ne++ & 15] = n + 1; }
    return start;
  }
  mate(n) { const t = this.born[n], a = this.I[after(t)], b = this.I[before(t)]; return [a < n ? a : b < n ? b : -1, b < n ? b : a < n ? a : -1]; }
  picture(L, v, n, e, g) { const { q, U, X, maps } = L, ok = m => m && Math.abs(X[v * 3 + m[0]] * m[1] + m[2] - U[v * 2]) < .0006 + 1.5 * (q.us?.[0] || 1) / 65535 && Math.abs(X[v * 3 + m[3]] * m[4] + m[5] - U[v * 2 + 1]) < .0006 + 1.5 * (q.us?.[1] || 1) / 65535, m = ok(maps[g - 1]) ? g : maps.findIndex(ok) + 1;
    this.S.map.push(m === g ? 0 : m + 1); this.map[n] = m; if (m) { const [a, s, u, b, t, w] = L.told[m - 1], p = this.at[n] * 3; this.uv[n * 2] = Math.fround(this.P[p + a] * s + u); this.uv[n * 2 + 1] = Math.fround(this.P[p + b] * t + w); } else for (let a = 0; a < 2; a++) { const x = e < 0 ? 0 : Math.round(this.uv[e * 2 + a] * 4096), r = Math.round(U[v * 2 + a] * 4096) - x, far = Math.abs(r) > 32767; this.two('ulow', 'uhigh', far ? -32768 : r); if (far) this.num('ulow', r); this.uv[n * 2 + a] = Math.fround((x + r) / 4096); } return m; }
  stain(L, v, n, e, c, how) { const { q, dark } = L, { rgb } = this, want = a => a < 3 ? q.c[v * 4 + a] : q.b[v * 4 + a - 3], step = (a, was) => { const r = Math.round((want(a) - was) / TINT_STEP); this.num('stain', r); return clamp(was + r * TINT_STEP); };
    if (how < 2) { const t = c[0] >= c[1] && c[0] >= c[2] ? 0 : c[1] >= c[2] ? 1 : 2, x = how ? step(t, e < 0 ? c[t] : rgb[e * 5 + t]) / c[t] : 1; for (let a = 0; a < 5; a++) rgb[n * 5 + a] = a < 3 ? Math.floor(Math.min(255, c[a] * x + .5)) : c[a]; } else for (let a = 0; a < 5; a++) rgb[n * 5 + a] = step(a, e < 0 ? c[a] : rgb[e * 5 + a]); }
  shade(want, was, row) { const r = Math.round((want - was) / DARK_STEP); this.num(row, r); return clamp(was + r * DARK_STEP); }
}
function toward(L, v, a, b, d, step, lim) { // the byte for a normal, and what follows when it does not fit in one
  const x = L.N[v * 3], y = L.N[v * 3 + 1], z = L.N[v * 3 + 2], [tx, ty, tz, bx, by, bz] = across(a, b, d); const u = x * tx + y * ty + z * tz, w = x * bx + y * by + z * bz, h = x * a + y * b + z * d; if (h > 0 && hyp(u, w) < lim || !(u || w || h)) return [0]; const g = Math.abs(u) + Math.abs(w) + Math.abs(h); let X = u / g, Y = w / g; if (h < 0) { const t = X; X = (1 - Math.abs(Y)) * (X < 0 ? -1 : 1); Y = (1 - Math.abs(t)) * (Y < 0 ? -1 : 1); } X = Math.round(X / step); Y = Math.round(Y / step); return !X && !Y ? [0] : Math.abs(X) < 8 && Math.abs(Y) < 8 ? [(X + 7) * 15 + Y + 8] : [226, X, Y];
}
function whole(R, p, m) { // a piece that is not a movement of another one
  const { L } = p, { S } = R, w0 = p.w0 = R.nw, i0 = R.I.length, step = NORMAL_STEP[m.fine], v0 = p.vers[0]; R.pts = p.pts; R.id = p.ids = new Int32Array(p.pts.length).fill(-1); R.looks = new Map(); const name = (t, c) => t * 4194304 + c;
  R.count('count', v0.T.length / 3); R.version(v0.T, v0.T.map((t, i) => name(t, v0.C[i])), true); const wf = p.wf = R.nw; for (let t = R.I.length; t-- > i0;) R.born[R.I[t]] = t; p.vert = new Int32Array(wf - w0); for (const [k, n] of R.looks) p.vert[n - w0] = k % 4194304; p.corner = new Int32Array(wf - w0); v0.T.forEach((t, i) => { p.corner[R.looks.get(name(t, v0.C[i])) - w0] = i; });
  const N = new Float64Array((wf - w0) * 3); for (let i = i0; i < R.I.length; i += 3) { const [a, b, c] = [0, 1, 2].map(j => R.at[R.I[i + j]] * 3), e = [0, 1, 2].map(k => R.P[b + k] - R.P[a + k]), f = [0, 1, 2].map(k => R.P[c + k] - R.P[a + k]), n = cross(e, f); for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) N[(R.I[i + j] - w0) * 3 + k] += n[k]; }
  for (let n = w0; n < wf; n++) { const j = (n - w0) * 3, l = hyp(N[j], N[j + 1], N[j + 2]), v = p.vert[n - w0], [d, X, Y] = toward(L, v, ...(l ? [N[j] / l, N[j + 1] / l, N[j + 2] / l] : [0, 1, 0]), step, LIM[m.fine]); S.normal.push(d); if (d === 226) { R.num('steep', X); R.num('steep', Y); }
    const [e, f] = R.mate(n); if (L.name !== 'col') R.dark[n] = R.shade(L.dark[v], e < 0 ? 255 : R.dark[e] + R.dark[f] + 1 >> 1, 'dark'); if (L.maps) R.picture(L, v, n, e, e < 0 ? 1 : R.map[e]); if (m.tint) R.stain(L, v, n, e, p.col, p.tint); }
  // coarser versions use the same points and looks where they can; a look that is not there is copied from another point
  R.near = p.p0; R.src = w0; const of = new Map(), at = new Map(); p.vert.forEach((c, j) => { if (!of.has(c)) of.set(c, w0 + j); const q = R.at[w0 + j], l = at.get(q); if (l) l.push(j + w0); else at.set(q, [j + w0]); }); const near = [.9994, .9998, .9999][m.fine];
  const fits = (a, b) => { if (a === b) return true; const x = p.vert[a - w0], y = p.vert[b - w0], { N, q } = L; if (Math.abs(L.dark[x] - L.dark[y]) > DARK_STEP || N[x * 3] * N[y * 3] + N[x * 3 + 1] * N[y * 3 + 1] + N[x * 3 + 2] * N[y * 3 + 2] < near) return false; if (L.maps && (R.map[a] !== R.map[b] || !R.map[a])) return false; if (p.tint) for (let c = 0; c < 4; c++) if (Math.abs((c < 3 ? q.c[x * 4 + c] - q.c[y * 4 + c] : 0)) > 6 || Math.abs(q.b[x * 4 + c] - q.b[y * 4 + c]) > 6) return false; return true; };
  R.looks = new Map(); for (let n = w0; n < wf; n++) R.looks.set(n, n); R.copy = k => k % 4194304 + w0;
  for (const v of p.vers.slice(1)) { const K = v.T.map((t, i) => { const q = R.id[t], s = of.get(v.C[i]), l = at.get(q), own = l?.find(n => R.as[n] === s) ?? l?.find(n => fits(R.as[n], s)); return own ?? (t + 1) * 4194304 + s - w0; });
    R.count('count', v.T.length / 3); S.piece.push(v.l); const n0 = R.nw; R.version(v.T, K, false); for (let n = n0; n < R.nw; n++) { const l = at.get(R.at[n]); if (l) l.push(n); else at.set(R.at[n], [n]); } for (const [k, n] of [...R.looks]) if (n >= n0) { R.looks.delete(k); R.looks.set(n, n); } }
  p.w1 = R.nw; p.p1 = R.np;
}
function movement(R, p, m) {
  const { L } = p, { of: A, way, q, shift, cm } = p.tw, d = R.nw - A.w0; p.w0 = R.nw; R.count('count', m.firsts.length - 1 - m.firsts.indexOf(A)); R.S.piece.push(way); if (way > 47) for (const x of q) R.two('mlow', 'mhigh', x); shift.forEach((x, a) => R.two('mlow', 'mhigh', x - R.shift[a])); R.shift = shift; const way2 = Array.from({ length: 256 }, (_, i) => i);
  const j = A.p0 * 3, p0 = R.P.slice(j, j + 3), at = mul(turn(way, q), ...p0).map((x, a) => Math.floor(x + .5) + shift[a]), M = turn(way, q); for (let i = j; i < A.p1 * 3; i += 3) R.P.push(...mul(M, R.P[i] - p0[0], R.P[i + 1] - p0[1], R.P[i + 2] - p0[2]).map((x, a) => at[a] + Math.floor(x + .5)));
  for (let r = A.w0; r < A.w1; r++) { const n = R.nw++; R.at[n] = R.at[r] + R.np - A.p0; R.as[n] = R.as[r] + d; if (r >= A.wf) continue; const v = cm[A.corner[r - A.w0]], [k] = R.mate(r), e = k < 0 ? -1 : k + d; if (L.name !== 'col') R.dark[n] = R.shade(L.dark[v], clamp(R.dark[r] + (e < 0 ? 0 : R.dark[e] - R.dark[k])), 'mdark'); if (L.maps) { const i = way2[R.map[r]]; way2[R.map[r]] = R.picture(L, v, n, e, i); } if (m.tint) R.stain(L, v, n, e, p.col, p.tint); }
  R.np += A.p1 - A.p0; p.w1 = R.nw;
}
export function pack(name, file) { // -> { H, Ls, R, bytes }
  const { H: old, lods, levels } = read(file), nl = old.err.length, Ls = [], step = Math.max(FINE.has(name) ? .00025 : .0005, ...lods.flatMap(L => { const v = Object.values(L); return [0, 1, 2].map(a => (Math.max(...v.map(m => m.lo[a] + m.sz[a])) - Math.min(...v.map(m => m.lo[a]))) / 65500); })), H = { step, err: old.err }; for (const k in old) if (!['packed', 'lods', 'levels', 'err'].includes(k)) H[k] = old[k];
  lods.forEach((L, l) => { const snap = snapper(step); for (const k in L) Ls.push(layer(k, l, L[k], l && k in lods[0] || k === 'col' ? [] : levels.map(q => q[k]), snap)); });
  const many = new Map(), all = Ls.flatMap(L => L.pieces); for (const p of all) { p.lv[0] = order(p.lv[0]); for (const x of new Set(p.pts.slice(0, p.n0).map(String))) many.set(x + p.L.l, (many.get(x + p.L.l) || 0) + 1); }
  // movements: each piece is compared with those before that have as many points and triangles
  const by = new Map(); for (const p of all) { p.twins = []; measure(p); const k = p.n0 + ',' + p.lv[0].T.length, l = by.get(k) || []; by.set(k, l); if (p.pts.length === p.n0) for (let i = l.length - 1, n = 0; i >= 0 && n < 60; i--) { const A = l[i]; if (Math.abs(A.inv[0] - p.inv[0]) > .002) continue; n++; const t = move(A, p, step, x => many.get(x + p.L.l) > 1); if (t) { p.tw = t; A.twins.push(p); break; } } if (!p.tw) l.push(p); }
  for (const L of Ls) { L.maps = L.pic ? ways(L) : null; if (L.maps) L.told = L.maps.map(m => m.map((x, i) => i % 3 ? +(x * (i % 3 === 1 ? step : 1)).toPrecision(8) : x)); if (L.pic) H.pic = 1; if (L.pieces.some(p => p.tint)) H.tint = 1; } // told: scale and shift for places in steps
  const lo = [0, 1, 2].map(a => all.reduce((m, p) => p.pts.reduce((m, x) => Math.min(m, x[a]), m), 1e9) - 9), R = new Rows(lo), firsts = [], pal = new Map(); let tn = 0; H.lo = lo; H.pal = []; // nine steps of air: rounding may lead below
  for (const L of Ls) for (const p of L.pieces) { const c = p.col.join(); if (!pal.has(c)) { pal.set(c, pal.size); H.pal.push(p.col); } if (!p.tw) { plan(p, L.far ? old.err : [0], x => many.get(x + L.l) > 1); for (let i = 1; i < p.vers.length; i++) Object.assign(p.vers[i], order(p.vers[i])); p.vers[0] = p.lv[0]; tn += p.vers.reduce((n, v) => n + v.T.length / 3, 0); } }
  for (const L of Ls) for (const p of L.pieces) { const m = { fine: smooth(L.name, p.col), tint: H.tint, firsts }; p.p0 = R.np; R.S.piece.push(p.tw ? 0 : p.vers.length); R.count('count', pal.get(p.col.join())); if (H.tint) R.S.piece.push(p.tint); if (p.tw) movement(R, p, m); else { whole(R, p, m); firsts.push(p); } if (L.far) for (let l = 1, v = 0; l < nl; l++) { const r = p.run[l]; if (r < 0) { R.S.run.push(255); break; } R.S.run.push(r - v); v = r; } }
  H.n = [R.np, R.nw, tn]; H.layers = Ls.map(L => ({ k: L.name, l: L.l, n: L.pieces.length, ...(L.far && { far: 1 }), ...(L.pic && L.q.us && { wide: 1 }), ...(L.maps && { maps: L.told }) })); H.rows = ROWS.map(r => R.S[r].length);
  const job = pieces(H, ROWS.map(r => R.S[r])); let M; do M = job.next(); while (!M.done); for (const k of ['P', 'at', 'as', 'I', 'dark', 'uv', 'rgb']) if (R[k].some((x, i) => x !== M.value[k][i])) throw new Error(`${name}: js/mesh.js does not read the ${k} that were written`); // reader and writer must take every step alike
  const j = Buffer.from(JSON.stringify(H)), n = Buffer.alloc(4); n.writeUInt32LE(j.length); return { H, Ls, R, bytes: zlib.gzipSync(Buffer.concat([n, j, ...ROWS.map(r => Buffer.from(R.S[r]))]), { level: 9 }) };
}
const alike = ({ U, q, dark }, v, w) => { for (let a = 0; a < 2; a++) if (Math.abs(U[v * 2 + a] - U[w * 2 + a]) > .0006) return false; for (let a = 0; a < 4; a++) if (Math.abs((a < 3 ? q.c[v * 4 + a] - q.c[w * 4 + a] : dark[v] - dark[w])) > 6 || Math.abs(q.b[v * 4 + a] - q.b[w * 4 + a]) > 6) return false; return true; };
const unlike = ({ N, dark, q }, a, b) => Math.acos(Math.max(-1, Math.min(1, N[a * 3] * N[b * 3] + N[a * 3 + 1] * N[b * 3 + 1] + N[a * 3 + 2] * N[b * 3 + 2]))) * 3 + Math.abs(dark[a] - dark[b]) / 40 + Math.max(...[0, 1, 2].map(k => Math.abs(q.c[a * 4 + k] - q.c[b * 4 + k]))) / 25; // two looks: 1 for some 20 degrees, 40 of 255 in occlusion or 25 in colour
function closest(L, y, m) { const { X, pic } = L; let best = -1, bd = 1e9; for (const z of m.keys()) { const d = hyp(X[y * 3] - X[z * 3], X[y * 3 + 1] - X[z * 3 + 1], X[y * 3 + 2] - X[z * 3 + 2]) * (pic ? 10 : 1) + unlike(L, y, z); if (d < bd) { bd = d; best = z; } } return best; } // a look that the piece does not have: the next best one

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, IN = opt('--in', path.join(ROOT, 'assets/models')), OUT = opt('--out', path.join(ROOT, 'assets/mesh')); fs.mkdirSync(OUT, { recursive: true });
  for (const n of args.length ? args : fs.readdirSync(IN).filter(f => f.endsWith('.bin')).map(f => f.slice(0, -4))) { const t0 = Date.now(), f = path.join(IN, n + '.bin'), r = pack(n, f), all = r.Ls.flatMap(L => L.pieces); fs.writeFileSync(path.join(OUT, n + '.bin'), r.bytes); console.log(`${n.padEnd(16)} ${(fs.statSync(f).size / 1024).toFixed()} -> ${(r.bytes.length / 1024).toFixed()} KB  ${all.length} pieces, ${all.filter(p => p.tw).length} twins  ${((Date.now() - t0) / 1000).toFixed(1)} s`); }
}
