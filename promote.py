"""
promote.py
Automatic multi-platform promotion engine for VDK Devlopers Play Store apps.
- Rotates through all enabled apps in apps.json
- Generates UTM-tracked Play Store links for every platform
- Rebuilds SEO portfolio website (site/index.html)
- Updates RSS feed (site/feed.xml) for free auto-posting via Make/IFTTT/Buffer/Zapier
- Saves daily multi-platform captions & Reels/Shorts script (output/today_posts.md)
- Auto-posts to Telegram, Discord, and Make/Zapier Webhook when env vars are set
Uses Python standard library only (zero pip installs needed).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APPS_FILE = ROOT / "apps.json"
SITE_DIR = ROOT / "site"
OUTPUT_DIR = ROOT / "output"
FEED_FILE = SITE_DIR / "feed.xml"
INDEX_FILE = SITE_DIR / "index.html"
TODAY_MD = OUTPUT_DIR / "today_posts.md"
HISTORY_FILE = OUTPUT_DIR / "history.json"


def jpeg_image_url(icon_url: str) -> str:
    """Convert Google Play CDN icon URL to 1080px JPEG (required by Instagram Graph API)."""
    if not icon_url:
        return ""
    if "play-lh.googleusercontent.com" in icon_url:
        return re.sub(r"=[^=]+$", "=s1080-rj", icon_url)
    return icon_url


def utm_link(app_id: str, source: str, medium: str = "social", campaign: str = "vdk_auto_promo") -> str:
    referrer = urllib.parse.urlencode({
        "utm_source": source,
        "utm_medium": medium,
        "utm_campaign": campaign,
    })
    return f"https://play.google.com/store/apps/details?id={app_id}&referrer={urllib.parse.quote(referrer, safe='')}"


def build_platform_payload(app: dict, dev_url: str) -> dict:
    app_id = app["id"]
    name = app["name"]
    hook = app["hook"]
    pitch = app["short_pitch"]
    hashtags = app["hashtags"]

    links = {
        "telegram": utm_link(app_id, "telegram", "channel"),
        "discord": utm_link(app_id, "discord", "community"),
        "instagram": utm_link(app_id, "instagram", "reels"),
        "youtube": utm_link(app_id, "youtube", "shorts"),
        "facebook": utm_link(app_id, "facebook", "post"),
        "x": utm_link(app_id, "x", "post"),
        "linkedin": utm_link(app_id, "linkedin", "post"),
        "pinterest": utm_link(app_id, "pinterest", "pin"),
        "rss": utm_link(app_id, "rss", "auto_feed"),
        "website": utm_link(app_id, "website", "portfolio"),
    }

    telegram_text = (
        f"🚀 <b>{html.escape(name)}</b>\n\n"
        f"{html.escape(hook)}\n"
        f"✨ {html.escape(pitch)}\n\n"
        f"📲 <b>Free Download on Google Play:</b>\n{links['telegram']}\n\n"
        f"{html.escape(hashtags)}"
    )

    short_post = (
        f"{name}\n\n"
        f"{hook}\n"
        f"Download free: {links['x']}\n\n"
        f"{hashtags}"
    )

    full_caption = (
        f"🚀 {name}\n\n"
        f"{hook}\n\n"
        f"✨ {pitch}\n\n"
        f"📲 Free Download on Google Play:\n{links['facebook']}\n\n"
        f"🔗 More apps by VDK Devlopers:\n{dev_url}\n\n"
        f"{hashtags}"
    )

    video_script = (
        f"0-3s (Hook): \"{hook}\"\n"
        f"3-10s (Problem + App Intro): Show app icon & main screen of {name}.\n"
        f"10-18s (Demo): \"{pitch}\"\n"
        f"18-22s (CTA): \"Naam hai {name} — bilkul FREE hai Play Store par. Link bio/comment me!\""
    )

    return {
        "app_id": app_id,
        "name": name,
        "category": app.get("category", "Android App"),
        "icon": app.get("icon", ""),
        "image_jpg": jpeg_image_url(app.get("icon", "")),
        "hook": hook,
        "short_pitch": pitch,
        "hashtags": hashtags,
        "developer_url": dev_url,
        "links": links,
        "telegram_html": telegram_text,
        "short_post": short_post,
        "full_caption": full_caption,
        "video_script": video_script,
    }


def write_website(data: dict) -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    dev_name = html.escape(data["developer_name"])
    dev_url = html.escape(data["developer_url"])
    site_url = html.escape(data.get("site_url", "").rstrip("/"))
    apps = [a for a in data.get("apps", []) if a.get("enabled", True)]

    cards = []
    for app in apps:
        name = html.escape(app["name"])
        cat = html.escape(app.get("category", "Android App"))
        pitch = html.escape(app["short_pitch"])
        icon = html.escape(app.get("icon", ""))
        link = html.escape(utm_link(app["id"], "website", "portfolio"))
        icon_html = f'<img src="{icon}" alt="{name} icon" loading="lazy">' if icon else '<div class="icon-fallback">APP</div>'
        cards.append(f"""
        <article class="card">
          <div class="card-head">
            {icon_html}
            <div>
              <span class="badge">{cat}</span>
              <h2>{name}</h2>
            </div>
          </div>
          <p>{pitch}</p>
          <a class="btn" href="{link}" target="_blank" rel="noopener noreferrer">Download Free on Google Play</a>
        </article>""")

    updated = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{dev_name} — Free Android Apps on Google Play</title>
  <meta name="description" content="Explore all free Android apps and puzzle games by {dev_name}: SmartCount AI, Mr.Market, Money Diary, Image Search AI, Smart TV Remote, Arrow Magic, Numpad Slide Puzzle.">
  <link rel="alternate" type="application/rss+xml" title="{dev_name} App Feed" href="{site_url}/feed.xml">
  <style>
    :root {{
      --bg: #0b1020;
      --surface: #131a30;
      --border: #253055;
      --text: #eef2ff;
      --muted: #a6b2d6;
      --accent: #34d399;
      --accent-hover: #10b981;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: radial-gradient(circle at top, #18234a 0%, var(--bg) 55%);
      color: var(--text);
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 36px 20px 60px; }}
    header {{ text-align: center; margin-bottom: 36px; }}
    header h1 {{ font-size: clamp(1.9rem, 4vw, 2.8rem); margin: 0 0 10px; }}
    header p {{ color: var(--muted); max-width: 640px; margin: 0 auto 20px; }}
    .header-actions {{ display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 20px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .card-head {{ display: flex; align-items: center; gap: 14px; }}
    .card img, .icon-fallback {{
      width: 64px;
      height: 64px;
      border-radius: 14px;
      object-fit: cover;
      flex-shrink: 0;
      background: #1f2b50;
    }}
    .icon-fallback {{ display: grid; place-items: center; font-weight: 700; color: var(--accent); }}
    .badge {{
      display: inline-block;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--accent);
      background: rgba(52, 211, 153, 0.12);
      border: 1px solid rgba(52, 211, 153, 0.3);
      padding: 2px 8px;
      border-radius: 999px;
      margin-bottom: 4px;
    }}
    h2 {{ font-size: 1.05rem; margin: 0; }}
    .card p {{ color: var(--muted); margin: 0; flex-grow: 1; font-size: 0.94rem; }}
    .btn {{
      display: inline-block;
      text-align: center;
      text-decoration: none;
      font-weight: 600;
      font-size: 0.9rem;
      background: var(--accent);
      color: #06281e;
      padding: 10px 14px;
      border-radius: 10px;
      transition: background 0.15s ease;
    }}
    .btn:hover {{ background: var(--accent-hover); }}
    .btn-ghost {{
      background: transparent;
      color: var(--text);
      border: 1px solid var(--border);
    }}
    .btn-ghost:hover {{ background: rgba(255,255,255,0.06); }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.85rem; margin-top: 40px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>{dev_name}</h1>
      <p>Useful AI utilities, finance tools, and fun puzzle games for Android — all free on Google Play Store.</p>
      <div class="header-actions">
        <a class="btn" href="{dev_url}" target="_blank" rel="noopener noreferrer">View All on Play Store</a>
        <a class="btn btn-ghost" href="feed.xml">Auto-Promo RSS Feed</a>
      </div>
    </header>
    <main class="grid">
      {"".join(cards)}
    </main>
    <footer>
      Auto-updated by VDK Devlopers Promo Hub &bull; Last updated: {updated}
    </footer>
  </div>
</body>
</html>
"""
    INDEX_FILE.write_text(page, encoding="utf-8")


