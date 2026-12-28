# Players and Bolts

Everybody who opens the game becomes a guest. `js/player.js` makes the guest and keeps everything about them in one JSON record on the device: `ironmirage.player` in the storage of the browser, or of the app. There is no server yet. This page is the promise that one can take over later without anybody losing anything.

```json
{
  "schema": 1,
  "player": { "id": "7eecbf77-52e5-4e3e-ba08-d7028434ffa4", "kind": "guest", "created": 1798487381830 },
  "ledger": [
    { "id": "…", "at": 1798487386232, "kind": "win", "bolts": 60,
      "battle": { "diff": "hard", "mode": "duel", "map": "boneyard", "time": "dusk", "car": "wolf", "special": "arc",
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

## When there is a server

The record maps to three tables, one row for each thing in it:

```sql
CREATE TABLE player  (id UUID PRIMARY KEY, kind TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, account_id UUID NULL);
CREATE TABLE ledger  (id UUID PRIMARY KEY, player_id UUID NOT NULL REFERENCES player, at TIMESTAMPTZ NOT NULL, received_at TIMESTAMPTZ NOT NULL,
                      kind TEXT NOT NULL, bolts INTEGER NOT NULL, item TEXT NULL, battle JSONB NULL);
CREATE TABLE special (player_id UUID NOT NULL REFERENCES player, car TEXT NOT NULL, special TEXT NOT NULL, at TIMESTAMPTZ NOT NULL, PRIMARY KEY (player_id, car));
```

1. As soon as the device is online, the game sends the player and all entries the server has not confirmed yet. `INSERT … ON CONFLICT (id) DO NOTHING`: a repeated or broken upload does no harm.
2. The server answers with the entries it has and the device does not. Both lists are put together by `id`. For `specials` the later `at` wins.
3. What has been confirmed is noted in a new field of the record. Older games leave it alone (rule 2).
4. A guest who signs in keeps the id: `account_id` is filled in. Two devices of one account have two players, their ledgers are added up.

**Trust.** Anybody can edit a record on their own device. Up to now that only cheats the player's own garage. A server must not believe it blindly: it works out every prize again from `battle`, limits how many wins fit into the time between two entries, and puts a ceiling on what is taken over from before the server. Crystals, which will cost money, must never live in this record: only the server writes them.

## Prizes and prices (`BOLTS` in `js/config.js`)

A win brings 6, 8 or 12 Bolts for each wrecked rival (Easy, Normal, Hard), for five rivals at most. The usual five bring 30, 40 or 60. Waves have no winner and bring none, a duel of two people without bots neither.

| | Bolts | wins on Easy | or Normal | or Hard |
|---|---|---|---|---|
| Desert Fox (it has the Twister) | 1,800 | 60 | 45 | 30 |
| Avalanche | 3,000 | 100 | 75 | 50 |
| Requiem | 3,600 | 120 | 90 | 60 |
| another special for one car | 600 | 20 | 15 | 10 |

Any mix counts, because all of it is one currency. The three cars and the snow map cannot be opened yet, and the game says nothing about their prices. A special that was bought stays with its car, changing back and forth is free. The specials of the locked cars are not for sale: they come with the car.

## Room for stronger cars

Speed, launch, turning and armour of a player's car each have a level, 0 from the factory and 5 at the most (`TUNE` in `js/config.js`: a level adds 2, 4, 3 or 4 percent of the factory figure). A level is a thing like any other: one entry `up:<car>:<speed|accel|turn|armor>:<level>` in the ledger, whatever it was paid with. It counts once the levels below it are there. The battle, the garage and the online mode already use the levels, and the bars in the garage leave room for them. **Nothing sells them yet.** Computer drivers always have factory cars.

An entry paid with Crystals comes from the server, with its own field `crystals` beside `item`. Two devices of one account may both have paid for the same level: the server gives one of the two back.

Where the browser may throw the record away: Safari on an iPhone deletes what a web site stored after seven days of use without a visit to it, and removing the app removes it as well. That ends with the server.
