// Sign in with Google, for the game on the web, in the apps and on a television. Everything under /api. What is kept about a player: players.js
//   GET  /api/login          a browser goes to Google and comes back to /api/google with a session in a cookie
//   GET  /api/login?door=ID  the same for an app or a television, which have asked for a door before (POST /api/start) and pick up their session with its key (POST /api/claim). The browser gets none
//   POST /api/claim with a token   the Android app has no need of a browser: Android itself asks for the account, and Google signs a token with the ID of the door in it
//   POST /api/me, /api/sync, /api/out, /api/delete
//   wss  /api/calls          a line on which a friend can invite this player. A browser cannot give a key along with a socket in any other way than as the name of a protocol: rg, KEY
// Google wants a real browser for its page, and a television has no keyboard: that is what the doors are for.
// Needed once: GOOGLE_ID in wrangler.jsonc and the secret GOOGLE_SECRET in the settings of the Worker. Without them the game has no sign-in and everybody stays a guest.
const KEY = '__Host-rg', WAY = '__Host-rg-way', PASS = '__Host-rg-door', YEAR = 180 * 86400, TAG = /^[A-Z0-9]{10}$/;
const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''), random = () => b64(crypto.getRandomValues(new Uint8Array(32)));
const cookie = (name, value, age) => `${name}=${value}; Path=/; Max-Age=${age}; HttpOnly; Secure; SameSite=Lax`, cookies = req => Object.fromEntries((req.headers.get('Cookie') || '').split(/;\s*/).map(c => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));
const go = (to, ...set) => { const h = new Headers({ Location: to, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' }); for (const c of set) h.append('Set-Cookie', c); return new Response(null, { status: 302, headers: h }); };

// The few words a player reads outside of the game
const WORDS = {
  en: ['Signed in', 'Go back to the game.', 'Back to the game', 'Sign in on the other screen?', 'It has to show this number:', 'Yes, that is my screen', 'No', 'Signed in. Look at the other screen.', 'Not signed in', 'Go back to the game and try again.', 'Say yes only if you have just scanned the code on that screen yourself.', 'Use another account'],
  tr: ['Giriş yapıldı', 'Oyuna geri dön.', 'Oyuna dön', 'Diğer ekranda giriş yapılsın mı?', 'O ekranda şu sayı görünmeli:', 'Evet, bu benim ekranım', 'Hayır', 'Giriş yapıldı. Diğer ekrana bak.', 'Giriş yapılmadı', 'Oyuna dön ve tekrar dene.', 'Yalnızca o ekrandaki kodu az önce kendin taradıysan evet de.', 'Başka hesap kullan'],
  ru: ['Вход выполнен', 'Вернитесь в игру.', 'Вернуться в игру', 'Войти на другом экране?', 'На нём должно быть это число:', 'Да, это мой экран', 'Нет', 'Вход выполнен. Посмотрите на другой экран.', 'Вход не выполнен', 'Вернитесь в игру и попробуйте ещё раз.', 'Подтверждайте, только если вы сами только что отсканировали код на том экране.', 'Выбрать другой аккаунт'],
  es: ['Sesión iniciada', 'Vuelve al juego.', 'Volver al juego', '¿Iniciar sesión en la otra pantalla?', 'Tiene que mostrar este número:', 'Sí, es mi pantalla', 'No', 'Sesión iniciada. Mira la otra pantalla.', 'No se ha iniciado sesión', 'Vuelve al juego e inténtalo de nuevo.', 'Di que sí solo si acabas de escanear tú mismo el código de esa pantalla.', 'Usar otra cuenta'],
  ar: ['تم تسجيل الدخول', 'عد إلى اللعبة.', 'العودة إلى اللعبة', 'هل تريد تسجيل الدخول على الشاشة الأخرى؟', 'يجب أن يظهر عليها هذا الرقم:', 'نعم، هذه شاشتي', 'لا', 'تم تسجيل الدخول. انظر إلى الشاشة الأخرى.', 'لم يتم تسجيل الدخول', 'عد إلى اللعبة وحاول مرة أخرى.', 'وافق فقط إذا مسحت بنفسك الرمز الظاهر على تلك الشاشة قبل قليل.', 'استخدام حساب آخر'],
  ja: ['ログインしました', 'ゲームに戻ってください。', 'ゲームに戻る', 'もう一つの画面でログインしますか？', 'その画面にこの番号が出ているはずです：', 'はい、自分の画面です', 'いいえ', 'ログインしました。もう一つの画面を見てください。', 'ログインしていません', 'ゲームに戻って、もう一度お試しください。', 'その画面のコードを今ご自分で読み取った場合だけ「はい」を選んでください。', '別のアカウントを使う'],
  zh: ['已登录', '请返回游戏。', '返回游戏', '要在另一块屏幕上登录吗？', '那块屏幕上应显示这个数字：', '是，这是我的屏幕', '否', '已登录。请看另一块屏幕。', '未登录', '请返回游戏后重试。', '只有刚才亲自扫描了那块屏幕上的二维码时才选“是”。', '使用其他账号'],
};
const lang = l => Object.hasOwn(WORDS, l) ? l : 'en';
const page = (l, title, body, { open, status = 200, set = [] } = {}) => { // no script: an address can open an app by itself
  const h = new Headers({ 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'same-origin', 'X-Content-Type-Options': 'nosniff', 'X-Robots-Tag': 'noindex', 'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'" }); for (const c of set) h.append('Set-Cookie', c);
  return new Response(`<!DOCTYPE html><html lang="${l}"${l === 'ar' ? ' dir="rtl"' : ''}><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Road Grave</title>${open ? `<meta http-equiv="refresh" content="0;url=${open}">` : ''}
<style>html{background:#0b1214;color:#f3e9d2;font:600 1.15rem/1.45 system-ui,sans-serif}body{min-height:92vh;margin:0;padding:1.2rem;display:grid;place-content:center;justify-items:center;gap:1rem;text-align:center}h1{margin:0;font-size:1.7rem;color:#e8b04a}p{margin:0;max-width:26rem}b{font-size:3rem;letter-spacing:.12em}form{display:flex;flex-wrap:wrap;gap:.8rem;justify-content:center}a.fine{color:#e8b04a}a:not(.fine),button{font:inherit;color:#fff;background:#c8452b;border:2px solid #f3e9d2;border-radius:10px;padding:.8rem 1.4rem;text-decoration:none;cursor:pointer}button.no{background:#1d3a3c}</style>
<h1>${title}</h1>${body}</html>`, { status, headers: h });
};
const sorry = (l, status, set) => { const w = WORDS[l]; return page(l, w[8], `<p>${w[9]}</p>`, { status, set }); };

export async function account(req, env, url) {
  const path = url.pathname.slice(5), site = env.SITE, all = env.PLAYERS.getByName('all', { locationHint: 'weur' }), jar = cookies(req), from = req.headers.get('Origin'), app = from !== url.origin && env.APPS.split(' ').includes(from);
  const on = !!(env.GOOGLE_ID && env.GOOGLE_SECRET) && (app || req.method === 'GET' || url.origin === site); // at another address of the Worker the record of the player would stay behind
  if (path === 'calls') {
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket only\n', { status: 426 }); if (from !== url.origin && !app) return new Response('Only for the game\n', { status: 403 });
    const [name, key] = (req.headers.get('Sec-WebSocket-Protocol') || '').split(/,\s*/), r = await all.fetch('https://players/', { headers: { Upgrade: 'websocket', 'X-Key': (app ? key : jar[KEY]) || '' } }); return new Response(null, { status: 101, webSocket: r.webSocket, headers: name === 'rg' ? { 'Sec-WebSocket-Protocol': 'rg' } : {} });
  }
  if (req.method === 'GET') {
    if (!on) return sorry('en', 503); if (url.origin !== site) return go(site + url.pathname + url.search); // Google knows one address only
    const q = url.searchParams, bye = cookie(WAY, '', 0);
    if (path === 'login') {
      const l = lang(q.get('hl')), door = q.get('door') || ''; if (door && (!TAG.test(door) || !await all.door(door))) return sorry(l, 410);
      const state = random(), proof = random(), challenge = b64(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(proof))), to = new URL(env.GOOGLE_PAGE || 'https://accounts.google.com/o/oauth2/v2/auth');
      to.search = new URLSearchParams({ client_id: env.GOOGLE_ID, response_type: 'code', scope: 'openid email', redirect_uri: site + '/api/google', state, code_challenge: challenge, code_challenge_method: 'S256', prompt: 'select_account', hl: l });
      return go(to, cookie(WAY, [state, proof, l, door].join('.'), 600));
    }
    if (path === 'google') {
      const [state, proof, hl, door] = (jar[WAY] || '').split('.'), l = lang(hl), code = q.get('code'), w = WORDS[l]; if (!state || q.get('state') !== state || !code) return door || !state ? sorry(l, 400, [bye]) : go('/?login=no', bye);
      const who = await google(env, code, proof); if (!who) return door ? sorry(l, 502, [bye]) : go('/?login=no', bye); const back = open => page(l, w[0], `<p>${w[1]}</p><a href="${open}">${w[2]}</a>`, { open, set: [bye, ...set] }), set = [];
      if (!door) { const s = await all.signIn(who); set.push(cookie(KEY, s.key, YEAR)); return back('/?login=yes'); } // by way of a page: Android could hand a redirect from Google to the app
      const d = await all.arrive(door, who); if (!d) return sorry(l, 410, [bye]); if (d.kind === 'app') return back(`roadgrave://open/?login=${d.code}`); return go(`/api/door?id=${door}&hl=${l}`, bye, cookie(PASS, d.code, 600));
    }
    if (path === 'door') {
      const l = lang(q.get('hl')), w = WORDS[l], id = q.get('id') || '', d = TAG.test(id) && jar[PASS] && await all.look(id, jar[PASS]); if (!d) return sorry(l, 410);
      return page(l, w[3], `<p>${w[4]}</p><b>${d.number}</b><p>${w[10]}</p><p>ID ${d.tag.slice(0, 4)}-${d.tag.slice(4)} · <a class="fine" href="/api/login?door=${id}&hl=${l}">${w[11]}</a></p><form method="post" action="/api/door"><input type="hidden" name="id" value="${id}"><input type="hidden" name="hl" value="${l}"><button name="a" value="yes">${w[5]}</button><button class="no" name="a" value="no">${w[6]}</button></form>`);
    }
    return new Response('Not found\n', { status: 404 });
  }

  // ---- what the game itself asks. A page of somebody else has no business here: the cookie does not go along with its calls, and its origin is turned away
  const cors = app ? { 'Access-Control-Allow-Origin': from, Vary: 'Origin' } : {};
  if (from !== url.origin && !app) return new Response('Only for the game\n', { status: 403 });
  if (req.method === 'OPTIONS') return new Response(null, { headers: { ...cors, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'authorization, content-type', 'Access-Control-Max-Age': '86400' } });
  if (req.method !== 'POST') return new Response('POST only\n', { status: 405 });
  if (path === 'door') { const f = await req.formData().catch(() => null), l = lang(f?.get('hl')), id = String(f?.get('id') || ''); const set = [cookie(PASS, '', 0)]; return f?.get('a') === 'yes' && TAG.test(id) && jar[PASS] && await all.confirm(id, jar[PASS]) ? page(l, WORDS[l][7], '', { set }) : sorry(l, 410, set); }
  const say = (o, status = 200, set = []) => { const h = new Headers({ ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); for (const c of set) h.append('Set-Cookie', c); return new Response(JSON.stringify(o), { status, headers: h }); };
  const key = app ? (req.headers.get('Authorization') || '').replace(/^Bearer /, '') : jar[KEY], keep = r => !app && r?.fresh ? [cookie(KEY, key, YEAR)] : [];
  if (+req.headers.get('Content-Length') > 4e5 || !/^application\/json/.test(req.headers.get('Content-Type') || '')) return say({ bad: true }, 400); const text = await req.text(); if (text.length > 4e5) return say({ bad: true }, 413);
  let d; try { d = JSON.parse(text || '{}'); } catch { return say({ bad: true }, 400); } if (!d || typeof d !== 'object') return say({ bad: true }, 400);
  if (path === 'me') { const r = key ? await all.who(key) : null; return say({ on, tag: r?.tag || null }, 200, keep(r)); }
  if (path === 'start') { if (!on) return say({ on }, 503); const r = await all.open(d.kind === 'tv' ? 'tv' : 'app', req.headers.get('CF-Connecting-IP') || ''); return r ? say({ ...r, client: env.GOOGLE_ID, url: `${site}/api/login?door=${r.id}&hl=${lang(d.hl)}` }) : say({ slow: true }, 429); }
  if (path === 'claim') {
    if (d.token !== undefined) { const id = on && await signed(env, d.token), a = id && TAG.test(id.nonce) && await all.arrive(id.nonce, id.sub); if (a?.kind !== 'app') return say({ gone: true }, 410); d.code = a.code; } // only the one who has asked for this very door has the key beside it
    const r = await all.claim(d.key, d.code); return r.key ? say({ tag: r.tag, ...app ? { key: r.key } : {} }, 200, app ? [] : [cookie(KEY, r.key, YEAR)]) : say(r, r.wait ? 202 : 410); }
  if (!key) return say({ out: true }, 401);
  if (path === 'sync') { const r = await all.sync(key, d); return say(r, r.out ? 401 : r.slow ? 429 : r.bad ? 400 : r.other ? 409 : 200, keep(r)); }
  if (path === 'out') { await all.out(key); return say({ ok: true }, 200, app ? [] : [cookie(KEY, '', 0)]); }
  if (path === 'delete') { const ok = d.sure === true && await all.remove(key); return say({ ok }, ok ? 200 : 401, ok && !app ? [cookie(KEY, '', 0)] : []); }
  return say({ bad: true }, 404);
}

const bytes = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)), json = s => JSON.parse(new TextDecoder().decode(bytes(s)));
const ours = (env, id) => ['https://accounts.google.com', 'accounts.google.com'].includes(id.iss) && id.aud === env.GOOGLE_ID && id.exp * 1000 > Date.now() && typeof id.sub === 'string' && !!id.sub;

// The code from the address is worth nothing without the secret. What comes back comes straight from Google over https, so its signature has nothing to add.
async function google(env, code, proof) {
  try {
    const r = await fetch(env.GOOGLE_TOKEN || 'https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ code, client_id: env.GOOGLE_ID, client_secret: env.GOOGLE_SECRET, redirect_uri: env.SITE + '/api/google', grant_type: 'authorization_code', code_verifier: proof }), signal: AbortSignal.timeout(10000) });
    if (!r.ok) { console.error('google', r.status, (await r.text()).slice(0, 200)); return null; }
    const id = json((await r.json()).id_token.split('.')[1]); return ours(env, id) ? id.sub : null;
  } catch (e) { console.error('google', String(e).slice(0, 200)); return null; }
}

// A token that has come by way of the phone: here the signature of Google is what counts. Google changes its keys every few days
let keys = [], asked = 0;
async function signed(env, token) {
  try {
    const [h, p, s] = String(token).split('.'), { alg, kid } = json(h), id = json(p), now = Date.now(); if (alg !== 'RS256' || !ours(env, id)) return null;
    if (now - asked > (keys.some(k => k.kid === kid) ? 36e5 : 6e4)) { asked = now; const r = await fetch(env.GOOGLE_CERTS || 'https://www.googleapis.com/oauth2/v3/certs', { signal: AbortSignal.timeout(10000) }); if (r.ok) keys = (await r.json()).keys; }
    const k = keys.find(k => k.kid === kid && k.kty === 'RSA'); if (!k) { console.error('google', 'no key', String(kid).slice(0, 60)); return null; }
    const rs = { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, key = await crypto.subtle.importKey('jwk', { kty: k.kty, n: k.n, e: k.e }, rs, false, ['verify']); return await crypto.subtle.verify(rs, key, bytes(s), new TextEncoder().encode(`${h}.${p}`)) ? id : null;
  } catch (e) { console.error('google', String(e).slice(0, 200)); return null; }
}
