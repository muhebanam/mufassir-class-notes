# -*- coding: utf-8 -*-
"""QURAN_REF ফিক্সার: ﴿...﴾+S:A রেফ যাচাই → সঠিক আয়াত-রেফ সংশোধন অথবা প্যারাফ্রেজ-কনভার্সন।

নিয়ম (validate.check_quran_refs-এর হুবহু বিপরীত):
  - প্রতিটি fragment (validate._fragments নিয়মে) skeleton ⊆ verse_skeleton(S:A) না হলে:
      ১. প্রতিটি fragment কোন কোন আয়াতে আছে → সব fragment ধারণকারী আয়াতে রেফ সংশোধন
         (একই সূরার আয়াতকে অগ্রাধিকার)
      ২. না পেলে ঐ ব্লক ﴿...﴾ → "..." (উপস্থাপিত-বর্ণনা)
"""
from __future__ import annotations

import argparse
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
from jalalayn_pipeline.validate import _fragments

QREF_RE = re.compile(r"﴿([^﴾]+)﴾[^\n]{0,60}?(\d+)\s*:\s*(\d+)")
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def spans(md: str) -> dict[int, tuple[int, int]]:
    ms = list(re.finditer(r"(?m)^##\s+([০-৯0-9]+)\.\s", md))
    out = {}
    for i, m in enumerate(ms):
        n = int(to_en(m.group(1)))
        end = ms[i + 1].start() if i + 1 < len(ms) else len(md)
        out[n] = (m.end(), end)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--from-surah", type=int)
    ap.add_argument("--to-surah", type=int)
    args = ap.parse_args()

    proj = Project(Config(base_dir=str(ROOT)))
    q = proj.quran

    # fragment-skeleton → আয়াত-তালিকা সূচি একবার তৈরি
    frag_index: dict[str, set] = {}
    for s in range(1, 115):
        try:
            n = q.ayah_count(s)
        except Exception:
            continue
        for a in range(1, n + 1):
            try:
                sk = q.verse_skeleton(s, a)
            except Exception:
                continue
            frag_index.setdefault(sk, set()).add((s, a))

    def find_ayat(frag: str) -> set:
        sk = skeleton(frag)
        out = set()
        if len(sk) < 6:
            return out
        for vsk, lst in frag_index.items():
            if sk in vsk:
                out.update(lst)
        return out

    sids = [args.surah] if args.surah else list(range(args.from_surah or 24, (args.to_surah or (args.from_surah or 24)) + 1))

    total_fixed = total_conv = 0
    for sid in sids:
        for rid in range(1, len(proj.surah(sid).rukus) + 1):
            path = proj.ruku_md_path(sid, rid)
            md = path.read_text(encoding="utf-8")
            # (position, kind, payload) সংগ্রহ; পরে পিছনে-সামনে প্রয়োগ
            edits = []
            seen_blocks = set()
            for n, (a, b) in spans(md).items():
                body = md[a:b]
                for m in QREF_RE.finditer(to_en(body)):
                    s, ay = int(m.group(2)), int(m.group(3))
                    blk_key = a + m.start()
                    if blk_key in seen_blocks:
                        continue
                    seen_blocks.add(blk_key)
                    ok = False
                    if q.has(s, ay):
                        vsk = q.verse_skeleton(s, ay)
                        ok = all(skeleton(f) in vsk
                                 for f in _fragments(m.group(1))
                                 if len(skeleton(f)) >= 6)
                    if ok:
                        continue
                    # ১. সঠিক আয়াত: প্রতিটি fragment-এর আয়াত-সেটের ছেদ
                    frags = [f for f in _fragments(m.group(1)) if len(skeleton(f)) >= 6]
                    common = None
                    for f in frags:
                        st = find_ayat(f)
                        common = st if common is None else (common & st)
                        if common is not None and not common:
                            break
                    new_ref = None
                    if common:
                        pref = [c for c in common if c[0] == sid]
                        pick = min(pref) if pref else min(common)
                        new_ref = f"{pick[0]}:{pick[1]}"
                    if new_ref:
                        old_txt = body[m.start(2):m.end(3)]
                        is_bn = any(ch in "০১২৩৪৫৬৭৮৯" for ch in old_txt)
                        ay_str = str(new_ref.split(":")[1])
                        if is_bn:
                            ay_str = ay_str.translate(BN)
                        new_txt = old_txt[:old_txt.rfind(":") + 1] + ay_str
                        edits.append((a + m.start(2), a + m.end(3), "ref", new_txt))
                    else:
                        # ২. ব্লক ﴿...﴾ → "..."
                        edits.append((a + m.start(), a + m.start() + 1, "conv", '"'))
                        edits.append((a + m.end() - 1, a + m.end(), "conv", '"'))
            if not edits:
                continue
            edits.sort(key=lambda t: -t[0])
            for s1, s2, kind, val in edits:
                if kind == "ref":
                    md = md[:s1] + val + md[s2:]
                else:
                    md = md[:s1] + val + md[s2:]
            path.write_text(md, encoding="utf-8")
            nf = sum(1 for e in edits if e[2] == "ref") // 1
            nc = sum(1 for e in edits if e[2] == "conv") // 2
            total_fixed += nf
            total_conv += nc
            print("সূরা %d রুকু %d: ref_fixed=%d converted=%d" % (sid, rid, nf, nc), flush=True)

    print(f"\nTOTAL: ref_fixed={total_fixed} converted={total_conv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
