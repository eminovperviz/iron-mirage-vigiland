// Puts the Blender models into the arena: textured materials, levels of detail, tints, batches and collision meshes.
import * as THREE from 'three';
import { inTwo, panes, pbrMaterial, twin } from './kit.js';
import { model } from './models.js';
import { Batch, Item, Mover, coarsest, levelsOf } from './lod.js';
import { load } from './util.js';

// What covers most of the screen comes first. The asphalt lies on roofs, where nobody gets near.
export const SURFACES = ['tex:paintmetal', 'skin:signs', 'skin:liner', 'skin:liner2', 'skin:mil', 'tex:plaster', 'tex:concrete', 'tex:planks', 'tex:rock', 'tex:corrugated', 'tex:rustmetal', 'tex:asphalt'];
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

export async function loadSurfaces(gfx, mats, noise, tick) {
  const { px, phone } = gfx.q, few = phone && !(navigator.deviceMemory > 7), an = Math.min(8, gfx.maxAniso), size = p => px > 720 && !p.startsWith('asphalt') && (!few || FINE.includes(p)) ? 2048 : 0; let n = 0;
  mats.trim = mats.vp; mats.glass = pbrMaterial(noise, { opacity: .5 }, { dust: .5, glass: true });
  await Promise.all(SURFACES.map(async key => {
    const [kind, name] = key.split(':'), skin = kind === 'skin';
    try {
      const [map, nrm, arm] = await Promise.all(PARTS.map((p, i) => picture(name + p, size(name + p), !i, i < 2 ? an : 4, true)));
      mats[key] = pbrMaterial(noise, { map, normalMap: nrm, roughnessMap: arm, metalnessMap: arm, aoMap: arm, aoMapIntensity: .7, side: skin ? THREE.DoubleSide : THREE.FrontSide }, { dust: .42, grime: skin ? .35 : .45 });
    } catch (e) { console.warn(e.message); mats[key] = mats.vp; } // plain paint instead of a picture that did not arrive
    await tick?.(++n / SURFACES.length);
  }));
  mats['skin:board'] = mats['skin:signs']; // billboards show one cell of the sign atlas
}

