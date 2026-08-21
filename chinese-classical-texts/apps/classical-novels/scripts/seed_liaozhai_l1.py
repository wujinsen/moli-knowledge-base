#!/usr/bin/env python3
"""L1 种子：聊斋志异 24 名篇人物 + 考证四专题。不改正文。"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAPTER_DIR, CONTENT

BOOK = "聊斋志异"
CHAR = CONTENT / "characters" / BOOK
TOP = CONTENT / "topics" / BOOK
CHAP = CHAPTER_DIR / BOOK

# id, name, aliases, gender, faction, tale_n, tale_title, weight, tags, summary, identity, plot, comment
CHARS: list[dict] = [
    dict(id="宋焘", name="宋焘", aliases=[], gender="男", faction="人", n=1, tale="考城隍", w=62, tags=["人", "城隍"],
         summary="邑廪生，冥中试「有心无心」，乞假养母九年，期满赴河南城隍任。",
         identity="[[考城隍]] 主人公。姊丈之祖，讳焘，邑廪生。病中被召赴冥试，题「一人二人，有心无心」。",
         plot="- 冥试称职，乞终养，关帝准假九年（第1篇）。\n- 九年母卒，浣濯入室而没；岳家见其舆马如神（第1篇）。",
         comment="「有心为善，虽善不赏。无心为恶，虽恶不罚。」是本篇试文，不是人物性格标签。"),
    dict(id="劳山道士", name="劳山道士", aliases=["崂山道士"], gender="男", faction="仙", n=15, tale="劳山道士", w=70, tags=["仙", "道术"],
         summary="劳山道士。王生学穿墙术，归夸于妻，额触硬壁。本库篇题从底本作劳山，不作崂山。",
         identity="[[劳山道士]] 中授术的老道。王生慕仙而惰，只学会穿墙，回家一试即败。",
         plot="- 王生入劳山求道，不堪苦役（第15篇）。\n- 临行乞术，月下宴、穿墙；归夸于妻，额触而壁（第15篇）。",
         comment="异史氏讥「闻巷人有小技，亦必谦抑」，莫把道术写成西游法宝。"),
    dict(id="娇娜", name="娇娜", aliases=[], gender="女", faction="狐", n=22, tale="娇娜", w=80, tags=["狐"],
         summary="皇甫氏狐女，为孔生割创、度红丸救人，后随孔生一家同归。",
         identity="[[娇娜]] 狐女。孔生馆于皇甫氏，胸肿如碗，娇娜金钏束创、薄刃割腐、红丸按肉。",
         plot="- 割创三周，沉痼若失（第22篇）。\n- 孔生猎郊救娇娜于雷劫，娇娜以舌度红丸救其死（第22篇）。",
         comment="孔生娶的是阿松，不是娇娜。人狐恩义，不套收服。"),
    dict(id="青凤", name="青凤", aliases=[], gender="女", faction="狐", n=39, tale="青凤", w=76, tags=["狐"],
         summary="涂山苗裔狐女。耿去病不惧幻鬼，清明救青凤于犬，后迎其叔同住。",
         identity="耿去病所恋狐女，胡叟犹女。叔父化厉鬼相吓，生不动。",
         plot="- 楼下夜会，叔怒斥（第39篇）。\n- 清明犬逼，生提抱以归，乃青凤（第39篇）。",
         comment="涂山谱系是狐自报，不写入人类族谱。"),
    dict(id="画皮", name="画皮", aliases=["画皮厉鬼"], gender="女", faction="鬼", n=40, tale="画皮", w=88, tags=["鬼"],
         summary="披画皮为美人的厉鬼。王生贪色收留，终被刳心；道士斩之。",
         identity="[[画皮]] 中的厉鬼。市上二八姝丽，实则绿面锯齿，铺人皮绘眉目。",
         plot="- 王生携归，道士见邪气（第40篇）。\n- 生窥其绘皮，被刳心；陈氏哺心，道士木剑斩鬼（第40篇）。",
         comment="画皮是厉鬼，不是狐，也不是西游妖怪。禁止填收服者。"),
    dict(id="陆判", name="陆判", aliases=["陆判官"], gender="男", faction="鬼", n=47, tale="陆判", w=74, tags=["鬼", "判官"],
         summary="陵阳陆判官。为朱尔旦换慧心、为妻易美首。朱死后为阴司同僚。",
         identity="阴司陆判。朱尔旦醉邀神像，陆判夜至，剖腹换心。",
         plot="- 换心后文思大进（第47篇）。\n- 吴家女头易其妻首；朱死，陆荐督案务（第47篇）。",
         comment="异史氏「媸皮裹妍骨」。移花接木是判官职事，不是医案。"),
    dict(id="婴宁", name="婴宁", aliases=[], gender="女", faction="狐", n=48, tale="婴宁", w=94, tags=["狐"],
         summary="狐女，秦氏所遗。爱花爱笑，嫁王子服后矢不复笑，墙下恶作剧伤邻子。",
         identity="王子服上元所遇女郎。南山茅屋，鬼母秦氏鞠养。吴生谓狐生女名婴宁。",
         plot="- 含笑拈花，室中嗤嗤（第48篇）。\n- 嫁后墙下枯木藏蝎，邻子死；邑宰不逮，女正色不复笑（第48篇）。",
         comment="异史氏：「我婴宁何常憨耶。」憨笑是表层，不是无心肝。"),
    dict(id="聂小倩", name="聂小倩", aliases=[], gender="女", faction="鬼", n=49, tale="聂小倩", w=90, tags=["鬼"],
         summary="兰若女鬼，被夜叉驱使惑人。宁采臣赠金拒色，小倩从之迁葬，后侍其母。",
         identity="浙人聂小倩，早夭，为夜叉所驱。宁采臣于金华兰若遇之。",
         plot="- 献金与人，宁拒色与金（第49篇）。\n- 迁骨南郊，入宁家为婢，燕赤霞剑囊镇邪（第49篇）。",
         comment="人鬼恩义。夜叉是驱使者，小倩不是画皮一类刳心厉鬼。"),
    dict(id="莲香", name="莲香", aliases=[], gender="女", faction="狐", n=69, tale="莲香", w=84, tags=["狐"],
         summary="西家狐妓。识桑生所昵为鬼，采药三山救其瘵。后托生燕儿，与鬼女李氏同归。",
         identity="桑晓所遇莲香，自言西家妓女，实狐。李氏为鬼。",
         plot="- 戒旦旦伐之，桑不听几死（第69篇）。\n- 三山采药，以香唾下丸；李氏还魂张家（第69篇）。",
         comment="异史氏：生不如狐、死不如鬼。狐鬼对照，不是收服谱。"),
    dict(id="阿宝", name="阿宝", aliases=[], gender="女", faction="人", n=70, tale="阿宝", w=78, tags=["人"],
         summary="邑大贾女。孙子楚断枝指、失魂、化鹦鹉以明志，终赘娶，后进士。",
         identity="[[阿宝]] 名篇女主人公。戏言「去其枝指，余当归之」，生真断指。",
         plot="- 清明随游，生魂随阿宝归（第70篇）。\n- 鹦鹉衔绣履为信誓，生苏后续婚，后成进士（第70篇）。",
         comment="痴是孙子楚的志，不是病理。阿宝以履守约。"),
    dict(id="红玉", name="红玉", aliases=[], gender="女", faction="狐", n=80, tale="红玉", w=82, tags=["狐"],
         summary="广平狐女。助冯相如聘卫氏，宋官抢妻后红玉携其子归，白手再造。",
         identity="自言邻女，实狐。冯翁责逾墙后决绝，赠金使聘卫氏。",
         plot="- 卫氏为宋官所夺，生刺杀仇家（第80篇）。\n- 红玉抱福儿来，治织具租田，复名中举（第80篇）。",
         comment="狐助贫士，不是西门府帮闲。"),
    dict(id="连琐", name="连琐", aliases=[], gender="女", faction="鬼", n=97, tale="连琐", w=72, tags=["鬼"],
         summary="杨于畏斋中女鬼，工诗琵琶。恶客喧扰后缘尽，后以精血喂生，得还阳。",
         identity="杨生斋中夜吟者。诗卷署「连琐书」。",
         plot="- 薛生求见，武生投石，吟顿止（第97篇）。\n- 后复来，嘱杨生勿泄；以气喂生，骨肉重生（第97篇）。",
         comment="人鬼唱和。恶宾吓鬼，不是收服仪式。"),
    dict(id="公孙九娘", name="公孙九娘", aliases=[], gender="女", faction="鬼", n=136, tale="公孙九娘", w=73, tags=["鬼"],
         summary="莱阳于七之难死者。莱阳生冥中成礼，九娘托迁骸骨，生忘其处，九娘怨怼。",
         identity="于七之乱中遇难女鬼。莱阳生赴冥婚宴，与九娘成礼。",
         plot="- 冥中成礼，嘱迁骨（第136篇）。\n- 生忘其处，再往则九娘怨「负骸骨之托」（第136篇）。",
         comment="异史氏痛「古有孝子忠臣，至死不谅于君父」。本篇是于七案的鬼层，不是公案戏。"),
    dict(id="成名", name="成名", aliases=[], gender="男", faction="人", n=137, tale="促织", w=80, tags=["人"],
         summary="华阴里正。缴促织倾家，子化促织得胜，后受抚臣赏，田百顷。",
         identity="[[促织]] 主人公。宣德间宫中尚促织，令责里正。",
         plot="- 得佳虫，子扑死，儿化促织（第137篇）。\n- 斗胜御虫，抚臣赏赉，成名致富（第137篇）。",
         comment="讽征供，不是昆虫图鉴。促织是儿子的化身，不建妖怪页。"),
    dict(id="辛十四娘", name="辛十四娘", aliases=[], gender="女", faction="狐", n=153, tale="辛十四娘", w=75, tags=["狐"],
         summary="狐女。冯生醉忤楚银台，十四娘预知其祸，狱中以术全之。",
         identity="冯生所遇辛十四娘。自言狐，戒生勿使酒。",
         plot="- 生不听，构陷入狱（第153篇）。\n- 十四娘百计出之，后渐隐（第153篇）。",
         comment="预知是狐术，不写入人物「法宝」字段。"),
    dict(id="鸦头", name="鸦头", aliases=[], gender="女", faction="狐", n=174, tale="鸦头", w=71, tags=["狐"],
         summary="娼门狐女。与王文私奔，母追回鞭楚。王文后开肆，鸦头教子成名。",
         identity="妓寮鸦头，实狐。厌为娼，随王文逃。",
         plot="- 私奔被母追，挞楚备至（第174篇）。\n- 王文开肆，鸦头严课其子（第174篇）。",
         comment="娼门是表层身份。不把金瓶帮闲套过来。"),
    dict(id="小谢", name="小谢", aliases=[], gender="女", faction="鬼", n=224, tale="小谢", w=77, tags=["鬼"],
         summary="姜部郎宅中女鬼，与秋容同学于陶生。陶被逮，二女营救，后皆再生。",
         identity="姜宅两鬼女之一（秋容、小谢）。陶望三馆其宅，教之读。",
         plot="- 二女学字，生为师（第224篇）。\n- 生陷狱，小谢、秋容奔走，后借尸还阳（第224篇）。",
         comment="鬼而就学，不是收服。秋容同篇，L1 不另建页。"),
    dict(id="小翠", name="小翠", aliases=[], gender="女", faction="狐", n=288, tale="小翠", w=86, tags=["狐"],
         summary="狐女报恩。嫁王太常痴子元丰，以疯戏解其父危，又以汤浴愈其痴，功成离去。",
         identity="王太常子元丰痴，小翠来为妇。报其父昔年放狐之恩。",
         plot="- 扮皇帝戏弄，解王给谏之陷（第288篇）。\n- 滚水浴元丰，痴愈；小翠被责含笑去（第288篇）。",
         comment="报恩狐。功成不居，不要写成西门府妻妾。"),
    dict(id="司文郎", name="司文郎", aliases=[], gender="男", faction="鬼", n=321, tale="司文郎", w=68, tags=["鬼", "科举"],
         summary="盲僧余杭生遇之。能嗅文知优劣，王平子终第，余杭生被讥。",
         identity="[[司文郎]] 中的盲鬼。宋生（王平子友）死后为司文郎。",
         plot="- 嗅余杭生文，不可向迩（第321篇）。\n- 王平子中，余杭仍黜；僧谓帘中人鼻目并盲（第321篇）。",
         comment="讽科场。司文郎是鬼职，不是人间官名写入身份。"),
    dict(id="席方平", name="席方平", aliases=[], gender="男", faction="人", n=398, tale="席方平", w=87, tags=["人"],
         summary="东安人。父被羊某贿案，席赴冥讼，汤镬锯解不改，后灌口二郎申理。",
         identity="[[席方平]] 主人公。父席廉为羊姓所陷，方平赴地下代讼。",
         plot="- 城隍、郡司、冥王皆贿，方平受烙、锯（第398篇）。\n- 二郎牒至，平反；席廉增寿（第398篇）。",
         comment="人讼鬼狱。灌口二郎是神，不建成西游二郎页。"),
    dict(id="胭脂", name="胭脂", aliases=[], gender="女", faction="人", n=401, tale="胭脂", w=79, tags=["人", "公案"],
         summary="卞氏女。鄂秋隼错认、宿介假冒、毛大杀人。施愚山再审得实，胭脂终归鄂生。",
         identity="东昌卞氏女。自绣履，属意鄂生，狱成几枉。",
         plot="- 宿介冒鄂生，毛大杀其父（第401篇）。\n- 施愚山察胭脂、宿介、毛大三层，正凶伏法（第401篇）。",
         comment="公案三审。施愚山是审官，L1 不另建页。不是金瓶诉讼模块。"),
    dict(id="葛巾", name="葛巾", aliases=[], gender="女", faction="花妖", n=411, tale="葛巾", w=74, tags=["花妖", "牡丹"],
         summary="曹州牡丹精。常大用得配葛巾、玉版，疑为花妖，二女愤而生牡丹去。",
         identity="常大用洛中遇女，自言葛巾。后知其为牡丹。",
         plot="- 大用与葛巾、玉版成家（第411篇）。\n- 生疑非人，二女唾之，化为牡丹（第411篇）。",
         comment="花妖。疑则缘尽。不写入西游妖怪洞府。"),
    dict(id="黄英", name="黄英", aliases=[], gender="女", faction="花妖", n=413, tale="黄英", w=73, tags=["花妖", "菊"],
         summary="菊花精。马子才爱菊，黄英与兄陶生贩菊致富。陶醉化为菊，黄英善居积。",
         identity="马子才所遇黄英。兄陶生善菊。",
         plot="- 陶生醉堕，化为菊（第413篇）。\n- 黄英嫁马，以菊自给，不以贫骄（第413篇）。",
         comment="菊隐。陶生化菊是花妖本相，不是收服。"),
    dict(id="香玉", name="香玉", aliases=[], gender="女", faction="花妖", n=441, tale="香玉", w=76, tags=["花妖", "牡丹"],
         summary="劳山下清宫白牡丹。黄生与香玉、绛雪相好。香玉被移，生哭之，花复萌。",
         identity="宫中白牡丹为香玉，耐冬为绛雪。黄生读书宫中。",
         plot="- 香玉被即墨蓝氏移去，萎（第441篇）。\n- 生日日哭灌，花复生；嘱护花（第441篇）。",
         comment="劳山牡丹。香玉是花，绛雪是耐冬。L1 只建香玉页。"),
]


def dump(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def yaml_list(items: list[str], indent: int = 0) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {x}" for x in items) if items else pad + "[]"


def char_page(c: dict) -> str:
    aliases = yaml_list(c["aliases"], 0) if c["aliases"] else ""
    alias_block = f"aliases:\n{yaml_list(c['aliases'], 2)}\n" if c["aliases"] else "aliases: []\n"
    tags = yaml_list(c["tags"], 2)
    return f"""---
