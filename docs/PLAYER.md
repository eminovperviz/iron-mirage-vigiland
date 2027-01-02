# Players and Bolts

Everybody who opens the game becomes a guest. `js/player.js` makes the guest and keeps everything about them in one JSON record on the device: `ironmirage.player` in the storage of the browser, or of the app. Whoever signs in with Google has the same Bolts, specials and cars on all their devices: `js/account.js` in the game and `relay/account.js`, `relay/players.js` at the server keep the records equal. Nobody has to sign in.

```json
{
  "schema": 1,
  "player": { "id": "7eecbf77-52e5-4e3e-ba08-d7028434ffa4", "kind": "guest", "created": 1798487381830 },
  "ledger": [
    { "id": "…", "at": 1798487386232, "kind": "win", "bolts": 60,
      "battle": { "f": 2, "part": 1, "diff": "hard", "mode": "duel", "map": "boneyard", "time": "dusk", "car": "wolf", "special": "arc",
                  "rivals": 5, "wrecked": 5, "players": 1, "online": false, "seconds": 312 } },
    { "id": "…", "at": 1798487401118, "kind": "buy", "bolts": -600, "item": "special:wolf:flame" }
  ],
  "specials": { "wolf": { "special": "flame", "at": 1798487401118 } }
}
```

## Rules for the record

1. **It only grows.** No field goes away, gets another name or another meaning. New things get new fields. `schema` goes up only when a program has to do something about old records, and then it reads every older one.
2. **What a version does not know, it keeps.** An older game that meets a newer record writes it back whole.
3. **The ledger is the only truth.** Entries are added, never changed or removed. Bolts are the sum of `bolts`, what the player has is what was bought. Neither number is stored, so they cannot disagree.
4. **Every entry has its own id for good** (UUID, made on the device; a win has the id of its battle). The same entry can arrive twice and counts once.
5. **An entry carries its own amount.** New prices or prizes never touch what has happened.
6. **Things are named, not numbered:** `car:avalanche`, `map:whiteout`, `special:wolf:flame`, `up:wolf:speed:2`. A name is never used again for something else.
7. A record that cannot be read is moved to `ironmirage.player.unread`, not thrown away.

Times are milliseconds since 1970 in UTC, by the clock of the device: good for an order, not as a proof.

## What an account adds to the record

- `account`: `{ "tag": "YP3JF33J", "top": 12 }`. `tag` is the player ID that everybody may see and by which friends invite each other, `top` the number of the last entry this device has heard from the server. `due`: a special was changed and the server does not know it yet. `out`: the server does not know this device any more, the player has to sign in again.
- `n` in an entry: its number at the server. An entry without `n` has not arrived there yet.
- `refused` in an entry: the server did not accept it, so it counts no more. This happens when two devices without a connection both pay for the same thing.

A guest who signs in brings along what was won before. When somebody else signs in on the same device, the record of the first one is put aside as `ironmirage.player.<tag>` until they are back. Signing out waits until the server has everything, then a new guest begins.

## The server

There is no separate database. Everything is in the storage of one Durable Object, `Players`, that belongs to the same Worker as the web site. Its tables are at the top of `relay/players.js`. They follow the rules above: they only grow, a change is a new step in `STEPS`.

| Table | One row for |
|---|---|
| `account` | a person: the number of the Google account, the player ID, first and last visit, the sums of wins and Bolts. No name, no e-mail address |
| `session` | a device that is signed in. Only a hash of its key is kept |
| `player` | the record of a device that has been signed in |
| `ledger` | an entry, with the number `n` it has in this account |
| `special` | the special a car uses |
| `purchase` | what Google Play has sold: a hash of the purchase token, the product, the time. A supporter pack is good for one account, until that is deleted. Bolts are paid out once: their hash stays after the account is gone, without the account |
| `door` | an app or a television that is waiting for its player to sign in, for ten minutes. The browser that goes through it is not signed in afterwards |

