import json
import os
import requests

WATERMARK = "-- Скачано с моего сайта | TG: @tвой_канал\n"
API_URL = "https://scriptblox.com"
DB_FILE = "scripts.json"


def main():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            try:
                existing_scripts = json.load(f)
            except json.JSONDecodeError:
                existing_scripts = []
    else:
        existing_scripts = []

    existing_ids = {item["id"] for item in existing_scripts}

    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(API_URL, headers=headers, timeout=15)
    data = response.json()

    scripts_list = data.get("result", {}).get("scripts", [])
    new_items = []

    for s in scripts_list:
        script_id = s.get("_id")
        if not script_id or script_id in existing_ids:
            continue

        raw_code = s.get("script", "")
        if not raw_code:
            continue

        game_info = s.get("game", {})
        img_url = game_info.get("imageUrl", "")
        if img_url and not img_url.startswith("http"):
            img_url = f"https://scriptblox.com{img_url}"

        new_items.append({
            "id": script_id,
            "title": s.get("title", "Без названия"),
            "game": game_info.get("name", "Universal"),
            "image": img_url,
            "key": s.get("key", False),
            "universal": s.get("isUniversal", False),
            "code": WATERMARK + raw_code,
        })

    if new_items:
        updated_scripts = (new_items + existing_scripts)[:300]
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(updated_scripts, f, ensure_ascii=False, indent=2)
        print(f"Добавлено новых скриптов: {len(new_items)}")
    else:
        print("Новых скриптов нет.")


if __name__ == "__main__":
    main()
