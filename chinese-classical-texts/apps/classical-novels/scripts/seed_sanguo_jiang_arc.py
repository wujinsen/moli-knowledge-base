#!/usr/bin/env python3
"""按回补三国将佐，并为更多人挂 arc。不覆盖已有页（仅插入 arc / 纠错情节）。

用法: python scripts/seed_sanguo_jiang_arc.py
"""
from __future__ import annotations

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
    return f"""## 身份

{c['summary']}

## 主要关系

{rel_lines(c['rels'])}

## 关键情节

{plot_lines(c['plots'])}

## 评析

情节据毛评本回目；关系见图谱。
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


# —— 新建 15 人（首现回已对毛评本）——
NEW: list[dict] = [
    dict(
        id="糜芳", aliases=[], faction="蜀汉", gender="男", status="重要", first=18,
        trait="反复", ending="南郡降吴，荆州遂失。",
        summary="糜竺弟。早从刘备守中军，关羽攻樊时守南郡，与傅士仁降吴。",
        rels=[R("刘备", "君臣", "将"), R("糜竺", "兄弟"), R("关羽", "君臣", "将"), R("傅士仁", "同僚")],
        plots=[
            ("第18回", "与兄糜竺守护中军。"),
            ("第73回", "先锋失火，被关羽杖责，罚守南郡。"),
            ("第76回", "与傅士仁出城降吕蒙。"),
        ],
        arc=[
            node(18, "出场", "守中军", "小沛时与兄糜竺守护中军、保护妻小。", 30),
            node(73, "转", "失先锋印", "帐后失火，关羽杖责，摘印罚守南郡。", -20),
            node(76, "结局", "南郡降吴", "傅士仁招降，芳出城降吕蒙，荆州遂不可复。", -80),
        ],
    ),
    dict(
        id="傅士仁", aliases=[], faction="蜀汉", gender="男", status="重要", first=73,
        trait="畏罪", ending="先降公安，再招糜芳降吴。",
        summary="关羽部将。攻樊先锋失火被责，守公安，吕蒙取荆州后降吴。",
        rels=[R("关羽", "君臣", "将"), R("糜芳", "同僚"), R("孙权", "君臣", "将")],
        plots=[
            ("第73回", "与糜芳为先锋，失火被关羽杖责，守公安。"),
            ("第75回", "虞翻说降，开公安降吴。"),
            ("第76回", "斩关羽来使，招糜芳同降。"),
        ],
        arc=[
            node(73, "出场", "先锋失火", "与糜芳作先锋，帐后失火，关羽欲斩，费诗谏免，罚守公安。", 10),
            node(75, "转", "公安降吴", "荆州已失，从虞翻之说开城降孙权。", -50),
            node(76, "结局", "招糜芳", "往南郡斩使命，与糜芳出城降吕蒙。", -80),
        ],
    ),
    dict(
        id="凌统", aliases=["凌公绩"], faction="东吴", gender="男", status="重要", first=38,
        trait="死战", ending="江东名将，与甘宁先仇后同阵。",
        summary="吴郡人。父凌操为甘宁所射。逍遥津与张辽死战。",
        rels=[R("孙权", "君臣", "将"), R("甘宁", "仇敌")],
        plots=[
            ("第38回", "父凌操死于甘宁之箭，统夺父尸而归。"),
            ("第67回", "逍遥津力战张辽，身被数枪。"),
        ],
        arc=[
            node(38, "出场", "夺父尸", "伐黄祖，父凌操为甘宁所射，统年十五夺尸而归。", 20),
            node(67, "高光", "逍遥津死战", "合肥逍遥津力拒张辽，身被创，孙权得脱。", 75),
        ],
    ),
    dict(
        id="李典", aliases=["李曼成"], faction="曹魏", gender="男", status="重要", first=6,
        trait="持重", ending="与张辽守合肥，逍遥津破孙权。",
        summary="山阳人。早从曹操追董卓。张辽威震逍遥津时为副。",
        rels=[R("曹操", "君臣", "将"), R("张辽", "同僚")],
        plots=[
            ("第6回", "随曹操荥阳追董卓。"),
            ("第67回", "与张辽、乐进守合肥，破孙权于逍遥津。"),
        ],
        arc=[
            node(6, "出场", "追董卓", "操自领夏侯惇、李典、乐进等星夜追董卓。", 25),
            node(67, "高光", "逍遥津", "合肥与张辽合兵，大破孙权。", 80),
        ],
    ),
    dict(
        id="文聘", aliases=["文仲业"], faction="曹魏", gender="男", status="重要", first=34,
        trait="后降", ending="降操，封江夏太守。",
        summary="刘表旧将。襄阳拒魏延，后见曹操，操称为忠臣。",
        rels=[R("曹操", "君臣", "将"), R("魏延", "敌对")],
        plots=[
            ("第34回", "蔡瑁使文聘、王威另席请住赵云。"),
            ("第41回", "襄阳与魏延交战；后见曹操，操除江夏太守。"),
        ],
        arc=[
            node(34, "出场", "襄阳宴", "刘表部将，蔡瑁使与王威另席请赵云。", 20),
            node(41, "转", "拒刘备", "城中拒魏延，不纳刘备；后见操，封江夏太守。", 50),
        ],
    ),
    dict(
        id="曹彰", aliases=["曹子文", "黄须儿"], faction="曹魏", gender="男", status="重要", first=72,
        trait="骁勇", ending="操子，好为将。",
        summary="曹操子。代郡乌桓平后赶至斜谷助父，操呼为黄须儿。",
        rels=[R("曹操", "父子"), R("刘备", "敌对")],
        plots=[
            ("第72回", "自代北来斜谷界口助曹操，操称为黄须儿。"),
        ],
        arc=[
            node(72, "出场", "黄须儿", "平代郡乌桓后赶至斜谷，操大喜，欲破刘备。", 55),
        ],
    ),
    dict(
        id="曹睿", aliases=["曹元仲"], faction="曹魏", gender="男", status="重要", first=91,
        trait="继统", ending="在位十三年崩，托孤曹爽、司马懿。",
        summary="曹丕子。毛评本作曹睿。丕崩后即位，诸葛亮北伐期间在位。",
        rels=[R("曹丕", "父子"), R("司马懿", "君臣", "主")],
        plots=[
            ("第91回", "丕崩，群臣拥立曹睿为大魏皇帝。"),
            ("第106回", "病笃，托孤曹爽、司马懿，卒。"),
        ],
        arc=[
            node(91, "出场", "即位", "曹丕崩，立为魏帝，司马懿提督雍凉。", 70),
            node(106, "结局", "托孤", "病危召司马懿，以太子曹芳托之，在位十三年卒。", -10),
        ],
    ),
    dict(
        id="曹爽", aliases=["曹昭伯"], faction="曹魏", gender="男", status="重要", first=106,
        trait="专权", ending="高平陵之变，司马懿诛其兄弟三族。",
        summary="曹真子。明帝托孤大将军，后为司马懿所诛。",
        rels=[R("曹真", "父子"), R("司马懿", "仇敌")],
        plots=[
            ("第106回", "曹睿用为大将军，总摄朝政，与司马懿同受顾命。"),
            ("第107回", "随曹芳谒陵，司马懿闭城夺兵权，斩于市曹，灭三族。"),
        ],
        arc=[
            node(106, "出场", "大将军", "明帝用曹子丹之子曹爽为大将军，总摄朝政。", 70),
            node(107, "结局", "高平陵", "出城谒陵，司马懿闭城，爽纳印，兄弟斩于市，夷三族。", -90),
        ],
    ),
    dict(
        id="孙皓", aliases=["乌程侯"], faction="东吴", gender="男", status="重要", first=113,
        trait="暴虐", ending="天纪四年降晋，三分归一。",
        summary="孙权孙。孙休时封乌程侯，后为吴末帝，降于王濬。",
        rels=[],
        plots=[
            ("第113回", "孙休封兄之子孙皓为乌程侯。"),
            ("第120回", "晋兵入石头城，皓舆榇降王濬。"),
        ],
        arc=[
            node(113, "出场", "乌程侯", "孙休即位，封兄之子孙皓为乌程侯。", 40),
            node(120, "结局", "降晋", "王濬入石头城，皓欲自刎，从胡冲、薛莹劝，舆榇以降。", -85),
        ],
    ),
    dict(
        id="诸葛恪", aliases=["诸葛元逊"], faction="东吴", gender="男", status="重要", first=98,
        trait="刚愎", ending="东兴胜后伐魏无功，孙峻席间斩之。",
        summary="诸葛瑾长子。孙权托孤，立孙亮。东兴破魏后攻新城，回朝为孙峻所杀。",
        rels=[R("诸葛瑾", "父子"), R("孙权", "君臣", "臣")],
        plots=[
            ("第98回", "孙权称帝，命诸葛瑾长子诸葛恪为太子左辅。"),
            ("第108回", "孙权托孤；东兴破魏；攻新城无功；孙峻席间斩恪。"),
        ],
        arc=[
            node(98, "出场", "太子左辅", "孙权称帝，用诸葛瑾长子为太子左辅。", 50),
            node(108, "高光", "东兴破魏", "孙权崩，恪立孙亮；丁奉等破魏于东兴。", 80),
            node(108, "结局", "席间被斩", "新城无功还吴，孙峻承孙亮诏，宴中斩之，夷其家。", -90),
        ],
    ),
    dict(
        id="顾雍", aliases=["顾元叹"], faction="东吴", gender="男", status="重要", first=38,
        trait="主降", ending="江东顾命大臣，赤壁前附张昭劝权勿战。",
        summary="吴郡人。孙权开宾馆，与张纮延接宾客。舌战前与张昭坐列。",
        rels=[R("孙权", "君臣", "臣"), R("张昭", "同僚")],
        plots=[
            ("第38回", "孙权命顾雍、张纮延接四方宾客。"),
            ("第43回", "与张昭等见诸葛亮；后劝孙权听子布之言勿战。"),
        ],
        arc=[
            node(38, "出场", "延接宾客", "孙权开宾馆于吴会，命顾雍、张纮延接四方。", 40),
            node(43, "转", "劝权勿战", "孔明说权后，顾雍劝听张昭，勿为刘备所用。", 35),
        ],
    ),
    dict(
        id="沙摩柯", aliases=[], faction="群雄", gender="男", status="配角", first=82,
        trait="蛮将", ending="彝陵兵败，为周泰所杀。",
        summary="五溪蛮王。助先主伐吴，猇亭中射死甘宁，后为周泰所斩。",
        rels=[R("刘备", "君臣", "将"), R("甘宁", "仇敌")],
        plots=[
            ("第82回", "率蛮兵助先主伐吴。"),
            ("第83回", "一箭射中甘宁头颅，宁死于富池口。"),
            ("第84回", "连营火起，匹马遇周泰，战二十余合被杀。"),
        ],
        arc=[
            node(82, "出场", "助先主", "五溪蛮兵随先主伐吴。", 40),
            node(83, "高光", "射甘宁", "猇亭遇甘宁，一箭射中头颅。", 70),
            node(84, "结局", "为周泰所斩", "陆逊火烧连营，沙摩柯奔走，遇周泰被杀。", -80, "sgy-e-yiling"),
        ],
    ),
    dict(
        id="蒋钦", aliases=["蒋公奕"], faction="东吴", gender="男", status="重要", first=15,
        trait="水军", ending="自洋子江来投孙策，江东十二将之一。",
        summary="九江寿春人。与周泰聚众江中，牛渚来投孙策。",
        rels=[R("孙策", "君臣", "将")],
        plots=[
            ("第15回", "与周泰于牛渚放火，来投孙策，用为军前校尉。"),
        ],
        arc=[
            node(15, "出场", "牛渚来投", "与周泰于张英寨后放火，引三百人投孙策。", 40),
        ],
    ),
    dict(
        id="满宠", aliases=["满伯宁"], faction="曹魏", gender="男", status="重要", first=10,
        trait="谋士", ending="操从事。说徐晃来降。",
        summary="山阳昌邑人。刘晔所荐，曹操聘为军中从事。",
        rels=[R("曹操", "君臣", "谋士")],
        plots=[
            ("第10回", "刘晔荐满宠、吕虔，操聘为从事。"),
            ("第14回", "说徐晃降曹操。"),
        ],
        arc=[
            node(10, "出场", "来聘", "刘晔荐山阳满宠，操聘为军中从事。", 35),
            node(14, "转", "说降徐晃", "往说徐晃，晃降操。", 55),
        ],
    ),
    dict(
        id="吴懿", aliases=["吴子远"], faction="蜀汉", gender="男", status="配角", first=62,
        trait="后降", ending="刘璋舅氏，后归先主。",
        summary="刘璋舅。守雒城，后入蜀汉。法正曾荐其妹为汉中王妃。",
        rels=[R("刘璋", "君臣", "将")],
        plots=[
            ("第62回", "刘璋遣舅氏吴懿与吴兰、雷铜救雒城。"),
        ],
        arc=[
            node(62, "出场", "救雒城", "刘璋遣舅氏吴懿为辅，点二万军到雒城。", 25),
        ],
    ),
]


# —— 既有将佐挂 arc（原 23 人已有，不重复）——
ARCS: dict[str, list[dict]] = {
    "马超": [
        node(10, "出场", "从父战凉州", "十七岁从马腾战李傕。", 30),
        node(58, "高光", "大战潼关", "为父报仇，渭南杀得曹操割须弃袍。", 85),
        node(65, "转", "入蜀", "兵败后入川，归刘备，列五虎。", 60),
    ],
    "魏延": [
        node(41, "出场", "襄阳开门", "襄阳城中砍守门将，欲迎刘备，与文聘大战。", 40),
        node(53, "转", "长沙归备", "杀韩玄，与黄忠归刘备。", 55),
        node(105, "结局", "马岱斩魏延", "孔明死后反，马岱斩之于马下。属演义关目。", -85),
    ],
    "马谡": [
        node(65, "出场", "从先主", "入川升赏名单已见马谡。", 35),
        node(95, "结局", "失街亭", "违令舍水上山，为张郃所破，孔明斩之。", -80, "sgy-e-jieting"),
    ],
    "法正": [
        node(60, "出场", "迎刘备", "奉刘璋命迎刘备入川。", 40),
        node(71, "高光", "定军授计", "授黄忠计，斩夏侯渊。", 85, "sgy-e-dingjun"),
    ],
    "徐庶": [
        node(36, "出场", "走马荐诸葛", "别刘备，荐诸葛于南阳。", 60),
        node(36, "转", "赴许", "操取徐母，庶入许昌，终身不设一谋。", -40),
    ],
    "张辽": [
        node(11, "出场", "吕布部将", "濮阳等役已随吕布。", 30),
        node(19, "转", "白门降操", "下邳被擒，骂操，刘备、关羽求情，操释之。", 50),
        node(67, "高光", "威震逍遥津", "合肥出奇兵，大破孙权。回目「张辽威震逍遥津」。", 90),
    ],
    "许褚": [
        node(12, "出场", "来归曹操", "谯郡许褚来投，操用为护卫。", 40),
        node(59, "高光", "裸衣斗马超", "卸甲赤体与马超大战，军中称虎侯。", 85),
    ],
    "夏侯惇": [
        node(5, "出场", "随操会盟", "讨董盟中已随曹操。", 35),
        node(18, "高光", "拔矢啖睛", "左目中箭，拔矢连睛啖之，复刺曹性。", 80),
        node(39, "低谷", "博望坡", "督兵博望，为孔明火攻所败。", 20),
    ],
    "夏侯渊": [
        node(5, "出场", "随操会盟", "与兄夏侯惇同从曹操。", 35),
        node(71, "结局", "定军山", "守汉中，轻出，为黄忠所斩。", -70, "sgy-e-dingjun"),
    ],
    "典韦": [
        node(10, "出场", "事曹操", "兖州招军，典韦已在将列。", 40),
        node(16, "结局", "宛城死拒", "张绣反，典韦战死寨门，操得脱。", -75),
    ],
    "贾诩": [
        node(9, "出场", "劝攻长安", "卓死，诩劝李傕郭汜等攻长安。", 45),
        node(16, "转", "为张绣谋", "说张绣连刘表，后降操。", 55),
        node(59, "高光", "抹书反间", "教操作书间韩遂、马超。", 80),
    ],
    "于禁": [
        node(10, "出场", "事曹操", "兖州时已为操将。", 35),
        node(74, "低谷", "水淹七军", "屯罾口川，为关羽所淹，降。", -70),
    ],
    "曹仁": [
        node(5, "出场", "随操会盟", "操从弟，讨董已从军。", 35),
        node(51, "高光", "南郡拒吴", "用操遗计射伤周瑜，后为孔明所调，失南郡。", 60),
    ],
    "张郃": [
        node(22, "出场", "袁绍部将", "河北名将，后官渡降操。", 35),
        node(95, "高光", "破街亭", "孔明北伐，郃破马谡于街亭。", 80, "sgy-e-jieting"),
    ],
    "徐晃": [
        node(13, "出场", "杨奉部将", "随驾，后满宠说之降操。", 30),
        node(76, "高光", "解樊城围", "袭偃城，与关公交兵，曹仁杀出会合。", 75),
    ],
    "庞德": [
        node(35, "出场", "马超部将", "从马超。后降操。", 30),
        node(74, "结局", "抬榇拒降", "水淹七军，被擒不屈，为关羽所斩。", -70),
    ],
    "吕蒙": [
        node(38, "出场", "江东将列", "孙权得汝南吕蒙等良将。", 40),
        node(75, "高光", "白衣渡江", "称病让陆逊，白衣袭取荆州。", 90, "sgy-e-maicheng"),
        node(77, "结局", "发病", "庆功宴上关公附体，七窍流血而死。属演义关目。", -60, "sgy-e-maicheng"),
    ],
    "黄盖": [
        node(5, "出场", "随孙坚", "讨董会盟，黄盖已在孙坚帐下。", 35),
        node(46, "高光", "苦肉诈降", "与周瑜定计，受杖，使阚泽献降书。", 85, "sgy-e-chibi"),
    ],
    "太史慈": [
        node(11, "出场", "救孔融", "东莱太史慈来解北海之围。", 40),
        node(15, "转", "神亭归孙", "与孙策酣斗，后归江东。", 65),
        node(53, "结局", "合肥中箭", "合肥之役中箭，不治，年四十一。", -70),
    ],
    "甘宁": [
        node(38, "出场", "降吴", "黄祖部将，经吕蒙引见孙权。", 45),
        node(68, "高光", "百骑劫营", "百骑劫魏营而还。", 85),
        node(83, "结局", "富池口", "病中遇沙摩柯，中箭死于大树下。", -70, "sgy-e-yiling"),
    ],
    "孙坚": [
        node(2, "出场", "起兵", "长沙太守，讨贼、会盟。", 40),
        node(6, "转", "得玉玺", "洛阳井中得传国玉玺。", 70),
        node(7, "结局", "岘山", "跨江击刘表，岘山中箭而死。", -80),
    ],
    "张昭": [
        node(15, "出场", "辅孙策", "彭城张昭为孙策长史。", 50),
        node(43, "转", "主降", "曹操下江南，昭力主降，为孔明所驳。", 20, "sgy-e-chibi"),
    ],
    "陈宫": [
        node(4, "出场", "中牟放操", "捉操又释之，后弃操。", 40),
        node(19, "结局", "白门拒降", "下邳被擒，骂操而死。", -75),
    ],
}

# 纠错 / 补情节（须该回原文有人名）
PLOT_EXTRA: dict[str, list[tuple[str, str]]] = {
    "张辽": [
        ("第19回", "下邳被擒，降曹操。"),
        ("第67回", "逍遥津大破孙权。"),
    ],
    "魏延": [("第105回", "孔明死后反，马岱斩之。")],
    "马超": [("第65回", "入蜀，归刘备。")],
    "孙坚": [("第7回", "岘山中箭身亡。")],
    "吕蒙": [("第77回", "庆功宴发病而死。")],
    "甘宁": [("第83回", "为沙摩柯射中头颅，死于富池口。")],
    "太史慈": [("第53回", "合肥中箭身亡。")],
    "张郃": [("第95回", "破马谡于街亭。")],
    "徐晃": [("第76回", "兵至樊城，与曹仁会合。")],
    "夏侯惇": [("第18回", "拔矢啖睛。")],
    "贾诩": [("第16回", "为张绣画策。")],
}

PLOT_DROP: dict[str, list[str]] = {
    "张辽": ["第53回：合肥逍遥津威震孙权。"],
}


def fm_from_new(c: dict) -> dict:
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
    return fm


def ensure_plot_bullets(body: str, cid: str) -> str:
    drops = PLOT_DROP.get(cid, [])
    for line in drops:
        body = body.replace(f"- {line}\n", "").replace(f"- {line}", "")
    extras = PLOT_EXTRA.get(cid, [])
    if not extras:
        return body
    marker = "## 关键情节"
    idx = body.find(marker)
    if idx < 0:
        return body
    after = body.find("\n## ", idx + 1)
    section = body[idx:] if after < 0 else body[idx:after]
    to_add = []
    for ch, txt in extras:
        bullet = f"- {ch}：{txt}"
        if bullet not in section:
            to_add.append(bullet)
    if not to_add:
        return body
    insert_at = after if after >= 0 else len(body)
    prefix = body[:insert_at].rstrip() + "\n"
    suffix = "" if after < 0 else "\n" + body[after:].lstrip()
    return prefix + "\n".join(to_add) + "\n" + suffix


def patch_existing() -> int:
    n = 0
    for cid, arc in ARCS.items():
        path = OUT / f"{cid}.md"
        if not path.exists():
            raise SystemExit(f"missing {path}")
        fm, body = parse_frontmatter(path)
        if fm.get("arc"):
            print(f"skip (already has arc): {cid}")
            continue
        if cid == "张辽":
            rels = fm.get("relations") or []
            if not any(r.get("target") == "李典" for r in rels):
                rels.append(R("李典", "同僚"))
                fm["relations"] = rels
            if "[[李典]]（同僚）" not in body:
                body = body.replace("- [[孙权]]（敌对）", "- [[孙权]]（敌对）\n- [[李典]]（同僚）")
        if cid == "甘宁":
            rels = fm.get("relations") or []
            if not any(r.get("target") == "沙摩柯" for r in rels):
                rels.append(R("沙摩柯", "仇敌"))
                fm["relations"] = rels
            if "[[沙摩柯]]" not in body:
                body = body.replace("- [[黄祖]]（仇敌）", "- [[黄祖]]（仇敌）\n- [[沙摩柯]]（仇敌）")
        fm = set_arc(fm, arc)
        body = ensure_plot_bullets(body, cid)
        dump_md(path, fm, body)
        n += 1
        print(f"arc: {cid}")
    return n


def add_rel_surgical(cid: str, rel: dict, fm_anchor: str, body_anchor: str) -> None:
    """Insert a relation without yaml-dumping the rest of the page (keeps existing arc)."""
    path = OUT / f"{cid}.md"
    text = path.read_text(encoding="utf-8")
    fm_block = f"- target: {rel['target']}\n  type: {rel['type']}"
    if rel.get("role"):
        fm_block += f"\n  role: {rel['role']}"
    if f"target: {rel['target']}" in text.split("---", 2)[1]:
        print(f"rel skip: {cid} -> {rel['target']}")
        return
    if fm_anchor not in text:
        raise SystemExit(f"fm anchor missing in {cid}: {fm_anchor!r}")
    text = text.replace(fm_anchor, fm_anchor + "\n" + fm_block, 1)
    body_line = f"- [[{rel['target']}]]（{rel['type']}）"
    if body_line not in text:
        if body_anchor not in text:
            raise SystemExit(f"body anchor missing in {cid}: {body_anchor!r}")
        text = text.replace(body_anchor, body_anchor + "\n" + body_line, 1)
    path.write_text(text, encoding="utf-8")
    print(f"rel: {cid} -> {rel['target']}")


def write_new() -> int:
    n = 0
    for c in NEW:
        path = OUT / f"{c['id']}.md"
        if path.exists():
            print(f"skip existing: {c['id']}")
            continue
        dump_md(path, fm_from_new(c), body_of(c))
        n += 1
        print(f"new: {c['id']}")
    return n


def main() -> None:
    n_new = write_new()
    n_arc = patch_existing()
    # 已有 arc 的页只补关系，避免重写命运曲线
    add_rel_surgical(
        "曹操",
        R("曹彰", "父子"),
        "- target: 曹丕\n  type: 父子",
        "- [[曹丕]]（父子）",
    )
    add_rel_surgical(
        "曹丕",
        R("曹睿", "父子"),
        "- target: 曹植\n  type: 兄弟",
        "- [[曹植]]（兄弟）",
    )
    add_rel_surgical(
        "诸葛瑾",
        R("诸葛恪", "父子"),
        "- target: 诸葛亮\n  type: 兄弟",
        "- [[诸葛亮]]（兄弟）",
    )
    add_rel_surgical(
        "糜竺",
        R("糜芳", "兄弟"),
        "- target: 糜夫人\n  type: 兄弟",
        "- [[糜夫人]]（兄弟）",
    )
    print(f"done new={n_new} arc={n_arc}")


if __name__ == "__main__":
    main()
