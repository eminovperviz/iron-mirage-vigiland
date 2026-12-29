// The light way of drawing, for televisions, weak phones and old computers (light in config.js). The full materials work out sun, sky, lamps, reflections and fog for every pixel. Here that is done at the
// corners of the triangles, and a pixel takes one picture, one question to the sun's shadow map and some twenty sums: a tenth of the work. The numbers behind it are the same, so both look alike from the sofa.
import * as THREE from 'three';
import { ATMO_GLSL, ENV_LODS, light } from './gfx.js';
import { map as arena } from './map.js';

// What reaches a corner. vL: light from all around, and how much of the sun if nothing is in between; vS: its place in the shadow map, and which way it looks; vF: fog.
// The picture keeps 1/distance times that last number beside its colours: along a flat side this changes evenly, so the last pass can tell the edge of a thing from a letter painted on it (Gfx.#plain).
const CORNER = /* glsl */`
#define lo mediump
${ATMO_GLSL}
uniform samplerCube envCube; uniform float envK, lamps; uniform mat4 sunM; uniform vec4 lampP[4], lampC[4]; uniform vec3 beam;
varying vec4 vS; varying lo vec4 vL, vF;
vec3 byLamps(vec3 w, vec3 n){ // three flashes, and the headlights of the player at night
  vec3 c = vec3(0.);
  for(int i=0;i<4;i++){ vec3 d = lampP[i].xyz - w; float q = dot(d,d) + .01, r = q*lampP[i].w; if(lampC[i].w > 0. && r < 1.){ float s = inversesqrt(q), f = exp2(-.5*lampC[i].w*log2(q))*max(dot(n,d),0.)*s; r = 1. - r*r; if(i > 2) f *= smoothstep(.868, .988, dot(d,beam)*s); c += lampC[i].rgb*f*r*r; } }
  return c;
}
void reach(vec3 w, vec3 n, float ao, vec3 all){
  vL = vec4(all*envK*pow(ao,1.15) + (lamps > 0. ? byLamps(w,n) : vec3(0.)), max(dot(n,atmo[0].xyz),0.)*mix(.55,1.,ao));
  vS = vec4((sunM*vec4(w + n*.08,1.)).xyz, 1. + .4*dot(n,vec3(.6,.3,.74))); vS.z -= .00012; if(clamp(vS.xy,0.,1.) != vS.xy) vS.z = -1.; vF = atmoFog(w);
}`;
const FACE = /* glsl */`
#define lo mediump
uniform lo sampler2DShadow stillMap; uniform lo vec3 sunC; varying vec4 vS; varying lo vec4 vL, vF;`;

