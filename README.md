# instagram-uchun-o-xshash-video

«Raketa Oyga uchadimi? — 1-qism» — 39 soniyalik 9:16 Instagram Reels (1080×1920, 30 fps).
Blokli 3D uslub: o‘zbek bola-kosmonavt, yoqilg‘isiz raketa va «layk = yoqilg‘i» mexanikasi, oxiri 2-qismga ilmoq.

## Tarkib

| Fayl | Vazifasi |
| --- | --- |
| `scene.html` | Three.js sahnasi, kamera rejasi, subtitr va HUD. `renderFrame(t)` har kadrni vaqtdan aniq chizadi. |
| `render.js` | Playwright + Chromium orqali kadrlarni chiqarib, FFmpeg bilan `video_raw.mp4` ga yig‘adi. |
| `mix.py` | Dublyaj, musiqa (ovoz ostida pasaytiriladi) va SFX miksi → `mix.wav` (−14 LUFS). |
| `audio/` | ElevenLabs’da yaratilgan dublyaj (Akmal – Reels & Shorts), musiqa va tovush effektlari. |

## Qayta render qilish

```bash
npm ci
node render.js stills 0.3,5,12.9,23.5,31.8 stills/   # sinov kadrlari
node render.js video video_raw.mp4 0 39              # to‘liq video (~26 daqiqa, SwiftShader)
python3 mix.py                                       # audio miks
ffmpeg -i video_raw.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart -shortest raketa_1-qism.mp4
```

Talablar: Node.js 22, Python 3 (numpy shart emas), FFmpeg, Playwright Chromium.

## 2-qism: «Ekipajni siz yig‘asiz»

31.15 soniya (1-qism statistikasidan keyin qisqartirilgan: tomoshabinlar ~11-soniyada ketgan, shuning uchun tugma sahnasi olib tashlandi, boshidan olov va «2-QISM» belgisi, 6-soniyadan komment chaqiruvi). Bak to‘la, lekin raketa uchmaydi: kabinada hech kim yo‘q. 6 o‘rindan bittasi bolaniki,
qolgan 5 tasi — kommentga ismini yozib, eng ko‘p layk olgan tomoshabinlarniki. Oxiri 3-qismga ilmoq.

| Fayl | Vazifasi |
| --- | --- |
| `qism2/scene.html` | 1-qism sahnasi + kabina ichi, 6 o‘rindiq, raketa orqasidagi ekipaj ro‘yxati, komment kartasi va «EKIPAJ 0/6» HUD. |
| `qism2/mix.py` | 2-qism miksi → `qism2/mix.wav`; 1-qism musiqasi va effektlaridan ham foydalanadi. |
| `qism2/audio/` | 2-qism dublyaji va yangi effektlar (dvigatel, tugma, kabina muhiti). |

```bash
SCENE=qism2/scene.html node render.js video qism2/video_raw.mp4 0 31.15   # EDL: scene.html va mix.py ichida
python3 qism2/mix.py
ffmpeg -i qism2/video_raw.mp4 -i qism2/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart -shortest qism2/raketa_2-qism.mp4
```

## «Tandirdan chiqqan sir» (alohida video)

25.8 soniya, sirli hikoya: yaltiroq non → ichida xarita → eski chinor tagida sandiq → «Ichida nima bor? 1, 2 yoki 3 — kommentga yozing!».
Raketa seriyasi statistikasidan keyin qilingan: hikoya va bitta raqamli savol, boshidan harakat.

```bash
SCENE=tandir/scene.html node render.js video tandir/video_raw.mp4 0 25.8
python3 tandir/mix.py
ffmpeg -i tandir/video_raw.mp4 -i tandir/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart -shortest tandir/tandir_siri.mp4
```

## 3-qism: raketa uchadi

Ekipajdagi 5 ta ism 2-qism kommentlaridan olinadi: eng ko‘p layk olgan beshta ism (`qism3/pick_names.py`).
Ismlar `qism3/crew.json` ga yoziladi va kabinadagi o‘rindiqlarda hamda raketa yonidagi «EKIPAJ» yozuvida chiqadi.
Diktor ismlarni ham aytadi: shu qator (`vo2`) joylash kuni yangidan yozdiriladi, keyingi vaqtlar uning uzunligiga qarab suriladi.
Joylash kunidagi qadamlar `qism3/ERTAGA.md` da.

```bash
bash qism3/build.sh      # render + mix + mux -> qism3/raketa_3-qism.mp4
```

## Vositalar (tools/install-tools.sh)

Claude Code plaginlari, skill’lar va dasturlarni bir buyruq bilan o‘rnatadi (qayta ishga tushirsa ham xavfsiz):
linkedin-skills, replica-skill, lemo-opuscar, earshot, Agent-Reach, claude-mem, rea, claude-code-setup (plaginlar);
hairline, strix va Clipwing (real-sfx, hyperframes-to-after-effects) skill’lari; strix, earshot, agent-reach,
claude-mem dasturlari; `/home/user/OpenMontage` va `/home/user/freellmapi` loyihalari; `@lucasmarkes/hairline` npm paketi.

```bash
bash tools/install-tools.sh
```

## Tandirdan chiqqan sir — 2-qism (`tandir2/`)

Sandiq ochiladi: ichi oltin. Bitta tanga yumalab ketadi, yoriladi va ajdarcha tuxumiga aylanadi;
tuxum ichidan ikki ko‘z qaraydi. Oxirida «Ajdarchaga ism qo‘ying» chaqirig‘i (eng ko‘p layk olgan ism 3-qismda).
Sahna `tandir/scene.html` ning 1–499-qatorlari (hovli, bola, sandiq) ustiga qurilgan.

```bash
python3 tandir2/mix.py
SCENE=tandir2/scene.html node render.js video tandir2/video_raw.mp4 0 25.0
ffmpeg -i tandir2/video_raw.mp4 -i tandir2/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k tandir2/tandir_siri_2.mp4
```

## Tandirdan chiqqan sir — 3-qism (`tandir3/`)

Tuxum yoriladi, ichidan ajdarcha chiqadi. Kommentlarda eng ko‘p layk olgan ism — **Nosvoy** — unga qo‘yiladi.
Nosvoy aksiradi, olov tandirni yoqib yuboradi, tandir ichida sirli narsa ko‘rinadi. Oxirida «Nosvoy nima yeydi?» savoli (javobi 4-qismda).
Sahna `tandir/scene.html` ning 1–499-qatorlari va `tandir2` dagi sandiq/tuxum obyektlari ustiga qurilgan.

```bash
python3 tandir3/mix.py
SCENE=tandir3/scene.html node render.js video tandir3/video_raw.mp4 0 21.7
ffmpeg -i tandir3/video_raw.mp4 -i tandir3/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k tandir3/tandir_siri_3.mp4
```
