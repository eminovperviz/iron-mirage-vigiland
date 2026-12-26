// The phone as a controller. pad.html#CODE joins the room of a big screen (net.js) over one WebRTC data channel: thumbs go out, a few words about
// the player come back. No game and no 3D code in here, and nothing is sent or painted without a reason, so that the phone stays cool.
import { stage } from './stage.js';
import { bindTouch } from './touch.js';
import { setLang, getLang, t, LANGS } from './i18n.js';

const ROOM = 'iron-mirage-', ABC = 'CDFHJKMNPQRTVWXY34679', PROTO = 1, ICE = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }] }; // the same four in net.js
const KEYS = ['up', 'down', 'left', 'right', 'ok', 'back'], WAITS = [1, 2, 3, 5, 8]; // seconds between tries
const NOTES = { connecting: ['pad.connecting'], again: ['pad.lost', 'pad.again'], full: ['pad.full', 'pad.fullSub'], solo: ['pad.solo', 'pad.soloSub'], noway: ['pad.noway', 'pad.wifi', ...(/iPhone|iPad/.test(navigator.userAgent) && !/Version\//.test(navigator.userAgent) ? ['pad.ios'] : [])], server: ['pad.noway', 'pad.server'], moved: ['pad.moved'] }; // every browser on an iPhone but Safari has to be allowed into the home network
const $ = id => document.getElementById(id), $$ = s => [...document.querySelectorAll(s)], put = (e, s) => { if (e.textContent !== s) e.textContent = s; };
const rnd = n => [...crypto.getRandomValues(new Uint32Array(n))].map(v => (v % 36).toString(36)).join('');
const load = k => { try { return JSON.parse(localStorage.getItem('ironmirage.' + k)); } catch { return null; } };

let me = load('pad'); // [room, id]: the big screen knows this phone by the id and keeps its seat. A new one for every room, or one screen could learn how to take a phone's seat at another

const T = { x: 0, y: 0, gun: false, fire: false, special: false, nitro: false, brake: false }; // what the thumbs do
const told = { s: 0, ui: 'menu', n: 0, car: '', hp: 1 }; // what the big screen said last
let state = '', code = '', typed = '', wrong = ''; // state: ask | connecting | again | noway | server | moved | on

// ---- picture ----
function speak(l) { setLang(l); for (const e of $$('[data-t]')) e.textContent = t(e.dataset.t); for (const e of $$('[data-l]')) e.setAttribute('aria-label', t(e.dataset.l)); }
function set(s) { state = s; paint(); }
function paint() {
  const v = state === 'on' ? told.ui : state, note = NOTES[v], view = note ? 'note' : v, d = document.body.dataset;
  if (d.view !== view) { letGo(); d.view = view; } d.who = view === 'menu' || view === 'drive' ? told.n + 1 : '';
  if (note) {
    put($('head'), t(note[0])); put($('text'), note.slice(1).map(k => t(k)).join(' ')); put($('room').lastElementChild, code); $('room').hidden = false;
    $('again').hidden = v === 'connecting' || v === 'again'; $('other').hidden = false; // these two go on by themselves
  } else if (view === 'ask') {
    const s = wrong || typed; $('ask').classList.toggle('bad', !!wrong); [...$('slots').children].forEach((e, i) => { put(e, s[i] || ''); e.classList.toggle('at', !wrong && i === typed.length); });
    put($('hint'), wrong ? t('pad.unknown', { c: wrong }) : t('pad.askSub')); $('retry').hidden = !wrong;
  } else {
    put($('tag'), t('ui.player', { n: told.n + 1 })); put($('car'), told.car && t(`car.${told.car}.name`)); $('hp').style.setProperty('--hp', told.hp); $('hp').dataset.s = told.hp > .5 ? '' : told.hp > .25 ? 'mid' : 'low'; put($('hp').lastElementChild, Math.round(told.hp * 100) + '%'); // the same bar as on the big screen
  }
}

// ---- thumbs ----
let seq = 0, last = '', sent = 0, beat = 0, raf = 0, hold = 0, got = 0, from = 0, due = 0;
const say = o => { if (link?.open) link.send(JSON.stringify(o)); };
const pack = () => `${Math.round(T.x * 100) / 100},${Math.round(T.y * 100) / 100},${T.gun | T.fire << 1 | T.special << 2 | T.nitro << 3 | T.brake << 4}`;
const touch = bindTouch({ zone: $('stickZone'), stick: $('stick'), buttons: $$('[data-b]'), state: T, press: n => say(KEYS.includes(n) ? { k: n } : { a: n }) });
function letGo() { touch.clear(); clearTimeout(hold); }
function send() { // the whole state under a number, late ones are dropped on the other side; 20 a second with a thumb down, 4 without
  clearTimeout(beat); if (!link) return; const now = performance.now(); if (now - sent > 1500) heard = now - 12500; // this phone was asleep: a short wait for a sign of life
  const quiet = now - heard; if (quiet > 15000 || (quiet > 5000 && !/^(connected|completed)$/.test(link.peerConnection?.iceConnectionState))) return fail(run, 'again'); // a big screen that is loading may say nothing for a while
  const s = pack(); if (link.dataChannel?.bufferedAmount < 4000) { link.send(`{"d":[${++seq},${s}]}`); last = s; } sent = now;
  if (!document.hidden) beat = setTimeout(send, s === '0,0,0' ? 250 : 50);
}
function soon() { raf ||= requestAnimationFrame(() => { raf = 0; if (!link || pack() === last) return; if (performance.now() - sent < 12) soon(); else send(); }); } // fast screens send every other frame
for (const v of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel', 'lostpointercapture']) addEventListener(v, soon);
for (const b of $$('#cross button')) { // a held arrow keeps going
  const again = ms => { hold = setTimeout(() => { say({ k: b.dataset.b }); again(140); }, ms); };
  b.addEventListener('pointerdown', () => { clearTimeout(hold); again(420); }); for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(v, () => clearTimeout(hold));
}

// ---- the way to the big screen ----
let lib = null, peer = null, link = null, run = 0, tries = 0, timer = 0, heard = 0, known = false; // known: this page was already in the room
const loadPeer = () => window.Peer ? Promise.resolve() : lib ||= new Promise((ok, no) => {
  const s = document.createElement('script'); s.src = new URL('../vendor/peerjs.js', import.meta.url); s.onload = () => ok(); s.onerror = () => { lib = null; s.remove(); no(); }; document.head.append(s);
});
function hang() { run++; clearTimeout(timer); clearTimeout(beat); cancelAnimationFrame(due); due = 0; const p = peer; link = peer = null; p?.destroy(); }
async function dial() {
  hang(); if (document.hidden) return; const r = run; timer = setTimeout(() => fail(r, peer?.open ? 'noway' : 'server'), 15000);
  try { await loadPeer(); } catch { return fail(r, 'server'); } if (r !== run) return;
  const p = peer = new window.Peer('pad-' + rnd(20), { config: ICE }), take = p._handleMessage; let mail = 0; p._handleMessage = m => { if (m.type !== 'OFFER' && ++mail <= 100) take.call(p, m); }; // nobody calls a phone, and an answer has some twenty addresses: thousands would freeze this page
  p.on('error', e => fail(r, e.type === 'peer-unavailable' ? 'unknown' : /webrtc|browser/.test(e.type) ? 'noway' : 'server'));
  p.on('open', () => {
    const c = p.connect(ROOM + code, { metadata: { v: PROTO, id: me[1] }, serialization: 'raw', reliable: false });
    c.on('open', () => { if (r !== run) return; link = c; clearTimeout(timer); clearTimeout(doze); doze = tries = told.s = 0; heard = sent = performance.now(); send(); awake(); setTimeout(() => p.disconnect(), 10000); }); // the server is done after that
    c.on('data', d => { if (r === run) hear(d); }); c.on('close', () => fail(r, 'again')); c.on('error', () => fail(r, 'noway'));
  });
}
function fail(r, why) {
  if (r !== run || (link && why !== 'again')) return; // an older call, or news from the server that nobody needs any more
  hang(); if (why === 'unknown' && !known) return ask(code);
  doze ||= setTimeout(() => lock?.then(l => l?.release()), 60000); set(known && (why === 'unknown' || tries < 3) ? 'again' : why); timer = setTimeout(dial, 1000 * WAITS[Math.min(tries++, WAITS.length - 1)]);
}
function hear(raw) { // only known words and numbers in their range; names come from our own tables
  const now = performance.now(); if (now - from > 1000) { from = now; got = 0; } if (++got > 300) { hang(); return set('noway'); } if (raw.length > 300) return; // a screen of ours says some forty short things a second at most, and nothing to a phone that is silent for four
  let m; try { m = JSON.parse(raw); } catch { return; } if (!m || typeof m !== 'object') return; heard = now;
  if (m.bye) return fail(run, 'again'); if (m.off) { hang(); return set('moved'); }
  if (m.z > 0) navigator.vibrate?.(Math.min(m.z, 600)); if (!(m.s > told.s)) return; told.s = m.s;
  if (['menu', 'drive', 'full', 'solo'].includes(m.ui)) told.ui = m.ui; told.n = m.n === 1 ? 1 : 0; told.hp = m.hp >= 0 && m.hp <= 1 ? m.hp : 1; const k = `car.${m.car}.name`; told.car = t(k) !== k ? m.car : '';
  if (typeof m.lang === 'string' && Object.hasOwn(LANGS, m.lang)) told.lang = m.lang; due ||= requestAnimationFrame(show);
}
function show() { // once a picture at most: this is what costs time, and a slow phone would never see the end of a flood
  due = 0; if (!link) return; if (told.lang && told.lang !== getLang()) speak(told.lang); if (!known) { known = true; history.replaceState({ ...history.state, room: code }, ''); } set('on');
}

// ---- which room ----
function join(c) {
  if (me?.[0] !== c || !/^[a-z0-9]{16}$/.test(me[1])) { me = [c, rnd(16)]; try { localStorage.setItem('ironmirage.pad', JSON.stringify(me)); } catch { /* storage may be off */ } }
  code = c; known = history.state?.room === c; tries = 0; set('connecting'); dial();
}
function ask(bad = '') { hang(); typed = code = ''; wrong = bad; set('ask'); }
function type(k) { if (state !== 'ask') return; wrong = ''; typed = k ? typed + k : typed.slice(0, -1); paint(); if (typed.length === 6) { history.replaceState(null, '', '#' + typed); join(typed); } }
function start() { const c = location.hash.slice(1).toUpperCase(); if (c.length === 6 && [...c].every(k => ABC.includes(k))) join(c); else ask(); }
for (const k of [...ABC, '']) { const b = document.createElement('button'); if (k) b.textContent = k; else { b.innerHTML = '<svg viewBox="0 0 40 32"><path d="M13 7h21v18H13L5 16zM19 12l8 8M27 12l-8 8"/></svg>'; b.dataset.l = 'pad.del'; } b.addEventListener('pointerdown', e => { e.preventDefault(); type(k); }); $('keys').append(b); }
addEventListener('keydown', e => { const k = e.key.toUpperCase(); if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === 'Backspace') type(''); else if (k.length === 1 && ABC.includes(k)) type(k); });
$('again').addEventListener('click', () => join(code)); $('other').addEventListener('click', () => ask()); $('retry').addEventListener('click', () => join(wrong)); addEventListener('hashchange', start);

// ---- the phone itself: landscape, awake while it is a controller, quiet when nobody looks ----
let lock = null, doze = 0, fresh = true;
function awake() { if (lock || !link || document.hidden || !navigator.wakeLock) return; lock = navigator.wakeLock.request('screen').then(l => { l.addEventListener('release', () => { lock = null; }); return l; }, () => { lock = null; }); }
addEventListener('pointerdown', e => { if (e.target.closest?.('button') && navigator.userActivation?.hasBeenActive !== false) navigator.vibrate?.(12); }, true);
addEventListener('pointerup', () => { if (fresh) { fresh = false; stage.lock(); } awake(); spare(); });
// A swipe from the edge of the phone means Back. The first one must not end the controller: a spare entry in the history, made by a touch so that the browser counts it, takes it.
function spare() { if (link && !history.state?.deep && navigator.userActivation?.isActive !== false) history.pushState({ room: code, deep: true }, ''); }
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) fresh = true; });
document.addEventListener('visibilitychange', () => { if (document.hidden) { letGo(); send(); } else { fresh = true; awake(); if (link) send(); else if (state !== 'ask' && state !== 'moved') { tries = 0; dial(); } } });
addEventListener('pagehide', () => { say({ bye: 1 }); link = null; }); addEventListener('resize', () => stage.update());
for (const v of ['contextmenu', 'gesturestart']) addEventListener(v, e => e.preventDefault());
addEventListener('touchstart', e => { if (!e.target.closest?.('.btn')) e.preventDefault(); }, { passive: false }); // no zoom, no selection, and no late click on whatever comes up under the thumb

stage.update(); speak(load('settings')?.lang); start();
