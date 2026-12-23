// All player-facing text. English is the default; t(key, vars) falls back EN -> key.
import ru from './lang/ru.js';
import es from './lang/es.js';
import ar from './lang/ar.js';
import zh from './lang/zh.js';
import ja from './lang/ja.js';
import tr from './lang/tr.js';

const AZ = {
  'ui.tag': 'Hava qəbiristanlığında maşın döyüşü',
  'ui.play': 'Döyüş', 'ui.settings': 'Ayarlar', 'ui.controls': 'İdarəetmə', 'ui.back': 'Geri', 'ui.start': 'Döyüşə başla',
  'ui.resume': 'Davam et', 'ui.restart': 'Yenidən başla', 'ui.garage': 'Qaraj', 'ui.quit': 'Əsas menyu', 'ui.again': 'Bir də', 'ui.paused': 'Fasilə', 'ui.close': 'Bağla',
  'ui.toBattle': 'Davam', 'ui.battle': 'Xəritə və qaydalar', 'ui.map': 'Xəritə', 'map.boneyard': 'Təyyarə qəbiristanlığı',
  'ui.prev': 'Əvvəlki maşın', 'ui.next': 'Növbəti maşın', 'ui.cars': 'Maşın seçimi', 'ui.hintMenu': 'Ox düymələri: seç · Enter: təsdiq · Esc: geri', 'ui.pause': 'Fasilə',
  'load.lib': 'Mühərrik yüklənir', 'load.sky': 'Buludlar çəkilir', 'load.world': 'Təyyarələr qəbiristanlığa düzülür', 'load.cars': 'Maşınlar rənglənir', 'load.fx': 'Barıt qurudulur', 'load.ready': 'Açar buruldu',
  'err.webgl': 'Brauzeriniz WebGL 2-ni dəstəkləmir', 'err.webglSub': 'Oyun 3D qrafika istəyir. Brauzeri yeniləyin və ya ayarlarda aparat sürətləndirməsini yandırın.',
  'err.load': 'Oyun yüklənmədi', 'err.retry': 'Yenidən yoxla',
  'set.lang': 'Dil', 'set.quality': 'Qrafika', 'set.low': 'Aşağı', 'set.medium': 'Orta', 'set.high': 'Yüksək', 'set.qnote': 'Aydınlıq dərhal dəyişir, qalan detallar oyunu yenidən açanda.', 'set.fps': 'Kadr tezliyi', 'set.fps30': '30 · az qızır', 'set.fps60': '60 · daha axıcı', 'set.sfx': 'Səs effektləri', 'set.music': 'Musiqi', 'set.mute': 'Səs', 'set.on': 'Açıq', 'set.off': 'Bağlı',
  'opt.mode': 'Rejim', 'opt.duel': 'Son sağ qalan', 'opt.survival': 'Dalğalar', 'opt.time': 'Vaxt', 'opt.dusk': 'Qürub', 'opt.noon': 'Günorta', 'opt.night': 'Gecə',
  'opt.diff': 'Çətinlik', 'opt.easy': 'Asan', 'opt.normal': 'Normal', 'opt.hard': 'Sərt', 'opt.enemies': 'Rəqib sayı', 'opt.duelNote': 'Hamını məhv et, tək sən qal.', 'opt.survivalNote': 'Hər dalğa əvvəlkindən ağır gəlir. Nə qədər dözərsən?',
  'opt.less': 'Azalt', 'opt.more': 'Artır',
  'stat.speed': 'Sürət', 'stat.accel': 'Təkan', 'stat.turn': 'Dönüş', 'stat.armor': 'Zireh', 'stat.driver': 'Sürücü', 'stat.special': 'Xüsusi silah',
  'hud.left': 'Rəqib qalıb', 'hud.wave': 'Dalğa', 'hud.score': 'Xal', 'hud.armor': 'ZİREH', 'hud.speed': 'KM/S', 'hud.nitro': 'NİTRO', 'hud.heat': 'Lülə istiliyi', 'hud.hot': 'Lülə qızıb', 'hud.special': 'Xüsusi', 'hud.threat': 'Raket gəlir', 'hud.empty': 'Silah boşdur',
  'dir.n': 'Şm', 'dir.e': 'Şr', 'dir.s': 'C', 'dir.w': 'Q',
  'w.gun': 'Pulemyot', 'w.homing': 'Şahin raketi', 'w.rocket': 'Dördlü raket', 'w.mortar': 'Minaatan', 'w.mine': 'Mina', 'w.repair': 'Təmir', 'w.nitro': 'Nitro', 'w.special': 'Xüsusi silah', 'w.shield': 'Qalxan', 'w.power': 'İkiqat zərər', 'w.jam': 'Raket yayındıran',
  'res.win': 'Meydan sənindir', 'res.winSub': 'Qalanlar metal qırıntısına çevrildi.', 'res.lose': 'Maşın məhv oldu', 'res.loseSub': 'Səhra səni də siyahıya yazdı.', 'res.kills': 'Məhv edilən', 'res.dmg': 'Vurulan ziyan', 'res.taken': 'Alınan ziyan', 'res.acc': 'Dəqiqlik', 'res.time': 'Vaxt', 'res.wave': 'Dalğa', 'res.diff': 'Çətinlik', 'res.score': 'Xal', 'res.best': 'Rekord', 'res.newbest': 'Yeni rekord',
  'msg.ready': 'Hazır ol', 'msg.go': 'Başla!', 'msg.wave': 'Dalğa {n}', 'msg.waveSub': '{n} rəqib yaxınlaşır', 'msg.kill': '{a} məhv etdi: {b}', 'msg.youKill': 'Məhv etdin: {b}', 'msg.selfKill': '{b} özünü partlatdı', 'msg.wreck': '{b} məhv oldu', 'msg.died': 'Maşının məhv oldu', 'msg.pick': '+ {x}', 'msg.special': 'Xüsusi silah hazırdır', 'msg.shieldDown': 'Qalxan sındı', 'msg.last': 'Son rəqib', 'msg.reset': 'Maşın düzəldildi', 'msg.frozen': 'Dondun!',
  'key.drive': 'Sür', 'key.brake': 'Əl əyləci', 'key.nitro': 'Nitro', 'key.gun': 'Pulemyot', 'key.fire': 'Seçilmiş silah', 'key.special': 'Xüsusi silah', 'key.swap': 'Silahı dəyiş', 'key.pick': 'Silahı seç', 'key.cam': 'Kamera', 'key.look': 'Arxaya bax', 'key.reset': 'Maşını düzəlt', 'key.pause': 'Fasilə', 'key.mute': 'Səsi bağla',
  'key.space': 'Boşluq', 'key.lmb': 'Sol klik', 'key.rmb': 'Sağ klik', 'key.wheel': 'Təkər', 'key.arrows': 'Oxlar',
  'key.touch': 'Telefonda: sol barmaq sükan və qaz, sağdakı düymələr silahlardır. Ekranı yan tutmaq daha rahatdır.', 'key.pad': 'Gamepad: RT qaz, LT əyləc, X pulemyot, LB silah, Y xüsusi, B nitro, A əl əyləci.',
  'tb.gun': 'Atəş', 'tb.fire': 'Silah', 'tb.special': 'Xüsusi', 'tb.nitro': 'Nitro', 'tb.brake': 'Əyləc', 'tb.swap': 'Dəyiş',

  'car.wolf.name': 'Boz Qurd', 'car.wolf.kind': 'Yol maşını', 'car.wolf.driver': 'Tural Şimşək',
  'car.wolf.bio': 'Elektrik ustası idi, cərəyan vurandan sonra işini daha çox sevdi. Kapotun altında dörd akkumulyator var, sənədlərdə biri yazılıb.',
  'car.wolf.special': 'İldırım zənciri', 'car.wolf.specialText': 'Yaxındakı maşına çaxır, oradan başqalarına sıçrayır.',
  'car.nomad.name': 'Köçəri', 'car.nomad.kind': 'Yolsuzluq universalı', 'car.nomad.driver': 'Solmaz Qartal',
  'car.nomad.bio': 'Otuz il hava limanında dispetçer işləyib. Liman bağlandı, amma köhnə radiosuna hələ də kimsə cavab verir.',
  'car.nomad.special': 'Hava zərbəsi', 'car.nomad.specialText': 'Təyyarə hədəfin üstündən keçir və bomba zolağı salır.',
  'car.hornet.name': 'Eşşəkarısı', 'car.hornet.kind': 'Məktəb avtobusu', 'car.hornet.driver': 'Rübabə müəllimə',
  'car.hornet.bio': 'İyirmi yeddi ildə bir dərsə də gecikməyib. Arxa sırada səs salanı güzgüdən tanıyır.',
  'car.hornet.special': 'Arı pətəyi', 'car.hornet.specialText': 'On iki kiçik raket hədəfi özü tapır.',
  'car.fox.name': 'Çöl Tülküsü', 'car.fox.kind': 'Qum baqqisi', 'car.fox.driver': 'Elçin Tozanaq',
  'car.fox.bio': 'Xəritəyə baxmır, çünki xəritəsini külək aparıb. O gündən küləklə aralarında hesab var.',
  'car.fox.special': 'Qasırğa', 'car.fox.specialText': 'Rəqibin ardınca gedən burulğan maşınları göyə qaldırır.',
  'car.tanker.name': 'Qara Qızıl', 'car.tanker.kind': 'Neft daşıyan', 'car.tanker.driver': 'Usta Kərim',
  'car.tanker.bio': 'Buruqda ən yavaş danışan, ən tez qızışan adam. Xahiş edir ki, yanında siqaret çəkməyəsiniz.',
  'car.tanker.special': 'Əjdaha nəfəsi', 'car.tanker.specialText': 'Üç saniyə fasiləsiz alov püskürür. Yaxın məsafə silahıdır.',
  'car.frost.name': 'Şaxta Baba', 'car.frost.kind': 'Dondurma furqonu', 'car.frost.driver': 'Nərgiz Plombir',
  'car.frost.bio': 'Səhrada dondurma satmaq pis biznes çıxdı. İndi müştəriləri pulsuz dondurur.',
  'car.frost.special': 'Şaxta şüası', 'car.frost.specialText': 'Hədəfi buza çevirir, bir neçə saniyə tərpənə bilmir.',
  'car.simoom.name': 'Samum', 'car.simoom.kind': 'Yarış kupesi', 'car.simoom.driver': 'Aytən Külək',
  'car.simoom.bio': 'Yarışda heç vaxt güzgüyə baxmır. Deyir ki, arxada qalanların öz dərdi özünə bəsdir.',
  'car.simoom.special': 'Səs səddi', 'car.simoom.specialText': 'Maşın irəli atılır və yolundakı hər kəsi kənara sovurur.',
  'car.camel.name': 'Dəvə', 'car.camel.kind': 'Kemper pikap', 'car.camel.driver': 'Həsən dayı',
  'car.camel.bio': 'Təqaüdə çıxıb dünyanı gəzməyə yollandı. İlk dayanacaqda dünya ona atəş açdı.',
  'car.camel.special': 'Qaz balonları', 'car.camel.specialText': 'Altı balon yola səpilir, sıçrayır və partlayır.',
  'car.ibex.name': 'Dağ Keçisi', 'car.ibex.kind': 'Hərbi yolsuzluq maşını', 'car.ibex.driver': 'Çavuş Vəli',
  'car.ibex.bio': 'Müharibənin bitdiyini ona heç kim deməyib. O da soruşmayıb.',
  'car.ibex.special': 'Raket yağışı', 'car.ibex.specialText': 'On iki raket hədəfin başına yağır.',
  'car.hedgehog.name': 'Kirpi', 'car.hedgehog.kind': 'Kiçik hetçbek', 'car.hedgehog.driver': 'Dərzi Qəmər',
  'car.hedgehog.bio': 'Qırx il iynə ilə işləyib. Sapı iynədən keçirən əl sükanı da düz tutur.',
  'car.hedgehog.special': 'Tikan yağışı', 'car.hedgehog.specialText': 'İyirmi dörd tikan hər tərəfə uçur. Mühasirəyə düşəndə işə yarayır.',
  'car.cosmos.name': 'Kosmos', 'car.cosmos.kind': 'Naxışlı furqon', 'car.cosmos.driver': 'Professor Ulduz',
  'car.cosmos.bio': 'Rəsədxana bağlananda teleskopu furqona yığdı. Qara dəliyi hələ də axtarır.',
  'car.cosmos.special': 'Qara dəlik', 'car.cosmos.specialText': 'Yaxındakı maşınları özünə çəkir, sonra partlayır.',
};
const EN = {
  'ui.tag': 'Car combat in an aircraft boneyard',
  'ui.play': 'Fight', 'ui.settings': 'Settings', 'ui.controls': 'Controls', 'ui.back': 'Back', 'ui.start': 'Start the fight',
  'ui.resume': 'Resume', 'ui.restart': 'Restart', 'ui.garage': 'Garage', 'ui.quit': 'Main menu', 'ui.again': 'Go again', 'ui.paused': 'Paused', 'ui.close': 'Close',
  'ui.toBattle': 'Next', 'ui.battle': 'Map and rules', 'ui.map': 'Map', 'map.boneyard': 'Aircraft boneyard',
  'ui.prev': 'Previous car', 'ui.next': 'Next car', 'ui.cars': 'Choose a car', 'ui.hintMenu': 'Arrow keys: choose · Enter: confirm · Esc: back', 'ui.pause': 'Pause',
  'load.lib': 'Loading the engine', 'load.sky': 'Painting the clouds', 'load.world': 'Parking the dead aircraft', 'load.cars': 'Spraying the cars', 'load.fx': 'Drying the powder', 'load.ready': 'Key turned',
  'err.webgl': 'Your browser does not support WebGL 2', 'err.webglSub': 'The game needs 3D graphics. Update the browser or turn on hardware acceleration in its settings.',
  'err.load': 'The game did not load', 'err.retry': 'Try again',
  'set.lang': 'Language', 'set.quality': 'Graphics', 'set.low': 'Low', 'set.medium': 'Medium', 'set.high': 'High', 'set.qnote': 'Sharpness changes now, the other details when you reopen the game.', 'set.fps': 'Frame rate', 'set.fps30': '30 · runs cooler', 'set.fps60': '60 · smoother', 'set.sfx': 'Sound effects', 'set.music': 'Music', 'set.mute': 'Sound', 'set.on': 'On', 'set.off': 'Off',
  'opt.mode': 'Mode', 'opt.duel': 'Last one running', 'opt.survival': 'Waves', 'opt.time': 'Time', 'opt.dusk': 'Sunset', 'opt.noon': 'Noon', 'opt.night': 'Night',
  'opt.diff': 'Difficulty', 'opt.easy': 'Easy', 'opt.normal': 'Normal', 'opt.hard': 'Hard', 'opt.enemies': 'Rivals', 'opt.duelNote': 'Wreck everyone. Be the one still driving.', 'opt.survivalNote': 'Each wave hits harder than the last. How long can you hold?',
  'opt.less': 'Fewer', 'opt.more': 'More',
  'stat.speed': 'Speed', 'stat.accel': 'Launch', 'stat.turn': 'Turning', 'stat.armor': 'Armour', 'stat.driver': 'Driver', 'stat.special': 'Special weapon',
  'hud.left': 'Rivals left', 'hud.wave': 'Wave', 'hud.score': 'Score', 'hud.armor': 'ARMOUR', 'hud.speed': 'KM/H', 'hud.nitro': 'NITRO', 'hud.heat': 'Barrel heat', 'hud.hot': 'Overheated', 'hud.special': 'Special', 'hud.threat': 'Missile incoming', 'hud.empty': 'Weapon empty',
  'dir.n': 'N', 'dir.e': 'E', 'dir.s': 'S', 'dir.w': 'W',
  'w.gun': 'Machine gun', 'w.homing': 'Falcon missile', 'w.rocket': 'Rocket salvo', 'w.mortar': 'Mortar', 'w.mine': 'Mine', 'w.repair': 'Repair', 'w.nitro': 'Nitro', 'w.special': 'Special weapon', 'w.shield': 'Shield', 'w.power': 'Double damage', 'w.jam': 'Missile jammer',
  'res.win': 'The field is yours', 'res.winSub': 'The rest are spare parts now.', 'res.lose': 'Car destroyed', 'res.loseSub': 'The desert has added you to its list.', 'res.kills': 'Wrecked', 'res.dmg': 'Damage dealt', 'res.taken': 'Damage taken', 'res.acc': 'Accuracy', 'res.time': 'Time', 'res.wave': 'Wave', 'res.diff': 'Difficulty', 'res.score': 'Score', 'res.best': 'Best', 'res.newbest': 'New best',
  'msg.ready': 'Get ready', 'msg.go': 'Go!', 'msg.wave': 'Wave {n}', 'msg.waveSub': '{n} rivals incoming', 'msg.kill': '{a} wrecked {b}', 'msg.youKill': 'You wrecked {b}', 'msg.selfKill': '{b} blew up on their own', 'msg.wreck': '{b} is wrecked', 'msg.died': 'Your car is wrecked', 'msg.pick': '+ {x}', 'msg.special': 'Special weapon ready', 'msg.shieldDown': 'Shield down', 'msg.last': 'Last rival', 'msg.reset': 'Car flipped back', 'msg.frozen': 'Frozen!',
  'key.drive': 'Drive', 'key.brake': 'Handbrake', 'key.nitro': 'Nitro', 'key.gun': 'Machine gun', 'key.fire': 'Selected weapon', 'key.special': 'Special weapon', 'key.swap': 'Swap weapon', 'key.pick': 'Pick weapon', 'key.cam': 'Camera', 'key.look': 'Look back', 'key.reset': 'Flip car back', 'key.pause': 'Pause', 'key.mute': 'Mute',
  'key.space': 'Space', 'key.lmb': 'Left click', 'key.rmb': 'Right click', 'key.wheel': 'Wheel', 'key.arrows': 'Arrows',
  'key.touch': 'On a phone: left thumb steers and drives, the buttons on the right are weapons. Landscape is more comfortable.', 'key.pad': 'Gamepad: RT gas, LT brake, X machine gun, LB weapon, Y special, B nitro, A handbrake.',
  'tb.gun': 'Gun', 'tb.fire': 'Fire', 'tb.special': 'Special', 'tb.nitro': 'Nitro', 'tb.brake': 'Brake', 'tb.swap': 'Swap',

  'car.wolf.name': 'Grey Wolf', 'car.wolf.kind': 'Muscle car', 'car.wolf.driver': 'Tural Shimshek',
  'car.wolf.bio': 'An electrician who liked the job more after it bit him. Four batteries under the bonnet, one on the paperwork.',
  'car.wolf.special': 'Chain lightning', 'car.wolf.specialText': 'Strikes a nearby car, then jumps to the ones around it.',
  'car.nomad.name': 'Nomad', 'car.nomad.kind': 'Off-road wagon', 'car.nomad.driver': 'Solmaz Gartal',
  'car.nomad.bio': 'Thirty years an air traffic controller. The airport closed, yet someone still answers the old radio.',
  'car.nomad.special': 'Air strike', 'car.nomad.specialText': 'A jet passes over the target and lays a strip of bombs.',
  'car.hornet.name': 'Hornet', 'car.hornet.kind': 'School bus', 'car.hornet.driver': 'Miss Rubaba',
  'car.hornet.bio': 'Twenty-seven years and never late for class. Knows every back-row troublemaker by mirror.',
  'car.hornet.special': 'Beehive', 'car.hornet.specialText': 'Twelve small missiles find the target on their own.',
  'car.fox.name': 'Desert Fox', 'car.fox.kind': 'Dune buggy', 'car.fox.driver': 'Elchin Tozanag',
  'car.fox.bio': 'Never checks the map, because the wind took it. The two have had a score to settle ever since.',
  'car.fox.special': 'Twister', 'car.fox.specialText': 'A whirlwind chases a rival and throws cars into the air.',
  'car.tanker.name': 'Black Gold', 'car.tanker.kind': 'Fuel hauler', 'car.tanker.driver': 'Master Karim',
  'car.tanker.bio': 'Slowest talker on the rig, fastest to heat up. Kindly asks that you do not smoke nearby.',
  'car.tanker.special': 'Dragon breath', 'car.tanker.specialText': 'Three seconds of unbroken flame. Get close.',
  'car.frost.name': 'Old Man Frost', 'car.frost.kind': 'Ice cream van', 'car.frost.driver': 'Nargiz Plombir',
  'car.frost.bio': 'Selling ice cream in a desert was bad business. Now she freezes people free of charge.',
  'car.frost.special': 'Frost beam', 'car.frost.specialText': 'Turns the target to ice, stuck for a few seconds.',
  'car.simoom.name': 'Simoom', 'car.simoom.kind': 'GT coupe', 'car.simoom.driver': 'Aytan Kulak',
  'car.simoom.bio': 'Never looks in the mirror during a race. Says the ones behind have troubles enough.',
  'car.simoom.special': 'Sound barrier', 'car.simoom.specialText': 'The car leaps forward and throws aside whoever is in the way.',
  'car.camel.name': 'Camel', 'car.camel.kind': 'Camper pickup', 'car.camel.driver': 'Uncle Hasan',
  'car.camel.bio': 'Retired and set off to see the world. At the first stop the world opened fire.',
  'car.camel.special': 'Gas bottles', 'car.camel.specialText': 'Six bottles tumble over the road, bounce and blow up.',
  'car.ibex.name': 'Mountain Goat', 'car.ibex.kind': 'Army 4x4', 'car.ibex.driver': 'Sergeant Vali',
  'car.ibex.bio': 'Nobody told him the war was over. He never asked.',
  'car.ibex.special': 'Rocket rain', 'car.ibex.specialText': 'Twelve rockets come down around the target.',
  'car.hedgehog.name': 'Hedgehog', 'car.hedgehog.kind': 'Small hatchback', 'car.hedgehog.driver': 'Gamar the Tailor',
  'car.hedgehog.bio': 'Forty years with a needle. A hand that can thread one holds a wheel just as straight.',
  'car.hedgehog.special': 'Quills', 'car.hedgehog.specialText': 'Twenty-four quills fly out in every direction. Best when surrounded.',
  'car.cosmos.name': 'Cosmos', 'car.cosmos.kind': 'Painted van', 'car.cosmos.driver': 'Professor Ulduz',
  'car.cosmos.bio': 'When the observatory closed, the telescope moved into the van. The search for a black hole goes on.',
  'car.cosmos.special': 'Black hole', 'car.cosmos.specialText': 'Drags nearby cars in, then blows up.',
};
const DICT = { en: EN, az: AZ, tr, ru, es, ar, zh, ja };
export const LANGS = { en: 'English', az: 'Azərbaycan', tr: 'Türkçe', ru: 'Русский', es: 'Español', ar: 'العربية', zh: '中文', ja: '日本語' };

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
export function setLang(l) { if (!DICT[l]) return; if (l !== lang || !document.documentElement.dataset.lang) loadFaces(l); lang = l; const h = document.documentElement; h.lang = l === 'zh' ? 'zh-Hans' : l; h.dataset.lang = l; brand(l === 'az'); }
// the logo leads with the name in the reader's own language
function brand(az) { const N = az ? { a: 'DƏMİR', b: 'SƏRAB', c: 'IRON MIRAGE' } : { a: 'IRON', b: 'MIRAGE', c: 'DƏMİR SƏRAB' }; document.querySelectorAll?.('[data-logo]').forEach(e => { const k = e.dataset.logo; e.textContent = N[k]; if (k === 'b') e.setAttribute('font-size', az ? 216 : 186); }); document.title = az ? 'Dəmir Sərab' : 'Iron Mirage'; }
export function t(key, vars) {
  let s = DICT[lang][key] ?? EN[key] ?? key;
  if (vars) for (const k in vars) s = s.replaceAll('{' + k + '}', vars[k]);
  return s;
}
// Turkic dotted i needs the locale to upper-case correctly.
export const up = s => s.toLocaleUpperCase(lang);
