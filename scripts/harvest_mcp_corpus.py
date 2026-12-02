# -*- coding: utf-8 -*-
"""MCP (mcp.tafsir.net) থেকে তাফসীর/নুযূল কর্পাস হারভেস্ট + _sources.json-এ sealed ক্যাপচার মার্জ।

ফেচ:
  - প্রতি সূরা: qurtubi সম্পূর্ণ ব্লব (সূরা-স্তরের টেক্সট; সব পার্ট, রিপিট-ডিটেকশনে শেষ)
  - প্রতি আয়াত: jalalayn, katheer, tabary, nuzool (সব পার্ট)
ক্যাপচার আইডি কনভেনশন (বিদ্যমান পাইপলাইনের সাথে সামঞ্জস্যপূর্ণ):
  tm-jalalayn-{S}:{A} | tm-katheer-{S}:{A} | tm-tabary-{S}:{A} | tm-nuzul-{S}:{A}
  tm-qurtubi-s{S} (covers_ayat='surah')
বিদ্যমান part-1 ট্রাঙ্কেটেড ক্যাপচার হুবহু একই আইডিতে পূর্ণ পাঠে overwrite হয়।

উদাহরণ:
  python scripts/harvest_mcp_corpus.py --surah 24            # এক সূরা
  python scripts/harvest_mcp_corpus.py --from-surah 24 --to-surah 114 --workers 10
"""
from __future__ import annotations

import argparse
import json
import ssl
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.sources import load_sources, save_sources, seal
from jalalayn_pipeline.util import read_json

MCP_URL = "https://mcp.tafsir.net/mcp"
HEADERS = {"Content-Type": "application/json",
           "Accept": "application/json, text/event-stream",
           "User-Agent": "Antigravity/1.0"}
CTX = ssl._create_unverified_context()

PART_CAP = 200          # প্রতি সোর্স-প্রতি টেক্সটের সর্বোচ্চ পার্ট
PER_AYAH_CAP = 40       # প্রতি আয়াত-প্রতি সোর্সের সর্বোচ্চ পার্ট
FETCH_SOURCES = ["jalalayn", "katheer", "tabary"]
NUZOOL_SOURCES = ["nuzool"]

_lock = threading.Lock()
_stats = {"calls": 0, "retries": 0, "parts": 0, "bytes": 0, "errors": []}


def call_mcp(name: str, arguments: dict, retries: int = 4):
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": name, "arguments": arguments}}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(MCP_URL, data=json.dumps(payload).encode("utf-8"),
                                         headers=HEADERS)
            resp = urllib.request.urlopen(req, context=CTX, timeout=60)
            text = resp.read().decode("utf-8")
            with _lock:
                _stats["calls"] += 1
            for line in text.splitlines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    result = data.get("result", {})
                    content = result.get("content") or []
                    if content:
                        return json.loads(content[0]["text"])
                    # structuredContent ফলব্যাক (search_in_tafsir এভাবে ফেরে)
                    sc = result.get("structuredContent", {})
                    return sc.get("result", sc) if sc else {}
            return None
        except Exception as e:  # noqa: BLE001
            with _lock:
                _stats["retries"] += 1
            if attempt == retries - 1:
                with _lock:
                    _stats["errors"].append(f"{name} {arguments}: {e}")
                return None
            time.sleep(1.0 + attempt)
    return None


def fetch_full(name: str, base_args: dict, list_key: str, part_cap: int) -> tuple[str, str]:
    """সব পার্ট ফেচ করে জোড়া টেক্সট ও attribution ফেরত। শেষ ধরা হয় খালি/রিপিট দিয়ে।"""
    parts: list[str] = []
    attribution = ""
    prev = None
    for part in range(1, part_cap + 1):
        r = call_mcp(name, {**base_args, "part": part})
        if not r:
            break
        entries = r.get(list_key) or []
        if not entries:
            break
        text = entries[0].get("text", "") or ""
        attribution = entries[0].get("attribution", attribution)
        if not text.strip():
            break
        if prev is not None and text == prev:
            break  # শেষ পার্ট পুনরাবৃত্তি হচ্ছে = শেষ
        parts.append(text)
        prev = text
        with _lock:
            _stats["parts"] += 1
            _stats["bytes"] += len(text)
    return "\n\n".join(parts), attribution


