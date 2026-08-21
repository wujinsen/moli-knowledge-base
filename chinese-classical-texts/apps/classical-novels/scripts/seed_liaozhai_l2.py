#!/usr/bin/env python3
"""L2 种子：图鉴扩员 + 科举/人狐婚专题。不改正文。不建 type: monster。"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAPTER_DIR, CONTENT

BOOK = "聊斋志异"
CHAR = CONTENT / "characters" / BOOK
TOP = CONTENT / "topics" / BOOK
CHAP = CHAPTER_DIR / BOOK

# id, name, aliases, gender, faction, n, tale, w, tags, 性格, summary, identity, plot, comment
CHARS: list[dict] = [
    dict(id="叶生", name="叶生", aliases=[], gender="男", faction="鬼", n=31, tale="叶生", w=72, tags=["鬼", "科举"], 性格="沦落",
         summary="淮阳名士，困于名场。魂随丁乘鹤教其子成名，己亦领荐，归见灵柩而灭。",
         identity="[[叶生]] 主人公。文章冠时而屡黜。关东丁乘鹤令淮阳，奇其文。",
         plot="- 丁公期望綦切，叶生仍落第，寝疾（第31篇）。\n- 魂从丁公教公子再昌，后己领乡荐；抵家见柩，扑地而灭（第31篇）。",
         comment="异史氏：「魂从知己竟忘死耶？」落第是命，不是才不足。魂不是西游收服对象。"),
    dict(id="胡四姐", name="胡四姐", aliases=[], gender="女", faction="狐", n=62, tale="胡四姐", w=70, tags=["狐"], 性格="良善",
         summary="尚生所遇狐女。姊三姐以惑人为业，四姐戒之。尚生娶四姐，后入山。",
         identity="尚生月夜所遇胡氏四姐。自言狐。三姐美而忍。",
         plot="- 三姐来就，四姐戒生勿近（第62篇）。\n- 三姐败露被神诛；四姐与生偕，后引之入山（第62篇）。",
         comment="同门狐而善恶分途。不把三姐四姐合成一人。"),
    dict(id="巧娘", name="巧娘", aliases=[], gender="女", faction="鬼", n=75, tale="巧娘", w=68, tags=["鬼"], 性格="慧黠",
         summary="鬼女。傅廉遇巧娘于废宅，后得药复能，与巧娘、三娘同归。",
         identity="[[巧娘]] 废宅中女鬼。傅廉少阉，遇之。",
         plot="- 生馆废第，夜遇巧娘（第75篇）。\n- 得药复能，携巧娘、三娘归（第75篇）。",
         comment="人鬼婚。傅廉不是跨篇「某生」，本页只挂《巧娘》。"),
    dict(id="林四娘", name="林四娘", aliases=[], gender="女", faction="鬼", n=82, tale="林四娘", w=71, tags=["鬼"], 性格="凄婉",
         summary="衡王府宫人女鬼。陈宝钥署中夜遇之，赋诗唱和，后别去。",
         identity="青州陈宝钥所遇林四娘。自言故衡王宫人。",
         plot="- 夜至，与陈唱和（第82篇）。\n- 言夙业将尽，一别而去（第82篇）。",
         comment="宫人入鬼。不是女聊斋拟作，本页只挂志异第82篇。"),
    dict(id="鲁公女", name="鲁公女", aliases=[], gender="女", faction="鬼", n=84, tale="鲁公女", w=67, tags=["鬼"], 性格="缠绵",
         summary="张于旦祭亡女。女鬼感之，约再生为卢氏女，后成婚。",
         identity="张于旦读书丛葬间，祭鲁公女之鬼。",
         plot="- 生祭奠，女来相见（第84篇）。\n- 约再生卢氏，生待年娶之（第84篇）。",
         comment="祭而再生。不把还魂写成收服。"),
    dict(id="连城", name="连城", aliases=[], gender="女", faction="人", n=104, tale="连城", w=74, tags=["人"], 性格="情深",
         summary="史孝廉女。乔生割膺肉疗其疾，连城死，生亦死，冥中相从，后还魂。",
         identity="[[连城]] 史孝廉女。征诗绣倦绣图，乔生作诗，女称赏。",
         plot="- 女病需男子膺肉，乔生割之（第104篇）。\n- 女死，生往一恸而绝；冥中争之，后还阳成婚（第104篇）。",
         comment="情痴。连城是人，不是花妖。乔生不与他篇书生合并。"),
    dict(id="封三娘", name="封三娘", aliases=[], gender="女", faction="狐", n=177, tale="封三娘", w=73, tags=["狐"], 性格="侠义",
         summary="范十一娘闺中密友。自言狐，为十一娘择孟安仁，事成别去。",
         identity="范十一娘所遇封三娘。同游同宿，实狐。",
         plot="- 三娘赞孟生可夫，设计使十一娘归之（第177篇）。\n- 事成，自陈非人，别去（第177篇）。",
         comment="狐为闺友主婚，不是西门府帮闲。"),
    dict(id="花姑子", name="花姑子", aliases=[], gender="女", faction="精", n=184, tale="花姑子", w=75, tags=["精", "獐"], 性格="孝慧",
         summary="香獐精。安幼舆入山，翁女花姑子救其蛇毒，后报恩成婚。",
         identity="[[花姑子]] 安幼舆所遇山中女。父为獐，母已故。",
         plot="- 生坠山，翁女留宿；蛇毒，花姑子以舌吮救之（第184篇）。\n- 后至安家报恩，生与成礼（第184篇）。",
         comment="獐精用 faction 精，不是西游妖怪，不填洞府/收服者。"),
    dict(id="伍秋月", name="伍秋月", aliases=[], gender="女", faction="鬼", n=194, tale="伍秋月", w=69, tags=["鬼"], 性格="幽丽",
         summary="王鼎入冥，见伍秋月。女教生除暴役，后得还阳，与生为夫妇。",
         identity="[[伍秋月]] 女鬼。王鼎旅中入冥见之。",
         plot="- 生入冥，秋月告以役暴（第194篇）。\n- 生杀恶役，女得再生，归王（第194篇）。",
         comment="人入冥救人鬼。不套席方平讼狱模块。"),
    dict(id="绿衣女", name="绿衣女", aliases=[], gender="女", faction="精", n=196, tale="绿衣女", w=66, tags=["精", "蜂"], 性格="娇怯",
         summary="绿蜂精。于生斋中夜至，歌而去。后为蛛所缚，生救之，化蜂。",
         identity="于生斋中绿衣女。声如巨蝇，歌「树上鞓鞓」。",
         plot="- 夜来歌吟，绿衣长裙（第196篇）。\n- 蛛丝缚之，生救，见绿蜂投花（第196篇）。",
         comment="蜂精。faction 精，不是花妖，也不是西游精怪。"),
    dict(id="荷花三娘子", name="荷花三娘子", aliases=[], gender="女", faction="花妖", n=198, tale="荷花三娘子", w=68, tags=["花妖", "荷"], 性格="狡黠",
         summary="荷花精。宗湘若湖上遇女，后知其为荷，三变其相。",
         identity="宗湘若所遇荷花三娘子。湖中采莲女。",
         plot="- 生遇女于湖，欢好（第198篇）。\n- 女示本相为荷，后复来，嘱护花（第198篇）。",
         comment="花妖。不写入西游洞府。"),
    dict(id="秋容", name="秋容", aliases=[], gender="女", faction="鬼", n=224, tale="小谢", w=70, tags=["鬼"], 性格="慧黠",
         summary="姜部郎宅中女鬼，与小谢同学于陶望三。陶被逮，二女营救，后皆再生。",
         identity="[[小谢]] 篇中与小谢并列的鬼女。陶生教之读。",
         plot="- 与小谢学字，生为师（第224篇）。\n- 生陷狱，秋容、小谢奔走，后借尸还阳（第224篇）。",
         comment="同篇二鬼。秋容与小谢分页，不合成一人。不是西游双妖。"),
    dict(id="梅女", name="梅女", aliases=[], gender="女", faction="鬼", n=262, tale="梅女", w=67, tags=["鬼"], 性格="刚烈",
         summary="自经女鬼。封云亭寓寺，女来报典史诬奸之仇，后得再生。",
         identity="[[梅女]] 封云亭所遇。因典史逼供自经。",
         plot="- 女夜至，述被诬自经（第262篇）。\n- 生为雪其冤，女得再生（第262篇）。",
         comment="冤鬼求雪。不套金瓶诉讼模块。"),
    dict(id="青娥", name="青娥", aliases=[], gender="女", faction="人", n=269, tale="青娥", w=72, tags=["人"], 性格="勇决",
         summary="武技女。霍桓凿壁入其室，青娥怒而终归之，后入山。",
         identity="[[青娥]] 霍桓所娶。生得道士铲，凿壁入其室。青娥有术，是人女不是狐。",
         plot="- 生凿垣入室，女父不能禁（第269篇）。\n- 婚后青娥厌尘嚣，偕入山（第269篇）。",
         comment="青娥是人女有术，不是狐。霍桓不与他篇书生合并。"),
    dict(id="嫦娥", name="嫦娥", aliases=["姮娥"], gender="女", faction="仙", n=315, tale="嫦娥", w=78, tags=["仙"], 性格="持重",
         summary="谪降姮娥。宗子美得之，颠当为西山狐。嫦娥戒狎戏，后仍归宗。",
         identity="[[嫦娥]] 宗子美所遇。自言姮娥被谪。颠当是狐，另页不建。",
         plot="- 生得嫦娥，后又求颠当（第315篇）。\n- 嫦娥戒无节狎戏；婢死复苏，女严御（第315篇）。",
         comment="仙与狐同篇。嫦娥是仙，颠当是狐，不合成一人，不填收服者。"),
    dict(id="凤仙", name="凤仙", aliases=[], gender="女", faction="狐", n=342, tale="凤仙", w=80, tags=["狐"], 性格="严厉",
         summary="狐女。刘赤水赘于狐家，凤仙以镜激其读书，生中举后镜中人出。",
         identity="[[凤仙]] 刘赤水所娶狐女。父胡氏。",
         plot="- 生入赘，诸姨嘲其贫（第342篇）。\n- 凤仙赠镜，懒则镜中人背；生发愤中举，女出镜（第342篇）。",
         comment="人狐婚而以科举为鞭策。镜不是法宝字段。"),
    dict(id="小梅", name="小梅", aliases=[], gender="女", faction="狐", n=359, tale="小梅", w=69, tags=["狐"], 性格="干练",
         summary="狐婢小梅。王慕贞无子，小梅为主诞子、理家，后去。",
         identity="王慕贞所遇小梅。自言狐，愿为婢。",
         plot="- 小梅来，为主育子治家（第359篇）。\n- 事成别去，嘱善视其子（第359篇）。",
         comment="狐助人后。不写入西门府奴婢谱。"),
    dict(id="王子安", name="王子安", aliases=[], gender="男", faction="人", n=369, tale="王子安", w=76, tags=["人", "科举"], 性格="迷惘",
         summary="东昌名士。醉后幻闻中捷、翰林，长班伺候，醒乃知其妄。",
         identity="[[王子安]] 东昌名士，屡困场屋。饮于报举人者。",
         plot="- 醉后闻锣报，自谓翰林（第369篇）。\n- 长班在门，旋即醒悟，异史氏讥秀才入闱之七似（第369篇）。",
         comment="科场幻觉。王子安是本篇人，不与婴宁篇王子服合并。"),
    dict(id="长亭", name="长亭", aliases=[], gender="女", faction="狐", n=397, tale="长亭", w=74, tags=["狐"], 性格="孝而怨",
         summary="狐女。石太璞救其父于雷劫，娶长亭。翁召女归，生往寻，几不得。",
         identity="[[长亭]] 石太璞所娶。父为狐，罹雷。",
         plot="- 生救狐翁，得长亭（第397篇）。\n- 翁召女，生三往始复聚（第397篇）。",
         comment="人狐婚而父权介入。石生不跨篇合并。"),
    dict(id="恒娘", name="恒娘", aliases=[], gender="女", faction="狐", n=410, tale="恒娘", w=71, tags=["狐"], 性格="机心",
         summary="狄氏妇，实狐。教朱氏疏而后亲之术以夺专房，事成自陈非人而去。",
         identity="[[恒娘]] 朱氏邻妇。姿仅中人而专狄宠。后自言狐。",
         plot="- 教朱毁妆、炫妆、吝肌肤以夺夫（第410篇）。\n- 数年告朱「妾乃狐也」，省父不返（第410篇）。",
         comment="人狐而授闺术。异史氏比佞臣固宠。不是金瓶争宠流水账。"),
    dict(id="白秋练", name="白秋练", aliases=[], gender="女", faction="精", n=419, tale="白秋练", w=77, tags=["精", "鱼"], 性格="痴于诗",
         summary="白骥鱼精。慕蟾宫舟中遇之，女以吟诗为性命，后随生归。",
         identity="[[白秋练]] 慕蟾宫所遇。母女居舟，实鱼。",
         plot="- 女慕生吟，以诗当药（第419篇）。\n- 水涸将死，生救之，后成礼（第419篇）。",
         comment="鱼精。faction 精，不是花妖。诗不是丹道。"),
    dict(id="绛雪", name="绛雪", aliases=[], gender="女", faction="花妖", n=441, tale="香玉", w=72, tags=["花妖", "耐冬"], 性格="冷而义",
         summary="劳山下清宫耐冬。黄生与香玉、绛雪相好。香玉萎而复萌，绛雪与生为友。",
         identity="[[香玉]] 篇中耐冬花。宫中绛雪。",
         plot="- 生与绛雪为友，香玉为牡丹（第441篇）。\n- 香玉被移，生哭灌；绛雪相伴（第441篇）。",
         comment="同篇二花。绛雪是耐冬，香玉是牡丹，不合成一人。不填洞府。"),
]


def dump(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def yaml_list(items: list[str], indent: int = 2) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {x}" for x in items) if items else pad + "[]"


def char_page(c: dict) -> str:
    alias_block = f"aliases:\n{yaml_list(c['aliases'])}\n" if c["aliases"] else "aliases: []\n"
    tags = yaml_list(c["tags"])
    rel = ""
    if c["id"] == "秋容":
        rel = "relations:\n- target: 小谢\n  type: 朋友\n  role: 同学\n"
    elif c["id"] == "绛雪":
        rel = "relations:\n- target: 香玉\n  type: 朋友\n  role: 同宫花\n"
    else:
        rel = "relations: []\n"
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
{rel}summary: {c['summary']}
weight: {c['w']}
性格: {c['性格']}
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
    if re.search(rf"^-\s*{re.escape(cid)}\s*$", text, re.M):
        return
    if "characters: []" in text:
        new = text.replace("characters: []", f"characters:\n- {cid}", 1)
        path.write_text(new, encoding="utf-8")
        return
    m = re.search(r"(characters:\n(?:- .+\n)+)", text)
    if not m:
        raise SystemExit(f"无法写入人物到 {path.name}")
    new = text[: m.end()] + f"- {cid}\n" + text[m.end() :]
    path.write_text(new, encoding="utf-8")


L1_性格 = {
    "宋焘": "孝",
    "劳山道士": "严",
    "娇娜": "慧",
    "青凤": "怯而深情",
    "画皮": "诈",
    "陆判": "诙谐",
    "婴宁": "憨黠",
    "聂小倩": "贞静",
    "莲香": "明鉴",
    "阿宝": "守约",
    "红玉": "任侠",
    "连琐": "幽静",
    "公孙九娘": "怨",
    "成名": "懦",
    "辛十四娘": "沉静",
    "鸦头": "刚烈",
    "小谢": "慧黠",
    "小翠": "戏谑",
    "司文郎": "直",
    "席方平": "刚烈",
    "胭脂": "痴",
    "葛巾": "烈",
    "黄英": "通达",
    "香玉": "深情",
}


def patch_l1_personality() -> None:
    for cid, val in L1_性格.items():
        path = CHAR / f"{cid}.md"
        text = path.read_text(encoding="utf-8")
        new, k = re.subn(r"^性格: .+$", f"性格: {val}", text, count=1, flags=re.M)
        if k != 1:
            raise SystemExit(f"无法改性格: {cid}")
        path.write_text(new, encoding="utf-8")
    # L2 补页后，改 L1 页里「不另建」的句子
    xie = CHAR / "小谢.md"
    t = xie.read_text(encoding="utf-8")
    t = t.replace("秋容同篇，L1 不另建页。", "秋容同篇，L2 已建页，不合成一人。")
    xie.write_text(t, encoding="utf-8")
    yu = CHAR / "香玉.md"
    t = yu.read_text(encoding="utf-8")
    t = t.replace("L1 只建香玉页。", "绛雪 L2 已建页，不合成一人。")
    yu.write_text(t, encoding="utf-8")


TOPICS = [
    (
        "科举讽喻.md",
        """---
