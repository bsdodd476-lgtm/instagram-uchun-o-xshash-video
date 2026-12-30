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