const VS = /* glsl */`
${CORNER}
#include <batching_pars_vertex>
#ifdef PLAIN
const vec4 pbr = vec4(1.,1.,0.,1.);
#else
attribute vec4 pbr;
#endif
uniform vec3 diffuse; uniform vec2 uMR; uniform float uDust, uGS, uMud, uGlow; varying vec2 vUv; varying lo vec4 vA;
#ifdef SHINY
varying vec3 vR; varying lo vec3 vG;
#endif
#ifdef SWAY
attribute float sway;
#endif
#ifdef DENTS
uniform vec4 dentP[DENTS], dentD[DENTS]; // where and 1/reach, which way and how deep
void dented(inout vec3 p, inout vec3 n){
  vec3 o = p; for(int i=0;i<DENTS;i++){ float f = 1. - distance(o, dentP[i].xyz)*dentP[i].w; if(f <= 0.) continue; float A = dentD[i].w, j = .5*sin(o.x*21.+o.z*15.)*cos(o.y*19.-o.z*12.), k = .5*sin(o.z*24.+o.y*18.)*cos(o.x*15.+o.y*6.); p += dentD[i].xyz*(A*f*f*(3.-2.*f)*(1.+j*1.3)) + vec3(k*.25,j*.22,j*.25)*(A*f); n += vec3(j*1.3,k*1.3,j-k)*f; }
}
#endif
#ifdef CAR
uniform mat4 part[CAR]; flat varying lo float vT; // body and trim, then the wheels; vT: 2 paint, 1 other parts of the body, 0 wheels
#endif
#ifdef LAYERS
const vec3 LOOK[] = vec3[](KNOWN); flat varying lo float vT; // how open to the sky, how rough, how much metal each picture is; the last one stands for none, just the colours of the corners
#endif
void main(){
  vec3 p = position, N = normal, c = diffuse; float ao = 1., metal = pbr.y*uMR.x, rough = clamp(pbr.x*uMR.y,.05,1.), duster = uDust, scale = uGS;
#ifdef LAYERS
  int bits = int(color.a*65535. + .5), l = bits & 15; vT = float(l); c *= LOOK[l].x; rough = clamp(pbr.x*LOOK[l].y,.05,1.); metal = pbr.y*LOOK[l].z; if(l == LAYERS) duster = .6;
#endif
#ifdef CAR
  bool shell = gl_DrawID == 0, paint = shell && uv.x > 0.; vT = paint ? 2. : shell ? 1. : 0.; if(!paint){ duster = shell ? .24 : .42; scale = shell ? .8 : 1.2; }
  if(shell) dented(p, N); mat4 K = modelMatrix*part[gl_DrawID]; vec3 w = (K*vec4(p,1.)).xyz, n = normalize(mat3(K)*N);
#else
#ifdef DENTS
  dented(p, N);
#endif
#ifdef SWAY
  { vec3 at = instanceMatrix[3].xyz; float t = atmo[3].x; p.xz += sway*p.y*p.y*.10*vec2(sin(t*2.1+at.x*.35)+.5*sin(t*4.7+at.z), cos(t*1.8+at.z*.4)); }
#endif
#ifdef USE_BATCHING
  float id = getIndirectIndex(gl_DrawID); mat4 M = getBatchingMatrix(id); vec3 w = (M*vec4(p,1.)).xyz, n = normalize(mat3(M)*N);
#elif defined(USE_INSTANCING)
  vec3 w = (modelMatrix*(instanceMatrix*vec4(p,1.))).xyz, n = normalize(mat3(modelMatrix)*(mat3(instanceMatrix)*N));
#else
  vec3 w = (modelMatrix*vec4(p,1.)).xyz, n = normalize(mat3(modelMatrix)*N);
#endif
#endif
#ifdef USE_COLOR
  c *= color.rgb;
#endif
#ifdef LAYERS
  ao = max(float(bits >> 4)/4095.,.06);
#elif defined(USE_COLOR_ALPHA)
  ao = max(color.a,.06);
#endif
#ifdef USE_BATCHING_COLOR
  c *= getBatchingColor(id);
#endif
#ifdef USE_INSTANCING_COLOR
  c *= instanceColor;
#endif
#ifdef CAR
  vUv = paint ? uv : vec2(p.x + p.z, p.y + .5*(p.x - p.z))*scale;
#elif defined(LAYERS)
  vUv = l < LAYERS ? uv : vec2(p.x + p.z, p.y + .5*(p.x - p.z))*scale;
#elif defined(USE_MAP)
  vUv = uv;
#else
  vUv = vec2(p.x + p.z, p.y + .5*(p.x - p.z))*scale; // one slanting look at the noise: no side of a box is seen from its edge
#endif
  vec3 all = textureLod(envCube, n, ${ENV_LODS - 1}.).rgb, v = normalize(w - cameraPosition);
#if defined(SWAY) && !defined(TREE)
  c *= mix(.42,1.08,smoothstep(0.,.55,uv.y));
#endif
#ifdef SHINY
  float nv = 1.-abs(dot(n,v)), so = clamp(ao*1.4 - .1,0.,1.); vR = reflect(v,n); vG = vec3(max(sqrt(rough)*${ENV_LODS}. - 1.,0.), (.05 + .95*nv*nv*nv*nv*nv)*so, metal*so);
  #if defined(COAT) && defined(CAR)
  if(paint){ vG.x = .4; vG.y *= step(pbr.x,1.)*COAT; }
  #elif defined(COAT)
  vG.x = .4; vG.y *= step(pbr.x,1.)*COAT;
  #endif
#else
  if(metal > .1) all = mix(all, textureLod(envCube, reflect(v,n), sqrt(rough)*${ENV_LODS}. - 1.).rgb, metal);
#endif
  float dust = clamp(smoothstep(.35,.98,n.y)*.62 + .10 + (uMud > 0.
#ifdef CAR
    && shell
#endif
    ? smoothstep(uMud,.12,p.y)*.95 : 0.),0.,1.)*duster*min(pbr.w,1.)*.5;
#ifdef SNOWED
  dust = max(dust, smoothstep(.28,.62,n.y)*smoothstep(.24,.54,ao)*.94);
#endif
  vA = vec4(c, dust); reach(w, n, ao, all); vL.rgb += pbr.z*uGlow; vL.a *= 1. - .7*metal;
  gl_Position = projectionMatrix*(viewMatrix*vec4(w,1.));
}`;
const FS = /* glsl */`
${FACE}
uniform float uDmg, uIce; varying vec2 vUv; varying lo vec4 vA; uniform lo sampler2D tN;
#ifdef USE_MAP
uniform lo sampler2D map;
#endif
#ifdef USE_ALPHATEST
uniform float alphaTest;
#endif
#ifdef SHINY
uniform samplerCube envCube; uniform float envK; varying vec3 vR; // as precise as at the corners, or the two would not go together
varying lo vec3 vG;
#endif
#if defined(CAR) || defined(LAYERS)
flat varying lo float vT;
#endif
#ifdef LAYERS
uniform lo sampler2DArray stack;
#endif
void main(){
#ifdef CAR
  bool paint = vT > 1.5; lo vec4 t = paint ? texture2D(map, vUv) : texture2D(tN, vUv); lo vec3 a = vA.rgb*(paint ? t.rgb : vec3(.83 + .34*t.r)); lo float d = paint ? vA.a : vA.a*2.*t.g; if(!gl_FrontFacing) a = paint ? INSIDE : a*.1; // one triangle is all paint or none, so the card still knows how fine to look
#else
#ifdef USE_MAP
  lo vec4 t = texture2D(map, vUv); lo vec3 a = t.rgb*vA.rgb; lo float d = vA.a;
  #ifdef USE_ALPHATEST
  if(t.a < alphaTest) discard;
  #endif
  #ifdef TREE
  if(!gl_FrontFacing && vUv.x < .75) a *= vec3(.34,.42,.44);
  #endif
#elif defined(LAYERS)
  bool pic = vT < float(LAYERS) - .5; lo vec4 t = pic ? texture(stack, vec3(vUv, vT)) : texture2D(tN, vUv); lo vec3 a = vA.rgb*(pic ? t.rgb : vec3(.83 + .34*t.r)); lo float d = pic ? vA.a : vA.a*2.*t.g;
#else
  lo vec4 t = texture2D(tN, vUv); lo vec3 a = vA.rgb*(.83 + .34*t.r); lo float d = vA.a*2.*t.g;
#endif
#if defined(DOUBLE_SIDED) && !defined(SWAY)
  if(!gl_FrontFacing) a = INSIDE;
#endif
#endif
  a = mix(a, GRIME, d);
#ifdef CAR
  if(uDmg > .001 && vT > .5){
#else
  if(uDmg > .001){
#endif
    lo vec4 z = texture2D(tN, vUv*1.7 + .3); a = mix(a, vec3(.018,.016,.015), smoothstep(1.02 - uDmg*.95, 1.35 - uDmg*.75, z.r*.55 + z.g*.35 + z.b*.45)*.94); }
  if(uIce > .001) a = mix(a, vec3(.62,.84,.98), uIce*.7);
  lo vec3 c = a*(vL.rgb + sunC*(vL.a*texture(stillMap, vS.xyz)));
#ifdef PANE
  c *= .5;
#endif
#ifdef SHINY
  c += textureLod(envCube, vR, vG.x).rgb*envK*mix(vec3(vG.y), a, vG.z);
#endif
#ifdef PANE
  gl_FragColor = vec4(mix(c, vF.rgb*.5, vF.a), .5);
#else
  gl_FragColor = vec4(mix(c, vF.rgb, vF.a), gl_FragCoord.w*vS.w);
#endif
}`;

