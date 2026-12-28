// The way between two players in two places. Both call our own server first (relay/worker.js): one opens a room there and gets a code, the friend comes in with it. They can talk at once, through the
// server, and look for a straight way to each other meanwhile (WebRTC). That one is faster and costs the server nothing, so it is taken as soon as it is open, and the server is what is left when it breaks.
//   send(m)     a message that has to arrive, in this order, whatever happens to the ways: it is said again until the other one has it
//   cast(bytes) news that is soon old: whatever gets lost is not missed
import { ABC, ICE, RELAY } from './room.js';

export const NET = 2; // one more for every change of what the two devices say to each other, and of the arena: things in it are named by their number. The apps are older than the site now and then, and then the players have to hear about it
const WAITS = [.5, 1, 2, 4, 8], AGAIN = [16, 30, 60], SILENT = 3500, GONE = 300000, LONG = 20000, KEEP = 600000; // seconds between tries to reach the server, and the friend directly; ms without a sign of life until the friend is lost, and until nobody waits any longer; how long a room can be found again
const NEWER = 4001, NONE = 4004, TAKEN = 4009, FULL = 4029; // why the server hangs up, see relay/worker.js
const pick = (set, n) => [...crypto.getRandomValues(new Uint32Array(n))].map(v => set[v % set.length]).join(''), word = n => pick('abcdefghijklmnopqrstuvwxyz0123456789', n);
const box = (k, ok, make) => { try { const v = JSON.parse(sessionStorage.getItem(k)); if (ok(v)) return v; } catch { /* none yet, or storage is off */ } const v = make(); try { sessionStorage.setItem(k, JSON.stringify(v)); } catch { /* as above */ } return v; }; // they outlive a reload of the page
const BACK = 'ironmirage.back', SEAT = { true: 'ironmirage.duel', false: 'ironmirage.guest' };
// The last room, for the player whose page was closed in the middle of it: a phone that is short of memory does that without asking. Nobody who has left through the menu comes back this way
export function lastRoom() { try { const v = JSON.parse(localStorage.getItem(BACK)); return v && isCode(v.code) && /^[a-z0-9]{16}$/.test(v.key) && Math.abs(Date.now() - v.at) < KEEP ? v : null; } catch { return null; } }
export function takeSeat() { const v = lastRoom(); if (!v) return null; try { sessionStorage.setItem(SEAT[v.host], JSON.stringify(v.host ? { code: v.code, token: v.key } : v.key)); } catch { /* storage is off: a new seat in the same room */ } return v.host ? '' : v.code; } // what game.js has to open
const forget = k => { try { sessionStorage.removeItem(k); } catch { /* as above */ } };
export const isCode = c => typeof c === 'string' && c.length === 6 && [...c].every(x => ABC.includes(x));

export class Link {
  state = 'calling'; // the server is called; 'alone': the room is open and nobody else is there; 'open'; 'lost': the friend was here and is silent; 'over'
  why = ''; // it is over, or the host is alone: 'none' there is no such room, 'full', 'old' another version of the game, 'left', 'gone'
  rtt = .1; // seconds to the other one and back
  #id; #cb; #ws = null; #up = false; #dials = 0; #timer = 0; #tick; #ticked = performance.now(); #pinged = 0; #asked = 0; #heard = 0; #born = performance.now(); #met = false;
  #kept = 0; #old = false; #me = word(6); #peer = ''; #sent = 0; #got = 0; #out = []; #early = new Map(); #owe = false; #due = 0; #said = 0;
  #pc = null; #sure = null; #quick = null; #try = 0; #tries = 0; #next = 0; #open = 0; #near = 0;

