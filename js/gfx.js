// Renderer, atmosphere fog, two-cascade sun shadows and the HDR post chain.
import * as THREE from 'three';
import { clamp } from './util.js';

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

function patchChunks() {
  const C = THREE.ShaderChunk;
  C.fog_pars_vertex = `#ifdef USE_FOG\n varying vec3 vFogW;\n#endif`;
  C.fog_vertex = `#ifdef USE_FOG\n vFogW = cameraPosition + mvPosition.xyz * mat3(viewMatrix);\n#endif`;
  C.fog_pars_fragment = `#ifdef USE_FOG\n uniform vec3 fogColor; uniform float fogDensity; varying vec3 vFogW;\n${ATMO_FN}\n#endif`;
  C.fog_fragment = `#ifdef USE_FOG\n { vec4 af = atmoFog(vFogW); gl_FragColor.rgb = mix(gl_FragColor.rgb, af.rgb, af.a); }\n#endif`;
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) u.atmo = { value: atmo }; }

  // Light 0 is the sun with the static world shadow; light 1 only carries the moving-object shadow map.
  const src = C.lights_fragment_begin;
  const a = src.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'), b = src.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
  C.lights_fragment_begin = src.slice(0, a) + /* glsl */`
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
  {
    DirectionalLight directionalLight = directionalLights[ 0 ];
    getDirectionalLightInfo( directionalLight, directLight );
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
    if ( receiveShadow ) {
      DirectionalLightShadow s0 = directionalLightShadows[ 0 ]; DirectionalLightShadow s1 = directionalLightShadows[ 1 ];
      float sh = getShadow( directionalShadowMap[ 0 ], s0.shadowMapSize, s0.shadowIntensity, s0.shadowBias, s0.shadowRadius, vDirectionalShadowCoord[ 0 ] );
      sh = min( sh, getShadow( directionalShadowMap[ 1 ], s1.shadowMapSize, s1.shadowIntensity, s1.shadowBias, s1.shadowRadius, vDirectionalShadowCoord[ 1 ] ) );
      directLight.color *= sh;
    }
    #endif
    RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  }
#endif
` + src.slice(b);
}
patchChunks();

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
  render(r, target) { r.setRenderTarget(target); r.render(this.scene, this.cam); }
}

const LUMA = `float luma(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }`;

