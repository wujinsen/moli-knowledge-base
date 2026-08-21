#!/usr/bin/env python3
"""按回补关键情节 + 少量缺页。不覆盖已有正文骨架以外的评析。

用法: python scripts/seed_sanguo_plot_fill.py
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from _common import CHAR_DIR, parse_frontmatter

BOOK = "三国演义"
OUT = CHAR_DIR / BOOK


def dump_md(path: Path, fm: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n\n" + body.strip() + "\n"
    path.write_text(text, encoding="utf-8")


def rel_lines(rels: list[dict]) -> str:
    return "\n".join(f"- [[{r['target']}]]（{r['type']}）" for r in rels)


def plot_lines(plots: list[tuple[str, str]]) -> str:
    return "\n".join(f"- {ch}：{txt}" for ch, txt in plots)


def body_of(c: dict) -> str:
    extra = c.get("ping") or "情节据毛评本回目；关系见图谱。"
    return f"""## 身份

{c['summary']}

## 主要关系

{rel_lines(c['rels'])}

## 关键情节

{plot_lines(c['plots'])}

## 评析

{extra}
"""


def R(target: str, typ: str, role: str | None = None) -> dict:
    d: dict = {"target": target, "type": typ}
    if role:
        d["role"] = role
    return d


def node(chapter: int, stage: str, title: str, note: str, fortune: int, event: str | None = None) -> dict:
    d: dict = {
        "chapter": chapter,
        "stage": stage,
        "title": title,
        "note": note,
        "fortune": fortune,
    }
    if event:
        d["event"] = event
    return d


def set_arc(fm: dict, arc: list[dict]) -> dict:
    items = [(k, v) for k, v in fm.items() if k != "arc"]
    out: dict = {}
    placed = False
    for k, v in items:
        out[k] = v
        if k == "tags":
            out["arc"] = arc
            placed = True
    if not placed:
        out["arc"] = arc
    return out


def replace_plot_section(body: str, plots: list[tuple[str, str]]) -> str:
    block = "## 关键情节\n\n" + plot_lines(plots) + "\n"
    new, n = re.subn(
        r"## 关键情节\n\n.*?(?=\n## )",
        block + "\n",
        body,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("plot section replace failed")
    return new


NEW: list[dict] = [
    dict(
        id="华佗",
        aliases=["华元化", "华伦"],
        faction="群雄",
        gender="男",
        status="重要",
        first=15,
        trait="神医",
        ending="为操所疑，死于狱；青囊书焚。",
        summary="沛国谯人，字元化。愈周泰、为关羽刮骨；操患头风，疑剖脑，下狱死。",
        rels=[R("曹操", "敌对")],
        plots=[
            ("第15回", "虞翻荐之，一月而愈周泰金疮。"),
            ("第75回", "为关羽刮骨疗毒，下棋饮酒，坚辞百金。"),
            ("第78回", "操患头风，佗欲饮麻肺汤以利斧取风涎；操疑与关公情熟，下狱死。青囊书为吴押狱妻所焚。"),
        ],
        arc=[
            node(15, "出场", "愈周泰", "会稽荐至江东，投药一月而愈周泰十二枪。", 40),
            node(75, "高光", "刮骨疗毒", "樊城寨中为关羽刮骨，悉悉有声，公弈棋谈笑。", 80),
            node(78, "结局", "狱死焚书", "请砍开脑袋取风涎，操比吉平，死于狱；青囊书不传。", -90),
        ],
    ),
    dict(
        id="陈琳",
        aliases=["陈孔璋"],
        faction="汉廷",
        gender="男",
        status="重要",
        first=2,
        trait="文笔",
        ending="冀州破后降操，命为从事。",
        summary="广陵人。何进主簿，后为袁绍草讨操檄；冀州破，操赦其才。",
        rels=[R("何进", "君臣"), R("袁绍", "君臣"), R("曹操", "君臣")],
        plots=[
            ("第2回", "谏何进勿召外兵，进笑为懦夫之见。"),
            ("第22回", "为袁绍草檄声讨曹操；操见檄头风顿愈。名物见[[讨曹操檄]]。"),
            ("第32回", "冀州破被执。操责辱及祖父，琳曰「箭在弦上，不得不发」，赦为从事。"),
        ],
        arc=[
            node(2, "出场", "谏何进", "主簿谏召四方兵诛宦官，进不听。", 20),
            node(22, "高光", "草讨操檄", "檄传许都，操冷汗而头风愈。", 70),
            node(32, "结局", "箭在弦上", "被执，操怜才赦为从事。", 10),
        ],
    ),
    dict(
        id="董昭",
        aliases=["董公仁"],
        faction="曹魏",
        gender="男",
        status="重要",
        first=14,
        trait="定策",
        ending="随操迁许，后请尊魏公。",
        summary="济阴定陶人，字公仁。定移驾许都；后又请尊操为魏公、加九锡。",
        rels=[R("曹操", "君臣", "谋士"), R("荀彧", "同僚")],
        plots=[
            ("第14回", "曰「惟有移驾幸许都耳」。操自封大将军，昭为洛阳令。见智计 [迎帝都许](/sanguo/e/sgy-z-caijia)。"),
            ("第61回", "请尊操为魏公、加九锡；荀彧谏阻，昭曰「岂可以一人而阻众望」。"),
            ("第76回", "主簿献计，将孙权夹攻书射入樊城，使关羽回救荆州。"),
        ],
        arc=[
            node(14, "出场", "移驾许都", "食淡三十年，定策迎帝都许。", 70),
            node(61, "转", "请加九锡", "请尊魏公，荀彧饮药之祸由此起。", 40),
            node(76, "高光", "射书樊城", "献计射书宽樊城军心，促关羽回顾。", 50),
        ],
    ),
    dict(
        id="赵咨",
        aliases=[],
        faction="东吴",
        gender="男",
        status="重要",
        first=82,
        trait="不辱命",
        ending="使魏得封吴王九锡，袭汉中之请不行。",
        summary="中大夫，字德度。先主征吴时请权称臣使魏，对曹丕不辱命。",
        rels=[R("孙权", "君臣")],
        plots=[
            ("第82回", "请权上表称臣，使魏袭汉中。对丕称权聪明仁智雄略；丕封吴王、加九锡，却不助吴亦不助蜀。见智计 [孙权受九锡](/sanguo/e/sgy-z-jiuxi)。"),
        ],
        arc=[
            node(82, "出场", "请使魏", "先主兵盛，咨请称臣使魏袭汉中。", 40),
            node(82, "高光", "不辱君命", "对曹丕六事称权，丕叹使于四方。", 70),
            node(82, "结局", "九锡而混", "得吴王九锡，袭汉中不行。", 20),
        ],
    ),
    dict(
        id="秦宓",
        aliases=["秦子勑"],
        faction="蜀汉",
        gender="男",
        status="重要",
        first=65,
        trait="天辩",
        ending="天辩折张温，吴蜀通好。",
        summary="益州学士，字子勑。入川擢用；谏先主伐吴被囚；张温入川，论天折之。",
        rels=[R("刘备", "君臣"), R("诸葛亮", "同僚"), R("邓芝", "同僚")],
        plots=[
            ("第65回", "刘备领益州牧，秦宓与谯周等并皆擢用。"),
            ("第81回", "谏先主勿舍万乘徇小义，先主欲斩，众官请囚之；孔明上表救。"),
            ("第86回", "醉入邮亭，对张温问天有头耳足姓，反问天倾西北。见智计 [邓芝使吴](/sanguo/e/sgy-z-dengzhi)。"),
        ],
        arc=[
            node(65, "出场", "入川擢用", "西川平定，与谯周等六十余人并皆处用。", 30),
            node(81, "低谷", "谏伐吴被囚", "先主欲斩，孔明上表救，暂囚。", -20),
            node(86, "高光", "天辩", "邮亭难张温，满座皆惊。", 75),
        ],
    ),
]


# 已有页：只换关键情节；部分补 arc。
PATCH_PLOTS: dict[str, list[tuple[str, str]]] = {
    "荀彧": [
        ("第10回", "弃绍归操，操比为吾之子房。"),
        ("第14回", "劝奉天子以从众望；后又献二虎竞食、驱虎吞狼。见智计 [迎帝都许](/sanguo/e/sgy-z-caijia)。"),
        ("第61回", "谏操不进魏公，送空食盒，饮药而卒。"),
    ],
    "邓芝": [
        ("第65回", "西川平定，与吴懿、费祎等并皆擢用。"),
        ("第85回", "孔明安居平五路，选定邓芝使吴。见智计 [安居平五路](/sanguo/e/sgy-z-wulu)。"),
        ("第86回", "入吴油鼎不惧，说权绝魏连蜀；张温回聘，秦宓天辩，吴蜀通好。见智计 [邓芝使吴](/sanguo/e/sgy-z-dengzhi)。"),
    ],
    "诸葛亮": [
        ("第38回", "隆中对，定跨有荆益、联吴抗曹之策。"),
        ("第43回", "舌战群儒，张昭谓权中了孔明之计。见智计 [舌战群儒](/sanguo/e/sgy-z-shezhan)。"),
        ("第49回", "赤壁借东风。"),
        ("第85回", "安居平五路，遣将退去四路，留邓芝使吴。"),
        ("第87回", "七擒孟获。"),
        ("第95回", "挥泪斩马谡。"),
        ("第104回", "星落五丈原。"),
    ],
    "关羽": [
        ("第5回", "温酒斩华雄。"),
        ("第25回", "屯土山约三事，斩颜良诛文丑。"),
        ("第27回", "千里走单骑，过五关斩六将。"),
        ("第50回", "华容道义释曹操。"),
        ("第74回", "水淹七军，擒于禁斩庞德。"),
            ("第75回", "华佗刮骨，公谈笑弈棋。"),
        ("第77回", "败走麦城，遇害。"),
    ],
    "曹操": [
        ("第4回", "谋刺董卓不成，献刀。"),
        ("第14回", "移驾许都。见智计 [迎帝都许](/sanguo/e/sgy-z-caijia)。"),
        ("第21回", "煮酒论英雄。"),
        ("第26回", "表封关羽汉寿亭侯，羽挂印而去。见智计 [汉寿亭侯](/sanguo/e/sgy-z-hanshou)。"),
        ("第30回", "官渡破袁绍。"),
        ("第50回", "赤壁大败，华容道逃生。"),
        ("第78回", "疑华佗剖脑，下狱死之；旋病死洛阳。"),
    ],
    "邓艾": [
        ("第110回", "兖州刺史，乐嘉遇文鸯；与陈泰虚火退姜维于狄道。"),
        ("第117回", "偷度阴平，裹毡下摩天岭，取江油、绵竹。诸葛瞻父子死。"),
        ("第118回", "后主出降，艾受玉玺，汉亡。"),
        ("第119回", "卫瓘收缚；田续斩艾父子于绵竹。"),
    ],
    "钟会": [
        ("第110回", "中书侍郎，劝司马师自征淮南；师卒，劝昭还洛掌权。"),
        ("第117回", "得汉中，与邓艾争功，专打剑阁。"),
        ("第118回", "姜维来降，折箭结为兄弟，上表言艾反。"),
        ("第119回", "收艾后谋反，乱兵射杀。姜维自刎。"),
    ],
    "杨修": [
        ("第60回", "与张松舌辩，出示《孟德新书》，松过目成诵。"),
        ("第72回", "鸡肋、门内活等事，终为操所杀。操旋厚葬之。"),
    ],
    "姜维": [
        ("第92回", "天水姜维归孔明。"),
        ("第117回", "守剑阁，邓艾阴平抄后。"),
        ("第118回", "奉敕降钟会，附耳定计，欲复汉室。"),
        ("第119回", "与钟会谋反事败，自刎。"),
    ],
    "谯周": [
        ("第65回", "西川平定，与秦宓等并皆擢用。"),
            ("第80回", "与众官请刘备即帝位。"),
        ("第118回", "劝后主降魏，作降书；北地王刘谌痛骂。"),
    ],
}

PATCH_ARC: dict[str, list[dict]] = {
    "邓艾": [
        node(110, "出场", "乐嘉狄道", "破淮南文鸯，虚火退姜维。", 50),
        node(117, "高光", "阴平入蜀", "裹毡下岭，取江油绵竹。", 90),
        node(118, "转", "受降成都", "后主出降，艾专权，昭疑之。", 40, "sgy-e-guiyi"),
        node(119, "结局", "绵竹被斩", "卫瓘收缚，田续报仇斩之。", -85),
    ],
    "钟会": [
        node(110, "出场", "赞画淮南", "劝司马师自征；又劝昭还洛。", 40),
        node(117, "高光", "汉中争功", "得汉中，轻邓艾阴平之计。", 70),
        node(119, "结局", "成都被杀", "收艾后与姜维谋反，乱箭射杀。", -90, "sgy-e-guiyi"),
    ],
    "杨修": [
        node(60, "出场", "难张松", "主簿与张松辩，出示孟德新书。", 40),
        node(72, "结局", "鸡肋见杀", "才捷为操所忌，斜谷被杀。", -80),
    ],
}


def fm_of(c: dict) -> dict:
    fm: dict = {
        "id": c["id"],
        "type": "character",
        "name": c["id"],
        "aliases": c["aliases"],
        "gender": c["gender"],
        "book": BOOK,
        "faction": c["faction"],
        "first_appear": f"第{c['first']}回",
        "status": c["status"],
        "tags": [c["faction"]],
        "arc": c["arc"],
        "relations": c["rels"],
        "summary": c["summary"],
        "性格": c["trait"],
        "结局": c["ending"],
    }
    if c["id"] == "陈琳":
        fm["关键物品"] = ["讨曹操檄"]
    return fm


def main() -> None:
    for c in NEW:
        p = OUT / f"{c['id']}.md"
        if p.exists():
            print(f"  skip exists {c['id']}")
            continue
        dump_md(p, fm_of(c), body_of(c))
        print(f"  wrote {c['id']}")

    for cid, plots in PATCH_PLOTS.items():
        p = OUT / f"{cid}.md"
        raw = p.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(p)
        new_body = replace_plot_section(body, plots)
        if cid in PATCH_ARC and not fm.get("arc"):
            fm = set_arc(fm, PATCH_ARC[cid])
            dump_md(p, fm, new_body)
        else:
            # 只换情节段，不动已有 YAML（诸葛亮/关羽等字段多）
            m = re.match(r"^---\n.*?\n---\n", raw, flags=re.S)
            if not m:
                raise SystemExit(f"no frontmatter {cid}")
            p.write_text(m.group(0) + "\n" + new_body.strip() + "\n", encoding="utf-8")
        print(f"  patch {cid}")


if __name__ == "__main__":
    main()
