#!/usr/bin/env python3
"""生成 src/data/水浒传.xing.json。石碣 / 计开 / 第119回存殁 / 宣和遗事三十六。

不改正文。职司不写入人物身份。金批品第不入库。
底本步军将校标「一十七员」仅列十四名，樊瑞、鲍旭、项充据通行计开补入并标注 filled。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CONTENT, DATA_DIR, parse_frontmatter

OUT = DATA_DIR / "水浒传.xing.json"
CHAR = CONTENT / "characters" / "水浒传"
STAR_RE = re.compile(r"^(?:天|地).{1,2}星$")

# 计开。bucket 供图鉴筛。title 用第71回职名。
OFFICES: list[dict] = [
    {"id": "zongbing", "bucket": "帅府", "title": "总兵都头领", "ids": ["宋江", "卢俊义"]},
    {"id": "junshi", "bucket": "帅府", "title": "掌管机密军师", "ids": ["吴用", "公孙胜"]},
    {"id": "qianliang", "bucket": "帅府", "title": "掌管钱粮头领", "ids": ["柴进", "李应"]},
    {"id": "wuhu", "bucket": "马军", "title": "马军五虎将", "ids": ["关胜", "林冲", "秦明", "呼延灼", "董平"]},
    {
        "id": "biaoqi",
        "bucket": "马军",
        "title": "马军八骠骑兼先锋使",
        "ids": ["花荣", "徐宁", "杨志", "索超", "张清", "朱仝", "史进", "穆弘"],
    },
    {
        "id": "xiaobiao",
        "bucket": "马军",
        "title": "马军小彪将兼远探出哨",
        "ids": [
            "黄信", "孙立", "宣赞", "郝思文", "韩滔", "彭玘", "单廷圭", "魏定国",
            "欧鹏", "邓飞", "燕顺", "马麟", "陈达", "杨春", "杨林", "周通",
        ],
    },
    {
        "id": "bubing",
        "bucket": "步军",
        "title": "步军头领",
        "ids": ["鲁智深", "武松", "刘唐", "雷横", "李逵", "燕青", "杨雄", "石秀", "解珍", "解宝"],
    },
    {
        "id": "buxiao",
        "bucket": "步军",
        "title": "步军将校",
        "ids": [
            "樊瑞", "鲍旭", "项充",  # 底本标十七员仅列十四，此三名据通行计开补
            "李衮", "薛永", "施恩", "穆春", "李忠", "郑天寿", "宋万", "杜迁",
            "邹渊", "邹润", "龚旺", "丁得孙", "焦挺", "石勇",
        ],
        "filled_ids": ["樊瑞", "鲍旭", "项充"],
        "fill_note": "底本连写漏三名。第71回标步军将校一十七员，所列止李衮至石勇十四人。",
    },
    {
        "id": "shui",
        "bucket": "水军",
        "title": "四寨水军头领",
        "ids": ["李俊", "张横", "张顺", "阮小二", "阮小五", "阮小七", "童威", "童猛"],
    },
    {
        "id": "dian",
        "bucket": "四店",
        "title": "四店打听声息邀接来宾",
        "ids": ["孙新", "顾大嫂", "张青", "孙二娘", "朱贵", "杜兴", "李立", "王定六"],
    },
    {"id": "tanzong", "bucket": "探报中军", "title": "总探声息", "ids": ["戴宗"]},
    {"id": "zoubao", "bucket": "探报中军", "title": "军中走报机密", "ids": ["乐和", "时迁", "段景住", "白胜"]},
    {"id": "zhongma", "bucket": "探报中军", "title": "守护中军马军骁将", "ids": ["吕方", "郭盛"]},
    {"id": "zhongbu", "bucket": "探报中军", "title": "守护中军步军骁将", "ids": ["孔明", "孔亮"]},
    {"id": "xing", "bucket": "探报中军", "title": "专掌行刑刽子", "ids": ["蔡福", "蔡庆"]},
    {"id": "tanshi", "bucket": "探报中军", "title": "三军内探事马军", "ids": ["王英", "扈三娘"]},
    {"id": "canzan", "bucket": "探报中军", "title": "一同参赞军务", "ids": ["朱武"]},
    {
        "id": "jianzao",
        "bucket": "监造",
        "title": "掌管监造诸事",
        "ids": [
            "萧让", "裴宣", "蒋敬", "孟康", "金大坚", "侯健", "皇甫端", "安道全",
            "汤隆", "凌振", "李云", "曹正", "宋清", "朱富", "陶宗旺", "郁保四",
        ],
    },
]

# 第119回「谨录存殁人数」
FATE_119: list[tuple[str, str, str]] = []  # id, kind, rank


def _fate(kind: str, rank: str, ids: list[str]) -> None:
    for i in ids:
        FATE_119.append((i, kind, rank))


_fate("阵亡", "正将", ["秦明", "徐宁", "董平", "张清", "刘唐", "史进", "索超", "张顺", "雷横", "石秀", "解珍", "解宝", "阮小二", "阮小五"])
_fate(
    "阵亡",
    "偏将",
    [
        "宋万", "焦挺", "陶宗旺", "韩滔", "彭玘", "曹正", "宣赞", "孔亮", "郑天寿", "施恩",
        "邓飞", "周通", "龚旺", "鲍旭", "段景住", "侯健", "孟康", "王英", "项充", "李衮",
        "单廷圭", "吕方", "燕顺", "马麟", "郭盛", "欧鹏", "郁保四", "陈达", "杨春", "李忠",
        "薛永", "李云", "丁得孙", "石勇", "杜迁", "邹渊", "李立", "汤隆", "王定六", "蔡福",
        "张青", "郝思文", "扈三娘", "魏定国", "孙二娘",
    ],
)
_fate("病故", "正将", ["林冲", "杨志", "张横", "穆弘", "杨雄"])
_fate("病故", "偏将", ["孔明", "朱贵", "朱富", "白胜", "时迁"])
_fate("坐化", "正将", ["鲁智深"])
_fate("出家", "正将", ["武松", "公孙胜"])
_fate("辞去", "正将", ["燕青", "李俊"])
_fate("辞去", "偏将", ["童威", "童猛"])
_fate("留京", "偏将", ["安道全", "皇甫端", "金大坚", "萧让", "乐和"])
_fate("朝觐", "正将", ["宋江", "卢俊义", "吴用", "关胜", "花荣", "柴进", "李应", "呼延灼", "朱仝", "戴宗", "李逵", "阮小七"])
_fate("朝觐", "偏将", ["朱武", "黄信", "孙立", "樊瑞", "凌振", "裴宣", "蒋敬", "杜兴", "宋清", "邹润", "蔡庆", "杨林", "穆春", "孙新", "顾大嫂"])

# 第120回还朝后（叠在朝觐之上，不改第119回分类）
FATE_120 = [
    {"id": "宋江", "kind": "药酒", "note": "楚州饮药酒，葬蓼儿洼。", "chapter": 120},
    {"id": "李逵", "kind": "药酒", "note": "宋江药酒，李逵同死。", "chapter": 120},
    {"id": "卢俊义", "kind": "自尽", "note": "亦饮药酒。金批七十回无此后半。", "chapter": 120},
    {"id": "吴用", "kind": "自尽", "note": "至蓼儿洼自尽。金批七十回无此后半。", "chapter": 120},
    {"id": "呼延灼", "kind": "阵亡", "note": "后破金兀术，出军杀至淮西阵亡（第120回补叙）。", "chapter": 120},
]

# 宣和遗事天书三十六（本库 raw 元刊；只链对照，不进阅读器）
YISHI = [
    ("智多星吴加亮", "吴用", "加亮→用"),
    ("玉麒麟卢进义", "卢俊义", "此本作卢进义，或作李进义"),
    ("青面兽杨志", "杨志", ""),
    ("混江龙李海", "李俊", "李海→李俊"),
    ("九纹龙史进", "史进", ""),
    ("入云龙公孙胜", "公孙胜", ""),
    ("浪里百跳张顺", "张顺", "遗事百跳，石碣白跳"),
    ("霹雳火秦明", "秦明", ""),
    ("活阎罗阮小七", "阮小七", ""),
    ("立地太岁阮小五", "阮小五", "石碣立地太岁是阮小二"),
    ("短命二郎阮进", "阮小二", "遗事阮进；石碣短命二郎是阮小五"),
    ("大刀关必胜", "关胜", "关必胜→关胜"),
    ("豹子头林冲", "林冲", ""),
    ("黑旋风李逵", "李逵", ""),
    ("小旋风柴进", "柴进", ""),
    ("金枪手徐宁", "徐宁", ""),
    ("扑天雕李应", "李应", ""),
    ("赤发鬼刘唐", "刘唐", ""),
    ("一撞直董平", "董平", "石碣双枪将"),
    ("插翅虎雷横", "雷横", ""),
    ("美髯公朱同", "朱仝", "朱同→朱仝"),
    ("神行太保戴宗", "戴宗", ""),
    ("赛关索王雄", "杨雄", "王雄→杨雄；石碣病关索"),
    ("病尉迟孙立", "孙立", "遗事已在三十六，石碣入地煞"),
    ("小李广花荣", "花荣", ""),
    ("没羽箭张青", "张清", "遗事张青，石碣张清；非菜园子张青"),
    ("没遮拦穆横", "穆弘", "穆横→穆弘"),
    ("浪子燕青", "燕青", ""),
    ("花和尚鲁智深", "鲁智深", ""),
    ("行者武松", "武松", ""),
    ("铁鞭呼延绰", "呼延灼", "呼延绰→灼；石碣双鞭"),
    ("急先锋索超", "索超", ""),
    ("拼命二郎石秀", "石秀", "石碣拚命三郎"),
    ("火船工张岑", None, "石碣无此人"),
    ("摸着云杜千", "杜迁", "摸着云→摸着天；石碣入地煞"),
    ("铁天王晁盖", "晁盖", "入遗事三十六，不入石碣一百单八"),
]


def load_chars() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in CHAR.glob("*.md"):
        fm, _ = parse_frontmatter(p)
        if fm.get("book") != "水浒传":
            continue
        cid = str(fm.get("id") or p.stem)
        tags = list(fm.get("tags") or [])
        seat = None
        star = None
        for t in tags:
            if str(t).startswith("座次-"):
                try:
                    seat = int(str(t).replace("座次-", ""))
                except ValueError:
                    pass
            elif STAR_RE.match(str(t)):
                star = str(t)
        fa = str(fm.get("first_appear") or "")
        m = re.search(r"(\d+)", fa)
        first = int(m.group(1)) if m else None
        aliases = list(fm.get("aliases") or [])
        out[cid] = {
            "id": cid,
            "seat": seat,
            "star": star,
            "nick": aliases[0] if aliases else "",
            "faction": fm.get("faction") or "",
            "first": first,
            "tags": tags,
        }
    return out


def main() -> None:
    chars = load_chars()
    office_of: dict[str, dict] = {}
    all_office_ids: list[str] = []
    for og in OFFICES:
        for cid in og["ids"]:
            if cid in office_of:
                raise SystemExit(f"duplicate office {cid}")
            office_of[cid] = og
            all_office_ids.append(cid)
    if len(all_office_ids) != 108:
        raise SystemExit(f"office count {len(all_office_ids)} != 108")

    fate_of = {i: {"kind": k, "rank": r, "chapter": 119} for i, k, r in FATE_119}
    if len(fate_of) != 108:
        raise SystemExit(f"fate119 count {len(fate_of)} != 108")
    missing = [i for i in all_office_ids if i not in fate_of]
    extra = [i for i in fate_of if i not in office_of]
    if missing or extra:
        raise SystemExit(f"fate/office mismatch missing={missing} extra={extra}")

    people = []
    for cid, og in office_of.items():
        c = chars.get(cid) or {}
        people.append({
            "id": cid,
            "seat": c.get("seat"),
            "star": c.get("star") or "",
            "nick": c.get("nick") or "",
            "faction": c.get("faction") or "",
            "first": c.get("first"),
            "office": og["title"],
            "office_id": og["id"],
            "bucket": og["bucket"],
            "filled": cid in og.get("filled_ids", []),
            "fate": fate_of[cid]["kind"],
            "fate_rank": fate_of[cid]["rank"],
        })
    people.sort(key=lambda x: (x["seat"] is None, x["seat"] or 999, x["id"]))

    yishi = []
    for name, wiki, note in YISHI:
        yishi.append({"name": name, "wiki": wiki, "note": note, "in_stone": bool(wiki and (chars.get(wiki) or {}).get("seat"))})

    payload = {
        "work": "水浒传",
        "edition": "百二十回全传",
        "generated": "2026-08-21",
        "source": "chapters/水浒传/071.md",
        "fate_source": "chapters/水浒传/119.md",
        "yishi_source": "raw/daizhige/史藏/志存记录/大宋宣和遗事.txt",
        "notes": [
            "星宿是分组，不是神话体系，不套红楼判词。",
            "职司在 JSON，不写入人物身份栏。",
            "金批品第不入库。",
            "宣和遗事只链对照，不进阅读器。",
        ],
        "office_buckets": ["帅府", "马军", "步军", "水军", "四店", "探报中军", "监造"],
        "fate_kinds": ["阵亡", "病故", "坐化", "出家", "辞去", "留京", "朝觐"],
        "offices": OFFICES,
        "people": people,
        "fate_120": FATE_120,
        "yishi": yishi,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} people={len(people)} yishi={len(yishi)}")


if __name__ == "__main__":
    main()
