# The web site, the relay and the accounts

One Cloudflare Worker on the free plan does all three. It hands out the files of the game. It keeps the accounts of players who sign in with Google (see below). And it is the relay: a phone normally talks straight to the big screen, but that does not work in a guest Wi-Fi, over mobile data or with a VPN on, and never with a TV whose browser has no WebRTC. Then the Worker hands the words on. The game tries the straight way first and takes the relay after 2.5 seconds. The relay keeps nothing, and the game works without it.

Two players online meet here as well: `/duel/CODE` is a room for exactly two. The Worker brings them together, and it carries their battle if they find no straight way to each other. A phone as the controller can do without the relay, this mode cannot begin without it.

- `wrangler.jsonc`: the settings. `assets` is the game, `routes` its address. `PAGES` lists who may use the relay from another address: the copy on GitHub Pages and the iPhone app
- `worker.js`: the relay. It only runs for an address that is no file of the game
- `account.js`: the way in with Google, everything under `/api`. `/api/calls` is a socket on which one player invites another by Player ID: it sleeps while nobody calls, and nothing of it is stored. `players.js`: what is kept about a player, in the storage of the Worker itself, so there is no database to set up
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

## Sign in with Google

Once, by the owner of the game:

1. In the [Google Cloud console](https://console.cloud.google.com/auth/overview) make a project and fill in **Google Auth Platform**: the name `Road Grave`, a contact address, **External** as the audience.
2. Under **Branding** give `https://roadgrave.plaako.com/` as the home page, `https://roadgrave.plaako.com/privacy.html` as the privacy policy and `plaako.com` as an authorized domain. Under **Audience** choose **Publish app**, or only test users get in.
3. Under **Clients** make one of the type **Web application** with the redirect address `https://roadgrave.plaako.com/api/google`. This one client serves the web site, both apps and televisions.
4. Put the client ID into `GOOGLE_ID` in `wrangler.jsonc`. It is no secret.
5. In the Cloudflare dashboard open the Worker, **Settings**, **Variables and Secrets**, add `GOOGLE_SECRET` with the type **Secret** and paste the client secret there. Never into a file of this repository.

As long as one of the two is missing, the game says that signing in is not possible yet, and everybody goes on as a guest.

The Android app needs no browser: Android shows the Google accounts of the phone in a sheet of its own (Credential Manager), and Google gives the app a signed token. The game still asks for a door first, because its ID goes into the token as `nonce`: a token opens one door, once. The server checks Google's signature, that the token is for this game (`GOOGLE_ID`), how old it is and the door. For the sheet, Google Cloud needs one more client of the type **Android**, with the package name `com.plaako.roadgrave` and the SHA-1 of the key the app is signed with, one for each key. Without it, and on a phone without Google's services, the app goes on in the browser, as follows.

Any other app cannot show Google's page itself, Google does not allow that. It asks for a door (`/api/start`), opens it in the browser of the phone, and comes back through `roadgrave://open/?login=CODE`. A television shows the door as a QR code, and the phone asks whether both show the same number. The browser that goes through a door is not signed in itself, so the next person on the same phone is asked by Google again.

To look into the accounts: Cloudflare dashboard, **Durable Objects**, `Players`, **Data Studio**. The key of the one object is `all`.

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

The files of the game do not count, however many people play. The relay has 100,000 requests a day, and 20 words from a phone or a screen count as one. A phone that steers all the time says about 20 words a second, which makes some 4,000 requests an hour with the answers of the screen: a day holds about 24 hours of one phone, or 12 hours of two. Two players online say about 50 words a second together when all of it goes through the relay (measured, with three bots): some 9,000 requests an hour, or 11 hours a day for everybody together. On the straight way it is next to nothing. An account asks once at the start of a visit, after each battle and after buying something. Above that the relay stops until midnight UTC, the game stays online and the straight way goes on. It cannot cost anything on this plan.

The storage takes 100,000 written rows a day, and a win is three or four of them: some 25,000 wins a day. 5 GB hold tens of millions of entries. Above the daily limit nothing is lost: the devices keep what they have and send it later. But rooms cannot open either until midnight UTC, they use the same kind of storage.
