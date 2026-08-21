#!/usr/bin/env python3
"""S1 种子：山海经 24 神兽神人 + 10 名山 + 考证四专题。不改正文。"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAPTER_DIR, CONTENT

BOOK = "山海经"
CHAR = CONTENT / "characters" / BOOK
LOC = CONTENT / "locations" / BOOK
TOP = CONTENT / "topics" / BOOK
CHAP = CHAPTER_DIR / BOOK
SLUG = "shanhai"

# id, name, aliases, gender, faction, jing_n, jing_title, weight, tags, summary, identity, plot, comment
CHARS: list[dict] = [
    dict(id="狌狌", name="狌狌", aliases=["猩猩"], gender="", faction="兽", n=1, jing="南山经", w=70, tags=["兽"],
         summary="招摇之山。状如禺而白耳，伏行人走，食之善走。",
         identity="[[南山经]] 招摇之山兽。底本「其状如禺而白耳，伏行人走，其名曰狌狌」。",
         plot="- 招摇之山，食之善走（第1经）。",
         comment="禺属，不是西游妖怪。禁止填收服者。"),
    dict(id="鹿蜀", name="鹿蜀", aliases=[], gender="", faction="兽", n=1, jing="南山经", w=62, tags=["兽"],
         summary="杻阳之山。马状白首、虎文赤尾，佩之宜子孙。",
         identity="[[南山经]] 杻阳之山兽。状如马而白首，其文如虎而赤尾，其音如谣。",
         plot="- 佩其皮尾宜子孙（第1经）。",
         comment="宜子孙是佩用，不是人物性格。"),
    dict(id="猼訑", name="猼訑", aliases=[], gender="", faction="兽", n=1, jing="南山经", w=58, tags=["兽"],
         summary="基山。羊状九尾四耳，目在背，佩之不畏。",
         identity="[[南山经]] 基山兽。状如羊，九尾四耳，其目在背。",
         plot="- 佩之不畏（第1经）。",
         comment="目在背是状貌，不写入法宝。"),
    dict(id="九尾狐", name="九尾狐", aliases=["青丘狐"], gender="", faction="兽", n=1, jing="南山经", w=88, tags=["兽"],
         summary="青丘之山。状如狐而九尾，音如婴儿，能食人，食者不蛊。",
         identity="[[南山经]] 青丘之山兽。郭注「即九尾狐」。海外另有青丘国，不与此山合并。",
         plot="- 青丘之山，能食人，食者不蛊（第1经）。",
         comment="山经青丘狐与海外青丘国是两处。不写成封神妲己。"),
    dict(id="凤凰", name="凤凰", aliases=["凤皇"], gender="", faction="鸟", n=1, jing="南山经", w=86, tags=["鸟"],
         summary="丹穴之山。鸡状五采，见则天下安宁。",
         identity="[[南山经]] 丹穴之山鸟。首文德、翼义、背礼、膺仁、腹信。",
         plot="- 饮食自然，自歌自舞，见则天下安宁（第1经）。",
         comment="祥瑞鸟。不是西游凤凰。"),
    dict(id="颙", name="颙", aliases=[], gender="", faction="鸟", n=1, jing="南山经", w=64, tags=["鸟"],
         summary="令丘之山。枭状人面四目有耳，见则天下大旱。",
         identity="[[南山经]] 令丘之山鸟。状如枭，人面四目而有耳，其鸣自号。",
         plot="- 见则天下大旱（第1经）。",
         comment="旱征。与鱄鱼对读，不写成妖怪洞府。"),
    dict(id="精卫", name="精卫", aliases=["女娃"], gender="女", faction="鸟", n=3, jing="北山经", w=94, tags=["鸟"],
         summary="发鸠之山。炎帝少女女娃溺东海，化为鸟，衔木石堙海。",
         identity="[[北山经]] 发鸠之山鸟。状如乌，文首白喙赤足。是炎帝之少女名曰女娃。",
         plot="- 游于东海溺而不返，故为精卫（第3经）。\n- 常衔西山之木石以堙于东海（第3经）。",
         comment="化鸟是本经叙事，不是收服。"),
    dict(id="狍鸮", name="狍鸮", aliases=["饕餮"], gender="", faction="兽", n=3, jing="北山经", w=80, tags=["兽"],
         summary="钩吾之山。羊身人面，目在腋下。郭注即左传饕餮。",
         identity="[[北山经]] 钩吾之山兽。状如羊身人面，其目在腋下，虎齿人爪，其音如婴儿，是食人。",
         plot="- 郭注：为物贪淋，像在夏鼎，左传所谓饕餮（第3经）。",
         comment="规范 id 从底本狍鸮；饕餮进 aliases，不另建页。"),
    dict(id="窫窳", name="窫窳", aliases=[], gender="", faction="兽", n=3, jing="北山经", w=72, tags=["兽", "神"],
         summary="少咸之山牛状食人；海内则龙首，为贰负臣所杀而化。",
         identity="[[北山经]] 少咸之山：状如牛而赤身人面马足，是食人。[[海内南经]] / [[海内西经]] 另见龙首化身。",
         plot="- 少咸之山食人（第3经）。\n- 海内：贰负之臣杀窫窳，蛇身人面（第11经）。",
         comment="山经与海内经状貌不同，不合并成两页，在本页并列。"),
    dict(id="帝江", name="帝江", aliases=["帝鸿", "浑敦", "混沌"], gender="", faction="神", n=2, jing="西山经", w=84, tags=["神"],
         summary="天山。黄囊六足四翼，浑敦无面目，识歌舞。",
         identity="[[西山经]] 天山神。状如黄囊，赤如丹火，六足四翼，浑敦无面目，是识歌舞，实惟帝江。",
         plot="- 天山英水注汤谷，帝江居之（第2经）。",
         comment="郭注引庄子中央之帝混沌。不写成西游混沌。"),
    dict(id="陆吾", name="陆吾", aliases=["肩吾"], gender="", faction="神", n=2, jing="西山经", w=82, tags=["神"],
         summary="昆仑之丘司守。虎身九尾，人面虎爪，司天之九部及帝之囿时。",
         identity="[[西山经]] 昆仑之丘，「是实惟帝之下都，神陆吾司之」。郭注即肩吾。",
         plot="- 司天之九部及帝之囿时（第2经）。",
         comment="昆仑守神。不写成西游土地。"),
    dict(id="西王母", name="西王母", aliases=[], gender="女", faction="神", n=2, jing="西山经", w=96, tags=["神"],
         summary="玉山所居。人状豹尾虎齿善啸，蓬发戴胜，司天之厉及五残。",
         identity="[[西山经]] 玉山「是西王母所居也」。[[海内北经]] 梯几戴胜；[[大荒西经]] 穴处昆仑。",
         plot="- 玉山：豹尾虎齿而善啸，蓬发戴胜（第2经）。\n- 三青鸟为取食（第2经 / 第12经）。\n- 大荒西经穴处昆仑之丘（第16经）。",
         comment="本经是山经神，不是穆天子瑶池宴会本身。穆天子传只链 raw。"),
    dict(id="毕方", name="毕方", aliases=[], gender="", faction="鸟", n=2, jing="西山经", w=68, tags=["鸟"],
         summary="章莪之山。一足赤文，见则其邑有譌火。",
         identity="[[西山经]] 章莪之山鸟。状如鹤，一足，赤文青质而白喙。海外南经亦见毕方鸟。",
         plot="- 其鸣自叫，见则其邑有譌火（第2经）。",
         comment="火征。郭序「东方生晓毕方之名」是郭序，不进经文。"),
    dict(id="三青鸟", name="三青鸟", aliases=[], gender="", faction="鸟", n=2, jing="西山经", w=74, tags=["鸟"],
         summary="三危之山。为西王母取食。大荒西经名大鵹、少鵹、青鸟。",
         identity="[[西山经]] 三危之山「三青鸟居之」。郭注主为西王母取食。",
         plot="- 三危之山广员百里（第2经）。\n- 海内北经：其南有三青鸟为西王母取食（第12经）。",
         comment="西王母使者。不写成三只独立人物页。"),
    dict(id="穷奇", name="穷奇", aliases=[], gender="", faction="兽", n=2, jing="西山经", w=76, tags=["兽"],
         summary="邽山。牛状猬毛，音如嗥狗，是食人。",
         identity="[[西山经]] 邽山兽。状如牛猬毛，名曰穷奇，是食人。",
         plot="- 邽山蒙水注洋水（第2经）。",
         comment="食人兽。郭注或云似虎有翼。不写成封神部将。"),
    dict(id="形天", name="形天", aliases=["刑天"], gender="", faction="神", n=7, jing="海外西经", w=92, tags=["神"],
         summary="与帝争神，断首葬常羊之山，以乳为目、脐为口，操干戚以舞。底本作形天。",
         identity="[[海外西经]] 「形天与帝至此争神」。规范 id 从底本，刑天进 aliases。",
         plot="- 帝断其首，葬之常羊之山（第7经）。\n- 乃以乳为目，以脐为口，操干戚以舞（第7经）。",
         comment="陶诗作刑天，是异文，不改正文。"),
    dict(id="烛龙", name="烛龙", aliases=["烛阴", "烛隂"], gender="", faction="神", n=8, jing="海外北经", w=90, tags=["神"],
         summary="钟山之神。视为昼暝为夜，人面蛇身赤色。大荒北经谓之烛龙。",
         identity="[[海外北经]] 钟山之神名曰烛隂。郭注「烛龙也」。[[大荒北经]] 章尾山「是谓烛龙」。",
         plot="- 视为昼暝为夜，吹为冬呼为夏（第8经）。\n- 章尾山直目正乘，是烛九阴（第17经）。",
         comment="海外烛阴与大荒烛龙同页，不拆成两神。"),
    dict(id="夸父", name="夸父", aliases=[], gender="男", faction="神", n=8, jing="海外北经", w=93, tags=["神"],
         summary="与日逐走，饮河渭不足，道渴死，弃杖化为邓林。",
         identity="[[海外北经]] 「夸父与日逐走入日」。[[大荒北经]] 后土生信、信生夸父；又云应龙杀夸父。",
         plot="- 渴欲得饮，饮于河渭，未至大泽而死，弃其杖化为邓林（第8经）。\n- 大荒北经：欲追日景，逮之于禺谷（第17经）。",
         comment="两经死法不同（渴死 / 应龙杀），并列异文，不调和。"),
    dict(id="相柳", name="相柳", aliases=["相桞", "相繇"], gender="", faction="神", n=8, jing="海外北经", w=78, tags=["神"],
         summary="共工之臣。九首食于九山，禹杀之，血腥不可以种五谷。",
         identity="[[海外北经]] 共工之臣曰相桞氏。[[大荒北经]] 作相繇。",
         plot="- 九首人面蛇身而青；禹杀相桞，厥之三仞三沮，乃以为众帝之台（第8经）。",
         comment="底本相桞即相柳。不写成封神水神。"),
    dict(id="开明兽", name="开明兽", aliases=["开明"], gender="", faction="兽", n=11, jing="海内西经", w=80, tags=["兽", "神"],
         summary="昆仑墟九门守兽。身大类虎而九首皆人面，东向立昆仑上。",
         identity="[[海内西经]] 海内昆仑之墟，面有九门，门有开明兽守之。",
         plot="- 身大类虎而九首皆人面，东向立昆仑上（第11经）。",
         comment="昆仑门卫。陆吾是山经司守，开明是海内门兽，不合并。"),
    dict(id="贰负", name="贰负", aliases=[], gender="男", faction="神", n=11, jing="海内西经", w=73, tags=["神"],
         summary="与臣危杀窫窳，帝梏之疏属之山，桎右足、反缚两手。",
         identity="[[海内西经]] 贰负之臣曰危，危与贰负杀窫窳。",
         plot="- 帝乃梏之疏属之山，桎其右足，反缚两手与发（第11经）。",
         comment="郭序刘向辨盗械之尸即此条。不进经文身份。"),
    dict(id="女娲", name="女娲", aliases=[], gender="女", faction="神", n=16, jing="大荒西经", w=85, tags=["神"],
         summary="大荒西经有神十人名曰女娲之肠，化为神处栗广之野。",
         identity="[[大荒西经]] 女娲之肠化为神。郭注：古神女而帝者，人面蛇身，一日中七十变。",
         plot="- 有神十人名曰女娲之肠，化为神，处栗广之野（第16经）。",
         comment="本经只见肠化，不把补天倒灌经文。不与封神女娲共用页。"),
    dict(id="黄帝", name="黄帝", aliases=[], gender="男", faction="神", n=2, jing="西山经", w=88, tags=["神", "人"],
         summary="西山经食飨峚山玉膏；昆仑为帝之下都。海内经屡见作为。",
         identity="山经、海内经层累中的帝。[[西山经]] 峚山玉膏「黄帝是食是飨」；昆仑「帝之下都」。",
         plot="- 峚山玉膏，黄帝是食是飨（第2经）。\n- 昆仑之丘是实惟帝之下都（第2经）。",
         comment="不是史书黄帝本纪。不写入封神元始。"),
    dict(id="蚩尤", name="蚩尤", aliases=[], gender="男", faction="神", n=17, jing="大荒北经", w=77, tags=["神"],
         summary="应龙杀蚩尤与夸父。作兵者。",
         identity="[[大荒北经]] 应龙处南极，杀蚩尤与夸父。郭注蚩尤作兵者。",
         plot="- 应龙杀蚩尤与夸父，不得复上，故下数旱（第17经）。",
         comment="大荒战征。不写成封神闻仲部将。"),
]


PLACES: list[dict] = [
    dict(id="招摇山", name="招摇山", aliases=["招摇之山"], cat="山岭", typ="location", n=1,
         occ=["狌狌"], tags=["南山经"],
         summary="南山经之首。临西海，多桂金玉。祝余、迷谷、狌狌所出。",
         body="底本「南山经之首曰防山，其首曰招摇之山」。四库本作防山，郝/袁多作鹊山，不改正文。"),
    dict(id="丹穴山", name="丹穴山", aliases=["丹穴之山"], cat="山岭", typ="location", n=1,
         occ=["凤凰"], tags=["南山经"],
         summary="南次三经。丹水南注渤海。凤凰所出。",
         body="有鸟焉其状如鸡五采而文名曰凤凰，见则天下安宁。"),
    dict(id="羽山", name="羽山", aliases=[], cat="山岭", typ="location", n=1,
         occ=[], tags=["南山经"],
         summary="南次二经。多雨无草木。郭注或谓鲧殛处，又谓道里不相应。",
         body="郭注「计此道里不相应，似非也」。神话羽山与本经道里分层，不写成一处 GIS。"),
    dict(id="会稽山", name="会稽山", aliases=["会稽之山"], cat="山岭", typ="location", n=1,
         occ=[], tags=["南山经"],
         summary="南次二经。四方，上多金玉。郭注山阴县南有禹冢。",
         body="小说地理。郭注今地比附不写入坐标。"),
    dict(id="昆仑", name="昆仑", aliases=["昆仑之丘", "昆仑之墟"], cat="仙山", typ="realm", n=2,
         occ=["陆吾", "开明兽", "西王母"], tags=["西山经", "海内西经", "大荒西经"],
         summary="帝之下都。山经陆吾司之；海内开明守门；大荒亦有昆仑之丘。",
         body="三层昆仑不合并成一座今地。穆天子传只链 raw。不做 GIS。"),
    dict(id="玉山", name="玉山", aliases=["玉山之山"], cat="山岭", typ="location", n=2,
         occ=["西王母"], tags=["西山经"],
         summary="西次三经。西王母所居。多玉石。",
         body="郭注穆天子传谓之群玉之山。瑶池宴会在注，不改正文。"),
    dict(id="不周山", name="不周山", aliases=["不周之山"], cat="山岭", typ="location", n=2,
         occ=[], tags=["西山经", "大荒西经"],
         summary="西次三经山形有缺。大荒西经「有山而不合名曰不周负子」。",
         body="郭注淮南共工触不周。共工触山是注引，不写入山经本文为事实。"),
    dict(id="三危山", name="三危山", aliases=["三危之山"], cat="山岭", typ="location", n=2,
         occ=["三青鸟"], tags=["西山经"],
         summary="西次三经。三青鸟所居，广员百里。",
         body="郭注今在敦煌，窜三苗于三危。今地比附不进 GIS。"),
    dict(id="发鸠山", name="发鸠山", aliases=["发鸠之山"], cat="山岭", typ="location", n=3,
         occ=["精卫"], tags=["北山经"],
         summary="北次三经。精卫所出。漳水东注于河。",
         body="郭注今在上党郡长子县西。不把今地写入坐标。"),
    dict(id="钟山", name="钟山", aliases=["钟山之山", "章尾山"], cat="山岭", typ="location", n=8,
         occ=["烛龙"], tags=["海外北经", "大荒北经"],
         summary="海外北经钟山之神烛阴。大荒北经章尾山烛龙。",
         body="两山名并列本页，不另造 GIS 连线。"),
]


SUMMARIES = {
    1: "南山一经三经四十山。招摇至南禺。狌狌、九尾狐、凤凰、颙。",
    2: "西山四经。华山至騩山。昆仑、玉山、不周、天山帝江、邽山穷奇。",
    3: "北山一经三经。钩吾狍鸮、发鸠精卫、少咸窫窳。",
    4: "东山四经。山川道里与鱼兽。",
    5: "中山十二经，五藏山经之最繁。",
    6: "海外自西南陬至东南陬。羽民、毕方、讙头。",
    7: "海外自西南陬至西北陬。形天争神、轩辕之丘。",
    8: "海外自东北陬至西北陬。烛阴、相柳、夸父逐日。",
    9: "海外自东南陬至东北陬。",
    10: "海内南经。狌狌、窫窳、建木。",
    11: "海内西经。昆仑墟、开明兽、贰负、窫窳之尸。",
    12: "海内北经。西王母梯几、三青鸟、犬封。",
    13: "海内东经。洲国川水。",
    14: "大荒东经。应龙、蚩尤、夸父。",
    15: "大荒南经。",
    16: "大荒西经。不周、女娲之肠、西王母穴处昆仑。",
    17: "大荒北经。夸父、相繇、烛龙、蚩尤。",
    18: "海内经。建木、窫窳、黄帝所为。郝/郭谓此篇与大荒「进在外」。",
}


TOPICS = [
    (
        "成书源流.md",
        """---
