"""Populate missing §1.1 word-by-word Bengali translations across Surahs 30-46 and 64-85."""

import glob
import json
import os
import re
import sys

BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
DEFAULT_CACHE = (
    r"C:\Users\USER\.gemini\antigravity\brain\51848047-dc6e-411f-a0f5-da1508f0b38c\scratch\wbw_bn_cache.json"
)
TARGET_SURAHS = set(range(30, 47)) | set(range(64, 86))


def clean_cell(text: str) -> str:
    """Sanitize a word or meaning so it never breaks markdown tables or **bold** delimiters."""
    s = text.replace("|", "/").replace("*", "")
    return re.sub(r"\s+", " ", s).strip()


def format_wbw(words: list[dict]) -> str:
    """Format word list into '**Arabic** Bengali' string compatible with parse_site_word_translation."""
    parts = []
    for w in words:
        ar = clean_cell(w["ar"])
        bn = clean_cell(w["bn"])
        if ar and bn:
            parts.append(f"**{ar}** {bn}")
    return " ".join(parts)


def extract_ayah_num(cell: str) -> int | None:
    """Extract integer ayah number from Bengali/English cell text."""
    digits = re.findall(r"\d+", cell.translate(BN_TO_EN))
    return int(digits[0]) if digits else None


def update_ruku_file(path: str, sid: int, surah_cache: dict) -> tuple[int, int]:
    """Insert/fill the শব্দানুগ অনুবাদ column in §1.1 of a single ruku markdown file."""
    with open(path, encoding="utf-8") as f:
        text = f.read()

    lines = text.splitlines(keepends=True)
    sec1_idx = None
    for idx, line in enumerate(lines):
        if re.match(r"^##\s*[১1]\.\s+", line):
            sec1_idx = idx
            break
    if sec1_idx is None:
        raise ValueError(f"Section 1 not found in {path}")

    # Find the start and end of the first markdown table in Section 1
    t_start = None
    for idx in range(sec1_idx + 1, len(lines)):
        if lines[idx].lstrip().startswith("|"):
            t_start = idx
            break
    if t_start is None:
        raise ValueError(f"Table not found in Section 1 of {path}")

    t_end = t_start
    while t_end < len(lines) and lines[t_end].lstrip().startswith("|"):
        t_end += 1

    table_lines = lines[t_start:t_end]
    if len(table_lines) < 3:
        raise ValueError(f"Malformed table in {path}")

    header_cols = [c.strip() for c in table_lines[0].strip().strip("|").split("|")]
    newline = "\r\n" if table_lines[0].endswith("\r\n") else "\n"

    new_table = []
    updated_rows = 0

    if len(header_cols) == 3:
        col_ayah, col_ar, col_tr = header_cols
        new_table.append(f"| {col_ayah} | {col_ar} | শব্দানুগ অনুবাদ | {col_tr} |{newline}")
        new_table.append(f"| :---: | :--- | :--- | :--- |{newline}")
        for row_line in table_lines[2:]:
            cells = [c.strip() for c in row_line.strip().strip("|").split("|")]
            if len(cells) != 3:
                raise ValueError(f"Expected 3 cells in {path}: {row_line!r}")
            a_num = extract_ayah_num(cells[0])
            if a_num is None:
                raise ValueError(f"Cannot parse ayah number in {path}: {cells[0]!r}")
            vkey = f"{sid}:{a_num}"
            if vkey not in surah_cache:
                raise KeyError(f"Missing {vkey} in cache for {path}")
            wbw = format_wbw(surah_cache[vkey])
            new_table.append(f"| {cells[0]} | {cells[1]} | {wbw} | {cells[2]} |{newline}")
            updated_rows += 1
    elif len(header_cols) == 4 and any("শব্দানুগ" in c for c in header_cols):
        wbw_idx = next(i for i, c in enumerate(header_cols) if "শব্দানুগ" in c)
        new_table.append(table_lines[0])
        new_table.append(table_lines[1])
        for row_line in table_lines[2:]:
            cells = [c.strip() for c in row_line.strip().strip("|").split("|")]
            if len(cells) != 4:
                raise ValueError(f"Expected 4 cells in {path}: {row_line!r}")
            if not cells[wbw_idx]:
                a_num = extract_ayah_num(cells[0])
                if a_num is None:
                    raise ValueError(f"Cannot parse ayah number in {path}: {cells[0]!r}")
                vkey = f"{sid}:{a_num}"
                cells[wbw_idx] = format_wbw(surah_cache[vkey])
                updated_rows += 1
            new_table.append("| " + " | ".join(cells) + f" |{newline}")
    else:
        raise ValueError(f"Unexpected header columns in {path}: {header_cols}")

    new_lines = lines[:t_start] + new_table + lines[t_end:]
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    return 1, updated_rows


def main() -> int:
    cache_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CACHE
    with open(cache_path, encoding="utf-8") as f:
        cache = json.load(f)

    files_updated = 0
    rows_updated = 0

    for d in sorted(glob.glob("*_সূরা_*")):
        m = re.match(r"^([0-9০-৯]+)_", d)
        if not m:
            continue
        sid = int(m.group(1).translate(BN_TO_EN))
        if sid not in TARGET_SURAHS:
            continue
        surah_cache = cache[str(sid)]
        for fpath in sorted(glob.glob(os.path.join(d, "রুকু-*.md"))):
            fu, ru = update_ruku_file(fpath, sid, surah_cache)
            files_updated += fu
            rows_updated += ru

    print(f"Updated {files_updated} files, {rows_updated} ayah rows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
