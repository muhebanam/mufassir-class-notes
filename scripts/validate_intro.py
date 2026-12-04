#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_intro.py — সূরা-পরিচিতি (00_সূরা-পরিচিতি.md) §৫ ভ্যালিডেটর।

কী যাচাই করে
  1. `## ৬.` ও `## ৭.` হেডিং ঠিক একবার, বাংলা সংখ্যায়, §৫ < §৬ < §৭ ক্রমে
     (build_web_data.parse_surah_intro_metadata এগুলোর ওপর নির্ভরশীল)
  2. §৫-এর বাইরের কোনো অংশ বদলায়নি (--snapshot / --baseline)
  3. §৫-এর কাঠামো: tier মার্কার, ৫.১/৫.২/৫.৩, #### আয়াত N, এন্ট্রির ৪টি ক্ষেত্র,
     হুকুম-স্তর অনুযায়ী বৈধ, আয়াত-নম্বর বৈধ, [src:] / খালি () / ﴿﴾ ভারসাম্য

ব্যবহার (PowerShell; `;` ব্যবহার করুন, `&&` নয়)
  $env:PYTHONIOENCODING='utf-8'
  python scripts/validate_intro.py --root . --all --snapshot baseline.json     # কাজ শুরুর আগে একবার
  python scripts/validate_intro.py --root . --surah 112 113 --baseline baseline.json
  python scripts/validate_intro.py --root . --all --baseline baseline.json --json report.json

বহিঃকোড: ০ = ঠিক, ১ = ত্রুটি আছে।
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

BN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
ARI = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def n(s: str) -> str:
    """বাংলা/আরবি-ইন্ডিক অঙ্ক → ASCII"""
    return s.translate(BN).translate(ARI)


INTRO_NAME = "00_সূরা-পরিচিতি.md"
TIER_C_SENTENCE = "এই সূরার বিশেষ কোনো সহীহ ফযীলত বর্ণিত হয়নি।"
TIER_RE = re.compile(r"<!--\s*fazilat-tier\s*:\s*([ABC])\s*-->")

AYAH_COUNTS = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
    112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85,
    54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
    14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
    29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11,
    11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6,
]
assert len(AYAH_COUNTS) == 114 and sum(AYAH_COUNTS) == 6236

# তুলনার জন্য স্পেস/হাইফেন বাদ দেওয়া রূপ
GRADES_MAIN = {"সহীহ", "হাসান", "সহীহলিগাইরিহী", "হাসানলিগাইরিহী"}
GRADES_WARN = {"যঈফ", "অতিযঈফ", "মুনকার", "মাওযূ'", "মাওযূ", "জাল"}

REQUIRED_FIELDS = ("আরবি", "অনুবাদ", "সূত্র", "হুকুম")
ARABIC_CH = re.compile(r"[\u0600-\u06FF]")

HEAD = re.compile(r"^(#{2,4})\s+(.*\S)\s*$")
SEC_NUM = re.compile(r"^(\d+)\s*[\.।)]")
SUB_NUM = re.compile(r"^5\.(\d+)")
AYAH_HEAD = re.compile(r"^####\s+আয়াত\s+(.+?)\s*$")
ITEM = re.compile(r"^-\s+\*\*(?:হাদীস|আসার)[^*]*\*\*\s*:?\s*(.*)$")
FIELD = re.compile(r"^\s+[-*]\s+(আরবি|অনুবাদ|সূত্র|হুকুম|সনদ-মন্তব্য)\s*:\s*(.*)$")


# ───────────────────────── পার্সার ─────────────────────────
@dataclass
class Entry:
    sub: str
    ayah: Optional[tuple]
    line: int  # 1-based
    fields: dict = field(default_factory=dict)
    last: Optional[str] = None


@dataclass
class Intro:
    lines: list
    secs: dict          # "5" -> [(start, end, title)]
    blocks: list        # [(title, start, end)] সব ## ব্লক
    subs: dict          # "5.1" -> (start, end)
    entries: list
    ayah_heads: list    # (line_idx, raw, (a,b)|None, sub)
    tiers: list


