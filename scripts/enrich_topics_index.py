# -*- coding: utf-8 -*-
"""
enrich_topics_index.py
Enriches web/public/data/topics/index.json with topic_arabic and topic_text
collected from web/public/data/*/ruku-*.json so the frontend TopicExplorerModal
can search and browse all 508 Bahouth topics by name.
"""

import glob
import json
from pathlib import Path

INDEX_PATH = Path("web/public/data/topics/index.json")

def main():
    idx_data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    topics_map = idx_data.get("topics", {})

    names = {}
    for rf in sorted(glob.glob("web/public/data/*/ruku-*.json")):
        d = json.loads(Path(rf).read_text(encoding="utf-8"))
        for a in d.get("ayahs", []):
            for t in a.get("topics") or []:
                tid = str(t.get("topic_id"))
                if tid not in names:
                    names[tid] = {
                        "topic_arabic": t.get("topic_arabic") or "",
                        "topic_text": t.get("topic_text") or "",
                    }

    enriched = 0
    for tid, entry in topics_map.items():
        info = names.get(str(tid), {})
        if info.get("topic_arabic"):
            entry["topic_arabic"] = info["topic_arabic"]
        if info.get("topic_text"):
            entry["topic_text"] = info["topic_text"]
        if info:
            enriched += 1

    INDEX_PATH.write_text(json.dumps(idx_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Enriched {enriched} / {len(topics_map)} topics in {INDEX_PATH}")

if __name__ == "__main__":
    main()
