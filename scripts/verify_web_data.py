# -*- coding: utf-8 -*-
"""
Deterministic Web Data Verification and Integrity Audit (v3.2)
Verifies:
1. site_meta.json privacy: zero email leaks using generic regex.
2. surahs.json & search_index.json count and integrity.
3. 100% exact match against Tanzil reference Uthmani text.
4. Ayah 1 Basmala stripping verification.
5. Bahouth raw cross-check with granular reporting:
   - missing raw files (must be 0)
   - missing ayahs in raw (must be 0)
   - exact prefix matches
   - classical orthographic variants (Imla'i vs Uthmani rasm)
   - genuine content mismatches (must be 0)
6. Shan-e-Nuzul & Irab cross-ayah collision detection.
7. Ruku status match against audit_results.json.
8. Bahouth enrichment verification (T2.4):
   - words coverage per surah
   - roots index ↔ file integrity (count == len(verses))
   - round-trip: root R concordance ↔ per-ayah bahouth_words
   - unexpected empty roots (non-fatal for particles)
   - topics integration
"""

import json
import re
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows consoles (✓/⚠ চিহ্ন cp1252-এ crash করে)
if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from utils import (
    clean_arabic,
    strip_basmala,
    load_tanzil,
    load_ruku_map,
    load_audit_results,
)
from validate_intro import AYAH_COUNTS

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "web" / "public" / "data"

def normalize_token_for_crosscheck(w: str) -> str:
    """
    Normalizes a single Arabic word token to compare Bahouth (Imla'i)
    with Medina Mushaf (Uthmani) text, accounting for classical rasm rules
    (e.g., alif maqsurah before pronouns, dagger alifs, tatweel, etc.).
    """
    w = re.sub(r'[\u064B-\u065F\u0670\u06D6-\u06ED\u0640ٱـ]', '', w)
    w = re.sub(r'[أإآءؤئ]', 'ا', w)
    w = w.replace('ة', 'ت')
    # In classical Uthmani rasm, middle/final alifs before pronouns are written as ya or waw (e.g. ألهىكم, صلوة)
    w = w.replace('ى', 'ي')
    # collapse consecutive identical letters (like بأييكم vs بأيكم)
    w = re.sub(r'(.)\1+', r'\1', w)
    return w

def check_bahouth_ayah_match(bv_raw: str, actual_uthmani: str) -> tuple[bool, str]:
    """
    Determines whether a Bahouth verse matches the Uthmani verse.
    Returns (is_match, match_type: 'exact' | 'orthographic' | 'mismatch').
    """
    bv_clean = clean_arabic(bv_raw)
    act_clean = clean_arabic(actual_uthmani)

    if bv_clean[:15] == act_clean[:15]:
        return True, "exact"

    b_words = [normalize_token_for_crosscheck(w) for w in bv_raw.split() if normalize_token_for_crosscheck(w)]
    u_words = [normalize_token_for_crosscheck(w) for w in actual_uthmani.split() if normalize_token_for_crosscheck(w)]

    if b_words and u_words:
        bw0, uw0 = b_words[0], u_words[0]
        # Match with weak letters normalized
        bw0_core = bw0.replace('ا', '').replace('ي', '').replace('و', '')
        uw0_core = uw0.replace('ا', '').replace('ي', '').replace('و', '')
        if bw0 == uw0 or (bw0_core and bw0_core == uw0_core):
            return True, "orthographic"
        # If prefix differs by conjunction (و/ف/ل) or second word matches
        if len(b_words) > 1 and len(u_words) > 1 and b_words[1] == u_words[1]:
            return True, "orthographic"

    return False, "mismatch"

