#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
T2.3 — বাহাউথ স্টোর জেনারেশন (lazy-loadable)
- roots/index.json = {root_ar: {id: "r0001", count: N}}  (ASCII id)
- roots/r0001.json = {schema_version, root_ar, verses: [{surah, ayah, text_raw, verse_key}]}
- topics/index.json = {topic_id: {id: "t123", count: N}} (server topic_id as string key)
- topics/t123.json = {schema_version, topic_id, title_raw, category_id, subcategory_id, verses: [...]}
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bahouth_common import atomic_write_json, make_schema_envelope


REF_DIR = Path(__file__).resolve().parent.parent / "reference"
OUT_DIR = Path(__file__).resolve().parent.parent / "web" / "public" / "data"


def load_ref(filename: str) -> dict:
    p = REF_DIR / filename
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as f:
        env = json.load(f)
    return env.get("data", {})


def save_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(path, data)


def build_roots_store():
    """Generate roots store with deterministic ASCII ids."""
    roots_data = load_ref("bahouth_roots.json")
    if not roots_data:
        print("No roots data found in reference/bahouth_roots.json")
        return

    # Sort roots by Arabic text for deterministic id assignment
    sorted_roots = sorted(roots_data.items(), key=lambda x: x[0])

    roots_dir = OUT_DIR / "roots"
    roots_dir.mkdir(parents=True, exist_ok=True)

    index = {}
    for i, (root_ar, data) in enumerate(sorted_roots, 1):
        rid = f"r{i:04d}"
        verses = data.get("verses", [])
        pag = data.get("pagination", {})
        total = pag.get("total", len(verses))

        # Verify count integrity
        if total != len(verses):
            print(f"[WARN] Root '{root_ar}': pagination.total={total} != collected={len(verses)}")

        # Build per-root file
        root_file = roots_dir / f"{rid}.json"
        root_obj = {
            "schema_version": "1",
            "root_ar": root_ar,
            "count": len(verses),
            "verses": [
                {
                    "surah": v.get("surah_id"),
                    "ayah": v.get("ayah_number"),
                    "verse_key": v.get("verse_key"),
                    "text_raw": v.get("text_raw", "")[:200],  # truncated for size
                    "page_number": v.get("page_number"),
                    "word_count": v.get("word_count"),
                    "letter_count": v.get("letter_count"),
                }
                for v in verses
            ],
        }
        save_json(root_file, root_obj)

        # Index entry
        index[root_ar] = {"id": rid, "count": len(verses)}

    # Save index
    index_file = OUT_DIR / "roots" / "index.json"
    save_json(index_file, {"schema_version": "1", "roots": index})
    print(f"Roots store: {len(index)} roots -> {roots_dir}")


