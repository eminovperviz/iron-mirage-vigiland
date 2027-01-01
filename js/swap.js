// Bolts in the menus, the page where a car is made one's own (another special, stronger parts), and the look at a map that is still locked.
import { BOLTS, CARS, PLAY, STATS, TUNE, swapPrice, swaps } from './config.js';
import { bolts, levels, locked, ownsSpecial, price, raise, setSpecial, specialOf, unlock } from './player.js';
import { named, special, upgrade } from './guide.js';
import { Shop } from './shop.js';
import { t } from './i18n.js';

const BOLT = '<svg class="bolt" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 2h10l5 10-5 10H7L2 12ZM12 7.400a4.600 4.600 0 1 0 0 9.200 4.600 4.600 0 0 0 0-9.200Z"/><path d="M7 2h10l5 10h-5.400a4.600 4.600 0 0 0-9.200 0H2Z"/></svg>';
export const LOCK = '<svg class="lk" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7.500a5 5 0 0 1 10 0V10"/><rect x="4.500" y="10" width="15" height="11" rx="2"/></svg>';
export const some = (n, sign = '') => `<span class="purse" role="img" aria-label="${t('bolt.name')}: ${n}">${BOLT}<b>${sign}${n.toLocaleString('en')}</b></span>`; // a number and the sign for it: no language has to bend a word
export const purse = () => some(bolts());
export const bank = shop => shop ? `<button type="button" data-part="bolts" aria-label="${t('bolt.get')}. ${t('bolt.name')}: ${bolts()}">${purse()}</button>` : `<span>${purse()}</span>`; // at the top right of every page of the menus. In the Android app it leads to the Bolts that are for sale

// Customize has a tab for each kind of change. A new kind is a name here and its cards in fill()
const PARTS = { special: ['stat.special', 'swap.note'], tune: ['cust.tune', 'cust.note'], bolts: ['bolt.name'], paint: ['pack.paint'] };

