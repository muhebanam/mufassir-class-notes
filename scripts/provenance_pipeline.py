# -*- coding: utf-8 -*-
"""প্রোভেন্যান্স-পাইপলাইন ড্রাইভার: verify → convert → tags → numbers → audit (পরিসর অনুযায়ী)।

উদাহরণ:
  python scripts/provenance_pipeline.py --from-surah 26 --to-surah 114 --skip 27,40,44,46
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections import Counter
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
from jalalayn_pipeline import audit as auditmod


def run_script(name: str, *args: str) -> int:
    cmd = [sys.executable, str(ROOT / "scripts" / name), *args]
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=str(ROOT), env=env)
    if r.returncode != 0:
        print(f"  !! {name} exit {r.returncode}: {r.stdout[-400:]} {r.stderr[-400:]}", flush=True)
    return r.returncode


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-surah", type=int, required=True)
    ap.add_argument("--to-surah", type=int)
    ap.add_argument("--skip", default="")
    ap.add_argument("--only-verify", action="store_true")
    args = ap.parse_args()

    sids = list(range(args.from_surah, (args.to_surah or args.from_surah) + 1))
    skip = {int(x) for x in args.skip.split(",") if x.strip()}
    proj = Project(Config(base_dir=str(ROOT)))
    tally = Counter()

    for sid in sids:
        if sid in skip:
            continue
        print(f"=== সূরা {sid} ===", flush=True)
        run_script("turath_verify_quotes.py", "--surah", str(sid), "--ingest", "--write-md", "--workers", "4")
        if not args.only_verify:
            run_script("provenance_fixer.py", "--surah", str(sid), "--convert")
            run_script("provenance_fixer.py", "--surah", str(sid), "--tags")
            run_script("provenance_fixer.py", "--surah", str(sid), "--numbers")
            run_script("quran_ref_fixer.py", "--surah", str(sid))
        for rid in range(1, len(proj.surah(sid).rukus) + 1):
            r = auditmod.audit_ruku(proj, sid, rid)
            tally[r["status"]] += 1
            print(f"  {sid}_{rid}: {r['status']} errors={len(r['errors'])}", flush=True)
            for e in r["errors"][:3]:
                print("    E:", e[:120], flush=True)

    print("\nTALLY:", dict(tally), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
