// Fewer triangles far away, fewer draw calls everywhere. A level is chosen so that its error stays under a pixel: the picture is the same, the work is not.
import * as THREE from 'three';
import { finish } from './util.js';

const TOL = .65, HOLD = .85; // largest error on the screen in pixels; a coarser level must be clearly good enough, or things would flicker between two
const eye = new THREE.Vector3(), planes = new Float32Array(24), _m = new THREE.Matrix4(), _f = new THREE.Frustum(), _v = new THREE.Vector3(); let lines = 1;

// Once a frame, when the camera stands still for the picture and before anything asks for a level.
export function lookFrom(cam, height) {
  eye.copy(cam.position); lines = height / (2 * Math.tan(cam.fov * Math.PI / 360)); _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
  _f.planes.forEach((p, i) => { planes[i * 4] = p.normal.x; planes[i * 4 + 1] = p.normal.y; planes[i * 4 + 2] = p.normal.z; planes[i * 4 + 3] = p.constant; });
}
// err: error of every level in metres, d: distance, now: the level in use
export function level(err, d, now = 99) { const e = Math.max(d, .25) * TOL / lines; let l = err.length - 1; while (l > 0 && err[l] > (l > now ? e * HOLD : e)) l--; return l; }
export const coarsest = (err, e) => { let l = err.length - 1; while (l > 0 && err[l] > e) l--; return l; };
// Levels of a model: files without them have a near and a far version
export const levelsOf = m => ({ levels: m.levels || m.lods, err: m.err || m.lods.map((_, i) => i * .03) });

// The space a geometry fills, when it uses only some of the vertices it shares with others.
export function boxOf(g) { const p = g.attributes.position.array, a = [1 / 0, 1 / 0, 1 / 0], b = [-1 / 0, -1 / 0, -1 / 0]; for (const i of g.index.array) for (let k = 0; k < 3; k++) { const v = p[i * 3 + k]; if (v < a[k]) a[k] = v; if (v > b[k]) b[k] = v; } return new THREE.Box3(_v.fromArray(a).clone(), _v.fromArray(b).clone()); }

// Something that stands in the arena, seen from outside of its box.
export class Item {
  constructor(M, box, err, shade = .05) { this.on = true; this.lod = 0; this.d = 0; this.err = err; this.box = box; this.inv = new THREE.Matrix4(); this.sphere = new THREE.Sphere(); this.move(M); this.shade = shade < 0 ? -1 : coarsest(err, shade / this.s); }
  move(M) { const e = M.elements; this.s = Math.hypot(e[0], e[1], e[2]); this.inv.copy(M).invert(); this.box.getBoundingSphere(this.sphere).applyMatrix4(M); return this; }
  look() { const d = this.box.distanceToPoint(_v.copy(eye).applyMatrix4(this.inv)); this.lod = level(this.err, d, this.lod); this.d = d * this.s; } // measured in the model's own metres, so its scale does not matter
}

// Something that moves: a sphere is enough.
export class Mover {
  constructor(r, err, shade = .03) { this.on = true; this.lod = 0; this.d = 0; this.err = err; this.shade = coarsest(err, shade); this.sphere = new THREE.Sphere(new THREE.Vector3(), r); }
  look() { this.d = this.sphere.distanceToPoint(eye); this.lod = level(this.err, this.d, this.lod); }
}