type: topic
book: 聊斋志异
title: 科举讽喻
category: 诠释
derived_from: [叶生, 司文郎, 王子安, 宋焘, 第31篇, 第321篇, 第369篇, 第1篇, 第400篇]
created: 2026-08-21
tags: [科举, 异史氏曰, 诠释]
summary: 落第、嗅文、醉后幻捷、冥试城隍。科场是孤愤，不是功名年谱。
---
## 结论

聊斋写科举，主线是**文章与命、帘官与鼻目**，不是登科录。单元是**篇**。同名「某生」不跨篇合并（王子安 ≠ 王子服）。

## 论据（带出处）

| 篇 | 关目 | 落点 |
|----|------|------|
| [第1篇 考城隍](/liaozhai/read/1) | 冥试「有心无心」 | 城隍缺，孝可乞假。见 [宋焘](/liaozhai/c/宋焘) |
| [第31篇 叶生](/liaozhai/read/31) | 魂从知己，中式见柩 | 才而沦落。见 [叶生](/liaozhai/c/叶生) |
| [第321篇 司文郎](/liaozhai/read/321) | 盲僧嗅文 | 帘中人鼻目并盲。见 [司文郎](/liaozhai/c/司文郎) |
| [第369篇 王子安](/liaozhai/read/369) | 醉后幻翰林 | 秀才入闱「七似」。见 [王子安](/liaozhai/c/王子安) |
| [第400篇 贾奉雉](/liaozhai/read/400) | 佳文黜、劣文售 | 不另建人物页；对读即可 |

