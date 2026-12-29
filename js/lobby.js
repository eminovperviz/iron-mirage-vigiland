// Who plays with what. Two players at one screen hold a device each and drive a car each. One player has everything at once: there only a phone takes a seat, the first one, and is
// a gamepad more. Phones come in through net.js, which is loaded only here.
import { CARS, TV } from './config.js';
import { free } from './player.js';
import { HALF } from './input.js';
import { t, getLang } from './i18n.js';
import { TICK } from './invite.js';

const MAC = /Macintosh.*(Chrome|Firefox)/.test(navigator.userAgent) && navigator.maxTouchPoints < 2; // there every browser but Safari has to be let into the home network first
const CAR = ['car', 'car2'], $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], code = c => ({ Comma: ',', Period: '.', Slash: '/', Space: t('key.space'), ShiftLeft: 'Shift', ShiftRight: 'Shift', Enter: 'Enter' })[c] || c.replace('Key', '');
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
  constructor(ui) { this.ui = ui; this.G = ui.G; this.dev = [null, null]; this.lost = new Set(); this.used = new Set(); this.queue = []; this.phones = null; this.open = false; this.ok = [false, false]; this.since = [0, 0]; } // used: halves of the keyboard that somebody really has in hand
  get full() { return !!(this.dev[0] && this.dev[1]); }
  get silent() { return TV && !!this.dev[0] && !this.G.audio.ran && !this.G.set.mute; } // a browser plays nothing before somebody has pressed a button on the screen itself, and one on a phone does not count

  card() { return `<div class="way phone"><div class="qr"></div><div><h4>${pic('phone')}${t('dev.phone')}</h4><p class="say"></p><p class="url"></p></div></div>`; } // the code and what goes on with it: on the page for two, and on a sheet for one

  html() {
    const seat = i => `<article class="plate seat s${i}" data-s="${i}"><h3><b class="who">${i + 1}</b>${t('ui.player', { n: i + 1 })}</h3>
        <div class="pic"><img alt="" draggable="false"><button class="arrow" data-a="car${i}-" aria-label="${t('ui.prev')}"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8"/></svg></button><button class="arrow" data-a="car${i}+" aria-label="${t('ui.next')}"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button><b class="name"></b></div>
        <div class="held"></div></article>`;
    return `<section class="screen" id="lobby" data-for="lobby">
      <header><button class="btn sm" data-a="quit">${t('ui.back')}</button><h2>${t('ui.two')}</h2><button class="btn sm" data-a="skills">${t('ui.skills')}</button></header>
      <div class="seats">${seat(0)}${seat(1)}</div>
      <div class="plate ways">${this.card()}
        <div class="way"><div><h4>${pic('pad')}${t('dev.pad')}</h4><p>${t('two.pad')}</p></div></div>
        <div class="way"><div><h4>${pic('keys')}${t('dev.keys')}</h4><div class="halves"><button type="button" class="btn sm" id="keysL" data-a="keysL" data-second aria-pressed="false">W A S D</button><button type="button" class="btn sm" id="keysR" data-a="keysR" aria-pressed="false">${t('key.arrows')}</button></div></div></div></div></section>`;
  }

  // ---- the room for phones: from the first time its code is on the screen until nobody needs it
  two() { this.drop(); this.host(); this.ok = [false, false]; clearTimeout(this.next); for (const d of this.queue.splice(0)) this.join(d); this.sync(); } // whoever has waited is the second player
  solo() { // the first phone goes on as a gamepad, a second one waits
    this.drop(); const [a = null, ...rest] = [...this.dev.filter(d => d && kind(d) === 'phone'), ...this.queue]; this.dev = [a, null]; this.queue = []; for (const d of rest) this.#wait(d);
    if (!TV && !this.phones?.met) { this.open = false; this.phones?.close(); this.phones = null; } this.sync();
  }
  drop() { for (const d of this.lost) this.dev[this.dev.indexOf(d)] = null; this.lost.clear(); } // nobody waits for them any longer. They may come back all the same
  async host() {
    this.open = true; if (this.phones || this.dialing) return; this.dialing = true;
    const seat = id => this.dev.includes('phone:' + id); // whoever waits has no buttons on the phone and no say here
    try { const { PhoneHost } = await import('./net.js'); if (this.open) this.phones = new PhoneHost({ state: () => this.sync(), join: id => this.join('phone:' + id), leave: id => this.gone('phone:' + id), key: (id, k) => { if (seat(id)) this.ui.nav('phone:' + id, k); }, act: (id, a) => this.#act('phone:' + id, a), seat }); } catch (e) { console.warn('phones:', e?.message); }
    this.dialing = false; this.sync();
  }

  // ---- seats
  join(dev) { // a device wants to play, or comes back
    this.lost.delete(dev); this.queue = this.queue.filter(d => d !== dev); let i = this.dev.indexOf(dev); const two = this.G.two, phone = kind(dev) === 'phone';
    if (i < 0 && (two ? this.ui.screen === 'lobby' : phone)) {
      i = two ? this.dev.indexOf(null) : this.dev[0] ? -1 : 0; if (i < 0 && two && phone) i = this.dev.findIndex(d => HALF[d] && !this.used.has(d)); // one press too many gives a seat to the keyboard. As long as nobody has touched it, a phone may have it
      if (i >= 0) { this.dev[i] = dev; this.used.delete(dev); this.ok[i] = false; this.since[i] = performance.now(); this.G.audio?.play?.('ok'); if (!two) this.ui.paired(); }
    }
    if (i < 0 && phone) this.#wait(dev); this.sync(); return i;
  }
  #wait(dev) { this.queue.push(dev); this.phones?.tell(dev.slice(6), { ui: this.G.two ? 'full' : 'solo', lang: getLang() }); }
  leave(i) { const d = this.dev[i]; if (!d) return; this.dev[i] = null; this.ok[i] = false; this.lost.delete(d); const next = this.queue.shift(); if (next) this.join(next); if (kind(d) === 'phone') this.#wait(d); this.sync(); }
  gone(dev) { // out of battery, out of reach
    this.queue = this.queue.filter(d => d !== dev); const i = this.dev.indexOf(dev), G = this.G; if (i < 0) return;
    if (G.two ? this.ui.screen !== 'lobby' : !['title', 'garage'].includes(G.state) && (G.state !== 'play' || performance.now() - G.input.hand < 1e4)) { this.lost.add(dev); G.pause(true); } // the battle waits, unless the phone was laid aside long ago
    else { this.dev[i] = null; this.ok[i] = false; const next = this.queue.shift(); if (next) this.join(next); } this.sync();
  }
  // Both have to say that they are ready, each on the own device: then the page with the rules comes by itself
  ready(i, on = !this.ok[i]) {
    if (!this.dev[i] || on === this.ok[i]) return; this.ok[i] = on; this.G.audio?.play?.(on ? 'ok' : 'ui'); this.sync(); const all = () => this.full && this.ok[0] && this.ok[1]; clearTimeout(this.next); if (all()) this.next = setTimeout(() => { if (this.ui.screen === 'lobby' && all()) this.ui.rules(); }, 700);
  }
  car(i, d) { this.ok[i] = false; const o = this.G.opts, L = free(), n = L.length; o[CAR[i]] = L[(L.indexOf(o[CAR[i]]) + d + n) % n]; this.G.audio?.play?.('ui'); this.ui.save(); this.sync(); }
  half(d) { const i = this.dev.indexOf(d); if (i < 0) this.join(d); else this.leave(i); }

  // a key from a gamepad or a phone while this screen is open
  key(dev, k) {
    const i = this.dev.indexOf(dev), go = k === 'ok' || k === 'start'; if (i < 0) { if (go) this.join(dev); else if (k === 'back') this.G.toTitle(); return; }
    if (k === 'left' || k === 'right') this.car(i, k === 'left' ? -1 : 1); else if (go && performance.now() - this.since[i] > 500) this.ready(i, true); else if (k === 'back') { if (this.ok[i]) this.ready(i, false); else if (kind(dev) === 'pad') this.leave(i); } // the press that took the seat is not a yes yet
  }
  // the same from the keyboard: each half turns the pages of its own player, and its handbrake says yes
  typed(e) { for (const d of this.dev) { const K = HALF[d]; if (K?.handbrake.includes(e.code)) { e.preventDefault(); document.activeElement?.blur?.(); this.used.add(d); const i = this.dev.indexOf(d); if (!e.repeat && performance.now() - this.since[i] > 500) this.ready(i); return true; } const s = K && (K.left.includes(e.code) ? -1 : K.right.includes(e.code) ? 1 : 0); if (s) { e.preventDefault(); this.used.add(d); this.car(this.dev.indexOf(d), s); return true; } } return false; }
  #act(dev, a) { const i = this.dev.indexOf(dev), cb = this.G.input.cb; if (i < 0 || this.G.state !== 'play') return; if (a === 'swap') cb.cycle(1, i); else if (a === 'pause') cb.pause(); else if (a === 'camera' || a === 'reset') cb[a](i); }

  // ---- what everybody sees
  sync() {
    this.tell(); const G = this.G, o = G.opts, note = $('#pauseNote'), gone = this.dev.findIndex(d => this.lost.has(d));
    note.textContent = G.net ? t(G.net.word) : gone >= 0 ? G.two ? t('two.lost', { p: t('ui.player', { n: gone + 1 }) }) : t('one.lost') : this.silent ? t('one.sound') : ''; note.hidden = !note.textContent;
    $('#title .hint').textContent = !G.two && this.dev[0] ? t('one.in') + (this.silent ? ' ' + t('one.sound') : '') : t('ui.hintMenu'); this.#room(); if (!G.two) return;
    for (let i = 0; i < 2; i++) {
      const e = $(`.seat[data-s="${i}"]`), c = CARS[o[CAR[i]]], d = this.dev[i]; if (!e) return; const img = e.querySelector('img'), src = `assets/ui/car-${c.id}.webp`; if (img.getAttribute('src') !== src) { img.src = src; img.classList.toggle('tail', c.id === 'requiem'); } e.querySelector('.name').textContent = t(`car.${c.id}.name`); e.classList.toggle('in', !!d); e.classList.toggle('ok', this.ok[i]);
      const keys = d ? `<dl>${legend(d) || `<div>${t(this.phones?.far(d.slice(6)) ? 'two.far' : 'two.onPhone')}</div>`}</dl>` : '';
      const html = d ? `<p>${pic(kind(d))}<b>${this.name(d)}</b><button type="button" class="btn rdy" data-a="ok${i}" aria-pressed="${this.ok[i]}">${this.ok[i] ? TICK : ''}${t('net.ready')}${HALF[d] && !this.ok[i] ? ` <kbd>${code(HALF[d].handbrake[0])}</kbd>` : ''}</button><button type="button" class="out" data-a="out${i}" aria-label="${t('two.out')}"><svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg></button></p>${keys}` : `<p class="empty">${t('two.empty')}</p>`; const h = e.querySelector('.held'); if (h.innerHTML !== html && h.last !== html) { const a = h.contains(document.activeElement) && document.activeElement.dataset.a; h.innerHTML = html; h.last = html; if (a) h.querySelector(`[data-a="${a}"]`)?.focus({ preventScroll: true }); }
    }
    for (const d in HALF) $('#' + d).setAttribute('aria-pressed', String(this.dev.includes(d)));
  }
  #room() { // the card with the code. A phone that has scanned it and does not get through is a riddle to everybody: the reason is nearly always the network
    const P = this.phones, st = P ? P.state : this.dialing ? 'opening' : 'blocked', link = st === 'open' ? P.link : '', apart = link && P.apart;
    for (const e of $$('.phone')) {
      const q = e.firstElementChild; if (q.last !== link) { q.last = link; q.innerHTML = link ? P.qr() : ''; e.querySelector('.url').innerHTML = link ? `${link.replace(/^https?:\/\//, '').replace(/#.*/, '')} <b>${P.code}</b>` : ''; } e.dataset.state = apart ? 'apart' : st;
      e.querySelector('.say').textContent = apart ? t('two.apart') + (MAC ? ' ' + t('two.mac') : '') : t(link ? P.calls ? 'two.calls' : 'two.phone' : st === 'opening' ? 'two.wait' : st === 'none' ? 'two.none' : 'two.blocked');
    }
  }
  name(d) { return kind(d) === 'pad' ? t('dev.padN', { n: +d.slice(3) + 1 }) : t('dev.' + kind(d)); }
  // the phones show the right page: arrows in the menus, pedals in a battle
  tell() { const G = this.G; if (this.phones) this.dev.forEach((d, i) => { if (d && kind(d) === 'phone') this.phones.tell(d.slice(6), { ui: this.ui.screen === 'play' ? 'drive' : 'menu', n: i, lang: getLang(), car: CARS[G.opts[CAR[i]]].id, hp: this.#hp(i) }); }); }
  #hp(i) { const k = this.G.views[i]?.car; return k ? k.hp / k.maxHp : 1; }
  update(dt) { this.t = (this.t || 0) + dt; if (this.t > .25) { this.t = 0; this.tell(); for (const d of this.dev) if (HALF[d]) this.used.add(d); } } // the armour bar on the phones
}
