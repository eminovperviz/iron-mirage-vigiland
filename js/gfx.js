// Renderer, atmosphere fog, two-cascade sun shadows and the HDR post chain.
import * as THREE from 'three';
import { clamp } from './util.js';
import { TV } from './config.js';
import { lookFrom } from './lod.js';

// ---- shared atmosphere block: one Float32Array, passed by reference to every material ----
// [sunDir.xyz, density] [fogColor.rgb, heightFalloff] [sunFog.rgb, power] [time, wind, night, 0]
export const atmo = new Float32Array(16);

const ATMO_FN = /* glsl */`
uniform vec4 atmo[4];
vec4 atmoFog(vec3 wpos){
  vec3 v = wpos - cameraPosition; float d = length(v); vec3 dir = v / max(d, 1e-3);
  float b = atmo[1].w; float k = b * v.y;
  float h = abs(k) > 1e-3 ? (1.0 - exp(-clamp(k,-20.,40.))) / k : 1.0;
  float od = d * atmo[0].w * exp(-b * max(cameraPosition.y, 0.0)) * h;
  float f = 1.0 - exp(-od - pow(d * atmo[0].w * 0.55, 2.0));
  float s = pow(max(dot(dir, atmo[0].xyz), 0.0), atmo[2].w);
  return vec4(mix(atmo[1].rgb, atmo[2].rgb, s), clamp(f, 0.0, 1.0));
}`;
export const ATMO_GLSL = ATMO_FN;
export const light = { on: false, u: null }; // the light way of drawing (light.js) and what all of its materials share

export const ENV_LODS = 5; // roughness of level n is ((n + 1) / 5)^2
function patchChunks() {
  const C = THREE.ShaderChunk;
  C.fog_pars_vertex = `#ifdef USE_FOG\n varying vec3 vFogW;\n#endif`;
  C.fog_vertex = `#ifdef USE_FOG\n vFogW = cameraPosition + mvPosition.xyz * mat3(viewMatrix);\n#endif`;
  C.fog_pars_fragment = `#ifdef USE_FOG\n uniform vec3 fogColor; uniform float fogDensity; varying vec3 vFogW;\n${ATMO_FN}\n#endif`;
  C.fog_fragment = `#ifdef USE_FOG\n { vec4 af = atmoFog(vFogW); gl_FragColor.rgb = mix(gl_FragColor.rgb, af.rgb, af.a); }\n#endif`;
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) u.atmo = { value: atmo }; }

  // Sun shadows: the 3x3 soft box of PCFSoft from four hardware-filtered compares instead of sixteen packed reads, same result.
  C.shadowmap_pars_fragment += /* glsl */`
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
  uniform highp sampler2DShadow stillMap, movingMap; // one by one: see Gfx.#lights()
  float softBox( highp sampler2DShadow m, vec2 size, vec3 c ) {
    if ( c.z > 1. || clamp( c.xy, 0., 1. ) != c.xy ) return 1.;
    vec2 t = c.xy * size - .5, f = fract( t ), wa = 2. - f, wb = 1. + f; t = floor( t );
    vec2 a = ( t - .5 + 1. / wa ) / size, b = ( t + 1.5 + f / wb ) / size;
    #define SH( p ) textureLod( m, vec3( p, c.z ), 0. )
    return ( wa.y * ( wa.x * SH( a ) + wb.x * SH( vec2( b.x, a.y ) ) ) + wb.y * ( wa.x * SH( vec2( a.x, b.y ) ) + wb.x * SH( b ) ) ) / 9.;
  }
#endif`;
  // Lamps that are off cost one comparison. Light 0 is the sun with the static world shadow; light 1 only carries the shadow map of moving things.
  const src = C.lights_fragment_begin, at = m => src.indexOf(`#if ( ${m} > 0 )`), RE = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
  const lamps = (N, T, v) => /* glsl */`
#if ( ${N} > 0 ) && defined( RE_Direct )
  ${T} ${v};
  #pragma unroll_loop_start
  for ( int i = 0; i < ${N}; i ++ ) {
    ${v} = ${v}s[ i ];
    if ( ${v}.color.r + ${v}.color.g + ${v}.color.b > 0. ) { get${T}Info( ${v}, geometryPosition, directLight ); if ( directLight.visible ) ${RE} }
  }
  #pragma unroll_loop_end
#endif
`;
  C.lights_fragment_begin = src.slice(0, at('NUM_POINT_LIGHTS')) + lamps('NUM_POINT_LIGHTS', 'PointLight', 'pointLight') + lamps('NUM_SPOT_LIGHTS', 'SpotLight', 'spotLight') + /* glsl */`
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
  {
    getDirectionalLightInfo( directionalLights[ 0 ], directLight );
    float nl = dot( geometryNormal, directLight.direction );
    #ifdef USE_CLEARCOAT
    nl = max( nl, dot( geometryClearcoatNormal, directLight.direction ) );
    #endif
    if ( nl > 0. ) {
      #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
      if ( receiveShadow ) {
        float sh = softBox( stillMap, directionalLightShadows[ 0 ].shadowMapSize, vDirectionalShadowCoord[ 0 ].xyz + vec3( 0., 0., directionalLightShadows[ 0 ].shadowBias ) );
        if ( sh > 0. ) sh = min( sh, softBox( movingMap, directionalLightShadows[ 1 ].shadowMapSize, vDirectionalShadowCoord[ 1 ].xyz + vec3( 0., 0., directionalLightShadows[ 1 ].shadowBias ) ) );
        directLight.color *= sh;
      }
      #endif
      ${RE}
    }
  }
#endif
` + src.slice(at('NUM_RECT_AREA_LIGHTS'));
  // Reflections and sky light: one read each from a real cube map with rough levels, instead of several from three's packed atlas.
  C.envmap_physical_pars_fragment = /* glsl */`
#ifdef USE_ENVMAP
  uniform samplerCube envCube;
  vec3 getIBLIrradiance( const in vec3 normal ) { return PI * envMapIntensity * textureLod( envCube, inverseTransformDirection( normal, viewMatrix ), ${ENV_LODS - 1}. ).rgb; }
  vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
    vec3 r = normalize( mix( reflect( - viewDir, normal ), normal, roughness * roughness ) );
    return envMapIntensity * textureLod( envCube, inverseTransformDirection( r, viewMatrix ), sqrt( roughness ) * ${ENV_LODS}. - 1. ).rgb;
  }
#endif`;
  // roughness, metal and occlusion always share one picture here
  C.metalnessmap_fragment = C.metalnessmap_fragment.replace('texture2D( metalnessMap, vMetalnessMapUv )', 'texelRoughness');
  C.aomap_fragment = C.aomap_fragment.replace('texture2D( aoMap, vAoMapUv )', 'texelRoughness');
}
patchChunks();

