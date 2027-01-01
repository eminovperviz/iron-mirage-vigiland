// The page for two players in two places: first the door (open a room, or enter one with a code), then the room itself. What goes on between the two devices is in online.js.
import { CARS, TV } from './config.js';
import { account, free, lookOf, pack, picture } from './player.js';
import { ABC } from './room.js';
import { lastRoom, takeSeat } from './link.js';
import { copy } from './util.js';
import { mates, nice, tagIn } from './calls.js';
import { star } from './shop.js';
import { t } from './i18n.js';

const $ = (s, r = document) => r.querySelector(s), ARROW = { '-': 'M15 4 7 12l8 8', '+': 'm9 4 8 8-8 8' };
export const codeIn = s => new RegExp(`(?:^|[^A-Z0-9])([${ABC}]{6})$`).exec(String(s).toUpperCase().replace(/[^A-Z0-9]+$/, ''))?.[1] || ''; // the code alone, or the whole link

// A friend's link in the browser of a phone that may have the app. Phones hand such links to the app by themselves only when the owner, the system and the messenger all agree, so the page has a button for it.
// Inside the apps there is window.Road (Android) or window.HOME (iPhone). An iPad says it is a Mac.
const UA = navigator.userAgent, APPLE = /iPhone|iPad|iPod/.test(UA) || /Macintosh/.test(UA) && navigator.maxTouchPoints > 1, APP = !TV && !window.Road && !window.HOME && (APPLE || /Android/.test(UA));

// The car a player has chosen, whole, whatever the shape of its place: the same picture, blurred, fills what is left over (.pic in style.css). A quarter of its density makes it four times as large as it is, so that CSS only ever has to make it smaller
export function portrait(img, look) {
  const src = look && picture(look); img.hidden = !look; if (!look) { img.parentNode.style.removeProperty('--car'); return; }
  if (img.getAttribute('src') !== src) { img.srcset = `${src} .25x`; img.src = src; img.classList.toggle('tail', look.startsWith('requiem')); } img.parentNode.style.setProperty('--car', `url("${img.src}")`);
}
export const TICK = '<svg class="tick" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 13 5 5L19 7"/></svg>';

export class Invite {
  constructor(ui) { this.ui = ui; this.G = ui.G; }
  get net() { return this.G.online; }
  get inside() { const N = this.net; return !!N && N.link.state !== 'over'; }

  html() {
    const seat = i => `<article class="plate seat s${i}" data-o="${i}"><h3><span>${t(i ? 'net.friend' : 'net.you')}</span><em class="yes">${TICK}<span>${t('net.ready')}</span></em></h3><div class="pic"><img alt="" draggable="false">${i ? '' : ['-', '+'].map(d => `<button type="button" class="arrow" data-a="net${d}" aria-label="${t(d === '-' ? 'ui.prev' : 'ui.next')}"><svg viewBox="0 0 24 24"><path d="${ARROW[d]}"/></svg></button>`).join('')}${i ? '<form class="call" hidden></form>' : ''}<b class="name"></b></div></article>`;
    return `<section class="screen" id="online" data-for="online"><header><button class="btn sm" data-a="quit">${t('ui.back')}</button><h2>${t('ui.online')}</h2><p id="netPing"></p><span class="bank"></span></header>
      <p id="netNote" role="status" hidden></p>
      <div class="door"><article class="plate"><h3>${t('net.invite')}</h3><p>${t('net.inviteText')}</p><button type="button" class="btn go" data-a="netHost" data-first>${t('net.open')}</button></article>
        <form class="plate"><h3>${t('net.have')}</h3><p>${t('net.haveText')}</p><div><input type="text" id="netCode" maxlength="90" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-label="${t('pad.code')}"><button class="btn" data-a="netJoin">${t('net.join')}</button></div></form></div>
      <div class="seats">${seat(0)}${seat(1)}</div>
      <div class="plate talk"><p class="say" role="status"></p><p id="netRules"></p><button type="button" class="btn" id="netApp" data-a="netApp" hidden>${t('net.app')}</button><div class="send"><b id="netRoom" aria-label="${t('pad.code')}"></b><button type="button" class="btn" data-a="netShare" hidden>${t('net.share')}</button><button type="button" class="btn" data-a="netCopy" data-second>${t('net.copy')}</button></div></div>
      <button type="button" class="btn go" id="netBack" data-a="online" hidden>${t('net.back')}</button><button type="button" class="btn go" id="netGo" data-a="rules" data-first></button></section>`;
  }

