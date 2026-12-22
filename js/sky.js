// Ray-marched cloud sky baked once per time of day, plus the environment map for reflections.
import * as THREE from 'three';
import { FSPass, atmo } from './gfx.js';
import { TIMES } from './config.js';

const NOISE = /* glsl */`
float h31(vec3 p){ uvec3 q = uvec3(ivec3(p) + 32768) * uvec3(1597334673u, 3812015801u, 2798796415u); uint n = (q.x ^ q.y ^ q.z) * 1597334673u; return float(n) * (1.0/4294967295.0); }
float vn(vec3 p){ vec3 i = floor(p), f = p - i; f = f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p, int o){ float a=.5,s=0.,n=0.; for(int i=0;i<o;i++){ s+=a*vn(p); n+=a; p=p*2.07+vec3(11.3,7.1,5.7); a*=.5; } return s/n; }`;

const EL_MIN = 0.07, EL_RANGE = (Math.PI / 2 + EL_MIN).toFixed(6);

const BAKE = /* glsl */`
precision highp float; varying vec2 vUv; uniform vec4 rect;
uniform vec3 sunDir, sunC, zen, mid, hor, camb; uniform float cover, stars;
${NOISE}
const float R = 120.0;                       // planet radius, km-ish, keeps far clouds curving to the horizon
float shell(vec3 d, float h){ float b = d.y*R; return -b + sqrt(b*b + 2.*R*h + h*h); }
float dens(vec3 p, float hh, int o){
  float c = fbm(vec3(p.x*.34, 3.7, p.z*.62), 4);
  float base = smoothstep(1.-cover-.10, 1.-cover+.22, c + .10*(vn(p*.11)-.5));
  float prof = smoothstep(0.,.18,hh)*smoothstep(1.,.35,hh);
  float d = base*prof; if(d < .01) return 0.;
  float e = fbm(p*vec3(1.5,2.3,1.9)+7., o);
  return clamp(d - (1.-e)*.62*(1.-d*.55), 0., 1.)*2.4;
}
void main(){
  vec2 uv = rect.xy + vUv*rect.zw;
  float az = uv.x*6.2831853, el = uv.y*uv.y*${EL_RANGE} - ${EL_MIN};
  vec3 d = vec3(sin(az)*cos(el), sin(el), cos(az)*cos(el));
  float y = max(d.y, 0.); float mu = dot(d, sunDir);
  float sunSide = .5+.5*dot(normalize(d.xz+1e-5), normalize(sunDir.xz));
  vec3 horC = mix(hor*vec3(.42,.40,.62), hor, pow(sunSide, 1.6));
  vec3 sky = mix(mid, zen, smoothstep(.10,.75,pow(y,.72)));
  sky = mix(horC, sky, smoothstep(0.,.34,pow(y,.75)));
  sky += sunC*(.34*pow(max(mu,0.),8.) + .9*pow(max(mu,0.),64.) + 2.2*pow(max(mu,0.),900.))*.45;
  if(stars > .5){ vec3 q = d*210.; vec3 c = floor(q); float s = h31(c); vec3 o = fract(q)-.5; float b = smoothstep(.9965,1.,s)*smoothstep(.32,.0,length(o)); sky += b*vec3(.8,.9,1.)*1.6*smoothstep(0.,.25,y);
    float band = fbm(d*3.+vec3(4.),5); sky += vec3(.030,.034,.055)*smoothstep(.45,.75,band)*smoothstep(.45,.0,abs(dot(d,normalize(vec3(.5,.35,-.6))))); }
  // thin high cirrus
  { vec3 p = d*(9./(y+.12)); float c = fbm(vec3(p.x*.22,1.3,p.z*.75)+fbm(p*.3,3)*1.4, 5); float a = smoothstep(.50,.86,c)*.62*smoothstep(.02,.2,y)*(1.-stars*.6); sky = mix(sky, sunC*(.42+.8*pow(max(mu,0.),6.)) + camb*1.2, a); }
  float T = 1.; vec3 L = vec3(0.);
  if(d.y > .004){
    float t0 = shell(d, 1.35), t1 = shell(d, 2.55), dt = (t1-t0)/26.; float t = t0 + dt*fract(sin(dot(gl_FragCoord.xy+rect.xy*999.,vec2(12.9898,78.233)))*43758.5453);
    float g = max(mu,0.); float phase = .32 + .75*pow(g,5.) + 2.4*pow(g,40.);
    for(int i=0;i<26;i++){
      vec3 p = d*t; float r = length(p+vec3(0.,R,0.))-R; float hh = (r-1.35)/1.2; 
      float de = dens(p, hh, 5);
      if(de > .003){
        float od = 0.; float st = .10; vec3 lp = p; for(int j=0;j<5;j++){ lp += sunDir*st; float lh = (length(lp+vec3(0.,R,0.))-R-1.35)/1.2; if(lh>1.) break; od += dens(lp, lh, 3)*st; st *= 1.55; }
        float beer = exp(-od*4.2) + .22*exp(-od*1.0);
        float pw = 1. - .75*exp(-de*5.);
        vec3 amb = mix(camb*.55 + horC*.10, camb*1.35 + zen*.35, hh);
        vec3 c = sunC*beer*phase*pw*3.1 + amb;
        float fade = exp(-t*.030); c = mix(horC*.92, c, fade);
        float a = 1. - exp(-de*dt*mix(4.4,5.6,fade));
        L += T*a*c; T *= 1.-a; if(T<.01) break;
      }
      t += dt;
    }
    float hf = smoothstep(.004,.075,d.y); L *= hf; T = mix(1., T, hf);
  }
  gl_FragColor = vec4(sky*T + L, T);
}`;

