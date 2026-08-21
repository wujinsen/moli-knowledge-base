#!/usr/bin/env python3
"""S1 种子：封神演义核心人物 / 大事记 / 考证与纵切专题。

不改 chapters 原文。不碰西游人物页。截教仙用 type: character。
"""
from __future__ import annotations

from pathlib import Path

from _common import CONTENT

BOOK = "封神演义"
CHAR_DIR = CONTENT / "characters" / BOOK
EVT_DIR = CONTENT / "events" / BOOK
TOP_DIR = CONTENT / "topics" / BOOK
SLUG = "fengshen"


def yaml_scalar(s: str) -> str:
    if any(c in s for c in ':#\'"\n[]{}'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def yaml_list(items, indent=0) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {x}" for x in items)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def char_page(
    *,
    id: str,
    aliases: list[str],
    gender: str,
    faction: str,
    first: str,
    status: str,
    tags: list[str],
    relations: list[tuple[str, str, str | None]],
    summary: str,
    weight: int,
    body: str,
    结局: str | None = None,
) -> None:
    rel_lines = []
    for target, typ, role in relations:
        rel_lines.append(f"- target: {target}")
        rel_lines.append(f"  type: {typ}")
        if role:
            rel_lines.append(f"  role: {role}")
    alias_block = yaml_list(aliases) if aliases else "[]"
    if aliases:
        alias_block = "\n" + yaml_list(aliases)
    else:
        alias_block = " []"
    extra = f"结局: {结局}\n" if 结局 else ""
    text = f"""---
id: {id}
type: character
name: {id}
aliases:{alias_block}
gender: {gender}
book: {BOOK}
faction: {faction}
first_appear: {first}
status: {status}
tags:
{yaml_list(tags)}
relations:
{chr(10).join(rel_lines) if rel_lines else "[]"}
summary: {yaml_scalar(summary)}
weight: {weight}
{extra}---

{body}
"""
    write(CHAR_DIR / f"{id}.md", text)


def event_page(
    *,
    id: str,
    title: str,
    chapters: list[int],
    characters: list[str],
    next_id: str | None,
    summary: str,
    source_n: int,
    body: str,
) -> None:
    nxt = f"next: {next_id}\n" if next_id else ""
    text = f"""---
id: {id}
type: event
book: {BOOK}
subtype: milestone
edition: 百回本
title: {title}
chapters:
{yaml_list(str(n) for n in chapters)}
characters:
{yaml_list(characters)}
{nxt}tags:
- 大事记
summary: {yaml_scalar(summary)}
source: chapters/{BOOK}/{source_n:03d}.md
---

{body}
"""
    write(EVT_DIR / f"{id}.md", text)


def topic_page(*, title: str, category: str, branch: str | None, lens: str | None,
               derived: list[str], tags: list[str], summary: str,
               hypotheses: str, body: str) -> None:
    extra = ""
    if branch:
        extra += f"branch: {branch}\n"
    if lens:
        extra += f"lens: {lens}\n"
    text = f"""---
type: topic
book: {BOOK}
title: {title}
category: {category}
{extra}derived_from: [{", ".join(derived)}]
created: 2026-08-22
tags: [{", ".join(tags)}]
summary: {yaml_scalar(summary)}
{hypotheses}---

{body}
"""
    write(TOP_DIR / f"{title}.md", text)


