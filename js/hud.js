// One player's instruments: dials, radar, weapons, sight and messages. Reads its view every frame; never changes the simulation.
import * as THREE from 'three';
import { clamp, damp } from './util.js';
import { WEAPON_ORDER, SPECIAL, BOOST } from './config.js';
import { icons } from './vehicles.js';
import { t, getLang } from './i18n.js';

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
const bezel = `<circle cx="100" cy="100" r="99" fill="#0a0f10"/><circle cx="100" cy="100" r="95" fill="none" stroke="url(#bz)" stroke-width="8"/><circle cx="100" cy="100" r="90" fill="none" stroke="#060909" stroke-width="2"/>`;
const screws = [45, 135, 225, 315].map(a => { const p = P(a, 95); return `<circle cx="${p[0]}" cy="${p[1]}" r="3.200" fill="#cfc3a4"/><path d="M${p[0] - 2} ${p[1]}l4 0" stroke="#3a3527" stroke-width="1"/>`; }).join('');
const A0 = -130, A1 = 130;
function dial(name, { max, step, minor, label, red, extra = '' }) {
  const a = v => A0 + (A1 - A0) * v / max; let s = '';
  for (let v = 0; v <= max + .01; v += minor) { const M = Math.abs(v / step - Math.round(v / step)) < .01, p = P(a(v), 84), q = P(a(v), M ? 70 : 77); s += `<path d="M${p}L${q}" stroke="#efe3c6" stroke-width="${M ? 3.200 : 1.500}"/>`; if (M) { const l = P(a(v), 56); s += `<text class="num" x="${l[0]}" y="${+l[1] + 6}">${v}</text>`; } }
  return `<div class="dial ${name}" aria-hidden="true"><svg viewBox="0 0 200 200">${bezel}<circle cx="100" cy="100" r="88" fill="url(#fc)"/>
    ${red ? `<path d="${arc(a(red[0]), a(red[1]), 87)}" stroke="#d5452a" stroke-width="5" fill="none"/>` : ''}${s}
    <text class="lab" x="100" y="82">${label}</text>${extra}</svg>
    <svg class="needle" viewBox="0 0 200 200"><path d="M96.500 118 98.800 24h2.400L103.500 118z" fill="#ff6a3c"/><path d="M95 104h10l2 22h-14z" fill="#1b2324"/></svg><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="10" fill="#2a3233" stroke="#0a0f10" stroke-width="2"/>
    <text class="dig" x="100" y="146">0</text><path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".07"/>${screws}</svg><i></i></div>`;
}

// ---- marks -----------------------------------------------------------------
// What moves with the picture (the sight, the arrows, the hits) is painted into the picture, right after its last pass. As elements of the page these few lines made the browser put the whole screen together anew for every
// picture, and that warmed a phone more than everything else here. A mark is a rectangle with a shape worked out point by point: its lines stay sharp and equally wide at any size. Places are in the pixels of the panel, as in the style sheet.
const WORD = 0, SIGHT = 1, HIT = 2, ARROW = 3, HURT = 4, ROOM = 64, rgb = h => [16, 8, 0].map(b => +((h >> b & 255) / 255).toFixed(4)), vec = h => `vec3(${rgb(h).map(v => v.toFixed(4))})`;
const MARK_VS = `attribute vec4 a, b, c; uniform vec3 view; varying vec2 p, tx; varying vec4 vb, vc;
  void main(){ p = position.xy*a.zw; tx = mix(c.xy, c.zw, position.xy*.5 + .5); vb = b; vc = c; float s = sin(b.x), k = cos(b.x); vec2 q = (a.xy + mat2(k, s, -s, k)*p*b.y)*view.xy; gl_Position = vec4(q.x - 1., 1. - q.y, 0., 1.); }`;
