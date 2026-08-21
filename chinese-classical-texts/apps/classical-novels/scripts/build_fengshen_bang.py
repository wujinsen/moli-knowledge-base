#!/usr/bin/env python3
"""从第99回（第100回开篇续封）抽出封神榜 JSON。小说层，不写成商周祀典。

具名条数以原文能切开的为准，不凑 365。人物薄页由 seed_fengshen_bang_characters.py 生成。
"""
from __future__ import annotations

import json
import re

from _common import CHAPTER_DIR, CHAR_DIR, DATA_DIR, parse_frontmatter

BOOK = "封神演义"
OUT = DATA_DIR / "封神演义.bang.json"
PAGE_ALIAS = {"邓氏婵玉": "邓婵玉"}
_CHAR_PAGES: set[str] | None = None


def load_char_pages() -> set[str]:
    global _CHAR_PAGES
    if _CHAR_PAGES is None:
        d = CHAR_DIR / BOOK
        _CHAR_PAGES = {p.stem for p in d.glob("*.md")} if d.is_dir() else set()
    return _CHAR_PAGES

DEPTS = [
    ("qingfu", "清福"),
    ("bingling", "丙灵"),
    ("wuyue", "五岳"),
    ("leibu", "雷部"),
    ("huobu", "火部"),
    ("wenbu", "瘟部"),
    ("doumu", "斗部"),
    ("wudou", "五斗"),
    ("qunxing", "群星"),
    ("ershibaxiu", "二十八宿"),
    ("tiangang", "天罡"),
    ("disha", "地煞"),
    ("jiuyao", "九曜"),
    ("shuide", "水德"),
    ("taisui", "太岁"),
    ("sisheng", "四圣"),
    ("xuantan", "玄坛"),
    ("tianwang", "四大天王"),
    ("hengha", "哼哈"),
    ("doubu_pox", "痘部"),
    ("sanxiao", "三霄"),
    ("fenshui", "分水"),
    ("xufeng", "续封"),
]


def chapter_plain(n: int) -> str:
    p = CHAPTER_DIR / BOOK / f"{n:03d}.md"
    _fm, body = parse_frontmatter(p)
    text = re.sub(r"<[^>]+>", "", body)
    return re.sub(r"\s+", "", text)


QI_OCR = re.compile(r"□（[^）]*四点火[^）]*）")


def wiki_title(title: str) -> str:
    """底本缺火字头的炁写成 □＋构件注；wiki 用通行字。不改正文。"""
    return QI_OCR.sub("炁", title)


def wiki_name(name: str) -> str:
    name = name.strip()
    aliases = {
        "姬伯邑考": "伯邑考",
        "殷郏": "殷郊",
        "广礼青": "魔礼青",
        "广礼海": "魔礼海",
        "多文天王": "多闻天王",
        "韩变": "韩变",
    }
    return aliases.get(name, name)


def entry(
    *,
    dept: str,
    seq: int,
    name: str,
    title: str,
    chapter: int,
    name_raw: str | None = None,
    note: str = "",
    role: str = "部属",
    parse: str = "ok",
    ocr: str = "",
) -> dict:
    name_w = wiki_name(name)
    pages = load_char_pages()
    page = PAGE_ALIAS.get(name_w, name_w)
    title_raw = title
    title_w = wiki_title(title)
    if title_w != title_raw:
        ocr = ocr or title_raw
        parse = "ocr" if parse == "ok" else parse
        if "通行作炁" not in note:
            note = (note + " 底本缺火字头，通行作炁。").strip()
    rec = {
        "id": f"{dept}-{seq:03d}-{name_w}",
        "dept": dept,
        "seq": seq,
        "name": name_w,
        "name_raw": name_raw or name,
        "title": title_w,
        "role": role,
        "chapter": chapter,
        "parse": parse,
        "character": page if page in pages else None,
        "note": note,
        "ocr": ocr,
    }
    return rec


def split_tianjun(blob: str) -> list[tuple[str, str, str]]:
    """邓天君忠 → (邓忠, 邓天君, note)."""
    out: list[tuple[str, str, str]] = []
    i = 0
    specials = [
        ("兴云神（即彩云仙）", "彩云仙", "兴云神", "即彩云仙"),
        ("闪电神（即金光圣母）", "金光圣母", "闪电神", "即金光圣母"),
        ("助风神（即菡芝仙）", "菡芝仙", "助风神", "即菡芝仙"),
    ]
    while i < len(blob):
        hit = None
        for raw, name, title, note in specials:
            if blob.startswith(raw, i):
                hit = (name, title, note, len(raw))
                break
        if hit:
            name, title, note, n = hit
            out.append((name, title, note))
            i += n
            continue
        m = re.match(r"([^天（])天君([^天（])(?:（([^）]+)）)?", blob[i:])
        if m:
            family, given, extra = m.group(1), m.group(2), m.group(3) or ""
            out.append((family + given, family + "天君", extra))
            i += m.end()
            continue
        i += 1
    return out


