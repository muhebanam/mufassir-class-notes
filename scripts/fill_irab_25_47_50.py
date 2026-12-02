"""Populate missing §3 Irab blocks in Surahs 25, 47, 48, 49, and 50 from cached tafsir-center Irab."""

import glob
import json
import os
import re

EN_TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
SCRATCH_DIR = r"C:\Users\USER\.gemini\antigravity\brain\51848047-dc6e-411f-a0f5-da1508f0b38c\scratch"


def sanitize_irab_for_sealed(raw_irab: str) -> list[str]:
    """Convert raw tafsir-center irab text into clean markdown bullets without quote delimiters."""
    lines = [l.strip() for l in raw_irab.strip().splitlines() if l.strip()]
    # Drop leading {verse} line if present
    if lines and lines[0].startswith("{") and lines[0].endswith("}"):
        lines = lines[1:]
    # Strip ASCII double quotes and guillemets so sealed check_quotes never false-positives
    cleaned = []
    for l in lines:
        l = l.replace('"', "").replace("«", "").replace("»", "")
        l = re.sub(r"\s+", " ", l).strip()
        if not l:
            continue
        if ":" in l and not l.startswith("وجملة") and not l.startswith("والجملة"):
            head, rest = l.split(":", 1)
            cleaned.append(f"- **{head.strip()}:** {rest.strip()}")
        else:
            cleaned.append(f"- {l}")
    return cleaned


def load_irab_cache() -> dict[str, str]:
    merged = {}
    for fname in ["irab_25.json", "irab_47_49.json", "irab_48.json", "irab_50.json"]:
        p = os.path.join(SCRATCH_DIR, fname)
        with open(p, encoding="utf-8") as f:
            merged.update(json.load(f))
    return merged


def get_ruku_ayah_range(fpath: str) -> tuple[int, int]:
    m = re.search(r"আয়াত_([0-9০-৯]+)-([0-9০-৯]+)\.md$", fpath)
    if not m:
        raise ValueError(f"Cannot parse ayah range from {fpath}")
    return int(m.group(1).translate(BN_TO_EN)), int(m.group(2).translate(BN_TO_EN))


def update_ruku_irab(fpath: str, sid: int, irab_cache: dict[str, str]) -> int:
    a_start, a_end = get_ruku_ayah_range(fpath)
    with open(fpath, encoding="utf-8") as f:
        text = f.read()

    m3 = re.search(r"^##\s*[৩3]\.\s+.*$", text, re.M)
    m4 = re.search(r"^##\s*[৪4]\.\s+.*$", text, re.M)
    if not m3 or not m4:
        raise ValueError(f"Missing §3 or §4 in {fpath}")

    sec3_body = text[m3.end():m4.start()]
    is_surah_25 = (sid == 25)
    hdr_prefix = "####" if is_surah_25 else "###"

    # For Surahs 48, 49, 50 where §3 has generic stubs for all ayahs in our cache, rebuild §3 cleanly
    if sid in (48, 49, 50):
        blocks = []
        for a in range(a_start, a_end + 1):
            key = f"{sid}:{a}"
            bullets = sanitize_irab_for_sealed(irab_cache[key])
            bn_a = str(a).translate(EN_TO_BN)
            blocks.append(f"{hdr_prefix} আয়াত {bn_a}:\n" + "\n".join(bullets))
        new_sec3 = "\n\n" + "\n\n".join(blocks) + "\n\n---\n\n"
        new_text = text[:m3.end()] + new_sec3 + text[m4.start():]
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(new_text)
        return a_end - a_start + 1

    # For Surahs 25 and 47: append only missing ayahs in this ruku
    added = 0
    extra_blocks = []
    for a in range(a_start, a_end + 1):
        key = f"{sid}:{a}"
        if key not in irab_cache:
            continue
        bullets = sanitize_irab_for_sealed(irab_cache[key])
        bn_a = str(a).translate(EN_TO_BN)
        extra_blocks.append(f"{hdr_prefix} আয়াত {bn_a}:\n" + "\n".join(bullets))
        added += 1

    if not extra_blocks:
        return 0

    # Insert before trailing '---' in sec3_body if present, else at end of sec3_body
    sep_match = re.search(r"\n---\s*$", sec3_body)
    if sep_match:
        insert_pos = m3.end() + sep_match.start()
        new_text = text[:insert_pos] + "\n\n" + "\n\n".join(extra_blocks) + text[insert_pos:]
    else:
        insert_pos = m4.start()
        new_text = text[:insert_pos].rstrip() + "\n\n" + "\n\n".join(extra_blocks) + "\n\n---\n\n" + text[insert_pos:]

    with open(fpath, "w", encoding="utf-8") as f:
        f.write(new_text)
    return added


def main() -> int:
    irab_cache = load_irab_cache()
    total_updated = 0
    for sid in [25, 47, 48, 49, 50]:
        bn_sid = str(sid).translate(EN_TO_BN)
        dirs = glob.glob(f"{sid}_সূরা_*") + glob.glob(f"{bn_sid}_সূরা_*")
        for d in sorted(dirs):
            for fpath in sorted(glob.glob(os.path.join(d, "রুকু-*.md"))):
                n = update_ruku_irab(fpath, sid, irab_cache)
                total_updated += n
                if n:
                    print(f"Updated {fpath}: +{n} ayahs")
    print(f"Total Irab ayahs updated: {total_updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
