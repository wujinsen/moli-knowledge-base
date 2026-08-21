#!/usr/bin/env python3
"""名篇图鉴再扩 12 人。不改正文。同名书生不跨篇合并。"""
from __future__ import annotations

import re
from pathlib import Path

from _common import CHAPTER_DIR, CONTENT

BOOK = "聊斋志异"
CHAR = CONTENT / "characters" / BOOK
CHAP = CHAPTER_DIR / BOOK

CHARS: list[dict] = [
    dict(
        id="酒友", name="酒友", aliases=[], gender="男", faction="狐", n=68, tale="酒友",
        w=71, tags=["狐"], 性格="豪谐", status="重要",
        summary="车生夜见巨狐醉卧。生称为酒友。狐报以遗金窖藏，教种荞致富。",
        identity="[[酒友]] 车生所遇狐。文不著名，生呼为酒友、鲍叔。醉则茸茸似猫而巨，醒为儒冠俊人。",
        plot="- 生不忍惊，覆衣共寝；狐谢不杀，约糟丘之良友（第68篇）。\n- 告东南遗金、院后窖藏、市荞奇货；种植早晚皆取决于狐。生卒，狐不复来（第68篇）。",
        comment="狐以酒为知己，不是妻妾。车生不另建页。",
    ),
    dict(
        id="张诚", name="张诚", aliases=[], gender="男", faction="人", n=73, tale="张诚",
        w=80, tags=["人"], 性格="孝友", status="重要",
        summary="继室牛氏所出。窃饼饷兄讷，入山助樵，为虎衔去。别驾抚为子，金陵遇兄，一门团圆。",
        identity="[[张诚]] 豫人张氏次子。兄讷为前母出，诚劝母勿虐，不听。",
        plot="- 兄饿，诚窃面倩邻妇作饼；次日入山助樵，指破履穿（第73篇）。\n- 虎衔诚去，讷斧虎自刎几死；诚为张别驾所得。金陵道上呼兄，归见前母所出长兄及父（第73篇）。",
        comment="异史氏听至终「涕凡数堕」，谓王览再见。张讷、别驾不另建页。",
    ),
    dict(
        id="商三官", name="商三官", aliases=["李玉"], gender="女", faction="人", n=107, tale="商三官",
        w=83, tags=["人", "侠"], 性格="刚烈", status="重要",
        summary="商士禹女。父为邑豪捶死，兄讼不得直。女伪优人李玉，侍豪寝，斩其首自经。",
        identity="[[商三官]] 诸葛城商士禹之女，年十六。两兄臣、礼。文以行第称。",
        plot="- 葬父后夜遁。豪诞辰，优人孙淳携弟子李玉行酒，独留侍寝（第107篇）。\n- 厅事格格，主人身首两断，玉自经；解袜则女子。郡官判兄领葬，敕豪家勿仇（第107篇）。",
        comment="异史氏：「家有女豫让而不知。」雪在优场，不是赴地下写状。",
    ),
    dict(
        id="翩翩", name="翩翩", aliases=[], gender="女", faction="仙", n=126, tale="翩翩",
        w=82, tags=["仙"], 性格="旷", status="重要",
        summary="山洞出家人。罗子浮广疮被逐，女浴以溪、衣以蕉叶、食以山叶。居十五载，剪叶为驴遣归。",
        identity="[[翩翩]] 罗子浮西归遇于山寺道上。自言出家人，居山洞。花城娘子来访，呼之小鬼头。",
        plot="- 浴疮愈；剪蕉为衣，取叶作饼鸡鱼，溪水益酒（第126篇）。\n- 生子，与花城订姻；生俗骨非仙品，剪叶为驴令三人归。再探则黄叶满径，洞口路迷（第126篇）。",
        comment="异史氏：「翩翩、花城，殆仙者耶？」花城不另建页。罗子浮不与他篇罗姓合并。",
    ),
    dict(
        id="狐谐", name="狐谐", aliases=["狐娘子"], gender="女", faction="狐", n=144, tale="狐谐",
        w=75, tags=["狐"], 性格="滑稽", status="重要",
        summary="万福济南所遇。自言实狐不为祟。座上颠倒宾客，群呼狐娘子。后兄弟来，从归陕中。",
        identity="[[狐谐]] 万福字子祥，博兴人，逃役居济南。夜有奔女，闻声不见其人。文不著名，本页以篇题称之。",
        plot="- 客请见，女陈狐典嘲「狐孙子」；骰令对「鳖也得言，龟也得言」（第144篇）。\n- 偕归博兴，有庄款万以姻娅；逾年在济，兄弟来，遂去（第144篇）。",
        comment="谐谑是狐口才，不是闺术。万福、孙得言不另建页。",
    ),
    dict(
        id="窦氏", name="窦氏", aliases=[], gender="女", faction="人", n=208, tale="窦氏",
        w=81, tags=["人"], 性格="烈", status="重要",
        summary="农家女。南三复誓娶而负约，女抱儿坐僵其门。鬼杀继娶，南坐发冢论死。",
        identity="[[窦氏]] 晋阳南三复避雨窦家所见笄女。父廷章。南失偶，指天为誓。",
        plot="- 女孕，南绝迹；父搒女，弃儿。女抱儿奔南，五更坐僵（第208篇）。\n- 大家新妇实窦鬼，自经者真女；南再娶，姚孝廉尸至其榻，官坐发冢见尸论死（第208篇）。",
        comment="异史氏：「始乱之而终成之，非德也。」报比李十郎惨。南三复不另建页。",
    ),
    dict(
        id="阿绣", name="阿绣", aliases=["姚氏"], gender="女", faction="人", n=286, tale="阿绣",
        w=84, tags=["人"], 性格="诚", status="重要",
        summary="盖县杂货肆姚氏女。刘子固买扇识之。兵乱中狐姊救出，归海州成礼。",
        identity="[[阿绣]] 海州刘子固十五岁至盖省舅，见肆中女。自言姚氏。广宁人。",
        plot="- 女追还过当之价，以舌舐纸裹所市物（第286篇）。\n- 复州李氏墙上者是狐假形；乱中真阿绣被俘，狐握腕趣遁，刘叠骑归。狐自称前世妹，不能另化一貌（第286篇）。",
        comment="真阿绣是人。狐姊假形同篇，不合成一人。刘子固不另建页。",
    ),
    dict(
        id="细柳", name="细柳", aliases=["细柳娘"], gender="女", faction="人", n=294, tale="细柳",
        w=79, tags=["人"], 性格="细而刚", status="重要",
        summary="中都士人女，腰细人称细柳。高生继室。预储赋税、预购棺；教前子福、亲子怙，一贵一富。",
        identity="[[细柳]] 喜读相人书，问名必亲窥。归高生，抚前室遗孤长福，自生子长怙。",
        plot="- 生戏「慧女不若痴男」，女哭；先一年储来岁之赋。生坠马卒，衣衾夙备（第294篇）。\n- 福废学使牧豕，怙荡洛以伪金挫折；福脱弟狱，后福登第、怙货殖（第294篇）。",
        comment="异史氏：不引嫌、不辞谤，「丈夫之铮铮者」。长福、长怙不另建页。",
    ),
    dict(
        id="乔女", name="乔女", aliases=[], gender="女", faction="人", n=383, tale="乔女",
        w=78, tags=["人"], 性格="德", status="重要",
        summary="平原黑丑跛女。穆生死后食贫。孟生知己欲聘，女不事二夫；孟卒，女讼无赖，抚孤乌头。",
        identity="[[乔女]] 壑鼻跛足，二十五六无问名。穆生贫聘之，三年生子。穆卒，纺织自给。",
        plot="- 孟生丧偶悦之，女辞「所可自信者，德耳」。孟暴卒，女诣官，搢绅代剖，尽返所夺（第383篇）。\n- 抱乌头归，延师；己子使操作。卒嘱归葬穆，棺重不能举合葬于孟（第383篇）。",
        comment="异史氏：「知己之感，许之以身。」乌头是孟孤。孟生、穆生不另建页。",
    ),
    dict(
        id="仇大娘", name="仇大娘", aliases=[], gender="女", faction="人", n=404, tale="仇大娘",
        w=82, tags=["人"], 性格="刚猛", status="重要",
        summary="仇仲前室女。弟福赌卖妇，魏名倾轧。大娘讼还田产，养母教禄，祸之而益福之。",
        identity="[[仇大娘]] 晋人仇仲之女，嫁远郡。性刚猛，归宁馈赠不满辄迕父母。邵氏病危乃来。",
        plot="- 诣邑、赴郡讼博徒，故产尽反；止母家握刀御豪强（第404篇）。\n- 魏诱禄入范园，反得赘蕙娘；逃人诬、回禄、魏馈皆转福。异史氏：「益仇之而益福之。」（第404篇）。",
        comment="持家是人，不是女侠跨篇。魏名、仇福不另建页。",
    ),
    dict(
        id="晚霞", name="晚霞", aliases=[], gender="女", faction="仙", n=418, tale="晚霞",
        w=80, tags=["仙"], 性格="慧", status="重要",
        summary="龙窝燕子部女郎。阿端堕水入宫，莲亩相会。霞投江还蒋家，端亦出；王欲夺，自陈夫妇皆鬼。",
        identity="[[晚霞]] 解姥谓阿端「不让晚霞」。龙窝君按部，燕子部作散花舞。故吴名妓，溺水不得其尸。",
        plot="- 端与霞莲亩为会；霞留吴江教舞，投江，客舟送至蒋媪（第418篇）。\n- 端毁冠出江，与霞重逢举子。王欲强夺，端言夫妇皆鬼，验之无影（第418篇）。",
        comment="龙窝伎是仙班。阿端先鬼衣龙宫。阿端不另建页。",
    ),
    dict(
        id="王桂庵", name="王桂庵", aliases=["王樨"], gender="男", faction="人", n=467, tale="王桂庵",
        w=77, tags=["人"], 性格="痴", status="重要",
        summary="大名王樨字桂庵。江上掷钏识芸娘。戏言家有妻，女投江；雨中民舍见子寄生，芸娘在焉。",
        identity="[[王桂庵]] 南游泊舟，见榜人女绣履。女父孟江蓠，女芸娘。太仆作伐乃成礼。",
        plot="- 金锭被弃，金钏女以双钩覆蔽；梦马缨花径，镇江村居如梦（第467篇）。\n- 北归戏言吴尚书女，芸娘投江。途中避雨，儿呼阿爹，则芸娘与寄生（第467篇）。",
        comment="芸娘是人。第468篇《寄生》另题，不并入本页。孟芸娘不另建页。",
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
