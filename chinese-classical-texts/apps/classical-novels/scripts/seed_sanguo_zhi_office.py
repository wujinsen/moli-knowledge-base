#!/usr/bin/env python3
"""续补三国智计谱：职官 / 外交类（不套三十六计）。

只写新页，并改相邻 prev/next。不改正文。
运行：python scripts/seed_sanguo_zhi_office.py
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "content" / "events" / "三国演义"

ROWS: list[dict] = [
    {
        "id": "sgy-z-caijia",
        "title": "迎帝都许",
        "aliases": ["移驾幸许都"],
        "planner": "荀彧、董昭",
        "kind": "职官",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "术",
        "related": "",
        "chapters": [14],
        "locations": ["许昌", "洛阳"],
        "characters": ["曹操", "荀彧", "汉献帝"],
        "summary": "荀彧劝奉天子；董昭定移驾许都。操自封大将军，朝廷大务先禀操。",
        "source": "014.md",
        "body": """## 结论

荀彧曰「奉天子以从众望，不世之略」。董昭曰「惟移驾幸许都为上策」。帝不敢不从；操自封大将军武平侯，「朝廷大务，先禀曹操，然后方奏天子」（第14回）。

## 出处

第14回回目「曹孟德移驾幸许都　吕奉先乘夜袭徐郡」。同回稍后荀彧方献「二虎竞食」「驱虎吞狼」，用的就是这套诏命。职官提前称[[丞相]]见职官纵切。

## 史/演

奉迎献帝都许有史核。小说把荀彧、董昭对白与「大权皆归」写实，属演义铺叙。不把「挟天子」写成三十六计空名。

## 道/术

以天子诏命号令州郡，标 **术**。计 **成**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-caijia](/sanguo/zhi?focus=sgy-z-caijia)
- 下一计（同回）：[/sanguo/e/sgy-z-erhu](/sanguo/e/sgy-z-erhu)
- 职官：[/sanguo/topics/职官](/sanguo/topics/职官) · [[丞相]]
- [[曹操]] · [[荀彧]] · [[汉献帝]]
""",
    },
    {
        "id": "sgy-z-yidai",
        "title": "衣带诏",
        "aliases": ["董国舅内阁受诏"],
        "planner": "汉献帝",
        "kind": "职官",
        "outcome": "败",
        "layer": "演",
        "moral": "义",
        "related": "",
        "chapters": [20],
        "locations": ["许昌"],
        "characters": ["汉献帝", "董承", "曹操", "刘备"],
        "summary": "献帝血诏缝衣带赐董承，图操。后事泄，承等被夷。",
        "source": "020.md",
        "body": """## 结论

献帝「咬破指尖，以血写之」，缝于玉带紫锦衬内赐董承。诏责操「敕赏封罚，不由朕主」，命「殄灭奸党」（第20回）。后事泄，计败。

## 出处

第20回回目「曹阿瞒许田打围　董国舅内阁受诏」。操路截解带，「国舅受此衣带，莫非其中有谋乎？」承归拆衬得血诏。名物见 [[衣带诏]]；署名身份见 [[左将军]]。

## 史/演

衣带密诏是演义关目（名物页已标）。不写成陈寿纪传。

## 道/术

天子讨贼近义；事不成，标 **败**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-yidai](/sanguo/zhi?focus=sgy-z-yidai)
- 名物：[/sanguo/i/衣带诏](/sanguo/i/衣带诏) · 职官 [[左将军]]
- [[汉献帝]] · [[董承]] · [[曹操]] · [[刘备]]
""",
    },
    {
        "id": "sgy-z-hanshou",
        "title": "汉寿亭侯",
        "aliases": ["挂印封金"],
        "planner": "曹操",
        "kind": "职官",
        "outcome": "败",
        "layer": "史核演饰",
        "moral": "术",
        "related": "sgy-e-wuguan",
        "chapters": [26],
        "locations": ["许昌"],
        "characters": ["曹操", "关羽"],
        "summary": "操表封关羽为汉寿亭侯以爵禄縻之；羽封金悬印而去。",
        "source": "026.md",
        "body": """## 结论

操「表奏朝廷，封云长为汉寿亭侯，铸印送关公」。云长辞曹，「将累次所受金银，一一封置库中，悬汉寿亭侯印于堂上」（第26回）。爵禄未留住。

## 出处

