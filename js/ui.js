// The menus. What a battle shows is in hud.js, the page where two players join in lobby.js.
import { clamp, store } from './util.js';
import { BOLTS, CARS, FPS, PHONE, STATS, TUNE, TV, held, prize, tuned, VERSION, waveSize } from './config.js';
import { Hud, DEFS, SEAT, icon, sil } from './hud.js';
import { Lobby, legend } from './lobby.js';
import { Invite } from './invite.js';
import { TABS, page, loss, body, special, named, does } from './guide.js';
import { Layout } from './layout.js';
import { Swap, LOCK, bank, some } from './swap.js';
import { Account, PRIVACY } from './account.js';
import { Watch } from './watch.js';
import { pic } from './icons.js';
import { bolts, free, levels, locked, onPlayer, picture, price, specialOf } from './player.js';
import { stage } from './stage.js';
import { t, setLang, getLang, LANGS } from './i18n.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const worth = i => CARS[i].locked ? BOLTS.cars[CARS[i].id] || 1 : 0, ROW = CARS.map((_, i) => i).sort((a, b) => worth(a) - worth(b)); // the garage: what has to be opened stands at the end
const half = (i, x, y, w, h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1" fill="${SEAT[i]}"/>`, split = s => `<svg viewBox="0 0 30 20" aria-hidden="true"><rect x=".75" y=".75" width="28.5" height="18.5" rx="3" fill="#0b1415" stroke="#8b8467" stroke-width="1.5"/>${s}</svg>`;
const PIC = { rows: split(half(0, 3, 3, 24, 6.3) + half(1, 3, 10.7, 24, 6.3)), cols: split(half(0, 3, 3, 11.3, 14) + half(1, 15.7, 3, 11.3, 14)) }; // who gets which half of the screen

export const DEFAULTS = { lang: 'en', quality: 'medium', sfx: .5, engine: .5, music: .5, battle: false, mute: false, fps: FPS[0], rev: 2 }; const OLD = { sfx: .8, engine: 1 }; // battle: a song in the battle too
const part = v => typeof v === 'number' && v >= 0 && v <= 1, bool = v => typeof v === 'boolean', VALID = { lang: v => Object.hasOwn(LANGS, v), quality: v => ['low', 'medium', 'high'].includes(v), sfx: part, engine: part, music: part, battle: bool, mute: bool, fps: v => FPS.includes(v), rev: v => v === 2 };
export const loadSettings = () => { const had = store.get('settings', {}) || {}, s = { ...DEFAULTS, ...had }; if (had.rev !== 2) for (const k in OLD) if (had[k] === OLD[k]) s[k] = DEFAULTS[k]; for (const k in VALID) if (!VALID[k](s[k])) s[k] = DEFAULTS[k]; return s; }; // whatever is stored may be old, or not ours. All settings are stored together, so a level nobody has touched is there too: it follows the new default

export class UI {
  constructor(G, cb = {}) {
    this.G = G; this.cb = cb; this.set = G.set || loadSettings(); setLang(this.set.lang);
    const o = store.get('opts', {}) || {}, ok = { car: free(), car2: free(), bots: [0, 1, 2, 3, 4, 5, 6], time: ['dusk', 'noon', 'night'], diff: ['easy', 'normal', 'hard'], enemies: [1, 2, 3, 4, 5, 6, 7], mode: ['duel', 'survival'], heal: ['off', 'on'], split: ['rows', 'cols'] };
    G.opts = { car: 0, car2: 1, time: 'dusk', diff: 'normal', enemies: 5, bots: 2, mode: 'duel', heal: 'off', split: 'rows' }; for (const k in ok) if (ok[k].includes(o[k])) G.opts[k] = o[k];
    this.root = $('#screens'); this.hud = $('#hud'); this.sheet = null; this.tab = TABS[0]; this.screen = 'load'; this.at = 0; this.lobby = new Lobby(this); this.online = new Invite(this); this.layout = new Layout(); this.swap = new Swap(this); this.me = new Account(this); this.watch = new Watch(this); onPlayer(() => $('#garage') && this.#sync()); document.documentElement.classList.toggle('tv', TV);
    this.build(); addEventListener('keydown', e => this.#keys(e)); addEventListener('popstate', e => { if (!e.state?.deep) this.#undo(); }); for (const e of ['pointerup', 'click', 'keyup']) addEventListener(e, () => this.#trail());
  }
  build() {
    $$('[data-t]').forEach(e => { e.textContent = t(e.dataset.t); });
    this.root.innerHTML = this.#title() + this.#garage() + this.lobby.html() + this.online.html() + this.#battle() + this.#pause() + this.#result() + this.#settings() + this.#controls() + this.#layout() + this.#phone() + this.#skills() + this.swap.html() + this.me.html() + this.watch.html() + this.#ask();
    this.share(this.G.views, true); this.#bind(); this.#sync(); this.show(this.screen, false); this.lobby.sync(); this.online.sync(); if (this.last) this.#fillResult();
  }
  // instruments for every player
  share(V, again = false, net = !!this.G.net) { // net: another one plays on his own screen
    const two = V.length > 1, as = V.length + (net ? .5 : 0); if (!again && this.shared === as) { for (const v of V) v.hud.fresh(); return; } this.shared = as; this.hud.className = two ? 'two vs' : 'one';
    this.hud.innerHTML = DEFS + V.map(() => '<div class="hud"></div>').join('') + `<button id="pauseBtn" data-a="pause" aria-label="${t('ui.pause')}" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg></button>${two ? '<p class="tally"></p>' : ''}`; $$('.hud', this.hud).forEach((e, i) => new Hud(this, V[i], e, two, two || net)); this.size(); this.#tally();
  }

  // ---- screens -------------------------------------------------------------
  #title() { // one line of buttons along the bottom, so that the picture stays free
    const far = !PHONE || TV, b = (a, name, k, cls = '') => `<button type="button" class="dk ${cls}" data-a="${a}"><span>${pic(k)}<b>${t(name)}</b></span></button>`; // a phone has its own buttons
    return `<section class="screen" id="title" data-for="title"><svg class="logo" role="img" aria-label="Road Grave"><use href="#logo"/></svg><div class="me"><button type="button" id="who" data-a="me"></button><span class="bank"></span></div>
      <nav><button type="button" class="dk go" data-a="garage" data-first><span><span><b>${t('ui.play')}</b><small></small></span>${pic('go')}</span></button>${b('online', 'ui.online', 'online')}${b('lobby', 'ui.two', 'two')}${far ? b('phone', 'ui.phone', 'phone') : ''}${b('custom', 'swap.open', 'custom', 'lo')}${b('skills', 'ui.skills', 'skills', 'lo')}${b('settings', 'ui.settings', 'settings', 'lo')}</nav>
      <p class="hint">${t('ui.hintMenu')}</p><p id="ver">${TV ? '' : `<a href="${PRIVACY}" target="_blank" rel="noopener" data-out>${t('me.privacy')}</a> `}${VERSION}</p></section>`;
  }
  #seg(k, vals, set = 'opt.') { return `<fieldset class="seg" data-k="${k}"><legend>${t('opt.' + k)}</legend><div>${vals.map(v => `<button type="button" id="o-${k}-${v}" data-opt="${k}" data-v="${v}" aria-pressed="false">${t(set + v)}</button>`).join('')}</div></fieldset>`; }
  #split() { return `<fieldset class="seg split p2"><legend>${t('opt.split')}</legend><div>${['rows', 'cols'].map(v => `<button type="button" data-opt="split" data-v="${v}" aria-pressed="false">${PIC[v]}${t('opt.' + v)}</button>`).join('')}</div></fieldset>`; } // before a battle, and in a pause
  #garage() { // step one before a battle: nothing but the car. Customize in the main menu is the same page, with what can be changed about the car and no way on
    return `<section class="screen" id="garage" data-for="garage">
      <header><button class="btn sm" data-a="title">${t('ui.back')}</button><h2 id="carsH"></h2></header><div class="tools">${this.swap.buttons()}<span class="bank"></span></div>
      <article class="plate info" id="carInfo"></article>
      <div class="turn"><button class="arrow" data-a="prev" aria-label="${t('ui.prev')}"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8"/></svg></button><div id="carSpot"><img alt="" hidden></div><button class="arrow" data-a="next" aria-label="${t('ui.next')}"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button><div id="shut" hidden></div></div>
      <div class="strip" role="group" aria-label="${t('ui.cars')}">${ROW.map(i => [CARS[i], i]).map(([c, i]) => `<button type="button" id="car-${c.id}" data-car="${i}" aria-pressed="false" aria-label="${t(`car.${c.id}.name`)}"${c.locked ? ' class="prime"' : ''}>${c.locked ? LOCK : ''}${sil(c.id)}<span>${t(`car.${c.id}.name`)}</span></button>`).join('')}</div>
      <button class="btn go" type="button" id="nextBtn" data-a="battle">${t('ui.toBattle')}</button></section>`;
  }
  #battle() { // step two: where and how
    return `<section class="screen" id="battle" data-for="battle">
      <header><button class="btn sm" data-a="toCars">${t('ui.back')}</button><h2>${t('ui.battle')}</h2><p id="prize"></p><p id="mine"></p><span class="bank"></span></header>
      <fieldset class="maps"><legend>${t('ui.map')}: ${t('map.boneyard')}</legend><div>${['dusk', 'noon', 'night'].map(v => `<button type="button" id="o-time-${v}" data-opt="time" data-v="${v}" aria-pressed="false"><img src="assets/ui/map-${v}.webp" alt="" width="640" height="360" draggable="false"><span>${t('opt.' + v)}</span></button>`).join('')}<button type="button" class="prime" data-a="peek"><img src="assets/ui/map-whiteout.webp" alt="" width="640" height="360" draggable="false"><i>${LOCK}${t('lock.locked')}</i><span>${t('map.whiteout')}</span></button></div></fieldset>
      <form class="plate setup" id="setup"><div class="opts"><div>${this.#seg('mode', ['duel', 'survival'])}<p class="note" id="modeNote"></p></div>${this.#split()}${this.#seg('diff', ['easy', 'normal', 'hard'])}
        <fieldset class="seg step"><legend id="rivals"></legend><div><button type="button" id="o-less" data-a="less" aria-label="${t('opt.less')}"><svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg></button><output id="enemies"></output><button type="button" id="o-more" data-a="more" aria-label="${t('opt.more')}"><svg viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></button></div></fieldset>${this.#seg('heal', ['off', 'on'], 'set.')}</div></form>
      <button class="btn go" type="button" id="startBtn" data-a="start" data-first>${t('ui.start')}</button></section>`;
  }
  #pause() { return `<section class="screen" id="pause" data-for="pause"><div class="plate"><div class="top"><h2>${t('ui.paused')}</h2>${this.#split()}</div><p id="pauseNote" hidden></p><nav><button class="btn go" data-a="resume" data-first>${t('ui.resume')}</button><button class="btn" data-a="restart">${t('ui.restart')}</button><button class="btn" data-a="skills">${t('ui.skills')}</button><button class="btn" data-a="settings">${t('ui.settings')}</button><button class="btn p1" data-a="garage">${t('ui.garage')}</button><button class="btn p2" data-a="lobby">${t('ui.players')}</button><button class="btn pn" data-a="room">${t('net.room')}</button><button class="btn" data-a="quit">${t('ui.quit')}</button></nav></div></section>`; }
  #result() { return `<section class="screen" id="result" data-for="result"><div class="plate"><h2 id="resH"></h2><span class="bank"></span><p id="resS"></p><p id="resB" hidden></p><dl id="resT"></dl><p id="resWait" hidden></p><nav class="row"><button class="btn go" data-a="restart" data-first>${t('ui.again')}</button><button class="btn p1" data-a="garage">${t('ui.garage')}</button><button class="btn p2" data-a="lobby">${t('ui.players')}</button><button class="btn pn" data-a="room">${t('net.room')}</button><button class="btn" data-a="quit">${t('ui.quit')}</button></nav></div></section>`; }
  #settings() {
    const s = this.set, S = (k, vals, lab) => `<fieldset class="seg s-${k}"><legend>${t('set.' + k)}</legend><div>${vals.map((v, i) => `<button type="button" id="s-${k}-${v}" data-set="${k}" data-v="${v}" aria-pressed="${String(s[k]) === String(v)}">${lab[i]}</button>`).join('')}</div></fieldset>`;
    const R = k => `<label class="range" for="s-${k}"><span>${t('set.' + k)}</span><input type="range" id="s-${k}" data-range="${k}" min="0" max="100" step="5" value="${Math.round(s[k] * 100)}"><output>${Math.round(s[k] * 100)}</output></label>`;
    return `<section class="sheet" id="settings" role="dialog" aria-label="${t('ui.settings')}"><div class="plate"><h2>${t('ui.settings')}</h2>${S('lang', Object.keys(LANGS), Object.values(LANGS))}${S('quality', ['low', 'medium', 'high'], [t('set.low'), t('set.medium'), t('set.high')])}<p class="note">${t('set.qnote')}</p>${FPS.length > 1 ? S('fps', FPS, FPS.map(n => t('set.fps' + n))) : ''}<div class="pair">${S('mute', [false, true], [t('set.on'), t('set.off')])}${S('battle', [true, false], [t('set.on'), t('set.off')])}</div>${R('sfx')}${R('engine')}${R('music')}<button class="btn ctl" data-a="controls">${t('ui.controls')}</button><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  #controls() {
    const sp = t('key.space'), K = [['drive', 'W A S D', t('key.arrows')], ['gun', t('key.lmb'), 'J'], ['fire', t('key.rmb'), 'K'], ['special', 'F', 'L'], ['nitro', 'Shift'], ['brake', sp], ['swap', 'Q E', t('key.wheel')], ['pick', '1 – 7'], ['cam', 'C'], ['look', 'B'], ['reset', 'R'], ['pause', 'Esc', 'P'], ['mute', 'M']];
    return `<section class="sheet" id="controls" role="dialog" aria-label="${t('ui.controls')}"><div class="plate wide"><h2>${t('ui.controls')}</h2><button class="btn lay" data-a="layout">${t('lay.open')}</button><div class="p1"><dl class="keys">${K.map(([k, ...v]) => `<div><dt>${t('key.' + k)}</dt><dd>${v.map(x => `<kbd>${x}</kbd>`).join('')}</dd></div>`).join('')}</dl><p class="note">${t('key.touch')}</p><p class="note">${t('key.pad')}</p></div><div class="p2" id="keys2"></div><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  #layout() { // the thumb controls, to be moved and made larger or smaller: layout.js
    return `<section class="sheet" id="layout" role="dialog" aria-label="${t('lay.open')}"><div class="plate bar"><p class="say" role="status"></p><button class="btn" data-a="close">${t('lay.cancel')}</button><div class="size"><span></span><button class="btn" data-a="layLess" aria-label="${t('lay.less')}">−</button><b></b><button class="btn" data-a="layMore" aria-label="${t('lay.more')}">+</button></div><fieldset class="seg"><legend>${t('lay.pedals')}</legend><div><button type="button" data-a="layOff" data-on="false">${t('set.off')}</button><button type="button" data-a="layOn" data-on="true">${t('set.on')}</button></div></fieldset><button class="btn" data-a="layReset">${t('lay.reset')}</button><button class="btn go" data-a="laySave" data-first>${t('lay.save')}</button></div></section>`;
  }
  #ask() { return `<section class="sheet" id="ask" role="alertdialog" aria-labelledby="askH" aria-describedby="askP" inert><div class="plate"><h2 id="askH"></h2><p id="askP"></p><nav class="row"><button class="btn go" data-a="askNo" data-first>${t('ask.stay')}</button><button class="btn" id="askYes" data-a="askYes"></button></nav></div></section>`; }
  #phone() { return `<section class="sheet" id="phone" role="dialog" aria-label="${t('ui.phone')}"><div class="plate"><h2>${t('ui.phone')}</h2>${this.lobby.card()}<button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`; } // for one player
  #skills() { return `<section class="sheet" id="skills" role="dialog" aria-label="${t('ui.skills')}"><div class="plate"><h2>${t('ui.skills')}</h2><div class="seg"><div>${TABS.map(k => `<button type="button" id="k-${k}" data-tab="${k}" aria-pressed="false">${t('sk.' + k)}</button>`).join('')}</div></div><button class="btn go" data-a="close">${t('ui.close')}</button><div class="cards"></div></div></section>`; }
  #tab(k) { TABS.includes(k) ? this.skills(k) : this.swap.open(k); }
  skills(tab = this.tab) { // what everything does; from a page where cars are chosen it opens at the cars
    const o = this.G.opts, e = $('#skills .cards'); this.tab = tab; e.innerHTML = page(tab, o, this.G.two ? [o.car, o.car2] : [o.car]); e.classList.toggle('films', tab === 'watch'); e.scrollTop = 0; $$('#skills [data-tab]').forEach(b => { const on = b.dataset.tab === tab; b.setAttribute('aria-pressed', on); b.toggleAttribute('data-first', on); });
    if (this.sheet !== 'skills') this.openSheet('skills'); (e.onscroll = () => e.classList.toggle('more', e.scrollTop + e.clientHeight < e.scrollHeight - 9))(); // fades out where the list goes on
  }
  // ---- behaviour -----------------------------------------------------------
  #bind() {
    const go = (f, o) => { this.loading(0, 'load.cars'); this.tip(); this.cb[f]?.(o); }; // the loading screen comes at once: files may take their time, and a second press would build a second battle
    const A = {
      garage: () => this.#sure('garage', () => this.cb.garage?.()), custom: () => this.cb.garage?.(true), lobby: () => this.#sure('lobby', () => this.cb.lobby?.()), battle: () => this.show('battle'), rules: () => this.rules(), online: () => this.online.enter(), netOk: () => this.G.online?.agree(!this.G.online.ok), ok0: () => this.lobby.ready(0), ok1: () => this.lobby.ready(1), room: () => this.#sure('room', () => { this.G.online?.back(); this.cb.room?.(); }), askNo: () => this.#answer(false), askYes: () => this.#answer(true), netHost: () => this.cb.room?.(''), netJoin: () => this.online.join(), netShare: () => this.online.share(), netCopy: () => this.online.copy(), netCall: () => this.online.call(), netStop: () => this.online.uncall(), ...Object.fromEntries([0, 1, 2, 3].map(i => ['mate' + i, () => this.online.call(i)])), netApp: () => this.online.app(), 'net-': () => this.online.car(-1), 'net+': () => this.online.car(1), toCars: () => this.#back(), 'car0-': () => this.lobby.car(0, -1), 'car0+': () => this.lobby.car(0, 1), 'car1-': () => this.lobby.car(1, -1), 'car1+': () => this.lobby.car(1, 1), out0: () => this.lobby.leave(0), out1: () => this.lobby.leave(1), keysL: () => this.lobby.half('keysL'), keysR: () => this.lobby.half('keysR'), title: () => this.#quit(), quit: () => this.#quit(), resume: () => this.G.net && !this.G.net.here ? this.online.redial() : this.cb.resume?.(), restart: () => { const N = this.G.online; !N ? this.#sure('restart', () => go('restart')) : N.both ? N.agree(!N.ok) : this.cb.room?.(); }, pause: () => this.cb.pause?.(),
      settings: () => this.openSheet('settings'), controls: () => this.openSheet(document.documentElement.classList.contains('touch') && !this.G.input.pads ? 'layout' : 'controls'), layout: () => this.openSheet('layout'), layLess: () => this.layout.size(-.1), layMore: () => this.layout.size(.1), layOn: () => this.layout.pedals(true), layOff: () => this.layout.pedals(false), layReset: () => this.layout.reset(), laySave: () => { this.layout.save(); this.openSheet(null); }, phone: () => this.openSheet('phone'), skills: () => this.skills(this.screen === 'lobby' ? 'cars' : undefined), close: () => this.#close(), 'film-': () => this.watch.step(-1), 'film+': () => this.watch.step(1), prev: () => this.#car(-1), next: () => this.#car(1),
      peek: () => this.swap.peek(), unlock: () => this.swap.unlock(this.look), me: () => this.me.open(), meIn: () => this.me.enter(), meCopy: () => this.me.copy(), meOut: () => this.ask('me.outAsk', 'me.outNote', 'me.out', () => this.me.leave(), {}, 'lay.cancel'), meDelete: () => this.ask('me.delAsk', 'me.delNote', 'me.delete', () => this.me.remove(), {}, 'lay.cancel'),
      start: () => { if (this.G.online) { this.save(); this.G.online.can ? this.G.online.agree(!this.G.online.ok) : this.cb.room?.(); return; } if (this.G.two && (!this.lobby.full || this.lobby.lost.size)) { this.cb.lobby?.(); return; } this.save(); go('start', { ...this.G.opts }); }, less: () => this.#rivals(-1), more: () => this.#rivals(1),
    };
    this.fight = () => go('restart'); // both have said yes, see online.js
    const click = e => {
      if (e.target.closest('[data-out]')) { this.me.link(e); return; } const b = e.target.closest('button'), here = this.#here; if (e.detail < 2 || e.timeStamp - this.at > 500) { this.from = here; this.at = e.timeStamp; } if (!b || here !== this.from || this.#early) return; this.G.audio?.unlock?.(); this.G.audio?.play?.(b.classList.contains('go') ? 'ok' : 'ui'); // the second half of a double click was meant for the page before; whoever goes on clicking means this one
      // Enter, or A on a gamepad, on the car that is already chosen: go on
      const d = b.dataset; if (d.a) A[d.a]?.(); else if (d.car !== undefined) !e.detail && +d.car === (this.look ?? this.G.opts.car) ? locked(+d.car) ? this.swap.unlock(+d.car) : this.custom ? this.swap.open() : this.show('battle') : this.#pickCar(+d.car); else if (d.swap) this.swap.pick(d.swap); else if (d.up) this.swap.raise(d.up); else if (d.watch) this.watch.open(d.watch); else if (d.part) this.swap.open(d.part); else if (d.coat !== undefined) this.swap.shop.wear(d.coat); else if (d.buy) this.swap.shop.buy(d.buy); else if (d.opt) this.#opt(d.opt, d.v); else if (d.tab) this.#tab(d.tab); else if (d.set) this.#setting(d.set, d.set === 'fps' ? +d.v : bool(DEFAULTS[d.set]) ? d.v === 'true' : d.v);
    };
    // the browser makes no click of a finger that comes down while another one is on the glass, and the left thumb is there most of the time
    const second = e => { const b = !e.isPrimary && e.target.closest('button'); if (b) b.addEventListener('pointerup', u => { if (u.pointerId === e.pointerId && b.contains(document.elementFromPoint(u.clientX, u.clientY))) b.click(); }, { once: true }); };
    if (!this.bound) { this.bound = true; for (const r of [this.root, this.hud]) { r.addEventListener('click', click); r.addEventListener('pointerdown', second); } this.root.addEventListener('input', e => { const k = e.target.dataset.range; if (!k) return; e.target.nextElementSibling.textContent = e.target.value; this.#setting(k, e.target.value / 100); }); this.root.addEventListener('submit', e => e.preventDefault()); this.root.addEventListener('wheel', e => { const s = e.target.closest('.strip'); if (s && !e.deltaX) s.scrollLeft += e.deltaY; }, { passive: true }); }
  }
  size() { // half a screen, or a small window, has less room: the whole panel shrinks until its instruments fit
    const V = this.G.views, n = V.length, two = n > 1, rows = this.G.gfx.rows, w = rows ? stage.w : stage.w / n, h = rows ? stage.h / n : stage.h, rem = parseFloat(getComputedStyle(document.documentElement).fontSize), mouse = !document.documentElement.classList.contains('touch'), tight = !two && mouse && w <= 860, k = two || tight ? clamp(rows ? h / (28 * rem) : w / ((two ? 41.5 : 49) * rem), .3, two ? .85 : 1) : 1; this.hud.style.setProperty('--hk', k);
    this.hud.classList.toggle('slim', two || mouse && w < 68 * rem); this.hud.classList.toggle('tight', tight); this.hud.classList.toggle('rows', rows); for (const v of V) v.hud?.size(w, h, k, rem); this.#fit();
  }
  save() { store.set('opts', this.G.opts); }
  #opt(k, v) { this.G.opts[k] = v; this.save(); this.G.online?.rule(k, v); this.#sync(); if (k === 'split' && this.G.views.length > 1) this.G.resize(); }
  get #pair() { return this.G.two || !!this.G.online; }
  get #count() { return this.#pair ? ['bots', 0, 6] : ['enemies', 1, 7]; }
  #rivals(d) { const [k, a, b] = this.#count; this.#opt(k, clamp(this.G.opts[k] + d, a, b)); }
  #pickCar(i) { if (i === this.look && this.carShown === i) return; this.look = i; this.got = null; if (!locked(i)) { this.G.opts.car = i; this.save(); } this.#sync(); this.cb.selectCar?.(i); } // a locked car can be looked at, the one chosen before stays the one to fight in
  #car(d) { this.#pickCar(ROW[(ROW.indexOf(this.look ?? this.G.opts.car) + d + ROW.length) % ROW.length]); }
  #setting(k, v) { if (this.set[k] === v) return; this.set[k] = v; store.set('settings', this.set); if (k === 'lang') { setLang(v); const s = this.sheet; this.build(); this.openSheet(s, false); this.#focus($('#s-lang-' + v)); } else $$(`[data-set="${k}"]`).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === String(v)))); this.cb.set?.(k, v); }
  // keep the settings sheet right when the game changes a value itself (M key)
  syncSetting(k, v) { this.set[k] = v; store.set('settings', this.set); $$(`[data-set="${k}"]`).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === String(v)))); }
  own(i) { this.got = i; this.G.opts.car = i; this.save(); this.#sync(); this.cb.selectCar?.(i); this.#focus($(this.custom ? '#garage .tools .btn' : '#nextBtn')); } // unlocked a moment ago
  stock() { this.#sync(); } // Google Play has said what it sells
  #shut(i, shut) { // under a locked car: what it costs, how far the player has come, and the button as soon as that is enough
    const e = $('#shut'), mine = !shut && this.got === i, n = price(i), has = bolts(), key = shut ? `${i} ${has}` : mine ? 'mine' : ''; e.hidden = !key; if (e.dataset.k === key + getLang()) return; e.dataset.k = key + getLang();
    e.innerHTML = mine ? `<b role="status">${t('lock.yours', { c: t(`car.${CARS[i].id}.name`) })}</b>` : shut ? `${LOCK}<p><b>${t('lock.locked')}</b>${some(n, has < n ? `${has.toLocaleString('en')} / ` : '')}${has < n ? `<i class="till"><i style="width:${Math.round(has / n * 100)}%"></i></i>` : ''}</p><button type="button" class="btn${has < n ? '' : ' go'}" data-a="unlock">${t('lock.open')}</button>` : '';
  }
  #sync() {
    const o = this.G.opts; for (const k of ['car', 'car2']) if (locked(o[k])) o[k] = free().find(i => i !== o.car && i !== o.car2) ?? 0; // the server has refused it, or somebody else has signed in
    const at = this.screen === 'garage' ? this.look ?? o.car : o.car, shut = locked(at), up = levels(CARS[at].id), c = tuned(CARS[at], up), sp = specialOf(c.id), T = k => t(`car.${c.id}.${k}`), mx = k => Math.max(...CARS.map(x => x[k])) * (1 + TUNE.step[k] * TUNE.top), mn = k => Math.min(...CARS.map(x => x[k]));
    const key = `${at} ${sp} ${up} ${o.heal} ${getLang()}`; if (this.shown !== key || !$('#carInfo').firstChild) {
      const bar = k => { // full is the best car with all its levels: the empty ones are what can still be added
        const v = Math.round(3 + 7 * (c[k] - mn(k)) / (mx(k) - mn(k))); return `<div><dt>${t('stat.' + k)}</dt><dd aria-label="${v}/10">${Array.from({ length: 10 }, (_, i) => `<i class="${i < v ? 'f' : ''}"></i>`).join('')}</dd></div>`; };
      $('#carInfo').innerHTML = `<p class="kind">${T('kind')}</p><h2>${T('name')}</h2><p class="nums">${body(c, o.heal).map(x => `<b>${x}</b>`).join('')}</p><dl class="stats">${STATS.map(bar).join('')}</dl><div class="spx">${icon(sp)}<p><b>${named(sp)}</b> <b class="dmg">${loss(sp)}</b> <span>${does(sp)}</span></p></div><p class="bio"><b>${T('driver')}.</b> ${T('bio')}</p>`;
      this.carShown = at; this.shown = key; this.#fit();
    }
    $('#garage').classList.toggle('prime', !!c.locked); this.#shut(at, shut); $('#nextBtn').disabled = shut; $('#garage').classList.toggle('custom', !!this.custom); $('#carsH').textContent = t(this.custom ? 'swap.open' : 'ui.cars'); $$('#garage .tools .btn').forEach(b => b.hidden = shut || !this.swap.has(b.dataset.part)); { const html = bank(this.swap.has('bolts')); $$('.bank').forEach(e => { if (e.dataset.k === html) return; const at = e.contains(document.activeElement); e.innerHTML = e.dataset.k = html; if (at) e.firstChild.focus({ preventScroll: true }); }); } $('#title .go small').textContent = t(`car.${CARS[o.car].id}.name`); this.me.draw();
    $$('[data-car]').forEach(b => { const on = +b.dataset.car === at; b.setAttribute('aria-pressed', on); b.classList.toggle('shut', locked(+b.dataset.car)); if (on && this.screen === 'garage') { const s = b.parentElement; s.scrollTo({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' }); } });
    $$('[data-opt]').forEach(b => b.setAttribute('aria-pressed', o[b.dataset.opt] === b.dataset.v)); const two = this.#pair, net = this.G.online, [k, a, z] = this.#count, waves = o.mode === 'survival'; document.body.dataset.players = net ? 'net' : two ? 2 : 1;
    $('#rivals').textContent = t(two ? 'opt.bots' : 'opt.enemies'); $('#enemies').textContent = waves ? '–' : o[k]; { const n = waves ? [1, 9].map(w => held(o.diff, waveSize(two ? 2 : 1, w))).join('–') : prize(o.diff, o[k]); $('#prize').innerHTML = n ? `${t(waves ? 'bolt.wave' : two ? 'bolt.upto' : 'bolt.prize')} ${some(n, two && !waves ? '' : '+')}` : ''; } // waves bring as many rivals as they like: the first one and the biggest
    for (const [b, end] of [['#o-less', o[k] <= a], ['#o-more', o[k] >= z]]) { $(b).disabled = waves; $(b).setAttribute('aria-disabled', waves || end); } // at the end of the range it only looks dead: a disabled button would drop the focus of the keyboard
    for (const m of ['duel', 'survival']) $('#o-mode-' + m).textContent = t(two ? `two.${m}` : 'opt.' + m); $('#modeNote').textContent = t(two ? `two.${o.mode}Note` : `opt.${o.mode}Note`);
    this.online.label(); $('#mine').innerHTML = (net ? [o.car, net.theirs ?? 0] : two ? [o.car, o.car2] : [o.car]).map((i, n) => `<span${two ? ` style="color:${SEAT[n]}"` : ''}>${sil(CARS[i].id)}<b>${t(`car.${CARS[i].id}.name`)}</b></span>`).join('');
  }
  show(s, focus = true) {
    this.#answer(false, false); this.screen = s; this.shownAt = performance.now(); document.body.dataset.screen = s; $$('.screen').forEach(e => { e.inert = e.dataset.for !== s; });
    this.openSheet(null, false); if (focus) this.#focusFirst(); this.lobby.sync(); if (this.G.online) this.online.sync();
  }
  get #early() { return this.asked && performance.now() - this.asked.at < (this.asked.call ? 900 : 350) || (this.screen === 'result' || this.screen === 'pause' && this.lobby.lost.size) && performance.now() - this.shownAt < 500; } // whoever is still shooting or braking does not mean the buttons that have just come up
  #focusFirst(any = true) { const r = this.#scope(), seen = q => $$(q, r).find(e => e.offsetParent); this.#focus(this.screen === 'garage' && !this.sheet ? $(`[data-car="${this.look ?? this.G.opts.car}"]`) : r && (seen('[data-first]:not(:disabled)') || any && (seen('[data-second]') || seen('button')))); }
  #focus(e) { if (e) { let n = 0; const f = () => { e.focus({ preventScroll: true }); if (document.activeElement !== e && n++ < 12) requestAnimationFrame(f); }; f(); } else document.activeElement?.blur?.(); }
  openSheet(id, focus = true) {
    this.#answer(false, false);    if (id === 'controls' && this.G.two) $('#keys2').innerHTML = this.lobby.dev.map((d, i) => d ? `<section><h3 style="color:${SEAT[i]}">${t('ui.player', { n: i + 1 })} · ${this.lobby.name(d)}</h3><dl class="keys">${legend(d, true) || `<p>${t('two.onPhone')}</p>`}</dl></section>` : '').join('');
    const prev = this.sheet; if (id === 'phone') this.lobby.host(); else if (prev === 'phone' && !this.G.two) this.lobby.solo(); if (prev === 'layout') this.layout.end(); if (id === 'layout') this.paged = prev === 'controls'; if (prev === 'me' && id !== 'me') this.me.closed(); if (prev === 'watch' && id !== 'watch') this.watch.close(); this.sheet = id; $$('.sheet').forEach(e => { e.classList.toggle('open', e.id === id); e.inert = e.id !== id; });
    const sc = $(`.screen[data-for="${this.screen}"]`); if (sc) sc.inert = !!id; if (id === 'layout') { $$('#pads .ammoI').forEach((e, i) => { e.innerHTML ||= icon(i ? 'rocket' : 'special'); }); this.layout.begin($('#layout')); } this.#trail(); if (!focus) return;
    if (id) this.#focusFirst(); else if (prev) $(`.screen[data-for="${this.screen}"] [data-a="${prev === 'layout' ? 'settings' : prev}"]`)?.focus();
  }
  // ---- A step that cannot be taken back is asked about first: Back, Escape, B on a gamepad and a touch beside the right button all come easily
  ask(what, note, yes, act, words, no = 'ask.stay', not) {
    const e = $('#ask'), under = this.#scope(); this.#answer(false, false); this.asked = { act, not, under, from: document.activeElement, at: performance.now() }; $('#askH').textContent = t(what); $('#askP').textContent = t(note, words); $('#askYes').textContent = t(yes); const n = $('[data-a=askNo]'); n.textContent = t(no); n.classList.add('go'); $('#askYes').classList.remove('go'); e.inert = false; e.classList.add('open'); if (under) under.inert = true; this.#trail(); this.#focusFirst();
  }
  #answer(yes, focus = true) { const q = this.asked, e = $('#ask'); if (!q) return; this.asked = null; e.classList.remove('open'); e.inert = true; if (q.under) q.under.inert = false; if (yes) q.act(); else if (focus) { q.not?.(); this.#focus(q.from?.isConnected && q.from !== document.body ? q.from : null); } }
  unask() { this.#answer(false, false); this.#focusFirst(); } // the question has answered itself
  #sure(to, act) { // what this step would cost
    const N = this.online.inside ? this.G.online : null, fight = this.screen === 'pause';
    if (N && to === 'quit') this.ask('ask.room', fight ? 'ask.both' : N.host ? 'ask.closes' : 'ask.return', 'ask.leave', act);
    else if (fight) this.ask(to === 'restart' ? 'ask.over' : 'ask.fight', N ? 'ask.both' : 'ask.gone', to === 'restart' ? 'ui.restart' : 'ask.end', act);
    else if (this.G.two && to === 'quit') this.ask('ask.two', 'ask.twoNote', 'ask.leave', act);
    else if (this.screen === 'online' && to === 'quit') this.ask('ask.two', 'ask.menu', 'ask.leave', act);
    else act();
  }
  settle() { this.#focusFirst(); }
  #quit() { this.#sure('quit', () => this.cb.quit?.()); }
  // Controls are a page of the settings. On a phone that is the page where the buttons are moved and sized; with a gamepad the list of keys comes first. Close goes back one page, Save is done with all of them
  #close() { const at = this.sheet, up = { controls: 'settings', layout: this.paged ? 'controls' : 'settings', watch: this.watch.up }[at] || null, film = this.watch.at, go = () => { this.openSheet(up); if (up) this.#focus($(at === 'watch' ? `#${up} [data-watch="${film}"]` : `#${up} [data-a=${up === 'settings' ? 'controls' : at}]`)); }; if (at === 'layout' && this.layout.changed) this.ask('ask.layout', 'ask.layoutNote', 'ask.drop', go); else go(); }
  get #here() { return this.screen + this.sheet + (this.asked ? '?' : ''); }
  #scope() { return this.asked ? $('#ask') : this.sheet ? document.getElementById(this.sheet) : $(`.screen[data-for="${this.screen}"]`); }
  #out() { if (this.asked) this.#answer(false); else if (this.sheet) this.#close(); else if (this.screen === 'pause') this.cb.resume?.(); else if (this.screen === 'battle') this.#back(); else if (this.screen === 'result' && this.G.online) this.cb.room?.(); else if (this.screen === 'result' && this.G.two) this.cb.lobby?.(); else if (this.screen !== 'title') this.#quit(); }
  // The Back of the browser, a button or a swipe from the edge of a phone, is a step back in the game and not the end of a battle. One spare entry in the history catches it. On the title it leaves.
  // A browser jumps over an entry that was made without a touch or a key, and is out of the game at once: after a Back the next spare entry waits for the player's next touch.
  #trail() { if ((this.sheet || this.screen !== 'title') && !history.state?.deep && navigator.userActivation?.isActive !== false) history.pushState({ deep: true }, ''); }
  #undo() { const s = this.sheet || this.asked ? '' : this.screen; if (s === 'title') { history.back(); return; } if (s === 'play') this.cb.pause?.(); else if (s === 'pause') this.#quit(); else if (s !== 'load') this.#out(); this.#trail(); }
  #keys(e) {
    const here = this.#here; if (!e.repeat) this.from = here;
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || this.screen === 'play' || this.screen === 'load') return; // Alt with an arrow belongs to the browser
    const out = e.key === 'Escape' || e.code === 'KeyP' && this.screen === 'pause'; if (here !== this.from && (out || e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); return; } // still held from the page before, or from the battle
    if (out) { e.preventDefault(); if (!this.#early) this.#out(); return; }
    if (this.screen === 'lobby' && !this.sheet && this.lobby.typed(e)) return; const text = e.target.matches?.('input[type=text]'); if (text && !e.key.startsWith('Arrow') || text && /Left|Right/.test(e.key)) return;
    if (this.screen === 'online' && !this.sheet && this.online.inside && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); this.online.car(e.key === 'ArrowLeft' ? -1 : 1); this.G.audio?.play?.('ui', null, .4); return; }
    const D = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], r = this.#scope(); if (!D || !r) return;
    const cur = document.activeElement; if (cur?.type === 'range' && D[0]) { if (!e.isTrusted) { cur.value = +cur.value + D[0] * (getComputedStyle(cur).direction === 'rtl' ? -5 : 5); cur.dispatchEvent(new Event('input', { bubbles: true })); } return; }
    e.preventDefault(); const row = D[0] && cur?.dataset.tab, all = $$(row ? '[data-tab],[data-a=close]' : 'button:not(:disabled),input,[tabindex="0"]', r).filter(b => b.offsetParent && !b.classList.contains('arrow')); if (!r.contains(cur)) { this.#focusFirst(); return; }
    const a = stage.rect(cur), ax = a.left + a.width / 2, ay = a.top + a.height / 2; let best = null, bs = 1e9;
    for (const b of all) {
      if (b === cur) continue; const q = stage.rect(b), dx = q.left + q.width / 2 - ax, dy = q.top + q.height / 2 - ay, along = dx * D[0] + dy * D[1]; if (along < 6) continue;
      const lapX = Math.min(a.right, q.right) - Math.max(a.left, q.left), lapY = Math.min(a.bottom, q.bottom) - Math.max(a.top, q.top), gap = Math.max(0, -(D[0] ? lapY : lapX)), off = Math.abs(D[0] ? dy : dx);
      const aside = D[0] ? lapX > .3 * Math.min(a.width, q.width) : lapY > .3 * Math.min(a.height, q.height); // a button in the row below is not "to the right", only if nothing else is
      const s = along + gap * 4 + off * .3 + (aside ? 1e4 : 0); if (s < bs) { bs = s; best = b; }
    }
    if (best) { best.focus({ preventScroll: false }); this.G.audio?.play?.('ui', null, .4); if (best.dataset.car !== undefined && cur.dataset.car !== undefined) this.#pickCar(+best.dataset.car); if (best.dataset.tab && cur.dataset.tab) this.#tab(best.dataset.tab); }
  }

  tip() { const O = this.G.opts; $('#loading').classList.add('fight'); $('#loadTip').innerHTML = (this.G.online ? this.G.online.own : this.G.two ? [O.car, O.car2] : [O.car]).map((i, n) => `<div class="sk">${special(i, this.G.online && n === +this.G.online.host ? this.G.online.special(i) : specialOf(CARS[i].id), false)}</div>`).join(''); } // something to read while the battle loads: what the chosen car can do
  loading(p, key) { const v = clamp(p, 0, 1), b = $('#loadBar'); if (this.screen !== 'load') this.show('load', false); b.firstElementChild.style.width = v * 100 + '%'; b.setAttribute('aria-valuenow', Math.round(v * 100)); if (key) $('#loadText').textContent = t(key); window.loadStep?.(); }
  paired() { if (this.sheet === 'phone') { this.openSheet(null, false); this.#focusFirst(); } } // the phone is in and turns the pages from here on
  title() { if (this.screen !== 'title') this.show('title'); this.#sync(); if (TV && !this.asked) { this.asked = true; this.openSheet('phone'); } } // it is called again when the fight behind it begins: an open sheet and the chosen button stay as they are
  garage(custom = false) { this.custom = custom; this.look = this.G.opts.car; this.show('garage'); this.#sync(); this.#fit(); }
  #fit() { const e = $('#carInfo'); if (!e) return; e.classList.remove('short', 'brief'); for (const k of ['short', 'brief']) e.classList.toggle(k, e.scrollHeight > e.clientHeight + 1); } // a low screen leaves out the driver, a very low one keeps the figures and leaves the sentence to the Skills page
  lobbyScreen() { this.show('lobby', false); this.lobby.two(); this.#sync(); this.#focusFirst(false); } // while players are missing no button waits for an Enter: one press too many would leave the page, or give a place away
  room() { this.online.bad = false; this.G.online?.agree(false); this.show('online', false); this.#sync(); this.online.sync(); this.#focusFirst(!this.online.inside); }
  rules() { this.show('battle'); this.#sync(); }
  #back() { this.G.online ? this.room() : this.G.two ? this.lobbyScreen() : this.garage(); }
  // a key from a gamepad or a phone: the menus take it for one of the keyboard
  nav(dev, k) {
    this.G.idle = 0; if (this.screen === 'load' || this.screen === 'play') return; if (this.screen === 'lobby' && !this.sheet) { this.lobby.key(dev, k); return; } if (k === 'start') { if (this.screen !== 'pause') return; k = 'back'; }
    const e = document.activeElement || document.body; if (k === 'ok') { if (this.#scope()?.contains(e)) e.click(); else this.#focusFirst(); return; } const key = { up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight', back: 'Escape' }[k]; if (key) e.dispatchEvent(new KeyboardEvent('keydown', { key, code: key, bubbles: true, cancelable: true }));
  }
  carPic(look) { const e = $('#carSpot img'); if (!e) return; e.hidden = !look; if (look) { e.src = picture(look); e.classList.toggle('tail', look.startsWith('requiem')); } } // none: the car itself is there
  // where the car may stand on the garage screen, clear of every panel: left, top, right, bottom as shares of the picture
  carSpot() { const e = $('#carSpot'), q = e && stage.rect(e), v = stage.rect(document.body); return q?.width > 40 && q.height > 40 ? [(q.left - v.left) / v.width, (q.top - v.top) / v.height, (q.right - v.left) / v.width, (q.bottom - v.top) / v.height] : [.3, .15, 1, .85]; }
  play() { this.show('play', false); document.activeElement?.blur?.(); this.size(); this.#tally(); if (this.lobby.silent) for (const v of this.G.views) v.hud.feed('one.sound'); }
  #tally() { const e = $('.tally', this.hud), vs = this.G.opts.mode !== 'survival'; if (e) { this.hud.classList.toggle('vs', vs); e.hidden = !vs; e.innerHTML = this.#wins(this.G.tally); } }
  #wins(T) { return T.map((n, i) => `<b style="color:${SEAT[i]}">${n}</b>`).join('<i></i>'); }
  pause(b) { if (b) this.show('pause'); else { this.show('play', false); document.activeElement?.blur?.(); } }
  result() {
    const G = this.G, V = G.crew, mode = G.opts.mode, L = this.last = { net: !!G.net, bolts: G.earned, part: G.part, mode, diff: G.opts.diff, win: V[0].won, stats: V.map(v => ({ ...v.stats })) }; this.#tally();
    if (V.length > 1) { L.who = G.winner?.car ? G.winner.i : -1; L.tally = [...G.tally]; } else { const k = 'best.' + mode, s = Math.round(L.stats[0].score || 0), b = +store.get(k, 0) || 0; L.best = Math.max(b, s); L.isNew = s > b && s > 0; if (L.isNew) store.set(k, s); }
    this.#fillResult(); this.show('result');
  }
  #fillResult() {
    const { win, stats: A, mode, best, isNew, who, tally, net } = this.last, s = A[0], two = A.length > 1, n = v => String(Math.round(v || 0)), tm = v => `${Math.floor((v || 0) / 60)}:${String(Math.floor((v || 0) % 60)).padStart(2, '0')}`, acc = s => s.shots ? Math.round(100 * Math.min(1, s.hits / s.shots)) + '%' : '0%', name = i => this.#name(i, net, two), won = i => `<span>${t('res.winner')}:</span> <span${two ? ` style="color:${SEAT[i]}"` : ''}>${name(i)}</span>`;
    $('#resB').hidden = !this.last.bolts; $('#resB').innerHTML = this.last.bolts ? `${some(this.last.bolts, '+')}${this.last.part < 1 ? `<em>${t('bolt.part')}</em>` : ''}` : '';
    $('#result').classList.toggle('won', two ? who >= 0 : !!win); $('#result').classList.toggle('duo', two);
    if (two) {
      $('#resH').innerHTML = who < 0 ? t('two.over') : won(who); $('#resS').innerHTML = who >= 0 ? `<span class="tally">${this.#wins(tally)}</span>` : t('two.held', { n: s.wave });
      const row = (k, f) => `<dt>${t('res.' + k)}</dt>${A.map(x => `<dd>${f(x)}</dd>`).join('')}`; $('#resT').innerHTML = `<dt>${t('res.time')} ${tm(s.time)}</dt>${A.map((_, i) => `<dd class="who" style="color:${SEAT[i]}">${name(i)}</dd>`).join('')}` + row('score', x => n(x.score)) + row('kills', x => n(x.kills)) + row('dmg', x => n(x.dmg)) + row('taken', x => n(x.taken)) + row('acc', acc); return;
    }
    const k = win ? 'win' : 'lose'; $('#resH').innerHTML = win ? won(0) : t('res.lose'); $('#resS').textContent = t(`res.${k}Sub`);
    const R = [['score', n(s.score), isNew ? t('res.newbest') : `${t('res.best')}: ${best}`], ['kills', n(s.kills)], ['dmg', n(s.dmg)], ['taken', n(s.taken)], ['acc', acc(s)], ['time', tm(s.time)]]; R.push(mode === 'survival' ? ['wave', n(s.wave)] : ['diff', t('opt.' + this.last.diff)]);
    $('#resT').innerHTML = R.map(([a, v, x]) => `<div class="${a}"><dt>${t('res.' + a)}</dt><dd>${v}</dd>${x ? `<span class="${isNew ? 'nb' : ''}">${x}</span>` : ''}</div>`).join('');
  }

  // ---- the battle ----------------------------------------------------------
  winner(v) { return `${this.#name(v.i)} · ${t(`car.${v.car.def.id}.name`)}`; }
  #name(i, net = this.G.net, two = this.G.crew.length > 1) { return net || !two ? t(i ? 'net.friend' : 'net.you') : t('ui.player', { n: i + 1 }); }
  carName(c) { return c.view?.far ? t('net.friend') : c.view && this.G.views.length > 1 ? t('ui.player', { n: c.view.i + 1 }) : t(`car.${c.def.id}.name`); }
  update(dt) { if (this.screen !== 'play') return; for (const v of this.G.views) v.hud.update(dt); if (this.lobby.phones) this.lobby.update(dt); }
}
