#!/usr/bin/env python3
"""S1 种子：水浒传人物 / 地点 / 大事记 / 考证专题。不改 chapters 原文。不碰金瓶人物页。"""
from __future__ import annotations

from pathlib import Path

from _common import CONTENT

BOOK = "水浒传"
CHAR = CONTENT / "characters" / BOOK
LOC = CONTENT / "locations" / BOOK
EVT = CONTENT / "events" / BOOK
TOP = CONTENT / "topics" / BOOK


def dump(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def yaml_list(items: list[str], indent=0) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {x}" for x in items)


# 天罡 36 + 主线补页。first_appear 按百二十回回目。
TIANGANG: list[tuple[str, str, int, int, str]] = [
    # id, 绰号, first, weight, summary
    ("宋江", "呼保义", 18, 100, "郓城押司，私放晁盖后杀阎婆惜，江州题反诗，梁山寨主，招安后征讨，药酒自尽。"),
    ("卢俊义", "玉麒麟", 60, 82, "北京大名府员外，吴用赚上山，坐第二把交椅，征方腊后亦饮药酒。"),
    ("吴用", "智多星", 14, 88, "郓城教授，生辰纲主谋，梁山军师，宋江死后亦自尽。"),
    ("公孙胜", "入云龙", 15, 62, "蓟州道人，生辰纲入伙，屡回山助战，后归云游。"),
    ("关胜", "大刀", 63, 58, "蒲东巡检，关羽嫡派，下山征梁山反被义收。"),
    ("林冲", "豹子头", 7, 92, "八十万禁军教头，误入白虎堂，风雪山神庙，火并王伦后上梁山。"),
    ("秦明", "霹雳火", 34, 52, "青州统制，被赚上山，家眷被冒宋江所害。"),
    ("呼延灼", "双鞭", 54, 54, "汝宁郡都统制，连环马破梁山，反被钩镰枪所破，入伙。"),
    ("花荣", "小李广", 33, 60, "清风寨武知寨，箭法第一，救宋江，同归梁山。"),
    ("柴进", "小旋风", 9, 64, "沧州横海郡柴大官人，藏亡命，后自己亦上山。"),
    ("李应", "扑天雕", 47, 48, "独龙岗李家庄庄主，三打祝家庄后入伙。"),
    ("朱仝", "美髯公", 13, 50, "郓城马兵都头，放晁盖、宋江，后被赚上山。"),
    ("鲁智深", "花和尚", 3, 90, "渭州经略府提辖，拳镇关西，五台出家，野猪林救林冲，二龙山入伙。"),
    ("武松", "行者", 23, 95, "阳谷打虎都头，杀嫂并西门庆，鸳鸯楼后上二龙山、梁山。本页不是金瓶梅武松。"),
    ("董平", "双枪将", 69, 46, "东平府兵马都监，攻梁山被擒入伙。"),
    ("张清", "没羽箭", 70, 46, "东昌府兵马都监，飞石打将，被义收。"),
    ("杨志", "青面兽", 12, 78, "殿司制使，失花石纲，生辰纲失陷，二龙山入伙。"),
    ("徐宁", "金枪手", 56, 50, "金枪班教师，时迁盗雁翎甲赚上山，破连环马。"),
    ("索超", "急先锋", 13, 48, "大名府军官，梁中书麾下，后入伙。"),
    ("戴宗", "神行太保", 38, 56, "江州两院押牢节级，神行法，救宋江。"),
    ("刘唐", "赤发鬼", 14, 52, "生辰纲七星之一，晁盖心腹。"),
    ("李逵", "黑旋风", 38, 88, "江州戴宗部下，劫法场，忠于宋江，药酒同死。"),
    ("史进", "九纹龙", 2, 70, "华阴史家庄，王进传枪棒，大闹史家村。"),
    ("穆弘", "没遮拦", 37, 44, "揭阳镇穆家庄，接应宋江。"),
    ("雷横", "插翅虎", 13, 48, "郓城步兵都头，放晁盖。"),
    ("李俊", "混江龙", 36, 50, "揭阳岭水军，后征方腊有功。"),
    ("阮小二", "立地太岁", 15, 46, "石碣村渔人，生辰纲水军。"),
    ("张横", "船火儿", 37, 44, "浔阳江船火，水军头领。"),
    ("阮小五", "短命二郎", 15, 46, "石碣村阮氏兄弟。"),
    ("张顺", "浪里白条", 38, 52, "浔阳江，涌金门中箭。"),
    ("阮小七", "活阎罗", 15, 46, "石碣村阮氏兄弟。"),
    ("杨雄", "病关索", 44, 48, "蓟州押狱，杀潘巧云，与石秀上山。"),
    ("石秀", "拼命三郎", 44, 54, "蓟州卖柴，杨雄结义，探祝家庄。"),
    ("解珍", "两头蛇", 49, 44, "登州猎户，被陷后顾大嫂劫狱。"),
    ("解宝", "双尾蝎", 49, 44, "登州猎户，解珍之弟。"),
    ("燕青", "浪子", 61, 68, "卢俊义家仆，相扑第一，李师师关节。"),
]

EXTRAS: list[tuple[str, str, str, int, int, str, list]] = [
    # id, faction, first_str, first_n, weight, summary, aliases
    ("晁盖", "梁山", "第14回", 14, 80, "东溪村保正，生辰纲之首，曾头市中箭。不在一百单八将座次。", ["托塔天王"]),
    ("高俅", "朝廷", "第2回", 2, 72, "东京浮浪破落户，踢气球发迹，殿帅府太尉，逼林冲、杨志。", ["高太尉"]),
    ("蔡京", "朝廷", "第72回", 72, 48, "太师，生辰纲收礼人，招安关节之一。", ["蔡太师"]),
    ("扈三娘", "地煞", "第47回", 47, 55, "扈家庄女将一丈青，三打祝家庄被擒，嫁王英。", ["一丈青"]),
    ("孙二娘", "地煞", "第27回", 27, 52, "十字坡母夜叉，开人肉馒头店，武松投宿。", ["母夜叉"]),
    ("顾大嫂", "地煞", "第49回", 49, 48, "登州母大虫，劫狱救解珍解宝。", ["母大虫"]),
    ("潘金莲", "市井", "第24回", 24, 58, "武大妻，与西门庆通奸毒杀武大，被武松所杀。水浒页，不是金瓶梅潘金莲。", []),
    ("武大郎", "市井", "第24回", 24, 50, "阳谷卖炊饼，武松之兄，被潘金莲、西门庆、王婆毒死。", ["武大"]),
    ("西门庆", "市井", "第24回", 24, 56, "阳谷破落户财主，奸武大妻，被武松所杀。水浒页，不是金瓶梅西门庆。", []),
    ("王婆", "市井", "第24回", 24, 50, "阳谷茶坊，说风情，与西门庆合谋毒武大，凌迟。", []),
    ("何九", "市井", "第26回", 26, 42, "阳谷团头，收殓武大，受武松银，留骨殖为证。", ["何九叔"]),
    ("蒋门神", "市井", "第29回", 29, 44, "快活林蒋忠，夺施恩酒店，被武松醉打。", ["蒋忠"]),
    ("施恩", "市井", "第28回", 28, 48, "孟州牢城管营之子，与武松结义，夺回快活林。", []),
]


def fm_char(id_: str, *, aliases: list[str], faction: str, first: str, status: str, tags: list[str],
            summary: str, weight: int, relations: list[dict], extra: str = "", gender: str = "男") -> str:
    al = ("\n" + "\n".join(f"- {a}" for a in aliases)) if aliases else " []"
    rel = ("\n" + "\n".join(
        f"- target: {r['target']}\n  type: {r['type']}" + (f"\n  role: {r['role']}" if r.get("role") else "")
        for r in relations
    )) if relations else " []"
    tag_s = ("\n" + "\n".join(f"- {t}" for t in tags)) if tags else " []"
    return f"""---
id: {id_}
type: character
name: {id_}
aliases:{al}
gender: {gender}
book: 水浒传
faction: {faction}
first_appear: {first}
status: {status}
tags:{tag_s}
relations:{rel}
summary: {summary}
weight: {weight}
{extra}---
"""


def write_thin(id_: str, nick: str, n: int, weight: int, summary: str, faction="天罡") -> None:
    rels = [{"target": "宋江", "type": "同僚", "role": "天罡"}] if id_ != "宋江" else []
    status = "主角" if weight >= 88 else ("重要" if weight >= 60 else "配角")
    text = fm_char(
        id_,
        aliases=[nick] if nick else [],
        faction=faction,
        first=f"第{n}回",
        status=status,
        tags=["天罡", nick] if faction == "天罡" else [faction],
        summary=summary,
        weight=weight,
        relations=rels,
    )
    body = f"""## 身份

本页是 **水浒传** 人物（百二十回全传），不是金瓶梅人物页。

{nick}{id_}。{summary}（第{n}回起）

## 主要关系

- [[宋江]]：梁山同僚（第71回座次）。

## 关键情节

- 第{n}回：首次登场。
- 第71回：石碣天文，天罡地煞排座次。

## 评析

S1 种子页。绰号进 `aliases`。金批品第不写入身份。
"""
    dump(CHAR / f"{id_}.md", text + body)


RICH: dict[str, str] = {}

RICH["武松"] = '''---
id: 武松
type: character
name: 武松
aliases:
- 行者
- 武二郎
- 武都头
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第23回
status: 主角
tags:
- 天罡
- 打虎
- 行者
relations:
- target: 武大郎
  type: 兄弟
- target: 潘金莲
  type: 仇敌
- target: 西门庆
  type: 仇敌
- target: 王婆
  type: 仇敌
- target: 何九
  type: 朋友
  role: 骨殖为证
- target: 施恩
  type: 结拜
- target: 蒋门神
  type: 仇敌
- target: 孙二娘
  type: 朋友
  role: 十字坡
- target: 鲁智深
  type: 同僚
  role: 二龙山
- target: 宋江
  type: 同僚
  role: 天罡
summary: 阳谷打虎都头；杀嫂并西门庆，血溅鸳鸯楼，上二龙山归梁山。本页不是金瓶梅武松。
weight: 95
结局: 征方腊后左臂残废，不受职，浪迹他乡（第119–120回）
性格: 刚烈义侠
喜好:
- 酒
- 武大郎
---
## 身份

本页是 **水浒传** 人物，出处为百二十回全传；**不是**金瓶梅人物页。金瓶对照见 [/jinpingmei/c/武松](/jinpingmei/c/武松)（词话本：西门庆已死，第87回只杀嫂、婆）。

清河 / 阳谷 **都头**，武大郎嫡亲兄弟，景阳冈打虎成名（第23回）。因武大被 [[潘金莲]]、[[王婆]]、[[西门庆]] 合谋毒死，武松杀三人祭兄（第26回），刺配孟州；醉打 [[蒋门神]]、血溅鸳鸯楼后，上二龙山，三山聚义归梁山。

## 主要关系

- [[武大郎]]：兄弟。
- [[潘金莲]]、[[西门庆]]、[[王婆]]：仇敌（杀嫂兼杀西门，与金瓶结局不同）。
- [[施恩]]：孟州结义。
- [[鲁智深]]、[[杨志]]：二龙山同僚（第57–58回）。
- [[宋江]]：梁山同僚。

## 关键情节

- 第23回：景阳冈打虎；阳谷见兄，潘金莲挑逗，武松拒绝。
- 第25–26回：何九留骨殖；武松杀西门庆、潘金莲、王婆。
- 第28–32回：孟州、快活林、鸳鸯楼；张青、孙二娘十字坡。
- 第57–58回：二龙山；三山聚义打青州。
- 第71回：天罡座次。
- 第119回：征方腊，鲁智深坐化；武松伤臂不受职。

## 评析

金瓶梅从杀嫂敷演世情，西门庆不死于武松之手。水浒此页只写打虎—杀嫂杀西门—上山。金批「武松天人」是评点图层，不写入身份。
'''

RICH["宋江"] = '''---
id: 宋江
type: character
name: 宋江
aliases:
- 呼保义
- 及时雨
- 宋公明
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第18回
status: 主角
tags:
- 天罡
- 寨主
relations:
- target: 晁盖
  type: 朋友
- target: 吴用
  type: 同僚
  role: 军师
- target: 李逵
  type: 朋友
- target: 卢俊义
  type: 同僚
  role: 副寨主
- target: 武松
  type: 同僚
- target: 高俅
  type: 仇敌
summary: 郓城押司及时雨，私放晁盖、杀惜、江州反诗，梁山寨主，招安后征讨，饮药酒死。
weight: 100
结局: 征方腊后封官，被高俅药酒，李逵同死，蓼儿洼神聚（第120回）
性格: 仗义疏财、心向招安
variants:
- edition: 百二十回全传
  claim: 招安、征辽、田虎王庆、方腊后饮药酒
  source: chapters/水浒传/120
- edition: 金圣叹七十回
  claim: 卢俊义惊噩梦，无招安后半
  source: 贯华堂本
---
## 身份

郓城县押司，人称及时雨、呼保义。私放生辰纲人犯，杀阎婆惜刺配江州，浔阳楼题反诗，梁山泊寨主。本页只写水浒，不与金瓶人物混页。

## 主要关系

- [[晁盖]]：私放、入伙，曾头市后接寨主。
- [[吴用]]：军师。
- [[李逵]]：心腹，药酒同死。
- [[卢俊义]]：赚上山，第二把交椅。
- [[高俅]]：仇敌；药酒来自朝中。

## 关键情节

- 第18回：私放晁盖。
- 第21回：杀阎婆惜。
- 第39–40回：江州题反诗，劫法场。
- 第60回：晁盖中箭，宋江为寨主。
- 第71回：石碣排座次。
- 第82回：招安。
- 第120回：药酒，神聚蓼儿洼。

## 评析

招安是主题还是败笔，见 [[招安公案]]。金批独恶宋江，不写入本页身份。田虎王庆为百二十回后增，不写成百回本文。
'''

RICH["林冲"] = '''---
id: 林冲
type: character
name: 林冲
aliases:
- 豹子头
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第7回
status: 主角
tags:
- 天罡
- 禁军教头
relations:
- target: 鲁智深
  type: 朋友
  role: 野猪林
- target: 高俅
  type: 仇敌
- target: 宋江
  type: 同僚
- target: 晁盖
  type: 同僚
  role: 火并王伦后
summary: 东京八十万禁军枪棒教头，误入白虎堂，风雪山神庙杀陆谦，火并王伦后上梁山。
weight: 92
结局: 征方腊后病患风瘫，于杭州六和寺坐化（第119回）
性格: 隐忍后爆发
---
## 身份

东京八十万禁军枪棒教头豹子头。高俅义子高衙内调戏其妻，误入白虎堂，刺配沧州；野猪林得 [[鲁智深]] 相救；草料场火起，山神庙杀陆谦上梁山。

## 主要关系

- [[鲁智深]]：大相国寺结识，野猪林救命。
- [[高俅]]：仇敌。
- [[晁盖]]：火并王伦，推晁盖为寨主（第19回）。

## 关键情节

- 第7回：倒拔垂杨柳场上相识鲁智深；白虎堂。
- 第8–10回：刺配、野猪林、风雪山神庙。
- 第19回：火并王伦。
- 第119回：风瘫，六和寺坐化。

## 评析

逼上梁山的典范：先忍后杀。不是金瓶人物。
'''

RICH["鲁智深"] = '''---
id: 鲁智深
type: character
name: 鲁智深
aliases:
- 花和尚
- 鲁达
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第3回
status: 主角
tags:
- 天罡
- 提辖
relations:
- target: 林冲
  type: 朋友
- target: 史进
  type: 朋友
- target: 杨志
  type: 同僚
  role: 二龙山
- target: 武松
  type: 同僚
  role: 二龙山
- target: 宋江
  type: 同僚
summary: 渭州经略府提辖鲁达，拳打镇关西，五台为僧，野猪林救林冲，二龙山入伙。
weight: 90
结局: 征方腊后钱塘江听潮坐化（第119回）
性格: 粗中有细、禅杖义气
---
## 身份

渭州经略府提辖，后五台山出家号智深。拳镇关西、倒拔垂杨柳、大闹野猪林，占二龙山，三山聚义归梁山。

## 主要关系

- [[史进]]：渭州初识。
- [[林冲]]：野猪林。
- [[武松]]、[[杨志]]：二龙山。

## 关键情节

- 第3回：拳打镇关西。
- 第4–6回：五台、桃花村、瓦罐寺。
- 第7–8回：大相国寺、野猪林。
- 第119回：浙江坐化。
'''

RICH["李逵"] = '''---
id: 李逵
type: character
name: 李逵
aliases:
- 黑旋风
- 铁牛
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第38回
status: 主角
tags:
- 天罡
relations:
- target: 宋江
  type: 朋友
- target: 戴宗
  type: 同僚
  role: 江州
- target: 高俅
  type: 仇敌
summary: 沂水人，江州戴宗部下，劫法场板斧，忠于宋江，同饮药酒。
weight: 88
结局: 宋江药酒后，亦给李逵吃，死于润州（第120回）
性格: 忠直莽撞
---
## 身份

黑旋风李逵，江州两院押牢节级戴宗部下。浔阳江接宋江，劫法场，梁山先锋。金批「李逵真人」是评点，不写入身份。

## 主要关系

- [[宋江]]：心腹，药酒同死。
- [[戴宗]]：江州同僚。

## 关键情节

- 第38回：江州初会，抢鱼、打殷天锡。
- 第40回：劫法场。
- 第72回：乔装闹东京。
- 第120回：饮药酒。
'''

RICH["吴用"] = '''---
id: 吴用
type: character
name: 吴用
aliases:
- 智多星
- 吴学究
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第14回
status: 主角
tags:
- 天罡
- 军师
relations:
- target: 晁盖
  type: 朋友
- target: 宋江
  type: 同僚
  role: 军师
- target: 卢俊义
  type: 同僚
  role: 赚上山
summary: 郓城县教书，生辰纲主谋，梁山军师。
weight: 88
结局: 宋江死后，与花荣在蓼儿洼自缢（第120回）
---
## 身份

智多星吴用，东溪村说三阮，定生辰纲，梁山军师。

## 关键情节

- 第14–16回：生辰纲。
- 第39–40回：江州劫法场。
- 第61–62回：赚卢俊义。
- 第71回：石碣。
- 第120回：自缢。
'''

RICH["卢俊义"] = '''---
id: 卢俊义
type: character
name: 卢俊义
aliases:
- 玉麒麟
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第60回
status: 主角
tags:
- 天罡
relations:
- target: 燕青
  type: 主仆
- target: 吴用
  type: 同僚
- target: 宋江
  type: 同僚
summary: 北京大名府员外，吴用题诗赚上山，梁山第二把交椅。
weight: 82
结局: 封官后亦饮药酒（第120回）
---
## 身份

玉麒麟卢俊义，大名府富户。吴用扮算命先生赚其离家，燕青相随，上梁山坐第二。

## 关键情节

- 第60–67回：赚卢、大名府、燕青救主。
- 第71回：座次第二。
- 第120回：药酒。
'''

RICH["杨志"] = '''---
id: 杨志
type: character
name: 杨志
aliases:
- 青面兽
gender: 男
book: 水浒传
faction: 天罡
first_appear: 第12回
status: 重要
tags:
- 天罡
relations:
- target: 鲁智深
  type: 同僚
  role: 二龙山
- target: 武松
  type: 同僚
  role: 二龙山
- target: 高俅
  type: 仇敌
- target: 晁盖
  type: 敌对
  role: 生辰纲
summary: 殿司制使，失花石纲，卖刀杀牛二，押生辰纲失陷，二龙山入伙。
weight: 78
---
## 身份

杨令公之后，殿司制使。花石纲失陷，高俅不容，卖刀汴京；梁中书派押生辰纲，黄泥冈失陷，与鲁智深占二龙山。

## 关键情节

- 第12回：卖刀、比武。
- 第16回：生辰纲。
- 第17回：二龙山。
'''

RICH["晁盖"] = '''---
id: 晁盖
type: character
name: 晁盖
aliases:
- 托塔天王
gender: 男
book: 水浒传
faction: 梁山
first_appear: 第14回
status: 主角
tags:
- 寨主
- 七星
relations:
- target: 吴用
  type: 朋友
- target: 宋江
  type: 朋友
- target: 刘唐
  type: 朋友
summary: 东溪村保正，智取生辰纲之首，梁山寨主，曾头市中箭。不入石碣座次。
weight: 80
结局: 曾头市史文恭毒箭（第60回）
---
## 身份

郓城东溪村保正。七星聚义取生辰纲，火并王伦后为梁山寨主。曾头市中箭，遗嘱捉得史文恭者坐第一把交椅。

## 关键情节

- 第14–20回：生辰纲、上梁山、火并王伦。
- 第60回：曾头市殒命。
'''

RICH["高俅"] = '''---
id: 高俅
type: character
name: 高俅
aliases:
- 高太尉
gender: 男
book: 水浒传
faction: 朝廷
first_appear: 第2回
status: 重要
tags:
- 太尉
relations:
- target: 林冲
  type: 仇敌
- target: 杨志
  type: 仇敌
- target: 宋江
  type: 仇敌
summary: 东京破落户，踢球发迹，殿帅府太尉，逼出林冲杨志，三败后仍主招安药酒。
weight: 72
---
## 身份

高俅，哲宗时因踢球得小王都太尉抬举，徽宗朝殿帅府太尉。全书「官逼」的朝中总后台之一。

## 关键情节

- 第2回：发迹。
- 第7–12回：逼林冲、不容杨志。
- 第78–80回：三败高太尉。
- 第120回：药酒。
'''

RICH["潘金莲"] = '''---
id: 潘金莲
type: character
name: 潘金莲
gender: 女
book: 水浒传
faction: 市井
first_appear: 第24回
status: 重要
tags:
- 阳谷
relations:
- target: 武大郎
  type: 夫妻
- target: 西门庆
  type: 情人
- target: 武松
  type: 仇敌
- target: 王婆
  type: 朋友
summary: 武大之妻，与西门庆通奸，毒杀武大，被武松所杀。水浒页，不是金瓶梅潘金莲。
weight: 58
结局: 武松杀嫂（第26回）
---
## 身份

本页是 **水浒传** 人物。金瓶对照 [/jinpingmei/c/潘金莲](/jinpingmei/c/潘金莲)（入西门府，第87回才死）。

阳谷武大郎妻。武松拒绝后与西门庆、王婆合谋毒兄，被武松剖腹祭兄。

## 关键情节

- 第24回：挑逗武松。
- 第25回：毒武大。
- 第26回：被杀。
'''

RICH["西门庆"] = '''---
id: 西门庆
type: character
name: 西门庆
gender: 男
book: 水浒传
faction: 市井
first_appear: 第24回
status: 重要
tags:
- 阳谷
relations:
- target: 潘金莲
  type: 情人
- target: 武大郎
  type: 仇敌
- target: 武松
  type: 仇敌
- target: 王婆
  type: 朋友
summary: 阳谷财主，奸武大妻，被武松狮子桥下所杀。水浒页，不是金瓶梅西门庆。
weight: 56
结局: 武松所杀（第26回）
---
## 身份

本页是 **水浒传** 人物。金瓶对照 [/jinpingmei/c/西门庆](/jinpingmei/c/西门庆)（发迹至第79回纵欲而死，武松归来时已死）。

## 关键情节

- 第24–26回：通奸、毒武大、狮子桥被杀。
'''

RICH["武大郎"] = '''---
id: 武大郎
type: character
name: 武大郎
aliases:
- 武大
gender: 男
book: 水浒传
faction: 市井
first_appear: 第24回
status: 配角
tags:
- 阳谷
relations:
- target: 武松
  type: 兄弟
- target: 潘金莲
  type: 夫妻
- target: 西门庆
  type: 仇敌
summary: 阳谷卖炊饼，被妻与西门庆、王婆毒死。水浒页，不是金瓶梅武大郎。
weight: 50
结局: 砒霜毒死（第25回）
---
## 身份

本页是 **水浒传** 人物。金瓶武大见 [/jinpingmei/c/武大郎](/jinpingmei/c/武大郎)。

## 关键情节

- 第24–25回：娶金莲、被毒、何九收殓。
'''


def write_locations() -> None:
    locs = [
        ("梁山泊", "水域", "第11回", "山东济州梁山泊水寨。聚义厅、忠义堂。小说地理，不是考古 GIS。", ["梁山", "水泊"]),
        ("汴京", "都城", "第1回", "东京开封府。高俅发迹、徽宗朝、招安关节。", ["东京", "开封府"]),
        ("阳谷县", "县治", "第23回", "武松打虎、杀嫂杀西门处。与金瓶清河叙事分书。", ["阳谷"]),
        ("沧州", "州郡", "第8回", "林冲刺配地。草料场、山神庙。", []),
        ("江州", "州郡", "第36回", "宋江配所。浔阳楼反诗、劫法场。", ["浔阳"]),
        ("孟州", "州郡", "第28回", "武松配所。安平寨、快活林。", []),
        ("祝家庄", "庄园", "第46回", "独龙岗祝氏庄，三打祝家庄。", []),
        ("二龙山", "山寨", "第17回", "鲁智深、杨志、武松占山。", ["宝珠寺"]),
    ]
    # 山寨 may not be in enum — check. content.config has 山岭, 庄园, 城关. Use 山岭 for 二龙山.
    cat_map = {"山寨": "山岭", "州郡": "州郡"}
    for id_, cat, first, summary, aliases in locs:
        cat = cat_map.get(cat, cat)
        al = ("\n" + "\n".join(f"- {a}" for a in aliases)) if aliases else " []"
        dump(LOC / f"{id_}.md", f"""---
id: {id_}
type: location
name: {id_}
aliases:{al}
book: 水浒传
category: {cat}
first_appear: {first}
tags:
- {cat}
summary: {summary}
---
## 位置与格局

{summary}

小说层地点，不做梁山 2.5D、不做信史 GIS。

## 关键情节

见回目 {first} 起。
""")


def write_events() -> None:
    events = [
        ("sh-e-yaomo", 1, "误走妖魔", ["汴京"], ["高俅"], "洪太尉龙虎山放走一百单八魔君。全书缘起。", None, "sh-e-quanxi"),
        ("sh-e-quanxi", 3, "拳打镇关西", [], ["鲁智深"], "鲁达为金翠莲三拳打死镇关西，弃官。", "sh-e-yaomo", "sh-e-linchong"),
        ("sh-e-linchong", 10, "风雪山神庙", ["沧州"], ["林冲", "鲁智深", "高俅"], "草料场火起，林冲山神庙杀陆谦，雪夜上梁山。", "sh-e-quanxi", "sh-e-shengchen"),
        ("sh-e-shengchen", 16, "智取生辰纲", [], ["晁盖", "吴用", "杨志", "公孙胜", "刘唐", "阮小二", "阮小五", "阮小七"], "黄泥冈白胜蒙汗药，七星取梁中书生辰纲。", "sh-e-linchong", "sh-e-shaxi"),
        ("sh-e-shaxi", 21, "宋江杀惜", [], ["宋江"], "阎婆惜要挟招文袋，宋江杀惜刺配。", "sh-e-shengchen", "sh-e-dahu"),
        ("sh-e-dahu", 23, "武松打虎", ["阳谷县"], ["武松"], "景阳冈打虎，阳谷都头。", "sh-e-shaxi", "sh-e-shasao"),
        ("sh-e-shasao", 26, "杀嫂祭兄", ["阳谷县"], ["武松", "潘金莲", "西门庆", "王婆", "武大郎", "何九"], "武松杀西门庆、潘金莲、王婆。与金瓶第87回只杀嫂婆不同。", "sh-e-dahu", "sh-e-yuanyang"),
        ("sh-e-yuanyang", 31, "血溅鸳鸯楼", ["孟州"], ["武松", "施恩", "蒋门神"], "张都监赚陷，武松鸳鸯楼报仇，十字坡、二龙山。", "sh-e-shasao", "sh-e-fachi"),
        ("sh-e-fachi", 40, "江州劫法场", ["江州"], ["宋江", "李逵", "戴宗", "晁盖"], "梁山好汉劫法场救宋江、戴宗。", "sh-e-yuanyang", "sh-e-zhujia"),
        ("sh-e-zhujia", 50, "三打祝家庄", ["祝家庄"], ["宋江", "吴用", "石秀", "扈三娘"], "独龙岗三打，一丈青被擒。", "sh-e-fachi", "sh-e-zengtou"),
        ("sh-e-zengtou", 60, "晁盖中箭", ["梁山泊"], ["晁盖", "宋江"], "曾头市史文恭毒箭，晁盖殒命。", "sh-e-zhujia", "sh-e-zuoci"),
        ("sh-e-zuoci", 71, "石碣排座次", ["梁山泊"], ["宋江", "卢俊义", "吴用"], "忠义堂石碣天文，天罡地煞座次。", "sh-e-zengtou", "sh-e-zhaian"),
        ("sh-e-zhaian", 82, "全伙招安", ["汴京"], ["宋江", "高俅"], "宿太尉招安，全伙受封。金批无此段。", "sh-e-zuoci", "sh-e-liao"),
        ("sh-e-liao", 89, "征辽", [], ["宋江", "吴用"], "招安后征大辽。百回与百二十回此段相当。", "sh-e-zhaian", "sh-e-tianhu"),
        ("sh-e-tianhu", 91, "征田虎", [], ["宋江"], "百二十回后增。不写成容与堂百回本文。", "sh-e-liao", "sh-e-wangqing"),
        ("sh-e-wangqing", 101, "征王庆", [], ["宋江"], "百二十回后增。与阳谷西门庆不是同一人。", "sh-e-tianhu", "sh-e-fangla"),
        ("sh-e-fangla", 111, "征方腊", [], ["宋江", "鲁智深", "武松", "林冲"], "睦州方腊。百回此当第91回起。", "sh-e-wangqing", "sh-e-liaoer"),
        ("sh-e-liaoer", 120, "神聚蓼儿洼", ["梁山泊"], ["宋江", "李逵", "吴用", "卢俊义"], "药酒，徽宗梦游梁山泊。", "sh-e-fangla", None),
    ]
    for i, (eid, ch, title, locs, chars, summary, prev, nxt) in enumerate(events):
        loc_s = ("\n" + yaml_list(locs)) if locs else " []"
        char_s = "\n" + yaml_list(chars)
        prev_l = f"prev: {prev}\n" if prev else ""
        next_l = f"next: {nxt}\n" if nxt else ""
        ed = "百二十回全传"
        caution = ""
        if eid in ("sh-e-tianhu", "sh-e-wangqing"):
            caution = "\n## 版本\n\n后增关目。金批七十回无；百回无田虎王庆。不改正文，只在大事记标后增。\n"
        dump(EVT / f"{eid}.md", f"""---
id: {eid}
type: event
book: 水浒传
subtype: milestone
edition: {ed}
title: {title}
chapters:
- {ch}
locations:{loc_s}
characters:{char_s}
{prev_l}{next_l}tags:
- 大事记
summary: {summary}
source: chapters/水浒传/{ch:03d}.md
---
## 结论

{summary}

## 论据（带出处）

第{ch}回。人物：{'、'.join(f'[[{c}]]' for c in chars)}。

## 相关链接

大事记：[/shuihu/saga](/shuihu/saga) · 阅读：[第{ch}回](/shuihu/read/{ch})
{caution}""")


def write_topics() -> None:
    dump(TOP / "成书源流.md", """---
type: topic
book: 水浒传
title: 成书源流
category: 考证
branch: 成书史
derived_from: [宋江, 第1回]
created: 2026-08-20
tags: [成书史, 宣和遗事, 累积]
summary: 史传宋江 → 说话 → 宣和遗事三十六人 → 元杂剧 → 繁本写定。遗事/杂剧只链 raw，不进阅读器。
hypotheses:
  - claim: 《水浒传》是世代累积型小说，施耐庵为重要写定者之一，而非一次写成。
    proponent: 鲁迅《中国小说史略》及小说史主流
    stance: 主流
    evidence:
      - 史传宋江 → 说话 → 《大宋宣和遗事》三十六人 → 元人杂剧 → 繁本
    source: 鲁迅《中国小说史略》
  - claim: 元刊《大宋宣和遗事》是繁本之前最完整的讲史近源。
    stance: 主流
    evidence:
      - 本库 raw 有 史藏/志存记录/大宋宣和遗事.txt
      - 已具杨志卖刀、生辰纲、宋江杀惜等关目
    source: 殆知阁 大宋宣和遗事
---
## 结论

水浒故事不是一次写成的信史，而是**史传 → 说话 → 遗事 → 杂剧 → 繁本评点**的累积。本库以百二十回全传为阅读底本；**宣和遗事、杂剧只链 raw，不进阅读器、不对勘**。梅寄鹤「古本」后五十回不当施作。

```mermaid
flowchart LR
  A[史传宋江] --> B[宋元说话]
  B --> C[宣和遗事]
  C --> D[元人杂剧]
  D --> E[繁本水浒]
  E --> F[百回 / 百二十回]
  E --> G[金圣叹七十回]
```

## 论据（带出处）

| 阶段 | 文本 | 本库 |
|------|------|------|
| 史传 | 《宋史》等宋江记载 | 考证卡，不写入人物身份为信史 |
| 遗事 | 《大宋宣和遗事》 | 只链 raw |
| 繁本 | 百回 / 百二十回 | 阅读默认百二十回全传 |
| 评改 | 贯华堂七十回 | 后置对勘 |

## 相关链接

- [繁本简本与回数](/shuihu/topics/繁本简本与回数) · [作者公案](/shuihu/topics/作者公案) · [招安公案](/shuihu/topics/招安公案)
- 阅读：[第1回](/shuihu/read/1)
- 映射：`docs/水浒学分支与产品映射.md`
""")

    dump(TOP / "繁本简本与回数.md", """---
type: topic
book: 水浒传
title: 繁本简本与回数
category: 考证
branch: 版本学
derived_from: [成书源流, 第71回, 第82回]
created: 2026-08-20
tags: [版本学, 百回, 百二十回, 金批]
summary: 繁本有百回与百二十回；金圣叹腰斩为七十回。本库阅读用百二十回全传，田虎王庆标后增。
hypotheses:
  - claim: 田虎、王庆两截为后增，不是百回繁本原有。
    stance: 主流
    evidence:
      - 百回在招安征辽后直接征方腊
      - 本库第91–110回为田虎王庆，大事记标「后增」
    source: chapters/水浒传/091.md
  - claim: 金圣叹贯华堂本删招安以后，以卢俊义惊噩梦作结。
    stance: 主流
    evidence:
      - 金批七十回 + 楔子；本库 raw 有 金圣叹批评本水浒传.txt，S3 再对勘
    source: 贯华堂本
---
## 结论

默认阅读是殆知阁 **百二十回全传**，不是独立容与堂百回，也不是金批七十回。不把金批倒灌正文；不把田虎王庆写成百回本文。

## 论据（带出处）

- 本库 `chapters/水浒传/` 120 回，edition `百二十回全传`。
- 第91回起田虎，第101回起王庆，第111回起方腊。
- 简本《水浒忠义志传》后置；梅氏古本不当施作。

## 相关链接

- [成书源流](/shuihu/topics/成书源流) · [招安公案](/shuihu/topics/招安公案)
- 大事记：[/shuihu/saga](/shuihu/saga)
""")

    dump(TOP / "作者公案.md", """---
type: topic
book: 水浒传
title: 作者公案
category: 考证
branch: 作者公案
derived_from: [成书源流]
created: 2026-08-20
tags: [作者公案, 施耐庵, 罗贯中]
summary: 施作、罗编、施作罗编、世代累积诸说并存。题署不反证三国作者。
hypotheses:
  - claim: 施耐庵为繁本主要写定者。
    stance: 主流
    evidence:
      - 明人题署多称施耐庵；本库书目暂题施耐庵
    source: 高儒《百川书志》等
  - claim: 罗贯中参与编次或续写。
    stance: 存疑
    evidence:
      - 部分版本题「施耐庵集撰、罗贯中纂修」
      - 与《三国演义》题署纠缠，不能用此反证罗贯中独作三国
    source: 嘉靖郭勋本系统著录
  - claim: 世代累积，施罗皆为写定链上的名字。
    stance: 少数
    evidence:
      - 关目在遗事、杂剧已具雏形
    source: 鲁迅《中国小说史略》
---
## 结论

作者归属一律假说卡，不写入章节正文。本库目录暂题 **施耐庵**。

## 相关链接

- [成书源流](/shuihu/topics/成书源流)
- 三国侧可互见演义「作者公案」，**不**共用战役地图、不反证。
""")

    dump(TOP / "招安公案.md", """---
type: topic
book: 水浒传
title: 招安公案
category: 考证
branch: 作者公案
derived_from: [宋江, 第82回, 第120回]
created: 2026-08-20
tags: [招安, 金批, 忠义]
summary: 招安是主题还是败笔；金批删招安；鲁迅「断尾巴蜻蜓」。不改正文。
hypotheses:
  - claim: 招安是繁本主题之一，宋江「忠义」通向朝廷。
    stance: 主流
    evidence:
      - 百回 / 百二十回有招安、征辽、征方腊
      - 第82回全伙招安
    source: chapters/水浒传/082.md
  - claim: 金圣叹腰斩，以噩梦作结，是「纯化英雄」、去忠义。
    stance: 存疑
    evidence:
      - 贯华堂七十回无招安后半
      - 金批去「忠义」、独恶宋江，属评点层
    source: 金圣叹批评本
  - claim: 鲁迅谓金批本如断尾巴蜻蜓。
    stance: 少数
    evidence:
      - 《中国小说史略》评七十回本
    source: 鲁迅《中国小说史略》
---
## 结论

招安争论进假说卡。金批品第可引，**不把宋江身份改成「奸臣」**。结局随版本 `variants`。

## 相关链接

- [[宋江]] · [繁本简本与回数](/shuihu/topics/繁本简本与回数)
- 大事记招安节点：[/shuihu/saga](/shuihu/saga)
""")


def main() -> None:
    CHAR.mkdir(parents=True, exist_ok=True)
    for id_, nick, n, w, summary in TIANGANG:
        if id_ in RICH:
            continue
        write_thin(id_, nick, n, w, summary)
    for id_, faction, first, n, w, summary, aliases in EXTRAS:
        if id_ in RICH:
            continue
        status = "主角" if w >= 80 else ("重要" if w >= 55 else "配角")
        rels = []
        gender = "女" if id_ in ("扈三娘", "孙二娘", "顾大嫂", "潘金莲") else "男"
        text = fm_char(
            id_, aliases=aliases, faction=faction, first=first, status=status,
            tags=[faction], summary=summary, weight=w, relations=rels, gender=gender,
        )
        body = f"""## 身份

本页是 **水浒传** 人物，不是金瓶梅人物页。

{summary}

## 关键情节

- {first}：首次登场。
"""
        dump(CHAR / f"{id_}.md", text + body)
    for id_, body in RICH.items():
        dump(CHAR / f"{id_}.md", body)
    write_locations()
    write_events()
    write_topics()
    nchar = len(list(CHAR.glob("*.md")))
    print(f"characters {nchar}  locations {len(list(LOC.glob('*.md')))}  events {len(list(EVT.glob('*.md')))}  topics {len(list(TOP.glob('*.md')))}")


if __name__ == "__main__":
    main()