def update_rss_feed(data: dict, payload: dict, dry_run: bool) -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    history = []
    if HISTORY_FILE.exists():
        try:
            history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            history = []

    now = dt.datetime.now(dt.timezone.utc)
    entry = {
        "guid": f"{payload['app_id']}-{now.strftime('%Y-%m-%d')}",
        "title": f"{payload['name']} — {payload['category']}",
        "link": payload["links"]["rss"],
        "description": f"{payload['hook']} {payload['short_pitch']} {payload['hashtags']}",
        "icon": payload["image_jpg"] or payload["icon"],
        "icon_type": "image/jpeg" if payload["image_jpg"] else "image/png",
        "pub_date": format_datetime(now),
    }

    if not dry_run or not history:
        history = [entry] + [h for h in history if h.get("guid") != entry["guid"]][:29]
        HISTORY_FILE.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{data['developer_name']} — Daily App Spotlight"
    ET.SubElement(channel, "link").text = data["developer_url"]
    ET.SubElement(channel, "description").text = f"Automated daily promotions for all Android apps by {data['developer_name']}."
    ET.SubElement(channel, "lastBuildDate").text = format_datetime(now)

    for item_data in history:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = item_data["title"]
        ET.SubElement(item, "link").text = item_data["link"]
        ET.SubElement(item, "guid").text = item_data["guid"]
        ET.SubElement(item, "pubDate").text = item_data["pub_date"]
        ET.SubElement(item, "description").text = item_data["description"]
        if item_data.get("icon"):
            ET.SubElement(
                item,
                "enclosure",
                url=item_data["icon"],
                type=item_data.get("icon_type", "image/jpeg"),
                length="0",
            )

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")
    tree.write(FEED_FILE, encoding="utf-8", xml_declaration=True)


