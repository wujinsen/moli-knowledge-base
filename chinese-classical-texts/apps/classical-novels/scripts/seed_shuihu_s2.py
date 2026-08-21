#!/usr/bin/env python3
"""S2：座次标签 + 五人 arc + 逼上梁山链 JSON。不改 chapters，不碰金瓶人物页。"""
from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CONTENT, ROOT

BOOK = "水浒传"
CHAR = CONTENT / "characters" / BOOK
DATA = ROOT / "src" / "data"

# 第71回石碣天罡三十六（百回/百二十回同序）
TIANGANG_SEATS: list[tuple[str, str]] = [
    ("宋江", "天魁星"),
    ("卢俊义", "天罡星"),
    ("吴用", "天机星"),
    ("公孙胜", "天闲星"),
    ("关胜", "天勇星"),
    ("林冲", "天雄星"),
    ("秦明", "天猛星"),
    ("呼延灼", "天威星"),
    ("花荣", "天英星"),
    ("柴进", "天贵星"),
    ("李应", "天富星"),
    ("朱仝", "天满星"),
    ("鲁智深", "天孤星"),
    ("武松", "天伤星"),
    ("董平", "天立星"),
    ("张清", "天捷星"),
    ("杨志", "天暗星"),
    ("徐宁", "天祐星"),
    ("索超", "天空星"),
    ("戴宗", "天速星"),
    ("刘唐", "天异星"),
    ("李逵", "天杀星"),
    ("史进", "天微星"),
    ("穆弘", "天究星"),
    ("雷横", "天退星"),
    ("李俊", "天寿星"),
    ("阮小二", "天剑星"),
    ("张横", "天竟星"),
    ("阮小五", "天罪星"),
    ("张顺", "天损星"),
    ("阮小七", "天败星"),
    ("杨雄", "天牢星"),
    ("石秀", "天慧星"),
    ("解珍", "天暴星"),
    ("解宝", "天哭星"),
    ("燕青", "天巧星"),
]

