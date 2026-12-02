# -*- coding: utf-8 -*-
"""প্রোভেন্যান্স-ফিক্সার: ট্যাগ-যোগ, অমীমাংসিত উদ্ধৃতি-কনভার্সন, NUMBER মার্কার।

ধাপগুলো (audit.py-র হুবহু নিয়মে পুনঃগণনা করে):
  --convert  : কর্পাসে অমেলা «...»/﴿...﴾ ব্লক → "..." (উপস্থাপিত-বর্ণনা রীতি)
  --tags     : প্রতি সেকশনে মিলিত ক্যাপচারের [src:ID] ট্যাগ বসানো (ব্যর্থ উদ্ধৃতি থাকলে বাদ)
  --numbers  : কর্পাসে নেই এমন সূত্র-সংখ্যার পরে 'যাচাইসাপেক্ষ' বসানো
সাবধানতা: --tags প্রোভেন্যান্স sealed করে → তার আগে উদ্ধৃতি পরিষ্কার হতে হবে।

উদাহরণ:
  python scripts/provenance_fixer.py --from-surah 24 --to-surah 114 --convert --tags --numbers
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from jalalayn_pipeline.arabic import skeleton, to_en
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.sources import load_sources, capture_text
from jalalayn_pipeline.validate import QUOTE_RES, NUM_PATTERNS, UNVERIFIED, _fragments

SEC_QUOTE = (0, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
SEC_NUMBER = (0, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15)
# ট্যাগ বসবে এই সেকশনগুলোতে (সারণি/গ্রন্থপঞ্জি বাদ)
SEC_TAG = (0, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15)


def corpus_numbers(caps: dict, ayat: list[int]) -> set:
    """audit.py-র মতো source_numbers পুনঃগণনা।"""
    nums: set = set()
    for c in caps.values():
        t = capture_text(c)
        nums.update(re.findall(r"\d+", to_en(t)))
        for fld in (c.get("page_id"), c.get("internal_page"), c.get("book_id"),
                    c.get("page"), c.get("volume"), c.get("hadith_number"),
                    c.get("fatwa_id"), c.get("topic_id")):
            if fld is not None:
                nums.update(re.findall(r"\d+", to_en(str(fld))))
    nums |= {str(a) for a in ayat}
    return nums


SEC_RE = re.compile(r"(?m)^##\s+([০-৯0-9]+)\.\s")


def spans(md: str) -> dict[int, tuple[int, int]]:
    """সেকশন-নম্বর → (হেডিং-শেষ, সেকশন-শেষ); strip নেই — অফসেট হুবহু।"""
    ms = list(SEC_RE.finditer(md))
    out = {}
    for i, m in enumerate(ms):
        n = int(to_en(m.group(1)))
        end = ms[i + 1].start() if i + 1 < len(ms) else len(md)
        out[n] = (m.end(), end)
    return out


def quote_fails(body: str, joined: str, qjoin: str) -> list[tuple[int, int]]:
    """ব্যর্থ উদ্ধৃতি-ব্লকের (start, end) তালিকা।"""
    out = []
    for rx in QUOTE_RES:
        for m in rx.finditer(body):
            bad = False
            for frag in _fragments(m.group(1)):
                sk = skeleton(frag)
                if len(sk) >= 6 and sk not in joined and sk not in qjoin:
                    bad = True
                    break
            if bad:
                out.append((m.start(), m.end(), m.group(0)))
    return out


def convert_quotes(proj: Project, sid: int, rid: int) -> int:
    path = proj.ruku_md_path(sid, rid)
    md = path.read_text(encoding="utf-8")
    caps = load_sources(proj, sid, rid)
    joined = "|".join(skeleton(capture_text(c)) for c in caps.values())
    a0, a1 = proj.ruku_range(sid, rid)
    qjoin = "|".join(skeleton(proj.quran.verse(sid, a)) for a in range(a0, a1 + 1))
    edits = []
    for n, (a, b) in spans(md).items():
        if n not in SEC_QUOTE:
            continue
        body = md[a:b]
        for s, e, _blk in quote_fails(body, joined, qjoin):
            edits.append((a + s, a + e))
    if not edits:
        return 0
    for s, e in sorted(set(edits), reverse=True):
        blk = md[s:e]
        conv = (blk.replace("«", '"').replace("»", '"')
                .replace("﴿", '"').replace("﴾", '"')
                .replace("\u201c", '"').replace("\u201d", '"'))
        md = md[:s] + conv + md[e:]
    path.write_text(md, encoding="utf-8")
    return len(set(edits))


def _section_offset(md: str, n: int) -> int | None:
    pat = re.compile(r"(?m)^##\s+([০-৯0-9]+)\.\s")
    bn = str(n).translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))
    for m in pat.finditer(md):
        g = m.group(1)
        if g == str(n) or g == bn:
            return m.end()
    return None


def matching_caps(frag_sk: str, caps: dict) -> list[str]:
    """ফ্র্যাগমেন্ট-কঙ্কাল ধারণকারী ক্যাপচার-আইডি; সুনির্দিষ্ট (প্রতি-আয়াত) আগে।"""
    hits = []
    for cid, c in caps.items():
        if frag_sk in skeleton(capture_text(c)):
            hits.append(cid)
    hits.sort(key=lambda cid: (cid.startswith("tm-qurtubi-s"), cid))
    return hits


def add_tags(proj: Project, sid: int, rid: int) -> int:
    path = proj.ruku_md_path(sid, rid)
    md = path.read_text(encoding="utf-8")
    if re.search(r"\[src:", md):
        return 0  # ট্যাগ আছে — আলাদা করে ধরা হয়নি
    caps = load_sources(proj, sid, rid)
    a0, a1 = proj.ruku_range(sid, rid)
    ayat = list(range(a0, a1 + 1))
    qjoin = "|".join(skeleton(proj.quran.verse(sid, a)) for a in ayat)
    inserts = []
    for n, (a, b) in spans(md).items():
        if n not in SEC_TAG:
            continue
        body = md[a:b]
        used = set()
        for rx in QUOTE_RES:
            for m in rx.finditer(body):
                frag_sk = None
                for frag in _fragments(m.group(1)):
                    sk = skeleton(frag)
                    if len(sk) >= 6 and sk not in qjoin:
                        frag_sk = sk
                        break
                if frag_sk is None:
                    continue
                cm = re.search(r"[»﴾”]", body[m.end():m.end() + 2])
                pos = a + m.end() + (cm.end() if cm else 0)
                for cid in matching_caps(frag_sk, caps):
                    if cid not in used:
                        used.add(cid)
                        inserts.append((pos, f"[src:{cid}]"))
                        break
        # সেকশন-ক্যানোনিকাল ফলব্যাক: সেকশনের মূল উৎস ট্যাগ (§৫ কাসীর, §৬ নুযূল, §৭/§৮ কুরতুবী)
        if not used:
            canon = []
            if n == 5:
                canon = [f"tm-katheer-{sid}:{a0}"]
            elif n == 6:
                canon = [f"tm-nuzool-{sid}:{a}" for a in ayat if f"tm-nuzool-{sid}:{a}" in caps]
            elif n in (7, 8):
                canon = [f"tm-qurtubi-s{sid}"]
            for cid in canon:
                if cid in caps:
                    inserts.append((a, f"[src:{cid}]"))
                    break
    if not inserts:
        return 0
    for pos, tag in sorted(set(inserts), key=lambda t: (-t[0], t[1])):
        md = md[:pos] + tag + md[pos:]
    path.write_text(md, encoding="utf-8")
    return len(set(inserts))


def fix_numbers(proj: Project, sid: int, rid: int) -> int:
    path = proj.ruku_md_path(sid, rid)
    md = path.read_text(encoding="utf-8")
    caps = load_sources(proj, sid, rid)
    a0, a1 = proj.ruku_range(sid, rid)
    nums = corpus_numbers(caps, list(range(a0, a1 + 1)))
    edits = []
    for n, (a, b) in spans(md).items():
        if n not in SEC_NUMBER:
            continue
        ten = to_en(md[a:b])
        for rx in NUM_PATTERNS:
            for m in rx.finditer(ten):
                ctx = ten[max(0, m.start() - 70):m.end() + 70]
                if UNVERIFIED in ctx:
                    continue
                bad = [g for g in m.groups() if g and g not in nums]
                if bad:
                    edits.append(a + m.end())
    if not edits:
        return 0
    for pos in sorted(set(edits), reverse=True):
        md = md[:pos] + " " + UNVERIFIED + md[pos:]
    path.write_text(md, encoding="utf-8")
    return len(set(edits))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--from-surah", type=int)
    ap.add_argument("--to-surah", type=int)
    ap.add_argument("--ruku", type=int, default=None)
    ap.add_argument("--convert", action="store_true")
    ap.add_argument("--tags", action="store_true")
    ap.add_argument("--numbers", action="store_true")
    args = ap.parse_args()

    proj = Project(Config(base_dir=str(ROOT)))
    if args.surah:
        sids = [args.surah]
    elif args.from_surah:
        sids = list(range(args.from_surah, (args.to_surah or args.from_surah) + 1))
    else:
        raise SystemExit("--surah / --from-surah দিন")

    for sid in sids:
        rids = [args.ruku] if args.ruku else list(range(1, len(proj.surah(sid).rukus) + 1))
        for rid in rids:
            acts = []
            if args.convert:
                k = convert_quotes(proj, sid, rid)
                if k:
                    acts.append(f"converted={k}")
            if args.tags:
                k = add_tags(proj, sid, rid)
                if k:
                    acts.append(f"tags={k}")
            if args.numbers:
                k = fix_numbers(proj, sid, rid)
                if k:
                    acts.append(f"numbers={k}")
            if acts:
                print("সূরা %d রুকু %d: %s" % (sid, rid, ", ".join(acts)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
