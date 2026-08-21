#!/usr/bin/env python3
"""封神演义 · 法宝种子 + 十绝/诛仙/万仙阵 JSON。不改正文。截教仙不建 monster。"""
from __future__ import annotations

import json
from pathlib import Path

from _common import CONTENT, DATA_DIR

BOOK = "封神演义"
ART = CONTENT / "artifacts" / BOOK
TOP = CONTENT / "topics" / BOOK
CHAR = CONTENT / "characters" / BOOK
ZHEN = DATA_DIR / "封神演义.zhen.json"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def art(
    *,
    id: str,
    typ: str,
    owner: str,
    maker: str,
    first: str,
    appear: list[str],
    abilities: list[str],
    summary: str,
    body: str,
    tags: list[str],
    relations: list[dict] | None = None,
    counters: list[str] | None = None,
    category: str = "法宝",
) -> None:
    rels = relations or [{"target": owner, "type": "拥有"}]
    rel_yaml = "\n".join(
        f"  - {{ target: {r['target']}, type: {r['type']}"
        + (f', note: "{r["note"]}"' if r.get("note") else "")
        + " }"
        for r in rels
    )
    ab = ", ".join(abilities)
    ap = ", ".join(appear)
    tg = ", ".join(tags)
    ctr = ", ".join(counters or [])
    extra = f"counters: [{ctr}]\n" if counters else ""
    write(
        ART / f"{id}.md",
        f"""---
id: {id}
type: {typ}
name: {id}
book: {BOOK}
category: {category}
maker: {maker}
owner: {owner}
abilities: [{ab}]
{extra}relations:
{rel_yaml}
first_appear: {first}
appear_in: [{ap}]
tags: [{tg}]
summary: {summary}
---

{body}
""",
    )


def patch_keepsakes(char_id: str, items: list[str]) -> None:
    p = CHAR / f"{char_id}.md"
    if not p.exists():
        return
    text = p.read_text(encoding="utf-8")
    if "关键物品:" in text:
        return
    text = text.replace(
        "weight:",
        "关键物品:\n" + "\n".join(f"- {x}" for x in items) + "\nweight:",
        1,
    )
    p.write_text(text, encoding="utf-8")


