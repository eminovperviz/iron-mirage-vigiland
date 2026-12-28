// Hard-surface modelling kit: primitives with per-vertex colour + PBR, merged into one buffer per material.
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from '../vendor/BufferGeometryUtils.js';
import { clamp } from './util.js';
import { light } from './gfx.js';
import { lightMaterial } from './light.js';
import { map } from './map.js';

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _c = new THREE.Color();
const mat4 = (p = [0, 0, 0], r = [0, 0, 0], s = 1) => new THREE.Matrix4().compose(new THREE.Vector3(...p), _q.setFromEuler(_e.set(r[0], r[1], r[2], 'YXZ')).clone(), Array.isArray(s) ? new THREE.Vector3(...s) : new THREE.Vector3(s, s, s));

export function rbox(w, h, d, r = 0.04, seg = 1) {
  r = Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3);
  const n = seg * 2 + 1, g = new THREE.BoxGeometry(1, 1, 1, n, n, n).toNonIndexed(), p = g.attributes.position, N = g.attributes.normal;
  const v = new THREE.Vector3(), o = new THREE.Vector3(), b = new THREE.Vector3(w / 2 - r, h / 2 - r, d / 2 - r), hs = 0.5 / n;
  const fix = (c, half) => { const s = Math.sign(c) || 1; const a = Math.abs(c); const t = clamp((a - hs) / (0.5 - hs), 0, 1); return s * (a <= hs + 1e-6 ? half : half + t * r); };
  for (let i = 0; i < p.count; i++) {
    v.set(fix(p.getX(i), b.x), fix(p.getY(i), b.y), fix(p.getZ(i), b.z));
    o.set(clamp(v.x, -b.x, b.x), clamp(v.y, -b.y, b.y), clamp(v.z, -b.z, b.z));
    v.sub(o); if (v.lengthSq() < 1e-12) v.fromBufferAttribute(N, i);
    // corners of the unit cube grid are pushed onto the rounding sphere
    v.normalize(); N.setXYZ(i, v.x, v.y, v.z); o.addScaledVector(v, r); p.setXYZ(i, o.x, o.y, o.z);
  }
  return g;
}

// rings: [{p:[[x,y]...], z}] equal point counts, open or closed section; caps optional
export function loft(rings, { closed = false, crease = 0.7, cap0 = false, cap1 = false, flip = false } = {}) {
  const R = rings.length, M = rings[0].p.length, pos = [], uv = [], idx = [];
  rings.forEach((g, i) => g.p.forEach((q, j) => { pos.push(q[0], q[1], g.z + (q[2] || 0)); uv.push(i / (R - 1), j / (closed ? M : M - 1)); }));
  const quad = (a, b, c, d) => flip ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c);
  for (let i = 0; i < R - 1; i++) for (let j = 0; j < (closed ? M : M - 1); j++) { const k = (j + 1) % M; quad(i * M + j, i * M + k, (i + 1) * M + j, (i + 1) * M + k); }
  const cap = (i, f) => { const b = i * M; for (let j = 1; j < M - 1; j++) (f !== flip) ? idx.push(b, b + j + 1, b + j) : idx.push(b, b + j, b + j + 1); };
  if (cap0) cap(0, false); if (cap1) cap(R - 1, true);
  let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g = toCreasedNormals(g, crease); return g;
}

export function tube(points, r, seg = 8, per = 5) {
  const c = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), false, 'catmullrom', 0.2);
  return new THREE.TubeGeometry(c, Math.max(2, (points.length - 1) * per), r, seg);
}
export const lathe = (pts, seg = 24) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg);
export function wedge(w, h, d) { // ramp rising towards +z
  const s = new THREE.Shape(); s.moveTo(-d / 2, 0); s.lineTo(d / 2, 0); s.lineTo(d / 2, h); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(-Math.PI / 2); return g;
}

export class Kit {
  constructor() { this.buckets = {}; this.stack = [new THREE.Matrix4()]; this.col = []; this.tint = null; }
  get M() { return this.stack[this.stack.length - 1]; }
  push(p, r, s) { this.stack.push(this.M.clone().multiply(mat4(p, r, s))); return this; }
  pop() { this.stack.pop(); return this; }
  at(p, r, fn, s) { this.push(p, r, s); fn(this); this.pop(); return this; }

