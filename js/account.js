// The page of the player: sign in with Google, and the same Bolts, specials and cars on every device. The other end is relay/account.js, the record itself is in player.js.
// Nobody has to sign in. A guest who does brings along what was won before. The server hears of a win when the battle is over, never during it.
import { CARS, TV } from './config.js';
import { square } from './net.js';
import { account, free, heard, joined, left, lookOf, news, number, onPlayer, pack, picture, shut, specialOf, waiting, wins } from './player.js';
import { copy, store } from './util.js';
import { purse } from './swap.js';
import { star } from './shop.js';
import { named } from './guide.js';
import { pic } from './icons.js';
import { getLang, t } from './i18n.js';

const SITE = window.HOME || location.origin + '/', OWN = !!window.HOME; // the files of the iPhone app do not come from the site: it shows a key where a browser has a cookie
export const PRIVACY = SITE + 'privacy.html';
const native = () => window.Road?.browse ? u => window.Road.browse(u) : window.webkit?.messageHandlers?.browse ? u => window.webkit.messageHandlers.browse.postMessage(u) : null; // Google wants its page in a real browser, not inside an app
const G = '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>';
const $ = s => document.querySelector(s), nice = tag => tag.slice(0, 4) + '-' + tag.slice(4);
const name = () => account() ? nice(account().tag) : t('bolt.guest', { n: number() });

async function call(what, d = {}) { // { status, ... }, status 0 without a connection
  const key = OWN && store.get('key', ''), stop = new AbortController(), late = setTimeout(() => stop.abort(), 15000);
  try { const r = await fetch(`${SITE}api/${what}`, { method: 'POST', cache: 'no-store', signal: stop.signal, headers: { 'Content-Type': 'application/json', ...key ? { Authorization: 'Bearer ' + key } : {} }, body: JSON.stringify(d) }); return { ...await r.json(), status: r.status }; } catch { return { status: 0 }; } finally { clearTimeout(late); }
}

