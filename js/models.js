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

// One layer in all its levels. They share one list of vertices, the coarsest level's in front: half the memory of a list for each, and what is far away reads only the start of it.
function layer(buf, base, m, name, packed, coarser = []) { // coarser: what the file holds for each coarser level, if anything -> [full mesh, level 1 or null, ...]
  const n = m.v, { q, s, U, c, b, I } = streams(buf, base, m, packed), room = coarser.reduce((a, t) => a + (t?.v || 0), n), at = new Uint32Array(room), by = new Uint32Array(room), next = new Uint32Array(room), head = new Uint32Array(n); let v = 0;
  const put = (a, l) => { let e = head[a]; while (e && by[e - 1] !== l) e = next[e - 1]; if (!e) { at[v] = a; by[v] = l; next[v] = head[a]; head[a] = e = ++v; } return e - 1; }; // where a corner is and how it looks may come from two vertices: a bevel that is gone leaves its place to the flat faces beside it
  const lists = coarser.map(() => null); for (let l = coarser.length; l--;) { const t = coarser[l]; if (!t?.v) continue; const R = new Bits(buf, base + t.o), A = R.steps(t.v), J = A.map(a => { const d = R.num(); return put(a, a + (d >>> 1 ^ -(d & 1))); }); lists[l] = [R.index(t.i, t.v), J]; }
  const own = new Uint32Array(n); for (let i = 0; i < n; i++) own[i] = put(i, i); lists.unshift([I, own]);
  const { lo, sz, ul, us } = m, P = new Float32Array(v * 3), N = new Float32Array(v * 3), F = us ? new Float32Array(v * 2) : new Uint16Array(v * 2), C = new Uint16Array(v * 4), B = new Uint16Array(v * 4);
  for (let i = 0, t = 0; i < v; i++) for (let k = 0, a = at[i] * 3, l = by[i] * 3; k < 3; k++, t++) { P[t] = lo[k] + q[a + k] / 65535 * sz[k]; N[t] = s[l + k] / 32767; }
  for (let i = 0, t = 0; i < v; i++) for (let k = 0, l = by[i] * 2; k < 2; k++, t++) F[t] = us ? ul[k] + U[l + k] / 65535 * us[k] : U[l + k];
  for (let i = 0, t = 0; i < v; i++) for (let k = 0, l = by[i] * 4; k < 4; k++, t++) { C[t] = k === 3 ? c[l + 3] * 257 : sq[c[l + k]]; B[t] = (k === 2 ? half8 : half)[b[l + k]]; }
  const A = { position: new THREE.BufferAttribute(P, 3), normal: new THREE.BufferAttribute(N, 3), uv: new THREE.BufferAttribute(F, 2, !us), color: new THREE.BufferAttribute(C, 4, true), pbr: new THREE.Float16BufferAttribute(B, 4) };
  let first; return lists.map(t => { if (!t) return null; const [I, J] = t, X = new (v < 65536 ? Uint16Array : Uint32Array)(I.length), g = new THREE.BufferGeometry(); for (let i = 0; i < X.length; i++) X[i] = J[I[i]]; for (const k in A) g.setAttribute(k, A[k]); g.setIndex(new THREE.BufferAttribute(X, 1)); g.name = name; if (first) { g.boundingBox = first.boundingBox.clone(); g.boundingSphere = first.boundingSphere.clone(); } else { first = g; g.computeBoundingBox(); g.computeBoundingSphere(); } return g; });
}

const gap = new MessageChannel(), due = []; gap.port1.onmessage = () => due.shift()(); const pause = () => new Promise(r => { due.push(r); gap.port2.postMessage(0); }); // a car keeps a phone busy for a third of a second, and some arrive while the title moves; a hidden tab slows timers down, not messages
const tris = L => Object.entries(L).reduce((n, [k, g]) => k === 'col' ? n : n + g.index.count / 3, 0);
let news = 0; // grows with every piece of any file: on a slow line files wait for each other, and only silence everywhere means that it is broken
// A file of assets/, asked for up to four times: a phone that goes from wifi to mobile data, or through a tunnel, loses everything that is on its way. Twenty seconds without a byte count as lost, too.
export async function load(path, as) {
  for (let n = 1; ; n++) {
    const c = new AbortController(); let was = news, quiet = 0; const t = setInterval(() => { if (was !== news) { was = news; quiet = 0; } else if (++quiet > 19) c.abort(); }, 1000);
    try {
      const r = await fetch(new URL(`../assets/${path}`, import.meta.url), { signal: c.signal }); news++; if (!r.ok) throw Object.assign(new Error(`${path}: ${r.status}`), { gone: r.status === 404 });
      const rd = r.body.getReader(), all = []; for (;;) { const { done, value } = await rd.read(); news++; if (done) break; all.push(value); } const b = new Blob(all, { type: r.headers.get('content-type') || '' }); return as === 'blob' ? b : await b[as]();
    } catch (e) { if (n > 3 || e.gone) throw e; } finally { clearInterval(t); }
    await new Promise(f => setTimeout(f, 1000 * n * n));
  }
}
async function fetchModel(name) {
  let b = await load(`models/${name}.bin`, 'arrayBuffer'); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); // a server may already have unpacked it
  const n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), base = 4 + n;
  const lods = H.lods.map(() => ({})), far = H.levels || [], levels = [lods[0], ...far.map(() => ({}))]; let err = H.err;
  for (const [i, L] of H.lods.entries()) for (const k in L) { // small stones have no near version: their levels come from the hand-made one
    const G = layer(b, base, L[k], k, H.packed, i && k in lods[0] ? [] : far.map(q => q[k])); lods[i][k] = G[0]; let last = G[0]; if (G.length > 1) far.forEach((q, l) => { if (k in q) levels[l + 1][k] = last = G[l + 1] || last; }); await pause(); // no vertices of its own: same as the level before
  }
  if (!err) { levels.push(...lods.slice(1)); err = levels.map((_, i) => i * .03); } // not processed yet: a guess for the hand-made level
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
