"""Extract 陈寿评曰 from annals (skip pei-fold / inline notes). Writes sanguozhi.ping.json."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANNALS = ROOT / "src" / "content" / "annals" / "三国志"
OUT = ROOT / "src" / "data" / "sanguozhi.ping.json"

JUNK = re.compile(r"[\ue000-\uf8ff]")
FOLD = re.compile(r'<details class="pei-fold">.*?</details>', re.S)
INLINE = re.compile(r'<span class="pei-note[^"]*">.*?</span>', re.S)
P = re.compile(r'<div class="annal-p">([\s\S]*?)</div>')
SKIP_BEFORE = ("徐众", "异同")
TAIL = re.compile(r"[魏蜀吴]志卷[一二三四五六七八九十百零〇0-9]+$")


def clean(html: str) -> str:
    text = re.sub(r"<[^>]+>", "", html)
    text = JUNK.sub("", text)
    return re.sub(r"\s+", "", text)


def main() -> None:
    catalog = json.loads((ROOT / "src" / "data" / "sanguozhi.json").read_text(encoding="utf-8"))
    by_id = {j["id"]: j for j in catalog["juan"]}
    rows = []
    for path in sorted(ANNALS.glob("*.md")):
        jid = path.stem
        meta = by_id.get(jid, {})
        if meta.get("kind") != "juan":
            continue
        stripped = FOLD.sub("", path.read_text(encoding="utf-8"))
        stripped = INLINE.sub("", stripped)
        found = []
        for html in P.findall(stripped):
            text = clean(html)
            idx = text.rfind("评曰")
            if idx < 0:
                continue
            before = text[max(0, idx - 2) : idx]
            if before in SKIP_BEFORE:
                continue
            ping = TAIL.sub("", text[idx + 2 :])
            if ping:
                found.append(ping)
        if not found:
            continue
        text = found[-1]
        rows.append(
            {
                "id": jid,
                "juan": jid,
                "part": meta.get("part", ""),
                "title": meta.get("title", ""),
                "global": meta.get("global", meta.get("juan", 0)),
                "excerpt": text[:90],
                "text": text,
            }
        )
    rows.sort(key=lambda r: (r["global"] or 0, r["juan"]))
    juan_ids = {j["id"] for j in catalog["juan"] if j.get("kind") == "juan"}
    have = {r["juan"] for r in rows}
    payload = {
        "work": "三国志",
        "edition": "四库全书本",
        "source": "annals/三国志 · 各卷末评曰",
        "note": "陈寿卷末史论。不含裴注内「徐众评曰」等。四库底本；不改正文。缺卷标 missing，不补撰。",
        "count": len(rows),
        "missing": sorted(juan_ids - have),
        "ping": rows,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT, "count", len(rows), "missing", payload["missing"])


if __name__ == "__main__":
    main()