type: topic
book: 山海经
title: 成书源流
category: 考证
branch: 成书史
derived_from: [西王母, 第1经]
created: 2026-08-22
tags: [成书史, 禹益, 战国]
summary: 题禹益是假说。层累在战国至汉。穆天子、博物志、神异经只链 raw。
hypotheses:
  - claim: 《山海经》不是夏禹、伯益一次写成的地理志，而是战国至汉的层累文本。
    stance: 主流
    evidence:
      - 书中有秦汉地名
      - 四库提要「周秦间人所述而后来好异者又附益」
    source: raw/daizhige/子藏/笔记/山海经.txt 提要
---
## 结论

本库阅读单元是**经**，不是回。成书近源是先秦博物与神话地理，不是章回。**穆天子传、博物志、神异经只链 raw，不进阅读器。**

## 论据（带出处）

| 阶段 | 文本 | 本库 |
|------|------|------|
| 题署 | 禹 / 伯益 | 假说卡，见作者公案 |
| 阅读 | 四库郭璞注十八卷 | `/shanhai/read/1` |
| 近源 | 穆天子传 | 只链 raw |
| 晋以后 | 博物志 / 神异经 | 只链 raw |

## 相关链接

- [十八篇与郭注](/shanhai/topics/十八篇与郭注) · [作者公案](/shanhai/topics/作者公案) · [志怪谱系](/shanhai/topics/志怪谱系)
- 阅读：[第1经 南山经](/shanhai/read/1)
- 映射：`docs/山海经学分支与产品映射.md`
""",
    ),
    (
        "十八篇与郭注.md",
        """---