def write_today_posts(payload: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.datetime.now().strftime("%d %b %Y")
    md = f"""# Daily Promo Pack — {today}

**App in Spotlight:** {payload['name']} (`{payload['app_id']}`)
**Category:** {payload['category']}
**Icon URL:** {payload['icon']}

---

## 1. Instagram / Facebook / LinkedIn Caption
```text
{payload['full_caption']}
```

## 2. X (Twitter) / Threads Short Post
```text
{payload['short_post']}
```

## 3. YouTube Shorts / Instagram Reels Script (20 sec)
```text
{payload['video_script']}
```

## 4. Platform-Wise UTM Play Store Links
- **YouTube Shorts:** {payload['links']['youtube']}
- **Instagram Reels:** {payload['links']['instagram']}
- **Facebook:** {payload['links']['facebook']}
- **Telegram:** {payload['links']['telegram']}
- **Discord:** {payload['links']['discord']}
- **X (Twitter):** {payload['links']['x']}
- **LinkedIn:** {payload['links']['linkedin']}
- **Pinterest:** {payload['links']['pinterest']}
"""
    TODAY_MD.write_text(md, encoding="utf-8")


def post_json(url: str, body: dict) -> None:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        print(f"  POST {url.split('/')[2]} -> HTTP {resp.status}")


def dispatch_posts(payload: dict, dry_run: bool) -> None:
    tg_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    tg_chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    discord_url = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    make_url = os.getenv("MAKE_WEBHOOK_URL", "").strip()

    if dry_run:
        print("[DRY RUN] Skipping live Telegram / Discord / Webhook posts.")
        return

    if tg_token and tg_chat:
        print("Posting to Telegram...")
        if payload["icon"]:
            tg_api = f"https://api.telegram.org/bot{tg_token}/sendPhoto"
            body = {
                "chat_id": tg_chat,
                "photo": payload["icon"],
                "caption": payload["telegram_html"],
                "parse_mode": "HTML",
            }
        else:
            tg_api = f"https://api.telegram.org/bot{tg_token}/sendMessage"
            body = {
                "chat_id": tg_chat,
                "text": payload["telegram_html"],
                "parse_mode": "HTML",
            }
        try:
            post_json(tg_api, body)
        except Exception as exc:
            print(f"  [WARN] Telegram post failed: {exc}")
    else:
        print("Telegram skipped (set TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID to enable).")

    if discord_url:
        print("Posting to Discord...")
        body = {
            "content": payload["full_caption"],
            "embeds": [
                {
                    "title": payload["name"],
                    "description": payload["short_pitch"],
                    "url": payload["links"]["discord"],
                    "thumbnail": {"url": payload["icon"]} if payload["icon"] else None,
                }
            ],
        }
        try:
            post_json(discord_url, body)
        except Exception as exc:
            print(f"  [WARN] Discord post failed: {exc}")
    else:
        print("Discord skipped (set DISCORD_WEBHOOK_URL to enable).")

    if make_url:
        print("Sending payload to Make.com / Zapier / n8n Webhook...")
        try:
            post_json(make_url, payload)
        except Exception as exc:
            print(f"  [WARN] Webhook failed: {exc}")
    else:
        print("Webhook skipped (set MAKE_WEBHOOK_URL to fan out to Instagram/FB/X/LinkedIn/Pinterest).")


def main() -> None:
    parser = argparse.ArgumentParser(description="VDK Devlopers Auto-Promoter")
    parser.add_argument("--dry-run", action="store_true", help="Generate files without live posting or advancing rotation.")
    args = parser.parse_args()

    data = json.loads(APPS_FILE.read_text(encoding="utf-8"))
    enabled = [a for a in data.get("apps", []) if a.get("enabled", True)]
    if not enabled:
        raise SystemExit("No enabled apps found in apps.json")

    idx = int(data.get("rotation_index", 0)) % len(enabled)
    app = enabled[idx]
    print(f"Promoting app [{idx + 1}/{len(enabled)}]: {app['name']} ({app['id']})")

    payload = build_platform_payload(app, data["developer_url"])
    write_website(data)
    update_rss_feed(data, payload, dry_run=args.dry_run)
    write_today_posts(payload)
    dispatch_posts(payload, dry_run=args.dry_run)

    if not args.dry_run:
        data["rotation_index"] = (idx + 1) % len(enabled)
        APPS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Generated:\n  - {INDEX_FILE}\n  - {FEED_FILE}\n  - {TODAY_MD}")


if __name__ == "__main__":
    main()
