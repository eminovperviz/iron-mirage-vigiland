// The stage is always landscape. A phone held upright gets the whole page turned by 90 degrees (or a real orientation lock once a game
// starts and the browser allows it); an upright desktop window gets a letterbox. Layout units and container queries follow the stage.
const root = document.documentElement, coarse = matchMedia('(pointer: coarse)');
export const stage = {
  w: 1, h: 1, rot: false,
  update() {
    const W = innerWidth, H = innerHeight, tall = H > W; this.rot = tall && (coarse.matches || root.classList.contains('touch')); this.w = this.rot ? H : W; this.h = this.rot ? W : tall ? Math.round(W * .625) : H; this.vw = W;
    root.classList.toggle('rot', this.rot); const s = document.body.style; s.width = this.w + 'px'; s.height = this.h + 'px'; s.transformOrigin = '0 0'; s.transform = this.rot ? `translateX(${W}px) rotate(90deg)` : 'translate(0,0)'; s.top = this.rot ? '0' : Math.round((H - this.h) / 2) + 'px';
    root.style.setProperty('--vw', this.w / 100 + 'px'); root.style.setProperty('--vh', this.h / 100 + 'px');
  },
  point(x, y) { return this.rot ? [y, this.vw - x] : [x, y]; }, // screen -> stage
  rect(el) { const r = el.getBoundingClientRect(); if (!this.rot) return r; const left = r.top, top = this.vw - r.right, width = r.height, height = r.width; return { left, top, width, height, right: left + width, bottom: top + height }; },
  async lock() { // must run inside a tap
    if (!coarse.matches || typeof screen === 'undefined' || !screen.orientation?.lock) return;
    try { if (!document.fullscreenElement) await root.requestFullscreen?.({ navigationUI: 'hide' }); await screen.orientation.lock('landscape'); } catch { /* the turned page does the same job */ }
  },
};
