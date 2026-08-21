#!/usr/bin/env python3
"""从第100回抽出分封列国 JSON。与第99回封神榜分表。

正文自称七十二国；具名以切开为准，不凑。不建人物页，不做朝歌 GIS。
飞廉、恶来是续封神位，不进本表。
"""
from __future__ import annotations

import json
from pathlib import Path

from _common import DATA_DIR

OUT = DATA_DIR / "封神演义.lieguo.json"
CHAR_PAGES = {
    "姜子牙", "哪吒", "李靖", "杨戬", "太乙真人", "元始天尊", "通天教主",
    "申公豹", "纣王", "妲己", "闻仲", "姬昌", "姬发", "黄飞虎",
}

# (name, surname, rank, person, place, character, parse, ocr, note)
XIANG = [
    ("鲁", "姬", "侯爵", "周公旦 / 伯禽", "曲阜", None, "ok", "", "文王第四子周公旦；成王留相，封长子伯禽，地方七百里。"),
    ("齐", "姜", "侯爵", "吕尚", "营邱", "姜子牙", "ok", "", "炎帝裔；列於五侯九伯之上。子牙後就国。"),
    ("燕", "姬", "伯爵", "召康公", "幽州蓟县", None, "ok", "底本「燕\\姬姓」缺标点", "召公留相，封其子为北燕伯。"),
    ("魏", "姬", "伯爵", "毕公高", "河南开封高密县", None, "ocr", "底本「开封高密县」", "周同姓功臣毕公高。"),
    ("管", "姬", "侯爵", "姬叔鲜", "河南信阳县", None, "ok", "", "武王弟，监武庚。"),
    ("蔡", "姬", "侯爵", "姬叔度", "河南汝宁府上蔡县", None, "ok", "底本「对於蔡」对=封", "武王弟，监武庚。"),
    ("曹", "姬", "伯爵", "姬叔振铎", "济阴定陶县", None, "ok", "", "武王弟。"),
    ("郕", "姬", "伯爵", "姬叔武", "山东衮州府汶上县", None, "ocr", "底本国名缺，仅「封於。」；汶上通行郕。衮=兖", "武王弟。"),
    ("霍", "姬", "伯爵", "姬叔处", "山西平阳府", None, "ok", "", "武王弟。"),
    ("卫", "姬", "侯爵", "康叔", "北京冀州", None, "ok", "", "武王同母小弟，大司寇；食采於康。"),
    ("滕", "姬", "侯爵", "姬叔绣", "山东邱县", None, "ok", "底本「对於滕」", "武王弟。"),
    ("晋", "姬", "侯爵", "唐叔虞", "山西平阳府绛县东冀城", None, "ok", "", "武王少子，先封唐，後改晋。"),
    ("吴", "姬", "子爵", "泰伯之後", "吴郡", None, "ok", "", "太王长子泰伯之後。"),
    ("虞", "姬", "公爵", "仲雍之後", "未书今地", None, "ok", "", "太王子仲雍之後；周章已为吴君，封其别子为虞公。"),
    ("虢", "姬", "公爵", "虢仲", "宏农陕县东南之虢城", None, "ok", "", "王季子、文王弟；与虢叔为二虢。"),
    ("楚", "芈", "子男之上", "鬻熊", "丹阳南郡枝江县", None, "ocr", "底本「芋姓」", "颛顼之裔，文王师，居荆蛮。"),
    ("许", "姜", "男爵", "尧四岳之後", "许州", None, "ok", "底本「对其裔於许」", ""),
    ("秦", "嬴", "伯爵", "柏翳", "陕西西安府", None, "ocr", "底本「颛之裔」脱顼", "先世有功。"),
    ("莒", "嬴", "子爵", "兹与期", "莒县", None, "ok", "", "少昊之後。"),
    ("纪", "姜", "侯爵", "太公次子", "东莞剧县", None, "ok", "", "念太公之功。"),
    ("邾", "曹", "子爵", "陆终第五子之後", "山东邹县", None, "ok", "", ""),
    ("薛", "任", "侯爵", "奚仲", "山东沂州", None, "ok", "底本「对其後奚仲」", "黄帝之後。"),
    ("宋", "子", "公爵", "微子", "睢阳县", None, "ok", "", "帝乙长庶子，抱器归周。"),
    ("杞", "姒", "伯爵", "东楼公", "开封府雍邱县", None, "ok", "底本「对於杞」", "夏禹苗裔，奉禹祀。"),
    ("陈", "妫", "侯爵", "满", "陈县", None, "ok", "", "帝舜之後；元女大姬下嫁其子满，奉虞祀。"),
    ("蓟", "姬", "侯爵", "帝尧之後", "北京顺天府", None, "ok", "", "奉唐帝之祀。"),
    ("高丽", "子", "未书五等", "箕子", "辽东 / 朝鲜", None, "ok", "", "殷贤臣，陈洪范九畴，不肯臣周；即其地封之。"),
]

