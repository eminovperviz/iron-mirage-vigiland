// Height field, painted ground, splat shader and scrub: whatever the arena (map.js) says it looks like.
import * as THREE from 'three';
import { fbm2, noise2, smooth, clamp, rng, TAU } from './util.js';
import { FSPass, light, atmo, paced } from './gfx.js';
import { groundMaterial, lightMaterial } from './light.js';
import { Batch, Herd, Item, boxOf, viewNow } from './lod.js';
import { map } from './map.js';
import { PAINT } from './config.js';

export const SIZE = 480, HALF = 240, N = 240;

// The land of the arena, and its wrecks with sine, cosine and height added: the ground is level under each
let land, WRECKS, WX, WZ; const within = (a, b, r) => a * a + b * b < r * r; // asked for half a million times at the start: the slow functions only run where they matter
function survey() { land = map.land; WRECKS = [...map.wrecks, ...Object.values(map.sites).flatMap(({ hull, sand, at }) => at.map(p => [...p, ...hull, sand]))].map(w => [...w, Math.sin(w[2]), Math.cos(w[2]), null]); WX = Float64Array.from(WRECKS, w => w[0]); WZ = Float64Array.from(WRECKS, w => w[1]); }
// seen: for the eye only, the last bit may differ
export function height(x, z, seen) {
  let h = land(x, z, seen);
  for (let i = 0; i < WX.length; i++) {
    const dx = x - WX[i], dz = z - WZ[i]; if (dx * dx + dz * dz > 1100) continue;
    const w = WRECKS[i], u = dx * w[8] - dz * w[7], v = dx * w[7] + dz * w[8], q = v - clamp(v, w[3], w[4]); if (!within(u, q, w[5] + 12.01)) continue; const d = Math.hypot(u, q) - w[5]; if (d > 12) continue;
    w[9] ??= land(w[0], w[1]); const k = 1 - smooth(1, 12, d); h += (w[9] - h) * k;
    if (w[6]) h += w[6] * Math.exp(-(((d - 1.6) / 1.9) ** 2)) * (.45 + .9 * noise2(x * .22 + 4, z * .22)) * (1 + .7 * smooth(w[4] - 6, w[4], v)) * smooth(w[3], w[3] + 8, v);
  }
  return h;
}
// The ground as it is drawn and as the wheels feel it: flat between corners two metres apart. Once the arena stands this answers in no time, while height() has to work its hills out anew.
let corners = null; export const keepHeights = h => { corners = h; };
export function ground(x, z) {
  const u = (x + HALF) * N / SIZE, v = (z + HALF) * N / SIZE, i = Math.floor(u), j = Math.floor(v); if (!corners || !(i >= 0 && j >= 0 && i < N && j < N)) return height(x, z);
  const h = corners, o = j * (N + 1) + i, a = u - i, b = v - j, p = h[o + 1], q = h[o + N + 1]; return a + b < 1 ? h[o] + (p - h[o]) * a + (q - h[o]) * b : h[o + N + 2] * (a + b - 1) + q * (1 - a) + p * (1 - b);
}
export function normalAt(x, z, out, seen) { const e = 0.8; return out.set(height(x - e, z, seen) - height(x + e, z, seen), 2 * e, height(x, z - e, seen) - height(x, z + e, seen)).normalize(); }

