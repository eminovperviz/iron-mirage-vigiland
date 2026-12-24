// Two players at one screen: who holds which device and drives which car. Phones come in through net.js, which is loaded only here.
import { CARS } from './config.js';
import { HALF } from './input.js';
import { t, getLang } from './i18n.js';

const CAR = ['car', 'car2'], $ = s => document.querySelector(s), code = c => ({ Comma: ',', Period: '.', Slash: '/', Space: t('key.space'), ShiftLeft: 'Shift', ShiftRight: 'Shift', Enter: 'Enter' })[c] || c.replace('Key', '');
const ICON = {
  phone: '<rect x="9" y="2.500" width="14" height="27" rx="3"/><path d="M14 25.500h4"/>',
  pad: '<path d="M10 9h12c5 0 7 5 7.500 11 .3 5-4 6-6 2.500L21.500 20h-11L8.500 22.500c-2 3.500-6.300 2.500-6-2.500C3 14 5 9 10 9z"/><path d="M10.500 12v5M8 14.500h5"/><circle cx="20" cy="13" r=".9"/><circle cx="22.500" cy="16" r=".9"/>',
  keys: '<rect x="2" y="8" width="28" height="16" rx="3"/><path d="M7 13h1M12 13h1M17 13h1M22 13h3M7 19h1M12 19h8M24 19h1"/>',
};
const PAD = { drive: 'RT LT', gun: 'X', fire: 'LB', special: 'Y', nitro: 'B', handbrake: 'A', next: '← →', camera: 'View', look: 'RS', reset: '↑', pause: 'Menu' }, SONY = { ...PAD, drive: 'R2 L2', gun: '□', fire: 'L1', special: '△', nitro: '○', handbrake: '✕', camera: 'Share', look: 'R3', pause: 'Options' };
const pic = k => `<svg class="dev" viewBox="0 0 32 32" aria-hidden="true">${ICON[k]}</svg>`, kind = d => d.startsWith('keys') ? 'keys' : d.startsWith('pad') ? 'pad' : 'phone';

// which button does what on this device: a list for a small panel, or everything
export function legend(d, all = false) {
  const K = HALF[d]; let P = null; if (!K && kind(d) === 'pad') { let id = ''; try { id = navigator.getGamepads()[+d.slice(3)]?.id || ''; } catch { /* gone */ } P = /054c|playstation|dualsense|dualshock/i.test(id) ? SONY : PAD; } if (!K && !P) return '';
  const L = all ? ['drive', 'gun', 'fire', 'special', 'nitro', 'handbrake', 'next', 'camera', 'look', 'reset', 'pause'] : ['gun', 'fire', 'special', 'nitro', 'handbrake', K ? 'next' : 'drive'], word = { handbrake: 'brake', next: 'swap', camera: 'cam' };
  const keys = n => P ? P[n].split(' ') : n === 'drive' ? d === 'keysL' ? ['W', 'A', 'S', 'D'] : [t('key.arrows')] : n === 'pause' ? ['Esc'] : all && n === 'next' ? [code(K.prev[0]), code(K.next[0])] : [code(K[n][0])];
  return L.map(n => `<div><dt>${t('key.' + (word[n] || n))}</dt><dd>${keys(n).map(x => `<kbd>${x}</kbd>`).join('')}</dd></div>`).join('');
}

export class Lobby {
  constructor(ui) { this.ui = ui; this.G = ui.G; this.dev = [null, null]; this.lost = new Set(); this.queue = []; this.phones = null; this.on = false; this.fullAt = 0; }
  get full() { return !!(this.dev[0] && this.dev[1]); }

