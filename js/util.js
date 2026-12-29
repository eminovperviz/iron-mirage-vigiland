import * as THREE from 'three';

export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const finish = job => { let r; do r = job.next(); while (!r.done); return r.value; }; // long work that is written in steps, done at once
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const TAU = Math.PI * 2;
export const wrapAngle = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };

export function rng(seed) {
  let s = seed >>> 0;
  const f = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.range = (a, b) => a + (b - a) * f();
  f.pick = arr => arr[Math.floor(f() * arr.length)];
  f.int = (a, b) => Math.floor(f.range(a, b + 1));
  return f;
}
export const rand = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = arr => arr[Math.floor(Math.random() * arr.length)];

function hash2(x, y) { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export function noise2(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return lerp(lerp(hash2(xi, yi), hash2(xi + 1, yi), u), lerp(hash2(xi, yi + 1), hash2(xi + 1, yi + 1), u), v);
}
export function fbm2(x, y, o = 4) { let a = 0.5, s = 0, n = 0; for (let i = 0; i < o; i++) { s += a * noise2(x, y); n += a; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= 0.5; } return s / n; }

export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export async function copy(text) { // to the clipboard: true when it is there
  try { await navigator.clipboard.writeText(text); return true; } catch { /* not allowed, or an old browser */ }
  const e = document.createElement('textarea'), was = document.activeElement; e.value = text; e.style.cssText = 'position:fixed;opacity:0'; document.body.append(e); e.select(); const ok = document.execCommand('copy'); e.remove(); was?.focus?.(); return ok;
}
export const store = {
  get(k, d) { try { const v = localStorage.getItem('ironmirage.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('ironmirage.' + k, JSON.stringify(v)); } catch { /* storage may be off */ } },
};

let news = 0; // grows with every piece of any file: on a slow line files wait for each other, and only silence everywhere means that it is broken
// A file of assets/, asked for up to four times: a phone that goes from wifi to mobile data, or through a tunnel, loses everything that is on its way. Twenty seconds without a byte count as lost, too.
// Eight at a time and behind everything else the page asks for: the picture of a car must not wait for forty wrecks.
let busy = 0, again = false; const queue = []; try { again = !!sessionStorage.getItem('again'); } catch { /* storage may be off */ } // after "Try again" the server is asked about every file, whatever the browser keeps
export const files = { asked: 0, done: 0 }; // for the bar
export async function load(path, as) { files.asked++; if (busy > 7) await new Promise(r => queue.push(r)); else busy++; try { return await get(path, as); } finally { files.done++; if (queue.length) queue.shift()(); else busy--; } }
async function get(path, as) {
  for (let n = 1; ; n++) {
    const c = new AbortController(); let was = news, quiet = 0; const t = setInterval(() => { if (was !== news) { was = news; quiet = 0; globalThis.loadStep?.(); } else if (++quiet > 19) c.abort(); }, 1000); // while something still comes in, however slowly, the page does not offer to begin again
    try {
      const r = await fetch(new URL(`../assets/${path}`, import.meta.url), { signal: c.signal, priority: 'low', cache: again ? 'no-cache' : 'default' }); news++; if (!r.ok) throw Object.assign(new Error(`${path}: ${r.status}`), { gone: r.status === 404 });
      const rd = r.body.getReader(), all = []; for (;;) { const { done, value } = await rd.read(); news++; if (done) break; all.push(value); } const b = new Blob(all, { type: r.headers.get('content-type') || '' }); return as === 'blob' ? b : await b[as]();
    } catch (e) { if (n > 3 || e.gone) throw e; } finally { clearInterval(t); }
    await new Promise(f => setTimeout(f, 1000 * n * n));
  }
}
// Our files carry their own gzip, whatever the server does; one that has unpacked it already is fine, too.
export const unzip = async b => { const h = new Uint8Array(await b.slice(0, 2).arrayBuffer()); return h[0] === 0x1f && h[1] === 0x8b ? b.stream().pipeThrough(new DecompressionStream('gzip')) : b.stream(); };
