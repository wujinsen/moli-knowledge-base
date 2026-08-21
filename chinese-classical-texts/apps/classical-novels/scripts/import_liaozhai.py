#!/usr/bin/env python3
"""把殆知阁《聊斋志异.txt》按卷目录切成一篇一页。

底本指纹：十二卷 + 劳山道士（不作崂山）+ 康熙己未自序。
卷次近铸雪斋抄本系统，不是青柯亭十六卷。自序不进 chapters。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from _common import CHAPTER_DIR, DATA_DIR, ROOT

CCT_ROOT = ROOT.parent.parent
SRC = CCT_ROOT / "raw" / "daizhige" / "集藏" / "小说" / "聊斋志异.txt"
BOOK = "聊斋志异"
EDITION = "十二卷本"
SOURCE = "raw/daizhige/集藏/小说/聊斋志异.txt"

CN_DIGIT = {
    "零": 0, "〇": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
}
VOL_HEAD = re.compile(r"^卷([一二三四五六七八九十百]+)[　\s]+(.+)$")
DISPLAY = {
    "蛤此名寄生": "蛤",
    "寄生附": "寄生",
}


def cn_vol(s: str) -> int:
    s = s.strip()
    if s.isdigit():
        return int(s)
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + CN_DIGIT.get(s[1:], 0)
    if "十" in s:
        a, b = s.split("十", 1)
        return CN_DIGIT[a] * 10 + (CN_DIGIT.get(b, 0) if b else 0)
    return CN_DIGIT[s]


def parse_toc_titles(rest: str) -> list[str]:
    titles = rest.split()
    if len(titles) >= 2 and titles[-1] == titles[0]:
        titles = titles[:-1]
    return titles


def yaml_scalar(s: str) -> str:
    if any(c in s for c in ':#\'"\n[]{}'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def plain_to_html(text: str) -> str:
    lines = text.splitlines()
    blocks: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        if not buf:
            return
        para = "".join(buf).strip()
        if para:
            blocks.append(f"<p>{html.escape(para)}</p>")
        buf.clear()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        if stripped.startswith("　") and buf:
            flush()
        buf.append(stripped.lstrip("　"))
    flush()
    return "\n\n".join(blocks)


def find_heading(text: str, title: str, start: int) -> int:
    """下一处篇题：整行，或紧贴上篇句末（异史氏曰后粘题）。题后可带破折号。"""
    pos = start
    n = len(title)
    deco = " \t-—－─_　"

    def after_ok(idx: int) -> bool:
        j = idx + n
        while j < len(text) and text[j] in deco:
            j += 1
        return j >= len(text) or text[j] in "\n\r"

    while True:
        i = text.find(title, pos)
        if i < 0:
            return -1
        if not after_ok(i):
            pos = i + n
            continue
        line_start = text.rfind("\n", 0, i) + 1
        line_end = text.find("\n", i + n)
        if line_end < 0:
            line_end = len(text)
        line = text[line_start:line_end].strip().strip("-—－─_　")
        if line == title:
            return i
        if line.endswith(title):
            prefix = line[: -len(title)]
            if not prefix or prefix[-1] in "，,、；;。！？”’\"、 ":
                return i
        pos = i + n


def split_liaozhai(text: str) -> list[tuple[int, int, str, str]]:
    """Return (number, juan, title, body)."""
    lines = text.splitlines(keepends=True)
    volumes: list[tuple[int, int, list[str]]] = []  # juan, toc_end_index, titles
    offset = 0
    for line in lines:
        m = VOL_HEAD.match(line.strip())
        if m:
            juan = cn_vol(m.group(1))
            titles = parse_toc_titles(m.group(2))
            volumes.append((juan, offset + len(line), titles))
        offset += len(line)

    if len(volumes) != 12:
        raise SystemExit(f"期望 12 卷，实得 {len(volumes)}：{[v[0] for v in volumes]}")

    stories: list[tuple[int, str, int | None]] = []
    first_of_juan: set[int] = set()
    for juan, toc_end, titles in volumes:
        if not titles:
            raise SystemExit(f"卷{juan} 无篇目")
        first_of_juan.add(len(stories))
        for t in titles:
            stories.append((juan, t, toc_end if t == titles[0] else None))

    starts: list[int] = []
    for i, (juan, title, toc_end) in enumerate(stories):
        if i in first_of_juan:
            assert toc_end is not None
            starts.append(toc_end)
            continue
        prev = starts[-1]
        hit = find_heading(text, title, prev)
        if hit < 0:
            raise SystemExit(f"找不到篇题 {i + 1} 卷{juan}《{title}》（自 {prev}）")
        starts.append(hit)

    out: list[tuple[int, int, str, str]] = []
    for i, (juan, title, _) in enumerate(stories):
        start = starts[i]
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        chunk = text[start:end]
        if not (i in first_of_juan):
            raw = chunk.lstrip()
            if raw.startswith(title):
                raw = raw[len(title):].lstrip("-—－─_ \t")
                chunk = raw
        # 去掉下卷目录行（若被切进来）
        body_lines = []
        for ln in chunk.splitlines():
            if VOL_HEAD.match(ln.strip()):
                continue
            body_lines.append(ln)
        body = "\n".join(body_lines).strip()
        if len(body) < 20:
            raise SystemExit(f"篇身过短 {i + 1} 《{title}》 ({len(body)} 字)")
        display = DISPLAY.get(title, title)
        out.append((i + 1, juan, display, body))
    return out


def write_chapter(n: int, title: str, body_html: str) -> None:
    out_dir = CHAPTER_DIR / BOOK
    out_dir.mkdir(parents=True, exist_ok=True)
    fm = (
        "---\n"
        "type: chapter\n"
        f"book: {BOOK}\n"
        f"number: {n}\n"
        f"title: {yaml_scalar(title)}\n"
        f"edition: {EDITION}\n"
        f"source: {SOURCE}\n"
        "characters: []\n"
        "locations: []\n"
        "---\n\n"
    )
    (out_dir / f"{n:03d}.md").write_text(fm + body_html + "\n", encoding="utf-8")


def import_liaozhai(*, dry: bool = False) -> int:
    if not SRC.exists():
        raise SystemExit(f"源不存在: {SRC}")
    text = SRC.read_text(encoding="utf-8")
    tales = split_liaozhai(text)
    if dry:
        for n, juan, title, body in tales:
            print(f"{n:03d} 卷{juan:02d} {title}  {len(body)}字")
        print(f"合计 {len(tales)} 篇")
        return len(tales)
    out_dir = CHAPTER_DIR / BOOK
    if out_dir.exists():
        for p in out_dir.glob("*.md"):
            p.unlink()
    for n, juan, title, body in tales:
        write_chapter(n, title, plain_to_html(body))
    payload = {
        "book": BOOK,
        "edition": EDITION,
        "source": SOURCE,
        "count": len(tales),
        "juan_count": 12,
        "tales": [{"n": n, "juan": juan, "title": title} for n, juan, title, _ in tales],
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "liaozhai.tales.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[{BOOK}/{EDITION}] 导入 {len(tales)} 篇 → {out_dir}")
    return len(tales)


def main() -> None:
    dry = "--dry" in sys.argv
    import_liaozhai(dry=dry)


if __name__ == "__main__":
    main()
