// Players who have signed in with Google, and what they have won and bought. All of it is in the storage of one Durable Object of this Worker: there is no database to set up. docs/PLAYER.md says
// what the record of a player looks like and which promises it keeps. Of Google only the number of the account is kept: no name, no mail address.
import { DurableObject } from 'cloudflare:workers';
import { BOLTS, CARS, COATS, STATS, held, prize, swapPrice, swaps, waveSize } from '../js/config.js';
import { receipt } from './play.js';

const DAY = 864e5, KEEP = 180 * DAY, WAIT = 10 * 6e4; // a sign-in lasts half a year after the last visit; the way through Google may take ten minutes
const SINCE = Date.UTC(2026, 11, 27), DAILY = 4000, BEFORE = 7; // the first Bolts there were; what nobody wins in a day, taken over all days of the account, and how many such days a guest may bring along
const LETTERS = 'CDFHJKMNPQRTVWXY34679', UID = /^[\w-]{8,40}$/, MOST = 500, PAGE = 1000, CALLS = 40; // entries in one call, in one answer; calls of one player in a minute
const TAG = new RegExp(`^[${LETTERS}]{8}$`), ROOM = new RegExp(`^[${LETTERS}]{6}$`), RINGS = 12, LINES = 6, WORDS = 60, OUT = 4001, FLOOD = 4008; // invitations of one player in a minute; open games of one player; words of one game in a minute; why a line is cut
const own = (car, k) => CARS.some(c => c.id === car && c.special === k);

const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''), random = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const digest = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))); // keys are kept only like this: who reads the storage cannot sign in with it
const letters = n => { let s = ''; while (s.length < n) for (const x of crypto.getRandomValues(new Uint8Array(n))) if (x < 252 && s.length < n) s += LETTERS[x % 21]; return s; };

// The tables only grow, like the record on the devices: a new version adds a step at the end and never touches the ones before.
const STEPS = [`
  CREATE TABLE account (id INTEGER PRIMARY KEY AUTOINCREMENT, google TEXT NOT NULL UNIQUE, tag TEXT NOT NULL UNIQUE, created INTEGER NOT NULL, seen INTEGER NOT NULL, top INTEGER NOT NULL DEFAULT 0, wins INTEGER NOT NULL DEFAULT 0, bolts INTEGER NOT NULL DEFAULT 0);
  CREATE TABLE session (key TEXT PRIMARY KEY, account INTEGER NOT NULL, seen INTEGER NOT NULL) WITHOUT ROWID;
  CREATE TABLE player (id TEXT PRIMARY KEY, account INTEGER NOT NULL, created INTEGER NOT NULL) WITHOUT ROWID;
  CREATE TABLE ledger (account INTEGER NOT NULL, n INTEGER NOT NULL, id TEXT NOT NULL, player TEXT NOT NULL, at INTEGER NOT NULL, received INTEGER NOT NULL, kind TEXT NOT NULL, bolts INTEGER NOT NULL, item TEXT, battle TEXT, PRIMARY KEY (account, n)) WITHOUT ROWID;
  CREATE UNIQUE INDEX entry ON ledger (account, id);
  CREATE UNIQUE INDEX thing ON ledger (account, item) WHERE item IS NOT NULL;
  CREATE TABLE special (account INTEGER NOT NULL, car TEXT NOT NULL, special TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (account, car)) WITHOUT ROWID;
  CREATE TABLE door (id TEXT PRIMARY KEY, key TEXT NOT NULL UNIQUE, kind TEXT NOT NULL, number TEXT NOT NULL, code TEXT, account INTEGER, guess INTEGER, pass TEXT, until INTEGER NOT NULL) WITHOUT ROWID;
  CREATE INDEX session_old ON session (seen); CREATE INDEX session_of ON session (account); CREATE INDEX player_of ON player (account); CREATE INDEX door_old ON door (until);`, `
  CREATE TABLE purchase (token TEXT PRIMARY KEY, account INTEGER NOT NULL, pack TEXT NOT NULL, bought INTEGER NOT NULL, received INTEGER NOT NULL) WITHOUT ROWID;
  CREATE INDEX purchase_of ON purchase (account);`, `
  ALTER TABLE account ADD COLUMN won INTEGER NOT NULL DEFAULT 0;
  UPDATE account SET won = COALESCE((SELECT SUM(bolts) FROM ledger WHERE ledger.account = account.id AND kind = 'win'), 0);`];
