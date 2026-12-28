// Fewer triangles far away, fewer draw calls everywhere. A level is chosen so that its error stays under a pixel: the picture is the same, the work is not.
import * as THREE from 'three';
import { finish } from './util.js';
import { light } from './gfx.js';

const TOL = .65, HOLD = .85; // largest error on the screen in pixels; a coarser level must be clearly good enough, or things would flicker between two
const SLIDE = 1.5, TURN = 4 * Math.PI / 180; // metres and angle the camera may go on before what stands still is looked up again: until then the lists hold a little more than the picture shows
const eye = new THREE.Vector3(), planes = new Float32Array(24), _m = new THREE.Matrix4(), _f = new THREE.Frustum(), _v = new THREE.Vector3(), from = { p: new THREE.Vector3(1e9, 0, 0), q: new THREE.Quaternion(), t: 0, w: 0, lines: 0 }; let lines = 1, view = 0, stale = true;

// Once for every picture, when the camera stands still for it and before anything asks for a level.
export function lookFrom(cam, height) {
  const P = cam.projectionMatrix.elements, t = Math.atan(1 / P[5]), w = Math.atan(1 / P[0]); eye.copy(cam.position); lines = height * P[5] / 2;
  if (!stale && from.p.distanceToSquared(eye) < SLIDE * SLIDE && Math.abs(from.q.dot(cam.quaternion)) > Math.cos(TURN / 2) && Math.abs(from.t - t) + Math.abs(from.w - w) < .03 && Math.abs(from.lines / lines - 1) < .08) return;
  stale = false; view++; from.p.copy(eye); from.q.copy(cam.quaternion); from.t = t; from.w = w; from.lines = lines; const y = .1 * Math.tan(t + TURN + .03), x = .1 * Math.tan(w + TURN + .03);
  _f.setFromProjectionMatrix(_m.makePerspective(-x, x, y, -y, .1, cam.far).multiply(cam.matrixWorldInverse)); _f.planes.forEach((p, i) => { planes[i * 4] = p.normal.x; planes[i * 4 + 1] = p.normal.y; planes[i * 4 + 2] = p.normal.z; planes[i * 4 + 3] = p.constant + SLIDE; });
}
// may a ball around this place be in the picture?
const seen = (x, y, z, r) => { let q = 0; while (q < 24 && planes[q] * x + planes[q + 1] * y + planes[q + 2] * z + planes[q + 3] > -r) q += 4; return q > 23; };
export const viewNow = () => view; // another number: look again
export const inView = s => seen(s.center.x, s.center.y, s.center.z, s.radius);
// err: error of every level in metres, d: distance, now: the level in use
export function level(err, d, now = 99) { const e = Math.max(d, .25) * TOL / lines; let l = err.length - 1; while (l > 0 && err[l] > (l > now ? e * HOLD : e)) l--; return l; }
export const coarsest = (err, e) => { let l = err.length - 1; while (l > 0 && err[l] > e) l--; return l; };
// Levels of a model: files without them have a near and a far version
export const levelsOf = m => ({ levels: m.levels || m.lods, err: m.err || m.lods.map((_, i) => i * .03) });

// The space a geometry fills, when it uses only some of the vertices it shares with others.
export function boxOf(g) { const p = g.attributes.position.array, a = [1 / 0, 1 / 0, 1 / 0], b = [-1 / 0, -1 / 0, -1 / 0]; for (const i of g.index.array) for (let k = 0; k < 3; k++) { const v = p[i * 3 + k]; if (v < a[k]) a[k] = v; if (v > b[k]) b[k] = v; } return new THREE.Box3(_v.fromArray(a).clone(), _v.fromArray(b).clone()); }

