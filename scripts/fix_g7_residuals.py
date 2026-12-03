"""Fix remaining G7 Quranic ﴿...﴾ residuals across red rukus using Tanzil Uthmani matching."""

import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import verify_gate as vg
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project

LOOSE_MARKS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640\s]+")


CONSONANTS = set("بتثجحخدذرزسشصضطظعغفقكلمنه")


def loose_norm_with_map(uthmani: str) -> tuple[str, list[int]]:
    """Normalize Arabic to consonant skeleton while mapping each char back to original index."""
    chars = []
    idx_map = []
    for i, ch in enumerate(uthmani):
        if ch == "ة":
            ch = "ت"
        elif ch == "\u06A9":
            ch = "ك"
        # Collapse double ل (الليل/اللائي/الذين vs Uthmani single-lam ٱلَّيْلِ/ٱلَّـٰٓـِٔى/ٱلَّذَيْنِ)
        if ch == "ل" and chars and chars[-1] == "ل":
            continue
        if ch in CONSONANTS:
            chars.append(ch)
            idx_map.append(i)
    return "".join(chars), idx_map


def loose_sk(text: str) -> str:
    s, _ = loose_norm_with_map(unicodedata.normalize("NFC", text or ""))
    return s


def word_count(text: str) -> int:
    return len([w for w in re.split(r"\s+", text.strip()) if w])


def expand_to_word_bounds(orig: str, start: int, end: int) -> str:
    """Expand [start:end] in original Uthmani string to include trailing diacritics and full word boundaries."""
    while start > 0 and not orig[start - 1].isspace():
        start -= 1
    while end < len(orig) and not orig[end].isspace():
        end += 1
    return orig[start:end].strip()


def build_tanzil_verses(q) -> dict[int, list[str]]:
    """Group Tanzil Uthmani verses per surah (1..114)."""
    by_surah = {}
    for (sid, _ayah), txt in q.v.items():
        by_surah.setdefault(int(sid), []).append(str(txt).strip())
    return by_surah


def find_uthmani_match(frag: str, sid: int, verses_by_surah: dict[int, list[str]]) -> str | None:
    """Find exact Uthmani substring matching frag in Surah sid (or full Quran if len >= 8)."""
    target = loose_sk(frag)
    wc = word_count(frag)
    if len(target) < 2 or wc == 0:
        return None

    # Search current surah first
    for v in verses_by_surah.get(sid, []):
        l_v, imap = loose_norm_with_map(v)
        start_search = 0
        while True:
            pos = l_v.find(target, start_search)
            if pos == -1:
                break
            orig_start = imap[pos]
            orig_end = imap[pos + len(target) - 1] + 1
            cand = expand_to_word_bounds(v, orig_start, orig_end)
            if loose_sk(cand) == target and abs(word_count(cand) - wc) <= 2:
                return cand
            start_search = pos + 1

    # Search all surahs if fragment is long enough to avoid ambiguity
    if len(target) >= 8 and wc >= 2:
        for other_sid, vs in verses_by_surah.items():
            if other_sid == sid:
                continue
            for v in vs:
                l_v, imap = loose_norm_with_map(v)
                pos = l_v.find(target)
                if pos != -1:
                    orig_start = imap[pos]
                    orig_end = imap[pos + len(target) - 1] + 1
                    cand = expand_to_word_bounds(v, orig_start, orig_end)
                    if loose_sk(cand) == target and abs(word_count(cand) - wc) <= 2:
                        return cand
    return None


def split_basmala_and_ayahs(inner: str) -> list[str]:
    """Split ﴿...﴾ content on ۝ / • markers and leading Basmala."""
    # Replace Persian Yeh/Kaf
    inner = inner.replace("\u06cc", "\u064a").replace("\u06a9", "\u0643")
    # Split on ۝ with optional digits or bullet • or *
    parts = re.split(r"(\s*(?:\u06dd\s*[0-9٠-৯]*|•|\*)\s*)", inner)
    out = []
    for p in parts:
        if re.match(r"^\s*(?:\u06dd\s*[0-9٠-৯]*|•|\*)\s*$", p):
            out.append(p)
        else:
            s = p.strip()
            if not s:
                continue
            # Check leading Basmala followed by more text
            bm = re.match(
                r"^(بِسْمِ\s+[ٱا]للَّهِ\s+[ٱا]لرَّحْمَ[\u0640\u0670]*نِ\s+[ٱا]لرَّحِيمِ)\s+(.+)$",
                s,
            )
            if bm:
                out.append(f"\uFD3F{bm.group(1)}\uFD3E \uFD3F{bm.group(2)}\uFD3E")
            else:
                out.append(f"\uFD3F{s}\uFD3E")
    return out