// The full pictures, one after the other, while the game already runs. The textures stay the same objects, so nothing that uses one has to know. idle(): resolves when the next one may go to the graphics card
export async function sharpen(gfx, idle) {
  const r = gfx.renderer, lost = () => r.getContext().isContextLost();
  for (const name of ['plants', ...SURFACES.flatMap(k => PARTS.map(p => k.split(':')[1] + p))]) {
    const t = later.get(name); let b; if (!t) continue; later.delete(name);
    try { b = await read('l/' + name, name === 'plants'); } catch (e) { console.warn(e.message); continue; } // the small one does it too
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
  constructor(G, mats) { this.G = G; this.mats = mats; this.items = []; this.solo = []; this.live = []; this.lots = new Map(); this.tris = []; this.tints = new Map(); this.cuts = new Map(); }
  mat(layer, tint) {
    const m = this.mats[layer] || this.mats.vp; if (layer === 'glass') return this.glass ||= panes(m); if (tint === undefined) return m;
    const k = layer + tint; let c = this.tints.get(k); if (!c) { c = twin(m); c.color.set(tint); this.tints.set(k, c); } return c;
  }
  // The layers of one model, each with all its levels. pick: one shape of a model that holds several, uv: cell of the sign atlas, n: which of the painted numbers this copy carries
  layers(name, { uv, pick, n } = {}) {
    const key = [name, uv, pick, n ?? 0].join(); let c = this.cuts.get(key); if (c) return c;
    const { levels, err } = levelsOf(model(name)), L = pick && levels[0][pick] ? levels.map(q => ({ 'tex:rock': q[pick] })) : levels, box = new THREE.Box3(), of = new Map(), move = g => { // copies the picture coordinates once for all levels that share them
      const a = g.attributes.uv, c = new THREE.BufferGeometry(); let v = of.get(a); if (!v) { const F = new Float32Array(a.count * 2); for (let i = 0; i < a.count; i++) { F[i * 2] = uv[0] + a.getX(i) * uv[2]; F[i * 2 + 1] = uv[1] + a.getY(i) * uv[3]; } of.set(a, v = new THREE.BufferAttribute(F, 2)); }
      Object.assign(c.attributes, g.attributes, { uv: v }); c.index = g.index; c.boundingBox = g.boundingBox; c.boundingSphere = g.boundingSphere; return c; };
    c = { err, box, kinds: [] }; for (const k in L[0]) { if (k === 'col' || (k.startsWith('n:') && k !== 'n:' + (n ?? 0))) continue; const K = L.map(q => q[k]); box.union(K[0].boundingBox); c.kinds.push([k, uv && k === 'skin:board' ? K.map(g => g && move(g)) : K]); }
    this.cuts.set(key, c); return c;
  }
  // one thing that stands still: drawn together with everything else of the same material
  put(name, M, o = {}) { const { err, box, kinds } = this.layers(name, o), item = new Item(M, box, err); for (const [k, K] of kinds) this.lot(k, K, item, M, k === 'glass' ? undefined : o.tint); this.items.push(item); return item; }
  // one thing that keeps moving: put the node where it belongs, follow() does the rest
  moving(name) { const { err, box, kinds } = this.layers(name), r = box.getBoundingSphere(new THREE.Sphere()), m = { node: new THREE.Object3D(), item: new Mover(r.radius, err), c: r.center, parts: [] }; for (const [k, K] of kinds) this.lot('live:' + k, K, m.item, null, undefined, m); this.items.push(m.item); this.live.push(m); return m.node; }
  follow() { for (const m of this.live) { m.node.updateWorldMatrix(true, false); m.item.sphere.center.copy(m.c).applyMatrix4(m.node.matrixWorld); for (const [b, i] of m.parts) b.setMatrixAt(i, m.node.matrixWorld); } }
  lot(layer, kind, item, M, tint, m) { const live = layer.startsWith('live:'), n = live ? layer.slice(5) : layer, k = (live ? 'live:' : '') + (this.mats[n] ? n : 'vp'); if (!this.lots.has(k)) this.lots.set(k, []); this.lots.get(k).push({ kind, item, M, tint, m }); }
  build() { // after the last put()
    const out = []; for (const [k, L] of this.lots) { const glass = k === 'glass', live = k.startsWith('live:'), b = new Batch([...new Set(L.map(p => p.kind))], L.length, glass ? panes(this.mats[k]) : twin(this.mats[live ? k.slice(5) : k])); b.name = k; if (glass) inTwo(b.geometry); for (const p of L) { const { i } = b.add(p.kind, p.item, p.M, p.tint); p.m?.parts.push([b, i]); } b.kinds.clear(); b.farFirst = glass; b.castShadow = !glass; this.G.scene.add(b); if (live) this.G.gfx.dynCasters.add(b); else if (!glass) { this.G.gfx.staticCasters.add(b); out.push(b); } }
    this.lots.clear(); this.cuts.clear(); return out;
  }
  // one thing with meshes of its own, because it moves or breaks
  make(name, o = {}) {
    const { err, box, kinds } = this.layers(name, o), g = new THREE.Group(); g.name = name;
    for (const [k, geo] of kinds) { if (k === 'glass') geo.forEach(q => q && inTwo(q)); const m = new THREE.Mesh(geo[0], this.mat(k, o.tint)); m.name = k; m.userData = { geo, mat: m.material }; m.receiveShadow = true; m.castShadow = k !== 'glass'; if (k === 'glass') m.userData.noShadow = true; else m.userData.shade = geo[coarsest(err, .03)] || geo[0]; g.add(m); }
    const r = box.getBoundingSphere(new THREE.Sphere()), item = new Mover(r.radius, err); item.lod = -1; this.solo.push({ g, c: r.center, item }); return g;
  }
  collide(name, M, pick) { const L = model(name).lods, c = pick ? L[1][pick] : L[0].col; if (!c) return; const g = (c.index ? c.toNonIndexed() : c.clone()).applyMatrix4(M); this.tris.push(g.attributes.position.array); }
  colliderData() { let n = 0; for (const a of this.tris) n += a.length; const v = new Float32Array(n); let o = 0; for (const a of this.tris) { v.set(a, o); o += a.length; } this.tris = []; return { v, idx: Uint32Array.from({ length: n / 3 }, (_, i) => i) }; }
  update() {
    for (const i of this.items) if (i.on) i.look();
    for (const { g, c, item } of this.solo) {
      if (!g.parent) continue; const was = item.lod; item.sphere.center.copy(c).applyMatrix4(g.matrixWorld); item.look(); if (item.lod === was) continue;
      for (const m of g.children) { const q = m.userData.geo?.[item.lod]; if (q) m.geometry = q; m.visible = !!q; }
    }
  }
}