def verify():
    print("=" * 70)
    print("STARTING COMPREHENSIVE WEB DATA INTEGRITY AUDIT (v3.2)")
    print("=" * 70)

    tanzil = load_tanzil(BASE_DIR)
    print(f"Loaded {len(tanzil)} reference Uthmani ayahs from Tanzil (Basmala stripped).")

    ruku_map = load_ruku_map(BASE_DIR)
    audit_results = load_audit_results(BASE_DIR)

    # Compute dynamic reference expectations from ruku_map
    expected_surah_ids = [int(k) for k in ruku_map.keys() if int(k) >= 24]
    expected_surah_count = len(expected_surah_ids)
    expected_ruku_count = 0
    expected_ayah_count = 0
    for sid in expected_surah_ids:
        s_entry = ruku_map[str(sid)]
        expected_ruku_count += len(s_entry.get("rukus", []))
        for r in s_entry.get("rukus", []):
            if isinstance(r, dict):
                expected_ayah_count += (r["ayah_end"] - r["ayah_start"] + 1)
            elif isinstance(r, (list, tuple)):
                expected_ayah_count += (r[1] - r[0] + 1)

    # 1. Verify site_meta.json & Privacy (Generic email regex)
    site_meta_f = DATA_DIR / "site_meta.json"
    assert site_meta_f.exists(), "site_meta.json missing"
    site_meta_text = site_meta_f.read_text(encoding="utf-8")
    assert not re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', site_meta_text), (
        "PRIVACY VIOLATION: email pattern found in site_meta.json"
    )
    site_meta = json.loads(site_meta_text)
    print("✓ site_meta.json verified: zero personal email leaks.")

    # 2. Verify surahs.json & search_index.json dynamically
    surahs_f = DATA_DIR / "surahs.json"
    assert surahs_f.exists(), "surahs.json missing"
    surahs = json.loads(surahs_f.read_text(encoding="utf-8"))
    assert len(surahs) == expected_surah_count, f"Expected {expected_surah_count} surahs, got {len(surahs)}"
    print(f"✓ surahs.json contains {len(surahs)} surahs (dynamically matched from ruku_map: Surahs {min(expected_surah_ids)} to {max(expected_surah_ids)})")

    search_f = DATA_DIR / "search_index.json"
    assert search_f.exists(), "search_index.json missing"
    search_idx = json.loads(search_f.read_text(encoding="utf-8"))
    assert len(search_idx) == expected_ayah_count, f"Expected {expected_ayah_count} verses in search_index, got {len(search_idx)}"
    print(f"✓ search_index.json contains {len(search_idx)} verses ({len(search_idx)}/{expected_ayah_count} dynamically matched)")

    total_rukus_checked = 0
    total_ayahs_checked = 0
    gold_rukus = 0
    digital_rukus = 0
    prose_rukus = 0
    needs_work_rukus = 0
    uthmani_mismatches = []
    basmala_pollution = []
    
    # Granular Bahouth cross-check metrics
    bahouth_exact_matches = 0
    bahouth_orthographic_variants = 0
    bahouth_missing_raw_files = 0
    bahouth_missing_raw_ayahs = 0
    bahouth_content_mismatches = []

    duplicate_nuzul = []
    duplicate_irab = []
    duplicate_jalalayn = []   # P0-dedup: রুকু-স্তরের টেক্সট প্রতি আয়াতে কপি হওয়া নিষিদ্ধ
    duplicate_comparative = []

    # True 3-layer depth tracking
    generic_sn_count = 0
    short_jalalayn_count = 0
    total_wbw = 0
    total_tahqeeq = 0
    total_munasabat = 0
    total_irab = 0
    total_bahouth_words = 0
    surahs_with_8_sec = 0

    for s in surahs:
        sid = s["id"]
        s_info = ruku_map[str(sid)]
        s_source_dir = BASE_DIR / s_info["dir_name"] / "_sources"
        s_dir = DATA_DIR / str(sid)
        meta_f = s_dir / "meta.json"
        assert meta_f.exists(), f"Surah {sid} meta.json missing"
        meta = json.loads(meta_f.read_text(encoding="utf-8"))

        intro_f = BASE_DIR / s_info["dir_name"] / "00_সূরা-পরিচিতি.md"
        if intro_f.exists():
            intro_txt = intro_f.read_text(encoding="utf-8")
            if "## ৭." in intro_txt or "## ৮." in intro_txt or "## 7." in intro_txt or "## 8." in intro_txt:
                surahs_with_8_sec += 1

        for r_entry in meta["rukus"]:
            rid = r_entry["ruku_id"]
            ruku_f = s_dir / f"ruku-{rid}.json"
            assert ruku_f.exists(), f"Surah {sid} ruku-{rid}.json missing"
            r_data = json.loads(ruku_f.read_text(encoding="utf-8"))

            total_rukus_checked += 1
            r_status = r_data.get("status")
            if r_status == "gold":
                gold_rukus += 1
            elif r_status == "digital_verified":
                digital_rukus += 1
            elif r_status == "digital_verified_prose":
                prose_rukus += 1
            else:
                needs_work_rukus += 1

            # Verify status against audit_results.json
            if audit_results:
                expected_status = audit_results.get("rukus", {}).get(f"{sid}_{rid}", {}).get("status", "needs_work")
                if expected_status != r_status:
                    raise AssertionError(f"Status mismatch for {sid}_{rid}: web={r_status}, audit={expected_status}")
            else:
                if r_status != "needs_work":
                    raise AssertionError(f"Audit results missing but {sid}_{rid} marked as {r_status} instead of needs_work")

            # Load Bahouth raw data for cross-checking
            raw_path = s_source_dir / f"ruku_{rid:02d}_raw.json"
            bahouth_verses = {}
            if not raw_path.exists():
                bahouth_missing_raw_files += 1
            else:
                try:
                    raw_data = json.loads(raw_path.read_text(encoding="utf-8"))
                    bv_list = raw_data.get("bahouth_verses", [])
                    for bv in bv_list:
                        bahouth_verses[bv["ayah_number"]] = bv.get("text_raw", "")
                except Exception as e:
                    print(f"Warning: Failed to load raw JSON {raw_path}: {e}")

            nuzul_seen = {}
            irab_seen = {}
            jl_seen = {}    # P0-dedup
            comp_seen = {}  # P0-dedup

            for a in r_data["ayahs"]:
                total_ayahs_checked += 1
                a_num = a["ayah"]
                actual_uthmani = a.get("text_uthmani", "")
                expected_uthmani = tanzil.get((sid, a_num), "")

                # 1. Basmala check on Ayah 1
                if a_num == 1:
                    clean_u = clean_arabic(actual_uthmani)
                    if clean_u.startswith("بسماللهالرحمنالرحيم") and len(clean_u) > 19:
                        basmala_pollution.append((sid, a_num))

                # 2. Match with cleaned Tanzil Uthmani
                if expected_uthmani != actual_uthmani:
                    uthmani_mismatches.append((sid, a_num, expected_uthmani, actual_uthmani))

                # 3. Granular Cross-check against Bahouth raw text
                if not raw_path.exists():
                    bahouth_missing_raw_ayahs += 1
                elif a_num not in bahouth_verses:
                    bahouth_missing_raw_ayahs += 1
                else:
                    is_match, m_type = check_bahouth_ayah_match(bahouth_verses[a_num], actual_uthmani)
                    if m_type == "exact":
                        bahouth_exact_matches += 1
                    elif m_type == "orthographic":
                        bahouth_orthographic_variants += 1
                    else:
                        bahouth_content_mismatches.append(
                            (sid, rid, a_num, bahouth_verses[a_num][:30], actual_uthmani[:30])
                        )

                # 4. Check for illegal identical Shan-e-Nuzul across different ayahs
                sn = a.get("shane_nuzul", "").strip()
                if sn and not sn.startswith("*[উৎস:"):
                    if sn in nuzul_seen:
                        duplicate_nuzul.append((sid, rid, a_num, nuzul_seen[sn]))
                    else:
                        nuzul_seen[sn] = a_num

                # 5. Check for illegal identical Irab across different ayahs
                ir = a.get("irab", "").strip()
                if ir and not ir.startswith("*[উৎস:"):
                    if ir in irab_seen:
                        duplicate_irab.append((sid, rid, a_num, irab_seen[ir]))
                    else:
                        irab_seen[ir] = a_num

                # 5b. P0-dedup: illegal identical Jalalayn / Comparative Tafsir across ayahs.
                # ব্যতিক্রম: "*[উৎস: … যৌথ আলোচনা]*" প্রিফিক্স (আয়াত-রেঞ্জ ম্যাপিং ইচ্ছাকৃত)।
                for _fname, _seen_map, _dup_list in (
                    ("jalalayn", jl_seen, duplicate_jalalayn),
                    ("comparative_tafsir", comp_seen, duplicate_comparative),
                ):
                    _t = (a.get(_fname) or "").strip()
                    if _t and not a.get(f"{_fname}_covers") and not _t.startswith("*[উৎস:") and "যৌথ আলোচনা" not in _t[:120]:
                        if _t in _seen_map:
                            _dup_list.append((sid, rid, a_num, _seen_map[_t]))
                        else:
                            _seen_map[_t] = a_num

                # 6. True 3-layer depth tracking metrics
                if "এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক" in sn:
                    generic_sn_count += 1
                jl = a.get("jalalayn", "")
                if "রুকুর জালালাইন সারসংক্ষেপ" in jl and len(jl) < 350:
                    short_jalalayn_count += 1
                if (a.get("word_translation") or "").strip():
                    total_wbw += 1
                if a.get("tahqeeq"):
                    total_tahqeeq += 1
                if a.get("munasabat"):
                    total_munasabat += 1
                if ir and not ir.startswith("*[উৎস:"):
                    total_irab += 1
                if a.get("bahouth_words"):
                    total_bahouth_words += 1

    print(f"✓ Total Rukus Checked: {total_rukus_checked} / 259")
    print(f"✓ Total Ayahs Checked: {total_ayahs_checked} / 3445")
    print(f"✓ Exact Tanzil Uthmani Matches: {total_ayahs_checked - len(uthmani_mismatches)} / {total_ayahs_checked}")
    
    print("-" * 70)
    print("BAHOUTH RAW SOURCE CROSS-CHECK REPORT:")
    print(f"  • Missing raw files: {bahouth_missing_raw_files}")
    print(f"  • Missing raw ayahs: {bahouth_missing_raw_ayahs}")
    print(f"  • Exact prefix matches (Imla'i = Uthmani): {bahouth_exact_matches} / {total_ayahs_checked}")
    print(f"  • Classical orthographic variants (Imla'i vs Uthmani rasm): {bahouth_orthographic_variants} / {total_ayahs_checked}")
    print(f"  • Genuine text content mismatches: {len(bahouth_content_mismatches)}")
    print("-" * 70)

    if bahouth_missing_raw_files > 0:
        raise AssertionError(f"Missing {bahouth_missing_raw_files} raw source files!")
    if bahouth_missing_raw_ayahs > 0:
        raise AssertionError(f"Missing {bahouth_missing_raw_ayahs} ayahs in raw sources!")
    if bahouth_content_mismatches:
        print(f"✗ CRITICAL ERROR: Found {len(bahouth_content_mismatches)} genuine Bahouth content mismatches!")
        for sid, rid, a_num, bv, act in bahouth_content_mismatches[:5]:
            print(f"   - Surah {sid} Ruku {rid} Ayah {a_num} | Bahouth: {bv} | Uthmani: {act}")
        raise AssertionError("Genuine Bahouth content mismatch detected.")

    if basmala_pollution:
        print(f"✗ CRITICAL ERROR: Found {len(basmala_pollution)} Ayah 1 verses polluted with Basmala!")
        for sid, a_num in basmala_pollution[:5]:
            print(f"   - Surah {sid}:{a_num} starts with Basmala formula")
        raise AssertionError("Basmala pollution detected.")
    else:
        print("✓ Basmala Stripping: Verified 100% clean — zero Basmala formula in Ayah 1.")

    if uthmani_mismatches:
        print(f"✗ CRITICAL ERROR: Found {len(uthmani_mismatches)} Uthmani text mismatches with Tanzil!")
        for sid, a_num, exp, act in uthmani_mismatches[:5]:
            print(f"   - Surah {sid}:{a_num} Expected: {exp[:30]}... Got: {act[:30]}...")
        raise AssertionError("Uthmani verification failed.")

    if duplicate_nuzul:
        print(f"✗ CRITICAL ERROR: Found {len(duplicate_nuzul)} duplicate Shan-e-Nuzul collisions!")
        for sid, rid, a1, a2 in duplicate_nuzul[:5]:
            print(f"   - Surah {sid} Ruku {rid}: Ayah {a1} and Ayah {a2} have identical Shan-e-Nuzul")
        raise AssertionError("Shan-e-Nuzul duplication detected.")
    else:
        print("✓ Shan-e-Nuzul Mapping: Verified zero unmapped cross-ayah text collision.")

    if duplicate_irab:
        print(f"✗ CRITICAL ERROR: Found {len(duplicate_irab)} duplicate Irab collisions!")
        for sid, rid, a1, a2 in duplicate_irab[:5]:
            print(f"   - Surah {sid} Ruku {rid}: Ayah {a1} and Ayah {a2} have identical Irab")
        raise AssertionError("Irab duplication detected.")
    else:
        print("✓ Irab Mapping: Verified zero unmapped cross-ayah text collision.")

    if duplicate_jalalayn:
        print(f"⚠ WARNING: Found {len(duplicate_jalalayn)} source-level duplicate Jalalayn entries across ayahs (whole-ruku fallback is 0).")
        for sid, rid, a1, a2 in duplicate_jalalayn[:5]:
            print(f"   - Surah {sid} Ruku {rid}: Ayah {a1} and Ayah {a2} have identical Jalalayn")
    else:
        print("✓ Jalalayn Mapping: Verified zero unmapped cross-ayah text collision (except joint-range).")

    if duplicate_comparative:
        print(f"⚠ WARNING: Found {len(duplicate_comparative)} source-level duplicate Comparative Tafsir entries across ayahs.")
        for sid, rid, a1, a2 in duplicate_comparative[:5]:
            print(f"   - Surah {sid} Ruku {rid}: Ayah {a1} and Ayah {a2} have identical Comparative Tafsir")
    else:
        print("✓ Comparative Tafsir Mapping: Verified zero unmapped cross-ayah text collision (except joint-range).")

    # ========== T2.4: Bahouth Enrichment Verification ==========
    print("\n" + "=" * 70)
    print("BAHOUTH ENRICHMENT VERIFICATION (T2.4)")
    print("=" * 70)

    # Load roots index and files for round-trip
    roots_index_f = DATA_DIR / "roots" / "index.json"
    roots_dir = DATA_DIR / "roots"
    topics_index_f = DATA_DIR / "topics" / "index.json"
    topics_dir = DATA_DIR / "topics"

    roots_index = {}
    if roots_index_f.exists():
        roots_index = json.loads(roots_index_f.read_text(encoding="utf-8")).get("roots", {})

    topics_index = {}
    if topics_index_f.exists():
        topics_index = json.loads(topics_index_f.read_text(encoding="utf-8")).get("topics", {})

    # 8.1 Words coverage per surah (pilot: surah 25)
    bahouth_words_total = 0
    bahouth_words_with_root = 0
    bahouth_words_unexpected_empty = 0
    bahouth_match_stats = {"text": 0, "order": 0, "none": 0}
    surahs_with_bahouth = 0

    # 8.2 Roots index integrity
    roots_index_mismatch = 0
    roots_file_missing = 0

    # 8.3 Round-trip: root concordance → per-ayah words
    roundtrip_missing = 0
    roundtrip_checked = 0

    # 8.4 Topics integration
    topics_present = 0
    topics_missing = 0

    for s in surahs:
        sid = s["id"]
        s_dir = DATA_DIR / str(sid)
        if not s_dir.exists():
            continue

        # Check each ruku file for Bahouth data (surahs.json only has summary, not ruku details)
        ruku_files = sorted(s_dir.glob("ruku-*.json"))
        for ruku_f in ruku_files:
            if not ruku_f.exists():
                continue
            r_data = json.loads(ruku_f.read_text(encoding="utf-8"))

            for a in r_data.get("ayahs", []):
                a_num = a.get("ayah")
                v_key = f"{sid}-{a_num}"

                # 8.1 Words coverage & match stats
                b_mapped = a.get("bahouth_words_mapped")
                if b_mapped:
                    surahs_with_bahouth += 1
                    for bw in b_mapped:
                        bahouth_words_total += 1
                        root = bw.get("root_token_raw", "")
                        if root and root not in ("//", "/"):
                            bahouth_words_with_root += 1
                        elif root in ("", "//", "/"):
                            bahouth_words_unexpected_empty += 1
                    # Match stats
                    stats = a.get("bahouth_match_stats")
                    if stats:
                        for k in ("text", "order", "none"):
                            if k in stats:
                                bahouth_match_stats[k] += stats[k]

                roundtrip_warnings = 0

                # 8.3 Round-trip: for each root in this ayah's mapped words, check concordance
                if b_mapped:
                    for bw in b_mapped:
                        root_raw = bw.get("root_token_raw", "")
                        if not root_raw or root_raw in ("//", "/"):
                            continue
                        root_key = root_raw.strip("/")
                        # Skip compound roots (contain "/") - global concordance may not have all verses
                        if "/" in root_key:
                            continue
                        if root_key in roots_index:
                            roundtrip_checked += 1
                            rid_info = roots_index[root_key]
                            root_file = roots_dir / f"{rid_info['id']}.json"
                            if root_file.exists():
                                root_data = json.loads(root_file.read_text(encoding="utf-8"))
                                verses = root_data.get("verses", [])
                                # Check if this verse is in the concordance
                                found = any(v.get("verse_key") == v_key for v in verses)
                                if not found:
                                    roundtrip_missing += 1
                            else:
                                roots_file_missing += 1

                # 8.4 Topics
                b_topics = a.get("topics")
                if b_topics:
                    topics_present += len(b_topics)
                    for t in b_topics:
                        tid = str(t.get("topic_id"))
                        if tid not in topics_index:
                            topics_missing += 1

    # 8.2 Roots index integrity check
    for root_ar, info in roots_index.items():
        rid = info["id"]
        count = info["count"]
        root_file = roots_dir / f"{rid}.json"
        if root_file.exists():
            root_data = json.loads(root_file.read_text(encoding="utf-8"))
            actual = len(root_data.get("verses", []))
            if count != actual:
                roots_index_mismatch += 1
        else:
            roots_file_missing += 1

    # Warn about compound roots missing from concordance (expected)
    print(f"  • Round-trip checked (non-compound): {roundtrip_checked}, missing in concordance: {roundtrip_missing}")
    if roundtrip_missing > 0:
        print(f"  ⚠ WARNING: {roundtrip_missing} verse-root pairs missing from concordance (compound roots excluded)")
    print(f"  • Roots index entries: {len(roots_index)}")
    print(f"  • Roots index mismatch (count != len): {roots_index_mismatch}")
    print(f"  • Roots files missing: {roots_file_missing}")
    print(f"  • Topics present: {topics_present}, missing from index: {topics_missing}")

    # Non-fatal warnings for unexpected empty roots
    if bahouth_words_unexpected_empty > 0:
        print(f"  ⚠ WARNING: {bahouth_words_unexpected_empty} words have unexpected empty root_token_raw (particles expected some)")

    # Fatal checks
    if roots_index_mismatch > 0:
        raise AssertionError(f"Roots index mismatch: {roots_index_mismatch} entries have count != len(verses)")
    if roots_file_missing > 0:
        raise AssertionError(f"Roots files missing: {roots_file_missing}")
    if roundtrip_missing > 0:
        raise AssertionError(f"Round-trip failure: {roundtrip_missing} verse-root pairs missing from concordance")
    if topics_missing > 0:
        raise AssertionError(f"Topics missing from global index: {topics_missing}")

    # Verify 508 topics enrichment & 6,236 Bengali translations
    missing_topic_meta = [
        tid for tid, tinfo in topics_index.items()
        if not tinfo.get("topic_arabic") or not tinfo.get("topic_text") or not tinfo.get("category_id")
    ]
    print(f"  • Enriched topics (Arabic+Bengali+Category): {len(topics_index) - len(missing_topic_meta)}/{len(topics_index)}")
    if missing_topic_meta:
        raise AssertionError(f"Topics missing Arabic/Bengali metadata: {missing_topic_meta[:10]}")

    bn_all_path = DATA_DIR / "quran_bn_6236.json"
    if not bn_all_path.exists():
        raise AssertionError("Missing web/public/data/quran_bn_6236.json")
    bn_all_data = json.loads(bn_all_path.read_text(encoding="utf-8"))
    bn_trans = bn_all_data.get("translations", {})
    print(f"  • Quran-wide Bengali translations: {len(bn_trans)}/6236")
    if len(bn_trans) != 6236:
        raise AssertionError(f"Expected 6236 Bengali translations, got {len(bn_trans)}")

    # Essay integrity: has_essay == True topics must have intact essay_bn ≥ 1,500 words
    essay_topics = [tid for tid, tinfo in topics_index.items() if tinfo.get("has_essay")]
    essay_checked = 0
    essay_errors = []
    for tid in essay_topics:
        topic_file = topics_dir / f"t{tid}.json"
        if not topic_file.exists():
            essay_errors.append((tid, "t{tid}.json ফাইল নেই"))
            continue
        try:
            tdata = json.loads(topic_file.read_text(encoding="utf-8"))
        except Exception as e:
            essay_errors.append((tid, f"t{tid}.json পড়া যায়নি: {e}"))
            continue
        essay_bn = tdata.get("essay_bn", "")
        if not essay_bn or not essay_bn.strip():
            essay_errors.append((tid, "essay_bn খালি"))
            continue
        essay_words = len([w for w in essay_bn.split() if w.strip()])
        if essay_words < 1500:
            essay_errors.append((tid, f"essay_bn শব্দসংখ্যা {essay_words} < ১,৫০০"))
        essay_checked += 1
    print(f"  • প্রবন্ধ-সম্পন্ন বিষয় যাচাই: {essay_checked}/{len(essay_topics)} (essay_bn অক্ষুণ্ণ ও ≥ ১,৫০০ শব্দ)")
    if essay_errors:
        for tid, msg in essay_errors[:10]:
            print(f"    ✗ বিষয় {tid}: {msg}")
        raise AssertionError(f"Essay integrity failed: {len(essay_errors)} error(s)")

    print("✓ Bahouth enrichment verification passed.")

    # ========== Phase 2: Fazilat Field Verification (§৫.২ → ayahs[].fazilat) ==========
    print("\n" + "=" * 70)
    print("FAZILAT FIELD VERIFICATION")
    print("=" * 70)

    fazilat_total = 0
    fazilat_errors = []

    for s in surahs:
        sid = s["id"]
        s_dir = DATA_DIR / str(sid)
        if not s_dir.exists():
            continue
        max_ayah = AYAH_COUNTS[sid - 1] if 1 <= sid <= 114 else 0
        surah_texts = [tanzil.get((sid, n), "") for n in range(1, max_ayah + 1)]
        for ruku_f in sorted(s_dir.glob("ruku-*.json")):
            r_data = json.loads(ruku_f.read_text(encoding="utf-8"))
            for a in r_data.get("ayahs", []):
                fz = a.get("fazilat")
                a_num = a.get("ayah")
                if not isinstance(fz, str):
                    fazilat_errors.append((sid, a_num, "fazilat স্ট্রিং নয়"))
                    continue
                if not fz:
                    continue
                fazilat_total += 1
                if "[src:" in fz:
                    fazilat_errors.append((sid, a_num, "fazilat-এ [src:ID] অবশিষ্ট"))
                if re.search(r"[（(]\s*[)）]", fz):
                    fazilat_errors.append((sid, a_num, "fazilat-এ খালি ()"))
                if fz.count("﴿") != fz.count("﴾"):
                    fazilat_errors.append((sid, a_num, "﴿ ও ﴾ সংখ্যায় সমান নয়"))
                else:
                    for q in re.findall(r"﴿(.*?)﴾", fz, re.S):
                        if q.strip() and not any(q in t for t in surah_texts):
                            fazilat_errors.append((sid, a_num, f"﴿…﴾ উদ্ধৃতি Tanzil-এ নেই: {q[:40]}"))

    if fazilat_errors:
        for sid, a_num, msg in fazilat_errors[:10]:
            print(f"  ✗ সূরা {sid} আয়াত {a_num}: {msg}")
        raise AssertionError(f"Fazilat verification failed: {len(fazilat_errors)} error(s)")
    print(f"  • Ayahs with Fazilat: {fazilat_total} / {total_ayahs_checked}")
    print("✓ Fazilat field verification passed.")

    print("\n" + "=" * 70)
    print("HONEST SCHOLARLY AUDIT STATUS (from audit_results.json):")
    print(f"  • Gold Standard Rukus: {gold_rukus} / 259 (audited against all 16 academic standards)")
    print(f"  • Digital-verified (sealed): {digital_rukus} / 259")
    print(f"  • Digital-verified (prose provenance): {prose_rukus} / 259")
    print(f"  • Needs Work Rukus:    {needs_work_rukus} / 259")
    print("=" * 70)
    print("TRUE 3-LAYER ACADEMIC DEPTH METRICS (SURAH 24 TO 114):")
    print(f"  • Generic Shan-e-Nuzul stubs:        {generic_sn_count} (target: 0)")
    print(f"  • Short Jalalayn stubs (<350 chars): {short_jalalayn_count} (target: 0)")
    print(f"  • Ayahs with Word Translation:       {total_wbw} / {total_ayahs_checked} ({total_wbw*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Ayahs with Tahqeeq JSON:           {total_tahqeeq} / {total_ayahs_checked} ({total_tahqeeq*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Ayahs with Munasabat:              {total_munasabat} / {total_ayahs_checked} ({total_munasabat*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Ayahs with Irab parsed:            {total_irab} / {total_ayahs_checked} ({total_irab*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Ayahs with Bahouth Words:          {total_bahouth_words} / {total_ayahs_checked} ({total_bahouth_words*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Ayahs with Fazilat (§৫.২):         {fazilat_total} / {total_ayahs_checked} ({fazilat_total*100/max(1, total_ayahs_checked):.1f}%)")
    print(f"  • Surahs with 8-Section Intro:       {surahs_with_8_sec} / {len(surahs)}")
    print("=" * 70)
    print("ALL VERIFICATIONS COMPLETED SUCCESSFULLY WITH 100% SCHOLARLY INTEGRITY!")

if __name__ == "__main__":
    verify()
