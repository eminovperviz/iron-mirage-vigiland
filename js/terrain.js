// Height field, painted ground (runway, roads, tracks), splat shader and scrub.
import * as THREE from 'three';
import { fbm2, noise2, smooth, lerp, clamp, rng, TAU } from './util.js';
import { canvasTex } from './textures.js';
import { FSPass, atmo } from './gfx.js';

export const SIZE = 480, HALF = 240, N = 240;
export const RUN = { x: -20, z: 0, a: 0.17, len: 372, w: 30 };
const rs = Math.sin(RUN.a), rc = Math.cos(RUN.a);
export const runLocal = (x, z) => { const dx = x - RUN.x, dz = z - RUN.z; return [dx * rc - dz * rs, dx * rs + dz * rc]; }; // [across, along]
export const runWorld = (a, l) => [RUN.x + a * rc + l * rs, RUN.z - a * rs + l * rc];

// flat pads: x, z, half-x, half-z, feather
const PADS = [[110, -20, 63, 74, 16], [122, 140, 42, 30, 14], [135, -152, 48, 34, 14], [78, 62, 16, 14, 10]];
const MOUNDS = [ // x, z, radius, height
  [-120, -150, 17, 4.2], [-62, 120, 13, 3.2], [40, 118, 12, 3.0], [45, -120, 14, 3.6], [-165, 40, 15, 3.4], [185, 60, 13, 3.2], [60, 185, 13, 3], [-95, 30, 10, 2.4],
];
const PIT = { x: -130, z: 142, r: 30, d: 5.2, rim: 3.4 };

export function height(x, z) {
  const d = Math.pow(x ** 4 + z ** 4, 0.25);
  let flat = 1 - smooth(20, 34, Math.abs(runLocal(x, z)[0])); if (Math.abs(runLocal(x, z)[1]) > 205) flat *= 0.7;
  for (const p of PADS) { const e = Math.max(Math.abs(x - p[0]) - p[2], Math.abs(z - p[1]) - p[3]); flat = Math.max(flat, 1 - smooth(0, p[4], e)); }
  let h = (fbm2(x * 0.021 + 5, z * 0.021 + 9, 4) - 0.42) * 4.2 * (1 - flat) * (1 - 0.35 * smooth(150, 60, d));
  for (const m of MOUNDS) { const q = Math.hypot(x - m[0], z - m[1]) / m[2]; if (q < 1) { const c = Math.cos(q * Math.PI) * 0.5 + 0.5; h += m[3] * c * c * (0.92 + 0.16 * noise2(x * 0.3, z * 0.3)); } }
  { const q = Math.hypot(x - PIT.x, z - PIT.z) / PIT.r; if (q < 1.7) h += PIT.rim * Math.exp(-(((q - 1) / 0.2) ** 2)) - PIT.d * (1 - smooth(0.35, 0.95, q)); }
  const rim = smooth(190, 248, d);
  if (rim > 0) h += rim * (15 + 22 * fbm2(x * 0.012 + 40, z * 0.012 + 3, 4)) + Math.max(0, d - 236) * 0.15;
  if (d > 262) { // mesas and ridges beyond the bowl
    const o = smooth(262, 520, d), n = fbm2(x * 0.0032 + 11, z * 0.0032 + 7, 5), ridge = 1 - Math.abs(fbm2(x * 0.0055 + 3, z * 0.0055, 4) * 2 - 1);
    let m = smooth(0.50, 0.565, n) * 88 + smooth(0.60, 0.635, n) * 46; m *= 0.86 + 0.28 * noise2(x * 0.03, z * 0.03);
    h += o * (m + ridge * ridge * 30 - 16) * smooth(280, 640, d);
  }
  return h;
}
export function normalAt(x, z, out) { const e = 0.8; return out.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize(); }

