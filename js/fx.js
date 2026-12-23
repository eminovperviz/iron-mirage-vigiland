// Effects: baked volumetric flipbooks, one instanced particle draw, decals, skids, shards, lightning, rings, twisters.
import * as THREE from 'three';
import { FSPass, atmo, ATMO_GLSL } from './gfx.js';
import { TAU, clamp, lerp, smooth, rng } from './util.js';

const R01 = Math.random, rr = (a, b) => a + Math.random() * (b - a), sr = a => (Math.random() * 2 - 1) * a;
const UP = new THREE.Vector3(0, 1, 0), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _d = new THREE.Vector3(), _n = new THREE.Vector3(), _col = new THREE.Color(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _s = new THREE.Vector3();

// ---- atlas bakes ---------------------------------------------------------
// Volume atlas, 8 x 10 cells: 0-63 fireball turning to smoke, 64-71 smoke puffs, 72-79 dust puffs.
// A: emission, alpha, light from +x, light from -x   B: light from +y, -y, front, back (all premultiplied by alpha)
const VOLUME = /* glsl */`
precision highp float; varying vec2 vUv; uniform float cell; uniform int steps;
layout(location = 0) out vec4 oA; layout(location = 1) out vec4 oB;
float h31(vec3 p){ uvec3 q = uvec3(ivec3(p) + 32768) * uvec3(1597334673u, 3812015801u, 2798796415u); uint n = (q.x ^ q.y ^ q.z) * 1597334673u; n ^= n >> 15; return float(n * 2246822519u) * (1.0/4294967295.0); }
float vn(vec3 p){ vec3 i = floor(p), f = p - i; f = f*f*(3.-2.*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
float bil(vec3 p, int o){ float a=.5,s=0.,n=0.; for(int i=0;i<o;i++){ s += a*(1.-abs(2.*vn(p)-1.)); n += a; p = p*2.05+vec3(3.1,7.7,1.3); a *= .52; } return s/n; }
float kind, tt, seed, Rad;
float dens(vec3 p, int o, out float n){
  float r = length(p); n = 0.;
  if(r > .97) return 0.;
  if(kind < .5){ // fireball
    vec3 q = p/Rad; n = bil(q*1.55 + vec3(seed, seed*.7 - tt*1.1, tt*.55), o);
    float d = Rad*(.62 + .62*n) - r; d = smoothstep(0., .16, d);
    d *= smoothstep(-.05, .28, n - (tt*tt*.62 + max(0., tt-.72)*1.5) + (1.-r)*.22);
    return d*smoothstep(.97,.82,r);
  }
  if(kind < 1.5){ n = bil(p*1.7 + seed, o); float d = .80*(.42 + .92*n) - r; return smoothstep(0., .30, d)*smoothstep(.97,.7,r)*.85; }
  vec3 q = p*vec3(1.,1.35,1.); n = bil(q*1.35 + seed, o); float r2 = length(q); float d = .78*(.36+n) - r2; return smoothstep(0.,.5,d)*smoothstep(.97,.6,r)*.42;
}
void main(){
  float id = cell; kind = id < 64. ? 0. : (id < 72. ? 1. : 2.); tt = kind < .5 ? id/63. : 0.; seed = kind < .5 ? 4.3 : id*7.31;
  Rad = mix(.34, .78, 1.-pow(1.-tt, 3.2));
  vec2 xy = vUv*2.-1.; float T = 1.; float em = 0.; vec3 lp = vec3(0.), lm = vec3(0.);
  float z1 = sqrt(max(0., .97*.97 - dot(xy,xy))); if(z1 > 0.){
    float dz = 2.*z1/float(steps); float z = z1 - dz*h31(vec3(gl_FragCoord.xy, cell));
    for(int i=0;i<steps;i++){
      vec3 p = vec3(xy, z); float n; float d = dens(p, 4, n);
      if(d > .004){
        float a = 1. - exp(-d*dz*(kind<1.5 ? 11. : 6.)); vec3 A, B; float k = kind < 1.5 ? 3.4 : 2.2, nn;
        #define LM(dir) exp(-k*(dens(p+dir*.12,2,nn)*.16 + dens(p+dir*.34,2,nn)*.30))
        A = vec3(LM(vec3(1,0,0)), LM(vec3(0,1,0)), LM(vec3(0,0,1))); B = vec3(LM(vec3(-1,0,0)), LM(vec3(0,-1,0)), LM(vec3(0,0,-1)));
        if(kind < .5){ float heat = 1.50 - tt*2.15 - (n-.50)*3.4*smoothstep(0.,.22,tt+.07) - length(p)/Rad*.22; em += T*a*clamp(heat,0.,1.); }
        lp += T*a*A; lm += T*a*B; T *= 1.-a; if(T < .02) break;
      }
      z -= dz;
    } }
  float al = 1.-T; oA = vec4(sqrt(em), al, lp.x, lm.x); oB = vec4(lp.y, lm.y, lp.z, lm.z);
}`;
// Shape atlas, 8 x 4: glow, streak, star, muzzle side, muzzle front, soft ring, ice shard, snowflake | 16 looping flame licks | 8 ember/chunk shapes
const SHAPES = /* glsl */`
precision highp float; varying vec2 vUv; uniform float cell;
float h1(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=p*2.04+7.3; a*=.5; } return s/.97; }
void main(){
  vec2 p = vUv*2.-1.; float r = length(p), a = atan(p.y,p.x), v = 0., core = 0.; int c = int(cell+.5);
  float edge = smoothstep(1.,.8,max(abs(p.x),abs(p.y)));
  if(c==0){ v = pow(max(0.,1.-r),2.6); core = pow(max(0.,1.-r*3.2),2.); }
  else if(c==1){ float w = .34*(1.-pow(abs(p.y),2.5)); v = exp(-pow(p.x/max(w*.42,.01),2.))*smoothstep(1.,.35,abs(p.y)); core = exp(-pow(p.x/max(w*.16,.006),2.))*smoothstep(.95,.1,abs(p.y)); }
  else if(c==2){ float s = 0.; for(int i=0;i<3;i++){ float b = float(i)*1.0472; vec2 q = mat2(cos(b),-sin(b),sin(b),cos(b))*p; s += exp(-abs(q.y)*34.)*pow(max(0.,1.-abs(q.x)),2.5); } v = s*.8 + pow(max(0.,1.-r),4.); core = pow(max(0.,1.-r*3.),2.); }
  else if(c==3){ float y = (p.y+1.)*.5; float n = fbm(vec2(p.x*3.,y*4.)); float w = .52*pow(y,.35)*pow(1.-y,.8)+.02; float d = abs(p.x)/w + (n-.5)*1.1; v = smoothstep(1.,.2,d)*smoothstep(1.,.6,y); core = smoothstep(.6,.0,d)*smoothstep(.75,.1,y); }
  else if(c==4){ float n = fbm(vec2(a*2.2, r*2.)); float k = .30+.62*pow(abs(cos(a*2.5+1.)),5.)*(.6+n*.7); v = smoothstep(k,k*.25,r); core = smoothstep(k*.55,0.,r); }
  else if(c==5){ v = exp(-pow((r-.76)/.10,2.)); core = v*.3; }
  else if(c==6){ vec2 q = p; q.x += (vn(q.yy*2.)-.5)*.25; float w = .34*(1.-abs(q.y*.95+.1)); float d = abs(q.x)-w; v = smoothstep(.02,-.02,d)*(.45+.55*step(0.,q.x+q.y*.15)); core = smoothstep(.05,.0,abs(d+.05))*.6; }
  else if(c==7){ float b = mod(a,1.0472)-.5236; vec2 q = r*vec2(cos(b),abs(sin(b))); v = exp(-q.y*38.)*smoothstep(.85,.6,r) + exp(-abs(q.y-(q.x-.42)*.9)*40.)*step(.42,q.x)*step(q.x,.66); core = v*.4; }
  else if(c<24){ float t = float(c-8)/16.*6.2831853; float y = (p.y+1.)*.5; vec2 lo = vec2(cos(t),sin(t))*.55; float n = fbm(vec2(p.x*1.7,y*2.1)+lo+vec2(9.)) ; float n2 = fbm(vec2(p.x*3.4,y*3.2-1.)+lo*1.8+vec2(31.));
    float w = .66*pow(max(y,.001),.30)*pow(max(1.-y,0.),.62); float d = abs(p.x+(n-.5)*.95*y)/max(w,.02) + (n2-.42)*1.75*(.25+y); v = smoothstep(1.02,.35,d)*smoothstep(0.,.12,y)*smoothstep(1.,.75,y); core = smoothstep(.62,.0,d)*smoothstep(.85,.05,y)*smoothstep(0.,.1,y); }
  else { float s = cell*3.7; float k = .55 + .30*vn(vec2(cos(a),sin(a))*1.9+s); v = smoothstep(k,k-.05,r); core = v*vn(p*2.5+s); }
  gl_FragColor = vec4(v*edge, core*edge, 0., 1.);
}`;

function bakeVolume(gfx) {
  const S = { low: 64, medium: 128, high: 160 }[gfx.q === undefined ? 'low' : gfx.q.sky[0] <= 1024 ? 'low' : gfx.q.sky[0] <= 2048 ? 'medium' : 'high'], r = gfx.renderer;
  const t = new THREE.WebGLRenderTarget(S * 8, S * 10, { count: 2, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const p = new FSPass(VOLUME, { cell: { value: 0 }, steps: { value: S > 64 ? 22 : 14 } }, { glslVersion: THREE.GLSL3 });
  for (const x of t.textures) x.generateMipmaps = false;
  for (let i = 0; i < 80; i++) { if (i === 79) for (const x of t.textures) x.generateMipmaps = true; t.viewport.set((i % 8) * S, (i / 8 | 0) * S, S, S); t.scissor.copy(t.viewport); t.scissorTest = true; p.u.cell.value = i; p.render(r, t); }
  r.setRenderTarget(null); return t;
}
function bakeShapes(gfx) {
  const S = 128, t = new THREE.WebGLRenderTarget(S * 8, S * 4, { depthBuffer: false, minFilter: THREE.LinearMipmapLinearFilter }), p = new FSPass(SHAPES, { cell: { value: 0 } });
  for (let i = 0; i < 32; i++) { t.texture.generateMipmaps = i === 31; t.viewport.set((i % 8) * S, (i / 8 | 0) * S, S, S); t.scissor.copy(t.viewport); t.scissorTest = true; p.u.cell.value = i; p.render(gfx.renderer, t); }
  gfx.renderer.setRenderTarget(null); return t;
}

// ---- shared shader light block --------------------------------------------
const LIT = /* glsl */`uniform vec3 uSun, uAmb;`;

// ---- particle layout -------------------------------------------------------
const F = 29, X = 0, Y = 1, Z = 2, VX = 3, VY = 4, VZ = 5, LIFE = 6, AGE = 7, S0 = 8, S1 = 9, ROT = 10, VR = 11, CR = 12, CG = 13, CB = 14, AL = 15, EM = 16, TY = 17, F0 = 18, F1 = 19, ST = 20, AD = 21, DR = 22, GR = 23, GY = 24, FI = 25, OR = 26, UN = 27, BO = 28;
const VOL = 0, SHP = 1; // atlas
const IS = 20, GLOWS = 128;

const P_VS = /* glsl */`
attribute vec4 a0, a1, a2, a3, a4; varying vec2 vU, vC0, vC1; varying float vMix, vTy, vG, vNear, vAdd, vEm, vUn, vSd; varying vec4 vCol, vFog; varying vec3 vL;
${ATMO_GLSL}
void main(){
  vec2 q = position.xy; vU = q*.5+.5; float ty = a3.y; vec2 grid = ty < .5 ? vec2(8.,10.) : vec2(8.,4.);
  float f = a3.x, f0 = floor(f), f1; if(ty < .5) f1 = f0 < 63.5 ? min(f0+1., 63.) : f0; else f1 = (f0 > 7.5 && f0 < 23.5) ? 8.+mod(f0-7., 16.) : f0;
  vMix = fract(f); vec2 pad = vU*.984+.008; vC0 = (vec2(mod(f0,8.), floor(f0/8.)) + pad)/grid; vC1 = (vec2(mod(f1,8.), floor(f1/8.)) + pad)/grid;
  vec3 c = a0.xyz, V = cameraPosition - c; float D = length(V); V /= max(D,1e-3); vec3 rt, up; float sx = a0.w, sy = a0.w;
  float sp = length(a1.xyz);
  if(a1.w > 0. && sp > .01){ up = a1.xyz/sp; rt = cross(up, V); float l = length(rt); rt = l > .001 ? rt/l : vec3(1,0,0); sy = max(a0.w*.5, sp*a1.w)*mix(.25,1.,smoothstep(0.,.5,l)); 
    if(ty > .5 && f0 > 2.5 && f0 < 3.5){ c += up*sy; } sx = min(sx, sx); }
  else { rt = vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); up = vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); float s = sin(a3.z), k = cos(a3.z); vec3 r2 = rt*k + up*s; up = up*k - rt*s; rt = r2; }
  vec3 w = c + rt*q.x*sx + up*q.y*sy; vL = vec3(dot(atmo[0].xyz, rt), dot(atmo[0].xyz, up), dot(atmo[0].xyz, V));
  vG = (w.y - a4.x)/max(a0.w*.55, .05); vNear = smoothstep(a0.w*.25, a0.w*1.1 + .6, D); if(ty > .5) vNear = smoothstep(.2,1.2,D);
  vCol = a2; vEm = a3.w; vTy = ty; vAdd = a4.y; vUn = a4.z; vSd = a4.w; vFog = atmoFog(c); gl_Position = projectionMatrix*viewMatrix*vec4(w,1.);
}`;
const P_FS = /* glsl */`
varying vec2 vU, vC0, vC1; varying float vMix, vTy, vG, vNear, vAdd, vEm, vUn, vSd; varying vec4 vCol, vFog; varying vec3 vL;
uniform sampler2D tA, tB, tS, tN; ${LIT}
vec3 fireRamp(float e){ return mix(mix(vec3(.55,.035,.004), vec3(1.,.25,.028), smoothstep(.05,.42,e)), vec3(1.,.78,.40), smoothstep(.38,1.,e))*(.5*e + 5.*e*e + 13.*e*e*e*e); }
void main(){
  vec4 o; float g = smoothstep(0.,1.,vG)*vNear;
  if(vTy < .5){
    vec4 A = mix(texture2D(tA,vC0), texture2D(tA,vC1), vMix), B = mix(texture2D(tB,vC0), texture2D(tB,vC1), vMix);
    float dn = texture2D(tN, vU*.42+vSd).g*.6 + texture2D(tN, vU*1.1+vSd*1.7).b*.4; float er = mix(1., smoothstep(.12,.62, dn + A.g*.55 - .12), .6);
    float al = A.g*vCol.a*g*er; if(al < .003 && A.r < .02) discard;
    vec3 p = max(vL,0.), n = max(-vL,0.); p *= p; n *= n; float L = p.x*A.b + n.x*A.a + p.y*B.r + n.y*B.g + p.z*B.b + n.z*B.a*1.5; float k = vCol.a*g*er;
    float sky = (B.r*.62 + (A.b+A.a+B.b)*.13 + B.g*.06);
    vec3 lit = vCol.rgb*(uSun*L*1.05 + uAmb*sky)*k; float e = A.r*A.r;
    vec3 em = fireRamp(e)*vEm*g*min(1.,vCol.a*1.4) + vec3(1.,.30,.06)*vUn*(B.g*.8+B.b*.35)*k;
    o = vec4(mix(lit, vFog.rgb*al, vFog.a) + em*(1.-vFog.a*.6), al*(1.-vAdd));
  } else {
    vec2 s = mix(texture2D(tS,vC0).rg, texture2D(tS,vC1).rg, vMix); float g2 = mix(1., g, step(.0,vUn))*vNear;
    vec3 c = vCol.rgb*s.r + mix(vCol.rgb, vec3(dot(vCol.rgb,vec3(.34))), .62)*s.g*1.6; float al = s.r*vCol.a;
    if(vEm > 0.) o = vec4(c*vEm*vCol.a*g2*(1.-vFog.a*.7), al*g2*(1.-vAdd)*.6);
    else { vec3 lit = vCol.rgb*(uSun*(.35+.5*abs(vL.z))+uAmb)*(s.r+s.g*2.2)*vCol.a; o = vec4(mix(lit,vFog.rgb*al,vFog.a), al)*g2; }
  }
  if(max(o.a, max(o.r,max(o.g,o.b))) < .002) discard; gl_FragColor = o;
}`;

export class Fx {
  constructor(G, noise) {
    this.G = G; this.gfx = G.gfx; this.scene = G.scene || G.gfx.scene; this.noise = noise;
    this.cap = this.gfx.q.particles; this.n = 0; this.d = new Float32Array(this.cap * F); this.time = 0; this.glowN = 0; this.gl = new Float32Array(GLOWS * 8);
    this.uSun = { value: new THREE.Vector3(1, 1, 1) }; this.uAmb = { value: new THREE.Vector3(.3, .3, .3) }; this.uT = { value: 0 };
    this.vol = bakeVolume(this.gfx); this.shp = bakeShapes(this.gfx);
    this.root = new THREE.Group(); this.root.name = 'fx'; this.scene.add(this.root);
    this.#particles(); this.#decals(); this.#skids(); this.#shards(); this.#bolts(); this.#rings(); this.#twisters();
    this.columns = []; for (let i = 0; i < 10; i++) this.columns.push({ on: false, x: 0, y: 0, z: 0, t: 0, life: 1, size: 1, acc: 0 });
    this.fl = 0;
  }
  ground(x, z) { const w = this.G.world; return w && w.ground ? w.ground(x, z) : 0; }
  #mat(o) { return new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false, ...o }); }

  // ---- particles ----
  #particles() {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const N = this.cap + GLOWS; this.ib = new THREE.InstancedInterleavedBuffer(new Float32Array(N * IS), IS); this.ib.setUsage(THREE.DynamicDrawUsage);
    for (let i = 0; i < 5; i++) g.setAttribute('a' + i, new THREE.InterleavedBufferAttribute(this.ib, 4, i * 4)); g.instanceCount = 0;
    const m = this.#mat({ vertexShader: P_VS, fragmentShader: P_FS, uniforms: { atmo: { value: atmo }, tA: { value: this.vol.textures[0] }, tB: { value: this.vol.textures[1] }, tS: { value: this.shp.texture }, tN: { value: this.noise }, uSun: this.uSun, uAmb: this.uAmb } });
    this.pm = new THREE.Mesh(g, m); this.pm.frustumCulled = false; this.pm.renderOrder = 50; this.root.add(this.pm); this.keys = new Float64Array(this.cap);
  }
  // returns the offset of a fresh particle with neutral defaults
  #new(x, y, z, vx, vy, vz, life, s0, s1) {
    let i = this.n; if (i >= this.cap) i = Math.floor(R01() * this.cap); else this.n++;
    const d = this.d, o = i * F; d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = vx; d[o + 4] = vy; d[o + 5] = vz; d[o + 6] = life; d[o + 7] = 0; d[o + 8] = s0; d[o + 9] = s1; d[o + 10] = R01() * TAU; d[o + 11] = sr(.6);
    d[o + 12] = d[o + 13] = d[o + 14] = 1; d[o + 15] = 1; d[o + 16] = 0; d[o + 17] = VOL; d[o + 18] = 64; d[o + 19] = 0; d[o + 20] = 0; d[o + 21] = 0; d[o + 22] = 1; d[o + 23] = 0; d[o + 24] = -1e4; d[o + 25] = .08; d[o + 26] = -1; d[o + 27] = 0; d[o + 28] = 0; return o;
  }
  #rgb(o, r, g, b, a) { const d = this.d; d[o + CR] = r; d[o + CG] = g; d[o + CB] = b; d[o + AL] = a; }
  #fireball(x, y, z, vx, vy, vz, life, s0, s1, em, gy) { const o = this.#new(x, y, z, vx, vy, vz, life, s0, s1), d = this.d; this.#rgb(o, .075, .07, .068, 1); d[o + EM] = em; d[o + F0] = 0; d[o + F1] = 62.9; d[o + DR] = 2.2; d[o + GR] = 1.6; d[o + GY] = gy; d[o + FI] = .01; return o; }
  #puff(x, y, z, vx, vy, vz, life, s0, s1, r, g, b, a, gy, dust) { const o = this.#new(x, y, z, vx, vy, vz, life, s0, s1), d = this.d; this.#rgb(o, r, g, b, a); d[o + F0] = (dust ? 72 : 64) + Math.floor(R01() * 8); d[o + GY] = gy; d[o + DR] = 1.3; return o; }
  #shape(cell, x, y, z, vx, vy, vz, life, s0, s1, r, g, b, em) { const o = this.#new(x, y, z, vx, vy, vz, life, s0, s1), d = this.d; d[o + TY] = SHP; d[o + F0] = cell; this.#rgb(o, r, g, b, 1); d[o + EM] = em; d[o + AD] = 1; d[o + FI] = 0; d[o + UN] = -1; return o; }
  #sparkP(x, y, z, vx, vy, vz, life, s, em, bounce = 1) { const o = this.#shape(1, x, y, z, vx, vy, vz, life, s, s * .4, 1, .52, .17, em), d = this.d; d[o + ST] = .022; d[o + DR] = .7; d[o + GR] = -13; d[o + BO] = bounce; return o; }

  #step(dt) {
    const d = this.d, T = this.tw; let n = this.n;
    for (let i = 0; i < n; i++) {
      const o = i * F; let a = d[o + AGE] += dt;
      if (a >= d[o + LIFE]) { n--; if (i < n) d.copyWithin(o, n * F, n * F + F); i--; continue; }
      const k = Math.exp(-d[o + DR] * dt);
      if (d[o + OR] >= 0) { // caught in a twister
        const t = T[d[o + OR] | 0], dx = d[o] - t.x + t.dx, dz = d[o + 2] - t.z + t.dz, h = clamp((d[o + 1] - t.y) / t.h, 0, 1), rad = Math.hypot(dx, dz) + .01, want = t.prof(h) * (.9 + .35 * d[o + UN]), w = 15 / (1.6 + rad * .42) * dt, c = Math.cos(w), s = Math.sin(w), f = 1 + (want / rad - 1) * Math.min(1, dt * 1.7);
        d[o] = t.x + (dx * c + dz * s) * f; d[o + 2] = t.z + (dz * c - dx * s) * f; d[o + 1] += d[o + 4] * dt; d[o + VX] = (dz) * 9 / rad; d[o + VZ] = (-dx) * 9 / rad; d[o + ROT] += d[o + VR] * dt; continue;
      }
      d[o + 3] = d[o + 3] * k; d[o + 5] = d[o + 5] * k; d[o + 4] = d[o + 4] * k + d[o + GR] * dt;
      d[o] += d[o + 3] * dt; d[o + 1] += d[o + 4] * dt; d[o + 2] += d[o + 5] * dt; d[o + ROT] += d[o + VR] * dt;
      if (d[o + BO] > 0 && d[o + 4] < 0 && d[o + 1] < d[o + GY] + .04) { d[o + 1] = d[o + GY] + .04; d[o + 4] *= -.42; d[o + 3] *= .6; d[o + 5] *= .6; }
    }
    this.n = n;
  }
  #upload() {
    const d = this.d, B = this.ib.array, n = this.n, K = this.keys, c = this.G.camera || this.gfx.camera, e = c.matrixWorld.elements, cx = c.position.x, cy = c.position.y, cz = c.position.z, fx = -e[8], fy = -e[9], fz = -e[10];
    // far to near, packed as depth * 4096 + index so the numeric typed sort does the work
    for (let i = 0; i < n; i++) { const o = i * F, z = clamp((d[o] - cx) * fx + (d[o + 1] - cy) * fy + (d[o + 2] - cz) * fz + (d[o + TY] ? -.6 : 0), -50, 1500); K[i] = Math.floor((1500 - z) * 64) * 4096 + i; }
    const S = K.subarray(0, n); S.sort(); let w = 0;
    for (let j = 0; j < n; j++) {
      const o = (S[j] % 4096) * F, t = d[o + AGE] / d[o + LIFE], fi = d[o + FI], shp = d[o + TY];
      let a = fi > 0 ? Math.min(1, t / fi) : 1; const anim = d[o + F1] > 0 && !shp; if (!anim) a *= shp ? 1 - t * t : 1 - smooth(.35, 1, t); else a *= 1 - smooth(.8, 1, t);
      const g = 1 - (1 - t) * (1 - t); let f = d[o + F0]; if (d[o + F1] > 0) f = shp ? 8 + (f - 8 + d[o + AGE] * d[o + F1]) % 16 : f + Math.pow(t, 1.15) * d[o + F1];
      B[w] = d[o]; B[w + 1] = d[o + 1]; B[w + 2] = d[o + 2]; B[w + 3] = d[o + S0] + (d[o + S1] - d[o + S0]) * g; B[w + 4] = d[o + 3]; B[w + 5] = d[o + 4]; B[w + 6] = d[o + 5]; B[w + 7] = d[o + ST];
      B[w + 8] = d[o + CR]; B[w + 9] = d[o + CG]; B[w + 10] = d[o + CB]; B[w + 11] = d[o + AL] * a; B[w + 12] = f; B[w + 13] = shp; B[w + 14] = d[o + ROT]; B[w + 15] = d[o + EM]; B[w + 16] = d[o + GY]; B[w + 17] = d[o + AD]; B[w + 18] = shp ? -1 : (d[o + OR] >= 0 ? 0 : d[o + UN] * Math.max(0, 1 - t * 2.8) * 1.1); B[w + 19] = (o / F * .137) % 1; w += IS;
    }
    const G = this.gl; for (let i = 0; i < this.glowN; i++) { const o = i * 8; B[w] = G[o]; B[w + 1] = G[o + 1]; B[w + 2] = G[o + 2]; B[w + 3] = G[o + 6]; B[w + 4] = B[w + 5] = B[w + 6] = B[w + 7] = 0; B[w + 8] = G[o + 3]; B[w + 9] = G[o + 4]; B[w + 10] = G[o + 5]; B[w + 11] = 1; B[w + 12] = 0; B[w + 13] = 1; B[w + 14] = 0; B[w + 15] = G[o + 7]; B[w + 16] = -1e4; B[w + 17] = 1; B[w + 18] = -1; B[w + 19] = 0; w += IS; }
    this.pm.geometry.instanceCount = w / IS; this.glowN = 0; this.ib.clearUpdateRanges(); this.ib.addUpdateRange(0, w); this.ib.needsUpdate = true; this.pm.visible = w > 0;
  }

  // ---- decals: small grids draped over the ground ----
  #decals() {
    const N = this.dN = 72, C = 7, V = C * C, g = new THREE.BufferGeometry(), id = []; this.dC = C; this.dI = 0;
    for (let i = 0; i < N; i++) for (let y = 0; y < C - 1; y++) for (let x = 0; x < C - 1; x++) { const a = i * V + y * C + x; id.push(a, a + C, a + 1, a + 1, a + C, a + C + 1); }
    for (const [k, s] of [['position', 3], ['aU', 2], ['aD', 4]]) { const b = new THREE.BufferAttribute(new Float32Array(N * V * s), s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); } g.setIndex(id);
    const m = this.#mat({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { atmo: { value: atmo }, tN: { value: this.noise }, uSun: this.uSun, uAmb: this.uAmb, uT: this.uT },
      vertexShader: `attribute vec2 aU; attribute vec4 aD; varying vec2 vU; varying vec4 vD, vFog; ${ATMO_GLSL} void main(){ vU=aU; vD=aD; vFog=atmoFog(position); gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec2 vU; varying vec4 vD, vFog; uniform sampler2D tN; uniform float uT; ${LIT}
        void main(){ float age = uT-vD.x; if(vD.x < .001 || age > vD.w) discard; float r = length(vU), a = atan(vU.y,vU.x); vec4 n = texture2D(tN, vU*.32+vD.z), m = texture2D(tN, vU*.95+vD.z*2.3); float ray = texture2D(tN, vec2(a*.95493, vD.z*3.+r*.05)).a;
          float fade = smoothstep(0.,.06,age)*(1.-smoothstep(vD.w*.7,vD.w,age)); float e = r + (n.g-.5)*.42 + (m.g-.5)*.2;
          float s = smoothstep(.92,.16,e)*.86 + smoothstep(1.,.35,r+ (.5-ray)*.9)*.34*smoothstep(1.,.8,r); s = clamp(s,0.,.94)*smoothstep(1.,.82,r); vec3 c = vec3(.020,.017,.015)*(uSun*.25+uAmb); float al = s;
          float ember = smoothstep(.62,.80,m.g*.6+n.r*.5)*smoothstep(.55,.1,e)*exp(-age*.75); vec3 em = vec3(3.6,.62,.07)*ember*3.;
          if(vD.y > .5){ float rim = smoothstep(.16,.0,abs(e-.62)); float lip = clamp(.55+.45*dot(normalize(vU+1e-4), -normalize(atmoX.xz+1e-4)),0.,1.); vec3 dirt = vec3(.30,.205,.13)*(.6+.8*m.b)*(uSun*.30*(.35+lip)+uAmb*.8); float dk = smoothstep(.60,.25,e); c = mix(mix(c,dirt,rim*.8), dirt*.10, dk*.8); al = max(al, rim*.8*smoothstep(1.,.85,r)); em *= .6; }
          al *= fade; gl_FragColor = vec4(mix(c,vFog.rgb,vFog.a)*al + em*fade*(1.-vFog.a), al); }`.replace('uniform float uT;', 'uniform float uT; uniform vec4 atmo[4];\n#define atmoX atmo[0]\n') });
    this.dm = new THREE.Mesh(g, m); this.dm.frustumCulled = false; this.dm.renderOrder = 2; this.root.add(this.dm);
  }
  decal(pos, normal, size = 2, kind = 'scorch') {
    const C = this.dC, V = C * C, i = this.dI; this.dI = (i + 1) % this.dN; const g = this.dm.geometry, P = g.attributes.position, U = g.attributes.aU, D = g.attributes.aD;
    const gy = this.ground(pos.x, pos.z), onG = Math.abs(pos.y - gy) < 1.4 && (!normal || normal.y > .6), a = R01() * TAU, c = Math.cos(a), s = Math.sin(a), sd = R01() * 7 + .1, life = kind === 'crater' ? 60 : 42;
    _n.copy(normal || UP).normalize(); _a.set(Math.abs(_n.y) > .9 ? 1 : 0, Math.abs(_n.y) > .9 ? 0 : 1, 0).cross(_n).normalize(); _b.crossVectors(_n, _a);
    for (let y = 0; y < C; y++) for (let x = 0; x < C; x++) { const u = x / (C - 1) * 2 - 1, v = y / (C - 1) * 2 - 1, k = i * V + y * C + x, p = (u * c - v * s) * size, q = (u * s + v * c) * size;
      if (onG) { const wx = pos.x + p, wz = pos.z - q; P.setXYZ(k, wx, this.ground(wx, wz) + .035, wz); } else P.setXYZ(k, pos.x + _a.x * p + _b.x * q + _n.x * .03, pos.y + _a.y * p + _b.y * q + _n.y * .03, pos.z + _a.z * p + _b.z * q + _n.z * .03);
      U.setXY(k, u, v); D.setXYZW(k, this.time + .01, kind === 'crater' ? 1 : 0, sd, life); }
    for (const t of [P, U, D]) { t.addUpdateRange(i * V * t.itemSize, V * t.itemSize); t.needsUpdate = true; }
  }

  // ---- skid ribbons ----
  #skids() {
    const N = this.sN = this.cap > 1000 ? 3000 : 1400, g = new THREE.BufferGeometry(), id = new Uint32Array(N * 6); this.sI = 0; this.sk = new Map();
    for (let i = 0; i < N; i++) { const a = i * 4; id.set([a, a + 1, a + 2, a + 2, a + 1, a + 3], i * 6); }
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 12), 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aD', new THREE.BufferAttribute(new Float32Array(N * 16), 4).setUsage(THREE.DynamicDrawUsage)); g.setIndex(new THREE.BufferAttribute(id, 1));
    const m = this.#mat({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, uniforms: { atmo: { value: atmo }, tN: { value: this.noise }, uSun: this.uSun, uAmb: this.uAmb, uT: this.uT },
      vertexShader: `attribute vec4 aD; varying vec4 vD, vFog; varying vec3 vW; ${ATMO_GLSL} void main(){ vD=aD; vW=position; vFog=atmoFog(position); gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec4 vD, vFog; varying vec3 vW; uniform sampler2D tN; uniform float uT; ${LIT} void main(){ float age=uT-vD.z; if(vD.z<.001||age>24.) discard; float e=smoothstep(1.,.55,abs(vD.x)); float tr=.72+.28*smoothstep(-.2,.5,sin(vD.w*21.+vD.x*3.)); float n=texture2D(tN,vW.xz*.6).b*.6+texture2D(tN,vW.xz*.13).g*.5; float a=vD.y*e*tr*smoothstep(.15,.6,n)*(1.-smoothstep(12.,24.,age))*.8; vec3 c=vec3(.028,.024,.021)*(uSun*.3+uAmb); gl_FragColor=vec4(mix(c,vFog.rgb,vFog.a)*a,a); }` });
    this.sm = new THREE.Mesh(g, m); this.sm.frustumCulled = false; this.sm.renderOrder = 1; this.root.add(this.sm);
  }
  skid(key, pos, normal, width = .3, alpha = 1) {
    let s = this.sk.get(key); if (!s) this.sk.set(key, s = { on: false, x: 0, y: 0, z: 0, lx: 0, ly: 0, lz: 0, rx: 0, ry: 0, rz: 0, a: 0, u: 0, t: 0 });
    if (alpha <= .01) { s.on = false; return; }
    if (!s.on || this.time - s.t > .25) { s.on = true; s.x = pos.x; s.y = pos.y; s.z = pos.z; s.a = 0; s.fresh = true; s.t = this.time; return; }
    const dx = pos.x - s.x, dy = pos.y - s.y, dz = pos.z - s.z, L = Math.sqrt(dx * dx + dy * dy + dz * dz); s.t = this.time; if (L < .28) return; if (L > 5) { s.on = false; return; }
    _n.copy(normal || UP); _a.set(dx / L, dy / L, dz / L).cross(_n).normalize().multiplyScalar(width / 2); const lift = .03;
    const lx = pos.x + _a.x + _n.x * lift, ly = pos.y + _a.y + _n.y * lift, lz = pos.z + _a.z + _n.z * lift, rx = pos.x - _a.x + _n.x * lift, ry = pos.y - _a.y + _n.y * lift, rz = pos.z - _a.z + _n.z * lift;
    if (s.fresh) { s.fresh = false; s.lx = s.x + _a.x + _n.x * lift; s.ly = s.y + _a.y + _n.y * lift; s.lz = s.z + _a.z + _n.z * lift; s.rx = s.x - _a.x + _n.x * lift; s.ry = s.y - _a.y + _n.y * lift; s.rz = s.z - _a.z + _n.z * lift; }
    const i = this.sI; this.sI = (i + 1) % this.sN; const P = this.sm.geometry.attributes.position, D = this.sm.geometry.attributes.aD, p = P.array, q = D.array, o = i * 12, w = i * 16, t = this.time, al = Math.min(1, alpha), u = s.u + L;
    p[o] = s.lx; p[o + 1] = s.ly; p[o + 2] = s.lz; p[o + 3] = s.rx; p[o + 4] = s.ry; p[o + 5] = s.rz; p[o + 6] = lx; p[o + 7] = ly; p[o + 8] = lz; p[o + 9] = rx; p[o + 10] = ry; p[o + 11] = rz;
    for (let k = 0; k < 4; k++) { q[w + k * 4] = k & 1 ? 1 : -1; q[w + k * 4 + 1] = k < 2 ? s.a : al; q[w + k * 4 + 2] = t; q[w + k * 4 + 3] = k < 2 ? s.u : u; }
    P.addUpdateRange(o, 12); D.addUpdateRange(w, 16); P.needsUpdate = D.needsUpdate = true;
    s.x = pos.x; s.y = pos.y; s.z = pos.z; s.lx = lx; s.ly = ly; s.lz = lz; s.rx = rx; s.ry = ry; s.rz = rz; s.a = al; s.u = u;
  }

  // ---- tumbling shards ----
  #shards() {
    const N = this.hN = this.cap > 1000 ? 150 : 80, R = rng(3), g = new THREE.BoxGeometry(1, .09, .72, 3, 1, 2).toNonIndexed(), p = g.attributes.position;
    const J = {}; for (let i = 0; i < p.count; i++) { const k = `${p.getX(i).toFixed(2)}${p.getZ(i).toFixed(2)}`; const j = J[k] ||= [R.range(-.17, .17), R.range(-.2, .2), R.range(-.17, .17)]; p.setXYZ(i, p.getX(i) + j[0], p.getY(i) + j[1], p.getZ(i) + j[2]); } g.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ roughness: .55, metalness: .55, side: THREE.DoubleSide }); this.hm = new THREE.InstancedMesh(g, m, N); this.hm.frustumCulled = false; this.hm.receiveShadow = true; this.hm.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.hm.setColorAt(0, _col.set(0xffffff)); this.hm.count = 0;
    this.gfx.dynCasters.add(this.hm); this.root.add(this.hm); this.h = []; for (let i = 0; i < N; i++) this.h.push({ on: false, p: new THREE.Vector3(), v: new THREE.Vector3(), q: new THREE.Quaternion(), ax: new THREE.Vector3(1, 0, 0), w: 0, s: 1, sx: 1, t: 0, life: 1, smoke: 0, c: new THREE.Color(), rest: false }); this.hI = 0;
  }
  debris(pos, vel, n = 8, color = 0x555555, smoky = 0, size = 1) {
    _col.set(color); for (let i = 0; i < n; i++) {
      const h = this.h[this.hI]; this.hI = (this.hI + 1) % this.hN; h.on = true; h.rest = false; h.p.set(pos.x + sr(.5), pos.y + rr(0, .6), pos.z + sr(.5)); h.v.set(sr(7), rr(4, 12), sr(7)); if (vel) h.v.add(vel);
      h.ax.set(sr(1), sr(1), sr(1)).normalize(); h.w = rr(6, 20); h.q.setFromAxisAngle(h.ax, R01() * TAU); h.s = rr(.16, .5) * size; h.sx = rr(.5, 1.7); h.t = 0; h.life = rr(3, 6); h.smoke = R01() < smoky ? 1 : 0; const k = rr(.45, 1.25); h.c.copy(_col).multiplyScalar(k);
    }
  }
  #shardStep(dt) {
    let n = 0; for (const h of this.h) {
      if (!h.on) continue; h.t += dt; if (h.t > h.life) { h.on = false; continue; }
      if (!h.rest) {
        h.v.y -= 19 * dt; h.p.addScaledVector(h.v, dt); _q.setFromAxisAngle(h.ax, h.w * dt); h.q.premultiply(_q); const gy = this.ground(h.p.x, h.p.z) + h.s * .12;
        if (h.p.y < gy) { h.p.y = gy; const hard = Math.abs(h.v.y); h.v.y = hard * .36; h.v.x *= .62; h.v.z *= .62; h.w *= .6; if (hard < 1.6) { h.rest = true; _a.set(0, 1, 0).applyQuaternion(h.q); _q.setFromUnitVectors(_a, UP); h.q.premultiply(_q); } }
        if (h.smoke && h.t < 1.5 && R01() < dt * 38) { const k = 1 - h.t / 1.5, o = this.#puff(h.p.x, h.p.y, h.p.z, h.v.x * .1, h.v.y * .1 + .4, h.v.z * .1, rr(.7, 1.3), .16 * k + .1, .75, .09, .085, .08, .55 * k, -1e4); this.d[o + UN] = .9 * k; if (R01() < .7) this.#shape(8 + R01() * 15, h.p.x, h.p.y, h.p.z, h.v.x * .3, h.v.y * .3, h.v.z * .3, .22, .34 * k + .1, .1, 1, .42, .1, 5 * k); }
      }
      const f = h.s * (1 - smooth(h.life - .7, h.life, h.t)); _m.compose(h.p, h.q, _s.set(f * h.sx, f, f)); this.hm.setMatrixAt(n, _m); this.hm.setColorAt(n, h.c); n++;
    }
    this.hm.count = n; if (n) { this.hm.instanceMatrix.needsUpdate = true; this.hm.instanceColor.needsUpdate = true; }
  }

  // ---- lightning ----
  #bolts() {
    const B = this.bN = 12, S = this.bS = 26, BR = 4, BS = 7, segs = B * (S + BR * BS), g = new THREE.BufferGeometry(); this.bBR = BR; this.bBS = BS; const id = new Uint32Array(segs * 6); for (let i = 0; i < segs; i++) { const a = i * 4; id.set([a, a + 1, a + 2, a + 2, a + 1, a + 3], i * 6); }
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(segs * 12), 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aT', new THREE.BufferAttribute(new Float32Array(segs * 12), 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aS', new THREE.BufferAttribute(new Float32Array(segs * 12), 3).setUsage(THREE.DynamicDrawUsage)); g.setIndex(new THREE.BufferAttribute(id, 1)); g.setDrawRange(0, 0);
    this.bm = new THREE.Mesh(g, this.#mat({ side: THREE.DoubleSide, uniforms: {}, vertexShader: `attribute vec3 aT, aS; varying vec2 v; void main(){ vec3 s = normalize(cross(aT, cameraPosition-position)+1e-5); float D=length(cameraPosition-position); v=vec2(aS.x,aS.z); gl_Position=projectionMatrix*viewMatrix*vec4(position+s*aS.x*(aS.y+D*.0035*aS.y),1.); }`, fragmentShader: `varying vec2 v; void main(){ float x=v.x*v.x; vec3 c=vec3(.75,.88,1.)*17.*exp(-x*70.)+vec3(.16,.40,1.)*2.6*exp(-x*7.)*(1.-x); gl_FragColor=vec4(c*v.y,0.); }` }));
    this.bm.frustumCulled = false; this.bm.renderOrder = 60; this.root.add(this.bm); this.b = []; const mk = n => { const a = []; for (let i = 0; i < n; i++) a.push(new THREE.Vector3()); return a; };
    for (let i = 0; i < B; i++) this.b.push({ on: false, a: new THREE.Vector3(), b: new THREE.Vector3(), t: 0, life: 1, j: 0, p: mk(S + 1), br: Array.from({ length: BR }, () => mk(BS + 1)) }); this.bI = 0;
  }
  lightning(a, b, life = .18) {
    const l = this.b[this.bI]; this.bI = (this.bI + 1) % this.bN; l.on = true; l.a.copy(a); l.b.copy(b); l.t = 0; l.life = life; l.j = 0; this.gfx.flash(b, 0x7fa8ff, 420, life + .1);
    this.#shape(2, b.x, b.y, b.z, 0, 0, 0, life + .06, 1.7, .6, .45, .65, 1, 9); this.#shape(0, a.x, a.y, a.z, 0, 0, 0, life + .06, 1.4, .9, .35, .55, 1, 5); for (let i = 0; i < 9; i++) { const o = this.#sparkP(b.x, b.y, b.z, sr(9), rr(1, 9), sr(9), rr(.2, .5), .06, 9); this.#rgb(o, .5, .72, 1, 1); this.d[o + GY] = this.ground(b.x, b.z); }
  }
  #jag(P, a, b, amp) { // midpoint-ish jitter that vanishes at both ends
    const n = P.length - 1; _d.subVectors(b, a); const L = _d.length(); _d.normalize(); _a.set(Math.abs(_d.y) > .9 ? 1 : 0, Math.abs(_d.y) > .9 ? 0 : 1, 0).cross(_d).normalize(); _b.crossVectors(_d, _a); let u = 0, v = 0; const f1 = sr(1), f2 = sr(1);
    for (let i = 0; i <= n; i++) { const t = i / n, w = Math.sin(t * Math.PI) ** .6; u = u * .72 + sr(1); v = v * .72 + sr(1); const k = L * amp * w; P[i].copy(a).lerp(b, t).addScaledVector(_a, (u + f1 * 1.4) * k).addScaledVector(_b, (v + f2 * 1.4) * k); }
  }
  #boltStep(dt) {
    const g = this.bm.geometry, P = g.attributes.position.array, T = g.attributes.aT.array, S = g.attributes.aS.array; let q = 0;
    const strip = (p, w, br) => { for (let i = 0; i < p.length - 1; i++) { const a = p[i], b = p[i + 1], pa = p[i ? i - 1 : 0], pb = p[Math.min(p.length - 1, i + 2)], o = q * 12; for (let k = 0; k < 4; k++) { const e = k < 2 ? a : b, t0 = k < 2 ? pa : a, t1 = k < 2 ? b : pb, j = o + k * 3; P[j] = e.x; P[j + 1] = e.y; P[j + 2] = e.z; T[j] = t1.x - t0.x; T[j + 1] = t1.y - t0.y; T[j + 2] = t1.z - t0.z; S[j] = k & 1 ? 1 : -1; S[j + 1] = w; S[j + 2] = br; } q++; } };
    for (const l of this.b) {
      if (!l.on) continue; l.t += dt; if (l.t > l.life) { l.on = false; continue; } l.j -= dt;
      if (l.j <= 0) { l.j = .045; this.#jag(l.p, l.a, l.b, .030); const L = l.a.distanceTo(l.b); for (const b of l.br) { const s = l.p[1 + Math.floor(R01() * (this.bS - 3))]; _c.set(sr(1), sr(1), sr(1)).multiplyScalar(L * .16).addScaledVector(_d, L * .14).add(s); const e = _c.clone(); this.#jag(b, s, e, .06); } }
      const k = (1 - l.t / l.life) ** .5 * rr(.65, 1.15); strip(l.p, .34, k); for (const b of l.br) strip(b, .15, k * .5);
    }
    g.setDrawRange(0, q * 6); this.bm.visible = q > 0; if (q) for (const n of ['position', 'aT', 'aS']) { const a = g.attributes[n]; a.clearUpdateRanges(); a.addUpdateRange(0, q * 12); a.needsUpdate = true; }
  }

  // ---- ground shock rings ----
  #rings() {
    const S = this.rS = 72, id = []; for (let i = 0; i < S; i++) for (let j = 0; j < 3; j++) { const a = i * 4 + j, b = (i + 1) * 4 + j; id.push(a, b, a + 1, a + 1, b, b + 1); } this.r = [];
    for (let k = 0; k < 6; k++) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((S + 1) * 12), 3).setUsage(THREE.DynamicDrawUsage)); const u = new Float32Array((S + 1) * 8); for (let i = 0; i <= S; i++) for (let j = 0; j < 4; j++) { u[(i * 4 + j) * 2] = i / S; u[(i * 4 + j) * 2 + 1] = [0, .72, .9, 1][j]; } g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setIndex(id);
      const m = this.#mat({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { c: { value: new THREE.Color() }, k: { value: 0 }, tN: { value: this.noise }, uT: this.uT }, vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: `varying vec2 vU; uniform vec3 c; uniform float k,uT; uniform sampler2D tN; void main(){ float n=texture2D(tN,vec2(vU.x*4.,vU.y*.3-uT*.4)).g*.6+texture2D(tN,vec2(vU.x*9.,vU.y*.5)).a*.5; float y=vU.y; float b=exp(-pow((y-.86)/.055,2.))*2.2+smoothstep(.0,.86,y)*smoothstep(1.,.86,y)*n*.8; gl_FragColor=vec4((c+vec3(.25)*exp(-pow((y-.86)/.03,2.)))*b*k*3.2,b*k*.12); }` });
      const mesh = new THREE.Mesh(g, m); mesh.visible = false; mesh.frustumCulled = false; mesh.renderOrder = 4; this.root.add(mesh); this.r.push({ mesh, on: false, x: 0, y: 0, z: 0, R: 1, t: 0, life: 1 });
    } this.rI = 0;
  }
  ring(pos, radius = 10, color = 0xffc080, life = .6) {
    const r = this.r[this.rI]; this.rI = (this.rI + 1) % this.r.length; r.on = true; r.x = pos.x; r.y = pos.y; r.z = pos.z; r.R = radius; r.t = 0; r.life = life; r.mesh.material.uniforms.c.value.set(color);
    const n = 14, gy = this.ground(pos.x, pos.z); if (pos.y - gy < 3) for (let i = 0; i < n; i++) { const a = i / n * TAU + sr(.2), v = radius / life * .75, o = this.#puff(pos.x + Math.cos(a), gy + .4, pos.z + Math.sin(a), Math.cos(a) * v * 1.4, rr(.3, 1.4), Math.sin(a) * v * 1.4, rr(.8, 1.5), .5, rr(1.6, 2.8), .52, .44, .345, .4, gy, true); this.d[o + DR] = 2.4; }
  }
  #ringStep(dt) {
    for (const r of this.r) {
      if (!r.on) continue; r.t += dt; const t = r.t / r.life; if (t >= 1) { r.on = false; r.mesh.visible = false; continue; } r.mesh.visible = true; const g = 1 - (1 - t) ** 2.4, out = r.R * g, w = Math.max(.3, r.R * .34 * (1 - t * .5)), P = r.mesh.geometry.attributes.position, A = P.array, S = this.rS;
      for (let i = 0; i < S; i += 2) { const a = i / S * TAU, c = Math.cos(a), s = Math.sin(a), x = r.x + c * out, z = r.z + s * out, y = Math.max(this.ground(x, z), r.y - 1.2); for (let j = 0; j < 4; j++) { const q = Math.max(0, out - w * [1, .28, .1, 0][j]), o = (i * 4 + j) * 3; A[o] = r.x + c * q; A[o + 1] = y + [.06, .1, .55 * (1 - t) + .08, .08][j]; A[o + 2] = r.z + s * q; } }
      for (let i = 1; i < S; i += 2) for (let j = 0; j < 4; j++) { const o = (i * 4 + j) * 3, a = ((i - 1) * 4 + j) * 3, b = (((i + 1) % S) * 4 + j) * 3, e = i / S * TAU, q = Math.max(0, out - w * [1, .28, .1, 0][j]); A[o] = r.x + Math.cos(e) * q; A[o + 1] = (A[a + 1] + A[b + 1]) / 2; A[o + 2] = r.z + Math.sin(e) * q; }
      for (let j = 0; j < 12; j++) A[S * 12 + j] = A[j]; P.needsUpdate = true; r.mesh.material.uniforms.k.value = (1 - t) ** 1.3;
    }
  }

  // ---- twisters ----
  #twisters() {
    const A = 40, H = 30, pos = [], id = []; for (let l = 0; l < 3; l++) { const b = pos.length / 3; for (let j = 0; j <= H; j++) for (let i = 0; i <= A; i++) pos.push(i / A, j / H, l); for (let j = 0; j < H; j++) for (let i = 0; i < A; i++) { const a = b + j * (A + 1) + i; id.push(a, a + 1, a + A + 1, a + A + 1, a + 1, a + A + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(id); this.tw = [];
    for (let k = 0; k < 3; k++) {
      const u = { atmo: { value: atmo }, tN: { value: this.noise }, uSun: this.uSun, uAmb: this.uAmb, uT: this.uT, c: { value: new THREE.Vector4() }, pw: { value: 0 }, hh: { value: 1 } };
      const m = this.#mat({ side: THREE.DoubleSide, uniforms: u, vertexShader: `uniform vec4 c; uniform float uT, hh; varying vec3 vN, vV; varying vec3 vU; varying vec4 vFog; ${ATMO_GLSL}
          void main(){ float h=position.y, a=position.x*6.2831853, l=position.z; float r=c.w*(.20+.22*exp(-h*14.)+1.05*pow(h,1.4))*(.62+.30*l); r*=1.+.10*sin(a*3.+h*9.-uT*7.+l)+.05*sin(a*5.-h*14.-uT*11.);
            vec2 sway=vec2(sin(uT*1.7+h*3.1),cos(uT*1.3+h*2.6))*c.w*.26*h; vec3 w=vec3(c.x+sway.x+cos(a)*r, c.y+h*hh, c.z+sway.y+sin(a)*r); vN=normalize(vec3(cos(a),-.45*h,sin(a))); vV=normalize(cameraPosition-w); vU=vec3(position.x,h,l); vFog=atmoFog(w); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
        fragmentShader: `varying vec3 vN, vV, vU; varying vec4 vFog; uniform sampler2D tN; uniform float uT, pw; uniform vec4 atmo[4]; ${LIT}
          void main(){ float l=vU.z, sp=(1.9-l*.45); vec2 q=vec2(vU.x*2.+uT*sp*.55+vU.y*1.5, vU.y*1.15-uT*.55+l*.31); float n=texture2D(tN,q*vec2(1.,.55)).g*.55+texture2D(tN,q*vec2(2.,1.6)+.3).g*.35+texture2D(tN,vec2(vU.y*2.6-uT*.8, vU.x*1.+vU.y*.7+uT*sp*.25)).a*.35;
            float e=abs(dot(normalize(vN),vV)); float a=smoothstep(.16,.80,n)*smoothstep(.03,.50,e)*smoothstep(1.,.62,vU.y)*smoothstep(0.,.05,vU.y+.02)*(.96-.17*l)*pw;
            float L=clamp(dot(normalize(vN),atmo[0].xyz)*.5+.5,0.,1.); float back=pow(max(dot(-vV,atmo[0].xyz),0.),5.); vec3 al=mix(vec3(.22,.17,.125),vec3(.50,.415,.32),n)*(.65+.35*vU.y); vec3 c=al*(uSun*(.10+.42*L*L+back*.5*(1.-n*.5))+uAmb*(.45+.4*vU.y)); gl_FragColor=vec4(mix(c,vFog.rgb,vFog.a)*a,a); }` });
      const mesh = new THREE.Mesh(g, m); mesh.visible = false; mesh.frustumCulled = false; mesh.renderOrder = 48; this.root.add(mesh);
      const t = { mesh, on: false, x: 0, y: 0, z: 0, dx: 0, dz: 0, h: 20, R: 6, last: -9, pw: 0, want: 0, acc: 0 }; t.prof = h => t.R * (.2 + 1.0 * Math.pow(h, 1.4)); this.tw.push(t);
    }
  }
  twister(pos, radius = 9, power = 1) {
    let t = null, best = 1e9; for (const s of this.tw) if (s.on) { const q = Math.hypot(s.x - pos.x, s.z - pos.z); if (q < best && q < 7) { best = q; t = s; } } if (!t) { t = this.tw.find(s => !s.on); if (!t) return; t.on = true; t.pw = 0; t.x = pos.x; t.z = pos.z; t.acc = 0; }
    t.nx = pos.x; t.nz = pos.z; t.y = this.ground(pos.x, pos.z); t.R = radius * .78; t.h = radius * 2.7; t.last = this.time; t.want = Math.min(1.2, power);
  }
  #twStep(dt) {
    for (let k = 0; k < 3; k++) {
      const t = this.tw[k]; if (!t.on) continue; if (this.time - t.last > .12) t.want = 0; t.pw += clamp(t.want - t.pw, -dt * 1.8, dt * 2.6); if (t.pw <= 0 && t.want === 0) { t.on = false; t.mesh.visible = false; continue; }
      t.dx = t.nx - t.x; t.dz = t.nz - t.z; t.x = t.nx; t.z = t.nz; const u = t.mesh.material.uniforms; u.c.value.set(t.x, t.y - .3, t.z, t.R); u.pw.value = t.pw; u.hh.value = t.h; t.mesh.visible = true;
      t.acc += dt * 62 * t.pw * Math.min(1, this.cap / 1300); while (t.acc > 1) { t.acc--; const a = R01() * TAU, low = R01() < .62, h = low ? rr(0, .06) : rr(.02, .4), r = low ? t.R * rr(.3, .75) : t.prof(h), o = this.#puff(t.x + Math.cos(a) * r, t.y + h * t.h + .4, t.z + Math.sin(a) * r, 0, low ? rr(.6, 2.5) : rr(4, 9), 0, low ? rr(.8, 1.6) : rr(1.2, 2.2), low ? .9 : .5, low ? rr(2.2, 3.8) : rr(1, 2), .48, .395, .30, low ? .42 : .34, t.y, true); this.d[o + OR] = k; this.d[o + UN] = low ? rr(2, 4.5) : R01(); this.d[o + FI] = .2; }
      if (R01() < dt * 22 * t.pw) { const a = R01() * TAU, r = t.R * rr(.2, .5), o = this.#shape(24 + R01() * 7.9, t.x + Math.cos(a) * r, t.y + rr(.2, 3), t.z + Math.sin(a) * r, 0, rr(4, 9), 0, rr(1.5, 2.8), rr(.08, .3), rr(.08, .3), .16, .12, .09, 0); this.d[o + OR] = k; this.d[o + UN] = rr(0, .8); this.d[o + AD] = 0; this.d[o + VR] = rr(4, 14); }
    }
  }

  // ---- public effects ----
  explosion(pos, size = 1, { ground = true, tint } = {}) {
    const x = pos.x, y = pos.y, z = pos.z, gy = this.ground(x, z), near = ground && y - gy < 3.2 * size, q = clamp(this.cap / 1300, .55, 1.3), s = size, d = this.d, g0 = near ? gy : -1e4, y0 = near ? Math.max(y, gy + .7 * s) : y;
    this.gfx.flash(_a.set(x, y0 + 1.6 * s, z), tint || 0xff9a48, 900 * Math.min(2.2, s), .32 + .18 * s); this.gfx.shockwave(_a.set(x, y0, z), Math.min(1.8, .55 + s * .55));
    this.#shape(0, x, y0, z, 0, 0, 0, .13, 5.2 * s, 7.5 * s, 1, .74, .42, 9); this.#shape(2, x, y0 + .3, z, 0, 0, 0, .10, 6.5 * s, 3 * s, 1, .82, .6, 9); // flash
    let n = Math.round(7 * q); for (let i = 0; i < n; i++) { const a = i / n * TAU + sr(.5), v = rr(3, 7.5) * s, e = rr(.1, 1); const o = this.#fireball(x + Math.cos(a) * .4 * s, y0 + rr(0, .5) * s, z + Math.sin(a) * .4 * s, Math.cos(a) * v * (1 - e * .6), e * 6.5 * s, Math.sin(a) * v * (1 - e * .6), rr(.8, 1.35) * (.75 + .3 * s), 1.6 * s, rr(2.5, 3.6) * s, 1.35, g0); d[o + ROT] = sr(3); }
    { const o = this.#fireball(x, y0 + .7 * s, z, 0, 4.2 * s, 0, 1.5 * (.75 + .3 * s), 2 * s, 4.2 * s, 1.6, g0); d[o + ROT] = sr(1); }
    n = Math.round(7 * q); for (let i = 0; i < n; i++) { const a = R01() * TAU, v = rr(.6, 2.6) * s, o = this.#puff(x + Math.cos(a) * s, y0 + rr(.5, 2) * s, z + Math.sin(a) * s, Math.cos(a) * v, rr(2.4, 5.4) * (.6 + s * .4), Math.sin(a) * v, rr(2.2, 3.9) * (.7 + .3 * s), 1.2 * s, rr(3, 4.8) * s, .05, .047, .046, .85, g0); d[o + DR] = .75; d[o + FI] = .34; d[o + UN] = .16; d[o + VR] = sr(.35); }
    n = Math.round(26 * q * Math.min(1.5, .6 + s * .5)); for (let i = 0; i < n; i++) { const a = R01() * TAU, e = rr(.08, 1.35), v = rr(9, 27) * (.6 + .4 * s), c = Math.cos(e) * v, o = this.#sparkP(x, y0, z, Math.cos(a) * c, Math.sin(e) * v, Math.sin(a) * c, rr(.5, 1.5), rr(.05, .11), rr(5, 14)); d[o + GY] = gy; }
    if (near) {
      n = Math.round(13 * q); for (let i = 0; i < n; i++) { const a = i / n * TAU + sr(.2), v = rr(11, 17) * (.55 + .45 * s), o = this.#puff(x + Math.cos(a) * s, gy + .35 * s, z + Math.sin(a) * s, Math.cos(a) * v, rr(.2, 1.2), Math.sin(a) * v, rr(1.1, 2.1), .8 * s, rr(2.1, 3.5) * s, .50, .42, .33, .5, gy, true); d[o + DR] = 2.7; d[o + UN] = .8; d[o + FI] = .05; }
      n = Math.round(9 * q); for (let i = 0; i < n; i++) { const a = R01() * TAU, v = rr(6, 13) * (.6 + .4 * s), o = this.#puff(x, gy + .3, z, Math.cos(a) * v * .4, v, Math.sin(a) * v * .4, rr(.7, 1.2), .3 * s, 1.3 * s, .30, .215, .14, .8, gy, true); d[o + GR] = -14; d[o + DR] = .9; d[o + FI] = .03; }
      this.decal(_a.set(x, gy, z), null, 2.9 * s, s >= 1.3 ? 'crater' : 'scorch');
    }
    if (s >= .7) this.debris(_b.set(x, y0, z), null, Math.round(6 * s * q), 0x3b3835, .45, .7 + .3 * s);
    if (s >= .9 && near) { const c = this.columns.find(c => !c.on); if (c) { c.on = true; c.x = x; c.y = gy; c.z = z; c.t = 0; c.life = 1.6 + s * 1.2; c.size = s; c.acc = 0; } }
    if (tint !== undefined) this.#tint(tint, x, y0, z, s);
  }
  #tint(c, x, y, z, s) { _col.set(c); const o = this.#shape(0, x, y, z, 0, 0, 0, .35, 4 * s, 6 * s, _col.r, _col.g, _col.b, 3); this.d[o + FI] = .1; }
  #colStep(dt) { // smouldering column after a big blast
    for (const c of this.columns) { if (!c.on) continue; c.t += dt; if (c.t > c.life) { c.on = false; continue; } const k = 1 - c.t / c.life; c.acc += dt * 9; while (c.acc > 1) { c.acc--; const o = this.#puff(c.x + sr(.7) * c.size, c.y + .5, c.z + sr(.7) * c.size, sr(.5), rr(3, 5), sr(.5), rr(2, 3.4), .7 * c.size, rr(2.1, 3.4) * c.size, .07, .066, .064, .62 * k, c.y); this.d[o + DR] = .45; this.d[o + UN] = .9 * k; if (R01() < .8 * k) this.#lick(c.x + sr(.9) * c.size, c.y + .55 * c.size * k, c.z + sr(.9) * c.size, 0, 1.2, 0, .45, .75 * c.size * k + .2, 4.5); } }
  }
  #lick(x, y, z, vx, vy, vz, life, s, em) { const o = this.#shape(8 + R01() * 15, x, y, z, vx, vy, vz, life, s, s * .75, 1, .36, .075, em), d = this.d; d[o + F1] = 22; d[o + ROT] = sr(.35); d[o + VR] = 0; d[o + DR] = .8; d[o + FI] = .18; d[o + AD] = .8; return o; }
  muzzle(pos, dir, vel) {
    const vx = vel ? vel.x : 0, vy = vel ? vel.y : 0, vz = vel ? vel.z : 0, x = pos.x, y = pos.y, z = pos.z, L = rr(9, 15);
    let o = this.#shape(3, x, y, z, dir.x * L + vx * .02, dir.y * L + vy * .02, dir.z * L + vz * .02, .05, rr(.22, .34), .3, 1, .62, .24, 8); this.d[o + ST] = .06; this.d[o + DR] = 0;
    this.#shape(4, x + dir.x * .1, y + dir.y * .1, z + dir.z * .1, vx, vy, vz, .045, rr(.26, .42), .42, 1, .66, .3, 6); this.#shape(0, x, y, z, vx, vy, vz, .05, .9, 1, 1, .5, .18, 1.6);
    if (R01() < .3) { o = this.#puff(x + dir.x * .4, y + dir.y * .4, z + dir.z * .4, dir.x * 3 + vx * .8, dir.y * 3 + .5 + vy, dir.z * 3 + vz * .8, .55, .12, .55, .5, .48, .45, .22, -1e4); } this.gfx.flash(pos, 0xffa850, 60, .07);
  }
  tracer(from, dir, dist, speed = 190) { const l = Math.max(.03, dist / speed), o = this.#shape(1, from.x + dir.x * 1.5, from.y + dir.y * 1.5, from.z + dir.z * 1.5, dir.x * speed, dir.y * speed, dir.z * speed, l, .075, .075, 1, .60, .22, 11), d = this.d; d[o + ST] = .011; d[o + DR] = 0; }
  spark(pos, normal, n = 8) {
    const gy = this.ground(pos.x, pos.z), nx = normal ? normal.x : 0, ny = normal ? normal.y : 1, nz = normal ? normal.z : 0; this.#shape(2, pos.x + nx * .05, pos.y + ny * .05, pos.z + nz * .05, 0, 0, 0, .07, .55, .3, 1, .66, .3, 7);
    for (let i = 0; i < n; i++) { const v = rr(3, 11), o = this.#sparkP(pos.x, pos.y, pos.z, (nx + sr(.85)) * v, (ny * .8 + sr(.7) + .35) * v, (nz + sr(.85)) * v, rr(.18, .55), rr(.022, .05), rr(6, 14)); this.d[o + GY] = gy; }
  }
  dust(pos, vel, amount = 1) {
    if (amount < 1 && R01() > amount * 1.1) return; const gy = this.ground(pos.x, pos.z), k = Math.min(1.8, amount), vx = vel ? vel.x : 0, vy = vel ? vel.y : 0, vz = vel ? vel.z : 0;
    const o = this.#puff(pos.x + sr(.25), Math.max(pos.y, gy) + .2, pos.z + sr(.25), vx + sr(.8), vy + rr(.4, 1.5), vz + sr(.8), rr(.9, 1.9), .32, rr(1.1, 2.3) * (.6 + .4 * k), .52, .44, .345, .34 * Math.min(1.3, .5 + k * .5), gy, true); this.d[o + DR] = 1.7; this.d[o + FI] = .1;
  }
  smoke(pos, vel, { size = 1, life = 1.5, color = 0x333333, alpha = .5, rise = 1 } = {}) { _col.set(color); const o = this.#puff(pos.x + sr(.12), pos.y + sr(.12), pos.z + sr(.12), (vel ? vel.x : 0) + sr(.35), (vel ? vel.y : 0) + rise * rr(.8, 1.6), (vel ? vel.z : 0) + sr(.35), life * rr(.75, 1.2), size * .32, size * rr(.95, 1.4), _col.r, _col.g, _col.b, alpha, -1e4); this.d[o + DR] = .7; this.d[o + FI] = .12; }
  fire(pos, vel, size = 1) { const vx = vel ? vel.x : 0, vy = vel ? vel.y : 0, vz = vel ? vel.z : 0; this.#lick(pos.x + sr(.42) * size, pos.y + .4 * size, pos.z + sr(.42) * size, vx, vy + 1.6, vz, rr(.3, .6), rr(.6, 1.0) * size, 4.2); if (R01() < .35) this.#shape(0, pos.x, pos.y + .3 * size, pos.z, vx, vy, vz, .2, 1.5 * size, 1.5 * size, 1, .34, .07, .5); if (R01() < .16) { const o = this.#sparkP(pos.x, pos.y + .4, pos.z, vx + sr(1.2), vy + rr(2, 5), vz + sr(1.2), rr(.6, 1.4), .03, 7, 0); this.d[o + GR] = 1; } }
  trail(pos, color = 0xddccbb, size = .5) { if (R01() > (this.G.dt || .016) * 75) return; _col.set(color); const o = this.#puff(pos.x, pos.y, pos.z, sr(.3), rr(0, .5), sr(.3), rr(.9, 1.5), size * .35, size * 1.7, _col.r, _col.g, _col.b, .55, -1e4); this.d[o + UN] = 1.5; this.d[o + FI] = .02; this.#shape(0, pos.x, pos.y, pos.z, 0, 0, 0, .07, size * 1.3, size * .6, 1, .5, .16, 3.4); this.#lick(pos.x, pos.y, pos.z, 0, 0, 0, .1, size * .6, 5); }
  flame(pos, dir, range = 20) {
    const dt = this.G.dt || .016, sp = range * 1.75, gy = this.ground(pos.x + dir.x * range * .6, pos.z + dir.z * range * .6); this.fl += dt * 95 * clamp(this.cap / 1300, .5, 1.2);
    while (this.fl > 1) { this.fl--; const j = R01() * dt, x = pos.x + dir.x * sp * j, y = pos.y + dir.y * sp * j, z = pos.z + dir.z * sp * j, v = sp * rr(.85, 1.15), k = R01();
      if (k < .62) { const o = this.#fireball(x, y, z, dir.x * v + sr(1.6), dir.y * v + sr(1.1) + .6, dir.z * v + sr(1.6), rr(.62, .95), .22, rr(1.7, 3.1), 2.1, gy), d = this.d; d[o + DR] = .8; d[o + GR] = 3; d[o + AL] = .75; d[o + F1] = 40; d[o + F0] = 3; }
      else if (k < .9) { const o = this.#lick(x, y, z, dir.x * v, dir.y * v + .5, dir.z * v, rr(.3, .5), rr(.5, 1), 7); this.d[o + S0] = .2; this.d[o + S1] = 1.3; this.d[o + DR] = 1.2; this.d[o + ST] = .035; } else { const o = this.#sparkP(x, y, z, dir.x * v + sr(3), dir.y * v + rr(0, 4), dir.z * v + sr(3), rr(.5, 1), .04, 10); this.d[o + GY] = gy; } }
    this.#shape(0, pos.x + dir.x * .4, pos.y + dir.y * .4, pos.z + dir.z * .4, 0, 0, 0, .03, 1.1, 1.1, 1, .55, .2, 3); this.gfx.flash(_a.copy(pos).addScaledVector(dir, range * .4), 0xff8830, 260, .12);
  }
  frost(pos, size = 1) {
    const gy = this.ground(pos.x, pos.z), s = size; this.gfx.flash(pos, 0x9fd8ff, 170 * s, .3); this.#shape(0, pos.x, pos.y, pos.z, 0, 0, 0, .25, 2.2 * s, 3.2 * s, .45, .78, 1, 2.6); 
    for (let i = 0; i < 8; i++) { const a = R01() * TAU, v = rr(1.5, 5) * s, o = this.#puff(pos.x, pos.y + sr(.4), pos.z, Math.cos(a) * v, rr(-.3, 1.6), Math.sin(a) * v, rr(.9, 1.7), .5 * s, rr(1.4, 2.3) * s, .42, .72, 1, .5, gy); this.d[o + DR] = 2; }
    for (let i = 0; i < 12; i++) { const a = R01() * TAU, v = rr(3, 9) * s, o = this.#shape(6, pos.x, pos.y, pos.z, Math.cos(a) * v, rr(2, 8), Math.sin(a) * v, rr(.6, 1.2), rr(.1, .3) * s, .06, .62, .86, 1, 0), d = this.d; d[o + AD] = 0; d[o + GR] = -14; d[o + BO] = 1; d[o + GY] = gy; d[o + VR] = sr(14); }
    for (let i = 0; i < 9; i++) { const o = this.#shape(7, pos.x + sr(1.6) * s, pos.y + rr(-.2, 1.8) * s, pos.z + sr(1.6) * s, sr(1), rr(-.2, .8), sr(1), rr(1, 2), rr(.07, .16), .06, .7, .9, 1, 2.2); this.d[o + DR] = .5; this.d[o + GR] = -.7; }
  }
  burst(pos, color = 0xffd070) { _col.set(color); const r = _col.r, g = _col.g, b = _col.b; this.#shape(0, pos.x, pos.y, pos.z, 0, 0, 0, .28, 1.2, 3, r, g, b, 3); this.#shape(5, pos.x, pos.y, pos.z, 0, 1.5, 0, .35, .3, 1.5, r, g, b, 2.6); this.#shape(2, pos.x, pos.y, pos.z, 0, 0, 0, .2, 2, .6, r, g, b, 5);
    for (let i = 0; i < 18; i++) { const a = i / 18 * TAU, v = rr(3, 7), o = this.#sparkP(pos.x, pos.y, pos.z, Math.cos(a) * v, rr(2, 8), Math.sin(a) * v, rr(.4, .9), .05, 8, 0), d = this.d; d[o + CR] = r + .1; d[o + CG] = g + .1; d[o + CB] = b + .1; d[o + GR] = -7; d[o + DR] = 1.6; } this.gfx.flash(pos, color, 90, .3); }
  glow(pos, color = 0xffffff, size = 1, intensity = 1) { if (this.glowN >= GLOWS) return; const G = this.gl, o = this.glowN++ * 8; _col.set(color); G[o] = pos.x; G[o + 1] = pos.y; G[o + 2] = pos.z; G[o + 3] = _col.r; G[o + 4] = _col.g; G[o + 5] = _col.b; G[o + 6] = size; G[o + 7] = Math.max(.001, intensity * 1.6); }

  update(dt) {
    this.time += dt; this.uT.value = this.time; const s = this.gfx.sun, i = s.intensity / Math.PI; this.uSun.value.set(s.color.r * i, s.color.g * i, s.color.b * i);
    const f = atmo, n = f[14]; this.uAmb.value.set(f[4] * .62 + .02 * (1 - n), f[5] * .68 + .045 * (1 - n), f[6] * .72 + .09 * (1 - n)); // fog tint cooled towards the open sky
    this.#twStep(dt); this.#step(dt); this.#colStep(dt); this.#shardStep(dt); this.#boltStep(dt); this.#ringStep(dt); this.#upload();
  }
  reset() {
    this.n = 0; this.glowN = 0; this.fl = 0; for (const c of this.columns) c.on = false; for (const h of this.h) h.on = false; for (const b of this.b) b.on = false; for (const r of this.r) { r.on = false; r.mesh.visible = false; } for (const t of this.tw) { t.on = false; t.mesh.visible = false; } this.sk.clear(); this.gfx.shock.length = 0; for (const p of this.gfx.points) p.intensity = 0; // a still screen would keep the last flash for ever
    for (const a of [this.dm.geometry.attributes.aD, this.sm.geometry.attributes.aD]) { a.clearUpdateRanges(); a.array.fill(0); a.needsUpdate = true; }
  }
}