def seed_characters() -> None:
    char_page(
        id="姜子牙",
        aliases=["吕尚", "飞熊", "姜尚", "子牙"],
        gender="男",
        faction="阐教",
        first="第15回",
        status="主角",
        tags=["阐教", "军师", "封神"],
        relations=[
            ("元始天尊", "师徒", "弟子"),
            ("申公豹", "师兄弟", None),
            ("姬发", "君臣", "军师"),
            ("姬昌", "君臣", "渭水聘"),
        ],
        summary="昆仑下山，渭水遇文王，辅武王伐纣，第99回归国封神。",
        weight=100,
        结局="归国封神（第99回）；第100回请封列国。",
        body="""## 身份

昆仑山玉虚宫门人，元始天尊遣下山辅周。本页是 **封神演义** 人物。

## 主要关系

- 师尊 [[元始天尊]]
- 师兄弟 [[申公豹]]（后说反殷郊）
- 君臣 [[姬昌]] / [[姬发]]

## 关键情节

- 第15回昆仑下山（第15回）。
- 第24回渭水文王聘子牙（第24回）。
- 第67回金台拜将（第67回）。
- 第99回归国封神（第99回）。
- 第100回请天子分封列国（第100回）。

## 评析

伐纣主线的人间军师，也是封神仪式的执行者。榜与列国分两回，勿写成同一张表。
""",
    )
    char_page(
        id="哪吒",
        aliases=["哪吒三太子", "莲花化身"],
        gender="男",
        faction="阐教",
        first="第12回",
        status="重要",
        tags=["阐教", "陈塘关", "莲花化身"],
        relations=[
            ("李靖", "父子", None),
            ("太乙真人", "师徒", "弟子"),
        ],
        summary="陈塘关李靖三子。出世闹海，割肉还父，太乙以莲花化身。本页不是西游哪吒。",
        weight=90,
        结局="从子牙伐纣（第14回起）。封神名位见第99回，不在本页写成西游托塔部将。",
        body="""## 身份

陈塘关总兵李靖第三子，太乙真人门人。本页是 **封神演义** 人物，**不是**西游记哪吒页。西游对照见 [/xiyouji/c/哪吒](/xiyouji/c/哪吒)。

## 主要关系

- 父 [[李靖]]
- 师 [[太乙真人]]

## 关键情节

- 第12回陈塘关出世（第12回）。
- 第13回太乙真人收石矶（第13回）。
- 第14回现莲花化身（第14回）。

## 评析

封神哪吒的成道在第12–14回完成，此后以莲花身从征。与西游「托塔天王三太子、天兵先锋」不是同一叙事身份。详见 [[哪吒成道]]。
""",
    )
    char_page(
        id="李靖",
        aliases=["李总兵"],
        gender="男",
        faction="周",
        first="第12回",
        status="重要",
        tags=["陈塘关", "周"],
        relations=[
            ("哪吒", "父子", None),
        ],
        summary="陈塘关总兵，哪吒之父。本页不是西游托塔天王。",
        weight=70,
        body="""## 身份

陈塘关总兵。本页是 **封神演义** 人物，**不是**西游记李靖页。西游对照见 [/xiyouji/c/李靖](/xiyouji/c/李靖)。

## 主要关系

- 子 [[哪吒]]

## 关键情节

- 第12回哪吒出世（第12回）。
- 第14回哪吒莲花化身后再见父子（第14回）。

## 评析

封神里他是边关总兵，不是开篇即托塔的天王。勿把西游身份倒灌进来。
""",
    )
    char_page(
        id="杨戬",
        aliases=["杨二郎"],
        gender="男",
        faction="阐教",
        first="第40回",
        status="重要",
        tags=["阐教", "变化"],
        relations=[
            ("姜子牙", "同僚", "助周"),
            ("哪吒", "同僚", None),
        ],
        summary="阐教门人，助子牙伐纣。本页不是西游二郎神页。",
        weight=80,
        body="""## 身份

阐教门人，助西岐。本页是 **封神演义** 人物。西游对照见 [/xiyouji/c/二郎神](/xiyouji/c/二郎神)（西游页 id 是「二郎神」，勿改挂）。

## 主要关系

- 同僚 [[姜子牙]] · [[哪吒]]

## 关键情节

- 第40回四天王遇丙灵公一线已见助周神将（第40回）。
- 第92回与哪吒收七怪（第92回）。

## 评析

封神称杨戬，西游称二郎神，分书两页。
""",
    )
    char_page(
        id="太乙真人",
        aliases=[],
        gender="男",
        faction="阐教",
        first="第12回",
        status="重要",
        tags=["阐教", "十二仙"],
        relations=[
            ("哪吒", "师徒", "师"),
            ("元始天尊", "师徒", "弟子"),
        ],
        summary="阐教十二仙之一，收哪吒为徒，以莲花化其身。",
        weight=65,
        body="""## 身份

阐教仙。本页是 **封神演义** 人物。

## 主要关系

- 徒 [[哪吒]]
- 师尊 [[元始天尊]]

## 关键情节

- 第12–14回收哪吒、收石矶、莲花化身（第12–14回）。
""",
    )
    char_page(
        id="元始天尊",
        aliases=["元始"],
        gender="男",
        faction="阐教",
        first="第15回",
        status="重要",
        tags=["阐教", "教主"],
        relations=[
            ("姜子牙", "师徒", "师"),
            ("申公豹", "师徒", "师"),
            ("通天教主", "师兄弟", None),
            ("太乙真人", "师徒", "师"),
        ],
        summary="阐教教主，遣子牙下山，与通天教主对峙于诛仙、万仙。",
        weight=85,
        body="""## 身份

阐教教主。本页是 **封神演义** 人物，不是道教史传里的元始天尊考据页。

## 主要关系

- 弟子 [[姜子牙]] · [[申公豹]] · [[太乙真人]]
- 师兄弟 [[通天教主]]

## 关键情节

- 第15回遣子牙下山（第15回）。
- 第78回三教会破诛仙阵（第78回）。
- 第82回三教大会万仙阵（第82回）。
""",
    )
    char_page(
        id="通天教主",
        aliases=["通天"],
        gender="男",
        faction="截教",
        first="第77回",
        status="重要",
        tags=["截教", "教主"],
        relations=[
            ("元始天尊", "师兄弟", None),
        ],
        summary="截教教主。诛仙、万仙两阵的截教一侧。",
        weight=80,
        body="""## 身份

截教教主。`type: character`，不要写成西游妖怪。

## 主要关系

- 师兄弟 [[元始天尊]]

## 关键情节

- 第77回老子一爇化三清（第77回）。
- 第78回诛仙阵（第78回）。
- 第82回万仙阵（第82回）。
""",
    )
    char_page(
        id="申公豹",
        aliases=[],
        gender="男",
        faction="截教",
        first="第37回",
        status="重要",
        tags=["截教", "说反"],
        relations=[
            ("姜子牙", "师兄弟", None),
            ("元始天尊", "师徒", "弟子"),
        ],
        summary="元始门人，与子牙师兄弟。屡次说反助商，第63回说反殷郊。",
        weight=75,
        结局="助截教一侧；细节见各回，不在此编造封号。",
        body="""## 身份

本为阐教门人，行事多助截教与商。本页是 **封神演义** 人物。

## 主要关系

- 师兄弟 [[姜子牙]]
- 师尊 [[元始天尊]]

## 关键情节

- 第37回姜子牙一上昆仑一线已见其阻挠（第37回）。
- 第63回说反殷郊（第63回）。

## 评析

两教冲突的人形枢纽。详见 [[申公豹说反]]。
""",
    )
    char_page(
        id="纣王",
        aliases=["帝辛", "商纣"],
        gender="男",
        faction="商",
        first="第1回",
        status="主角",
        tags=["商", "暴政"],
        relations=[
            ("妲己", "情人", None),
            ("闻仲", "君臣", "太师"),
            ("姬昌", "君臣", "西伯"),
            ("黄飞虎", "君臣", None),
        ],
        summary="商王。女娲宫进香起，炮烙虿盆，摘星楼自焚。",
        weight=95,
        结局="第97回摘星楼自焚。",
        body="""## 身份

商王。小说层暴君，史层帝辛另见 [[平话与史记]]。本页写演义。

## 主要关系

- [[妲己]]
- 太师 [[闻仲]]
- 西伯 [[姬昌]]；武成王 [[黄飞虎]] 后反商

## 关键情节

- 第1回女娲宫进香（第1回）。
- 第6回造炮烙（第6回）。
- 第97回摘星楼自焚（第97回）。
""",
    )
    char_page(
        id="妲己",
        aliases=["苏妲己", "坦己"],
        gender="女",
        faction="商",
        first="第3回",
        status="主角",
        tags=["商", "狐狸"],
        relations=[
            ("纣王", "情人", None),
        ],
        summary="苏护之女之形，狐狸借体。炮烙虿盆多出其谋。底本目录或作坦己。",
        weight=90,
        结局="第96回子牙发柬擒妲己一线；国亡前事见第96–97回。",
        body="""## 身份

小说层为狐狸借苏妲己之体。本页是 **封神演义** 人物。目录异写「坦己」见 [[版本与底本]]。

## 主要关系

- [[纣王]]

## 关键情节

- 第3回姬昌解围进妲己（第3回）。
- 第4回恩州驿狐狸死妲己（第4回）。
- 第17回置造虿盆（第17回）。
- 第96回子牙发柬擒妲（第96回）。
""",
    )
    char_page(
        id="闻仲",
        aliases=["闻太师"],
        gender="男",
        faction="商",
        first="第27回",
        status="重要",
        tags=["商", "太师"],
        relations=[
            ("纣王", "君臣", "太师"),
            ("姜子牙", "敌对", None),
        ],
        summary="商太师。十绝阵与西岐大战后，绝龙岭归天。",
        weight=80,
        结局="第52回绝龙岭归天。",
        body="""## 身份

商太师。本页是 **封神演义** 人物。

## 主要关系

- 君臣 [[纣王]]
- 敌对 [[姜子牙]]

## 关键情节

- 第27回太师回兵陈十策（第27回）。
- 第45回燃灯议破十绝阵（第45回）。
- 第52回绝龙岭归天（第52回）。
""",
    )
    char_page(
        id="姬昌",
        aliases=["周文王", "西伯", "西伯侯"],
        gender="男",
        faction="周",
        first="第3回",
        status="重要",
        tags=["周", "西伯"],
        relations=[
            ("姬发", "父子", None),
            ("姜子牙", "君臣", None),
            ("纣王", "君臣", "西伯"),
        ],
        summary="西伯。羑里之囚（回目作里城）、渭水聘子牙、托孤。",
        weight=85,
        结局="第29回斩侯虎后托孤。",
        body="""## 身份

西伯姬昌。回目第11回作「里城囚西伯侯」，wiki 通行「羑里」。本页写演义，不是《史记》周本纪。

## 主要关系

- 子 [[姬发]]
- [[姜子牙]] · [[纣王]]

## 关键情节

- 第11回里城囚西伯侯（第11回）。
- 第24回渭水聘子牙（第24回）。
- 第29回托孤（第29回）。
""",
    )
    char_page(
        id="姬发",
        aliases=["周武王", "武王"],
        gender="男",
        faction="周",
        first="第29回",
        status="主角",
        tags=["周", "武王"],
        relations=[
            ("姬昌", "父子", None),
            ("姜子牙", "君臣", "军师"),
            ("黄飞虎", "君臣", None),
        ],
        summary="文王之子。金台拜将，白鱼跳龙舟，第100回分封列国。",
        weight=90,
        结局="第100回周天子分封列国。",
        body="""## 身份

周武王姬发。本页写演义。

## 主要关系

- 父 [[姬昌]]
- 军师 [[姜子牙]]
- [[黄飞虎]]

## 关键情节

- 第29回文王托孤（第29回）。
- 第67回金台拜将（第67回）。
- 第88回白鱼跳龙舟（第88回）。
- 第100回分封列国（第100回）。
""",
    )
    char_page(
        id="黄飞虎",
        aliases=["武成王"],
        gender="男",
        faction="周",
        first="第30回",
        status="重要",
        tags=["周", "武成王"],
        relations=[
            ("纣王", "敌对", "反商"),
            ("姬发", "君臣", None),
            ("姜子牙", "同僚", None),
        ],
        summary="商武成王，反朝歌归周。第34回见子牙。",
        weight=70,
        body="""## 身份

原商武成王，反商归周。faction 记归周后的周。

## 主要关系

- 反商后与 [[纣王]] 敌对
- 君臣 [[姬发]]

## 关键情节

- 第30回周纪激反武成王（第30回）。
- 第34回归周见子牙（第34回）。
""",
    )