def parse_range(s: str):
    m = re.fullmatch(r"(\d+)\s*(?:[–—-]\s*(\d+))?", n(s).strip())
    if not m:
        return None
    a = int(m.group(1))
    b = int(m.group(2)) if m.group(2) else a
    return (a, b)


def parse_intro(text: str) -> Intro:
    # ক্যানোনিকালাইজ: precomposed য় (U+09DF) → decomposed (য+়), যাতে
    # যেকোনো সম্পাদক/সেশনের বাংলা লিপিরূপে `আয়াত` ইত্যাদি রেজেক্স মেলে
    text = text.replace("\u09df", "\u09af\u09bc")
    lines = text.splitlines()
    fence, heads = False, []
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = HEAD.match(l)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))

    h2 = [h for h in heads if h[1] == 2]
    blocks, secs = [], {}
    for k, (i, _, t) in enumerate(h2):
        end = h2[k + 1][0] if k + 1 < len(h2) else len(lines)
        blocks.append((t, i, end))
        m = SEC_NUM.match(n(t))
        secs.setdefault(m.group(1) if m else None, []).append((i, end, t))

    subs = {}
    if "5" in secs:
        s5 = secs["5"][0]
        lo, hi = s5[0] + 1, s5[1]
        h3 = [h for h in heads if h[1] == 3 and lo <= h[0] < hi]
        for k, (i, _, t) in enumerate(h3):
            m = SUB_NUM.match(n(t))
            if m:
                end = h3[k + 1][0] if k + 1 < len(h3) else hi
                subs["5." + m.group(1)] = (i, end)

    entries, ayah_heads = [], []
    for key, (a, b) in subs.items():
        ayah, cur = None, None
        for i in range(a + 1, b):
            l = lines[i]
            m = AYAH_HEAD.match(l)
            if m:
                rng = parse_range(m.group(1))
                ayah_heads.append((i, l.strip(), rng, key))
                ayah, cur = rng, None
                continue
            if HEAD.match(l):
                ayah, cur = None, None
                continue
            m = ITEM.match(l)
            if m:
                cur = Entry(key, ayah, i + 1)
                entries.append(cur)
                continue
            m = FIELD.match(l)
            if m and cur:
                cur.fields[m.group(1)] = m.group(2).strip()
                cur.last = m.group(1)
                continue
            if not l.strip():
                continue
            if cur and cur.last and l.startswith("  "):
                cur.fields[cur.last] += " " + l.strip()
            elif not l.startswith(" "):
                cur = None

    tiers = TIER_RE.findall(text)
    return Intro(lines, secs, blocks, subs, entries, ayah_heads, tiers)


def grade_of(v: str) -> str:
    v = (v.replace("’", "'").replace("ʼ", "'").replace("‘", "'")
          .replace("\u200c", "").replace("\u200d", ""))
    g = re.split(r"\s*[—–(\[,;।:]\s*|\s+-\s+", v, maxsplit=1)[0]
    return re.sub(r"[\s\-]", "", g)


# ───────────────────────── রুকু-ম্যাপ ─────────────────────────
def load_dir_map(path) -> dict:
    # utf-8-sig: Windows-জেনারেটেড JSON-এর BOM সহনশীল
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    out = {}

    def sid_of(k, v):
        for key in ("surah", "surah_id", "sid", "id", "number"):
            if isinstance(v, dict) and isinstance(v.get(key), (int, str)) \
                    and n(str(v[key])).isdigit():
                return int(n(str(v[key])))
        if isinstance(k, str) and n(k).isdigit():
            return int(n(k))
        return None

    def walk(o, k=None):
        if isinstance(o, dict):
            if "dir_name" in o:
                s = sid_of(k, o)
                if s and s not in out:
                    out[s] = o["dir_name"]
                    return
            for kk, vv in o.items():
                walk(vv, kk)
        elif isinstance(o, list):
            for vv in o:
                walk(vv, None)

    walk(data)
    return out


def find_ruku_map(root: Path, explicit: Optional[str]) -> Path:
    if explicit:
        return Path(explicit)
    for c in (root / "ruku_map.json", root / "pipeline" / "ruku_map.json"):
        if c.exists():
            return c
    for p in root.rglob("ruku_map.json"):
        if "node_modules" not in p.parts:
            return p
    raise SystemExit("ruku_map.json পাওয়া যায়নি; --ruku-map দিন")


