#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_hadith_shamela.py — §৫-এর প্রতিটি আরবি মতন শামেলায় সত্যিই আছে কি না, যান্ত্রিকভাবে যাচাই।

এজেন্টের রিপোর্ট নয়, এই স্ক্রিপ্ট নিজে Shamela MCP সার্ভারে stdio-তে সংযুক্ত হয়ে
`shamela_search_phrase` ও `shamela_get_page` চালায়।

ধাপ
  1) extract : ইন্ট্রো থেকে সব এন্ট্রি → claims.json
  2) verify  : প্রতিটি claim শামেলায় খুঁজে → report (ক্যাশসহ, রিজিউমযোগ্য)

ইনস্টল:  pip install mcp

ব্যবহার (PowerShell)
  $env:PYTHONIOENCODING='utf-8'
  python scripts/verify_hadith_shamela.py extract --root . --surah 112 113 114 67 36 92 --out claims.json
  python scripts/verify_hadith_shamela.py verify --claims claims.json `
      --server-cmd "<আপনার MCP কনফিগের command + args হুবহু>" --report hadith_report.json

স্ট্যাটাস
  VERIFIED          উদ্ধৃত কিতাবে মতনের অংশ পাওয়া গেছে
  FOUND_OTHER_BOOK  পাওয়া গেছে, কিন্তু উদ্ধৃত কিতাবে নয় → মানুষ দেখুন
  FOUND_NO_HINT     সূত্রের কিতাব চেনা যায়নি, তবে শামেলায় আছে → মানুষ দেখুন
  NOT_FOUND         কোথাও পাওয়া যায়নি → সম্ভাব্য বানোয়াট/ভুল উদ্ধৃতি (ত্রুটি)
  NO_ARABIC / ERROR

গুরুত্বপূর্ণ সীমাবদ্ধতা: হুকুম (সহীহ/যঈফ) এই স্ক্রিপ্ট যাচাই করতে পারে না;
এটি শুধু মতনের অস্তিত্ব, কিতাব-মিল ও সামান্য সামঞ্জস্য-সতর্কতা দেয়। হুকুম মানুষকে যাচাই করতে হবে।
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shlex
import sys
from pathlib import Path

from validate_intro import (INTRO_NAME, add_common_args, find_ruku_map, grade_of,
                            load_dir_map, n, parse_intro, resolve_sids)

# ───────── আরবি নরমালাইজেশন ─────────
_DIAC = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def ar_norm(s: str) -> str:
    s = _DIAC.sub("", s).translate(_FOLD)
    s = re.sub(r"[^\u0621-\u064A\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# বাংলা সূত্র → শামেলার কিতাব-নামের অংশ
_RAW_HINTS = [
    (r"বুখারী|বুখারি", ["صحيح البخاري"]),
    (r"মুসলিম", ["صحيح مسلم"]),
    (r"তিরমিযী|তিরমিজী|তিরমিযি|তিরমিজি", ["سنن الترمذي", "جامع الترمذي"]),
    (r"আবূ দাঊদ|আবু দাউদ|আবূ দাউদ|আবু দাঊদ|আবী দাঊদ|আবি দাউদ|আবী দাউদ|আবি দাঊদ", ["سنن ابي داود", "سنن أبي داود"]),
    (r"নাসাঈ|নাসায়ী|নাসাঈ", ["سنن النسائي", "المجتبى"]),
    (r"ইবনু মাজাহ|ইবনে মাজাহ|ইবন মাজাহ", ["سنن ابن ماجه"]),
    (r"আহমাদ|আহমদ", ["مسند احمد", "مسند الامام احمد"]),
    (r"দারিমী|দারেমী", ["سنن الدارمي", "مسند الدارمي"]),
    (r"মুস্তাদরাক|হাকিম", ["المستدرك"]),
    (r"ইবনু হিব্বান|ইবনে হিব্বান", ["صحيح ابن حبان"]),
    (r"বাইহাকী|বায়হাকী|বাইহাক্বী", ["السنن الكبرى", "شعب الايمان", "السنن الصغرى"]),
    (r"তাবারানী|ত্বাবারানী|তাবারানি", ["المعجم"]),
    (r"মুওয়াত্তা|মুয়াত্তা", ["الموطا", "الموطأ"]),
    (r"আবী ইয়া.?লা|আবু ইয়া.?লা", ["مسند ابي يعلى", "مسند أبي يعلى"]),
    (r"ইবনু কাসীর|ইবনে কাসীর", ["تفسير ابن كثير", "تفسير القران العظيم"]),
    (r"খাল্লাল|আল-খাল্লাল", ["فضائل سورة الاخلاص", "الموسوعة الحديثية"]),
    (r"মাওসূআতুল হাদীসিয়্যাহ", ["الموسوعة الحديثية"]),
    (r"আলবানী|সিলসিলা|সহীহুল জামে|যঈফুল জামে", ["سلسلة الاحاديث", "صحيح الجامع", "ضعيف الجامع"]),
    (r"যঈফুত তারগীব|সহীহুত তারগীব", ["ضعيف الترغيب", "صحيح الترغيب"]),
]
BOOK_HINTS = [(re.compile(p), [ar_norm(x) for x in names]) for p, names in _RAW_HINTS]
SAHIHAYN = {"صحيح البخاري", "صحيح مسلم"}


def book_hints(source: str) -> list:
    out = []
    for rx, names in BOOK_HINTS:
        if rx.search(source):
            out += names
    return out


# ───────── Arabic claim → সার্চ উইন্ডো ─────────
def windows(arabic: str, size: int = 5, cap: int = 4) -> list:
    segs = re.split(r"\.{2,}|…|\[[^\]]*\]|\([^)]*\)", arabic)
    cand = []
    for seg in segs:
        w = ar_norm(seg).split()
        if len(w) < 4:
            continue
        if len(w) > size * 2:
            mid = len(w) // 2 - size // 2
            cand.append(w[mid:mid + size])
        if len(w) > size:
            cand.append(w[-size:])
        cand.append(w[:size])
    seen, out = set(), []
    for w in cand:
        k = " ".join(w)
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out[:cap]


# ───────── MCP আউটপুট পার্সিং ─────────
def tool_json(res):
    sc = getattr(res, "structuredContent", None)
    if sc:
        return sc
    for c in getattr(res, "content", []) or []:
        t = getattr(c, "text", None)
        if not t:
            continue
        m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
        try:
            return json.loads(m.group(1) if m else t)
        except Exception:
            continue
    return None


def find_hits(o, acc=None):
    acc = [] if acc is None else acc
    if isinstance(o, dict):
        if "book_id" in o and ("page_id" in o or "printed_page" in o):
            acc.append(o)
        for v in o.values():
            find_hits(v, acc)
    elif isinstance(o, list):
        for v in o:
            find_hits(v, acc)
    return acc


def find_key(o, key):
    if isinstance(o, dict):
        if key in o and isinstance(o[key], str):
            return o[key]
        for v in o.values():
            r = find_key(v, key)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find_key(v, key)
            if r:
                return r
    return None


# ───────── extract ─────────
def cmd_extract(args):
    root = Path(args.root)
    dir_map = load_dir_map(find_ruku_map(root, args.ruku_map))
    claims = []
    for sid in resolve_sids(args, dir_map):
        d = dir_map.get(sid)
        p = root / d / INTRO_NAME if d else None
        if not p or not p.exists():
            print(f"skip: সূরা {sid} — ইন্ট্রো নেই")
            continue
        I = parse_intro(p.read_text(encoding="utf-8"))
        for e in I.entries:
            claims.append({
                "id": f"s{sid}:{e.sub}:{e.line}", "surah": sid, "sub": e.sub,
                "ayah": list(e.ayah) if e.ayah else None, "line": e.line,
                "arabic": e.fields.get("আরবি", ""), "source": e.fields.get("সূত্র", ""),
                "grade": e.fields.get("হুকুম", ""),
            })
    Path(args.out).write_text(json.dumps(claims, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(claims)} টি claim → {args.out}")


# ───────── verify ─────────
async def verify_claim(session, c, args) -> dict:
    notes = []
    if not ar_norm(c["arabic"]):
        return {"status": "NO_ARABIC", "notes": ["আরবি মতন খালি"]}
    wins = windows(c["arabic"], args.window)
    if not wins:
        return {"status": "NO_ARABIC", "notes": ["৪ শব্দের কম/পার্স-অযোগ্য মতন"]}

    hints = book_hints(c["source"])
    scope = {"downloaded_only": True}
    if args.category_ids:
        scope["category_ids"] = args.category_ids

    other, matched, used = [], None, None
    delay = getattr(args, "delay", 0.0)

    async def call_with_retry(tool_name, payload):
        for attempt in range(3):
            if delay > 0:
                await asyncio.sleep(delay)
            try:
                res = await session.call_tool(tool_name, payload)
                txt = str(res)
                if "Keyless limit" in txt or "429" in txt:
                    if attempt < 2:
                        print("  [rate-limit] waiting 62s...", flush=True)
                        await asyncio.sleep(62)
                        continue
                return res
            except Exception as ex:
                if ("Keyless limit" in str(ex) or "429" in str(ex)) and attempt < 2:
                    print("  [rate-limit] waiting 62s...", flush=True)
                    await asyncio.sleep(62)
                    continue
                raise

    for w in wins:
        if getattr(args, "_use_v2_tools", False):
            res = await call_with_retry("shamela_search", {
                "match": "phrase", "query": w, "limit": 50,
                "response_format": "json", "scope": scope,
            })
        else:
            res = await call_with_retry("shamela_search_phrase", {
                "query": w, "mode": "phrase", "limit": 20,
                "response_format": "json", "scope": scope,
            })
        hits = find_hits(tool_json(res))
        for h in hits:
            bn = ar_norm(str(h.get("book_name", "")))
            if hints and any(x in bn for x in hints):
                matched, used = h, w
                break
        if matched:
            break
        other += hits
        if hits and not used:
            used = w

    if not matched and hints and getattr(args, "_use_v2_tools", False):
        hint_books = []
        if any("البخاري" in h for h in hints):
            hint_books.append(1681)
        if any("مسلم" in h for h in hints):
            hint_books.append(711)
        if any("داود" in h for h in hints):
            hint_books.append(654)
        if any("الترمذي" in h for h in hints):
            hint_books.append(7895)
        if any("ضعيف الترغيب" in h for h in hints):
            hint_books.append(179)
        if hint_books:
            hb_scope = {"downloaded_only": True, "book_ids": hint_books}
            for w in wins[:2]:
                res = await call_with_retry("shamela_search", {
                    "match": "phrase", "query": w, "limit": 10,
                    "response_format": "json", "scope": hb_scope,
                })
                hits = find_hits(tool_json(res))
                for h in hits:
                    bn = ar_norm(str(h.get("book_name", "")))
                    if any(x in bn for x in hints):
                        matched, used = h, w
                        break
                if matched:
                    break

    out = {"query": used, "hints": hints}
    if matched:
        out["status"] = "VERIFIED"
        best = matched
    elif other:
        out["status"] = "FOUND_OTHER_BOOK" if hints else "FOUND_NO_HINT"
        best = other[0]
    else:
        out["status"] = "NOT_FOUND"
        out["notes"] = notes
        return out

    out["hit"] = {k: best.get(k) for k in ("book_id", "book_name", "page_id", "printed_page")}
    out["other_books"] = sorted({str(h.get("book_name")) for h in other})[:8]

    # পৃষ্ঠা পড়ে সামঞ্জস্য-সূচক (তথ্যমূলক)
    try:
        if getattr(args, "_use_v2_tools", False):
            pg = await call_with_retry("shamela_read", {
                "unit": "page", "book_id": best["book_id"], "page_id": best["page_id"], "response_format": "json"})
        else:
            pg = await call_with_retry("shamela_get_page", {
                "book_id": best["book_id"], "page_id": best["page_id"], "response_format": "json"})
        body = find_key(tool_json(pg), "body") or ""
        page_words = set(ar_norm(body).split())
        claim_words = set(ar_norm(c["arabic"]).split())
        out["overlap"] = round(len(claim_words & page_words) / max(1, len(claim_words)), 2)
        nums = re.findall(r"\d+", n(c["source"]))
        body_n = n(body)
        out["number_seen_on_page"] = any(x in body_n for x in nums) if nums else None
        if out["overlap"] < 0.5:
            notes.append(f"পৃষ্ঠার সাথে মতনের শব্দ-মিল কম ({out['overlap']}); অনুবাদ-ভিত্তিক/সংক্ষিপ্ত উদ্ধৃতি কি?")
    except Exception as ex:
        notes.append(f"পৃষ্ঠা পড়া যায়নি: {ex!r}")

    g = grade_of(c["grade"])
    if hints and set(hints) & {ar_norm(x) for x in SAHIHAYN} and g != "সহীহ":
        notes.append(f"কিতাব বুখারী/মুসলিম কিন্তু হুকুম «{g}» — মিলিয়ে দেখুন")
    out["notes"] = notes
    return out


async def verify_all(claims, args):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    parts = shlex.split(args.server_cmd, posix=(os.name != "nt"))
    parts = [p.strip('"') for p in parts]
    params = StdioServerParameters(command=parts[0], args=parts[1:])

    cache_p = Path(args.cache)
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {}

    async with stdio_client(params) as (rd, wr):
        async with ClientSession(rd, wr) as s:
            await s.initialize()
            tools = {t.name for t in (await s.list_tools()).tools}
            if {"shamela_search", "shamela_read"} <= tools:
                args._use_v2_tools = True
            elif {"shamela_search_phrase", "shamela_get_page"} <= tools:
                args._use_v2_tools = False
            else:
                raise SystemExit(f"সার্ভারে টুল নেই: {sorted({'shamela_search', 'shamela_read'} - tools)}; আছে: {sorted(tools)[:10]}…")
            for i, c in enumerate(claims, 1):
                old = cache.get(c["id"])
                if old and not args.refresh and old.get("status") != "ERROR":
                    continue
                try:
                    res = await verify_claim(s, c, args)
                except Exception as ex:  # নেটওয়ার্ক/টুল ত্রুটি
                    res = {"status": "ERROR", "notes": [repr(ex)]}
                cache[c["id"]] = {**res, "claim": c}
                cache_p.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
                print(f"[{i}/{len(claims)}] {c['id']:<18} {res['status']}")
    return cache


def cmd_verify(args):
    claims = json.loads(Path(args.claims).read_text(encoding="utf-8"))
    cache = asyncio.run(verify_all(claims, args))
    rows = [cache[c["id"]] for c in claims if c["id"] in cache]
    tally = {}
    for r in rows:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    Path(args.report).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    print("\n── সমস্যাযুক্ত এন্ট্রি ──")
    for r in rows:
        if r["status"] != "VERIFIED" or r.get("notes"):
            c = r["claim"]
            print(f"{r['status']:<17} {c['id']}  সূত্র: {c['source'][:60]}")
            for nt in r.get("notes", []):
                print(f"    - {nt}")
            if r.get("other_books"):
                print(f"    - অন্য কিতাবে: {', '.join(r['other_books'][:4])}")
    print(f"\nসারাংশ: {tally}  → {args.report}")
    print("মনে রাখুন: হুকুম (সহীহ/যঈফ) এই স্ক্রিপ্ট যাচাই করেনি; মানুষকে দেখতে হবে।")
    bad = tally.get("NOT_FOUND", 0) + tally.get("ERROR", 0) + tally.get("NO_ARABIC", 0)
    if args.strict:
        bad += tally.get("FOUND_OTHER_BOOK", 0) + tally.get("FOUND_NO_HINT", 0)
    sys.exit(1 if bad else 0)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("extract")
    add_common_args(pe)
    pe.add_argument("--out", default="claims.json")
    pe.set_defaults(fn=cmd_extract)

    pv = sub.add_parser("verify")
    pv.add_argument("--claims", default="claims.json")
    pv.add_argument("--server-cmd", required=True, help="Shamela MCP সার্ভার চালানোর কমান্ড (এক স্ট্রিংয়ে)")
    pv.add_argument("--report", default="hadith_report.json")
    pv.add_argument("--cache", default="hadith_verify_cache.json")
    pv.add_argument("--window", type=int, default=5, help="ফ্রেজ-উইন্ডোর শব্দসংখ্যা")
    pv.add_argument("--category-ids", type=int, nargs="*", default=None, help="হাদীস-ক্যাটাগরি ID (ঐচ্ছিক)")
    pv.add_argument("--refresh", action="store_true", help="ক্যাশ উপেক্ষা")
    pv.add_argument("--strict", action="store_true", help="FOUND_OTHER_BOOK/NO_HINT-ও ব্যর্থ গণ্য")
    pv.add_argument("--delay", type=float, default=6.2, help="প্রতি কল-এর মাঝে বিরতি (সেকেন্ড)")
    pv.set_defaults(fn=cmd_verify)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