const MARK_FS = `uniform sampler2D t; uniform vec3 view; varying vec2 p, tx; varying vec4 vb, vc; vec4 o = vec4(0.); float u, e;
  float C(float d){ return clamp(.5 - d/e, 0., 1.); } // how much of this point lies inside an edge that is d away
  float S(float d){ return 1./(1. + exp(.85*d/u)); } // the same in a shadow two pixels soft
  float B(float d, float h){ return S(abs(d) - h) - S(abs(d) + h); } // and in that of a stripe
  void on(vec3 c, float m){ o = vec4(c*m, m) + o*(1. - m); }
  void main(){
    int kind = int(vb.z + .5); u = 1./vb.y; e = u/view.z; vec2 q = abs(p); // u: a pixel of the panel, e: one of the picture, both in the units of the shape
    if(kind == ${WORD}) o = texture2D(t, tx);
    else if(kind == ${SIGHT}){ // four corners, a cross, a point and the rival's hit points; c: how many are left, jammer, shield
      float hi = max(q.x, q.y), lo = min(q.x, q.y), cut = (q.x + q.y - 80.)*.7071, mid = (hi - lo)*.7071, f = max(hi - 46., cut), w = 1.7*u, r = length(p), line = max(abs(f) - w, 18. - lo), soft = B(f, w)*S(18. - lo), dip = B(r, 2.); vec2 h = abs(p - vec2(0., 54.)) - vec2(28., 0.);
      if(vc.y > .5){ line = min(max(abs(hi - 46.) - w, abs(abs(lo - 26.) - 5.5) - 2.5), max(abs(cut) - w, mid - 2.5)); soft = B(hi - 46., w)*(B(lo - 20.5, 2.5) + B(lo - 31.5, 2.5)) + B(cut, w)*B(mid, 2.5); } // dashes
      o.a = min(1., soft + B(lo, 1.3*u)*B(hi - 11., 4.) + dip*dip + B(h.y, 3.5*u)*S(h.x));
      vec3 pale = ${vec(0xffe9b8)}, blue = ${vec(0x62ecff)}; on(vc.y > .5 ? ${vec(0xf4ff5a)} : ${vec(0xff6a3c)}, C(line)); on(pale, C(max(lo - 1.3*u, abs(hi - 11.) - 4.))); on(pale, C(r - 2.)); if(vc.z > .5) on(blue, C(abs(r - 2.) - 1.3*u));
      on(${vec(0x0b1415)}, C(max(h.x, h.y - 3.5*u))); on(vc.z > .5 ? blue : pale, C(max(abs(p.x + 28. - 28.*vc.x) - 28.*vc.x, h.y - 2.*u)));
    } else if(kind == ${HIT}) on(vc.rgb, C(length(q - clamp((q.x + q.y)*.5, 9., 20.)) - 2.));
    else if(kind == ${ARROW}){ float d = max(dot(vec2(q.x, p.y + 15.), vec2(.8793, -.4763)), dot(vec2(q.x - 13., p.y - 9.), vec2(-.4191, .9080))); on(${vec(0x101819)}, C(d - 1.5)); on(vc.rgb, C(d)); }
    else { vec2 v = vec2(q.x, p.y - 164.5); float d = max(abs(length(v) - 168.5) - 10.5, dot(v - vec2(62., -168.), vec2(.7894, .6139))); on(${vec(0xc8402a)}, C(d)); on(${vec(0xffb394)}, C(abs(d) - 1.5)); }
    gl_FragColor = o*vb.w; }`;
