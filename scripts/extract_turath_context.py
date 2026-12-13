"""Convert a Turath MCP get_context JSON response file into clean verbatim Markdown pages."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path


def extract_json_to_md(json_path: Path, out_md_path: Path) -> tuple[int, int, int]:
    raw_text = json_path.read_text(encoding="utf-8")
    data = json.loads(raw_text)
    full_text = data.get("text", "")
    segments = data.get("segments", [])

    blocks: list[str] = []
    first_page = -1
    last_page = -1

    if segments:
        for seg in segments:
            loc = seg.get("location", {})
            internal_page = loc.get("internalPage")
            printed_page = loc.get("printedPage")
            volume = loc.get("volume", "")
            start = seg.get("start", 0)
            end = seg.get("end", len(full_text))
            seg_text = html.unescape(full_text[start:end]).strip()
            if first_page == -1 and internal_page is not None:
                first_page = int(internal_page)
            if internal_page is not None:
                last_page = int(internal_page)
            vol_prefix = f"{volume}/ " if volume else ""
            header = f"### صفحة {vol_prefix}{printed_page} [id={internal_page}]"
            blocks.append(f"{header}\n{seg_text}")
    else:
        loc = data.get("location", {})
        internal_page = loc.get("internalPage")
        printed_page = loc.get("printedPage")
        volume = loc.get("volume", "")
        first_page = int(internal_page) if internal_page is not None else -1
        last_page = first_page
        vol_prefix = f"{volume}/ " if volume else ""
        header = f"### صفحة {vol_prefix}{printed_page} [id={internal_page}]"
        blocks.append(f"{header}\n{html.unescape(full_text).strip()}")

    chunk = "\n\n".join(blocks) + "\n\n"
    out_md_path.parent.mkdir(parents=True, exist_ok=True)
    with out_md_path.open("a", encoding="utf-8") as fh:
        fh.write(chunk)

    return len(segments) or 1, first_page, last_page


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python extract_turath_context.py <input_json> <output_md>")
        sys.exit(1)
    cnt, fp, lp = extract_json_to_md(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"Appended {cnt} pages (internalPage {fp}..{lp}) -> {sys.argv[2]}")
