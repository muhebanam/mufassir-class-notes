# -*- coding: utf-8 -*-
"""ব্যর্থ আরবি উদ্ধৃতি turath.io search API দিয়ে প্রামাণ্য পৃষ্ঠায় যাচাই + turath_page ক্যাপচার ইনজেস্ট।

প্রক্রিয়া (প্রতি রুকু):
  1. md-র সব «...»/﴿...﴾/“...” ফ্র্যাগমেন্ট বের করে (validate.py-র হুবহু নিয়মে)।
  2. কর্পাস (বর্তমান ক্যাপচার)-এ না মেলা ফ্র্যাগমেন্ট turath search-এ খোঁজা (অনুমোদিত বইয়ে সীমাবদ্ধ)।
  3. skeleton-যাচাইয়ে মেলা পৃষ্ঠা turath_page ক্যাপচার হিসেবে _sources.json-এ সিল-মার্জ।
  4. যাচাইকৃত উদ্ধৃতির পরে md-তে [src:t{book}-p{page}] ট্যাগ বসানো (--write-md)।

উদাহরণ:
  python scripts/turath_verify_quotes.py --from-surah 24 --to-surah 25 --ingest --write-md
"""
from __future__ import annotations

import argparse
import hashlib
import html as html_mod
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from jalalayn_pipeline.arabic import skeleton
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.quran import Quran
from jalalayn_pipeline.sources import load_sources, capture_text, save_sources, seal
from jalalayn_pipeline.validate import QUOTE_RES, _fragments
from jalalayn_pipeline.audit import split_sections

API = "https://api.turath.io/search?q={q}&limit={limit}"
CTX = ssl._create_unverified_context()
CACHE = ROOT / "_work" / "turath_cache"
PAGE_CACHE = ROOT / "_work" / "turath_pages"

TAG_RE = re.compile(r"\[src:[^\]\s]+\]")


def _get(url: str, retries: int = 4, timeout: int = 45) -> str | None:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, context=CTX, timeout=timeout).read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < retries - 1:
                time.sleep(15 + attempt * 10)  # rate-limit ব্যাকঅফ
                continue
            return None
        except Exception:  # noqa: BLE001
            if attempt == retries - 1:
                return None
            time.sleep(1.0 + attempt)
    return None


def strip_html(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t or "")
    return html_mod.unescape(t).strip()


def turath_search(q: str, limit: int = 30, book: str | None = None) -> list:
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(f"{q}|{book}|{limit}".encode()).hexdigest()
    f = CACHE / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    u = API.format(q=urllib.parse.quote(q), limit=limit)
    if book:
        u += f"&book={book}"
    raw = _get(u)
    data = []
    if raw:
        try:
            data = json.loads(raw).get("data", []) or []
        except Exception:
            data = []
    f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def failing_fragments(proj: Project, sid: int, rid: int, quran: Quran) -> tuple[list, str, dict]:
    """(ব্যর্থ ফ্র্যাগমেন্ট, সম্পূর্ণ md, ফ্র্যাগমেন্ট→md-অবস্থান)। validate.py-র হুবহু নিয়মে।"""
    path = proj.ruku_md_path(sid, rid)
    md = path.read_text(encoding="utf-8")
    caps = load_sources(proj, sid, rid)
    joined = "|".join(skeleton(capture_text(c)) for c in caps.values())
    a0, a1 = proj.ruku_range(sid, rid)
    ayat_text = {a: quran.verse(sid, a) for a in range(a0, a1 + 1)}
    qjoin = "|".join(skeleton(t) for t in ayat_text.values())

    fails: list[str] = []
    where: dict[str, list[int]] = {}
    for m in QUOTE_RES[0].finditer(md):  # ﴿﴾
        body = m.group(1)
        pos = m.start()
        for frag in _fragments(body):
            sk = skeleton(frag)
            if len(sk) < 6 or sk in joined or sk in qjoin:
                continue
            fails.append(frag)
            where.setdefault(frag, []).append(pos)
    for rx in QUOTE_RES[1:]:
        for m in rx.finditer(md):
            body = m.group(1)
            pos = m.start()
            for frag in _fragments(body):
                sk = skeleton(frag)
                if len(sk) < 6 or sk in joined or sk in qjoin:
                    continue
                fails.append(frag)
                where.setdefault(frag, []).append(pos)
    # ডিডুপ (ক্রম সংরক্ষণ)
    seen = set()
    uniq = []
    for f in fails:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    return uniq, md, where


BOOK_ORDER = ["8473", "639", "7798", "20855", "22835", "22915", "23635", "9776",
              "1464", "12876", "23842", "288", "5531", "29909"]