第26回回目「袁本初败兵折将　关云长挂印封金」。汉寿是县名、亭侯是爵级，见 [[汉寿亭侯]]；印见 [[汉寿亭侯印]]。嘉靖有改铸「寿亭侯」关目，毛本无，不倒灌。

## 史/演

封汉寿亭侯有史核；挂印封金、过关斩将是演义关目。

## 道/术

以印绶縻人，标 **术**。关羽不背桃园之盟，计 **败**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-hanshou](/sanguo/zhi?focus=sgy-z-hanshou)
- 战役：[/sanguo/campaign?event=sgy-e-wuguan](/sanguo/campaign?event=sgy-e-wuguan)
- 职官 [[汉寿亭侯]] · 名物 [[汉寿亭侯印]] · [[关羽崇拜]]
- [[曹操]] · [[关羽]]
""",
    },
    {
        "id": "sgy-z-shezhan",
        "title": "舌战群儒",
        "aliases": ["诸葛亮舌战群儒"],
        "planner": "诸葛亮",
        "kind": "外交",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "sgy-e-chibi",
        "chapters": [43],
        "locations": ["柴桑"],
        "characters": ["诸葛亮", "鲁肃", "孙权", "张昭", "顾雍"],
        "summary": "孔明驳张昭等主降；张昭谓权「中了孔明之计」。鼎足之议始定。",
        "source": "043.md",
        "body": """## 结论

回目「诸葛亮舌战群儒　鲁子敬力排众议」。孔明难倒张昭、虞翻、步骘、薛综、陆绩等；黄盖止斗口。权曰「非刘豫州莫与当曹操者」。张昭曰「中了孔明之计也」（第43回）。

## 出处

第43回。鲁肃先说「众人皆可降曹操，惟将军不可降」。孔明对权：「荆、吴之势强，而鼎足之形成矣。」同回顾雍劝听子布，权仍沉吟，下回方定。

## 史/演

孙刘联合抗曹有史核；柴桑舌战场面是演义（与戏曲说唱同源）。不套纵横家「三十六计」空名。

## 道/术

拒降、讨操、守盟近义。计 **成**（驳倒主降；决策在第44回周瑜处收束）。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-shezhan](/sanguo/zhi?focus=sgy-z-shezhan)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- [[诸葛亮]] · [[鲁肃]] · [[孙权]] · [[张昭]] · [[顾雍]]
""",
    },
    {
        "id": "sgy-z-jiuxi",
        "title": "孙权受九锡",
        "aliases": ["孙权降魏受九锡", "赵咨使魏"],
        "planner": "赵咨",
        "kind": "外交",
        "outcome": "混",
        "layer": "史核演饰",
        "moral": "术",
        "related": "",
        "chapters": [82],
        "locations": ["许昌"],
        "characters": ["孙权", "曹丕", "张昭"],
        "summary": "赵咨请权上表称臣，使魏袭汉中。丕封权为吴王，加九锡，却不助吴攻蜀。",
        "source": "082.md",
        "body": """## 结论

赵咨曰「主公可作一表，某愿为使，往见魏帝曹丕，陈说利害，使袭汉中」。权「写表称臣」。咨不辱命；丕「封孙权为吴王，加九锡」，却从刘晔之对而「不助吴，亦不助蜀」（第82回）。

## 出处

第82回回目「孙权降魏受九锡　先主征吴赏六军」。咨对「屈身于陛下，是其略也」。邢贞捧册至吴。不把此计写成「借刀」「隔岸」等后起空名。

## 史/演

孙权受魏封吴王、加九锡有史核。赵咨应对与「使袭汉中」对白是演义铺叙。

## 道/术

称臣换爵、图借魏兵，标 **术**。得王位九锡为成，袭汉中之请不行，标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-jiuxi](/sanguo/zhi?focus=sgy-z-jiuxi)
- [[孙权]] · [[曹丕]] · [[张昭]]
""",
    },
    {
        "id": "sgy-z-wulu",
        "title": "安居平五路",
        "aliases": ["诸葛亮安居平五路"],
        "planner": "诸葛亮",
        "kind": "职官",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "",
        "chapters": [85],
        "locations": ["成都"],
        "characters": ["诸葛亮", "刘禅", "邓芝", "司马懿"],
        "summary": "曹丕用司马懿五路伐蜀。孔明称病，实已遣将退去四路，并选定邓芝使吴。",
        "source": "085.md",
        "body": """## 结论