// Long work in steps. tick(p) comes from the caller, p from 0 to 1: it answers with a promise when the page should have its turn. Asked every other millisecond at most.
export const paced = tick => { let t = 0; return p => { const now = performance.now(); if (!tick || now - t < 2) return null; t = now; return tick(p); }; };
const line = new MessageChannel(), due = []; line.port1.onmessage = () => due.shift()(); const breathe = () => new Promise(r => { due.push(r); line.port2.postMessage(0); }); // back as soon as the page has had its turn
const nap = n => n < 9 ? breathe() : new Promise(r => setTimeout(r, 4)); // between two questions about something that is often done at once
const forget = (r, what) => { const gl = r.getContext(); gl.invalidateFramebuffer(gl.FRAMEBUFFER, [gl[what]]); };
const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export class FSPass {
  constructor(frag, uniforms = {}, opts = {}) {
    this.mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, ...opts });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
    this.scene = new THREE.Scene(); this.scene.add(new THREE.Mesh(g, this.mat)); this.scene.children[0].frustumCulled = false;
    this.cam = new THREE.Camera(); this.u = uniforms;
  }
  ask(r, target) { r.setRenderTarget(target); r.compile(this.scene, this.cam); r.setRenderTarget(null); } // its shader, without waiting; the canvas (null) needs another one than a picture
  // fresh: every pixel is about to be written, so a tiled GPU need not load the old ones
  render(r, target, fresh, layer) { r.setRenderTarget(target, layer); if (fresh && target) forget(r, 'COLOR_ATTACHMENT0'); r.render(this.scene, this.cam); }
  dispose() { this.mat.dispose(); this.scene.children[0].geometry.dispose(); }
}

const LUMA = `float luma(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }`;
// from light to the colours of a screen
const GRADE = /* glsl */`
      vec3 agx(vec3 v){
        v = mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104) * v;
        v = clamp((log2(max(v,1e-10)) + 12.47393) / 16.5, 0., 1.);
        vec3 x2=v*v, x4=x2*x2; v = 15.5*x4*x2 - 40.14*x4*v + 31.96*x4 - 6.868*x2*v + .4298*x2 + .1191*v - .00232;
        float l = luma(v); v = pow(max(v,0.), vec3(1.22, 1.24, 1.28)) * vec3(1.07,1.045,1.02); v = l + 1.32*(v - l) ;
        v = mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116) * v;
        return clamp(v, 0., 1.); }
      vec3 grade(vec3 col, out float l){
        col = agx(col*1.12);
        col = pow(col, vec3(1./1.02));
        l = luma(col); col = mix(col*vec3(.94,1.,1.07), col*vec3(1.04,1.005,.95), smoothstep(.05,.75,l));
        return mix(col, col*col*(3.-2.*col), .28); }`;
const LEVELS = 5; // bloom, from a quarter of the picture down
// Edge smoothing without multisampling, after FXAA 3.11 quality: walk along the edge to both of its ends, then blend across it by how far the pixel is
// from the nearer one. Works on the HDR picture, so brightness is compared as the eye will see it and bright sky does not eat thin things.
const FXAA = /* glsl */`
      #define EDGES
      const float WALK[6] = float[6](1.5, 2., 2., 2., 4., 8.);
      float tl(vec3 c){ float l = luma(c)*ex; return sqrt(l/(1.+l)); }
      vec3 edges(vec2 uv, vec3 m, vec3 n, vec3 s, vec3 e, vec3 w){
        float lM = tl(m), lN = tl(n), lS = tl(s), lE = tl(e), lW = tl(w), hi = max(lM, max(max(lN,lS), max(lE,lW))), rg = hi - min(lM, min(min(lN,lS), min(lE,lW)));
        if(rg < max(.035, hi*.11)) return m;
        float a = tl(T(uv+px*vec2(-1.,1.))), b = tl(T(uv+px)), c = tl(T(uv-px)), d = tl(T(uv+px*vec2(1.,-1.)));
        bool flat_ = abs(a+c-2.*lW) + 2.*abs(lN+lS-2.*lM) + abs(b+d-2.*lE) >= abs(a+b-2.*lN) + 2.*abs(lW+lE-2.*lM) + abs(c+d-2.*lS);
        float l1 = flat_ ? lS : lW, l2 = flat_ ? lN : lE; bool first = abs(l1-lM) >= abs(l2-lM); float g = .25*max(abs(l1-lM), abs(l2-lM)), mid = .5*(lM + (first ? l1 : l2));
        vec2 over = (flat_ ? vec2(0., px.y) : vec2(px.x, 0.))*(first ? -1. : 1.), go = flat_ ? vec2(px.x, 0.) : vec2(0., px.y);
        #define AT(p) (.5*(tl(T(p)) + tl(T((p)+over))) - mid)
        float n1 = 1., n2 = 1., d1 = AT(uv-go), d2 = AT(uv+go);
        for(int i=0;i<6;i++){ bool r1 = abs(d1) < g, r2 = abs(d2) < g; if(!r1 && !r2) break; if(r1){ n1 += WALK[i]; d1 = AT(uv-go*n1); } if(r2){ n2 += WALK[i]; d2 = AT(uv+go*n2); } }
        float k = ((n1 < n2 ? d1 : d2) < 0.) != (lM < mid) ? .5 - min(n1,n2)/(n1+n2) : 0., q = clamp(abs((2.*(lN+lS+lE+lW)+a+b+c+d)/12. - lM)/rg, 0., 1.); q = q*q*(3.-2.*q); k = max(k, q*q*.7);
        vec3 o = flat_ ? (first ? s : n) : (first ? w : e); float wm = (1.-k)/(1.+luma(m)*ex), wo = k/(1.+luma(o)*ex); return (m*wm + o*wo)/(wm + wo);
      }`;

