// Puts the Blender models into the arena: textured materials, levels of detail, tints, batches and collision meshes.
import * as THREE from 'three';
import { inTwo, panes, pbrMaterial, twin } from './kit.js';
import { model } from './models.js';
import { Batch, Item, Mover, coarsest, fused, inView, levelsOf, viewNow } from './lod.js';
import { light } from './gfx.js';
import { load } from './util.js';
import { map as arena } from './map.js';

// The pictures of all models. What covers most of the screen comes first. The asphalt lies on roofs, where nobody gets near. A map may need fewer of them (surfaces)
const ALL = ['tex:paintmetal', 'skin:signs', 'skin:liner', 'skin:liner2', 'skin:mil', 'tex:plaster', 'tex:concrete', 'tex:planks', 'tex:rock', 'tex:corrugated', 'tex:rustmetal', 'tex:asphalt'];
const surfaces = () => arena.surfaces || ALL;
const FINE = ['paintmetal_d', 'paintmetal_n', 'planks_n']; // with the plants, the full pictures that make a difference on the screen of a phone. All of them take 200 MB more: only for a phone that says it has the room, and iPhones, which end a page that takes too much, never say
const PARTS = ['_d', '_n', '_arm'], later = new Map(); // name of a picture -> its texture, while the full one is still to come

// Every picture lies there twice (tools/pictures.mjs): at half size in tex/s for the start, in full in tex/l. Any wish to createImageBitmap makes the main thread copy all the pixels once more,
// so the files hold their bottom row first already, and only a picture with holes needs to ask for something.
const read = async (file, holes) => { const b = await load(`tex/${file}.webp`, 'blob'); return holes ? createImageBitmap(b, { premultiplyAlpha: 'none' }) : createImageBitmap(b); };

// The small picture; the full one follows with sharpen() when size asks for more than it has
export async function picture(name, size, srgb, aniso, repeat) {
  const b = await read('s/' + name, !repeat), t = new THREE.Texture(b); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; b.close(); };
  if (size > b.width) later.set(name, t); return t;
}

// What the light way knows of the pictures it does without: how open to the sky, how rough and how much metal they are on average
const MEAN = { paintmetal: [.98, .47, .02], signs: [.99, .49, .02], liner: [.99, .56, .25], liner2: [.99, .68, .21], mil: [.98, .7, .12], plaster: [.95, .88, .01], concrete: [.92, .86, .02], planks: [.86, .82, .02], rock: [.87, .88, .02], corrugated: [.77, .55, .62], rustmetal: [.87, .84, .13], asphalt: [.82, .83, .02] };
// It also puts all pictures of a size into one stack, so that everything in the arena is drawn with two materials: what shows its front only, and thin skins that are seen from both sides. name of a picture -> [material, its number there]
const STACKS = { front: [], double: [] }; let place = null;
async function stacks(gfx, mats, noise, tick) {
  const r = gfx.renderer, an = Math.min(4, gfx.maxAniso), all = surfaces(); let n = 0; STACKS.front = all.filter(k => k.startsWith('tex:')); STACKS.double = all.filter(k => k.startsWith('skin:')); place = { 'skin:board': ['double', STACKS.double.indexOf('skin:signs')] };
  await Promise.all(Object.entries(STACKS).map(async ([side, L]) => {
    const S = side === 'front' ? 512 : 1024, t = new THREE.DataArrayTexture(null, S, S, L.length), got = await Promise.all(L.map(k => read(`s/${k.split(':')[1]}_d`).catch(e => console.warn(e.message)))); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = an; t.generateMipmaps = true; t.source.dataReady = false; t.needsUpdate = true; r.initTexture(t); t.generateMipmaps = false;
    for (const [i, b] of got.entries()) { if (b) { const one = new THREE.Texture(b); r.copyTextureToTexture(one, t, null, new THREE.Vector3(0, 0, i)); b.close(); place[L[i]] = [side, i]; } await tick?.(++n / all.length); }
    const gl = r.getContext(), T = gl.TEXTURE_2D_ARRAY; r.state.bindTexture(T, r.properties.get(t).__webglTexture); gl.generateMipmap(T);
    mats[side] = pbrMaterial(noise, { side: side === 'front' ? THREE.FrontSide : THREE.DoubleSide }, { dust: .42, snow: arena.snow, stack: { map: t, look: L.map(k => MEAN[k.split(':')[1]]) } });
  }));
  mats['tex:rock'] = pbrMaterial(noise, { map: await picture('rock_d', 0, true, an, true) }); // for the cliffs (terrain.js)
}
// The layers of a model for those two materials: { layer: geometry } -> { front: [[geometry, number], ...], double: ..., glass: geometry }
const stacked = kinds => { const o = {}; for (const [k, K] of kinds) { if (k === 'glass' || STACKS[k]) { o[k] = K; continue; } const [side, n] = place[k] || ['front', STACKS.front.length], L = o[side] ||= K.map(() => []); K.forEach((g, l) => { if (g) L[l].push([g, n]); }); } for (const k in o) if (k !== 'glass') o[k] = o[k].map(L => L?.length === 0 ? null : L); return Object.entries(o); };
export const herdOf = m => { const { levels, err } = levelsOf(m); if (!light.on) return { levels, err }; const F = stacked(Object.keys(levels[0]).filter(k => k !== 'col').map(k => [k, levels.map(q => q[k])])).map(([k, K]) => [k, fused(K)]); return { err, levels: levels.map((_, l) => Object.fromEntries(F.filter(([, K]) => K[l]).map(([k, K]) => [k, K[l]]))) }; };