type: topic
book: 山海经
title: 十八篇与郭注
category: 考证
branch: 版本学
derived_from: [第1经, 第18经]
created: 2026-08-22
tags: [版本学, 郭璞, 刘秀]
summary: 本库读四库郭璞注十八卷。汉志十三篇与刘秀十八篇不合。大荒、海内经或「进在外」。袁校、广注后置。
hypotheses:
  - claim: 本库底本为四库郭璞注十八卷，对应刘秀奏十八篇系统。
    stance: 主流
    evidence:
      - 原文卷目卷一至卷十八
      - 南山经至海内经
    source: raw/daizhige/子藏/笔记/山海经.txt
  - claim: 大荒四经与卷十八海内经可能是刘秀以后附入（「进在外」）。
    stance: 存疑
    evidence:
      - 道藏目录「此海内经及大荒经本皆进在外」
    source: raw/daizhige/道藏/正统道藏太玄部/山海经.txt
  - claim: 袁珂《山海经校注》是现代校注，不是本库阅读层。
    stance: 主流
    evidence:
      - 本库只读殆知阁四库 txt，不改正文
    source: AGENTS.md
---
## 结论

阅读默认：**四库郭璞注本**（18 经）。道藏本、史藏白文、袁珂校注、吴任臣广注后置，**不开对勘顶栏**。篇题从底本：形天不改刑天；防山不改鹊山。