class Thing { #on = true; get on() { return this.#on; } set on(v) { if (v !== this.#on) { this.#on = v; stale = true; } } } // drawn at all?
// Something that stands in the arena, seen from outside of its box.
export class Item extends Thing {
  constructor(M, box, err, shade = .05) { super(); this.lod = 0; this.d = 0; this.err = err; this.box = box; this.inv = new THREE.Matrix4(); this.sphere = new THREE.Sphere(); this.move(M); this.shade = shade < 0 ? -1 : coarsest(err, shade / this.s); }
  move(M) { const e = M.elements; this.s = Math.hypot(e[0], e[1], e[2]); this.inv.copy(M).invert(); this.box.getBoundingSphere(this.sphere).applyMatrix4(M); return this; }
  look() { const d = this.box.distanceToPoint(_v.copy(eye).applyMatrix4(this.inv)); this.lod = level(this.err, d, this.lod); this.d = d * this.s; } // measured in the model's own metres, so its scale does not matter
}

// Something that moves: a sphere is enough.
export class Mover extends Thing {
  constructor(r, err, shade = .03) { super(); this.lod = 0; this.d = 0; this.err = err; this.shade = coarsest(err, shade); this.sphere = new THREE.Sphere(new THREE.Vector3(), r); }
  look() { this.d = this.sphere.distanceToPoint(eye); this.lod = level(this.err, this.d, this.lod); }
}

// Many geometries in one set of buffers: every vertex list once, the index lists one after another. runs[i] = [first index, count] of list[i]
// An entry may also be a list of [geometry, picture]: they are drawn as one, and the last four bits of the colour's alpha say which picture a corner takes (see LAYERS in light.js)
const LAYOUT = [['position', 3, Float32Array], ['normal', 3, Float32Array], ['uv', 2, Float32Array], ['color', 4, Uint16Array, 65535], ['pbr', 4, Uint16Array]]; // name, numbers, their kind, what stands for 1
const SMALL = LAYOUT.map(L => L[0] === 'normal' ? ['normal', 4, Int8Array, 127] : L); // the light way: a third of a degree is fine enough
export const pack = list => finish(packing(list));
export function* packing(list) { // in steps
  const base = new Map(), all = [], geo = new THREE.BufferGeometry(); let nv = 0, ni = 0;
  const each = [], one = (g, n) => { const { position: p, uv } = g.attributes; let L = base.get(p); if (!L) base.set(p, L = []); let at = L.find(e => e.uv === uv && e.n === n); if (!at) { L.push(at = { g, uv, n, o: nv }); all.push(at); nv += p.count; } const c = g.index ? g.index.count : p.count, r = [ni, c, at.o]; ni += c; each.push([g, r]); return r; }; // the same shape with other picture coordinates is another list
  const runs = list.map(g => { if (!g) return null; if (!Array.isArray(g)) return one(g); const from = ni; for (const [q, n] of g) one(q, n); return ni > from ? [from, ni - from] : null; });
  const I = new (nv > 65535 ? Uint32Array : Uint16Array)(ni); for (const [g, [o, c, b]] of each) { if (g.index) I.set(g.index.array, o); else for (let i = 0; i < c; i++) I[o + i] = i; if (b) for (let i = o; i < o + c; i++) I[i] += b; yield; }
  for (let [name, size, T, unit = 0] of light.on ? SMALL : LAYOUT) {
    if (!all.some(e => e.g.attributes[name])) continue; if (name === 'uv' && light.on && all.every(({ g: { attributes: { uv: a } } }) => !a || (a.normalized && a.array.constructor === Uint16Array))) { T = Uint16Array; unit = 65535; }
    const A = new T(nv * size), half = name === 'pbr', norm = unit > 0, tag = name === 'color';
    if (tag) for (const { g, n, o } of all) if (n !== undefined && !g.attributes[name]) A.fill(65535, o * size, (o + g.attributes.position.count) * size);
    for (const { g, o: b } of all) {
      const a = g.attributes[name], n = g.attributes.position.count, o = b * size; if (!a) continue; yield;
      if (a.itemSize === size && a.array.constructor === T && a.normalized === norm) { A.set(a.array, o); continue; }
      if (a.itemSize === size && a.array.constructor === Uint16Array && a.normalized && T === Float32Array) { for (let i = 0, S = a.array; i < S.length; i++) A[o + i] = S[i] / 65535; continue; } // picture coordinates as the files hold them
      if (T === Int8Array && a.array.constructor === Float32Array && a.itemSize === 3) { for (let i = 0, j = o, S = a.array; i < S.length; i += 3, j += 4) { A[j] = Math.round(S[i] * 127); A[j + 1] = Math.round(S[i + 1] * 127); A[j + 2] = Math.round(S[i + 2] * 127); } continue; }
      for (let i = 0; i < n; i++) for (let k = 0; k < size; k++) { const v = k < a.itemSize ? a.getComponent(i, k) : 1; A[o + i * size + k] = half ? THREE.DataUtils.toHalfFloat(v) : norm ? Math.round(Math.max(-1, Math.min(1, v)) * unit) : v; }
    }
    if (tag) for (const { g, n, o } of all) if (n !== undefined) for (let i = o * size + 3, e = (o + g.attributes.position.count) * size; i < e; i += size) A[i] = A[i] & 65520 | n;
    geo.setAttribute(name, half ? new THREE.Float16BufferAttribute(A, size) : new THREE.BufferAttribute(A, size, norm));
  }
  geo.setIndex(new THREE.BufferAttribute(I, 1)); return { geo, runs };
}

// The levels of such lists as geometries of their own, which share all but the part of the index list they show
export const fused = K => { const { geo, runs } = pack(K); return runs.map(r => { if (!r) return null; const g = new THREE.BufferGeometry(); Object.assign(g.attributes, geo.attributes); g.index = geo.index; g.setDrawRange(r[0], r[1]); return g; }); };

// What the graphics card holds need not stay in the page as well: a phone closes pages that take too much memory.
const drop = function () { this.array = new this.array.constructor(0); };
export const handOver = (g, keep = []) => { for (const k in g.attributes) if (!keep.includes(k)) g.attributes[k].onUpload(drop); g.index.onUpload(drop); return g; };

// Everything of one material in one draw call. Each part shows the level its item is seen at; the sun's camera gets the level good enough for a shadow.
// What stands still is listed near things first, for as long as the view stays about the same. Things that move (live) keep their places in the list, empty when out of sight: so the card need not be told the order, twice in every frame.
// look() lists for the picture; three asks again when the sun's camera has changed the list in between.
const shapes = kinds => [...new Set(kinds.flat())]; // several kinds may share a shape: planes that differ in their number only
export class Batch extends THREE.BatchedMesh {
  static async make(kinds, n, material, step, live) { const job = packing(shapes(kinds)); let r; while (!(r = job.next()).done) await step(); return new Batch(kinds, n, material, live, r.value); } // a big one in short steps
  constructor(kinds, n, material, live = false, { geo, runs } = pack(shapes(kinds))) { // kinds: [[geometry of level 0, of level 1, ...], ...]
    super(n, 0, 0, material); this.live = live; this.view = -1; this.matrixAutoUpdate = false; const B = geo.index.array.BYTES_PER_ELEMENT, at = new Map(shapes(kinds).map((g, i) => [g, runs[i] && [runs[i][0] * B, runs[i][1]]]));
    this.geometry = handOver(geo); this.kinds = new Map(kinds.map(K => [K, K.map(g => at.get(g))])); this.parts = []; this.seen = []; this.boundingSphere = new THREE.Sphere(); this.frustumCulled = false; this.receiveShadow = true; this.renderOrder = 10; // after the cars, which mostly stand in front
    this._indirectTexture.image.data.forEach((_, i, I) => { I[i] = i; }); this._indirectTexture.needsUpdate = true;
  }
  get colorTexture() { return this._colorsTexture; } // three asks for it under this name, and without an answer looks up the program again for every draw
  add(kind, item, M, tint) {
    const i = this.parts.length, p = { i, kind: this.kinds.get(kind), item }; this._instanceInfo.push({ visible: true, active: true, geometryIndex: 0 }); this.parts.push(p); stale = true;
    if (M) this.setMatrixAt(i, M); if (tint !== undefined) this.setColorAt(i, new THREE.Color(tint)); return p;
  }
  one() { const T = this._indirectTexture; this.view = -1; this._multiDrawStarts[0] = 0; this._multiDrawCounts[0] = 3; this._multiDrawCount = 1; if (T.image.data[0]) { T.image.data[0] = 0; T.needsUpdate = true; } } // one triangle instead of all that is in view: see Gfx.rehearse()
  look() { if (this.view !== view || this.live) { this.#list(); this.visible = this.any; } }
  casts(p) { return this.parts.some(({ kind, item: { on, sphere: { center: c, radius: r } } }) => on && kind && Math.abs(c.x - p.x) < 62 + r && Math.abs(c.z - p.z) < 62 + r); } // anything near enough for the shadow map around this place?
  onBeforeRender(r, s, cam) { const sun = cam.isOrthographicCamera; if (sun || this.view !== view) this.#list(sun && cam); }
  #list(sun) {
    const { live, seen: L, _multiDrawStarts: S, _multiDrawCounts: C, _indirectTexture: T } = this, I = T.image.data; this.view = sun ? -1 : view; this.any = false; L.length = 0;
    if (sun) _f.setFromProjectionMatrix(_m.multiplyMatrices(sun.userData.cut || sun.projectionMatrix, sun.matrixWorldInverse));
    for (const p of this.parts) {
      const o = p.item, k = p.kind; if (live) C[p.i] = 0; if (!o.on || !k || (sun && o.shade < 0) || !(sun ? _f.intersectsSphere(o.sphere) : inView(o.sphere))) continue;
      const g = k[Math.min(sun ? o.shade : o.lod, k.length - 1)]; if (!g) continue; this.any = true; if (live) { S[p.i] = g[0]; C[p.i] = g[1]; } else { p.g = g; L.push(p); }
    }
    if (live) { this._multiDrawCount = this.parts.length; return; }
    if (!sun) L.sort(this.farFirst ? (a, b) => b.item.d - a.item.d : (a, b) => a.item.d - b.item.d);
    let n = 0; for (const p of L) { S[n] = p.g[0]; C[n] = p.g[1]; if (I[n] !== p.i) { I[n] = p.i; T.needsUpdate = true; } n++; }
    this._multiDrawCount = n;
  }
}

// Many copies of one small thing. Only the copies in view are listed, each at its own level.
export class Herd {
  // levels: [{ layer: geometry }, ...], r: radius of one copy, up: height of its middle, cast: 'still' = once into the big shadow map, 'live' = every frame into the one around the player, shade: what throws the shadow instead of one of the levels
  constructor(gfx, scene, { levels, err, mat, n, r, up = 0, cast, shade, tint = false, order = 0 }) {
    this.n = n; this.err = err; this.r = r; this.up = up; this.M = new Float32Array(n * 16); this.C = tint ? new Float32Array(n * 3) : null; this.s = new Float32Array(n); this.lod = new Uint8Array(n); this.live = cast === 'live'; this.moved = true; this.view = -1; this.places = [[0, n, 0, 0, 0, 1e9, 1, 1]];
    const set = (L, shadow) => {
      const M = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), C = tint && !shadow ? new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3) : null; M.setUsage(THREE.DynamicDrawUsage); C?.setUsage(THREE.DynamicDrawUsage);
      const meshes = Object.keys(L).filter(k => k !== 'col').map(k => { const m = new THREE.InstancedMesh(L[k], mat(k), 0); m.instanceMatrix = M; m.instanceColor = C; m.frustumCulled = m.visible = m.matrixAutoUpdate = false; m.receiveShadow = !shadow; m.renderOrder = order; if (shadow) { m.userData.shade = L[k]; gfx[cast === 'live' ? 'dynCasters' : 'staticCasters'].add(m); } scene.add(m); return m; });
      return { M, C, meshes, ids: new Int32Array(n).fill(-1), n: 0 };
    };
    this.sets = levels.map(L => set(L)); this.shadow = cast ? set(shade || levels[coarsest(err, cast === 'still' ? .1 : .03)], true) : null; // a point of the big map is .13 m wide
  }
  put(i, M, color) { const e = M.elements; this.M.set(e, i * 16); this.s[i] = Math.hypot(e[0], e[1], e[2]); if (color) color.toArray(this.C, i * 3); this.moved = true; }
  hide(i) { this.s[i] = 0; this.moved = true; }
  // Copies that stand still, sorted by place: most patches of ground are in view, or far enough for one level, as a whole. [first copy, end, middle x, y, z, radius, smallest and largest scale]
  #patches() {
    const { M, C, s, n } = this, S = 20, at = Float64Array.from(s, (k, i) => k ? Math.floor(M[i * 16 + 12] / S) * 1e4 + Math.floor(M[i * 16 + 14] / S) : 1e9), order = [...at.keys()].sort((a, b) => at[a] - at[b]), A = M.slice(), B = C?.slice(), k = s.slice(); this.places = [];
    for (let i = 0, was; i < n && k[order[i]]; i++) { const o = order[i]; M.set(A.subarray(o * 16, o * 16 + 16), i * 16); if (C) C.set(B.subarray(o * 3, o * 3 + 3), i * 3); s[i] = k[o]; if (at[o] !== was) { was = at[o]; this.places.push([i, i, 0, 0, 0, 0, 1e9, 0]); } this.places.at(-1)[1] = i + 1; }
    for (const p of this.places) {
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = p[0]; i < p[1]; i++) { p[6] = Math.min(p[6], s[i]); p[7] = Math.max(p[7], s[i]); for (let a = 0; a < 3; a++) { const v = M[i * 16 + 12 + a]; lo[a] = Math.min(lo[a], v); hi[a] = Math.max(hi[a], v); } }
      for (let a = 0; a < 3; a++) p[2 + a] = (lo[a] + hi[a]) / 2; p[5] = Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 + this.r * p[7] + this.up * (p[7] - p[6]); p[3] += this.up * p[6];
    }
  }
  update(focus) {
    if (this.view === view && !this.moved) return; this.view = view;
    const { M, s, sets, shadow, live, err, up } = this, still = shadow && !live && this.moved; for (const t of sets) t.n = 0; if (live || still) shadow.n = 0; if (this.moved && !live) this.#patches();
    for (let j = 0, P = this.places; j < P.length; j++) {
      const p = P[j], a = p[0], b = p[1], X = p[2], Y = p[3], Z = p[4], R = p[5], small = p[6], large = p[7]; // taken apart in one go, this would be 170 KB of garbage in every picture
      if (still) for (let i = a; i < b; i++) this.#list(shadow, i); if (!seen(X, Y, Z, R)) continue;
      const D = Math.hypot(X - eye.x, Y - eye.y, Z - eye.z), near = level(err, Math.max(.1, D - R) / large), far = level(err, (D + R) / small); if (this.r * large * lines < (D - R) * .4) continue; // smaller than a pixel
      if (near === far && !live) { const t = sets[near]; for (let i = a; i < b; i++) { this.lod[i] = near; this.#list(t, i); } continue; }
      for (let i = a; i < b; i++) {
        const k = s[i]; if (!k) continue; const o = i * 16, x = M[o + 12], y = M[o + 13] + up * k, z = M[o + 14], r = this.r * k; if (!seen(x, y, z, r)) continue;
        const d = Math.max(.1, Math.hypot(x - eye.x, y - eye.y, z - eye.z) - r); if (r * lines < d * .4) continue;
        this.#list(sets[this.lod[i] = level(err, d / k, this.lod[i])], i);
      }
    }
    if (live) for (let i = 0; i < this.n; i++) if (s[i] && Math.abs(M[i * 16 + 12] - focus.x) < 64 && Math.abs(M[i * 16 + 14] - focus.z) < 64) this.#list(shadow, i);
    for (const t of sets) this.#send(t); if (live || still) this.#send(shadow); this.moved = false;
  }
  #list(t, i) { if (t.ids[t.n] !== i) { t.ids[t.n] = i; t.new = true; } t.n++; }
  #send(t) {
    const n = t.n; for (const m of t.meshes) { m.count = n; m.visible = n > 0 && t !== this.shadow; } if (this.moved) t.ids.fill(-1, n); if (!n || !(t.new || this.moved)) return; t.new = false; // what is not listed now may have moved when it comes back
    const { M, C } = this, A = t.M.array, B = t.C?.array; for (let j = 0; j < n; j++) { let a = j * 16, b = t.ids[j] * 16; for (let k = 0; k < 16; k++) A[a++] = M[b++]; if (B) { a = j * 3; b = t.ids[j] * 3; B[a] = C[b]; B[a + 1] = C[b + 1]; B[a + 2] = C[b + 2]; } }
    for (const a of [t.M, t.C]) if (a) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
  }
}
