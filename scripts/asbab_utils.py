"""Utilities for harvesting, organizing, and assembling Asbab al-Nuzul (Surahs 24-114)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UTHMANI_PATH = ROOT / "00_প্রজেক্ট_তথ্য" / "quran-uthmani.txt"
SURAHS_JSON_PATH = ROOT / "web" / "public" / "data" / "surahs.json"
WORK_DIR = ROOT / "reference" / "asbab_nuzul_24_114"
RAW_DIR = WORK_DIR / "raw"
COMPILED_DIR = WORK_DIR / "compiled"
FINAL_MD_PATH = ROOT / "أسباب_النزول_الجامع_النور_إلى_الناس.md"

BASMALA_PREFIX = "بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ "


def load_surahs_meta() -> dict[int, dict]:
    data = json.loads(SURAHS_JSON_PATH.read_text(encoding="utf-8"))
    return {item["id"]: item for item in data if 24 <= item["id"] <= 114}


def load_uthmani_24_114() -> dict[int, dict[int, str]]:
    verses: dict[int, dict[int, str]] = {}
    for raw_line in UTHMANI_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        surah = int(parts[0])
        ayah = int(parts[1])
        text = parts[2].strip()
        if not (24 <= surah <= 114):
            continue
        if ayah == 1 and text.startswith(BASMALA_PREFIX):
            text = text[len(BASMALA_PREFIX):].strip()
        verses.setdefault(surah, {})[ayah] = text
    return verses


def init_workspace() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    COMPILED_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ["book_14582", "book_95559", "book_11314", "book_2247", "book_11547", "supplements"]:
        (RAW_DIR / sub).mkdir(parents=True, exist_ok=True)

    meta = load_surahs_meta()
    verses = load_uthmani_24_114()

    out = {}
    total_ayahs = 0
    for sid in range(24, 114 + 1):
        s_meta = meta[sid]
        s_verses = verses[sid]
        assert len(s_verses) == s_meta["ayah_count"], (
            f"Surah {sid}: expected {s_meta['ayah_count']} ayahs, got {len(s_verses)}"
        )
        total_ayahs += len(s_verses)
        out[str(sid)] = {
            "id": sid,
            "name_ar": s_meta["name_ar"],
            "ayah_count": s_meta["ayah_count"],
            "ayahs": {str(a): txt for a, txt in sorted(s_verses.items())},
        }

    out_path = WORK_DIR / "quran_24_114.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Initialized workspace at {WORK_DIR}")
    print(f"Surahs: {len(out)} (24..114), Total Ayahs: {total_ayahs}")


if __name__ == "__main__":
    init_workspace()
