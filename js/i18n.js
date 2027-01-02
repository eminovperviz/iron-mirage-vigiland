// All player-facing text. English is the default; t(key, vars) falls back EN -> key.
import ru from './lang/ru.js';
import es from './lang/es.js';
import ar from './lang/ar.js';
import zh from './lang/zh.js';
import ja from './lang/ja.js';
import tr from './lang/tr.js';

const EN = {
  'ui.play': 'Fight', 'ui.settings': 'Settings', 'ui.controls': 'Controls', 'ui.skills': 'Skills', 'ui.back': 'Back', 'ui.start': 'Start the fight',
  'ui.resume': 'Resume', 'ui.restart': 'Restart', 'ui.garage': 'Garage', 'ui.quit': 'Main menu', 'ui.again': 'Go again', 'ui.paused': 'Paused', 'ui.close': 'Close',
  'ui.toBattle': 'Next', 'ui.battle': 'Map and rules', 'ui.map': 'Map', 'map.boneyard': 'Aircraft boneyard', 'map.whiteout': 'Whiteout',
  'ui.prev': 'Previous car', 'ui.next': 'Next car', 'ui.cars': 'Choose a car', 'ui.hintMenu': 'Arrow keys: choose · Enter: confirm · Esc: back', 'ui.pause': 'Pause',
  'load.lib': 'Loading the engine', 'load.sky': 'Painting the clouds', 'load.world': 'Parking the dead aircraft', 'load.cars': 'Spraying the cars', 'load.fx': 'Drying the powder', 'load.ready': 'Key turned',
  'err.webgl': 'Your browser does not support WebGL 2', 'err.webglSub': 'The game needs 3D graphics. Update the browser or turn on hardware acceleration in its settings.',
  'err.load': 'The game did not load', 'err.retry': 'Try again',
  'set.lang': 'Language', 'set.quality': 'Graphics', 'set.low': 'Low', 'set.medium': 'Medium', 'set.high': 'High', 'set.qnote': 'Sharpness changes now, the other details when you reopen the game.', 'set.fps': 'Frame rate', 'set.fps30': '30 · runs cooler', 'set.fps60': '60 · smoother', 'set.sfx': 'Sound effects', 'set.engine': 'Engine sound', 'set.music': 'Music', 'set.battle': 'Battle music', 'set.mute': 'Sound', 'set.on': 'On', 'set.off': 'Off',
  'opt.mode': 'Mode', 'opt.duel': 'Last one running', 'opt.survival': 'Waves', 'opt.time': 'Time', 'opt.dusk': 'Sunset', 'opt.noon': 'Noon', 'opt.night': 'Night',
  'opt.diff': 'Difficulty', 'opt.easy': 'Easy', 'opt.normal': 'Normal', 'opt.hard': 'Hard', 'opt.enemies': 'Rivals', 'opt.duelNote': 'Wreck everyone. Be the one still driving.', 'opt.survivalNote': 'Each wave hits harder than the last. How long can you hold?',
  'opt.less': 'Fewer', 'opt.more': 'More', 'opt.heal': 'Healing',
  'ui.two': 'Multiplayer', 'ui.phone': 'Phone as controller', 'ui.players': 'Players', 'ui.player': 'Player {n}', 'opt.bots': 'Bots', 'opt.split': 'Split screen', 'opt.rows': 'Horizontal', 'opt.cols': 'Vertical',
  'two.duel': 'Against each other', 'two.survival': 'Together', 'two.duelNote': 'The first of you to be wrecked loses. Bots attack you both.', 'two.survivalNote': 'Both of you against wave after wave.',
  'two.phone': 'Scan the code with the camera and the phone becomes your controller. The same Wi-Fi works best.', 'two.wait': 'Getting a code for the phones…', 'two.blocked': 'Phones cannot connect right now. Check the internet connection.',
  'two.calls': 'A phone is connecting…', 'two.apart': 'A phone has scanned the code, but the network keeps it away from this screen. Put both on the same home Wi-Fi and turn the phone’s VPN off. A guest Wi-Fi does not work, a phone’s hotspot does.', 'two.mac': 'On a Mac, also let this browser in: System Settings, Privacy & Security, Local Network.', 'two.none': 'This browser cannot connect to phones. Use a gamepad, or open the game on a computer and connect that to the TV.',
  'one.in': 'Phone connected.', 'one.sound': 'For sound, press OK on the remote control once.', 'one.lost': 'The phone has lost its connection. Keep its page open and it comes back, or go on without it.',
  'two.pad': 'Connect it and press A or ✕.', 'two.empty': 'Waiting for a player', 'two.out': 'Free this place', 'two.lost': '{p} has no controller any more. Connect it again, or pick another one under Players.', 'two.onPhone': 'All the buttons are on the phone.', 'two.far': 'Connected over the internet, so a little slower.',
  'two.over': 'Both cars destroyed', 'two.held': 'You held out until wave {n}.', 'msg.out': 'Wrecked', 'msg.outSub': 'You are back with the next wave',
  'dev.phone': 'Phone', 'dev.pad': 'Gamepad', 'dev.padN': 'Gamepad {n}', 'dev.keys': 'Keyboard',
  'net.guestOk': 'You are ready. The fight begins as soon as your friend starts it.', 'net.ready': 'Ready', 'net.back': 'Reconnect', 'net.redial': 'Connecting…', 'net.again': 'Your friend wants a new fight.', 'net.coming': 'Your friend is coming back. The fight goes on in a moment.', 'net.over': 'The connection broke and that fight could not go on. Start a new one here.',
  'ask.stay': 'Stay', 'ask.leave': 'Leave', 'ask.end': 'End the fight', 'ask.drop': 'Discard', 'ask.room': 'Leave the room?', 'ask.two': 'Leave multiplayer?', 'ask.twoNote': 'Both players go back to the main menu.', 'ask.menu': 'You go back to the main menu.', 'ask.both': 'The fight ends for both of you.', 'ask.closes': 'The room closes, and the link you have sent stops working.', 'ask.return': 'You can come back with the same link or code.',
  'ask.fight': 'End this fight?', 'ask.gone': 'The fight you are in now is over for good.', 'ask.over': 'Start this fight over?', 'ask.join': 'Go to your friend’s room?', 'ask.other': 'You leave the room you are in now.', 'ask.layout': 'Leave without saving?', 'ask.layoutNote': 'The buttons go back to where they were.',
  'call.h': 'A friend calls', 'call.text': '{id} invites you to a battle.', 'call.not': 'Not now', 'call.feed': '{id} invites you. Pause to answer.', 'call.by': 'Invite by Player ID', 'call.go': 'Invite', 'call.sign': 'Sign in to invite a friend by Player ID.', 'call.bad': 'A Player ID has eight characters.', 'call.calling': 'Calling…', 'call.rings': 'It rings. Waiting for the answer…', 'call.no': '{id} cannot play now.', 'call.late': '{id} did not answer.', 'call.away': '{id} is not in the game now. Send the link instead.', 'call.none': 'There is no player with this ID.', 'call.self': 'This is your own ID.', 'call.slow': 'Too many calls. Wait a minute.', 'call.off': 'No connection. Try again.',
  'ui.online': 'Play online', 'net.invite': 'Invite a friend', 'net.inviteText': 'Send a link, or call your friend by Player ID. Each of you plays on your own phone or computer.', 'net.open': 'Open a room',
  'net.have': 'I have a code', 'net.haveText': 'Type the six characters your friend has sent you.', 'net.join': 'Join', 'net.bad': 'This is not a code. It has six characters.', 'net.you': 'You', 'net.friend': 'Your friend', 'net.empty': 'Not here yet', 'net.room': 'Room',
  'net.opening': 'Opening a room…', 'net.calling': 'Entering the room…', 'net.server': 'The server does not answer. Check the internet connection.', 'net.alone': 'Send your friend this link or the code, and keep this page open.', 'net.app': 'Open in the app', 'net.share': 'Share', 'net.copy': 'Copy link', 'net.copied': 'Copied',
  'net.text': 'Fight me in Road Grave:', 'net.set': 'Your friend is here. Choose the rules and start.', 'net.guest': 'You are in. Pick a car and press Ready.', 'net.ping': 'Delay {n} ms', 'net.wait': 'Waiting for your friend',
  'net.lost': 'The line to your friend is down. The fight goes on as soon as it is back.', 'net.paused': 'Your friend has paused the fight.', 'net.none': 'There is no room with this code. Ask your friend for a new link.', 'net.full': 'Two players are already in this room.', 'net.newer': 'This room is open in another tab.',
  'net.old': 'The two of you have different versions of the game. Reload the page, or update the app.', 'net.left': 'Your friend has left.', 'net.gone': 'The connection is lost.',
  'pad.look': 'Choose on the big screen', 'pad.connecting': 'Connecting', 'pad.lost': 'Connection lost', 'pad.again': 'Trying to connect again. Keep this page open.', 'pad.full': 'Two players are already in', 'pad.fullSub': 'You can play when one of them leaves.', 'pad.solo': 'One player is already in', 'pad.soloSub': 'To play together, choose Multiplayer on the big screen.',
  'pad.noway': 'No connection', 'pad.wifi': 'Put this phone on the same Wi-Fi as the big screen and turn its VPN off. A guest Wi-Fi does not work.', 'pad.ios': 'On an iPhone, also let this browser in: Settings, Privacy & Security, Local Network.', 'pad.server': 'Check the internet on this phone.', 'pad.moved': 'This phone is playing in another tab', 'pad.ask': 'Enter the code', 'pad.askSub': 'The six characters are on the big screen.',
  'pad.unknown': 'No game has the code {c}. Check it on the big screen.', 'pad.other': 'Another code', 'pad.code': 'Code', 'pad.ok': 'OK', 'pad.del': 'Delete',
  'bolt.name': 'Bolts', 'bolt.prize': 'Prize', 'bolt.upto': 'Prize up to', 'bolt.wave': 'Per wave', 'bolt.part': 'Only part of the prize: you hardly hit your rivals.', 'bolt.get': 'Get Bolts', 'bolt.note': 'Winning brings Bolts, too. Bought ones only save time, and the price is charged once.', 'bolt.sign': 'Sign in with Google first: Bolts you buy are kept in your account, on all your devices.', 'bolt.paid': 'Thank you! The Bolts are in your account.', 'bolt.later': 'Bolts cannot be bought right now. Nothing was charged. Try again later.', 'bolt.guest': 'Guest {n}', 'lock.locked': 'Locked', 'lock.car': 'Win fights to collect Bolts.', 'lock.open': 'Unlock', 'lock.ask': 'Unlock this car?', 'lock.price': '{c}. Price in Bolts: {n}. You have {m}.', 'lock.yours': '{c} is yours!', 'lock.map': 'Locked for now. This map opens later.', 'swap.open': 'Customize', 'cust.tune': 'Upgrades', 'cust.note': 'Upgrades make this car stronger for good, in every mode.', 'pack.paint': 'Packages', 'pack.none': 'As built', 'pack.crimson': 'Crimson', 'pack.gold': 'Gold', 'pack.onyx': 'Onyx', 'pack.has': 'For every car, with nitro to match. A badge by your name.', 'pack.and': 'Also holds {l}.', 'pack.note': 'Supporter packs change the looks only, never the strength of a car. Each is paid once, in full. A bigger one holds the smaller ones.', 'pack.ask': 'Asking Google Play…', 'pack.off': 'Google Play has no packs for this phone right now. Try again later.', 'pack.pending': 'The payment is still on its way. What you have bought comes as soon as it is there.', 'pack.failed': 'Google Play could not finish the purchase. Try again later.', 'pack.thanks': 'Thank you for your support! Sign in, and your packs are on all your devices.', 'pack.app': 'Supporter packs are sold in the Android app. They change the looks only, never the strength of a car.', 'cust.max': 'Max level', 'cust.ask': 'Get this upgrade?', 'cust.price': '{c}. {s}: level {l} of {x}. Price in Bolts: {n}. You have {m}.', 'swap.note': 'A special you get stays with this car for good. The more HP it takes, the more it costs.', 'swap.on': 'In use', 'swap.use': 'Use', 'swap.get': 'Get', 'few.ask': 'Not enough Bolts', 'few.price': 'Price in Bolts: {n}. You have {m}.', 'few.shop': 'You can buy more right now, or win them in fights.', 'bolt.off': 'Google Play does not offer Bolts on this phone yet. Win fights to collect them.', 'swap.ask': 'Get this special?', 'swap.price': '{s} for {c}. Price in Bolts: {n}.',
  'me.h': 'Player', 'me.in': 'Sign in', 'me.ok': 'Saved', 'me.offline': 'Offline', 'me.keep': 'Keep what you win', 'me.guest': 'Keep playing as a guest', 'me.none': 'We keep no name and no e-mail address.', 'me.copy': 'Copy', 'me.won': 'Battles won', 'me.phone': 'Phone', 'me.pc': 'Computer', 'me.tv': 'TV', 'me.why': 'Sign in, and your Bolts and everything you get with them are the same on all your devices. What you have won so far comes along.', 'me.google': 'Sign in with Google', 'me.id': 'Your Player ID. Friends can invite you with it.', 'me.saved': 'Saved to your account.', 'me.saving': 'Saving…', 'me.late': 'No connection. What you win stays on this device and goes to your account later.', 'me.ended': 'You are signed out. Sign in again to keep your Bolts on all your devices.', 'me.failed': 'That did not work. Please try again.', 'me.off': 'Signing in is not possible yet.', 'me.wait': 'Sign in in your browser. It brings you back here.', 'me.scan': 'Scan the code with your phone and sign in there. The phone has to show this number:', 'me.out': 'Sign out', 'me.outAsk': 'Sign out?', 'me.outNote': 'Your Bolts stay in your account. On this device you go on as a new guest.', 'me.later': 'No connection. Sign out when you are online, so that nothing gets lost.', 'me.delete': 'Delete account', 'me.delAsk': 'Delete your account?', 'me.delNote': 'Your Bolts and everything you got with them are gone for good, on all your devices.', 'me.privacy': 'Privacy',
  'stat.speed': 'Speed', 'stat.accel': 'Launch', 'stat.turn': 'Turning', 'stat.armor': 'Armour', 'stat.driver': 'Driver', 'stat.special': 'Special weapon',
  'hud.left': 'Rivals left', 'hud.wave': 'Wave', 'hud.score': 'Score', 'hud.speed': 'KM/H', 'hud.nitro': 'NITRO', 'hud.heat': 'Barrel heat', 'hud.hot': 'Overheated', 'hud.special': 'Special', 'hud.threat': 'Missile incoming', 'hud.empty': 'Weapon empty',
  'dir.n': 'N', 'dir.e': 'E', 'dir.s': 'S', 'dir.w': 'W',
  'w.gun': 'Machine gun', 'w.homing': 'Falcon missile', 'w.rocket': 'Rocket salvo', 'w.mortar': 'Mortar', 'w.mine': 'Mine', 'w.arc': 'Lightning', 'w.cannon': 'Big cannon', 'w.flame': 'Flamethrower', 'w.repair': 'Repair', 'w.nitro': 'Nitro', 'w.special': 'Special weapon', 'w.shield': 'Shield', 'w.power': 'Double damage', 'w.jam': 'Missile jammer',
  'sk.watch': 'Watch', 'sk.arms': 'Weapons', 'sk.cars': 'Cars', 'sk.bonus': 'Bonuses', 'sk.sec': '{n} s', 'sk.rate': '{n} HP/s', 'sk.range': 'Range {n} m', 'sk.blast': 'Blast {n} m', 'sk.pack': '{n} per pickup', 'sk.lands': 'about {n} hit', 'sk.ice': 'Frozen for {n} s', 'sk.kmh': '{n} km/h',
  'sk.gun': 'Endless ammo. Overheats after about {n} s of fire.', 'sk.homing': 'Follows the car in your sight.', 'sk.rocket': 'The rockets fly straight ahead. Best up close.', 'sk.mortar': 'Flies over walls and hits everything around.', 'sk.mine': 'Drops behind you and waits there for {n} s.', 'sk.arc': 'Strikes the nearest rival from the sky. No aiming needed.', 'sk.cannon': 'One heavy shell, straight ahead. Throws the car it hits.', 'sk.flame': 'Burns everything right in front of you.',
  'sk.shield': 'Takes the hits instead of your car until it breaks.', 'sk.power': 'All your hits take twice as many HP.', 'sk.jam': 'Homing missiles cannot follow you.', 'sk.special': 'One more charge for your special weapon.', 'sk.nitro': 'Refills part of your nitro.', 'sk.repair': 'Repairs your car. Only when healing is on.',
  'sk.armsNote': 'Every car can use all of these. More ammunition lies on the road. Ramming takes up to {a} HP, an exploding barrel {b} HP.', 'sk.carsNote': 'The red number is what one use usually takes from one car. You start with {a} charges, get a new one every {s} seconds and can hold {b}.', 'sk.bonusNote': 'Bonuses lie on the road and glow in the colour shown here.', 'sk.less': 'On {d}, a rival takes only {n}% of these HP from you.',
  'res.winner': 'Winner', 'res.winSub': 'The rest are spare parts now.', 'res.lose': 'Car destroyed', 'res.loseSub': 'The desert has added you to its list.', 'res.kills': 'Wrecked', 'res.dmg': 'Damage dealt', 'res.taken': 'Damage taken', 'res.acc': 'Accuracy', 'res.time': 'Time', 'res.wave': 'Wave', 'res.diff': 'Difficulty', 'res.score': 'Score', 'res.best': 'Best', 'res.newbest': 'New best',
  'msg.ready': 'Get ready', 'msg.go': 'Go!', 'msg.wave': 'Wave {n}', 'msg.waveSub': '{n} rivals incoming', 'msg.kill': '{a} wrecked {b}', 'msg.youKill': 'You wrecked {b}', 'msg.selfKill': '{b} blew up on their own', 'msg.wreck': '{b} is wrecked', 'msg.died': 'Your car is wrecked', 'msg.pick': '+ {x}', 'msg.special': 'Special weapon ready', 'msg.shieldDown': 'Shield down', 'msg.warm': 'Phone is warm: 30 fps for now', 'msg.light': 'Slow device: lighter graphics from the next start', 'msg.last': 'Last rival', 'msg.reset': 'Car flipped back', 'msg.frozen': 'Frozen!',
  'key.drive': 'Drive', 'key.brake': 'Handbrake', 'key.nitro': 'Nitro', 'key.gun': 'Machine gun', 'key.fire': 'Selected weapon', 'key.special': 'Special weapon', 'key.swap': 'Swap weapon', 'key.pick': 'Pick weapon', 'key.cam': 'Camera', 'key.look': 'Look back', 'key.reset': 'Flip car back', 'key.pause': 'Pause', 'key.mute': 'Mute',
  'key.space': 'Space', 'key.lmb': 'Left click', 'key.rmb': 'Right click', 'key.wheel': 'Wheel', 'key.arrows': 'Arrows',
  'key.touch': 'On a phone: left thumb steers and drives, the buttons on the right are weapons. Landscape is more comfortable.', 'key.pad': 'Gamepad: RT gas, LT brake, X machine gun, LB weapon, Y special, B nitro, A handbrake.',
  'tb.gun': 'Gun', 'tb.fire': 'Fire', 'tb.special': 'Special', 'tb.nitro': 'Nitro', 'tb.brake': 'Brake', 'tb.swap': 'Swap',
  'tb.gas': 'Gas', 'tb.hand': 'Drift', 'lay.open': 'Customize buttons', 'lay.all': 'All buttons', 'lay.hint': 'Tap one button to size only that one. Drag it to move it.', 'lay.move': 'Drag it, or change its size with − and +.', 'lay.slide': 'Slide your thumb from Gas to Gun to drive and shoot at once.', 'lay.over': 'Two buttons overlap. Move one of them.', 'lay.less': 'Smaller', 'lay.more': 'Larger', 'lay.pedals': 'Gas and brake pedals', 'lay.reset': 'Reset', 'lay.save': 'Save', 'lay.cancel': 'Cancel',

  'car.wolf.name': 'Grey Wolf', 'car.wolf.kind': 'Muscle car', 'car.wolf.driver': 'Jack Volta',
  'car.wolf.bio': 'An electrician who liked the job more after it bit him. Four batteries under the bonnet, one on the paperwork.',
  'car.wolf.special': 'Chain lightning', 'car.wolf.specialText': 'Strikes a nearby car, then jumps to the ones around it.',
  'car.nomad.name': 'Nomad', 'car.nomad.kind': 'Off-road wagon', 'car.nomad.driver': 'Stella Hawk',
  'car.nomad.bio': 'Thirty years an air traffic controller. The airport closed, yet someone still answers the old radio.',
  'car.nomad.special': 'Air strike', 'car.nomad.specialText': 'A jet passes over the target and lays a strip of bombs.',
  'car.hornet.name': 'Hornet', 'car.hornet.kind': 'School bus', 'car.hornet.driver': 'Miss Beatrice',
  'car.hornet.bio': 'Twenty-seven years and never late for class. Knows every back-row troublemaker by mirror.',
  'car.hornet.special': 'Beehive', 'car.hornet.specialText': 'Twelve small missiles find the target on their own.',
  'car.fox.name': 'Desert Fox', 'car.fox.kind': 'Dune buggy', 'car.fox.driver': 'Dusty Rivera',
  'car.fox.bio': 'Never checks the map, because the wind took it. The two have had a score to settle ever since.',
  'car.fox.special': 'Twister', 'car.fox.specialText': 'A whirlwind chases a rival and throws cars into the air.',
  'car.tanker.name': 'Black Gold', 'car.tanker.kind': 'Fuel hauler', 'car.tanker.driver': 'Slow Joe Burns',
  'car.tanker.bio': 'Slowest talker on the rig, fastest to heat up. Kindly asks that you do not smoke nearby.',
  'car.tanker.special': 'Dragon breath', 'car.tanker.specialText': 'Three seconds of unbroken flame. Get close.',
  'car.frost.name': 'Old Man Frost', 'car.frost.kind': 'Ice cream van', 'car.frost.driver': 'Nina Sundae',
  'car.frost.bio': 'Selling ice cream in a desert was bad business. Now she freezes people free of charge.',
  'car.frost.special': 'Frost beam', 'car.frost.specialText': 'Turns the target to ice, stuck for a few seconds.',
  'car.simoom.name': 'Simoom', 'car.simoom.kind': 'GT coupe', 'car.simoom.driver': 'Mira Gale',
  'car.simoom.bio': 'Never looks in the mirror during a race. Says the ones behind have troubles enough.',
  'car.simoom.special': 'Sound barrier', 'car.simoom.specialText': 'The car leaps forward and throws aside whoever is in the way.',
  'car.camel.name': 'Dromedary', 'car.camel.kind': 'Camper pickup', 'car.camel.driver': 'Uncle Walt',
  'car.camel.bio': 'Retired and set off to see the world. At the first stop the world opened fire.',
  'car.camel.special': 'Gas bottles', 'car.camel.specialText': 'Six bottles tumble over the road, bounce and blow up.',
  'car.ibex.name': 'Mountain Goat', 'car.ibex.kind': 'Army 4x4', 'car.ibex.driver': 'Sergeant Cole',
  'car.ibex.bio': 'Nobody told him the war was over. He never asked.',
  'car.ibex.special': 'Rocket rain', 'car.ibex.specialText': 'Twelve rockets come down around the target.',
  'car.hedgehog.name': 'Hedgehog', 'car.hedgehog.kind': 'Small hatchback', 'car.hedgehog.driver': 'Nell the Tailor',
  'car.hedgehog.bio': 'Forty years with a needle. A hand that can thread one holds a wheel just as straight.',
  'car.hedgehog.special': 'Quills', 'car.hedgehog.specialText': 'Twenty-four quills fly out in every direction. Best when surrounded.',
  'car.cosmos.name': 'Cosmos', 'car.cosmos.kind': 'Painted van', 'car.cosmos.driver': 'Professor Nova',
  'car.cosmos.bio': 'When the observatory closed, the telescope moved into the van. The search for a black hole goes on.',
  'car.cosmos.special': 'Black hole', 'car.cosmos.specialText': 'Drags nearby cars in, then blows up.',
  'car.avalanche.name': 'Avalanche', 'car.avalanche.kind': 'Snow breaker', 'car.avalanche.driver': 'Greta Whiteout',
  'car.avalanche.bio': 'Clears mountain passes for a living. Asked for a week by the sea, was sent to the desert instead.',
  'car.avalanche.special': 'Blizzard', 'car.avalanche.specialText': 'A wall of snow and ice rolls ahead. Whoever it hits is frozen for a moment.',
  'car.requiem.name': 'Requiem', 'car.requiem.kind': 'Jet hearse', 'car.requiem.driver': 'Silas Crane',
  'car.requiem.bio': 'An undertaker who hated waiting for business. With the jet engine he gets there before the accident.',
  'car.requiem.special': 'Last rites', 'car.requiem.specialText': 'Five souls rise from the coffin and go through walls to reach the nearest rivals.',
};
const DICT = { en: EN, tr, ru, es, ar, zh, ja };
export const LANGS = { en: 'English', tr: 'Türkçe', ru: 'Русский', es: 'Español', ar: 'العربية', zh: '中文', ja: '日本語' };