// purchase: what Google Play has sold. A pack is good for one account, until that is deleted. Bolts are paid out once: of them the mark of the receipt stays, without the account (0). won: all Bolts that came from wins

export class Players extends DurableObject {
  #calls = new Map();
  constructor(ctx, env) {
    super(ctx, env); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); this.sql = ctx.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS version (v INTEGER NOT NULL)');
    const v = this.#one('SELECT MAX(v) AS v FROM version')?.v || 0; for (let i = v; i < STEPS.length; i++) ctx.storage.transactionSync(() => { this.sql.exec(STEPS[i]); this.sql.exec('INSERT INTO version VALUES (?)', i + 1); });
  }
  #all(q, ...a) { return this.sql.exec(q, ...a).toArray(); }
  #one(q, ...a) { return this.#all(q, ...a)[0]; }
  #busy(who, most = CALLS) { const m = Math.floor(Date.now() / 6e4), c = this.#calls.get(who); if (c?.m !== m) { if (this.#calls.size > 5000) this.#calls.clear(); this.#calls.set(who, { m, n: 1 }); return false; } return ++c.n > most; }

  // ---- a door: an app or a television cannot show Google's page itself. It asks for a door, sends a browser through it, and comes back for the key it was given
  async open(kind, from) {
    if (this.#busy('open ' + from, 20)) return null; const now = Date.now(), key = random(32), id = letters(10), number = String(crypto.getRandomValues(new Uint32Array(1))[0] % 9000 + 1000), hash = await digest(key);
    this.sql.exec('DELETE FROM door WHERE until < ?', now); this.sql.exec('INSERT INTO door (id, key, kind, number, until) VALUES (?, ?, ?, ?, ?)', id, hash, kind, number, now + WAIT); return { id, key, number };
  }
  door(id) { return !!this.#one('SELECT 1 FROM door WHERE id = ? AND account IS NULL AND until > ?', String(id), Date.now()); }
  // Google has said who stands at the door. The browser that was sent there gets no session of its own: the next one who uses it has to say again who they are.
  // An app gets a code through its own link on the same phone and needs it beside its key. So nobody gets into an account by sending somebody else a door of theirs.
  // For a television the browser gets a pass for the question whether that is the right screen.
  async arrive(id, google) {
    const code = random(16), hash = await digest(code), a = this.#account(google), d = this.#one('SELECT kind FROM door WHERE id = ? AND account IS NULL AND until > ?', String(id), Date.now()); if (!d) return null;
    if (d.kind === 'app') this.sql.exec('UPDATE door SET account = ?, code = ? WHERE id = ?', a, hash, String(id)); else this.sql.exec('UPDATE door SET guess = ?, pass = ? WHERE id = ?', a, hash, String(id)); return { kind: d.kind, code };
  }
  async #passed(id, pass) { const hash = await digest(String(pass)); return this.#one('SELECT d.id, d.number, d.guess, a.tag FROM door d JOIN account a ON a.id = d.guess WHERE d.id = ? AND d.pass = ? AND d.account IS NULL AND d.until > ?', String(id), hash, Date.now()); }
  async look(id, pass) { const d = await this.#passed(id, pass); return d ? { number: d.number, tag: d.tag } : null; }
  async confirm(id, pass) { const d = await this.#passed(id, pass); if (d) this.sql.exec('UPDATE door SET account = guess, pass = NULL WHERE id = ?', d.id); return !!d; }
  async claim(key, code) {
    if (typeof key !== 'string' || key.length !== 64) return { gone: true }; const hash = await digest(key), ch = await digest(String(code)), d = this.#one('SELECT * FROM door WHERE key = ? AND until > ?', hash, Date.now()); if (!d) return { gone: true };
    if (d.account === null) return { wait: true }; if (d.kind === 'app' && d.code !== ch) return { wait: true };
    this.sql.exec('DELETE FROM door WHERE id = ?', d.id); return this.#start(d.account);
  }

  // ---- who is it
  #account(google) {
    const now = Date.now(), a = this.#one('SELECT id FROM account WHERE google = ?', google); if (a) return a.id;
    let tag; do tag = letters(8); while (this.#one('SELECT 1 FROM account WHERE tag = ?', tag)); this.sql.exec('INSERT INTO account (google, tag, created, seen) VALUES (?, ?, ?, ?)', google, tag, now, now); return this.#one('SELECT id FROM account WHERE google = ?', google).id;
  }
  signIn(google) { return this.#start(this.#account(google)); }
  async #start(account) {
    const key = random(32), now = Date.now(), hash = await digest(key), a = this.#one('SELECT tag FROM account WHERE id = ?', account); if (!a) return { gone: true };
    this.sql.exec('DELETE FROM session WHERE seen < ?', now - KEEP); this.sql.exec('INSERT INTO session VALUES (?, ?, ?)', hash, account, now); return { key, tag: a.tag };
  }
  async #session(key) {
    if (typeof key !== 'string' || key.length !== 64) return null; const hash = await digest(key), now = Date.now(), s = this.#one('SELECT s.account, s.seen, a.tag FROM session s JOIN account a ON a.id = s.account WHERE s.key = ? AND s.seen > ?', hash, now - KEEP); if (!s) return null;
    const fresh = now - s.seen > DAY; if (fresh) { this.sql.exec('UPDATE session SET seen = ? WHERE key = ?', now, hash); this.sql.exec('UPDATE account SET seen = ? WHERE id = ?', now, s.account); } return { ...s, hash, fresh }; // one write a day is enough
  }
  async who(key) { const s = await this.#session(key); return s ? { tag: s.tag, fresh: s.fresh } : null; }
  async out(key) { const s = await this.#session(key); if (s) { this.sql.exec('DELETE FROM session WHERE key = ?', s.hash); this.#cut(s.tag, s.hash); } return true; }
  async remove(key) {
    const s = await this.#session(key); if (!s) return false;
    this.ctx.storage.transactionSync(() => { this.sql.exec("UPDATE purchase SET account = 0 WHERE account = ? AND pack LIKE 'bolts_%'", s.account); for (const t of ['session', 'player', 'ledger', 'special', 'door', 'purchase']) this.sql.exec(`DELETE FROM ${t} WHERE account = ?`, s.account); this.sql.exec('DELETE FROM account WHERE id = ?', s.account); }); this.#cut(s.tag); return true;
  }

  // ---- one player invites another by Player ID (js/calls.js). Every open game of somebody who has signed in keeps a line here; while nobody says anything the object sleeps and costs nothing.
  // Nothing of it is stored. A game says { to, ring: CODE of the room }, { to, stop }, { to, yes } or { to, no }, and hears the same with from instead of to; the answer to a ring is { to, is }
  async fetch(req) {
    const s = await this.#session(req.headers.get('X-Key')), [client, ws] = Object.values(new WebSocketPair());
    if (!s) { ws.accept(); ws.close(OUT, 'signed out'); } else { const L = this.#lines(s.tag); for (const w of L.slice(0, Math.max(0, L.length - LINES + 1))) w.close(1000, 'too many'); this.ctx.acceptWebSocket(ws, [s.tag]); ws.serializeAttachment({ tag: s.tag, hash: s.hash }); }
    return new Response(null, { status: 101, webSocket: client });
  }
  #lines(tag) { return this.ctx.getWebSockets(tag).filter(w => w.readyState === 1); }
  #cut(tag, hash) { for (const w of this.#lines(tag)) if (!hash || w.deserializeAttachment().hash === hash) w.close(OUT, 'signed out'); }
  webSocketMessage(ws, m) {
    const { tag, hash } = ws.deserializeAttachment(); if (this.#busy('line ' + hash, WORDS)) return ws.close(FLOOD, 'too much'); let d; try { d = typeof m === 'string' && m.length < 200 && JSON.parse(m); } catch { return; }
    const to = d?.to; if (typeof to !== 'string' || !TAG.test(to)) return; const L = this.#lines(to), tell = (W, o) => { for (const w of W) if (w !== ws) w.send(JSON.stringify(o)); };
    if (d.ring) {
      if (!ROOM.test(d.ring)) return; const is = to === tag ? 'self' : this.#busy('ring ' + tag, RINGS) ? 'slow' : L.length ? 'rings' : this.#one('SELECT 1 FROM account WHERE tag = ?', to) ? 'away' : 'none';
      if (is === 'rings') tell(L, { from: tag, ring: d.ring }); ws.send(JSON.stringify({ to, is }));
    } else for (const k of ['stop', 'yes', 'no']) if (d[k]) { if (to !== tag) tell(L, { from: tag, [k]: 1 }); if (k !== 'stop') tell(this.#lines(tag), { from: to, stop: 1 }); return; } // answered on one device: the others stop ringing
  }
  webSocketClose(ws) { try { ws.close(); } catch { /* closed already */ } }

  // ---- the device sends what the server has not confirmed, and hears what it does not know yet. The same entry may come twice and counts once
  async sync(key, d) {
    const s = await this.#session(key); if (!s) return { out: true }; if (this.#busy(s.account)) return { slow: true };
    if (d?.tag !== s.tag) return { other: true }; // the record of one account with the key of another
    const id = d.player?.id, list = d.ledger; if (!uid(id) || !Array.isArray(list) || list.length > MOST) return { bad: true };
    const sold = new Map(); for (const e of list.filter(e => e?.kind === 'pack' || e?.kind === 'paid').slice(0, 20)) { const p = await receipt(this.env.PLAY_KEY, e.proof); sold.set(e, p && { ...p, token: await digest(p.token) }); } // nothing may wait inside of what follows
    return this.ctx.storage.transactionSync(() => {
      const now = Date.now(), A = s.account, a = this.#one('SELECT created, top, wins, won, bolts FROM account WHERE id = ?', A), refused = [], spent = []; if (!a) return { out: true }; // deleted this very moment
      const was = a.top; this.sql.exec('INSERT OR IGNORE INTO player VALUES (?, ?, ?)', id, A, when(d.player.created, now));
      for (const e of list) {
        if (!uid(e?.id)) continue; const money = e.kind === 'pack' || e.kind === 'paid', p = sold.get(e); if (money && p === undefined) continue; /* too many at once: the next call */ if (this.#one('SELECT 1 FROM ledger WHERE account = ? AND id = ?', A, e.id)) continue; const at = when(e.at, now), r = e.kind === 'win' ? this.#win(a, e, now) : e.kind === 'wave' ? this.#wave(a, e, now) : e.kind === 'buy' ? this.#buy(A, a, e, now) : e.kind === 'pack' ? this.#pack(A, p, now) : e.kind === 'paid' ? this.#sale(A, p, now) : null;
        if (r) { a.bolts += r.bolts; if (e.kind === 'win') a.wins++; if (e.kind === 'win' || e.kind === 'wave') a.won += r.bolts; } // these sums are kept, so that nothing ever has to go through the whole list
        if (r) this.sql.exec('INSERT INTO ledger VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', A, ++a.top, e.id, id, at, now, e.kind, r.bolts, r.item ?? null, r.battle ?? null); else { refused.push(e.id); if (p && this.#one('SELECT 1 FROM purchase WHERE token = ?', p.token)) spent.push(e.id); } // spent: that receipt has been paid out to somebody, so Google Play may sell the same thing again
      }
      for (const [car, x] of Object.entries(d.specials || {}).slice(0, 50)) if (CARS.some(c => c.id === car) && (own(car, x?.special) || swaps.includes(x?.special) && this.#has(A, `special:${car}:${x.special}`)))
        this.sql.exec('INSERT INTO special VALUES (?, ?, ?, ?) ON CONFLICT (account, car) DO UPDATE SET special = excluded.special, at = excluded.at WHERE excluded.at > special.at', A, car, x.special, when(x.at, now));
      if (a.top > was) this.sql.exec('UPDATE account SET top = ?, wins = ?, won = ?, bolts = ? WHERE id = ?', a.top, a.wins, a.won, a.bolts, A);
      const since = Number.isSafeInteger(d.since) && d.since >= 0 && d.since <= a.top ? d.since : 0, rows = this.#all('SELECT n, id, at, kind, bolts, item FROM ledger WHERE account = ? AND n > ? ORDER BY n LIMIT ?', A, since, PAGE);
      return { tag: s.tag, fresh: s.fresh, top: a.top, more: rows.length === PAGE, sells: !!this.env.PLAY_KEY, refused, spent, ledger: rows.map(({ item, ...e }) => item === null ? e : { ...e, item }), specials: Object.fromEntries(this.#all('SELECT car, special, at FROM special WHERE account = ?', A).map(r => [r.car, { special: r.special, at: r.at }])) };
    });
  }
  #has(A, item) { return !!this.#one('SELECT 1 FROM ledger WHERE account = ? AND item = ?', A, item); }
  // The battle runs on the player's own device, so a win cannot be proved. The prize is worked out here once more, and nobody wins more than one can play. Battles from before 1.24 say no f and
  // bring what they did then: 6, 8 or 12 for each of up to five rivals
  #win(a, e, now) {
    const b = e.battle, n = Number(b?.wrecked), part = Number(b?.part); if (!Object.hasOwn(BOLTS.win, b?.diff) || !Number.isInteger(n) || n < 1 || n > 20) return null;
    if (b.f === 2 && (n > BOLTS.most || !(n <= b.rivals) || b.mode !== 'duel' || !(part >= 0 && part <= 1))) return null; const bolts = b.f === 2 ? prize(b.diff, n, part) : BOLTS.win[b.diff] / 5 * Math.min(5, n);
    return this.#earned(a, bolts, now, b, { diff: b.diff, wrecked: n });
  }
  // One wave that was held, since 1.27: how many rivals it had follows from its number
  #wave(a, e, now) {
    const b = e.battle, w = Number(b?.wave), n = Number(b?.rivals), part = Number(b?.part); if (!Object.hasOwn(BOLTS.win, b?.diff) || b.f !== 3 || b.mode !== 'survival' || !Number.isInteger(w) || w < 1 || w > 1000 || ![1, 2].includes(b.players) || n !== waveSize(b.players, w) || !(part >= 0 && part <= 1)) return null;
    return this.#earned(a, held(b.diff, n, part), now, b, { diff: b.diff, wave: w });
  }
  #earned(a, bolts, now, b, short) {
    const days = Math.floor((now - a.created) / DAY) + 1 + Math.min(BEFORE, Math.max(0, Math.floor((a.created - SINCE) / DAY))); if (!bolts || a.won + bolts > DAILY * days) return null; // a sum over all days: clocks may be wrong
    const battle = JSON.stringify(b); return { bolts, battle: battle.length < 600 ? battle : JSON.stringify(short) };
  }
  // A supporter pack costs no Bolts: Google Play has been paid. The receipt says which pack it is, whatever the device calls it
  #pack(A, p, now) {
    const k = /^pack_([a-z]+)$/.exec(p?.product)?.[1]; if (!COATS.includes(k) || this.#has(A, `pack:${k}`)) return null; const had = this.#one('SELECT account FROM purchase WHERE token = ?', p.token); if (had && had.account !== A) return null;
    this.sql.exec('INSERT OR IGNORE INTO purchase VALUES (?, ?, ?, ?, ?)', p.token, A, k, when(p.at, now), now); return { bolts: 0, item: `pack:${k}` };
  }
  // Bolts for money. The receipt says how many, and pays once: whoever comes with it again, in this account or another one, gets nothing
  #sale(A, p, now) {
    const n = Number(/^bolts_(\d+)$/.exec(p?.product)?.[1]); if (!BOLTS.sale.includes(n) || this.#one('SELECT 1 FROM purchase WHERE token = ?', p.token)) return null;
    this.sql.exec('INSERT INTO purchase VALUES (?, ?, ?, ?, ?)', p.token, A, p.product, when(p.at, now), now); return { bolts: n * p.many };
  }
  #buy(A, a, e, now) {
    const item = String(e.item), [what, car, k, n, ...rest] = item.split(':'), c = CARS.find(c => c.id === car); if (!c || rest.length || this.#has(A, item)) return null; let price = 0;
    if (what === 'car') { if (k === undefined && c.locked) price = BOLTS.cars[car]; } else if (c.locked && !this.#has(A, `car:${car}`)) return null; // nothing for a car the player does not have
    else if (what === 'special') { if (n === undefined && swaps.includes(k) && !own(car, k)) price = e.bolts === -600 && when(e.at, now) < DEARER ? 600 : swapPrice(k); }
    else if (what === 'up' && STATS.includes(k)) { const i = BOLTS.up.findIndex((_, i) => n === String(i + 1)); if (i === 0 || i > 0 && this.#has(A, `up:${car}:${k}:${i}`)) price = BOLTS.up[i]; } // one level after the other
    return price > 0 && a.bolts >= price ? { bolts: -price, item } : null;
  }
}
const DEARER = Date.UTC(2027, 0, 6); // up to version 1.17 every special cost 600. Guests bring theirs along much later, and older apps go on for a while
const uid = s => typeof s === 'string' && UID.test(s);
const when = (at, now) => Number.isSafeInteger(at) && at >= SINCE && at <= now + 6e4 ? at : now; // a device with a wrong clock loses nothing by it
