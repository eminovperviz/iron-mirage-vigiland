// Loads the meshes made by tools/blender, tools/lods.mjs and tools/pack.mjs: assets/mesh/<name>.bin. Two or three workers unpack them (js/mesh.js); where there are none, the page does it in small steps.
import * as THREE from 'three';
import { load } from './util.js';
import { inflate, unpack, worker } from './mesh.js';
import { light } from './gfx.js';
import { CARS } from './config.js';

const cache = new Map(), idle = [], line = []; let hands = navigator.hardwareConcurrency > 7 ? 3 : 2, busy = 0, asked = 0; // idle: workers without a file, line: files without a worker, hands: how many files at a time (one, when the page has to do it), asked: models that are on their way
const gap = new MessageChannel(), due = []; gap.port1.onmessage = () => due.shift()(); const pause = () => new Promise(r => { due.push(r); gap.port2.postMessage(0); }); // a hidden tab slows timers down, not messages
const near = new Set(['weapons', ...CARS.map(c => c.id)]), lean = name => !light.on ? 0 : near.has(name) ? .008 : .014; // the small picture of the light way never shows the finest levels: half of the memory that shapes take
async function here(b, fine) { const job = unpack(await inflate(b), fine); for (let t = performance.now(); ;) { const r = job.next(); if (r.done) return r.value; if (performance.now() - t > 6) { await pause(); t = performance.now(); } } }
const ask = (w, ...b) => new Promise(f => { let s = 0; const t = setInterval(() => ++s > 19 && end(null), 1000), end = r => { clearInterval(t); f(r); }; w.onmessage = e => end(e.data); w.onerror = w.onmessageerror = e => { e.preventDefault(); end(null); }; w.postMessage(b); }); // null: refused by a strict page, unknown to an old browser, stopped by a phone that is short of memory, or it hangs
async function numbers(b, fine) { // -> what unpack() gives
  if (busy >= hands) await new Promise(r => line.push(r)); else busy++;
  try {
    if (hands > 1) { let w, r; try { w = idle.pop() || worker(); r = await ask(w, b, fine); } catch { /* refused at once */ } if (r) { idle.push(w); return r; } w?.terminate(); hands = 1; }
    return await here(b, fine);
  } finally { if (line.length && busy <= hands) line.shift()(); else busy--; }
}

function geometries(l) { // the levels share one list of vertices
  const A = { position: new THREE.BufferAttribute(l.position, 3), normal: new THREE.BufferAttribute(l.normal, 3), uv: new THREE.BufferAttribute(l.uv, 2, l.uv.BYTES_PER_ELEMENT < 4), color: new THREE.BufferAttribute(l.color, 4, true), pbr: new THREE.Float16BufferAttribute(l.pbr, 4) };
  return l.levels.map(I => { if (!I) return I; const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, A[k]); g.setIndex(new THREE.BufferAttribute(I, 1)); g.name = l.name; g.boundingBox = new THREE.Box3(new THREE.Vector3(...l.lo), new THREE.Vector3(...l.hi)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(...l.middle), l.radius); return g; });
}
const tris = L => Object.entries(L).reduce((n, [k, g]) => k === 'col' ? n : n + g.index.count / 3, 0);
function build({ layers, ...rest }) {
  const lods = [{}], levels = rest.err.map((_, i) => i ? {} : lods[0]);
  for (const l of layers) { const G = geometries(l), k = l.name, L = lods[l.lod] ||= {}; L[k] = G[0]; let was = G[0]; for (let i = 1; i < G.length; i++) if (G[i] !== undefined) levels[i][k] = was = G[i] || was; } // null: same as the level before; small stones have no near version, their levels come from the hand-made one
  if (!lods[1]) { const t = tris(lods[0]) / 4, d = L => Math.abs(Math.log(tris(L) / t)); lods.push(levels.slice(1).reduce((a, L) => d(L) < d(a) ? L : a, levels[1] || lods[0])); }
  return { ...rest, lods, levels };
}
async function fetchModel(name) {
  asked++; try { const file = await load(`mesh/${name}.bin`, 'blob'); return { file, ...build(await numbers(file, lean(name))) }; }
  finally { if (!--asked) for (const w of idle.splice(0)) w.terminate(); } // nothing more to come: a phone needs their memory for other things
}
// { lods: [near, far], levels: [{ layerName: BufferGeometry }, ...], err: [0, metres, ...], ...extra }: a level may be drawn where err[i] is too small to see; a layer that is missing there has nothing left to draw
export const loadModel = name => { if (!cache.has(name)) cache.set(name, fetchModel(name).catch(e => { cache.delete(name); throw e; })); return cache.get(name); }; // after a failed download the next call tries again
const ready = new Map();
export async function preload(names, tick) { let i = 0; await Promise.all(names.map(async n => { try { ready.set(n, await loadModel(n)); } catch (e) { console.warn(e.message); } await tick?.(++i / names.length); })); }
export const model = name => { return ready.get(name) || { lods: [{}, {}], levels: [{}], err: [0] }; }; // a file that did not arrive leaves a gap, not a crash
export const hasModel = name => ready.has(name);
// A painted car lies packed on the graphics card, and a phone has no room for it twice: of its model only the bytes stay, a sixth. Whoever wants the shapes again unpacks them, in steps.
export async function putAway(name) { try { const { file } = ready.get(name); if (!file) return; const m = { bytes: await inflate(file) }; ready.set(name, m); cache.set(name, Promise.resolve(m)); } catch { /* then it stays as it is */ } }
export function* opening(name) { const m = ready.get(name); return m.levels ? m : build(yield* unpack(m.bytes, lean(name))); }
export const forget = names => { for (const n of names) { ready.delete(n); cache.delete(n); } }; // what was built from them keeps what it needs