// Stands in for the material of kit.js, with the same handles: color, map, userData.u. Everything but its colour is shared with its twins.
class Light extends THREE.ShaderMaterial {
  constructor(uniforms, o) { super({ uniforms, vertexShader: VS, fragmentShader: FS, ...o }); this.made = o; this.userData.u = uniforms; }
  get map() { return this.uniforms?.map?.value || null; }
  get color() { return this.uniforms.diffuse.value; }
  twin(own = {}) { const c = new Light({ ...this.uniforms, diffuse: { value: this.color.clone() }, ...own }, this.made); c.side = this.side; c.shadowSide = this.shadowSide; return c; }
}
export function lightMaterial(noise, { map, color = 0xffffff, side = THREE.FrontSide, alphaTest = 0, metal = 1, rough = 1 } = {}, { dust = .6, clear = 0, grimeScale = .35, mud = 0, glass = false, packed = false, shiny = false, sway = false, plain = sway, dents = null, parts = null, stack = null, snow = 0, tree = false } = {}) { // dents: { dentP, dentD }, parts: the matrices of a whole car (vehicles.js), stack: { map, look }, several pictures and what is known of them (placed.js)
  const v = value => ({ value }), defines = { GRIME: arena.soil.grime, INSIDE: packed ? 'vec3(.055, .052, .048)' : 'a*.1' }; if (shiny || glass) defines.SHINY = ''; if (clear) defines.COAT = clear.toFixed(2); if (glass) defines.PANE = ''; if (sway) defines.SWAY = ''; if (snow) defines.SNOWED = ''; if (plain) defines.PLAIN = ''; if (tree) defines.TREE = ''; if (dents) defines.DENTS = dents.dentP.value.length; if (parts) defines.CAR = parts.length; if (stack) { defines.LAYERS = stack.look.length; defines.KNOWN = [...stack.look, [1, 1, 1]].map(v => `vec3(${v.map(x => x.toFixed(2))})`).join(); }
  const m = new Light({ ...light.u, ...dents, ...(parts && { part: v(parts) }), ...(stack && { stack: v(stack.map) }), tN: v(noise), ...(map && { map: v(map) }), diffuse: v(new THREE.Color(color)), uMR: v(new THREE.Vector2(metal, rough)), uDust: v(dust), uGS: v(grimeScale), uMud: v(mud), uGlow: v(1), uDmg: v(0), uIce: v(0), uGrime: v(1), ...(alphaTest && { alphaTest: v(alphaTest) }) },
    { defines, side, alphaTest, vertexColors: !plain || tree, ...(glass && { transparent: true, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthWrite: false }) });
  m.shadowSide = THREE.DoubleSide; return m;
}