export class Gfx {
  constructor(canvas, q) {
    this.q = q; light.on = !!q.light;
    // the canvas only ever receives the finished picture: no depth, no alpha to blend with the page
    const context = canvas.getContext('webgl2', { alpha: false, depth: false, stencil: false, antialias: false, powerPreference: q.phone ? 'default' : 'high-performance' });
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, context, antialias: false, alpha: false, depth: false, stencil: false });
    for (const e of ['KHR_parallel_shader_compile', 'WEBGL_multi_draw']) r.extensions.has(e); // asked while the card has nothing to do: later on the answer waits for all that is in its queue
    r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false; r.autoClear = false;
    this.scene = new THREE.Scene(); this.scene.fog = new THREE.FogExp2(0xffffff, 0.001);
    this.cams = [0, 1].map(() => new THREE.PerspectiveCamera(62, 1, 0.25, 2600)); this.camera = this.cams[0]; this.n = 1; this.rows = false; // the second camera is for two players at one screen
    const most = this.maxAniso = Math.min(q.aniso || 16, r.capabilities.getMaxAnisotropy()); r.capabilities.getMaxAnisotropy = () => most; // for every picture, whatever it asks for: on ground seen at a low angle each read costs as often
    this.scale = 1; this.cool = 1; // the size gives way when frames come late, and when the phone gets warm
    r.setOpaqueSort((a, b) => a.renderOrder - b.renderOrder || a.material.id - b.material.id || a.z - b.z || a.id - b.id); // one material after the other, as each new one takes time to set up; then near things first: what they hide is never shaded
    this.#lights(); this.#post();
    this.shock = []; this.fxFlash = 0; this.fade = 0;
  }

  #lights() {
    const s = this.scene, q = this.q;
    this.sun = new THREE.DirectionalLight(0xffffff, 5); this.sunDyn = new THREE.DirectionalLight(0xffffff, 0.0001);
    const suns = light.on ? [this.sun] : [this.sun, this.sunDyn]; for (const l of suns) { l.castShadow = true; s.add(l, l.target); } // light: things that move have a soft patch below them instead of a shadow map
    const set = (l, size, map, near, far) => { const c = l.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.near = near; c.far = far; c.updateProjectionMatrix(); l.shadow.mapSize.set(map, map); };
    set(this.sun, 262, q.staticShadow, 10, 900); set(this.sunDyn, 58, q.shadow, 10, 400);
    this.sun.shadow.bias = -0.00012; this.sun.shadow.normalBias = 0.08; this.sun.shadow.radius = 1.6; this.sun.shadow.autoUpdate = false;
    this.sunDyn.shadow.bias = -0.0002; this.sunDyn.shadow.normalBias = 0.035; this.sunDyn.shadow.radius = 1.6;
    for (const l of suns) l.shadow.map = this.#depthMap(l.shadow.mapSize.x); // depth pictures with hardware comparison
    this.dyn = [{ map: this.sunDyn.shadow.map, matrix: this.sunDyn.shadow.matrix }];
    this.envCube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, depthBuffer: false }); for (let i = 0; i < 9; i++) this.envCube.texture.mipmaps.push({});
    // Every lit shader reads them and the sky cube, and all materials share these three: so each player's picture can bring its own map. Three would give every material a copy.
    // The two shadow maps are no list: Chromium up to 138 does not notice which places a list of such maps is given, and then refuses to draw all that reads them. No ground, no cars; on televisions and some Android phones.
    const lit = this.lit = { stillMap: { value: this.sun.shadow.map.depthTexture }, movingMap: { value: this.sunDyn.shadow.map?.depthTexture }, envCube: { value: this.envCube.texture } }, { clone } = THREE.UniformsUtils;
    THREE.UniformsUtils.clone = u => { const c = clone(u); return u.directionalLights ? Object.assign(c, lit) : c; };
    if (light.on) light.u = { atmo: { value: atmo }, stillMap: lit.stillMap, envCube: lit.envCube, envK: { value: 1 }, sunM: { value: this.sun.shadow.matrix }, sunC: { value: new THREE.Color() }, lamps: { value: 0 }, lampP: { value: new Float32Array(16) }, lampC: { value: new Float32Array(16) }, beam: { value: new THREE.Vector3() } };
    this.points = [];
    for (let i = 0; i < 3; i++) { const p = new THREE.PointLight(0xffaa55, 0, 46, 1.7); p.userData.t = 0; if (!light.on) s.add(p); this.points.push(p); }
    this.head = new THREE.SpotLight(0xffe2b8, 0, 75, 0.52, 0.7, 1.3); if (!light.on) s.add(this.head, this.head.target);
    this.staticCasters = new Set(); this.dynCasters = new Set(); this.casting = this.dynCasters; this.onView = []; this.staticDirty = true; this.staticCool = 0; this.part = null;
    // A caster may name the geometry its shadow is made from (userData.shade): one level that suits the shadow map, whatever the picture shows or hides.
    // Each kind of mesh, with and without colours of its copies, has a depth material of its own: with one for all, three looks up its program again at every change from one kind to another.
    const sm = this.renderer.shadowMap, draw = sm.render, flat = [0, 1, 2, 3].map(() => new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })), L = []; sm.render = (lights, scene, cam) => {
      const all = this.casting !== this.dynCasters; if (light.on && !all) return; L.length = 0; for (const m of this.casting) {
        const batch = m.isBatchedMesh, u = m.userData; if (u.flat === undefined) { u.flat = (batch || m.isInstancedMesh) && ![m.material].flat().some(q => q.alphaTest > 0); if (u.flat) m.customDepthMaterial = flat[(batch ? 0 : 1) + (m.instanceColor || m._colorsTexture ? 2 : 0)]; } if (!u.shade && !batch) continue;
        L.push(m); u.shape = m.geometry; u.shown = m.visible; m.geometry = u.shade || m.geometry; m.visible = all || !batch || m.casts(this.sunDyn.target.position);
      }
      draw.call(sm, lights, scene, cam); for (const m of L) { m.geometry = m.userData.shape; m.visible = m.userData.shown; }
    };
  }
  #depthMap(n) { const t = new THREE.WebGLRenderTarget(n, n, { format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: new THREE.DepthTexture(n, n, THREE.UnsignedShortType) }), d = t.depthTexture, r = this.renderer, gl = r.getContext(); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
    r.setRenderTarget(t); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, null, 0); gl.deleteTexture(r.properties.get(t.texture).__webglTexture); r.clear(); r.setRenderTarget(null); return t; } // the colours three makes along with it are never read: up to 16 MB
  flash(pos, color, intensity, time = 0.35) {
    let p = this.points[0]; for (const o of this.points) if (o.intensity < p.intensity) p = o;
    if (p.intensity > intensity) return;
    p.position.copy(pos); p.color.set(color); p.intensity = intensity; p.userData.decay = intensity / time;
  }
  setSun(dir) { this.sunDir = dir.clone(); }
  // World meshes are drawn once into the big shadow map; call this when one of them changes. With a sphere only its shadow is drawn again, not the whole desert.
  dirtyStatic(s) {
    this.staticDirty = true; if (!s || this.part === null) { this.part = null; return; } // null: everything, undefined: nothing yet, or [left, bottom, right, top] as the sun sees it
    const v = s.center.clone().applyMatrix4(this.sun.shadow.camera.matrixWorldInverse), r = s.radius + .7, p = this.part || [1e9, 1e9, -1e9, -1e9]; this.part = [Math.min(p[0], v.x - r), Math.min(p[1], v.y - r), Math.max(p[2], v.x + r), Math.max(p[3], v.y + r)];
  }
  #bake() {
    const { map, camera: c } = this.sun.shadow, p = this.part, n = map.width, k = n / (c.right - c.left); this.part = undefined; this.staticDirty = false; this.staticCool = .25; map.scissorTest = !!p; c.userData.cut = null; if (!p) return;
    const [x, y, X, Y] = p.map((v, i) => clamp((i < 2 ? Math.floor : Math.ceil)((v - c.left) * k), 0, n)); map.scissor.set(x, y, Math.max(0, X - x), Math.max(0, Y - y)); c.userData.cut = new THREE.Matrix4().makeOrthographic(p[0], p[2], p[3], p[1], c.near, c.far); // batches leave out what is not in it
  }

  #post() {
    const q = this.q, small = this.renderer.extensions.has('EXT_color_buffer_float') && { format: THREE.RGBFormat, internalFormat: 'R11F_G11F_B10F' }, mk = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, ...small, depthBuffer: false, ...o }); // half the bytes of RGBA16F, which is all that some older phones can paint on
    this.rt = mk({ depthBuffer: true, samples: light.on ? 0 : q.samples, resolveDepthBuffer: false }); this.exposure = 1; if (light.on) return this.#plain(mk);
    this.down = []; this.up = []; for (let i = 0; i < LEVELS; i++) { this.down.push(mk()); this.up.push(mk()); }
    this.rays = [mk(), mk()];
    const T = () => ({ value: null }), V = () => ({ value: new THREE.Vector2() });
    this.pBright = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float ex; ${LUMA}
      vec4 g(vec2 o){ vec3 c = texture2D(t, vUv + o*px).rgb * ex; c = c.r >= 0. && c.g >= 0. && c.b >= 0. ? min(c, vec3(60.)) : vec3(0.); float l = luma(c), k = clamp((l - .85) / 1.4, 0., 1.); return vec4(c*k*k, 1.) / (1. + l*.6); }
      void main(){ vec4 c = g(vec2(-1,-1)) + g(vec2(1,-1)) + g(vec2(-1,1)) + g(vec2(1,1)); gl_FragColor = vec4(c.rgb / c.a, 1.); }`, { t: T(), px: V(), ex: { value: 1 } });
    this.pDown = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
      void main(){ vec3 c = texture2D(t, vUv).rgb*4.; c += texture2D(t, vUv+px*vec2(-1,-1)).rgb; c += texture2D(t, vUv+px*vec2(1,-1)).rgb; c += texture2D(t, vUv+px*vec2(-1,1)).rgb; c += texture2D(t, vUv+px*vec2(1,1)).rgb; gl_FragColor = vec4(c/8., 1.); }`, { t: T(), px: V() });
    this.pUp = new FSPass(`varying vec2 vUv; uniform sampler2D t, b; uniform vec2 px, k;
      void main(){ vec3 c = texture2D(b, vUv+px*vec2(-.85,-.85)).rgb + texture2D(b, vUv+px*vec2(.85,-.85)).rgb + texture2D(b, vUv+px*vec2(-.85,.85)).rgb + texture2D(b, vUv+px*vec2(.85,.85)).rgb;
        gl_FragColor = vec4(texture2D(t, vUv).rgb*k.x + c*.25*k.y, 1.); }`, { t: T(), b: T(), px: V(), k: V() });
    this.pRays = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 sun; uniform float len, foc;
      void main(){ vec2 d = (sun - vUv) * len / 9.; vec3 c = vec3(0.); vec2 p = vUv; float w = 1.; for(int i=0;i<9;i++){ vec2 o = p - sun; c += texture2D(t, clamp(p,.001,.999)).rgb*w*exp(-dot(o,o)*foc); p += d; w *= .93; } gl_FragColor = vec4(c/7., 1.); }`, { t: T(), sun: V(), len: { value: 1 }, foc: { value: 0 } });
    this.pFinal = new FSPass(`varying vec2 vUv; uniform sampler2D t, b, r; uniform vec2 px; uniform float time, sharp, ex, turbo, hurt, flash, frost, fade, rayK, aspect; uniform vec4 sw[4]; uniform vec3 rayC;
      ${LUMA}
      #define T(p) textureLod(t, p, 0.).rgb
      ${q.samples ? '' : FXAA}
      ${GRADE}
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){
        vec2 uv = vUv, c = uv - .5;
        for(int i=0;i<4;i++) if(sw[i].w > 0.){ vec2 d = (uv - sw[i].xy)*vec2(aspect,1.); float l = length(d); float w = smoothstep(.09,0.,abs(l-sw[i].z)); uv -= normalize(d+1e-5)*w*w*sw[i].w; }
        float r2 = dot(c,c);
        vec3 m = T(uv), e = T(uv+vec2(px.x,0.)), w = T(uv-vec2(px.x,0.)), n = T(uv+vec2(0.,px.y)), s = T(uv-vec2(0.,px.y));
        #ifdef EDGES
        m = edges(uv, m, n, s, e, w);
        #endif
        vec3 col = m; float ca = (turbo + hurt)*.004;
        if(ca > 1e-5){ col.r = T(uv + c*ca*r2*6.).r; col.b = T(uv - c*ca*r2*6.).b; }
        if(turbo > .01){ vec3 a = col; float k = turbo*.075*smoothstep(.02,.3,r2); for(int i=1;i<7;i++) a += T(uv - c*k*float(i)/3.); col = a/7.; }
        col *= ex; col += texture2D(b, uv).rgb*.22; if(rayK > 0.) col += texture2D(r, uv).rgb*rayC*rayK;
        // local-contrast sharpen
        vec3 sh = (m - (n+s+e+w)*.25)*ex; col += clamp(sh, -.14, .14)*sharp; col = max(col, 0.);
        col += flash*vec3(1.,.85,.6);
        float l; col = grade(col, l);
        float v = smoothstep(.95,.2, r2*1.75); col *= mix(.62,1.,v);
        col = mix(col, vec3(.55,.03,.01)*(.3+l), hurt*smoothstep(.06,.42,r2));
        col = mix(col, vec3(.72,.9,1.)*(.35+l), frost*smoothstep(.03,.4,r2)*.85);
        col += (h(uv*vec2(913.,717.)+fract(time)) - .5)*.022;
        gl_FragColor = vec4(col*(1.-fade), 1.); }`,
      { t: T(), b: T(), r: T(), px: V(), time: { value: 0 }, sharp: { value: .55 }, ex: { value: 1 }, turbo: { value: 0 }, hurt: { value: 0 }, flash: { value: 0 }, frost: { value: 0 }, fade: { value: 0 }, rayK: { value: 0 }, aspect: { value: 1 }, rayC: { value: new THREE.Color(1, .7, .4) }, sw: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 0, 0)) } });
    this.passes = [this.pBright, this.pDown, this.pUp, this.pFinal, ...q.godrays ? [this.pRays] : []];
  }
  // The light way: no glow around bright things, and the colours come out of a table of 32 x 32 x 32 that the same formula has filled once. Edges are smoothed along their direction, only where one thing ends and another begins:
  // what is painted on a thing comes from a picture and is smooth already. The fourth number of a pixel tells (see light.js).
  #plain(mk) {
    const T = () => ({ value: null }), n = 32; this.down = []; this.up = []; this.rays = [mk(), mk()]; // the last two only stand in for a picture while shaders are made
    const table = new FSPass(`uniform float z; ${LUMA} ${GRADE}
      void main(){ float l; gl_FragColor = vec4(grade(exp2(vec3(floor(gl_FragCoord.xy), z)/${n - 1}.*14. - 10.), l), 1.); }`, { z: { value: 0 } }), look = new THREE.WebGL3DRenderTarget(n, n, n, { depthBuffer: false }); look.texture.minFilter = look.texture.magFilter = THREE.LinearFilter;
    this.look = this.ready([table]).then(() => { for (let i = 0; i < n; i++) { table.u.z.value = i; table.render(this.renderer, look, false, i); } this.renderer.setRenderTarget(null); table.dispose(); });
    this.pFinal = new FSPass(`#define lo mediump
      varying vec2 vUv; uniform lo sampler2D t; uniform lo sampler3D look; uniform vec2 px; uniform lo float sharp, ex, hurt, flash, frost, fade;
      #define T(x, y) texture2D(t, vUv + px*vec2(x, y))
      lo float seen(lo vec4 c){ lo float g = c.g*ex; return g/(g + .35); }
      void main(){
        lo vec4 m = T(0., 0.), a = T(-.5, -.5), b = T(.5, -.5), c = T(-.5, .5), d = T(.5, .5); lo vec3 all = (a.rgb + b.rgb + c.rgb + d.rgb)*.25, col;
        if(abs(a.a + d.a - 2.*m.a) + abs(b.a + c.a - 2.*m.a) > .05*m.a){
          lo float A = seen(a), B = seen(b), C = seen(c), D = seen(d), hi = max(max(A, B), max(C, D)), low = min(min(A, B), min(C, D));
          vec2 g = vec2(C + D - A - B, A + C - B - D); g *= inversesqrt(max(dot(g, g), 1e-5)); lo vec4 e = T(g.x*.5, g.y*.5) + T(-g.x*.5, -g.y*.5), f = T(g.x*1.5, g.y*1.5) + T(-g.x*1.5, -g.y*1.5), h = (e + f)*.25; lo float s = seen(h); col = s < low || s > hi ? e.rgb*.5 : h.rgb;
        } else col = m.rgb + clamp((m.rgb - all)*sharp, -.18*all, .18*all);
        col = max(col*ex, 1e-4) + flash*vec3(1.,.85,.6); col = texture(look, (log2(col) + 10.)*${((n - 1) / n / 14).toFixed(6)} + ${(.5 / n).toFixed(6)}).rgb;
        vec2 o = vUv - .5; lo float r2 = dot(o, o); col *= 1. - .92*max(r2 - .1, 0.);
        if(hurt + frost > 0.){ lo float l = dot(col, vec3(.2126,.7152,.0722)); col = mix(col, vec3(.55,.03,.01)*(.3 + l), hurt*smoothstep(.06,.42,r2)); col = mix(col, vec3(.72,.9,1.)*(.35 + l), frost*smoothstep(.03,.4,r2)*.85); }
        gl_FragColor = vec4(col*(1. - fade), 1.); }`,
      { t: T(), look: { value: look.texture }, px: { value: new THREE.Vector2() }, sharp: { value: .55 }, ex: { value: 1 }, hurt: { value: 0 }, flash: { value: 0 }, frost: { value: 0 }, fade: { value: 0 } });
    this.passes = [this.pFinal];
  }
  #lamps() { // what the light materials share, for this picture
    const u = light.u, P = u.lampP.value, C = u.lampC.value; let n = 0; u.sunC.value.copy(this.sun.color).multiplyScalar(this.sun.intensity / Math.PI); u.envK.value = this.scene.environmentIntensity;
    for (let i = 0; i < 4; i++) { const l = this.points[i] || this.head, k = l.intensity / Math.PI, o = i * 4; C[o + 3] = k > 0 ? l.decay : 0; if (!(k > 0)) continue; n++; l.position.toArray(P, o); P[o + 3] = 1 / l.distance ** 2; C[o] = l.color.r * k; C[o + 1] = l.color.g * k; C[o + 2] = l.color.b * k; }
    u.lamps.value = n; if (this.head.intensity > 0) u.beam.value.subVectors(this.head.position, this.head.target.position).normalize();
  }

  // n: pictures, one for each player: side by side, or one below the other when rows is set
  resize(w, h, n = this.n, rows = this.rows) {
    this.w = w; this.h = h; this.n = n; this.rows = rows; this.fits = false; for (const c of this.cams) { c.aspect = w / (rows ? 1 : n) / (h / (rows ? n : 1)); c.updateProjectionMatrix(); }
  }
  // A canvas turns black with a new size. It gets one just before the next picture, so nobody sees that.
  #fit() {
    this.fits = true; const { w, h, n, rows, q } = this, x = rows ? 1 : n, y = rows ? n : 1, side = Math.min(w, h), lines = q.small ? Math.min(q.px, q.small * (TV ? 1 : Math.max(1, side / 480))) : q.px, dpr = Math.min(window.devicePixelRatio || 1, lines / side) * Math.max(.6, this.scale * this.cool);
    const W = Math.max(8, Math.round(w * dpr / x)), H = Math.max(8, Math.round(h * dpr / y));
    this.renderer.setPixelRatio(1); this.renderer.setSize(W * x, H * y, false);
    this.rt.setSize(W, H); this.pFinal.u.sharp.value = Math.min(1.35, .55 + 2.4 * Math.max(0, 1 - dpr / (window.devicePixelRatio || 1))); // what the stretch to the screen takes away
    if (light.on) return; let a = W >> 1, b = H >> 1; for (let i = 0; i < LEVELS; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.down[i].setSize(a, b); this.up[i].setSize(a, b); }
    for (const r of this.rays) r.setSize(Math.max(2, W >> 2), Math.max(2, H >> 2));
  }

  // Everything the graphics card needs for the stage, in short steps while something else is on the screen: with a tick the page gets its turn in between, without one all comes at once.
  // First all shaders are asked for, so that the driver works on them side by side, then the pictures are sent while it does, then each shader is taken over when it is ready.
  async compile(tick) { try { await this.look; await this.#compile(tick); } catch (e) { this.renderer.setRenderTarget(null); console.warn(e.message); } } // the graphics card has gone, and the page starts anew: see Game.#lost()
  async #compile(tick) {
    const r = this.renderer, step = paced(tick), all = this.#things(), jobs = [], own = [], asked = this.asked ||= new Set(), bare = this.bare ||= Object.create(this.scene, { fog: { value: null } }); // three draws shadows without the fog of the scene, and that is another shader
    const ask = (o, scene, key, make) => { if (asked.has(key)) return; asked.add(key); const q = Object.create(o, { material: { value: make() } }); jobs.push(() => { r.setRenderTarget(this.rt); r.compile({ traverse: f => f(q), traverseVisible() {} }, this.camera, scene); r.setRenderTarget(null); }); }; // three makes them for the target it is drawing to, and the picture is not drawn to the canvas
    for (const o of all) {
      const k = [o.isBatchedMesh ? 1 + !!o._colorsTexture : 0, o.isInstancedMesh ? 1 + !!o.instanceColor : 0, o.geometry.attributes.color?.itemSize].join(), casts = o.castShadow || this.staticCasters.has(o) || this.dynCasters.has(o);
      for (const m of [o.material].flat()) { ask(o, this.scene, m.id + ' ' + k, () => m); if (casts) ask(o, bare, [k, !!m.map, m.alphaTest > 0, m.side, m.shadowSide].join(), () => own[own.push(this.#shade(m)) - 1]); }
    }
    if (light.on) for (const m of new Set(all.flatMap(o => o.material))) if (m.transparent && m.blending !== THREE.CustomBlending) Object.assign(m, { blendSrc: m.premultipliedAlpha ? THREE.OneFactor : THREE.SrcAlphaFactor, blendDst: m.blending === THREE.AdditiveBlending ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, blending: THREE.CustomBlending }); // smoke and light leave the fourth number of a pixel alone
    for (const p of this.passes) if (!asked.has(p)) { asked.add(p); jobs.push(() => p.ask(r, p === this.pFinal ? null : this.rt)); }
    let i = 0; for (const f of jobs) { f(); await step(i++ / jobs.length * .4); } const fresh = this.#keep(); for (const m of own) m.dispose();
    await this.#pictures(all, p => step(.4 + p * .4), !!tick); i = 0; if (fresh.length) await this.#linked(fresh); for (const p of fresh) { p.getUniforms(); await step(.8 + i++ / fresh.length * .2); }
  }
  // Shaders of passes, or of things, that are needed in a moment and never on the canvas: all asked for at once, and nobody waits for one while something else can be done.
  async ready(L, tick) {
    const r = this.renderer, step = paced(tick), P = new Set(); await step(0); for (const x of L) { const o = x.scene || x; r.setRenderTarget(this.rays[0]); r.compile(o, this.camera); r.setRenderTarget(null); o.traverse(m => { if (m.material) P.add(r.properties.get(m.material).currentProgram); }); await step(0); }
    await this.#linked([...P]); for (const p of P) { p.getUniforms(); await step(0); }
  }
  // A pass that is done in many pieces, or many passes: the card has finished one before it gets the next, so that a slow one still draws the menu in between.
  async paint(pass, target, layer) { const r = this.renderer; pass.render(r, target, false, layer); r.setRenderTarget(null); await this.done(); }
  // A shape of 60 MB goes to the card list by list, not in one piece: a thing that is not drawn still sends what it is made of. The index follows when it is drawn.
  async send(shape) {
    const r = this.renderer, g = new THREE.BufferGeometry(), o = new THREE.Mesh(g, new THREE.Material()), s = new THREE.Scene(); o.material.visible = o.frustumCulled = false; o.boundingSphere = new THREE.Sphere(); s.add(o);
    for (const [k, a] of Object.entries(shape.attributes)) { if (a.array.byteLength < 1e6) continue; g.attributes = { [k]: a }; r.setRenderTarget(this.rays[0]); r.render(s, this.camera); r.setRenderTarget(null); await this.done(); } g.attributes = {}; g.dispose();
  }
  #things() { const L = []; this.scene.traverse(o => { if (o.isMesh) L.push(o); }); return L; }
  #shade(m) { return new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: m.map, alphaTest: m.alphaTest, side: m.shadowSide ?? [THREE.BackSide, THREE.FrontSide, THREE.DoubleSide][m.side] }); } // the same as three makes for itself when it draws a shadow
  // Shaders stay for good: otherwise the last car of its kind takes its own along, and the next one waits for them again. Answers with the new ones.
  #keep() { const L = this.renderer.info.programs.filter(p => !p.kept); for (const p of L) { p.kept = true; p.usedTimes++; } return L; }
  // Every picture of the stage that is not on the card yet, one in a step. The card gets time to swallow it: what waits in its queue holds up the menu, too.
  async #pictures(all, step, gently) {
    const r = this.renderer, P = r.properties, T = new Set(), see = t => { if (t?.isTexture && !t.isRenderTargetTexture && t.version && P.get(t).__version !== t.version) T.add(t); }; let i = 0;
    for (const m of new Set(all.flatMap(o => o.material))) { for (const k in m) see(m[k]); const u = P.get(m).uniforms; for (const k in u) for (const t of [u[k].value].flat()) see(t); }
    for (const t of T) { if (gently) await this.done(); r.initTexture(t); await step(++i / T.size); }
  }
  // until the driver has made these shaders: a question about one that is not ready stops the whole page
  async #linked(L, limit = 1e4) {
    if (!this.renderer.extensions.has('KHR_parallel_shader_compile')) return this.done(limit); // it cannot tell, so wait until it has worked off everything
    const t = performance.now(); for (let n = 0; performance.now() - t < limit && !L.every(p => p.isReady()); n++) await nap(n);
  }
  // Each thing on the stage is drawn once, also what is empty or hidden just now, so that the graphics card has it all before the first battle. One triangle does: it is about the
  // buffers and about what the driver makes ready at the first use, not about the picture. In portions of 4 MB, a new shader counts as .8 and each thing as .1. The canvas stays black.
  async rehearse(views, tick) {
    const r = this.renderer, step = paced(tick), all = this.#things(), rt = this.rt, had = this.had ||= new WeakSet(), one = x => !!x && !had.has(x) && !!had.add(x), L = all.filter(one);
    const load = o => { let n = 1e5; for (const m of [o.material].flat()) if (one(r.properties.get(m).currentProgram)) n += 8e5; for (const g of [o.geometry, o.userData.shade, { attributes: { m: o.instanceMatrix, c: o.instanceColor } }]) if (g) for (const a of [...Object.values(g.attributes), g.index]) if (one(a?.data || a)) n += a.array.byteLength; return n; };
    if (!this.fits) { if (tick) await this.done(); this.#fit(); }
    for (let i = 0; i < L.length;) { const part = new Set(); for (let n = 0; i < L.length && n < 4e6; i++) { part.add(L[i]); n += load(L[i]); } this.#sample(part, all, views[0].cam); if (tick) await this.done(); await step(i / L.length * .9); }
    const { fade } = this; this.fade = 1; this.staticCool = 0; rt.viewport.set(0, 0, 8, 8); if (this.q.godrays) this.pRays.render(r, this.rays[1], true); this.render(0, 0, views); rt.viewport.set(0, 0, rt.width, rt.height); this.fade = fade; this.#keep(); // the still shadows and the passes
  }
  #sample(part, all, cam) {
    const r = this.renderer, rt = this.rt, L = [], set = (o, k, v) => { if (o[k] !== undefined) { L.push([o, k, o[k]]); o[k] = v; } };
    this.casting = new Set([...this.staticCasters, ...this.dynCasters]); for (const m of this.casting) m.castShadow = true; this.sun.shadow.needsUpdate = false; this.sunDyn.shadow.autoUpdate = true;
    for (const o of all) {
      const g = o.geometry; set(o, 'visible', true); set(o, 'frustumCulled', false); set(o.layers, 'mask', +part.has(o)); set(o, 'count', 1); set(g, 'instanceCount', 1);
      set(o, 'boundingSphere', o.boundingSphere); // three measures it at the first draw and sorts by it: that must happen when all copies are listed
      if (o.isBatchedMesh) set(o, 'onBeforeRender', o.one); else for (const q of [g, o.userData.shade]) if (q) set(q.drawRange, 'count', 3);
    }
    rt.viewport.set(0, 0, 8, 8); r.setRenderTarget(rt); r.render(this.scene, cam); r.setRenderTarget(null); rt.viewport.set(0, 0, rt.width, rt.height); for (const [o, k, v] of L.reverse()) o[k] = v;
  }
  // until the graphics card has done all it was asked for. Some answer seconds late or never (a desktop shell that draws in software): after fifteen seconds of such waiting nobody asks any more, or the many small steps would add up to minutes
  async done(limit = 5000) {
    const gl = this.renderer.getContext(), s = this.late > 15e3 ? null : gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), t = performance.now(), past = () => performance.now() - t; gl.flush(); if (!s) return nap(9);
    for (let n = 0; gl.clientWaitSync(s, 0, 0) === gl.TIMEOUT_EXPIRED && past() < limit; n++) await nap(n); gl.deleteSync(s); if (past() > 500) this.late = (this.late || 0) + past();
  }

  shockwave(pos, power = 1) { this.shock.push({ pos: pos.clone(), t: 0, power }); if (this.shock.length > 4) this.shock.shift(); }

  #shadows(focus, i) {
    if (light.on) { this.sun.position.copy(this.sunDir).multiplyScalar(450); this.sun.target.position.set(0, 0, 0); return; }
    const D = this.dyn[i] ||= { map: this.#depthMap(this.sunDyn.shadow.mapSize.x), matrix: new THREE.Matrix4() }; this.sunDyn.shadow.map = D.map; this.sunDyn.shadow.matrix = D.matrix; this.lit.movingMap.value = D.map.depthTexture;
    const d = this.sunDir, up = Math.abs(d.y) > 0.98 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
    this.sun.position.copy(d).multiplyScalar(450); this.sun.target.position.set(0, 0, 0);
    // snap the moving cascade to whole texels so shadow edges never crawl
    const right = new THREE.Vector3().crossVectors(up, d).normalize(), u = new THREE.Vector3().crossVectors(d, right);
    const tex = 116 / this.q.shadow, x = Math.round(focus.dot(right) / tex) * tex, y = Math.round(focus.dot(u) / tex) * tex, z = focus.dot(d);
    const c = right.multiplyScalar(x).add(u.multiplyScalar(y)).addScaledVector(d, z);
    this.sunDyn.target.position.copy(c); this.sunDyn.position.copy(c).addScaledVector(d, 200);
  }

  // views: [{ cam, focus, hurt, turbo, frost }, ...], as many as resize() was told
  render(dt, time, views) {
    if (!this.fits) this.#fit(); this.renderer.info.reset(); this.stats = { calls: 0, tris: 0 }; atmo[12] = time; this.staticCool -= dt;
    for (const p of this.points) p.intensity = Math.max(0, p.intensity - (p.userData.decay || 60) * dt); for (const s of this.shock) s.t += dt;
    const now = this.staticDirty && this.staticCool <= 0; this.casting = now ? this.staticCasters : this.dynCasters; if (now) this.#bake();
    for (const m of this.staticCasters) m.castShadow = now; for (const m of this.dynCasters) m.castShadow = !now;
    this.sun.shadow.needsUpdate = now; this.sunDyn.shadow.autoUpdate = !now;
    for (let i = 0; i < this.n; i++) this.#picture(views[i], i, time); this.shock = this.shock.filter(s => s.t < 0.55);
  }
  #picture(view, i, time) {
    const r = this.renderer, { cam, focus } = view; lookFrom(cam, this.rt.height * (light.on ? .5 : 1)); for (const f of this.onView) f(cam.position, focus, view); for (const o of this.scene.children) if (o.isBatchedMesh) o.look(); // everything picks its level for exactly this picture
    this.#shadows(focus, i); if (light.on) this.#lamps(); const c0 = r.info.render.calls, t0 = r.info.render.triangles;
    r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, cam); if (!this.q.samples) forget(r, 'DEPTH_ATTACHMENT');
    this.stats.calls += r.info.render.calls - c0; this.stats.tris += r.info.render.triangles - t0;
    const D = this.down, U = this.up, W = this.rt.width, H = this.rt.height, f = this.pFinal.u, show = () => { r.setViewport(this.rows ? 0 : i * W, this.rows ? (this.n - 1 - i) * H : 0, W, H); this.pFinal.render(r, null); }; // rows are counted from the bottom
    f.t.value = this.rt.texture; f.px.value.set(1 / W, 1 / H); f.ex.value = this.exposure; f.hurt.value = view.hurt; f.flash.value = this.fxFlash; f.frost.value = view.frost; f.fade.value = this.fade; if (light.on) return show();
    this.pBright.u.t.value = this.rt.texture; this.pBright.u.px.value.set(1 / W, 1 / H); this.pBright.u.ex.value = this.exposure; this.pBright.render(r, D[0], true);
    for (let i = 1; i < LEVELS; i++) { this.pDown.u.t.value = D[i - 1].texture; this.pDown.u.px.value.set(1 / D[i - 1].width, 1 / D[i - 1].height); this.pDown.render(r, D[i], true); }
    let last = D[LEVELS - 1];
    for (let i = LEVELS - 2; i >= 0; i--) { const u = this.pUp.u; u.t.value = D[i].texture; u.b.value = last.texture; u.px.value.set(1 / last.width, 1 / last.height); if (i) u.k.value.set(1, .85); else u.k.value.set(1.85, .7225); this.pUp.render(r, U[i], true); last = U[i]; } // the last step also stands in for a half-size level
    f.rayK.value = 0;
    if (this.q.godrays) {
      const s = this.sunDir.clone().multiplyScalar(1000).add(cam.position).project(cam);
      const facing = this.sunDir.dot(cam.getWorldDirection(new THREE.Vector3()));
      if (facing > 0.05) {
        const k = clamp((facing - 0.05) * 2, 0, 1), su = this.pRays.u; su.sun.value.set(s.x * .5 + .5, s.y * .5 + .5);
        su.t.value = D[0].texture; su.len.value = 0.75; su.foc.value = 40; this.pRays.render(r, this.rays[0], true);
        su.t.value = this.rays[0].texture; su.len.value = 0.085; su.foc.value = 0; this.pRays.render(r, this.rays[1], true); f.rayK.value = k * 0.17;
      }
    }
    f.r.value = this.rays[1].texture; f.b.value = U[0].texture; f.time.value = time % 10; f.turbo.value = view.turbo; f.aspect.value = W / H;
    for (let i = 0; i < 4; i++) {
      const s = this.shock[i], v = f.sw.value[i];
      if (!s) { v.w = 0; continue; }
      const p = s.pos.clone().project(cam), dist = Math.max(6, s.pos.distanceTo(cam.position)), k = 1 - s.t / 0.55;
      if (k <= 0 || p.z > 1) { v.w = 0; continue; }
      v.set(p.x * .5 + .5, p.y * .5 + .5, s.t * 34 / dist, 0.035 * k * s.power * Math.min(1, 30 / dist)); // with the distance it gets smaller and bends less, or it swirls on every wall in front of it
    }
    show();
  }
}
