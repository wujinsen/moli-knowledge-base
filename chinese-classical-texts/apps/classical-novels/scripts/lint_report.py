#!/usr/bin/env python3
"""/lint JSON 报告 — 供维护台 Studio 批处理 Tab 调用。

用法:
  python scripts/lint_report.py 红楼梦
  python scripts/lint_report.py 红楼梦 --json
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lint_character_density import collect_density
from lint_kb import (
    lint_broken_doc_links,
    lint_chapter_characters_unknown,
    lint_character_fields,
    lint_items_location_dup,
    lint_summary_keys,
)
from lint_modules import module_sections, module_stats
from lint_suggest import (
    SEVERITY_LABEL,
    SEVERITY_ORDER,
    build_suggestions,
    severity_of,
)

BOOK_SLUG = {
    "红楼梦": "honglou",
    "金瓶梅": "jinpingmei",
    "西游记": "xiyouji",
}

CORE_SECTIONS = [
    ("items_locations", "回目卫生 · items∩locations", "core", lint_items_location_dup),
    ("chapter_summaries", "回目 · summary 缺漏", "core", lint_summary_keys),
    ("character_fields", "人物 · 字段缺漏", "core", lint_character_fields),
    ("doc_links", "主题 · 文档内链断裂", "core", lint_broken_doc_links),
    ("unknown_characters", "回目 · 未知人物（脂评本）", "core", lint_chapter_characters_unknown),
]

MAX_ITEMS = 50


def build_report(book: str) -> dict:
    sections = []
    total = 0
    severity_totals = {s: 0 for s in SEVERITY_ORDER}
    for sid, title, group, fn in CORE_SECTIONS + module_sections(book):
        items = fn(book)
        total += len(items)
        sev = severity_of(sid)
        severity_totals[sev] += len(items)
        sections.append(
            {
                "id": sid,
                "title": title,
                "group": group,
                "severity": sev,
                "count": len(items),
                "items": items[:MAX_ITEMS],
                "truncated": max(0, len(items) - MAX_ITEMS),
            }
        )

    density = collect_density(book)
    return {
        "book": book,
        "bookSlug": BOOK_SLUG.get(book, book),
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "totalIssues": total,
        "severityTotals": severity_totals,
        "blockerCount": severity_totals["blocker"],
        # 向后兼容：passed 仍表示「零问题」；新增 blockerClear 表示无阻断级问题
        "passed": total == 0,
        "blockerClear": severity_totals["blocker"] == 0,
        "sections": sections,
        "suggestions": build_suggestions(book),
        "moduleStats": module_stats(book),
        "density": density,
    }


BOOKS = ("红楼梦", "金瓶梅", "西游记", "三国演义", "水浒传")


def main() -> None:
    parser = argparse.ArgumentParser(description="Knowledge base lint JSON report")
    parser.add_argument("book", nargs="?", default="红楼梦", help="书名或 all/三书")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    targets = list(BOOKS) if args.book in ("all", "三书", "全部") else [args.book]
    if len(targets) > 1 and not args.json:
        failed = []
        for book in targets:
            report = build_report(book)
            print(f"=== {book} lint report ===")
            print(f"totalIssues: {report['totalIssues']} passed={report['passed']}")
            bestiary = [s for s in report["sections"] if "图鉴" in s["title"]]
            for sec in bestiary:
                if sec["count"]:
                    print(f"  [{sec['title']}] {sec['count']}: {sec['items'][:3]}")
            if not report["passed"]:
                failed.append(book)
        print()
        print("ALL PASS" if not failed else f"FAIL: {', '.join(failed)}")
        sys.exit(0 if not failed else 1)

    report = build_report(targets[0])
    if args.json:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    print(f"=== {targets[0]} lint report ===")
    st = report["severityTotals"]
    print(
        f"totalIssues: {report['totalIssues']} passed={report['passed']} "
        f"| 阻断 {st['blocker']} · 建议 {st['advice']} · 可选 {st['optional']}"
    )
    ms = report.get("moduleStats") or {}
    if ms:
        parts = []
        if "items" in ms:
            parts.append(f"名物 {ms['items']['count']}")
        if "places" in ms:
            parts.append(f"建筑 {ms['places']['count']}")
        if "shi" in ms:
            parts.append(f"意象 {ms['shi']['count']}")
        print("modules: " + " · ".join(parts))
    for sev in SEVERITY_ORDER:
        secs = [s for s in report["sections"] if s.get("severity") == sev and s["count"]]
        if not secs:
            continue
        print(f"\n###### {SEVERITY_LABEL[sev]}（{sev}） ######")
        for sec in secs:
            print(f"\n--- [{sec.get('group', '?')}] {sec['title']} ({sec['count']}) ---")
            for line in sec["items"][:10]:
                print(line)
            if sec["truncated"]:
                print(f"  ... +{sec['truncated']} more")

    sug = report.get("suggestions") or {}
    if sug:
        print("\n###### 主动建议（驱动 /query 与 /dream） ######")
        print(f"孤儿人物 {sug.get('orphanCount', 0)} · 薄页 {sug.get('thinCount', 0)}")
        for q in sug.get("questions", []):
            print(f"  ? {q}")
        for g in sug.get("webGaps", []):
            print(f"  ~ {g}")

    d = report["density"]
    print(f"\n--- density: {d['totalCharacters']} chars, graph {d['graphNodes']}/{d['graphEdges']} ---")


if __name__ == "__main__":
    main()
