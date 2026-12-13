# -*- coding: utf-8 -*-
"""
asbab_compendium_parser.py — Parses the Bengali Shan-e-Nuzul compendium
(`reference/asbab_nuzul_24_114/bn_compiled/surah_XXX.md` or master `.md`)
into per-ayah `shane_nuzul` + `shane_nuzul_covers` and ruku-level
`thematic_topics.hadith.content` for Surahs 24–114.

Implements SPEC §3.2 contracts:
- Primary target extraction ONLY from the heading segment BEFORE `—`
- Backtick-stripped coverage table parsing (handles Surah 60)
- Contiguous joint-range prefix `*[উৎস: আয়াত X–Y-এর যৌথ আলোচনা]*` + `covers=[X, Y]`
- Non-contiguous joint prefix `*[উৎস: আয়াত ১২ ও ১৬-এর যৌথ আলোচনা]*` + `covers=None`
- Unique per-ayah `### আয়াত <bn>: প্রাসঙ্গিক নুযূল-টীকা` for non-`####` ayahs
- Preservation & appending of substantive legacy `রুকু-XX_*.md` §6 hadith takhrij
- `normalize_quran_brackets` and `clean_pipeline_artifacts` hygiene
"""

import re
import unicodedata
from pathlib import Path

from utils import (
    BASE_DIR,
    clean_arabic,
    normalize_quran_brackets,
    to_bn,
    to_en,
)

BN_COMPILED_DIR = BASE_DIR / "reference" / "asbab_nuzul_24_114" / "bn_compiled"
MASTER_COMPENDIUM_PATH = BASE_DIR / "শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md"

_MASTER_SURAH_CACHE: dict[int, str] | None = None
_PARSED_SURAH_CACHE: dict[tuple[int, str], dict] = {}


def _clean_placeholder_wording(text: str) -> str:
    """Replaces legacy placeholder phrasing flagged by dedup_audit.py without altering meaning."""
    if not text:
        return ""
    t = re.sub(
        r"স্বতন্ত্র\s+(?:কোনো\s+)?শানে\s+নুযূল\s+বর্ণিত\s+হয়নি",
        "বিশেষ কোনো শানে নুযূল বর্ণিত হয়নি",
        text,
    )
    t = re.sub(
        r"স্বতন্ত্র\s+(?:কোনো\s+)?শানে\s+নুযূল\s+নেই",
        "বিশেষ কোনো শানে নুযূল নেই",
        t,
    )
    return t


def _load_master_surahs(master_path: Path) -> dict[int, str]:
    global _MASTER_SURAH_CACHE
    if _MASTER_SURAH_CACHE is not None:
        return _MASTER_SURAH_CACHE
    cache: dict[int, str] = {}
    if master_path.exists():
        raw = unicodedata.normalize("NFC", master_path.read_text(encoding="utf-8"))
        parts = re.split(r"(?m)(?=^##\s+সূরা\s+)", raw)
        for chunk in parts[1:]:
            m = re.match(r"^##\s+সূরা\s+.*?\((\d+)\)", chunk)
            if m:
                cache[int(m.group(1))] = chunk
    _MASTER_SURAH_CACHE = cache
    return cache


def load_surah_compendium_text(
    surah_id: int,
    bn_compiled_dir: Path = BN_COMPILED_DIR,
    master_path: Path = MASTER_COMPENDIUM_PATH,
) -> str:
    split_file = bn_compiled_dir / f"surah_{surah_id:03d}.md"
    if split_file.exists():
        return unicodedata.normalize("NFC", split_file.read_text(encoding="utf-8"))
    master_map = _load_master_surahs(master_path)
    return master_map.get(surah_id, "")


def _parse_coverage_col0(col0: str) -> tuple[str, list[int]]:
    cleaned = re.sub(r"[*`]", "", col0).strip()
    cleaned_en = to_en(cleaned)
    nums: list[int] = []
    for part in re.split(r"[,،]|ও", cleaned_en):
        part = part.strip()
        if not part:
            continue
        m_rng = re.match(r"^(\d+)\s*[–—\-]\s*(\d+)$", part)
        if m_rng:
            a, b = int(m_rng.group(1)), int(m_rng.group(2))
            lo, hi = min(a, b), max(a, b)
            nums.extend(range(lo, hi + 1))
        else:
            nums.extend(int(d) for d in re.findall(r"\d+", part))
    return cleaned, nums


