# The relay

A phone normally talks straight to the big screen. That does not work in a guest Wi-Fi, over mobile data or with a VPN on, and never with a TV whose browser has no WebRTC. Then this small Cloudflare Worker hands the words on. The game tries the straight way first and takes the relay after 2.5 seconds. It keeps nothing, needs no secret, and the game works without it.

`worker.js` is all of it, `wrangler.jsonc` its settings. `PAGES` in there lists who may use it: the web site and the iPhone app.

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

## A second address

Some internet providers close `workers.dev`. `pages/` is a small Cloudflare Pages project that hands everything on to the Worker, so the same rooms can be reached at a `pages.dev` address as well.

In the Cloudflare dashboard choose **Workers & Pages**, **Create application**, at the bottom of the page the link to Cloudflare Pages, then **Import an existing Git repository** and this repository, with

- `iron-mirage-phones` as the project name (not the name of the Worker, or it would call itself)
- no framework and no build command
- `public` as the build output directory
- `relay/pages` as the root directory

Opened in a browser, that address says "Iron Mirage relay" too. It counts towards the same free plan.

## Try it here

```bash
npx wrangler dev --var PAGES:http://localhost:8000
```

Set `RELAY` to `ws://localhost:8787` for that long.

## What the free plan holds

100,000 requests a day, and 20 words from a phone or a screen count as one. A phone that steers all the time says about 20 words a second, which makes some 4,000 requests an hour with the answers of the screen: a day holds about 24 hours of one phone, or 12 hours of two. Above that the relay stops until midnight UTC and the straight way goes on. It cannot cost anything on this plan.
