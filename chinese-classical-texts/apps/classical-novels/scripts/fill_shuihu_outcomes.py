#!/usr/bin/env python3
"""给缺 结局 的水浒人物写入图鉴结局。

石碣 108：第119回存殁表 + 第120回补叙。不覆盖已有 结局。
结局不限于生死：存殁、最后去处、最后出场都算。不改正文。
金批无招安后半，不写入身份。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CHAR_DIR, DATA_DIR, parse_frontmatter

FM_RE = re.compile(r"^(---\s*\n.*?\n)---\s*\n", re.S)

# 第120回点名补叙（朝觐 / 留京 / 辞去后半）。不编造未点名的战役。
SPECIFIC: dict[str, str] = {
    "公孙胜": "征方腊后不愿恩赐，回还蓟州出家（第119回）",
    "李俊": "班师途中诈中风，后与童威、童猛出海，为暹罗国之主（第119回）",
    "童威": "随李俊出海，化外官职（第119回）",
    "童猛": "随李俊出海，化外官职（第119回）",
    "时迁": "班师途中感搅肠沙而死（第119回）",
    "关胜": "大名府总管兵马，大醉落马得病身亡（第120回）",
    "呼延灼": "御营指挥使，破金兀术，杀至淮西阵亡（第120回）",
    "朱仝": "保定府管军，随刘光世破金，做太平军节度使（第120回）",
    "李应": "中山府都统制，纳诰还独龙冈，与杜兴作富豪，善终（第120回）",
    "阮小七": "追夺官诰，回石碣村打鱼，寿至六十而亡（第120回）",
    "杜兴": "跟随李应还乡，作富豪，善终（第120回）",
    "黄信": "仍任青州（第120回）",
    "孙立": "依旧登州任用（第120回）",
    "孙新": "随孙立登州任用（第120回）",
    "顾大嫂": "随孙立登州任用（第120回）",
    "邹润": "不愿为官，回登云山（第120回）",
    "蔡庆": "跟随关胜，回北京为民（第120回）",
    "裴宣": "回饮马川，受职求闲（第120回）",
    "杨林": "与裴宣回饮马川求闲（第120回）",
    "蒋敬": "回潭州为民（第120回）",
    "朱武": "与樊瑞做全真先生，投公孙胜出家（第120回）",
    "樊瑞": "与朱武做全真先生，投公孙胜出家（第120回）",
    "穆春": "回揭阳镇为良民（第120回）",
    "凌振": "火药局御营任用（第120回）",
    "宋清": "还乡为农（第120回）",
    "安道全": "太医院金紫医官（第120回）",
    "皇甫端": "御马监大使（第120回）",
    "金大坚": "内府御宝监为官（第120回）",
    "萧让": "蔡太师府门馆先生（第120回）",
    "乐和": "王都尉府尽老清闲（第120回）",
    "王婆": "武松杀嫂案，凌迟（第26回）",
    "蒋门神": "鸳鸯楼被武松所杀（第31回）",
    "刘高妻": "打清风寨，燕顺挥为两段（第35回）",
    "何九": "东平府审结后释放宁家，回阳谷；后文不再出场（第27回）",
    "李师师": "仍在东京。上皇在其家梦游梁山，师师劝加封祠庙；后文不写其去向（第120回）",
    "蔡京": "与童贯等掩饰药酒事，天子不加其罪；后文不写其贬死（第120回）",
    "高俅": "与杨戬进药酒后，天子责骂喝退，四贼掩饰不加罪；后文不写其死（第120回）",
}

GENERIC = {
    "阵亡": "征方腊阵亡（第119回存殁表）",
    "病故": "征方腊后于路病故（第119回存殁表）",
    "坐化": "杭州六和寺坐化（第119回）",
    "出家": "征方腊后出家（第119回存殁表）",
    "辞去": "征方腊后纳诰辞去（第119回存殁表）",
    "留京": "征方腊后留京师（第119回存殁表）",
    "朝觐": "征方腊后随宋江朝觐（第119回存殁表）",
}


def outcome_for(cid: str, fate: str | None) -> str | None:
    if cid in SPECIFIC:
        return SPECIFIC[cid]
    if fate:
        return GENERIC.get(fate)
    return None


def insert_outcome(text: str, outcome: str) -> str | None:
    m = FM_RE.match(text)
    if not m:
        return None
    fm = m.group(1)
    if re.search(r"^结局:", fm, re.M):
        return None
    new_fm = fm.rstrip() + f"\n结局: {outcome}\n"
    return new_fm + "---\n" + text[m.end() :]


def main() -> None:
    xing = json.loads((DATA_DIR / "水浒传.xing.json").read_text(encoding="utf-8"))
    fate_by_id = {p["id"]: p["fate"] for p in xing["people"]}
    n = 0
    skipped = 0
    for path in sorted((CHAR_DIR / "水浒传").glob("*.md")):
        raw = path.read_text(encoding="utf-8-sig")
        fm, _ = parse_frontmatter(path)
        cid = fm.get("id") or path.stem
        if (fm.get("结局") or "").strip():
            skipped += 1
            continue
        fate = fate_by_id.get(cid)
        oc = outcome_for(cid, fate)
        if not oc:
            continue
        updated = insert_outcome(raw, oc)
        if not updated:
            continue
        path.write_text(updated, encoding="utf-8")
        n += 1
        print(f"  {cid}: {oc}")
    print(f"wrote {n} · already had 结局 {skipped}")


if __name__ == "__main__":
    main()