def add_common_args(ap: argparse.ArgumentParser):
    ap.add_argument("--root", default=".", help="যেখানে সূরা-ডিরেক্টরিগুলো আছে")
    ap.add_argument("--ruku-map", default=None)
    ap.add_argument("--surah", nargs="+", default=None, help="সূরা নম্বর (বাংলা/ইংরেজি)")
    ap.add_argument("--all", action="store_true")


def resolve_sids(args, dir_map: dict) -> list:
    if args.all:
        return sorted(dir_map)
    if not args.surah:
        raise SystemExit("--surah বা --all দিন")
    out = []
    for s in args.surah:
        if not n(s).isdigit():
            raise SystemExit(f"অবৈধ সূরা নম্বর: {s}")
        out.append(int(n(s)))
    return out


# ───────────────────────── স্ন্যাপশট ─────────────────────────
def _h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def section_hashes(I: Intro) -> dict:
    out = {}
    first = I.blocks[0][1] if I.blocks else len(I.lines)
    out["__preamble__"] = _h("\n".join(l.rstrip() for l in I.lines[:first]).strip())
    for k, (t, s, e) in enumerate(I.blocks):
        m = SEC_NUM.match(n(t))
        if m and m.group(1) == "5":
            continue
        body = "\n".join(l.rstrip() for l in I.lines[s:e]).strip()
        out[f"{k}|{t}"] = _h(body)
    return out