// ---- painted masks -------------------------------------------------------
const PW = 460; // world metres covered by the paint maps
function paintMain(g, S) { // R asphalt  G concrete  B white paint
  const k = S / PW, R = rng(7); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighter';
  g.setTransform(k, 0, 0, k, S / 2, S / 2);
  const road = (pts, w) => { g.strokeStyle = '#f00'; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
  g.globalCompositeOperation = 'lighten';
  road([runWorld(8, -18), [60, -18]], 13); road([runWorld(8, 66), [74, 62]], 11);
  const curve = new THREE.CatmullRomCurve3([[228, 172], [190, 168], [150, 166], [110, 168], [70, 160], [36, 168], [10, 176]].map(p => new THREE.Vector3(p[0], 0, p[1]))).getPoints(60).map(p => [p.x, p.z]); road(curve, 9.5);
  road([[100, 50], [104, 90], [112, 118]], 8); road([[108, -90], [118, -122]], 8);
  g.fillStyle = '#0f0'; g.fillRect(52, -88, 118, 136); g.fillRect(84, 118, 78, 44); g.fillRect(98, -180, 72, 54); g.fillRect(66, 52, 26, 20);
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); // canvas y = world z
  g.fillStyle = '#f00'; g.fillRect(-RUN.w / 2 - 2.5, -RUN.len / 2, RUN.w + 5, RUN.len);
  g.globalCompositeOperation = 'lighter'; g.fillStyle = '#00f';
  for (const s of [-1, 1]) g.fillRect(s * (RUN.w / 2 - 0.9) - 0.45, -RUN.len / 2 + 4, 0.9, RUN.len - 8);
  for (let z = -RUN.len / 2 + 62; z < RUN.len / 2 - 60; z += 15) g.fillRect(-0.45, z, 0.9, 9);
  for (const e of [-1, 1]) {
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) g.fillRect(s * (2.6 + i * 1.85) - 0.55, e * (RUN.len / 2 - 14) - 9, 1.1, 18);
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { g.fillRect(s * 7.5 - 1.6 + i * 1.2, e * (RUN.len / 2 - 78) - 8, 0.8, 16); g.fillRect(s * 7 - 1.8, e * (RUN.len / 2 - 112) - 11, 3.4, 22); break; }
    g.save(); g.translate(0, e * (RUN.len / 2 - 40)); if (e > 0) g.rotate(0); else g.rotate(Math.PI); g.scale(1, 1.7); g.font = '700 11px "Saira Condensed", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(e > 0 ? '08' : '26', 0, 0); g.restore();
  }
  g.restore();
  // apron lead-in lines and parking bays
  g.strokeStyle = '#00f'; g.lineWidth = 0.35; g.beginPath(); g.moveTo(...runWorld(12, -18)); g.lineTo(140, -18); g.moveTo(100, -80); g.lineTo(100, 42); g.stroke();
  for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(128, -70 + i * 26, 7, Math.PI * .5, Math.PI * 1.5); g.stroke(); }
  g.lineWidth = 0.18; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(88 + i * 3.4, 121); g.lineTo(88 + i * 3.4, 127); g.stroke(); }
  g.setLineDash([3, 4]); g.lineWidth = 0.22; g.beginPath(); curve.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); g.setLineDash([]);
  g.lineWidth = 0.5; g.beginPath(); g.arc(75, 20, 9, 0, TAU); g.stroke(); g.font = '700 9px "Saira Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#00f'; g.fillText('H', 75, 20.6);
}
function paintWear(g, S) { // R scrub  G dark wear (tracks, oil, burns)  B bare dirt
  const k = S / PW, R = rng(21); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.setTransform(k, 0, 0, k, S / 2, S / 2); g.globalCompositeOperation = 'lighter';
  const blob = (x, z, r, c, a) => { const q = g.createRadialGradient(x, z, 0, x, z, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(x - r, z - r, r * 2, r * 2); };
  for (let i = 0; i < 170; i++) { const x = R.range(-225, 225), z = R.range(-225, 225); blob(x, z, R.range(8, 26), '255,0,0', R.range(.12, .4)); }
  for (let i = 0; i < 110; i++) blob(R.range(-215, 215), R.range(-215, 215), R.range(10, 34), '0,0,255', R.range(.15, .45));
  for (const m of MOUNDS) blob(m[0], m[1], m[2] * 1.3, '0,0,255', .95); blob(PIT.x, PIT.z, PIT.r * 1.5, '0,0,255', 1);
  // winding tyre tracks
  for (let i = 0; i < 46; i++) {
    let x = R.range(-190, 190), z = R.range(-190, 190), a = R() * TAU, da = 0; const L = [[], []];
    for (let s = 0; s < 70; s++) { da = clamp(da + R.range(-.03, .03), -.09, .09); a += da; x += Math.cos(a) * 1.8; z += Math.sin(a) * 1.8; for (const e of [0, 1]) L[e].push([x - Math.sin(a) * (e ? .85 : -.85), z + Math.cos(a) * (e ? .85 : -.85)]); }
    g.strokeStyle = `rgba(0,255,0,${R.range(.12, .34)})`; g.lineWidth = R.range(.28, .46); for (const l of L) { g.beginPath(); l.forEach((p, j) => j ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); }
  }
  // rubber on the runway touchdown zones
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); for (let i = 0; i < 90; i++) { const e = R() < .5 ? -1 : 1, x = (R() < .5 ? -1 : 1) * R.range(1.4, 4.6), z = e * R.range(70, 150), l = R.range(14, 46); const q = g.createLinearGradient(0, z, 0, z + l); q.addColorStop(0, 'rgba(0,255,0,0)'); q.addColorStop(.3, 'rgba(0,255,0,.26)'); q.addColorStop(1, 'rgba(0,255,0,0)'); g.fillStyle = q; g.fillRect(x, z, R.range(.3, .8), l); }
  g.restore();
  for (let i = 0; i < 60; i++) blob(R.range(55, 148), R.range(-86, 46), R.range(.8, 3.6), '0,255,0', R.range(.3, .75));
  for (let i = 0; i < 24; i++) blob(R.range(88, 158), R.range(122, 160), R.range(.6, 2.6), '0,255,0', R.range(.4, .8));
  for (let i = 0; i < 26; i++) blob(R.range(100, 168), R.range(-178, -128), R.range(1, 5), '0,255,0', R.range(.4, .9));
  for (let i = 0; i < 12; i++) blob(R.range(-190, -60), R.range(-170, 110), R.range(4, 10), '0,255,0', R.range(.3, .7));
}

