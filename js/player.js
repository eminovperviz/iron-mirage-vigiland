// Who plays on this device, what was won and what was bought: one record in the storage of the browser or the app. For a player who has signed in, account.js keeps it the same on all their devices.
// docs/PLAYER.md says what is in it. Its shape only ever grows: no field goes away or changes its meaning, and what this version does not know stays in it.
import { BOLTS, CARS, COATS, STATS, TUNE, held, prize, swapPrice, swaps } from './config.js';

const KEY = 'ironmirage.player', SCHEMA = 1;
export const uuid = () => { const b = crypto.getRandomValues(new Uint8Array(16)); b[6] = b[6] & 15 | 64; b[8] = b[8] & 63 | 128; return [...b].map((x, i) => ([4, 6, 8, 10].includes(i) ? '-' : '') + x.toString(16).padStart(2, '0')).join(''); }; // crypto.randomUUID is missing in older TVs and outside of https

let mem = null; // where the browser keeps nothing it lasts as long as the page
const guest = () => ({ schema: SCHEMA, player: { id: uuid(), kind: 'guest', created: Date.now() }, ledger: [], specials: {} });
const sound = d => typeof d?.player?.id === 'string' && Array.isArray(d.ledger) && !!d.specials && typeof d.specials === 'object';
function read() { // again before every change: another tab may have won something meanwhile
  let raw = null; try { raw = localStorage.getItem(KEY); } catch { /* storage may be off */ } if (raw === null) return mem ||= guest();
  try { const d = JSON.parse(raw); if (sound(d)) return mem = d; } catch { /* see below */ }
  try { localStorage.setItem(KEY + '.unread', raw); } catch { /* full */ } return mem ||= guest(); // never thrown away: a later version may be able to read it
}
function write(d) { mem = d; try { localStorage.setItem(KEY, JSON.stringify(d)); } catch { /* storage may be off */ } told(); }
const ears = [], told = () => { for (const f of ears) f(); }; export const onPlayer = f => ears.push(f); addEventListener('storage', e => { if (e.key === KEY) { read(); told(); } });
write(read()); // a guest from the first visit on

const item = { car: id => `car:${id}`, special: (car, k) => `special:${car}:${k}`, up: (car, stat, n) => `up:${car}:${stat}:${n}`, pack: k => `pack:${k}` }; // names of things, for good: never the place in a list
const has = (d, what) => d.ledger.some(e => e.item === what && !e.refused), sum = d => d.ledger.reduce((n, e) => n + (Number.isFinite(e.bolts) && !e.refused ? e.bolts : 0), 0);
// The list of what happened is the only truth. What the player has is worked out from it, so two lists of the same player can simply be put together
const add = (d, e) => { d.ledger.push({ at: Date.now(), ...e }); if (d.ledger.length === 1 && !/Firefox/.test(navigator.userAgent)) navigator.storage?.persist?.().catch(() => {}); }; // from the first win on the browser is asked to keep it; Firefox would ask the player

export const number = () => 10000 + parseInt(mem.player.id.slice(0, 8), 16) % 90000; // a name for a guest
export const bolts = () => Math.max(0, sum(mem));
export const wins = () => mem.ledger.filter(e => e.kind === 'win' && !e.refused).length;
export const locked = i => !!CARS[i]?.locked && !has(mem, item.car(CARS[i].id));
export const price = i => BOLTS.cars[CARS[i].id] || 0;
export function unlock(i) { // true: the car is the player's now, for good
  const d = read(), what = item.car(CARS[i].id), n = price(i); if (!CARS[i].locked || has(d, what)) return true; if (!n || sum(d) < n) return false;
  add(d, { id: uuid(), kind: 'buy', bolts: -n, item: what }); write(d); return true;
}
export const free = () => CARS.map((_, i) => i).filter(i => !locked(i));