# ───────────────────────── ভ্যালিডেশন ─────────────────────────
def validate(sid: int, text: str, baseline: Optional[dict], require_migrated: bool) -> dict:
    E, W = [], []
    I = parse_intro(text)
    L = I.lines

    # ১. §৬/§৭ অক্ষত
    for num, bn in (("6", "৬"), ("7", "৭")):
        occ = I.secs.get(num, [])
        if len(occ) != 1:
            E.append(f"`## {bn}.` হেডিং {len(occ)} বার আছে (ঠিক ১ বার থাকতে হবে)")
        elif not re.match(rf"##\s+{bn}\.", L[occ[0][0]]):
            E.append(f"`## {bn}.` বাংলা সংখ্যা + ডট ফরম্যাটে নেই: {L[occ[0][0]][:40]!r}")
    if "5" not in I.secs:
        E.append("`## ৫.` হেডিং নেই")
    pos = [I.secs[k][0][0] for k in ("5", "6", "7") if k in I.secs]
    if len(pos) == 3 and pos != sorted(pos):
        E.append("§৫ < §৬ < §৭ ক্রম ভাঙা")

    # ২. §৫-এর বাইরে পরিবর্তন
    if baseline is not None:
        cur = section_hashes(I)
        for k in sorted(set(cur) | set(baseline)):
            if k not in cur:
                E.append(f"§৫-এর বাইরের অংশ মুছে গেছে: {k}")
            elif k not in baseline:
                E.append(f"§৫-এর বাইরে নতুন অংশ যোগ হয়েছে: {k}")
            elif cur[k] != baseline[k]:
                E.append(f"§৫-এর বাইরে পরিবর্তন: {k}")

    # ৩. মাইগ্রেশন স্থিতি
    if len(I.tiers) > 1:
        E.append("fazilat-tier মার্কার একাধিক")
    tier = I.tiers[0] if I.tiers else None
    if tier is None:
        if require_migrated:
            E.append("fazilat-tier মার্কার নেই (এখনো মাইগ্রেট হয়নি)")
        return _result(sid, "NOT_MIGRATED" if not E else "FAIL", None, E, W, I)

    # ৪. সাব-সেকশন
    for k in ("5.1", "5.2", "5.3"):
        if k not in I.subs:
            E.append(f"`### {k.translate(TO_BN)}` সাব-হেডিং নেই")

    def sub_text(k):
        if k not in I.subs:
            return ""
        a, b = I.subs[k]
        return "\n".join(L[a + 1:b])

    sub_entries = {k: [e for e in I.entries if e.sub == k] for k in ("5.1", "5.2", "5.3", "5.4")}

    # ৫. আয়াত-হেডিং
    maxv = AYAH_COUNTS[sid - 1] if 1 <= sid <= 114 else 0
    covered, last_start = {}, 0
    for (ln, raw, rng, sub) in I.ayah_heads:
        loc = f"লাইন {ln + 1}"
        if sub != "5.2":
            E.append(f"{loc}: `#### আয়াত` শুধু ৫.২-এ বৈধ ({raw})")
            continue
        if rng is None:
            E.append(f"{loc}: আয়াত-হেডিং পার্স হয়নি: {raw!r}")
            continue
        a, b = rng
        if not (1 <= a <= b <= maxv):
            E.append(f"{loc}: আয়াত-রেঞ্জ {a}–{b} সূরা {sid}-এ অবৈধ (সর্বোচ্চ {maxv})")
            continue
        if a < last_start:
            W.append(f"{loc}: আয়াত-হেডিং ঊর্ধ্বক্রমে নেই")
        last_start = a
        for v in range(a, b + 1):
            if v in covered:
                E.append(f"{loc}: আয়াত {v} একাধিক হেডিংয়ে (আগে লাইন {covered[v] + 1})")
            covered[v] = ln

    # ৬. স্তর-ভিত্তিক নিয়ম
    flat = lambda s: re.sub(r"\s+", " ", s)
    if tier in ("B", "C"):
        if sub_entries["5.2"] or any(h[3] == "5.2" for h in I.ayah_heads):
            E.append(f"স্তর-{tier}: ৫.২ খালি থাকতে হবে (আয়াত-হেডিং/এন্ট্রি নেই)")
    if tier == "C":
        if TIER_C_SENTENCE not in flat(sub_text("5.1")):
            E.append(f"স্তর-C: ৫.১-এ নির্ধারিত বাক্য নেই: «{TIER_C_SENTENCE}»")
        if sub_entries["5.1"]:
            E.append("স্তর-C: ৫.১-এ কোনো এন্ট্রি থাকবে না")
    if tier == "B" and "5.1" in I.subs and len(sub_text("5.1").strip()) < 20:
        E.append("স্তর-B: ৫.১ প্রায় খালি")
    if tier == "A" and not (sub_entries["5.1"] or sub_entries["5.2"]):
        E.append("স্তর-A: ৫.১/৫.২-এ কমপক্ষে একটি এন্ট্রি দরকার (নইলে স্তর-C দিন)")

    # ৭. এন্ট্রি-যাচাই
    for e in I.entries:
        loc = f"লাইন {e.line} (§{e.sub.translate(TO_BN)})"
        if e.sub == "5.4":
            if not e.fields.get("সূত্র"):
                W.append(f"{loc}: সূত্র নেই")
            continue
        miss = [f for f in REQUIRED_FIELDS if not e.fields.get(f)]
        if miss:
            E.append(f"{loc}: ক্ষেত্র নেই: {', '.join(miss)}")
            continue
        if not ARABIC_CH.search(e.fields["আরবি"]):
            E.append(f"{loc}: `আরবি` ক্ষেত্রে আরবি অক্ষর নেই")
        if not re.search(r"\d", n(e.fields["সূত্র"])):
            E.append(f"{loc}: `সূত্র`-এ কোনো সংখ্যা (হাদীস নং/খণ্ড/পৃষ্ঠা) নেই")
        g = grade_of(e.fields["হুকুম"])
        if e.sub in ("5.1", "5.2"):
            if g not in GRADES_MAIN:
                E.append(f"{loc}: হুকুম «{g}» ৫.১/৫.২-এ অনুমোদিত নয় (শুধু সহীহ/হাসান); যঈফ হলে ৫.৩-এ নিন")
        elif e.sub == "5.3":
            if g not in GRADES_WARN:
                E.append(f"{loc}: হুকুম «{g}» ৫.৩-এ অনুমোদিত নয় (যঈফ/অতি যঈফ/মুনকার/মাওযূ')")
        if e.sub == "5.2" and e.ayah is None:
            E.append(f"{loc}: ৫.২-এর এন্ট্রি কোনো `#### আয়াত N`-এর নিচে নেই")

    # ৮. §৫-জুড়ে সাধারণ চেক
    s5 = I.secs["5"][0] if I.secs.get("5") else None
    if s5:
        body = "\n".join(L[s5[0]:s5[1]])
        if "[src:" in body:
            E.append("§৫-এ `[src:ID]` আছে (সরাসরি সূত্র লিখুন)")
        if re.search(r"[（(]\s*[)）]", body):
            E.append("§৫-এ খালি () আছে")
        if body.count("﴿") != body.count("﴾"):
            E.append("﴿ ও ﴾ সংখ্যায় সমান নয়")
        if re.search(r"TODO|XXX|\?\?\?|<আরবি|<বাংলা|<কিতাব", body):
            E.append("§৫-এ প্লেসহোল্ডার/TODO রয়ে গেছে")

    return _result(sid, "OK" if not E else "FAIL", tier, E, W, I)


