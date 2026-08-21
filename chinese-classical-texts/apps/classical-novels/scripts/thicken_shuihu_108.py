#!/usr/bin/env python3
"""把水浒石碣 108 将中的种子薄页加厚到结构薄页。

不改正文 chapters。不覆盖已有厚页（宋江/卢俊义/吴用/林冲/鲁智深/武松/杨志/李逵）。
星宿、绰号以百二十回全传第71回石碣为准。金批品第不写入身份。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from _common import CONTENT, DATA_DIR, parse_frontmatter

BOOK = "水浒传"
CHAR = CONTENT / "characters" / BOOK
CHAP = CONTENT / "chapters" / BOOK
SKIP = {"宋江", "卢俊义", "吴用", "林冲", "鲁智深", "武松", "杨志", "李逵", "史进", "花荣", "秦明", "柴进", "戴宗"}
STAR_RE = re.compile(r"^(?:天|地).{1,2}星$")
HTML_RE = re.compile(r"<[^>]+>")
FM_RE = re.compile(r"^---\s*\n.*?\n---\s*\n?", re.S)
# 全传第36回是揭阳岭李俊；没遮拦出场在第37回回目。
FIRST_APPEAR_FIX = {"穆弘": 37}

# 石碣「天威双鞭呼延灼」缺「星」字；不当成天威双星。
SPECIAL_STONE = {"呼延灼": ("天威星", "双鞭")}
# 通行异文进 aliases，正名用石碣用字。
NICK_VARIANTS: dict[str, list[str]] = {
    "张顺": ["浪里白条"],
    "石秀": ["拼命三郎"],
    "项充": ["八臂哪吒"],
    "童威": ["出洞蛟"],
    "朱贵": ["旱地忽律"],
    "王定六": ["活闪婆"],
    "彭玘": ["彭圯"],
}


def dump_list(items: list[str]) -> str:
    if not items:
        return " []"
    return "\n" + "\n".join(f"- {x}" for x in items)


def dump_rels(rels: list[dict]) -> str:
    if not rels:
        return " []"
    lines: list[str] = []
    for r in rels:
        lines.append(f"- target: {r['target']}")
        lines.append(f"  type: {r['type']}")
        if r.get("role"):
            lines.append(f"  role: {r['role']}")
    return "\n" + "\n".join(lines)


def emit_fm(data: dict) -> str:
    al = dump_list(list(data.get("aliases") or []))
    tags = dump_list(list(data.get("tags") or []))
    rels = dump_rels(list(data.get("relations") or []))
    return f"""---
