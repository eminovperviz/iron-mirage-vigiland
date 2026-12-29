// Bolts in the menus, the page where a car is made one's own (another special, stronger parts), and the look at a map that is still locked.
import { BOLTS, CARS, STATS } from './config.js';
import { afford, bolts, levels, locked, ownsSpecial, price, setSpecial, specialOf, swaps, unlock } from './player.js';
import { named, special, upgrade } from './guide.js';
import { t } from './i18n.js';

const BOLT = '<svg class="bolt" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 2h10l5 10-5 10H7L2 12ZM12 7.400a4.600 4.600 0 1 0 0 9.200 4.600 4.600 0 0 0 0-9.200Z"/><path d="M7 2h10l5 10h-5.400a4.600 4.600 0 0 0-9.200 0H2Z"/></svg>';
export const LOCK = '<svg class="lk" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7.500a5 5 0 0 1 10 0V10"/><rect x="4.500" y="10" width="15" height="11" rx="2"/></svg>';
export const some = (n, sign = '') => `<span class="purse" role="img" aria-label="${t('bolt.name')}: ${n}">${BOLT}<b>${sign}${n.toLocaleString('en')}</b></span>`; // a number and the sign for it: no language has to bend a word
export const purse = () => some(bolts());

// Customize has a tab for each kind of change. A new kind is a name here, its cards in fill() and, once it is for sale, a button on them
const PARTS = { special: ['stat.special', 'swap.note'], tune: ['cust.tune', 'cust.note'] };

export class Swap {
  constructor(ui) { this.ui = ui; this.part = 'special'; }
  buttons() { return Object.entries(PARTS).map(([k, [name]]) => `<button class="btn sm" data-part="${k}">${t(name)}</button>`).join(''); }
  html() {
    return `<section class="sheet" id="swap" role="dialog" aria-label="${t('swap.open')}"><div class="plate"><h2></h2><div class="seg"><div>${Object.entries(PARTS).map(([k, [name]]) => `<button type="button" id="c-${k}" data-tab="${k}" aria-pressed="false">${t(name)}</button>`).join('')}</div></div><p class="say" role="status"></p><button class="btn go" data-a="close">${t('ui.close')}</button><div class="cards"></div></div></section>
      <section class="sheet" id="peek" role="dialog" aria-label="${t('map.whiteout')}"><div class="plate prime"><img alt="" width="1280" height="720" draggable="false"><h2>${t('map.whiteout')}</h2><p>${LOCK}${t('lock.map')}</p><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  get car() { return CARS[this.ui.G.opts.car].id; }
  open(part = this.part) { this.part = part; this.say(); this.fill(); document.querySelectorAll('#swap [data-tab]').forEach(b => { const on = b.dataset.tab === part; b.setAttribute('aria-pressed', on); b.toggleAttribute('data-first', on); }); document.querySelector('#swap .cards').scrollTop = 0; if (this.ui.sheet !== 'swap') this.ui.openSheet('swap'); }
  say(text = PARTS[this.part][1], bad = false) { const e = document.querySelector('#swap .say'); e.innerHTML = `${purse()}<span>${t(text)}</span>`; e.classList.toggle('bad', bad); }
  fill() {
    const car = this.car, i = this.ui.G.opts.car, cards = document.querySelector('#swap .cards'); document.querySelector('#swap h2').textContent = t(`car.${car}.name`);
    if (this.part === 'tune') { const up = levels(car); cards.innerHTML = STATS.map((k, n) => `<article class="sk" tabindex="0">${upgrade(i, k, up, this.ui.G.opts.heal)}<p class="soon">${LOCK}${t('cust.soon')}</p></article>`).join(''); return; }
    const on = specialOf(car), order = [CARS[i].special, ...swaps.filter(k => k !== CARS[i].special)];
    cards.innerHTML = order.map(k => `<article class="sk${k === on ? ' own' : ''}">${special(i, k)}<button type="button" class="btn${k === on ? '' : ownsSpecial(car, k) ? ' has' : ' get'}" data-swap="${k}" aria-pressed="${k === on}">${t(k === on ? 'swap.on' : ownsSpecial(car, k) ? 'swap.use' : 'swap.get')}</button></article>`).join('');
  }
  pick(k) {
    const car = this.car; if (k === specialOf(car)) return; const take = () => { if (!setSpecial(car, k)) { this.say('swap.few', true); return; } this.ui.G.audio?.play?.('ok'); this.say(); this.fill(); document.querySelector(`[data-swap="${k}"]`)?.focus({ preventScroll: true }); };
    if (ownsSpecial(car, k)) take(); else if (!afford()) this.say('swap.few', true); else this.ui.ask('swap.ask', 'swap.price', 'swap.get', take, { s: named(k), c: t(`car.${car}.name`), n: BOLTS.swap }, 'lay.cancel');
  }
  unlock(i) { // a locked car, for good
    const n = price(i), c = t(`car.${CARS[i].id}.name`); if (!locked(i) || bolts() < n) return;
    this.ui.ask('lock.ask', 'lock.price', 'lock.open', () => { if (!unlock(i)) return; this.ui.G.audio?.play?.('ok'); this.ui.own(i); }, { c, n: n.toLocaleString('en'), m: bolts().toLocaleString('en') }, 'lay.cancel');
  }
  peek() { document.querySelector('#peek img').src = 'assets/ui/map-whiteout-l.webp'; this.ui.openSheet('peek'); } // the large picture is only fetched for this
}