// The ground: one picture of everything on it, painted once (terrain.js), and close up the grain of its four kinds, lit by the sun of the hour already. The ring around it also has the rock of its cliffs.
export const GRAIN = 11, ROCK = 41; // metres that one picture of them covers
export const groundMaterial = (base, kinds, grain, rock) => new THREE.ShaderMaterial({ defines: rock ? { RING: '' } : arena.snow ? { ICY: '' } : {}, uniforms: { ...light.u, base: { value: base }, kinds: { value: kinds }, grain: { value: grain }, ...(rock && { rock }) }, vertexShader: /* glsl */`
${CORNER}
uniform sampler2D kinds; varying vec2 vUv, vP; varying lo vec4 vK;
#ifdef RING
varying vec3 vQ;
#endif
#ifdef ICY
varying lo vec3 vI; // the sky in the ice
#endif
void main(){
  vUv = uv; vP = position.xz/${GRAIN}.; vK = textureLod(kinds, uv, 0.)*2.5;
#ifdef RING
  float r = length(position.xz); vQ = vec3(uv.x*${Math.round(3000 / ROCK)}., (position.y + r*.35)/${ROCK}., smoothstep(.12,.5,1.-normal.y)*smoothstep(1500.,500.,r));
#endif
#ifdef ICY
  vec3 v = normalize(position - cameraPosition); float nv = 1. - abs(dot(v, normal)); vI = textureLod(envCube, reflect(v, normal), 1.5).rgb*(envK*vK.w*.4*(.04 + .8*nv*nv*nv*nv*nv));
#endif
  reach(position, normal, 1., textureLod(envCube, normal, ${ENV_LODS - 1}.).rgb*1.04); gl_Position = projectionMatrix*(viewMatrix*vec4(position,1.));
}`, fragmentShader: /* glsl */`
${FACE}
uniform lo sampler2D base, grain; varying vec2 vUv, vP; varying lo vec4 vK;
#ifdef RING
uniform lo sampler2D rock; varying vec3 vQ;
#endif
#ifdef ICY
varying lo vec3 vI;
#endif
void main(){
  lo vec4 b = texture2D(base, vUv); lo float d = dot(texture2D(grain, vP), vK);
#ifdef RING
  d = mix(d, dot(texture2D(rock, vQ.xy).rgb, vec3(.6,1.2,.8)), vQ.z);
#endif
  lo vec3 a = mix(b.rgb, vec3(.52,.49,.43), smoothstep(.3,.6,b.a)*.88);
  a *= vL.rgb*(.6 + .4*d) + sunC*(vL.a*d*texture(stillMap, vS.xyz));
#ifdef ICY
  a += vI;
#endif
  gl_FragColor = vec4(mix(a, vF.rgb, vF.a), gl_FragCoord.w*vS.w);
}` });

