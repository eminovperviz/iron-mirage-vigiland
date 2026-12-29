// Where the thumb controls stand: places and sizes the player has chosen, kept on this device. Without any the style sheet decides (style.css, touch).
// A place is the middle of a control, counted in pixels from the nearest edges, so that it stays under the thumb on a screen of another size:
// [from the left, or minus from the right; from the top, or minus from the bottom; size]. With pedals there is another set of places.
import { clamp, store } from './util.js';
import { stage } from './stage.js';
import { t } from './i18n.js';

const root = document.documentElement, box = document.getElementById('touch'), zone = document.getElementById('stickZone'), MIN = .7, MAX = 1.8, EDGE = 4;
const ALL = { stick: document.getElementById('stick') }; for (const b of box.querySelectorAll('[data-b]')) ALL[b.dataset.b] = b;
const names = pedals => Object.keys(ALL).filter(n => pedals || n !== 'gas' && n !== 'rev');
const good = (o, pedals) => o && names(pedals).every(n => Array.isArray(o[n]) && o[n].length === 3 && o[n].every(v => Number.isFinite(v) && Math.abs(v) < 4000) && o[n][2] >= MIN && o[n][2] <= MAX) ? o : null; // whatever is stored may be old, or not ours
const read = () => { const s = store.get('touch', null) || {}; return { on: s.on === true, stick: good(s.stick, false), pedals: good(s.pedals, true) }; };
const from = v => v < 0 ? `calc(100% - ${-v}px)` : v + 'px';

function apply(c) {
  const at = c.on ? c.pedals : c.stick, z = zone.style; root.classList.toggle('pedals', c.on); box.classList.toggle('own', !!at);
  for (const n in ALL) { const s = ALL[n].style, p = at?.[n]; for (const [k, v] of [['--x', p && from(p[0])], ['--y', p && from(p[1])], ['--k', p && String(p[2])]]) if (p) s.setProperty(k, v); else s.removeProperty(k); }
  z.cssText = ''; if (!at) return; const [x, y, k] = at.stick, half = 80 * k + 10; // the stick comes to the thumb anywhere on its side of the screen
  z.left = x < 0 ? 'auto' : '0'; z.right = x < 0 ? '0' : 'auto'; z.width = `max(46%,${Math.abs(x) + half}px)`; z.height = y < 0 ? `max(62%,${-y + half}px)` : '100%';
}