ARCS: dict[str, str] = {
    "宋江": """arc:
- chapter: 18
  stage: 出场
  title: 私放晁盖
  note: 郓城押司及时雨，走透生辰纲消息，放晁盖一伙（第18回）。
  fortune: 25
- chapter: 21
  stage: 转
  title: 杀阎婆惜
  note: 阎婆惜挟招文袋，宋江杀惜，刺配江州（第21回）。
  fortune: -25
  event: sh-e-shaxi
- chapter: 40
  stage: 低谷
  title: 江州劫法场
  note: 浔阳楼题反诗问斩，梁山劫法场（第39–40回）。
  fortune: -45
  event: sh-e-fachi
- chapter: 60
  stage: 转
  title: 接梁山寨主
  note: 晁盖曾头市中箭，宋江为寨主（第60回）。
  fortune: 45
  event: sh-e-zengtou
- chapter: 71
  stage: 高光
  title: 石碣排座次
  note: 天魁星呼保义，一百单八将座次第一（第71回）。
  fortune: 75
  event: sh-e-zuoci
- chapter: 82
  stage: 转
  title: 全伙招安
  note: 受朝廷招安。金批七十回无此后半（第82回）。
  fortune: 20
  event: sh-e-zhaian
- chapter: 120
  stage: 结局
  title: 药酒 · 神聚蓼儿洼
  note: 征方腊后封官，饮高俅药酒，李逵同死（第120回）。金批以卢俊义惊噩梦作结，无此节。
  fortune: -80
  event: sh-e-liaoer
""",
    "林冲": """arc:
- chapter: 7
  stage: 出场
  title: 禁军教头
  note: 东京八十万禁军枪棒教头，大相国寺倒拔垂杨柳（第7回）。
  fortune: 40
- chapter: 8
  stage: 低谷
  title: 误入白虎堂
  note: 高衙内调戏其妻，高俅陷入白虎堂，刺配沧州（第7–8回）。
  fortune: -55
- chapter: 10
  stage: 转
  title: 风雪山神庙
  note: 草料场火起，山神庙杀陆谦，雪夜上梁山（第10–11回）。
  fortune: -15
  event: sh-e-linchong
- chapter: 19
  stage: 高光
  title: 火并王伦
  note: 晁盖入伙，林冲火并王伦，推晁盖为寨主（第19回）。
  fortune: 50
- chapter: 71
  stage: 高光
  title: 天雄星
  note: 石碣座次第六（第71回）。
  fortune: 60
  event: sh-e-zuoci
- chapter: 119
  stage: 结局
  title: 六和寺坐化
  note: 征方腊后风瘫，杭州六和寺坐化（第119回）。
  fortune: -70
""",
    "武松": """arc:
- chapter: 23
  stage: 出场
  title: 景阳冈打虎
  note: 阳谷都头，景阳冈打虎成名（第23回）。本页不是金瓶梅武松。
  fortune: 70
  event: sh-e-dahu
- chapter: 26
  stage: 转
  title: 杀嫂祭兄
  note: 杀西门庆、潘金莲、王婆祭兄（第26回）。金瓶则西门庆已死、第87回只杀嫂婆。
  fortune: 10
  event: sh-e-shasao
- chapter: 31
  stage: 低谷
  title: 血溅鸳鸯楼
  note: 孟州张都监赚陷，鸳鸯楼杀人，夜走蜈蚣岭（第31回）。
  fortune: -40
  event: sh-e-yuanyang
- chapter: 58
  stage: 高光
  title: 三山聚义归水泊
  note: 先占二龙山，后与鲁智深、杨志同归梁山（第57–58回）。
  fortune: 50
- chapter: 71
  stage: 高光
  title: 天伤星
  note: 石碣座次第十四（第71回）。
  fortune: 55
  event: sh-e-zuoci
- chapter: 119
  stage: 结局
  title: 伤臂不受职
  note: 征方腊左臂残废，不受朝廷职，浪迹他乡（第119–120回）。
  fortune: -25
""",
    "李逵": """arc:
- chapter: 38
  stage: 出场
  title: 江州认宋江
  note: 戴宗部下，浔阳江初会宋江（第38回）。
  fortune: 30
- chapter: 40
  stage: 高光
  title: 劫法场
  note: 江州法场板斧，随宋江上山（第40回）。
  fortune: 55
  event: sh-e-fachi
- chapter: 71
  stage: 高光
  title: 天杀星
  note: 石碣座次第二十二（第71回）。金批「李逵真人」是评点，不写入身份。
  fortune: 60
  event: sh-e-zuoci
- chapter: 72
  stage: 转
  title: 乔装闹东京
  note: 随宋江潜入汴京，斧劈殿帅府一路（第72回）。
  fortune: 15
- chapter: 120
  stage: 结局
  title: 药酒同死
  note: 宋江药酒后亦给李逵吃，死于润州（第120回）。
  fortune: -90
  event: sh-e-liaoer
""",
    "卢俊义": """arc:
- chapter: 61
  stage: 出场
  title: 大名员外
  note: 北京大名府富户玉麒麟（第60–61回）。
  fortune: 40
- chapter: 62
  stage: 低谷
  title: 吴用赚卢
  note: 吴用扮算命先生题反诗，卢俊义中计离家（第61–62回）。
  fortune: -35
- chapter: 67
  stage: 转
  title: 上梁山
  note: 燕青救主，梁山破大名，卢俊义入伙（第66–67回）。
  fortune: 25
- chapter: 71
  stage: 高光
  title: 第二把交椅
  note: 天罡星玉麒麟，座次第二（第71回）。
  fortune: 70
  event: sh-e-zuoci
- chapter: 120
  stage: 结局
  title: 药酒
  note: 封官后亦饮药酒（第120回）。金批七十回以卢俊义惊噩梦作结，无招安后半。
  fortune: -80
  event: sh-e-liaoer
""",
}


def patch_seats() -> int:
    n = 0
    for i, (cid, star) in enumerate(TIANGANG_SEATS, 1):
        path = CHAR / f"{cid}.md"
        text = path.read_text(encoding="utf-8")
        seat = f"座次-{i:02d}"
        if seat in text:
            continue
        if "- 天罡\n" not in text:
            raise SystemExit(f"no 天罡 tag in {path.name}")
        text = text.replace("- 天罡\n", f"- 天罡\n- {seat}\n- {star}\n", 1)
        path.write_text(text, encoding="utf-8")
        n += 1
    kao = CHAR / "晁盖.md"
    kt = kao.read_text(encoding="utf-8")
    if "未入石碣" not in kt:
        kt = kt.replace("- 寨主\n", "- 寨主\n- 未入石碣\n", 1)
        kao.write_text(kt, encoding="utf-8")
        n += 1
    return n


def patch_arcs() -> int:
    n = 0
    for cid, block in ARCS.items():
        path = CHAR / f"{cid}.md"
        text = path.read_text(encoding="utf-8")
        if re.search(r"^arc:", text, re.M):
            continue
        m = re.search(r"^weight: \d+\n", text, re.M)
        if not m:
            raise SystemExit(f"no weight in {path.name}")
        text = text[: m.end()] + block + text[m.end() :]
        path.write_text(text, encoding="utf-8")
        n += 1
    return n


