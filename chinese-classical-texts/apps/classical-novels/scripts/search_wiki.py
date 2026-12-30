#!/usr/bin/env python3
"""维护期 wiki 检索（Karpathy LLM Wiki 的「LLM 可 shell 调用的本地检索」）。

规模到 3000+ 页后，index.md 已不足以让维护 LLM 快速定位；本工具提供
BM25 检索（CJK 字符二元组 + ASCII 词），零三方依赖、零构建副作用。

`/query` 第一步先跑它定位候选页，再读 index.md 与具体页。

用法:
  python scripts/search_wiki.py "黛玉 葬花"
  python scripts/search_wiki.py "西门庆 放债" --book 金瓶梅 --kind topics,characters
  python scripts/search_wiki.py "芭蕉扇" --all          # 含 chapters 原文
  python scripts/search_wiki.py "冷香丸" -n 8 --json

约定:
  - 默认检索 wiki 维护层（characters/topics/locations/名物/imagery/events…）。
  - chapters 原文是只读真相源，体量大，默认不进索引；--all 显式纳入。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "src" / "content"

# wiki 维护层（LLM 拥有并维护）；chapters / annals 为只读原文，默认排除
WIKI_KINDS = [
    "characters", "topics", "locations", "medicines", "dishes",
    "costumes", "customs", "artifacts", "herbs", "imagery", "events",
    "transactions", "variants",
]
RAW_KINDS = ["chapters", "annals"]

BOOKS = ["红楼梦", "金瓶梅", "西游记", "三国演义", "三国志", "水浒传", "聊斋志异", "封神演义", "山海经", "神农本草经", "本草纲目"]

_FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.S)
_CJK = re.compile(r"[\u4e00-\u9fff]")
_ASCII = re.compile(r"[a-zA-Z0-9]+")


def tokenize(text: str) -> list[str]:
    """CJK 用字符二元组（无分词器也能召回），ASCII 用小写词。"""
    text = text.lower()
    tokens: list[str] = []
    for word in _ASCII.findall(text):
        tokens.append(word)
    cjk = _CJK.findall(text)
    if len(cjk) == 1:
        tokens.append(cjk[0])
    for i in range(len(cjk) - 1):
        tokens.append(cjk[i] + cjk[i + 1])
    return tokens


def kind_of(path: Path) -> str:
    rel = path.relative_to(CONTENT)
    return rel.parts[0] if len(rel.parts) > 1 else "_root"


def book_of(path: Path, body: str, fm_raw: str) -> str | None:
    for b in BOOKS:
        if f"{b}/" in str(path) or f"\\{b}\\" in str(path) or f"book: {b}" in fm_raw:
            return b
    name = path.name
    for b in BOOKS:
        if name.startswith(b + "."):
            return b
    return None


def iter_docs(kinds: list[str]):
    seen: set[Path] = set()
    for kind in kinds:
        base = CONTENT / kind
        if not base.exists():
            continue
        for p in base.rglob("*.md"):
            if p in seen:
                continue
            seen.add(p)
            yield p
    # 书级 index.md / log.md 位于 content 根
    for p in CONTENT.glob("*.md"):
        if p not in seen:
            yield p


def load_doc(path: Path) -> tuple[str, str]:
    raw = path.read_text(encoding="utf-8-sig", errors="ignore")
    m = _FM_RE.match(raw)
    if not m:
        return "", raw
    return m.group(1), m.group(2)


def build_index(kinds: list[str], book: str | None):
    docs = []  # (path, kind, book, tokens, length)
    df: Counter = Counter()
    for path in iter_docs(kinds):
        fm_raw, body = load_doc(path)
        b = book_of(path, body, fm_raw)
        if book and b != book:
            continue
        toks = tokenize(fm_raw + "\n" + body)
        if not toks:
            continue
        tf = Counter(toks)
        docs.append({
            "path": path,
            "kind": kind_of(path),
            "book": b,
            "tf": tf,
            "len": len(toks),
            "title": _title(fm_raw, path),
        })
        for term in tf:
            df[term] += 1
    return docs, df


def _title(fm_raw: str, path: Path) -> str:
    for key in ("name:", "title:", "id:"):
        m = re.search(rf"^{key}\s*(.+)$", fm_raw, re.M)
        if m:
            return m.group(1).strip().strip("'\"")
    return path.stem


def bm25(query: str, docs, df, k1: float = 1.5, b: float = 0.75):
    n = len(docs)
    if n == 0:
        return []
    avg_len = sum(d["len"] for d in docs) / n
    q_terms = tokenize(query)
    scored = []
    for d in docs:
        score = 0.0
        for term in q_terms:
            f = d["tf"].get(term, 0)
            if not f:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            score += idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * d["len"] / avg_len))
        if score > 0:
            scored.append((score, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored


def main() -> None:
    ap = argparse.ArgumentParser(description="维护期 wiki BM25 检索")
    ap.add_argument("query", help="检索词（空格分隔多个）")
    ap.add_argument("--book", choices=BOOKS, help="限定书目")
    ap.add_argument("--kind", help="限定类型，逗号分隔（如 topics,characters）")
    ap.add_argument("--all", action="store_true", help="纳入 chapters 原文")
    ap.add_argument("-n", "--top", type=int, default=10, help="返回条数")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    kinds = list(WIKI_KINDS) + (RAW_KINDS if args.all else [])
    if args.kind:
        want = {k.strip() for k in args.kind.split(",") if k.strip()}
        kinds = [k for k in (WIKI_KINDS + RAW_KINDS) if k in want]

    docs, df = build_index(kinds, args.book)
    results = bm25(args.query, docs, df)[: args.top]

    if args.json:
        out = [
            {
                "score": round(score, 3),
                "title": d["title"],
                "kind": d["kind"],
                "book": d["book"],
                "path": str(d["path"].relative_to(ROOT)).replace("\\", "/"),
            }
            for score, d in results
        ]
        print(json.dumps({"query": args.query, "hits": out}, ensure_ascii=False, indent=2))
        return

    if not results:
        print(f"无命中：{args.query}（索引 {len(docs)} 页，kinds={kinds}）")
        return
    print(f"=== '{args.query}' 命中 {len(results)} / 索引 {len(docs)} 页 ===")
    for score, d in results:
        rel = str(d["path"].relative_to(ROOT)).replace("\\", "/")
        book = d["book"] or "-"
        print(f"[{score:5.2f}] {book} · {d['kind']:<11} {d['title']}")
        print(f"        {rel}")


if __name__ == "__main__":
    main()