id: {data["id"]}
type: character
name: {data["name"]}
aliases:{al}
gender: {data.get("gender") or "男"}
book: 水浒传
faction: {data["faction"]}
first_appear: {data["first_appear"]}
status: {data.get("status") or "配角"}
tags:{tags}
relations:{rels}
summary: {data.get("summary") or ""}
weight: {data.get("weight") or 40}
---
"""


def known_names() -> list[str]:
    names = [p.stem for p in CHAR.glob("*.md")]
    return sorted(names, key=lambda n: (-len(n), n))


def split_block(block: str) -> list[str]:
    return [x.strip("。．. ") for x in block.strip("、").split("、") if x.strip() and not x.startswith("石碣")]


def parse_item(part: str, names: list[str]) -> tuple[str, str, str] | None:
    mm = re.match(r"((?:天|地)[\u4e00-\u9fff]{1,2}星?)(.+)", part)
    if not mm:
        return None
    star, rest = mm.group(1), mm.group(2)
    if not star.endswith("星"):
        star += "星"
    name = None
    nick = ""
    for n in names:
        if rest.endswith(n):
            name = n
            nick = rest[: -len(n)]
            break
    if not name:
        return None
    if name in SPECIAL_STONE:
        return (*SPECIAL_STONE[name], name)
    return star, nick, name


def load_stone() -> list[tuple[int, str, str, str]]:
    t = (CHAP / "071.md").read_text(encoding="utf-8")
    m = re.search(r"石碣前面书梁山泊天罡星三十六员：(.+?)石碣背面书地煞星七十二员：、(.+?)当时何道士", t)
    if not m:
        raise SystemExit("cannot parse 第71回石碣")
    names = known_names()
    front = [parse_item(x, names) for x in split_block(m.group(1))]
    back = [parse_item(x, names) for x in split_block(m.group(2))]
    if any(x is None for x in front + back):
        bad = [x for x in split_block(m.group(1)) + split_block(m.group(2)) if parse_item(x, names) is None]
        raise SystemExit(f"unparsed stone items: {bad}")
    roster = [(i + 1, *row) for i, row in enumerate(front) if row]
    roster += [(i + 37, *row) for i, row in enumerate(back) if row]
    if len(roster) != 108:
        raise SystemExit(f"stone parsed {len(roster)}, want 108")
    return roster


def chapter_title(n: int) -> str:
    raw = (CHAP / f"{n:03d}.md").read_text(encoding="utf-8")
    m = re.search(r"^title:\s*(.+)$", raw, re.M)
    return m.group(1).strip() if m else ""


def chapter_plain(n: int) -> str:
    path = CHAP / f"{n:03d}.md"
    raw = path.read_text(encoding="utf-8")
    body = FM_RE.sub("", raw)
    text = html.unescape(HTML_RE.sub("", body))
    return re.sub(r"\s+", "", text)


def skip_opening_verse(text: str) -> int:
    """跳过回首诗/词。有的回接上回，开头没有「话说」。"""
    if text.startswith("诗曰") or text.startswith("《"):
        hs = text.find("话说")
        if 0 <= hs <= 420:
            return hs
        for marker in ("当时", "却说", "只见", "且说", "次日"):
            j = text.find(marker)
            if j >= 20:
                return j
    return 0


def in_poem(text: str, idx: int) -> bool:
    window = text[max(0, idx - 200) : idx]
    return ("诗曰" in window) or ("有诗为证" in window)


def find_hits(text: str, needle: str, start: int) -> list[int]:
    out: list[int] = []
    i = start
    while True:
        j = text.find(needle, i)
        if j < 0:
            break
        out.append(j)
        i = j + len(needle)
    return out


def tidy_excerpt(s: str) -> str:
    s = s.strip("\"'“”‘’「」『』，、；:： ")
    if s.startswith("”") or s.startswith("“"):
        s = s[1:]
    if s and s[-1] not in "。！？":
        s += "。"
    return s


def slice_around(text: str, idx: int, needle: str, max_len: int = 44) -> str:
    left = idx
    for i in range(idx - 1, max(-1, idx - 40), -1):
        if text[i] in "。！？；":
            left = i + 1
            break
        left = i
    right = idx + len(needle)
    for i in range(right, min(len(text), right + 40)):
        if text[i] in "。！？；":
            right = i
            break
        right = i + 1
    s = text[left:right]
    if len(s) > max_len:
        s = text[max(0, idx - 8) : idx + len(needle) + 18]
    return s


def hit_score(text: str, idx: int, s: str) -> int:
    ctx = text[idx : idx + 48]
    score = 0
    for w in ("绰号", "人呼", "唤做", "人称为", "人皆称", "人都"):
        if w in ctx:
            score += 3
    if "怎见" in s:
        score -= 2
    return score


def looks_like_verse(s: str) -> bool:
    core = s.rstrip("。")
    if "，" in core:
        a, b = core.split("，", 1)
        if len(a) in (7, 8) and len(b) in (7, 8):
            return True
    return False


def excerpt(text: str, name: str, nick: str, aliases: list[str], max_len: int = 44) -> str | None:
    start = skip_opening_verse(text)
    needles = [name]
    if len(name) == 2:
        needles.append(f"姓{name[0]}名{name[1]}")
    for n in [nick, *aliases]:
        if n and n not in needles and not STAR_RE.match(n):
            needles.append(n)
    cands: list[tuple[int, int, str]] = []
    for needle in needles:
        for idx in find_hits(text, needle, start):
            if in_poem(text, idx):
                continue
            rest = text[idx + len(needle) : idx + len(needle) + 4]
            if needle == "大刀" and rest.startswith("闻达"):
                continue
            s = slice_around(text, idx, needle, max_len)
            if looks_like_verse(s):
                continue
            bonus = 2 if needle.startswith("姓") else 0
            cands.append((hit_score(text, idx, s) + bonus, idx, s))
    if not cands:
        return None
    cands.sort(key=lambda x: (-x[0], x[1]))
    return tidy_excerpt(cands[0][2])


def first_chapter(first_appear: str) -> int:
    m = re.search(r"(\d+)", str(first_appear or ""))
    if not m:
        raise SystemExit(f"bad first_appear: {first_appear}")
    return int(m.group(1))


def load_chain_nodes() -> dict[str, list[dict]]:
    path = DATA_DIR / "水浒传.chain.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, list[dict]] = {}
    for p in data.get("paths") or []:
        cid = p.get("character")
        if cid and cid not in SKIP:
            out[cid] = p.get("nodes") or []
    return out


def merge_aliases(old: list[str], nick: str, name: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for a in [nick, *NICK_VARIANTS.get(name, []), *old]:
        if not a or a == name or STAR_RE.match(a) or a in seen:
            continue
        seen.add(a)
        out.append(a)
    return out


def merge_tags(old: list[str], faction: str, seat: int, star: str, nick: str, name: str) -> list[str]:
    seat_tag = f"座次-{seat:02d}"
    variant_set = set(NICK_VARIANTS.get(name, []))
    keep: list[str] = []
    for t in old:
        if t in {faction, seat_tag, star, nick} or STAR_RE.match(t) or t in variant_set:
            continue
        keep.append(t)
    return [faction, seat_tag, star, *keep, nick]


def rel_lines(rels: list[dict]) -> list[str]:
    if not rels:
        return ["- （页上暂无 `relations`。）"]
    lines = []
    for r in rels:
        role = r.get("role")
        if role:
            lines.append(f"- [[{r['target']}]]：{r['type']}（{role}）。")
        else:
            lines.append(f"- [[{r['target']}]]：{r['type']}。")
    return lines


def build_body(
    *,
    name: str,
    nick: str,
    star: str,
    seat: int,
    faction: str,
    summary: str,
    first_n: int,
    rels: list[dict],
    excerpt_s: str | None,
    chain_nodes: list[dict],
) -> str:
    band = "天罡" if seat <= 36 else "地煞"
    ident = f"{nick}{name}，石碣{star}，座次第{seat}（第71回）。{summary}".rstrip("。") + "。"
    debut = excerpt_s or "正文首次见名。"
    plots = [f"- 第{first_n}回：{debut}"]
    for node in chain_nodes:
        ch = int(node["chapter"])
        if ch == first_n:
            continue
        title = node.get("title") or ""
        note = (node.get("note") or "").rstrip("。")
        extra = f"{title}。{note}。" if note else f"{title}。"
        plots.append(f"- 第{ch}回：{extra}")
    plots.append(f"- 第71回：石碣天文，{star}{nick}，{band}座次第{seat}。")
    seed_was = "原 S1 种子" if faction == "天罡" else "原地煞种子"
    return f"""## 身份