export async function loadSurfaces(gfx, mats, noise, tick) {
  const { fine, phone } = gfx.q, few = phone && !(navigator.deviceMemory > 7), an = Math.min(8, gfx.maxAniso), size = p => fine && !p.startsWith('asphalt') && (!few || FINE.includes(p)) ? 2048 : 0; let n = 0;
  mats.trim = arena.snow ? pbrMaterial(noise, {}, { snow: 1 }) : mats.vp; mats.glass = pbrMaterial(noise, { opacity: .5 }, { dust: .5, glass: true });
  if (light.on) return stacks(gfx, mats, noise, tick);
  await Promise.all(surfaces().map(async key => {
    const [kind, name] = key.split(':'), skin = kind === 'skin';
    try {
      const [map, nrm, arm] = await Promise.all(PARTS.map((p, i) => picture(name + p, size(name + p), !i, i < 2 ? an : 4, true)));
      mats[key] = pbrMaterial(noise, { map, normalMap: nrm, roughnessMap: arm, metalnessMap: arm, aoMap: arm, aoMapIntensity: .7, side: skin ? THREE.DoubleSide : THREE.FrontSide }, { dust: .42, grime: skin ? .35 : .45, snow: arena.snow });
    } catch (e) { console.warn(e.message); mats[key] = mats.vp; } // plain paint instead of a picture that did not arrive
    await tick?.(++n / surfaces().length);
  }));
  mats['skin:board'] = mats['skin:signs']; // billboards show one cell of the sign atlas
}

// The full pictures, one after the other, while the game already runs. The textures stay the same objects, so nothing that uses one has to know. idle(): resolves when the next one may go to the graphics card
export async function sharpen(gfx, idle) {
  const r = gfx.renderer, lost = () => r.getContext().isContextLost();
  for (const name of [arena.plants.pic, ...surfaces().flatMap(k => PARTS.map(p => k.split(':')[1] + p))]) {
    const t = later.get(name); let b; if (!t) continue; later.delete(name);
    try { b = await read('l/' + name, name === arena.plants.pic); } catch (e) { console.warn(e.message); continue; } // the small one does it too
    await idle(); if (!lost()) await swap(r, t, b, lost); b.close(); if (lost()) return;
  }
}