## 论据（带出处）

| 系统 | 卷数 | 本库 |
|------|------|------|
| 刘秀奏 / 四库郭注 | 18 卷 | 阅读层 |
| 汉志 | 13 篇 | 考证；与十八篇不合 |
| 道藏太玄部 | 18 卷郭注 | 只链 |
| 袁珂校注 | 今人 | 后置 |
| 吴任臣广注 | 清人 | 后置 |

## 相关链接

- [成书源流](/shanhai/topics/成书源流) · 阅读：[海内经](/shanhai/read/18)
""",
    ),
    (
        "作者公案.md",
        """---
type: topic
book: 山海经
title: 作者公案
category: 考证
branch: 作者公案
derived_from: [第1经]
created: 2026-08-22
tags: [作者, 禹, 伯益]
summary: 目录题禹益是传说。刘秀校上、郭璞作注。不把禹益写入经文作者事实。
hypotheses:
  - claim: 题夏禹、伯益所作，是汉以来传说，不是本库作者事实。
    stance: 主流
    evidence:
      - 刘秀奏「禹别九州……益等类物善恶著山海经」
      - 四库提要已疑周秦间人
    source: raw/daizhige/子藏/笔记/山海经.txt
  - claim: 郭璞是注者，不是著者。
    stance: 主流
    evidence:
      - 卷端「晋郭璞撰」实为注
    source: raw/daizhige/子藏/笔记/山海经.txt
