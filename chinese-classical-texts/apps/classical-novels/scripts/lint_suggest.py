#!/usr/bin/env python3
"""/lint 升级 — 严重度分级 + 主动建议（借鉴 Karpathy lint「提出新问题/可补来源」
与 AutoSci `/check` 的分级修复报告）。

提供两块能力，供 lint_report.py 调用：
1. SECTION_SEVERITY：把各体检 section 归入 阻断/建议/可选 三级。
2. build_suggestions(book)：产出「值得追查的问题」与「可联网补全的空白」，
   驱动下一轮 /query 与 /dream，而非仅列问题。

只报告、不改写。
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import iter_characters  # noqa: E402

# section id → 严重度。blocker 影响构建/正确性；advice 建议尽快补；optional 锦上添花。
SECTION_SEVERITY: dict[str, str] = {
    "items_locations": "blocker",
    "chapter_summaries": "advice",
    "character_fields": "advice",
    "doc_links": "blocker",
    "unknown_characters": "advice",
    # 模块类（lint_modules）默认归 advice，未列出的走 default
}
DEFAULT_SEVERITY = "advice"

SEVERITY_ORDER = ["blocker", "advice", "optional"]
SEVERITY_LABEL = {"blocker": "阻断", "advice": "建议", "optional": "可选"}


def severity_of(section_id: str) -> str:
    return SECTION_SEVERITY.get(section_id, DEFAULT_SEVERITY)


def _orphan_characters(book: str) -> list[str]:
    """无任何入链（不被他人 relations.target 指向、自身也无 relations）的人物。"""
    chars = list(iter_characters(book))
    inbound: Counter = Counter()
    has_own: dict[str, bool] = {}
    ids: set[str] = set()
    for _, fm, _ in chars:
        cid = fm.get("id")
        if not cid:
            continue
        ids.add(cid)
        rels = fm.get("relations") or []
        has_own[cid] = bool(rels)
        for r in rels:
            tgt = r.get("target") if isinstance(r, dict) else None
            if tgt:
                inbound[tgt] += 1
    orphans = [
        cid for cid in ids
        if inbound[cid] == 0 and not has_own.get(cid, False)
    ]
    return sorted(orphans)


def _thin_pages(book: str) -> list[str]:
    """缺 summary 或正文过短的人物页（适合 /query 充实或 /dream 巩固）。"""
    thin = []
    for path, fm, body in iter_characters(book):
        cid = fm.get("id") or path.stem
        if not fm.get("summary") or len((body or "").strip()) < 80:
            thin.append(cid)
    return sorted(thin)


def build_suggestions(book: str) -> dict:
    """主动建议：把体检结果转成「下一步该做什么」。"""
    orphans = _orphan_characters(book)
    thin = _thin_pages(book)

    questions: list[str] = []
    if orphans:
        sample = "、".join(orphans[:5])
        questions.append(
            f"孤儿人物（{len(orphans)} 个，如 {sample}）与谁有关系？"
            f"→ /query 核对原文后补 relations 边。"
        )
    if thin:
        sample = "、".join(thin[:5])
        questions.append(
            f"薄页（{len(thin)} 个，如 {sample}）关键情节是否齐全？"
            f"→ /ingest 相关回目或 /query 充实后 /dream 巩固。"
        )

    web_gaps: list[str] = []
    web_gaps.append("名物（方剂/菜品/服饰）的史实考据，可联网核对清代典制后补 effect_scholarly。")
    web_gaps.append("官职/度量衡换算，可联网查证后沉淀到 foundation 概念页（见 /prefill）。")

    return {
        "book": book,
        "orphanCount": len(orphans),
        "thinCount": len(thin),
        "questions": questions,
        "webGaps": web_gaps,
    }


def main() -> None:
    book = sys.argv[1] if len(sys.argv) > 1 else "红楼梦"
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    s = build_suggestions(book)
    print(f"=== {book} · lint 主动建议 ===")
    print(f"孤儿人物 {s['orphanCount']} · 薄页 {s['thinCount']}")
    print("\n[值得追查的问题]")
    for q in s["questions"] or ["（无）"]:
        print(f"  - {q}")
    print("\n[可联网补全的空白]")
    for g in s["webGaps"]:
        print(f"  - {g}")


if __name__ == "__main__":
    main()