export class Sky {
  constructor(gfx) {
    this.gfx = gfx;
    const [w, h] = gfx.q.sky;
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping });
    this.bake = new FSPass(BAKE, { rect: { value: new THREE.Vector4() }, sunDir: { value: new THREE.Vector3() }, sunC: { value: new THREE.Vector3() }, zen: { value: new THREE.Vector3() }, mid: { value: new THREE.Vector3() }, hor: { value: new THREE.Vector3() }, camb: { value: new THREE.Vector3() }, cover: { value: 0.5 }, stars: { value: 0 } });
    this.u = { t: { value: this.rt.texture }, sunDir: { value: new THREE.Vector3() }, sunC: { value: new THREE.Vector3() }, night: { value: 0 }, ground: { value: new THREE.Vector3(.3, .2, .1) }, gmix: { value: 0 }, atmo: { value: atmo } };
    this.mat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false, uniforms: this.u,
      vertexShader: `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix)*(position*1200.), 1.); gl_Position = p.xyww; }`,
      fragmentShader: `varying vec3 vD; uniform sampler2D t; uniform vec3 sunDir, sunC, ground; uniform float night, gmix; uniform vec4 atmo[4];
        void main(){ vec3 d = normalize(vD); float el = asin(clamp(d.y,-1.,1.)); float v = sqrt(clamp((el+${EL_MIN})/${EL_RANGE},0.,1.)); float u = atan(d.x,d.z)/6.2831853; if(u<0.) u+=1.;
          vec4 s = textureLod(t, vec2(u, max(v,.004)), 0.); vec3 c = s.rgb; float mu = dot(d, sunDir);
          float disc = night>.5 ? smoothstep(.99955,.99968,mu)*2.6 : smoothstep(.99972,.99990,mu)*34.; c += sunC*disc*smoothstep(.15,.9,s.a);
          float hz = exp(-max(d.y,0.)*26.); vec3 fg = mix(atmo[1].rgb, atmo[2].rgb, pow(max(mu,0.),atmo[2].w)); c = mix(c, fg, hz*.75);
          c = mix(c, ground, gmix*smoothstep(.02,-.05,d.y)); gl_FragColor = vec4(c,1.); }`,
    });
    this.mat.extensions = {};
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 900;
    gfx.scene.add(this.mesh);
    this.pmrem = new THREE.PMREMGenerator(gfx.renderer);
  }

  async apply(id, onTick) {
    const T = TIMES[id], g = this.gfx, r = g.renderer; this.id = id; this.T = T;
    const a = T.az * Math.PI / 180, e = T.el * Math.PI / 180;
    const dir = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
    const b = this.bake.u; b.sunDir.value.copy(dir); b.sunC.value.fromArray(T.sun).multiplyScalar(id === 'night' ? 0.13 : 1.15); b.zen.value.fromArray(T.zenith); b.mid.value.fromArray(T.mid); b.hor.value.fromArray(T.horizon); b.camb.value.fromArray(T.cloudAmb); b.cover.value = T.cloud; b.stars.value = T.stars;
    // tiled so a weak GPU never sees one long draw
    const nx = 8, ny = 3, w = this.rt.width / nx, h = this.rt.height / ny;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      this.rt.viewport.set(Math.round(i * w), Math.round(j * h), Math.round((i + 1) * w) - Math.round(i * w), Math.round((j + 1) * h) - Math.round(j * h));
      b.rect.value.set(i / nx, j / ny, 1 / nx, 1 / ny); this.bake.render(r, this.rt);
      if (onTick) await onTick((j * nx + i + 1) / (nx * ny));
    }
    this.rt.viewport.set(0, 0, this.rt.width, this.rt.height); r.setRenderTarget(null);
    this.u.sunDir.value.copy(dir); this.u.sunC.value.fromArray(T.sun); this.u.night.value = T.stars;
    atmo.set([dir.x, dir.y, dir.z, T.fogD, ...T.fog, 0.022, ...T.fogSun, id === 'noon' ? 14 : 7, 0, 1, T.stars, 0]);
    g.setSun(dir); g.sun.color.setRGB(...T.sun); g.sun.intensity = T.sunI; g.exposure = T.exposure; g.head.intensity = 0;
    const rc = g.pFinal.u.rayC.value; rc.setRGB(...T.sun); if (id === 'night') rc.multiplyScalar(.5);
    const sand = [0.46, 0.33, 0.21], ndl = Math.max(0.1, dir.y);
    this.u.ground.value.set(...sand.map((c, i) => c * (T.sun[i] * T.sunI * ndl / Math.PI + T.mid[i] * 0.8 + T.fog[i] * .15))); this.u.gmix.value = 1;
    const s = new THREE.Scene(), m = new THREE.Mesh(this.mesh.geometry, this.mat); m.frustumCulled = false; s.add(m);
    if (this.env) this.env.dispose();
    this.env = this.pmrem.fromScene(s, 0, 0.1, 100); this.u.gmix.value = 0;
    g.scene.environment = this.env.texture; g.scene.environmentIntensity = T.env;
    g.dirtyStatic();
  }
}