export class Account {
  constructor(ui) {
    this.ui = ui; this.say = ''; onPlayer(() => { if (account() && !account().out && (waiting().length || account().due)) this.#soon(); });
    addEventListener('online', () => this.#soon()); document.addEventListener('visibilitychange', () => { if (!document.hidden && Date.now() - this.at > 6e5) this.#soon(); });
  }
  html() { return `<section class="sheet" id="me" role="dialog" aria-label="${t('me.h')}"><img alt="" draggable="false"><div class="side"><button type="button" class="lnk back" data-a="close">${pic('back')}${t('ui.back')}</button><div class="in"></div></div><span class="bank"></span><div class="by"></div></section>`; }
  // back from Google, or the first page of a visit. The address says how it went
  begin(how) { if (how === 'yes' || how === 'no') this.#back(how === 'yes'); else if (how) this.code(how); else if (account()) this.#soon(4000); }
  async #back(ok) { if (ok) { const r = await call('me'); ok = !!r.tag && joined(r.tag); } this.#done(ok); }
  #done(ok) { this.door = null; store.set('door', null); clearTimeout(this.poll); this.say = ok ? '' : 'me.failed'; if (ok) this.sync(); this.#show(); this.draw(true); }

  // ---- the server and this device tell each other what is new
  #soon(ms = 1500) { clearTimeout(this.timer); this.timer = setTimeout(() => this.sync(), ms); }
  async sync() {
    if (this.busy) { this.again = true; return this.busy; } this.busy = this.#sync(); this.draw(); const ok = await this.busy; this.busy = null; this.draw(); if (this.again) { this.again = false; this.#soon(); } return ok;
  }
  async #sync() {
    for (let i = 0; i < 40; i++) {
      if (!account() || account().out) return false; const sent = news(), r = await call('sync', sent); this.late = r.status !== 200;
      if (r.status === 200) { this.at = Date.now(); this.tries = 0; heard(r, sent); this.sells = !!r.sells; this.ui.swap?.shop.settle(r.spent); if (!r.more && !waiting().length) return true; }
      else if (r.status === 401 || r.status === 409) { shut(); return false; } // the server knows this device no more, or as somebody else
      else { if (navigator.onLine !== false && (this.tries = (this.tries || 0) + 1) < 6) this.#soon(3e4 * this.tries); return false; }
    } return false;
  }

  // ---- in: a browser goes to Google and comes back. The Android app has a sheet of Android with the accounts on the phone. The iPhone app, and a phone without that sheet, sends the browser and gets a code from it. A television shows a code for the phone
  async enter() {
    if (this.going) return; this.going = true; this.say = ''; this.draw(); const out = native(), r = await call(out || TV ? 'start' : 'me', out || TV ? { kind: TV ? 'tv' : 'app', hl: getLang() } : {}); this.going = false;
    if (!r.status || r.status === 429 || r.on === undefined && !r.url) { this.say = 'me.failed'; this.draw(true); return; } if (r.on === false) { this.say = 'me.off'; this.draw(true); return; }
    if (!r.url) { location.href = `${SITE}api/login?hl=${getLang()}`; return; }
    this.door = { key: r.key, url: r.url, number: r.number, until: Date.now() + 6e5 }; if (TV) this.#wait(); else { store.set('door', { key: r.key, until: this.door.until }); if (window.Road?.signIn && r.client) window.Road.signIn(r.client, r.id); else this.#browser(); } this.draw(true);
  }
  #browser() { this.say = 'me.wait'; native()(this.door.url); }
  async sheet(token) { // what the sheet of Android has brought: a token of Google, 'no' if the player has closed it, nothing if this phone cannot show it
    const d = this.door; if (!d || token === 'no') return; if (!token) { this.#browser(); this.draw(true); return; }
    this.going = true; this.draw(); const r = await call('claim', { key: d.key, token }); this.going = false; this.#claimed(r);
  }
  #show() { if (this.ui.screen === 'title' && !this.ui.asked && this.ui.sheet !== 'me') this.ui.openSheet('me'); } // to open it again would wipe out what it has to say
  #claimed(r) { if (!r.status) { this.say = 'me.failed'; this.#show(); this.draw(true); return; } if (r.key) store.set('key', r.key); this.#done(!!r.tag && joined(r.tag)); }
  #wait() { clearTimeout(this.poll); this.poll = setTimeout(async () => { const d = this.door; if (!d || this.ui.sheet !== 'me' || Date.now() > d.until) { this.door = null; this.draw(); return; } const r = await call('claim', { key: d.key }); if (d !== this.door) return; if (r.tag) this.#done(joined(r.tag)); else if (r.gone) this.#done(false); else this.#wait(); }, 3000); }
  async code(code) { // the browser has sent the player back into the app
    const d = store.get('door', null); if (!/^[0-9a-f]{32}$/.test(code) || !d || Date.now() > d.until) { if (!account()) this.#done(false); return; }
    this.#claimed(await call('claim', { key: d.key, code }));
  }
  // ---- and out. What the account does not have yet would be lost with the record: first it goes there
  async leave() { if (this.going) return; this.going = true; this.draw(); const ok = account()?.out || !waiting().length && !account()?.due || await this.sync(), r = ok && await call('out'); this.going = false; if (r?.status) this.#gone(true); else { this.say = 'me.later'; this.draw(true); } }
  async remove() { if (this.going) return; this.going = true; this.draw(); const r = await call('delete', { sure: true }); this.going = false; if (r.ok) this.#gone(false); else { if (r.status === 401) shut(); this.say = 'me.failed'; this.draw(true); } }
  #gone(keep) { store.set('key', ''); this.say = ''; left(keep); this.draw(true); }

  open() { this.ui.openSheet('me'); this.draw(); if (account() && !account().out && Date.now() - (this.at || 0) > 6e4) this.sync(); }
  link(e) { const out = native(); if (out) { e.preventDefault(); out(e.target.closest('a').href); } }
  closed() { this.say = ''; if (TV) { this.door = null; clearTimeout(this.poll); } }
  async copy() { const b = $('[data-a=meCopy]'), ok = await copy(name()); b.lastChild.textContent = t(ok ? 'net.copied' : 'me.copy'); clearTimeout(this.back); this.back = setTimeout(() => { b.lastChild.textContent = t('me.copy'); }, 2500); }
  // in the main menu, beside the Bolts: the name, and under it whether they are safe in an account
  #badge(on) {
    const [k, cls] = !on ? ['me.in', 'ask'] : this.late ? ['me.offline', ''] : this.busy || waiting().length ? ['me.saving', ''] : ['me.ok', 'ok'];
    return `<span class="av">${pic('wheel')}</span><span class="nm"><b>${name()}${star(pack())}</b><small class="${cls}">${cls === 'ok' ? pic('check') : ''}${t(k)}</small></span>`;
  }
  draw(focus = false) {
    const e = $('#me .in'); if (!e) return; const a = account(), on = a && !a.out, d = TV && this.door, dis = this.going ? ' disabled' : '', badge = this.#badge(on), car = CARS[this.ui.G.opts.car].id; if (badge !== this.badge || !$('#who').firstChild) $('#who').innerHTML = this.badge = badge;
    const line = this.say || (!a ? 'me.why' : a.out ? 'me.ended' : this.busy ? 'me.saving' : this.late ? 'me.late' : waiting().length ? 'me.saving' : 'me.saved'), say = `<p class="say${line === 'me.saved' ? ' ok' : ''}" role="status">${line === 'me.saved' ? pic('check') : ''}${t(line)}</p>`, same = `<ul class="same">${['phone', 'pc', 'tv'].map(k => `<li>${pic(k)}${t('me.' + k)}</li>`).join('')}</ul>`, privacy = TV ? '' : `<a href="${PRIVACY}" target="_blank" rel="noopener" data-out>${t('me.privacy')}</a>`;
    const html = on ? `<p class="lb">${t('me.id')}</p><div class="id"><h2>${name()}</h2>${star(pack())}${TV ? '' : `<button type="button" class="lnk" data-a="meCopy">${pic('copy')}<span>${t('me.copy')}</span></button>`}</div>${say}
      <dl class="sum">${[['bolt.name', purse()], ['me.won', wins()], ['sk.cars', `<span dir="ltr">${free().length} / ${CARS.length}</span>`]].map(([k, v]) => `<div><dt>${t(k)}</dt><dd>${v}</dd></div>`).join('')}</dl>
      <div class="do"><button type="button" class="btn sm" data-a="meOut"${dis}>${t('me.out')}</button><button type="button" class="lnk bad" data-a="meDelete"${dis}>${t('me.delete')}</button>${privacy}</div>`
      : `<h2>${t('me.keep')}</h2>${d ? `<div class="way"><div class="qr">${square(d.url)}</div><p>${t('me.scan')}<b>${d.number}</b></p></div>` : `${say}${same}<button type="button" class="google" data-a="meIn" data-first${dis}>${G}<span>${t('me.google')}</span></button>`}${a ? '' : `<button type="button" class="lnk stay" data-a="close">${t('me.guest')}</button>`}<p class="do">${t('me.none')} ${privacy}</p>`;
    if (html !== this.drawn || !e.firstChild) { const at = e.contains(document.activeElement) && document.activeElement.dataset.a; this.drawn = html; e.innerHTML = html; if (at) { focus = true; e.querySelector(`[data-a="${at}"]:not(:disabled)`)?.focus(); } }
    const by = `<h3>${t(`car.${car}.name`)}</h3><p>${named(specialOf(car))}</p>`, b = $('#me .by'); if (by !== this.drawnBy || !b.firstChild) b.innerHTML = this.drawnBy = by;
    if (this.ui.sheet === 'me') { const i = $('#me img'), src = picture(lookOf(car)); if (i.getAttribute('src') !== src) { i.src = src; i.classList.toggle('tail', car === 'requiem'); } if (focus && !this.ui.asked && !e.contains(document.activeElement)) this.ui.settle(); }
  }
}
