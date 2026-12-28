# The web site and the relay

One Cloudflare Worker on the free plan does both. It hands out the files of the game. And it is the relay: a phone normally talks straight to the big screen, but that does not work in a guest Wi-Fi, over mobile data or with a VPN on, and never with a TV whose browser has no WebRTC. Then the Worker hands the words on. The game tries the straight way first and takes the relay after 2.5 seconds. The Worker keeps nothing and needs no secret, and the game works without the relay.

Two players online meet here as well: `/duel/CODE` is a room for exactly two. The Worker brings them together, and it carries their battle if they find no straight way to each other. A phone as the controller can do without the relay, this mode cannot begin without it.

- `wrangler.jsonc`: the settings. `assets` is the game, `routes` its address. `PAGES` lists who may use the relay from another address: the copy on GitHub Pages and the iPhone app
- `worker.js`: the relay. It only runs for an address that is no file of the game
- `../.assetsignore`: which files are handed out. A new folder of the game has to be named there
- `../_headers`: what a browser may keep without asking

## Put it online

In the Cloudflare dashboard choose **Workers & Pages**, **Create application**, then this GitHub repository, with `iron-mirage-relay` as the name and `relay` as the root directory. From then on Cloudflare puts every change on `main` online by itself.

Or from here, with [Wrangler](https://developers.cloudflare.com/workers/wrangler/), in this folder:

```bash
npx wrangler login
```

```bash
npx wrangler deploy
```

At the end it prints the addresses: the one in `routes` and `https://iron-mirage-relay.NAME.workers.dev`. The game opens at both and finds its relay at the same address. GitHub Pages and the apps have none of their own. For them the first one stands in `RELAY` in `js/room.js`, with `wss://` instead of `https://`; after a change there run `node tools/stamp.mjs`.

## The address

`routes` in `wrangler.jsonc` holds the address of the game. Its domain has to be in the same Cloudflare account. The deploy makes the DNS record and the certificate, and the game and the relay both work there without a change in the code. Another address belongs in that list too: one that was only added in the dashboard goes away with the next deploy.

## A second address

Some internet providers close `workers.dev`. `pages/` is a small Cloudflare Pages project that hands everything on to the Worker, so the same game and the same rooms can be reached at a `pages.dev` address as well. A domain of its own does that better.

In the Cloudflare dashboard choose **Workers & Pages**, **Create application**, at the bottom of the page the link to Cloudflare Pages, then **Import an existing Git repository** and this repository, with

- `iron-mirage-phones` as the project name (not the name of the Worker, or it would call itself)
- no framework and no build command
- `public` as the build output directory
- `relay/pages` as the root directory

There every file counts towards the 100,000 requests of the day.

## Try it here

In this folder:

```bash
npx wrangler dev
```

The game and the relay are both at `http://localhost:8787`.

## What the free plan holds

The files of the game do not count, however many people play. The relay has 100,000 requests a day, and 20 words from a phone or a screen count as one. A phone that steers all the time says about 20 words a second, which makes some 4,000 requests an hour with the answers of the screen: a day holds about 24 hours of one phone, or 12 hours of two. Two players online say about 50 words a second together when all of it goes through the relay (measured, with three bots): some 9,000 requests an hour, or 11 hours a day for everybody together. On the straight way it is next to nothing. Above that the relay stops until midnight UTC, the game stays online and the straight way goes on. It cannot cost anything on this plan.
