// One player's instruments: dials, radar, weapons, sight and messages. Reads its view every frame; never changes the simulation.
import * as THREE from 'three';
import { clamp, damp, TAU } from './util.js';
import { WEAPON_ORDER, SPECIAL, BOOST } from './config.js';
import { icons } from './vehicles.js';
import { t, getLang } from './i18n.js';
import { stage } from './stage.js';
import { light } from './gfx.js';

const calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r) => r.querySelector(s), $$ = (s, r) => [...r.querySelectorAll(s)];
export const SEAT = ['#e0a33a', '#58b8ae']; // the colours of player 1 and player 2

// ---- drawings --------------------------------------------------------------
const SIL = { ...icons, // side views, nose to the right, 120 x 50
  wolf: ['M3 34 4 22 14 19 40 10Q52 7 62 9L78 20Q102 20 114 25L117 34ZM44 13 28 20H55V11.500ZM58 11.500V20H71L62 12Z', [[26, 35, 9], [94, 35, 9]]],
  nomad: ['M6 31V9Q6 7 9 7H71L84 19 109 21Q114 22 114 26V31ZM12 11V19H33V11ZM37 11V19H57V11ZM61 11V19H78L70 11ZM14 3H66V5H14Z', [[27, 34, 12], [95, 34, 12]]],
  hornet: ['M3 36V8Q3 4 8 4H94Q98 4 99 8L101 19 113 21Q117 22 117 26V36ZM9 10V19H20V10ZM24 10V19H35V10ZM39 10V19H50V10ZM54 10V19H65V10ZM69 10V19H80V10ZM84 10V31H94V10ZM5 24V26H81V24Z', [[25, 37, 8], [102, 37, 8]]],
  fox: ['M12 31 18 22H44L82 23 109 28 111 32ZM40 22 50 7H66L84 23H80L64 10H52L45 22ZM20 21 26 12 34 12 36 14 28 14 25 21Z', [[23, 33, 13], [97, 36, 9]]],
  tanker: ['M3 28V15Q3 6 12 6H66Q75 6 75 15V28ZM20 6V28H22V6ZM54 6V28H56V6ZM3 30H116V35H3ZM80 29V6Q80 4 83 4H96L104 17 113 19Q116 20 116 23V29ZM86 9V17H99L94 9Z', [[15, 37, 8], [34, 37, 8], [101, 37, 8]]],
  frost: ['M6 36V17Q6 13 10 13H88Q93 13 95 17L101 26 112 28Q115 29 115 32V36ZM18 18V28H48V18ZM76 18V27H94L89 18ZM40 12 46 2Q50-3 54 2L60 12Z', [[25, 37, 8.500], [97, 37, 8.500]]],
};
export const sil = (id, cls = '') => `<svg class="sil ${cls}" viewBox="0 -2 120 50" aria-hidden="true"><path fill-rule="evenodd" d="${SIL[id][0]}"/>${SIL[id][1].map(w => `<circle cx="${w[0]}" cy="${w[1]}" r="${w[2]}" class="ty"/><circle cx="${w[0]}" cy="${w[1]}" r="${w[2] * .45}" class="rim"/>`).join('')}</svg>`;
const ICON = {
  gun: '<path d="M4 13h34v6H4zM38 14.500h20v3H38zM10 19l-3 8h7l3-8M42 11.500v9M48 11.500v9"/>',
  homing: '<path d="M8 12h34q10 0 15 4-5 4-15 4H8zM8 12 3 6h9l7 6M8 20l-5 6h9l7-6M44 12v8"/><path d="M34 27q14 2 22-5m0 0-1 5m1-5-5-.500" class="th"/>',
  rocket: '<path d="M6 5h38l6 3-6 3H6zM6 13h46l6 3-6 3H6zM6 21h38l6 3-6 3H6z"/><path d="M14 5v6M14 13v6M14 21v6" class="th"/>',
  mortar: '<path d="M8 27 31 6l6 6-20 15zM4 28h26"/><path d="M42 12q7-9 13-3 5 7-4 12-5 1-9-9zM43 13l-6-1M45 18l-4 3" />',
  cannon: '<path d="M4 9h9v14H4zM13 11h29v10H13zM44 8h6v16h-6zM52 8h6v16h-6z"/><path d="M16 6h20v3H16z" class="th"/><path d="m14 23 4 6h12l4-6"/>',
  mine: '<path d="M14 24q0-13 18-13t18 13zM9 24h46v4H9zM32 11V5M20 14l-4-5M44 14l4-5"/><circle cx="32" cy="18" r="2.500"/>',
  arc: '<path d="M36 2 18 17h11l-7 13 22-17H32z"/>',
  strike: '<path d="M4 15h22l12-11h6l-5 11h12l5-5h4l-3 7 3 7h-4l-5-5H39l5 9h-6L26 19H4q-3-2 0-4z"/>',
  swarm: '<ellipse cx="32" cy="19" rx="13" ry="8"/><path d="M27 12v14M33 11v16M39 13v12M28 11Q18 0 14 6t13 7M34 11Q44-1 49 5t-12 8M45 19h5"/>',
  twister: '<path d="M14 5h36M18 10h29M23 15h20M22 20h15M28 25h9M32 29h3"/>',
  flame: '<path d="M32 3q3 7 9 11t4 11q-3 5-13 5t-13-6q-2-6 4-11 1 4 4 5-1-9 5-15zM32 30q-5-3-2-8l3-4q1 4 3 6 1 4-4 6z"/>',
  ram: '<path d="M6 12h22q14 0 20 4-6 4-20 4H6l4-4z"/><path d="M51 4q9 12 0 24M43 2q5 4 7 9M43 30q5-4 7-9M2 8h12M2 24h12" class="th"/>',
  gas: '<path d="M11 12q0-5 7-5t7 5v16H11zM15 7V3h6v4M11 17h14"/><path d="m35 21 13-13q6 0 7 7L42 28q-7-1-7-7zM50 10l4-4 4 4-4 4"/>',
  rain: '<path d="M10 2h6v14l-3 6-3-6zM29 7h6v14l-3 6-3-6zM48 2h6v14l-3 6-3-6zM6 30h52"/>',
  quills: '<circle cx="32" cy="16" r="5"/><path d="M32 8V1M32 24v7M24 16H10M40 16h14M26 11 15 4M38 11l11-7M26 21l-11 7M38 21l11 7"/>',
  hole: '<circle cx="32" cy="16" r="7"/><path d="M24 17q-18 6-20 3-1-4 21-10M40 15q18-6 20-3 1 4-21 10"/><path d="M20 9q10-9 22-3M44 23q-10 9-22 3" class="th"/>',
  blizzard: '<path d="M4 28q-1-16 12-22 14-6 23 4 3 5-1 8-5 3-8-2 1 8-5 12zM41 28l4-13 5 13zM51 28l3.500-9 4 9z"/><path d="M45 3v8M41.500 5l7 4M48.500 5l-7 4M56 9v6M53.400 10.500l5.200 3M58.600 10.500l-5.200 3" class="th"/>',
  souls: '<path d="M12 31Q21 27 20 14 20 2 32 1q12 1 12 13-1 13 8 17-6 1-9-3-3 4-6 0-2 4-5 0-3 4-5 0-3 4-6 0-3 4-9 3zM23.800 8.500q-.300 7.500 5.200 7.300 1.500-4.800-5.200-7.300zM40.200 8.500q.300 7.500-5.200 7.300-1.500-4.800 5.200-7.300zM32 17.500q-3 0-3 4t3 4 3-4-3-4z"/>',
  shield: '<path d="M32 1.500q7 4 15 4.500 1 16-15 24.500Q16 22 17 6q8-.500 15-4.500z"/><path d="M32 7v17.500M22.500 13.500h19" class="th" stroke="#0b1415"/>',
  power: '<path d="M32.0,1.0 L34.9,9.0 L42.6,5.4 L39.0,13.1 L47.0,16.0 L39.0,18.9 L42.6,26.6 L34.9,23.0 L32.0,31.0 L29.1,23.0 L21.4,26.6 L25.0,18.9 L17.0,16.0 L25.0,13.1 L21.4,5.4 L29.1,9.0Z"/><path d="M28 12.500l7 7m0-7-7 7" class="th" stroke="#0b1415" stroke-width="2.600"/>',
  jam: '<circle cx="32" cy="16" r="2.800"/><path d="M25.500 10q-4.500 6 0 12M38.500 10q4.500 6 0 12M20 5.500q-8 10.500 0 21M44 5.500q8 10.500 0 21M15 29 49 3" class="th"/>',
  special: '<path d="M32 1.500l4.200 9.300 10.100 1.100-7.500 6.900 2.100 10L32 23.700l-8.900 5.100 2.100-10-7.500-6.900 10.100-1.100z"/>',
  nitro: '<path d="M16 4h8l10 12-10 12h-8l10-12zM32 4h8l10 12-10 12h-8l10-12z"/>',
  repair: '<path d="M27 3h10v8h8v10h-8v8H27v-8h-8V11h8z"/>',
  freeze: '<path d="M32 3v26M20.700 9.500l22.600 13M43.300 9.500l-22.600 13M28 5l4 4 4-4M28 27l4-4 4 4M20 15l5.500-1.500L24 8M44 17l-5.500 1.500L40 24M24 24l1.500-5.500L20 17M40 8l-1.500 5.500L44 15"/>',
};
export const icon = (n, c = '') => `<svg class="ico ${c}" viewBox="0 0 64 32" aria-hidden="true">${ICON[n]}</svg>`;

