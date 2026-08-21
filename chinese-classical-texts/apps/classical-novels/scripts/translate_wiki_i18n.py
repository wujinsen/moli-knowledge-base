#!/usr/bin/env python3
"""Batch i18n for wiki content (layers B + C).

Writes:
  - frontmatter `name_i18n` / `summary_i18n` / `title_i18n` (YAML merge into existing .md)
  - sidecar bodies under `src/content-i18n/{en|ja}/{kind}/{book}/{id}.md`

Usage:
  python scripts/translate_wiki_i18n.py export --book 红楼梦 --kind characters --limit 10
  python scripts/translate_wiki_i18n.py apply --input translations.json
  python scripts/translate_wiki_i18n.py status

`export` emits JSON lines for external LLM translation; `apply` merges results back.
This script does NOT call LLM APIs — pair with your translator of choice.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "src" / "content"
I18N_ROOT = ROOT / "src" / "content-i18n"

KIND_DIRS = {
    "characters": CONTENT / "characters",
    "topics": CONTENT / "topics",
    "locations": CONTENT / "locations",
    "dishes": CONTENT / "dishes",
    "medicines": CONTENT / "medicines",
    "costumes": CONTENT / "costumes",
    "customs": CONTENT / "customs",
    "artifacts": CONTENT / "artifacts",
    "imagery": CONTENT / "imagery",
    "events": CONTENT / "events",
}

FRONT_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def split_frontmatter(text: str) -> tuple[str, str]:
    m = FRONT_RE.match(text)
    if not m:
        return "", text
    return m.group(1), text[m.end() :]


def parse_simple_yaml_block(block: str, key: str) -> str | None:
    """Extract a single-line scalar after `key:` (no nested YAML parser)."""
    for line in block.splitlines():
        if line.startswith(f"{key}:"):
            val = line.split(":", 1)[1].strip()
            if val.startswith('"') and val.endswith('"'):
                return val[1:-1]
            if val.startswith("'") and val.endswith("'"):
                return val[1:-1]
            return val or None
    return None


def iter_pages(kind: str, book: str | None = None) -> list[Path]:
    base = KIND_DIRS[kind]
    if not base.exists():
        return []
    paths = sorted(base.rglob("*.md"))
    if book:
        paths = [p for p in paths if book in p.parts]
    return paths


def export_record(path: Path, kind: str) -> dict:
    raw = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(raw)
    book = parse_simple_yaml_block(fm, "book") or ""
    entity_id = parse_simple_yaml_block(fm, "id") or path.stem
    title = parse_simple_yaml_block(fm, "title")
    name = parse_simple_yaml_block(fm, "name") or title or entity_id
    summary = parse_simple_yaml_block(fm, "summary") or ""
    return {
        "kind": kind,
        "book": book,
        "id": entity_id,
        "path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "name_zh": name,
        "summary_zh": summary,
        "body_zh": body.strip(),
        "name_en": "",
        "name_ja": "",
        "summary_en": "",
        "summary_ja": "",
        "body_en": "",
        "body_ja": "",
    }


def cmd_export(args: argparse.Namespace) -> int:
    records = []
    for kind in args.kinds:
        for path in iter_pages(kind, args.book):
            records.append(export_record(path, kind))
            if args.limit and len(records) >= args.limit:
                break
        if args.limit and len(records) >= args.limit:
            break
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "jsonl":
        with out.open("w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    else:
        out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"exported {len(records)} records → {out}")
    return 0


def yaml_i18n_block(prefix: str, en: str, ja: str) -> str:
    lines = [f"{prefix}_i18n:"]
    if en:
        lines.append(f"  en: {json.dumps(en, ensure_ascii=False)}")
    if ja:
        lines.append(f"  ja: {json.dumps(ja, ensure_ascii=False)}")
    return "\n".join(lines) + "\n"


def merge_i18n_frontmatter(fm: str, rec: dict) -> str:
    """Insert or replace name_i18n / summary_i18n / title_i18n blocks."""
    name_key = "title_i18n" if rec["kind"] in ("topics", "imagery", "events") else "name_i18n"
    blocks = []
    if rec.get("name_en") or rec.get("name_ja"):
        blocks.append(yaml_i18n_block(name_key.replace("_i18n", ""), rec.get("name_en", ""), rec.get("name_ja", "")))
    if rec.get("summary_en") or rec.get("summary_ja"):
        blocks.append(yaml_i18n_block("summary", rec.get("summary_en", ""), rec.get("summary_ja", "")))
    if not blocks:
        return fm
    # Remove existing i18n blocks (simple)
    fm = re.sub(r"(name|title|summary)_i18n:\n(?:  .+\n)*", "", fm)
    return fm.rstrip() + "\n" + "".join(blocks)


def write_sidecar(rec: dict, locale: str, body: str) -> None:
    if not body.strip():
        return
    dest = I18N_ROOT / locale / rec["kind"] / rec["book"] / f"{rec['id']}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(body.strip() + "\n", encoding="utf-8")


def cmd_apply(args: argparse.Namespace) -> int:
    inp = Path(args.input)
    if inp.suffix == ".jsonl":
        records = [json.loads(line) for line in inp.read_text(encoding="utf-8").splitlines() if line.strip()]
    else:
        records = json.loads(inp.read_text(encoding="utf-8"))
    applied = 0
    for rec in records:
        src = ROOT / rec["path"]
        if not src.exists():
            print(f"skip missing {src}", file=sys.stderr)
            continue
        raw = src.read_text(encoding="utf-8")
        fm, body = split_frontmatter(raw)
        new_fm = merge_i18n_frontmatter(fm, rec)
        src.write_text(f"---\n{new_fm}---\n{body}", encoding="utf-8")
        write_sidecar(rec, "en", rec.get("body_en", ""))
        write_sidecar(rec, "ja", rec.get("body_ja", ""))
        applied += 1
    print(f"applied {applied} records")
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    total = 0
    with_i18n = 0
    sidecar_en = 0
    sidecar_ja = 0
    for kind, base in KIND_DIRS.items():
        for path in base.rglob("*.md"):
            total += 1
            raw = path.read_text(encoding="utf-8")
            fm, _ = split_frontmatter(raw)
            if "summary_i18n:" in fm or "name_i18n:" in fm or "title_i18n:" in fm:
                with_i18n += 1
            book = parse_simple_yaml_block(fm, "book") or ""
            eid = parse_simple_yaml_block(fm, "id") or path.stem
            if (I18N_ROOT / "en" / kind / book / f"{eid}.md").exists():
                sidecar_en += 1
            if (I18N_ROOT / "ja" / kind / book / f"{eid}.md").exists():
                sidecar_ja += 1
    print(f"wiki pages: {total}")
    print(f"with frontmatter i18n: {with_i18n}")
    print(f"en body sidecars: {sidecar_en}")
    print(f"ja body sidecars: {sidecar_ja}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Wiki i18n export/apply")
    sub = p.add_subparsers(dest="cmd", required=True)

    ex = sub.add_parser("export")
    ex.add_argument("--book", help="Filter by book folder name, e.g. 红楼梦")
    ex.add_argument("--kind", dest="kinds", action="append", default=["characters"])
    ex.add_argument("--limit", type=int, default=0)
    ex.add_argument("--output", default="i18n-export.json")
    ex.add_argument("--format", choices=["json", "jsonl"], default="json")
    ex.set_defaults(func=cmd_export)

    ap = sub.add_parser("apply")
    ap.add_argument("--input", required=True)
    ap.set_defaults(func=cmd_apply)

    st = sub.add_parser("status")
    st.set_defaults(func=cmd_status)

    return args.func(args) if (args := p.parse_args()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