// Many geometries in one set of buffers: every vertex list once, the index lists one after another. runs[i] = [first index, count] of list[i]
const LAYOUT = [['position', 3, Float32Array], ['normal', 3, Float32Array], ['uv', 2, Float32Array], ['color', 4, Uint16Array, true], ['pbr', 4, Uint16Array]];
export const pack = list => finish(packing(list));
export function* packing(list) { // in steps
  const base = new Map(), all = [], geo = new THREE.BufferGeometry(); let nv = 0, ni = 0;
  const runs = list.map(g => { if (!g) return null; const { position: p, uv } = g.attributes; let L = base.get(p); if (!L) base.set(p, L = []); let at = L.find(e => e.uv === uv); if (!at) { L.push(at = { g, uv, o: nv }); all.push(at); nv += p.count; } const c = g.index ? g.index.count : p.count; ni += c; return [ni - c, c, at.o]; }); // the same shape with other picture coordinates is another list
  const I = new (nv > 65535 ? Uint32Array : Uint16Array)(ni); for (const [k, g] of list.entries()) { if (!g) continue; const [o, c, b] = runs[k]; if (g.index) I.set(g.index.array, o); else for (let i = 0; i < c; i++) I[o + i] = i; if (b) for (let i = o; i < o + c; i++) I[i] += b; yield; }
  for (const [name, size, T, norm = false] of LAYOUT) {
    if (!all.some(e => e.g.attributes[name])) continue;
    const A = new T(nv * size), half = name === 'pbr';
    for (const { g, o: b } of all) {
      const a = g.attributes[name], n = g.attributes.position.count, o = b * size; if (!a) continue; yield;
      if (a.itemSize === size && a.array.constructor === T && a.normalized === norm) { A.set(a.array, o); continue; }
      if (a.itemSize === size && a.array.constructor === Uint16Array && a.normalized && T === Float32Array) { for (let i = 0, S = a.array; i < S.length; i++) A[o + i] = S[i] / 65535; continue; } // picture coordinates as the files hold them
      for (let i = 0; i < n; i++) for (let k = 0; k < size; k++) { const v = k < a.itemSize ? a.getComponent(i, k) : 1; A[o + i * size + k] = half ? THREE.DataUtils.toHalfFloat(v) : norm ? Math.round(Math.min(1, v) * 65535) : v; }
    }
    geo.setAttribute(name, half ? new THREE.Float16BufferAttribute(A, size) : new THREE.BufferAttribute(A, size, norm));
  }
  geo.setIndex(new THREE.BufferAttribute(I, 1)); return { geo, runs };
}

// What the graphics card holds need not stay in the page as well: a phone closes pages that take too much memory.
const drop = function () { this.array = new this.array.constructor(0); };
export const handOver = (g, keep = []) => { for (const k in g.attributes) if (!keep.includes(k)) g.attributes[k].onUpload(drop); g.index.onUpload(drop); return g; };

// Everything of one material in one draw call. Each part shows the level its item is seen at; the sun's camera gets the level good enough for a shadow.
const shapes = kinds => [...new Set(kinds.flat())]; // several kinds may share a shape: planes that differ in their number only
export class Batch extends THREE.BatchedMesh {
  static async make(kinds, n, material, step) { const job = packing(shapes(kinds)); let r; while (!(r = job.next()).done) await step(); return new Batch(kinds, n, material, r.value); } // a big one in short steps
  constructor(kinds, n, material, { geo, runs } = pack(shapes(kinds))) { // kinds: [[geometry of level 0, of level 1, ...], ...]
    super(n, 0, 0, material); const B = geo.index.array.BYTES_PER_ELEMENT, at = new Map(shapes(kinds).map((g, i) => [g, runs[i] && [runs[i][0] * B, runs[i][1]]]));
    this.geometry = handOver(geo); this.kinds = new Map(kinds.map(K => [K, K.map(g => at.get(g))])); this.parts = []; this.seen = []; this.boundingSphere = new THREE.Sphere(); this.frustumCulled = false; this.receiveShadow = true; this.renderOrder = 10; // after the cars, which mostly stand in front
    this._indirectTexture.needsUpdate = true;
  }
  get colorTexture() { return this._colorsTexture; } // three asks for it under this name, and without an answer looks up the program again for every draw
  add(kind, item, M, tint) {
    const i = this.parts.length, p = { i, kind: this.kinds.get(kind), item }; this._instanceInfo.push({ visible: true, active: true, geometryIndex: 0 }); this.parts.push(p);
    if (M) this.setMatrixAt(i, M); if (tint !== undefined) this.setColorAt(i, new THREE.Color(tint)); return p;
  }
  one() { const T = this._indirectTexture; this._multiDrawStarts[0] = 0; this._multiDrawCounts[0] = 3; this._multiDrawCount = 1; if (T.image.data[0]) { T.image.data[0] = 0; T.needsUpdate = true; } } // one triangle instead of all that is in view: see Gfx.rehearse()
  onBeforeRender(r, s, cam) {
    const L = this.seen, S = this._multiDrawStarts, C = this._multiDrawCounts, T = this._indirectTexture, I = T.image.data, sun = cam.isOrthographicCamera; L.length = 0;
    _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.userData.cut || cam.projectionMatrix, cam.matrixWorldInverse));
    for (const p of this.parts) { const o = p.item; if (!o.on || !p.kind || (sun && o.shade < 0) || !_f.intersectsSphere(o.sphere)) continue; const g = p.kind[Math.min(sun ? o.shade : o.lod, p.kind.length - 1)]; if (g) { p.g = g; L.push(p); } }
    if (!sun) L.sort(this.farFirst ? (a, b) => b.item.d - a.item.d : (a, b) => a.item.d - b.item.d);
    let n = 0; for (const p of L) { S[n] = p.g[0]; C[n] = p.g[1]; if (I[n] !== p.i) { I[n] = p.i; T.needsUpdate = true; } n++; }
    this._multiDrawCount = n;
  }
}

