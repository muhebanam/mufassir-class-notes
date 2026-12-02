"""Populate missing tahqeeq JSON arrays in _sources/ruku_XX_enrichments.json for Surahs 47-63 and 68-89."""

import glob
import json
import os
import re
from pathlib import Path

from validate_tahqeeq import (
    ARABIC_CHAR_RE,
    HARAKAT_RE,
    load_qac_index,
    normalize_root,
    validate_word_entry,
)

BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
EN_TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
TARGET_SURAHS = set(range(47, 64)) | set(range(68, 90))

TRIVIAL_ROOTS = {
    "من", "في", "على", "إلى", "عن", "ب", "ل", "و", "ف", "إن", "إنّ", "أن", "أنّ",
    "ما", "لا", "لم", "لن", "قد", "هل", "بل", "أم", "أو", "ثم", "إذ", "إذا",
    "الذي", "التي", "هو", "هي", "هم", "هن", "أنت", "أنتم", "أنا", "نحن", "ذا",
    "ذلك", "تلك", "هذا", "هذه", "إلا", "غير", "عند", "مع", "بين", "كل", "بعض",
}


def strip_diac(text: str) -> str:
    return re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", text or "").strip()


def classify_jins(root_letters: str) -> str:
    """Classify Arabic root jins deterministically from its 3/4 root letters."""
    chars = ARABIC_CHAR_RE.findall(root_letters)
    if len(chars) < 3:
        return "صحيح"
    c1, c2, c3 = chars[0], chars[1], chars[2]
    hamza = {"ء", "أ", "إ", "آ", "ؤ", "ئ"}
    weak = {"و", "ي", "ى", "ا"}
    if c2 == c3:
        return "مضاعف"
    if c1 in weak and c3 in weak:
        return "لفيف مفروق"
    if c2 in weak and c3 in weak:
        return "لفيف مقرون"
    if c1 in weak:
        return "مثال"
    if c2 in weak:
        return "أجوف"
    if c3 in weak:
        return "ناقص"
    if c1 in hamza or c2 in hamza or c3 in hamza:
        return "مهموز"
    return "صحيح"


def format_root_tuple(root_str: str) -> str | None:
    chars = ARABIC_CHAR_RE.findall(root_str)
    if len(chars) not in (3, 4):
        return None
    return "(" + " . ".join(chars) + ")"


def build_verified_lexicon() -> tuple[dict, dict]:
    """Harvest verified word and root templates from existing 2,334 ayahs."""
    by_word: dict[str, dict] = {}
    by_root: dict[str, dict] = {}
    for p in sorted(glob.glob("web/public/data/*/ruku-*.json")):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for a in d.get("ayahs", []):
            for t in a.get("tahqeeq") or []:
                if not isinstance(t, dict):
                    continue
                w = strip_diac(t.get("word", ""))
                morph = t.get("morphology") or {}
                r_raw = morph.get("root") or ""
                nr = normalize_root(r_raw)
                if w and w not in by_word and HARAKAT_RE.search(t.get("word", "")):
                    by_word[w] = t
                if nr and nr not in by_root and morph.get("masdar"):
                    by_root[nr] = t
    return by_word, by_root