def seed_events() -> None:
    chain = [
        dict(id="fs-e-nvwa", title="女娲宫进香", chapters=[1], characters=["纣王"],
             summary="纣王女娲宫进香。伐纣神魔缘起。", body="第1回。人物：[[纣王]]。"),
        dict(id="fs-e-nezha", title="哪吒出世与莲花化身", chapters=[12, 13, 14],
             characters=["哪吒", "李靖", "太乙真人"],
             summary="陈塘关哪吒出世，太乙收石矶，莲花化身。",
             body="第12–14回。人物：[[哪吒]] · [[李靖]] · [[太乙真人]]。专题：[[哪吒成道]]。"),
        dict(id="fs-e-weishui", title="渭水聘贤", chapters=[23, 24], characters=["姬昌", "姜子牙"],
             summary="文王夜梦飞熊，渭水聘子牙。", body="第23–24回。人物：[[姬昌]] · [[姜子牙]]。"),
        dict(id="fs-e-feihu", title="黄飞虎归周", chapters=[30, 34], characters=["黄飞虎", "姜子牙"],
             summary="武成王反商，第34回见子牙。", body="第30、34回。人物：[[黄飞虎]] · [[姜子牙]]。"),
        dict(id="fs-e-shijue", title="十绝阵", chapters=[45, 46, 49],
             characters=["闻仲", "姜子牙"],
             summary="燃灯议破十绝阵。武王曾失陷红沙阵。",
             body="第45回起。人物：[[闻仲]] · [[姜子牙]]。专题：[[阐截两教]]。"),
        dict(id="fs-e-wenzhong", title="闻仲归天", chapters=[52], characters=["闻仲"],
             summary="绝龙岭闻仲归天。", body="第52回。人物：[[闻仲]]。"),
        dict(id="fs-e-shen", title="申公豹说反殷郊", chapters=[63],
             characters=["申公豹", "姜子牙"],
             summary="申公豹说反殷郊。两教师兄弟拆台。",
             body="第63回。人物：[[申公豹]] · [[姜子牙]]。专题：[[申公豹说反]]。"),
        dict(id="fs-e-zhuxian", title="诛仙阵", chapters=[77, 78],
             characters=["通天教主", "元始天尊", "姜子牙"],
             summary="三教会破诛仙阵。", body="第77–78回。专题：[[阐截两教]]。"),
        dict(id="fs-e-wanxian", title="万仙阵", chapters=[82],
             characters=["通天教主", "元始天尊", "姜子牙"],
             summary="三教大会万仙阵。", body="第82回。专题：[[阐截两教]]。"),
        dict(id="fs-e-zhaixing", title="摘星楼自焚", chapters=[97], characters=["纣王", "妲己"],
             summary="摘星楼纣王自焚。", body="第97回。人物：[[纣王]]。专题：[[暴政名物]]。"),
        dict(id="fs-e-fengshen", title="姜子牙封神", chapters=[99], characters=["姜子牙"],
             summary="第99回归国封神。与第100回列国分表。",
             body="第99回。人物：[[姜子牙]]。专题：[[封神榜总览]]。"),
        dict(id="fs-e-lieguo", title="分封列国", chapters=[100], characters=["姬发", "姜子牙"],
             summary="第100回周天子分封列国。不是第99回封神榜。",
             body="第100回。人物：[[姬发]] · [[姜子牙]]。专题：[[封神榜总览]]。"),
    ]
    ids = [e["id"] for e in chain]
    for i, e in enumerate(chain):
        nxt = ids[i + 1] if i + 1 < len(ids) else None
        event_page(
            id=e["id"], title=e["title"], chapters=e["chapters"],
            characters=e["characters"], next_id=nxt, summary=e["summary"],
            source_n=e["chapters"][0],
            body=f"## 结论\n\n{e['body']}\n\n## 论据（带出处）\n\n{e['body']}\n\n## 相关链接\n\n大事记：[/{SLUG}/saga](/{SLUG}/saga) · 阅读：[第{e['chapters'][0]}回](/{SLUG}/read/{e['chapters'][0]})",
        )