After a battle, after buying something and at the start of a visit the device sends the entries the server has not confirmed, and `top`. The server answers with everything after `top`. The same entry can come twice and counts once. For `specials` the later `at` wins.

**Trust.** Anybody can edit the record on their own device, and the battle runs there, too. So the server works out every prize again from `battle`, takes at most 4,000 Bolts from wins for every day of the account (and for up to seven days before it, which a guest brings along), checks the balance before something is bought, and corrects times that cannot be true. That does not prove a win, it only keeps cheating small. Bolts that were bought are safe from that: the server takes them from a receipt with Google's signature and from nothing else.

## Prizes and prices (`BOLTS` in `js/config.js`)

One formula (`prize` in the same file, used by the game and by the server):

`Bolts = level × n × (n + 5) / 50 × part`, rounded

- `level`: 30 on Easy, 40 on Normal, 60 on Hard.
- `n`: the computer drivers in the battle, seven at most. They all drive and shoot at the same time, so each one more is worth more than the one before.
- `part`: 1 for everybody who fights. On Hard the computer drivers wreck each other now and then while somebody just stands there, so a winner who has taken less than half a car of armour from them (`BOLTS.own`, 50 of about 100, times the healing rule of the battle) gets less in proportion.

| Rivals | Easy | Normal | Hard |
|---|---|---|---|
| 1 | 4 | 5 | 7 |
| 2 | 8 | 11 | 17 |
| 3 | 14 | 19 | 29 |
| 4 | 22 | 29 | 43 |
| 5 | 30 | 40 | 60 |
| 6 | 40 | 53 | 79 |
| 7 | 50 | 67 | 101 |

People do not count as rivals: nobody can tell an honest duel of two friends from one that was agreed. So a duel without computer drivers brings nothing. An entry with `"f": 2` was worked out like this. Entries without `f` come from before 1.24 and keep what they brought then: 6, 8 or 12 for each of up to five rivals.

**Waves** have no winner, so every wave that was held brings something, at once: half of what the table says for as many rivals (`BOLTS.wave`), `part` within this wave. It stays when the player is wrecked or leaves in the next one. The entry has `"kind": "wave"` and in `battle` `"f": 3` and the number of the wave, which says how many rivals there were (`waveSize`). It is no win: the player's page does not count it as one. The limit of the day at the server holds for both together.

| Wave, one player | Rivals | Easy | Normal | Hard |
|---|---|---|---|---|
| 1 | 3 | 7 | 10 | 15 |
| 2 | 4 | 11 | 15 | 22 |
| 3 | 5 | 15 | 20 | 30 |
| 4 and later | 6 | 20 | 27 | 40 |

With two players the first wave has four rivals. Two at one screen have one purse, online each device counts for its own player.

What it buys, in wins over five rivals:

| | Bolts | wins on Easy | or Normal | or Hard |
|---|---|---|---|---|
| Desert Fox (it has the Twister) | 1,800 | 60 | 45 | 30 |
| Avalanche | 3,000 | 100 | 75 | 50 |
| Requiem | 3,600 | 120 | 90 | 60 |
| another special for one car, the weakest | 600 | 20 | 15 | 10 |
| the strongest | 1,500 | 50 | 38 | 25 |

Any mix counts, because all of it is one currency. A car is one entry `car:<id>` in the ledger, and it is locked again only if the server refuses that entry: two devices without a connection may have spent the same Bolts. The snow map cannot be opened yet and has no price. A special that was bought stays with its car, changing back and forth is free. The specials of the three rare cars are not for sale: they come with the car. A rare car that has been opened can have the special of any of the ten free cars, like every other car.

The price of a special follows the HP one use usually takes from one car, the figure on the page Skills (`harm()` in `js/config.js`): 600 Bolts for the weakest one that is for sale, 25 more for every HP above it, rounded to 50 (`swapPrice()`). Two that take the same HP cost the same.

