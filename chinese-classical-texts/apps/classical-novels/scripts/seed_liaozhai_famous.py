#!/usr/bin/env python3
"""名篇图鉴续扩。不改正文。不建 type: monster。同名书生不跨篇合并。"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAPTER_DIR, CONTENT

BOOK = "聊斋志异"
CHAR = CONTENT / "characters" / BOOK
CHAP = CHAPTER_DIR / BOOK

# id, name, aliases, gender, faction, n, tale, w, tags, 性格, status, summary, identity, plot, comment
CHARS: list[dict] = [
    dict(
        id="画壁女", name="画壁女", aliases=[], gender="女", faction="仙", n=6, tale="画壁",
        w=82, tags=["仙"], 性格="拈花", status="重要",
        summary="东壁散花天女中拈花垂髫者。朱孝廉神游入壁，女伴促上鬟；僧弹壁呼归。",
        identity="[[画壁]] 殿东壁画散花天女，内一垂髫者拈花微笑。朱孝廉神摇意夺，身入壁中。文无名，本页以所在壁画称之。",
        plot="- 朱从之入小舍，女伴搜得，促令上鬟（第6篇）。\n- 金甲使者搜下界人，朱伏榻下；僧弹壁呼「朱檀越」，壁上拈花人已不复垂髫（第6篇）。",
        comment="异史氏：「幻由人生。」天女是壁画，不是西游妖怪，不填收服者。朱孝廉不另建页。",
    ),
    dict(
        id="侠女", name="侠女", aliases=[], gender="女", faction="人", n=67, tale="侠女",
        w=84, tags=["人", "侠"], 性格="冷而报", status="重要",
        summary="顾生对户女。养母、代缝纫、斩白狐娈童；手革囊盛仇人头而去，留儿光门闾。",
        identity="[[侠女]] 顾生金陵对户少女。母一聋媪。自言浙人，父官司马，陷于仇。文不著名。",
        plot="- 养顾母疽创；少年实白狐，女以匕首斩之（第67篇）。\n- 生儿三日付顾母；大事已了，囊中仇人头，一闪如电而去（第67篇）。",
        comment="女是人，不是狐。所斩白狐是顾生娈童，不另建页。顾生不跨篇合并。",
    ),
    dict(
        id="口技女", name="口技女", aliases=[], gender="女", faction="人", n=77, tale="口技",
        w=58, tags=["人"], 性格="巧", status="配角",
        summary="村中售医女子。闭室作九姑、六姑、四姑及婢儿猫声，借口技售方，试之不甚效。",
        identity="[[口技]] 村中来一女子，年二十有四五，携药囊售医。暮夜问神，实则口技。文不著名。",
        plot="- 闭斗室，九姑、腊梅、六姑、春梅、四姑及小儿猫声并作（第77篇）。\n- 授方推帘；试其方不甚效。异史氏并记都中少年捺颊度曲（第77篇）。",
        comment="口技是人技，不是精魅，不填洞府。不把九姑写成到场鬼神。",
    ),
    dict(
        id="马骥", name="马骥", aliases=["马龙媒"], gender="男", faction="人", n=132, tale="罗刹海市",
        w=83, tags=["人"], 性格="倜傥", status="重要",
        summary="贾人子，美丰姿。罗刹国以貌取官，涂面张飞乃得位；海市赘龙女，归养后得孪子。",
        identity="[[罗刹海市]] 主人公。字龙媒，有「俊人」之号。浮海至大罗刹国，其人皆奇丑，见马以为妖。",
        plot="- 国人重形貌，美者为上卿。马以煤涂面作张飞，王以为妍，拜下大夫（第132篇）。\n- 赴海市，龙君赘以女；归省，三年四月八日南岛得龙宫、福海（第132篇）。",
        comment="异史氏：「花面逢迎，世情如鬼。」美丑颠倒是讽喻，不是地理志。龙女不另建页，不填收服者。",
    ),
    dict(
        id="曾孝廉", name="曾孝廉", aliases=[], gender="男", faction="人", n=149, tale="续黄粱",
        w=80, tags=["人", "科举"], 性格="热中", status="重要",
        summary="福建曾孝廉捷南宫，星者许二十年太平宰相。一梦蟒玉、鼎烹、刀山，醒后入山。",
        identity="[[续黄粱]] 主人公。与同年游郭外问卜，意气扬扬问有蟒玉分否。",
        plot="- 雨中僧舍入梦：召太师、报恩怨、包拯上疏、籍家充军（第149篇）。\n- 冥中油鼎、刀山、熔金灌口，转女受刑；游者呼梦魇而醒，后入山（第149篇）。",
        comment="异史氏：当附邯郸之后。热中是梦，不是登科录。曾孝廉不与他篇孝廉合并。",
    ),
    dict(
        id="西湖主", name="西湖主", aliases=[], gender="女", faction="仙", n=186, tale="西湖主",
        w=81, tags=["仙"], 性格="慧", status="重要",
        summary="湖君之女。陈弼教曾释洞庭所射猪婆龙（其母），覆舟入园题红巾，妃识再造之恩，以女归之。",
        identity="[[西湖主]] 猎首山公主。母为湖君妃、扬江王女；旧岁游湖中流矢，陈生请释并敷金创药。",
        plot="- 陈生覆舟入园，拾红巾题《半仙》诗，几获死（第186篇）。\n- 妃识陈郎，遣公主奉侍；后家居与洞庭画舫若分身，殡则空棺（第186篇）。",
        comment="仙家报恩。陈弼教不另建页。猪婆龙是妃所化所中，不写成西游妖怪。",
    ),
    dict(
        id="宦娘", name="宦娘", aliases=[], gender="女", faction="鬼", n=285, tale="宦娘",
        w=78, tags=["鬼", "琴"], 性格="知音", status="重要",
        summary="太守女，死百年。听温如春琴，阴为蹇修撮合良工；现形学尽其技，授谱十八章而去。",
        identity="[[宦娘]] 温如春暴雨所投赵妪之犹子。后自言太守之女，死百年，少喜琴筝。",
        plot="- 温鼓琴消夜；后斋中琴自作声，效生而未工（第285篇）。\n- 刘公子女舄、《惜余春》词、绿菊皆其所为；现形请再鼓，授良工谱十八章，留小像而没（第285篇）。",
        comment="鬼为知音作媒，不是收服。温如春、葛良工不另建页。",
    ),
    dict(
        id="白甲", name="白甲", aliases=[], gender="男", faction="人", n=305, tale="梦狼",
        w=76, tags=["人"], 性格="贪酷", status="重要",
        summary="白翁长子。翁梦其衙皆狼，甲化为虎被锤齿。甲不以梦为意，后遇寇斩首，续头肩承领。",
        identity="[[梦狼]] 白翁长子，筮仕南服。丁姓走无常导翁入梦，见公子衙署堂上堂下皆狼，墀中白骨如山。",
        plot="- 梦中金甲猛士索甲，甲扑地化为虎，锤落门齿；醒后次子见兄齿尽脱（第305篇）。\n- 甲谓仕途在上台不在百姓；次年遇寇为一邑泄愤，决首后续于肩（第305篇）。",
        comment="异史氏：「官虎而吏狼」。甲是人，梦中虎狼是幻象，不建 type: monster。白翁不另建页。",
    ),
    dict(
        id="瑞云", name="瑞云", aliases=[], gender="女", faction="人", n=403, tale="瑞云",
        w=79, tags=["人"], 性格="知己", status="重要",
        summary="杭名妓。贺生穷，女赠诗欲图一宵。秀才点额成墨，车马绝；贺赎娶，和生涤之复艳。",
        identity="[[瑞云]] 杭之名妓，色艺无双。母蔡媪。余杭贺生才名夙著而家仅中资。",
        plot="- 女赠诗「有心寻玉杵」；贺穷不敢肌肤之亲，音息遂绝（第403篇）。\n- 秀才以指按额，墨痕连准，贺货田买归；苏遇和生，盥涤复故（第403篇）。",
        comment="知己不以妍媸易念。瑞云是人，不是狐。和生或仙，不另建页、不填收服者。",
    ),
    dict(
        id="竹青", name="竹青", aliases=[], gender="女", faction="精", n=431, tale="竹青",
        w=77, tags=["精", "乌"], 性格="义", status="重要",
        summary="吴王庙乌精。鱼客着黑衣为乌，王配以竹青。后为汉江神女来聚，以黑衣招之。",
        identity="[[竹青]] 湖南鱼客下第饿卧吴王庙，授黑衣化为乌。吴王配以雌，呼之竹青。",
        plot="- 鱼取食无忌，中弹；竹青衔去，群乌覆舟，鱼死而苏（第431篇）。\n- 后竹青为汉江神女来会，出旧黑衣，念则衣此可至（第431篇）。",
        comment="乌精用 faction 精，不是花妖，也不是西游精怪。鱼客不另建页。后为神女仍是本篇竹青，不跨篇合并。",
    ),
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
    return f"""---
id: {c['id']}
type: character
name: {c['name']}
{alias_block}gender: {c['gender']}
book: {BOOK}
faction: {c['faction']}
first_appear: 第{c['n']}篇
status: {c['status']}
tags:
{tags}
relations: []
summary: {c['summary']}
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


def main() -> None:
    CHAR.mkdir(parents=True, exist_ok=True)
    for c in CHARS:
        dump(CHAR / f"{c['id']}.md", char_page(c))
        patch_chapter(c["n"], c["id"])
        print(f"  char {c['id']} ← 第{c['n']}篇 {c['tale']}")
    print(f"done: {len(CHARS)} characters")


if __name__ == "__main__":
    main()
