# -*- coding: utf-8 -*-
"""
verify_bn_asbab.py — Validates per-batch (`24-32`, etc.) or `--final` assembled
Two-Tier Hybrid Shan-e-Nuzul compendium (`reference/asbab_nuzul_24_114/bn_compiled/`
and `শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md`).
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from utils import BASE_DIR, load_ruku_map, to_en

DEFAULT_IN_DIR = BASE_DIR / "reference" / "asbab_nuzul_24_114" / "bn_compiled"
DEFAULT_MASTER = BASE_DIR / "শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md"

WEAK_HUKM_RE = re.compile(
    r"(?:যঈফ|মুরসাল|মুনকাতি|মু[‘']আল্লাক|মুনকার|মাওযূ|মাতরূক|বাতিল|মু[‘']দাল|প্রমাণিত\s+হয়নি|মাজহূল)"
)


def _norm_bn(s: str) -> str:
    return s.replace("\u200d", "").replace("\u200c", "").replace("\u09df", "\u09af")


BANNED_PLACEHOLDER_RES = [
    re.compile(
        _norm_bn(r"স্বতন্ত্র\s+(?:কোনো\s+)?শানে\s+নুযূল[^\n।]{0,40}?(?:বর্ণিত\s+হয়নি|নেই)")
    ),
    re.compile(_norm_bn(r"এই\s+রুকুর\s+আয়াতসমূহ\s+সংশ্লিষ্ট\s+ঐতিহাসিক")),
]


def slug_no_marks(heading: str) -> str:
    """Reproduces the exact anchor slugification used in front_matter.md TOC."""
    out = []
    for ch in heading.strip().lower():
        cat = unicodedata.category(ch)
        if cat in ("Mn", "Mc"):
            continue
        if ch == " " or ch == "-":
            out.append("-")
        elif cat.startswith("L") or cat.startswith("N"):
            out.append(ch)
    return "".join(out)


def parse_batch_spec(spec: str) -> list[int]:
    ids: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            sa, sb = int(a.strip()), int(b.strip())
            for k in range(min(sa, sb), max(sa, sb) + 1):
                ids.add(k)
        else:
            ids.add(int(part))
    invalid = [x for x in ids if x < 24 or x > 114]
    if invalid:
        raise ValueError(f"Surah IDs out of range (24–114): {invalid}")
    return sorted(ids)


def _check_quote_hygiene(text: str, label: str, errors: list[str]) -> None:
    lines = text.splitlines()

    # 1. Global balance for ﴿...﴾ and «...»
    if text.count("﴿") != text.count("﴾"):
        errors.append(f"{label}: Unbalanced ﴿/﴾ globally ({text.count('﴿')} open vs {text.count('﴾')} close)")
    if text.count("«") != text.count("»"):
        errors.append(f"{label}: Unbalanced «/» globally ({text.count('«')} open vs {text.count('»')} close)")

    # 2. Per-line ﴿/﴾ check & ordering
    for ln, line in enumerate(lines, 1):
        if line.count("﴿") != line.count("﴾"):
            errors.append(f"{label} L{ln}: Unbalanced ﴿/﴾ on line")
        depth = 0
        for ch in line:
            if ch == "﴿":
                depth += 1
            elif ch == "﴾":
                depth -= 1
                if depth < 0:
                    errors.append(f"{label} L{ln}: Closing ﴾ before opening ﴿")
                    break

    # 3. Blockquote `>` hygiene + `«/»` balance
    in_bq = False
    bq_start = 0
    bq_buf: list[str] = []

    def _flush_bq():
        nonlocal bq_buf, bq_start
        if not bq_buf:
            return
        joined = "\n".join(bq_buf)
        if joined.count("«") != joined.count("»"):
            errors.append(f"{label} L{bq_start}: Unbalanced «/» inside > blockquote")
        bq_buf = []

    for ln, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith(">"):
            if not in_bq:
                in_bq = True
                bq_start = ln
            bq_buf.append(line)
            # No Bengali characters allowed inside `>` quote lines (labels must be above `>`)
            if re.search(r"[\u0980-\u09FF]", stripped):
                errors.append(f"{label} L{ln}: Bengali text/label found inside '>' blockquote: {stripped[:80]}")
        else:
            if in_bq:
                _flush_bq()
                in_bq = False
            if line.count("«") != line.count("»"):
                errors.append(f"{label} L{ln}: Unbalanced «/» on line: {line[:80]}")
    if in_bq:
        _flush_bq()

    # 4. No Bengali characters inside «...»
    for m in re.finditer(r"«([^«»]*)»", text, flags=re.DOTALL):
        inner = m.group(1)
        if re.search(r"[\u0980-\u09FF]", inner):
            ln = text[: m.start()].count("\n") + 1
            errors.append(f"{label} L{ln}: Bengali characters inside «...»: {inner[:60]!r}")


def _parse_coverage_col0(col0: str) -> list[int]:
    cleaned = re.sub(r"[*`]", "", col0).strip()
    cleaned_en = to_en(cleaned)
    nums: list[int] = []
    # Split on comma or Bengali ও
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
    return nums


def _extract_h4_target_ayahs(heading: str, sid: int) -> tuple[list[int], list[str]]:
    errs: list[str] = []
    if "—" not in heading:
        errs.append(f"Missing '—' separator in heading: {heading[:90]}")
        target_seg = heading
    else:
        target_seg = heading.split("—", 1)[0]

    # Disallow legacy heading variants
    if "الآية" in target_seg:
        errs.append(f"Non-standard Arabic 'الآية' in heading: {target_seg}")
    if "আয়াতদ্বয়" in target_seg:
        errs.append(f"Non-standard 'আয়াতদ্বয়' in heading (use 'আয়াতসমূহ'): {target_seg}")
    if "[" in target_seg or "]" in target_seg:
        errs.append(f"Editorial bracket inside heading target segment: {target_seg}")

    ayahs: list[int] = []
    # Match (sid:a-b) or (sid:a) or (a-b)
    for m in re.finditer(r"\(\s*(?:(\d+)\s*:\s*)?(\d+)(?:\s*[–—\-]\s*(\d+))?\s*\)", target_seg):
        s_ref, a_str, b_str = m.groups()
        if s_ref is not None and int(s_ref) != sid:
            errs.append(f"Mismatched surah ref {s_ref} in Surah {sid} heading: {target_seg}")
            continue
        a = int(a_str)
        if b_str is not None:
            b = int(b_str)
            if a > b:
                errs.append(f"Reversed ayah range ({a}–{b}) in heading: {target_seg}")
            ayahs.extend(range(min(a, b), max(a, b) + 1))
        else:
            ayahs.append(a)

    # Check reversed pair across two parenthesized refs like (26:215) ... (26:214)
    if len(ayahs) >= 2 and ayahs != sorted(ayahs):
        errs.append(f"Non-ascending ayah reference order {ayahs} in heading: {target_seg}")

    # Preserve unique ascending order
    seen: set[int] = set()
    ordered: list[int] = []
    for x in ayahs:
        if x not in seen:
            seen.add(x)
            ordered.append(x)
    return ordered, errs


def verify_front_matter(fm_text: str, surah_h2_by_id: dict[int, str] | None = None) -> list[str]:
    errors: list[str] = []
    label = "front_matter.md"

    if unicodedata.normalize("NFC", fm_text) != fm_text:
        errors.append(f"{label}: Not Unicode NFC normalized")

    if "প্রাঞ্জল বৈজ্ঞানিক আরবি ভাষায়" in fm_text:
        errors.append(f"{label}: Stale Arabic scope description ('প্রাঞ্জল বৈজ্ঞানিক আরবি ভাষায়') still present")

    for req in ("## প্রথমত:", "## দ্বিতীয়ত:", "## তৃতীয়ত:", "## সূচিপত্র (সূরাসমূহ)"):
        if req not in fm_text:
            errors.append(f"{label}: Missing required heading {req!r}")

    _check_quote_hygiene(fm_text, label, errors)

    # Check general index table (91 rows: 24..114)
    m_t3 = re.search(r"(?m)^##\s+তৃতীয়ত:.*?\n([\s\S]*?)(?=^##\s+সূচিপত্র|\Z)", fm_text)
    if m_t3:
        t_rows = [l for l in m_t3.group(1).splitlines() if l.strip().startswith("|")]
        data_rows = t_rows[2:] if len(t_rows) >= 2 else []
        table_sids = []
        for r in data_rows:
            cols = [c.strip() for c in r.strip("|").split("|")]
            if cols and cols[0].isdigit():
                table_sids.append(int(cols[0]))
        if table_sids != list(range(24, 115)):
            errors.append(f"{label}: General index table surah IDs mismatch (got {len(table_sids)} rows)")

    # Check TOC anchor links (91 links)
    m_toc = re.search(r"(?m)^##\s+সূচিপত্র\s*\(সূরাসমূহ\)\s*\n+([\s\S]*?)\Z", fm_text)
    if not m_toc:
        errors.append(f"{label}: Missing ## সূচিপত্র (সূরাসমূহ) body")
    else:
        toc_lines = [l.strip() for l in m_toc.group(1).splitlines() if l.strip().startswith("- [")]
        if len(toc_lines) != 91:
            errors.append(f"{label}: Expected 91 TOC links, found {len(toc_lines)}")
        for tl in toc_lines:
            m_anc = re.search(r"\((\d+)\)[^\n]*\]\(#([^)]+)\)$", tl)
            if not m_anc:
                errors.append(f"{label}: Malformed TOC link line: {tl[:80]}")
                continue
            sid = int(m_anc.group(1))
            anc = m_anc.group(2)
            if surah_h2_by_id is not None:
                h2 = surah_h2_by_id.get(sid)
                if not h2:
                    errors.append(f"{label}: Missing H2 heading for Surah {sid} in assembled file")
                else:
                    expected_slug = slug_no_marks(h2)
                    if anc != expected_slug:
                        errors.append(
                            f"{label}: TOC anchor mismatch for Surah {sid}: #{anc} != #{expected_slug}"
                        )
    return errors


def verify_surah(sid: int, text: str, ruku_entry: dict) -> tuple[list[str], str | None]:
    errors: list[str] = []
    label = f"surah_{sid:03d}.md"

    # 1. NFC check
    if unicodedata.normalize("NFC", text) != text:
        errors.append(f"{label}: Not Unicode NFC normalized")

    # 2. H2 Surah heading + ayah count check
    expected_ayah_count = ruku_entry.get("ayah_count") or ruku_entry.get("total_ayahs")
    if not expected_ayah_count and ruku_entry.get("rukus"):
        last_r = ruku_entry["rukus"][-1]
        expected_ayah_count = last_r["ayah_end"] if isinstance(last_r, dict) else last_r[1]

    m_h2 = re.match(r"^##\s+(সূরা\s+.+?\((\d+)\).*?আয়াত সংখ্যা:\s*(\d+)\])", text)
    h2_text = None
    if not m_h2:
        errors.append(f"{label}: Missing or malformed H2 heading (`## সূরা ... (<sid>) — [..., আয়াত সংখ্যা: <N>]`)")
    else:
        h2_text = m_h2.group(1).strip()
        h2_sid = int(m_h2.group(2))
        h2_count = int(m_h2.group(3))
        if h2_sid != sid:
            errors.append(f"{label}: H2 surah id {h2_sid} != expected {sid}")
        if expected_ayah_count and h2_count != expected_ayah_count:
            errors.append(f"{label}: H2 ayah count {h2_count} != ruku_map {expected_ayah_count}")

    # 3. Required H3 subsections
    for h3_pat, h3_name in (
        (r"(?m)^###\s+প্রথমত:", "### প্রথমত:"),
        (r"(?m)^###\s+দ্বিতীয়ত:", "### দ্বিতীয়ত:"),
        (r"(?m)^###\s+তৃতীয়ত:", "### তৃতীয়ত:"),
    ):
        if not re.search(h3_pat, text):
            errors.append(f"{label}: Missing required heading {h3_name}")

    # 4. Banned placeholder phrase check
    norm_text = _norm_bn(text)
    for pat in BANNED_PLACEHOLDER_RES:
        if pat.search(norm_text):
            errors.append(f"{label}: Found banned placeholder phrase matching {pat.pattern!r}")

    # 5. Coverage table completeness (1..N)
    m_sec2 = re.search(r"(?m)^###\s+দ্বিতীয়ত:.*?\n([\s\S]*?)(?=^###\s+তৃতীয়ত:|\Z)", text)
    if m_sec2 and expected_ayah_count:
        table_lines = [l.strip() for l in m_sec2.group(1).splitlines() if l.strip().startswith("|")]
        if len(table_lines) < 3:
            errors.append(f"{label}: Coverage table under ### দ্বিতীয়ত: missing or empty")
        else:
            covered: set[int] = set()
            for row in table_lines[2:]:
                cols = [c.strip() for c in row.strip("|").split("|")]
                if cols:
                    for n in _parse_coverage_col0(cols[0]):
                        covered.add(n)
            expected_set = set(range(1, expected_ayah_count + 1))
            missing = sorted(expected_set - covered)
            extra = sorted(covered - expected_set)
            if missing:
                errors.append(f"{label}: Coverage table missing ayahs: {missing}")
            if extra:
                errors.append(f"{label}: Coverage table has out-of-range ayahs: {extra}")

    # 6. Quote hygiene (﴿...﴾, «...», >, no Bengali in «...» or >)
    _check_quote_hygiene(text, label, errors)

    # 7. Ruku lookup map for cross-ruku boundary checks
    ayah_to_ruku: dict[int, int] = {}
    for r_idx, r_item in enumerate(ruku_entry.get("rukus", []), 1):
        rs = r_item["ayah_start"] if isinstance(r_item, dict) else r_item[0]
        re_ = r_item["ayah_end"] if isinstance(r_item, dict) else r_item[1]
        for a in range(rs, re_ + 1):
            ayah_to_ruku[a] = r_idx

    # 8. ### তৃতীয়ত: and Two-Tier #### blocks
    m_sec3 = re.search(r"(?m)^###\s+তৃতীয়ত:[^\n]*\n([\s\S]*)\Z", text)
    if m_sec3:
        sec3_body = m_sec3.group(1)
        h4_chunks = re.split(r"(?m)(?=^####\s+)", sec3_body)
        h4_blocks = [c.strip() for c in h4_chunks if c.lstrip().startswith("#### ")]

        if not h4_blocks:
            # Context-only surahs (e.g., 71, 91, 101, 105)
            cleaned_pre = re.sub(r"^---\s*$", "", sec3_body, flags=re.MULTILINE).strip()
            if len(cleaned_pre) < 40 or ("প্রসঙ্গ" not in cleaned_pre and "নুযূল" not in cleaned_pre):
                errors.append(
                    f"{label}: Zero #### blocks and missing/too-short context summary under ### তৃতীয়ত:"
                )
        else:
            for b_idx, block in enumerate(h4_blocks, 1):
                b_lines = block.splitlines()
                heading = b_lines[0].strip()
                target_ayahs, h_errs = _extract_h4_target_ayahs(heading, sid)
                for he in h_errs:
                    errors.append(f"{label} block #{b_idx}: {he}")
                if not target_ayahs:
                    errors.append(f"{label} block #{b_idx}: Could not extract target ayah(s) from {heading[:80]}")
                else:
                    if expected_ayah_count and any(a < 1 or a > expected_ayah_count for a in target_ayahs):
                        errors.append(f"{label} block #{b_idx}: Target ayahs {target_ayahs} out of 1..{expected_ayah_count}")
                    rukus_touched = {ayah_to_ruku.get(a) for a in target_ayahs if a in ayah_to_ruku}
                    if len(rukus_touched) > 1:
                        errors.append(
                            f"{label} block #{b_idx}: Cross-ruku heading ({target_ayahs} spans rukus {sorted(rukus_touched)}): {heading[:80]}"
                        )

                # Must have **অর্থ:** before Tier 1
                m_t1 = re.search(r"(?m)^#####\s+প্রথম স্তর:", block)
                m_t2 = re.search(r"(?m)^#####\s+দ্বিতীয় স্তর:", block)
                if not m_t1:
                    errors.append(f"{label} block #{b_idx} ({heading[:50]}): Missing `##### প্রথম স্তর:`")
                if not m_t2:
                    errors.append(f"{label} block #{b_idx} ({heading[:50]}): Missing `##### দ্বিতীয় স্তর:`")
                if not (m_t1 and m_t2):
                    continue
                if m_t1.start() > m_t2.start():
                    errors.append(f"{label} block #{b_idx}: Tier 2 appears before Tier 1")
                    continue

                pre_t1 = block[: m_t1.start()]
                if "**অর্থ:**" not in pre_t1:
                    errors.append(f"{label} block #{b_idx} ({heading[:50]}): Missing `**অর্থ:**` before Tier 1")

                t1_body = block[m_t1.end() : m_t2.start()]
                t2_body = block[m_t2.end() :]

                if "**প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:**" not in t1_body:
                    errors.append(
                        f"{label} block #{b_idx} ({heading[:50]}): Missing `- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:**` in Tier 1"
                    )
                if "**সারসংক্ষেপ ও তাহকীকী ফায়সালা" not in t2_body:
                    errors.append(
                        f"{label} block #{b_idx} ({heading[:50]}): Missing `- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):**` in Tier 2"
                    )

                # Parse Tier 1 & Tier 2 numbered narrations (0-3 spaces indent)
                t1_matches = list(re.finditer(r"(?m)^[ \t]{0,3}(\d+)\.\s+\*\*([^\n]+)\*\*", t1_body))
                t2_matches = list(re.finditer(r"(?m)^[ \t]{0,3}(\d+)\.\s+\*\*([^\n]+)\*\*", t2_body))

                t1_indices = [int(m.group(1)) for m in t1_matches]
                t2_indices = [int(m.group(1)) for m in t2_matches]

                if not t1_indices:
                    errors.append(f"{label} block #{b_idx} ({heading[:50]}): No numbered narrations in Tier 1")
                elif t1_indices != list(range(1, len(t1_indices) + 1)):
                    errors.append(
                        f"{label} block #{b_idx} ({heading[:50]}): Non-contiguous Tier 1 numbering {t1_indices}"
                    )

                if t1_indices != t2_indices:
                    errors.append(
                        f"{label} block #{b_idx} ({heading[:50]}): Tier 1/Tier 2 narration count/index mismatch (Tier 1={t1_indices}, Tier 2={t2_indices})"
                    )

                # Validate each Tier 1 item
                for i, tm in enumerate(t1_matches):
                    item_end = t1_matches[i + 1].start() if i + 1 < len(t1_matches) else len(t1_body)
                    item_txt = t1_body[tm.start() : item_end]
                    has_quote = ">" in item_txt
                    has_trans = "**অনুবাদ:**" in item_txt
                    is_xref = any(w in item_txt for w in ("উল্লিখিত", "অতিবাহিত", "পূর্বে বর্ণিত"))
                    if has_quote and not has_trans:
                        errors.append(
                            f"{label} block #{b_idx} Tier 1 #{tm.group(1)}: Missing `**অনুবাদ:**` for Arabic matn"
                        )
                    elif not has_quote and not has_trans and not is_xref:
                        errors.append(
                            f"{label} block #{b_idx} Tier 1 #{tm.group(1)}: Missing `> «...»` and `**অনুবাদ:**`"
                        )

                # Validate each Tier 2 item
                for i, tm in enumerate(t2_matches):
                    item_end = t2_matches[i + 1].start() if i + 1 < len(t2_matches) else len(t2_body)
                    item_txt = t2_body[tm.start() : item_end]
                    n_idx = tm.group(1)
                    if "**তাখরীজ ও উৎস:**" not in item_txt:
                        errors.append(
                            f"{label} block #{b_idx} Tier 2 #{n_idx}: Missing `**তাখরীজ ও উৎস:**`"
                        )
                    if "**সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:**" not in item_txt:
                        errors.append(
                            f"{label} block #{b_idx} Tier 2 #{n_idx}: Missing `**সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:**`"
                        )
                    if WEAK_HUKM_RE.search(tm.group(2) + "\n" + item_txt):
                        if "**যঈফ/মুরসাল পর্যালোচনা:**" not in item_txt:
                            errors.append(
                                f"{label} block #{b_idx} Tier 2 #{n_idx}: Weak/Mursal/Mawdu' narration missing `**যঈফ/মুরসাল পর্যালোচনা:**`"
                            )

    return errors, h2_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Two-Tier Hybrid Shan-e-Nuzul compendium batches or final file.")
    parser.add_argument("batch", nargs="?", default=None, help="Surah range/list, e.g. '24-32'")
    parser.add_argument("--final", action="store_true", help="Validate full 91 surahs + assembled master file + TOC anchors")
    parser.add_argument("--in-dir", type=Path, default=DEFAULT_IN_DIR, help="Path to bn_compiled directory")
    parser.add_argument("--file", type=Path, default=DEFAULT_MASTER, help="Path to assembled master markdown file")
    parser.add_argument("--check-front-matter", action="store_true", help="Also verify front_matter.md")
    args = parser.parse_args()

    if not args.final and not args.batch:
        parser.error("Provide a batch range (e.g. `24-32`) or `--final`.")

    ruku_map = load_ruku_map()
    all_errors: list[str] = []

    if args.final:
        surah_ids = list(range(24, 115))
        check_fm = True
    else:
        surah_ids = parse_batch_spec(args.batch)
        check_fm = args.check_front_matter or (24 in surah_ids)

    h2_by_id: dict[int, str] = {}
    for sid in surah_ids:
        s_path = args.in_dir / f"surah_{sid:03d}.md"
        if not s_path.exists():
            all_errors.append(f"Missing split file: {s_path}")
            continue
        s_text = s_path.read_text(encoding="utf-8")
        errs, h2_txt = verify_surah(sid, s_text, ruku_map[str(sid)])
        all_errors.extend(errs)
        if h2_txt:
            h2_by_id[sid] = h2_txt

    if check_fm:
        fm_path = args.in_dir / "front_matter.md"
        if not fm_path.exists():
            all_errors.append(f"Missing front_matter.md: {fm_path}")
        else:
            fm_text = fm_path.read_text(encoding="utf-8")
            all_errors.extend(
                verify_front_matter(fm_text, surah_h2_by_id=h2_by_id if args.final else None)
            )

    if args.final:
        if not args.file.exists():
            all_errors.append(f"Missing assembled master file: {args.file}")
        else:
            master_txt = args.file.read_text(encoding="utf-8")
            if unicodedata.normalize("NFC", master_txt) != master_txt:
                all_errors.append(f"{args.file.name}: Assembled file is not NFC normalized")
            parts = re.split(r"(?m)(?=^##\s+সূরা\s+)", master_txt)
            if len(parts) != 92:
                all_errors.append(f"{args.file.name}: Expected 92 parts (1 front_matter + 91 surahs), got {len(parts)}")
            else:
                master_h2: dict[int, str] = {}
                for chunk in parts[1:]:
                    m_h = re.match(r"^##\s+(সূরা\s+.+?\((\d+)\).*)", chunk)
                    if m_h:
                        master_h2[int(m_h.group(2))] = m_h.group(1).strip()
                all_errors.extend(verify_front_matter(parts[0], surah_h2_by_id=master_h2))
                # Also confirm assembled matches bn_compiled assembly
                from assemble_bn_asbab import assemble_text
                try:
                    expected_assembled = assemble_text(args.in_dir)
                    if master_txt != expected_assembled:
                        all_errors.append(
                            f"{args.file.name}: Master file differs from assembled bn_compiled/ (run scripts/assemble_bn_asbab.py)"
                        )
                except Exception as exc:
                    all_errors.append(f"{args.file.name}: Could not compare against bn_compiled/: {exc}")

    if all_errors:
        print(f"✗ VERIFICATION FAILED: {len(all_errors)} error(s) across {len(surah_ids)} surah(s):")
        for e in all_errors[:80]:
            print(f"  - {e}")
        if len(all_errors) > 80:
            print(f"  ... and {len(all_errors) - 80} more error(s).")
        return 1

    mode_str = "FINAL (91 surahs + assembled master)" if args.final else f"batch ({surah_ids[0]}–{surah_ids[-1]}, {len(surah_ids)} surahs)"
    print(f"✓ VERIFICATION PASSED: {mode_str} — zero errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