LUE = [
    ("越", "会稽", "", ""),
    ("向", "谯国", "", ""),
    ("凡", "汲郡", "", ""),
    ("宿", "东平", "", ""),
    ("郜", "济阴", "", ""),
    ("邓", "颍川", "ocr", "底本「邓对於颍川」对=封"),
    ("戎", "陈留", "", ""),
    ("芮", "冯翊", "", ""),
    ("极", "附庸", "", ""),
    ("谷", "南阳", "", ""),
    ("牟", "泰山", "", ""),
    ("葛", "梁国", "", ""),
    ("倪", "附庸", "ocr", "底本「倪对於附庸」"),
    ("谭", "平陵", "", ""),
    ("遂", "济", "", "底本止「济」，未书济北等"),
    ("滑", "河南", "ocr", "底本「杞滑封於河南」，滑国与上条杞分开"),
    ("邢", "襄国", "", ""),
    ("江", "汝南", "", ""),
    ("冀", "皮县", "", ""),
    ("徐", "下邳", "", ""),
    ("舒", "庐江", "", ""),
    ("弦", "戈阳", "", ""),
    ("郯", "琅", "ocr", "底本国名缺，仅「封於琅」；通行郯、琅琊"),
    ("厉", "义阳", "", ""),
    ("项", "汝阴", "", ""),
    ("英", "楚", "", "地在楚境，不是楚国条重出"),
    ("申", "南阳", "ocr", "底本「申对於南阳」"),
    ("共", "汲郡", "", ""),
    ("夷", "城阳", "", ""),
]


def rec(
    *,
    seq: int,
    name: str,
    tier: str,
    surname: str = "",
    rank: str = "",
    person: str = "",
    place: str = "",
    character: str | None = None,
    parse: str = "ok",
    ocr: str = "",
    note: str = "",
) -> dict:
    char = character if character in CHAR_PAGES else None
    return {
        "id": f"{tier}-{seq:03d}-{name}",
        "seq": seq,
        "name": name,
        "tier": tier,
        "surname": surname,
        "rank": rank,
        "person": person,
        "place": place,
        "character": char,
        "parse": parse,
        "ocr": ocr,
        "note": note,
        "chapter": 100,
    }


def main() -> None:
    entries: list[dict] = []
    for i, row in enumerate(XIANG, 1):
        name, surname, rank, person, place, character, parse, ocr, note = row
        entries.append(rec(
            seq=i, name=name, tier="详录", surname=surname, rank=rank,
            person=person, place=place, character=character,
            parse=parse, ocr=ocr, note=note,
        ))
    for i, row in enumerate(LUE, 1):
        name, place, parse, extra = row
        parse = parse or "ok"
        note = extra if parse == "ok" else ""
        ocr = extra if parse == "ocr" else ""
        entries.append(rec(
            seq=i, name=name, tier="略记", place=place, parse=parse, ocr=ocr, note=note,
        ))

    named = len(entries)
    xiang_n = sum(1 for e in entries if e["tier"] == "详录")
    lue_n = sum(1 for e in entries if e["tier"] == "略记")
    data = {
        "work": "封神演义",
        "edition": "百回本",
        "generated": "2026-08-22",
        "source": "chapters/封神演义/100.md",
        "notes": [
            "回目：周天子分封列国。与第99回封神榜分表，勿合并。",
            "正文自称亲王功臣帝王後裔共封七十二国；今录其最着者。具名不凑 72。",
            "飞廉、恶来斩后再封冰销瓦解之神，是续封，见 bang xufeng，不进本表。",
            "李靖、金吒、木吒、哪吒、杨戬、韦护、雷震子肉身成圣归山，不受列土。",
            "南宫适、散宜生、闳夭等「各分列茅土有差」，未具国号，不虚构条目。",
            "今地（某府某县）是底本自注，小说层照录，不是考古 GIS。",
            "下游《东周列国志》只链 raw，不进阅读器。",
        ],
        "claim_count": 72,
        "named_count": named,
        "groups": [
            {"id": "xianglu", "label": "详录", "count": xiang_n},
            {"id": "lueji", "label": "略记", "count": lue_n},
        ],
        "excluded": [
            {"name": "飞廉", "reason": "第100回开篇续封神位，不是列国"},
            {"name": "恶来", "reason": "第100回开篇续封神位，不是列国"},
            {"name": "李靖等七人", "reason": "南郊饯别，肉身成圣归山"},
            {"name": "南宫适 / 散宜生 / 闳夭", "reason": "各分列茅土有差，未具国号"},
        ],
        "entries": entries,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT.name}: claim=72 named={named} 详录={xiang_n} 略记={lue_n}")


if __name__ == "__main__":
    main()
