#!/usr/bin/env python3
"""把殆知阁四库《山海经》按十八卷切成一经一页。

底本指纹：十八卷 + 郭璞注（【】）+ 形天（不作刑天）+ 郭序。
四库提要与郭序不进 chapters。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from _common import CHAPTER_DIR, DATA_DIR, ROOT

CCT_ROOT = ROOT.parent.parent
SRC = CCT_ROOT / "raw" / "daizhige" / "子藏" / "笔记" / "山海经.txt"
BOOK = "山海经"
EDITION = "四库郭璞注本"
SOURCE = "raw/daizhige/子藏/笔记/山海经.txt"

CN_DIGIT = {
    "零": 0, "〇": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
}

JING = [
    (1, "南山经", "山经"),
    (2, "西山经", "山经"),
    (3, "北山经", "山经"),
    (4, "东山经", "山经"),
    (5, "中山经", "山经"),
    (6, "海外南经", "海外经"),
    (7, "海外西经", "海外经"),
    (8, "海外北经", "海外经"),
    (9, "海外东经", "海外经"),
    (10, "海内南经", "海内四经"),
    (11, "海内西经", "海内四经"),
    (12, "海内北经", "海内四经"),
    (13, "海内东经", "海内四经"),
    (14, "大荒东经", "大荒经"),
    (15, "大荒南经", "大荒经"),
    (16, "大荒西经", "大荒经"),
    (17, "大荒北经", "大荒经"),
    (18, "海内经", "海内经"),
]

VOL_LINE = re.compile(r"^山海经[巻卷]([一二三四五六七八九十]+)$")
FOOTER_INLINE = re.compile(r"山海经[巻卷]([一二三四五六七八九十]+)\s*$")
GUO_NOTE = re.compile(r"【([^】]*)】")
SKIP_HEAD = re.compile(r"^(钦定四库全书|晋\s*郭璞\s*撰)$")


def cn_vol(s: str) -> int:
    s = s.strip()
    if s.isdigit():
        return int(s)
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + CN_DIGIT.get(s[1:], 0)
    if s.endswith("十") and len(s) == 2:
        return CN_DIGIT[s[0]] * 10
    if "十" in s:
        a, b = s.split("十", 1)
        return CN_DIGIT[a] * 10 + (CN_DIGIT.get(b, 0) if b else 0)
    return CN_DIGIT[s]


def yaml_scalar(s: str) -> str:
    if any(c in s for c in ':#\'"\n[]{}'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def escape_with_notes(para: str) -> str:
    parts: list[str] = []
    last = 0
    for m in GUO_NOTE.finditer(para):
        parts.append(html.escape(para[last:m.start()]))
        inner = html.escape(m.group(1).strip())
        if inner:
            parts.append(f'<span class="guo-note">【{inner}】</span>')
        last = m.end()
    parts.append(html.escape(para[last:]))
    return "".join(parts)


def plain_to_html(text: str) -> str:
    blocks: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        if not buf:
            return
        para = "".join(buf).strip()
        buf.clear()
        if not para:
            return
        blocks.append(f"<p>{escape_with_notes(para)}</p>")

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        if SKIP_HEAD.match(stripped):
            continue
        if VOL_LINE.match(stripped):
            continue
        buf.append(stripped.lstrip("　"))
        flush()
    flush()
    return "\n\n".join(blocks)


def split_shanhai(text: str) -> list[tuple[int, str, str, str]]:
    """Return (number, title, bu, body)."""
    lines = text.splitlines(keepends=True)
    starts: dict[int, int] = {}
    offset = 0
    for line in lines:
        m = VOL_LINE.match(line.strip())
        if m:
            n = cn_vol(m.group(1))
            if 1 <= n <= 18 and n not in starts:
                starts[n] = offset
        offset += len(line)

    missing = [i for i in range(1, 19) if i not in starts]
    if missing:
        raise SystemExit(f"缺卷首标记：{missing}")

    out: list[tuple[int, str, str, str]] = []
    for n, title, bu in JING:
        start = starts[n]
        end = starts[n + 1] if n < 18 else len(text)
        chunk = text[start:end]
        # 丢掉卷首「山海经卷N」行
        body_lines: list[str] = []
        for ln in chunk.splitlines():
            st = ln.strip()
            if VOL_LINE.match(st):
                continue
            if SKIP_HEAD.match(st):
                continue
            if st == title:
                continue
            body_lines.append(ln)
        body = "\n".join(body_lines).strip()
        body = FOOTER_INLINE.sub("", body).strip()
        if len(body) < 80:
            raise SystemExit(f"经文过短 第{n}经 {title} ({len(body)} 字)")
        out.append((n, title, bu, body))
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


def import_shanhai(*, dry: bool = False) -> int:
    if not SRC.exists():
        raise SystemExit(f"源不存在: {SRC}")
    text = SRC.read_text(encoding="utf-8")
    jing = split_shanhai(text)
    if dry:
        for n, title, bu, body in jing:
            print(f"{n:02d} {bu:6s} {title}  {len(body)}字")
        print(f"合计 {len(jing)} 经")
        return len(jing)
    out_dir = CHAPTER_DIR / BOOK
    if out_dir.exists():
        for p in out_dir.glob("*.md"):
            p.unlink()
    for n, title, _bu, body in jing:
        write_chapter(n, title, plain_to_html(body))
    payload = {
        "book": BOOK,
        "edition": EDITION,
        "source": SOURCE,
        "count": len(jing),
        "jing": [
            {"n": n, "title": title, "bu": bu}
            for n, title, bu, _ in jing
        ],
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "shanhai.jing.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[{BOOK}/{EDITION}] 导入 {len(jing)} 经 → {out_dir}")
    return len(jing)


def main() -> None:
    dry = "--dry" in sys.argv
    import_shanhai(dry=dry)


if __name__ == "__main__":
    main()
