// The files of the game are handed out before anything here runs (assets in wrangler.jsonc). This is the second way from a phone to the big screen. Where a Wi-Fi keeps the two apart, or a TV has no WebRTC, their words go through here.
// One room is one Durable Object: the socket of its screen and those of its phones. It keeps nothing and knows nobody. On the free plan it stops at the limit of the day, it cannot cost anything.
//   wss://…/room/CODE?token=…   the big screen (js/net.js)
//   wss://…/room/CODE?id=…      a phone (js/pad.js)
// The screen hears "=" (the room is yours, and empty), "+<id>" (a phone is here, maybe a newer page of one that was here before), "-<id>" (it has gone) and "<id>{…}" (what it says). It
// says "<id>{…}" to a phone, or "-<id>" to send it away. A phone says and hears plain {…}. When the screen goes or comes back, its phones have to call again. What the words mean is not
// looked at here, both ends check everything they get.
import { DurableObject } from 'cloudflare:workers';

const ROOM = /^\/room\/([CDFHJKMNPQRTVWXY34679]{6})$/, ID = /^[a-z0-9]{16}$/;
const PHONES = 12, WORDS = { phone: 60, screen: 240 }, LONG = 300; // phones in a room; words a second, more are dropped; signs in a word
const BAD = 4000, NEWER = 4001, AWAY = 4003, NONE = 4004, FLOOD = 4008, TAKEN = 4009, FULL = 4029; // why a socket is closed

export default {
  fetch(req, env) {
    const url = new URL(req.url), page = req.headers.get('Origin'), [, code] = ROOM.exec(url.pathname) || [];
    if (!code) return new Response('Not found\n', { status: 404 });
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket only\n', { status: 426 });
    if (page !== url.origin && !env.PAGES.split(' ').includes(page)) return new Response('Only for the game\n', { status: 403 });
    return env.ROOM.getByName(code).fetch(req);
  },
};

export class Room extends DurableObject {
  #said = new WeakMap();
  constructor(ctx, env) { super(ctx, env); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); } // a screen that waits stays connected while the room sleeps
  #open(tag) { return this.ctx.getWebSockets(tag).filter(w => w.readyState === 1); }

  fetch(req) {
    const q = new URL(req.url).searchParams, token = q.get('token'), id = q.get('id'), [client, ws] = Object.values(new WebSocketPair()), [screen] = this.#open('screen');
    const no = (code, why) => { ws.accept(); ws.close(code, why); }, take = (tags, who) => { this.ctx.acceptWebSocket(ws, tags); ws.serializeAttachment(who); }; // a browser only learns why if the socket was open
    if (token !== null) {
      if (!ID.test(token)) no(BAD, 'bad token'); else if (screen && screen.deserializeAttachment().token !== token) no(TAKEN, 'taken');
      else { screen?.close(NEWER, 'newer page'); this.#empty(); take(['screen'], { token }); ws.send('='); }
    } else if (!ID.test(id)) no(BAD, 'bad id'); else if (!screen) no(NONE, 'no such room');
    else {
      const old = this.#open(id); if (!old.length && this.#open('phone').length >= PHONES) no(FULL, 'full');
      else { for (const w of old) w.close(NEWER, 'newer page'); take(['phone', id], { id }); screen.send('+' + id); }
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  webSocketMessage(ws, m) {
    if (ws.readyState !== 1) return; const { id, token } = ws.deserializeAttachment(), most = WORDS[token ? 'screen' : 'phone'], now = Date.now();
    let s = this.#said.get(ws); if (!s || now - s.from > 1000) this.#said.set(ws, s = { from: now, n: 0 }); if (++s.n > most * 5) return ws.close(FLOOD, 'too much');
    if (s.n > most || typeof m !== 'string' || m.length > LONG) return; if (id) return this.#open('screen')[0]?.send(id + m);
    const away = m[0] === '-', to = away ? m.slice(1) : m.slice(0, 16), w = ID.test(to) && this.#open(to)[0]; if (w) away ? w.close(AWAY, 'sent away') : w.send(m.slice(16));
  }
  webSocketClose(ws) { try { ws.close(); } catch { /* closed already */ } this.#left(ws); }
  webSocketError(ws) { this.#left(ws); }
  #left(ws) {
    const { id } = ws.deserializeAttachment(), [screen] = this.#open('screen'); if (!id) { if (!screen) this.#empty(); } else if (!this.#open(id).length) screen?.send('-' + id);
  }
  #empty() { for (const w of this.#open('phone')) w.close(NONE, 'the screen has gone'); }
}