回目「刘先主遗诏托孤儿　诸葛亮安居平五路」。后主见孔明「独倚竹杖，在小池边观鱼」。孔明曰四路「臣已皆退去了也。止有孙权这一路兵，臣已有退之之计」，因留[[邓芝]]为使（第85回）。

## 出处

第85回。司马懿献五路：轲比能、孟获、孙权、孟达、曹真。孔明调马超、魏延、李严、赵云等，是职官遣将，不是阵上奇谋。使吴见下一计。

## 史/演

先主托孤、后主即位有史核。五路并进与观鱼不出是演义关目。

## 道/术

守土、选使通好近义。计 **成**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-wulu](/sanguo/zhi?focus=sgy-z-wulu)
- 下一计：[/sanguo/e/sgy-z-dengzhi](/sanguo/e/sgy-z-dengzhi)
- 职官：[/sanguo/topics/职官](/sanguo/topics/职官)
- [[诸葛亮]] · [[刘禅]] · [[邓芝]] · [[司马懿]]
""",
    },
    {
        "id": "sgy-z-dengzhi",
        "title": "邓芝使吴",
        "aliases": ["说东吴", "吴蜀通好"],
        "planner": "诸葛亮、邓芝",
        "kind": "外交",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "义",
        "related": "",
        "chapters": [86],
        "locations": ["成都"],
        "characters": ["邓芝", "诸葛亮", "孙权", "张昭"],
        "summary": "邓芝入吴，油鼎不惧，说权绝魏连蜀。张温回聘，秦宓天辩，吴蜀通好。",
        "source": "086.md",
        "body": """## 结论

张昭欲烹邓芝。芝曰「上国天使，不拜小邦之主」，说「二国连和，共为唇齿」。权「意已决」。张温入川，秦宓论天；「自此吴、蜀通好」（第86回）。

## 出处

第86回回目「难张温秦宓逞天辩　破曹丕徐盛用火攻」。邓芝先至在同回前幅。遣使在第85回末。不把通好写成「远交近攻」空名。

## 史/演

夷陵后蜀吴复盟有史核。油鼎、秦宓问天是演义铺叙。

## 道/术

捐旧怨、结唇齿近义。计 **成**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-dengzhi](/sanguo/zhi?focus=sgy-z-dengzhi)
- 上一计：[/sanguo/e/sgy-z-wulu](/sanguo/e/sgy-z-wulu)
- [[邓芝]] · [[诸葛亮]] · [[孙权]] · [[张昭]]
""",
    },
    {
        "id": "sgy-z-zhabing",
        "title": "诈病赚曹爽",
        "aliases": ["司马懿诈病赚曹爽"],
        "planner": "司马懿",
        "kind": "职官",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "术",
        "related": "",
        "chapters": [106, 107],
        "locations": ["洛阳"],
        "characters": ["司马懿", "曹爽", "曹睿"],
        "summary": "懿受太傅虚号后诈病，李胜来探，耳聋饮汤。爽谒高平陵，懿闭城夺兵权，斩爽夷族。",
        "source": "106.md",
        "body": """## 结论

回目「公孙渊兵败死襄平　司马懿诈病赚曹爽」。爽奏加懿太傅，夺其兵权。懿对李胜佯聋，汤流满襟。爽出谒高平陵，懿起兵；第107回爽纳印，斩于市曹，灭三族。

## 出处

第106–107回。第107回回目「魏主政归司马氏」。何晏劝爽「大权不可委托他人」；桓范谏「不宜兄弟皆出」。不把此计写成「笑里藏刀」等后起空名。

## 史/演

高平陵之变有史核。诈病、李胜问答是演义铺叙。

## 道/术

