# Iron Mirage (Dəmir Sərab)

Səhrada, təyyarə qəbiristanlığında maşın döyüşü. Brauzerdə işləyir, build addımı yoxdur.

## Lokal işə salmaq

```bash
cd iron-mirage && python3 -m http.server 8080
```

Sonra `http://localhost:8080` ünvanını aç. `file://` ilə açılmır (ES modullar və WASM server istəyir).

## İdarəetmə

| Düymə | İş |
|---|---|
| W A S D / oxlar | sür |
| Boşluq | əl əyləci |
| Shift | nitro |
| J / sol klik | pulemyot |
| K / sağ klik | seçilmiş silah |
| F | xüsusi silah |
| Q, E, 1–4 | silahı dəyiş |
| C, B, R | kamera, arxaya bax, maşını düzəlt |
| Esc, M | fasilə, səs |

Gamepad və toxunma ekranı da dəstəklənir.

Telefonda oyun 30 FPS ilə işləyir (Settings-də 60 seçmək olar), fasilə, başlıq, xəritə və nəticə ekranlarında heç nə çəkilmir. `?perf=1` kadr vaxtını və çəkiliş sayını göstərir.

Oyun həmişə landscape-dir: telefon dik tutulanda səhnə 90° çevrilir, hündür pəncərədə isə üstdən və altdan zolaq qalır (`js/stage.js`).

## Kod xəritəsi

- `js/config.js`: bütün balans rəqəmləri (maşın, silah, çətinlik, işıq)
- `js/game.js`: vəziyyətlər, qaydalar, kamera, əsas dövrə
- `js/car.js`, `js/vehicles.js`: fizika və modellər
- `js/world.js`, `js/terrain.js`, `js/placed.js`: arena
- `js/models.js`: `assets/models/*.bin` fayllarını yükləyir
- `js/lod.js`: uzaq obyektlər daha az üçbucaqla çəkilir, fərq bir pikseldən kiçikdir
- `tools/blender/`: bütün modellərin və teksturaların mənbəyi (Blender Python), `tools/lods.mjs`: LOD səviyyələri və sıxılma, bax `docs/MODELS.md`
- `js/weapons.js`, `js/ai.js`, `js/fx.js`, `js/audio.js`
- `js/i18n.js`, `js/lang/`: 8 dil, default ingilis
- `docs/CONTRACT.md`: modulların API müqaviləsi

Yeni dil: `js/lang/xx.js` yarat, `js/i18n.js` içində `DICT` və `LANGS`-a əlavə et.
Çin/yapon/ərəb/rus şriftləri yalnız istifadə olunan hərflərə kəsilib. Bu dillərdə mətn dəyişəndə şrifti də yenidən kəsmək lazımdır, yoxsa yeni simvol sistem şrifti ilə görünür.

Kitabxanalar: three.js (MIT), Rapier (Apache-2.0). Şriftlər: SIL OFL (`fonts/licenses/`). Modellər Blender skriptləri ilə, teksturalar və səslər kodla yaradılır.
