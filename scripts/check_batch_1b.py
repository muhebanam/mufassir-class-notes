import json
from pathlib import Path

with open("web/public/data/surahs.json", "r", encoding="utf-8") as f:
    surahs = json.load(f)

for s in surahs:
    no = s.get("id")
    if 52 <= no <= 57:
        print(f"Surah {no}: {s.get('name_bn')} ({s.get('name_ar')}) - Rukus: {s.get('ruku_count')}, Ayahs: {s.get('ayah_count')}")