id: {c['id']}
type: character
name: {c['name']}
{alias_block}gender: {c['gender']}
book: {BOOK}
faction: {c['faction']}
first_appear: 第{c['n']}篇
status: 重要
tags:
{tags}
relations: []
summary: {c['summary']}
weight: {c['w']}
性格: {c['faction']}
结局: 见第{c['n']}篇
---
## 身份

{c['identity']}

## 主要关系

见篇中人事。

## 关键情节

{c['plot']}

阅读：[第{c['n']}篇](/liaozhai/read/{c['n']})

## 评析

{c['comment']}
"""


def patch_chapter(n: int, cid: str) -> None:
    path = CHAP / f"{n:03d}.md"
    text = path.read_text(encoding="utf-8")
    new, k = re.subn(
        r"characters: \[\]",
        f"characters:\n- {cid}",
        text,
        count=1,
    )
    if k != 1:
        if f"- {cid}" in text:
            return
        raise SystemExit(f"无法写入人物到 {path.name}")
    path.write_text(new, encoding="utf-8")


TOPICS = [
    (
        "成书源流.md",
        """---
type: topic
book: 聊斋志异
title: 成书源流
category: 考证
branch: 成书史
derived_from: [宋焘, 第1篇]
created: 2026-08-21
tags: [成书史, 淄川, 志怪]
summary: 淄川蒲松龄积腋成裘。自序康熙己未。搜神记等只链 raw，不进阅读器。
hypotheses:
  - claim: 《聊斋志异》是蒲松龄在淄川经营多年的文言短篇集，不是一次写成的章回。
    stance: 主流
    evidence:
      - 自序「集腋为裘，妄续幽冥之录」
      - 康熙己未春日柳泉自题
    source: raw/daizhige/集藏/小说/聊斋志异.txt 自序