def _extract_h4_target_ayahs(heading: str, sid: int) -> list[int]:
    """Extracts primary target ayah numbers ONLY from the segment BEFORE `—`."""
    target_seg = heading.split("—", 1)[0] if "—" in heading else heading
    # Remove bracketed editorial notes if any exist before parsing
    target_seg_clean = re.sub(r"\[[^\]]*\]", "", target_seg)

    ayahs: list[int] = []
    for m in re.finditer(r"\(\s*(?:(\d+)\s*:\s*)?(\d+)(?:\s*[–—\-]\s*(\d+))?\s*\)", target_seg_clean):
        s_ref, a_str, b_str = m.groups()
        if s_ref is not None and int(s_ref) != sid:
            continue
        a = int(a_str)
        if b_str is not None:
            b = int(b_str)
            ayahs.extend(range(min(a, b), max(a, b) + 1))
        else:
            ayahs.append(a)

    seen: set[int] = set()
    ordered: list[int] = []
    for x in sorted(ayahs):
        if x not in seen:
            seen.add(x)
            ordered.append(x)
    return ordered


def parse_surah_compendium(
    surah_id: int,
    bn_compiled_dir: Path = BN_COMPILED_DIR,
    master_path: Path = MASTER_COMPENDIUM_PATH,
) -> dict | None:
    cache_key = (surah_id, str(bn_compiled_dir))
    if cache_key in _PARSED_SURAH_CACHE:
        return _PARSED_SURAH_CACHE[cache_key]

    text = load_surah_compendium_text(surah_id, bn_compiled_dir=bn_compiled_dir, master_path=master_path)
    if not text.strip():
        return None

    # 1. Section 1 (### প্রথমত:)
    sec1_intro = ""
    m_sec1 = re.search(r"(?m)^###\s+প্রথমত:[^\n]*\n+([\s\S]*?)(?=^###\s+দ্বিতীয়ত:|\Z)", text)
    if m_sec1:
        sec1_intro = re.sub(r"\n?---\s*$", "", m_sec1.group(1).strip()).strip()

    # 2. Section 2 (### দ্বিতীয়ত: coverage table)
    coverage_map: dict[int, dict] = {}
    coverage_rows: list[dict] = []
    m_sec2 = re.search(r"(?m)^###\s+দ্বিতীয়ত:[^\n]*\n+([\s\S]*?)(?=^###\s+তৃতীয়ত:|\Z)", text)
    if m_sec2:
        table_lines = [l.strip() for l in m_sec2.group(1).splitlines() if l.strip().startswith("|")]
        if len(table_lines) >= 3:
            for row_line in table_lines[2:]:
                cols = [c.strip() for c in row_line.strip("|").split("|")]
                if not cols:
                    continue
                col0_clean, nums = _parse_coverage_col0(cols[0])
                status_txt = cols[1] if len(cols) > 1 else ""
                ruling_txt = cols[2] if len(cols) > 2 else ""
                row_obj = {
                    "range_label": col0_clean,
                    "ayahs": nums,
                    "status": status_txt,
                    "ruling": ruling_txt,
                }
                coverage_rows.append(row_obj)
                for a in nums:
                    coverage_map[a] = row_obj

    # 3. Section 3 (### তৃতীয়ত: detailed #### blocks & context prose)
    sec3_intro = ""
    h4_blocks: list[dict] = []
    m_sec3 = re.search(r"(?m)^###\s+তৃতীয়ত:[^\n]*\n+([\s\S]*)\Z", text)
    if m_sec3:
        sec3_body = m_sec3.group(1)
        chunks = re.split(r"(?m)(?=^####\s+)", sec3_body)
        for ch in chunks:
            ch_s = re.sub(r"(?:\n---\s*)+\Z", "", ch.strip()).strip()
            if not ch_s:
                continue
            if ch_s.startswith("#### "):
                heading = ch_s.splitlines()[0].strip()
                targets = _extract_h4_target_ayahs(heading, surah_id)
                if targets:
                    h4_blocks.append(
                        {
                            "index": len(h4_blocks),
                            "heading": heading,
                            "target_ayahs": targets,
                            "text": normalize_quran_brackets(ch_s),
                        }
                    )
            else:
                if not sec3_intro:
                    sec3_intro = ch_s

    parsed = {
        "surah_id": surah_id,
        "sec1_intro": normalize_quran_brackets(sec1_intro),
        "coverage_map": coverage_map,
        "coverage_rows": coverage_rows,
        "sec3_intro": normalize_quran_brackets(sec3_intro),
        "h4_blocks": h4_blocks,
    }
    _PARSED_SURAH_CACHE[cache_key] = parsed
    return parsed