export class Terrain {
  constructor(gfx, tex) {
    this.gfx = gfx; const P = gfx.q.paint;
    this.paint = canvasTex(P, P, paintMain, { srgb: false, aniso: 8 }); this.wear = canvasTex(P / 2, P / 2, paintWear, { srgb: false, aniso: 4 });
    this.wearCtx = this.wear.image.getContext('2d', { willReadFrequently: false });
    this.ao = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false }); // filled by bakeAO()
    const m = this.mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
    const U = { tPaint: { value: this.paint }, tWear: { value: this.wear }, tAO: { value: this.ao.texture }, tNz: { value: tex.noise } };
    for (const k of ['sand', 'dirt', 'asphalt', 'concrete']) { U['a_' + k] = { value: tex[k].map }; U['n_' + k] = { value: tex[k].nrm }; }
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vW = position; vWN = normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW; varying vec3 vWN; uniform sampler2D tPaint,tWear,tAO,tNz,a_sand,n_sand,a_dirt,n_dirt,a_asphalt,n_asphalt,a_concrete,n_concrete;
        vec3 gN; float gR, gAO; float luma3(vec3 c){ return dot(c, vec3(.3,.6,.1)); }
        struct L { vec3 a; vec4 n; };
        L smp(sampler2D a, sampler2D n, vec2 p, float s1, float s2, float k){ L l; vec3 c1=texture2D(a,p/s1).rgb, c2=texture2D(a,p.yx/s2+.37).rgb; c1*=c1; c2*=c2; vec4 n1=texture2D(n,p/s1), n2=texture2D(n,p.yx/s2+.37); n2.xy=n2.yx; l.a=mix(c1,c2,k); l.n=mix(n1,n2,k); l.n.xy = (n1.xy*2.-1.)*(1.-k*.4) + (n2.xy*2.-1.)*k; return l; }
        void mixL(inout L a, L b, float w){ a.a=mix(a.a,b.a,w); a.n=mix(a.n,b.n,w); }`)
        .replace('#include <map_fragment>', `
        { vec2 p = vW.xz; vec2 q = p/${PW}.0 + .5; float D = length(vW-cameraPosition); float far = smoothstep(25.,160.,D);
          vec4 nz = texture2D(tNz, p/61.), nf = texture2D(tNz, p/9.);
          float ins = step(max(abs(p.x),abs(p.y)), ${PW / 2 - 1}.0);
          vec4 pt = texture2D(tPaint, vec2(q.x,1.-q.y))*ins, wr = texture2D(tWear, vec2(q.x,1.-q.y))*ins;
          float slope = 1.-vWN.y;
          L g = smp(a_sand,n_sand,p,5.5,23.,mix(.35,.6,far));
          L d = smp(a_dirt,n_dirt,p,6.5,31.,mix(.3,.6,far));
          float wd = clamp(wr.b*1.1 + (nz.r-.5)*.9 + smoothstep(.10,.35,slope)*.7, 0., 1.); wd = smoothstep(.32,.68, wd + (d.n.b-g.n.b)*.5); mixL(g,d,wd);
          float scrub = clamp(wr.r*1.2 + (nz.g-.5)*.8, 0., 1.)*(1.-smoothstep(.1,.3,slope)); scrub = smoothstep(.38,.8, scrub + (nf.g-.5)*.7);
          g.a = mix(g.a, g.a*vec3(.62,.70,.42)+vec3(.012,.018,.002), scrub*.72); g.n.a = mix(g.n.a, .98, scrub);
          g.a = mix(g.a, g.a*vec3(1.06,.90,.74)*1.02, nz.r*.55);
          // strata on cliffs
          float cl = smoothstep(.22,.5,slope); float st = texture2D(tNz, vec2(vW.y*.035 + nz.r*.12, .3)).r; float st2 = texture2D(tNz, vec2(p.x*.006+p.y*.006, vW.y*.05)).a; vec3 rock = mix(vec3(.30,.155,.085), vec3(.50,.315,.19), st)*(.62+.6*st2)*(.8+.4*nf.r); vec3 rN = vec3(0.);
          if(cl > .01){ vec2 bw = vWN.xz*vWN.xz; bw *= bw; bw /= bw.x+bw.y+1e-6; vec2 ux = vec2(p.y,vW.y), uz = vec2(p.x,vW.y);
            vec4 r1 = texture2D(n_dirt,ux/9.)*bw.x + texture2D(n_dirt,uz/9.)*bw.y, r2 = texture2D(n_concrete,ux.yx/vec2(16.,46.))*bw.x + texture2D(n_concrete,uz.yx/vec2(16.,46.))*bw.y; float gul = texture2D(tNz,vec2((p.x*bw.y+p.y*bw.x)/38., vW.y/260.)).g, ban = texture2D(tNz,vec2(.7,vW.y*.021+nz.g*.05)).b;
            rock *= (.50+.85*r1.b)*mix(.72,1.18,smoothstep(.3,.62,gul))*mix(.66,1.12,smoothstep(.36,.52,ban)); rock = mix(rock, vec3(luma3(rock))*vec3(1.05,.97,.92), .22);
            vec2 a1 = (r1.xy*2.-1.)*1.5 + (r2.yx*2.-1.)*.8; rN = vec3(a1.x*bw.y, a1.y, a1.x*bw.x)*cl; }
          g.a = mix(g.a, rock, cl); g.n.xy *= 1.-cl; 
          float ed = (nf.g-.5)*.55 + (nz.b-.5)*.25;
          L c = smp(a_concrete,n_concrete,p,12.,12.,0.); float wc = smoothstep(.42,.60, pt.g + ed*.7*(1.-smoothstep(.85,1.,pt.g)*.55) - g.n.b*.12); mixL(g,c,wc);
          L a = smp(a_asphalt,n_asphalt,p,8.,29.,mix(.25,.5,far)); float wa = smoothstep(.42,.58, pt.r + ed*.75 - .06) ; float drift = smoothstep(.60,.80, nz.r*.7+nf.g*.42)*.85; wa *= 1.-drift*.75; mixL(g,a,wa);
          float hard = max(wa,wc);
          float pn = smoothstep(.35,.6,pt.b) * smoothstep(.34,.56, nf.g*.6+texture2D(tNz,p/2.3).g*.5+.02) * smoothstep(.25,.5,g.n.b+.12) * hard; g.a = mix(g.a, vec3(.56,.53,.46)*(.75+.35*nf.r), pn*.88); g.n.a = mix(g.n.a,.62,pn);
          float wear = wr.g; g.a *= mix(vec3(1.), mix(vec3(.55,.50,.46), vec3(.20,.19,.19), hard), clamp(wear*1.15,0.,1.)); g.n.a = mix(g.n.a, mix(.95,.42,hard), wear*.55*smoothstep(.4,.7,nf.r+.1));
          gAO = mix(1., texture2D(tAO, vec2(q.x,q.y)).r, ins); gAO = mix(gAO,1.,.12);
          g.a *= mix(.86,1.12,nz.r) * mix(1.,gAO,.35);
          float ns = mix(1.,.35,far); vec3 N = normalize(vWN); gN = normalize(vec3(N.x + g.n.x*ns, N.y, N.z + g.n.y*ns) + rN*(1.-hard)*mix(1.,.6,far)); gR = g.n.a; diffuseColor.rgb = g.a; }`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gR,.2,1.);')
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix*vec4(gN,0.)).xyz);')
        .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= gAO; reflectedLight.indirectSpecular *= gAO*.8; reflectedLight.directDiffuse *= mix(.72,1.,gAO);');
    };
    this.group = new THREE.Group(); gfx.scene.add(this.group);
    this.#mesh(); this.#outer();
  }
  #mesh() {
    const n = N + 1, pos = new Float32Array(n * n * 3), nor = new Float32Array(n * n * 3), idx = [], v = new THREE.Vector3(), c = SIZE / N;
    this.h = new Float32Array(n * n);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -HALF + i * c, z = -HALF + j * c, o = j * n + i, y = height(x, z); this.h[o] = y; pos.set([x, y, z], o * 3); normalAt(x, z, v); nor.set([v.x, v.y, v.z], o * 3); }
    // 6x6 chunks for culling
    const K = 6, s = N / K;
    for (let cj = 0; cj < K; cj++) for (let ci = 0; ci < K; ci++) {
      const id = []; for (let j = cj * s; j < (cj + 1) * s; j++) for (let i = ci * s; i < (ci + 1) * s; i++) { const a = j * n + i; id.push(a, a + n, a + 1, a + 1, a + n, a + n + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', this.pa ||= new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', this.na ||= new THREE.BufferAttribute(nor, 3)); g.setIndex(id);
      const x = -HALF + (ci + .5) * s * c, z = -HALF + (cj + .5) * s * c; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(x, 10, z), 72);
      const m = new THREE.Mesh(g, this.mat); m.receiveShadow = true; this.group.add(m);
    }
  }
  #outer() { // polar skirt out to the mesas
    const A = 400, B = 72, pos = [], nor = [], idx = [], v = new THREE.Vector3();
    for (let j = 0; j <= B; j++) { const r = 236 + Math.pow(j / B, 1.7) * 1500; for (let i = 0; i <= A; i++) { const a = i / A * TAU, x = Math.cos(a) * r, z = Math.sin(a) * r; let y = height(x, z); if (Math.max(Math.abs(x), Math.abs(z)) < HALF - 3) y -= 2.5; pos.push(x, y, z); const e = 6; v.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize(); nor.push(v.x, v.y, v.z); } }
    for (let j = 0; j < B; j++) for (let i = 0; i < A; i++) { const a = j * (A + 1) + i, b = a + A + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
    this.outer = new THREE.Mesh(g, this.mat); this.outer.receiveShadow = false; this.group.add(this.outer);
  }
  // ground contact darkening: what stands within 2.6 m of the ground, blurred
  bakeAO(objects) {
    const r = this.gfx.renderer, s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-PW / 2, PW / 2, PW / 2, -PW / 2, 0.1, 40), par = objects.map(o => o.parent);
    const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `varying float h; void main(){ vec4 w = modelMatrix*vec4(position,1.); h = w.y; gl_Position = projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying float h; void main(){ gl_FragColor = vec4(clamp(1.-h*.24,0.,1.)); }`, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, depthTest: false });
    cam.position.set(0, 20, 0); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); // looking down, +z up in the image => flip x below
    s.overrideMaterial = mat; objects.forEach(o => s.add(o));
    const a = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false }), b = a.clone();
    r.setRenderTarget(a); r.setClearColor(0, 1); r.clear(); r.render(s, cam);
    objects.forEach((o, i) => par[i] ? par[i].add(o) : s.remove(o));
    const blur = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ float s=0.,w=0.; for(int i=-8;i<=8;i++){ float k=exp(-float(i*i)/26.); s+=texture2D(t,vUv+d*float(i)).r*k; w+=k; } gl_FragColor=vec4(s/w); }`, { t: { value: a.texture }, d: { value: new THREE.Vector2(1.1 / 1024, 0) } });
    blur.render(r, b); blur.u.t.value = b.texture; blur.u.d.value.set(0, 1.1 / 1024); blur.render(r, a);
    new FSPass(`varying vec2 vUv; uniform sampler2D t; void main(){ float v=texture2D(t,vec2(1.-vUv.x,vUv.y)).r; gl_FragColor=vec4(1.-min(v*1.25,.88)); }`, { t: { value: a.texture } }).render(r, this.ao);
    r.setRenderTarget(null); a.dispose(); b.dispose(); mat.dispose();
  }
  isHard(x, z) { const [a, l] = runLocal(x, z); return (Math.abs(a) < RUN.w / 2 + 2 && Math.abs(l) < RUN.len / 2) || (x > 52 && x < 170 && z > -88 && z < 48) || (x > 84 && x < 162 && z > 118 && z < 172); }
}

