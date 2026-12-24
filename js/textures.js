// Tileable ground materials rendered on the GPU: albedo (gamma 2) and packed normal.xy / height / roughness.
import * as THREE from 'three';
import { FSPass, paced } from './gfx.js';

const N2 = /* glsl */`
precision highp float; varying vec2 vUv;
uint uh(uvec2 q){ q *= uvec2(1597334673u, 3812015801u); uint n = (q.x ^ q.y) * 1597334673u; n ^= n >> 15; return n * 2246822519u; }
float h1(vec2 p){ return float(uh(uvec2(ivec2(p)+4096)))*(1./4294967295.); }
vec2 h2(vec2 p){ return vec2(h1(p), h1(p+vec2(37.,91.))); }
float vn(vec2 p, float P){ vec2 i=floor(p), f=p-i; i+=.5; f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(h1(mod(i,P)),h1(mod(i+vec2(1,0),P)),f.x),mix(h1(mod(i+vec2(0,1),P)),h1(mod(i+vec2(1,1),P)),f.x),f.y); }
float fbm(vec2 u, float P, int o){ float a=.5,s=0.,n=0.; for(int i=0;i<o;i++){ s+=a*vn(u*P+float(i)*17.,P); n+=a; P*=2.; a*=.5; } return s/n; }
// F1, F2, cell id
vec3 vor(vec2 u, float P, float j){ vec2 p=u*P, i=floor(p), f=p-i; float a=9.,b=9.,id=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y); vec2 c=mod(i+g+.5,P); vec2 o=.5+(h2(c)-.5)*j; float d=length(g+o-f); if(d<a){ b=a; a=d; id=h1(c+7.); } else if(d<b) b=d; } return vec3(a,b,id); }
`;
const BODY = {
  sand: `
    vec2 w = u + (vec2(fbm(u,4.,4),fbm(u+.37,4.,4))-.5)*.05;
    float rip = sin((w.y*22. + fbm(u,3.,4)*3.4)*6.2831853); rip = max(rip*.5+.5,0.); rip = pow(rip,1.5);
    float dune = fbm(u,4.,5); float grain = fbm(u,220.,3);
    h = dune*.45 + rip*.10*smoothstep(.35,.65,fbm(u+.2,5.,3)) + grain*.12;
    float pebm = smoothstep(.50,.72,fbm(u+.6,6.,4));
    vec3 v1 = vor(u,64.,.9); float p1 = smoothstep(.34,.12,v1.x)*step(.72,v1.z)*pebm; vec3 v2 = vor(u+.31,130.,.9); float p2 = smoothstep(.36,.14,v2.x)*step(.66,v2.z);
    h += p1*.34 + p2*.13*(.4+pebm);
    a = mix(vec3(.50,.36,.235), vec3(.66,.50,.34), clamp(dune*.7+grain*.5-.08,0.,1.)); a *= .93+.12*rip;
    a = mix(a, mix(vec3(.34,.27,.22),vec3(.62,.54,.46),v1.z*3.-2.15), p1*.85); a = mix(a, vec3(.40,.32,.25)*(.7+v2.z*.6), p2*.6);
    r = .93 - p1*.2;`,
  dirt: `
    vec2 w = u + (vec2(fbm(u,6.,4),fbm(u+.5,6.,4))-.5)*.035;
    vec3 v = vor(w,9.,.95), vv = vor(w+.13,26.,.95); float cr = smoothstep(.0,.085,v.y-v.x), cr2 = smoothstep(.0,.10,vv.y-vv.x);
    float n = fbm(u,8.,6), g = fbm(u,180.,3);
    float crack = min(cr, mix(1.,cr2,smoothstep(.42,.6,fbm(u+.8,5.,3))));
    h = .30 + crack*.32 + n*.26 + g*.10 + v.z*.07;
    vec3 p = vor(u+.2,80.,.9); float pe = smoothstep(.33,.1,p.x)*step(.8,p.z); h += pe*.26;
    a = mix(vec3(.34,.235,.155), vec3(.53,.385,.26), n*.8+g*.3-.1); a *= mix(.42,1.,crack); a *= .9+.2*v.z; a = mix(a, vec3(.47,.41,.35)*(.6+p.z*.5), pe*.8);
    r = .92;`,
  asphalt: `
    float n = fbm(u,5.,6), g = fbm(u,160.,3); vec3 v = vor(u,150.,.95); float ag = smoothstep(.44,.12,v.x);
    vec2 w = u + (vec2(fbm(u,8.,5),fbm(u+.4,8.,5))-.5)*.09; vec3 c = vor(w,4.,.98); float ck = smoothstep(.0,.022,c.y-c.x); vec3 c2 = vor(w+.3,13.,.98); float cm = smoothstep(.55,.68,fbm(u+.15,4.,4)); float ck2 = mix(1.,smoothstep(.0,.05,c2.y-c2.x),cm);
    float crack = min(ck,ck2);
    h = .42 + ag*.18 + g*.07 + n*.12; h *= mix(.35,1.,crack);
    a = vec3(.150,.145,.142)*(.72+.55*n) + ag*(v.z-.35)*vec3(.10,.095,.09); a = mix(a, vec3(.29,.245,.20), smoothstep(.52,.74,fbm(u+.7,6.,5))*.5);
    a *= mix(.32,1.,crack); vec2 ps = abs(fract(u*2.+vec2(.1,.3))-.5); float patchm = step(max(ps.x*1.0,ps.y*1.5),.24)*step(.75,h1(mod(floor(u*2.+vec2(.1,.3)),2.))); a = mix(a, vec3(.085,.083,.085)*(.8+.4*g), patchm*.8);
    r = mix(.86,.74,ag*.5) - patchm*.12;`,
  concrete: `
    float n = fbm(u,5.,6), g = fbm(u,150.,3); vec2 s = abs(fract(u*2.)-.5); float e = .5-max(s.x,s.y); float joint = smoothstep(.0,.007,e); vec2 id = floor(u*2.);
    vec2 w = u + (vec2(fbm(u,9.,5),fbm(u+.4,9.,5))-.5)*.10; vec3 c = vor(w,3.,.98); float ck = mix(1.,smoothstep(.0,.016,c.y-c.x),step(.45,c.z));
    float chip = smoothstep(.62,.70,fbm(u+.3,18.,4))*smoothstep(.05,.0,e);
    h = (.55 + n*.10 + g*.08)*mix(.2,1.,joint)*mix(.4,1.,ck) - chip*.2;
    a = mix(vec3(.36,.335,.30), vec3(.53,.50,.45), n)*(.92+.16*h1(mod(id,2.)+3.)) + (g-.5)*.07; a = mix(a, vec3(.21,.18,.15), smoothstep(.5,.75,fbm(u+.9,7.,5))*.55);
    a *= mix(.38,1.,joint*ck); a = mix(a, vec3(.40,.31,.22), smoothstep(.05,.0,e)*.35);
    r = .86;`,
};
const NRM = { sand: 5.5, dirt: 6.5, asphalt: 4.2, concrete: 4.0 };