---
## 结论

本库阅读单元是**篇**，不是回。成书近源是六朝志怪与唐传奇，不是章回累积。**搜神记、子不语、阅微草堂笔记只链 raw，不进阅读器。** 俚曲、剧作、女聊斋同例。

## 论据（带出处）

| 阶段 | 文本 | 本库 |
|------|------|------|
| 自序 | 康熙己未柳泉自题 | 不进 chapters，见本专题 |
| 阅读 | 殆知阁十二卷本 496 篇 | `/liaozhai/read/1` |
| 前源 | 搜神记等 | 只链 raw |
| 说唱 | 聊斋俚曲 / 剧作 | 只链 raw |

## 相关链接

- [十二卷与青柯亭](/liaozhai/topics/十二卷与青柯亭) · [作者公案](/liaozhai/topics/作者公案) · [志怪谱系](/liaozhai/topics/志怪谱系)
- 阅读：[第1篇 考城隍](/liaozhai/read/1)
- 映射：`docs/聊斋学分支与产品映射.md`
""",
    ),
    (
        "十二卷与青柯亭.md",
        """---
type: topic
book: 聊斋志异
title: 十二卷与青柯亭
category: 考证
branch: 版本学
derived_from: [第1篇, 第15篇]
created: 2026-08-21
tags: [版本学, 铸雪斋, 青柯亭]
summary: 本库读殆知阁十二卷本，卷次近铸雪斋抄本系统。青柯亭十六卷后置，不对勘。
hypotheses:
  - claim: 本库底本为十二卷，近铸雪斋抄本系统，不是青柯亭刻本十六卷。
    stance: 主流
    evidence:
      - 原文卷目卷一至卷十二
      - 篇题作劳山道士，不作崂山
    source: raw/daizhige/集藏/小说/聊斋志异.txt
  - claim: 张友鹤三会本是校注本，不是本库阅读层。
    stance: 主流
    evidence:
      - 本库只读殆知阁 txt，不改正文
    source: AGENTS.md