export function buildScrub(gfx, noise, blocked) {
  const R = rng(99), count = gfx.q.grass, group = new THREE.Group();
  const blade = canvasTex(256, 256, g => {
    g.clearRect(0, 0, 256, 256); g.lineCap = 'round';
    for (let i = 0; i < 130; i++) { const x = 128 + R.range(-46, 46), l = R.range(70, 235), b = R.range(-70, 70) + (x - 128) * 1.1; const t = R(); g.strokeStyle = `rgb(${lerp(120, 205, t) | 0},${lerp(112, 172, t) | 0},${lerp(58, 104, t) | 0})`; g.lineWidth = R.range(1.6, 3.6); g.beginPath(); g.moveTo(x, 256); g.quadraticCurveTo(x + b * .2, 256 - l * .6, x + b, 256 - l); g.stroke(); }
  }, {});
  const bush = canvasTex(256, 256, g => {
    g.clearRect(0, 0, 256, 256); const br = (x, y, a, l, w) => { if (l < 7) return; const X = x + Math.cos(a) * l, Y = y + Math.sin(a) * l; g.strokeStyle = `hsl(${R.range(26, 46)},${R.range(16, 32)}%,${R.range(20, 46)}%)`; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(X, Y); g.stroke(); const n = l > 30 ? 3 : 2; for (let i = 0; i < n; i++) br(X, Y, a + R.range(-.75, .75), l * R.range(.62, .84), w * .7); if (l < 20) for (let k = 0; k < 2; k++) { g.fillStyle = `hsl(${R.range(48, 78)},${R.range(16, 34)}%,${R.range(26, 46)}%)`; g.beginPath(); g.ellipse(X + R.range(-5, 5), Y + R.range(-5, 5), 4.4, 2.2, R() * 3, 0, TAU); g.fill(); } };
    for (let i = 0; i < 7; i++) br(128 + R.range(-14, 14), 254, -Math.PI / 2 + R.range(-.95, .95), R.range(36, 56), 4.6);
  }, {});
  const cross = (w, h, n) => { const p = [], u = [], nn = [], id = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI, c = Math.cos(a) * w / 2, s = Math.sin(a) * w / 2, b = i * 4; p.push(-c, 0, -s, c, 0, s, c, h, s, -c, h, -s); u.push(0, 0, 1, 0, 1, 1, 0, 1); for (let k = 0; k < 4; k++) nn.push(0, 1, 0); id.push(b, b + 1, b + 2, b, b + 2, b + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(id); return g; };
  const mk = (tex, geo, n, smin, smax, hue) => {
    const m = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, metalness: 0 });
    m.onBeforeCompile = s => { s.uniforms.atmo2 = { value: atmo }; s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n { vec3 ip = instanceMatrix[3].xyz; float t = atmo[3].x; transformed.xz += position.y*position.y*.10*vec2(sin(t*2.1+ip.x*.35)+.5*sin(t*4.7+ip.z), cos(t*1.8+ip.z*.4)); }`).replace('#include <common>', '#include <common>\nuniform vec4 atmo[4];'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);').replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.a *= 1.35; diffuseColor.rgb *= mix(.45,1.05,vMapUv.y);'); };
    const im = new THREE.InstancedMesh(geo, m, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0), c = new THREE.Color(); let k = 0, guard = 0;
    function V(x, y, z) { return new THREE.Vector3(x, y, z); }
    while (k < n && guard++ < n * 12) {
      const x = R.range(-226, 226), z = R.range(-226, 226); const den = fbm2(x * .035 + 3, z * .035 + 8, 3); if (den < .40 + R() * .22 || blocked(x, z)) continue;
      const s = R.range(smin, smax); q.setFromAxisAngle(up, R() * TAU); M.compose(V(x, height(x, z) - .04, z), q, V(s, s * R.range(.7, 1.15), s)); im.setMatrixAt(k, M); c.setHSL(hue + R.range(-.02, .02), R.range(.12, .34), R.range(.52, .82)); im.setColorAt(k, c); k++;
    }
    im.count = k; im.receiveShadow = true; im.castShadow = false; im.frustumCulled = false; group.add(im); return im;
  };
  mk(blade, cross(1.1, .8, 3), Math.floor(count * .82), .45, 1.05, .12); mk(bush, cross(1.7, 1.25, 3), Math.floor(count * .18), .6, 1.5, .11);
  return group;
}