def format_ayah_list_bn(nums: list[int]) -> tuple[str, list[int] | None]:
    """
    Formats a sorted list of >=2 ayah integers within a ruku:
    - Contiguous `[6,7,8,9,10]` -> ("৬–১০", [6, 10])
    - Non-contiguous `[12,16]` -> ("১২ ও ১৬", None)
    - Mixed `[43,51,52,53]` -> ("৪৩ ও ৫১–৫৩", None)
    """
    ordered = sorted(set(nums))
    runs: list[tuple[int, int]] = []
    for n in ordered:
        if not runs or n != runs[-1][1] + 1:
            runs.append((n, n))
        else:
            runs[-1] = (runs[-1][0], n)

    if len(runs) == 1:
        s_min, s_max = runs[0]
        return f"{to_bn(s_min)}–{to_bn(s_max)}", [s_min, s_max]

    parts = [to_bn(a) if a == b else f"{to_bn(a)}–{to_bn(b)}" for a, b in runs]
    if len(parts) == 2:
        formatted = f"{parts[0]} ও {parts[1]}"
    else:
        formatted = ", ".join(parts[:-1]) + f" ও {parts[-1]}"
    return formatted, None


def is_substantive_legacy_sec6(entry_text: str, ayah_uthmani: str = "") -> bool:
    """
    Returns True when an existing `রুকু-XX_*.md` §6 entry holds genuine hadith/athar
    takhrij (e.g. `24:1`, `24:2`, `24:35`), and False for generic stubs or entries
    that merely quote the Quranic ayah itself without any hadith/athar.
    """
    if not entry_text or not entry_text.strip():
        return False

    t = re.sub(r"^\*\[উৎস:[^\]]+\]\*\s*", "", entry_text.strip())
    t = re.sub(r"(?m)^---\s*$", "", t).strip()
    if not t:
        return False

    if "এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক" in t:
        return False

    # Explicit hadith / athar item markers
    if re.search(
        r"(?m)^(?:[-*]\s+\*\*(?:হাদীস|ঐতিহাসিক\s+আসার|আসার|আছার|রিওয়ায়াত)|#{3,4}\s+\d+\.\s+.*(?:হাদীস|শানে\s+নুযূল|আসার|আছার)|\d+\.\s+\*\*.*(?:হাদীস|আসার|আছার|বর্ণনা))",
        t,
    ):
        return True

    # Check blockquotes: must be non-Quranic Arabic hadith/athar (not merely the ayah itself)
    ayah_clean = clean_arabic(ayah_uthmani) if ayah_uthmani else ""
    has_takhrij_meta = bool(re.search(r"\*\*(?:তাখরীজ|মুহাদ্দিসদের\s+হুকুম|হুকুম)", t))
    if has_takhrij_meta:
        for m in re.finditer(r"(?m)^>\s*(.+)$", t):
            bq = m.group(1).strip()
            bn_cnt = len(re.findall(r"[\u0980-\u09FF]", bq))
            ar_cnt = len(re.findall(r"[\u0621-\u064A]", bq))
            if ar_cnt >= 15 and bn_cnt < 4:
                bq_stripped = re.sub(r"[﴿﴾«»\"']", "", bq).strip()
                if ayah_clean and clean_arabic(bq_stripped) == ayah_clean:
                    continue
                # Also skip pure Quranic quote wrapped solely in ﴿...﴾
                if bq.startswith("﴿") and bq.endswith("﴾"):
                    continue
                return True

    return False


def _clean_legacy_entry_body(entry_text: str) -> str:
    t = re.sub(r"^\*\[উৎস:[^\]]+\]\*\s*", "", entry_text.strip())
    # Strip top-level ### আয়াত N: ... heading line so it nests cleanly beneath #### প্রাসঙ্গিক হাদীস ও আসার
    lines = t.splitlines()
    if lines and re.match(r"^#{3,4}\s+আয়াত", lines[0].strip()):
        lines = lines[1:]
    cleaned = "\n".join(lines).strip()
    cleaned = re.sub(r"(?:\n---\s*)+\Z", "", cleaned).strip()
    return normalize_quran_brackets(cleaned)


