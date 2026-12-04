#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
T2.5 — থিমেটিক প্রবন্ধ গেট-যাচাই স্ক্রিপ্ট (Validation Gate)
reference/topic_essays/t{tid}.md ফাইলগুলো একাডেমিক মান নির্ধারণ করে:
  1. ন্যূনতম শব্দসংখ্যা ≥ ১,৫০০ (বাংলা + আরবি টোকেন)
  2. বাধ্যতামূলক ৬-অধ্যায় হেডিং (## ১. … ## ৬.)
  3. কমপক্ষে ৩টি কুরআনিক উদ্ধৃতি (﴾…﴿) এবং তাফসীরের উল্লেখ (তাবারী/ইবনে কাসীর/কুরতুবী/জালালাইন)
  4. কোনো [src:...], TODO, FIXME বা অসম্পূর্ণ প্লেসহোল্ডার নেই

ব্যবহার:
  python scripts/validate_topic_essays.py            # সব t*.md যাচাই
  python scripts/validate_topic_essays.py 5536       # একই বিষয় যাচাই
  python scripts/validate_topic_essays.py --batch 20 # শীর্ষ ২০ বিষয় যাচাই
"""

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REF_DIR = BASE_DIR / "reference"
ESSAYS_DIR = REF_DIR / "topic_essays"
SOURCES_FILE = REF_DIR / "bahouth_topics_arabic_sources.json"
# Handoff snapshot fallback
if not ESSAYS_DIR.exists():
    ESSAYS_DIR = BASE_DIR / "completed" / "essays"
if not SOURCES_FILE.exists():
    SOURCES_FILE = BASE_DIR / "arabic_source" / "bahouth_topics_arabic_sources.json"

MIN_WORDS = 1500
CHAPTER_HEADINGS = [f"## {n}." for n in "১২৩৪৫৬"]
TAFSIR_NAMES = ["তাবারী", "ইবনে কাসীর", "কুরতুবী", "জালালাইন"]
PLACEHOLDER_PATTERNS = [r"\[src:", r"TODO", r"FIXME", r"\[\.\.\.\]", r"placehold", r"লিখা বাকি"]


def load_topics():
    if not SOURCES_FILE.exists():
        return {}
    with open(SOURCES_FILE, encoding="utf-8") as f:
        env = json.load(f)
    return env.get("topics", {})


def top_n_topic_ids(n: int) -> list:
    topics = load_topics()
    ranked = sorted(
        topics.items(),
        key=lambda kv: kv[1].get("total_verses", 0),
        reverse=True,
    )
    return [int(tid) for tid, _ in ranked[:n]]


def count_words(text: str) -> int:
    return len([t for t in text.split() if t.strip()])


def validate_essay(text: str):
    errors = []

    words = count_words(text)
    if words < MIN_WORDS:
        errors.append(f"শব্দসংখ্যা {words} < ন্যূনতম {MIN_WORDS}")

    missing_chapters = [ch for ch in CHAPTER_HEADINGS if ch not in text]
    if missing_chapters:
        errors.append("অধ্যায় হেডিং অনুপস্থিত: " + ", ".join(missing_chapters))

    quran_cites = re.findall(r"[\uFD3F](.*?)[\uFD3E]", text, re.S)
    if len(quran_cites) < 3:
        errors.append(f"কুরআনিক উদ্ধৃতি (﴾…﴿) মাত্র {len(quran_cites)}টি (ন্যূনতম ৩টি প্রয়োজন)")

    tafsir_found = [name for name in TAFSIR_NAMES if name in text]
    if not tafsir_found:
        errors.append("তাফসীরের উল্লেখ নেই (তাবারী/ইবনে কাসীর/কুরতুবী/জালালাইন)")

    for pat in PLACEHOLDER_PATTERNS:
        if re.search(pat, text, re.I):
            errors.append(f"অস্বীকৃত প্লেসহোল্ডার প্যাটার্ন মিলেছে: {pat}")

    return errors, words, len(quran_cites), tafsir_found


def main():
    if not ESSAYS_DIR.exists():
        print(f"ভুল: {ESSAYS_DIR} পাওয়া যায়নি। প্রথমে প্রবন্ধ ফাইল তৈরি করুন।")
        return 1

    args = sys.argv[1:]
    tids = []

    if "--batch" in args:
        idx = args.index("--batch")
        n = int(args[idx + 1]) if idx + 1 < len(args) else 20
        tids = top_n_topic_ids(n)
    elif args:
        try:
            tids = [int(a) for a in args if a != "--batch"]
        except ValueError:
            print("ভুল আর্গুমেন্ট: বিষয় আইডি পূর্ণসংখ্যা হতে হবে")
            return 1
    else:
        md_files = sorted(ESSAYS_DIR.glob("t*.md"))
        tids = [int(f.stem[1:]) for f in md_files if f.stem.startswith("t") and f.stem[1:].isdigit()]

    if not tids:
        print("কোনো t{tid}.md ফাইল পাওয়া যায়নি যাচাই করার জন্য।")
        return 1

    all_pass = True
    for tid in tids:
        md_file = ESSAYS_DIR / f"t{tid}.md"
        if not md_file.exists():
            print(f"[FAIL] t{tid}.md: ফাইল নেই")
            all_pass = False
            continue
        text = md_file.read_text(encoding="utf-8")
        errors, words, qc, tafsirs = validate_essay(text)
        status = "PASS" if not errors else "FAIL"
        if errors:
            all_pass = False
        print(f"[{status}] t{tid}.md | শব্দ={words} | কুরআন-উদ্ধৃতি={qc} | তাফসীর={', '.join(tafsirs) or 'না'}")
        for e in errors:
            print(f"      ✗ {e}")

    print("-" * 60)
    print(f"মোট যাচাই: {len(tids)}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
