// Who plays on this device, what was won and what was bought. There is no server yet: one record in the storage of the browser or the app holds all of it. docs/PLAYER.md says what is in it
// and how a server takes it over later. Its shape only ever grows: no field goes away or changes its meaning, and what this version does not know stays in it.
import { BOLTS, CARS, STATS, TUNE } from './config.js';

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
let told = () => {}; export const onPlayer = f => { told = f; addEventListener('storage', e => { if (e.key === KEY) { read(); f(); } }); };
write(read()); // a guest from the first visit on

const item = { car: id => `car:${id}`, special: (car, k) => `special:${car}:${k}`, up: (car, stat, n) => `up:${car}:${stat}:${n}` }; // names of things, for good: never the place in a list
const has = (d, what) => d.ledger.some(e => e.item === what), sum = d => d.ledger.reduce((n, e) => n + (Number.isFinite(e.bolts) ? e.bolts : 0), 0);
// The list of what happened is the only truth. What the player has is worked out from it, so two lists of the same player can simply be put together
const add = (d, e) => { d.ledger.push({ at: Date.now(), ...e }); if (d.ledger.length === 1 && !/Firefox/.test(navigator.userAgent)) navigator.storage?.persist?.().catch(() => {}); }; // from the first win on the browser is asked to keep it; Firefox would ask the player

export const number = () => 10000 + parseInt(mem.player.id.slice(0, 8), 16) % 90000; // a name for a guest
export const bolts = () => Math.max(0, sum(mem));
export const locked = i => !!CARS[i]?.locked && !has(mem, item.car(CARS[i].id));
export const free = () => CARS.map((_, i) => i).filter(i => !locked(i));

// ---- levels of speed, launch, turning and armour, [0, 0, 0, 0] from the factory. Every level is a thing of its own and counts once the ones below it are there
export const levels = car => STATS.map(k => { let n = 0; while (n < TUNE.top && has(mem, item.up(car, k, n + 1))) n++; return n; });

// ---- what a win brings
export const prize = (diff, wrecked) => (BOLTS.win[diff] || 0) * Math.min(BOLTS.full, Math.max(0, wrecked | 0));
export function win(id, wrecked, battle) { // id: one battle pays once
  const n = prize(battle.diff, wrecked), d = read(); if (!n || d.ledger.some(e => e.id === id)) return 0;
  add(d, { id, kind: 'win', bolts: n, battle: { ...battle, wrecked } }); write(d); return n;
}

// ---- another special for a car. A bought one stays with this car, and going back and forth costs nothing
export const swaps = CARS.filter(c => !c.locked).map(c => c.special);
const mine = (d, car, k) => CARS.some(c => c.id === car && c.special === k) || swaps.includes(k) && has(d, item.special(car, k));
export const ownsSpecial = (car, k) => mine(mem, car, k);
export const specialOf = car => { const k = mem.specials[car]?.special; return k && ownsSpecial(car, k) ? k : CARS.find(c => c.id === car).special; };
export const afford = () => bolts() >= BOLTS.swap;
export function setSpecial(car, k) { // true: the car has it now
  const d = read(); if (!mine(d, car, k)) { if (!swaps.includes(k) || sum(d) < BOLTS.swap) return false; add(d, { id: uuid(), kind: 'buy', bolts: -BOLTS.swap, item: item.special(car, k) }); }
  d.specials[car] = { special: k, at: Date.now() }; write(d); return true;
}
