#!/usr/bin/env python3
"""三国演义图鉴「喜好」：去掉性格/计策/地望误填；性格被 likes[0] 带偏的一并改回。

用法:
  python scripts/prune_sanguo_likes.py [--dry-run]
"""
from __future__ import annotations

import argparse
import re

from _common import CHAR_DIR, parse_frontmatter
from _item_wiki import filter_sanguo_like_ids

BOOK = "三国演义"
CHAR = CHAR_DIR / BOOK

# 种子曾把 likes[0] 写成性格。这些不是性情。
TRAIT_FIX = {
    "关羽": "义",
    "张飞": "刚猛",
    "曹操": "雄猜",
    "孙权": "能断",
    "周瑜": "量狭",
    "吕布": "反复",
    "董卓": "专横",
    "袁绍": "寡断",
    "黄忠": "骁勇",
    "鲁肃": "宽厚",
    "郭嘉": "通达",
}

LIST_RE = re.compile(r"^喜好:\n(?:- .+\n)*", re.M)


def dump_list(items: list[str]) -> str:
    if not items:
        return ""
    return "喜好:\n" + "".join(f"- {x}\n" for x in items)


def patch_text(raw: str, *, trait: str | None, likes: list[str]) -> str:
    m = re.match(r"^(---\s*\n)(.*?\n)(---\s*\n?)(.*)$", raw, re.S)
    if not m:
        raise SystemExit("no frontmatter")
    head, fm, mid, body = m.group(1), m.group(2), m.group(3), m.group(4)
    if LIST_RE.search(fm):
        fm = LIST_RE.sub(dump_list(likes), fm, count=1)
    elif likes:
        if re.search(r"^性格:", fm, re.M):
            fm = re.sub(r"^(性格: .+)\n", r"\1\n" + dump_list(likes), fm, count=1, flags=re.M)
        else:
            fm = dump_list(likes) + fm
    if trait:
        fm = re.sub(r"^性格: .+$", f"性格: {trait}", fm, count=1, flags=re.M)
    fm = re.sub(r"\n{3,}", "\n\n", fm)
    return head + fm + mid + body


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    n = 0
    for path in sorted(CHAR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        fm, _body = parse_frontmatter(path)
        old_likes = list(fm.get("喜好") or [])
        new_likes = filter_sanguo_like_ids(old_likes)
        cid = fm.get("id") or path.stem
        old_trait = fm.get("性格")
        new_trait = TRAIT_FIX.get(cid)
        if old_likes == new_likes and (not new_trait or new_trait == old_trait):
            continue
        n += 1
        print(
            f"  {cid}: 性格 {old_trait}→{new_trait or old_trait}  "
            f"喜好 {old_likes} → {new_likes or '（删）'}"
        )
        if args.dry_run:
            continue
        path.write_text(
            patch_text(raw, trait=new_trait, likes=new_likes),
            encoding="utf-8",
        )
    print(f"{'dry-run' if args.dry_run else 'updated'} {n}")


if __name__ == "__main__":
    main()