// The textures are there at once, for whatever refers to them; they are drawn in short steps, and `ready` tells when that is done.
export function groundTextures(gfx, tick) {
  const S = gfx.q.tex, step = paced(tick), kinds = Object.keys(BODY), set = { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: Math.min(8, gfx.maxAniso) };
  const stack = () => { const t = new THREE.WebGLArrayRenderTarget(S, S, kinds.length); for (const k in set) if (k !== 'depthBuffer') t.texture[k] = set[k]; t.depthBuffer = false; return t; }; // one layer per kind of ground
  const H = new THREE.WebGLRenderTarget(S, S, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }), A = stack(), N = stack(), T = new THREE.WebGLRenderTarget(S, S, set);
  const P = kinds.flatMap((k, i) => {
    const pre = `${N2} void main(){ vec2 u=vUv; vec3 a; float h, r; ${BODY[k]}`;
    return [[new FSPass(pre + ` gl_FragColor = vec4(sqrt(clamp(a,0.,1.)),1.); }`), A, i], [new FSPass(pre + ` gl_FragColor = vec4(h,r,0.,1.); }`), H],
      [new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform float px,k; void main(){ vec4 c=texture2D(t,vUv); float x=texture2D(t,vUv+vec2(px,0.)).r-texture2D(t,vUv-vec2(px,0.)).r, y=texture2D(t,vUv+vec2(0.,px)).r-texture2D(t,vUv-vec2(0.,px)).r; vec3 n=normalize(vec3(-x*k,-y*k,1.)); gl_FragColor=vec4(n.xy*.5+.5,clamp(c.r,0.,1.),c.g); }`,
        { t: { value: H.texture }, px: { value: 1 / S }, k: { value: NRM[k] * S / 1024 } }), N, i]];
  });
  // general purpose tileable noise: R low fbm, G mid fbm, B fine grain, A streak-ish
  P.push([new FSPass(N2 + `void main(){ vec2 u=vUv; gl_FragColor=vec4(smoothstep(.2,.8,fbm(u,4.,6)), smoothstep(.2,.8,fbm(u+.3,16.,5)), fbm(u,128.,2), smoothstep(.25,.75,vn(u*vec2(96.,4.),96.)*.6+vn(u*vec2(200.,8.)+5.,200.)*.4)); }`), T]);
  const draw = async () => {
    await gfx.ready(P.map(p => p[0]), tick); let n = 0;
    for (const [p, to, i] of P) { for (const t of [A, N]) t.texture.generateMipmaps = i === kinds.length - 1; await gfx.paint(p, to, i); p.dispose(); await step(++n / P.length); } H.dispose(); // small versions once, after the last layer
  };
  return { ground: { map: A.texture, nrm: N.texture }, noise: T.texture, ready: draw() };
}

export function canvasTex(w, h, draw, { srgb = true, repeat = false, aniso = 4 } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