// One picture takes the place of another without a hitch and without a jump: a second texture fills up in strips, one a frame (all at once would cost several frames), then hands over what it holds
async function swap(r, t, b, lost) {
  const gl = r.getContext(), T = gl.TEXTURE_2D, S = 256, V = (x, y) => new THREE.Vector2(x, y), frame = () => new Promise(requestAnimationFrame), n = t.clone(); n.source = new THREE.Source(b); n.source.dataReady = false; n.needsUpdate = true; r.initTexture(n);
  for (let y = 0; y < b.height; y += S) { await frame(); if (lost()) return; n.generateMipmaps = y + S >= b.height; r.copyTextureToTexture(n, n, new THREE.Box2(V(0, y), V(b.width, y + S)), V(0, y)); }
  t.dispose(); t.source = n.source; r.initTexture(t); n.dispose(); // textures with the same source share one place on the graphics card
  for (let from = performance.now(), l = 1; l > 0 && !lost(); await frame()) { l = Math.max(0, 1 - (performance.now() - from) / 500); r.state.bindTexture(T, r.properties.get(t).__webglTexture); gl.texParameterf(T, gl.TEXTURE_MIN_LOD, l); } // its finest level, the only new one, fades in
}

export class Placer {
  constructor(G, mats) { this.G = G; this.mats = mats; this.items = []; this.solo = []; this.live = []; this.lots = new Map(); this.tints = new Map(); this.cuts = new Map(); this.own = new Map(); }
  mat(layer, tint) {
    const m = this.mats[layer] || this.mats.vp; if (layer === 'glass') return this.glass ||= panes(m); if (tint === undefined) return m;
    const k = layer + tint; let c = this.tints.get(k); if (!c) { c = twin(m); c.color.set(tint); this.tints.set(k, c); } return c;
  }
  crowd(layer, tint) { const k = 'herd:' + layer + tint; let c = this.tints.get(k); if (!c) this.tints.set(k, c = twin(this.mats[layer] || this.mats.vp)); return c; } // for many copies: when one material goes from a crowd to a single thing and back, three.js looks up its shader anew each time
  // The layers of one model, each with all its levels. pick: one shape of a model that holds several, uv: cell of the sign atlas, n: which of the painted numbers this copy carries
  layers(name, { uv, pick, n } = {}) {
    const key = [name, uv, pick, n ?? 0].join(); let c = this.cuts.get(key); if (c) return c;
    const { levels, err } = levelsOf(model(name)), L = pick && levels[0][pick] ? levels.map(q => ({ 'tex:rock': q[pick] })) : levels, box = new THREE.Box3(), of = new Map(), move = g => { // copies the picture coordinates once for all levels that share them
      const a = g.attributes.uv, c = new THREE.BufferGeometry(); let v = of.get(a); if (!v) { const F = new Float32Array(a.count * 2); for (let i = 0; i < a.count; i++) { F[i * 2] = uv[0] + a.getX(i) * uv[2]; F[i * 2 + 1] = uv[1] + a.getY(i) * uv[3]; } of.set(a, v = new THREE.BufferAttribute(F, 2)); }
      Object.assign(c.attributes, g.attributes, { uv: v }); c.index = g.index; c.boundingBox = g.boundingBox; c.boundingSphere = g.boundingSphere; return c; };
    c = { err, box, kinds: [] }; for (const k in L[0]) { if (k === 'col' || (k.startsWith('n:') && k !== 'n:' + (n ?? 0))) continue; const K = L.map(q => q[k]); box.union(K[0].boundingBox); c.kinds.push([k, uv && k === 'skin:board' ? K.map(g => g && move(g)) : K]); }
    if (light.on) c.kinds = stacked(c.kinds); this.cuts.set(key, c); return c;
  }
  // one thing that stands still: drawn together with everything else of the same material
  put(name, M, o = {}) { const { err, box, kinds } = this.layers(name, o), item = new Item(M, box, err); for (const [k, K] of kinds) this.lot(k, K, item, M, k === 'glass' ? undefined : o.tint); this.items.push(item); return item; }
  // one thing that keeps moving: put the node where it belongs, follow() does the rest
  moving(name) { const { err, box, kinds } = this.layers(name), r = box.getBoundingSphere(new THREE.Sphere()), m = { node: new THREE.Object3D(), item: new Mover(r.radius, err), c: r.center, parts: [] }; for (const [k, K] of kinds) this.lot('live:' + k, K, m.item, null, undefined, m); this.items.push(m.item); this.live.push(m); return m.node; }
  follow(all) { for (const m of this.live) { const { node, item } = m; if (m.put && !all && item.d > 70 && !inView(item.sphere)) continue; m.put = true; node.updateWorldMatrix(true, false); item.sphere.center.copy(m.c).applyMatrix4(node.matrixWorld); for (const [b, i] of m.parts) b.setMatrixAt(i, node.matrixWorld); } } // all: also what nobody sees (two players look at different places)
  lot(layer, kind, item, M, tint, m) { if (light.on && Array.isArray(kind) && kind[0] && !Array.isArray(kind[0]) && layer !== 'glass' && layer !== 'live:glass') [[layer, kind]] = stacked([[layer, kind]]); const live = layer.startsWith('live:'), n = live ? layer.slice(5) : layer, k = (live ? 'live:' : '') + (this.mats[n] ? n : 'vp'); if (!this.lots.has(k)) this.lots.set(k, []); this.lots.get(k).push({ kind, item, M, tint, m }); }
  async build(tick) { // after the last put()
    const out = [], step = () => tick(out.length / this.lots.size); for (const [k, L] of this.lots) { const glass = k === 'glass', live = k.startsWith('live:'), b = await Batch.make([...new Set(L.map(p => p.kind))], L.length, glass ? panes(this.mats[k]) : twin(this.mats[live ? k.slice(5) : k]), step, live); b.name = k; if (glass) inTwo(b.geometry); for (const p of L) { const { i } = b.add(p.kind, p.item, p.M, p.tint); p.m?.parts.push([b, i]); } b.kinds.clear(); b.farFirst = glass; b.castShadow = !glass; this.G.scene.add(b); if (live) this.G.gfx.dynCasters.add(b); else if (!glass) { this.G.gfx.staticCasters.add(b); out.push(b); } }
    this.lots.clear(); this.cuts.clear(); this.own.clear(); return out;
  }
  // one thing with meshes of its own, because it moves or breaks
  make(name, o = {}) {
    const { err, box, kinds } = this.layers(name, o), g = new THREE.Group(); g.name = name;
    for (const [k, K] of kinds) { let geo = K; if (light.on && k !== 'glass' && !(geo = this.own.get(K))) this.own.set(K, geo = fused(K)); if (k === 'glass') geo.forEach(q => q && inTwo(q)); const m = new THREE.Mesh(geo[0], this.mat(k, o.tint)); m.name = k; m.userData = { geo, mat: m.material }; m.receiveShadow = true; m.castShadow = k !== 'glass'; if (k === 'glass') m.userData.noShadow = true; else m.userData.shade = geo[coarsest(err, .03)] || geo[0]; g.add(m); }
    const r = box.getBoundingSphere(new THREE.Sphere()), item = new Mover(r.radius, err); item.lod = -1; this.solo.push({ g, c: r.center, item }); return g;
  }
  update() {
    if (this.view === viewNow()) return; this.view = viewNow(); for (const i of this.items) if (i.on) i.look();
    for (const { g, c, item } of this.solo) {
      if (!g.parent) continue; const was = item.lod; item.sphere.center.copy(c).applyMatrix4(g.matrixWorld); item.look(); if (item.lod === was) continue;
      for (const m of g.children) { const q = m.userData.geo?.[item.lod]; if (q) m.geometry = q; m.visible = !!q; }
    }
  }
}