export class Swap {
  constructor(ui) { this.ui = ui; this.part = 'special'; this.shop = new Shop(ui, this); }
  buttons() { return Object.entries(PARTS).filter(([k]) => k !== 'bolts').map(([k, [name]]) => `<button class="btn sm" data-part="${k}"${this.has(k) ? '' : ' hidden'}>${t(name)}</button>`).join(''); } // the Bolts at the top of the page lead to more of them
  has(part) { return part === 'paint' ? this.shop.shown : part !== 'bolts' || this.shop.sells; }
  html() {
    return `<section class="sheet" id="swap" role="dialog" aria-label="${t('swap.open')}"><div class="plate"><button type="button" class="btn sm" data-a="close">${t('ui.back')}</button><div class="seg"><div>${Object.entries(PARTS).map(([k, [name]]) => `<button type="button" id="c-${k}" data-tab="${k}" aria-pressed="false">${t(name)}</button>`).join('')}</div></div><span class="bank"></span><div class="what"><h2></h2><p class="say" role="status"></p></div><div class="cards"></div></div></section>
      <section class="sheet" id="peek" role="dialog" aria-label="${t('map.whiteout')}"><div class="plate prime"><img alt="" width="1280" height="720" draggable="false"><h2>${t('map.whiteout')}</h2><p>${LOCK}${t('lock.map')}</p><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  get car() { return CARS[this.ui.G.opts.car].id; }
  open(part = this.part) { if (!this.has(part)) part = 'special'; document.querySelector('#swap .seg').hidden = this.ui.screen !== 'garage' || !this.ui.custom; const shop = part === 'paint' || part === 'bolts'; if (shop && !(this.part === part && this.ui.sheet === 'swap')) this.shop.enter(); this.part = part; this.say(part === 'paint' ? this.shop.say : part === 'bolts' ? this.shop.sayBolts : undefined); for (const k of ['paint', 'bolts']) document.querySelector('#c-' + k).hidden = !this.has(k); this.fill(); document.querySelectorAll('#swap .seg [data-tab]').forEach(b => { const on = b.dataset.tab === part; b.setAttribute('aria-pressed', on); b.toggleAttribute('data-first', on); }); document.querySelector('#swap .cards').scrollTop = 0; if (this.ui.sheet !== 'swap') this.ui.openSheet('swap'); }
  say(text = PARTS[this.part][1], bad = false) { const e = document.querySelector('#swap .say'); e.innerHTML = `<span>${t(text)}${text.endsWith('.off') && this.shop.why ? ` <bdi>(Google Play ${this.shop.why})</bdi>` : ''}</span>${text === 'pack.app' ? `<a class="btn sm" href="${PLAY}" target="_blank" rel="noopener" data-out>Google Play</a>` : text === 'bolt.sign' ? `<button type="button" class="btn sm" data-a="me">${t('me.in')}</button>` : ''}`; e.classList.toggle('bad', bad); }
  fill() {
    const car = this.car, i = this.ui.G.opts.car, cards = document.querySelector('#swap .cards'); document.querySelector('#swap h2').textContent = t(this.part === 'bolts' ? 'bolt.name' : `car.${car}.name`); cards.classList.toggle('tune', this.part === 'tune'); cards.classList.toggle('coats', this.part === 'paint' || this.part === 'bolts'); if (this.part === 'bolts') { cards.innerHTML = this.shop.sizes(); return; } if (this.part === 'paint') { cards.innerHTML = this.shop.cards(car); return; }
    if (this.part === 'tune') { const up = levels(car); cards.innerHTML = STATS.map((k, n) => `<article class="sk">${upgrade(i, k, up, this.ui.G.opts.heal)}${up[n] < TUNE.top ? `<button type="button" class="btn get" data-up="${k}" aria-label="${t('stat.' + k)}. ${t('bolt.name')}: ${BOLTS.up[up[n]]}">${some(BOLTS.up[up[n]])}</button>` : `<p class="soon">${t('cust.max')}</p>`}</article>`).join(''); return; }
    const on = specialOf(car), order = [CARS[i].special, ...swaps.filter(k => k !== CARS[i].special).sort((a, b) => swapPrice(a) - swapPrice(b))];
    cards.innerHTML = order.map(k => `<article class="sk${k === on ? ' own' : ''}">${special(i, k)}<button type="button" class="btn${k === on ? '' : ownsSpecial(car, k) ? ' has' : ' get'}" data-swap="${k}" aria-pressed="${k === on}"${k === on || ownsSpecial(car, k) ? '' : ` aria-label="${named(k)}. ${t('bolt.name')}: ${swapPrice(k)}"`}>${k === on ? t('swap.on') : ownsSpecial(car, k) ? t('swap.use') : some(swapPrice(k))}</button></article>`).join('');
  }
  pick(k) {
    const car = this.car; if (k === specialOf(car)) return; const take = () => { if (!setSpecial(car, k)) { this.few(swapPrice(k)); return; } this.ui.G.audio?.play?.('ok'); this.say(); this.fill(); document.querySelector(`[data-swap="${k}"]`)?.focus({ preventScroll: true }); };
    if (ownsSpecial(car, k)) take(); else if (bolts() < swapPrice(k)) this.few(swapPrice(k)); else this.ui.ask('swap.ask', 'swap.price', 'swap.get', take, { s: named(k), c: t(`car.${car}.name`), n: swapPrice(k).toLocaleString('en') }, 'lay.cancel');
  }
  raise(k) { // one level more of speed, launch, turning or armour
    const car = this.car, n = levels(car)[STATS.indexOf(k)], cost = BOLTS.up[n], few = () => this.few(cost); if (bolts() < cost) { few(); return; }
    this.ui.ask('cust.ask', 'cust.price', 'swap.get', () => { if (!raise(car, k)) { few(); return; } this.ui.G.audio?.play?.('ok'); this.say(); this.fill(); (document.querySelector(`[data-up="${k}"]`) || document.querySelector('#swap [data-a=close]')).focus({ preventScroll: true }); }, { c: t(`car.${car}.name`), s: t('stat.' + k), l: n + 1, x: TUNE.top, n: cost, m: bolts().toLocaleString('en') }, 'lay.cancel');
  }
  unlock(i) { // a locked car, for good
    const n = price(i), c = t(`car.${CARS[i].id}.name`); if (!locked(i)) return; if (bolts() < n) { this.few(n); return; }
    this.ui.ask('lock.ask', 'lock.price', 'lock.open', () => { if (!unlock(i)) return; this.ui.G.audio?.play?.('ok'); this.ui.own(i); }, { c, n: n.toLocaleString('en'), m: bolts().toLocaleString('en') }, 'lay.cancel');
  }
  few(n) { // it costs more than there is: where Bolts are sold this leads to them, elsewhere into a fight. Cancel leaves the page as it was
    const shop = this.has('bolts'), m = bolts().toLocaleString('en'); this.ui.ask('few.ask', `${t('few.price', { n: n.toLocaleString('en'), m })} ${t(shop ? 'few.shop' : 'lock.car')}`, shop ? 'bolt.get' : 'ui.play', () => shop ? this.open('bolts') : this.ui.cb.garage?.(), {}, 'lay.cancel'); document.querySelector('#askYes').classList.add('go'); document.querySelector('[data-a=askNo]').classList.remove('go');
  }
  peek() { document.querySelector('#peek img').src = 'assets/ui/map-whiteout-l.webp'; this.ui.openSheet('peek'); } // the large picture is only fetched for this
}
