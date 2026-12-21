# VDK Devlopers — Free Automatic Multi-Platform App Promoter

Ye setup aapki **sabhi Play Store apps** (`https://play.google.com/store/apps/developer?id=VDK+Devlopers`) ko **₹0 cost** me rozana automatically rotate karke promote karta hai.

## Isme Kya-Kya Included Hai?
1. **`sync_apps.py`** — Aapke Play Store developer page se saari apps automatically fetch karta hai. Future me nayi app publish karoge to wo khud list me add ho jayegi!
2. **`promote.py`** — Har din 1 app ko rotation me uthata hai aur:
   - SEO portfolio website (`site/index.html`) update karta hai (Google search se free traffic ke liye)
   - Auto-promo RSS feed (`site/feed.xml`) update karta hai
   - Platform-wise UTM Play Store links & Reels/Shorts script (`output/today_posts.md`) banata hai
   - **Telegram, Discord, aur Make.com/Zapier Webhook** par automatically post bhejta hai
3. **`.github/workflows/auto-promote.yml`** — GitHub Actions par **roz subah 10:00 AM IST** apne aap chalta hai (bilkul free).

---

## Abhi Live Apps (7)
1. SmartCount AI - Count Anything (`com.smartcount.vdk`)
2. Mr.Market - Learn Stocks & MF (`com.mr_market.vdk`)
3. Money Diary – Income Expanse (`com.moneydiary.vdk`)
4. Image Search AI - Image Finder (`com.imagesearch.hd_vdk`)
5. Smart TV Remote - Universal (`com.wifitvremote.vdk`)
6. Arrow Magic - Random Levels (`com.arrowmagic.random`)
7. Numpad - Slide Puzzle (`com.numpad.slider`)

---

## 5-Minute Free Setup Guide

### Step 1: GitHub par upload karo
1. GitHub par ek naya **Public** repo banao (e.g., `vdk-auto-promoter`).
2. `e:\extra\vdk-auto-promoter` ke andar ki saari files us repo me push/upload kar do.
3. `apps.json` me `site_url` ko apni GitHub Pages URL se replace kar do:
   `https://YOUR_USERNAME.github.io/vdk-auto-promoter`

### Step 2: Free Website + RSS Feed chalu karo
1. Repo → **Settings → Pages**
2. Source me **GitHub Actions** select karo.
3. Ab aapki live website aur RSS feed automatically deploy ho jayegi:
   - Website: `https://vedpadsala999.github.io/vdk-auto-promoter/`
   - RSS Feed: `https://vedpadsala999.github.io/vdk-auto-promoter/feed.xml`

### Step 3: Saare Social Platforms Auto-Connect karo (FREE)
GitHub Repo → **Settings → Secrets and variables → Actions → New repository secret**:

- **Telegram (Direct Auto-Post):**
  - `@BotFather` se free bot banao → `TELEGRAM_BOT_TOKEN`
  - Bot ko apne channel me admin banao → `TELEGRAM_CHAT_ID` (e.g., `@yourchannel`)
- **Discord (Direct Auto-Post):**
  - Channel Settings → Integrations → Webhook URL → `DISCORD_WEBHOOK_URL`
- **Instagram, Facebook, X (Twitter), LinkedIn, Pinterest:**
  - **Make.com** (free tier) ya **IFTTT** par ek free scenario banao jo ya to aapka `feed.xml` RSS read kare **ya** `MAKE_WEBHOOK_URL` trigger receive kare, aur ek saath sab platforms par post kar de!
  - Webhook URL ko secret `MAKE_WEBHOOK_URL` me paste kar do.

### Step 4: Test karo
GitHub Repo → **Actions → VDK Auto Promote → Run workflow** dabao.
Iske baad ye **roz subah 10:00 AM IST** apne aap aapki har app ko baari-baari promote karta rahega!

---

## Local Test Command (Apne PC par)
```powershell
python sync_apps.py
python promote.py --dry-run
```