const P = (a, r) => { const q = (a - 90) * Math.PI / 180; return [(100 + Math.cos(q) * r).toFixed(2), (100 + Math.sin(q) * r).toFixed(2)]; };
const arc = (a, b, r) => `M${P(a, r)}A${r} ${r} 0 ${Math.abs(b - a) > 180 ? 1 : 0} ${b > a ? 1 : 0} ${P(b, r)}`;
const bezel = ['#0a0f10', 'url(#bz)'].map(c => `<circle cx="100" cy="100" r="95" fill="none" stroke="${c}" stroke-width="8"/>`).join('') + '<circle cx="100" cy="100" r="90" fill="none" stroke="#060909" stroke-width="2"/>';
const screws = [45, 135, 225, 315].map(a => { const p = P(a, 95); return `<circle cx="${p[0]}" cy="${p[1]}" r="3.200" fill="#cfc3a4"/><path d="M${p[0] - 2} ${p[1]}l4 0" stroke="#3a3527" stroke-width="1"/>`; }).join('');
const A0 = -130, A1 = 130;
function dial(name, { max, step, minor, label, red, extra = '', live = '' }) { // live: what changes besides the needle; the face below it is painted once
  const a = v => A0 + (A1 - A0) * v / max; let s = '';
  for (let v = 0; v <= max + .01; v += minor) { const M = Math.abs(v / step - Math.round(v / step)) < .01, p = P(a(v), 84), q = P(a(v), M ? 70 : 77); s += `<path d="M${p}L${q}" stroke="#efe3c6" stroke-width="${M ? 3.200 : 1.500}"/>`; if (M) { const l = P(a(v), 56); s += `<text class="num" x="${l[0]}" y="${+l[1] + 6}">${v}</text>`; } }
  return `<div class="dial ${name}" aria-hidden="true"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="92" fill="#0a0f10"/>${bezel}<circle cx="100" cy="100" r="88" fill="url(#fc)"/>
    ${red ? `<path d="${arc(a(red[0]), a(red[1]), 87)}" stroke="#d5452a" stroke-width="5" fill="none"/>` : ''}${s}
    <text class="lab" x="100" y="82">${label}</text>${extra}</svg>
    <svg viewBox="0 0 200 200">${live}<g class="needle"><path d="M96.500 118 98.800 24h2.400L103.500 118z" fill="#ff6a3c"/><path d="M95 104h10l2 22h-14z" fill="#1b2324"/></g><circle cx="100" cy="100" r="10" fill="#2a3233" stroke="#0a0f10" stroke-width="2"/>
    <text class="dig" x="100" y="146">0</text><path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".07"/>${screws}</svg><i></i></div>`;
}