class Marks {
  constructor(ui) {
    const gfx = ui.G.gfx, g = this.geo = new THREE.InstancedBufferGeometry(), B = this.ib = new THREE.InstancedInterleavedBuffer(this.d = new Float32Array(ROOM * 12), 12).setUsage(THREE.DynamicDrawUsage); this.said = [];
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); ['a', 'b', 'c'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(B, 4, i * 4)));
    this.g = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); const t = this.tex = new THREE.CanvasTexture(this.g.canvas); t.minFilter = THREE.LinearFilter; t.generateMipmaps = t.flipY = false; t.premultiplyAlpha = true;
    const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { t: { value: t }, view: { value: this.view = new THREE.Vector3() } }, vertexShader: MARK_VS, fragmentShader: MARK_FS, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
    mesh.frustumCulled = mesh.visible = false; mesh.renderOrder = 1; gfx.pFinal.scene.add(mesh); document.fonts?.addEventListener?.('loadingdone', () => { this.said = []; });
    gfx.onView.push((eye, focus, view) => { // one buffer for everybody: each player's marks go in right before their half is drawn
      this.n = 0; if (ui.screen === 'play' && view.car) { const h = view.hud, z = gfx.rt.width / h.W; if (z !== this.view.z || h.em !== this.em) this.#fit(z, h.em); this.view.set(2 / h.W, 2 / h.H, z); h.marks(this); }
      mesh.visible = this.n > 0; g.instanceCount = this.n; B.clearUpdateRanges(); B.addUpdateRange(0, this.n * 12); B.needsUpdate = true;
    });
  }
  put(kind, x, y, w, h, turn, k, alpha, c) { if (this.n === ROOM) return; const d = this.d, o = this.n++ * 12; d[o] = x; d[o + 1] = y; d[o + 2] = w; d[o + 3] = h; d[o + 4] = turn; d[o + 5] = k; d[o + 6] = kind; d[o + 7] = alpha; d[o + 8] = c[0]; d[o + 9] = c[1]; d[o + 10] = c[2]; d[o + 11] = c[3] || 0; }
  // Letters come from a small canvas, at the very size they are shown at: for each player a row with the shadow and one with the letters, because the lines of the sight go between them
  #fit(z, em) { this.em = em; const c = this.g.canvas; c.width = this.w = Math.ceil((em * 6.2 + 12) * z); c.height = (this.h = Math.ceil((em * 1.1 + 12) * z)) * 4; this.tex.dispose(); this.said = []; }
  say(i, text) {
    if (this.said[i] === text) return; this.said[i] = text; const { g, w, h, em } = this, z = this.view.z, y = i * 2 * h + (6 + em * .85) * z; g.clearRect(0, i * 2 * h, w, h * 2); g.font = `400 ${em * z}px "Saira Stencil One",sans-serif`; g.textAlign = 'center'; g.fillStyle = '#fff3d2';
    g.fillText(text, w / 2, y + h); g.shadowColor = '#000'; g.shadowBlur = 4 * z; g.shadowOffsetX = w * 2; g.fillText(text, w * -1.5, y); g.shadowColor = '#0000'; this.tex.needsUpdate = true;
  }
  word(i, row, x, y) { const z = this.view.z, r = i * 2 + row; this.put(WORD, x, y + (this.h / 2 / z - 6 - this.em * .85), this.w / 2 / z, this.h / 2 / z, 0, 1, 1, ROWS[r]); } // y: the line it stands on
}
const ROWS = [0, 1, 2, 3].map(r => [0, r / 4, 1, r / 4 + .25]), CREAM = rgb(0xefe3c6), HOT = rgb(0xff6a3c), WHITE = rgb(0xfff6de), BLUE = rgb(0x62ecff), TEAM = SEAT.map(c => rgb(parseInt(c.slice(1), 16)));

const RADAR_R = 120, SLOW = .06; // metres shown on the radar; seconds between two looks at the figures: fifteen times a second, all of them in the same picture
export const DEFS = '<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="bz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0e4c6"/><stop offset=".5" stop-color="#8d8468"/><stop offset="1" stop-color="#4a4636"/></linearGradient><radialGradient id="fc" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#1b2627"/><stop offset="1" stop-color="#0b1112"/></radialGradient></defs></svg>'; // paint shared by every dial

