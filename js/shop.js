// The supporter packs in Customize: one coat of paint for every car, a badge beside the name, and all that the smaller packs hold. Sold by Google Play inside the Android app (window.Road.shop and .buy).
// Elsewhere there is nothing to buy: who has a pack uses it everywhere after signing in, and the web site points to the app once that is in the store. The iPhone app says nothing about it, Apple wants it so.
import { COATS, PLAY } from './config.js';
import { coatOf, dress, pack, paid, picture, setCoat } from './player.js';
import { t } from './i18n.js';

const SELLS = !!window.Road?.buy, ALL = COATS.map(k => 'pack_' + k).join();
export const star = n => n ? ` <i class="star ${COATS[n - 1]}" role="img" aria-label="${t('pack.' + COATS[n - 1])}"></i>` : '';

export class Shop {
  constructor(ui, swap) { this.ui = ui; this.swap = swap; this.prices = null; this.pending = false; this.note = ''; window.fromPlay = r => this.#hear(r); if (SELLS) window.Road.shop(ALL); }
  get shown() { return SELLS || !!PLAY && !window.HOME || pack() > 0; } // the page in Customize
  get say() { return this.note || (pack() === COATS.length ? 'pack.thanks' : SELLS ? !this.prices ? 'pack.ask' : this.pending ? 'pack.pending' : Object.keys(this.prices).length ? 'pack.note' : 'pack.off' : PLAY && !window.HOME ? 'pack.app' : 'pack.note'); }
  // { prices: { product: '2,99 $' }, owned: [{ data, sign }], pending: true, did: 'no' | 'failed' } from Google Play, every part only if there is something to say
  #hear(r) {
    if (r.prices) this.prices = r.prices; if ('pending' in r) this.pending = r.pending; if (r.did) this.note = r.did === 'failed' ? 'pack.failed' : ''; if (r.pending) this.note = '';
    const own = (r.owned || []).flatMap(p => { try { const k = JSON.parse(p.data).productId.match(/^pack_([a-z]+)$/)[1]; return COATS.includes(k) ? { pack: k, ...p } : []; } catch { return []; } });
    if (own.length && paid(own)) { this.note = r.bought ? 'pack.thanks' : ''; if (r.bought) this.ui.G.audio?.play?.('ok'); this.#paint(); } this.ui.me?.draw(); if (this.ui.sheet === 'swap' && this.swap.part === 'paint') this.swap.open();
  }
  #paint() { const G = this.ui.G; if (G.state === 'garage' && !G.two && !G.online) G.showCar(this.ui.look ?? G.opts.car); } // the car behind the page
  enter() { this.note = ''; if (SELLS && !Object.keys(this.prices || {}).length) window.Road.shop(ALL); } // no answer last time: the phone may have been offline
  cards(car) {
    const have = pack(), on = coatOf(car), card = (k, n) => {
      const own = n <= have, id = 'pack_' + k, price = !own && this.prices?.[id], name = t(n ? 'pack.' + k : 'pack.none');
      const text = !n ? '' : t('pack.has') + (n > 1 ? ' ' + t('pack.and', { l: COATS.slice(0, n - 1).map(k => t('pack.' + k)).join(', ') }) : '');
      const button = own ? `<button type="button" class="btn${k === on ? '' : ' has'}" data-coat="${k}" aria-pressed="${k === on}">${t(k === on ? 'swap.on' : 'swap.use')}</button>` : price ? `<button type="button" class="btn get" data-buy="${id}" aria-label="${name}. ${price}"><bdi>${price}</bdi></button>` : '';
      return `<article class="sk coat${k === on ? ' own' : ''}"><img src="${picture(dress(car, k))}" alt="" width="800" height="552" draggable="false" loading="lazy"><h3>${name}${star(n)}</h3>${text ? `<p>${text}</p>` : ''}${button}</article>`;
    };
    return ['', ...COATS].map(card).join('');
  }
  wear(k) { const car = this.swap.car; if (k === coatOf(car)) return; setCoat(car, k); this.ui.G.audio?.play?.('ok'); this.swap.open(); document.querySelector(`[data-coat="${k}"]`)?.focus({ preventScroll: true }); this.#paint(); }
  buy(id) { this.note = ''; window.Road.buy(id); } // Google Play shows its own page with the price and asks
}