export class Gfx {
  constructor(canvas, q) {
    this.q = q;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: true });
    const r = this.renderer;
    r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false; r.autoClear = false;
    this.scene = new THREE.Scene(); this.scene.fog = new THREE.FogExp2(0xffffff, 0.001);
    this.camera = new THREE.PerspectiveCamera(62, 1, 0.25, 2600);
    this.maxAniso = r.capabilities.getMaxAnisotropy();
    this.scale = 1;
    this.#lights(); this.#post();
    this.shock = []; this.fxTurbo = 0; this.fxHurt = 0; this.fxFlash = 0; this.fxFrost = 0; this.fade = 0;
  }

  #lights() {
    const s = this.scene, q = this.q;
    this.sun = new THREE.DirectionalLight(0xffffff, 5); this.sunDyn = new THREE.DirectionalLight(0xffffff, 0.0001);
    for (const l of [this.sun, this.sunDyn]) { l.castShadow = true; s.add(l, l.target); }
    const set = (l, size, map, near, far) => { const c = l.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.near = near; c.far = far; c.updateProjectionMatrix(); l.shadow.mapSize.set(map, map); };
    set(this.sun, 262, q.staticShadow, 10, 900); set(this.sunDyn, 58, q.shadow, 10, 400);
    this.sun.shadow.bias = -0.00012; this.sun.shadow.normalBias = 0.08; this.sun.shadow.radius = 1.6; this.sun.shadow.autoUpdate = false;
    this.sunDyn.shadow.bias = -0.0002; this.sunDyn.shadow.normalBias = 0.035; this.sunDyn.shadow.radius = 1.6;
    this.points = [];
    for (let i = 0; i < 3; i++) { const p = new THREE.PointLight(0xffaa55, 0, 46, 1.7); p.userData.t = 0; s.add(p); this.points.push(p); }
    this.head = new THREE.SpotLight(0xffe2b8, 0, 75, 0.52, 0.7, 1.3); s.add(this.head, this.head.target);
    this.staticCasters = []; this.dynCasters = new Set(); this.staticDirty = true; this.staticCool = 0;
  }
  flash(pos, color, intensity, time = 0.35) {
    let p = this.points[0]; for (const o of this.points) if (o.intensity < p.intensity) p = o;
    if (p.intensity > intensity) return;
    p.position.copy(pos); p.color.set(color); p.intensity = intensity; p.userData.decay = intensity / time;
  }
  setSun(dir) { this.sunDir = dir.clone(); }
  // World meshes drawn once into the big shadow map; call when something static changes.
  dirtyStatic() { this.staticDirty = true; }

  #post() {
    const H = THREE.HalfFloatType, mk = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: H, depthBuffer: false, ...o });
    this.rt = mk({ depthBuffer: true, samples: this.q.samples });
    this.down = []; this.up = [];
    for (let i = 0; i < 6; i++) { this.down.push(mk()); this.up.push(mk()); }
    this.rays = [mk(), mk()];
    const T = () => ({ value: null }), V = () => ({ value: new THREE.Vector2() });
    this.pBright = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float ex; ${LUMA}
      vec3 g(vec2 o){ vec3 c = min(texture2D(t, vUv + o*px).rgb * ex, vec3(60.)); return c / (1. + luma(c)*.6); }
      void main(){ vec3 c = (g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)))*.25; c = c / max(1. - luma(c)*.6, .02);
        float l = luma(c); float k = clamp((l - .85) / 1.4, 0., 1.); gl_FragColor = vec4(c * k * k, l); }`, { t: T(), px: V(), ex: { value: 1 } });
    this.pDown = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
      void main(){ vec4 c = texture2D(t, vUv)*4.; c += texture2D(t, vUv+px*vec2(-1,-1)); c += texture2D(t, vUv+px*vec2(1,-1)); c += texture2D(t, vUv+px*vec2(-1,1)); c += texture2D(t, vUv+px*vec2(1,1)); gl_FragColor = c/8.; }`, { t: T(), px: V() });
    this.pUp = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform sampler2D b; uniform vec2 px; uniform float k;
      void main(){ vec3 c = vec3(0.); for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++){ float w = (x==0?2.:1.)*(y==0?2.:1.); c += texture2D(b, vUv+vec2(x,y)*px*1.2).rgb*w; }
        gl_FragColor = vec4(texture2D(t, vUv).rgb + c/16.*k, 1.); }`, { t: T(), b: T(), px: V(), k: { value: 0.85 } });
    this.pRays = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 sun; uniform float len, foc;
      void main(){ vec2 d = (sun - vUv) * len / 9.; vec3 c = vec3(0.); vec2 p = vUv; float w = 1.; for(int i=0;i<9;i++){ vec2 o = p - sun; c += texture2D(t, clamp(p,.001,.999)).rgb*w*exp(-dot(o,o)*foc); p += d; w *= .93; } gl_FragColor = vec4(c/7., 1.); }`, { t: T(), sun: V(), len: { value: 1 }, foc: { value: 0 } });
    this.pFinal = new FSPass(`varying vec2 vUv; uniform sampler2D t, b, r; uniform vec2 px; uniform float time, ex, turbo, hurt, flash, frost, fade, rayK, aspect; uniform vec4 sw[4]; uniform vec3 rayC;
      ${LUMA}
      vec3 agx(vec3 v){
        v = mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104) * v;
        v = clamp((log2(max(v,1e-10)) + 12.47393) / 16.5, 0., 1.);
        vec3 x2=v*v, x4=x2*x2; v = 15.5*x4*x2 - 40.14*x4*v + 31.96*x4 - 6.868*x2*v + .4298*x2 + .1191*v - .00232;
        float l = luma(v); v = pow(max(v,0.), vec3(1.22, 1.24, 1.28)) * vec3(1.07,1.045,1.02); v = l + 1.32*(v - l) ;
        v = mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116) * v;
        return clamp(v, 0., 1.); }
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){
        vec2 uv = vUv, c = uv - .5;
        for(int i=0;i<4;i++){ vec2 d = (uv - sw[i].xy)*vec2(aspect,1.); float l = length(d); float w = smoothstep(.09,0.,abs(l-sw[i].z)); uv -= normalize(d+1e-5)*w*w*sw[i].w; }
        float r2 = dot(c,c);
        vec3 col; float ca = turbo*.004 + hurt*.004;
        col.r = texture2D(t, uv + c*ca*r2*6.).r; vec3 m = texture2D(t, uv).rgb; col.g = m.g; col.b = texture2D(t, uv - c*ca*r2*6.).b;
        if(turbo > .01){ vec3 a = col; float k = turbo*.075*smoothstep(.02,.3,r2); for(int i=1;i<7;i++) a += texture2D(t, uv - c*k*float(i)/3.).rgb; col = a/7.; }
        col *= ex; vec3 bl = texture2D(b, uv).rgb; col += bl*.22; col += texture2D(r, uv).rgb*rayC*rayK;
        // local-contrast sharpen
        vec3 n = texture2D(t, uv+vec2(px.x,0.)).rgb+texture2D(t, uv-vec2(px.x,0.)).rgb+texture2D(t, uv+vec2(0.,px.y)).rgb+texture2D(t, uv-vec2(0.,px.y)).rgb;
        vec3 sh = (m - n*.25)*ex; col += clamp(sh, -.14, .14)*.55; col = max(col, 0.);
        col += flash*vec3(1.,.85,.6);
        col = agx(col*1.12); 
        col = pow(col, vec3(1./1.02));
        float l = luma(col); col = mix(col*vec3(.94,1.,1.07), col*vec3(1.04,1.005,.95), smoothstep(.05,.75,l));
        col = mix(col, col*col*(3.-2.*col), .28);
        float v = smoothstep(.95,.2, r2*1.75); col *= mix(.62,1.,v);
        col = mix(col, vec3(.55,.03,.01)*(.3+l), hurt*smoothstep(.06,.42,r2));
        col = mix(col, vec3(.72,.9,1.)*(.35+l), frost*smoothstep(.03,.4,r2)*.85);
        col += (h(uv*vec2(913.,717.)+fract(time)) - .5)*.022;
        gl_FragColor = vec4(col*(1.-fade), 1.); }`,
      { t: T(), b: T(), r: T(), px: V(), time: { value: 0 }, ex: { value: 1 }, turbo: { value: 0 }, hurt: { value: 0 }, flash: { value: 0 }, frost: { value: 0 }, fade: { value: 0 }, rayK: { value: 0 }, aspect: { value: 1 }, rayC: { value: new THREE.Color(1, .7, .4) }, sw: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 0, 0)) } });
    this.exposure = 1;
  }

  resize(w, h) {
    this.w = w; this.h = h;
    const dpr = Math.min(window.devicePixelRatio || 1, this.q.px / Math.min(w, h)) * this.scale;
    const W = Math.max(8, Math.round(w * dpr)), H = Math.max(8, Math.round(h * dpr));
    this.renderer.setPixelRatio(1); this.renderer.setSize(W, H, false);
    this.rt.setSize(W, H);
    let a = W, b = H; for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.down[i].setSize(a, b); this.up[i].setSize(a, b); }
    for (const r of this.rays) r.setSize(Math.max(2, W >> 2), Math.max(2, H >> 2));
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
  }

  shockwave(pos, power = 1) { this.shock.push({ pos: pos.clone(), t: 0, power }); if (this.shock.length > 4) this.shock.shift(); }

  #shadows(focus) {
    const d = this.sunDir, up = Math.abs(d.y) > 0.98 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
    this.sun.position.copy(d).multiplyScalar(450); this.sun.target.position.set(0, 0, 0);
    // snap the moving cascade to whole texels so shadow edges never crawl
    const right = new THREE.Vector3().crossVectors(up, d).normalize(), u = new THREE.Vector3().crossVectors(d, right);
    const tex = 116 / this.q.shadow, x = Math.round(focus.dot(right) / tex) * tex, y = Math.round(focus.dot(u) / tex) * tex, z = focus.dot(d);
    const c = right.multiplyScalar(x).add(u.multiplyScalar(y)).addScaledVector(d, z);
    this.sunDyn.target.position.copy(c); this.sunDyn.position.copy(c).addScaledVector(d, 200);
    const now = this.staticDirty && this.staticCool <= 0;
    if (now) { this.staticDirty = false; this.staticCool = 0.25; }
    for (const m of this.staticCasters) m.castShadow = now;
    for (const m of this.dynCasters) m.castShadow = !now;
    this.sun.shadow.needsUpdate = now; this.sunDyn.shadow.autoUpdate = !now;
  }

  render(dt, time, focus) {
    const r = this.renderer, cam = this.camera; r.info.reset();
    this.staticCool -= dt;
    for (const p of this.points) p.intensity = Math.max(0, p.intensity - (p.userData.decay || 60) * dt);
    this.#shadows(focus);
    atmo[12] = time;
    r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, cam);
    this.stats = { calls: r.info.render.calls, tris: r.info.render.triangles };
    const D = this.down, U = this.up, W = this.rt.width, H = this.rt.height;
    this.pBright.u.t.value = this.rt.texture; this.pBright.u.px.value.set(1 / W, 1 / H); this.pBright.u.ex.value = this.exposure; this.pBright.render(r, D[0]);
    for (let i = 1; i < 6; i++) { this.pDown.u.t.value = D[i - 1].texture; this.pDown.u.px.value.set(1 / D[i - 1].width, 1 / D[i - 1].height); this.pDown.render(r, D[i]); }
    let last = D[5];
    for (let i = 4; i >= 0; i--) { this.pUp.u.t.value = D[i].texture; this.pUp.u.b.value = last.texture; this.pUp.u.px.value.set(1 / last.width, 1 / last.height); this.pUp.render(r, U[i]); last = U[i]; }
    const f = this.pFinal.u; f.rayK.value = 0;
    if (this.q.godrays) {
      const s = this.sunDir.clone().multiplyScalar(1000).add(cam.position).project(cam);
      const facing = this.sunDir.dot(cam.getWorldDirection(new THREE.Vector3()));
      if (facing > 0.05) {
        const k = clamp((facing - 0.05) * 2, 0, 1), su = this.pRays.u; su.sun.value.set(s.x * .5 + .5, s.y * .5 + .5);
        su.t.value = D[1].texture; su.len.value = 0.75; su.foc.value = 40; this.pRays.render(r, this.rays[0]);
        su.t.value = this.rays[0].texture; su.len.value = 0.085; su.foc.value = 0; this.pRays.render(r, this.rays[1]); f.rayK.value = k * 0.17;
      }
    }
    f.r.value = this.rays[1].texture; f.t.value = this.rt.texture; f.b.value = U[0].texture; f.px.value.set(1 / W, 1 / H);
    f.time.value = time % 10; f.ex.value = this.exposure; f.turbo.value = this.fxTurbo; f.hurt.value = this.fxHurt; f.flash.value = this.fxFlash; f.frost.value = this.fxFrost; f.fade.value = this.fade; f.aspect.value = W / H;
    for (let i = 0; i < 4; i++) {
      const s = this.shock[i], v = f.sw.value[i];
      if (!s) { v.w = 0; continue; }
      s.t += dt; const p = s.pos.clone().project(cam), dist = Math.max(6, s.pos.distanceTo(cam.position)), k = 1 - s.t / 0.55;
      if (k <= 0 || p.z > 1) { v.w = 0; continue; }
      v.set(p.x * .5 + .5, p.y * .5 + .5, s.t * 34 / dist, 0.035 * k * s.power);
    }
    this.shock = this.shock.filter(s => s.t < 0.55);
    this.pFinal.render(r, null);
  }
}