def seed_topics() -> None:
    topic_page(
        title="成书源流",
        category="考证",
        branch="成书史",
        lens=None,
        derived=["第1回", "第99回"],
        tags=["成书史", "平话", "神魔"],
        summary="宋元讲史平话到明百回神魔。平话只链 raw，不进阅读器。",
        hypotheses="""hypotheses:
  - claim: 《封神演义》是世代累积的神魔小说，近源包括《武王伐纣平话》，不是一人一时闭门写成。
    stance: 主流
    evidence:
      - 百回神魔结构与平话讲史同写伐纣
      - 本库 raw 有《武王伐纣平话 吕望兴周》
    source: raw/daizhige/集藏/话本/武王伐纣平话 吕望兴周.txt
""",
        body="""## 结论

阅读底本是殆知阁百回《封神演义》。近源讲史是平话，史核在《史记》殷周本纪。三层分开，见 [[平话与史记]]。

## 论据（带出处）

| 阶段 | 文本 | 本库 |
|------|------|------|
| 史 | 《史记》殷本纪 / 周本纪 | 只链；不进 chapters |
| 讲史 | 《武王伐纣平话》 | 只链 raw |
| 阅读 | 殆知阁百回本 | `/fengshen/read/1` |

## 相关链接

- [作者公案](/fengshen/topics/作者公案) · [平话与史记](/fengshen/topics/平话与史记)
- 映射：`docs/封神学分支与产品映射.md`
""",
    )
    topic_page(
        title="作者公案",
        category="考证",
        branch="作者公案",
        lens=None,
        derived=["成书源流"],
        tags=["作者公案"],
        summary="许仲琳、陈仲琳、陆西星诸说并存。raw 头「陈仲琳」是底本署名，不是定谳。",
        hypotheses="""hypotheses:
  - claim: 作者问题尚未定谳；许仲琳、陈仲琳、陆西星均只能作为假说。
    stance: 存疑
    evidence:
      - 殆知阁文件头作「陈仲琳」
      - 通行著录多作许仲琳；陆西星说属另一系
    source: raw/daizhige/集藏/演义/封神演义.txt
  - claim: 文件头「陈仲琳」即许仲琳之形讹。
    stance: 少数
    evidence:
      - 许/陈形近，常见于著录转写
    source: raw/daizhige/集藏/演义/封神演义.txt
""",
        body="""## 结论

书目 `author` 作「待考」。任何署名都进假说卡，不写进人物身份或阅读器页眉当事实。

## 论据（带出处）

底本头：「《封神演义》作者：陈仲琳」。这是底本信息，不是本库裁决。

## 相关链接

- [成书源流](/fengshen/topics/成书源流) · [版本与底本](/fengshen/topics/版本与底本)
""",
    )
    topic_page(
        title="平话与史记",
        category="考证",
        branch="成书史",
        lens=None,
        derived=["妲己", "姬昌", "纣王"],
        tags=["史记", "平话", "虚实"],
        summary="妲己、羑里、炮烙：史有核、平话已神异、演义再加两教与榜。三层对照，不把史记写入 chapters。",
        hypotheses="""hypotheses:
  - claim: 演义里的妲己狐狸、阐截两教、封神榜是神魔层，不能当成商周信史。
    stance: 主流
    evidence:
      - 第4回恩州驿狐狸死妲己
      - 第99回封神、第100回列国
    source: chapters/封神演义/004.md
""",
        body="""## 结论

| 关目 | 史层 | 平话 | 演义 |
|------|------|------|------|
| 妲己 | 有妃嫔传说核 | 已神异 | 狐狸借体（第3–4回） |
| 西伯之囚 | 羑里 | 讲史 | 回目作「里城」（第11回） |
| 炮烙 | 暴政传说 | 讲史 | 第6回造炮烙 |

《史记》与平话只链 raw。不要做朝歌考古 GIS。

## 相关链接

- [暴政名物](/fengshen/topics/暴政名物) · [成书源流](/fengshen/topics/成书源流)
- 阅读：[第1回](/fengshen/read/1) · [第11回](/fengshen/read/11)
""",
    )
    topic_page(
        title="版本与底本",
        category="考证",
        branch="版本学",
        lens=None,
        derived=["成书源流"],
        tags=["版本学", "OCR"],
        summary="本库目前只有殆知阁百回一种。明刊本对勘后置，不开 /compare。目录有叁、坦己、里城等异写。",
        hypotheses="""hypotheses:
  - claim: 在第二底本入库之前，不应开封神双栏对勘。
    stance: 主流
    evidence:
      - 本库 raw 仅集藏/演义/封神演义.txt 一种百回
    source: raw/daizhige/集藏/演义/封神演义.txt
""",
        body="""## 结论

edition 名 `百回本`。OCR / 异写保留在原文，wiki 用通行字。

| 底本 | wiki |
|------|------|
| 叁 | 三 |
| 坦己 | 妲己 |
| 里城 | 羑里 |
| 赏州侯 | 冀州侯（苏护） |

## 相关链接

- [作者公案](/fengshen/topics/作者公案)
""",
    )
    topic_page(
        title="封神榜总览",
        category="综述",
        branch=None,
        lens="叙事",
        derived=["姜子牙", "第99回", "第100回"],
        tags=["封神榜", "列国"],
        summary="第99回封神与第100回分封列国是两张表。365 神位后置，不写成商周祀典。",
        hypotheses="",
        body="""## 结论

姜子牙归国封神是第99回；周天子分封列国是第100回。专页 `/fengshen/bang` 未开，本页是枢纽。

## 论据（带出处）

- 回目：第九十九回姜子牙归国封神（第99回）。
- 回目：第一百回周天子分封列国（第100回）。

不要把 365 条一次建成人物页，也不要把小说封号写成地方志。

## 相关链接

- [[姜子牙]] · 大事记 [封神](/fengshen/e/fs-e-fengshen) · [列国](/fengshen/e/fs-e-lieguo)
""",
    )
    topic_page(
        title="阐截两教",
        category="诠释",
        branch=None,
        lens="宗教",
        derived=["元始天尊", "通天教主", "第78回", "第82回"],
        tags=["阐教", "截教"],
        summary="阐教元始与截教通天。十绝、诛仙、万仙是两教冲突的阵法脊骨。截教仙不是西游妖怪。",
        hypotheses="",
        body="""## 结论

图鉴 `faction` 用阐教 / 截教 / 商 / 周。通天门下是 `character`，不要 `type: monster`。

## 论据（带出处）

- 第45回燃灯议破十绝阵。
- 第78回三教会破诛仙阵。
- 第82回三教大会万仙阵。

## 相关链接

- [[元始天尊]] · [[通天教主]] · [[申公豹]]
""",
    )
    topic_page(
        title="哪吒成道",
        category="诠释",
        branch=None,
        lens="叙事",
        derived=["哪吒", "李靖", "太乙真人", "第12回", "第14回"],
        tags=["哪吒", "分书"],
        summary="第12–14回：出世、收石矶、莲花化身。与西游托塔天王部将分书。",
        hypotheses="",
        body="""## 结论

封神哪吒在第14回完成莲花化身，此后从征。西游哪吒是天廷三太子。两页互链，不合并。

## 论据（带出处）

- 第12回陈塘关哪吒出世。
- 第13回太乙真人收石矶。
- 第14回哪吒现莲花化身。

西游对照：[/xiyouji/c/哪吒](/xiyouji/c/哪吒) · [/xiyouji/c/李靖](/xiyouji/c/李靖)。

## 相关链接

- [[哪吒]] · [[李靖]] · [[太乙真人]]
""",
    )
    topic_page(
        title="申公豹说反",
        category="诠释",
        branch=None,
        lens="叙事",
        derived=["申公豹", "姜子牙", "第63回"],
        tags=["申公豹", "殷郊"],
        summary="第63回申公豹说反殷郊。两教师兄弟拆台的关目。",
        hypotheses="",
        body="""## 结论

申公豹是元始门人、子牙师兄弟，却多次把商侧人马说反。第63回是这条线的标杆回。

## 论据（带出处）

第63回回目：申公豹说反殷郊。

## 相关链接

- [[申公豹]] · [[姜子牙]] · [[阐截两教]]
""",
    )
    topic_page(
        title="暴政名物",
        category="综述",
        branch=None,
        lens="民俗",
        derived=["纣王", "妲己", "第6回", "第17回", "第97回"],
        tags=["炮烙", "虿盆", "摘星楼"],
        summary="炮烙、虿盆、摘星楼是暴政名物，不是园子点位，也不先做法宝顶栏。",
        hypotheses="",
        body="""## 结论

名物先挂回目与人物，`items` 模块后置。不要做成朝歌 2.5D。

## 论据（带出处）

- 第6回纣王无道造炮烙。
- 第17回苏坦己置造虿盆（底本「坦己」）。
- 第97回摘星楼纣王自焚。

## 相关链接

- [[纣王]] · [[妲己]] · [平话与史记](/fengshen/topics/平话与史记)
""",
    )


def main() -> None:
    seed_characters()
    seed_events()
    seed_topics()
    print(f"characters: {len(list(CHAR_DIR.glob('*.md')))}")
    print(f"events: {len(list(EVT_DIR.glob('*.md')))}")
    print(f"topics: {len(list(TOP_DIR.glob('*.md')))}")
    print("relations: run python scripts/build_relations.py 封神演义")


if __name__ == "__main__":
    main()