def seed_artifacts() -> None:
    art(
        id="乾坤圈",
        typ="weapon",
        owner="哪吒",
        maker="太乙真人",
        first="第12回",
        appear=["第12回", "第13回", "第14回", "第49回"],
        abilities=["击人"],
        tags=["哪吒", "乾元山"],
        summary="哪吒出世右腕金镯。本页是封神法宝，不是西游哪吒六般兵器。",
        relations=[
            {"target": "太乙真人", "type": "制造"},
            {"target": "哪吒", "type": "拥有"},
        ],
        body="""## 出处

第12回：灵珠子化身，右手套一金镯，金镯是乾坤圈（第12回）。第13回石矶接住此圈；第14回豹皮囊中再付。

## 相关

- [[哪吒]] · [[太乙真人]] · [[哪吒成道]]
""",
    )
    art(
        id="混天绫",
        typ="talisman",
        owner="哪吒",
        maker="太乙真人",
        first="第12回",
        appear=["第12回", "第13回", "第14回"],
        abilities=["搅水", "裹人"],
        tags=["哪吒", "乾元山"],
        summary="哪吒肚上红绫。九湾河洗澡搅动东海。本页不是西游兵器。",
        relations=[
            {"target": "太乙真人", "type": "制造"},
            {"target": "哪吒", "type": "拥有"},
        ],
        body="""## 出处

第12回：肚上红绫名曰混天绫，蘸九湾河洗澡，晃动水晶宫（第12回）。第13回石矶袖迎收去。

## 相关

- [[哪吒]] · [[太乙真人]] · [[哪吒成道]]
""",
    )
    art(
        id="风火轮",
        typ="implement",
        owner="哪吒",
        maker="太乙真人",
        first="第14回",
        appear=["第14回", "第49回"],
        abilities=["飞行"],
        tags=["哪吒", "莲花化身"],
        summary="莲花化身后太乙所赐脚踏风火二轮。本页不是西游金兜洞火轮儿。",
        relations=[
            {"target": "太乙真人", "type": "赠与"},
            {"target": "哪吒", "type": "拥有"},
        ],
        body="""## 出处

第14回：太乙赐脚踏风火二轮，另授灵符秘诀（第14回）。第49回哪吒登轮保武王入红沙阵。

## 相关

- [[哪吒]] · [[太乙真人]] · [十绝阵](/fengshen/topics/十绝阵)
""",
    )
    art(
        id="火尖枪",
        typ="weapon",
        owner="哪吒",
        maker="太乙真人",
        first="第14回",
        appear=["第14回", "第49回"],
        abilities=["刺击"],
        tags=["哪吒"],
        summary="莲花化身后太乙所授火尖。本页不是西游哪吒火尖枪。",
        relations=[
            {"target": "太乙真人", "type": "赠与"},
            {"target": "哪吒", "type": "拥有"},
        ],
        body="""## 出处

第14回：真人传哪吒火尖（第14回）。第49回红沙阵前提火尖。

## 相关

- [[哪吒]] · [[太乙真人]]
""",
    )
    art(
        id="九龙神火罩",
        typ="container",
        owner="太乙真人",
        maker="太乙真人",
        first="第13回",
        appear=["第13回", "第46回"],
        abilities=["罩人", "三昧火"],
        tags=["太乙真人", "十绝阵"],
        summary="太乙炼石矶、破化血阵所用罩。九条火龙盘绕。",
        relations=[
            {"target": "太乙真人", "type": "拥有"},
            {"target": "哪吒", "type": "赠与", "note": "第13回尚不传哪吒"},
        ],
        body="""## 出处

第13回：太乙抛罩炼石矶，现顽石真形（第13回）。第46回罩孙良，破化血阵。

## 相关

- [[太乙真人]] · [[哪吒]] · [十绝阵](/fengshen/topics/十绝阵)
""",
    )
    art(
        id="困仙绳",
        typ="talisman",
        owner="惧留孙",
        maker="惧留孙",
        first="第45回",
        appear=["第45回"],
        abilities=["缚人"],
        tags=["十绝阵", "地烈阵"],
        summary="惧留孙破地烈阵，命黄巾力士将赵江提往芦篷。底本作困仙绳。",
        body="""## 出处

第45回：惧留孙入地烈阵，取困仙绳令黄巾力士将赵江拿在芦篷（第45回）。

## 相关

- [十绝阵](/fengshen/topics/十绝阵) · [第45回](/fengshen/read/45)
""",
    )
    art(
        id="遁龙桩",
        typ="talisman",
        owner="文殊广法天尊",
        maker="未详",
        first="第14回",
        appear=["第14回", "第45回"],
        abilities=["缚人"],
        tags=["十绝阵", "天绝阵"],
        summary="又名七宝金莲。第14回困哪吒；第45回缚秦完。",
        body="""## 出处

第14回：文殊广法天尊袖中取遁龙桩，又名七宝金莲，套哪吒金圈（第14回）。第45回望空一撒，将秦完遁住，开杀戒。

## 相关

- [[哪吒]] · [十绝阵](/fengshen/topics/十绝阵)
""",
    )
    art(
        id="定风珠",
        typ="talisman",
        owner="慈航道人",
        maker="未详",
        first="第45回",
        appear=["第45回", "第46回"],
        abilities=["定风"],
        tags=["十绝阵", "风吼阵"],
        summary="破风吼阵所借之珠。顶上有珠则黑风不至。",
        relations=[{"target": "慈航道人", "type": "拥有"}],
        body="""## 出处

第45回：西岐要破风吼阵，取定风珠（第45回）。第46回慈航顶上有定风珠，风吼阵黑风不能至，再祭清净琉璃瓶吸董全。

## 相关

- [[清净琉璃瓶]] · [十绝阵](/fengshen/topics/十绝阵)
""",
    )
    art(
        id="清净琉璃瓶",
        typ="container",
        owner="慈航道人",
        maker="未详",
        first="第46回",
        appear=["第46回"],
        abilities=["吸入"],
        tags=["十绝阵", "风吼阵"],
        summary="慈航破风吼阵，命黄巾力士将瓶底朝天，吸董全入瓶。",
        counters=["风吼阵"],
        body="""## 出处

第46回：慈航将清净琉璃瓶祭於空中，瓶中黑气一声响，将董全吸在瓶中（第46回）。

## 相关

- [[定风珠]] · [十绝阵](/fengshen/topics/十绝阵)
""",
    )
    art(
        id="番天印",
        typ="weapon",
        owner="广成子",
        maker="未详",
        first="第46回",
        appear=["第46回", "第51回", "第64回"],
        abilities=["击顶"],
        tags=["十绝阵", "金光阵"],
        summary="底本作番天印。广成子破金光阵打碎镜子；后殷郊亦祭此印。",
        body="""## 出处

第46回：广成子暗将番天印自八卦仙衣底下打出，打碎金光镜子，复打中金光圣母脑门（第46回）。第64回殷郊祭印打广成子。

## 相关

- [十绝阵](/fengshen/topics/十绝阵) · [第46回](/fengshen/read/46)
""",
    )
    art(
        id="太极图",
        typ="talisman",
        owner="老子",
        maker="老子",
        first="第48回",
        appear=["第48回", "第77回"],
        abilities=["收魂", "化桥"],
        tags=["十绝阵", "落魂阵", "诛仙阵"],
        summary="赤精子借来破落魂阵。第77回老子抖开化金桥，入陷仙门。",
        relations=[
            {"target": "老子", "type": "拥有"},
            {"target": "赤精子", "type": "赠与", "note": "暂借破阵"},
        ],
        body="""## 出处

第48回：赤精子破了落魂阵，取回太极图，送还玄都洞（第48回）。第77回老子将太极图抖开，化一座金挢，入陷仙门（第77回）。底本「挢」不改桥。

## 相关

- [十绝阵](/fengshen/topics/十绝阵) · [诛仙阵](/fengshen/topics/诛仙阵) · [第48回](/fengshen/read/48)
""",
    )
    art(
        id="五火七禽扇",
        typ="implement",
        owner="道德真君",
        maker="未详",
        first="第49回",
        appear=["第49回"],
        abilities=["五火", "焚形"],
        tags=["十绝阵", "红水阵"],
        summary="五火合成、七禽翎。道德真君一扇，王奕化红灰。",
        counters=["红水阵"],
        body="""## 出处

第49回：道德真君取五火七禽扇，五火合成，七禽翎上有符印，照王奕一扇，化一阵红灰（第49回）。

## 相关

- [十绝阵](/fengshen/topics/十绝阵) · [第49回](/fengshen/read/49)
""",
    )
    art(
        id="陆压葫芦",
        typ="container",
        owner="陆压",
        maker="陆压",
        first="第48回",
        appear=["第48回"],
        abilities=["取首"],
        tags=["十绝阵", "烈阵"],
        summary="陆压破烈阵：葫芦内一线毫光，现有眉有目之物，钉白天君泥丸宫。原文未另起飞刀专名。",
        body="""## 出处

第48回：陆压在三火中托葫芦，一线毫光上现一物，长有七寸，有眉有目，钉住白天君泥丸宫；宝贝转身，白礼首级落下（第48回）。不另起通行「飞刀」专名。

## 相关

- [十绝阵](/fengshen/topics/十绝阵) · [[钉头七箭书]]
""",
    )
    art(
        id="定海珠",
        typ="talisman",
        owner="赵公明",
        maker="未详",
        first="第47回",
        appear=["第47回", "第48回", "第84回"],
        abilities=["击人"],
        tags=["赵公明", "截教", "万仙阵"],
        summary="二十四颗。第47回萧升金钱收去。第84回燃灯用以打死金灵圣母。",
        relations=[
            {"target": "赵公明", "type": "拥有"},
            {"target": "萧升", "type": "盗取", "note": "第47回金钱落下"},
        ],
        body="""## 出处

第47回：赵公明取出定海珠，珠有二十四颗（第47回）。萧升发金钱，曹宝抢了定海珠。第84回燃灯将定海珠把金灵圣母打死（第84回）。未建金灵圣母人物页。

## 相关

- [[金蛟剪]] · [万仙阵](/fengshen/topics/万仙阵) · [阐截两教](/fengshen/topics/阐截两教)
""",
    )
    art(
        id="金蛟剪",
        typ="weapon",
        owner="云霄",
        maker="未详",
        first="第47回",
        appear=["第47回", "第48回", "第50回"],
        abilities=["剪坐骑"],
        tags=["三霄", "赵公明"],
        summary="赵公明往三仙岛借妹之金蛟剪。公明遗命用道服包定留给三妹。",
        relations=[
            {"target": "云霄", "type": "拥有"},
            {"target": "赵公明", "type": "赠与", "note": "暂借"},
        ],
        body="""## 出处

第47回：赵公明往三仙岛妹子处借金蛟剪，欲复夺定海珠（第47回）。第48回遗命将金蛟剪连袍服包住留给云霄诸妹。

## 相关

- [[定海珠]] · [[混元金斗]]
""",
    )
    art(
        id="钉头七箭书",
        typ="talisman",
        owner="陆压",
        maker="陆压",
        first="第48回",
        appear=["第48回", "第49回"],
        abilities=["咒杀"],
        tags=["赵公明", "陆压"],
        summary="陆压付子牙：西山立草人，书赵公明三字，拜至二十一日。不是商周巫蛊信史。",
        relations=[
            {"target": "陆压", "type": "制造"},
            {"target": "姜子牙", "type": "赠与"},
        ],
        body="""## 出处

第48回：陆压揭开花篮取出一幅书，有符印口诀；子牙往西山结草人，身上书赵公明三字（第48回）。第49回公明死。

## 相关

- [[姜子牙]] · [[陆压葫芦]] · [第48回](/fengshen/read/48)
""",
    )
    art(
        id="打神鞭",
        typ="weapon",
        owner="姜子牙",
        maker="元始天尊",
        first="第40回",
        appear=["第40回", "第42回", "第84回"],
        abilities=["打神"],
        tags=["姜子牙", "玉虚", "万仙阵"],
        summary="玉虚所赐。二十六节，节上符印。只打神，打不得仙、打不得人。第84回万仙阵中任意施为。",
        relations=[
            {"target": "元始天尊", "type": "赠与"},
            {"target": "姜子牙", "type": "拥有"},
        ],
        body="""## 出处

第40回：子牙使打神鞭，此鞭只打的神打不得仙，打不得人；四天王乃释门中人，打不得，被混元珍珠伞收去（第40回）。第42回鞭打鞭，打断闻仲雌雄鞭。第84回万仙阵中子牙祭打神鞭，任意施为（第84回）。

## 相关

- [[姜子牙]] · [[元始天尊]] · [[闻仲]] · [万仙阵](/fengshen/topics/万仙阵)
""",
    )
    art(
        id="混元金斗",
        typ="container",
        owner="云霄",
        maker="未详",
        first="第50回",
        appear=["第50回", "第99回"],
        abilities=["装宝", "转劫"],
        tags=["三霄", "天河阵"],
        summary="三霄黄河阵所掌。第99回封坑三姑娘：混元金斗即人间之净桶。不是十绝阵。",
        body="""## 出处

第50回：叁姑计摆黄河阵，镇洞之宝装在混元金斗内（第50–51回）。第99回封云霄、琼霄、碧霄掌混元金斗。

## 相关

- [[金蛟剪]] · [封神榜](/fengshen/bang) · [第50回](/fengshen/read/50)
""",
    )
    art(
        id="诛仙剑",
        typ="weapon",
        owner="通天教主",
        maker="分宝岩",
        first="第73回",
        appear=["第73回", "第77回", "第78回", "第84回"],
        abilities=["倒悬门上", "剑光"],
        tags=["诛仙阵", "四剑"],
        summary="四剑之一。正东诛仙门。鸿钧分宝岩所出，通天付多宝摆阵。不是商周兵器。",
        relations=[
            {"target": "通天教主", "type": "拥有"},
            {"target": "多宝道人", "type": "赠与", "note": "第73回付与摆阵"},
        ],
        body="""## 出处

第73回：通天教主曰，此剑有四名，一曰诛仙剑（第73回）。第77回正东上挂一口诛仙剑。第78回元始进诛仙门，广成子摘去诛仙剑。第84回广成子祭起诛仙剑罩万仙阵。

## 相关

- [[戮仙剑]] · [[陷仙剑]] · [[绝仙剑]] · [诛仙阵](/fengshen/topics/诛仙阵)
""",
    )
    art(
        id="戮仙剑",
        typ="weapon",
        owner="通天教主",
        maker="分宝岩",
        first="第73回",
        appear=["第73回", "第77回", "第78回", "第84回"],
        abilities=["倒悬门上", "剑光"],
        tags=["诛仙阵", "四剑", "戳仙剑"],
        summary="四剑之二。第73回名戮仙。第77回挂剑、第84回祭剑底本作戳仙，不改正文。",
        relations=[
            {"target": "通天教主", "type": "拥有"},
            {"target": "多宝道人", "type": "赠与", "note": "第73回付与摆阵"},
        ],
        body="""## 出处

第73回：二曰戮仙剑（第73回）。第77回正南上挂一口戳仙剑，后文又称戮仙门。第78回接引进戮仙门，赤精子摘去戮仙剑。第84回赤精子祭起戳仙剑。本页 id 从第73回「戮」；戳是底本异写，不改成通行俗本。

## 相关

- [[诛仙剑]] · [[陷仙剑]] · [[绝仙剑]] · [诛仙阵](/fengshen/topics/诛仙阵)
""",
    )
    art(
        id="陷仙剑",
        typ="weapon",
        owner="通天教主",
        maker="分宝岩",
        first="第73回",
        appear=["第73回", "第77回", "第78回", "第84回"],
        abilities=["倒悬门上", "红光"],
        tags=["诛仙阵", "四剑"],
        summary="四剑之三。正西陷仙门。第78回玉鼎摘剑；第84回改由道行祭起。底本交叉，不改正文。",
        relations=[
            {"target": "通天教主", "type": "拥有"},
            {"target": "多宝道人", "type": "赠与", "note": "第73回付与摆阵"},
        ],
        body="""## 出处

第73回：三曰陷仙剑（第73回）。第77回正西上挂一口陷仙剑；老子入陷仙门。第78回玉鼎真人摘去陷仙剑。第84回道行天尊祭起陷仙剑。第78回与第84回持剑人交叉，记账不改。

## 相关

- [[诛仙剑]] · [[戮仙剑]] · [[绝仙剑]] · [诛仙阵](/fengshen/topics/诛仙阵)
""",
    )
    art(
        id="绝仙剑",
        typ="weapon",
        owner="通天教主",
        maker="分宝岩",
        first="第73回",
        appear=["第73回", "第77回", "第78回", "第84回"],
        abilities=["倒悬门上", "变化"],
        tags=["诛仙阵", "四剑"],
        summary="四剑之四。正北绝仙门。第78回道行摘剑；第84回改由玉鼎祭起。",
        relations=[
            {"target": "通天教主", "type": "拥有"},
            {"target": "多宝道人", "type": "赠与", "note": "第73回付与摆阵"},
        ],
        body="""## 出处

第73回：四曰绝仙剑（第73回）。第77回正北上挂一口绝仙剑。第78回准提进绝仙门，道行天尊摘去绝仙剑。第84回玉鼎真人祭起绝仙剑。与陷仙剑同样，第78/84回持剑人交叉。

## 相关

- [[诛仙剑]] · [[戮仙剑]] · [[陷仙剑]] · [诛仙阵](/fengshen/topics/诛仙阵)
""",
    )
    art(
        id="七宝妙树",
        typ="implement",
        owner="准提道人",
        maker="未详",
        first="第78回",
        appear=["第78回", "第84回"],
        abilities=["金莲", "刷剑"],
        tags=["西方教", "诛仙阵", "万仙阵"],
        summary="准提所执。第78回金莲射住绝仙剑。第84回刷碎通天手中剑。未建准提人物页。",
        body="""## 出处

第78回：准提道人手执七宝妙树，上边放出千朵金莲，射住了绝仙剑（第78回）。第84回准提将七宝妙树一刷，把通天教主手中剑打得粉碎（第84回）。

## 相关

- [[绝仙剑]] · [诛仙阵](/fengshen/topics/诛仙阵) · [万仙阵](/fengshen/topics/万仙阵)
""",
    )
    art(
        id="乾坤袋",
        typ="container",
        owner="接引道人",
        maker="未详",
        first="第84回",
        appear=["第84回"],
        abilities=["收有缘"],
        tags=["西方教", "万仙阵"],
        summary="接引在万仙阵打开，收红气三千之客往极乐。不是西游乾坤袋。未建接引人物页。",
        body="""## 出处

第84回：西方教主把乾坤袋举在空中；接引道人将乾坤袋打开，尽收那红气，三千之客，有缘往极乐之乡者，俱收了此袋内（第84回）。本页是封神法宝，不与西游乾坤袋共页。

## 相关

- [万仙阵](/fengshen/topics/万仙阵) · [阐截两教](/fengshen/topics/阐截两教)
""",
    )
    patch_keepsakes("哪吒", ["乾坤圈", "混天绫", "风火轮", "火尖枪"])
    patch_keepsakes("太乙真人", ["九龙神火罩"])
    patch_keepsakes("姜子牙", ["打神鞭"])
    patch_keepsakes("通天教主", ["诛仙剑", "戮仙剑", "陷仙剑", "绝仙剑"])


