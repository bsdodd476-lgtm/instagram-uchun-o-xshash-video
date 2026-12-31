# 3-qism: joylash kuni (2027-01-01) qadamlari

Joylash vaqti: **08:00 UTC = 13:00 Toshkent**. 2-qism 07:46 UTC da joylanib, 2494 kishiga
yetgan. Eng yaxshi postlar 07:45–09:00 UTC oralig‘ida joylangan, kechki (18–19 UTC) postlar
150–700 atrofida qolgan.

Akkaunt: @ai.vi.1, Windsor account `17841480876865738`. 2-qism media `17965207731278360`.

## 1. Repo
Konteyner yangi bo‘lsa, avval repo’ni klon qilish kerak:
`git clone https://github.com/bsdodd476-lgtm/instagram-uchun-o-xshash-video.git /home/user/instagram-uchun-o-xshash-video`.
Keyin `git pull`. `npm ci` ni `build.sh` o‘zi ishga tushiradi.

## 2. Kommentlar va 5 ta ism
Windsor `get_data` so‘rovi:
- connector `instagram`, accounts `["17841480876865738"]`;
- date_from/date_to `2026-12-31`, filter `[["media_id","eq","17965207731278360"]]`;
- fields: `media_id, comment_id, comment_text, comment_like_count, comment_timestamp, comment_username`.

Natija faylga saqlansa, shu yo‘lni ishlat. Aks holda qatorlarni scratchpad’dagi JSON faylga yoz.

```bash
python3 qism3/pick_names.py <comments.json> qism3/crew.json
```

Qoidalar (2-qismdagi va’da: «eng ko‘p layk olgan besh ism»):
- har bir foydalanuvchining eng ko‘p layk olgan bitta kommenti hisoblanadi;
- bir xil ism faqat bir marta olinadi;
- hazil ismlar (Messi, Ronaldo), raqamlar, email manzillar va akkauntning o‘z kommentlari tashlab ketiladi.

Ro‘yxatni ko‘z bilan tekshir: haqoratli yoki ism bo‘lmagan so‘z kirib qolmasin. Kerak bo‘lsa
`crew.json` dagi `names` ni qo‘lda tuzat.

## 3. Ismlar qatori (faqat ismlar `vo2.mp3` dagidan farq qilsa)
ElevenLabs `creative_generate_speech` sozlamalari:
- flow `qdZqIqbkaZ3cWZK1dz59`, voice `xYNr7ASOv9x4zO9QtMy8`, model `eleven_v4`, generations_count 1;
- prompt: `N1, N2, N3, N4, N5... [excited] ekipajga xush kelibsiz!`

`creative_get_flow_run_status` ni u tugaguncha so‘ra. Natija faylga saqlansa:

```bash
python3 qism3/fetch_audio.py <status.json> qism3/audio <GEN_ID>=vo2_names
```

`crew.json` dagi `vo2` ni `{"file": "vo2_names.mp3", "dur": <ffprobe>, "words": <words.json dagi vo2_names>}`
bilan almashtir. Birinchi 5 ta so‘z 5 ta ism bo‘lishi shart. Ism ikki so‘zga bo‘linib qolsa,
`words` ni tuzat.

## 4. Yig‘ish (~20 daqiqa)
```bash
bash qism3/build.sh
```
`qism3/sheet.jpg` ni ko‘rib chiq. Kerak bo‘lsa 0.5, 5, 21 soniyalardagi kadrlarni ham tekshir:
ismlar o‘qiladimi, kadrdan chiqib ketmaganmi.

## 5. Saqlash
`git add qism3/crew.json qism3/audio` → commit → `git push origin main`.

## 6. Joylashdan oldin qayta tekshirish (~07:55 UTC)
Foydalanuvchi so‘ragan: joylashdan oldin kommentlarni yana bir marta o‘qib, top-5 ni qayta hisobla.
Ismlar yoki tartibi o‘zgargan bo‘lsa, 3–5-qadamlarni takrorla va yangi videoni joyla.
Joylash ~25 daqiqaga kechikishi mumkin. O‘zgarmagan bo‘lsa, 08:00 UTC da joyla.

## 7. Joylash (08:00 UTC dan keyin)
1. `instagram_upload_video` ni chaqir, keyin
   `curl -sS -F 'file=@qism3/raketa_3-qism.mp4;type=video/mp4' '<link>'` bilan yukla.
   «keeping as many uploaded videos» javobi kelsa, 90 soniyadan keyin qayta urin.
2. `instagram_create_video_post`: caption pastda, `share_to_feed` true, `is_ai_generated` true,
   `thumb_offset` 0. Javob kelmay qolsa, qayta yuborishdan oldin `get_action_history` ni tekshir.
3. Media ID ni `get_data` (date 2027-01-01, fields media_id, timestamp) orqali top va
   birinchi kommentni yoz.

Caption:
> 🚀 3-QISM: Ekipaj yig‘ildi — raketa UCHDI! Rahmat, N1, N2, N3, N4 va N5 — ismlaringiz raketada! 🙌 Lekin Oyda nimadir yonib-o‘chyapti… 👀 Oyda nima bor? Taxminingizni kommentga yozing 👇 4-qismda Oyga qo‘namiz — o‘tkazib yubormaslik uchun saqlab qo‘ying! #raketa #oyga #ozbekiston #multfilm #ozbekcha #reels #uzbekistan

Birinchi komment:
> 1–2-qismlar profilda 👆 Oyda nima yonib-o‘chyapti deb o‘ylaysiz? Yozing 👇🌕

1-qism postini (`18176034166484356`) hech qachon o‘chirma.