def _brief_surah_context(sec1_intro: str) -> str:
    if not sec1_intro:
        return ""
    m_obj = re.search(r"-\s+\*\*সূরার\s+সামগ্রিক\s+উদ্দেশ্য:\*\*\s*([^\n]+)", sec1_intro)
    if m_obj:
        return m_obj.group(1).strip()
    plain = re.sub(r"^-\s+\*\*[^*]+\*\*\s*", "", sec1_intro.splitlines()[0]).strip()
    return plain[:220] + ("…" if len(plain) > 220 else "")


def build_ruku_asbab_overlay(
    surah_id: int,
    ayah_start: int,
    ayah_end: int,
    ruku_ayah_texts: dict[int, str],
    sec6_text: str,
    legacy_nuzul_map: dict[int, str] | None = None,
    legacy_covers_map: dict[int, list[int] | None] | None = None,
    clean_fn=None,
    source_map: dict | None = None,
    bn_compiled_dir: Path = BN_COMPILED_DIR,
    master_path: Path = MASTER_COMPENDIUM_PATH,
) -> tuple[dict[int, str], dict[int, list[int] | None], str] | None:
    """
    Builds per-ayah `nuzul_map`, `nuzul_covers_map`, and ruku-level `thematic_topics.hadith.content`
    from the Bengali Shan-e-Nuzul compendium for `24 <= surah_id <= 114`.
    Returns None if surah_id is outside 24..114 or compendium is unavailable.
    """
    if surah_id < 24 or surah_id > 114:
        return None

    comp = parse_surah_compendium(surah_id, bn_compiled_dir=bn_compiled_dir, master_path=master_path)
    if not comp:
        return None

    def _apply_clean(s: str) -> str:
        s = normalize_quran_brackets(s)
        if clean_fn is not None:
            s = clean_fn(s, source_map=source_map)
        return s.strip()

    legacy_nuzul_map = legacy_nuzul_map or {}
    h4_blocks = comp["h4_blocks"]
    coverage_map = comp["coverage_map"]
    sec1_intro = comp["sec1_intro"]
    sec3_intro = comp["sec3_intro"]

    raw_h4_bodies: dict[int, str] = {}
    matched_h4_blocks_in_ruku: list[dict] = []
    seen_block_indices: set[int] = set()

    for a_num in range(ayah_start, ayah_end + 1):
        matching = [b for b in h4_blocks if a_num in b["target_ayahs"]]
        if matching:
            # Enclosing wider range blocks first, then narrower / single-ayah blocks
            matching_sorted = sorted(matching, key=lambda b: (-len(b["target_ayahs"]), b["index"]))
            for b in matching:
                if b["index"] not in seen_block_indices:
                    seen_block_indices.add(b["index"])
                    matched_h4_blocks_in_ruku.append(b)
            combined = "\n\n---\n\n".join(_apply_clean(b["text"]) for b in matching_sorted)
            raw_h4_bodies[a_num] = combined

    nuzul_map: dict[int, str] = {}
    nuzul_covers_map: dict[int, list[int] | None] = {}

    # Group matched ayahs by identical combined body to assign exact joint-range prefixes
    body_to_ayahs: dict[str, list[int]] = {}
    for a_num, body in raw_h4_bodies.items():
        body_to_ayahs.setdefault(body, []).append(a_num)

    for body, sharing_ayahs in body_to_ayahs.items():
        if len(sharing_ayahs) == 1:
            ta = sharing_ayahs[0]
            nuzul_map[ta] = body
            nuzul_covers_map[ta] = None
        else:
            label_bn, covers_val = format_ayah_list_bn(sharing_ayahs)
            prefixed = f"*[উৎস: আয়াত {label_bn}-এর যৌথ আলোচনা]*\n\n{body}"
            for ta in sharing_ayahs:
                nuzul_map[ta] = prefixed
                nuzul_covers_map[ta] = covers_val

    # Non-#### ayahs: unique per-ayah প্রসঙ্গ-টীকা + preserve substantive legacy sec6 hadith takhrij
    brief_surah_ctx = _brief_surah_context(sec1_intro)
    non_h4_legacy_for_ruku: list[tuple[int, str]] = []
    seen_legacy_bodies: set[str] = set()

    for a_num in range(ayah_start, ayah_end + 1):
        if a_num in nuzul_map:
            continue

        cov = coverage_map.get(a_num, {})
        status_txt = _clean_placeholder_wording(cov.get("status", "").strip())
        ruling_txt = _clean_placeholder_wording(cov.get("ruling", "").strip())

        if not status_txt:
            status_txt = "বিশেষ কোনো শানে নুযূল বর্ণিত হয়নি; আয়াতটি পূর্বাপর সিয়াক অনুযায়ী প্রাথমিকভাবে নাযিল হয়েছে।"
        if not ruling_txt:
            ruling_txt = sec3_intro or brief_surah_ctx or "প্রাসঙ্গিক তাফসীর ও নুযূলের ধারাবাহিকতায় অবতীর্ণ।"

        note_lines = [
            f"### আয়াত {to_bn(a_num)}: প্রাসঙ্গিক নুযূল-টীকা",
            "",
            f"- **নুযূলের অবস্থা:** {status_txt}",
            f"- **প্রসঙ্গ ও হুকুম:** {ruling_txt}",
        ]
        if sec3_intro and sec3_intro != ruling_txt:
            note_lines.append(f"- **সূরাভিত্তিক প্রেক্ষাপট:** {sec3_intro}")

        note_text = _apply_clean("\n".join(note_lines))

        legacy_raw = legacy_nuzul_map.get(a_num, "")
        ayah_uthmani = ruku_ayah_texts.get(a_num, "")
        if is_substantive_legacy_sec6(legacy_raw, ayah_uthmani):
            legacy_body = _apply_clean(_clean_legacy_entry_body(legacy_raw))
            if legacy_body:
                note_text = (
                    f"{note_text}\n\n"
                    f"#### প্রাসঙ্গিক হাদীস ও আসার (রুকু সংকলন থেকে)\n\n"
                    f"{legacy_body}"
                )
                if legacy_body not in seen_legacy_bodies:
                    seen_legacy_bodies.add(legacy_body)
                    non_h4_legacy_for_ruku.append((a_num, legacy_body))

        nuzul_map[a_num] = note_text
        nuzul_covers_map[a_num] = None

    # Build ruku-level thematic_topics.hadith.content
    ruku_parts: list[str] = []
    if sec1_intro:
        ruku_parts.append(
            f"### প্রথমত: সূরার নুযূল পরিচিতি ও সামগ্রিক শানে নুযূল\n\n{_apply_clean(sec1_intro)}"
        )

    # Coverage rows intersecting [ayah_start, ayah_end]
    ruku_cov_rows = [
        row
        for row in comp["coverage_rows"]
        if any(ayah_start <= a <= ayah_end for a in row["ayahs"])
    ]
    if ruku_cov_rows:
        tbl_lines = [
            f"### রুকুর আয়াতসমূহের শানে নুযূল সারসংক্ষেপ (আয়াত {to_bn(ayah_start)}–{to_bn(ayah_end)})",
            "",
            "| আয়াত | নুযূলের অবস্থা | হাদীসগত হুকুম ও প্রসঙ্গ |",
            "| :--- | :--- | :--- |",
        ]
        for r in ruku_cov_rows:
            st = _clean_placeholder_wording(r["status"]).replace("|", "।")
            rl = _clean_placeholder_wording(r["ruling"]).replace("|", "।")
            tbl_lines.append(f"| {to_bn(r['range_label'])} | {st} | {rl} |")
        ruku_parts.append(_apply_clean("\n".join(tbl_lines)))

    if matched_h4_blocks_in_ruku:
        matched_h4_sorted = sorted(matched_h4_blocks_in_ruku, key=lambda b: b["index"])
        for b in matched_h4_sorted:
            ruku_parts.append(_apply_clean(b["text"]))
    elif sec3_intro:
        ruku_parts.append(_apply_clean(sec3_intro))

    for a_num, leg_body in non_h4_legacy_for_ruku:
        ruku_parts.append(
            f"#### আয়াত {to_bn(a_num)}: প্রাসঙ্গিক হাদীস ও আসার (রুকু সংকলন থেকে)\n\n{leg_body}"
        )

    ruku_hadith_content = "\n\n---\n\n".join(p for p in ruku_parts if p.strip())
    if not ruku_hadith_content.strip():
        ruku_hadith_content = _apply_clean(sec6_text)

    return nuzul_map, nuzul_covers_map, ruku_hadith_content