---
## 结论

书目作者题 **禹益（假说）**。郭璞是注家。刘秀是校上者。诸说见假说卡，不写入经文身份。

## 论据（带出处）

四库提要：列子、王充、赵晔推衍禹益之说，「观书中载夏后启、周文王及秦汉长沙象郡……殆周秦间人所述」。

## 相关链接

- [成书源流](/shanhai/topics/成书源流)
""",
    ),
    (
        "志怪谱系.md",
        """---
type: topic
book: 山海经
title: 志怪谱系
category: 考证
branch: 成书史
derived_from: [西王母, 精卫]
created: 2026-08-22
tags: [志怪, 穆天子, 博物志]
summary: 近源穆天子传，并世/后脉博物志、神异经。一律只链 raw。神兽不是西游妖怪。
hypotheses:
  - claim: 山海经神兽与西游妖怪、封神仙班分书，不共用人物页。
    stance: 主流
    evidence:
      - 本库分书：人物页 book 必为山海经
    source: docs/山海经学分支与产品映射.md
---
## 结论

神兽是山海经自己的格子，**不是西游收服对象**。谱系对照只链：

- 近源：`子藏/笔记/穆天子传.txt`（西王母 / 昆仑）
- 晋人博物：`子藏/笔记/博物志.txt`
- 托名：`子藏/笔记/神异经.txt`
- 郭注另一系统：`道藏/正统道藏太玄部/山海经.txt`
- 清人：`子藏/笔记/山海经广注.txt`
- 今人：`史藏/志存记录/山海经校注.txt`（袁珂，后置）