本页是 **水浒传** 人物（百二十回全传），不是金瓶梅人物页。

{ident}

## 主要关系

{chr(10).join(rel_lines(rels))}

## 关键情节

{chr(10).join(plots)}

## 评析

结构薄页（{seed_was}）。星宿、座次、绰号据第71回石碣；首次情节据登场回原文摘句，不编造未核回目。金批品第不写入身份。
"""


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rewrite already thickened 108 pages")
    args = ap.parse_args()

    roster = load_stone()
    chain = load_chain_nodes()
    report: list[str] = []
    n_write = 0
    n_skip = 0
    miss_ex: list[str] = []
    for seat, star, nick, name in roster:
        path = CHAR / f"{name}.md"
        data, body = parse_frontmatter(path)
        raw = path.read_text(encoding="utf-8")
        if name in SKIP or re.search(r"^arc:", raw, re.M):
            n_skip += 1
            continue
        if not args.force and "首次登场" not in body and "种子页" not in body:
            n_skip += 1
            report.append(f"skip-not-thin {seat:03d} {name}")
            continue
        if name in FIRST_APPEAR_FIX:
            data["first_appear"] = f"第{FIRST_APPEAR_FIX[name]}回"
        first_n = first_chapter(data.get("first_appear"))
        aliases = merge_aliases(list(data.get("aliases") or []), nick, name)
        faction = data.get("faction") or ("天罡" if seat <= 36 else "地煞")
        tags = merge_tags(list(data.get("tags") or []), faction, seat, star, nick, name)
        data["aliases"] = aliases
        data["tags"] = tags
        data["faction"] = faction
        ex = excerpt(chapter_plain(first_n), name, nick, aliases)
        if not ex:
            title = chapter_title(first_n)
            if name in title or nick in title:
                ex = f"回目「{title}」。"
        if not ex:
            miss_ex.append(f"{seat:03d} {name} ch{first_n}")
        new_body = build_body(
            name=name,
            nick=nick,
            star=star,
            seat=seat,
            faction=data.get("faction") or "",
            summary=str(data.get("summary") or "").rstrip("。"),
            first_n=first_n,
            rels=list(data.get("relations") or []),
            excerpt_s=ex,
            chain_nodes=chain.get(name) or [],
        )
        path.write_text(emit_fm(data) + new_body, encoding="utf-8")
        n_write += 1
        report.append(f"ok {seat:03d} {star} {nick}{name} ch{first_n} excerpt={ex or '—'}")

    out = CONTENT.parent.parent / "scripts" / "_tmp_108_thicken.txt"
    # scripts/ lives next to src/
    out = Path(__file__).resolve().parent / "_tmp_108_thicken.txt"
    text = (
        f"wrote {n_write} skipped {n_skip} miss_excerpt {len(miss_ex)}\n"
        + ("MISS:\n" + "\n".join(miss_ex) + "\n" if miss_ex else "")
        + "\n".join(report)
    )
    out.write_text(text, encoding="utf-8")
    print(f"wrote {n_write} skipped {n_skip} miss_excerpt {len(miss_ex)} → {out.name}")


if __name__ == "__main__":
    main()