  add(g, { p, r, s, c = 0x888888, R = 0.7, M = 0, E = 0, G = 1, mat = 'vp', uv, us = 1, col = false, shade = 0 } = {}) {
    let k = g.index ? g.toNonIndexed() : g.clone();
    for (const n in k.attributes) if (!['position', 'normal', 'uv'].includes(n)) k.deleteAttribute(n);
    k.morphAttributes = {};
    const L = mat4(p, r, s), n = k.attributes.position.count, P = k.attributes.position;
    if (s) k.applyMatrix4(new THREE.Matrix4().makeScale(...(Array.isArray(s) ? s : [s, s, s]))), L.compose(new THREE.Vector3(...(p || [0, 0, 0])), new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(L)), new THREE.Vector3(1, 1, 1));
    if (uv === 'box' || !k.attributes.uv) {
      const N = k.attributes.normal, U = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) { const a = Math.abs(N.getX(i)), b = Math.abs(N.getY(i)), d = Math.abs(N.getZ(i)); const x = P.getX(i), y = P.getY(i), z = P.getZ(i); let u, v; if (a > b && a > d) { u = z; v = y; } else if (b > d) { u = x; v = z; } else { u = x; v = y; } U[i * 2] = u / us; U[i * 2 + 1] = v / us; }
      k.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    }
    const C = new Float32Array(n * 3), B = new Float32Array(n * 4); _c.set(c);
    k.computeBoundingBox(); const y0 = k.boundingBox.min.y, yh = Math.max(0.01, k.boundingBox.max.y - y0);
    for (let i = 0; i < n; i++) { const f = shade ? 1 - shade * (1 - (P.getY(i) - y0) / yh) : 1; C[i * 3] = _c.r * f; C[i * 3 + 1] = _c.g * f; C[i * 3 + 2] = _c.b * f; B[i * 4] = R; B[i * 4 + 1] = M; B[i * 4 + 2] = E; B[i * 4 + 3] = G; }
    k.setAttribute('color', new THREE.BufferAttribute(C, 3)); k.setAttribute('pbr', new THREE.BufferAttribute(B, 4));
    k.applyMatrix4(_m.multiplyMatrices(this.M, L));
    if (_m.determinant() < 0) flipWinding(k);
    if (col) this.col.push(new Float32Array(k.attributes.position.array));
    if (mat) (this.buckets[mat] ||= []).push(k);
    return this;
  }
  box(w, h, d, o = {}) { return this.add(o.b === 0 ? new THREE.BoxGeometry(w, h, d) : rbox(w, h, d, o.b ?? Math.min(0.04, Math.min(w, h, d) * 0.22)), o); }
  cyl(r0, r1, h, o = {}) { return this.add(new THREE.CylinderGeometry(r1, r0, h, o.seg || 16, 1, !!o.open), o); }
  sph(r, o = {}) { return this.add(new THREE.SphereGeometry(r, o.seg || 16, o.seg2 || 10, 0, Math.PI * 2, 0, o.cut || Math.PI), o); }
  tube(pts, r, o = {}) { return this.add(tube(pts, r, o.seg || 7, o.per || 5), o); }
  lathe(pts, o = {}) { return this.add(lathe(pts, o.seg || 24), o); }
  tor(R, r, o = {}) { return this.add(new THREE.TorusGeometry(R, r, o.seg2 || 8, o.seg || 24, o.arc || Math.PI * 2), o); }
  wedge(w, h, d, o = {}) { return this.add(wedge(w, h, d), o); }

  geo(mat = 'vp') { const b = this.buckets[mat]; return b ? mergeGeometries(b, false) : null; }
  colliderData() { let n = 0; for (const a of this.col) n += a.length; const v = new Float32Array(n); let o = 0; for (const a of this.col) { v.set(a, o); o += a.length; } const idx = new Uint32Array(n / 3); for (let i = 0; i < idx.length; i++) idx[i] = i; return { v, idx }; }
  meshes(mats, { cast = true, receive = true } = {}) {
    const g = new THREE.Group();
    for (const k in this.buckets) { const m = new THREE.Mesh(this.geo(k), mats[k]); if (!mats[k]) console.error('no material', k); m.castShadow = cast; m.receiveShadow = receive; m.name = k; g.add(m); }
    return g;
  }
}
export function flipWinding(k) {
  for (const n in k.attributes) { const a = k.attributes[n], s = a.itemSize, A = a.array; for (let i = 0; i < a.count; i += 3) for (let j = 0; j < s; j++) { const x = A[(i + 1) * s + j]; A[(i + 1) * s + j] = A[(i + 2) * s + j]; A[(i + 2) * s + j] = x; } }
}