def seed_zhen() -> None:
    payload = {
        "work": BOOK,
        "edition": "百回本",
        "generated": "2026-08-22",
        "source": "chapters/封神演义/045.md",
        "notes": [
            "十绝、诛仙、万仙是小说层斗法表，不是商周军阵 GIS。",
            "底本烈阵不写烈焰；赵汪是赵江 OCR。困仙绳从原文，不改捆。",
            "戮仙剑第77回挂剑、第84回祭剑作戳仙，从第73回「戮」。",
            "截教仙用 character，不建 monster 页。不一次建十天君、多宝、金灵人物页。",
        ],
        "arrays": [
            {
                "id": "shijue",
                "label": "十绝阵",
                "status": "seeded",
                "event": "fs-e-shijue",
                "chapters": [45, 46, 48, 49, 51],
                "rows": [
                    {
                        "seq": 1,
                        "id": "天绝阵",
                        "name": "天绝阵",
                        "lord": "秦完",
                        "lord_title": "秦天君",
                        "breaker": "文殊广法天尊",
                        "fallen": ["邓华"],
                        "treasures": ["遁龙桩"],
                        "chapter_set": 45,
                        "chapter_break": 45,
                        "note": "邓华先入阵亡。文殊喷金莲，撒遁龙桩缚秦完。",
                    },
                    {
                        "seq": 2,
                        "id": "地烈阵",
                        "name": "地烈阵",
                        "lord": "赵江",
                        "lord_title": "赵天君",
                        "breaker": "惧留孙",
                        "fallen": ["韩毒龙"],
                        "treasures": ["困仙绳"],
                        "chapter_set": 45,
                        "chapter_break": 45,
                        "note": "韩毒龙雷火成齑粉。惧留孙用困仙绳提赵江上芦篷。底本一处作赵汪。",
                    },
                    {
                        "seq": 3,
                        "id": "风吼阵",
                        "name": "风吼阵",
                        "lord": "董全",
                        "lord_title": "董天君",
                        "breaker": "慈航道人",
                        "fallen": ["方弼"],
                        "treasures": ["定风珠", "清净琉璃瓶"],
                        "chapter_set": 45,
                        "chapter_break": 46,
                        "note": "方弼入阵亡。慈航定风珠克黑风，琉璃瓶吸董全。",
                    },
                    {
                        "seq": 4,
                        "id": "寒冰阵",
                        "name": "寒冰阵",
                        "lord": "袁角",
                        "lord_title": "袁天君",
                        "breaker": "普贤真人",
                        "fallen": ["薛恶虎"],
                        "treasures": [],
                        "chapter_set": 46,
                        "chapter_break": 46,
                        "note": "薛恶虎被冰山磕成肉泥。普贤庆云金灯消化其冰，吴钩剑斩袁角。",
                    },
                    {
                        "seq": 5,
                        "id": "金光阵",
                        "name": "金光阵",
                        "lord": "金光圣母",
                        "lord_title": "金光圣母",
                        "breaker": "广成子",
                        "fallen": ["萧臻"],
                        "treasures": ["番天印"],
                        "chapter_set": 46,
                        "chapter_break": 46,
                        "note": "萧臻先入。广成子八卦仙衣裹身，番天印打碎镜子。",
                    },
                    {
                        "seq": 6,
                        "id": "化血阵",
                        "name": "化血阵",
                        "lord": "孙良",
                        "lord_title": "孙天君",
                        "breaker": "太乙真人",
                        "fallen": ["乔坤"],
                        "treasures": ["九龙神火罩"],
                        "chapter_set": 46,
                        "chapter_break": 46,
                        "note": "乔坤中黑沙化血。太乙九龙神火罩烧孙良。此为第六阵，后请赵公明。",
                    },
                    {
                        "seq": 7,
                        "id": "烈阵",
                        "name": "烈阵",
                        "name_raw": "烈阵",
                        "lord": "白礼",
                        "lord_title": "白天君",
                        "breaker": "陆压",
                        "fallen": [],
                        "treasures": ["陆压葫芦"],
                        "chapter_set": 48,
                        "chapter_break": 48,
                        "note": "底本烈阵，不写烈焰。空中火、地中火、三昧火。陆压火内之珍，葫芦取首。",
                    },
                    {
                        "seq": 8,
                        "id": "落魂阵",
                        "name": "落魂阵",
                        "lord": "姚宾",
                        "lord_title": "姚天君",
                        "breaker": "赤精子",
                        "fallen": ["方相"],
                        "treasures": ["太极图"],
                        "chapter_set": 48,
                        "chapter_break": 48,
                        "note": "方相中黑沙而绝。赤精子借太极图破阵后送还玄都洞。",
                    },
                    {
                        "seq": 9,
                        "id": "红水阵",
                        "name": "红水阵",
                        "lord": "王奕",
                        "lord_title": "王天君",
                        "breaker": "道德真君",
                        "fallen": [],
                        "treasures": ["五火七禽扇"],
                        "chapter_set": 48,
                        "chapter_break": 49,
                        "note": "王奕葫芦打红水。道德真君踏莲瓣，五火七禽扇扇作红灰。",
                    },
                    {
                        "seq": 10,
                        "id": "红沙阵",
                        "name": "红沙阵",
                        "lord": "张绍",
                        "lord_title": "张天君",
                        "breaker": "南极仙翁",
                        "fallen": [],
                        "treasures": [],
                        "chapter_set": 49,
                        "chapter_break": 51,
                        "note": "燃灯谓须福人。武王、哪吒、雷震子失陷百日。第51回南极仙翁破阵，燃灯丹药回生武王。",
                    },
                ],
            },
            {
                "id": "zhuxian",
                "label": "诛仙阵",
                "status": "seeded",
                "event": "fs-e-zhuxian",
                "chapters": [73, 77, 78],
                "rows": [
                    {
                        "seq": 1,
                        "id": "诛仙门",
                        "name": "诛仙门",
                        "lord": "通天教主",
                        "lord_title": "截教教主",
                        "breaker": "元始天尊",
                        "fallen": [],
                        "treasures": ["诛仙剑"],
                        "chapter_set": 73,
                        "chapter_break": 78,
                        "note": "正东。第73回通天付多宝四剑与阵图，往界牌关摆阵。第77回元始进震方诛仙门，庆云金花射住诛仙剑。第78回广成子摘剑。",
                    },
                    {
                        "seq": 2,
                        "id": "戮仙门",
                        "name": "戮仙门",
                        "name_raw": "戳仙剑",
                        "lord": "通天教主",
                        "lord_title": "截教教主",
                        "breaker": "接引道人",
                        "fallen": [],
                        "treasures": ["戮仙剑"],
                        "chapter_set": 73,
                        "chapter_break": 78,
                        "note": "正南。第73回名戮仙。第77回挂剑作戳仙。第78回接引三颗舍利子射住戮仙剑；赤精子摘剑。未建接引人物页。",
                    },
                    {
                        "seq": 3,
                        "id": "陷仙门",
                        "name": "陷仙门",
                        "lord": "通天教主",
                        "lord_title": "截教教主",
                        "breaker": "老子",
                        "fallen": [],
                        "treasures": ["陷仙剑", "太极图"],
                        "chapter_set": 73,
                        "chapter_break": 78,
                        "note": "正西。第77回老子太极图化金挢入门。第78回老子玲珑宝塔射住陷仙剑，风火蒲团拿多宝往玄都；玉鼎摘剑。",
                    },
                    {
                        "seq": 4,
                        "id": "绝仙门",
                        "name": "绝仙门",
                        "lord": "通天教主",
                        "lord_title": "截教教主",
                        "breaker": "准提道人",
                        "fallen": [],
                        "treasures": ["绝仙剑", "七宝妙树"],
                        "chapter_set": 73,
                        "chapter_break": 78,
                        "note": "正北。第78回准提七宝妙树金莲射住绝仙剑；道行摘剑。四剑既摘，阵破，通天逃归。未建准提人物页。",
                    },
                ],
            },
            {
                "id": "wanxian",
                "label": "万仙阵",
                "status": "seeded",
                "event": "fs-e-wanxian",
                "chapters": [82, 83, 84],
                "rows": [
                    {
                        "seq": 1,
                        "id": "太极阵",
                        "name": "太极阵",
                        "lord": "首仙",
                        "lord_title": "截教门人",
                        "breaker": "文殊广法天尊",
                        "fallen": [],
                        "treasures": [],
                        "chapter_set": 82,
                        "chapter_break": 83,
                        "note": "第83回文殊破太极阵。南极仙翁打出原身：青毛狮子，与文殊为坐骑。底本名首仙，不改俗本寿仙。元始所付名曰盘古，未另建页。",
                    },
                    {
                        "seq": 2,
                        "id": "两仪阵",
                        "name": "两仪阵",
                        "lord": "灵牙仙",
                        "lord_title": "截教门人",
                        "breaker": "普贤真人",
                        "fallen": [],
                        "treasures": [],
                        "chapter_set": 82,
                        "chapter_break": 83,
                        "note": "第83回破两仪阵。灵牙仙现原形白象，与普贤为坐骑。",
                    },
                    {
                        "seq": 3,
                        "id": "四象阵",
                        "name": "四象阵",
                        "lord": "金光仙",
                        "lord_title": "截教门人",
                        "breaker": "慈航道人",
                        "fallen": [],
                        "treasures": [],
                        "chapter_set": 82,
                        "chapter_break": 83,
                        "note": "第83回破四象阵。金光仙现原形金毛犼，与慈航为坐骑。回目狮象□犼是 OCR。此金光仙不是十绝金光圣母。",
                    },
                    {
                        "seq": 4,
                        "id": "万仙总阵",
                        "name": "万仙阵",
                        "lord": "通天教主",
                        "lord_title": "金灵圣母布阵",
                        "breaker": "四位教主",
                        "fallen": ["金灵圣母"],
                        "treasures": ["定海珠", "诛仙剑", "戮仙剑", "陷仙剑", "绝仙剑", "乾坤袋", "打神鞭"],
                        "chapter_set": 82,
                        "chapter_break": 84,
                        "note": "第82回通天亲至万仙阵。第84回燃灯定海珠打死金灵圣母；四剑罩阵；接引乾坤袋收有缘。长耳定光仙不发六魂（底本只写六魂，不写幡）。武当圣母先走。未建金灵、多宝人物页。",
                    },
                ],
            },
        ],
    }
    ZHEN.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"zhen → {ZHEN}")


