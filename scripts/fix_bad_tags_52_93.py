# -*- coding: utf-8 -*-
"""
fix_bad_tags_52_93.py
Removes/repairs malformed [src:tm-..."] tags in the 21 needs_work rukus (Surahs 52-93)
and re-audits them.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "pipeline")
from jalalayn_pipeline.audit import audit_ruku
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.sources import load_sources

proj = Project(Config(Path(".")))
ar = json.loads((Path("00_প্রজেক্ট_তথ্য") / "audit_results.json").read_text(encoding="utf-8"))["rukus"]
targets = [k for k, v in sorted(ar.items()) if v.get("status") == "needs_work" and int(k.split("_")[0]) <= 93]

for key in targets:
    sid, rid = map(int, key.split("_"))
    p = proj.ruku_md_path(sid, rid)
    caps = load_sources(proj, sid, rid)
    txt = p.read_text(encoding="utf-8")
    new_txt = re.sub(r'\[src:[^\]]*"\]', '', txt)
    # Also remove any other [src:X] not in caps
    def _clean(m):
        cid = m.group(1)
        return m.group(0) if cid in caps else ""
    new_txt = re.sub(r'\[src:([^\]\s]+)\]', _clean, new_txt)
    if new_txt != txt:
        p.write_text(new_txt, encoding="utf-8")
    res = audit_ruku(proj, sid, rid)
    print(f"{key}: {res['status']} ({res['provenance']}, errors={len(res['errors'])})")
    if res["errors"]:
        print("  ", res["errors"][:3])