// Shadows of what moves: a soft shape for each thing, as long as the sun is low, and darkest right below it. They lie on the ground, whose heights are in a picture, or on the plane of the wheels where that is
// something else, a ramp for example. All of them in one draw, instead of a second look at the whole neighbourhood from the sun.
const EACH = 12, MOST = 80;
export class Blobs {
  constructor(scene, h, n, cell) { // heights of the ground, n x n of them
    const X = 4, Z = 9, p = [], I = [], g = this.g = new THREE.InstancedBufferGeometry(), t = new THREE.DataTexture(h, n, n, THREE.RedFormat, THREE.FloatType); t.needsUpdate = true;
    for (let z = 0; z <= Z; z++) for (let x = 0; x <= X; x++) p.push(x / X, 0, z / Z); for (let z = 0; z < Z; z++) for (let x = 0; x < X; x++) { const a = z * (X + 1) + x; I.push(a, a + X + 1, a + 1, a + 1, a + X + 1, a + X + 2); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I); this.b = new THREE.InstancedInterleavedBuffer(new Float32Array(EACH * MOST), EACH); this.b.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 3; i++) g.setAttribute('a' + i, new THREE.InterleavedBufferAttribute(this.b, 4, i * 4)); this.n = 0;
    const m = this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, uniforms: { ...light.u, high: { value: t } }, vertexShader: /* glsl */`
#define lo mediump
${ATMO_GLSL}
uniform highp sampler2D high; uniform samplerCube envCube; uniform float envK; uniform mat4 sunM; uniform vec3 sunC;
attribute vec4 a0, a1, a2; varying vec2 vP; varying lo vec4 vH, vF; varying lo vec3 vE; varying vec3 vS;
float at(ivec2 c){ return texelFetch(high, clamp(c, 0, ${n - 1}), 0).r; }
float ground(vec2 p){ vec2 q = p*${(1 / cell).toFixed(4)} + ${((n - 1) / 2).toFixed(1)}, f = fract(q); ivec2 c = ivec2(floor(q)); float x = at(c + ivec2(1,0)), z = at(c + ivec2(0,1)); return f.x + f.y < 1. ? mix(0., x, f.x) + z*f.y + at(c)*(1.-f.x-f.y) : at(c + ivec2(1))*(f.x+f.y-1.) + z*(1.-f.x) + x*(1.-f.y); }
void main(){ // a0: place, on a plane of its own? a1: heading, half width and length; a2: height, distance to the ground, slope of the plane
  vec3 L = atmo[0].xyz; vec2 s = -L.xz/max(length(L.xz), 1e-3), t = vec2(-s.y, s.x), f = a1.xy, r = vec2(f.y,-f.x), H = a1.zw; float cot = length(L.xz)/max(L.y,.05), len = min(a2.x*cot, 5. + a2.x*1.5), off = min(a2.y*cot, 14.), m = .5 + a2.y*.2;
  float ex = abs(dot(s,r))*H.x + abs(dot(s,f))*H.y + m, et = abs(dot(t,r))*H.x + abs(dot(t,f))*H.y + m; vec2 d = s*mix(-ex, ex + len + off, position.z) + t*mix(-et, et, position.x), w = a0.xz + d;
  vP = vec2(dot(d,r), dot(d,f)); vH = vec4(H, dot(s,r)*len, dot(s,f)*len); float sun = dot(sunC, vec3(.3,.6,.1))*L.y, all = dot(textureLod(envCube, vec3(0.,1.,0.), ${ENV_LODS - 1}.).rgb, vec3(.3,.6,.1))*envK; vE = vec3(sun/(sun + all), off/max(len,.1), a2.y);
  vec3 p = vec3(w.x, a0.w > .5 ? a0.y - dot(d, a2.zw) : ground(w), w.y); p.y += .035; vF = atmoFog(p); vS = (sunM*vec4(p + vec3(0.,.08,0.),1.)).xyz; vS.z -= .0002; gl_Position = projectionMatrix*(viewMatrix*vec4(p,1.));
}`, fragmentShader: /* glsl */`
#define lo mediump
uniform lo sampler2DShadow stillMap; varying vec2 vP; varying lo vec4 vH, vF; varying lo vec3 vE; varying vec3 vS;
lo float box(lo vec2 p, lo vec2 h){ p = abs(p) - h + .3; return length(max(p, 0.)) + min(max(p.x, p.y), 0.) - .3; }
void main(){
  lo vec2 p = vP - vH.zw*vE.y; lo float t = clamp(dot(p, vH.zw)/max(dot(vH.zw, vH.zw), .01), 0., 1.), soft = .12 + t*.3 + vE.z*.12;
  lo float a = smoothstep(soft, -soft, box(p - vH.zw*t, vH.xy*(1. - .3*t)))*vE.x*(1. - .35*t)*texture(stillMap, vS), b = smoothstep(.45, -.5, box(vP, vH.xy))*.8*max(1. - vE.z*1.4, 0.);
  a = 1. - (1. - a)*(1. - b); gl_FragColor = vec4(vF.rgb*(vF.a*a), a);
}` })); m.frustumCulled = false; m.renderOrder = 890; scene.add(m);
  }
  add(x, y, z, fx, fz, hx, hz, high, up = 0, plane) { // plane: the direction that is up, for a thing that does not stand on the bare ground
    if (this.n >= MOST) return; const A = this.b.array, o = this.n++ * EACH, l = Math.hypot(fx, fz) || 1; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = plane ? 1 : 0; A[o + 4] = fx / l; A[o + 5] = fz / l; A[o + 6] = hx; A[o + 7] = hz; A[o + 8] = high; A[o + 9] = up; A[o + 10] = plane ? plane.x / plane.y : 0; A[o + 11] = plane ? plane.z / plane.y : 0;
  }
  send() { const { n, b, g } = this; g.instanceCount = n; this.mesh.visible = n > 0; b.clearUpdateRanges(); b.addUpdateRange(0, n * EACH); b.needsUpdate = true; this.n = 0; }
}