  // cb = { state(), hear(m), feel(bytes) }; without a code it opens a room of its own
  constructor(cb, code) {
    this.#cb = cb; this.host = !code; const mine = this.host && box('ironmirage.duel', v => isCode(v.code) && /^[a-z0-9]{16}$/.test(v.token), () => ({ code: pick(ABC, 6), token: word(16) }));
    this.code = mine ? mine.code : code; this.key = mine ? 'token=' + mine.token : 'id=' + box('ironmirage.guest', v => /^[a-z0-9]{16}$/.test(v), () => word(16));
    this.#old = !this.host && lastRoom()?.code === code; this.#id = mine ? mine.token : this.key.slice(3); this.#tick = setInterval(this.#watch, 250); addEventListener('online', this.#dial); addEventListener('pagehide', this.#bye); this.#dial();
  }
  get direct() { return this.#sure?.readyState === 'open' && this.#quick?.readyState === 'open'; }
  close() { if (this.#tick) { this.#bye(); this.#end(true); } else this.#keep(false); }
  #keep(on = true) { try { if (on) localStorage.setItem(BACK, JSON.stringify({ code: this.code, host: this.host, key: this.#id, at: Date.now() })); else if (lastRoom()?.code === this.code) localStorage.removeItem(BACK); } catch { /* as above */ } }
  again() { const w = this.#ws; if (!this.#tick) return; if (w && (!this.#up || performance.now() - this.#near > 2000)) { w.onclose = null; w.close(); this.#ws = null; this.#up = false; } this.#dials = 0; this.#tries = 0; this.#next = 0; if (this.#ws) this.#hi(); else this.#dial(); } // the player does not want to wait for the next try

  // ---- what the game says ----
  send(m) { this.#out.push([++this.#sent, m]); this.#soon(); }
  #soon() { if (this.#due) return; const w = this.direct ? 0 : this.#said + 45 - performance.now(); this.#due = 1; const go = () => { this.#due = 0; this.#push(this.#fresh); }; if (w > 0) setTimeout(go, w); else queueMicrotask(go); } // what happens in one picture goes together; the server counts words
  #fresh = 0; // up to here everything has been said once
  #push(from) { // everything after this number
    if (!this.#peer) return; const L = this.#out.filter(([n]) => n > from); for (let i = 0; i < L.length; i += 40) this.#say({ n: L[i][0], L: L.slice(i, i + 40).map(x => x[1]) }); if (L.length) { this.#fresh = L[L.length - 1][0]; this.#asked = performance.now(); }
  }
  cast(b) { const q = this.#quick, w = this.#ws; try { if (this.direct) { if (q.bufferedAmount < 65536) q.send(b); } else if (this.#up && w.readyState === 1 && w.bufferedAmount < 32768) w.send(b); } catch { /* closed this very moment */ } }
  #say(f, way) { // every word carries who says it, to whom, and how much has arrived
    const s = JSON.stringify({ i: this.#me, o: this.#peer, a: this.#got, ...f }), w = this.#ws; this.#owe = false; this.#said = performance.now();
    try { if (way ? way === this.#sure : this.direct) this.#sure.send(s); else if (this.#up && w.readyState === 1) w.send(s); } catch { /* as above: it is said again */ }
  }
  #hi(way) { this.#say({ hi: 1, v: NET }, way); }

  // ---- what comes in ----
  #post(d) {
    if (typeof d !== 'string') { if (this.#peer && d.byteLength < 4096) { this.#heard = performance.now(); this.#cb.feel(d); } return; } if (d.length > LONG) return; let f; try { f = JSON.parse(d); } catch { return; } if (!f || typeof f.i !== 'string' || f.i.length !== 6) return;
    if (f.bye) { if (f.i !== this.#peer) return; if (f.bye === 2) { if (this.state === 'open') this.#set('lost'); } else this.#left('left'); return; }
    if (f.i !== this.#peer) { // a page that was not here before: it knows nothing of what was said
      if (!f.hi) return; if (f.v !== NET) { this.#hi(); this.#left('old'); return; }
      if (this.#peer) { this.#out = []; this.#sent = 0; } this.#peer = f.i; this.#got = this.#fresh = 0; this.#early.clear(); this.#cut(); this.#tries = 0; this.#next = 0; this.fresh = (this.fresh || 0) + 1; if (this.state === 'open') this.state = 'lost';
    }
    this.#heard = performance.now(); this.#met = true; if (f.o !== this.#me) { if (f.hi) { this.#hi(); this.#push(0); } return; } if (f.hi) this.#push(0);
    if (this.state !== 'open') this.#set('open'); if (f.t) this.#say({ e: f.t }); if (f.e) { const r = (performance.now() - f.e) / 1000; if (r >= 0 && r < 5) this.rtt += (r - this.rtt) * (r < this.rtt ? .4 : .12); }
    if (f.a >= 0) { let k = 0; while (k < this.#out.length && this.#out[k][0] <= f.a) k++; if (k) this.#out.splice(0, k); } if (f.r) this.#signal(f.r);
    if (!Array.isArray(f.L) || !(f.n > 0)) return; this.#owe = true; f.L.forEach((m, i) => { const n = f.n + i; if (n > this.#got && n < this.#got + 2000 && m && typeof m === 'object') this.#early.set(n, m); });
    for (let m; (m = this.#early.get(this.#got + 1)); ) { this.#early.delete(++this.#got); this.#cb.hear(m); if (!this.#tick) return; }
  }
  #set(s, why = '') { if (this.state === s && this.why === why) return; this.state = s; this.why = why; this.#cb.state(); }
  #left(why) { this.#cut(); this.#peer = ''; this.#met = false; this.#out = []; this.#sent = this.#fresh = this.#got = 0; this.#early.clear(); if (this.host) this.#set('alone', why); else { this.#end(why !== 'gone'); this.#set('over', why); } } // the room of a host stays open
  #end(done) { if (done) this.#keep(false); clearInterval(this.#tick); this.#tick = 0; clearTimeout(this.#timer); removeEventListener('online', this.#dial); removeEventListener('pagehide', this.#bye); const w = this.#ws, pc = this.#pc; this.#ws = this.#pc = this.#sure = this.#quick = null; this.#up = false; setTimeout(() => { w?.close(); pc?.close(); }, 300); if (this.host) forget('ironmirage.duel'); } // the goodbye has to get out first
  #bye = e => { if (!this.#peer) return; const bye = e?.type === 'pagehide' ? 2 : 1; this.#say({ bye }); if (this.direct) this.#say({ bye }, this.#ws); }; // 2: the page is gone, the player may be back

  // ---- the server ----
  #dial = () => {
    if (this.#ws || !this.#tick) return; clearTimeout(this.#timer); const ws = this.#ws = new WebSocket(`${RELAY}/duel/${this.code}?${this.key}`); ws.binaryType = 'arraybuffer'; this.#pinged = this.#near = performance.now();
    ws.onmessage = e => { if (ws !== this.#ws) return; const d = e.data; this.#near = performance.now(); if (d === 'pong') return; if (d === '=') return this.#in(); if (d[0] === '+') return this.#hi(); if (d[0] === '-') { if (!this.direct && this.state === 'open') this.#set('lost'); return; } this.#post(d); };
    ws.onclose = e => { if (ws === this.#ws) this.#off(e.code); };
  };
  #in() { this.#up = true; this.#dials = 0; if (!this.host) this.#hi(); else if (this.state === 'calling') this.#set('alone'); }
  #off(code) {
    this.#ws = null; this.#up = false; if (!this.#tick) return; const end = why => { this.#end(why !== 'newer'); this.#set('over', why); };
    if (code === FULL) return end('full'); if (code === NEWER) return end('newer'); // the same player in another tab
    if (code === TAKEN) { forget('ironmirage.duel'); return end('none'); }
    this.away = code === NONE; if (this.away && !this.#met && this.#dials > (this.#old ? 9 : 2)) return end('none'); // the host may be on the way back from a reload, and for whoever was here before it is worth a longer wait
    if (!this.direct && this.state === 'open') this.#set('lost'); clearTimeout(this.#timer); this.#timer = setTimeout(this.#dial, 1000 * WAITS[Math.min(this.#dials++, WAITS.length - 1)]);
    if (!this.#met && this.state === 'calling' && this.#dials === 4) this.#cb.state(); // it takes long: the page may say so
  }
  get slow() { return this.state === 'calling' && this.#dials > 3 && !this.away; }

  // ---- the straight way: the guest asks, the host answers ----
  #ask() {
    this.#next = performance.now() + 1000 * AGAIN[Math.min(this.#tries++, AGAIN.length - 1)]; const pc = this.#make(++this.#try); if (!pc) { this.#next = Infinity; return; }
    pc.createOffer().then(d => pc.setLocalDescription(d)).then(() => this.#say({ r: { k: this.#try, d: { type: 'offer', sdp: pc.localDescription.sdp } } }, this.#ws)).catch(e => console.warn('link:', e?.message));
  }
  #make(k) {
    this.#cut(); if (!window.RTCPeerConnection) return null; let pc; try { pc = new RTCPeerConnection(ICE); } catch { return null; } this.#pc = pc; this.#try = k; this.#open = performance.now(); pc.waits = [];
    this.#sure = pc.createDataChannel('sure', { negotiated: true, id: 0 }); this.#quick = pc.createDataChannel('quick', { negotiated: true, id: 1, ordered: false, maxRetransmits: 0 }); this.#quick.binaryType = 'arraybuffer';
    for (const c of [this.#sure, this.#quick]) { c.onmessage = e => { if (pc === this.#pc) this.#post(e.data); }; c.onopen = () => { if (pc === this.#pc && this.direct) { this.#tries = 0; this.#hi(this.#sure); this.#cb.state(); } }; c.onclose = () => { if (pc === this.#pc) this.#cut(true); }; }
    pc.onicecandidate = e => { if (pc === this.#pc && e.candidate) this.#say({ r: { k, c: e.candidate.toJSON() } }, this.#ws); }; pc.onconnectionstatechange = () => { if (pc === this.#pc && pc.connectionState === 'failed') this.#cut(true); }; return pc;
  }
  #signal({ k, d, c }) {
    const fail = e => console.warn('link:', e?.message); if (!Number.isInteger(k)) return;
    if (d && d.type === (this.host ? 'offer' : 'answer') && typeof d.sdp === 'string') {
      const pc = this.host ? this.#make(k) : k === this.#try ? this.#pc : null; if (!pc) return; let p = pc.setRemoteDescription({ type: d.type, sdp: d.sdp }); if (this.host) p = p.then(() => pc.createAnswer()).then(a => pc.setLocalDescription(a)).then(() => this.#say({ r: { k, d: { type: 'answer', sdp: pc.localDescription.sdp } } }, this.#ws));
      p.then(() => { for (const x of pc.waits.splice(0)) pc.addIceCandidate(x).catch(fail); pc.ready = true; }).catch(fail);
    } else if (c && k === this.#try && this.#pc) { const pc = this.#pc; if (pc.ready) pc.addIceCandidate(c).catch(fail); else if (pc.waits.length < 60) pc.waits.push(c); }
  }
  #cut(tell) { const pc = this.#pc; if (!pc) return; this.#pc = this.#sure = this.#quick = null; pc.close(); if (tell) { this.#push(0); this.#cb.state(); } } // whatever was on its way there is said once more on the other one

  // ---- four times a second ----
  #watch = () => {
    const now = performance.now(), gap = now - this.#ticked; this.#ticked = now; if (now - this.#kept > 5000 && (this.host || this.#met)) { this.#kept = now; this.#keep(); } if (gap > 1500) { this.#heard += gap; this.#near += gap; } // this page was the one asleep
    if (this.#ws && now - this.#pinged > 25000) { if (this.#near < this.#pinged) { const w = this.#ws; w.onclose = null; w.close(); this.#off(0); } else { this.#pinged = now; if (this.#up) this.#ws.send('ping'); } }
    if (!this.#peer) return; const quiet = now - this.#heard;
    if (quiet > SILENT && this.#pc?.ready) this.#cut(true); if (quiet > SILENT && this.state === 'open') this.#set('lost'); if (quiet > GONE) return this.#left('gone');
    if (this.#up && !this.host && !this.direct && this.state === 'open' && now > this.#next) this.#ask(); if (this.#pc && !this.direct && now - this.#open > 15000) this.#cut();
    const old = this.#out.length && now - this.#asked > 500 + this.rtt * 1500; if (old) this.#push(0); else if (now - (this.#beat || 0) > 1000) { this.#beat = now; this.#say({ t: now }); } else if (this.#owe) this.#say({});
  };
  #beat = 0;
}