// The brand faces have no Cyrillic, Arabic or CJK. Those scripts join the same family names, one language at a time,
// so every font stack (CSS, SVG and canvas) keeps working and Chinese never borrows Japanese glyph shapes.
const CJK = 'U+2018-201F,U+2026,U+00B7,U+3000-30FF,U+3400-9FFF,U+FF00-FFEF';
const FACES = { ru: ['ru-display', 'ru-text', 'U+0400-045F,U+00AB,U+00BB,U+2116'], ar: ['ar-text', 'ar-text', 'U+0600-06FF'], zh: ['zh-text', 'zh-text', CJK], ja: ['ja-text', 'ja-text', CJK] };
let faces = [], lang = 'en';
function loadFaces(l) {
  for (const f of faces) document.fonts.delete(f); faces = []; const F = FACES[l]; if (!F) return;
  const add = (family, file, weight) => { const f = new FontFace(family, `url(${new URL(`../fonts/${file}.woff2`, import.meta.url)})`, { weight, unicodeRange: F[2], display: 'swap' }); document.fonts.add(f); faces.push(f); f.load().catch(() => { /* the system font takes over */ }); };
  add('Racing Sans One', F[0], '400'); add('Saira Stencil One', F[0], '400'); for (const w of ['500', '700']) add('Saira Condensed', F[1], w); // weights must equal the Latin faces to join them
}
export const getLang = () => lang;
export function setLang(l) { if (!DICT[l]) l = 'en'; if (l !== lang || !document.documentElement.dataset.lang) loadFaces(l); lang = l; const h = document.documentElement; h.lang = l === 'zh' ? 'zh-Hans' : l; h.dataset.lang = l; }
export function t(key, vars) {
  let s = DICT[lang][key] ?? EN[key] ?? key;
  if (vars) for (const k in vars) s = s.replaceAll('{' + k + '}', vars[k]);
  return s;
}
// The Turkish dotted i needs the locale to upper-case correctly.
export const up = s => s.toLocaleUpperCase(lang);
