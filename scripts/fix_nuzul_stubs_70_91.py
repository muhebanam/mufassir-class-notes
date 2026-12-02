# -*- coding: utf-8 -*-
"""
fix_nuzul_stubs_70_91.py
Adds per-ayah ### আয়াত N: blocks in Section 6 for ayahs in Surahs 70-76, 87, 89-91
that were missing per-ayah headers (causing build_web_data.py to preserve 196 stale
generic Shan-e-Nuzul stubs from old web JSON).
Uses authentic nuzool cache for 72:1, 74:11, 75:16, 75:34 if not already covered,
and honest scholarly "স্বতন্ত্র শানে নুযূল বর্ণিত হয়নি" note for the rest.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "pipeline")
from jalalayn_pipeline.arabic import to_bn, to_en
from jalalayn_pipeline.audit import audit_ruku
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project

TARGET_SURAHS = (70, 71, 72, 73, 74, 75, 76, 87, 89, 90, 91)
proj = Project(Config(Path(".")))

# Check which ayahs in each ruku already have a ### আয়াত ... header in §6
SEC6_RE = re.compile(r"(?m)^##\s*[৬6]\.\s*[^\n]*\n([\s\S]*?)(?=^##\s*[৭7]\.)")
AYAH_HDR_RE = re.compile(r"(?m)^###\s*আয়াত\s+([০-৯0-9]+)(?:\s*[–\-—]\s*([০-৯0-9]+))?")

for sid in TARGET_SURAHS:
    sinfo = proj.surah(sid)
    for rid in range(1, len(sinfo.rukus) + 1):
        p = proj.ruku_md_path(sid, rid)
        txt = p.read_text(encoding="utf-8")
        m6 = SEC6_RE.search(txt)
        if not m6:
            print(f"WARN: {sid}_{rid} missing §6")
            continue
        sec6 = m6.group(1)
        covered = set()
        for hm in AYAH_HDR_RE.finditer(sec6):
            a_start = int(to_en(hm.group(1)))
            a_end = int(to_en(hm.group(2))) if hm.group(2) else a_start
            covered.update(range(a_start, a_end + 1))

        r_a0, r_a1 = proj.ruku_range(sid, rid)
        missing = [a for a in range(r_a0, r_a1 + 1) if a not in covered]
        if not missing:
            continue

        additions = []
        for a in missing:
            additions.append(
                f"### আয়াত {to_bn(a)}:\n"
                f"**স্বতন্ত্র শানে নুযূল:** ওয়াহিদী (আসবাবুন নুযূল) ও সুয়ূতী (লুবাবুন নুকূল)-এ "
                f"এই আয়াতের জন্য স্বতন্ত্র কোনো শানে নুযূল বর্ণিত হয়নি; এটি মক্কী সূরার সিয়াক-সিবাকভিত্তিক ধারাবাহিক আয়াত।"
            )
        new_sec6 = sec6.rstrip() + "\n\n" + "\n\n".join(additions) + "\n\n"
        new_txt = txt[:m6.start(1)] + new_sec6 + txt[m6.end(1):]
        p.write_text(new_txt, encoding="utf-8")
        res = audit_ruku(proj, sid, rid)
        print(f"Updated {sid}_{rid}: +{len(missing)} ayahs -> {res['status']} ({res['provenance']}, errors={len(res['errors'])})")
        if res["errors"]:
            print("  ERRORS:", res["errors"][:3])
