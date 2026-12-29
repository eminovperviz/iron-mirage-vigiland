// The big screen's side of the phone controllers. The room is a PeerJS id made from a six character code; every phone (pad.html, pad.js) opens one
// WebRTC data channel to it, the PeerJS server only introduces the two. Where that is not possible the same words come through our relay (relay/worker.js).
// Whatever comes in is dropped unless it is a known word or a sane number.
import { encode } from '../vendor/uqr.js';
import { ROOM, ABC, PROTO, ICE, RELAY } from './room.js';

const KEYS = ['up', 'down', 'left', 'right', 'ok', 'back'], ACTS = ['swap', 'pause', 'camera', 'reset'], TOLD = ['ui', 'n', 'lang', 'car', 'hp'];
const WAITS = [1, 2, 4, 8, 15, 30], PHONES = 12; // seconds between tries to reach a server; phones remembered at most
const NEWER = 4001, TAKEN = 4009; // words of the relay: this page is open once more, somebody else has the code
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const pick = (set, n) => [...crypto.getRandomValues(new Uint32Array(n))].map(v => set[v % set.length]).join('');
const rest = o => { o.throttle = o.steer = 0; o.handbrake = o.nitro = o.gun = o.fire = o.special = false; return o; };

let freed = -1e4; // when the last room was closed; the server needs a moment to forget it, or it takes the same id without an answer
let lib = null; // PeerJS is a plain script that leaves window.Peer behind
const loadPeer = () => window.Peer ? Promise.resolve() : lib ||= new Promise((ok, no) => {
  const s = document.createElement('script'); s.src = new URL('../vendor/peerjs.js', import.meta.url); s.onload = () => ok(); s.onerror = () => { lib = null; s.remove(); no(); }; document.head.append(s);
});

// The code and its token outlive a reload of the page, so phones find the same room again.
const BOX = 'ironmirage.room';
const keep = room => { try { sessionStorage.setItem(BOX, JSON.stringify(room)); } catch { /* storage may be off */ } return room; };
const fresh = () => keep({ code: pick(ABC, 6), token: pick('abcdefghijklmnopqrstuvwxyz0123456789', 16) });
const saved = () => { try { const r = JSON.parse(sessionStorage.getItem(BOX)); if (r.code.length === 6 && [...r.code].every(c => ABC.includes(c)) && /^[a-z0-9]{16}$/.test(r.token)) return r; } catch { /* none yet */ } return fresh(); };

// cb = { state(s), join(id), leave(id), key(id, k), act(id, a), seat(id) }. It starts as 'opening'; state() reports every later change, and code, link and
// qr() may be new ones when it says 'open'. 'none': this browser has no WebRTC, and there is no relay. join() comes again whenever a phone is back, with or without a leave() before it. seat() asks who plays.
export function square(link) { // a QR code
  const { size: n, data: d } = encode(link, { ecc: 'M', border: 4 }); let p = '';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (d[y][x]) { let w = 1; while (d[y][x + w]) w++; p += `M${x} ${y}h${w}v1h-${w}z`; x += w; }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges" aria-hidden="true"><path fill="#fff6dd" d="M0 0h${n}v${n}H0z"/><path fill="#10181a" d="${p}"/></svg>`;
}
export class PhoneHost {
  state = 'opening';
  apart = false; // a phone has called and does not get through. state() tells about this and about calls as well
  #cb; #room = saved(); #near = 'opening'; #peer = null; #tries = 0; #timer = 0; #seq = 0; #phones = new Map(); #none = {}; #tick; #ticked = performance.now(); #done = false; #since = 0; #spent = 0; #calling = new Set();
  #ws = null; #far = false; #ways = new Map(); #rings = 0; #again = 0; #pinged = 0; #heard = 0; // the relay: its socket, whether the room is open there, the phones that came through it