  car(d) { const o = this.G.opts, L = free(), n = L.length; o.car = L[(L.indexOf(o.car) + d + n) % n]; this.ui.save(); this.net?.pick(o.car); this.sync(); }
  // Whoever was thrown out of a room (the page was closed, the line was down for too long) gets the same seat back; everybody else comes to the door
  enter() { const back = this.net ? null : takeSeat(); this.ui.cb.room?.(back ?? undefined); }
  redial() { const b = $('[data-a=resume]'); this.net.link.again(); b.disabled = true; b.textContent = t('net.redial'); setTimeout(() => { b.disabled = false; this.#again(); }, 1500); }
  label() { // buttons on other pages that say what the room makes of them
    const N = this.net, b = $('#title [data-a=online]'), s = $('#startBtn'), back = !N && !!lastRoom(); b.querySelector('b').textContent = t(back ? 'net.back' : 'ui.online'); b.classList.toggle('back', back); s.textContent = t(N?.ok ? 'net.wait' : 'ui.start'); s.setAttribute('aria-pressed', String(!!N?.ok));
  }
  join() { const e = $('#netCode'), c = codeIn(e.value); if (c) this.ui.cb.room(c); else { this.bad = true; this.sync(); e.focus(); } }
  async share() {
    const url = this.net?.url, text = t('net.text'); if (!url) return;
    try { if (window.Road?.share) window.Road.share(text + ' ' + url); else await navigator.share({ title: 'Road Grave', text, url }); } catch (e) { if (e.name !== 'AbortError') this.copy(); } // an app says how in window.Road
  }
  // ---- by Player ID (calls.js)
  call(i) { const e = $('#netId'), tag = i === undefined ? tagIn(e.value) : mates()[i], c = this.net?.link.code; if (!tag || !c) { this.badId = true; this.sync(); e?.focus(); return; } this.badId = false; e?.blur(); this.G.calls.call(tag, c); }
  uncall() { this.G.calls.stop(); this.sync(); $('#netId')?.focus({ preventScroll: true }); }
  #form(open) { // the empty seat of the friend: type an ID, or take one of the last friends
    const f = $('#online .call'), C = this.G.calls, on = C.me, L = mates().slice(0, 4), busy = C.is === 'calling' || C.is === 'rings', id = nice(C.to || ''); f.hidden = !open; if (!open) { if (C.to) C.stop(); return; }
    const kind = !on ? 'out' : busy ? 'busy' + id : 'in' + L; if (kind !== this.kind || !f.firstChild) { // what is being typed stays
      const typed = $('#netId')?.value || '', at = f.contains(document.activeElement); this.kind = kind; f.innerHTML = !on ? `<p>${t('call.sign')}</p><button type="button" class="btn sm" data-a="me">${t('me.in')}</button>` : busy ? `<h4 dir="ltr">${id}</h4><p role="status"></p><button type="button" class="btn sm" data-a="netStop">${t('lay.cancel')}</button>`
        : `<label for="netId">${t('call.by')}</label><div><input type="text" id="netId" maxlength="14" placeholder="XXXX-XXXX" dir="ltr" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false" enterkeyhint="go"><button class="btn sm" data-a="netCall">${t('call.go')}</button></div>${L.length ? `<div class="mates">${L.map((x, i) => `<button type="button" class="btn sm" data-a="mate${i}" dir="ltr">${nice(x)}</button>`).join('')}</div>` : ''}<p role="status"></p>`;
      if ($('#netId')) $('#netId').value = typed; if (at) f.querySelector('input,button')?.focus({ preventScroll: true });
    }
    const p = f.querySelector('[role=status]'), say = this.badId ? 'call.bad' : C.is ? 'call.' + C.is : ''; if (p) { p.textContent = say ? t(say, { id }) : ''; p.classList.toggle('bad', !!say && !busy); }
  }
  app() { // the seat is free for the app before it asks for it. Nothing opened: back into the room, here
    const c = this.net?.link.code; if (!c) return; this.ui.cb.quit(); const to = `open/?join=${c}`, here = new URL('./?join=' + c, document.baseURI).href.replace(/#.*/, '');
    const back = setTimeout(() => { if (this.ui.screen === 'title') this.ui.cb.room(c); }, 3000), gone = () => { clearTimeout(back); clearTimeout(off); if (this.net?.link.code === c) this.ui.cb.quit(); }, off = setTimeout(() => removeEventListener('visibilitychange', gone, true), 15000); addEventListener('visibilitychange', gone, { capture: true, once: true }); // an iPhone asks first, and the answer may take a while
    location.href = APPLE ? 'roadgrave://' + to : `intent://${to}#Intent;scheme=roadgrave;package=com.plaako.roadgrave;S.browser_fallback_url=${encodeURIComponent(here)};end`;
  }
  async copy() {
    const url = this.net?.url; if (!url) return; const ok = await copy(url), b = $('[data-a=netCopy]'); b.textContent = ok ? t('net.copied') : url; clearTimeout(this.back); this.back = setTimeout(() => { b.textContent = t('net.copy'); }, 2500);
  }

  sync() {
    const N = this.net, L = N?.link, inside = this.inside, page = $('#online'), ui = this.ui; if (!page) return; page.dataset.view = inside ? 'room' : 'door'; this.label();
    if (ui.screen === 'battle' && N && !N.can) { ui.room(); return; } if (ui.screen === 'pause' || ui.screen === 'result') ui.lobby.sync(); this.#again();
    const note = this.bad ? t('net.bad') : N?.note ? t('net.' + N.note) : ''; $('#netNote').textContent = note; $('#netNote').hidden = !note; $('#netBack').hidden = inside || !lastRoom(); clearInterval(this.beat); $('#netPing').textContent = ''; if (!inside) return; if (ui.screen === 'online') { this.beat = setInterval(() => this.#ping(), 1000); this.#ping(); }
    [this.G.opts.car, N.theirs].forEach((k, i) => {
      const e = $(`[data-o="${i}"]`, page), img = $('img', e), c = CARS[k]; e.classList.toggle('in', !i || !!c && N.here); e.classList.toggle('ok', i ? N.both && !!N.yes : N.ok); portrait(img, c && (i ? N.look : lookOf(c.id))); $('.name', e).textContent = c ? t(`car.${c.id}.name`) : t('net.empty');
    });
    const wait = N.host && !N.can; this.#form(wait && N.theirs === null && L.state !== 'calling'); $('[data-o="1"] h3 span', page).innerHTML = N.tag && N.theirs !== null ? `<i>${t('net.friend')} · </i><bdi>${nice(N.tag)}</bdi>` : t('net.friend'); [pack(), N.both ? N.theirPack : 0].forEach((n, i) => { const at = $(`[data-o="${i}"] h3 span`, page); at.querySelector('.star')?.remove(); at.insertAdjacentHTML('beforeend', star(n)); }); $('.say', page).textContent = t(L.slow ? 'net.server' : L.state === 'calling' ? N.host ? 'net.opening' : L.away ? 'net.wait' : 'net.calling' : L.state === 'lost' ? 'net.lost' : wait ? 'net.alone' : N.host ? 'net.set' : N.ok ? 'net.guestOk' : 'net.guest'); $('.send', page).hidden = !wait || L.state === 'calling'; $('#netRoom').textContent = N.link.code || ''; $('[data-a=netShare]').hidden = !(window.Road?.share || navigator.share);
    const R = N.rules, rules = $('#netRules'); rules.hidden = N.host || !N.both; rules.textContent = [t('two.' + R.mode), t('opt.' + R.time), ...(R.mode === 'duel' ? [t('opt.bots') + ' ' + R.bots] : []), t('opt.' + R.diff)].join(' · '); // the guest knows what the yes is for
    $('#netApp').hidden = !APP || N.host; const go = $('#netGo'), was = go.disabled; go.dataset.a = N.host ? 'rules' : 'netOk'; go.innerHTML = N.host ? t('ui.toBattle') : (N.ok ? TICK : '') + t('net.ready'); go.setAttribute('aria-pressed', String(!N.host && N.ok)); go.disabled = !N.both; if (was && !go.disabled && ui.screen === 'online' && !ui.sheet) go.focus({ preventScroll: true });
  }
  #ping() { const N = this.net; if (this.ui.screen !== 'online' || !N) { clearInterval(this.beat); return; } $('#netPing').textContent = N.here && N.link.rtt > 0 ? t('net.ping', { n: Math.round(N.link.rtt * 1000) }) : ''; }
  #again() { const N = this.net; for (const b of document.querySelectorAll('[data-a=restart]')) { b.disabled = !!N && !N.both; b.textContent = t(N?.ok ? 'net.wait' : b.closest('#result') ? 'ui.again' : 'ui.restart'); b.setAttribute('aria-pressed', String(!!N?.ok)); }
    const r = $('[data-a=resume]'), down = !!this.G.net && !!N && !N.here; r.textContent = t(down ? 'net.back' : 'ui.resume'); r.disabled = !!N?.coming; const w = $('#resWait'); w.textContent = !N ? '' : N.note ? t('net.' + N.note) : N.yes && !N.ok ? t('net.again') : ''; w.hidden = !w.textContent; }
}
