// Ray-marched cloud sky baked once per time of day, plus the environment map for reflections.
import * as THREE from 'three';
import { FSPass, atmo, light, paced, ENV_LODS } from './gfx.js';
import { map } from './map.js';

// Cloud shapes come from a small tileable volume: billows with cauliflower edges (r), fine detail (g), soft drifts (b).
const VOL = 96, VOLUME = /* glsl */`
precision highp float; varying vec2 vUv; uniform float z;
uvec3 hu(ivec3 c){ uvec3 q = uvec3(c + 64); q = q*1664525u + 1013904223u; q.x += q.y*q.z; q.y += q.z*q.x; q.z += q.x*q.y; q ^= q >> 16u; q.x += q.y*q.z; q.y += q.z*q.x; q.z += q.x*q.y; return q; }
vec3 h3(ivec3 c, int P){ return vec3(hu(ivec3(mod(vec3(c)+.5, float(P)))) >> 8u)*(1./16777216.); }
float billow(vec3 u, int P){ vec3 p = u*float(P); ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float d = 1.; for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) for(int z=-1;z<=1;z++){ ivec3 g = ivec3(x,y,z); vec3 r = vec3(g) + h3(i+g,P) - f; d = min(d, dot(r,r)); } return 1. - sqrt(d); }
float grad(ivec3 c, vec3 f, int P){ return dot(h3(c,P)*2.-1., f); }
float soft(vec3 u, int P){ vec3 p = u*float(P); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), w = f*f*f*(f*(f*6.-15.)+10.); ivec2 o = ivec2(0,1);
  return mix(mix(mix(grad(i,f,P),grad(i+o.yxx,f-vec3(o.yxx),P),w.x),mix(grad(i+o.xyx,f-vec3(o.xyx),P),grad(i+o.yyx,f-vec3(o.yyx),P),w.x),w.y),mix(mix(grad(i+o.xxy,f-vec3(o.xxy),P),grad(i+o.yxy,f-vec3(o.yxy),P),w.x),mix(grad(i+o.xyy,f-vec3(o.xyy),P),grad(i+o.yyy,f-vec3(o.yyy),P),w.x),w.y),w.z); }
void main(){
  vec3 u = vec3(vUv, z); float a = .5, n = 0.; int P = 3; for(int i=0;i<5;i++){ n += a*soft(u + float(i)*.137, P); P *= 2; a *= .5; } n = clamp(n*.95 + .5, 0., 1.);
  float w4 = billow(u,4), w8 = billow(u+.31,8), w16 = billow(u+.17,16), w32 = billow(u+.23,32), b = w4*.62 + w8*.26 + w16*.12;
  gl_FragColor = vec4(clamp((n - 1. + b)/max(b, 1e-3), 0., 1.), w8*.55 + w16*.30 + w32*.15, n, 1.);
}`;

const EL_MIN = 0.07, EL_RANGE = (Math.PI / 2 + EL_MIN).toFixed(6);