// ---- levels of speed, launch, turning and armour, [0, 0, 0, 0] from the factory. Every level is a thing of its own and counts once the ones below it are there
export const levels = car => STATS.map(k => { let n = 0; while (n < TUNE.top && has(mem, item.up(car, k, n + 1))) n++; return n; });
export function raise(car, stat) { // one level more, for good. false: not enough Bolts for it, or none left
  const d = read(), n = levels(car)[STATS.indexOf(stat)], cost = BOLTS.up[n]; if (n >= TUNE.top || !cost || sum(d) < cost) return false;
  add(d, { id: uuid(), kind: 'buy', bolts: -cost, item: item.up(car, stat, n + 1) }); write(d); return true;
}

// ---- what a win brings
export function win(id, wrecked, battle) { // id: one battle pays once
  return earn(id, 'win', prize(battle.diff, Math.min(BOLTS.most, wrecked), battle.part), { ...battle, wrecked });
}
export const hold = battle => earn(uuid(), 'wave', held(battle.diff, battle.rivals, battle.part), battle); // one wave of computer drivers, all wrecked. At once: whoever leaves in the next one keeps it
function earn(id, kind, n, battle) { const d = read(); if (!n || d.ledger.some(e => e.id === id)) return 0; add(d, { id, kind, bolts: n, battle }); write(d); return n; }

// ---- another special for a car. A bought one stays with this car, and going back and forth costs nothing
const mine = (d, car, k) => CARS.some(c => c.id === car && c.special === k) || swaps.includes(k) && has(d, item.special(car, k));
export const ownsSpecial = (car, k) => mine(mem, car, k);
export const specialOf = car => { const k = mem.specials[car]?.special; return k && ownsSpecial(car, k) ? k : CARS.find(c => c.id === car).special; };
export function setSpecial(car, k) { // true: the car has it now
  const d = read(); if (!mine(d, car, k)) { if (!swaps.includes(k) || sum(d) < swapPrice(k)) return false; add(d, { id: uuid(), kind: 'buy', bolts: -swapPrice(k), item: item.special(car, k) }); }
  d.specials[car] = { special: k, at: Math.max(Date.now(), (d.specials[car]?.at || 0) + 1) }; if (d.account) d.account.due = true; write(d); return true;
}

// ---- supporter packs, js/shop.js. What Google Play calls the player's own counts on this phone whatever the server makes of it: somebody has paid for it
const here = new Set();
export const pack = () => { for (let n = COATS.length; n; n--) if (here.has(COATS[n - 1]) || has(mem, item.pack(COATS[n - 1]))) return n; return 0; }; // the biggest one, 0: none
export function paid(L) { // [{ pack, data, sign }], with the receipt as Google has signed it. The server gets it once in every start of the app. true: the player has more than a moment ago
  const d = read(), was = pack(); let fresh = false; for (const { pack: k, data, sign } of L) {
    here.add(k); const p = JSON.parse(data), id = mark(p), e = d.ledger.find(e => e.id === id);
    if (e) { if (e.refused) e.refused = undefined; } else { fresh = true; add(d, { id, at: p.purchaseTime, kind: 'pack', bolts: 0, item: item.pack(k), proof: { data, sign } }); }
  }
  if (fresh && pack() > was) d.coats = {}; write(d); return pack() > was; // a new coat is on every car at once
}
// Bolts for money: [{ data, sign }]. They are there at once; the server has the last word, and when it has written them down (js/shop.js) Google Play can sell the same size again. true: something new
const mark = p => 'gp-' + p.purchaseToken.replace(/[^\w-]/g, '').slice(-32);
export const sized = p => { const n = Number(/^bolts_(\d+)$/.exec(p.productId)?.[1]); return BOLTS.sale.includes(n) ? n * (p.quantity > 0 ? p.quantity : 1) : 0; };
export function credit(L) {
  const d = read(); let fresh = false; for (const { data, sign } of L) {
    const p = JSON.parse(data), id = mark(p), e = d.ledger.find(e => e.id === id); if (e) { if (e.refused) e.refused = undefined; } else { fresh = true; add(d, { id, at: p.purchaseTime, kind: 'paid', bolts: sized(p), proof: { data, sign } }); }
  } write(d); return fresh;
}
export const booked = (data, spent = []) => { const id = mark(JSON.parse(data)); return spent.includes(id) || mem.ledger.some(e => e.id === id && e.n !== undefined); };
export const coatOf = car => { const n = pack(), k = mem.coats?.[car]?.coat; return !n ? '' : k === '' || COATS.slice(0, n).includes(k) ? k : COATS[n - 1]; };
export function setCoat(car, k) { const d = read(); (d.coats ||= {})[car] = { coat: k, at: Date.now() }; write(d); }
export const dress = (car, coat) => coat ? car + '+' + coat : car, lookOf = car => dress(car, coatOf(car)), picture = look => `assets/ui/car-${look.replace('+', '-')}.webp`;

