#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Expand simple inline 'বাকি/অবশিষ্ট/অন্যান্য আয়াত' lists with Arabic + Bengali.

Only replaces lines that are clearly terse reference lists; prose paragraphs are
left untouched. Usage:
    python scripts/enrich_inline_remaining.py
    python scripts/enrich_inline_remaining.py --apply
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

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
MARKERS = ("এই দলের", "বাকি আয়াত", "অবশিষ্ট আয়াত", "অন্যান্য আয়াত")
REF_RE = re.compile(r"([٠-٩০-৯0-9]{1,3})\s*[:：]\s*([٠-٩০-৯0-9]{1,3})")
RANGE_RE = re.compile(
    r"([٠-٩০-৯0-9]{1,3})\s*[:：]\s*([٠-٩০-৯0-9]{1,3})\s*[–\-]\s*([٠-٩০-৯0-9]{1,3})"
)
PROSE_HINTS = ("এর মধ্যে", "বলা হয়েছে", "এখানে", "কারণ", "অর্থাৎ", "প্রসঙ্গ", "উল্লেখ")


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


def extract_refs(line: str) -> list[tuple[int, int]]:
    refs: list[tuple[int, int]] = []
    # Expand ranges first, then remove them from the scan.
    for m in RANGE_RE.finditer(line):
        s = int(m.group(1).translate(BN_DIGITS))
        a1 = int(m.group(2).translate(BN_DIGITS))
        a2 = int(m.group(3).translate(BN_DIGITS))
        if 1 <= s <= 114 and 1 <= a1 <= a2 <= 300:
            refs.extend((s, a) for a in range(a1, a2 + 1))
    cleaned = RANGE_RE.sub(" ", line)
    for m in REF_RE.finditer(cleaned):
        s = int(m.group(1).translate(BN_DIGITS))
        a = int(m.group(2).translate(BN_DIGITS))
        if 1 <= s <= 114 and 1 <= a <= 300:
            refs.append((s, a))
    # de-duplicate, preserving order
    seen = set()
    out = []
    for s, a in refs:
        if (s, a) not in seen:
            seen.add((s, a))
            out.append((s, a))
    return out


def is_simple_list(line: str) -> bool:
    if not any(line.startswith(m) for m in MARKERS):
        return False
    if not REF_RE.search(line):
        return False
    if any(h in line for h in PROSE_HINTS):
        return False
    # Remove refs, digits, separators, parentheticals; if a lot of prose remains,
    # treat it as commentary rather than a terse list.
    rem = RANGE_RE.sub(" ", line)
    rem = REF_RE.sub(" ", rem)
    rem = re.sub(r"[،,·\-–—:：()\[\]।.০-৯0-9٠-٩]", " ", rem)
    rem = re.sub(r"\s+", " ", rem).strip()
    return len(rem) <= 45


def heading_for(line: str) -> str:
    if line.startswith("এই দলের"):
        return "**এই দলের অবশিষ্ট আয়াতসমূহ:**"
    if line.startswith("বাকি আয়াত"):
        return "**বাকি আয়াতসমূহ:**"
    if line.startswith("অবশিষ্ট আয়াত"):
        return "**অবশিষ্ট আয়াতসমূহ:**"
    return "**অন্যান্য আয়াতসমূহ:**"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    arabic = load_arabic()
    translations = json.loads(QURAN_BN.read_text(encoding="utf-8"))["translations"]

    changed_files = []
    lines_changed = 0
    refs_total = 0
    missing = []
    samples = []

    for path in sorted(ESSAYS.glob("t*.md")):
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        new_lines = []
        touched = False
        for line in lines:
            stripped = line.rstrip("\r\n")
            ending = line[len(stripped):] or "\n"
            if not is_simple_list(stripped):
                new_lines.append(line)
                continue
            refs = extract_refs(stripped)
            if not refs:
                new_lines.append(line)
                continue
            entries = []
            for s, a in refs:
                key = f"{s}:{a}"
                ar = arabic.get(key)
                bn = translations.get(key)
                if not ar or not bn:
                    missing.append((path.name, key))
                    continue
                entries.append(
                    f"- **সূরা {bn_num(s)}:{bn_num(a)}**{ending}"
                    f"  ﴿{ar}﴾{ending}"
                    f"  **অনুবাদ:** “{bn.strip()}”{ending}"
                )
            if not entries:
                new_lines.append(line)
                continue
            block = heading_for(stripped) + ending + ending + "".join(entries)
            new_lines.append(block)
            lines_changed += 1
            refs_total += len(entries)
            touched = True
            if len(samples) < 5:
                samples.append((path.name, stripped[:180], entries[:2]))
        if touched:
            changed_files.append(path)
            if args.apply:
                path.write_bytes("".join(new_lines).encode("utf-8"))

    print(f"files: {len(changed_files)}")
    print(f"lines: {lines_changed}")
    print(f"verse entries: {refs_total}")
    print(f"missing: {len(missing)} {missing[:5]}")
    print("samples:")
    for fn, old, entries in samples:
        print(f"--- {fn} ---\n{old}\n{''.join(entries)[:700]}")
    print("APPLIED" if args.apply else "DRY RUN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
