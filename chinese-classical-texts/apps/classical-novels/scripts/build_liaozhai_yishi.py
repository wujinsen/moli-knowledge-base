#!/usr/bin/env python3
"""从 chapters/聊斋志异 抽出篇末「异史氏曰」。不改正文。"""
from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CHAPTER_DIR, DATA_DIR

BOOK = "聊斋志异"
MARKER = "异史氏曰"
TALES = DATA_DIR / "liaozhai.tales.json"
OUT = DATA_DIR / "liaozhai.yishi.json"
CHAP = CHAPTER_DIR / BOOK


def strip_html(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    s = (
        s.replace("&quot;", '"')
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("\u3000", "")
        .replace("\r", "")
    )
    return s.strip()


def split_fm(text: str) -> str:
    m = re.match(r"^---\s*\n.*?\n---\s*\n?(.*)$", text, re.S)
    return m.group(1) if m else text


def extract_yishi(body: str) -> list[str]:
    plain = strip_html(body)
    starts = [m.start() for m in re.finditer(MARKER, plain)]
    out: list[str] = []
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(plain)
        raw = plain[start + len(MARKER) : end]
        raw = re.sub(r"^[：:\s]*[“\"「『]?", "", raw)
        raw = re.sub(r"[”\"」』]\s*$", "", raw.strip())
        raw = re.sub(r"\s+", "", raw)
        if raw:
            out.append(raw)
    return out


def excerpt(text: str, n: int = 80) -> str:
    return text if len(text) <= n else text[:n]


def main() -> None:
    catalog = json.loads(TALES.read_text(encoding="utf-8"))
    tales = {int(t["n"]): t for t in catalog["tales"]}
    rows = []
    missing: list[int] = []
    multi = 0
    for n in range(1, catalog["count"] + 1):
        path = CHAP / f"{n:03d}.md"
        body = split_fm(path.read_text(encoding="utf-8"))
        texts = extract_yishi(body)
        if not texts:
            missing.append(n)
            continue
        if len(texts) > 1:
            multi += 1
        tale = tales[n]
        joined = "\n".join(texts)
        rows.append(
            {
                "n": n,
                "juan": tale["juan"],
                "title": tale["title"],
                "excerpt": excerpt(texts[0]),
                "text": joined,
            }
        )
    payload = {
        "work": "聊斋志异",
        "edition": "十二卷本",
        "source": "chapters/聊斋志异 · 篇末「异史氏曰」",
        "note": "蒲松龄篇末议论。不是陈寿评曰，不是毛评。无曰者不补撰。不改正文。",
        "count": len(rows),
        "tale_count": catalog["count"],
        "without_count": len(missing),
        "multi_count": multi,
        "yishi": rows,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"yishi {len(rows)} / {catalog['count']} 篇 · 无曰 {len(missing)} · 一篇多曰 {multi} → {OUT.name}")


if __name__ == "__main__":
    main()