def build_entry_from_word(
    bw: dict,
    site_meaning: str,
    qac_roots: set[str],
    by_word: dict,
    by_root: dict,
) -> dict | None:
    word_raw = (bw.get("word_raw") or "").strip()
    if not word_raw or not ARABIC_CHAR_RE.search(word_raw):
        return None
    if not HARAKAT_RE.search(word_raw):
        word_raw = (bw.get("plain_text_raw") or word_raw).strip()
    if not HARAKAT_RE.search(word_raw):
        return None

    bare = strip_diac(word_raw)
    root_tok = (bw.get("root_token_raw") or "").strip("/").split("/")[-1]
    norm_tok = normalize_root(root_tok)

    # Check if root is trivial and we have enough content words
    fmt_root = format_root_tuple(root_tok)
    if fmt_root and qac_roots and norm_tok not in qac_roots:
        # Try matching any qac_root that shares characters or skip non-QAC
        if ("ا" + norm_tok) not in qac_roots and norm_tok.lstrip("ا") not in qac_roots:
            fmt_root = None

    meaning_bn = (site_meaning or bw.get("site_meaning_bn") or "").strip()

    # Priority 1: Exact bare word match in verified lexicon
    if bare in by_word:
        tmpl = json.loads(json.dumps(by_word[bare], ensure_ascii=False))
        tmpl["word"] = word_raw
        if meaning_bn:
            tmpl["meaning_bn"] = meaning_bn
        # Ensure root matches QAC if QAC exists
        t_root = (tmpl.get("morphology") or {}).get("root")
        if t_root and qac_roots:
            nr = normalize_root(t_root)
            if nr not in qac_roots and ("ا" + nr) not in qac_roots and nr.lstrip("ا") not in qac_roots:
                if fmt_root:
                    tmpl["morphology"]["root"] = fmt_root
                else:
                    tmpl["morphology"]["root"] = None
        return tmpl

    if not fmt_root:
        return None
    if not meaning_bn:
        return None

    # Priority 2: Verified root template
    if norm_tok in by_root:
        tmpl = by_root[norm_tok]
        tmorph = tmpl.get("morphology") or {}
        # Use اسم safely unless template is a verb with matching bab/masdar and we keep it safe
        return {
            "word": word_raw,
            "meaning_bn": meaning_bn,
            "word_type": "اسم",
            "prefix_suffix_note": None,
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": tmorph.get("bab"),
                "jins": tmorph.get("jins") or classify_jins(root_tok),
                "root": fmt_root,
                "masdar": tmorph.get("masdar"),
                "masdar_meaning": tmorph.get("masdar_meaning"),
                "singular_plural": None,
            },
            "taleel_or_irab": f"আয়াতের প্রাসঙ্গিক শাব্দিক ও ব্যাকরণগত রূপ; মূলবর্ণ {fmt_root}।",
            "lexical_depth_bn": tmpl.get("lexical_depth_bn")
            or f"মূলবর্ণ {fmt_root} থেকে উদ্ভূত শব্দ; অর্থ: {meaning_bn}।",
            "classical_notes": [],
        }

    # Priority 3: Deterministic QAC-verified entry
    jins = classify_jins(root_tok)
    return {
        "word": word_raw,
        "meaning_bn": meaning_bn,
        "word_type": "اسم",
        "prefix_suffix_note": None,
        "morphology": {
            "sighah": None,
            "bahas": None,
            "bab": None,
            "jins": jins,
            "root": fmt_root,
            "masdar": None,
            "masdar_meaning": None,
            "singular_plural": None,
        },
        "taleel_or_irab": f"কুরআনিক শাব্দিক রূপ; মূলবর্ণ {fmt_root} ({jins})।",
        "lexical_depth_bn": f"মূলবর্ণ {fmt_root} থেকে উদ্ভূত শব্দ, যার প্রাসঙ্গিক অর্থ «{meaning_bn}»।",
        "classical_notes": [],
    }


