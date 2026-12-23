// Loads the meshes built by tools/blender and packed by tools/lods.mjs: assets/models/<name>.bin = gzip(u32 header size, JSON header, vertex streams, index lists).
import * as THREE from 'three';

const cache = new Map(), half = new Uint16Array(256), half8 = new Uint16Array(256), sq = new Uint16Array(256);
for (let i = 0; i < 256; i++) { half[i] = THREE.DataUtils.toHalfFloat(i / 255); half8[i] = THREE.DataUtils.toHalfFloat(i / 255 * 8); sq[i] = Math.round((i / 255) ** 2 * 65535); }

// Reader for one packed layer. Neighbours in the file are neighbours on the mesh, so everything is a small step from the entry before.
class Bits {
  constructor(buf, o) { this.b = new Uint8Array(buf); this.o = o; }
  num() { let x = 0, s = 0, c; do { c = this.b[this.o++]; x |= (c & 127) << s; s += 7; } while (c > 127); return x; }
  nums(n) { const A = new Uint32Array(n); for (let i = 0; i < n; i++) A[i] = this.num(); return A; }
  steps(n) { const A = new Uint32Array(n); for (let i = 0, p = 0; i < n; i++) { const d = this.num(); A[i] = p += d >>> 1 ^ -(d & 1); } return A; }
  index(n, v) { const A = v < 65536 ? new Uint16Array(n) : new Uint32Array(n); for (let i = 0, h = 0; i < n; i++) { const d = this.num(); A[i] = h - d; if (!d) h++; } return A; } // distance below the next unused vertex
  stream(n, c, T) { // component after component, low bytes before high bytes
    const A = new T(n * c), b = this.b, w = T.BYTES_PER_ELEMENT; for (let k = 0; k < c; k++, this.o += n * w) for (let i = 0, p = 0, q = k, o = this.o; i < n; i++, q += c) { const d = w > 1 ? b[o + i] | b[o + n + i] << 8 : b[o + i]; A[q] = p += d >> 1 ^ -(d & 1); } return A;
  }
}

function streams(buf, base, m, packed) {
  const n = m.v; let o = base + m.o; if (!packed) {
    const get = (T, c) => { const A = new T(buf.slice(o, o + n * c * T.BYTES_PER_ELEMENT)); o += A.byteLength; return A; }, r = { q: get(Uint16Array, 3), s: get(Int16Array, 3), U: get(Uint16Array, 2), c: get(Uint8Array, 4), b: get(Uint8Array, 4) };
    o += -(o - base) & 3; const I = new Uint32Array(buf.slice(o, o + m.i * 4)); return { ...r, I: n < 65536 ? new Uint16Array(I) : I };
  }
  const R = new Bits(buf, o), ref = R.nums(n); let k = 0; for (let i = 0; i < n; i++) if (!ref[i]) k++; // ref: how far back the same point was stored already
  const Q = R.stream(k, 3, Uint16Array), q = new Uint16Array(n * 3); k = 0; for (let i = 0; i < n * 3; i += 3) { const r = ref[i / 3]; if (r) for (let a = 0; a < 3; a++) q[i + a] = q[i + a - r * 3]; else for (let a = 0; a < 3; a++) q[i + a] = Q[k++]; }
  return { q, s: R.stream(n, 3, Int16Array), U: R.stream(n, 2, Uint16Array), c: R.stream(n, 4, Uint8Array), b: R.stream(n, 4, Uint8Array), I: R.index(m.i, n) };
}

function finish(name, A, I) { // A: attribute -> [array, size, normalized]
  const g = new THREE.BufferGeometry(); for (const k in A) { const [a, n, z] = A[k]; g.setAttribute(k, k === 'pbr' ? new THREE.Float16BufferAttribute(a, n) : new THREE.BufferAttribute(a, n, z)); }
  g.setIndex(new THREE.BufferAttribute(I, 1)); g.name = name; g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}

