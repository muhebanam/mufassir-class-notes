# -*- coding: utf-8 -*-
"""
assemble_bn_asbab.py — Deterministically reassembles:
  - reference/asbab_nuzul_24_114/bn_compiled/front_matter.md
  - reference/asbab_nuzul_24_114/bn_compiled/surah_024.md .. surah_114.md
in Unicode NFC normalization with LF (`\n`) line endings into:
  `শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md` (or `--out <path>`).
"""

import argparse
import sys
import unicodedata
from pathlib import Path

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_IN_DIR = BASE_DIR / "reference" / "asbab_nuzul_24_114" / "bn_compiled"
DEFAULT_OUT = BASE_DIR / "শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md"


def _normalize_part(text: str, is_last: bool) -> str:
    txt = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    if not is_last:
        # Preserve exact original boundary if already canonical
        if txt.endswith("\n\n---\n\n"):
            return txt
        stripped = txt.rstrip()
        if stripped.endswith("---"):
            return stripped + "\n\n"
        return stripped + "\n\n---\n\n"
    else:
        if txt.endswith("\n"):
            return txt
        return txt + "\n"


def assemble_text(in_dir: Path) -> str:
    fm_path = in_dir / "front_matter.md"
    if not fm_path.exists():
        raise FileNotFoundError(f"Missing front_matter.md in {in_dir}")

    parts = [_normalize_part(fm_path.read_text(encoding="utf-8"), is_last=False)]

    for sid in range(24, 115):
        s_path = in_dir / f"surah_{sid:03d}.md"
        if not s_path.exists():
            raise FileNotFoundError(f"Missing surah file: {s_path}")
        parts.append(_normalize_part(s_path.read_text(encoding="utf-8"), is_last=(sid == 114)))

    assembled = "".join(parts)
    return unicodedata.normalize("NFC", assembled)


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble bn_compiled files into master Shan-e-Nuzul compendium.")
    parser.add_argument("--in-dir", type=Path, default=DEFAULT_IN_DIR, help="Input bn_compiled directory")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output markdown file path")
    args = parser.parse_args()

    assembled = assemble_text(args.in_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(assembled, encoding="utf-8", newline="\n")

    print(
        f"✓ Assembled {args.out} ({len(assembled.encode('utf-8')):,} bytes, "
        f"{len(assembled.splitlines()):,} lines, NFC=True)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
