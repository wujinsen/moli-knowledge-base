#!/usr/bin/env python3
"""生成 variants/三国演义/*.md — 嘉靖壬午本 ↔ 毛评本对勘锚点。

回目几乎回回不同（240 则单句 vs 120 回对偶）；另标几处删润/措辞，不把毛本倒灌嘉靖。
"""
from __future__ import annotations

import json
from pathlib import Path

from _common import CONTENT, parse_frontmatter

VARIANTS_DIR = CONTENT / "variants" / "三国演义"
CHAPTERS = CONTENT / "chapters" / "三国演义"
EDITION_A = "嘉靖壬午本"
EDITION_B = "毛评本"
TOPIC = "嘉靖本与毛评本"


def yaml_quote(s: str) -> str:
    if not s:
        return '""'
    if any(c in s for c in ':"\'\n#'):
        return json.dumps(s, ensure_ascii=False)
    return s


def write_variant(
    vid: str,
    chapter: int,
    category: str,
    summary: str,
    *,
    text_a: str | None = None,
    text_b: str | None = None,
    note: str | None = None,
    topic_id: str | None = TOPIC,
    tags: list[str] | None = None,
) -> None:
    lines = [
        "---",
        f"id: {vid}",
        "type: variant",
        "book: 三国演义",
        f"chapter: {chapter}",
        f"category: {category}",
        f"edition_a: {EDITION_A}",
        f"edition_b: {EDITION_B}",
    ]
    if text_a is not None:
        lines.append(f"text_a: {yaml_quote(text_a)}")
    if text_b is not None:
        lines.append(f"text_b: {yaml_quote(text_b)}")
    if note:
        lines.append(f"note: {yaml_quote(note)}")
    if topic_id:
        lines.append(f"topic_id: {topic_id}")
    lines.append(f"tags: {tags or []}")
    lines.append(f"summary: {yaml_quote(summary)}")
    lines.append("---")
    lines.append("")
    (VARIANTS_DIR / f"{vid}.md").write_text("\n".join(lines), encoding="utf-8")


def scan_title_diffs() -> list[tuple[int, str, str]]:
    rows: list[tuple[int, str, str]] = []
    for n in range(1, 121):
        a_path = CHAPTERS / "嘉靖壬午本" / f"{n:03d}.md"
        b_path = CHAPTERS / f"{n:03d}.md"
        if not a_path.exists() or not b_path.exists():
            continue
        fa, _ = parse_frontmatter(a_path)
        fb, _ = parse_frontmatter(b_path)
        ta = (fa.get("title") or "").strip()
        tb = (fb.get("title") or "").strip()
        if ta and tb and ta != tb:
            rows.append((n, ta, tb))
    return rows


CURATED = [
    dict(
        vid="sgy-v-c-001",
        chapter=1,
        category="删润",
        summary="卷首：嘉靖无《临江仙》，毛本以杨慎词开篇。",
        text_a="（卷首无词，则文直入「后汉桓帝崩，灵帝即位」）",
        text_b="滚滚长江东逝水，浪花淘尽英雄。……——调寄《临江仙》",
        note="毛评本系统标志。嘉靖壬午本无此词，不得用毛本开篇覆盖嘉靖。",
        tags=["卷首", "临江仙"],
    ),
    dict(
        vid="sgy-v-c-002",
        chapter=1,
        category="措辞",
        summary="张飞表字：嘉靖作益德，毛本作翼德。",
        text_a="某姓张，名飞，字益德。",
        text_b="某姓张名飞，字翼德。",
        note="嘉靖、志传多作益德；毛本改翼德后成为通行写法。",
        tags=["张飞", "用字"],
    ),
    dict(
        vid="sgy-v-c-003",
        chapter=1,
        category="删润",
        summary="曹操出场：嘉靖有长赞（好英雄、齐桓晋文），毛本缩为外貌三句。",
        text_a="为首闪出一个好英雄，身长七尺，细眼长髯。胆量过人，机谋出众，笑齐桓、晋文无匡扶之才，论赵高、王莽少纵横之策。用兵仿佛孙、吴，胸内熟谙韬略。",
        text_b="为首闪出一将，身长七尺，细眼长髯，官拜骑都尉，沛国谯郡人也，姓曹名操字孟德。",
        note="章培恒等已指出此处毛本削弱嘉靖对曹操的赞辞，属拥刘贬曹加码，不是罗本原貌。",
        tags=["曹操", "拥刘贬曹"],
    ),
    dict(
        vid="sgy-v-c-004",
        chapter=1,
        category="删润",
        summary="灾异对策：嘉靖全录杨赐、蔡邕对；毛本压成蔡邕数句。",
        text_a="召光禄大夫杨赐等诣金商门……赐对曰：臣闻《春秋》讖曰……议郎蔡邕亦对，其略曰：臣伏思诸异，皆亡国之怪也。",
        text_b="帝下诏问群臣以灾异之由，议郎蔡邕上疏，以为蜺堕鸡化，乃妇寺干政之所致，言颇切直。",
        note="嘉靖多留奏疏与论赞；毛本删繁就简。",
        tags=["论赞", "奏疏"],
    ),
    dict(
        vid="sgy-v-c-005",
        chapter=120,
        category="删润",
        summary="全书收束：毛本回扣「合久必分，分久必合」；嘉靖无此句，径入古风。",
        text_a="自此三国归于晋帝司马炎，为一统之基矣。后人有古风一篇，叹曰：",
        text_b="自此三国归于晋帝司马炎，为一统之基矣。此所谓「天下大势，合久必分，分久必合」者也。",
        note="毛本首回「分久必合，合久必分」与末回对锁，是评改结构，非嘉靖原有。",
        tags=["结构", "古风"],
    ),
]


def main() -> None:
    VARIANTS_DIR.mkdir(parents=True, exist_ok=True)
    for old in VARIANTS_DIR.glob("sgy-v-*.md"):
        old.unlink()

    titles = scan_title_diffs()
    for n, ta, tb in titles:
        write_variant(
            f"sgy-v-t-{n:03d}",
            n,
            "回目",
            f"第{n}回则目/回目：嘉靖两则 vs 毛评对偶。",
            text_a=ta,
            text_b=tb,
            note="嘉靖 240 则单句则目；毛评合并为 120 回对偶回目。对勘按毛评回数：第 N 回 = 则 2N−1 + 则 2N。",
            tags=["回目", "则目"],
        )

    for row in CURATED:
        write_variant(**row)

    print(f"seed_sanguo_compare: {len(titles)} 回目 + {len(CURATED)} 删润/措辞 → {VARIANTS_DIR}")


if __name__ == "__main__":
    main()