def split_star_pairs(blob: str, star_re: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for m in re.finditer(star_re, blob):
        title, name = m.group(1), m.group(2)
        name = re.sub(r"[）\)]+$", "", name).strip()
        title = title.strip()
        if title and name:
            pairs.append((title, name))
    return pairs


QUNXING_TITLES = [
    "青龙星", "蛇星", "太阳星", "太阴星", "勾陈星", "白虎星", "朱雀星", "玄武星",
    "玉堂星", "天贵星", "龙德星", "红鸾星", "天喜星", "天德星", "天福星", "月德星",
    "天赦星", "貌端星", "金府星", "木府星", "水府星", "火府星", "土府星", "六合星",
    "博士星", "力士星", "奏书星", "天嗣星", "月魁星", "帝车星", "帝辂星", "天马星",
    "皇恩星", "天医星", "地后星", "宅龙星", "伏龙星", "驿马星", "黄星", "豹尾星",
    "丧门星", "吊客星", "勾绞星", "卷舌星", "罗侯星", "计都星", "飞廉星", "大耗星",
    "小耗星", "贯索星", "栏杆星", "披头星", "五鬼星", "羊刃星", "血光星", "官符星",
    "孤辰星", "天狗星", "病符星", "钻骨星", "死符星", "天败星", "浮沉星", "天杀星",
    "岁杀星", "岁刑星", "岁破星", "烛火星", "忘神星", "月破星", "月游星",
    "死□（上“”下四点火）星", "咸池星", "月厌星", "月刑星", "黑杀星", "七煞星",
    "五谷星", "除杀星", "天刑星", "天罗星", "地网星", "天空星", "华盖星", "十恶星",
    "蚕畜星", "桃花星", "扫帚星", "太祸星", "狼藉星", "披麻星", "九丑星", "三尸星",
    "阴错星", "阳差星", "忍杀星", "四废星", "五穷星", "地空星", "红艳星", "流霞星",
    "寡宿星", "天瘟星", "荒芜星", "胎神星", "伏断星", "反吟星", "伏吟星", "刀砧星",
    "灭没星", "岁厌星", "破碎星",
]


def split_qunxing(blob: str) -> list[tuple[str, str, str]]:
    """按星名白名单切群星。底本无空格，不以[^星]贪心。"""
    blob = blob.replace("群星名讳：", "")
    blob = blob.replace("天狗星季康）", "天狗星季康")
    titles = sorted(QUNXING_TITLES, key=len, reverse=True)
    items: list[tuple[str, str, str]] = []
    i = 0
    while i < len(blob):
        matched = None
        for t in titles:
            if blob.startswith(t, i):
                matched = t
                break
        if not matched:
            i += 1
            continue
        i += len(matched)
        nxt = len(blob)
        for t in QUNXING_TITLES:
            p = blob.find(t, i)
            if 0 <= p < nxt:
                nxt = p
        chunk = blob[i:nxt]
        note = ""
        m = re.fullmatch(r"(.+?)（([^）]+)）", chunk)
        if m:
            name, note = m.group(1), m.group(2)
        else:
            name = chunk
        extra = note
        items.append((matched, name, extra))
        i = nxt
    return items


def build() -> dict:
    t99 = chapter_plain(99)
    t100 = chapter_plain(100)
    entries: list[dict] = []
    seq_by: dict[str, int] = {d: 0 for d, _ in DEPTS}

    def add(dept: str, **kw) -> None:
        seq_by[dept] += 1
        entries.append(entry(dept=dept, seq=seq_by[dept], **kw))

    # —— 清福 / 丙灵 / 五岳 ——
    add("qingfu", name="柏鉴", title="三界首领八部三百六十五位清福正神", role="正神", chapter=99,
        note="守台功成；榜首。")
    add("bingling", name="黄天化", title="管理三山正神丙灵公", role="正神", chapter=99)

    add("wuyue", name="黄飞虎", title="东岳泰山大齐仁圣大帝", role="正神", chapter=99,
        note="五岳之首，兼掌幽冥地府一十八重地狱。")
    add("wuyue", name="崇黑虎", title="南岳衡山司天昭圣大帝", role="正神", chapter=99)
    add("wuyue", name="闻聘", title="中岳嵩山中天崇圣大帝", role="正神", chapter=99)
    add("wuyue", name="崔英", title="北岳恒山安天玄圣大帝", role="正神", chapter=99)
    add("wuyue", name="蒋雄", title="西岳华山金天顺圣大帝", role="正神", chapter=99)

    # —— 雷部 ——
    add("leibu", name="闻仲", title="九天应元雷声普化天尊", role="正神", chapter=99,
        note="率领雷部二十四员。")
    i = t99.find("雷部二十四位天君正神名讳：")
    j = t99.find("布雨兴云助太平")
    leibu_blob = t99[i + len("雷部二十四位天君正神名讳："):j]
    for name, title, note in split_tianjun(leibu_blob):
        add("leibu", name=name, title=title, chapter=99, note=note, name_raw=name)

    # —— 火部 ——
    add("huobu", name="罗宣", title="南方火德星君", role="正神", chapter=99,
        note="底本缺火字头，通行作三炁。兼领火部五位。")
    fire = [
        ("朱晤", "尾火虎", "底本朱晤。"),
        ("高震", "室火猪", ""),
        ("方贵", "嘴火猴", ""),
        ("王蛟", "翼火蛇", ""),
        ("刘环", "接火天君", ""),
    ]
    for name, title, note in fire:
        add("huobu", name=name, title=title, chapter=99, note=note)

    # —— 瘟部 ——
    add("wenbu", name="吕岳", title="主掌瘟癀昊天大帝", role="正神", chapter=99)
    plague = [
        ("周信", "东方行瘟使者"),
        ("李奇", "南方行瘟使者"),
        ("朱天麟", "西方行瘟使者"),
        ("杨文辉", "北方行瘟使者"),
        ("陈庚", "劝善大师"),
        ("李平", "和瘟道士"),
    ]
    for name, title in plague:
        add("wenbu", name=name, title=title, chapter=99)

    # —— 斗母 ——
    add("doumu", name="金灵圣母", title="坎宫斗母正神", role="正神", chapter=99,
        note="执掌金阙，坐镇斗府。底本缺火字头，通行作紫炁。")

    # —— 五斗 ——
    wudou = [
        ("苏护", "东斗星君"),
        ("金葵", "东斗星君"),
        ("姬叔明", "东斗星君"),
        ("赵丙", "东斗星君"),
        ("黄天禄", "西斗星君"),
        ("龙环", "西斗星君"),
        ("孙子羽", "西斗星君"),
        ("胡升", "西斗星君"),
        ("胡云鹏", "西斗星君"),
        ("鲁仁杰", "中斗星君"),
        ("晃雷", "中斗星君"),
        ("姬叔升", "中斗星君"),
        ("伯邑考", "中天北极紫微大帝"),
        ("周纪", "南斗星君"),
        ("胡雷", "南斗星君"),
        ("高贵", "南斗星君"),
        ("余成", "南斗星君"),
        ("黄天祥", "北斗星君", "天罡"),
        ("比干", "北斗星君", "文曲"),
        ("窦荣", "北斗星君", "武曲"),
        ("韩升", "北斗星君", "左辅"),
        ("韩变", "北斗星君", "右弼"),
        ("苏全忠", "北斗星君", "破军"),
        ("鄂顺", "北斗星君", "贪狼"),
        ("郭宸", "北斗星君", "臣门"),
        ("董忠", "北斗星君", "招摇"),
    ]
    for row in wudou:
        name, title = row[0], row[1]
        note = row[2] if len(row) > 2 else ""
        raw = "姬伯邑考" if name == "伯邑考" else name
        add("wudou", name=name, title=title, chapter=99, note=note, name_raw=raw)

    # —— 群星 ——
    i = t99.find("群星名讳：")
    j = t99.find("二十八宿名讳")
    for title, name, note in split_qunxing(t99[i:j]):
        extra = note
        if name == "纣王天子":
            name, extra = "纣王", "原文作纣王天子。"
        add("qunxing", name=name, title=title, chapter=99, note=extra, parse="ok")

    # —— 二十八宿（底本声明八人已入水火部，不复赘；此块 OCR 粘连） ——
    i = t99.find("二十八宿名讳：")
    j = t99.find("随斗部天罡星")
    xiu_blob = t99[i:j]
    add("ershibaxiu", name="（八人见水火部）", title="二十八宿（不复赘）", chapter=99, role="说明",
        parse="note", note="原文：内有八人封在水火部管事俱万仙阵亡兹不复赘。不从他本补名。")
    xiu_keys = [
        "角木蛇", "斗木豸", "奎木狼", "升木犴", "牛金牛", "鬼金羊", "娄金狗",
        "亢金龙", "通土女蝠", "胃土雉", "柳土獐", "氏土貉", "星马", "昂日鸡",
        "虚日鼠", "房日兔", "毕月乌", "危月燕", "心月狐", "张月鹿",
    ]
    rest = xiu_blob.split("兹不复赘）", 1)[-1]
    # walk keys in order
    positions = []
    for k in xiu_keys:
        p = rest.find(k)
        if p >= 0:
            positions.append((p, k))
    positions.sort()
    for n, (p, k) in enumerate(positions):
        end = positions[n + 1][0] if n + 1 < len(positions) else len(rest)
        name = rest[p + len(k):end]
        title = k
        ocr = ""
        if k == "升木犴":
            ocr = "通行或作井木犴"
        elif k == "通土女蝠":
            ocr = "通行或作女土蝠"
        elif k == "星马":
            title = "星日马"
            ocr = "底本粘作星马"
        add("ershibaxiu", name=name, title=title, chapter=99, parse="ocr", ocr=ocr,
            note="万仙阵亡。二十八宿此块无空格，切开存疑。")

    # —— 天罡 36 ——
    i = t99.find("随斗部天罡星三十六位名讳：")
    j = t99.find("随斗部地煞星七十二位名讳")
    tg = t99[i:j].split("（俱万仙阵亡）", 1)[-1]
    for title, name in split_star_pairs(tg, r"天([^星]{1,2})星([^天]+?)(?=天|$)"):
        add("tiangang", name=name, title="天" + title + "星", chapter=99, note="万仙阵亡。")

    # —— 地煞 72 ——
    i = t99.find("随斗部地煞星七十二位名讳：")
    j = t99.find("随斗部九曜星官名讳")
    ds = t99[i:j].split("（俱万仙阵亡）", 1)[-1]
    ds = ds.replace("地地捷星", "地捷星")
    for title, name in split_star_pairs(ds, r"地([^星]{1,2})星([^地]+?)(?=地|$)"):
        add("disha", name=name, title="地" + title + "星", chapter=99, note="万仙阵亡。")

    # —— 九曜 / 水德 ——
    jiuyao = "崇应彪高系平韩鹏李济王封李禁王储彭九元李三益"
    names = ["崇应彪", "高系平", "韩鹏", "李济", "王封", "李禁", "王储", "彭九元", "李三益"]
    rest = jiuyao
    for n in names:
        if rest.startswith(n):
            rest = rest[len(n):]
        add("jiuyao", name=n, title="九曜星官", chapter=99, note="万仙阵亡。原文连写无单封号。")

    add("shuide", name="鲁雄", title="水德星", role="正神", chapter=99, note="率领水部四位正神。")
    water = [
        ("杨真", "箕水豹", ""),
        ("方吉", "璧水崳", "底本璧水崳；通行或作壁水獝。"),
        ("孙宝", "参水猿", "底本清叁水猿，叁＝参。"),
        ("胡道元", "轸水蚓", ""),
    ]
    for name, title, note in water:
        add("shuide", name=name, title=title, chapter=99, note=note, parse="ocr" if note else "ok")

    # —— 太岁 ——
    add("taisui", name="殷郊", title="值年岁君太岁", role="正神", chapter=99,
        name_raw="殷郊", ocr="下文谢恩作殷郏")
    add("taisui", name="杨任", title="甲子太岁", role="正神", chapter=99)
    taisui_sub = [
        ("温良", "日游神", ""),
        ("乔坤", "夜游神", ""),
        ("韩毒龙", "增福神", ""),
        ("薛恶虎", "损福神", ""),
        ("方弼", "显道神", ""),
        ("方相", "开路神", ""),
        ("李丙", "值年神", "万仙阵亡"),
        ("黄承乙", "值月神", "万仙阵亡"),
        ("周登", "值日神", "万仙阵亡"),
        ("刘洪", "值时神", "万仙阵亡"),
    ]
    for name, title, note in taisui_sub:
        add("taisui", name=name, title=title, chapter=99, note=note)

    # —— 四圣 / 玄坛 / 天王 / 哼哈 / 痘 / 三霄 / 分水 ——
    for name in ["王魔", "杨森", "高友乾", "李兴霸"]:
        add("sisheng", name=name, title="镇守灵霄宝殿四圣大元帅", role="正神",
            chapter=99, note="四人同封。")

    add("xuantan", name="赵公明", title="金龙如意正一龙虎玄坛真君", role="正神", chapter=99)
    add("xuantan", name="萧升", title="招宝天尊", chapter=99)
    add("xuantan", name="曹宝", title="纳珍天尊", chapter=99)
    add("xuantan", name="陈九公", title="招财使者", chapter=99)
    add("xuantan", name="姚少司", title="利市仙官", chapter=99)

    tianwang = [
        ("魔礼青", "增长天王", "职风。底本写作广礼青。", "广礼青"),
        ("魔礼红", "广目天王", "职调。底本琵瑟、辕调。", "魔礼红"),
        ("魔礼海", "多闻天王", "职雨。底本多文天王广礼海。", "广礼海"),
        ("魔礼寿", "持国天王", "职顺。", "魔礼寿"),
    ]
    for name, title, note, raw in tianwang:
        add("tianwang", name=name, title=title, role="正神", chapter=99, note=note, name_raw=raw, ocr=raw)

    add("hengha", name="郑伦", title="哼哈二将", role="正神", chapter=99, note="镇守西释山门。")
    add("hengha", name="陈奇", title="哼哈二将", role="正神", chapter=99)

    add("doubu_pox", name="余化龙", title="主痘碧霞元君", role="正神", chapter=99)
    add("doubu_pox", name="金氏", title="卫房圣母元君", chapter=99, note="余化龙元配。")
    for name, title in [
        ("余达", "东方主痘正神"),
        ("余兆", "西方主痘正神"),
        ("余光", "南方主痘正神"),
        ("余先", "北方主痘正神"),
        ("余德", "中央主痘正神"),
    ]:
        add("doubu_pox", name=name, title=title, chapter=99)

    for name in ["云霄", "琼霄", "碧霄"]:
        add("sanxiao", name=name, title="感应世仙姑", role="正神", chapter=99,
            note="坑三姑娘；掌混元金斗。原文：混元金斗即人间之净桶。")

    add("fenshui", name="申公豹", title="分水将军", role="正神", chapter=99,
        note="执掌东海。正文随后云封罢三百六十五位正神已毕。")

    # —— 第100回开篇续封，不进列国表 ——
    if "冰销瓦解之神" in t100 or "冰销瓦解" in t100:
        add("xufeng", name="飞廉", title="冰销瓦解之神", role="正神", chapter=100,
            note="第99回已宣告封罢365；二人斩后再封。不是分封列国。")
        add("xufeng", name="恶来", title="冰销瓦解之神", role="正神", chapter=100,
            note="第99回已宣告封罢365；二人斩后再封。不是分封列国。")

    named = [e for e in entries if e["role"] != "说明"]
    by_dept = []
    for did, label in DEPTS:
        rows = [e for e in entries if e["dept"] == did]
        by_dept.append({
            "id": did,
            "label": label,
            "count": len([e for e in rows if e["role"] != "说明"]),
            "chapter": 100 if did == "xufeng" else 99,
        })

    payload = {
        "work": BOOK,
        "edition": "百回本",
        "generated": "2026-08-22",
        "source": "chapters/封神演义/099.md",
        "appendix_source": "chapters/封神演义/100.md",
        "notes": [
            "小说层神位表，不是商周祀典，不写入人物身份栏。",
            "正文自称封罢三百六十五位正神；具名条数以本表切开为准，不凑 365。",
            "底本部属多无空格；切开失败标 parse=ocr，不从他本补名。",
            "第100回飞廉、恶来是续封，挂 xufeng，不进分封列国表。",
            "哪吒、杨戬、李靖第100回肉身成圣归山，不在此榜。",
            "榜上具名已建人物薄页；不凑 365，不从他本补二十八宿八人。",
        ],
        "claim_count": 365,
        "named_count": len(named),
        "departments": by_dept,
        "entries": entries,
    }
    return payload


def main() -> None:
    payload = build()
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"named {payload['named_count']} (claim {payload['claim_count']}) → {OUT}")
    for d in payload["departments"]:
        print(f"  {d['label']}\t{d['count']}")


if __name__ == "__main__":
    main()