  html() {
    const seat = i => `<article class="plate seat s${i}" data-s="${i}"><h3><b class="who">${i + 1}</b>${t('ui.player', { n: i + 1 })}</h3>
        <div class="pic"><img alt="" draggable="false"><button class="arrow" data-a="car${i}-" aria-label="${t('ui.prev')}"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8"/></svg></button><button class="arrow" data-a="car${i}+" aria-label="${t('ui.next')}"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button><b class="name"></b></div>
        <div class="held"></div></article>`;
    return `<section class="screen" id="lobby" data-for="lobby">
      <header><button class="btn sm" data-a="quit">${t('ui.back')}</button><h2>${t('ui.two')}</h2><button class="btn sm" data-a="skills">${t('ui.skills')}</button></header>
      <div class="seats">${seat(0)}${seat(1)}</div>
      <div class="plate ways"><div class="way" id="wayPhone"><div id="qr"></div><div><h4>${pic('phone')}${t('dev.phone')}</h4><p id="phoneNote"></p><p id="phoneUrl"></p></div></div>
        <div class="way"><div><h4>${pic('pad')}${t('dev.pad')}</h4><p>${t('two.pad')}</p></div></div>
        <div class="way"><div><h4>${pic('keys')}${t('dev.keys')}</h4><div class="halves"><button type="button" class="btn sm" id="keysL" data-a="keysL" data-second aria-pressed="false">W A S D</button><button type="button" class="btn sm" id="keysR" data-a="keysR" aria-pressed="false">${t('key.arrows')}</button></div></div></div></div>
      <button class="btn go" type="button" id="readyBtn" data-a="rules" data-first>${t('ui.toBattle')}</button></section>`;
  }