// ---- painted masks -------------------------------------------------------
const PW = PAINT;
// Drawn in strips of this many rows, from row y on
const STRIP = 256;
const GROUND = 800; // drawn after everything that stands on it, so covered ground is never shaded
// Squares of a grid as two triangles each: from point `at` w across and h down, W points in a row; the corners go a, x, y and y, x, the last one
const squares = (at, w, h, W, x, y) => { const I = new Uint32Array(w * h * 6); let o = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = at + j * W + i; I[o] = a; I[o + 1] = I[o + 4] = a + x; I[o + 2] = I[o + 3] = a + y; I[o + 5] = a + W + 1; o += 6; } return new THREE.BufferAttribute(I, 1); };
// The same tile of w x w squares with bigger ones, k squares wide, for the light way: along its edge it keeps every point, so that it fits its neighbours whatever they show
const coarse = (at, w, k, W) => {
  const I = [], P = (i, j) => at + j * W + i; for (let b = 0; b < w; b += k) for (let a = 0; a < w; a += k) {
    const l = !a, r = a + k === w, t = !b, d = b + k === w; if (!(l || r || t || d)) { I.push(P(a, b), P(a, b + k), P(a + k, b), P(a + k, b), P(a, b + k), P(a + k, b + k)); continue; }
    const R = [], go = (x, z, X, Z, all) => { for (let i = 0; i < k; i += all ? 1 : k) R.push(P(x + X * i, z + Z * i)); }, m = P(a + k / 2, b + k / 2); go(a, b, 0, 1, l); go(a, b + k, 1, 0, d); go(a + k, b + k, 0, -1, r); go(a + k, b, -1, 0, t); R.forEach((p, i) => I.push(m, p, R[(i + 1) % R.length])); // a fan
  } return new THREE.BufferAttribute(new Uint32Array(I), 1);
};
const piece = (position, normal, uv, index) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', position); g.setAttribute('normal', normal); if (uv) g.setAttribute('uv', uv); g.setIndex(index); return g; };
export class Terrain {
  // In short steps: tick(p) from 0 to 1
  static async make(gfx, tex, mats, tick) { survey(); const t = new Terrain(gfx, tex, mats); await t.#ground(paced(tick)); return t; }
  constructor(gfx, tex, mats) {
    this.gfx = gfx; const P = gfx.q.paint, sheet = (S, aniso, type) => { const t = new THREE.Texture({ width: S, height: S }); t.source.dataReady = false; t.anisotropy = aniso; t.type = type; t.needsUpdate = true; return t; }; // empty until bakeAO()
    this.paint = sheet(P, gfx.maxAniso, THREE.UnsignedShort5551Type); this.wear = sheet(P / 2, 4, THREE.UnsignedByteType); // three masks with hard edges: the small type does, 43 instead of 85 MB
    this.#ask();
    this.marks = new THREE.WebGLRenderTarget(P / 2, P / 2, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.marks.texture.anisotropy = Math.min(4, gfx.maxAniso); // wear + contact shade, filled by bakeAO()
    const U = { tPaint: { value: this.paint }, tWear: { value: this.marks.texture }, tNz: { value: tex.noise }, gH: { value: tex.ground } }, pics = () => { const { map, normalMap } = mats['tex:rock']; return Object.assign(U, { tRk: { value: map }, tRn: { value: normalMap || tex.noise } }); }; // its pictures may arrive after the ground is made
    if (light.on) return this.#flat(pics, tex.ground);
    const m = this.mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, pics());
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vW = position; vWN = normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        #define EYE length(vW-cameraPosition)
        #define LINE(C, K) g.a = mix(g.a, C, K);
        #define HAND
        #define GLINTS
${map.pars}`)
        .replace('#include <map_fragment>', `
${map.kinds}`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gR,.2,1.);')
        .replace('#include <lights_fragment_end>', map.snow ? '#include <lights_fragment_end>\nreflectedLight.directSpecular /= 1. + reflectedLight.directSpecular*.5;' : '#include <lights_fragment_end>') // the low sun on the ice shines, but nobody drives blind
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix*vec4(gN,0.)).xyz);')
        .replace('#include <lights_fragment_maps>', `#ifdef USE_ENVMAP // so rough that it mirrors what lights it: one read for both, except on oil
          iblIrradiance += getIBLIrradiance(geometryNormal); radiance += iblIrradiance*RECIPROCAL_PI; { float oil = smoothstep(.78,.62,material.roughness); if(oil > 0.) radiance = mix(radiance, getIBLRadiance(geometryViewDir, geometryNormal, material.roughness), oil); }
          #endif`)
        .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= gAO; reflectedLight.indirectSpecular *= gAO*.8; reflectedLight.directDiffuse *= mix(.72,1.,gAO);');
    };
  }
  // The light way: the shader above paints one picture of the ground when everything is in place: the inner square and, in the last fifth, the ring around it unrolled. A second picture tells how much of
  // each kind of ground is where, a third one is their grain, lit by the sun of the hour: only what is too small for the first picture, in two sizes so that it does not repeat.
  #flat(pics, stones) {
    const to = (w, h, o) => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, wrapS: THREE.RepeatWrapping, ...o }), fine = { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: Math.min(4, this.gfx.maxAniso) }, S = Math.log2(stones.image.width);
    const base = to(2048, 2560, { ...fine, colorSpace: THREE.SRGBColorSpace }), kinds = to(256, 320, {}), grain = to(1024, 1024, { ...fine, wrapT: THREE.RepeatWrapping }), shine = new FSPass(`varying vec2 vUv; uniform highp sampler2DArray gH; uniform vec3 L;
      float of(float i, float s, float k){ vec2 p = vUv*s, q = p.yx*.5 + .37; float l = ${(S + Math.log2(.234 / 11)).toFixed(2)} + log2(s); vec4 a = texture(gH,vec3(p,i)), b = texture(gH,vec3(q,i)), c = textureLod(gH,vec3(p,i),l), d = textureLod(gH,vec3(q,i),l-1.);
        vec2 n = (a.xy-c.xy)*1.6 + (b.yx-d.yx)*k*2.; return mix(a.a*a.a, b.a*b.a, k)/max(mix(c.a*c.a, d.a*d.a, k), .02)*max(dot(normalize(vec3(n.x,1.,n.y)), L), 0.)/max(L.y,.16)*.4; }
      void main(){ gl_FragColor = vec4(of(0.,2.,.25), of(1.,2.,.15), of(2.,2.,.3), of(3.,1.,0.)); }`, { gH: { value: stones }, L: { value: new THREE.Vector3() } });
    this.mat = groundMaterial(base.texture, kinds.texture, grain.texture); this.rim = groundMaterial(base.texture, kinds.texture, grain.texture, this.cliff = { value: null }); this.shine = () => { shine.u.L.value.copy(this.gfx.sunDir); return this.gfx.paint(shine, grain); };
    this.bake = async (tiles, step) => {
      const u = { ...pics(), eye: { value: 0 }, sort: { value: 0 } }, cam = new THREE.Camera(), r = this.gfx.renderer, s = new THREE.Scene(), mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 vW, vWN; void main(){ vW = position; vWN = normal; gl_Position = vec4(uv*2.-1.,0.,1.); }', fragmentShader: `uniform float eye, sort;
        #define EYE eye
        #define LINE(C, K) white = K;
        #define HAND if(sort < .5) gl_FragColor = vec4(g.a*mix(.45,1.,gAO), white); else { ${map.sort} }
        ${map.pars}
        void main(){ float white = 0.; vec4 diffuseColor = vec4(0.); ${map.kinds} }` }), all = tiles.map(g => new THREE.Mesh(g, mat)); for (const o of all) o.frustumCulled = false;
      this.cliff.value = u.tRk.value; await this.gfx.ready([all[0], shine]);
      for (const [sort, t] of [[0, base], [1, kinds]]) for (const [i, o] of all.entries()) { u.sort.value = sort; u.eye.value = i < 36 ? 60 : 400; t.texture.generateMipmaps = t === base && i === all.length - 1; s.children = [o]; r.setRenderTarget(t); r.render(s, cam); r.setRenderTarget(null); if (!sort) await this.gfx.done(); await step(0); }
      mat.dispose(); await this.shine();
    };
  }
  // The shaders of bakeAO(), long before it needs them
  #ask() {
    const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `#include <batching_pars_vertex>
varying float h; void main(){
#include <batching_vertex>
 vec4 w = vec4(position,1.);
#ifdef USE_BATCHING
 w = batchingMatrix*w;
#endif
 w = modelMatrix*w; h = w.y; gl_Position = projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying float h; void main(){ gl_FragColor = vec4(clamp(1.-h*.24,0.,1.)); }`, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, depthTest: false });
    const t = () => ({ value: null }), blur = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ float s=0.,w=0.; for(int i=-8;i<=8;i++){ float k=exp(-float(i*i)/26.); s+=texture2D(t,vUv+d*float(i)).r*k; w+=k; } gl_FragColor=vec4(s/w); }`, { t: t(), d: { value: new THREE.Vector2() } });
    const turn = new FSPass(`varying vec2 vUv; uniform sampler2D t; void main(){ float v=texture2D(t,vec2(1.-vUv.x,vUv.y)).r; gl_FragColor=vec4(1.-min(v*1.25,.88)); }`, { t: t() });
    const both = new FSPass(`varying vec2 vUv; uniform sampler2D w, t; void main(){ gl_FragColor = vec4(texture2D(w, vUv).rgb, texture2D(t, vec2(vUv.x, 1.-vUv.y)).r); }`, { t: t(), w: { value: this.wear } });
    const thing = { isMesh: true, isBatchedMesh: true, geometry: new THREE.BufferGeometry(), material: mat, _colorsTexture: null, traverse(f) { f(this); }, traverseVisible() {} };
    this.ao = { mat, blur, turn, both }; this.shaders = this.gfx.ready([blur, turn, both, thing, { ...thing, _colorsTexture: {} }]);
  }
  async #ground(step) {
    const inner = await this.#inner(step), tiles = [...inner, ...(await this.#outer(step)).map(g => [g])], items = []; if (light.on) this.tiles = tiles.map(L => L[0]); for (const L of tiles) { items.push(new Item(new THREE.Matrix4(), boxOf(L[0]), L.err || [0], -1)); await step(.95); }
    const at = new THREE.Matrix4(); let was; for (const [from, to, mat] of light.on ? [[0, inner.length, this.mat], [inner.length, tiles.length, this.rim]] : [[0, tiles.length, this.mat]]) { const L = tiles.slice(from, to), b = new Batch(L, L.length, mat); b.renderOrder = GROUND; this.gfx.scene.add(b); L.forEach((K, i) => b.add(K, items[from + i], at)); b.kinds.clear(); } this.gfx.onView.push(() => { if (was !== (was = viewNow())) for (const o of items) o.look(); }); // one draw call (the light way: two), only the tiles in view
  }
  async #inner(step) {
    const n = N + 1, pos = new Float32Array(n * n * 3), nor = new Float32Array(n * n * 3), h = this.h = new Float32Array(n * n), v = new THREE.Vector3(), c = SIZE / N; let o = 0;
    for (let j = 0; j < n; j++) { for (let i = 0; i < n; i++, o++) { const x = -HALF + i * c, z = -HALF + j * c; pos[o * 3] = x; pos[o * 3 + 1] = h[o] = height(x, z); pos[o * 3 + 2] = z; normalAt(x, z, v, true).toArray(nor, o * 3); } await step(j / n * .5); }
    const K = 6, s = N / K, p = new THREE.BufferAttribute(pos, 3), q = new THREE.BufferAttribute(nor, 3), u = light.on && new THREE.BufferAttribute(Float32Array.from({ length: n * n * 2 }, (_, k) => k & 1 ? Math.floor((k >> 1) / n) / N * .8 : (k >> 1) % n / N), 2); // 6x6 chunks for culling
    return Array.from({ length: K * K }, (_, i) => { const at = Math.floor(i / K) * s * n + i % K * s, L = [piece(p, q, u, squares(at, s, s, n, n, 1))]; if (light.on) { L.err = [0]; for (const k of [2, 4, 8]) { L.push(piece(p, q, u, coarse(at, s, k, n))); L.err.push(this.#off(at, s, k, n)); } } return L; });
  }
  #off(at, w, k, n) { // how far the ground is from such a bigger square, at most
    const h = this.h; let e = 0; for (let j = 0; j < w; j++) for (let i = 0; i < w; i++) { const a = i % k / k, b = j % k / k, o = at + (j - j % k) * n + i - i % k; e = Math.max(e, Math.abs(h[at + j * n + i] - (h[o] * (1 - a) + h[o + k] * a) * (1 - b) - (h[o + k * n] * (1 - a) + h[o + k * n + k] * a) * b)); } return e;
  }
  async #outer(step) { // polar skirt out to the mesas: terraced, gullied cliffs, cut in sectors so that only the visible ones are drawn
    const [A, B, S, D] = light.on ? [384, 78, 16, 2] : [640, 104, 10, 1], W = A + 1, pos = new Float32Array(W * (B + 1) * 3), v = new THREE.Vector3(), turn = f => Float64Array.from({ length: W }, (_, i) => f((i % A) / A * TAU)), C = turn(Math.cos), Q = turn(Math.sin); let o = 0;
    for (let j = 0; j <= B; j++) { const r = 236 + Math.pow(j / B, 1.9) * 1500, k = smooth(252, 330, r); for (let i = 0; i <= A; i++) {
      const x = C[i] * r, z = Q[i] * r; let y = height(x, z, true);
      if (k > 0) y = map.crag(x, z, y, k);
      if (Math.max(Math.abs(x), Math.abs(z)) < HALF - 3) y -= 2.5; pos[o++] = x; pos[o++] = y; pos[o++] = z; } await step(.5 + j / B * .4); }
    const nor = new Float32Array(pos.length), up = (a, b, c) => { // adds the direction of one triangle to its corners
      a *= 3; b *= 3; c *= 3; const x = pos[c] - pos[b], y = pos[c + 1] - pos[b + 1], z = pos[c + 2] - pos[b + 2], X = pos[a] - pos[b], Y = pos[a + 1] - pos[b + 1], Z = pos[a + 2] - pos[b + 2], p = y * Z - z * Y, q = z * X - x * Z, r = x * Y - y * X; nor[a] += p; nor[a + 1] += q; nor[a + 2] += r; nor[b] += p; nor[b + 1] += q; nor[b + 2] += r; nor[c] += p; nor[c + 1] += q; nor[c + 2] += r; };
    for (let j = 0; j <= B; j++) {
      if (j < B) for (let i = 0; i < A; i++) { const a = j * W + i, b = a + W; up(a, a + 1, b); up(b, a + 1, b + 1); }
      for (let i = 0; i <= A; i++) { const o = (j * W + i) * 3; if (j) v.fromArray(nor, o).normalize(); else normalAt(pos[o], pos[o + 2], v, true); v.toArray(nor, o); }
      if (j) { const a = j * W * 3, b = a + A * 3; v.set(nor[a] + nor[b], nor[a + 1] + nor[b + 1], nor[a + 2] + nor[b + 2]).normalize().toArray(nor, a); v.toArray(nor, b); } await step(.9 + j / B * .05); // where the ring closes
    }
    const w = A / S, h = B / D, p = new THREE.BufferAttribute(pos, 3), q = new THREE.BufferAttribute(nor, 3), u = light.on && new THREE.BufferAttribute(Float32Array.from({ length: W * (B + 1) * 2 }, (_, k) => k & 1 ? .8 + Math.floor((k >> 1) / W) / B * .2 : (k >> 1) % W / A), 2); return Array.from({ length: S * D }, (_, s) => piece(p, q, u, squares(Math.floor(s / S) * h * W + s % S * w, w, h, W, 1, W)));
  }
  // A drawing goes to the graphics card strip by strip: the whole canvas at once would take 64 MB here, and stop the page on its way
  async #draw(t, paint, step) {
    const r = this.gfx.renderer, S = t.image.width, c = document.createElement('canvas'), from = new THREE.Texture(c); r.initTexture(t);
    for (let y = 0; y < S; y += STRIP) { c.width = S; c.height = STRIP; paint(c.getContext('2d'), S, y, STRIP); t.generateMipmaps = y + STRIP >= S; r.copyTextureToTexture(from, t, null, new THREE.Vector2(0, S - STRIP - y)); await this.gfx.done(); await step(0); } c.width = c.height = 0; // the card counts from the bottom, and makes the small versions once
  }
  // The paint on the ground, and its contact darkening: what stands within 2.6 m of the ground, blurred. One thing after the other, because its shape goes to the graphics card with it
  async bakeAO(objects, tick) {
    const g = this.gfx, r = g.renderer, step = paced(tick), { mat, blur, turn, both } = this.ao, s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-PW / 2, PW / 2, PW / 2, -PW / 2, 0.1, 40), a = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false }), b = a.clone(), ao = a.clone();
    await this.#draw(this.paint, map.paint, step); await this.#draw(this.wear, map.wear, step); await this.shaders; // as late as possible: the numbers on the runway need their font
    cam.position.set(0, 20, 0); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); s.overrideMaterial = mat; r.setRenderTarget(a); r.clear(); let n = 0; // looking down, +z up in the image => flip x below
    for (const o of objects) { await g.send(o.geometry); s.children = [o]; o.visible = true; r.setRenderTarget(a); r.render(s, cam); r.setRenderTarget(null); await g.done(); await step(++n / objects.length); }
    for (const [p, t, to, d] of [[blur, a, b, [1.1 / 1024, 0]], [blur, b, a, [0, 1.1 / 1024]], [turn, a, ao], [both, ao, this.marks]]) { p.u.t.value = t.texture; if (d) p.u.d.value.set(...d); await g.paint(p, to); }
    if (light.on) { await this.bake(this.tiles, step); this.tiles = null; this.paint.dispose(); this.marks.dispose(); }
    for (const t of [a, b, ao, this.wear, mat, blur, turn, both]) t.dispose(); this.ao = null;
  }
  isHard(x, z) { return map.isHard(x, z); }
}