// ---- the same player on other devices. account: { tag, top, due?, out? }, the public ID, the number of the last entry heard from the server, something to tell it, signed out from there.
// An entry the server has confirmed has its number there, n. One it does not accept (the same special bought on two devices, for instance) is marked refused and counts no more
const aside = tag => `${KEY}.${tag}`, put = (k, d) => { try { localStorage.setItem(k, JSON.stringify(d)); return true; } catch { return false; } };
export const account = () => mem.account || null;
export const waiting = () => mem.ledger.filter(e => e.n === undefined && !e.refused);
export const news = () => { const d = read(); return { player: { id: d.player.id, created: d.player.created }, ledger: waiting().slice(0, 400), specials: d.specials, tag: d.account?.tag, since: d.account?.top || 0 }; };
export function joined(tag) { // a guest's record goes into the account. That of another account is put aside under its name until that one is back
  let d = read(); if (d.account && d.account.tag !== tag) { if (!put(aside(d.account.tag), d)) return false; d = guest(); }
  let was = null; try { was = JSON.parse(localStorage.getItem(aside(tag))); } catch { /* none, or nothing one can read */ }
  if (sound(was)) { const ids = new Set(d.ledger.map(e => e.id)); d.ledger.push(...was.ledger.filter(e => !ids.has(e.id))); for (const [c, x] of Object.entries(was.specials)) if (!(d.specials[c]?.at > x.at)) d.specials[c] = x; }
  d = { ...was, ...d, account: { tag, top: 0 } }; write(d); try { localStorage.removeItem(aside(tag)); } catch { /* storage may be off */ } return true;
}
export function heard(r, sent) { // the answer of the server to what news() has said
  const d = read(), all = new Map(d.ledger.map(e => [e.id, e])); if (d.account?.tag !== r.tag) return; let top = Math.min(d.account.top, r.top);
  for (const e of r.ledger) { const m = all.get(e.id); if (m) Object.assign(m, e, { refused: undefined }); else d.ledger.push(e); top = Math.max(top, e.n); }
  for (const id of r.refused) if (all.has(id)) all.get(id).refused = true;
  let due = false; for (const [c, x] of Object.entries(d.specials)) if (JSON.stringify(x) !== JSON.stringify(sent.specials[c])) due = true; else if (r.specials[c]) d.specials[c] = r.specials[c]; // changed while the answer was on its way
  for (const [c, x] of Object.entries(r.specials)) d.specials[c] ||= x;
  d.ledger.sort((a, b) => a.at - b.at); d.account = { ...d.account, top, due: due || undefined, out: undefined }; write(d);
}
export function shut() { const d = read(); if (d.account) { d.account.out = true; write(d); } } // the server does not know this device any more
export function left(keep = true) { const d = read(); if (keep && d.account && waiting().length) put(aside(d.account.tag), d); write(guest()); } // signed out, or the account is gone: a new guest. What another tab has won meanwhile waits for the next sign-in