禁止把上述书的人物改挂 `book: 山海经`。西王母不与封神女娲、西游王母共用页。

## 相关链接

- 图鉴：[/shanhai/bestiary](/shanhai/bestiary) · [十八篇与郭注](/shanhai/topics/十八篇与郭注)
""",
    ),
]


def dump(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def yaml_list(items: list[str], indent: int = 2) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {x}" for x in items) if items else pad.rstrip() + " []"


def yaml_scalar(s: str) -> str:
    if any(c in s for c in ':#\'"\n[]{}'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def char_page(c: dict) -> str:
    aliases = yaml_list(c["aliases"]) if c["aliases"] else "[]"
    alias_block = f"aliases:\n{aliases}\n" if c["aliases"] else "aliases: []\n"
    gender = f"gender: {c['gender']}\n" if c["gender"] else ""
    tags = yaml_list(c["tags"])
    return f"""---
id: {c['id']}
type: character
name: {c['name']}
{alias_block}{gender}book: {BOOK}
faction: {c['faction']}
first_appear: 第{c['n']}经
status: 重要
tags:
{tags}
relations: []
summary: {yaml_scalar(c['summary'])}
weight: {c['w']}
性格: {c['faction']}
结局: 见第{c['n']}经
---
## 身份

{c['identity']}

