// The big screen's side of the phone controllers. The room is a PeerJS id made from a six character code; every phone (pad.html, pad.js) opens one
// WebRTC data channel to it, the PeerJS server only introduces the two. Whatever comes in is dropped unless it is a known word or a sane number.
import { encode } from '../vendor/uqr.js';

const ROOM = 'iron-mirage-', ABC = 'CDFHJKMNPQRTVWXY34679', PROTO = 1; // the same three in pad.js; no look-alikes and no vowels, so no words either
const ICE = { iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }] }; // also in pad.js. They tell a device its public address; the relays that PeerJS names by itself no longer exist
const KEYS = ['up', 'down', 'left', 'right', 'ok', 'back'], ACTS = ['swap', 'pause', 'camera', 'reset'], TOLD = ['ui', 'n', 'lang', 'car', 'hp'];
const WAITS = [1, 2, 4, 8, 15, 30], PHONES = 12; // seconds between tries to reach the server; phones remembered at most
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
// qr() may be new ones when it says 'open'. 'none': this browser has no WebRTC. join() comes again whenever a phone is back, with or without a leave() before it. seat() asks who plays.
export class PhoneHost {
  state = 'opening';
  calls = 0; apart = false; // phones that have called and are on their way in; one of them does not get through. state() tells about these as well
  #cb; #room = saved(); #peer = null; #tries = 0; #timer = 0; #seq = 0; #phones = new Map(); #none = {}; #tick; #ticked = performance.now(); #done = false; #since = 0; #spent = 0;

  constructor(cb) {
    this.#cb = cb; this.#tick = setInterval(this.#watch, 250);
    addEventListener('online', this.#dial); addEventListener('pagehide', this.#bye); this.#dial();
  }
  get code() { return this.#room.code; }
  get link() { return new URL('pad.html#' + this.code, document.baseURI).href; }
  qr() {
    const { size: n, data: d } = encode(this.link, { ecc: 'M', border: 4 }); let p = '';
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (d[y][x]) { let w = 1; while (d[y][x + w]) w++; p += `M${x} ${y}h${w}v1h-${w}z`; x += w; }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges" aria-hidden="true"><path fill="#fff6dd" d="M0 0h${n}v${n}H0z"/><path fill="#10181a" d="${p}"/></svg>`;
  }
  get met() { return this.#phones.size > 0; } // somebody has been here and may come back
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
    if (this.#done) return; this.#bye(); this.#done = true; clearInterval(this.#tick); clearTimeout(this.#timer); removeEventListener('online', this.#dial); removeEventListener('pagehide', this.#bye);
    for (const q of this.#phones.values()) { q.on = false; q.conn = null; rest(q.out); } // whatever is still on its way comes too late
    const p = this.#peer; p?.disconnect(); freed = performance.now(); setTimeout(() => p?.destroy(), 300); // the goodbye has to get out first
  }

  // ---- the server ----
  #set(s) { if (s === this.state || this.#done) return; this.state = s; this.#cb.state?.(s); }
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
    p.on('error', e => { if (e.type !== 'unavailable-id' || p !== this.#peer) return; this.#room = fresh(); this.#peer = null; this.#later(); }); // somebody has that code; phones that are linked stay linked
    p.on('disconnected', () => { if (p === this.#peer) this.#fail(); });
    p.on('connection', c => this.#meet(c));
  };
  #fail() { if (this.#done) return; this.#set(this.state === 'open' ? 'opening' : 'blocked'); this.#later(); }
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
    const { id } = c.metadata; let p = null, on = true; const end = () => { if (on) { on = false; this.calls--; } }, slow = setTimeout(() => { this.apart = true; this.#news(); }, 6000);
    setTimeout(() => { if (p) return; end(); c.close(); this.#news(); }, 15000); this.calls++; this.#news(); // one that never gets through must not keep a place
    c.on('open', () => {
      clearTimeout(slow); end(); this.apart = false;
      if (this.#done) return c.close(); p = this.#phones.get(id); if (!p) { this.#forget(); this.#phones.set(id, p = { id, conn: null, on: false, seq: 0, seen: 0, from: 0, got: 0, sent: 0, due: false, buzz: 0, ms: 0, told: {}, out: rest({}) }); }
      const old = p.conn; p.conn = c; p.seq = -1; if (old?.open) { old.send('{"off":1}'); setTimeout(() => old.close(), 300); } // the same phone, a newer page
      this.#join(p);
    });
    c.on('data', d => { if (p?.conn === c) this.#hear(p, d); });
    c.on('close', () => { if (p?.conn === c) { p.conn = null; this.#leave(p); } });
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
  };
  #bye = () => { for (const p of this.#phones.values()) if (p.conn?.open) p.conn.send('{"bye":1}'); };
}
