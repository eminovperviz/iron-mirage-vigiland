// Puts the Blender models into the arena: textured materials, two levels of detail, tints, instancing and collision meshes.
import * as THREE from 'three';
import { pbrMaterial } from './kit.js';
import { model } from './models.js';

const TEX = ['concrete', 'plaster', 'corrugated', 'rustmetal', 'paintmetal', 'planks', 'asphalt', 'rock'], SKIN = ['liner', 'liner2', 'mil', 'signs'];
export const SURFACES = [...TEX.map(n => 'tex:' + n), ...SKIN.map(n => 'skin:' + n)];

async function picture(name, size, srgb, aniso, repeat) {
  const r = await fetch(new URL(`../assets/tex/${name}.webp`, import.meta.url)); if (!r.ok) throw new Error(`texture ${name}: ${r.status}`);
  const blob = await r.blob(), o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: 'flipY' }; let b = await createImageBitmap(blob, o);
  if (b.width > size) try { const c = await createImageBitmap(blob, { ...o, resizeWidth: size, resizeHeight: Math.round(b.height * size / b.width), resizeQuality: 'high' }); b.close(); b = c; } catch { /* full size works too */ }
  const t = new THREE.Texture(b); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t;
}
export { picture };

export async function loadSurfaces(gfx, mats, noise, tick) {
  const big = gfx.q.tex >= 1024 ? 2048 : 1024, small = gfx.q.px <= 720 ? 512 : 1024, an = Math.min(8, gfx.maxAniso); let n = 0;
  mats.trim = mats.vp; mats.glass = pbrMaterial(noise, { side: THREE.DoubleSide, opacity: .5 }, { dust: .5, glass: true });
  await Promise.all(SURFACES.map(async key => {
    const [kind, name] = key.split(':'), skin = kind === 'skin', size = skin ? big : small;
    try {
      const [map, nrm, arm] = (await Promise.all([picture(name + '_d', size, true, an, true), picture(name + '_n', size, false, an, true), picture(name + '_arm', size / 2, false, 4, true)]));
      mats[key] = pbrMaterial(noise, { map, normalMap: nrm, roughnessMap: arm, metalnessMap: arm, aoMap: arm, aoMapIntensity: .7, side: skin ? THREE.DoubleSide : THREE.FrontSide }, { dust: .42, grime: skin ? .35 : .45 });
    } catch (e) { console.warn(e.message); }
    await tick?.(++n / SURFACES.length);
  }));
  mats['skin:board'] = mats['skin:signs']; // billboards show one cell of the sign atlas
}

// Same material and shader, own colour; copy() would try to serialise the shared uniforms in userData.
export function twin(m) { const u = m.userData; m.userData = {}; const c = m.clone(); m.userData = c.userData = u; c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; return c; }

export class Placer {
  constructor(G, mats) { this.G = G; this.mats = mats; this.items = []; this.tris = []; this.tints = new Map(); }
  mat(layer, tint) {
    const m = this.mats[layer] || this.mats.vp; if (tint === undefined || layer === 'glass') return m;
    const k = layer + tint; let c = this.tints.get(k); if (!c) { c = twin(m); c.color.set(tint); this.tints.set(k, c); } return c;
  }
  // one object with its own culling and level of detail
  make(name, { tint, uv, pick, n } = {}) { // pick: one layer of a model that holds several shapes
   
    const M = model(name), g = new THREE.Group(), L = pick ? M.lods.map(q => ({ 'tex:rock': q[pick] })) : M.lods; g.name = name; let r = .1;
    for (const k in L[0]) {
      if (k === 'col' || (k.startsWith('n:') && k !== 'n:' + (n ?? 0))) continue; // n: which of the painted numbers this copy carries
      let geo = [L[0][k], L[1]?.[k]];
      if (uv && k === 'skin:board') geo = geo.map(q => { if (!q) return q; const c = q.clone(), a = c.attributes.uv, F = new Float32Array(a.count * 2); for (let i = 0; i < a.count; i++) { F[i * 2] = uv[0] + a.getX(i) * uv[2]; F[i * 2 + 1] = uv[1] + a.getY(i) * uv[3]; } c.setAttribute('uv', new THREE.BufferAttribute(F, 2)); return c; });
      const m = new THREE.Mesh(geo[0], this.mat(k, tint)); m.name = k; m.userData = { geo, mat: m.material }; m.receiveShadow = true; m.castShadow = k !== 'glass'; if (k === 'glass') m.userData.noShadow = true; g.add(m); const s = geo[0].boundingSphere; r = Math.max(r, s.radius + s.center.length());
    }
    g.userData.r = r; this.items.push({ g, r, lod: 0, p: null }); return g;
  }
  collide(name, M, pick) { const L = model(name).lods, c = pick ? L[1][pick] : L[0].col; if (!c) return; const g = (c.index ? c.toNonIndexed() : c.clone()).applyMatrix4(M); this.tris.push(g.attributes.position.array); }
  colliderData() { let n = 0; for (const a of this.tris) n += a.length; const v = new Float32Array(n); let o = 0; for (const a of this.tris) { v.set(a, o); o += a.length; } return { v, idx: Uint32Array.from({ length: n / 3 }, (_, i) => i) }; }
  update(cam, q) {
    for (const i of this.items) {
      i.p ||= i.g.getWorldPosition(new THREE.Vector3()); const d = i.p.distanceTo(cam) - i.r, near = q.lod * (1.1 + i.r * .22), w = i.lod ? d < near * .92 ? 0 : 1 : d > near ? 1 : 0; if (w === i.lod) continue; i.lod = w;
      for (const m of i.g.children) { const u = m.userData.geo; if (!u) continue; if (u[w]) { m.geometry = u[w]; m.visible = true; } else m.visible = false; }
    }
  }
}
