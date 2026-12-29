// One player who has signed in invites another by Player ID. If a game is open there, it rings: the friend says yes, and both are in the same room (online.js). The other end is relay/players.js.
// The line is there only for players with an account. It says nothing while nobody calls.
import { account, onPlayer } from './player.js';
import { store } from './util.js';
import { ABC, RELAY } from './room.js';
import { t } from './i18n.js';

const TAG = new RegExp(`^[${ABC}]{8}$`), ROOM = new RegExp(`^[${ABC}]{6}$`), RING = 6e4, WAITS = [2, 5, 15, 60, 300], OUT = 4001, MATES = 6; // ms until nobody waits for an answer any longer; seconds between tries
export const nice = tag => tag.slice(0, 4) + '-' + tag.slice(4), tagIn = s => { const x = String(s).toUpperCase().replace(/[^A-Z0-9]/g, ''); return TAG.test(x) ? x : ''; }, isTag = x => typeof x === 'string' && TAG.test(x);
// The friends of the last battles, on this device only
export const mates = () => { const L = store.get('mates', []); return Array.isArray(L) ? L.filter(x => isTag(x) && x !== account()?.tag).slice(0, MATES) : []; };
export const met = tag => { if (isTag(tag) && tag !== account()?.tag) store.set('mates', [tag, ...mates().filter(x => x !== tag)].slice(0, MATES)); };

export class Calls {
  #ws = null; #tries = 0; #timer = 0; #beat = 0; #no = new Map();
  to = ''; is = ''; // who is invited, and what has become of it: calling, rings, no, late, away, none, self, slow, off
  constructor(G) { this.G = G; onPlayer(() => this.#dial()); addEventListener('online', () => this.#dial(true)); document.addEventListener('visibilitychange', () => { if (!document.hidden) this.#dial(true); }); this.#dial(); }
  get me() { const a = account(); return a && !a.out ? a.tag : ''; }

  // ---- the line
  #dial(now) {
    const me = this.me; if (this.#ws && this.#ws.me !== me) { const w = this.#ws; this.#ws = null; w.close(); this.#hang(); } if (!me || this.#ws || this.#timer && !now || navigator.onLine === false) return; clearTimeout(this.#timer); this.#timer = 0;
    const own = window.HOME && store.get('key', ''); let w; try { w = new WebSocket(RELAY + '/api/calls', own ? ['rg', own] : ['rg']); } catch { return; } this.#ws = w; w.me = me; // the iPhone app has no cookie, see account.js
    w.onopen = () => { clearInterval(this.#beat); this.#beat = setInterval(() => { if (w.readyState === 1) w.send('ping'); }, 45000); if (this.is === 'calling') this.#say({ to: this.to, ring: this.code }); };
    w.onmessage = e => { this.#tries = 0; if (e.data === 'pong') return; let d; try { d = JSON.parse(e.data); } catch { return; } this.#hear(d); };
    w.onclose = e => { if (this.#ws !== w) return; this.#ws = null; clearInterval(this.#beat); if (e.code === OUT) return; clearTimeout(this.#timer); this.#timer = setTimeout(() => { this.#timer = 0; this.#dial(); }, WAITS[Math.min(this.#tries++, WAITS.length - 1)] * 1000 * (1 + Math.random() / 2)); };
  }
  #say(d) { if (this.#ws?.readyState !== 1) return false; this.#ws.send(JSON.stringify(d)); return true; }
  #hear(d) {
    if (isTag(d.to) && d.to === this.to && this.is === 'calling' && typeof d.is === 'string') this.#set(d.is);
    else if (!isTag(d.from)) return; else if (d.from === this.to && d.no && this.is === 'rings') this.#set('no'); else if (d.from === this.to && d.yes) { met(d.from); this.#set(''); }
    else if (d.stop && d.from === this.from) this.#hang(); else if (ROOM.test(d.ring)) this.#ring(d.from, d.ring);
  }

  // ---- out
  call(tag, code) {
    if (this.is === 'rings' || this.is === 'calling') this.stop(); this.to = tag; this.code = code; this.#set('calling'); if (!this.#say({ to: tag, ring: code })) { this.#tries = 0; this.#dial(true); }
    clearTimeout(this.late); this.late = setTimeout(() => { if (this.is === 'calling') this.#set('off'); else this.late = setTimeout(() => { if (this.is === 'rings') { this.#say({ to: tag, stop: 1 }); this.#set('late'); } }, RING - 8000); }, 8000);
  }
  stop() { clearTimeout(this.late); if (this.to && (this.is === 'rings' || this.is === 'calling')) this.#say({ to: this.to, stop: 1 }); this.to = this.is = ''; } // the room is closed, or the friend is in it
  #set(is) { this.is = is; if (is !== 'calling' && is !== 'rings') clearTimeout(this.late); this.G.ui.online.sync(); }

  // ---- in. A fight that goes on is not disturbed by a question: a line of text tells about it, and the question comes with the pause or the end
  #ring(from, code) {
    const n = this.#no.get(from); if (n && (n.n > 2 || Date.now() - n.at < RING)) { this.#say({ to: from, no: 1 }); return; } // whoever has just been told no, or three times, is not heard
    if (this.from && this.from !== from) { this.#say({ to: from, no: 1 }); return; } const news = this.from !== from; this.from = from; this.code2 = code; this.until = Date.now() + RING; if (!news) return;
    const G = this.G; if (G.state === 'play') for (const v of G.views) v.hud.feed(t('call.feed', { id: nice(from) })); G.audio.play('lock'); clearInterval(this.asks); this.asks = setInterval(() => this.#ask(), 300); this.#ask();
  }
  #ask() {
    const G = this.G, ui = G.ui, from = this.from; if (!from) return; if (Date.now() > this.until) { this.#hang(); return; } if (ui.asked || !['title', 'garage', 'pause', 'end', 'result'].includes(G.state) || ui.screen === 'play') return;
    const cost = ui.screen === 'pause' ? 'ask.gone' : G.online?.both ? 'ask.other' : ''; ui.ask('call.h', t('call.text', { id: nice(from) }) + (cost ? ' ' + t(cost) : ''), 'net.join', () => { const c = this.code2; this.#say({ to: from, yes: 1 }); met(from); this.#hang(); G.toRoom(c); }, {}, 'call.not', () => { const n = this.#no.get(from)?.n || 0; this.#no.set(from, { n: n + 1, at: Date.now() }); this.#say({ to: from, no: 1 }); this.#hang(); }); ui.asked.call = true; const yes = document.getElementById('askYes'), B = [yes, document.querySelector('[data-a=askNo]')]; B.forEach((b, i) => b.classList.toggle('go', !i)); if (!cost) yes.focus({ preventScroll: true }); // here the yes is the big button, unless it costs a fight it is chosen as well
  }
  #hang() { clearInterval(this.asks); this.from = ''; if (this.G.ui.asked?.call) this.G.ui.unask(); }
}
