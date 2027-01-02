# Road Grave

Car combat in a desert aircraft boneyard. Runs in the browser, no build step.

**Play:** https://roadgrave.plaako.com/

One player, two players at one screen, or two players online, each at home. Thirteen armed cars, three times of day, two modes (last one running, waves), three difficulty levels, healing on or off, seven languages.

## Run it locally

```bash
python3 -m http.server 8080
```

Start it in this folder, then open `http://localhost:8080`. Opening `index.html` as a file does not work: ES modules and WASM need a server.

**After every change to `js/`, `css/` or `vendor/`:**

```bash
node tools/stamp.mjs
```

It gives the changed files a new address (`game.js?v=…`) in `index.html` and `pad.html`. Without it, players who come back within ten minutes of a release may get old and new files mixed, and the game does not start. A page that was left open finds a new release by itself: on the main menu it compares these addresses with the server's and loads again (`js/fresh.js`). The number in the corner of the main menu is `VERSION` in `js/config.js`; the apps carry the same one.

## Controls

| Key | Action |
|---|---|
| W A S D / arrows | drive |
| Space | handbrake |
| Shift | nitro |
| J / left click | machine gun |
| K / right click | selected weapon |
| F | special weapon |
| Q, E, 1-7 | change weapon |
| C, B, R | camera, look back, flip the car back |
| Esc, M | pause, mute |

Gamepad and touch screen work too.

The keys are listed in Settings → Controls. On a touch screen, Settings → Controls is the page where the buttons lie as in a battle: − and + size all of them at once, a tap on one sizes only that one, a drag moves it, and there is a switch for a gas and a brake pedal. It is kept on the device.

The engines have a volume of their own in Settings, also during a battle: Esc, then Settings. At 0 they are off. All three volumes begin at 50.

Whatever would end a battle, leave a room or drop unsaved buttons is asked about first.

## Hit points and skills

The **HP** bar on the panel shows what is left of your car: in four parts, and as a percentage. The bar next to a rival's name shows the same for them.