## 主要关系

见经中名物。不套西游师徒收服。

## 关键情节

{c['plot']}

阅读：[第{c['n']}经 {c['jing']}](/{SLUG}/read/{c['n']})

## 评析

{c['comment']}
"""


def loc_page(p: dict) -> str:
    aliases = yaml_list(p["aliases"]) if p["aliases"] else "[]"
    alias_block = f"aliases:\n{aliases}\n" if p["aliases"] else "aliases: []\n"
    occ = yaml_list(p["occ"]) if p["occ"] else "[]"
    occ_block = f"occupants:\n{occ}\n" if p["occ"] else "occupants: []\n"
    tags = yaml_list(p["tags"])
    appear = yaml_list([f"第{p['n']}经"])
    return f"""---
id: {p['id']}
type: {p['typ']}
name: {p['name']}
{alias_block}book: {BOOK}
category: {p['cat']}
{occ_block}first_appear: 第{p['n']}经
appear_in:
{appear}
tags:
{tags}
summary: {yaml_scalar(p['summary'])}
---
## 位置与格局

{p['body']}

## 居住者 / 关联

见 occupants。小说地理，**不是**今地 GIS。

## 关键情节

见第{p['n']}经。阅读：[第{p['n']}经](/{SLUG}/read/{p['n']})