// ---- marks -----------------------------------------------------------------
// What moves with the picture (the sight, the arrows, the hits, all that is inside the ring of the radar) is painted into the picture, right after its last pass. As elements of the page these few lines made the browser put the whole screen together anew for every
// picture, and that warmed a phone more than everything else here. A mark is a rectangle with a shape worked out point by point: its lines stay sharp and equally wide at any size. Places are in the pixels of the panel, as in the style sheet.
const WORD = 0, SIGHT = 1, HIT = 2, ARROW = 3, HURT = 4, SCOPE = 5, CAR = 6, OWN = 7, BOX = 8, GEM = 9, PLUS = 10, COIN = 11, DIAL = 12, NITRO = 13, ROOM = 112, RADAR_R = 120, rgb = h => [16, 8, 0].map(b => +((h >> b & 255) / 255).toFixed(4)), vec = h => `vec3(${rgb(h).map(v => v.toFixed(4))})`; // the radar shows 120 m around the car
const MARK_VS = `attribute vec4 a, b, c; uniform vec3 view; varying vec2 p, tx; varying vec4 vb, vc;
  void main(){ p = position.xy*a.zw; tx = mix(c.xy, c.zw, position.xy*.5 + .5); vb = b; vc = c; float s = sin(b.x), k = cos(b.x); vec2 q = (a.xy + mat2(k, s, -s, k)*p*b.y)*view.xy; gl_Position = vec4(q.x - 1., 1. - q.y, 0., 1.); }`;
const MARK_FS = `uniform sampler2D t, d; uniform vec3 view; varying vec2 p, tx; varying vec4 vb, vc; vec4 o = vec4(0.); float u, e;
  float C(float d){ return clamp(.5 - d/e, 0., 1.); } // how much of this point lies inside an edge that is d away
  float S(float d){ return 1./(1. + exp(.85*d/u)); } // the same in a shadow two pixels soft
  float B(float d, float h){ return S(abs(d) - h) - S(abs(d) + h); } // and in that of a stripe
  void on(vec3 c, float m){ o = vec4(c*m, m) + o*(1. - m); }
  float dart(float top, vec2 b, float n){ vec2 q = vec2(abs(p.x), p.y); return max(dot(q - vec2(0., top), normalize(vec2(b.y - top, -b.x))), dot(q - b, normalize(vec2(n - b.y, b.x)))); } // tip, corner and notch of an arrow that points up
  void main(){
    int kind = int(vb.z + .5); u = 1./vb.y; e = u/view.z; vec2 q = abs(p); // u: a pixel of the panel, e: one of the picture, both in the units of the shape
    if(kind == ${WORD}) o = texture2D(t, tx); else if(kind == ${DIAL}) o = texture2D(d, tx);
    else if(kind == ${NITRO}){ float a = atan(p.x, p.y) + .733; on(vc.rgb, C(max(abs(length(p) - 80.) - 6.5, max(-a, a - 1.466*vc.w)*80.))); }
    else if(kind == ${SIGHT}){ // four corners, a cross, a point and the rival's hit points; c: how many are left, jammer, shield
      float hi = max(q.x, q.y), lo = min(q.x, q.y), cut = (q.x + q.y - 80.)*.7071, mid = (hi - lo)*.7071, f = max(hi - 46., cut), w = 1.7*u, r = length(p), line = max(abs(f) - w, 18. - lo), soft = B(f, w)*S(18. - lo), dip = B(r, 2.); vec2 h = abs(p - vec2(0., 54.)) - vec2(28., 0.);
      if(vc.y > .5){ line = min(max(abs(hi - 46.) - w, abs(abs(lo - 26.) - 5.5) - 2.5), max(abs(cut) - w, mid - 2.5)); soft = B(hi - 46., w)*(B(lo - 20.5, 2.5) + B(lo - 31.5, 2.5)) + B(cut, w)*B(mid, 2.5); } // dashes
      o.a = min(1., soft + B(lo, 1.3*u)*B(hi - 11., 4.) + dip*dip + B(h.y, 3.5*u)*S(h.x));
      vec3 pale = ${vec(0xffe9b8)}, blue = ${vec(0x62ecff)}; on(vc.y > .5 ? ${vec(0xf4ff5a)} : ${vec(0xff6a3c)}, C(line)); on(pale, C(max(lo - 1.3*u, abs(hi - 11.) - 4.))); on(pale, C(r - 2.)); if(vc.z > .5) on(blue, C(abs(r - 2.) - 1.3*u));
      on(${vec(0x0b1415)}, C(max(h.x, h.y - 3.5*u))); on(vc.z > .5 ? blue : pale, C(max(abs(p.x + 28. - 28.*vc.x) - 28.*vc.x, h.y - 2.*u)));
    } else if(kind == ${HIT}) on(vc.rgb, C(length(q - clamp((q.x + q.y)*.5, 9., 20.)) - 2.));
    else if(kind == ${ARROW}){ float d = dart(-15., vec2(13., 9.), 3.); on(${vec(0x101819)}, C(d - 1.5)); on(vc.rgb, C(d)); }
    else if(kind == ${HURT}){ vec2 v = vec2(q.x, p.y - 164.5); float d = max(abs(length(v) - 168.5) - 10.5, dot(v - vec2(62., -168.), vec2(.7894, .6139))); on(${vec(0xc8402a)}, C(d)); on(${vec(0xffb394)}, C(abs(d) - 1.5)); }
    else if(kind == ${SCOPE}){ // rings at 40 and 80 m, a cross, the edge of the arena, the turning beam; c: where the car stands and where it looks. The circle has a radius of 100, which makes .775 of a metre
      float r = length(p); vec2 m = p/${(93 / RADAR_R).toFixed(4)}, w = vc.xy - vec2(m.x*vc.w + m.y*vc.z, m.y*vc.w - m.x*vc.z), z = w*w; vec3 grid = ${vec(0x96c4b2)}; float f = sqrt(sqrt(dot(z, z)));
      o = vec4(${vec(0x0d1a19)}, 1.); on(grid, .26*C(abs(r - ${(40 * 93 / RADAR_R).toFixed(1)}) - .6)); on(grid, .26*C(abs(r - ${(80 * 93 / RADAR_R).toFixed(1)}) - .6)); on(grid, .26*C(min(q.x, q.y) - .6));
      if(f > 99.) on(${vec(0xd5452a)}, .75*C(abs(f - 206.)*f*f*f/length(w*z)*${(93 / RADAR_R).toFixed(4)} - 1.2)); on(${vec(0x78c8b0)}, max(0., fract((atan(p.y, p.x) - vb.w)*.15915) - .84)*1.875); gl_FragColor = o*C(r - 100.3); return;
    } else if(kind == ${CAR}) on(vc.rgb, C(dart(-1.25, vec2(.85, 1.), .5))); else if(kind == ${OWN}) on(vc.rgb, C(dart(-9., vec2(6.5, 7.), 3.5))); else if(kind == ${BOX}) on(vc.rgb, C(abs(max(q.x, q.y) - 11.) - 1.));
    else if(kind == ${GEM}) on(vc.rgb, C((q.x + q.y - 4.6)*.7071)); else if(kind == ${PLUS}) on(vc.rgb, C(max(max(q.x, q.y) - 4.6, min(q.x, q.y) - 1.656))); else { on(vc.rgb, C(length(p) - 4.6)); on(${vec(0x0d1a19)}, C(abs(length(p) - 2.3) - .8)); }
    gl_FragColor = o*vb.w; }`;
