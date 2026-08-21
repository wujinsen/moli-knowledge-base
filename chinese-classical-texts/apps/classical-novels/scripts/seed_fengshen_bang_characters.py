# -*- coding: utf-8 -*-
"""按封神榜具名条建人物薄页。不覆盖已有加厚页。不凑 365。不编情节。"""
from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CHAPTER_DIR, CHAR_DIR, DATA_DIR

BOOK = "封神演义"
BANG = DATA_DIR / "封神演义.bang.json"
OUT = CHAR_DIR / BOOK
DEPT_LABEL = {
    "qingfu": "清福",
    "bingling": "丙灵",
    "wuyue": "五岳",
    "leibu": "雷部",
    "huobu": "火部",
    "wenbu": "瘟部",
    "doumu": "斗部",
    "wudou": "五斗",
    "qunxing": "群星",
    "ershibaxiu": "二十八宿",
    "tiangang": "天罡",
    "disha": "地煞",
    "jiuyao": "九曜",
    "shuide": "水德",
    "taisui": "太岁",
    "sisheng": "四圣",
    "xuantan": "玄坛",
    "tianwang": "四大天王",
    "hengha": "哼哈",
    "doubu_pox": "痘部",
    "sanxiao": "三霄",
    "fenshui": "分水",
    "xufeng": "续封",
}
PAGE_ALIAS = {"邓氏婵玉": "邓婵玉"}
WIN_BAD = re.compile(r'[<>:"/\\|?*]')


def yaml_quote(s: str) -> str:
    if s == "":
        return '""'
    if any(c in s for c in ':#{}[]&*?|>!%@`\'') or s[0] in "-?":
        return json.dumps(s, ensure_ascii=False)
    return s


def page_id(name: str) -> str:
    name = PAGE_ALIAS.get(name, name).strip()
    return WIN_BAD.sub("·", name)


def guess_gender(name: str, title: str, note: str) -> str | None:
    blob = f"{name}{title}{note}"
    if any(x in blob for x in ("圣母", "娘娘", "姑娘", "仙姑", "元君", "元配", "妃")):
        return "女"
    if name.endswith("霄") or "婵玉" in name:
        return "女"
    return None


def load_chapters() -> dict[int, str]:
    out: dict[int, str] = {}
    for i in range(1, 101):
        raw = (CHAPTER_DIR / BOOK / f"{i:03d}.md").read_text(encoding="utf-8")
        body = re.sub(r"^---[\s\S]*?---", "", raw, count=1)
        body = re.sub(r"<[^>]+>", "", body)
        out[i] = re.sub(r"\s+", "", body)
    return out


def first_appear(name: str, chapters: dict[int, str]) -> int:
    for i in range(1, 101):
        if name and name in chapters[i]:
            return i
    return 99


def render(e: dict, appear: int) -> str:
    name = page_id(e["name"])
    raw = (e.get("name_raw") or "").strip()
    title = e.get("title") or "正神"
    note = e.get("note") or ""
    dept = e.get("dept") or ""
    dept_label = DEPT_LABEL.get(dept, dept)
    ch = int(e.get("chapter") or 99)
    parse = e.get("parse") or "ok"
    role = e.get("role") or "部属"
    gender = guess_gender(name, title, note)
    aliases: list[str] = []
    if raw and raw != name and raw != e["name"]:
        aliases.append(raw)
    if e["name"] != name:
        aliases.append(e["name"])
    weight = 45 if role == "正神" else 32
    seal = f"第{ch}回封{title}。"
    summary = seal
    lines = [
        "---",
        f"id: {yaml_quote(name)}",
        "type: character",
        f"name: {yaml_quote(name)}",
    ]
    if aliases:
        lines.append("aliases:")
        for a in dict.fromkeys(aliases):
            lines.append(f"- {yaml_quote(a)}")
    else:
        lines.append("aliases: []")
    if gender:
        lines.append(f"gender: {gender}")
    lines += [
        f"book: {BOOK}",
        "faction: 封神榜",
        f"first_appear: 第{appear}回",
        "status: 配角",
        "tags:",
        "- 封神榜",
        f"- {dept_label}",
    ]
    if parse == "ocr":
        lines.append("- 切开存疑")
    lines += [
        f"summary: {yaml_quote(summary)}",
        f"weight: {weight}",
        f"结局: {yaml_quote(seal)}",
        "---",
        "",
        "## 身份",
        "",
        f"第{ch}回封为「{title}」（{dept_label}）。本页是 **封神演义** 人物。神位见 [/fengshen/bang](/fengshen/bang)。",
        "",
        "## 主要关系",
        "",
        "榜上薄页，关系未建。不把姜子牙写成所有人的同僚。",
        "",
        "## 关键情节",
        "",
    ]
    if appear != ch:
        lines.append(f"- 第{appear}回首次点名（第{appear}回）。")
    lines.append(f"- 第{ch}回封{title}（第{ch}回）。")
    lines += [
        "",
        "## 评析",
        "",
    ]
    extra = []
    if parse == "ocr":
        extra.append("底本此条切开存疑，不从他本改名。")
    if note:
        extra.append(note.rstrip("。") + "。")
    extra.append("情节不编造。加厚待 ingest。")
    lines.append("".join(extra))
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    bang = json.loads(BANG.read_text(encoding="utf-8"))
    chapters = load_chapters()
    existing = {p.stem for p in OUT.glob("*.md")}
    seen: dict[str, dict] = {}
    skipped_exist = 0
    for e in bang.get("entries", []):
        if e.get("role") == "说明":
            continue
        name = (e.get("name") or "").strip()
        if not name:
            continue
        pid = page_id(name)
        if not pid:
            continue
        if pid in existing:
            skipped_exist += 1
            continue
        prev = seen.get(pid)
        if prev is None:
            seen[pid] = e
            continue
        # keep 正神 over 部属
        if prev.get("role") != "正神" and e.get("role") == "正神":
            seen[pid] = e

    OUT.mkdir(parents=True, exist_ok=True)
    wrote = 0
    for pid, e in seen.items():
        appear = first_appear(e["name"], chapters)
        if e.get("name") != pid:
            appear = min(appear, first_appear(pid, chapters))
        path = OUT / f"{pid}.md"
        path.write_text(render(e, appear), encoding="utf-8")
        wrote += 1
    print(f"wrote {wrote} · skipped existing mentions {skipped_exist} · unique new {len(seen)}")
    print(f"total pages now {len(list(OUT.glob('*.md')))}")


if __name__ == "__main__":
    main()
