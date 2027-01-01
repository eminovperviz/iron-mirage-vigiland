// The receipts of Google Play. A purchase in the Android app comes with a signature of Google, which anybody can check with the public licence key of the app. So this server asks Google nothing and keeps no key of its own.
// What it does not learn that way is that somebody got their money back later: they keep the paint, or the Bolts.
const APP = 'com.plaako.roadgrave', bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
let last = '', key = null;

// { data, sign } from the app. What was bought, or null
export async function receipt(pub, proof) {
  const { data, sign } = proof || {}; if (!pub || typeof data !== 'string' || typeof sign !== 'string' || data.length > 4000 || sign.length > 1000) return null;
  try {
    const how = { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-1' }; if (last !== pub) { key = await crypto.subtle.importKey('spki', bytes(pub), how, false, ['verify']); last = pub; } // SHA-1 is what Google signs these with
    if (!await crypto.subtle.verify(how, key, bytes(sign), new TextEncoder().encode(data))) return null;
    const p = JSON.parse(data); return p.packageName === APP && p.purchaseState === 0 && typeof p.productId === 'string' && typeof p.purchaseToken === 'string' && p.purchaseToken.length > 20 ? { product: p.productId, token: p.purchaseToken, at: p.purchaseTime, many: Number.isInteger(p.quantity) && p.quantity > 0 ? p.quantity : 1 } : null; // 0: paid. Anything else is still on its way or called off
  } catch (e) { console.error('play', String(e).slice(0, 200)); return null; }
}