def _result(sid, status, tier, E, W, I):
    return {
        "surah": sid, "status": status, "tier": tier, "errors": E, "warnings": W,
        "entries": len(I.entries), "ayah_headings": len(I.ayah_heads),
    }


# ───────────────────────── CLI ─────────────────────────
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--snapshot", help="§৫-বহির্ভূত অংশের হ্যাশ এই JSON-এ লিখুন/হালনাগাদ করুন")
    ap.add_argument("--baseline", help="এই JSON-এর সাথে §৫-বহির্ভূত অংশ তুলনা করুন")
    ap.add_argument("--require-migrated", action="store_true", help="tier মার্কার না থাকলে ত্রুটি")
    ap.add_argument("--strict", action="store_true", help="সতর্কতাও ত্রুটি গণ্য")
    ap.add_argument("--json", help="রিপোর্ট JSON ফাইলে লিখুন")
    args = ap.parse_args()

    root = Path(args.root)
    dir_map = load_dir_map(find_ruku_map(root, args.ruku_map))
    sids = resolve_sids(args, dir_map)

    base = json.loads(Path(args.baseline).read_text(encoding="utf-8")) if args.baseline else None
    snap = {}
    if args.snapshot and Path(args.snapshot).exists():
        snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))

    results, bad = [], 0
    for sid in sids:
        d = dir_map.get(sid)
        p = root / d / INTRO_NAME if d else None
        if not p or not p.exists():
            # ইন্ট্রো নেই (যেমন সূরা ১) — ব্যর্থতা নয়; স্কিপ
            results.append({"surah": sid, "status": "NO_INTRO", "tier": None,
                            "errors": [], "warnings": [],
                            "entries": 0, "ayah_headings": 0})
        else:
            text = p.read_text(encoding="utf-8")
            if args.snapshot:
                snap[str(sid)] = section_hashes(parse_intro(text))
            b = base.get(str(sid)) if base else None
            if base is not None and b is None:
                results.append({"surah": sid, "status": "FAIL", "tier": None,
                                "errors": ["baseline-এ এই সূরা নেই"], "warnings": [],
                                "entries": 0, "ayah_headings": 0})
            else:
                results.append(validate(sid, text, b, args.require_migrated))

    for r in results:
        failed = r["status"] == "FAIL" or (args.strict and r["warnings"])
        bad += 1 if failed else 0
        mark = {"OK": "✔", "FAIL": "✘", "NOT_MIGRATED": "…", "NO_INTRO": "∅"}[r["status"]]
        print(f"{mark} সূরা {r['surah']:>3}  {r['status']:<12} tier={r['tier'] or '-'}  "
              f"entries={r['entries']} ayah_heads={r['ayah_headings']}")
        for e in r["errors"]:
            print(f"      ERROR: {e}")
        for w in r["warnings"]:
            print(f"      warn : {w}")

    if args.snapshot:
        Path(args.snapshot).write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nস্ন্যাপশট লেখা হয়েছে: {args.snapshot} ({len(snap)} সূরা)")
    if args.json:
        Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")

    ok = sum(r["status"] == "OK" for r in results)
    nm = sum(r["status"] == "NOT_MIGRATED" for r in results)
    ni = sum(r["status"] == "NO_INTRO" for r in results)
    print(f"\nসারাংশ: OK={ok}  NOT_MIGRATED={nm}  NO_INTRO={ni}  FAIL={bad}  (মোট {len(results)})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