const BAKE = /* glsl */`
precision highp float; precision highp sampler3D; varying vec2 vUv; uniform vec4 rect; uniform sampler3D vol;
uniform vec3 sunDir, sunC, zen, mid, hor, camb; uniform float cover, stars, aurora; uniform vec4 ring, look; // ring: horizon colour away from the sun, height of the glowing band; look: glow around the sun, light on the shaded side, size of the clouds, haze over the far ones
float h31(vec3 p){ uvec3 q = uvec3(ivec3(p) + 32768) * uvec3(1597334673u, 3812015801u, 2798796415u); uint n = (q.x ^ q.y ^ q.z) * 1597334673u; return float(n) * (1.0/4294967295.0); }
const float R = 120.0;                       // planet radius, km-ish, keeps far clouds curving to the horizon
const float LOW = 1.35, TALL = 1.25;
float shell(vec3 d, float h){ float b = d.y*R; return -b + sqrt(b*b + 2.*R*h + h*h); }
float up(vec3 p){ return (length(p+vec3(0.,R,0.))-R-LOW)/TALL; }
float fit(float v, float a, float b){ return clamp((v-a)/(b-a), 0., 1.); }
float dens(vec3 p, float hh, bool fine){
  if(hh < 0. || hh > 1.) return 0.; vec3 q = p*look.z;
  float drift = texture(vol, vec3(q.x*.021, .41, q.z*.034)).b, cv = clamp(cover + (drift-.5)*1.7, 0., 1.);
  float top = mix(.35, 1., cv), prof = smoothstep(0., .09, hh)*smoothstep(top, top*.42, hh); if(prof*cv <= 0.) return 0.;
  float d = fit(texture(vol, q*vec3(.105,.15,.135)).r*prof, 1.-cv, 1.); if(d <= 0.) return 0.;
  if(fine){ float e = texture(vol, q*vec3(.43,.50,.47) + vec3(0.,.3,0.)).g; e = mix(1.-e, e, smoothstep(.0,.25,hh)); float e2 = texture(vol, q.zxy*1.37).g; d = fit(d, (1.-e)*.42 + (1.-e2)*.10*(1.-d), 1.); }
  return min(d*3.2, 1.)*2.6;
}
void main(){
  vec2 uv = rect.xy + vUv*rect.zw;
  float az = uv.x*6.2831853, el = uv.y*uv.y*${EL_RANGE} - ${EL_MIN};
  vec3 d = vec3(sin(az)*cos(el), sin(el), cos(az)*cos(el));
  float y = max(d.y, 0.); float mu = dot(d, sunDir), g = max(mu, 0.);
  float sunSide = max(0., .5+.5*dot(normalize(d.xz+1e-5), normalize(sunDir.xz))); // a card may round it a hair below zero right opposite the sun: one broken texel here makes all light black
  vec3 horC = mix(hor*ring.rgb, hor, pow(sunSide, 1.6));
  vec3 sky = mix(mid, zen, smoothstep(.10,.75,pow(y,.72)));
  sky = mix(horC, sky, smoothstep(0.,ring.w,pow(y,.75)));
  sky += sunC*(look.x*pow(g,8.) + .9*pow(g,64.) + 2.2*pow(g,900.))*.45;
  if(stars > .5){ vec3 q = d*210.; vec3 c = floor(q); float s = h31(c); vec3 o = fract(q)-.5; float b = smoothstep(.9965,1.,s)*smoothstep(.32,.0,length(o)); sky += b*vec3(.8,.9,1.)*1.6*smoothstep(0.,.25,y);
    float band = texture(vol, d*.55+.2).b*.6 + texture(vol, d.zxy*1.7).b*.4; sky += vec3(.030,.034,.055)*smoothstep(.42,.72,band)*smoothstep(.45,.0,abs(dot(d,normalize(vec3(.5,.35,-.6))))); }
  #ifdef AURORA
  if(aurora > 0. && d.y > .015){ // northern lights: curtains along the zeros of a wavy field, looked at in AURORA heights
    vec3 A = vec3(0.); float was = 0., grain = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898,78.233)))*43758.5453);
    for(int i=0;i<AURORA;i++){
      float f = (float(i)+grain)/float(AURORA); vec2 p = d.xz/(d.y+.10)*(1. + f*f*.95)*.30 + vec2(-.7,1.9), w = p + .20*sin(p.yx*vec2(4.1,3.7)+vec2(1.,2.)) + .07*sin(p.yx*vec2(9.7,8.9)+p*vec2(3.,-2.6));
      float q = sin(w.x*5.1+1.5*sin(w.y*2.9+.5)) + .75*sin(w.y*5.7+w.x*2.1+2.), e = pow(max(0., 1.-abs(q)*1.9), 2.4)*smoothstep(-.5,.7,sin(w.x*2.3+1.)*sin(w.y*1.9+.7)+.35);
      e *= .25 + 1.5*(.5+.5*sin(w.x*31.+5.*sin(w.y*6.)))*(.5+.5*sin(w.y*27.+4.*sin(w.x*7.))) + .3*pow(sin(w.x*83.+w.y*51.), 2.); // rays
      was = mix(was, e*exp(-f*2.4)*smoothstep(0.,.05,f), .45); A += was*mix(vec3(.12,.92,.50), vec3(.50,.16,.85), smoothstep(.12,.75,f)); }
    sky += A*aurora*(2.3/float(AURORA))*smoothstep(.02,.20,d.y);
  }
  #endif
  // thin high cirrus, combed by the wind
  { vec2 p = d.xz*(9./(y+.12)); float w = texture(vol, vec3(p*.012,.7)).b; float c = texture(vol, vec3(p.x*.018 + w*.10, .13, p.y*.085 + w*.16)).b*.62 + texture(vol, vec3(p.x*.06, .63, p.y*.31 + w*.3)).b*.38; float a = smoothstep(.47,.72,c)*.6*smoothstep(.02,.2,y)*(1.-stars*.6); sky = mix(sky, sunC*(look.y*1.3+.8*pow(g,6.)) + camb*1.2, a); }
  float T = 1.; vec3 L = vec3(0.);
  if(d.y > .004){
    float t0 = shell(d, LOW), t1 = shell(d, LOW+TALL), n = mix(44., 26., smoothstep(.05,.5,d.y)), dt = (t1-t0)/n, t = t0 + dt*fract(sin(dot(gl_FragCoord.xy+rect.xy*999.,vec2(12.9898,78.233)))*43758.5453);
    float phase = look.y + .75*pow(g,5.) + 2.4*pow(g,40.);
    for(int i=0;i<44;i++){
      if(t > t1) break; vec3 p = d*t; float hh = up(p), de = dens(p, hh, true);
      if(de > .003){
        float od = 0., st = .07; vec3 lp = p; for(int j=0;j<5;j++){ lp += sunDir*st; float lh = up(lp); if(lh > 1.) break; od += dens(lp, lh, j < 2)*st; st *= 1.7; }
        float beer = exp(-od*4.2) + .22*exp(-od*1.0), pw = 1. - .72*exp(-de*4.);
        vec3 amb = mix(camb*.60 + horC*look.w*.16, camb*1.35 + zen*.35, hh);
        vec3 c = sunC*beer*phase*pw*3.1 + amb;
        float fade = exp(-t*.030); c = mix(horC*look.w, c, fade);
        float a = 1. - exp(-de*dt*mix(4.4,5.6,fade));
        L += T*a*c; T *= 1.-a; if(T<.01) break;
      }
      t += dt;
    }
    float hf = smoothstep(.004,.075,d.y); L *= hf; T = mix(1., T, hf);
  }
  vec4 o = vec4(sky*T + L, T); gl_FragColor = clamp(vec4(o.r >= 0. ? o.r : 0., o.g >= 0. ? o.g : 0., o.b >= 0. ? o.b : 0., o.a >= 0. ? o.a : 0.), 0., 4000.); // no broken number may leave this picture: it lights everything
}`;

