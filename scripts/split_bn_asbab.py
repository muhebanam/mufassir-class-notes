# -*- coding: utf-8 -*-
"""
split_bn_asbab.py — Deterministically splits the master Shan-e-Nuzul compendium
(`শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md`) into:
  - reference/asbab_nuzul_24_114/bn_compiled/front_matter.md
  - reference/asbab_nuzul_24_114/bn_compiled/surah_024.md .. surah_114.md

Applies Unicode NFC normalization and LF (`\n`) line endings deterministically.
Use `--verify-roundtrip` to confirm exact lossless NFC/byte roundtrip back to the source.
"""

import argparse
import re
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
DEFAULT_SRC = BASE_DIR / "শানে_নুযূল_আল-জামে_আন-নূর_থেকে_আন-নাস.md"
DEFAULT_OUT_DIR = BASE_DIR / "reference" / "asbab_nuzul_24_114" / "bn_compiled"

SURAH_H2_RE = re.compile(r"^##\s+সূরা\s+.*?\((\d+)\)", re.MULTILINE)


def split_compendium(src_path: Path, out_dir: Path) -> tuple[str, list[tuple[int, Path]]]:
    if not src_path.exists():
        raise FileNotFoundError(f"Source compendium not found: {src_path}")

    raw_text = src_path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    nfc_text = unicodedata.normalize("NFC", raw_text)

    parts = re.split(r"(?m)(?=^##\s+সূরা\s+)", nfc_text)
    if len(parts) != 92:
        raise ValueError(f"Expected 92 parts (1 front_matter + 91 surahs), got {len(parts)}")

    front_matter = parts[0]
    surah_parts = parts[1:]

    out_dir.mkdir(parents=True, exist_ok=True)
    fm_path = out_dir / "front_matter.md"
    fm_path.write_text(front_matter, encoding="utf-8", newline="\n")

    written: list[tuple[int, Path]] = []
    seen_ids: set[int] = set()
    for idx, chunk in enumerate(surah_parts, start=24):
        m = SURAH_H2_RE.match(chunk)
        if not m:
            first_line = chunk.splitlines()[0] if chunk else ""
            raise ValueError(f"Missing Surah H2 heading in chunk #{idx}: {first_line!r}")
        sid = int(m.group(1))
        if sid != idx:
            raise ValueError(f"Surah sequence mismatch: expected {idx}, found {sid}")
        if sid in seen_ids:
            raise ValueError(f"Duplicate Surah ID found: {sid}")
        seen_ids.add(sid)

        out_path = out_dir / f"surah_{sid:03d}.md"
        out_path.write_text(chunk, encoding="utf-8", newline="\n")
        written.append((sid, out_path))

    if seen_ids != set(range(24, 115)):
        missing = sorted(set(range(24, 115)) - seen_ids)
        raise ValueError(f"Incomplete Surah set; missing: {missing}")

    return nfc_text, written


def verify_roundtrip(src_path: Path, out_dir: Path) -> bool:
    from assemble_bn_asbab import assemble_text

    raw_text = src_path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    expected_nfc = unicodedata.normalize("NFC", raw_text)

    reassembled = assemble_text(out_dir)
    reassembled_nfc = unicodedata.normalize("NFC", reassembled)

    if reassembled != reassembled_nfc:
        print("✗ Roundtrip check FAILED: reassembled text is not NFC normalized.")
        return False

    if reassembled.encode("utf-8") != expected_nfc.encode("utf-8"):
        exp_lines = expected_nfc.splitlines()
        got_lines = reassembled.splitlines()
        print(
            f"✗ Roundtrip check FAILED: byte mismatch "
            f"(expected {len(expected_nfc.encode('utf-8'))} bytes / {len(exp_lines)} lines, "
            f"got {len(reassembled.encode('utf-8'))} bytes / {len(got_lines)} lines)"
        )
        for i, (el, gl) in enumerate(zip(exp_lines, got_lines), 1):
            if el != gl:
                print(f"  First diff at line {i}:\n    EXP: {el[:120]!r}\n    GOT: {gl[:120]!r}")
                break
        return False

    raw_was_nfc = (raw_text == expected_nfc)
    print(
        f"✓ Roundtrip check PASSED: exact lossless UTF-8 NFC byte match "
        f"({len(reassembled.encode('utf-8')):,} bytes, {len(reassembled.splitlines()):,} lines, "
        f"91 surahs + front_matter; source raw NFC={raw_was_nfc})."
    )
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Split Bengali Shan-e-Nuzul compendium into per-surah files.")
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC, help="Path to master markdown file")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for bn_compiled")
    parser.add_argument(
        "--verify-roundtrip",
        action="store_true",
        help="Verify lossless NFC/byte roundtrip after splitting (or on existing split)",
    )
    args = parser.parse_args()

    _, written = split_compendium(args.src, args.out_dir)
    print(f"✓ Split complete: front_matter.md + {len(written)} surah files (surah_024.md..surah_114.md) -> {args.out_dir}")

    if args.verify_roundtrip:
        ok = verify_roundtrip(args.src, args.out_dir)
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
