#!/usr/bin/env python3
"""/prefill — 背景概念预扫（借鉴 AutoSci `/prefill`）。

目的：ingest 之前先铺底层「通用概念」，避免每回反复为官职、节令、亲属
称谓、度量衡、宗教/内丹术语等创建重复实体页。本脚本只**报告候选**——
扫描 chapters 原文里高频出现、但尚无 wiki 页承载的概念词，按域分组，
供维护者按 /prefill 规范沉淀到 topics/<书>/ 并打 `foundation` 标签。

只报告、不写文件（与 /lint 同哲学）。

用法:
  python scripts/prefill_scan.py 红楼梦
  python scripts/prefill_scan.py 金瓶梅 --min 5 --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CHAPTER_DIR, CONTENT, BOOKS, parse_frontmatter  # noqa: E402

# 通用概念词表（按域）。命中即视为「应进 foundation 层」的候选锚词。
# 不求穷尽，给 /prefill 一个起点；维护者可在 topics 里扩展。
CONCEPT_LEXICON: dict[str, list[str]] = {
    "官职": [
        "员外郎", "知府", "知县", "巡按", "御史", "提刑", "千户", "百户",
        "节度使", "都督", "尚书", "侍郎", "学士", "翰林", "通判", "推官",
        "守备", "参将", "把总", "太监", "内相", "钦差",
    ],
    "节令礼俗": [
        "元宵", "端午", "中秋", "重阳", "除夕", "清明", "七夕", "腊八",
        "生辰", "寿诞", "满月", "周岁", "祭祖", "守岁", "踏青",
    ],
    "亲属称谓": [
        "嫡出", "庶出", "宗法", "正室", "侧室", "继室", "妯娌", "连襟",
        "外甥", "内侄", "干亲", "义子", "过继",
    ],
    "度量银钱": [
        "两银子", "纹银", "雪花银", "锭", "贯", "吊钱", "制钱",
        "石米", "斗", "升", "匹", "端", "庄田", "地租",
    ],
    "宗教术语": [
        "斋醮", "水陆", "道场", "打醮", "诵经", "受戒", "舍利", "禅杖",
        "金丹", "内丹", "婴儿", "姹女", "铅汞", "三尸", "元神", "心猿", "意马",
    ],
    "制度司法": [
        "科举", "乡试", "会试", "殿试", "捐官", "丁忧", "公文", "状词",
        "招供", "刑名", "问拟", "枷号", "发配", "充军",
        "刺配", "刺字", "配军", "杀威棒", "金印", "海捕", "脊杖", "牢城",
    ],
}


def existing_page_terms(book: str) -> set[str]:
    """已有页面的 id/name/aliases/title/tags，避免把已建概念当缺口。"""
    terms: set[str] = set()
    base = CONTENT
    for kind in ("topics", "customs", "medicines", "characters", "locations"):
        d = base / kind / book
        if not d.exists():
            continue
        for p in d.glob("*.md"):
            fm, _ = parse_frontmatter(p)
            for key in ("id", "name", "title"):
                v = fm.get(key)
                if isinstance(v, str):
                    terms.add(v)
            for key in ("aliases", "tags"):
                v = fm.get(key) or []
                if isinstance(v, list):
                    terms.update(x for x in v if isinstance(x, str))
            terms.add(p.stem)
    return terms


def chapter_text(book: str) -> str:
    base = CHAPTER_DIR / book
    if not base.exists():
        return ""
    chunks = []
    for p in base.rglob("*.md"):
        chunks.append(p.read_text(encoding="utf-8-sig", errors="ignore"))
    return "\n".join(chunks)


def scan(book: str, min_freq: int) -> dict:
    text = chapter_text(book)
    have = existing_page_terms(book)
    groups: dict[str, list[dict]] = {}
    for domain, terms in CONCEPT_LEXICON.items():
        hits = []
        for term in terms:
            freq = len(re.findall(re.escape(term), text))
            if freq >= min_freq and term not in have:
                hits.append({"term": term, "freq": freq, "has_page": False})
        hits.sort(key=lambda x: x["freq"], reverse=True)
        if hits:
            groups[domain] = hits
    total = sum(len(v) for v in groups.values())
    return {"book": book, "minFreq": min_freq, "candidates": total, "groups": groups}


def main() -> None:
    ap = argparse.ArgumentParser(description="/prefill 背景概念预扫（只报告）")
    ap.add_argument("book", nargs="?", default="红楼梦")
    ap.add_argument("--min", type=int, default=3, help="最小出现次数阈值")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    targets = BOOKS if args.book in ("all", "三书", "全部") else [args.book]
    reports = [scan(b, args.min) for b in targets]

    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0],
                         ensure_ascii=False, indent=2))
        return

    for rep in reports:
        print(f"\n=== {rep['book']} · /prefill 候选 {rep['candidates']} 条"
              f"（freq≥{rep['minFreq']}，已建页已剔除） ===")
        if not rep["groups"]:
            print("  无候选：foundation 层已较完整，或阈值过高。")
            continue
        for domain, hits in rep["groups"].items():
            preview = "  ".join(f"{h['term']}×{h['freq']}" for h in hits[:8])
            more = f"  …+{len(hits) - 8}" if len(hits) > 8 else ""
            print(f"  [{domain}] {preview}{more}")
        print("  建议：高频项沉淀到 topics/<书>/，frontmatter 加 tags:[foundation]，")
        print("        ingest 时人物/回目页链过去，勿逐回新建重复概念页。")


if __name__ == "__main__":
    main()