// What plants are drawn with: a picture with holes, that moves with the wind. tree: colours at the corners, darker from below
export function cards(gfx, pic, tree = false) {
  const mat = light.on ? lightMaterial(null, { map: pic, alphaTest: .36, side: THREE.DoubleSide, metal: 0 }, { dust: 0, sway: true, tree }) : new THREE.MeshStandardMaterial({ map: pic, alphaTest: .36, side: THREE.DoubleSide, roughness: .92, metalness: 0, alphaToCoverage: gfx.q.samples > 0, vertexColors: tree });
  if (!light.on) mat.onBeforeCompile = s => {
    s.uniforms.atmo2 = { value: atmo };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 atmo[4]; attribute float sway; varying float vH;').replace('#include <begin_vertex>', `#include <begin_vertex>\n vH = uv.y; { vec3 ip = instanceMatrix[3].xyz; float t = atmo[3].x; transformed.xz += sway*position.y*position.y*.10*vec2(sin(t*2.1+ip.x*.35)+.5*sin(t*4.7+ip.z), cos(t*1.8+ip.z*.4)); }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH;').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularColor = vec3(0.); material.specularF90 = 0.;') // leaves do not shine: against a low sun they would turn pale
      .replace('#include <map_fragment>', `#include <map_fragment>\n { vec2 sz = vec2(textureSize(map,0)); vec2 dx = dFdx(vMapUv)*sz, dy = dFdy(vMapUv)*sz; diffuseColor.a *= 1. + .28*max(0., .25*log2(max(dot(dx,dx)*dot(dy,dy), 1e-6))); ${tree ? 'if(vMapUv.x > .75)' : ''} { vec3 fn = cross(dFdx(vViewPosition), dFdy(vViewPosition)); diffuseColor.a *= smoothstep(.26, .66, abs(dot(fn, vViewPosition))*inversesqrt(max(dot(fn,fn)*dot(vViewPosition,vViewPosition), 1e-20))); } } ${tree ? 'if(!gl_FrontFacing && vMapUv.x < .75) diffuseColor.rgb *= vec3(.34,.42,.44);' : 'diffuseColor.rgb *= mix(.42,1.08,smoothstep(0.,.55,vH));'}`); // thin twigs keep their weight in the distance; a card seen from its edge would be a smear, the others show the plant
  };
  if (!light.on && tree) mat.customProgramCacheKey = () => 'tree';
  return mat;
}
// Plants: pictures of real 3D plants on bent, crossed cards.
export async function buildScrub(gfx, pic, blocked, step) {
  const R = rng(99), out = [], M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), V = (x, y, z) => new THREE.Vector3(x, y, z);
  const mat = cards(gfx, pic);
  const card = ([cell, w, , , , n, sway], far) => { // curved crossed cards, normals lean outwards for soft round shading; from far away each card is one flat piece
    const p = [], u = [], nn = [], sw = [], id = [], X = far ? 1 : 2, Y = X, R = rng(cell + 7);
    for (let i = 0; i < n; i++) { const a = (i + R() * .3) / n * Math.PI, ca = Math.cos(a), sa = Math.sin(a), off = R.range(-.08, .08) * w, bend = R.range(-.12, .12) * w, m = i % 2, b = p.length / 3;
      for (let y = 0; y <= Y; y++) for (let x = 0; x <= X; x++) { const s = (x / X - .5) * w, h = y / Y * w * .94, o = off + bend * (y / Y) ** 2 + (x === 1 && !far ? .05 * w : 0); p.push(ca * s - sa * o, h, sa * s + ca * o); const N = V(ca * s * .5 - sa * o * .5, w * .55 + h * .5, sa * s * .5 + ca * o * .5).normalize(); nn.push(N.x, N.y, N.z); u.push((cell + .004 + (m ? 1 - x / X : x / X) * .992) / 4, y / Y * .985 + .004); sw.push(sway); }
      for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { const k = b + y * (X + 1) + x; id.push(k, k + 1, k + X + 2, k, k + X + 2, k + X + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('sway', new THREE.Float32BufferAttribute(sw, 1)); g.setIndex(id); return g;
  };
  for (const [kind, P] of map.plants.kinds.entries()) {
    const n = Math.floor(gfx.q.grass * P[2]), h = new Herd(gfx, gfx.scene, { levels: [{ p: card(P) }, { p: card(P, true) }], err: [0, .035], mat: () => mat, n, r: P[1] * .68, up: P[1] * .46, tint: true, order: GROUND - 50 }); let k = 0, guard = 0; out.push(h);
    while (k < n && guard++ < n * 14) {
      if (guard % 8 < 1) await step();
      const x = R.range(-226, 226), z = R.range(-226, 226), den = fbm2(x * .035 + 3 + kind * 7, z * .035 + 8, 3); if (den < .40 + R() * .22 || blocked(x, z)) continue;
      const s = R.range(P[3], P[4]); q.setFromAxisAngle(up, R() * TAU); M.compose(V(x, height(x, z) - .03 * s, z), q, V(s, s * R.range(.75, 1.1), s)); c.setRGB(R.range(.78, 1.05), R.range(.80, 1.0), R.range(.70, .95)); if (map.snow) c.setScalar(.8 + c.r * .2);
      h.put(k++, M, c);
    }
  }
  return out;
}
