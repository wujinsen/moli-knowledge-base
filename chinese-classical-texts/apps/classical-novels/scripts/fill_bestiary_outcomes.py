#!/usr/bin/env python3
"""给缺 结局 的他书人物写入图鉴结局。

不覆盖已有 结局。不编造未写的死。
结局 = 存殁 / 最后去处 / 最后出场。
三国：从 arc 结局节点写入。
西游：四条手补。
金瓶：末条关键情节；无生死去处词则标「后文不再出场」。
不改正文。三国志纪传图鉴不写演义式结局。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CHAR_DIR

FM_RE = re.compile(r"^(---\s*\n.*?\n)---\s*\n", re.S)
PLOT_START = re.compile(r"^第\s*(\d+)\s*回\s*[:：]\s*")
PLOT_RANGE = re.compile(r"^第\s*(\d+)\s*[–—-]\s*(\d+)\s*回\s*[:：]\s*")
TRAIL_CH = re.compile(r"[（(]第\s*(\d+)\s*回[）)]\s*[。.]?\s*$")
TRAIL_RANGE = re.compile(r"[（(]第\s*(\d+)\s*[–—-]\s*(\d+)\s*回[）)]\s*[。.]?\s*$")
WIKI_LINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")

# 勿用「和／收／放／归」——配角情节里太常见。
STRONG = (
    "死",
    "逝",
    "亡",
    "殁",
    "卒",
    "夭",
    "出家",
    "为僧",
    "为尼",
    "剃度",
    "嫁",
    "改嫁",
    "成婚",
    "流放",
    "伏法",
    "自尽",
    "自缢",
    "成佛",
    "圆寂",
    "贬",
    "发配",
    "病故",
    "而亡",
    "而死",
    "被逐",
    "被撵",
    "被卖",
    "后文",
    "凌迟",
    "斩",
    "缢",
    "溺",
    "坐化",
    "遇害",
    "被擒",
    "被杀",
    "吞金",
    "自刎",
    "度脱",
    "削发",
)

XYOU = {
    "乌巢禅师": "授唐僧《多心经》后本人不再出场；途中经文屡被提及（第19回）",
    "寇栋": "父还阳后一家叩头认罪（第97回）",
    "熊山君": "双叉岭食二从者，天晓散去；后文不再出场（第13回）",
    "特处士": "天晓与熊山君称谢而去；后文不再出场（第13回）",
}


def tidy_wiki(text: str) -> str:
    text = WIKI_LINK.sub(r"\1", text)
    text = text.replace("**", "")
    text = re.sub(r"（\s*）", "", text)
    text = re.sub(r"\(\s*\)", "", text)
    return re.sub(r"\s+", " ", text).strip()


def cap(s: str, n: int = 80) -> str:
    m = re.search(r"（第\d+(?:–\d+)?回）$", s)
    suffix = m.group(0) if m else ""
    core = s[: m.start()] if m else s
    if len(core) > n:
        core = core[: n - 1] + "…"
    return core + suffix


def has_strong(text: str) -> bool:
    return any(k in text for k in STRONG)


def last_plot_outcome(body: str) -> str | None:
    m = re.search(r"##\s*关键情节\s*\n([\s\S]*?)(?=\n##\s|\Z)", body)
    if not m:
        return None
    bullets: list[str] = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if line.startswith("- "):
            bullets.append(line[2:].strip())
    if not bullets:
        return None
    text = tidy_wiki(bullets[-1])
    ch = None
    ch_end = None
    rm = PLOT_RANGE.search(text)
    sm = PLOT_START.search(text)
    if rm:
        ch, ch_end = int(rm.group(1)), int(rm.group(2))
        text = PLOT_RANGE.sub("", text).strip()
    elif sm:
        ch = int(sm.group(1))
        text = PLOT_START.sub("", text).strip()
    tr = TRAIL_RANGE.search(text)
    tm = TRAIL_CH.search(text)
    if tr:
        if ch is None:
            ch, ch_end = int(tr.group(1)), int(tr.group(2))
        text = TRAIL_RANGE.sub("", text).strip()
    elif tm:
        if ch is None:
            ch = int(tm.group(1))
        text = TRAIL_CH.sub("", text).strip()
    text = re.sub(r"（\s*）", "", text).strip(" ：:，,。")
    if not text:
        return None
    if ch and not has_strong(text):
        text = text.rstrip("。") + "；后文不再出场"
    if ch:
        if ch_end and ch_end != ch:
            text = f"{text}（第{ch}–{ch_end}回）"
        else:
            text = f"{text}（第{ch}回）"
    return cap(text)


def from_arc(arc: list) -> str | None:
    if not arc:
        return None
    for node in reversed(arc):
        if node.get("stage") != "结局":
            continue
        title = (node.get("title") or "").strip()
        note = (node.get("note") or "").strip()
        ch = node.get("chapter")
        if title and note:
            s = f"{title}。{note}" if title not in note else note
        else:
            s = note or title
        s = tidy_wiki(s).rstrip("。")
        if not s:
            continue
        if ch is not None:
            s = f"{s}（第{int(ch)}回）"
        return cap(s, 96)
    return None


def outcome_yaml_line(outcome: str) -> str:
    return yaml.safe_dump(
        {"结局": outcome},
        allow_unicode=True,
        width=200,
        default_flow_style=False,
        sort_keys=False,
    ).strip()


def insert_outcome(text: str, outcome: str) -> str | None:
    m = FM_RE.match(text)
    if not m:
        return None
    fm = m.group(1)
    if re.search(r"^结局:", fm, re.M):
        return None
    line = outcome_yaml_line(outcome)
    new_fm = fm.rstrip() + "\n" + line + "\n"
    return new_fm + "---\n" + text[m.end() :]


def fill_book(book: str, resolve) -> tuple[int, int]:
    n = 0
    skipped = 0
    root = CHAR_DIR / book
    for path in sorted(root.glob("*.md")):
        raw = path.read_text(encoding="utf-8-sig")
        m = FM_RE.match(raw)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        cid = fm.get("id") or path.stem
        if (fm.get("结局") or "").strip():
            skipped += 1
            continue
        body = raw[m.end() :]
        oc = resolve(cid, fm, body)
        if not oc:
            print(f"  SKIP {cid}: no outcome")
            continue
        updated = insert_outcome(raw, oc)
        if not updated:
            print(f"  SKIP {cid}: insert failed")
            continue
        path.write_text(updated, encoding="utf-8")
        n += 1
        print(f"  {cid}: {oc}")
    return n, skipped


def resolve_sanguo(cid: str, fm: dict, body: str) -> str | None:
    return from_arc(fm.get("arc") or [])


def resolve_xiyou(cid: str, fm: dict, body: str) -> str | None:
    return XYOU.get(cid)


def resolve_jpm(cid: str, fm: dict, body: str) -> str | None:
    return last_plot_outcome(body)


def main() -> None:
    jobs = (
        ("三国演义", resolve_sanguo),
        ("西游记", resolve_xiyou),
        ("金瓶梅", resolve_jpm),
    )
    for book, fn in jobs:
        print(f"== {book}")
        wrote, skipped = fill_book(book, fn)
        print(f"wrote {wrote} · already had 结局 {skipped}")


if __name__ == "__main__":
    main()
