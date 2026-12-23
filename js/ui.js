// Menus and the cockpit-dial HUD. Reads G every frame; never changes the simulation.
import * as THREE from 'three';
import { clamp, damp, store } from './util.js';
import { CARS, WEAPON_ORDER, SPECIAL, BOOST, FPS } from './config.js';
import { icons } from './vehicles.js';
import { stage } from './stage.js';
import { t, up, setLang, getLang, LANGS } from './i18n.js';

const calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

export const DEFAULTS = { lang: 'en', quality: 'medium', sfx: 0.8, music: 0.5, mute: false, fps: FPS[0] };
export const loadSettings = () => { const s = { ...DEFAULTS, ...store.get('settings', {}) }; if (!LANGS[s.lang]) s.lang = DEFAULTS.lang; return s; };

// ---- drawings --------------------------------------------------------------
const SIL = { ...icons, // side views, nose to the right, 120 x 50
  wolf: ['M3 34 4 22 14 19 40 10Q52 7 62 9L78 20Q102 20 114 25L117 34ZM44 13 28 20H55V11.500ZM58 11.500V20H71L62 12Z', [[26, 35, 9], [94, 35, 9]]],
  nomad: ['M6 31V9Q6 7 9 7H71L84 19 109 21Q114 22 114 26V31ZM12 11V19H33V11ZM37 11V19H57V11ZM61 11V19H78L70 11ZM14 3H66V5H14Z', [[27, 34, 12], [95, 34, 12]]],
  hornet: ['M3 36V8Q3 4 8 4H94Q98 4 99 8L101 19 113 21Q117 22 117 26V36ZM9 10V19H20V10ZM24 10V19H35V10ZM39 10V19H50V10ZM54 10V19H65V10ZM69 10V19H80V10ZM84 10V31H94V10ZM5 24V26H81V24Z', [[25, 37, 8], [102, 37, 8]]],
  fox: ['M12 31 18 22H44L82 23 109 28 111 32ZM40 22 50 7H66L84 23H80L64 10H52L45 22ZM20 21 26 12 34 12 36 14 28 14 25 21Z', [[23, 33, 13], [97, 36, 9]]],
  tanker: ['M3 28V15Q3 6 12 6H66Q75 6 75 15V28ZM20 6V28H22V6ZM54 6V28H56V6ZM3 30H116V35H3ZM80 29V6Q80 4 83 4H96L104 17 113 19Q116 20 116 23V29ZM86 9V17H99L94 9Z', [[15, 37, 8], [34, 37, 8], [101, 37, 8]]],
  frost: ['M6 36V17Q6 13 10 13H88Q93 13 95 17L101 26 112 28Q115 29 115 32V36ZM18 18V28H48V18ZM76 18V27H94L89 18ZM40 12 46 2Q50-3 54 2L60 12Z', [[25, 37, 8.500], [97, 37, 8.500]]],
};
const sil = (id, cls = '') => `<svg class="sil ${cls}" viewBox="0 -2 120 50" aria-hidden="true"><path fill-rule="evenodd" d="${SIL[id][0]}"/>${SIL[id][1].map(w => `<circle cx="${w[0]}" cy="${w[1]}" r="${w[2]}" class="ty"/><circle cx="${w[0]}" cy="${w[1]}" r="${w[2] * .45}" class="rim"/>`).join('')}</svg>`;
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
  freeze: '<path d="M32 3v26M20.700 9.500l22.600 13M43.300 9.500l-22.600 13M28 5l4 4 4-4M28 27l4-4 4 4M20 15l5.500-1.500L24 8M44 17l-5.500 1.500L40 24M24 24l1.500-5.500L20 17M40 8l-1.500 5.500L44 15"/>',
};
const icon = (n, c = '') => `<svg class="ico ${c}" viewBox="0 0 64 32" aria-hidden="true">${ICON[n]}</svg>`;

const P = (a, r) => { const q = (a - 90) * Math.PI / 180; return [(100 + Math.cos(q) * r).toFixed(2), (100 + Math.sin(q) * r).toFixed(2)]; };
const arc = (a, b, r) => `M${P(a, r)}A${r} ${r} 0 ${Math.abs(b - a) > 180 ? 1 : 0} ${b > a ? 1 : 0} ${P(b, r)}`;
const bezel = `<circle cx="100" cy="100" r="99" fill="#0a0f10"/><circle cx="100" cy="100" r="95" fill="none" stroke="url(#bz)" stroke-width="8"/><circle cx="100" cy="100" r="90" fill="none" stroke="#060909" stroke-width="2"/>`;
const screws = [45, 135, 225, 315].map(a => { const p = P(a, 95); return `<circle cx="${p[0]}" cy="${p[1]}" r="3.200" fill="#cfc3a4"/><path d="M${p[0] - 2} ${p[1]}l4 0" stroke="#3a3527" stroke-width="1"/>`; }).join('');
const A0 = -130, A1 = 130;
function dial(id, { max, step, minor, label, red, warn, extra = '', rim = '' }) {
  const a = v => A0 + (A1 - A0) * v / max; let s = '';
  for (let v = 0; v <= max + .01; v += minor) { const M = Math.abs(v / step - Math.round(v / step)) < .01, p = P(a(v), 84), q = P(a(v), M ? 70 : 77); s += `<path d="M${p}L${q}" stroke="#efe3c6" stroke-width="${M ? 3.200 : 1.500}"/>`; if (M && !(max === 100 && (v < 1 || v > 99))) { const l = P(a(v), 56); s += `<text class="num" x="${l[0]}" y="${+l[1] + 6}">${v}</text>`; } }
  return `<div class="dial" id="${id}" aria-hidden="true"><svg viewBox="0 0 200 200">${bezel}<circle cx="100" cy="100" r="88" fill="url(#fc)"/>
    ${warn ? `<path d="${arc(a(warn[0]), a(warn[1]), 87)}" stroke="#e0a33a" stroke-width="5" fill="none"/>` : ''}${red ? `<path d="${arc(a(red[0]), a(red[1]), 87)}" stroke="#d5452a" stroke-width="5" fill="none"/>` : ''}${s}
    <text class="lab" x="100" y="${extra ? 82 : 164}">${label}</text>${extra}${rim}</svg>
    <svg class="needle" viewBox="0 0 200 200"><path d="M96.500 118 98.800 24h2.400L103.500 118z" fill="#ff6a3c"/><path d="M95 104h10l2 22h-14z" fill="#1b2324"/></svg><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="10" fill="#2a3233" stroke="#0a0f10" stroke-width="2"/>
    <text class="dig" x="100" y="146">0</text><path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".07"/>${screws}</svg><i></i></div>`;
}