夺兵权、夷三族，标 **术**。计 **成**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-zhabing](/sanguo/zhi?focus=sgy-z-zhabing)
- [[司马懿]] · [[曹爽]] · [[曹睿]]
""",
    },
]

NEIGHBORS = {
    "sgy-z-lianhuan-diao": {"next": "sgy-z-caijia"},
    "sgy-z-erhu": {"prev": "sgy-z-caijia"},
    "sgy-z-quhu": {"next": "sgy-z-yidai"},
    "sgy-z-wuchao": {"prev": "sgy-z-hanshou"},
    "sgy-z-bowang": {"next": "sgy-z-shezhan"},
    "sgy-z-jianggan": {"prev": "sgy-z-shezhan"},
    "sgy-z-shuiyan": {"next": "sgy-z-jiuxi"},
    "sgy-z-lianying": {"prev": "sgy-z-jiuxi", "next": "sgy-z-wulu"},
    "sgy-z-kongcheng": {"prev": "sgy-z-dengzhi"},
    "sgy-z-jinnang": {"next": "sgy-z-zhabing"},
}


def yaml_list(key: str, items: list) -> str:
    if not items:
        return f"{key}: []\n"
    lines = [f"{key}:"]
    for x in items:
        lines.append(f"- {x}")
    return "\n".join(lines) + "\n"


def write_row(row: dict, prev: str, nxt: str) -> None:
    loc = yaml_list("locations", row["locations"])
    chs = yaml_list("chapters", row["chapters"])
    chars = yaml_list("characters", row["characters"])
    aliases = yaml_list("aliases", row["aliases"])
    related = f"related_event: {row['related']}\n" if row["related"] else ""
    prev_s = f"prev: {prev}\n" if prev else ""
    nxt_s = f"next: {nxt}\n" if nxt else ""
    fm = f"""---
id: {row['id']}
type: event
book: 三国演义
subtype: stratagem
title: {row['title']}
{aliases}planner: {row['planner']}
stratagem_kind: {row['kind']}
outcome: {row['outcome']}
layer: {row['layer']}
moral: {row['moral']}
{related}{chs}{loc}{chars}{prev_s}{nxt_s}tags:
- 智计
- {row['kind']}
summary: {row['summary']}
source: chapters/三国演义/{row['source']}
---

{row['body'].rstrip()}
"""
    path = OUT / f"{row['id']}.md"
    path.write_text(fm, encoding="utf-8")
    print(f"  wrote {path.name}")


def patch_neighbor(eid: str, *, prev: str | None = None, next: str | None = None) -> None:
    path = OUT / f"{eid}.md"
    text = path.read_text(encoding="utf-8")
    if prev is not None:
        if "\nprev:" in text:
            text = __import__("re").sub(r"^prev: .*$", f"prev: {prev}", text, count=1, flags=__import__("re").M)
        else:
            text = text.replace("\ntags:", f"\nprev: {prev}\ntags:", 1)
    if next is not None:
        if "\nnext:" in text:
            text = __import__("re").sub(r"^next: .*$", f"next: {next}", text, count=1, flags=__import__("re").M)
        else:
            # jinnang has prev then tags
            if "\nprev:" in text and "\nnext:" not in text:
                text = __import__("re").sub(
                    r"^(prev: .*)$",
                    rf"\1\nnext: {next}",
                    text,
                    count=1,
                    flags=__import__("re").M,
                )
            else:
                text = text.replace("\ntags:", f"\nnext: {next}\ntags:", 1)
    path.write_text(text, encoding="utf-8")
    print(f"  patch {eid}")


def main() -> None:
    chain_prev = {
        "sgy-z-caijia": "sgy-z-lianhuan-diao",
        "sgy-z-yidai": "sgy-z-quhu",
        "sgy-z-hanshou": "sgy-z-yidai",
        "sgy-z-shezhan": "sgy-z-bowang",
        "sgy-z-jiuxi": "sgy-z-shuiyan",
        "sgy-z-wulu": "sgy-z-lianying",
        "sgy-z-dengzhi": "sgy-z-wulu",
        "sgy-z-zhabing": "sgy-z-jinnang",
    }
    chain_next = {
        "sgy-z-caijia": "sgy-z-erhu",
        "sgy-z-yidai": "sgy-z-hanshou",
        "sgy-z-hanshou": "sgy-z-wuchao",
        "sgy-z-shezhan": "sgy-z-jianggan",
        "sgy-z-jiuxi": "sgy-z-lianying",
        "sgy-z-wulu": "sgy-z-dengzhi",
        "sgy-z-dengzhi": "sgy-z-kongcheng",
        "sgy-z-zhabing": "",
    }
    for row in ROWS:
        write_row(row, chain_prev[row["id"]], chain_next[row["id"]])
    for eid, spec in NEIGHBORS.items():
        patch_neighbor(eid, prev=spec.get("prev"), next=spec.get("next"))
    print(f"{len(ROWS)} office/diplomacy stratagems → {OUT}")


if __name__ == "__main__":
    main()
