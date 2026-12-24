// Takes the WebAssembly part out of the physics library: the original keeps it as text (base64), a third more to download and a long pause to decode.
//   node tools/rapier.mjs    reads vendor/rapier.es.js (@dimforge/rapier3d-compat, dist), writes vendor/rapier.js and vendor/rapier.bin (gzip)
import fs from 'fs'; import zlib from 'zlib';
const V = new URL('../vendor/', import.meta.url), s = fs.readFileSync(new URL('rapier.es.js', V), 'utf8'), m = s.match(/\w+\.toByteArray\("([A-Za-z0-9+/=]{99999,})"\)\.buffer/), init = /function (\w+)\(\)\{return (\w+)\(this,void 0,void 0,\(function\*\(\)\{yield (\w+)\(WASM\)\}\)\)\}/;
const js = s.replace(m[0], 'WASM').replace(/\n?\/\/# sourceMappingURL=.*\s*$/, '\n'); if (!init.test(js)) throw new Error('init() looks different in this version');
fs.writeFileSync(new URL('rapier.js', V), '/* @dimforge/rapier3d-compat, Apache-2.0, see rapier.LICENSE. Changed by tools/rapier.mjs: the WebAssembly part is in rapier.bin and is handed to init(). */\n' + js.replace(init, 'function $1(w){return $2(this,void 0,void 0,(function*(){yield $3(w)}))}'));
fs.writeFileSync(new URL('rapier.bin', V), zlib.gzipSync(Buffer.from(m[1], 'base64'), { level: 9 }));