## 评析

名山是经文坐标，不写成考古遗址。
"""


def patch_fm_list(path: Path, key: str, ids: list[str], summary: str | None = None) -> None:
    text = path.read_text(encoding="utf-8")
    ids = list(dict.fromkeys(ids))
    block = f"{key}:\n" + "\n".join(f"- {i}" for i in ids)
    if re.search(rf"^{key}: \[\]", text, re.M):
        text = re.sub(rf"^{key}: \[\]", block, text, count=1, flags=re.M)
    elif re.search(rf"^{key}:\n", text, re.M):
        pass
    else:
        raise SystemExit(f"{path.name} 无 {key}")
    if summary and "summary:" not in text.split("---", 2)[1]:
        text = text.replace("locations: []\n---", f"locations: []\nsummary: {yaml_scalar(summary)}\n---", 1)
        if "summary:" not in text.split("---", 2)[1]:
            text = re.sub(r"(source: .+\n)", rf"\1summary: {yaml_scalar(summary)}\n", text, count=1)
    path.write_text(text, encoding="utf-8")


def ensure_summary(path: Path, summary: str) -> None:
    text = path.read_text(encoding="utf-8")
    fm, body = text.split("---", 2)[1], text.split("---", 2)[2]
    if "summary:" in fm:
        return
    fm = fm.rstrip() + f"\nsummary: {yaml_scalar(summary)}\n"
    path.write_text("---" + fm + "---" + body, encoding="utf-8")


def main() -> None:
    CHAR.mkdir(parents=True, exist_ok=True)
    LOC.mkdir(parents=True, exist_ok=True)
    TOP.mkdir(parents=True, exist_ok=True)

    by_chap_c: dict[int, list[str]] = {}
    by_chap_l: dict[int, list[str]] = {}

    for c in CHARS:
        dump(CHAR / f"{c['id']}.md", char_page(c))
        by_chap_c.setdefault(c["n"], []).append(c["id"])
        print(f"  char {c['id']} ← 第{c['n']}经 {c['jing']}")

    for p in PLACES:
        dump(LOC / f"{p['id']}.md", loc_page(p))
        by_chap_l.setdefault(p["n"], []).append(p["id"])
        print(f"  loc  {p['id']} ← 第{p['n']}经")

    extra_chap = {
        11: ["窫窳", "西王母"],
        12: ["西王母", "三青鸟"],
        16: ["西王母"],
        17: ["夸父", "相柳", "烛龙", "蚩尤"],
        18: ["窫窳", "黄帝"],
    }
    for n, ids in extra_chap.items():
        by_chap_c.setdefault(n, []).extend(ids)

    extra_loc = {11: ["昆仑"], 12: ["玉山"], 16: ["昆仑", "不周山"], 17: ["钟山"]}
    for n, ids in extra_loc.items():
        by_chap_l.setdefault(n, []).extend(ids)

    for n in range(1, 19):
        path = CHAP / f"{n:03d}.md"
        if not path.exists():
            raise SystemExit(f"缺经文 {path}")
        ensure_summary(path, SUMMARIES[n])
        if n in by_chap_c:
            patch_fm_list(path, "characters", by_chap_c[n])
        if n in by_chap_l:
            patch_fm_list(path, "locations", by_chap_l[n])

    for name, body in TOPICS:
        dump(TOP / name, body)
        print(f"  topic {name}")
    print(f"done: {len(CHARS)} characters, {len(PLACES)} places, {len(TOPICS)} topics")


if __name__ == "__main__":
    main()