  open() { this.on = true; for (const d of this.lost) this.dev[this.dev.indexOf(d)] = null; this.lost.clear(); this.#dial(); this.sync(); }
  close() { if (!this.on) return; this.on = false; this.phones?.close(); this.phones = null; this.queue = []; this.dev.fill(null); this.lost.clear(); }
  async #dial() {
    if (this.phones || this.dialing) return; this.dialing = true;
    const seat = id => this.dev.includes('phone:' + id); // whoever waits has no buttons on the phone and no say here
    try { const { PhoneHost } = await import('./net.js'); if (this.on) this.phones = new PhoneHost({ state: () => this.sync(), join: id => this.join('phone:' + id), leave: id => this.gone('phone:' + id), key: (id, k) => { if (seat(id)) this.ui.nav('phone:' + id, k); }, act: (id, a) => this.#act('phone:' + id, a), seat }); } catch (e) { console.warn('phones:', e?.message); }
    this.dialing = false; this.sync();
  }

  // ---- seats
  join(dev) { // a device wants to play, or comes back
    this.lost.delete(dev); let i = this.dev.indexOf(dev);
    if (i < 0 && this.ui.screen === 'lobby') { i = this.dev.indexOf(null); if (i >= 0) { this.dev[i] = dev; this.G.audio?.play?.('ok'); if (this.full) { this.fullAt = performance.now(); setTimeout(() => $('#readyBtn')?.focus({ preventScroll: true }), 0); } } }
    if (i < 0 && kind(dev) === 'phone') { if (!this.queue.includes(dev)) this.queue.push(dev); this.phones.tell(dev.slice(6), { ui: 'full', lang: getLang() }); } this.sync(); return i;
  }
  leave(i) { const d = this.dev[i]; if (!d) return; this.dev[i] = null; this.lost.delete(d); const next = this.queue.shift(); if (next) this.join(next); if (kind(d) === 'phone') { this.queue.push(d); this.phones?.tell(d.slice(6), { ui: 'full', lang: getLang() }); } this.sync(); }
  gone(dev) { // out of battery, out of reach
    this.queue = this.queue.filter(d => d !== dev); const i = this.dev.indexOf(dev); if (i < 0) return;
    if (this.ui.screen === 'lobby') { this.dev[i] = null; const next = this.queue.shift(); if (next) this.join(next); this.sync(); } else { this.lost.add(dev); this.G.pause(true); this.sync(); }
  }
  car(i, d) { const o = this.G.opts, n = CARS.length; o[CAR[i]] = (o[CAR[i]] + d + n) % n; this.G.audio?.play?.('ui'); this.ui.save(); this.sync(); }
  half(d) { const i = this.dev.indexOf(d); if (i < 0) this.join(d); else this.leave(i); }

  // a key from a gamepad or a phone while this screen is open
  key(dev, k) {
    const i = this.dev.indexOf(dev), go = k === 'ok' || k === 'start'; if (i < 0) { if (go) this.join(dev); else if (k === 'back') this.G.toTitle(); return; }
    if (k === 'left' || k === 'right') this.car(i, k === 'left' ? -1 : 1); else if (go && this.full && performance.now() - this.fullAt > 500) this.ui.rules(); else if (k === 'back' && kind(dev) === 'pad') this.leave(i);
  }
  // the same from the keyboard: each half turns the pages of its own player
  typed(e) { for (const d of this.dev) { const K = HALF[d], s = K && (K.left.includes(e.code) ? -1 : K.right.includes(e.code) ? 1 : 0); if (s) { e.preventDefault(); this.car(this.dev.indexOf(d), s); return true; } } return false; }
  #act(dev, a) { const i = this.dev.indexOf(dev), cb = this.G.input.cb; if (i < 0 || this.G.state !== 'play') return; if (a === 'swap') cb.cycle(1, i); else if (a === 'pause') cb.pause(); else if (a === 'camera' || a === 'reset') cb[a](i); }

  // ---- what everybody sees
  sync() {
    if (!this.on) return; this.tell(); const o = this.G.opts, note = $('#pauseNote'); if (note) { const i = this.dev.findIndex(d => this.lost.has(d)); note.hidden = i < 0; note.textContent = i < 0 ? '' : t('two.lost', { p: t('ui.player', { n: i + 1 }) }); }
    for (let i = 0; i < 2; i++) {
      const e = $(`.seat[data-s="${i}"]`), c = CARS[o[CAR[i]]], d = this.dev[i]; if (!e) return; const img = e.querySelector('img'), src = `assets/ui/car-${c.id}.webp`; if (img.getAttribute('src') !== src) img.src = src; e.querySelector('.name').textContent = t(`car.${c.id}.name`); e.classList.toggle('in', !!d);
      const keys = d ? `<dl>${legend(d) || `<div>${t('two.onPhone')}</div>`}</dl>` : '';
      const html = d ? `<p>${pic(kind(d))}<b>${this.name(d)}</b><button type="button" class="out" data-a="out${i}" aria-label="${t('two.out')}"><svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg></button></p>${keys}` : `<p class="empty">${t('two.empty')}</p>`; const h = e.querySelector('.held'); if (h.innerHTML !== html && h.last !== html) { h.innerHTML = html; h.last = html; }
    }
    for (const d in HALF) $('#' + d).setAttribute('aria-pressed', String(this.dev.includes(d))); $('#readyBtn').disabled = !this.full;
    const P = this.phones, st = P ? P.state : this.dialing ? 'opening' : 'blocked', q = $('#qr'), link = st === 'open' ? P.link : ''; if (q.last !== link) { q.last = link; q.innerHTML = link ? P.qr() : ''; } $('#wayPhone').dataset.state = st;
    $('#phoneNote').textContent = t(st === 'open' ? 'two.phone' : st === 'opening' ? 'two.wait' : 'two.blocked'); $('#phoneUrl').innerHTML = link ? `${link.replace(/^https?:\/\//, '').replace(/#.*/, '')} <b>${P.code}</b>` : '';
  }
  name(d) { return kind(d) === 'pad' ? t('dev.padN', { n: +d.slice(3) + 1 }) : t('dev.' + kind(d)); }
  // the phones show the right page: arrows in the menus, pedals in a battle
  tell() { const G = this.G; if (this.phones) this.dev.forEach((d, i) => { if (d && kind(d) === 'phone') this.phones.tell(d.slice(6), { ui: this.ui.screen === 'play' ? 'drive' : 'menu', n: i, lang: getLang(), car: CARS[G.opts[CAR[i]]].id, hp: this.#hp(i) }); }); }
  #hp(i) { const k = this.G.views[i]?.car; return k ? k.hp / k.maxHp : 1; }
  update(dt) { this.t = (this.t || 0) + dt; if (this.t > .25) { this.t = 0; this.tell(); } } // the armour bar on the phones
}
