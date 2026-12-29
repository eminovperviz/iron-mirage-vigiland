// How a special or a weapon looks when it is used: a page over the one with the cards, with a short film. The picture is there at once, the film comes from the web site when it is asked for: the apps do not carry
// the films along. It is loaded as a whole first, because not every place the files come from can give a part of a file, and players of films ask for parts.
import { FILMS, film } from './guide.js';
import { t } from './i18n.js';

const $ = s => document.querySelector(s), ARROW = { prev: 'M15 4 7 12l8 8', next: 'm9 4 8 8-8 8' };

export class Watch {
  constructor(ui) { this.ui = ui; }
  html() {
    const b = k => `<button type="button" class="arrow" data-a="film${k === 'prev' ? '-' : '+'}" aria-label="${t('ui.' + k)}"><svg viewBox="0 0 24 24"><path d="${ARROW[k]}"/></svg></button>`;
    return `<section class="sheet" id="watch" role="dialog" aria-labelledby="filmH"><div class="plate"><div class="film"><img alt="" draggable="false"><video playsinline loop disablepictureinpicture tabindex="-1"></video></div><div class="txt"><h2 id="filmH"></h2><p class="from"></p><div class="in"></div></div><nav>${b('prev')}<span dir="ltr"></span>${b('next')}<button type="button" class="btn go" data-a="close" data-first>${t('ui.back')}</button></nav></div></section>`;
  }
  open(f) { if (!FILMS.includes(f)) return; if (this.ui.sheet !== 'watch') { this.up = this.ui.sheet; this.ui.openSheet('watch'); } this.#show(f); }
  step(d) { const n = FILMS.length; this.#show(FILMS[(FILMS.indexOf(this.at) + d + n) % n]); }
  close() { this.#still(); this.at = ''; } // openSheet() calls it
  #still() { this.stop?.abort(); const v = $('#watch video'); v.classList.remove('on'); v.pause(); v.removeAttribute('src'); v.load(); if (this.url) { URL.revokeObjectURL(this.url); this.url = ''; } }
  async #show(f) {
    this.#still(); this.at = f; const o = film(f), stop = this.stop = new AbortController(), v = $('#watch video'); $('#filmH').textContent = o.name; $('#watch .from').textContent = o.from; $('#watch .in').innerHTML = o.html; $('#watch nav span').textContent = `${FILMS.indexOf(f) + 1} / ${FILMS.length}`; $('#watch img').src = `assets/clips/${f}.webp`;
    try { const r = await fetch(`${window.HOME || ''}assets/clips/${f}.mp4`, { signal: stop.signal }); if (!r.ok) return; const b = await r.blob(); if (stop.signal.aborted) return; this.url = URL.createObjectURL(b); v.muted = true; v.src = this.url; v.onplaying = () => v.classList.add('on'); await v.play(); } catch { /* no connection, or a browser that does not know this kind of film: the picture stays */ }
  }
}
