// What Google Play sells inside the Android app (window.Road.shop and .buy). The supporter packs: one coat of paint for every car, a badge beside the name, and all that the smaller packs hold. And Bolts,
// for players who have signed in: they are kept in the account. Once the server has written them down, .done tells Google Play that they have arrived and may be bought again.
// Elsewhere there is nothing to buy: who has a pack uses it everywhere after signing in, and the web site points to the app once that is in the store. The iPhone app says nothing about it, Apple wants it so.
import { BOLTS, COATS, PLAY } from './config.js';
import { account, booked, coatOf, credit, dress, onPlayer, pack, paid, picture, setCoat, sized } from './player.js';
import { some } from './swap.js';
import { t } from './i18n.js';

const SELLS = !!window.Road?.buy, SIZES = window.Road?.done ? BOLTS.sale : [], ALL = [...COATS.map(k => 'pack_' + k), ...SIZES.map(n => 'bolts_' + n)].join(), signed = () => !!account() && !account().out;
export const star = n => n ? ` <i class="star ${COATS[n - 1]}" role="img" aria-label="${t('pack.' + COATS[n - 1])}"></i>` : '';

export class Shop {
  constructor(ui, swap) { this.ui = ui; this.swap = swap; this.prices = null; this.pending = false; this.note = ''; this.bought = new Map(); window.fromPlay = r => this.#hear(r); this.why = ''; if (SELLS) { window.Road.shop(ALL); onPlayer(() => this.#credit()); document.addEventListener('visibilitychange', () => { if (!document.hidden && this.#open) this.#ask(); }); } }
  get #open() { return this.ui.sheet === 'swap' && ['paint', 'bolts'].includes(this.swap.part); }
  // Whatever has no price yet is asked for again: a product may have been switched on in Play Console after the start, or the phone was offline
  #ask() { if (SELLS && !ALL.split(',').every(id => this.prices?.[id])) window.Road.shop(ALL); }
  get sells() { return SIZES.length > 0; } // the page with Bolts, in every Android app that can sell them: without an answer from Google Play it says so
  get shown() { return SELLS || !!PLAY && !window.HOME || pack() > 0; } // the page in Customize
  get say() { return this.note || (pack() === COATS.length ? 'pack.thanks' : SELLS ? !this.prices ? 'pack.ask' : this.pending ? 'pack.pending' : this.prices.pack_crimson ? 'pack.note' : 'pack.off' : PLAY && !window.HOME ? 'pack.app' : 'pack.note'); }
  get sayBolts() { return this.note || (!this.prices ? 'pack.ask' : !SIZES.some(n => this.prices['bolts_' + n]) ? 'bolt.off' : !signed() ? 'bolt.sign' : this.pending ? 'pack.pending' : 'bolt.note'); }
  // { prices: { product: '2,99 $' }, why: '0/3' (the codes of Google Play for what it does not sell, see Shop.java), owned: [{ data, sign }], pending: true, did: 'no' | 'failed' } from Google Play, every part only if there is something to say
  #hear(r) {
    if (r.prices) { this.prices = r.prices; this.why = r.why || ''; } if ('pending' in r) this.pending = r.pending; if (r.did) this.note = r.did === 'failed' ? 'pack.failed' : ''; if (r.pending) this.note = '';
    const own = (r.owned || []).flatMap(p => { try { const d = JSON.parse(p.data), k = /^pack_([a-z]+)$/.exec(d.productId)?.[1]; if (sized(d)) this.bought.set(d.purchaseToken, p); return COATS.includes(k) ? { pack: k, ...p } : []; } catch { return []; } });
    if (own.length && paid(own)) { this.note = r.bought ? 'pack.thanks' : ''; if (r.bought) this.ui.G.audio?.play?.('ok'); this.#paint(); } this.#credit(); this.ui.me?.draw(); this.#show();
  }
  #show() { if (this.#open) this.swap.open(); else if (this.ui.screen === 'garage') this.ui.stock(); }
  // Bolts that are paid for go into the account as soon as somebody is signed in, and stay with Google Play until the server has them
  #credit() {
    const L = [...this.bought.values()].filter(p => !p.in); if (!L.length || !signed()) return; for (const p of L) p.in = true; if (credit(L)) { this.note = 'bolt.paid'; this.ui.G.audio?.play?.('ok'); } this.#show();
  }
  settle(spent) { for (const [token, p] of this.bought) if (booked(p.data, spent)) { this.bought.delete(token); window.Road.done(token); } } // js/account.js, after every talk with the server
  #paint() { const G = this.ui.G; if (G.state === 'garage' && !G.two && !G.online) G.showCar(this.ui.look ?? G.opts.car); } // the car behind the page
  enter() { this.note = ''; this.#ask(); }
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
  async buy(id) { // Google Play shows its own page with the price and asks
    this.note = ''; if (id.startsWith('bolts_')) { const me = this.ui.me; if (!signed()) { me.open(); return; } if (!me.sells) await me.sync(); if (!me.sells) { this.note = 'bolt.later'; this.#show(); return; } } // no money for what nobody could write down
    window.Road.buy(id);
  }
  sizes() { return SIZES.map(n => { const id = 'bolts_' + n, price = this.prices?.[id]; return price ? `<article class="sk size">${some(n)}<button type="button" class="btn get" data-buy="${id}" aria-label="${t('bolt.name')}: ${n}. ${price}"><bdi>${price}</bdi></button></article>` : ''; }).join(''); }
}
