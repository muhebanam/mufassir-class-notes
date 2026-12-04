#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harvests exact verbatim Arabic sources for all 508 Madinah Munawwarah (bahouth) thematic topics:
1. Topic metadata + all Quran-wide Arabic verses from reference/bahouth_topics.json & bahouth_topics_meta.json
2. Verbatim Arabic Tafsir (jalalayn, katheer, tabary, qurtubi) from tafsir-center (mcp.tafsir.net)
   for the top 3 key ayahs of each of the 508 topics (753 unique ayahs total; seeds 114+ from _sources).
Outputs:
- reference/tafsir_center_topics_cache.json (resumable ayah-level cache)
- reference/bahouth_topics_arabic_sources.json (508-topic structured Arabic source archive)
"""

import json
import ssl
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS_REF = ROOT / "reference" / "bahouth_topics.json"
META_REF = ROOT / "reference" / "bahouth_topics_meta.json"
CACHE_OUT = ROOT / "reference" / "tafsir_center_topics_cache.json"
ARCHIVE_OUT = ROOT / "reference" / "bahouth_topics_arabic_sources.json"

MCP_URL = "https://mcp.tafsir.net/mcp"
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "User-Agent": "Antigravity/1.0",
}
CTX = ssl._create_unverified_context()
SOURCES = ["jalalayn", "katheer", "tabary", "qurtubi"]
_lock = threading.Lock()


def call_mcp(name: str, arguments: dict, retries: int = 3):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                MCP_URL, data=json.dumps(payload).encode("utf-8"), headers=HEADERS
            )
            resp = urllib.request.urlopen(req, context=CTX, timeout=45)
            text = resp.read().decode("utf-8")
            for line in text.splitlines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    result = data.get("result", {})
                    content = result.get("content") or []
                    if content:
                        return json.loads(content[0]["text"])
                    sc = result.get("structuredContent", {})
                    return sc.get("result", sc) if sc else {}
            return None
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(0.8 + attempt)
    return None


def fetch_ayah_tafsirs(surah: int, ayah: int) -> dict:
    res = call_mcp(
        "fetch_tafsir",
        {"surah": surah, "ayah": ayah, "sources": SOURCES, "part": 1},
    )
    out = {}
    if not res or not isinstance(res, dict):
        return out
    for entry in res.get("tafsirs") or []:
        slug = entry.get("source") or entry.get("slug") or entry.get("id")
        txt = (entry.get("text") or "").strip()
        if slug and txt:
            out[slug] = txt
    return out


def seed_from_sources(cache: dict, needed_keys: set):
    for p in ROOT.rglob("*_sources.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        for c in d.get("captures", []):
            if c.get("kind") != "tafsir_mcp":
                continue
            key = c.get("key")
            st = c.get("subtype")
            txt = (c.get("text") or "").strip()
            if key in needed_keys and st in SOURCES and txt:
                cache.setdefault(key, {})
                if st not in cache[key]:
                    cache[key][st] = txt


def main():
    topics_data = json.loads(TOPICS_REF.read_text(encoding="utf-8")).get("data", {})
    meta_data = json.loads(META_REF.read_text(encoding="utf-8")).get("data", {})

    # Collect top 3 key ayahs per topic
    needed_keys = set()
    for tid_str, val in topics_data.items():
        for v in val.get("verses", [])[:3]:
            needed_keys.add(f"{v['surah_id']}:{v['ayah_number']}")

    cache = {}
    if CACHE_OUT.exists():
        try:
            cache = json.loads(CACHE_OUT.read_text(encoding="utf-8"))
        except Exception:
            cache = {}

    seed_from_sources(cache, needed_keys)
    # Only fetch keys that don't have all 4 sources yet (or have < 2 sources)
    to_fetch = sorted(
        [k for k in needed_keys if len(cache.get(k, {})) < 3],
        key=lambda x: tuple(int(n) for n in x.split(":")),
    )
    print(f"Needed unique ayahs: {len(needed_keys)} | Cached (>=3 sources): {len(needed_keys) - len(to_fetch)} | To fetch: {len(to_fetch)}")

    if to_fetch:
        done = 0
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = {}
            for k in to_fetch:
                s, a = map(int, k.split(":"))
                futs[ex.submit(fetch_ayah_tafsirs, s, a)] = k
            for fut in as_completed(futs):
                k = futs[fut]
                try:
                    res = fut.result()
                    if res:
                        with _lock:
                            cache.setdefault(k, {}).update(res)
                except Exception:
                    pass
                done += 1
                if done % 50 == 0 or done == len(to_fetch):
                    with _lock:
                        CACHE_OUT.write_text(
                            json.dumps(cache, ensure_ascii=False), encoding="utf-8"
                        )
                    print(f"Fetched {done}/{len(to_fetch)} ayahs (cache total: {len(cache)})")

    CACHE_OUT.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    # Assemble 508-topic Arabic source archive
    archive = {}
    for tid_str in sorted(topics_data.keys(), key=lambda x: int(x)):
        val = topics_data[tid_str]
        m = meta_data.get(tid_str, {})
        verses = val.get("verses", [])
        key_tafsirs = []
        for v in verses[:3]:
            k = f"{v['surah_id']}:{v['ayah_number']}"
            key_tafsirs.append(
                {
                    "verse_key": k,
                    "text_raw": v.get("text_raw", ""),
                    "tafsirs": cache.get(k, {}),
                }
            )
        archive[tid_str] = {
            "topic_id": int(tid_str),
            "title_raw": m.get("title_raw", ""),
            "category_id": m.get("category_id"),
            "subcategory_id": m.get("subcategory_id"),
            "total_verses": len(verses),
            "verses": [
                {
                    "surah": v.get("surah_id"),
                    "ayah": v.get("ayah_number"),
                    "text_raw": v.get("text_raw", ""),
                    "page_number": v.get("page_number"),
                }
                for v in verses
            ],
            "key_ayah_tafsirs": key_tafsirs,
        }

    ARCHIVE_OUT.write_text(
        json.dumps(
            {
                "schema": "bahouth-topics-arabic-sources/1",
                "total_topics": len(archive),
                "total_cached_ayahs": len(cache),
                "topics": archive,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"Saved {len(archive)} topics Arabic sources -> {ARCHIVE_OUT}")


if __name__ == "__main__":
    main()
