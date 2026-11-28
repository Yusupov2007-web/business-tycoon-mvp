# 🏢 BUSINESS TYCOON — Telegram Mini App

Zamonaviy, ko‘p foydalanuvchili **virtual biznes simulyatori**. O‘yinchi 10 000 virtual dollar (VD) va bitta kichik oziq-ovqat do‘koni bilan boshlaydi: mahsulot sotadi, xodim yollaydi, filiallar ochadi, boshqa o‘yinchilar bilan bozorda savdo qiladi va reytingda yuqoriga ko‘tariladi.

> 💰 **Muhim:** tizimdagi barcha pullar shartli virtual birliklardir. Haqiqiy pul tikish, yutish yoki almashtirish yo‘q.

---

## 🧩 Texnologiyalar

| Qatlam | Texnologiya | Vazifasi |
|---|---|---|
| Backend | Python 3.12+, FastAPI | REST API, WebSocket, fon iqtisodiyoti |
| Bot | Aiogram 3 | `/start`, Mini App tugmasi, profil va reyting |
| Frontend | React + TypeScript + Vite + Tailwind CSS | Telegram Mini App interfeysi |
| Ma'lumotlar bazasi | PostgreSQL | Foydalanuvchilar, biznes, xodimlar, savdolar, tranzaksiyalar |
| Kesh | Redis | Reyting (sorted set), rate-limit, pub/sub voqealari |
| Real vaqt | WebSocket | Daromad, bozor va reyting yangilanishlari |
| Infratuzilma | Docker + Docker Compose | Barcha xizmatlarni bir buyruq bilan ishga tushirish |

---

## 📁 Loyiha tuzilmasi

```
business-tycoon-mvp/
├── docker-compose.yml          # postgres + redis + backend + bot + frontend
├── .env.example                # barcha sozlamalar namunasi
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI ilovasi va iqtisodiyot loop'i
│   │   ├── config.py           # .env sozlamalari
│   │   ├── database.py         # async SQLAlchemy
│   │   ├── models.py           # DB modellari
│   │   ├── schemas.py          # API sxemalari
│   │   ├── game.py             # O'yin balansi va konstantalari
│   │   ├── auth.py             # Telegram initData HMAC tekshiruvi
│   │   ├── redis_client.py     # Reyting, rate-limit, pub/sub
│   │   ├── api/                # REST va WebSocket router'lari
│   │   ├── services/           # O'yin mantiqi (biznes qarorlari)
│   │   └── bot/                # Aiogram boti
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/              # 7 ta o'yin ekrani
    │   ├── components/         # Umumiy UI qismlari
    │   ├── api.ts              # Backend bilan aloqa
    │   ├── telegram.ts         # Telegram WebApp integratsiyasi
    │   └── gameData.ts         # Lavozim/filial ma'lumotlari (UI uchun)
    └── Dockerfile
```

---

## 🚀 Tez boshlash (Docker bilan)

```bash
cd business-tycoon-mvp
cp .env.example .env
# .env ichida BOT_TOKEN va WEBAPP_URL ni to'g'irlang
docker compose up --build
```

Keyin:

- Mini App: http://localhost:5173
- API hujjatlari: http://localhost:8000/docs
- Sog‘liq: http://localhost:8000/health

`DEV_MODE=true` bo‘lganda Telegram'siz ham kirish mumkin: frontend `VITE_DEV_USER_ID` orqali demo foydalanuvchi sifatida ishlaydi.

### Mahalliy ishlab chiqish (Docker'siz, eng tez)

PostgreSQL va Redis o‘rnatish **shart emas**: `.env` da `DB_URL_OVERRIDE=sqlite+aiosqlite:///./tycoon.db` qo‘yiladi, Redis mavjud bo‘lmasa backend avtomatik xotira rejimiga o‘tadi (reyting faqat shu jarayon ichida saqlanadi).

```bash
# 1) Backend
cd backend
python -m venv .venv
.venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 2) Bot (ixtiyoriy: BOT_TOKEN bo'lsa, alohida terminalda)
python -m app.bot.bot

# 3) Frontend (aloqida terminalda)
cd ../frontend
npm install
npm run dev
```

Vite proxy `/api` va `/ws` so‘rovlarini avtomatik `localhost:8000` ga yo‘naltiradi. O‘yin: http://localhost:5173.

---

## ☁️ Render.com ga o'rnatish (eng oson)

1. GitHub repositoriyasini Render hisobingizga ulang.
2. Dashboard → **New + → Blueprint** → `business-tycoon-mvp` repositoriyasini tanlang. `render.yaml` barcha sozlamalarni o‘zi o‘rnatadi.
3. Yoki qo‘lda: **New + → Web Service** → repo tanlang, Runtime = **Docker**, Health Check Path = `/health`.
4. Deploy tugmasini bosing. Tayyor bo‘lgach Render bergan `https://...onrender.com` manzilida o‘yin ochiladi.

Demo rejim ishlaydi: `DEV_MODE=true`, PostgreSQL/Redis kerak emas. **Eslatma:** bepul rejada fayl tizimi doimiy emas — server qayta ishga tushganda SQLite ma’lumotlari nolga qaytadi. Doimiy saqlash uchun Render Postgres ulanish satrini `DB_URL_OVERRIDE` o‘rniga qo‘ying.

Alohida domen xarid qilish **shart emas**: Render bergan `https://...onrender.com` manzili ham HTTPS hisoblanadi va bot tugmasida ishlatiladi. `WEBAPP_URL` ko‘rsatilmasa, u avtomatik `RENDER_EXTERNAL_URL` dan olinadi.