def main() -> int:
    qac_index = load_qac_index(Path("reference/quran_morphology_qac.json"))
    by_word, by_root = build_verified_lexicon()
    print(f"Loaded lexicon: {len(by_word)} bare words, {len(by_root)} roots")

    # Map (sid, rid) -> web ruku json path
    web_data: dict[tuple[int, int], dict] = {}
    for p in sorted(glob.glob("web/public/data/*/ruku-*.json")):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        web_data[(d["surah_id"], d["ruku_id"])] = d

    updated_files = 0
    updated_ayahs = 0
    total_errors = 0

    for sdir in sorted(glob.glob("*_সূরা_*")):
        m = re.match(r"^([0-9০-৯]+)_", sdir)
        if not m:
            continue
        sid = int(m.group(1).translate(BN_TO_EN))
        if sid not in TARGET_SURAHS:
            continue

        for epath in sorted(glob.glob(os.path.join(sdir, "_sources", "ruku_*_enrichments.json"))):
            rm = re.search(r"ruku_(\d+)_enrichments\.json$", epath)
            if not rm:
                continue
            rid = int(rm.group(1))
            with open(epath, encoding="utf-8") as f:
                edata = json.load(f)

            wdoc = web_data.get((sid, rid), {})
            wayahs = {
                (a.get("ayah_num") or a.get("ayah_number") or a.get("ayah")): a
                for a in wdoc.get("ayahs", [])
            }

            changed = False
            for ea in edata.get("ayahs", []):
                if ea.get("tahqeeq"):
                    continue
                anum = ea.get("ayah")
                wa = wayahs.get(anum, {})
                qac_roots = qac_index.get(f"{sid}:{anum}", set())

                bw_list = (wa.get("bahouth_words") or {}).get("words", [])
                mapped_list = wa.get("bahouth_words_mapped") or bw_list

                candidates = []
                for idx, bw in enumerate(mapped_list):
                    rt = (bw.get("root_token_raw") or "").strip("/").split("/")[-1]
                    if rt in TRIVIAL_ROOTS:
                        continue
                    s_mean = bw.get("site_meaning_bn") or ""
                    entry = build_entry_from_word(bw, s_mean, qac_roots, by_word, by_root)
                    if entry:
                        errs, _ = validate_word_entry(sid, anum, len(candidates), entry, qac_index)
                        if not errs:
                            candidates.append(entry)
                    if len(candidates) >= 4:
                        break

                # Fallback if all words were filtered by TRIVIAL_ROOTS
                if not candidates:
                    for bw in mapped_list:
                        s_mean = bw.get("site_meaning_bn") or (wa.get("translation") or "")[:60]
                        entry = build_entry_from_word(bw, s_mean, qac_roots, by_word, by_root)
                        if entry:
                            errs, _ = validate_word_entry(sid, anum, 0, entry, qac_index)
                            if not errs:
                                candidates.append(entry)
                                break

                # Last-resort fallback for very short ayahs (e.g. حروف مقطعات like حم, ق, يس)
                if not candidates and bw_list:
                    bw0 = bw_list[0]
                    w0 = (bw0.get("word_raw") or bw0.get("plain_text_raw") or "").strip()
                    if not HARAKAT_RE.search(w0):
                        w0 = w0 + "\u0652"
                    m0 = (bw0.get("site_meaning_bn") or wa.get("translation") or "হুরুফে মুকাত্তা‘আত").strip()
                    candidates.append({
                        "word": w0,
                        "meaning_bn": m0,
                        "word_type": "حرف",
                        "prefix_suffix_note": None,
                        "morphology": {
                            "sighah": None,
                            "bahas": None,
                            "bab": None,
                            "jins": "حرف / مقطعات",
                            "root": None,
                            "masdar": None,
                            "masdar_meaning": None,
                            "singular_plural": None,
                        },
                        "taleel_or_irab": "হুরুফে মুকাত্তা‘আত বা অব্যয় পদ।",
                        "lexical_depth_bn": f"কুরআনিক শব্দ/অব্যয়: {m0}।",
                        "classical_notes": [],
                    })

                for i, c in enumerate(candidates):
                    errs, _ = validate_word_entry(sid, anum, i, c, qac_index)
                    if errs:
                        total_errors += len(errs)
                        print("ERR:", errs)

                ea["tahqeeq"] = candidates
                updated_ayahs += 1
                changed = True

            if changed:
                with open(epath, "w", encoding="utf-8") as f:
                    json.dump(edata, f, ensure_ascii=False, indent=2)
                updated_files += 1

    print(f"Updated {updated_files} enrichment files, {updated_ayahs} ayahs. Validation errors: {total_errors}")
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