  constructor(cb) {
    this.#cb = cb; this.#tick = setInterval(this.#watch, 250);
    addEventListener('online', this.#open); addEventListener('pagehide', this.#bye); this.#open();
  }
  get calls() { return this.#calling.size; } // phones on their way in
  get code() { return this.#room.code; }
  get link() { return new URL('pad.html#' + this.code, window.HOME || document.baseURI).href; } // an app that plays from its own files says in HOME where the game is on the web
  qr() { return square(this.link); }
  get met() { return this.#phones.size > 0; } // somebody has been here and may come back
  far(id) { return !!this.#phones.get(id)?.conn?.far; } // through the relay
  // The same object every time; let go of everything after a second without news.
  read(id) { const p = this.#phones.get(id); if (!p) return rest(this.#none); if (performance.now() - p.seen > 1000) rest(p.out); return p.out; }
  tell(id, patch) {
    const p = this.#phones.get(id); if (!p) return; let now = false;
    for (const k of TOLD) { if (!(k in patch)) continue; const v = k === 'hp' ? Math.ceil(clamp(patch.hp, 0, 1) * 100) / 100 : patch[k]; if (p.told[k] === v) continue; p.told[k] = v; p.due = true; now ||= k !== 'hp'; }
    if (p.due && (now || performance.now() - p.sent > 100)) this.#say(p); // armour alone may wait for the next tick
  }
  buzz(id, ms) {
    const p = this.#phones.get(id), now = performance.now(); if (!p?.on || !(ms > 0) || (now < p.buzz && ms <= p.ms)) return; // a weak one does not cut a strong one short
    p.buzz = now + ms; p.ms = ms; if (p.conn?.open) p.conn.send(`{"z":${Math.round(ms)}}`);
  }
  close() {
    if (this.#done) return; this.#bye(); this.#done = true; clearInterval(this.#tick); clearTimeout(this.#timer); clearTimeout(this.#again); removeEventListener('online', this.#open); removeEventListener('pagehide', this.#bye);
    for (const q of this.#phones.values()) { q.on = false; q.conn = null; rest(q.out); } // whatever is still on its way comes too late
    const p = this.#peer, ws = this.#ws; this.#ws = null; p?.disconnect(); freed = performance.now(); setTimeout(() => { p?.destroy(); ws?.close(); }, 300); // the goodbye has to get out first
  }

  #open = () => { this.#call(); this.#dial(); };
  #set(near = this.#near) { // the room is open if one of the two ways is
    this.#near = near; const s = this.#far ? 'open' : near === 'none' && this.#ws && !this.#rings ? 'opening' : near; if (s === this.state || this.#done) return; this.state = s; this.#cb.state?.(s);
  }
  #renew() { this.#room = fresh(); const p = this.#peer; this.#peer = null; p?.disconnect(); if (this.#ws) this.#cut(); this.#set(this.#near === 'none' ? 'none' : 'opening'); this.#later(); this.#ring(); } // somebody has that code; phones that are linked stay linked

  // ---- the server ----
  #news() { if (!this.#done) this.#cb.state?.(this.state); }
  #dial = async () => {
    if (!window.RTCPeerConnection) return this.#set('none');
    try { await loadPeer(); } catch { return this.#fail(); }
    let p = this.#peer; if (this.#done || (p && !p.disconnected)) return;
    clearTimeout(this.#timer); const w = freed + 500 - performance.now(); if (w > 0) { this.#timer = setTimeout(this.#dial, w); return; }
    this.#timer = setTimeout(() => this.#peer.disconnect(), 6000); // the server may swallow a call without a word
    if (p && !p.destroyed) return p.reconnect(); // phones that are linked stay linked
    p = this.#peer = new window.Peer(ROOM + this.code, { token: this.#room.token, config: ICE }); const take = p._handleMessage; p._handleMessage = m => { if (this.#door(p, m)) take.call(p, m); };
    p.on('open', () => { clearTimeout(this.#timer); this.#tries = 0; this.#set('open'); });
    p.on('error', e => { if (e.type === 'unavailable-id' && p === this.#peer) this.#renew(); });
    p.on('disconnected', () => { if (p === this.#peer) this.#fail(); });
    p.on('connection', c => this.#meet(c));
  };
  #fail() { if (this.#done) return; this.#set(this.#near === 'open' ? 'opening' : 'blocked'); this.#later(); }
  #later() { clearTimeout(this.#timer); this.#timer = setTimeout(this.#dial, 1000 * WAITS[Math.min(this.#tries++, WAITS.length - 1)]); }

  // ---- the phones ----
  // Whoever knows the code can write to this page through the server, and PeerJS asks nobody: it builds a WebRTC connection for every offer, tries every address (each
  // costs more than the last) and keeps what belongs to no link for ever. A few megabytes would freeze a battle. So only what a phone sends gets in, and after a flood
  // the screen stays away from the server for half a minute. Phones that are linked do not need it.
  #door(p, m) {
    const o = m.payload, id = o?.metadata?.id, call = m.type === 'OFFER', now = performance.now(); if (now - this.#since > 10000) { this.#since = now; this.#spent = 0; }
    const c = !call && o?.connectionId && p.getConnection(m.src, o.connectionId); // a link gets a hundred addresses, a phone has some twenty
    const ok = !call ? !o?.connectionId || (!!c && (c.addr = (c.addr || 0) + 1) <= 100) : o?.type === 'data' && o.serialization === 'raw' && o.metadata?.v === PROTO && typeof id === 'string' && /^[a-z0-9]{16}$/.test(id)
      && (Object.values(p.connections).flat().length < PHONES * 2 || !!this.#cb.seat?.(id)); // a full room still lets a player back in
    this.#spent += !ok ? 1 : call ? 60 : 3; if (this.#spent <= 4500) return ok; // an offer is as much work as twenty addresses; sixty phones at once are no flood
    this.#tries = WAITS.length; p.disconnect(); return false;
  }
  // Devices in one network find each other in a second. A Wi-Fi may keep them apart, though, and then neither side is told: after some seconds the players hear about it.
  #meet(c) {
    const { id } = c.metadata; let p = null; this.#calling.add(id); this.#news(); setTimeout(() => { if (!p && this.#calling.has(id)) { this.apart = true; this.#news(); } }, 6000);
    setTimeout(() => { if (p) return; this.#calling.delete(id); c.close(); this.#news(); }, 15000); // one that never gets through must not keep a place
    c.on('open', () => { p = this.#take(c, id); });
    c.on('data', d => { if (p?.conn === c) this.#hear(p, d); });
    c.on('close', () => { if (p?.conn === c) { p.conn = null; this.#leave(p); } });
  }
  #take(c, id) { // it is through, one way or the other
    this.#calling.delete(id); this.apart = false; if (this.#done) return c.close(), null;
    let p = this.#phones.get(id); if (!p) { this.#forget(); this.#phones.set(id, p = { id, conn: null, on: false, seq: 0, seen: 0, from: 0, got: 0, sent: 0, due: false, buzz: 0, ms: 0, told: {}, out: rest({}) }); }
    const old = p.conn; p.conn = c; p.seq = -1;
    if (old?.open) { if (!old.far) old.send('{"off":1}'); setTimeout(() => old.close(), old.far ? 2000 : 300); } // the same phone, a newer page. Or the straight way is open after all: the phone hangs up the other one by itself
    this.#join(p); return p;
  }

  // ---- the relay ----
  #ring() { clearTimeout(this.#again); this.#again = setTimeout(this.#call, 1000 * WAITS[Math.min(this.#rings++, WAITS.length - 1)]); }
  #call = () => {
    if (!RELAY || this.#done || this.#ws) return; clearTimeout(this.#again); this.#pinged = this.#heard = performance.now();
    const ws = this.#ws = new WebSocket(`${RELAY}/room/${this.code}?token=${this.#room.token}`); ws.onmessage = e => { if (ws === this.#ws) this.#post(e.data); };
    ws.onclose = e => { if (ws !== this.#ws) return; this.#cut(); if (e.code === TAKEN) this.#renew(); else if (e.code !== NEWER) this.#ring(); };
  };
  #cut() { // gone, and with it every phone that came this way
    const ws = this.#ws; this.#ws = null; this.#far = false; this.#ways.clear(); ws.close(); for (const p of this.#phones.values()) if (p.conn?.far) { p.conn = null; this.#leave(p); } this.#set();
  }
  #post(m) {
    this.#heard = performance.now(); if (typeof m !== 'string' || m === 'pong') return; if (m === '=') { this.#rings = 0; this.#far = true; return this.#set(); }
    const sign = m[0] === '+' || m[0] === '-' ? m[0] : '', id = m.slice(sign.length, sign.length + 16), p = this.#phones.get(id), ws = this.#ws, ways = this.#ways; if (!/^[a-z0-9]{16}$/.test(id)) return;
    if (sign === '+') { // the few things of a PeerJS connection that are used here
      const c = { far: true, get open() { return ways.get(id) === c && ws.readyState === 1; }, send: s => { if (c.open) ws.send(id + s); }, close: () => { if (c.open) ws.send('-' + id); ways.delete(id); } }; ways.set(id, c); this.#take(c, id);
    } else if (!sign) { if (p?.conn?.far) this.#hear(p, m.slice(16)); } else { ways.delete(id); if (p?.conn?.far) { p.conn = null; this.#leave(p); } }
  }
  #forget() { if (this.#phones.size >= PHONES) for (const p of this.#phones.values()) if (!p.on) return this.#phones.delete(p.id); }
  #join(p) { p.on = true; p.due = true; p.seen = performance.now(); rest(p.out); this.#cb.join?.(p.id); if (p.due) this.#say(p); }
  #leave(p) { if (!p.on) return; p.on = false; rest(p.out); this.#cb.leave?.(p.id); }
  #say(p) { if (!p.conn?.open) return; p.due = false; p.sent = performance.now(); p.conn.send(JSON.stringify({ s: ++this.#seq, ...p.told })); } // always all of it: the channel does not keep the order
  #hear(p, raw) {
    const now = performance.now(); if (now - p.from > 1000) { p.from = now; p.got = 0; } if (++p.got > 2000) return p.conn.close(); if (p.got > 200 || typeof raw !== 'string' || raw.length > 120) return; // a phone sends 80 a second at most; after a long stall they come all at once
    let m; try { m = JSON.parse(raw); } catch { return; } if (!m || typeof m !== 'object') return;
    if (Array.isArray(m.d)) {
      const [s, x, y, b] = m.d; if (![s, x, y, b].every(Number.isFinite) || s <= p.seq) return;
      if (!p.on) this.#join(p); p.seq = s; p.seen = now; const o = p.out;
      o.throttle = -clamp(y, -1, 1); o.steer = -clamp(x, -1, 1); o.gun = !!(b & 1); o.fire = !!(b & 2); o.special = !!(b & 4); o.nitro = !!(b & 8); o.handbrake = !!(b & 16);
    } else if (m.bye) { p.conn = null; this.#leave(p); } // a late state must not call it back
    else if (p.on && KEYS.includes(m.k)) this.#cb.key?.(p.id, m.k);
    else if (p.on && ACTS.includes(m.a)) this.#cb.act?.(p.id, m.a);
  }
  #watch = () => { // four times a second: who went silent, who needs news or a sign of life
    const now = performance.now(), gap = now - this.#ticked; this.#ticked = now;
    for (const p of this.#phones.values()) {
      if (!p.on) continue; if (gap > 1500) p.seen += gap; // this page was the one asleep
      if (now - p.seen > 4000) this.#leave(p); else if (p.due || now - p.sent > 1000) this.#say(p);
    }
    if (!this.#ws || now - this.#pinged < 30000) return; if (this.#heard < this.#pinged) { this.#cut(); return this.#ring(); } // no answer to the last one
    this.#pinged = now; if (this.#ws.readyState === 1) this.#ws.send('ping');
  };
  #bye = () => { for (const p of this.#phones.values()) if (p.conn?.open) p.conn.send('{"bye":1}'); };
}
