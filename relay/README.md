# The relay

A phone normally talks straight to the big screen. That does not work in a guest Wi-Fi, over mobile data or with a VPN on, and never with a TV whose browser has no WebRTC. Then this small Cloudflare Worker hands the words on. The game tries the straight way first and takes the relay after 2.5 seconds. It keeps nothing, needs no secret, and the game works without it.

`worker.js` is all of it, `wrangler.jsonc` its settings. `PAGES` in there lists the sites that may use it.

## Put it online

You need a Cloudflare account on the free plan and [Wrangler](https://developers.cloudflare.com/workers/wrangler/). In this folder:

```bash
npx wrangler login
```

```bash
npx wrangler deploy
```

The last line it prints is the address, `https://iron-mirage-relay.NAME.workers.dev`. Opened in a browser it says "Iron Mirage relay". Write it into `RELAY` in `js/room.js` with `wss://` instead of `https://`, then run `node tools/stamp.mjs`.

Without Wrangler: in the Cloudflare dashboard choose **Workers & Pages**, **Create application**, then this GitHub repository, with `iron-mirage-relay` as the name and `relay` as the root directory. From then on Cloudflare puts every change on `main` online by itself.

## Try it here

```bash
npx wrangler dev --var PAGES:http://localhost:8000
```

Set `RELAY` to `ws://localhost:8787` for that long.

## What the free plan holds

100,000 requests a day, and 20 words from a phone or a screen count as one. A phone that steers all the time says about 20 words a second, which makes some 4,000 requests an hour with the answers of the screen: a day holds about 24 hours of one phone, or 12 hours of two. Above that the relay stops until midnight UTC and the straight way goes on. It cannot cost anything on this plan.