export class Layout {
  #saved = read(); #work = null; #sel = ''; #base = null; #el = null; #id = null; #dx = 0; #dy = 0;
  constructor() {
    apply(this.#saved); const s = document.getElementById('screens'); s.addEventListener('pointerdown', e => this.#down(e)); s.addEventListener('pointermove', e => { if (e.pointerId === this.#id) this.#move(e); });
    s.addEventListener('touchstart', e => { if (this.#free(e)) e.preventDefault(); }, { passive: false }); // else a quick drag is a swipe to the browser, and it eats the next tap
    for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) s.addEventListener(v, e => { if (e.pointerId === this.#id) { this.#id = null; this.#show(true); } });
  }
  // ---- the page: the controls lie over it as in a battle, the page itself takes the fingers
  begin(el) { this.#work = JSON.parse(JSON.stringify(this.#saved)); this.#el = el; this.#sel = ''; this.#base = null; root.classList.add('arrange'); el.classList.remove('low'); this.#show(); }
  get changed() { return JSON.stringify(this.#work) !== JSON.stringify(this.#saved); }
  save() { this.#saved = this.#work; store.set('touch', this.#saved); }
  end() { this.#work = this.#id = null; this.#pick(''); root.classList.remove('arrange'); apply(this.#saved); }
  pedals(on) { this.#work.on = on; this.#base = null; this.#pick(''); apply(this.#work); this.#show(); }
  reset() { this.#work[this.#set] = null; this.#base = null; this.#pick(''); apply(this.#work); this.#show(); }
  size(d) { if (!this.#sel) { this.#grow(d); return; } this.#base = null; const p = this.#at[this.#sel]; p[2] = clamp(Math.round((p[2] + d) * 10) / 10, MIN, MAX); apply(this.#work); const q = this.#mid(this.#sel); this.#put(this.#sel, q.x, q.y); this.#show(true); }

  // No button is chosen: all of them at once. Their distances from the edges grow as well, so they keep clear of each other. It is always worked out from the sizes it began with, so − takes back what + did
  #grow(d) {
    const A = this.#at, N = names(this.#work.on), B = this.#base ||= { f: 1, at: JSON.parse(JSON.stringify(A)) }, K = N.map(n => B.at[n][2]); B.f = clamp(Math.round((B.f + d) * 10) / 10, MIN / Math.min(...K), MAX / Math.max(...K));
    for (const n of N) { const [x, y, k] = B.at[n]; A[n] = [Math.round(x * B.f), Math.round(y * B.f), clamp(Math.round(k * B.f * 100) / 100, MIN, MAX)]; } apply(this.#work); for (const n of N) { const q = this.#mid(n); this.#put(n, q.x, q.y); } this.#show();
  }
  get #set() { return this.#work.on ? 'pedals' : 'stick'; }
  get #at() { return this.#work[this.#set] ||= Object.fromEntries(names(this.#work.on).map(n => { const q = this.#mid(n); return [n, [...this.#edge(q.x, q.y), 1]]; })); } // the first change begins with what the style sheet has put where
  #mid(n) { const o = stage.rect(box), r = stage.rect(ALL[n]); return { x: r.left - o.left + r.width / 2, y: r.top - o.top + r.height / 2, w: r.width / 2, h: r.height / 2 }; }
  #edge(x, y) { const o = stage.rect(box), f = (v, n) => Math.round(v <= n / 2 ? v : v - n); return [f(x, o.width), f(y, o.height)]; }
  #put(n, x, y) { const o = stage.rect(box), q = this.#mid(n), p = this.#at[n]; [p[0], p[1]] = this.#edge(clamp(x, q.w + EDGE, o.width - q.w - EDGE), clamp(y, q.h + EDGE, o.height - q.h - EDGE)); apply(this.#work); }
  #pick(n) { ALL[this.#sel]?.classList.remove('sel'); this.#sel = n; ALL[n]?.classList.add('sel'); }
  #free(e) { return !!this.#work && this.#el.contains(e.target) && !e.target.closest('.bar'); }
  #down(e) {
    if (!this.#free(e) || this.#id !== null && !e.isPrimary) return; e.preventDefault();
    const o = stage.rect(box), [px, py] = stage.point(e.clientX, e.clientY), x = px - o.left, y = py - o.top; let best = '', bs = 12e3; // the one under the finger, or up to 12 pixels beside it
    for (const n of names(this.#work.on)) { const q = this.#mid(n), dx = Math.abs(x - q.x), dy = Math.abs(y - q.y), s = Math.hypot(Math.max(0, dx - q.w), Math.max(0, dy - q.h)) * 1e3 + Math.hypot(dx, dy); if (s < bs) { bs = s; best = n; } }
    this.#pick(best); if (best) { const q = this.#mid(best); this.#dx = q.x - px; this.#dy = q.y - py; this.#id = e.pointerId; try { this.#el.setPointerCapture(e.pointerId); } catch { /* synthetic pointers */ } } this.#show();
  }
  #move(e) { this.#base = null; const [px, py] = stage.point(e.clientX, e.clientY); this.#put(this.#sel, px + this.#dx, py + this.#dy); this.#show(); }
  #show(settle = false) {
    if (!this.#work) return; const $ = s => this.#el.querySelector(s), N = names(this.#work.on), K = (this.#sel ? [this.#sel] : N).map(n => this.#work[this.#set]?.[n][2] || 1), k = K.reduce((a, b) => a + b) / K.length, M = N.map(n => this.#mid(n));
    const hit = M.some((a, i) => M.some((b, j) => j > i && Math.hypot((a.x - b.x) / (a.w + b.w), (a.y - b.y) / (a.h + b.h)) < .92)); $('.say').textContent = t(hit ? 'lay.over' : this.#sel ? 'lay.move' : this.#work.on ? 'lay.slide' : 'lay.hint'); $('.say').classList.toggle('bad', hit);
    $('.size b').textContent = Math.round(k * 100) + '%'; $('.size span').textContent = !this.#sel ? t('lay.all') : this.#sel === 'stick' ? t('key.drive') : ALL[this.#sel].textContent.trim(); $('[data-a=layLess]').disabled = Math.min(...K) <= MIN; $('[data-a=layMore]').disabled = Math.max(...K) >= MAX; for (const b of this.#el.querySelectorAll('[data-on]')) b.setAttribute('aria-pressed', String(b.dataset.on === String(this.#work.on)));
    if (!settle && this.#sel) return; const o = stage.rect(box), r = stage.rect($('.bar')), q = this.#sel && this.#mid(this.#sel); // the bar is at the top; for a control that was put there it goes to the other end of the screen
    this.#el.classList.toggle('low', !!q && q.y - q.h < r.height + 16 && Math.abs(q.x - o.width / 2) < q.w + r.width / 2);
  }
}
