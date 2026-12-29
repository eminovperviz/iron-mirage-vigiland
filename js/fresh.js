// A phone can show a page of last week without asking the server: a tab that was left open, or one the browser brings back from its memory.
// So on the main menu the game asks which release the server has, and loads the page again when it is another one. Never in the middle of anything, and once for each release.
// The apps bring their own files along and are left alone.
let last = 0;
export async function fresh(idle) {
  if (window.Road || window.HOME || !/^https?:$/.test(location.protocol) || Date.now() - last < 6e5) return; last = Date.now();
  try {
    const page = await (await fetch(location.pathname, { cache: 'no-cache' })).text(), map = /<script type="importmap">([\s\S]*?)<\/script>/.exec(page)?.[1], css = /href="(css\/style\.css[^"]*)"/.exec(page)?.[1];
    if (!map || !css || map === document.querySelector('script[type=importmap]')?.textContent && css === document.querySelector('link[rel=stylesheet]')?.getAttribute('href')) return;
    if (!idle()) { last = 0; return; } // on the next visit to the main menu
    if (sessionStorage.getItem('ironmirage.fresh') === css + map) return; sessionStorage.setItem('ironmirage.fresh', css + map); location.reload();
  } catch { /* no connection, or a browser that keeps nothing: the game plays on as it is */ }
}