促织是征供，不是科场，见 [成名](/liaozhai/c/成名)，不入本表。

## 相关链接

- [异史氏曰](/liaozhai/yishi) · [人狐婚](/liaozhai/topics/人狐婚) · [司文郎](/liaozhai/c/司文郎)
""",
    ),
    (
        "人狐婚.md",
        """---
type: topic
book: 聊斋志异
title: 人狐婚
category: 诠释
derived_from: [青凤, 婴宁, 红玉, 娇娜, 辛十四娘, 小翠, 莲香, 凤仙, 长亭, 胡四姐, 鸦头, 恒娘]
created: 2026-08-21
tags: [人狐婚, 狐, 诠释]
summary: 人狐遇合有婚、有恩义、有娼门、有闺术。娇娜不是孔生之妻。不套西门府妻妾。
---
## 结论

图鉴「狐」不是西游收服对象，也不是金瓶妻妾谱。人狐关系至少四格：**婚配**、**恩义不婚**、**娼门逃婚**、**闺术固宠**。同名书生不跨篇合并。

## 论据（带出处）

| 格 | 篇 | 说明 |
|----|----|------|
| 婚配 | [青凤](/liaozhai/c/青凤) 第39篇 | 耿去病不惧幻鬼，清明救狐 |
| 婚配 | [婴宁](/liaozhai/c/婴宁) 第48篇 | 憨笑是表层；嫁王子服 |
| 婚配 | [红玉](/liaozhai/c/红玉) 第80篇 | 狐助贫士再造 |
| 婚配 | [辛十四娘](/liaozhai/c/辛十四娘) 第153篇 | 预祸、救狱 |
| 婚配 | [莲香](/liaozhai/c/莲香) 第69篇 | 狐鬼对照，后托生 |
| 婚配 | [凤仙](/liaozhai/c/凤仙) 第342篇 | 镜激读书 |
| 婚配 | [长亭](/liaozhai/c/长亭) 第397篇 | 救翁而得女，父召几离 |
| 婚配 | [胡四姐](/liaozhai/c/胡四姐) 第62篇 | 与害人的三姐分途 |
| 恩义不婚 | [娇娜](/liaozhai/c/娇娜) 第22篇 | 孔生娶阿松，不是娇娜 |
| 报恩戏谑 | [小翠](/liaozhai/c/小翠) 第288篇 | 功成含笑去 |
| 娼门 | [鸦头](/liaozhai/c/鸦头) 第174篇 | 厌娼私奔 |
| 闺术 | [恒娘](/liaozhai/c/恒娘) 第410篇 | 教朱氏夺专房，后自陈狐 |

花妖婚（葛巾、黄英、香玉）另格，见 [花妖狐鬼](/liaozhai/bestiary)，不写入本表当狐。

## 相关链接

- [科举讽喻](/liaozhai/topics/科举讽喻) · [异史氏曰](/liaozhai/yishi) · [志怪谱系](/liaozhai/topics/志怪谱系)
""",
    ),
]


def main() -> None:
    CHAR.mkdir(parents=True, exist_ok=True)
    TOP.mkdir(parents=True, exist_ok=True)
    patch_l1_personality()
    print("  patched L1 性格 + 小谢/香玉互见")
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
