// Gives every module an address that changes with its content (js/x.js?v=1a2b3c4d), so that a browser that still keeps files of the last release never mixes them with new ones.
//   node tools/stamp.mjs           after every change to js, css or vendor: writes the import maps and preloads into index.html and pad.html
//   node tools/stamp.mjs --check   only says whether that was forgotten
import fs from 'fs'; import path from 'path'; import { createHash } from 'crypto';
const root = path.resolve(new URL('..', import.meta.url).pathname), read = f => fs.readFileSync(path.join(root, f)), v = f => `${f}?v=${createHash('sha256').update(read(f)).digest('hex').slice(0, 8)}`, bare = { three: 'vendor/three.module.min.js' }; let stale = false;
// everything an entry module reaches: `now` with it, `later` on demand
function reach(entries) {
  const now = new Set(), later = new Set(), walk = (f, set) => { if (now.has(f) || set.has(f)) return; set.add(f); later.delete(now.has(f) ? f : null); const s = read(f).toString(); if (f.startsWith('vendor/')) return;
    for (const [, d, p] of s.matchAll(/(?:\bfrom\s*|\bimport\s*(\(\s*)?|\bimport\.meta\.resolve(\(\s*))['"]([^'"]+)['"]/g).map(m => [0, m[1] || m[2], m[3]])) { const t = bare[p] || (/^\.\.?\//.test(p) ? path.posix.join(path.posix.dirname(f), p) : null); if (t) walk(t, d ? later : set); } };
  for (const e of entries) walk(e, now); for (const f of now) later.delete(f); return [[...now], [...later]];
}
for (const [page, entries] of [['index.html', ['js/i18n.js', 'js/game.js']], ['pad.html', ['js/pad.js']]]) {
  const [now, later] = reach(entries), old = read(page).toString(), map = `{ "imports": {\n${[...now, ...later].sort().map(f => Object.entries(bare).filter(([, t]) => t === f).map(([n]) => `"${n}": "./${v(f)}",\n`).join('') + `"./${f}": "./${v(f)}"`).join(',\n')}\n} }`;
  let s = old.replace(/<!-- stamp -->[\s\S]*?<!-- \/stamp -->/, `<!-- stamp -->\n<script type="importmap">${map}</script>\n${now.map(f => `<link rel="modulepreload" href="${v(f)}">`).join('\n')}\n<!-- /stamp -->`);
  s = s.replace(/(<link rel="stylesheet" href=")(css\/\w+\.css)[^"]*/g, (_, a, f) => a + v(f)).replace(/(<script type="module" src=")(js\/\w+\.js)[^"]*/g, (_, a, f) => a + v(f)).replace(/'sha256-[\w+/=]+' 'sha256-/, `'sha256-${createHash('sha256').update(map).digest('base64')}' 'sha256-`); // the policy of pad.html names the map by its hash
  if (s === old) continue; stale = true; console.log(`${page}: ${now.length} modules at once, ${later.length} on demand`); if (!process.argv.includes('--check')) fs.writeFileSync(path.join(root, page), s);
}
if (stale && process.argv.includes('--check')) { console.error('run node tools/stamp.mjs'); process.exit(1); }
