#!/usr/bin/env python3
"""只把一本书并入现有 *_index.json，不跑全量 snapshots 下游。"""
from __future__ import annotations

import argparse
import json
import sys

from _common import DATA_DIR
from build_content_snapshots import (
    LOADERS,
    OUTPUTS,
    SLUG_BY_BOOK,
    json_safe,
)


def patch(book: str) -> None:
    slug = SLUG_BY_BOOK.get(book)
    if not slug:
        raise SystemExit(f"未知书或未进 SLUG_BY_BOOK: {book}")
    for name, out_path in OUTPUTS.items():
        if not out_path.is_file():
            print(f"  skip missing {out_path.name}")
            continue
        data = json.loads(out_path.read_text(encoding="utf-8"))
        entries = LOADERS[name](book)
        data.setdefault("books", {})[slug] = {
            "book": book,
            "slug": slug,
            "count": len(entries),
            "entries": json_safe(entries),
        }
        payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        tmp = out_path.with_suffix(out_path.suffix + ".tmp")
        tmp.write_text(payload, encoding="utf-8")
        tmp.replace(out_path)
        print(f"  {name}: {slug}={len(entries)} → {out_path.name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("book")
    args = ap.parse_args()
    patch(args.book)


if __name__ == "__main__":
    main()