def seed_topics() -> None:
    write(
        TOP / "十绝阵.md",
        """---
type: topic
book: 封神演义
title: 十绝阵
category: 诠释
lens: 叙事
derived_from: [闻仲, 第45回, 第51回]
created: 2026-08-22
tags: [十绝阵, 阐教, 截教]
summary: 第45回起十天君摆十绝阵，至第51回南极仙翁破红沙。不是商周军阵图。
---

## 结论

闻仲请金鳌岛十天君摆十绝阵。专页 [`/fengshen/zhen`](/fengshen/zhen) 读 `src/data/封神演义.zhen.json`。截教仙仍是 `character`，不写成西游妖怪。同页另有 [[诛仙阵]]、[[万仙阵]]。

## 论据（带出处）

- 第45回燃灯议破十绝阵：天绝、地烈、风吼起手。
- 第46回广成子破金光阵；化血阵后闻仲往请赵公明。
- 第48回陆压破烈阵（底本不写烈焰）；赤精子破落魂阵。
- 第49回武王失陷红沙阵。
- 第51回南极仙翁破红沙，十阵完。

## 相关链接

- 专页 [/fengshen/zhen](/fengshen/zhen) · 法宝 [/fengshen/items](/fengshen/items)
- 大事记 [十绝阵](/fengshen/e/fs-e-shijue) · [[阐截两教]] · [[诛仙阵]] · [[万仙阵]] · [[闻仲]]
- 阅读 [第45回](/fengshen/read/45) · [第51回](/fengshen/read/51)
""",
    )
    write(
        TOP / "诛仙阵.md",
        """---
type: topic
book: 封神演义
title: 诛仙阵
category: 诠释
lens: 叙事
derived_from: [通天教主, 第73回, 第78回]
created: 2026-08-22
tags: [诛仙阵, 阐教, 截教]
summary: 第73回通天付多宝四剑摆诛仙阵。第78回三教会破。不是商周军阵图。
---

## 结论

诛仙阵四门挂四剑。专页 [`/fengshen/zhen`](/fengshen/zhen) 与十绝、万仙同页，不另开顶栏。不一次建多宝、金灵人物页。

## 论据（带出处）

- 第73回通天教主付多宝诛、戮、陷、绝四剑与诛仙阵图，往界牌关阻周兵。
- 第77回挂剑：正东诛仙、正南戳仙、正西陷仙、正北绝仙。戮从第73回；戳是底本异写。
- 第77回老子太极图化金挢入陷仙门。底本「挢」不改桥。
- 第78回四门：元始进诛仙（庆云金花）、接引进戮仙（舍利子）、老子进陷仙（玲珑宝塔）、准提进绝仙（七宝妙树）。
- 第78回摘剑：广成子诛、赤精子戮、玉鼎陷、道行绝。四剑既摘，阵破。
- 第84回祭剑：广成子诛、赤精子戳、道行陷、玉鼎绝。第78回与第84回陷/绝持剑人交叉，记账不改。

## 相关链接

- 专页 [/fengshen/zhen](/fengshen/zhen) · [[十绝阵]] · [[万仙阵]] · [[阐截两教]]
- 法宝 [[诛仙剑]] · [[戮仙剑]] · [[陷仙剑]] · [[绝仙剑]] · [[七宝妙树]] · [[太极图]]
- 大事记 [诛仙阵](/fengshen/e/fs-e-zhuxian) · [[通天教主]] · [[元始天尊]]
- 阅读 [第73回](/fengshen/read/73) · [第77回](/fengshen/read/77) · [第78回](/fengshen/read/78)
""",
    )
    write(
        TOP / "万仙阵.md",
        """---
type: topic
book: 封神演义
title: 万仙阵
category: 诠释
lens: 叙事
derived_from: [通天教主, 第82回, 第84回]
created: 2026-08-22
tags: [万仙阵, 阐教, 截教]
summary: 第82回三教大会万仙阵。第83回三大士收狮象犼。第84回破阵。不是商周军阵图。
---

## 结论

万仙阵内套太极、两仪、四象。专页 [`/fengshen/zhen`](/fengshen/zhen) 与十绝、诛仙同页。截教仙仍是 `character`。底本武当圣母、首仙，不改俗本无当、寿仙。

## 论据（带出处）

- 第82回金灵圣母布阵，通天亲至；申公豹总督万仙。
- 第83回文殊破太极阵，首仙现青狮；普贤破两仪阵，灵牙仙现白象；慈航破四象阵，金光仙现金毛犼。回目「狮象□犼」是 OCR。
- 第83回准提六根清净竹钓乌云仙为金鳌；同回又作六恨清净竹，不改正文。
- 第84回燃灯定海珠打死金灵圣母。四剑罩阵，封神榜上有名者遭杀戮。接引乾坤袋收有缘。
- 第84回通天呼长耳定光仙取六魂；定光仙收起六魂走出。底本只写六魂，不写通行俗本「六魂幡」。
- 破阵后武当圣母先走，申公豹走，毗卢仙归西方。未建金灵、多宝、十天君人物页。

## 相关链接

- 专页 [/fengshen/zhen](/fengshen/zhen) · [[十绝阵]] · [[诛仙阵]] · [[阐截两教]]
- 法宝 [[定海珠]] · [[乾坤袋]] · [[打神鞭]] · [[诛仙剑]]
- 大事记 [万仙阵](/fengshen/e/fs-e-wanxian) · [[通天教主]] · [[元始天尊]] · [[申公豹]]
- 阅读 [第82回](/fengshen/read/82) · [第83回](/fengshen/read/83) · [第84回](/fengshen/read/84)
""",
    )
    write(
        TOP / "法宝谱系总览.md",
        """---
type: topic
book: 封神演义
title: 法宝谱系总览
category: 综述
lens: 名物
derived_from: [哪吒, 姜子牙, 第45回, 第73回]
created: 2026-08-22
tags: [法宝, 十绝阵, 诛仙阵]
summary: 封神法宝走 artifacts，不套西游克制网。哪吒风火轮与西游金兜洞火轮儿分书。乾坤袋亦分书。
---

## 结论

种子收十绝破阵具名宝、哪吒莲花四宝、赵公明线、打神鞭，以及诛仙四剑、七宝妙树、乾坤袋。不一次灌全书法宝。目录 [`/fengshen/artifacts`](/fengshen/artifacts)。

## 论据（带出处）

- 哪吒乾坤圈、混天绫第12回；风火轮、火尖第14回。
- 十绝破阵：困仙绳、定风珠、清净琉璃瓶、番天印、九龙神火罩、太极图、五火七禽扇、陆压葫芦。
- 打神鞭第40回明写只打神，打不得仙、打不得人。第84回万仙阵再用。
- 第73回诛、戮、陷、绝四剑。第77回戮作戳。第84回接引乾坤袋，不与西游共页。

## 相关链接

- [/fengshen/items](/fengshen/items) · [/fengshen/zhen](/fengshen/zhen) · [[十绝阵]] · [[诛仙阵]] · [[万仙阵]] · [[哪吒成道]]
""",
    )


def main() -> None:
    seed_artifacts()
    seed_zhen()
    seed_topics()
    n = len(list(ART.glob("*.md")))
    print(f"artifacts {n} in {ART}")


if __name__ == "__main__":
    main()