def write_chain() -> None:
    paths = [
        {
            "id": "sh-path-linchong",
            "character": "林冲",
            "nickname": "豹子头",
            "kind": "官逼",
            "seat": 6,
            "star": "天雄星",
            "arrive_chapter": 11,
            "arrive_note": "雪夜上梁山；王伦不容，后火并。",
            "summary": "高俅陷害，误入白虎堂，风雪山神庙。逼上梁山的典范，不是「主动落草」。",
            "lifeline": True,
            "nodes": [
                {"chapter": 7, "title": "白虎堂", "note": "高衙内调戏其妻，误入白虎堂。"},
                {"chapter": 8, "title": "野猪林", "note": "刺配沧州，鲁智深相救。"},
                {"chapter": 10, "title": "风雪山神庙", "note": "草料场火起，杀陆谦。", "event": "sh-e-linchong"},
                {"chapter": 11, "title": "雪夜上梁山", "note": "朱贵水亭，林冲入伙。"},
                {"chapter": 19, "title": "火并王伦", "note": "推晁盖为寨主。"},
            ],
        },
        {
            "id": "sh-path-luzhishen",
            "character": "鲁智深",
            "nickname": "花和尚",
            "kind": "官逼",
            "seat": 13,
            "star": "天孤星",
            "arrive_chapter": 58,
            "arrive_note": "先占二龙山，三山聚义归水泊。",
            "summary": "拳打镇关西后出家，野猪林救林冲；不是一出渭州就上梁山。",
            "lifeline": False,
            "nodes": [
                {"chapter": 3, "title": "拳打镇关西", "note": "为金翠莲三拳打死郑屠。", "event": "sh-e-quanxi"},
                {"chapter": 4, "title": "五台出家", "note": "赵员外荐，智真长老剃度。"},
                {"chapter": 8, "title": "野猪林", "note": "救林冲，倒拔垂杨柳已在第7回。"},
                {"chapter": 17, "title": "二龙山", "note": "与杨志占二龙山。"},
                {"chapter": 58, "title": "三山聚义", "note": "打青州，同归梁山。"},
            ],
        },
        {
            "id": "sh-path-yangzhi",
            "character": "杨志",
            "nickname": "青面兽",
            "kind": "失陷",
            "seat": 17,
            "star": "天暗星",
            "arrive_chapter": 58,
            "arrive_note": "生辰纲失陷后占二龙山，后归水泊。",
            "summary": "花石纲失陷、卖刀、生辰纲再失。是「失陷」不是林冲式官逼。",
            "lifeline": False,
            "nodes": [
                {"chapter": 12, "title": "卖刀杀牛二", "note": "高俅不容，汴京卖刀。"},
                {"chapter": 16, "title": "生辰纲失陷", "note": "黄泥冈被晁盖七星所劫。", "event": "sh-e-shengchen"},
                {"chapter": 17, "title": "二龙山", "note": "与鲁智深入伙。"},
                {"chapter": 58, "title": "归梁山", "note": "三山聚义。"},
            ],
        },
        {
            "id": "sh-path-chaogai",
            "character": "晁盖",
            "nickname": "托塔天王",
            "kind": "聚义",
            "seat": None,
            "star": None,
            "arrive_chapter": 20,
            "arrive_note": "生辰纲事发上梁山；不入石碣座次。",
            "summary": "七星聚义取生辰纲，是主动落草的寨主线，不要写成官逼模板。",
            "lifeline": False,
            "nodes": [
                {"chapter": 14, "title": "七星聚义", "note": "刘唐报信，吴用定计。"},
                {"chapter": 16, "title": "智取生辰纲", "note": "黄泥冈。", "event": "sh-e-shengchen"},
                {"chapter": 20, "title": "火并后为寨主", "note": "林冲杀王伦，晁盖坐第一。"},
                {"chapter": 60, "title": "曾头市中箭", "note": "不入一百单八将。", "event": "sh-e-zengtou"},
            ],
        },
        {
            "id": "sh-path-songjiang",
            "character": "宋江",
            "nickname": "呼保义",
            "kind": "官逼",
            "seat": 1,
            "star": "天魁星",
            "arrive_chapter": 42,
            "arrive_note": "江州事后上山；后接寨主、招安。",
            "summary": "私放、杀惜、反诗、劫法场。招安是后文，不是上山原因。",
            "lifeline": True,
            "nodes": [
                {"chapter": 18, "title": "私放晁盖", "note": "走透消息。"},
                {"chapter": 21, "title": "杀惜", "note": "刺配江州。", "event": "sh-e-shaxi"},
                {"chapter": 39, "title": "浔阳楼反诗", "note": "戴宗传假信，问斩。"},
                {"chapter": 40, "title": "劫法场", "note": "梁山救宋江、戴宗。", "event": "sh-e-fachi"},
                {"chapter": 42, "title": "上梁山", "note": "还道村受天书。"},
            ],
        },
        {
            "id": "sh-path-wusong",
            "character": "武松",
            "nickname": "行者",
            "kind": "官逼",
            "seat": 14,
            "star": "天伤星",
            "arrive_chapter": 58,
            "arrive_note": "鸳鸯楼后上二龙山，三山聚义归梁山。",
            "summary": "打虎、杀嫂并西门庆、鸳鸯楼。水浒页，不是金瓶梅武松。",
            "lifeline": True,
            "nodes": [
                {"chapter": 23, "title": "景阳冈打虎", "note": "阳谷都头。", "event": "sh-e-dahu"},
                {"chapter": 26, "title": "杀嫂祭兄", "note": "并杀西门庆。", "event": "sh-e-shasao"},
                {"chapter": 31, "title": "血溅鸳鸯楼", "note": "张都监赚陷。", "event": "sh-e-yuanyang"},
                {"chapter": 32, "title": "二龙山", "note": "张青引荐，与鲁智深、杨志。"},
                {"chapter": 58, "title": "归梁山", "note": "三山聚义。"},
            ],
        },
        {
            "id": "sh-path-likui",
            "character": "李逵",
            "nickname": "黑旋风",
            "kind": "义从",
            "seat": 22,
            "star": "天杀星",
            "arrive_chapter": 41,
            "arrive_note": "江州劫法场后随宋江上山。",
            "summary": "不是官逼模板：江州结识宋江，板斧相随。",
            "lifeline": True,
            "nodes": [
                {"chapter": 38, "title": "江州认宋江", "note": "戴宗部下，抢鱼。"},
                {"chapter": 40, "title": "劫法场", "note": "板斧开路。", "event": "sh-e-fachi"},
                {"chapter": 41, "title": "随宋江上山", "note": "江州事后入伙。"},
            ],
        },
        {
            "id": "sh-path-huarong",
            "character": "花荣",
            "nickname": "小李广",
            "kind": "义从",
            "seat": 9,
            "star": "天英星",
            "arrive_chapter": 35,
            "arrive_note": "清风寨救宋江，同反上山。",
            "summary": "清风寨武知寨，为义兄宋江反出官军，属义从。",
            "lifeline": False,
            "nodes": [
                {"chapter": 33, "title": "清风寨", "note": "武知寨，箭法第一。"},
                {"chapter": 34, "title": "救宋江", "note": "刘高陷害，花荣相救。"},
                {"chapter": 35, "title": "清风山同反", "note": "与燕顺等同上梁山一路。"},
            ],
        },
        {
            "id": "sh-path-lujunyi",
            "character": "卢俊义",
            "nickname": "玉麒麟",
            "kind": "计赚",
            "seat": 2,
            "star": "天罡星",
            "arrive_chapter": 67,
            "arrive_note": "吴用题诗赚上山，坐第二。",
            "summary": "不是官逼：军师计赚大名员外。金批噩梦是评点结局，不改正文。",
            "lifeline": True,
            "nodes": [
                {"chapter": 61, "title": "吴用赚卢", "note": "算命题反诗。"},
                {"chapter": 62, "title": "中计离家", "note": "燕青相随。"},
                {"chapter": 67, "title": "破大名入伙", "note": "梁山救卢。"},
                {"chapter": 71, "title": "座次第二", "note": "天罡星。", "event": "sh-e-zuoci"},
            ],
        },
        {
            "id": "sh-path-shijin",
            "character": "史进",
            "nickname": "九纹龙",
            "kind": "官逼",
            "seat": 23,
            "star": "天微星",
            "arrive_chapter": 59,
            "arrive_note": "少华山在先，后随鲁智深打华州归水泊。",
            "summary": "史家村烧庄上少华山，不是开篇就入梁山。",
            "lifeline": False,
            "nodes": [
                {"chapter": 2, "title": "史家村", "note": "王进传枪棒。"},
                {"chapter": 3, "title": "少华山", "note": "与朱武等；渭州见鲁达。"},
                {"chapter": 59, "title": "打华州归梁山", "note": "三山之后收少华。"},
            ],
        },
    ]
    payload = {
        "book": "水浒传",
        "generated": "2026-08-20",
        "note": "十条高光上山路径。不是108条，不是金瓶白银链，不是八十一难。晁盖是聚义，卢俊义是计赚。",
        "kinds": ["官逼", "失陷", "义从", "计赚", "聚义"],
        "paths": paths,
    }
    out = DATA / "水浒传.chain.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("chain", out, "paths", len(paths))


def main() -> None:
    print("seats", patch_seats())
    print("arcs", patch_arcs())
    write_chain()


if __name__ == "__main__":
    main()
