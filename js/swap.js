// Bolts in the menus, the page where a car gets another special, and the look at a map that is still locked.
import { BOLTS, CARS } from './config.js';
import { afford, bolts, number, ownsSpecial, setSpecial, specialOf, swaps } from './player.js';
import { named, special } from './guide.js';
import { t } from './i18n.js';

const BOLT = '<svg class="bolt" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 2.200h10L22 12l-5 9.800H7L2 12Z"/><circle cx="12" cy="12" r="4.300"/></svg>';
export const LOCK = '<svg class="lk" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7.500a5 5 0 0 1 10 0V10"/><rect x="4.500" y="10" width="15" height="11" rx="2"/></svg>';
export const some = (n, sign = '') => `<span class="purse" role="img" aria-label="${t('bolt.name')}: ${n}">${BOLT}<b>${sign}${n.toLocaleString('en')}</b></span>`; // a number and the sign for it: no language has to bend a word
export const purse = () => some(bolts());
export const whoami = () => `<span>${t('bolt.guest', { n: number() })}</span>${purse()}`;

export class Swap {
  constructor(ui) { this.ui = ui; }
  html() {
    return `<section class="sheet" id="swap" role="dialog" aria-label="${t('swap.open')}"><div class="plate"><h2></h2><p class="say" role="status"></p><button class="btn go" data-a="close" data-first>${t('ui.close')}</button><div class="cards"></div></div></section>
      <section class="sheet" id="peek" role="dialog" aria-label="${t('map.whiteout')}"><div class="plate prime"><img src="" alt="" width="1280" height="720" draggable="false"><h2>${t('map.whiteout')}</h2><p>${LOCK}${t('lock.map')}</p><button class="btn go" data-a="close" data-first>${t('ui.close')}</button></div></section>`;
  }
  get car() { return CARS[this.ui.G.opts.car].id; }
  open() { this.say(); this.fill(); this.ui.openSheet('swap'); document.querySelector('#swap .cards').scrollTop = 0; }
  say(text = 'swap.note', bad = false) { const e = document.querySelector('#swap .say'); e.innerHTML = `${purse()}<span>${t(text)}</span>`; e.classList.toggle('bad', bad); }
  fill() {
    const car = this.car, i = this.ui.G.opts.car, on = specialOf(car), order = [CARS[i].special, ...swaps.filter(k => k !== CARS[i].special)]; document.querySelector('#swap h2').textContent = `${t(`car.${car}.name`)} · ${t('stat.special')}`;
    document.querySelector('#swap .cards').innerHTML = order.map(k => `<article class="sk${k === on ? ' own' : ''}">${special(i, k)}<button type="button" class="btn${k === on ? '' : ownsSpecial(car, k) ? ' has' : ' get'}" data-swap="${k}" aria-pressed="${k === on}">${t(k === on ? 'swap.on' : ownsSpecial(car, k) ? 'swap.use' : 'swap.get')}</button></article>`).join('');
  }
  pick(k) {
    const car = this.car; if (k === specialOf(car)) return; const take = () => { if (!setSpecial(car, k)) { this.say('swap.few', true); return; } this.ui.G.audio?.play?.('ok'); this.say(); this.fill(); document.querySelector(`[data-swap="${k}"]`)?.focus({ preventScroll: true }); };
    if (ownsSpecial(car, k)) take(); else if (!afford()) this.say('swap.few', true); else this.ui.ask('swap.ask', 'swap.price', 'swap.get', take, { s: named(k), c: t(`car.${car}.name`), n: BOLTS.swap }, 'lay.cancel');
  }
  peek() { document.querySelector('#peek img').src = 'assets/ui/map-whiteout-l.webp'; this.ui.openSheet('peek'); } // the large picture is only fetched for this
}