def verify_fragment(frag: str, allowed: set) -> tuple[str, dict | None]:
    """পাস-১: সব-বই সার্চ (limit 50) → allowed ফিল্টার; পাস-২: হাদীস-ঘন বইয়ে সরাসরি।"""
    sk = skeleton(frag)

    def ok(h) -> bool:
        if str(h.get("book_id")) not in allowed:
            return False
        text = strip_html(h.get("text", ""))
        return len(text) > 60 and sk in skeleton(text)

    for h in turath_search(frag, limit=50):
        if ok(h):
            return frag, h
    for b in BOOK_ORDER[:5]:
        if b not in allowed:
            continue
        for h in turath_search(frag, limit=5, book=b):
            if ok(h):
                return frag, h
    return frag, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--from-surah", type=int)
    ap.add_argument("--to-surah", type=int)
    ap.add_argument("--ingest", action="store_true")
    ap.add_argument("--write-md", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    proj = Project(Config(base_dir=str(ROOT)))
    quran = proj.quran
    allowed = set(proj.cfg.books.get("allowed", {}).keys())
    blocked = set(proj.cfg.books.get("blocked", []))

    if args.surah:
        sids = [args.surah]
    elif args.from_surah:
        sids = list(range(args.from_surah, (args.to_surah or args.from_surah) + 1))
    else:
        raise SystemExit("--surah / --from-surah দিন")

    PAGE_CACHE.mkdir(parents=True, exist_ok=True)
    report = []
    for sid in sids:
        for rid in range(1, len(proj.surah(sid).rukus) + 1):
            frags, md, where = failing_fragments(proj, sid, rid, quran)
            if not frags:
                continue
            a0, a1 = proj.ruku_range(sid, rid)
            covers = list(range(a0, a1 + 1))

            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                results = dict(ex.map(lambda f: verify_fragment(f, allowed), frags))

            resolved = {f: h for f, h in results.items() if h}
            unresolved = [f for f, h in results.items() if not h]

            if args.ingest and resolved:
                caps = load_sources(proj, sid, rid)
                pages = {}
                for f, h in resolved.items():
                    b = str(h["book_id"])
                    if b in blocked:
                        continue
                    meta = json.loads(h.get("meta", "{}"))
                    pid = meta.get("page_id")
                    if pid is None:
                        continue
                    pages[(b, pid)] = (h, meta)
                for (b, pid), (h, meta) in pages.items():
                    cid = f"t{b}-p{pid}"
                    text = strip_html(h.get("text", ""))
                    old = caps.get(cid)
                    if old is not None and len(str(old.get("text", ""))) >= len(text):
                        continue  # বিদ্যমান পাঠ এতে বা বেশি সম্পূর্ণ
                    caps[cid] = seal({
                        "id": cid, "kind": "turath_page", "book_id": int(b), "page_id": pid,
                        "internal_page": "%s/%s" % (meta.get("vol", "?"), meta.get("page", "?")),
                        "book_title": meta.get("book_name", ""),
                        "covers_ayat": covers, "text": text,
                        "tool": "turath-search-api",
                    })
                save_sources(proj, sid, rid, caps)

            if args.write_md and resolved:
                md = proj.ruku_md_path(sid, rid).read_text(encoding="utf-8")
                inserts = []
                for f, h in resolved.items():
                    b = str(h["book_id"])
                    meta = json.loads(h.get("meta", "{}"))
                    pid = meta.get("page_id")
                    if pid is None:
                        continue
                    tag = f"[src:t{b}-p{pid}]"
                    for pos in where.get(f, [])[:1]:
                        m = TAG_RE.findall(md[pos:pos + 400])
                        if tag in m:
                            continue
                        # ক্লোজিং ব্র্যাকেটের পরে ট্যাগ
                        cm = re.compile(r"[»﴾”]").search(md, pos)
                        if cm:
                            inserts.append((cm.end(), tag))
                for pos, tag in sorted(set(inserts), reverse=True):
                    if tag not in md[pos:pos + 300]:
                        md = md[:pos] + tag + md[pos:]
                proj.ruku_md_path(sid, rid).write_text(md, encoding="utf-8")

            report.append({
                "surah": sid, "ruku": rid,
                "fragments": len(frags),
                "resolved": len(resolved),
                "unresolved": [u[:60] for u in unresolved[:50]],
            })
            print("সূরা %d রুকু %d: fragments=%d resolved=%d unresolved=%d" %
                  (sid, rid, len(frags), len(resolved), len(unresolved)), flush=True)

    out = ROOT / "_work" / "turath_verify_report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    tot_f = sum(r["fragments"] for r in report)
    tot_r = sum(r["resolved"] for r in report)
    print(f"\nTOTAL: fragments={tot_f} resolved={tot_r} unresolved={tot_f - tot_r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