def harvest_surah(proj: Project, sid: int, cache_dir: Path, log: list, workers: int = 10) -> None:
    surah = proj.surah(sid)
    n = len(surah.rukus)
    ayat_of_ruku = {rid: list(range(a0, a1 + 1)) for rid, (a0, a1) in
                    ((rid, proj.ruku_range(sid, rid)) for rid in range(1, n + 1))}
    all_ayat = [a for a in range(1, surah.ayah_count + 1)]

    cache_dir.mkdir(parents=True, exist_ok=True)

    def cached(kind: str, key: str, producer):
        f = cache_dir / f"{kind}_{key}.json"
        if f.exists():
            return read_json(f, {})
        out = producer()
        if out is not None:
            f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        return out

    # ---- qurtubi: সূরা-কভারেজ। DB-তে সূরা-আলোচনা কোনো কোনো আয়াতের এন্ট্রিতে বসানো:
    # সব আয়াতের part-1 ফেচ → হ্যাশ-ডিডুপ → প্রতি ইউনিক ব্লবের পূর্ণ পার্ট ফেচ। ----
    def qurtubi_blob():
        seen, blobs = {}, []
        for a in range(1, surah.ayah_count + 1):
            r = call_mcp("fetch_tafsir", {"surah": sid, "ayah": a, "sources": ["qurtubi"], "part": 1})
            if not r or not (r.get("tafsirs") or []):
                continue
            t = r["tafsirs"][0].get("text", "") or ""
            if not t.strip():
                continue
            h = hash(t)
            if h not in seen:
                seen[h] = len(blobs)
                blobs.append({"ayah": a, "parts": [t]})
        for b in blobs:
            prev = b["parts"][0]
            for part in range(2, PART_CAP + 1):
                r = call_mcp("fetch_tafsir", {"surah": sid, "ayah": b["ayah"], "sources": ["qurtubi"], "part": part})
                if not r or not (r.get("tafsirs") or []):
                    break
                t = r["tafsirs"][0].get("text", "") or ""
                if not t.strip() or t == prev:
                    break
                b["parts"].append(t)
                prev = t
                with _lock:
                    _stats["parts"] += 1
                    _stats["bytes"] += len(t)
        text = "\n\n".join(p for b in blobs for p in b["parts"])
        return {"text": text, "attribution": "", "blobs": len(blobs)} if text.strip() else None
    qb = cached("qurtubi", f"s{sid}", qurtubi_blob)

    # ---- প্রতি আয়াত: jalalayn + katheer + tabary + nuzool ----
    def fetch_ayah_group(a: int):
        out = {}
        for slug in FETCH_SOURCES:
            def prod(slug=slug):
                text, attr = fetch_full("fetch_tafsir", {"surah": sid, "ayah": a, "sources": [slug]},
                                        "tafsirs", PER_AYAH_CAP)
                return {"text": text, "attribution": attr} if text.strip() else None
            r = cached(slug, f"{sid}_{a}", prod)
            if r and (r.get("text") or "").strip():
                out[slug] = r
        def prod_n():
            text, attr = fetch_full("fetch_nuzool_reason", {"surah": sid, "ayah": a,
                                                            "sources": NUZOOL_SOURCES},
                                    "sources", PER_AYAH_CAP)
            return {"text": text, "attribution": attr} if text.strip() else None
        rn = cached("nuzool", f"{sid}_{a}", prod_n)
        if rn and (rn.get("text") or "").strip():
            out["nuzool"] = rn
        return out

    results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fetch_ayah_group, a): a for a in all_ayat}
        for fut in as_completed(futs):
            a = futs[fut]
            try:
                results[a] = fut.result()
            except Exception as e:  # noqa: BLE001
                with _lock:
                    _stats["errors"].append(f"ayah {sid}:{a}: {e}")

    # ---- ক্যাপচার মার্জ + সিল ----
    for rid in range(1, n + 1):
        caps = load_sources(proj, sid, rid)
        if qb and (qb.get("text") or "").strip():
            cid = f"tm-qurtubi-s{sid}"
            caps[cid] = seal({"id": cid, "kind": "tafsir_mcp", "subtype": "qurtubi",
                              "key": f"surah-{sid}", "source_name": "القرطبي",
                              "author": "أبو عبد الله القرطبي", "role": "tafsir",
                              "covers_ayat": "surah", "text": qb["text"],
                              "tool": "mcp.tafsir.net:fetch_tafsir", "parts": "full"})
        for a, grp in results.items():
            if a not in ayat_of_ruku[rid]:
                continue
            for slug in FETCH_SOURCES + ["nuzool"]:
                r = grp.get(slug)
                if not r:
                    continue
                cid = f"tm-{slug}-{sid}:{a}"
                caps[cid] = seal({"id": cid, "kind": "tafsir_mcp", "subtype": slug,
                                  "key": f"{sid}:{a}", "source_name": r.get("attribution", ""),
                                  "author": r.get("attribution", ""), "role": "tafsir",
                                  "covers_ayat": [a], "text": r["text"],
                                  "tool": "mcp.tafsir.net:fetch_" + ("nuzool_reason" if slug == "nuzool" else "tafsir"),
                                  "parts": "full"})
        save_sources(proj, sid, rid, caps)
        log.append((sid, rid, len(caps)))

    nuz_count = sum(1 for grp in results.values() if "nuzool" in grp)
    print(f"সূরা {sid}: rukus={n} ayat={len(all_ayat)} nuzool_hits={nuz_count} "
          f"qurtubi={'yes' if qb else 'NO'}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--from-surah", type=int)
    ap.add_argument("--to-surah", type=int)
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()

    proj = Project(Config(base_dir=str(ROOT)))
    if args.surah:
        sids = [args.surah]
    elif args.from_surah:
        sids = list(range(args.from_surah, (args.to_surah or args.from_surah) + 1))
    else:
        raise SystemExit("--surah / --from-surah দিন")

    cache_dir = ROOT / "_work" / "mcp_cache"
    log = []
    for sid in sids:
        harvest_surah(proj, sid, cache_dir, log, workers=args.workers)

    print(f"\nDONE: calls={_stats['calls']} parts={_stats['parts']} "
          f"bytes={_stats['bytes']//1024//1024}MB retries={_stats['retries']}")
    if _stats["errors"]:
        print("ERRORS:", len(_stats["errors"]))
        for e in _stats["errors"][:20]:
            print("  -", e)


if __name__ == "__main__":
    main()