def main() -> int:
    proj = Project(Config())
    q = proj.quran
    vg._build_index(q)
    verses_by_surah = build_tanzil_verses(q)

    fixed_rukus = 0
    fixed_segments = 0

    for p in sorted(glob.glob(str(ROOT / "_work" / "verify" / "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        has_g7_red = any(c["gate"] == "G7" and c["status"] == "red" for c in d.get("checks", []))
        if not has_g7_red:
            continue

        sid = d["surah"]
        md_path = Path(d["md_path"])
        md = md_path.read_text(encoding="utf-8")

        def repl_quran_token(m: re.Match) -> str:
            nonlocal fixed_segments
            inner = m.group(1)
            # First split Basmala / ۝ if present
            if "\u06dd" in inner or "•" in inner or "*" in inner or "\u06cc" in inner or "\u06a9" in inner or re.match(
                r"^بِسْمِ\s+[ٱا]للَّهِ\s+[ٱا]لرَّحْمَ[\u0640\u0670]*نِ\s+[ٱا]لرَّحِيمِ\s+.+$", inner.strip()
            ):
                pieces = split_basmala_and_ayahs(inner)
                joined = "".join(pieces)
                # Now also normalize any residual pieces inside joined
                def repl_inner(m2: re.Match) -> str:
                    seg = m2.group(1).strip()
                    k = vg.sk(seg)
                    if len(k) >= 4 and not (vg._corpus_contains(q, k) or k in vg._SK_SURAH.get(sid, "")):
                        um = find_uthmani_match(seg, sid, verses_by_surah)
                        if um:
                            return f"\uFD3F{um}\uFD3E"
                    return m2.group(0)
                joined2 = vg.QURAN_QUOTE.sub(repl_inner, joined)
                if joined2 != m.group(0):
                    fixed_segments += 1
                return joined2

            # Single ﴿...﴾ block: check if any fragment fails vg.sk
            needs_fix = False
            for frag in vg.frags(inner):
                frag_s = re.sub(r"\s+", " ", frag).strip()
                k = vg.sk(frag_s)
                if len(k) >= 4 and not (vg._corpus_contains(q, k) or k in vg._SK_SURAH.get(sid, "")):
                    needs_fix = True
                    break
            if not needs_fix:
                return m.group(0)

            # Try matching whole inner or each ellipsis-separated fragment
            if "..." in inner or "…" in inner:
                sub_parts = re.split(r"(\s*(?:\.\.\.|…)\s*)", inner)
                changed_sub = False
                new_subs = []
                for sp in sub_parts:
                    if re.match(r"^\s*(?:\.\.\.|…)\s*$", sp):
                        new_subs.append(sp)
                    else:
                        sps = sp.strip()
                        k = vg.sk(sps)
                        if len(k) >= 4 and not (vg._corpus_contains(q, k) or k in vg._SK_SURAH.get(sid, "")):
                            um = find_uthmani_match(sps, sid, verses_by_surah)
                            if um:
                                new_subs.append(um)
                                changed_sub = True
                                continue
                        new_subs.append(sp)
                if changed_sub:
                    fixed_segments += 1
                    return "\uFD3F" + "".join(new_subs) + "\uFD3E"
            else:
                um = find_uthmani_match(inner, sid, verses_by_surah)
                if um:
                    fixed_segments += 1
                    return f"\uFD3F{um}\uFD3E"
            return m.group(0)

        new_md = vg.QURAN_QUOTE.sub(repl_quran_token, md)
        if new_md != md:
            md_path.write_text(new_md, encoding="utf-8")
            fixed_rukus += 1

    print(f"Fixed {fixed_segments} Quranic tokens across {fixed_rukus} rukus.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
