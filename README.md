# Telegram Shaxsiy Yordamchi Bot (100% BEPUL)

Bu bot Groq AI (Llama 3.3 70B) yordamida ishlaydigan "agent" — foydalanuvchi
oddiy tilda yozgan xabarlarni tushunib, vazifalar (tasks) qo'shadi, ro'yxatni
ko'rsatadi va eslatmalar (reminders) o'rnatadi. Groq API bepul va juda tez ishlaydi.

## Qanday ishlaydi

1. Foydalanuvchi Telegram'ga xabar yozadi (masalan: "ertaga soat 15:00 da qo'ng'iroq qilishni eslat").
2. Bot bu matnni Groq API'ga (Llama modeliga) yuboradi, model qaysi amal kerakligini
   aniqlaydi (vazifa qo'shish, eslatma qo'yish, ro'yxatni ko'rsatish va h.k.) — bu "tool calling".
3. Bot tegishli amalni SQLite bazada bajaradi va model tabiiy tilda javob yozadi.
4. Fonda har daqiqada eslatmalar tekshiriladi — vaqti kelganlari avtomatik yuboriladi.

## O'rnatish

### 1. Telegram bot yaratish
1. Telegram'da [@BotFather](https://t.me/BotFather) bilan suhbatlashing.
2. `/newbot` buyrug'ini yuboring, nom bering.
3. Sizga token beriladi — masalan `123456789:AAExampleToken`.

### 2. Groq API kalitini olish (BEPUL, kredit karta shart emas)
1. [console.groq.com](https://console.groq.com) saytiga kiring.
2. Google yoki GitHub hisobingiz bilan ro'yxatdan o'ting.
3. Chap menyudan **"API Keys"** bo'limiga o'ting.
4. **"Create API Key"** tugmasini bosing, nom bering va kalitni nusxalab oling
   (masalan `gsk_...`). Bu 100% bepul — hech qanday to'lov kartasi so'ralmaydi.

### 3. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 4. Environment o'zgaruvchilarini sozlash
`.env.example` faylini `.env` deb nomlang va o'z ma'lumotlaringizni kiriting:
```bash
cp .env.example .env
```
`.env` faylini oching va quyidagilarni to'ldiring:
```
TELEGRAM_BOT_TOKEN=sizning_bot_tokeningiz
GROQ_API_KEY=sizning_groq_kalitingiz
```

### 5. Botni ishga tushirish
```bash
python bot.py
```

Terminalda "Bot ishga tushdi..." degan xabarni ko'rsangiz — tayyor!
Telegram'da botingizga o'ting va `/start` bosing.

## Fayllar tuzilishi

| Fayl | Vazifasi |
|---|---|
| `bot.py` | Telegram handler'lar, asosiy ishga tushirish nuqtasi |
| `claude_agent.py` | Groq API bilan "agent" mantiqi — tool'lar shu yerda aniqlangan |
| `database.py` | SQLite orqali vazifa/eslatmalarni saqlash |
| `requirements.txt` | Kerakli kutubxonalar |
| `.env.example` | Environment o'zgaruvchilar namunasi |

## Botga misol so'rovlar

- "Non va sut sotib olishim kerak" → vazifa qo'shiladi
- "Vazifalarim nima?" yoki `/tasks` → ro'yxat ko'rsatiladi
- "1-vazifani bajardim" → vazifa yopiladi
- "3 soatdan keyin dorimni ichishni eslat" → eslatma o'rnatiladi
- "Eslatmalarim bormi?" yoki `/reminders` → faol eslatmalar ko'rsatiladi

## Kengaytirish g'oyalari

- **Ko'p foydalanuvchi**: hozir ham har bir Telegram foydalanuvchisi o'z vazifalarini
  ko'radi (user_id bo'yicha ajratilgan), qo'shimcha sozlash kerak emas.
- **Boshqa tool'lar qo'shish**: `claude_agent.py` ichidagi `TOOLS` ro'yxatiga yangi
  funksiya qo'shib, `_execute_tool` ichida uni bajarish mantig'ini yozing
  (masalan: ob-havo so'rash, eslatma vaqtini o'zgartirish).
- **Bulutga joylashtirish**: Railway, Render yoki VPS'da doimiy ishlashi uchun
  `python bot.py` jarayonini systemd yoki Docker orqali ishga tushirish tavsiya etiladi.

## Kompyutersiz, telefondan 24/7 ishlaydigan qilib joylashtirish (Railway)

Bu usul bilan bot doim ishlab turadi — telefon o'chirilsa ham. Hammasi Android
brauzeridan bajariladi (Chrome tavsiya etiladi).

### 1-qadam: GitHub'ga fayllarni yuklash
1. [github.com](https://github.com) saytida ro'yxatdan o'ting (agar hisobingiz bo'lmasa).
2. Yuqori o'ng burchakdagi **"+"** tugmasi → **"New repository"**.
3. Nom bering (masalan `telegram-agent`), **Public** yoki **Private** tanlang → **"Create repository"**.
4. Ochilgan sahifada **"uploading an existing file"** havolasini bosing.
5. Ushbu suhbatda yuklab olingan barcha fayllarni (`bot.py`, `claude_agent.py`,
   `database.py`, `requirements.txt`, `Procfile`, `runtime.txt`) birma-bir yoki
   birgalikda tanlab yuklang. **`.env` faylini yuklamang** — u maxfiy ma'lumot,
   token'lar keyingi qadamda alohida kiritiladi.
6. Pastda **"Commit changes"** tugmasini bosing.

### 2-qadam: Railway'da joylashtirish
1. [railway.app](https://railway.app) saytiga kiring, **"Login with GitHub"** orqali kiring.
2. **"New Project"** → **"Deploy from GitHub repo"** → yuklagan repo'ingizni tanlang.
3. Railway avtomatik `requirements.txt` va `Procfile`ni aniqlab, o'rnatishni boshlaydi.
4. Loyiha ochilgach, **"Variables"** bo'limiga o'ting va ikkita o'zgaruvchi qo'shing:
   - `TELEGRAM_BOT_TOKEN` = sizning bot tokeningiz
   - `GROQ_API_KEY` = sizning Groq kalitingiz
5. **"Settings"** → **"Deploy"** bo'limida start buyrug'i `python bot.py` (yoki
   `worker: python bot.py`) ekanini tekshiring — Procfile orqali avtomatik aniqlanadi.
6. Saqlagach, Railway botni avtomatik ishga tushiradi. **"Deployments"** bo'limida
   loglarni ko'rib, "Bot ishga tushdi..." yozuvini topsangiz — tayyor!

### Eslatma
Railway'ning bepul tarifida oylik limit bor (odatda ~$5 kredit / 500 soat).
Shaxsiy bot uchun bu yetarli. Limit tugasa, keyingi oyda avtomatik tiklanadi
yoki kartani bog'lab arzon to'lovli tarifga o'tish mumkin.

## Groq bepul limiti haqida

Groq'ning bepul tarifida kuniga so'rovlar soni cheklangan (odatda shaxsiy bot uchun
yetarlicha — kuniga bir necha ming so'rov). Limit tugasa, ertasi kuni avtomatik
tiklanadi. Aniq raqamlarni [console.groq.com/settings/limits](https://console.groq.com/settings/limits)
sahifasida ko'rishingiz mumkin.

## Eslatma

Bot `polling` rejimida ishlaydi (Telegram serverini doimiy so'rab turadi),
shuning uchun kompyuter/server ishlab turgan vaqtda bot ham ishlaydi.
Doimiy ishlashi uchun uni server yoki VPS'da fon jarayoni sifatida qoldiring.