const RADAR_R = 120; // metres shown on the radar

export class UI {
  constructor(G, cb = {}) {
    this.G = G; this.cb = cb; this.set = loadSettings(); setLang(this.set.lang);
    const o = store.get('opts', {}), ok = { car: CARS.map((_, i) => i), time: ['dusk', 'noon', 'night'], diff: ['easy', 'normal', 'hard'], enemies: [1, 2, 3, 4, 5, 6, 7], mode: ['duel', 'survival'], heal: ['off', 'on'] };
    G.opts = { car: 0, time: 'dusk', diff: 'normal', enemies: 4, mode: 'duel', heal: 'off', ...(G.opts || {}) }; for (const k in ok) if (ok[k].includes(o[k])) G.opts[k] = o[k];
    this.root = $('#screens'); this.hud = $('#hud'); this.sheet = null; this.screen = 'load'; this.v = new THREE.Vector3(); this.cache = new Map(); this.feedItems = []; this.hurts = []; this.sm = { hp: 1, kmh: 0 }; this.hitT = 0; this.annT = 0;
    this.build(); addEventListener('keydown', e => this.#keys(e)); 
  }
  build() {
    this.cache.clear(); $$('[data-t]').forEach(e => { e.textContent = t(e.dataset.t); });
    this.root.innerHTML = this.#title() + this.#garage() + this.#battle() + this.#pause() + this.#result() + this.#settings() + this.#controls();
    this.hud.innerHTML = this.#hudHtml(); this.#bind(); this.size(); this.#syncGarage(); this.show(this.screen, false); if (this.last) this.#fillResult();
  }

  // ---- screens -------------------------------------------------------------
  #title() {
    return `<section class="screen" id="title" data-for="title"><svg class="logo" role="img" aria-label="Iron Mirage"><use href="#logo"/></svg>
      <p class="tag">${t('ui.tag')}</p><nav><button class="btn go" data-a="garage" data-first>${t('ui.play')}</button><button class="btn" data-a="settings">${t('ui.settings')}</button><button class="btn" data-a="controls">${t('ui.controls')}</button></nav><p class="hint">${t('ui.hintMenu')}</p></section>`;
  }
  #seg(k, vals, set = 'opt.') { return `<fieldset class="seg" data-k="${k}"><legend>${t('opt.' + k)}</legend><div>${vals.map(v => `<button type="button" id="o-${k}-${v}" data-opt="${k}" data-v="${v}" aria-pressed="false">${t(set + v)}</button>`).join('')}</div></fieldset>`; }
  #garage() { // step one: nothing but the car
    return `<section class="screen" id="garage" data-for="garage">
      <header><button class="btn sm" data-a="title">${t('ui.back')}</button><h2>${t('ui.cars')}</h2></header>
      <article class="plate info" id="carInfo"></article>
      <div class="turn"><button class="arrow" data-a="prev" aria-label="${t('ui.prev')}"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8"/></svg></button><div id="carSpot"></div><button class="arrow" data-a="next" aria-label="${t('ui.next')}"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button></div>
      <div class="strip" role="group" aria-label="${t('ui.cars')}">${CARS.map((c, i) => `<button type="button" id="car-${c.id}" data-car="${i}" aria-pressed="false" aria-label="${t(`car.${c.id}.name`)}">${sil(c.id)}<span>${t(`car.${c.id}.name`)}</span></button>`).join('')}</div>
      <button class="btn go" type="button" id="nextBtn" data-a="battle">${t('ui.toBattle')}</button></section>`;
  }
  #battle() { // step two: where and how
    return `<section class="screen" id="battle" data-for="battle">
      <header><button class="btn sm" data-a="toCars">${t('ui.back')}</button><h2>${t('ui.battle')}</h2><p class="mine" id="mine"></p></header>
      <fieldset class="maps"><legend>${t('ui.map')}: ${t('map.boneyard')}</legend><div>${['dusk', 'noon', 'night'].map(v => `<button type="button" id="o-time-${v}" data-opt="time" data-v="${v}" aria-pressed="false"><img src="assets/ui/map-${v}.webp" alt="" width="640" height="360" draggable="false"><span>${t('opt.' + v)}</span></button>`).join('')}</div></fieldset>
      <form class="plate setup" id="setup"><div class="opts"><div>${this.#seg('mode', ['duel', 'survival'])}<p class="note" id="modeNote"></p></div>${this.#seg('diff', ['easy', 'normal', 'hard'])}
        <fieldset class="seg step"><legend>${t('opt.enemies')}</legend><div><button type="button" id="o-less" data-a="less" aria-label="${t('opt.less')}"><svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg></button><output id="enemies"></output><button type="button" id="o-more" data-a="more" aria-label="${t('opt.more')}"><svg viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></button></div></fieldset>${this.#seg('heal', ['off', 'on'], 'set.')}</div></form>
      <button class="btn go" type="button" id="startBtn" data-a="start" data-first>${t('ui.start')}</button></section>`;
  }
  #pause() { return `<section class="screen" id="pause" data-for="pause"><div class="plate"><h2>${t('ui.paused')}</h2><nav><button class="btn go" data-a="resume" data-first>${t('ui.resume')}</button><button class="btn" data-a="restart">${t('ui.restart')}</button><button class="btn" data-a="settings">${t('ui.settings')}</button><button class="btn" data-a="controls">${t('ui.controls')}</button><button class="btn" data-a="garage">${t('ui.garage')}</button><button class="btn" data-a="quit">${t('ui.quit')}</button></nav></div></section>`; }
  #result() { return `<section class="screen" id="result" data-for="result"><div class="plate"><h2 id="resH"></h2><p id="resS"></p><dl id="resT"></dl><nav class="row"><button class="btn go" data-a="restart" data-first>${t('ui.again')}</button><button class="btn" data-a="garage">${t('ui.garage')}</button><button class="btn" data-a="quit">${t('ui.quit')}</button></nav></div></section>`; }
  #settings() {
    const s = this.set, S = (k, vals, lab) => `<fieldset class="seg s-${k}"><legend>${t('set.' + k)}</legend><div>${vals.map((v, i) => `<button type="button" id="s-${k}-${v}" data-set="${k}" data-v="${v}" aria-pressed="${String(s[k]) === String(v)}">${lab[i]}</button>`).join('')}</div></fieldset>`;
    const R = k => `<label class="range" for="s-${k}"><span>${t('set.' + k)}</span><input type="range" id="s-${k}" data-range="${k}" min="0" max="100" step="5" value="${Math.round(s[k] * 100)}"><output>${Math.round(s[k] * 100)}</output></label>`;
    return `<section class="sheet" id="settings" role="dialog" aria-label="${t('ui.settings')}"><div class="plate"><h2>${t('ui.settings')}</h2>${S('lang', Object.keys(LANGS), Object.values(LANGS))}${S('quality', ['low', 'medium', 'high'], [t('set.low'), t('set.medium'), t('set.high')])}<p class="note">${t('set.qnote')}</p>${FPS.length > 1 ? S('fps', FPS, FPS.map(n => t('set.fps' + n))) : ''}${S('mute', [false, true], [t('set.on'), t('set.off')])}${R('sfx')}${R('music')}<button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  #controls() {
    const sp = t('key.space'), K = [['drive', 'W A S D', t('key.arrows')], ['gun', t('key.lmb'), 'J'], ['fire', t('key.rmb'), 'K'], ['special', 'F', 'L'], ['nitro', 'Shift'], ['brake', sp], ['swap', 'Q E', t('key.wheel')], ['pick', '1 2 3 4'], ['cam', 'C'], ['look', 'B'], ['reset', 'R'], ['pause', 'Esc', 'P'], ['mute', 'M']];
    return `<section class="sheet" id="controls" role="dialog" aria-label="${t('ui.controls')}"><div class="plate wide"><h2>${t('ui.controls')}</h2><dl class="keys">${K.map(([k, ...v]) => `<div><dt>${t('key.' + k)}</dt><dd>${v.map(x => `<kbd>${x}</kbd>`).join('')}</dd></div>`).join('')}</dl><p class="note">${t('key.touch')}</p><p class="note">${t('key.pad')}</p><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  #hudHtml() {
    return `<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="bz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0e4c6"/><stop offset=".5" stop-color="#8d8468"/><stop offset="1" stop-color="#4a4636"/></linearGradient><radialGradient id="fc" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#1b2627"/><stop offset="1" stop-color="#0b1112"/></radialGradient></defs></svg>
    <div class="tl"><div class="plate count"><div><b id="h-left">0</b><span id="h-leftL"></span></div><div><b id="h-time">0:00</b><span id="h-scoreL"></span></div></div><ul id="feed" aria-live="polite"></ul></div>
    <div class="plate tgt" id="tgt" hidden><div class="ts"></div><div><b></b><i><em></em></i></div><span></span></div>
    <button id="pauseBtn" data-a="pause" aria-label="${t('ui.pause')}" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg></button>
    <div class="radar"><svg viewBox="0 0 200 200">${bezel}<circle cx="100" cy="100" r="89" fill="#0d1a19"/></svg><canvas id="radar"></canvas><svg viewBox="0 0 200 200" class="gl"><path d="M26 62Q52 20 104 16 60 34 40 78z" fill="#fff" opacity=".08"/><path d="M100 3l6 9h-12z" fill="#ff6a3c"/>${screws}</svg></div>
    <div class="wp"><div class="slots">${WEAPON_ORDER.map((w, i) => `<div data-w="${w}"><kbd>${i + 1}</kbd>${icon(w)}<b>0</b></div>`).join('')}</div>
      <div class="plate cur"><div class="sp" id="sp"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg><div id="spI"></div><p>${'<i></i>'.repeat(SPECIAL.max)}</p></div><div class="wi" id="wi"></div><div class="wn"><span id="wn"></span><div class="heat" id="heat"><i></i></div></div><div class="odo" id="odo"><b>0</b><b>0</b></div></div>
      <div class="bo" id="bo">${Object.keys(BOOST).map(k => `<div data-b="${k}" hidden><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="28" class="ch" pathLength="100"/></svg>${icon(k)}</div>`).join('')}</div></div>
    <div class="dials">${dial('dArm', { max: 100, step: 25, minor: 5, label: t('hud.armor'), red: [0, 25], warn: [25, 50], rim: `<path id="shd" d="${arc(A0, A1, 94)}" pathLength="100" stroke-dasharray="0 200"/>` })}${dial('dSpd', { max: 240, step: 40, minor: 10, label: t('hud.speed'), red: [200, 240], extra: `<path d="${arc(222, 138, 80)}" stroke="#2b3738" stroke-width="13" fill="none"/><path id="nit" d="${arc(222, 138, 80)}" stroke="#58b8ae" stroke-width="13" fill="none" pathLength="100" stroke-dasharray="100 200"/><text class="lab" x="100" y="169">${t('hud.nitro')}</text>` })}</div>
    <svg id="ret" viewBox="-60 -60 120 120" hidden><g class="q"><path d="M-46-18V-34L-34-46H-18M46-18V-34L34-46H18M-46 18V34L-34 46H-18M46 18V34L34 46H18"/></g><path class="p" d="M0-7V-15M0 7V15M-7 0H-15M7 0H15"/><circle r="2"/><path class="hb" d="M-28 54H28"/><path class="hp" d="M-28 54H28" pathLength="100"/><text y="-50"></text></svg>
    <svg id="hitm" viewBox="-30 -30 60 60"><path d="M-20-20-9-9M20-20 9-9M-20 20-9 9M20 20 9 9"/></svg>
    <div id="hurts">${'<svg viewBox="-200 -200 400 400"><path d="M-62-168A179 179 0 0 1 62-168L48-150A158 158 0 0 0-48-150Z"/></svg>'.repeat(3)}</div>
    <div id="arrows">${'<svg viewBox="-20 -20 40 40"><path d="M0-15 13 9 0 3-13 9Z"/></svg>'.repeat(8)}</div>
    <div id="threat" hidden><svg viewBox="-20 -20 40 40"><path d="M0-16 12 8H4V16H-4V8H-12Z"/></svg><b>${t('hud.threat')}</b></div>
    <div id="ann" aria-live="assertive"><b></b><span></span></div>`;
  }

  // ---- behaviour -----------------------------------------------------------
  #bind() {
    const A = {
      garage: () => this.cb.garage?.(), battle: () => this.show('battle'), toCars: () => this.garage(), title: () => this.cb.quit?.(), quit: () => this.cb.quit?.(), resume: () => this.cb.resume?.(), restart: () => this.cb.restart?.(), pause: () => this.cb.pause?.(),
      settings: () => this.openSheet('settings'), controls: () => this.openSheet('controls'), close: () => this.openSheet(null), prev: () => this.#car(-1), next: () => this.#car(1),
      start: () => { this.#save(); this.cb.start?.({ ...this.G.opts }); }, less: () => this.#opt('enemies', clamp(this.G.opts.enemies - 1, 1, 7)), more: () => this.#opt('enemies', clamp(this.G.opts.enemies + 1, 1, 7)),
    };
    const click = e => {
      const b = e.target.closest('button'); if (!b) return; this.G.audio?.unlock?.(); this.G.audio?.play?.(b.classList.contains('go') ? 'ok' : 'ui');
      const d = b.dataset; if (d.a) A[d.a]?.(); else if (d.car !== undefined) this.#pickCar(+d.car); else if (d.opt) this.#opt(d.opt, d.v); else if (d.set) this.#setting(d.set, d.set === 'mute' ? d.v === 'true' : d.set === 'fps' ? +d.v : d.v);
    };
    if (!this.bound) { this.bound = true; this.root.addEventListener('click', click); this.hud.addEventListener('click', click); this.root.addEventListener('input', e => { const k = e.target.dataset.range; if (!k) return; e.target.nextElementSibling.textContent = e.target.value; this.#setting(k, e.target.value / 100); }); this.root.addEventListener('submit', e => e.preventDefault()); }
    this.el = {}; for (const id of ['h-left', 'h-leftL', 'h-time', 'h-scoreL', 'feed', 'tgt', 'radar', 'sp', 'spI', 'wi', 'wn', 'heat', 'odo', 'dArm', 'dSpd', 'nit', 'ret', 'hitm', 'hurts', 'arrows', 'threat', 'ann', 'shd']) this.el[id] = document.getElementById(id);
    this.slots = $$('.slots [data-w]', this.hud); this.chips = $$('#bo [data-b]', this.hud); this.arrows = $$('svg', this.el.arrows); this.hurtE = $$('svg', this.el.hurts); this.rc = this.el.radar.getContext('2d'); this.feedItems = [];
  }
  size() { const r = this.el?.radar; if (!r) return; const w = r.offsetWidth; if (w) { const n = Math.round(w * Math.min(2, devicePixelRatio || 1)); if (r.width !== n) r.width = r.height = n; } this.W = stage.w; this.H = stage.h; }
  #save() { store.set('opts', this.G.opts); }
  #opt(k, v) { this.G.opts[k] = v; this.#save(); this.#syncGarage(); }
  #pickCar(i) { if (i === this.G.opts.car && this.carShown === i) return; this.G.opts.car = i; this.#save(); this.#syncGarage(); this.cb.selectCar?.(i); }
  #car(d) { this.#pickCar((this.G.opts.car + d + CARS.length) % CARS.length); }
  #setting(k, v) { if (this.set[k] === v) return; this.set[k] = v; store.set('settings', this.set); if (k === 'lang') { setLang(v); const f = document.activeElement?.id; this.build(); if (f) document.getElementById(f)?.focus(); } else $$(`[data-set="${k}"]`).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === String(v)))); this.cb.set?.(k, v); }
  // keep the settings sheet right when the game changes a value itself (M key)
  syncSetting(k, v) { this.set[k] = v; store.set('settings', this.set); $$(`[data-set="${k}"]`).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === String(v)))); }
  #syncGarage() {
    const o = this.G.opts, c = CARS[o.car], T = k => t(`car.${c.id}.${k}`), mx = k => Math.max(...CARS.map(x => x[k])), mn = k => Math.min(...CARS.map(x => x[k]));
    if (this.carShown !== o.car || this.langShown !== getLang() || !$('#carInfo').firstChild) {
      const bar = (k) => { const v = Math.round(3 + 7 * (c[k] - mn(k)) / (mx(k) - mn(k))); return `<div><dt>${t('stat.' + k)}</dt><dd aria-label="${v}/10">${Array.from({ length: 10 }, (_, i) => `<i class="${i < v ? 'f' : ''}"></i>`).join('')}</dd></div>`; };
      $('#carInfo').innerHTML = `<p class="kind">${T('kind')}</p><h2>${T('name')}</h2><dl class="stats">${['speed', 'accel', 'turn', 'armor'].map(bar).join('')}</dl><div class="spx">${icon(c.special)}<p><b>${T('special')}</b> ${T('specialText')}</p></div><p class="bio"><b>${T('driver')}.</b> ${T('bio')}</p>`;
      $('#mine').innerHTML = `${sil(c.id)}<b>${T('name')}</b>`; this.carShown = o.car; this.langShown = getLang();
    }
    $$('[data-car]').forEach(b => { const on = +b.dataset.car === o.car; b.setAttribute('aria-pressed', on); if (on && this.screen === 'garage') { const s = b.parentElement; s.scrollTo({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' }); } });
    $$('[data-opt]').forEach(b => b.setAttribute('aria-pressed', o[b.dataset.opt] === b.dataset.v)); $('#enemies').textContent = o.enemies; $('#o-less').disabled = o.enemies <= 1; $('#o-more').disabled = o.enemies >= 7; $('#modeNote').textContent = t(`opt.${o.mode}Note`);
  }
  show(s, focus = true) {
    this.screen = s; document.body.dataset.screen = s; $$('.screen').forEach(e => { e.inert = e.dataset.for !== s; });
    this.openSheet(null, false); if (focus) this.#focusFirst();
  }
  #focusFirst() { const r = this.#scope(); const e = this.screen === 'garage' && !this.sheet ? $(`[data-car="${this.G.opts.car}"]`) : r && ($('[data-first]', r) || $('button', r)); if (e) { let n = 0; const f = () => { e.focus({ preventScroll: true }); if (document.activeElement !== e && n++ < 12) requestAnimationFrame(f); }; f(); } else document.activeElement?.blur?.(); }
  openSheet(id, focus = true) {
    const prev = this.sheet; this.sheet = id; $$('.sheet').forEach(e => { e.classList.toggle('open', e.id === id); e.inert = e.id !== id; });
    const sc = $(`.screen[data-for="${this.screen}"]`); if (sc) sc.inert = !!id; if (!focus) return;
    if (id) this.#focusFirst(); else if (prev) $(`.screen[data-for="${this.screen}"] [data-a="${prev}"]`)?.focus();
  }
  #scope() { return this.sheet ? document.getElementById(this.sheet) : $(`.screen[data-for="${this.screen}"]`); }
  #keys(e) {
    if (e.defaultPrevented || this.screen === 'play' || this.screen === 'load') return;
    if (e.key === 'Escape' || (e.key === 'p' && this.screen === 'pause')) { e.preventDefault(); if (this.sheet) this.openSheet(null); else if (this.screen === 'pause') this.cb.resume?.(); else if (this.screen === 'battle') this.garage(); else if (this.screen !== 'title') this.cb.quit?.(); return; }
    const D = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], r = this.#scope(); if (!D || !r) return;
    const cur = document.activeElement; if (cur?.type === 'range' && D[0]) { if (!e.isTrusted) { cur.value = +cur.value + D[0] * 5; cur.dispatchEvent(new Event('input', { bubbles: true })); } return; }
    e.preventDefault(); const all = $$('button:not(:disabled),input', r).filter(b => b.offsetParent && !b.classList.contains('arrow')); if (!r.contains(cur)) { this.#focusFirst(); return; }
    const a = stage.rect(cur), ax = a.left + a.width / 2, ay = a.top + a.height / 2; let best = null, bs = 1e9;
    for (const b of all) { if (b === cur) continue; const q = stage.rect(b), dx = q.left + q.width / 2 - ax, dy = q.top + q.height / 2 - ay; const along = dx * D[0] + dy * D[1]; if (along < 6) continue; const gap = D[0] ? Math.max(0, Math.max(q.top - a.bottom, a.top - q.bottom)) : Math.max(0, Math.max(q.left - a.right, a.left - q.right)); const off = Math.abs(D[0] ? dy : dx), s = along + gap * 4 + off * .3; if (s < bs) { bs = s; best = b; } }
    if (best) { best.focus({ preventScroll: false }); this.G.audio?.play?.('ui', null, .4); if (best.dataset.car !== undefined && cur.dataset.car !== undefined) this.#pickCar(+best.dataset.car); }
  }

  loading(p, key) { const v = .3 + .7 * clamp(p, 0, 1), b = $('#loadBar'); if (this.screen !== 'load') this.show('load', false); b.firstElementChild.style.width = v * 100 + '%'; b.setAttribute('aria-valuenow', Math.round(v * 100)); if (key) $('#loadText').textContent = t(key); }
  title() { this.show('title'); }
  garage() { this.show('garage'); this.#syncGarage(); }
  // where the car may stand on the garage screen, clear of every panel: left, top, right, bottom as shares of the picture
  carSpot() { const e = $('#carSpot'), q = e && stage.rect(e), v = stage.rect(document.body); return q?.width > 40 && q.height > 40 ? [(q.left - v.left) / v.width, (q.top - v.top) / v.height, (q.right - v.left) / v.width, (q.bottom - v.top) / v.height] : [.3, .15, 1, .85]; }
  play() { this.show('play', false); document.activeElement?.blur?.(); this.feedItems.forEach(f => f.e.remove()); this.feedItems = []; this.annT = 0; this.hurts = []; this.sm.hp = 0; this.sm.kmh = 0; this.size(); }
  pause(b) { if (b) this.show('pause'); else { this.show('play', false); document.activeElement?.blur?.(); } }
  result({ win, stats }) { this.last = { win, stats: { ...stats }, mode: this.G.opts.mode, diff: this.G.opts.diff }; const k = 'best.' + this.last.mode, s = Math.round(stats.score || 0), b = store.get(k, 0); this.last.best = Math.max(b, s); this.last.isNew = s > b && s > 0; if (this.last.isNew) store.set(k, s); this.#fillResult(); this.show('result'); }
  #fillResult() {
    const { win, stats: s, mode, best, isNew } = this.last, k = win ? 'win' : 'lose', n = v => Math.round(v || 0), tm = v => `${Math.floor((v || 0) / 60)}:${String(Math.floor((v || 0) % 60)).padStart(2, '0')}`;
    $('#result').classList.toggle('won', !!win); $('#resH').textContent = t('res.' + k); $('#resS').textContent = t(`res.${k}Sub`);
    const R = [['score', n(s.score), isNew ? t('res.newbest') : `${t('res.best')}: ${best}`], ['kills', n(s.kills)], ['dmg', n(s.dmg)], ['taken', n(s.taken)], ['acc', s.shots ? Math.round(100 * Math.min(1, s.hits / s.shots)) + '%' : '0%'], ['time', tm(s.time)]]; R.push(mode === 'survival' ? ['wave', n(s.wave)] : ['diff', t('opt.' + this.last.diff)]);
    $('#resT').innerHTML = R.map(([a, v, x]) => `<div class="${a}"><dt>${t('res.' + a)}</dt><dd>${v}</dd>${x ? `<span class="${isNew ? 'nb' : ''}">${x}</span>` : ''}</div>`).join('');
  }

  // ---- messages ------------------------------------------------------------
  feed(text, kind = 'info') { const e = document.createElement('li'); e.className = kind; e.textContent = t(text); this.el.feed.prepend(e); this.feedItems.unshift({ e, t: 5 }); while (this.feedItems.length > 4) this.feedItems.pop().e.remove(); }
  announce(text, sub = '') { const a = this.el.ann; a.firstElementChild.textContent = t(text); a.lastElementChild.textContent = sub ? t(sub) : ''; a.classList.remove('on'); void a.offsetWidth; a.classList.add('on'); this.annT = 2; }
  hit(dmg = 1, shield = false) { this.hitT = .22; this.hitS = clamp(.8 + dmg * .03, .8, 1.25); this.#put('hitsh', shield, v => this.el.hitm.classList.toggle('sh', v)); }
  hurt(from) { if (!from) return; const h = this.hurts.find(q => q.p.distanceToSquared(from) < 60); if (h) { h.t = 1; h.p.copy(from); } else { if (this.hurts.length > 2) this.hurts.shift(); this.hurts.push({ p: new THREE.Vector3().copy(from), t: 1 }); } }

  // ---- per frame -----------------------------------------------------------
  #put(key, v, f) { if (this.cache.get(key) !== v) { this.cache.set(key, v); f(v); } }
  #txt(e, v) { this.#put(e, v, x => { e.textContent = x; }); }
  #hide(e, v) { this.#put(e.id + '#h', v, x => { x ? e.setAttribute('hidden', '') : e.removeAttribute('hidden'); }); }
  carName(c) { return t(`car.${c.def.id}.name`); }
  update(dt) {
    const G = this.G, p = G.player, E = this.el; if (this.screen !== 'play' || !p) return;
    const W = this.W, H = this.H, cam = G.camera, S = G.stats || {}, surv = G.opts.mode === 'survival';
    const foes = G.cars.filter(c => c !== p && c.alive);
    this.#txt(E['h-left'], foes.length); this.#txt(E['h-leftL'], surv ? `${t('hud.left')} · ${t('hud.wave')} ${S.wave || 1}` : t('hud.left'));
    const T = S.time || 0; this.#txt(E['h-time'], `${Math.floor(T / 60)}:${String(Math.floor(T % 60)).padStart(2, '0')}`); this.#txt(E['h-scoreL'], `${t('hud.score')} ${Math.round(S.score || 0)}`);

    // dials
    const hp = clamp(p.hp / p.maxHp, 0, 1); this.sm.hp = damp(this.sm.hp, hp, 6, dt); this.sm.kmh = damp(this.sm.kmh, Math.abs(p.speed) * 3.6, 12, dt);
    const nd = (el, f) => this.#put(el, (A0 + (A1 - A0) * clamp(f, 0, 1.02)).toFixed(1), a => { (el.nd ||= $('.needle', el)).style.transform = `rotate(${a}deg)`; });
    nd(E.dArm, this.sm.hp); nd(E.dSpd, this.sm.kmh / 240); this.#txt(E.dArm.dg ||= $('.dig', E.dArm), Math.ceil(hp * 100)); this.#txt(E.dSpd.dg ||= $('.dig', E.dSpd), Math.round(this.sm.kmh));
    const beat = f => calm || Math.floor(this.clock * f) % 2; this.clock = (this.clock || 0) + dt; this.#put('low', hp < .25, v => E.dArm.classList.toggle('low', v)); this.#put('lowA', hp < .25 ? calm ? 1 : (.5 + .5 * Math.sin(this.clock * 6.3)).toFixed(2) : 0, v => { E.dArm.lastElementChild.style.opacity = v; }); this.#put('nit', Math.round(p.nitro), v => E.nit.setAttribute('stroke-dasharray', `${v} 200`)); this.#put('nOn', !!p.nitroOn, v => E.dSpd.classList.toggle('non', v));

    // shield, double damage, jammer: a ring that runs out, blinking near the end
    const sh = p.shield > 0 ? p.shield / (p.maxHp * BOOST.shield.share) : 0; this.#put('shd', Math.round(sh * 100), v => E.shd.setAttribute('stroke-dasharray', `${v} 200`));
    for (const c of this.chips) { const k = c.dataset.b, T = k === 'shield' ? p.shieldT * (sh > 0) : p.boost[k], f = k === 'shield' ? Math.min(sh, T / BOOST.shield.time) : T / BOOST[k].time; this.#put('b' + k, T > 0, v => { c.hidden = !v; }); if (T > 0) { this.#put('c' + k, Math.ceil(f * 50), v => (c.ch ||= $('.ch', c)).setAttribute('stroke-dasharray', `${v * 2} 200`)); this.#put('l' + k, T < 3 && !beat(5), v => c.classList.toggle('low', v)); } }

    // weapons
    const w = p.w; if (w) {
      for (const s of this.slots) { const k = s.dataset.w, n = w.slots[k] || 0; this.#txt(s.b ||= $('b', s), n); this.#put('s' + k, (k === w.cur ? 'c' : '') + (n ? '' : 'e'), v => { s.classList.toggle('c', v.includes('c')); s.classList.toggle('e', v.includes('e')); }); }
      const am = String(Math.min(99, w.slots[w.cur] || 0)).padStart(2, '0'); this.#put('cur', w.cur + getLang(), () => { E.wi.innerHTML = icon(w.cur); E.wn.textContent = t('w.' + w.cur); });
      this.#put('odo', am, v => { E.odo.children[0].textContent = v[0]; E.odo.children[1].textContent = v[1]; E.odo.classList.toggle('z', v === '00'); });
      this.#put('heat', Math.round((w.heat || 0) * 50), v => { E.heat.firstElementChild.style.width = v * 2 + '%'; }); this.#put('hot', !!(w.hot && beat(5)), v => { E.heat.classList.toggle('hot', v); }); E.heat.title = t('hud.heat');
      this.#put('spI', p.def.special, v => { E.spI.innerHTML = icon(v); }); this.#put('spN', w.special, v => { [...$$('i', E.sp)].forEach((l, i) => l.classList.toggle('on', i < v)); E.sp.classList.toggle('rdy', v > 0); });
      this.#put('spC', Math.round((w.special >= SPECIAL.max ? 1 : w.charge || 0) * 100), v => { $('.ch', E.sp).setAttribute('stroke-dasharray', `${v} 200`); });
    }

    // target
    const tg = p.target && p.target.alive ? p.target : null; this.#hide(E.tgt, !tg);
    let onScreen = false;
    if (tg) {
      const h = clamp(tg.hp / tg.maxHp, 0, 1), d = Math.round(tg.pos.distanceTo(p.pos));
      this.#put('tid', tg.id + getLang(), () => { E.tgt.firstElementChild.innerHTML = sil(tg.def.id, 'bg') + `<div class="cl">${sil(tg.def.id)}</div>`; $('b', E.tgt).textContent = this.carName(tg); });
      this.#put('thp', Math.round(h * 100), v => { $('em', E.tgt).style.width = v + '%'; $('.cl', E.tgt).style.width = v + '%'; $('.hp', E.ret).setAttribute('stroke-dasharray', `${v} 200`); }); if (!$('.cl', E.tgt).style.width) this.cache.delete('thp');
      this.#put('tsh', (tg.shield > 0 ? 1 : 0) + (tg.boost.jam > 0 ? 2 : 0), v => { for (const e of [E.tgt, E.ret]) { e.classList.toggle('sh', !!(v & 1)); e.classList.toggle('jam', !!(v & 2)); } });
      if (!((this.distT = (this.distT || 0) - dt) > 0) || this.distI !== tg.id) { this.distT = .12; this.distI = tg.id; this.#txt(E.tgt.lastElementChild, d + ' m'); this.#txt(E.ret.tx ||= $('text', E.ret), d + ' m'); }
      const v = this.v.copy(tg.pos); v.y += tg.height ? tg.height * .15 : .4; v.project(cam);
      if (v.z < 1 && Math.abs(v.x) < .97 && Math.abs(v.y) < .95) { onScreen = true; const s = clamp((tg.radius || 2.4) * 2.7 * H / (2 * Math.tan(cam.fov * Math.PI / 360) * Math.max(4, tg.pos.distanceTo(cam.position))), 54, H * .5); if (!(Math.abs(s - this.retS) < this.retS * .05)) { this.retS = s; E.ret.style.width = E.ret.style.height = s.toFixed(0) + 'px'; E.ret.style.setProperty('--k', (120 / s).toFixed(2)); } E.ret.style.transform = `translate(${((v.x * .5 + .5) * W).toFixed(1)}px,${((-v.y * .5 + .5) * H).toFixed(1)}px) translate(-50%,-50%)`; }
    }
    this.#hide(E.ret, !onScreen);

    // direction helpers relative to the camera heading
    const m = cam.matrixWorld.elements, fl = Math.hypot(m[8], m[10]) || 1, fx = -m[8] / fl, fz = -m[10] / fl, ang = q => { const dx = q.x - p.pos.x, dz = q.z - p.pos.z; return Math.atan2(-(dx * fz - dz * fx), dx * fx + dz * fz); }; // + = right
    let n = 0; for (const c of foes) {
      const v = this.v.copy(c.pos).project(cam); if (v.z < 1 && Math.abs(v.x) < .96 && Math.abs(v.y) < .96) continue; if (n >= this.arrows.length) break;
      const a = ang(c.pos), d = c.pos.distanceTo(p.pos), e = this.arrows[n++]; e.style.opacity = clamp(1.15 - d / 220, .28, .95); e.style.transform = `translate(${W / 2 + Math.sin(a) * W * .36}px,${H * .47 - Math.cos(a) * H * .27}px) translate(-50%,-50%) rotate(${a}rad)`; this.#put('ar' + n, c === tg, x => e.classList.toggle('t', x));
    }
    for (let i = n; i < this.arrows.length; i++) if (this.arrows[i].style.opacity !== '0') this.arrows[i].style.opacity = '0';
    for (let i = 0; i < 3; i++) { const h = this.hurts[i], e = this.hurtE[i]; if (h) { h.t -= dt * 1.1; e.style.opacity = Math.max(0, h.t).toFixed(2); e.style.transform = `rotate(${ang(h.p)}rad)`; } else if (e.style.opacity !== '0') e.style.opacity = '0'; } this.hurts = this.hurts.filter(h => h.t > 0);
    const th = G.weapons?.threat?.(p); this.#hide(E.threat, !th); if (th) { this.#put('thB', !!beat(4), v => E.threat.classList.toggle('b', v)); const q = th.pos || th.position; if (q) E.threat.firstElementChild.style.transform = `rotate(${ang(q)}rad)`; }

    this.hitT = Math.max(0, this.hitT - dt); this.#put('hitv', this.hitT > 0, v => { E.hitm.style.opacity = v ? 1 : 0; }); if (this.hitT > 0) { const v = tg && onScreen ? E.ret.style.transform : `translate(${W / 2}px,${H * .45}px) translate(-50%,-50%)`; E.hitm.style.transform = v + ` scale(${(this.hitS * (.8 + this.hitT * 1.6)).toFixed(2)})`; }
    for (const f of this.feedItems) { f.t -= dt; if (f.t < .6) f.e.style.opacity = Math.max(0, f.t / .6); } while (this.feedItems.length && this.feedItems.at(-1).t <= 0) this.feedItems.pop().e.remove();
    if (this.annT > 0 && (this.annT -= dt) <= 0) E.ann.classList.remove('on');
    this.#radar(p, foes, tg);
  }
  #radar(p, foes, tg) {
    const g = this.rc, w = this.el.radar.width, R = w / 2; if (!w) { this.size(); return; } g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, w); g.translate(R, R); const u = R / 100, k = R * .93 / RADAR_R; g.save(); g.beginPath(); g.arc(0, 0, R * .99, 0, 7); g.clip();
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
      const a = Math.atan2(Y(c.fwd.x, c.fwd.z), X(c.fwd.x, c.fwd.z)); g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = '#ff5a34'; g.globalAlpha = out ? .55 : 1; const s = (out ? 5 : 7.5) * u; g.beginPath(); g.moveTo(s * 1.25, 0); g.lineTo(-s, s * .85); g.lineTo(-s * .5, 0); g.lineTo(-s, -s * .85); g.fill(); g.restore(); if (c === tg) { g.strokeStyle = '#efe3c6'; g.lineWidth = 2 * u; g.strokeRect(x - 11 * u, y - 11 * u, 22 * u, 22 * u); }
    }
    g.fillStyle = '#efe3c6'; g.beginPath(); g.moveTo(0, -9 * u); g.lineTo(6.500 * u, 7 * u); g.lineTo(0, 3.500 * u); g.lineTo(-6.500 * u, 7 * u); g.fill(); g.restore();
  }
}
export { icon, sil, esc, up };
