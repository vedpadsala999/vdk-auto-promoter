"""
sync_apps.py
Automatically fetches all live apps from the VDK Devlopers Play Store page
and updates apps.json without losing your custom hooks/hashtags.
Uses Python standard library only (zero pip installs needed).
"""

from __future__ import annotations

import html
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APPS_FILE = ROOT / "apps.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch_url(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def extract_app_meta(app_id: str) -> dict:
    url = f"https://play.google.com/store/apps/details?id={app_id}&hl=en&gl=IN"
    page = fetch_url(url)

    title_match = re.search(r'<meta property="og:title" content="([^"]+)"', page)
    img_match = re.search(r'<meta property="og:image" content="([^"]+)"', page)

    title = html.unescape(title_match.group(1)).replace(" - Apps on Google Play", "").strip() if title_match else app_id
    icon = html.unescape(img_match.group(1)).strip() if img_match else ""
    return {"id": app_id, "name": title, "icon": icon}


def main() -> None:
    data = json.loads(APPS_FILE.read_text(encoding="utf-8"))
    dev_url = data["developer_url"]

    print(f"Fetching developer page: {dev_url}")
    dev_html = fetch_url(dev_url)
    found_ids = sorted(set(re.findall(r"/store/apps/details\?id=([a-zA-Z0-9\._]+)", dev_html)))
    print(f"Found {len(found_ids)} app(s) on Play Store: {', '.join(found_ids)}")

    existing_by_id = {app["id"]: app for app in data.get("apps", [])}
    added = 0
    updated = 0

    for app_id in found_ids:
        try:
            meta = extract_app_meta(app_id)
        except Exception as exc:
            print(f"  [WARN] Could not fetch {app_id}: {exc}")
            continue

        if app_id in existing_by_id:
            app = existing_by_id[app_id]
            if meta["name"] and app.get("name") != meta["name"]:
                app["name"] = meta["name"]
                updated += 1
            if meta["icon"] and app.get("icon") != meta["icon"]:
                app["icon"] = meta["icon"]
                updated += 1
        else:
            tag = re.sub(r"[^A-Za-z0-9]", "", meta["name"].split("-")[0]) or "AndroidApp"
            data.setdefault("apps", []).append({
                "id": app_id,
                "name": meta["name"],
                "category": "Android App",
                "icon": meta["icon"],
                "short_pitch": f"Check out {meta['name']} by {data['developer_name']} on Google Play Store!",
                "hook": f"Nayi useful Android app try ki kya? {meta['name']} ab free me Google Play par available hai!",
                "hashtags": f"#{tag} #AndroidApps #FreeApp #PlayStore #VDKDevlopers",
                "enabled": True,
            })
            added += 1

    APPS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Done. Added: {added}, Updated: {updated}, Total apps: {len(data['apps'])}")


if __name__ == "__main__":
    main()