**Bolts:** everybody starts as a guest. A win brings Bolts by one formula: the harder the level and the more rivals, the more, from 4 for one rival on Easy to 101 for seven on Hard ([the table](docs/PLAYER.md#prizes-and-prices-bolts-in-jsconfigjs)). In the waves every wave that was held brings half of that for as many rivals, at once and for good. How many you have is shown at the top right of every menu page. In the Android app that is also the way to the Bolts for sale, for players who have signed in. Whatever costs more than you have asks first: get Bolts there, fight for them elsewhere, or cancel and stay on the page.

**Customize** in the main menu is the place for everything that changes a car: choose one there, and give it the special of another one for Bolts: the more HP it takes, the more it costs. The tab beside it has the upgrades: speed, launch, turning and armour, five levels each, for 100 to 300 Bolts a level. They stay with the car for good and count in every mode, online too. Desert Fox, Avalanche and Requiem are locked: they can be looked at, the garage shows how many Bolts each one still needs, and with enough of them one press and a question open the car for good. The snow map cannot be opened yet.

**Your account:** your name at the top of the main menu, beside the Bolts, opens the player's page, where you sign in with Google. Then your Bolts and what you got with them are the same in the browser, in the apps and on a television. What you have won as a guest comes along. The same page signs you out or deletes the account.

**Supporter packs:** the Android app sells three packs through Google Play, in **Customize**, **Packages**: Crimson, Gold and Onyx. They change the paint of all cars, the nitro flame and give a star beside the name, never the strength of a car. What is stored about them: [docs/PLAYER.md](docs/PLAYER.md).

**Skills** (main menu, pause) tells what every weapon, special weapon and bonus does, how many hit points it takes, and how strong and fast each car is. The figures come from `js/config.js`, so they always match the battle. **Watch** shows each weapon and each special in a short film, and so does a tap on its icon anywhere in Skills and Customize.

## Play online

Two players, each with the whole screen of their own phone or computer. Choose **Play online**, then **Open a room**, and send your friend the link or the six characters. The friend opens the link, or types the code under **I have a code**. Then pick your cars. The friend presses **Ready**, whoever opened the room chooses map and rules and presses **Start the fight**, and the battle begins when both have done so. The same goes for the next battle and for one that starts over. At the end both screens name the **winner**. **Against each other** or **Together** against the waves, with up to six bots. The browser and the Android app can play with each other.

Two who have signed in can do without a link: type the **Player ID** of the friend into the empty seat, or tap one of the last friends. If the friend has the game open, it rings there, and **Join** brings both into the same room. A battle that goes on over there is not disturbed: the question waits for its pause or its end, for up to a minute.

- The device that opened the room works out the battle, so let the stronger one do it. When that player leaves, the battle is over.
- The game looks for a straight way between the two devices. Where the network does not allow one, everything goes through our relay (`relay/README.md`), a little slower. The room shows the delay.
- A pause holds the battle for both. If the line breaks, the battle waits up to five minutes and goes on by itself; **Reconnect** tries at once.
- When the friend's page or app was closed, **Reconnect** in the main menu leads back into the running battle, up to ten minutes later as long as the other one waits. When it was the page of the player who opened the room, both come back to the room, but that battle is lost.
- Both need the same version of the game. If they differ, the page says so: load it again, or install the new app.

No account, no chat, nothing is stored. The two devices, the relay and the STUN servers of Google and Cloudflare see the IP addresses.

## A phone as the controller, a TV as the screen

One player: choose **Phone as controller** in the main menu and scan the code. The phone turns the pages of the menus, then shows a stick and the buttons. Keyboard and gamepad go on working. If the phone drops out in a battle, the game pauses; it can come back at any time. A second phone waits and becomes player 2 as soon as **Two players** is opened.

In the browser of a TV that page opens by itself, and the game starts in Low (below: Televisions and old phones). It needs a browser from the end of 2021 or later (Chromium 93 or up; older ones get a message) with WebGL 2. Without WebRTC in it a phone can only come in through the relay (below); if there is none, use a gamepad or connect a computer to the TV. A TV plays no sound until somebody has pressed OK on its remote control once.

## Two players at one screen

Choose **Multiplayer** in the main menu. The screen is split, each half belongs to one player: one above the other (**Horizontal**, the default) or side by side (**Vertical**). Pick it under **Split screen** before the battle, or change it at any time in the pause menu. Every player joins with one device and picks a car with left and right on it:

- **Phone:** scan the QR code with the camera, or open `pad.html` and type the six characters. The phone becomes the controller, the picture stays on the big screen.
- **Gamepad:** connect it and press A (✕ on a PlayStation controller).
- **Keyboard:** one half each.

| Action | Left half | Right half |
|---|---|---|
| drive | W A S D | arrows |
| machine gun, weapon, special | F, G, H | `,` `.` `/` |
| nitro, handbrake | left Shift, Space | right Shift, Enter |
| change weapon | Q, E | I, M |
| camera, look back, flip the car back | C, V, R | O, N, L |

**Against each other:** the first player to be wrecked loses, up to six bots can join in. **Together:** both players fight wave after wave, their shots do not hurt each other, and a wrecked partner is back with the next wave.

When a phone or a gamepad drops out, the battle pauses, and the device gets its place back when it returns.

**How phones connect:** the page asks the public PeerJS server (`0.peerjs.com`) to introduce the phone to the big screen. After that the two talk directly to each other over WebRTC. The PeerJS server, and the STUN servers of Google and Cloudflare that tell a device its public address, see the IP addresses of both. PeerJS is a free service and may be down at times; gamepads and the keyboard do not need it. Nothing is sent to the server before somebody opens **Two players** or **Phone as controller** (on a TV that is at once).

Where the network does not let the two reach each other, a phone comes in through our own relay after 2.5 seconds, a little slower, and its player's panel says so. The relay is a small Cloudflare Worker, see `relay/README.md`; the game asks for it where the page came from, GitHub Pages and the apps at the address in `js/room.js`. When it is down, only the straight way is left. If a phone does not get in then, both screens say so after some seconds. The usual reasons:

- a guest Wi-Fi, or one of a hotel or an office, keeps devices apart: use the home Wi-Fi or a phone's hotspot
- the phone is on mobile data or has a VPN on
- macOS 15 or later: allow the browser under System Settings, Privacy & Security, Local Network. The same for Chrome on an iPhone: Settings, Privacy & Security, Local Network. Safari does not need it

The game is always landscape: on a phone held upright the stage turns by 90°, and a tall window gets bars above and below (`js/stage.js`).

## Where it runs

Cloudflare puts `main` online by itself after every merge: one Worker on the free plan hands out the game and is the relay for phones. Its address is https://roadgrave.plaako.com/. The game opens at https://iron-mirage-relay.eminovperviz-903.workers.dev/ as well: copies of it from before the move look for the relay there. `relay/wrangler.jsonc` holds the settings, `.assetsignore` says which files go out, `_headers` what a browser may keep; `relay/README.md` has the rest. GitHub Pages still serves the same branch at the game's first address, and its pages lead on to the new one. Cloudflare puts its visitor counter (Web Analytics: visits and loading times, no cookies) into the game's page at the new address; the switch for it is in the dashboard. The page of the phone controller does not let it run.

## Heat and battery

A phone draws 30 frames a second (60 can be chosen in Settings). The title, the map, the pause and the result screens are drawn once and then left alone, so they cost nothing. `?perf=1` shows frame time, draw calls, triangles, and how long the start took.

What keeps a phone cool in a battle:

- **Fewer pixels:** 600, 720 or 810 lines (Low, Medium, High) instead of all the screen has, and more on a tablet, where they would show. The browser stretches the picture and the last pass sharpens it for that (`QUALITY` in `js/config.js`). Panels and letters are always in full size.
- **No page elements that move with the picture:** each of them makes the browser put the whole screen together anew. So the sight, the arrows, the hit marks and the inside of the radar are painted into the picture (`Marks` in `js/hud.js`), and the other figures look for a change 15 times a second.
- **Sleep between frames:** at 60 as well as at 30, so a 120 Hz screen does not double the work.
- **Nothing twice:** what the camera sees is listed again only when it moves (`js/lod.js`), bots think 30 times a second, and the costly check against driving through walls runs only at nitro speed with a wall ahead (`#ahead` in `js/car.js`).
- **Light sound:** an echo made of a few delays that feed each other instead of a convolution, engine values set 30 times a second and once per block instead of for every sample (`js/audio.js`). No `createIIRFilter`: each one plays seconds of sound through itself when it is made and stops the page for 20 ms and more. A battle has no song unless the player switches it on in Settings; until then its 12 MB are not even made.
- **Heat steps:** an app around the game can call `__G.heat(load, battery)` every ten seconds, with Android's thermal headroom and the battery's temperature. The picture gets smaller in two steps while the phone is warm, the third step holds 30 frames a second, and all of it goes back when the phone has cooled down. Browsers do not tell a page how warm the phone is, so on the web only late frames make the picture smaller.

## Televisions and old phones

A TV has a processor many times slower than a new phone and gives a page some 300 MB. Low is a way of its own for them, not only a smaller picture (`light: true` in `QUALITY`):

- **One simple light** instead of the physical one, worked out for every point from three or four samples (`js/light.js`). Textures that belong together lie in one stack, so nearly everything of a kind goes in one call: about 35 draw calls a picture instead of 72.
- **A car is one call:** body, wheels and loose parts share one buffer, dents are done by the graphics card.
- **Half the memory:** the finest levels of the models are thrown away while they load, normals take four bytes, no list of reflections stays behind.
- **Lighter sound:** half the sampling rate, 14 voices, three engines.
- **Chosen by itself:** on a TV, on phones with a weak graphics card or less than 4 GB. A device in Medium or High whose pictures come late for 12 seconds in a battle is told so and starts one step lighter the next time, once; Settings can always turn it up again.

## Code

- `js/config.js`: every balance number (cars and their upgrades, weapons, difficulty, Bolts, light)
- `js/game.js`: states, rules, main loop
- `js/light.js`: the light way of drawing for televisions and old phones
- `js/view.js`, `js/hud.js`: one player's camera, score and instruments; there are two of each when two play
- `js/player.js`, `js/swap.js`: the player on this device, the Bolts they win and the specials they get for them. `js/shop.js`: what Google Play sells in the Android app, supporter packs and Bolts. `js/account.js`: the player's page, sign in with Google, the same on all devices. `js/icons.js`: the line drawings of the main menu and of that page. What is stored where: [docs/PLAYER.md](docs/PLAYER.md)
- `js/ui.js`, `js/lobby.js`: the menus, and the page where two players join
- `js/online.js`: a battle in two places, what the two devices tell each other; `js/link.js`: the way between them, straight or through the relay; `js/invite.js`: the pages with room, code and link; `js/calls.js`: invitations by Player ID
- `js/guide.js`: the Skills page; `js/watch.js`: the films of the weapons (`assets/clips/`, the apps carry only their pictures)
- `js/input.js`, `js/touch.js`: keyboard, mouse, gamepads and thumbs
- `js/layout.js`: where the thumb controls stand, and the page where the player moves them
- `js/net.js`, `pad.html`, `js/pad.js`, `css/pad.css`: phones as controllers, the big screen's side and the phone's; `js/room.js`: what both have to agree on
- `relay/`: the web site at Cloudflare, the accounts of players who have signed in, and the server for phones that the network keeps away from the screen and for the rooms of two players online
- `.well-known/assetlinks.json`: lets the Android app open the links of friends. Where a phone or a messenger opens them in a browser all the same, the page of the room has the button "Open in the app" (`app()` in `js/invite.js`), which calls the app by its own address, `roadgrave://open/?join=CODE`. It names the key the app is signed with; an app from the Play Store has another one, which has to be added there
- `js/car.js`, `js/vehicles.js`, `js/cars/`: physics, liveries and moving parts
- `js/world.js`, `js/terrain.js`, `js/placed.js`: the arena; what makes one arena different from another is in `js/maps/` (`boneyard.js`, `whiteout.js`: a frozen lake in the mountains)
- `js/weapons.js`, `js/ai.js`, `js/fx.js`, `js/audio.js`
- `js/models.js`, `js/mesh.js`: load and unpack `assets/mesh/*.bin`
- `vendor/rapier.js`, `vendor/rapier.bin`: the physics library, taken apart by `tools/rapier.mjs` so that it downloads and starts faster
- `js/lod.js`: distant objects use fewer triangles, the difference stays under a pixel
- `tools/blender/`: source of every model and texture (Blender Python), `tools/lods.mjs`: levels of detail, `tools/pack.mjs`: packing, `tools/pictures.mjs`: the light pictures the game loads, see `docs/MODELS.md`
- `js/i18n.js`, `js/lang/`: texts, English is the default
- `docs/CONTRACT.md`: how the modules talk to each other

**A new language:** add `js/lang/xx.js`, then list it in `DICT` and `LANGS` in `js/i18n.js`.
The Chinese, Japanese, Arabic and Russian fonts hold only the characters in use. After changing one of those texts, cut the font again, or a new character falls back to the system font.

## iPhone and iPad app

`ios/RoadGrave.xcodeproj` is a small app that plays the same files without a browser. How to run it: [ios/README.md](ios/README.md).

## Credits

three.js (MIT), Rapier (Apache-2.0), PeerJS (MIT), uqr (MIT). Fonts: SIL OFL (`fonts/licenses/`). Models are made by Blender scripts, textures and sounds by code.