def build_topics_store():
    """Generate topics store using server topic_id as file key, enriched with Arabic+Bengali metadata."""
    topics_data = load_ref("bahouth_topics.json")
    if not topics_data:
        print("No topics data found in reference/bahouth_topics.json")
        return

    meta_path = REF_DIR / "bahouth_topics_meta.json"
    meta_env = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    topics_meta = meta_env.get("data", {})
    categories = meta_env.get("categories", {})

    bn_path = REF_DIR / "quran_bn_6236.json"
    surah_meta = {}
    if bn_path.exists():
        surah_meta = json.loads(bn_path.read_text(encoding="utf-8")).get("surahs", {})

    essays_dir = REF_DIR / "topic_essays"
    essays_dir.mkdir(parents=True, exist_ok=True)
    (essays_dir / "raw_outputs").mkdir(parents=True, exist_ok=True)

    topics_dir = OUT_DIR / "topics"
    topics_dir.mkdir(parents=True, exist_ok=True)

    # Precompute verse sets per topic for related_topics
    topic_verse_sets = {}
    for tid_str, data in topics_data.items():
        try:
            tid = int(tid_str)
        except ValueError:
            continue
        topic_verse_sets[tid] = {
            v.get("verse_key") or f"{v.get('surah_id')}-{v.get('ayah_number')}"
            for v in data.get("verses", [])
        }

    index = {}
    for tid_str, data in topics_data.items():
        try:
            tid = int(tid_str)
        except ValueError:
            continue

        verses = data.get("verses", [])
        pag = data.get("pagination", {})
        total = pag.get("total", len(verses))

        if total != len(verses):
            print(f"[WARN] Topic {tid}: pagination.total={total} != collected={len(verses)}")

        m = topics_meta.get(str(tid), {})
        topic_arabic = m.get("title_raw", "")
        topic_text = m.get("title_bn", "")
        cat_id = m.get("macro_category_id", "quran_guidance")
        cat_bn = m.get("macro_category_bn", "")
        summary_bn = m.get("summary_bn", "")

        surah_counts = {}
        makki_count = 0
        madani_count = 0
        for v in verses:
            s_num = v.get("surah_id")
            if s_num is not None:
                s_key = str(s_num)
                surah_counts[s_key] = surah_counts.get(s_key, 0) + 1
                rev = surah_meta.get(s_key, {}).get("revelationType", "")
                if rev == "Meccan":
                    makki_count += 1
                elif rev == "Medinan":
                    madani_count += 1

        # Find up to 4 related topics (prefer same category + verse overlap)
        my_vs = topic_verse_sets.get(tid, set())
        scored = []
        for other_tid, other_vs in topic_verse_sets.items():
            if other_tid == tid:
                continue
            om = topics_meta.get(str(other_tid), {})
            same_cat = 1 if om.get("macro_category_id") == cat_id else 0
            overlap = len(my_vs & other_vs)
            if same_cat or overlap > 0:
                scored.append((same_cat * 1000 + overlap, other_tid))
        scored.sort(key=lambda x: (-x[0], x[1]))
        related_topics = [o for _, o in scored[:4]]

        essay_file = essays_dir / f"t{tid}.md"
        essay_bn = essay_file.read_text(encoding="utf-8").strip() if essay_file.exists() else ""
        has_essay = bool(essay_bn)
        essay_words = len(essay_bn.split()) if essay_bn else 0

        topic_file = topics_dir / f"t{tid}.json"
        topic_obj = {
            "schema_version": "2",
            "topic_id": tid,
            "topic_arabic": topic_arabic,
            "topic_text": topic_text,
            "category_id": cat_id,
            "category_bn": cat_bn,
            "summary_bn": summary_bn,
            "has_essay": has_essay,
            "essay_words": essay_words,
            "essay_bn": essay_bn,
            "count": len(verses),
            "makki_count": makki_count,
            "madani_count": madani_count,
            "related_topics": related_topics,
            "verses": [
                {
                    "surah": v.get("surah_id"),
                    "ayah": v.get("ayah_number"),
                    "verse_key": v.get("verse_key"),
                    "text_raw": v.get("text_raw", ""),
                    "page_number": v.get("page_number"),
                    "word_count": v.get("word_count"),
                    "letter_count": v.get("letter_count"),
                }
                for v in verses
            ],
        }
        save_json(topic_file, topic_obj)
        index[str(tid)] = {
            "id": f"t{tid}",
            "count": len(verses),
            "topic_arabic": topic_arabic,
            "topic_text": topic_text,
            "category_id": cat_id,
            "category_bn": cat_bn,
            "summary_bn": summary_bn,
            "has_essay": has_essay,
            "essay_words": essay_words,
            "makki_count": makki_count,
            "madani_count": madani_count,
            "surahs": [int(k) for k in surah_counts.keys()],
        }

    # Save index
    index_file = OUT_DIR / "topics" / "index.json"
    save_json(index_file, {"schema_version": "2", "categories": categories, "topics": index})
    print(f"Topics store: {len(index)} topics -> {topics_dir}")


def main():
    print("Building Bahouth stores...")
    build_roots_store()
    build_topics_store()
    print("Done.")


if __name__ == "__main__":
    main()