// Adds per-vertex roughness/metal/emissive, world dust and procedural grime to a standard material.
// Same material and shader, own colour; copy() would try to serialise the shared uniforms in userData.
export function twin(m) { if (m.twin) return m.twin(); const u = m.userData; m.userData = {}; const c = m.clone(); m.userData = c.userData = u; c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; return c; }
// Panes are drawn in two goes, the far side first. With one material for each go three.js does not have to look at both again in every frame.
export const panes = m => (m.twin ? [THREE.FrontSide] : [THREE.BackSide, THREE.FrontSide]).map(side => { const c = twin(m); c.side = side; return c; });
export const inTwo = g => { if (!g.groups.length) { g.addGroup(0, Infinity, 0); g.addGroup(0, Infinity, 1); } return g; };

// Snow lies on whatever looks up and has the sky above it (the alpha of the corner's colour): so every model fits a winter map as it is
const SNOW = `
          { float sn = smoothstep(.24,.56, vUpN + (a.g-.5)*.38 + (b.r-.5)*.20)*smoothstep(.24,.54, vColor.a); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.70,.755,.82)*(.92+.12*a.r), sn); gDust = max(gDust, sn); }`;
export function pbrMaterial(noise, opts = {}, how = {}) {
  if (light.on) return lightMaterial(noise, opts, how); const { dust = 0.6, clear = 0, grimeScale = 0.35, mud = 0, glass = false, grime = 1, packed = false, snow = 0 } = how;
  const m = clear ? new THREE.MeshPhysicalMaterial({ clearcoat: clear, clearcoatRoughness: 0.08, vertexColors: true, roughness: 1, metalness: 1, ...opts }) : new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, ...opts });
  m.shadowSide = THREE.DoubleSide; // models have no undersides: with back faces alone light leaks in at their feet
  m.userData.u = { tN: { value: noise }, uDust: { value: dust }, uGS: { value: grimeScale }, uDmg: { value: 0 }, uGlow: { value: 1 }, uIce: { value: 0 }, uMud: { value: mud }, uGrime: { value: grime } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, m.userData.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 pbr; varying vec4 vPbr; varying vec3 vOP; varying vec3 vON; varying float vUpN;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n vPbr = pbr; vOP = position; vON = normal; { vec3 wn_ = normal;\n#ifdef USE_INSTANCING\n wn_ = mat3(instanceMatrix)*wn_;\n vOP.xz += instanceMatrix[3].xz*.37;\n#endif\n#ifdef USE_BATCHING\n wn_ = mat3(batchingMatrix)*wn_;\n#endif\n vUpN = normalize(mat3(modelMatrix)*wn_).y; }`);
    // Bodywork shades itself in the moving map: a whole texel off the surface, or curved panels show faint bands. The ground stays with the light's own small offset, so shadows meet the wheels.
    if (packed) s.vertexShader = s.vertexShader.replace('#include <shadowmap_vertex>', `#include <shadowmap_vertex>\n#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1\n vDirectionalShadowCoord[ 1 ] = directionalShadowMatrix[ 1 ] * ( worldPosition + vec4( shadowWorldNormal * 120. / directionalLightShadows[ 1 ].shadowMapSize.x, 0. ) );\n#endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D tN; uniform float uGrime, uMud, uDust, uGS, uDmg, uGlow, uIce; varying vec4 vPbr; varying vec3 vOP; varying vec3 vON; varying float vUpN;
      vec4 tri(vec3 b, float s, float l){ vec3 p = vOP*s; vec4 c = vec4(0.); l += log2(s*float(textureSize(tN,0).x)); if(b.x > 0.) c += textureLod(tN,p.zy,l)*b.x; if(b.y > 0.) c += textureLod(tN,p.xz,l)*b.y; if(b.z > 0.) c += textureLod(tN,p.xy,l)*b.z; return c; } // flat sides need one of the three reads
      float gDust, gGr, gBurn, gIce;`)
      .replace('#include <color_fragment>', `#if defined(USE_COLOR_ALPHA)
 diffuseColor.rgb *= vColor.rgb;
 if (!gl_FrontFacing) diffuseColor.rgb = ${packed ? 'vec3(.055, .052, .048)' : 'diffuseColor.rgb*.10'}; // the inside of painted panels is bare lining, not the livery seen from behind
#else
#include <color_fragment>
#endif
        { vec3 w3 = pow(abs(normalize(vON)), vec3(4.)), dx = dFdx(vOP), dy = dFdy(vOP); w3 = max(w3/(w3.x+w3.y+w3.z) - .06, 0.); w3 /= w3.x+w3.y+w3.z; float lod = .25*log2(max(dot(dx,dx),1e-12)*max(dot(dy,dy),1e-12));
          vec4 a = tri(w3, uGS, lod), b = tri(w3, uGS*3.7, lod); float g = vPbr.w;
          float wall = 1.-abs(vUpN); vec4 st = texture2D(tN, vec2((abs(vON.x) > abs(vON.z) ? vOP.z : vOP.x)*uGS*3.1, vOP.y*uGS*.30)); // rain and rust run down walls
          gGr = smoothstep(.46,1.02, mix(a.g*.6+b.r*.5, st.r*.62+st.g*.3+b.g*.18, wall*.8)) * g * uGrime; diffuseColor.rgb *= mix(1., .90+.2*a.r, g); diffuseColor.rgb *= mix(1., .94+.12*b.b, g);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(.38,.29,.22), gGr*.55);
          gDust = clamp(smoothstep(.35,.98,vUpN)*.62 + .10 + (uMud > 0. ? smoothstep(uMud,.12,vOP.y)*.95 : 0.), 0., 1.)*uDust*smoothstep(.05,.95,a.r*.45+b.g*.35+st.b*.25)*min(g,1.);
          diffuseColor.rgb = mix(diffuseColor.rgb, ${map.soil.grime}, gDust);${snow ? SNOW : ''}
          gBurn = uDmg > .001 ? smoothstep(1.02-uDmg*.95, 1.35-uDmg*.75, a.r*.55+a.g*.35+b.g*.45) : 0.;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.018,.016,.015)+b.r*.03, gBurn*.94);
          gIce = uIce*smoothstep(.1,.6,a.g+uIce*.5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62,.84,.98), gIce*.85); }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n roughnessFactor = mix(clamp(roughnessFactor*vPbr.x + gGr*.22, .05, 1.), .95, max(gDust*.8, gBurn)); roughnessFactor = mix(roughnessFactor, .12, gIce);`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n metalnessFactor *= vPbr.y*(1.-gDust*.9)*(1.-gBurn*.8)*(1.-gIce)*(1.-gGr*.5);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb*vPbr.z*uGlow*(1.-gBurn);`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
#ifdef USE_COLOR_ALPHA
        { float ao = max(vColor.a, .06); reflectedLight.indirectDiffuse *= pow(ao, 1.15); float nv = saturate(dot(normal, normalize(vViewPosition))); float so = saturate(pow(nv+ao, exp2(-16.*roughnessFactor-1.))-1.+ao); reflectedLight.indirectSpecular *= so; reflectedLight.directDiffuse *= mix(.55,1.,ao); reflectedLight.directSpecular *= mix(.35,1.,ao);
        #ifdef USE_CLEARCOAT
          clearcoatSpecularIndirect *= mix(.25,1.,ao);
        #endif
        }
#endif`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\n material.clearcoat *= (1.-gDust)*(1.-gBurn)*(1.-gGr*.7)*step(vPbr.x, 1.);\n#endif`);
    if (packed) s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', 'vec4 surf = texture2D(normalMap, vNormalMapUv); if (!gl_FrontFacing) surf = vec4(.5, .5, 0., .95); float roughnessFactor = roughness*surf.a;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalness*surf.b;')
      .replace('#include <normal_fragment_maps>', 'surf.xy = surf.xy*2.-1.; normal = normalize(tbn*vec3(surf.xy*normalScale, sqrt(max(0., 1.-dot(surf.xy, surf.xy)))));');
    if (glass) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `gl_FragColor = vec4((totalDiffuse)*diffuseColor.a + totalSpecular + totalEmissiveRadiance, diffuseColor.a);`); // reflections stay at full strength on clear panes
  };
  if (glass) { m.transparent = true; m.premultipliedAlpha = true; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.depthWrite = false; }
  m.customProgramCacheKey = () => 'pbr' + (clear ? 'c' : '') + (glass ? 'g' : '') + (packed ? 'p' : '') + (snow ? 's' : '');
  return m;
}