export class Sky {
  constructor(gfx) {
    this.gfx = gfx;
    const [w, h] = gfx.q.sky;
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping });
    const v3 = () => ({ value: new THREE.Vector3() }); this.bake = new FSPass(BAKE, { rect: { value: new THREE.Vector4() }, vol: { value: null }, sunDir: v3(), sunC: v3(), zen: v3(), mid: v3(), hor: v3(), camb: v3(), ring: { value: new THREE.Vector4() }, look: { value: new THREE.Vector4() }, cover: { value: 0.5 }, stars: { value: 0 }, aurora: { value: 0 } }, Object.values(map.times).some(t => t.aurora) ? { defines: { AURORA: light.on ? 32 : 56 } } : {});
    this.u = { t: { value: this.rt.texture }, sunDir: { value: new THREE.Vector3() }, sunC: { value: new THREE.Vector3() }, night: { value: 0 }, ground: { value: new THREE.Vector3(.3, .2, .1) }, gmix: { value: 0 }, atmo: { value: atmo } };
    this.mat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false, uniforms: this.u,
      vertexShader: `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix)*(position*1200.), 1.); gl_Position = p.xyww; }`,
      fragmentShader: `varying vec3 vD; uniform sampler2D t; uniform vec3 sunDir, sunC, ground; uniform float night, gmix; uniform vec4 atmo[4];
        void main(){ vec3 d = normalize(vD); float el = asin(clamp(d.y,-1.,1.)); float v = sqrt(clamp((el+${EL_MIN})/${EL_RANGE},0.,1.)); float u = atan(d.x,d.z)/6.2831853; if(u<0.) u+=1.;
          vec4 s = textureLod(t, vec2(u, max(v,.004)), 0.); vec3 c = s.rgb; float mu = dot(d, sunDir);
          float disc = night>.5 ? smoothstep(.99955,.99968,mu)*2.6 : smoothstep(.99972,.99990,mu)*34.; c += sunC*disc*smoothstep(.15,.9,s.a);
          float hz = exp(-max(d.y,0.)*26.); vec3 fg = mix(atmo[1].rgb, atmo[2].rgb, pow(max(mu,0.),atmo[2].w)); c = mix(c, fg, hz*.75);
          c = mix(c, ground, gmix*smoothstep(.02,-.05,d.y)); gl_FragColor = vec4(c + c*(fract(sin(dot(gl_FragCoord.xy, vec2(12.9898,78.233)))*43758.5453) - .5)*vec3(.015,.015,.03), 1.); }`, // grain hides the steps of the packed target
    });
    this.mat.extensions = {};
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 900;
    gfx.scene.add(this.mesh);
    const P = this.pmrem = new THREE.PMREMGenerator(gfx.renderer); P._setSize(256); P._allocateTargets(); // three makes the shader of its blur with the first target
    this.dome = new THREE.Scene(); this.dome.add(new THREE.Mesh(this.mesh.geometry, this.mat)); this.dome.children[0].frustumCulled = false;
    this.face = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform float face, rough;\n#define ENVMAP_TYPE_CUBE_UV\n#define CUBEUV_TEXEL_WIDTH ${1 / 768}\n#define CUBEUV_TEXEL_HEIGHT ${1 / 1024}\n#define CUBEUV_MAX_MIP 8.0\n${THREE.ShaderChunk.cube_uv_reflection_fragment}
      void main(){ vec2 s = vUv*2.-1.; vec3 d = face < .5 ? vec3(1.,-s.y,-s.x) : face < 1.5 ? vec3(-1.,-s.y,s.x) : face < 2.5 ? vec3(s.x,1.,s.y) : face < 3.5 ? vec3(s.x,-1.,-s.y) : face < 4.5 ? vec3(s.x,-s.y,1.) : vec3(-s.x,-s.y,-1.);
        vec4 o = textureCubeUV(t, normalize(d), rough); gl_FragColor = vec4(clamp(vec3(o.r >= 0. ? o.r : 0., o.g >= 0. ? o.g : 0., o.b >= 0. ? o.b : 0.), 0., 4000.), 1.); }`, { t: { value: null }, face: { value: 0 }, rough: { value: 0 } });
    this.fill = new FSPass(VOLUME, { z: { value: 0 } }); this.shaders = gfx.ready([this.fill, this.bake, this.face, this.dome, new THREE.Mesh(P._lodPlanes[0], P._blurMaterial)]);
  }

  async apply(id, tick) {
    const T = map.times[id], g = this.gfx, r = g.renderer, step = paced(tick); await this.shaders; this.id = id; this.T = T;
    const a = T.az * Math.PI / 180, e = T.el * Math.PI / 180;
    const dir = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
    const b = this.bake.u; b.sunDir.value.copy(dir); b.sunC.value.fromArray(T.sun).multiplyScalar(id === 'night' ? 0.13 : 1.15); b.zen.value.fromArray(T.zenith); b.mid.value.fromArray(T.mid); b.hor.value.fromArray(T.horizon); b.camb.value.fromArray(T.cloudAmb); b.look.value.fromArray(T.look); b.ring.value.fromArray(T.ring); b.cover.value = T.cloud; b.stars.value = T.stars; b.aurora.value = T.aurora || 0;
    const vol = new THREE.WebGL3DRenderTarget(VOL, VOL, VOL, { depthBuffer: false, minFilter: THREE.LinearFilter }), sl = this.fill; vol.texture.wrapS = vol.texture.wrapT = vol.texture.wrapR = THREE.RepeatWrapping;
    for (let i = 0; i < VOL; i++) { sl.u.z.value = (i + .5) / VOL; sl.render(r, vol, false, i); if (i % 8 < 7) continue; r.setRenderTarget(null); await g.done(); await step(i / VOL * .1); } b.vol.value = vol.texture;
    // tiled so a weak GPU never sees one long draw
    const nx = 8, ny = 3, w = this.rt.width / nx, h = this.rt.height / ny;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      this.rt.viewport.set(Math.round(i * w), Math.round(j * h), Math.round((i + 1) * w) - Math.round(i * w), Math.round((j + 1) * h) - Math.round(j * h));
      b.rect.value.set(i / nx, j / ny, 1 / nx, 1 / ny); const drawn = g.paint(this.bake, this.rt); this.rt.viewport.set(0, 0, this.rt.width, this.rt.height); await drawn; await step(.1 + (j * nx + i + 1) / (nx * ny) * .8);
    }
    vol.dispose();
    this.u.sunDir.value.copy(dir); this.u.sunC.value.fromArray(T.sun); this.u.night.value = T.stars;
    atmo.set([dir.x, dir.y, dir.z, T.fogD, ...T.fog, 0.022, ...T.fogSun, id === 'noon' ? 14 : 7, 0, 1, T.stars, 0]);
    g.setSun(dir); g.sun.color.setRGB(...T.sun); g.sun.intensity = T.sunI; g.exposure = T.exposure; g.head.intensity = 0;
    const rc = g.pFinal.u.rayC?.value; rc?.setRGB(...T.sun); if (id === 'night') rc?.multiplyScalar(.5);
    const ndl = Math.max(0.1, dir.y);
    this.u.ground.value.set(...map.albedo.map((c, i) => c * (T.sun[i] * T.sunI * ndl / Math.PI + T.mid[i] * 0.8 + T.fog[i] * .15))); this.u.gmix.value = 1;
    if (this.env) this.env.dispose();
    this.env = this.pmrem.fromScene(this.dome, 0, 0.1, 100); this.u.gmix.value = 0; await g.done(); await step(.95);
    const cube = g.envCube, F = this.face; F.u.t.value = this.env.texture;
    for (let l = 0; l < cube.texture.mipmaps.length; l++) { for (let f = 0; f < 6; f++) { cube.viewport.set(0, 0, 256 >> l, 256 >> l); F.u.face.value = f; F.u.rough.value = Math.min(1, ((l + 1) / ENV_LODS) ** 2); r.setRenderTarget(cube, f, l); r.render(F.scene, F.cam); } r.setRenderTarget(null); await step(.95); }
    g.scene.environmentIntensity = T.env; if (light.on) { this.env.dispose(); this.pmrem._pingPongRenderTarget.dispose(); } else g.scene.environment = this.env.texture; // the light way looks at the cube alone: 15 MB less
    g.dirtyStatic();
  }
}
