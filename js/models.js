// Loads the meshes built by tools/blender: assets/models/<name>.bin = gzip(u32 header size, JSON header, planar vertex streams).
import * as THREE from 'three';

const cache = new Map(), half = new Uint16Array(256), half8 = new Uint16Array(256), sq = new Uint16Array(256);
for (let i = 0; i < 256; i++) { half[i] = THREE.DataUtils.toHalfFloat(i / 255); half8[i] = THREE.DataUtils.toHalfFloat(i / 255 * 8); sq[i] = Math.round((i / 255) ** 2 * 65535); }

function layer(buf, base, m, name) {
  const n = m.v, g = new THREE.BufferGeometry(); let o = base + m.o;
  const q = new Uint16Array(buf, o, n * 3), P = new Float32Array(n * 3); o += n * 6; for (let i = 0; i < n * 3; i++) P[i] = m.lo[i % 3] + q[i] / 65535 * m.sz[i % 3];
  const s = new Int16Array(buf, o, n * 3), N = new Float32Array(n * 3); o += n * 6; for (let i = 0; i < n * 3; i++) N[i] = s[i] / 32767;
  const U = new Uint16Array(buf.slice(o, o + n * 4)); o += n * 4;
  let uvs = new THREE.BufferAttribute(U, 2, true); if (m.us) { const F = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) F[i] = m.ul[i & 1] + U[i] / 65535 * m.us[i & 1]; uvs = new THREE.BufferAttribute(F, 2); }
  const c = new Uint8Array(buf, o, n * 4), C = new Uint16Array(n * 4); o += n * 4; for (let i = 0; i < n * 4; i++) C[i] = i % 4 === 3 ? Math.round(Math.sqrt(sq[c[i]] / 65535) * 65535) : sq[c[i]];
  const b = new Uint8Array(buf, o, n * 4), B = new Uint16Array(n * 4); o += n * 4; for (let i = 0; i < n * 4; i++) B[i] = (i % 4 === 2 ? half8 : half)[b[i]];
  o += -(o - base) & 3; const I = new Uint32Array(buf.slice(o, o + m.i * 4));
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', uvs); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); g.setAttribute('pbr', new THREE.Float16BufferAttribute(B, 4));
  g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(I) : I, 1)); g.name = name; g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}

async function fetchModel(name) {
  const r = await fetch(new URL(`../assets/models/${name}.bin`, import.meta.url)); if (!r.ok) throw new Error(`model ${name}: ${r.status}`);
  let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); // a server may already have unpacked it
  const n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), base = 4 + n;
  return { ...H, lods: H.lods.map(L => Object.fromEntries(Object.entries(L).map(([k, m]) => [k, layer(b, base, m, k)]))) };
}
// { lods: [{ layerName: BufferGeometry }, ...], ...extra }
export const loadModel = name => { if (!cache.has(name)) cache.set(name, fetchModel(name)); return cache.get(name); };
const ready = new Map();
export async function preload(names, tick) { let i = 0; await Promise.all(names.map(async n => { try { ready.set(n, await loadModel(n)); } catch (e) { console.warn(e.message); } await tick?.(++i / names.length); })); }
export const model = name => { return ready.get(name) || { lods: [{}, {}] }; }; // a file that did not arrive leaves a gap, not a crash
export const hasModel = name => ready.has(name);
