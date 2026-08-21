"""Build 三国志 relation graph from 本传 roster + 演义边过滤。

不扫描 characters/三国志/（不复制人物页）。节点 = sanguozhi.json by_character。
边：演义 relations 里双方都有本传、且类型非演义层（结拜/情人/恋慕/主仆）；
同卷合传补 同僚；刘关张结拜去掉后补 君臣。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data"
OUT = DATA / "三国志.relations.json"

DROP_TYPES = {"结拜", "情人", "恋慕", "主仆"}
# 结拜去掉后，史传仍有君臣（关羽传「恩若兄弟」不做成桃园仪式）
LORD_EDGES = [
    ("刘备", "关羽", "君臣"),
    ("刘备", "张飞", "君臣"),
]


def pair_key(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a <= b else (b, a)


def main() -> None:
    catalog = json.loads((DATA / "sanguozhi.json").read_text(encoding="utf-8"))
    yanyi = json.loads((DATA / "三国演义.relations.json").read_text(encoding="utf-8"))
    by_char: dict[str, list[str]] = catalog.get("by_character") or {}
    juan_by_id = {j["id"]: j for j in catalog.get("juan") or []}

    part_of: dict[str, str] = {}
    for cid, jids in by_char.items():
        entry = juan_by_id.get(jids[0]) if jids else None
        part_of[cid] = entry.get("part", "其他") if entry else "其他"

    yanyi_nodes = {n["id"]: n for n in yanyi.get("nodes") or []}
    nodes = []
    for cid in sorted(by_char.keys(), key=lambda x: (part_of.get(x, ""), x)):
        src = yanyi_nodes.get(cid, {})
        nodes.append(
            {
                "id": cid,
                "type": src.get("type") or "character",
                "faction": part_of[cid],
                "weight": src.get("weight") or 40,
            }
        )
    allowed = set(by_char)

    seen_pairs: set[tuple[str, str]] = set()
    edges = []
    for e in yanyi.get("edges") or []:
        a, b, t = e.get("source"), e.get("target"), e.get("type")
        if a not in allowed or b not in allowed:
            continue
        if t in DROP_TYPES:
            continue
        key = pair_key(a, b)
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        edges.append({"source": a, "target": b, "type": t, "contradiction": False})

    for a, b, t in LORD_EDGES:
        if a not in allowed or b not in allowed:
            continue
        key = pair_key(a, b)
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        edges.append({"source": a, "target": b, "type": t, "contradiction": False})

    for j in catalog.get("juan") or []:
        if j.get("kind") != "juan":
            continue
        ids = [c for c in (j.get("characters") or []) if c in allowed]
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                key = pair_key(a, b)
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                edges.append({"source": a, "target": b, "type": "同僚", "contradiction": False})

    payload = {
        "book": "三国志",
        "note": "本传人物图谱。不复制演义人物页。去结拜/情人/恋慕/主仆；同卷合传补同僚。",
        "nodes": nodes,
        "edges": edges,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT, "nodes", len(nodes), "edges", len(edges))


if __name__ == "__main__":
    main()
