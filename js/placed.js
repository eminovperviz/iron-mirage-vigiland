// Puts the Blender models into the arena: textured materials, levels of detail, tints, batches and collision meshes.
import * as THREE from 'three';
import { inTwo, panes, pbrMaterial, twin } from './kit.js';
import { model } from './models.js';
import { Batch, Item, Mover, coarsest, levelsOf } from './lod.js';
import { load } from './util.js';

const TEX = ['concrete', 'plaster', 'corrugated', 'rustmetal', 'paintmetal', 'planks', 'asphalt', 'rock'], SKIN = ['liner', 'liner2', 'mil', 'signs'];
export const SURFACES = [...TEX.map(n => 'tex:' + n), ...SKIN.map(n => 'skin:' + n)];

async function picture(name, size, srgb, aniso, repeat) {
  const blob = await load(`tex/${name}.webp`, 'blob'), o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: 'flipY' }; let b = await createImageBitmap(blob, o);
  if (b.width > size) try { const c = await createImageBitmap(blob, { ...o, resizeWidth: size, resizeHeight: Math.round(b.height * size / b.width), resizeQuality: 'high' }); b.close(); b = c; } catch { /* full size works too */ }
  const t = new THREE.Texture(b); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; b.close(); }; return t;
}
export { picture };

export async function loadSurfaces(gfx, mats, noise, tick) {
  const big = gfx.q.tex >= 1024 ? 2048 : 1024, small = gfx.q.px <= 720 ? 512 : 1024, an = Math.min(8, gfx.maxAniso); let n = 0;
  mats.trim = mats.vp; mats.glass = pbrMaterial(noise, { opacity: .5 }, { dust: .5, glass: true });
  await Promise.all(SURFACES.map(async key => {
    const [kind, name] = key.split(':'), skin = kind === 'skin', size = skin ? big : small;
    try {
      const [map, nrm, arm] = (await Promise.all([picture(name + '_d', size, true, an, true), picture(name + '_n', size, false, an, true), picture(name + '_arm', size / 2, false, 4, true)]));
      mats[key] = pbrMaterial(noise, { map, normalMap: nrm, roughnessMap: arm, metalnessMap: arm, aoMap: arm, aoMapIntensity: .7, side: skin ? THREE.DoubleSide : THREE.FrontSide }, { dust: .42, grime: skin ? .35 : .45 });
    } catch (e) { console.warn(e.message); mats[key] = mats.vp; } // plain paint instead of a picture that did not arrive
    await tick?.(++n / SURFACES.length);
  }));
  mats['skin:board'] = mats['skin:signs']; // billboards show one cell of the sign atlas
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
