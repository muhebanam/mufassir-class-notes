#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Expand 'অবশিষ্ট আয়াতগুলো সংক্ষেপে' bullets with Arabic + Bengali translation.

Usage:
    python scripts/enrich_remaining_verses.py          # dry run
    python scripts/enrich_remaining_verses.py --apply  # write files
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAYS = ROOT / "reference" / "topic_essays"
SOURCES = ROOT / "reference" / "bahouth_topics_arabic_sources.json"
RAW = ROOT / "reference" / "bahouth_topics.json"
QURAN_BN = ROOT / "reference" / "quran_bn_6236.json"

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BULLET_RE = re.compile(
    r"^-\s*সূরা\s*([০-৯0-9]{1,3})\s*[:：]\s*([০-৯0-9]{1,3})\s*(?:—|–|-|:)\s*(.*)$"
)
HEADING = "অবশিষ্ট আয়াতগুলো সংক্ষেপে"


def load_arabic() -> dict[str, str]:
    out: dict[str, str] = {}
    for path, key in ((SOURCES, "topics"), (RAW, "data")):
        data = json.loads(path.read_text(encoding="utf-8"))[key]
        for topic in data.values():
            for v in topic.get("verses", []):
                s = v.get("surah") or v.get("surah_id")
                a = v.get("ayah") or v.get("ayah_number")
                text = v.get("text_raw") or v.get("text_ar") or ""
                if s and a and text:
                    out[f"{int(s)}:{int(a)}"] = text.strip()
    return out


def bn_num(n: int) -> str:
    return str(n).translate(TO_BN)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    arabic = load_arabic()
    translations = json.loads(QURAN_BN.read_text(encoding="utf-8"))["translations"]

    files = []
    bullets = 0
    missing_ar = []
    missing_bn = []
    samples = []

    for path in sorted(ESSAYS.glob("t*.md")):
        text = path.read_text(encoding="utf-8")
        if HEADING not in text:
            continue
        lines = text.splitlines(keepends=True)
        in_section = False
        new_lines = []
        touched = False
        for line in lines:
            stripped = line.rstrip("\r\n")
            ending = line[len(stripped):] or "\n"
            if not in_section:
                new_lines.append(line)
                if HEADING in stripped:
                    in_section = True
                continue
            # End of the section at the next heading
            if stripped.startswith("##") or stripped.startswith("###"):
                in_section = False
                new_lines.append(line)
                continue
            m = BULLET_RE.match(stripped)
            if not m:
                new_lines.append(line)
                continue
            s = int(m.group(1).translate(BN_DIGITS))
            a = int(m.group(2).translate(BN_DIGITS))
            key = f"{s}:{a}"
            ar = arabic.get(key)
            bn = translations.get(key)
            bullets += 1
            if not ar:
                missing_ar.append((path.name, key))
                new_lines.append(line)
                continue
            if not bn:
                missing_bn.append((path.name, key))
                new_lines.append(line)
                continue
            block = (
                f"- **সূরা {bn_num(s)}:{bn_num(a)}**{ending}"
                f"  ﴿{ar}﴾{ending}"
                f"  **অনুবাদ:** “{bn.strip()}”{ending}"
            )
            new_lines.append(block)
            touched = True
            if len(samples) < 6:
                samples.append((path.name, key, block))
        if touched:
            files.append(path)
            if args.apply:
                path.write_bytes("".join(new_lines).encode("utf-8"))

    print(f"files: {len(files)}")
    print(f"bullets: {bullets}")
    print(f"missing Arabic: {len(missing_ar)} {missing_ar[:5]}")
    print(f"missing Bengali: {len(missing_bn)} {missing_bn[:5]}")
    print("sample:")
    for fn, key, block in samples:
        print(f"--- {fn} {key} ---")
        print(block)
    print("APPLIED" if args.apply else "DRY RUN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