export class Hud {
  constructor(ui, view, root, two) {
    this.ui = ui; this.G = ui.G; this.view = view; this.root = root; this.v = new THREE.Vector3(); this.cache = new Map(); root.innerHTML = this.#html(two); const E = this.el = {};
    for (const n of ['left', 'leftL', 'time', 'scoreL', 'feed', 'tgt', 'scope', 'sp', 'spI', 'wname', 'heat', 'hpb', 'was', 'is', 'shl', 'pct', 'dSpd', 'nit', 'threat', 'ann', 'mate']) E[n] = $('.' + n, root);
    this.pads = ['fire', 'special'].map(n => document.querySelector(`#pads [data-b=${n}]`)); this.slots = $$('.slots [data-w]', root); this.chips = $$('.bo [data-b]', root); this.rc = E.scope.getContext('2d'); this.dist = ''; this.look = [0, 0, 0]; ui.marks ||= new Marks(ui); this.fresh(); view.hud = this;
  }
  fresh() { this.feedItems?.forEach(f => f.e.remove()); this.feedItems = []; this.hurts = []; this.sm = { hp: 0, kmh: 0 }; this.hitT = this.annT = this.distT = 0; this.wait = 1; this.el.ann.classList.remove('on'); } // before a battle
  size(w, h, k, rem) { this.W = w / k; this.H = h / k; this.rem = rem; this.em = rem * .95; const r = this.el.scope, n = Math.round(r.offsetWidth * k * Math.min(2, devicePixelRatio || 1)); if (n && r.width !== n) r.width = r.height = n; } // k: how much the whole panel is shrunk
  #html(two) {
    return `<div class="tl"><div class="plate count">${two ? `<div class="who">${this.view.i + 1}</div>` : ''}<div><b class="left">0</b><span class="leftL"></span></div><div><b class="time">0:00</b><span class="scoreL"></span></div></div><ul class="feed" aria-live="polite"></ul></div>
    <div class="plate tgt" hidden><div class="ts"></div><div><b></b><i><em></em></i></div><span></span></div>
    <div class="radar"><svg viewBox="0 0 200 200">${bezel}<circle cx="100" cy="100" r="89" fill="#0d1a19"/></svg><canvas class="scope"></canvas><svg viewBox="0 0 200 200" class="gl"><path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".08"/><path d="M100 3l6 9h-12z" fill="#ff6a3c"/>${screws}</svg></div>
    <div class="wp"><div class="plate cur"><div class="sp"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg><div class="spI"></div><p>${'<i></i>'.repeat(SPECIAL.max)}</p></div>
        <div class="vit"><div class="hpb"><b>HP</b><div class="bar"><i class="was"></i><i class="is"></i><i class="shl"></i></div><span class="pct"></span></div><div class="wn"><span class="wname"></span><div class="heat" title="${t('hud.heat')}"><i></i></div></div></div>
        <div class="slots">${WEAPON_ORDER.map((w, i) => `<div data-w="${w}"><kbd>${i + 1}</kbd>${icon(w)}<b>0</b></div>`).join('')}</div></div>
    </div>
    <div class="bo">${Object.keys(BOOST).map(k => `<div data-b="${k}" hidden><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg>${icon(k)}</div>`).join('')}</div>
    <div class="dials">${dial('dSpd', { max: 240, step: 40, minor: 10, label: t('hud.speed'), red: [200, 240], extra: `<path d="${arc(222, 138, 80)}" stroke="#2b3738" stroke-width="13" fill="none"/><path class="nit" d="${arc(222, 138, 80)}" stroke="#58b8ae" stroke-width="13" fill="none" pathLength="100" stroke-dasharray="100 200"/><text class="lab" x="100" y="169">${t('hud.nitro')}</text>` })}</div>
    ${two ? `<div class="mate" hidden>${2 - this.view.i}</div>` : ''}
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
    const G = this.G, { car: p, i } = this.view; if (!p) return;
    const tg = this.tg = p.target && p.target.alive ? p.target : null; this.foes = G.cars.filter(c => c !== p && c.alive); this.mate = G.views.length > 1 ? G.views[1 - i].car : null;
    if (tg && (!((this.distT -= dt) > 0) || this.distI !== tg.id)) { this.distT = .12; this.distI = tg.id; this.dist = Math.round(tg.pos.distanceTo(p.pos)) + ' m'; }
    this.hitT = Math.max(0, this.hitT - dt); for (const h of this.hurts) h.t -= dt * 1.1; this.hurts = this.hurts.filter(h => h.t > 0);
    if ((this.wait += dt) > SLOW) { this.#figures(this.wait); this.wait = 0; }
    this.#mate(); this.#radar(p, this.foes, tg, this.mate);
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
    this.sm.kmh = damp(this.sm.kmh, Math.abs(p.speed) * 3.6, 12, dt); this.#put('nd', (A0 + (A1 - A0) * clamp(this.sm.kmh / 240, 0, 1.02)).toFixed(1), a => { (E.dSpd.nd ||= $('.needle', E.dSpd)).style.transform = `rotate(${a}deg)`; }); this.#txt(E.dSpd.dg ||= $('.dig', E.dSpd), Math.round(this.sm.kmh));
    this.#put('nit', Math.round(p.nitro), v => E.nit.setAttribute('stroke-dasharray', `${v} 200`)); this.#put('nOn', !!p.nitroOn, v => E.dSpd.classList.toggle('non', v));

    // shield, double damage, jammer: a ring that runs out, blinking near the end
    for (const c of this.chips) { const k = c.dataset.b, T = k === 'shield' ? p.shieldT * (sh > 0) : p.boost[k], f = k === 'shield' ? Math.min(sh, T / BOOST.shield.time) : T / BOOST[k].time; this.#put('b' + k, T > 0, v => { c.hidden = !v; }); if (T > 0) { this.#put('c' + k, Math.ceil(f * 50), v => (c.ch ||= $('.ch', c)).setAttribute('stroke-dasharray', `${v * 2} 200`)); this.#put('l' + k, T < 3 && !beat(5), v => c.classList.toggle('low', v)); } }

    // weapons
    const w = p.w; if (w) {
      for (const s of this.slots) { const k = s.dataset.w, n = w.slots[k] || 0; this.#txt(s.b ||= $('b', s), n); this.#put('s' + k, (k === w.cur ? 'c' : '') + (n ? '' : 'e'), v => { s.classList.toggle('c', v.includes('c')); s.classList.toggle('e', v.includes('e')); }); }
      this.#put('cur', w.cur + getLang(), () => { E.wname.textContent = t('w.' + w.cur); });
      this.#put('heat', Math.round((w.heat || 0) * 50), v => { E.heat.firstElementChild.style.width = v * 2 + '%'; }); this.#put('hot', !!(w.hot && beat(5)), v => { E.heat.classList.toggle('hot', v); });
      this.#put('spI', p.def.special, v => { E.spI.innerHTML = icon(v); }); this.#put('spN', w.special, v => { [...$$('i', E.sp)].forEach((l, i) => l.classList.toggle('on', i < v)); E.sp.classList.toggle('rdy', v > 0); });
      this.#put('spC', Math.round((w.special >= SPECIAL.max ? 1 : w.charge || 0) * 100), v => { $('.ch', E.sp).setAttribute('stroke-dasharray', `${v} 200`); });
      if (this.view.i === 0) { // a phone has no room for a panel: the round buttons show what they will fire and how much of it is left
        const [f, x] = this.pads, n = w.slots[w.cur] || 0, left = (b, v) => { $('.ammoN', b).textContent = v; b.classList.toggle('gone', !v); };
        this.#put('pw', w.cur, v => { $('.ammoI', f).innerHTML = icon(v); }); this.#put('pn', n, v => left(f, v)); this.#put('xw', p.def.special, v => { $('.ammoI', x).innerHTML = icon(v); }); this.#put('xn', w.special, v => left(x, v));
      }
    }

    // target
    this.#hide(E.tgt, !tg);
    if (tg) {
      this.#put('tid', tg.id + getLang(), () => { E.tgt.firstElementChild.innerHTML = sil(tg.def.id, 'bg') + `<div class="cl">${sil(tg.def.id)}</div>`; $('b', E.tgt).textContent = this.ui.carName(tg); this.cache.delete('thp'); });
      this.#put('thp', Math.round(clamp(tg.hp / tg.maxHp, 0, 1) * 100), v => { $('em', E.tgt).style.width = $('.cl', E.tgt).style.width = v + '%'; }); this.#put('tsh', tg.shield > 0, v => E.tgt.classList.toggle('sh', v)); this.#txt(E.tgt.lastElementChild, this.dist);
    }
    const th = G.weapons?.threat?.(p); this.#hide(E.threat, !th); if (th) { this.#put('thB', !!beat(4), v => E.threat.classList.toggle('b', v)); const q = th.pos || th.position; if (q) E.threat.firstElementChild.style.transform = `rotate(${this.#way(q).toFixed(2)}rad)`; }

    for (const f of this.feedItems) { f.t -= dt; if (f.t < .6) f.e.style.opacity = Math.max(0, f.t / .6); } while (this.feedItems.length && this.feedItems.at(-1).t <= 0) this.feedItems.pop().e.remove();
    if (this.annT > 0 && (this.annT -= dt) <= 0) E.ann.classList.remove('on');
  }
  // where something lies from the own car, as the camera looks: + = right
  #way(q) { const { car: p, cam } = this.view, m = cam.matrixWorld.elements, l = Math.hypot(m[8], m[10]) || 1, fx = -m[8] / l, fz = -m[10] / l, dx = q.x - p.pos.x, dz = q.z - p.pos.z; return Math.atan2(-(dx * fz - dz * fx), dx * fx + dz * fz); }
  // the number over the partner stays an element: two players sit at a computer
  #mate() { const E = this.el, m = this.mate, v = E.mate && m?.alive ? this.v.copy(m.pos) : null; if (!E.mate) return; if (v) { v.y += (m.height || 1.6) * .5 + .9; v.project(this.view.cam); } const on = !!v && v.z < 1 && Math.abs(v.x) < .95 && Math.abs(v.y) < .95; this.#hide(E.mate, !on); if (on) E.mate.style.transform = `translate(${((v.x * .5 + .5) * this.W).toFixed(1)}px,${((-v.y * .5 + .5) * this.H).toFixed(1)}px) translate(-50%,-100%)`; }
  // every mark of this picture; what comes later lies on top
  marks(M) {
    const { car: p, cam, i } = this.view, { W, H, tg, look } = this, v = this.v; let x = W / 2, y = H * .45;
    if (tg) {
      v.copy(tg.pos); v.y += tg.height ? tg.height * .15 : .4; v.project(cam);
      if (v.z < 1 && Math.abs(v.x) < .97 && Math.abs(v.y) < .95) {
        const s = clamp((tg.radius || 2.4) * 2.7 * H / (2 * Math.tan(cam.fov * Math.PI / 360) * Math.max(4, tg.pos.distanceTo(cam.position))), 54, H * .5); if (!(Math.abs(s - this.retS) < this.retS * .05)) this.retS = s;
        const k = this.retS / 120, r = 54 + 10 / k; x = (v.x * .5 + .5) * W; y = (-v.y * .5 + .5) * H; look[0] = clamp(tg.hp / tg.maxHp, 0, 1); look[1] = +(tg.boost.jam > 0); look[2] = +(tg.shield > 0);
        M.say(i, this.dist); M.word(i, 0, x, y - 50 * k); M.put(SIGHT, x, y, r, r, 0, k, 1, look); M.word(i, 1, x, y - 50 * k);
      }
    }
    if (this.hitT > 0) M.put(HIT, x, y, 23, 23, 0, this.hitS * (.8 + this.hitT * 1.6), 1, this.hitC);
    const f = Math.min(H * .56, W * .6, this.rem * 30) / 400; for (const h of this.hurts) { const a = this.#way(h.p), r = 164.5 * f; M.put(HURT, W / 2 + Math.sin(a) * r, H * .47 - Math.cos(a) * r, 66, 17, a, f, h.t, WHITE); }
    let n = 0; for (const c of this.foes) {
      v.copy(c.pos).project(cam); if (v.z < 1 && Math.abs(v.x) < .96 && Math.abs(v.y) < .96) continue; if (n++ === 8) break;
      const a = this.#way(c.pos); M.put(ARROW, W / 2 + Math.sin(a) * W * .36, H * .47 - Math.cos(a) * H * .27, 19, 19, a, Math.max(26, this.rem * 1.8) / 40, clamp(1.15 - c.pos.distanceTo(p.pos) / 220, .28, .95), c === this.mate ? TEAM[1 - i] : c === tg ? HOT : CREAM);
    }
  }
  #radar(p, foes, tg, mate) {
    const g = this.rc, w = this.el.scope.width, R = w / 2; if (!w) return; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, w); g.translate(R, R); const u = R / 100, k = R * .93 / RADAR_R; g.save(); g.beginPath(); g.arc(0, 0, R * .99, 0, 7); g.clip();
    const l = Math.hypot(p.fwd.x, p.fwd.z) || 1, fx = p.fwd.x / l, fz = p.fwd.z / l, X = (x, z) => -(x * fz - z * fx) * k, Y = (x, z) => -(x * fx + z * fz) * k; // forward up, left (+X local) to the left
    g.strokeStyle = 'rgba(150,196,178,.26)'; g.lineWidth = 1.2 * u; for (const r of [40, 80]) { g.beginPath(); g.arc(0, 0, r * k, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(-R, 0); g.lineTo(R, 0); g.moveTo(0, -R); g.lineTo(0, R); g.stroke();
    // arena edge
    g.strokeStyle = 'rgba(213,69,42,.75)'; g.lineWidth = 2.4 * u; g.beginPath(); for (let i = 0; i <= 48; i++) { const a = i / 48 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r = 206 / Math.pow(c ** 4 + s ** 4, .25), x = c * r - p.pos.x, z = s * r - p.pos.z; i ? g.lineTo(X(x, z), Y(x, z)) : g.moveTo(X(x, z), Y(x, z)); } g.stroke();
    // sweep
    const sw = (this.G.time || 0) * 1.6 % (Math.PI * 2); if (g.createConicGradient) { const c = g.createConicGradient(sw, 0, 0); c.addColorStop(0, 'rgba(120,200,176,0)'); c.addColorStop(.84, 'rgba(120,200,176,0)'); c.addColorStop(1, 'rgba(120,200,176,.30)'); g.fillStyle = c; g.beginPath(); g.arc(0, 0, R, 0, 7); g.fill(); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${17 * u}px "Saira Condensed",sans-serif`; g.fillStyle = '#efe3c6'; for (const [n, x, z] of [['n', 0, -1], ['e', 1, 0], ['s', 0, 1], ['w', -1, 0]]) { const a = Math.atan2(Y(x, z), X(x, z)); g.fillText(t('dir.' + n), Math.cos(a) * R * .83, Math.sin(a) * R * .83); }
    for (const q of this.G.world?.pickups || []) {
      if (!q.active) continue; const x = X(q.pos.x - p.pos.x, q.pos.z - p.pos.z), y = Y(q.pos.x - p.pos.x, q.pos.z - p.pos.z); if (Math.hypot(x, y) > R * .8) continue; const s = 4.6 * u;
      if (q.type === 'repair') { g.fillStyle = '#6fd3a4'; g.fillRect(x - s, y - s * .36, s * 2, s * .72); g.fillRect(x - s * .36, y - s, s * .72, s * 2); } else { g.fillStyle = { nitro: '#58b8ae', special: '#e0a33a', shield: '#5cf0ff', power: '#ff4a3a', jam: '#f4ff3a' }[q.type] || '#efe3c6'; if (BOOST[q.type]) { g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); g.strokeStyle = '#0d1a19'; g.lineWidth = 1.6 * u; g.beginPath(); g.arc(x, y, s * .5, 0, 7); g.stroke(); continue; } g.beginPath(); g.moveTo(x, y - s); g.lineTo(x + s, y); g.lineTo(x, y + s); g.lineTo(x - s, y); g.fill(); }
    }
    for (const c of foes) {
      let x = X(c.pos.x - p.pos.x, c.pos.z - p.pos.z), y = Y(c.pos.x - p.pos.x, c.pos.z - p.pos.z); const d = Math.hypot(x, y), e = R * .74, out = d > e; if (out) { x *= e / d; y *= e / d; }
      const a = Math.atan2(Y(c.fwd.x, c.fwd.z), X(c.fwd.x, c.fwd.z)); g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c === mate ? SEAT[mate.view.i] : '#ff5a34'; g.globalAlpha = out ? .55 : 1; const s = (out ? 5 : 7.5) * u; g.beginPath(); g.moveTo(s * 1.25, 0); g.lineTo(-s, s * .85); g.lineTo(-s * .5, 0); g.lineTo(-s, -s * .85); g.fill(); g.restore(); if (c === tg) { g.strokeStyle = '#efe3c6'; g.lineWidth = 2 * u; g.strokeRect(x - 11 * u, y - 11 * u, 22 * u, 22 * u); }
    }
    g.fillStyle = '#efe3c6'; g.beginPath(); g.moveTo(0, -9 * u); g.lineTo(6.500 * u, 7 * u); g.lineTo(0, 3.500 * u); g.lineTo(-6.500 * u, 7 * u); g.fill(); g.restore();
  }
}