class Marks {
  constructor(ui) {
    const gfx = ui.G.gfx, g = this.geo = new THREE.InstancedBufferGeometry(), B = this.ib = new THREE.InstancedInterleavedBuffer(this.d = new Float32Array(ROOM * 12), 12).setUsage(THREE.DynamicDrawUsage); this.said = [];
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); ['a', 'b', 'c'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(B, 4, i * 4)));
    this.g = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); const t = this.tex = new THREE.CanvasTexture(this.g.canvas); t.minFilter = THREE.LinearFilter; t.generateMipmaps = t.flipY = false; t.premultiplyAlpha = true; this.stale = true;
    const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { t: { value: t }, d: { value: light.on ? (this.dial = new THREE.CanvasTexture(document.createElement('canvas'))) : t }, view: { value: this.view = new THREE.Vector3() } }, vertexShader: MARK_VS, fragmentShader: MARK_FS, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
    mesh.frustumCulled = mesh.visible = false; mesh.renderOrder = 1; gfx.pFinal.scene.add(mesh); document.fonts?.addEventListener?.('loadingdone', () => { this.stale = true; });
    gfx.onView.push((eye, focus, view) => { // one buffer for everybody: each player's marks go in right before their half is drawn
      this.n = 0; if (ui.screen === 'play' && view.car) { const h = view.hud, z = gfx.rt.width / h.W; if (this.stale || z !== this.view.z) { if (light.on) this.#face(z, h.em, h.dial[2]); this.#fit(z, h.em, h.scope[2]); } this.view.set(2 / h.W, 2 / h.H, z); h.marks(this); }
      mesh.visible = this.n > 0; g.instanceCount = this.n; B.clearUpdateRanges(); B.addUpdateRange(0, this.n * 12); B.needsUpdate = true;
    });
  }
  put(kind, x, y, w, h, turn, k, alpha, c) { if (this.n === ROOM) return; const d = this.d, o = this.n++ * 12; d[o] = x; d[o + 1] = y; d[o + 2] = w; d[o + 3] = h; d[o + 4] = turn; d[o + 5] = k; d[o + 6] = kind; d[o + 7] = alpha; d[o + 8] = c[0]; d[o + 9] = c[1]; d[o + 10] = c[2]; d[o + 11] = c[3] || 0; }
  // Letters come from a small canvas, at the very size they are shown at: for each player a row with the shadow of the distance and one with the distance itself, because the lines of the sight go between them, and below them the four winds
  #fit(z, em, R) {
    const { g } = this, c = g.canvas, w = this.w = Math.ceil((em * 6.2 + 12) * z), h = this.h = Math.ceil((em * 1.1 + 12) * z), e = this.e = Math.ceil(R * .26 * z), W = c.width = Math.max(w, e * 4), H = c.height = h * 4 + e; this.em = em; this.said = []; this.stale = false; this.tex.dispose(); this.tex.needsUpdate = true;
    this.rows = [0, 1, 2, 3].map(r => [0, r * h / H, w / W, (r + 1) * h / H]); this.winds = [0, 1, 2, 3].map(i => [i * e / W, h * 4 / H, (i + 1) * e / W, 1]);
    g.font = `700 ${R * .17 * z}px "Saira Condensed",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#efe3c6'; 'nesw'.split('').forEach((d, i) => g.fillText(t('dir.' + d), (i + .5) * e, h * 4 + e / 2));
  }
  // On the light way the speedometer is part of the picture too: its needle and figures move all the time, and each time the browser would lay the page out anew. The face, the needle and all digits are painted once, at the size they are shown at.
  #face(z, em, R) {
    const T = this.dial, c = T.image, g = c.getContext('2d'), D = Math.ceil(R * 2.04 * z), k = R * z / 100, e = em * z, pad = 5 * z, C = '"Saira Condensed",sans-serif', S = '"Saira Stencil One",sans-serif', TAU2 = Math.PI / 180, at = a => (a - 90) * TAU2, sets = this.sets = [{ font: `400 ${28 * k}px ${S}`, size: 28 * k, fill: '#efe3c6', room: 1 }, { font: `400 ${e}px ${S}`, size: e, fill: '#fff3d2', room: pad }];
    const N = Math.ceil(26 * k), rows = sets.map(q => Math.ceil(q.size * 1.05 + q.room * 2)); for (const q of sets) { g.font = q.font; q.w = '0123456789m'.split('').map(x => g.measureText(x).width); } const W = c.width = Math.ceil(Math.max(D + N, ...sets.map(q => q.w.reduce((a, b) => a + b + q.room * 2 + 2, 0)))), H = c.height = D + rows[0] + rows[1];
    const line = (a, b, r, w, col) => { g.beginPath(); g.arc(100, 100, r, at(a), at(b), b < a); g.lineWidth = w; g.strokeStyle = col; g.stroke(); }, disc = (r, col) => { g.beginPath(); g.arc(100, 100, r, 0, TAU); g.fillStyle = col; g.fill(); };
    g.setTransform(k, 0, 0, k, D / 2 - 100 * k, D / 2 - 100 * k); disc(92, '#0a0f10'); let q = g.createLinearGradient(1, 1, 199, 199); q.addColorStop(0, '#f0e4c6'); q.addColorStop(.5, '#8d8468'); q.addColorStop(1, '#4a4636'); line(0, 360, 95, 8, q); q = g.createRadialGradient(100, 73.6, 0, 100, 73.6, 140.8); q.addColorStop(0, '#1b2627'); q.addColorStop(1, '#0b1112'); disc(88, q); line(0, 360, 90, 2, '#060909');
    const max = 240, a = v => A0 + (A1 - A0) * v / max; line(a(200), a(max), 87, 5, '#d5452a'); line(222, 138, 80, 13, '#2b3738'); g.strokeStyle = g.fillStyle = '#efe3c6'; g.textAlign = 'center'; g.font = `700 18px ${C}`;
    for (let v = 0; v <= max; v += 10) { const M = v % 40 === 0, p = P(a(v), 84), r = P(a(v), M ? 70 : 77), l = P(a(v), 56); g.beginPath(); g.moveTo(...p); g.lineTo(...r); g.lineWidth = M ? 3.2 : 1.5; g.stroke(); if (M) g.fillText(v, l[0], +l[1] + 6); }
    g.fillStyle = '#cfc3a0'; g.font = `700 17px ${C}`; g.fillText(t('hud.speed'), 100, 82); g.fillText(t('hud.nitro'), 100, 169); g.fillStyle = '#ffffff12'; g.fill(new Path2D('M26 62Q52 20 104 16 60 34 40 78z')); g.fillStyle = '#cfc3a4'; for (const n of [45, 135, 225, 315]) { const [x, y] = P(n, 95); g.beginPath(); g.arc(+x, +y, 3.2, 0, TAU); g.fill(); }
    g.setTransform(k, 0, 0, k, D + N / 2 - 100 * k, D / 2 - 100 * k); g.fillStyle = '#ff6a3c'; g.fill(new Path2D('M96.500 118 98.800 24h2.400L103.500 118z')); g.fillStyle = '#1b2324'; g.fill(new Path2D('M95 104h10l2 22h-14z')); disc(9, '#2a3233'); line(0, 360, 10, 2, '#0a0f10'); g.setTransform(1, 0, 0, 1, 0, 0);
    this.face = [0, 0, D / W, D / H]; this.hand = [D / W, 0, (D + N) / W, D / H]; this.half = [D / 2 / z, N / 2 / z]; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let y = D;
    sets.forEach((s, r) => { let x = 0; const h = rows[r]; g.font = s.font; g.fillStyle = s.fill; if (r) { g.shadowColor = '#000'; g.shadowBlur = 4 * z; } s.at = s.w.map((w, i) => { const o = [x / W, y / H, (x + w + s.room * 2) / W, (y + h) / H]; g.fillText('0123456789m'[i], x + s.room, y + s.room + s.size * .85); const m = { w: w / z, hw: (w / 2 + s.room) / z, o }; x += Math.ceil(w + s.room * 2) + 2; return m; }); s.hh = h / 2 / z; s.up = (s.size * .85 + s.room - h / 2) / z; y += h; g.shadowColor = '#0000'; });
    T.minFilter = THREE.LinearFilter; T.generateMipmaps = T.flipY = false; T.premultiplyAlpha = true; T.dispose(); T.needsUpdate = true;
  }
  count(r, text, x, y) { const s = this.sets[r], L = [...text].map(c => s.at[c === 'm' ? 10 : c >= '0' && c <= '9' ? +c : -1]); let w = 0; for (const m of L) w += m ? m.w : s.hh * .5; x -= w / 2; for (const m of L) { if (m) this.put(DIAL, x + m.w / 2, y - s.up, m.hw, s.hh, 0, 1, 1, m.o); x += m ? m.w : s.hh * .5; } } // y: the line it stands on
  say(i, text) {
    if (this.said[i] === text) return; this.said[i] = text; const { g, w, h, em } = this, z = this.view.z, y = i * 2 * h + (6 + em * .85) * z; g.clearRect(0, i * 2 * h, w, h * 2); g.font = `400 ${em * z}px "Saira Stencil One",sans-serif`; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff3d2';
    g.fillText(text, w / 2, y + h); g.shadowColor = '#000'; g.shadowBlur = 4 * z; g.shadowOffsetX = w * 2; g.fillText(text, w * -1.5, y); g.shadowColor = '#0000'; this.tex.needsUpdate = true;
  }
  word(i, row, x, y) { const z = this.view.z; this.put(WORD, x, y + (this.h / 2 / z - 6 - this.em * .85), this.w / 2 / z, this.h / 2 / z, 0, 1, 1, this.rows[i * 2 + row]); } // y: the line it stands on
  wind(i, x, y) { const r = this.e / 2 / this.view.z; this.put(WORD, x, y, r, r, 0, 1, 1, this.winds[i]); }
}
const CREAM = rgb(0xefe3c6), HOT = rgb(0xff6a3c), WHITE = rgb(0xfff6de), BLUE = rgb(0x62ecff), TEAM = SEAT.map(c => rgb(parseInt(c.slice(1), 16))), FOE = rgb(0xff5a34), PICKUP = { repair: rgb(0x6fd3a4), nitro: rgb(0x58b8ae), special: rgb(0xe0a33a), shield: rgb(0x5cf0ff), power: rgb(0xff4a3a), jam: rgb(0xf4ff3a) };

const SLOW = () => light.on ? .12 : .06; // seconds between two looks at the figures: fifteen times a second, all of them in the same picture
export const DEFS = '<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="bz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0e4c6"/><stop offset=".5" stop-color="#8d8468"/><stop offset="1" stop-color="#4a4636"/></linearGradient><radialGradient id="fc" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#1b2627"/><stop offset="1" stop-color="#0b1112"/></radialGradient></defs></svg>'; // paint shared by every dial

export class Hud {
  constructor(ui, view, root, two, mate = two) {
    this.ui = ui; this.G = ui.G; this.view = view; this.root = root; this.v = new THREE.Vector3(); this.cache = new Map(); root.innerHTML = this.#html(two, mate); const E = this.el = {};
    for (const n of ['left', 'leftL', 'time', 'scoreL', 'feed', 'tgt', 'radar', 'sp', 'spI', 'wname', 'heat', 'hpb', 'was', 'is', 'shl', 'pct', 'dSpd', 'nit', 'threat', 'ann', 'mate']) E[n] = $('.' + n, root);
    this.pads = ['fire', 'special'].map(n => document.querySelector(`#pads [data-b=${n}]`)); this.slots = $$('.slots [data-w]', root); this.chips = $$('.bo [data-b]', root); this.dist = ''; this.look = [0, 0, 0]; this.here = [0, 0, 0, 0]; this.tank = [0, 0, 0, 0]; ui.marks ||= new Marks(ui); this.fresh(); view.hud = this;
  }
  fresh() { this.feedItems?.forEach(f => f.e.remove()); this.feedItems = []; this.hurts = []; this.sm = { hp: 0, kmh: 0 }; this.hitT = this.annT = this.distT = this.warnT = 0; this.th = null; this.wait = 1; this.el.ann.classList.remove('on'); } // before a battle
  size(w, h, k, rem) { this.W = w / k; this.H = h / k; this.rem = rem; this.em = rem * .95; const r = stage.rect(this.el.radar), o = stage.rect(this.root); this.scope = [(r.left - o.left + r.width / 2) / k, (r.top - o.top + r.height / 2) / k, r.width * .45 / k]; const at = e => { const q = stage.rect(e); return [(q.left - o.left + q.width / 2) / k, (q.top - o.top + q.height / 2) / k, q.width / 2 / k]; }; this.dial = at(this.el.dSpd); this.far = getComputedStyle(this.el.tgt.lastElementChild).display !== 'none'; this.ui.marks.stale = true; } // k: how much the whole panel is shrunk
  #html(two, mate) {
    return `<div class="tl"><div class="plate count">${two ? `<div class="who">${this.view.i + 1}</div>` : ''}<div><b class="left">0</b><span class="leftL"></span></div><div><b class="time">0:00</b><span class="scoreL"></span></div></div><ul class="feed" aria-live="polite"></ul></div>
    <div class="plate tgt" hidden><div class="ts"></div><div><b></b><i><em></em></i></div><span></span></div>
    <div class="radar"><svg viewBox="0 0 200 200">${bezel}<path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".08"/><path d="M100 3l6 9h-12z" fill="#ff6a3c"/>${screws}</svg></div>
    <div class="wp"><div class="plate cur"><div class="sp"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg><div class="spI"></div><p>${'<i></i>'.repeat(SPECIAL.max)}</p></div>
        <div class="vit"><div class="hpb"><b>HP</b><div class="bar"><i class="was"></i><i class="is"></i><i class="shl"></i></div><span class="pct"></span></div><div class="wn"><span class="wname"></span><div class="heat" title="${t('hud.heat')}"><i></i></div></div></div>
        <div class="slots">${WEAPON_ORDER.map((w, i) => `<div data-w="${w}"><kbd>${i + 1}</kbd>${icon(w)}<b>0</b></div>`).join('')}</div></div>
    </div>
    <div class="bo">${Object.keys(BOOST).map(k => `<div data-b="${k}" hidden><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg>${icon(k)}</div>`).join('')}</div>
    <div class="dials">${dial('dSpd', { max: 240, step: 40, minor: 10, label: t('hud.speed'), red: [200, 240], extra: `<path d="${arc(222, 138, 80)}" stroke="#2b3738" stroke-width="13" fill="none"/>`, live: `<path class="nit" d="${arc(222, 138, 80)}" stroke="#58b8ae" stroke-width="13" fill="none" pathLength="100" stroke-dasharray="100 200"/><text class="lab" x="100" y="169">${t('hud.nitro')}</text>` })}</div>
    ${mate ? `<div class="mate" hidden>${2 - this.view.i}</div>` : ''}
    <div class="threat" hidden><svg viewBox="-20 -20 40 40"><path d="M0-16 12 8H4V16H-4V8H-12Z"/></svg><b>${t('hud.threat')}</b></div>
    <div class="ann" aria-live="assertive"><b></b><span></span></div>`;
  }

  // ---- messages ------------------------------------------------------------
  feed(text, kind = 'info') { const e = document.createElement('li'); e.className = kind; e.textContent = t(text); this.el.feed.prepend(e); this.feedItems.unshift({ e, t: 5 }); while (this.feedItems.length > 4) this.feedItems.pop().e.remove(); }
  announce(text, sub = '', time = 2) { const a = this.el.ann; a.firstElementChild.textContent = t(text); a.lastElementChild.textContent = sub ? t(sub) : ''; a.classList.remove('on'); void a.offsetWidth; a.classList.add('on'); this.annT = time; }
  hit(dmg = 1, shield = false) { this.hitT = .22; this.hitS = clamp(.8 + dmg * .03, .8, 1.25); this.hitC = shield ? BLUE : WHITE; }
  hurt(from) { if (!from) return; const h = this.hurts.find(q => q.p.distanceToSquared(from) < 60); if (h) { h.t = 1; h.p.copy(from); } else { if (this.hurts.length > 2) this.hurts.shift(); this.hurts.push({ p: new THREE.Vector3().copy(from), t: 1 }); } }

  // ---- per frame -----------------------------------------------------------
  #put(key, v, f) { if (this.cache.get(key) !== v) { this.cache.set(key, v); f(v); } }
  #txt(e, v) { this.#put(e, v, x => { e.textContent = x; }); }
  #hide(e, v) { if (e.hid !== v) { e.hid = v; e.toggleAttribute('hidden', v); } }
  update(dt) {
    const G = this.G, { car: p, i } = this.view; if (!p) return; this.dt = (this.dt || 0) + dt;
    const tg = this.tg = p.target && p.target.alive ? p.target : null; this.foes = G.cars.filter(c => c !== p && c.alive); this.mate = G.crew.length > 1 ? G.crew[1 - i].car : null;
    if (tg && (!((this.distT -= dt) > 0) || this.distI !== tg.id)) { this.distT = .12; this.distI = tg.id; this.dist = Math.round(tg.pos.distanceTo(p.pos)) + ' m'; }
    this.hitT = Math.max(0, this.hitT - dt); for (const h of this.hurts) h.t -= dt * 1.1; this.hurts = this.hurts.filter(h => h.t > 0);
    if ((this.wait += dt) > SLOW()) { this.#figures(this.wait); this.wait = 0; }
    this.#mate();
  }
  #figures(dt) {
    const G = this.G, { car: p, stats: S } = this.view, E = this.el, { foes, tg } = this, surv = G.opts.mode === 'survival';
    this.#txt(E.left, foes.filter(c => !G.ally(c, p)).length); this.#txt(E.leftL, surv ? `${t('hud.left')} · ${t('hud.wave')} ${S.wave || 1}` : t('hud.left'));
    const T = S.time || 0; this.#txt(E.time, `${Math.floor(T / 60)}:${String(Math.floor(T % 60)).padStart(2, '0')}`); this.#txt(E.scoreL, `${t('hud.score')} ${Math.round(S.score || 0)}`);

    // hit points in four parts: what is left, pale behind it what the last hits took, the shield on top. The colour changes at a half and at a quarter
    this.clock = (this.clock || 0) + dt; const beat = f => calm || Math.floor(this.clock * f) % 2, hp = clamp(p.hp / p.maxHp, 0, 1), bar = (e, v) => this.#put(e, v.toFixed(3), x => { e.style.transform = `scaleX(${x})`; });
    this.sm.hp = hp > this.sm.hp ? hp : damp(this.sm.hp, hp, 2.4, dt); bar(E.is, hp); bar(E.was, this.sm.hp); this.#txt(E.pct, Math.ceil(hp * 100) + '%'); this.#put('hpS', hp > .5 ? '' : hp > .25 ? 'mid' : 'low', v => { E.hpb.dataset.s = v; });
    this.#put('lowA', hp > .25 || calm ? 1 : (.7 + .3 * Math.sin(this.clock * 6.3)).toFixed(2), v => { E.is.style.opacity = v; });
    const sh = p.shield > 0 ? p.shield / (p.maxHp * BOOST.shield.share) : 0; bar(E.shl, sh); this.#put('shOn', sh > 0, v => E.hpb.classList.toggle('sh', v));

    // speed and nitro
    if (!light.on) { this.sm.kmh = damp(this.sm.kmh, Math.abs(p.speed) * 3.6, 12, dt); this.#put('nd', Math.round((A0 + (A1 - A0) * clamp(this.sm.kmh / 240, 0, 1.02)) * 2) / 2, a => { (E.dSpd.nd ||= $('.needle', E.dSpd)).setAttribute('transform', `rotate(${a} 100 100)`); }); this.#txt(E.dSpd.dg ||= $('.dig', E.dSpd), Math.round(this.sm.kmh));
    this.#put('nit', Math.round(p.nitro), v => E.nit.setAttribute('stroke-dasharray', `${v} 200`)); this.#put('nOn', !!p.nitroOn, v => E.dSpd.classList.toggle('non', v)); }

    // shield, double damage, jammer: a ring that runs out, blinking near the end
    for (const c of this.chips) { const k = c.dataset.b, T = k === 'shield' ? p.shieldT * (sh > 0) : p.boost[k], f = k === 'shield' ? Math.min(sh, T / BOOST.shield.time) : T / BOOST[k].time; this.#put('b' + k, T > 0, v => { c.hidden = !v; }); if (T > 0) { this.#put('c' + k, Math.ceil(f * 50), v => (c.ch ||= $('.ch', c)).setAttribute('stroke-dasharray', `${v * 2} 200`)); this.#put('l' + k, T < 3 && !beat(5), v => c.classList.toggle('low', v)); } }

    // weapons
    const w = p.w; if (w) {
      for (const s of this.slots) { const k = s.dataset.w, n = w.slots[k] || 0; this.#txt(s.b ||= $('b', s), n); this.#put('s' + k, (k === w.cur ? 'c' : '') + (n ? '' : 'e'), v => { s.classList.toggle('c', v.includes('c')); s.classList.toggle('e', v.includes('e')); }); }
      this.#put('cur', w.cur + getLang(), () => { E.wname.textContent = t('w.' + w.cur); });
      { const n = light.on ? 10 : 50; this.#put('heat', Math.round((w.heat || 0) * n), v => { E.heat.firstElementChild.style.width = v / n * 100 + '%'; }); } this.#put('hot', !!(w.hot && beat(5)), v => { E.heat.classList.toggle('hot', v); });
      this.#put('spI', p.special, v => { E.spI.innerHTML = icon(v); }); this.#put('spN', w.special, v => { [...$$('i', E.sp)].forEach((l, i) => l.classList.toggle('on', i < v)); E.sp.classList.toggle('rdy', v > 0); });
      { const n = light.on ? 20 : 100; this.#put('spC', Math.round((w.special >= SPECIAL.max ? 1 : w.charge || 0) * n), v => { $('.ch', E.sp).setAttribute('stroke-dasharray', `${v / n * 100} 200`); }); }
      if (this.view.i === 0) { // a phone has no room for a panel: the round buttons show what they will fire and how much of it is left
        const [f, x] = this.pads, n = w.slots[w.cur] || 0, left = (b, v) => { $('.ammoN', b).textContent = v; b.classList.toggle('gone', !v); };
        this.#put('pw', w.cur, v => { $('.ammoI', f).innerHTML = icon(v); }); this.#put('pn', n, v => left(f, v)); this.#put('xw', p.special, v => { $('.ammoI', x).innerHTML = icon(v); }); this.#put('xn', w.special, v => left(x, v));
      }
    }

    // target
    this.#hide(E.tgt, !tg);
    if (tg) {
      this.#put('tid', tg.id + getLang(), () => { E.tgt.firstElementChild.innerHTML = sil(tg.def.id, 'bg') + `<div class="cl">${sil(tg.def.id)}</div>`; $('b', E.tgt).textContent = this.ui.carName(tg); this.cache.delete('thp'); });
      this.#put('thp', Math.round(clamp(tg.hp / tg.maxHp, 0, 1) * 100), v => { $('em', E.tgt).style.width = $('.cl', E.tgt).style.width = v + '%'; }); this.#put('tsh', tg.shield > 0, v => E.tgt.classList.toggle('sh', v)); if (this.far) this.#txt(E.tgt.lastElementChild, this.dist);
    }
    const th = G.weapons?.threat?.(p); this.#hide(E.threat, !th); this.warnT -= dt;
    if (th && !this.th && this.warnT <= 0 && p.alive && G.state === 'play') { this.warnT = 2; G.audio.play('alarm', this.v.copy(th.pos).sub(p.pos).setLength(8).add(p.pos), 1, 1 - this.view.i * .2); } this.th = th; // once for a salvo, from the side it comes from; lower for the second player
    if (th) { this.#put('thB', !!beat(4), v => E.threat.classList.toggle('b', v)); const q = th.pos || th.position; if (q) E.threat.firstElementChild.style.transform = `rotate(${this.#way(q).toFixed(2)}rad)`; }

    for (const f of this.feedItems) { f.t -= dt; if (f.t < .6) f.e.style.opacity = Math.max(0, f.t / .6); } while (this.feedItems.length && this.feedItems.at(-1).t <= 0) this.feedItems.pop().e.remove();
    if (this.annT > 0 && (this.annT -= dt) <= 0) E.ann.classList.remove('on');
  }
  // where something lies from the own car, as the camera looks: + = right
  #way(q) { const { car: p, cam } = this.view, m = cam.matrixWorld.elements, l = Math.hypot(m[8], m[10]) || 1, fx = -m[8] / l, fz = -m[10] / l, dx = q.x - p.pos.x, dz = q.z - p.pos.z; return Math.atan2(-(dx * fz - dz * fx), dx * fx + dz * fz); }
  // the number over the partner stays an element: two players sit at a computer
  #mate() { const E = this.el, m = this.mate, v = E.mate && m?.alive ? this.v.copy(m.pos) : null; if (!E.mate) return; if (v) { v.y += (m.height || 1.6) * .5 + .9; v.project(this.view.cam); } const on = !!v && v.z < 1 && Math.abs(v.x) < .95 && Math.abs(v.y) < .95; this.#hide(E.mate, !on); if (on) E.mate.style.transform = `translate(${((v.x * .5 + .5) * this.W).toFixed(1)}px,${((-v.y * .5 + .5) * this.H).toFixed(1)}px) translate(-50%,-100%)`; }
  // every mark of this picture; what comes later lies on top
  marks(M) {
    const { car: p, cam, i } = this.view, { W, H, tg, look } = this, v = this.v; let x = W / 2, y = H * .45; this.#radar(M); if (light.on) this.#speed(M);
    if (tg) {
      v.copy(tg.pos); v.y += tg.height ? tg.height * .15 : .4; v.project(cam);
      if (v.z < 1 && Math.abs(v.x) < .97 && Math.abs(v.y) < .95) {
        const s = clamp((tg.radius || 2.4) * 2.7 * H / (2 * Math.tan(cam.fov * Math.PI / 360) * Math.max(4, tg.pos.distanceTo(cam.position))), 54, H * .5); if (!(Math.abs(s - this.retS) < this.retS * .05)) this.retS = s;
        const k = this.retS / 120, r = 54 + 10 / k; x = (v.x * .5 + .5) * W; y = (-v.y * .5 + .5) * H; look[0] = clamp(tg.hp / tg.maxHp, 0, 1); look[1] = +(tg.boost.jam > 0); look[2] = +(tg.shield > 0);
        if (light.on) M.count(1, this.dist, x, y - 50 * k); else { M.say(i, this.dist); M.word(i, 0, x, y - 50 * k); } M.put(SIGHT, x, y, r, r, 0, k, 1, look); if (!light.on) M.word(i, 1, x, y - 50 * k);
      }
    }
    if (this.hitT > 0) M.put(HIT, x, y, 23, 23, 0, this.hitS * (.8 + this.hitT * 1.6), 1, this.hitC);
    const f = Math.min(H * .56, W * .6, this.rem * 30) / 400; for (const h of this.hurts) { const a = this.#way(h.p), r = 164.5 * f; M.put(HURT, W / 2 + Math.sin(a) * r, H * .47 - Math.cos(a) * r, 66, 17, a, f, h.t, WHITE); }
    let n = 0; for (const c of this.foes) {
      v.copy(c.pos).project(cam); if (v.z < 1 && Math.abs(v.x) < .96 && Math.abs(v.y) < .96) continue; if (n++ === 8) break;
      const a = this.#way(c.pos); M.put(ARROW, W / 2 + Math.sin(a) * W * .36, H * .47 - Math.cos(a) * H * .27, 19, 19, a, Math.max(26, this.rem * 1.8) / 40, clamp(1.15 - c.pos.distanceTo(p.pos) / 220, .28, .95), c === this.mate ? TEAM[1 - i] : c === tg ? HOT : CREAM);
    }
  }
  #speed(M) {
    const { car: p } = this.view, [x, y, R] = this.dial, u = R / 100, [h, w] = M.half, v = this.sm.kmh = damp(this.sm.kmh, Math.abs(p.speed) * 3.6, 12, this.dt || 0), a = (A0 + (A1 - A0) * clamp(v / 240, 0, 1.02)) * Math.PI / 180, N = this.tank; this.dt = 0;
    M.put(DIAL, x, y, h, h, 0, 1, 1, M.face); N[0] = p.nitroOn ? .788 : .345; N[1] = p.nitroOn ? 1 : .722; N[2] = p.nitroOn ? .957 : .682; N[3] = clamp(p.nitro / 100, 0, 1); if (N[3] > .005) M.put(NITRO, x, y, 88, 88, 0, u, 1, N); M.put(DIAL, x, y, w, h, a, 1, 1, M.hand); M.count(0, String(Math.round(v)), x, y + 46 * u);
  }
  #radar(M) {
    const { car: p } = this.view, { x: X, z: Z } = p.pos, [x, y, R] = this.scope, here = this.here, u = R / 100, m = R * .93 / RADAR_R, l = Math.hypot(p.fwd.x, p.fwd.z) || 1, fx = p.fwd.x / l, fz = p.fwd.z / l; // forward up, left (+X local) to the left
    here[0] = X; here[1] = Z; here[2] = fx; here[3] = fz; M.put(SCOPE, x, y, 102, 102, 0, u, (this.G.time || 0) * 1.6 % TAU, here); let a = -fx * R * .83, b = fz * R * .83; for (let i = 0; i < 4; i++) { M.wind(i, x + a, y + b); [a, b] = [-b, a]; }
    for (const q of this.G.world?.pickups || []) { if (!q.active) continue; const dx = q.pos.x - X, dz = q.pos.z - Z, a = -(dx * fz - dz * fx) * m, b = -(dx * fx + dz * fz) * m; if (Math.hypot(a, b) < R * .8) M.put(q.type === 'repair' ? PLUS : BOOST[q.type] ? COIN : GEM, x + a, y + b, 6, 6, 0, u, 1, PICKUP[q.type] || CREAM); }
    for (const c of this.foes) {
      const dx = c.pos.x - X, dz = c.pos.z - Z; let a = -(dx * fz - dz * fx) * m, b = -(dx * fx + dz * fz) * m; const d = Math.hypot(a, b), e = R * .74, out = d > e; if (out) { a *= e / d; b *= e / d; }
      M.put(CAR, x + a, y + b, 1.6, 1.6, Math.atan2(-(c.fwd.x * fz - c.fwd.z * fx), c.fwd.x * fx + c.fwd.z * fz), (out ? 5 : 7.5) * u, out ? .55 : 1, c === this.mate ? TEAM[1 - this.view.i] : FOE); if (c === this.tg) M.put(BOX, x + a, y + b, 13, 13, 0, u, 1, CREAM);
    }
    M.put(OWN, x, y, 10, 10, 0, u, 1, CREAM);
  }
}