---
## 结论

阅读默认：**十二卷本**（496 篇）。青柯亭、三会本、手稿本后置，**不开对勘顶栏**。篇题从底本，「劳山」不改「崂山」。同题两见（三生、雹神、龙等）用篇次区分，不合并。

## 论据（带出处）

| 系统 | 卷数 | 本库 |
|------|------|------|
| 铸雪斋抄本系统 | 12 卷 | 阅读层（殆知阁） |
| 青柯亭刻本 | 16 卷 | 后置 |
| 三会本 | 校注 | 不进 raw、不改正文 |

## 相关链接

- [成书源流](/liaozhai/topics/成书源流) · 阅读：[劳山道士](/liaozhai/read/15)
""",
    ),
    (
        "作者公案.md",
        """---
type: topic
book: 聊斋志异
title: 作者公案
category: 考证
branch: 作者公案
derived_from: [第1篇]
created: 2026-08-21
tags: [作者, 蒲松龄, 柳泉]
summary: 目录题蒲松龄，号柳泉。自序「松落落秋萤之火」。不把俚曲作者问题倒灌志异正文。
hypotheses:
  - claim: 《聊斋志异》作者为淄川蒲松龄。
    stance: 主流
    evidence:
      - 题署蒲松龄著
      - 自序柳泉自题，述先大人梦瞿昙入室
    source: raw/daizhige/集藏/小说/聊斋志异.txt