// Many copies of one small thing. Every frame lists only the copies in view, each at its own level.
export class Herd {
  // levels: [{ layer: geometry }, ...], r: radius of one copy, up: height of its middle, cast: 'still' = once into the big shadow map, 'live' = every frame into the one around the player
  constructor(gfx, scene, { levels, err, mat, n, r, up = 0, cast, tint = false, order = 0 }) {
    this.n = n; this.err = err; this.r = r; this.up = up; this.M = new Float32Array(n * 16); this.C = tint ? new Float32Array(n * 3) : null; this.s = new Float32Array(n); this.lod = new Uint8Array(n); this.live = cast === 'live'; this.moved = true;
    const set = (L, shadow) => {
      const M = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), C = tint && !shadow ? new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3) : null; M.setUsage(THREE.DynamicDrawUsage); C?.setUsage(THREE.DynamicDrawUsage);
      const meshes = Object.keys(L).filter(k => k !== 'col').map(k => { const m = new THREE.InstancedMesh(L[k], mat(k), 0); m.instanceMatrix = M; m.instanceColor = C; m.frustumCulled = m.visible = false; m.receiveShadow = !shadow; m.renderOrder = order; if (shadow) { m.userData.shade = L[k]; gfx[cast === 'live' ? 'dynCasters' : 'staticCasters'].add(m); } scene.add(m); return m; });
      return { M, C, meshes, ids: new Int32Array(n).fill(-1), n: 0 };
    };
    this.sets = levels.map(L => set(L)); this.shadow = cast ? set(levels[coarsest(err, cast === 'still' ? .1 : .03)], true) : null; // a point of the big map is .13 m wide
  }
  put(i, M, color) { const e = M.elements; this.M.set(e, i * 16); this.s[i] = Math.hypot(e[0], e[1], e[2]); if (color) color.toArray(this.C, i * 3); this.moved = true; }
  hide(i) { this.s[i] = 0; this.moved = true; }
  update(focus) {
    const { M, s, sets, shadow, live } = this, P = planes, still = shadow && !live && this.moved; for (const t of sets) t.n = 0; if (live || still) shadow.n = 0;
    for (let i = 0; i < this.n; i++) {
      const k = s[i]; if (!k) continue; const o = i * 16, x = M[o + 12], y = M[o + 13] + this.up * k, z = M[o + 14], r = this.r * k;
      if (still || (live && Math.abs(x - focus.x) < 62 && Math.abs(z - focus.z) < 62)) this.#list(shadow, i);
      let q = 0; while (q < 24 && P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] > -r) q += 4; if (q < 24) continue;
      const d = Math.max(.1, Math.hypot(x - eye.x, y - eye.y, z - eye.z) - r); if (r * lines < d * .4) continue; // smaller than a pixel
      this.#list(sets[this.lod[i] = level(this.err, d / k, this.lod[i])], i);
    }
    for (const t of sets) this.#send(t); if (live || still) this.#send(shadow); this.moved = false;
  }
  #list(t, i) { if (t.ids[t.n] !== i) { t.ids[t.n] = i; t.new = true; } t.n++; }
  #send(t) {
    const n = t.n; for (const m of t.meshes) { m.count = n; m.visible = n > 0 && t !== this.shadow; } if (this.moved) t.ids.fill(-1, n); if (!n || !(t.new || this.moved)) return; t.new = false; // what is not listed now may have moved when it comes back
    const { M, C } = this, A = t.M.array, B = t.C?.array; for (let j = 0; j < n; j++) { let a = j * 16, b = t.ids[j] * 16; for (let k = 0; k < 16; k++) A[a++] = M[b++]; if (B) { a = j * 3; b = t.ids[j] * 3; B[a] = C[b]; B[a + 1] = C[b + 1]; B[a + 2] = C[b + 2]; } }
    for (const a of [t.M, t.C]) if (a) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
  }
}
