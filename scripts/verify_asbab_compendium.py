"""Audit compiled Asbab al-Nuzul files (Surahs 24-114) and the final assembled .md compendium."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "reference" / "asbab_nuzul_24_114"
COMPILED_DIR = WORK_DIR / "compiled"
QURAN_JSON = WORK_DIR / "quran_24_114.json"
FINAL_MD_PATH = ROOT / "أسباب_النزول_الجامع_النور_إلى_الناس.md"

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def parse_covered_ayahs(section_two_text: str, max_ayah: int) -> tuple[set[int], list[str]]:
    covered: set[int] = set()
    errors: list[str] = []
    for line in section_two_text.splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("| ---") or line.startswith("|:---") or "موضع الآيات" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        first_cell = cells[0].translate(ARABIC_DIGITS)
        # Match ranges like 1-10, 1–10, 24:1-10, or single numbers like 3 or 24:3
        # Strip surah prefix S: if present
        cleaned = re.sub(r"\b\d+\s*:\s*", "", first_cell)
        for m in re.finditer(r"(\d+)\s*[–—\-−]\s*(\d+)", cleaned):
            a, b = int(m.group(1)), int(m.group(2))
            if a > b or a < 1 or b > max_ayah:
                errors.append(f"Invalid range {a}-{b} (max {max_ayah}) in row: {line[:60]}")
            else:
                covered.update(range(a, b + 1))
        # Remove ranges and parse remaining single numbers
        rem = re.sub(r"\d+\s*[–—\-−]\s*\d+", "", cleaned)
        for m in re.finditer(r"\b(\d+)\b", rem):
            n = int(m.group(1))
            if n < 1 or n > max_ayah:
                errors.append(f"Invalid ayah number {n} (max {max_ayah}) in row: {line[:60]}")
            else:
                covered.add(n)
    return covered, errors


def audit_surah_file(sid: int, s_meta: dict, path: Path) -> list[str]:
    issues: list[str] = []
    if not path.exists():
        return [f"Surah {sid}: compiled file missing ({path.name})"]

    txt = path.read_text(encoding="utf-8")
    if len(txt.strip()) < 200:
        issues.append(f"Surah {sid}: file unexpectedly short ({len(txt)} chars)")

    # Check required headings
    for req in ["## سورة", "### أولاً:", "### ثانياً:", "### ثالثاً:"]:
        if req not in txt:
            issues.append(f"Surah {sid}: missing section marker '{req}'")

    # Check zero Bengali leakage
    bn_chars = re.findall(r"[\u0980-\u09FF]+", txt)
    if bn_chars:
        issues.append(f"Surah {sid}: Bengali text leakage detected ({bn_chars[:5]})")

    # Check raw scraping artifacts
    for bad_pat, label in [
        (r"^### صفحة ", "Shamela page header"),
        (r"\[id=\d+\]", "Turath [id=...] tag"),
        (r"&\w+;", "HTML entity"),
        (r"\$\d+\$", "Mathur $N$ tag"),
        (r"\{\[\d+\]\}", "Mathur {[N]} marker"),
    ]:
        if re.search(bad_pat, txt, re.M):
            issues.append(f"Surah {sid}: raw artifact detected ({label})")

    # Check Section 2 ayah coverage 1..N
    m2 = re.search(r"### ثانياً:.*?\n(.*?)(?=\n### ثالثاً:|\Z)", txt, re.S)
    if not m2:
        issues.append(f"Surah {sid}: could not isolate section ثانياً")
    else:
        covered, row_errs = parse_covered_ayahs(m2.group(1), s_meta["ayah_count"])
        issues.extend([f"Surah {sid}: {e}" for e in row_errs])
        missing = [a for a in range(1, s_meta["ayah_count"] + 1) if a not in covered]
        if missing:
            issues.append(f"Surah {sid}: missing ayahs in coverage table: {missing[:15]} (total missing={len(missing)})")

    return issues


def main(surah_ids: list[int] | None = None, check_final: bool = False) -> int:
    quran = json.loads(QURAN_JSON.read_text(encoding="utf-8"))
    target_ids = surah_ids or list(range(24, 115))
    all_issues: list[str] = []
    ok_count = 0

    for sid in target_ids:
        p = COMPILED_DIR / f"surah_{sid:03d}.md"
        iss = audit_surah_file(sid, quran[str(sid)], p)
        if iss:
            all_issues.extend(iss)
        else:
            ok_count += 1

    print(f"Audited {len(target_ids)} surahs: OK={ok_count}, FAILED={len(target_ids) - ok_count}")
    for iss in all_issues[:50]:
        print("  ISSUE:", iss)
    if len(all_issues) > 50:
        print(f"  ... and {len(all_issues) - 50} more issues.")

    if check_final:
        if not FINAL_MD_PATH.exists():
            print(f"FINAL FILE MISSING: {FINAL_MD_PATH}")
            return 1
        final_txt = FINAL_MD_PATH.read_text(encoding="utf-8")
        print(f"Final MD size: {len(final_txt.encode('utf-8')):,} bytes, {len(final_txt.splitlines()):,} lines")
        for sid in range(24, 115):
            if f"({sid})" not in final_txt:
                print(f"  FINAL MISSING SURAH HEADER: ({sid})")
                all_issues.append(f"Final missing {sid}")

    return 1 if all_issues else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    check_final = "--final" in args
    ids = [int(a) for a in args if a.isdigit()]
    sys.exit(main(ids or None, check_final=check_final))