---
## 结论

书目作者**蒲松龄**。自序是作者自我陈述，不进 `chapters/`。俚曲、剧作是否全出蒲氏，另案，不写入志异人物身份。

## 论据（带出处）

自序：「才非干宝，雅爱搜神；情类黄州，喜人谈鬼。」「寄托如此，亦足悲矣。」

## 相关链接

- [成书源流](/liaozhai/topics/成书源流)
""",
    ),
    (
        "志怪谱系.md",
        """---
type: topic
book: 聊斋志异
title: 志怪谱系
category: 考证
branch: 成书史
derived_from: [画皮, 婴宁]
created: 2026-08-21
tags: [志怪, 搜神记, 阅微]
summary: 前源搜神记等，并世子不语与阅微，后脉谐铎萤窗。一律只链 raw，不混人物页。
hypotheses:
  - claim: 聊斋与纪昀阅微、袁枚子不语是并世对照，不是同一 wiki 书。
    stance: 主流
    evidence:
      - 本库分书：人物页 book 必为聊斋志异
    source: docs/聊斋学分支与产品映射.md
---
## 结论

花妖狐鬼是聊斋自己的格子，**不是西游收服对象**。谱系对照只链：

- 前源：`子藏/笔记/搜神记.txt`、酉阳杂俎、夷坚志
- 并世：子不语、阅微草堂笔记
- 后脉：谐铎、萤窗异草、淞隐漫录
- 拟作：女聊斋志异
- 说唱：聊斋俚曲集、剧作三种、小曲

禁止把上述书的人物改挂 `book: 聊斋志异`。

## 相关链接

- 图鉴：[/liaozhai/bestiary](/liaozhai/bestiary) · [十二卷与青柯亭](/liaozhai/topics/十二卷与青柯亭)
""",
    ),
]


def main() -> None:
    CHAR.mkdir(parents=True, exist_ok=True)
    TOP.mkdir(parents=True, exist_ok=True)
    for c in CHARS:
        dump(CHAR / f"{c['id']}.md", char_page(c))
        patch_chapter(c["n"], c["id"])
        print(f"  char {c['id']} ← 第{c['n']}篇 {c['tale']}")
    for name, body in TOPICS:
        dump(TOP / name, body)
        print(f"  topic {name}")
    print(f"done: {len(CHARS)} characters, {len(TOPICS)} topics")


if __name__ == "__main__":
    main()