Bot token olgach Render Dashboard → Environment ga `DEV_MODE=false`, `BOT_TOKEN`, `CORS_ORIGINS=https://...onrender.com` qiymatlarini kiriting va qayta deploy qiling. Keyin BotFather’da `/setdomain` bilan shu `...onrender.com` domenini tasdiqlang.

---

## 🖥️ Serverga o'rnatish (demo rejim)

Linux serverda bitta komanda yetarli (git, Python 3, Node.js/npm bo‘lishi kerak):

```bash
curl -fsSL https://raw.githubusercontent.com/Yusupov2007-web/business-tycoon-mvp/main/deploy.sh | sudo bash
```

Skript loyihani `/opt/business-tycoon` ga yuklaydi, frontend’ni quradi, `.env` yaratadi va `business-tycoon` systemd xizmatini ishga tushiradi. Keyin **http://SERVER_IP:8000** manzilida o‘yin ochiladi. Loglar: `journalctl -u business-tycoon -f`.

Bu demo rejim: `DEV_MODE=true`, PostgreSQL va Redis kerak emas. Bot va HTTPS domen tayyor bo‘lgach `.env` da `DEV_MODE=false` qilib, haqiqiy `BOT_TOKEN`/`WEBAPP_URL`/`CORS_ORIGINS` qiymatlarini kiriting va `sudo systemctl restart business-tycoon` bajaring.

---

## 🤖 Telegram botini sozlash

1. [@BotFather](https://t.me/BotFather) orqali bot yarating va tokenni `.env` ga kiriting.
2. `/setdomain` buyrug‘i bilan Mini App domenini tasdiqlang.
3. `.env` dagi `WEBAPP_URL` to‘liq **HTTPS** manzil bo‘lishi kerak.
4. Mahalliy sinov uchun HTTPS tunnel ishlatishingiz mumkin (masalan `ngrok http 5173`).
5. `DEV_MODE=false` qiling — bu holda faqat Telegram tomonidan imzolangan `initData` qabul qilinadi.

Xavfsizlik: `initData` HMAC-SHA256 bilan tekshiriladi (kalit — bot tokenining SHA256 xashi), `auth_date` 24 soatdan oshmaydi.

---

## 🎮 O'yin qoidalari (MVP)

### Boshlang‘ich holat
- **10 000 VD** balans
- 1 ta kichik do‘kon (bosh qarorgoh), non/sut/tuxum zaxirasi
- 1-daraja, 0 xodim, 0 qo‘shimcha filial

### Daromad
- Har **30 soniyada** passiv daromad hisoblanadi (filiallar + xodimlar + talab koeffitsiyenti − maosh).
- Offline hisoblash 8 soat bilan cheklangan.
- ⚡ **Ishlash** tugmasi 1 daqiqada bir marta qo‘shimcha daromad beradi.
- Sotuv narxi bozor talabiga qarab ±12% o‘zgaradi.

### Xodimlar
| Lavozim | Ochilish | Yollash | Maosh | Ta'siri |
|---|---|---|---|---|
| Kassir | 1-daraja | 600 VD | 18 VD | +45 VD daromad |
| Sotuvchi | 2-daraja | 900 VD | 26 VD | +80 VD daromad |
| Logist | 2-daraja | 1200 VD | 32 VD | Xarid −10% |
| Menejer | 3-daraja | 1800 VD | 55 VD | Filiallar +15% |
| Marketingchi | 3-daraja | 1500 VD | 40 VD | Narx/talab +8% |

### Filiallar
Kichik do‘kon (1-daraja) → Supermarket (3) → Butik (4) → Savdo markazi (6).
Har keyingi filial narxi `asosiy narx × 1.6^(mavjud filiallar soni)` formula bo‘yicha oshadi. Filiallarni rivojlantirish daromadni oshiradi.

### Bozor
O‘yinchilar o‘z mahsulotini e‘lon qiladi (zaxira e‘lon vaqtida ajratiladi), boshqalar sotib oladi. E‘lonni bekor qilishda mahsulot zaxiraga qaytadi.

### Reyting
Redis `sorted set` asosida balans bo‘yicha real vaqt reytingi. Yuqori daraja/ko‘p filial → tezroq o‘sish.

---

## 🔌 Asosiy API

| Usul | Manzil | Tavsif |
|---|---|---|
| GET | `/api/state` | To‘liq o‘yin holati (profil, biznes, katalog, bozor, reyting) |
| POST | `/api/sell` | Mahsulot sotish |
| POST | `/api/restock` | Ulgurji xarid |
| POST | `/api/work` | Qo‘lda ishlash |
| POST | `/api/tick` | Daromadni hisoblash |
| POST | `/api/employees` | Xodim yollash |
| DELETE | `/api/employees/{id}` | Xodimni bo'shatish |
| POST | `/api/branches` | Filial ochish |
| POST | `/api/branches/{id}/upgrade` | Filialni rivojlantirish |
| POST | `/api/market` | Bozorga e'lon qo'yish |
| POST | `/api/market/{id}/buy` | E'londan sotib olish |
| DELETE | `/api/market/{id}` | E'lonni bekor qilish |
| WS | `/ws/game` | Real vaqt voqealari |

---

## 🗺️ Keyingi bosqich rejasi

1. Alembic migratsiyalari va DB indekslarini optimallashtirish.
2. Mahsulot ishlab chiqarish zanjiri (xom ashyo → tayyor mahsulot).
3. Klanlar/hamkorlik, umumiy biznes shartnomalari.
4. Kunlik topshiriqlar, yutuqlar va mavsumiy reyting.
5. Admin panel, anti-cheat va audit loglari.
6. Unit/integration testlar va CI/CD.

---

**Muallif:** sizning texnik hamkoringiz 🤝  
**Til:** o‘zbekcha (UI, izohlar va hujjatlar)
