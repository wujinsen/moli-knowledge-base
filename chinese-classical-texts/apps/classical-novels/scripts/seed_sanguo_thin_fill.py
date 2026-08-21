#!/usr/bin/env python3
"""薄页加固：徐晃 / 曹丕 / 魏延 + 同批张郃、于禁、曹仁、曹植、马岱、满宠。

只改人物页；不改正文。情节须在标注回目原文命中人名。

用法: python scripts/seed_sanguo_thin_fill.py
"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAR_DIR, parse_frontmatter
from seed_sanguo_plot_fill import dump_md, node, plot_lines, rel_lines, replace_plot_section, set_arc

BOOK = "三国演义"
OUT = CHAR_DIR / BOOK


def merge_rels(old: list[dict], extra: list[dict]) -> list[dict]:
    seen = {(r.get("target"), r.get("type")) for r in old}
    out = list(old)
    for r in extra:
        key = (r.get("target"), r.get("type"))
        if key not in seen:
            out.append(r)
            seen.add(key)
    return out


def replace_review(body: str, text: str) -> str:
    new, n = re.subn(
        r"## 评析\n\n.*?(?=\n## |\Z)",
        f"## 评析\n\n{text}\n",
        body,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("review section replace failed")
    return new


def replace_rels_section(body: str, rels: list[dict]) -> str:
    block = "## 主要关系\n\n" + rel_lines(rels) + "\n"
    new, n = re.subn(
        r"## 主要关系\n\n.*?(?=\n## )",
        block + "\n",
        body,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("rels section replace failed")
    return new


def replace_identity(body: str, summary: str) -> str:
    new, n = re.subn(
        r"## 身份\n\n.*?(?=\n## )",
        f"## 身份\n\n{summary}\n\n",
        body,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("identity section replace failed")
    return new


PATCH: dict[str, dict] = {
    "徐晃": {
        "rels": [
            {"target": "曹操", "type": "君臣", "role": "将"},
            {"target": "满宠", "type": "朋友"},
            {"target": "关羽", "type": "敌对"},
        ],
        "plots": [
            ("第13回", "杨奉部将。护驾华阴，斩郭汜将崔勇。"),
            ("第14回", "满宠潜入营中劝降；晃不杀杨奉，引部投曹操。"),
            ("第30回", "官渡截烧韩猛粮车。"),
            ("第76回", "袭偃城，与关羽战于沔水；曹仁杀出，解樊城围。操赞有周亚夫之风。"),
        ],
        "arc": [
            node(13, "出场", "杨奉部将", "护驾华阴，一斧斩崔勇。", 30),
            node(14, "转", "满宠说降", "不忍杀主，引部投操。", 50),
            node(76, "高光", "解樊城围", "袭偃城，与关公交兵，曹仁杀出会合。", 85, "sgy-e-fan"),
        ],
        "ping": "第76回与关羽有旧而不以私废公。解樊见大事记 [水淹七军](/sanguo/e/sgy-e-fan)。",
    },
    "曹丕": {
        "rels": [
            {"target": "曹操", "type": "父子"},
            {"target": "曹植", "type": "兄弟"},
            {"target": "曹睿", "type": "父子"},
            {"target": "汉献帝", "type": "君臣", "role": "臣"},
            {"target": "贾诩", "type": "君臣", "role": "主"},
            {"target": "刘备", "type": "敌对"},
        ],
        "plots": [
            ("第32回", "破邺，先入袁绍府。"),
            ("第33回", "乘乱纳甄氏。"),
            ("第68回", "贾诩讽袁、刘立嗣之祸，操立丕为王世子。"),
            ("第78回", "操死，华歆矫诏，丕嗣魏王。"),
            ("第79回", "辱于禁画像；逼曹植七步成诗。"),
            ("第80回", "繁阳受禅，国号魏。"),
            ("第91回", "在位七年，崩于洛阳，年四十。曹睿即位。"),
        ],
        "arc": [
            node(32, "出场", "邺城公子", "破冀州，先入袁绍府。", 30),
            node(68, "转", "立为世子", "贾诩讽袁、刘，操立长子。", 55),
            node(80, "高光", "受禅称帝", "逼献帝禅让，国号魏。", 90),
            node(91, "结局", "崩于洛阳", "在位七年，年四十；曹睿继。", 10),
        ],
        "summary": "操长子。纳甄、争嗣、代汉建魏；伐吴不果，在位七年崩。",
        "ending": "黄初七年崩于洛阳，年四十。",
        "ping": "第80回受禅是小说关目。崩在第91回（非第86回伐吴）。见 [[嘉靖本与毛评本]]。",
    },
    "魏延": {
        "rels": [
            {"target": "刘备", "type": "君臣", "role": "将"},
            {"target": "诸葛亮", "type": "君臣", "role": "将"},
            {"target": "黄忠", "type": "同僚"},
            {"target": "马岱", "type": "仇敌"},
        ],
        "plots": [
            ("第41回", "襄阳砍守门将欲迎刘备，与文聘大战。"),
            ("第53回", "长沙杀韩玄，救黄忠归刘备。孔明言其脑后有反骨，先主劝免。"),
            ("第73回", "刘备进位汉中王，延为汉中太守，总督东川。"),
            ("第92回", "请五千兵出子午谷袭长安，孔明不许。"),
            ("第105回", "孔明死后烧栈道；杨仪拆锦囊，马岱斩之于马下。属演义关目。"),
        ],
        "arc": [
            node(41, "出场", "襄阳开门", "城中砍守门将，欲迎刘备，与文聘大战。", 40),
            node(53, "转", "长沙归备", "杀韩玄，与黄忠归刘备。孔明称反骨。", 55),
            node(73, "高光", "汉中太守", "先主称王，延守汉中。", 70, "sgy-e-hanzhongwang"),
            node(92, "低谷", "子午谷不用", "请奇兵出子午谷，亮不许。", 40),
            node(105, "结局", "马岱斩魏延", "烧栈道，锦囊之计斩于马下。属演义关目。", -85),
        ],
        "ping": "子午谷、反骨、锦囊斩延皆演义关目，不把陈寿传中的魏延写成必然之反。智计见 [锦囊斩魏延](/sanguo/e/sgy-z-jinnang)。",
    },
    "张郃": {
        "rels": [
            {"target": "袁绍", "type": "君臣", "role": "将"},
            {"target": "曹操", "type": "君臣", "role": "将"},
            {"target": "诸葛亮", "type": "敌对"},
            {"target": "马谡", "type": "敌对"},
        ],
        "plots": [
            ("第22回", "袁绍部下张郃。"),
            ("第30回", "官渡为郭图所谮，与高览降操。"),
            ("第95回", "先锋破马谡于街亭。"),
            ("第101回", "追孔明入木门道，为伏弩射死。司马懿叹隽乂之过。"),
        ],
        "arc": [
            node(22, "出场", "袁绍部将", "河北名将。", 35),
            node(30, "转", "官渡降操", "郭图进谗，与高览来降。", 55),
            node(95, "高光", "破街亭", "先锋破马谡。", 80, "sgy-e-jieting"),
            node(101, "结局", "木门道", "性急追至木门，万弩射死。", -75),
        ],
        "ping": "街亭见大事记 [失街亭](/sanguo/e/sgy-e-jieting)。木门道在第101回。",
    },
    "于禁": {
        "rels": [
            {"target": "曹操", "type": "君臣", "role": "将"},
            {"target": "关羽", "type": "敌对"},
            {"target": "庞德", "type": "同僚"},
        ],
        "plots": [
            ("第10回", "兖州时已为操先锋，与夏侯惇、典韦同列。"),
            ("第74回", "领七军屯罾口川，为关羽所淹，乞降。庞德不屈被斩。"),
            ("第79回", "曹丕使往高陵董治陵事，壁上画其乞命之状，羞愤病死。"),
        ],
        "arc": [
            node(10, "出场", "事曹操", "兖州时已为操将。", 35),
            node(74, "低谷", "水淹七军", "屯罾口川，为关羽所淹，降。", -70, "sgy-e-fan"),
            node(79, "结局", "高陵画像", "丕使人画其乞命，羞愤而死。", -90),
        ],
        "ending": "归魏后见高陵画像，愧死。",
        "ping": "与庞德对照：禁降而德死。水淹见大事记 [水淹七军](/sanguo/e/sgy-e-fan)。",
    },
    "曹仁": {
        "rels": [
            {"target": "曹操", "type": "君臣", "role": "将"},
            {"target": "满宠", "type": "同僚"},
            {"target": "关羽", "type": "敌对"},
        ],
        "plots": [
            ("第5回", "操从弟，随讨董会盟。"),
            ("第51回", "守南郡，用操遗计射伤周瑜；后为孔明所调，失城。"),
            ("第74回", "樊城被淹，欲弃城；满宠谏止，斩白马誓守。"),
            ("第76回", "徐晃兵至，杀出与晃会合，樊围解。"),
        ],
        "arc": [
            node(5, "出场", "随操会盟", "操从弟，讨董已从军。", 35),
            node(51, "高光", "南郡拒吴", "遗计射周瑜，后失南郡。", 60),
            node(74, "转", "死守樊城", "满宠谏止弃城。", 50, "sgy-e-fan"),
            node(86, "结局", "大司马卒", "丕欲伐吴时，书称大司马曹仁已亡。", 5),
        ],
        "ending": "魏文帝时为大司马；第86回已卒。",
        "ping": "樊城见大事记 [水淹七军](/sanguo/e/sgy-e-fan)。第86回伐吴时已亡，不另写卒章。",
    },
    "曹植": {
        "rels": [
            {"target": "曹操", "type": "父子"},
            {"target": "曹丕", "type": "兄弟"},
            {"target": "杨修", "type": "朋友"},
        ],
        "plots": [
            ("第34回", "建议铜雀台左右建玉龙、金凤。操爱其才，留邺造台。"),
            ("第68回", "操欲立植；植送行称述功德，反不及丕流涕，贾诩讽后丕得立。"),
            ("第79回", "不奔丧被擒。七步成诗、煮豆燃萁，贬为安乡侯。"),
        ],
        "arc": [
            node(34, "出场", "议铜雀台", "请立玉龙、金凤二台，操爱其才。", 50),
            node(68, "低谷", "争嗣失败", "称述功德反被疑乖巧。", 20),
            node(79, "结局", "七步赋诗", "丕限七步，贬安乡侯。", -40),
        ],
        "ping": "七步、煮豆是小说关目。杨修党植，见 [[杨修]] 鸡肋。",
    },
    "马岱": {
        "rels": [
            {"target": "马超", "type": "兄弟"},
            {"target": "诸葛亮", "type": "君臣", "role": "将"},
            {"target": "魏延", "type": "仇敌"},
        ],
        "plots": [
            ("第57回", "谏马腾勿入许；腾死，岱扮客商逃回西凉。"),
            ("第105回", "孔明密授斩魏延。延大叫「谁敢杀我」，岱斩之于马下。"),
        ],
        "arc": [
            node(57, "出场", "逃出许昌", "马腾遇害，岱扮客商遁。", 30),
            node(105, "高光", "锦囊斩延", "应密计斩魏延，得延之爵。", 80),
        ],
        "ping": "斩魏延属演义关目。智计见 [锦囊斩魏延](/sanguo/e/sgy-z-jinnang)。",
    },
    "满宠": {
        "rels": [
            {"target": "曹操", "type": "君臣", "role": "谋士"},
            {"target": "徐晃", "type": "朋友"},
            {"target": "曹仁", "type": "同僚"},
        ],
        "plots": [
            ("第10回", "刘晔荐山阳满宠，操聘为军中从事。"),
            ("第14回", "扮小卒入营，说徐晃降曹操。"),
            ("第74回", "樊城将没，谏曹仁勿弃城，仁斩白马誓守。"),
        ],
        "arc": [
            node(10, "出场", "来聘", "刘晔荐山阳满宠，操聘为从事。", 35),
            node(14, "转", "说降徐晃", "往说徐晃，晃降操。", 55),
            node(74, "高光", "谏守樊城", "止曹仁夜走，樊城得全。", 75, "sgy-e-fan"),
        ],
        "ending": "樊城参谋。后随曹丕。",
        "ping": "说降徐晃、谏守樊城是本书两次定城关目。",
    },
    "贾诩": {
        "rels_extra": [{"target": "曹丕", "type": "君臣", "role": "谋士"}],
        "plots": [
            ("第9回", "卓死，诩劝李傕郭汜等攻长安。"),
            ("第16回", "为张绣画策，连刘表；后降操。"),
            ("第59回", "教操作书间韩遂、马超。"),
            ("第68回", "讽袁绍、刘表立嗣之祸，操立曹丕。"),
        ],
        "ping": "立嗣见 [[曹丕]]。抹书见智计 [抹书反间](/sanguo/e/sgy-z-moji)。",
    },
}


def main() -> None:
    for cid, spec in PATCH.items():
        p = OUT / f"{cid}.md"
        raw = p.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(p)
        extra = spec.get("rels_extra") or spec.get("rels") or []
        if spec.get("rels"):
            fm["relations"] = spec["rels"]
        else:
            fm["relations"] = merge_rels(fm.get("relations") or [], extra)
        if spec.get("arc"):
            fm = set_arc(fm, spec["arc"])
        if spec.get("summary"):
            fm["summary"] = spec["summary"]
        if spec.get("ending"):
            fm["结局"] = spec["ending"]
        body = replace_rels_section(body, fm["relations"])
        body = replace_plot_section(body, spec["plots"])
        if spec.get("summary"):
            body = replace_identity(body, spec["summary"])
        if spec.get("ping"):
            body = replace_review(body, spec["ping"])
        dump_md(p, fm, body)
        print(f"  patch {cid} plot={len(spec['plots'])} rel={len(fm['relations'])}")


if __name__ == "__main__":
    main()
