#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harvests Arabic topic titles (title_raw, category_id, subcategory_id) for all 508 topics
in reference/bahouth_topics.json using Bahouth MCP list_verse_topics with greedy set cover.
Saves to reference/bahouth_topics_meta.json (resumable).
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bahouth_common import BahouthClient, atomic_write_json, make_schema_envelope, extract_payload

ROOT = Path(__file__).resolve().parent.parent
TOPICS_REF = ROOT / "reference" / "bahouth_topics.json"
META_OUT = ROOT / "reference" / "bahouth_topics_meta.json"


def main():
    topics_data = json.loads(TOPICS_REF.read_text(encoding="utf-8")).get("data", {})
    all_tids = set(int(k) for k in topics_data.keys())
    print(f"Total topics in reference/bahouth_topics.json: {len(all_tids)}")

    # Load existing meta if resuming
    meta = {}
    if META_OUT.exists():
        try:
            existing = json.loads(META_OUT.read_text(encoding="utf-8")).get("data", {})
            meta = {int(k): v for k, v in existing.items() if v.get("title_raw")}
        except Exception:
            meta = {}
    print(f"Already harvested titles: {len(meta)}")

    # 1. Seed from existing per-surah _sources/bahouth_topics.json files
    for bf in ROOT.rglob("bahouth_topics.json"):
        if "reference" in bf.parts:
            continue
        try:
            bdata = json.loads(bf.read_text(encoding="utf-8")).get("data", {})
            for vk, tlist in bdata.items():
                if not isinstance(tlist, list):
                    continue
                for item in tlist:
                    tid = item.get("topic_id")
                    if tid is None:
                        continue
                    tid = int(tid)
                    if tid in all_tids and item.get("title_raw") and tid not in meta:
                        meta[tid] = {
                            "topic_id": tid,
                            "title_raw": item["title_raw"].strip(),
                            "category_id": item.get("category_id"),
                            "subcategory_id": item.get("subcategory_id"),
                        }
        except Exception:
            pass
    print(f"After seeding from per-surah _sources: {len(meta)}/{len(all_tids)}")

    # Build verse_key -> set of topic_ids
    verse_to_tids = defaultdict(set)
    for tid_str, val in topics_data.items():
        tid = int(tid_str)
        verses = val.get("verses", []) if isinstance(val, dict) else val
        if not isinstance(verses, list):
            continue
        for v in verses:
            vk = v.get("verse_key")
            if not vk and v.get("surah") and v.get("ayah"):
                vk = f"{v['surah']}-{v['ayah']}"
            if vk:
                verse_to_tids[vk].add(tid)

    uncovered = all_tids - set(meta.keys())
    if not uncovered:
        str_meta = {str(k): meta[k] for k in sorted(meta.keys())}
        atomic_write_json(META_OUT, make_schema_envelope(str_meta))
        print(f"All 508 topics already have titles! Saved to {META_OUT}")
        return

    client = BahouthClient(sleep=0.05)
    tried_verses = set()
    calls = 0

    while uncovered:
        # Pick verse_key covering the maximum number of uncovered topics
        best_vk = None
        best_cov = 0
        for vk, tids in verse_to_tids.items():
            if vk in tried_verses:
                continue
            cov = len(tids & uncovered)
            if cov > best_cov:
                best_cov = cov
                best_vk = vk
        if not best_vk or best_cov == 0:
            print(f"Stopped with {len(uncovered)} uncovered topics: {sorted(uncovered)[:10]}")
            break

        tried_verses.add(best_vk)
        calls += 1
        try:
            raw = client.list_verse_topics(best_vk)
            payload = extract_payload(raw)
            tlist = payload.get("topics", []) if isinstance(payload, dict) else []
            for item in tlist:
                tid = item.get("topic_id")
                if tid is None:
                    continue
                tid = int(tid)
                if tid in all_tids and item.get("title_raw"):
                    meta[tid] = {
                        "topic_id": tid,
                        "title_raw": item["title_raw"].strip(),
                        "category_id": item.get("category_id"),
                        "subcategory_id": item.get("subcategory_id"),
                    }
                    uncovered.discard(tid)
        except Exception as e:
            print(f"WARN {best_vk}: {e}")

        if calls % 25 == 0 or not uncovered:
            str_meta = {str(k): meta[k] for k in sorted(meta.keys())}
            atomic_write_json(META_OUT, make_schema_envelope(str_meta))
            print(f"Calls: {calls} | Covered: {len(meta)}/{len(all_tids)} | Remaining: {len(uncovered)}")

    str_meta = {str(k): meta[k] for k in sorted(meta.keys())}
    atomic_write_json(META_OUT, make_schema_envelope(str_meta))
    print(f"Done! Saved {len(meta)} topic titles to {META_OUT}")


if __name__ == "__main__":
    main()