| Special | HP | Bolts |
|---|---|---|
| Frost beam | 12 | 600 |
| Gas bottles | 30 | 1,050 |
| Chain lightning, Air strike, Sound barrier | 34 | 1,150 |
| Rocket rain, Quills | 36 | 1,200 |
| Beehive | 45 | 1,450 |
| Dragon breath, Black hole | 48 | 1,500 |

Whoever changes the figures of a special changes its price as well. Up to version 1.17 every special cost 600. What was bought then stays, and the server takes such an entry at the old price if it is from before 6 January 2027 (`DEARER` in `relay/players.js`).

## Stronger cars

Speed, launch, turning and armour of a player's car each have a level, 0 from the factory and 5 at the most (`TUNE` in `js/config.js`: a level adds 2, 4, 3 or 4 percent of the factory figure). A level is a thing like any other: one entry `up:<car>:<speed|accel|turn|armor>:<level>` in the ledger, whatever it was paid with. It counts once the levels below it are there. The battle, the garage and the online mode use the levels. Computer drivers always have factory cars.

The levels cost 100, 150, 200, 250 and 300 Bolts (`BOLTS.up`), the same for all four figures and all cars: 1,000 for one figure, 4,000 for a whole car. The first one is three wins against five rivals on Normal. They are bought one after the other, for a car the player has, and stay with it for good. They count online too, and there is no switch for that: who has played for long may be stronger. The server checks the price, the order and that the car is there; an entry it does not accept gives the Bolts back.

## Bolts for money

Four sizes, sold by Google Play in the Android app (`BOLTS.sale`; the products there are `bolts_500`, `bolts_1800`, `bolts_3800` and `bolts_8000`). They save time, nothing can be had only with them. They are for players who have signed in, because a guest who loses the phone would lose them.

1. The game sells only after the server has said `sells: true`, which means that it has the licence key and can check a receipt.
2. The receipt becomes an entry `{ "id": "gp-…", "kind": "paid", "bolts": 1800, "proof": { "data": "…", "sign": "…" } }`. The Bolts are there at once.
3. The server checks the signature, takes the number from the receipt and writes the hash of the purchase token down. The same receipt never pays again, in no account. An entry it refuses for that reason is also in `spent`.
4. When the entry has its number from the server, or is in `spent`, the app tells Google Play that the purchase is used up (`consumeAsync`). Only then can the same size be bought again. Until then Google Play brings the receipt with every start, so nothing that was paid for gets lost on the way.

The server does not hear of refunds here either.

## Supporter packs

Three packs, sold for money by Google Play in the Android app: Crimson, Gold and Onyx (`COATS` in `js/config.js`; the products there are `pack_crimson`, `pack_gold` and `pack_onyx`). Each one is a coat of paint for every car, nitro of that colour and a star beside the name. A bigger one holds the smaller ones, and each is always paid in full. None makes a car stronger.

- A purchase is an entry `{ "id": "gp-…", "kind": "pack", "bolts": 0, "item": "pack:gold", "proof": { "data": "…", "sign": "…" } }`. `id` comes from the purchase token, `proof` is the receipt as Google has signed it. The server does not send `proof` to other devices.
- `coats`: `{ "wolf": { "coat": "gold", "at": … } }`, what the player has chosen for a car, `""` for the paint it was built with. Without a choice a car wears the biggest pack. It stays on the device.
- The app asks Google Play at every start what the player owns. That counts on this phone, whatever the server says. An entry the server has refused goes there once more with the next start.
- The server checks the signature with the public licence key of the app (`PLAY_KEY` in `relay/wrangler.jsonc`, no secret) and takes the pack from the receipt, not from `item`. It does not hear of refunds: that would need a service account of Google Cloud.
- In a browser and on a television there is nothing to buy. Who has signed in has their packs there, too. The iPhone app does not mention where packs are sold.

Two devices of one account may both have paid for the same level: the server gives one of the two back.

A guest can lose the record: Safari on an iPhone deletes what a web site stored after seven days of use without a visit to it, and removing the app removes it as well. With an account it comes back at the next sign-in.