function layer(buf, base, m, name, packed) {
  const n = m.v, { q, s, U, c, b, I } = streams(buf, base, m, packed);
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) { P[i] = m.lo[i % 3] + q[i] / 65535 * m.sz[i % 3]; N[i] = s[i] / 32767; }
  let uv = [U, 2, true]; if (m.us) { const F = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) F[i] = m.ul[i & 1] + U[i] / 65535 * m.us[i & 1]; uv = [F, 2]; }
  const C = new Uint16Array(n * 4), B = new Uint16Array(n * 4); for (let i = 0; i < n * 4; i++) { C[i] = i % 4 === 3 ? c[i] * 257 : sq[c[i]]; B[i] = (i % 4 === 2 ? half8 : half)[b[i]]; }
  return finish(name, { position: [P, 3], normal: [N, 3], uv, color: [C, 4, true], pbr: [B, 4] }, I);
}

// One coarser level: its own small copy of the vertices it uses, so far away models do not drag the full vertex buffer through the GPU.
function thin(buf, base, m, g) {
  const R = new Bits(buf, base + m.o), map = R.steps(m.v), look = map.map(x => { const d = R.num(); return x + (d >>> 1 ^ -(d & 1)); }), A = {}; // where a corner is and how it looks may come from two vertices: a bevel that is gone leaves its place to the flat faces beside it
  for (const k in g.attributes) { const a = g.attributes[k], z = a.itemSize, F = a.array, T = new F.constructor(m.v * z), M = k === 'position' ? map : look; for (let i = 0, t = 0; i < m.v; i++) for (let j = 0, f = M[i] * z; j < z; j++) T[t++] = F[f + j]; A[k] = [T, z, a.normalized]; }
  return finish(g.name, A, R.index(m.i, m.v));
}

const gap = new MessageChannel(), due = []; gap.port1.onmessage = () => due.shift()(); const pause = () => new Promise(r => { due.push(r); gap.port2.postMessage(0); }); // a car keeps a phone busy for a third of a second, and some arrive while the title moves; a hidden tab slows timers down, not messages
const tris = L => Object.entries(L).reduce((n, [k, g]) => k === 'col' ? n : n + g.index.count / 3, 0);
async function fetchModel(name) {
  const r = await fetch(new URL(`../assets/models/${name}.bin`, import.meta.url)); if (!r.ok) throw new Error(`model ${name}: ${r.status}`);
  let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); // a server may already have unpacked it
  const n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), base = 4 + n;
  const lods = [], levels = []; let err = H.err;
  for (const L of H.lods) { const q = {}; for (const k in L) { q[k] = layer(b, base, L[k], k, H.packed); await pause(); } lods.push(q); }
  const full = k => lods[0][k] || lods[1][k]; levels.push(lods[0]); // small stones have no near version
  if (err) for (const L of H.levels) { const q = {}, last = levels.at(-1); for (const k in L) q[k] = L[k].v ? thin(b, base, L[k], full(k)) : last[k] || full(k); levels.push(q); await pause(); } // no vertices of its own: same as the level before
  else { levels.push(...lods.slice(1)); err = levels.map((_, i) => i * .03); } // not processed yet: a guess for the hand-made level
  if (!lods[1]) { const t = tris(lods[0]) / 4, d = L => Math.abs(Math.log(tris(L) / t)); lods.push(levels.slice(1).reduce((a, L) => d(L) < d(a) ? L : a, levels[1] || lods[0])); }
  return { ...H, lods, levels, err };
}
// { lods: [near, far], levels: [{ layerName: BufferGeometry }, ...], err: [0, metres, ...], ...extra }: a level may be drawn where err[i] is too small to see; a layer that is missing there has nothing left to draw
export const loadModel = name => { if (!cache.has(name)) cache.set(name, fetchModel(name).catch(e => { cache.delete(name); throw e; })); return cache.get(name); }; // after a failed download the next call tries again
const ready = new Map();
export async function preload(names, tick) { let i = 0; await Promise.all(names.map(async n => { try { ready.set(n, await loadModel(n)); } catch (e) { console.warn(e.message); } await tick?.(++i / names.length); })); }
export const model = name => { return ready.get(name) || { lods: [{}, {}], levels: [{}], err: [0] }; }; // a file that did not arrive leaves a gap, not a crash
export const hasModel = name => ready.has(name);
export const forget = names => { for (const n of names) { ready.delete(n); cache.delete(n); } }; // what was built from them keeps what it needs
