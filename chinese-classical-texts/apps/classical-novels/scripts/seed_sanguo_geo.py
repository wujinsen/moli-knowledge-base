#!/usr/bin/env python3
"""写入三国演义州郡 `layers` / `geo_errors`（小说 / 沈校 / 今地）。

不改 geo / control / 正文。无文献的城只写 novel + today，不编造沈校。

用法: python scripts/seed_sanguo_geo.py
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from _common import CONTENT, parse_frontmatter

BOOK = "三国演义"
LOC = CONTENT / "locations" / BOOK
SRC = "沈伯俊：地理错误的八种类型 / 《三国演义》校理"


def dump_md(path: Path, fm: dict, body: str) -> None:
    text = "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n\n" + body.strip() + "\n"
    path.write_text(text, encoding="utf-8")


def today_line(fm: dict) -> str:
    geo = fm.get("geo") or {}
    lat, lng = geo.get("lat"), geo.get("lng")
    wall = fm.get("wall_km")
    if lat is None or lng is None:
        return "今地比附未标坐标；非考古实测。"
    if wall:
        return f"比附今地约 {lat}°N, {lng}°E。城垣 {wall} km 为示意，非考古实测。"
    return f"比附今地约 {lat}°N, {lng}°E。无示意城垣（战场或山岭），非考古实测。"


def E(kind: str, summary: str, chapter: int | None = None) -> dict:
    item: dict = {"kind": kind, "summary": summary, "source": SRC}
    if chapter is not None:
        item["chapter"] = chapter
    return item


# 只写有公开沈氏/校理共识的城。不要为其余 38 城编「未见列入」。
NOTES: dict[str, dict] = {
    "许昌": {
        "novel": "曹操迎献帝都许，书中径称许昌、许都。煮酒论英雄、衣带诏皆写于此。",
        "shen": "东汉为颍川郡许县。曹丕黄初二年始改许昌。小说第14回迎帝即称许昌，把后代郡名提前了。",
        "today": "比附今河南许昌市区一带；坐标是小说落点，不是汉许县城址实测。",
        "errors": [
            E("误用后代地名", "东汉许县，黄初二年改许昌；小说迎帝都许即称许昌。", 14),
        ],
    },
    "徐州": {
        "novel": "陶谦三让「徐州」，后吕布袭取、曹操白门楼收束，读起来像一座可让的城。",
        "shen": "东汉徐州是州，州牧治下邳或郯，不是固定的「徐州城」（彭城）。小说把一州写成一座城。",
        "today": "点落彭城/今徐州市区一带，便于战役地图，不是州境多边形。",
        "errors": [
            E("政区概念错误", "陶谦所让是徐州牧之州，不是一座名叫徐州的城。", 12),
        ],
    },
    "江陵": {
        "novel": "「借荆州」「失荆州」在关目里多等于江陵一座城：刘备借荆、关羽镇守、吕蒙白衣渡江。",
        "shen": "东汉荆州为州，江陵是南郡治。小说常把一州缩成一城；别名「荆州」即此混淆。",
        "today": "比附今荆州市荆州区（江陵）。州境远大于此点。",
        "errors": [
            E("大小地名混淆", "小说「荆州」多等于江陵城；东汉荆州是州，江陵是南郡治。", 52),
            E("政区概念错误", "借荆州、失荆州写成一座城的易手，不是一州十三郡的移交。", 75),
        ],
    },
    "冀州": {
        "novel": "袁绍基业，公孙瓒、袁曹河北争夺的轴心；书中常当一座城写。",
        "shen": "冀州是州名，治所在邺。本库另有邺城页；此点落信都一带，勿与邺混为一城。",
        "today": "坐标约信都/今冀州一带，不是邺城（临漳）。",
        "errors": [
            E("政区概念错误", "冀州是州；治所在邺。小说有时当城，且与邺城页分开落点。", 7),
        ],
    },
    "华容道": {
        "novel": "曹操自乌林败走华容小道，关羽拦截义释（第50回）。",
        "shen": "东汉华容属南郡（今监利北）。小说为关羽拦截设计的小路，与乌林北走路线不合。点是关目比附。",
        "today": "比附监利北一带，不是实测古道，也不是沈校政区图。",
        "errors": [
            E("方位错乱", "华容关目小路与乌林败走的实际方位不合；点为演义拦截而设。", 50),
        ],
    },
    "赤壁": {
        "novel": "周瑜火攻曹军处，三分局面由此奠定；书中常把「赤壁」写成一整场。",
        "shen": "火攻曹寨在江北乌林；赤壁在江南。小说常写成一体。本库与乌林分两点。",
        "today": "比附赤壁矶一带（江南），不是乌林水寨。",
        "errors": [
            E("方位错乱", "赤壁在江南，火攻曹寨在江北乌林；小说常混为一处。", 49),
        ],
    },
    "乌林": {
        "novel": "曹军水寨，赤壁火攻后溃逃起点（第50回）。",
        "shen": "乌林在江北，与江南赤壁隔江。本库分成两点，勿当同一岸；亦勿与夷陵「连营」相混。",
        "today": "比附洪湖乌林一带（江北）。",
        "errors": [
            E("方位错乱", "乌林是江北水寨；与江南赤壁不是同一地点。", 50),
        ],
    },
    "武昌": {
        "novel": "孙权一度都此，控长江中游，拒刘备东下。",
        "shen": "孙权改鄂县为武昌，即今鄂州，不是今武汉市武昌区。",
        "today": "坐标约 30.36°N, 114.89°E，偏今鄂州；不要按「武汉武昌」理解。",
        "errors": [
            E("地名混位", "吴武昌＝今鄂州，不是武汉武昌区。", 82),
        ],
    },
    "夏口": {
        "novel": "刘备败走夏口，诸葛亮由此东下说孙权。",
        "shen": "夏口是津戍/江夏要口，不是后世汉口大城。别名「汉口」易与明清汉口混。",
        "today": "比附武汉长江、汉水交汇一带；津戍尺度，不是近代汉口市区。",
        "errors": [
            E("大小地名混淆", "夏口为津戍，不是后世汉口城；别名汉口易混时代。", 41),
        ],
    },
    "街亭": {
        "novel": "马谡失街亭，诸葛亮挥泪斩马谡（第95回）。",
        "shen": "街亭今地有秦安陇城、庄浪等说。坐标是比附，争议不写成「正确今地」。",
        "today": "比附陇东一带；多说并存，不是定点考古。",
        "errors": [
            E("地名混位", "街亭今地有陇城、庄浪等争议；落点只是比附。", 95),
        ],
    },
    "虎牢关": {
        "novel": "十八路诸侯会盟后，三英战吕布于此；与汜水关分成两场戏。",
        "shen": "东汉成皋。虎牢为后起/传说关名。小说又与汜水关分成两关，地望相近。",
        "today": "比附荥阳汜水一带，不是考古关城。",
        "errors": [
            E("误用后代地名", "东汉成皋；虎牢为后起关名。小说第5回已用虎牢。", 5),
        ],
    },
    "汜水关": {
        "novel": "华雄镇守、关羽温酒斩华雄处；与虎牢关相邻而分写。",
        "shen": "与虎牢地望相近，小说分成两关以便温酒斩与三英战两场戏。不宜当成东汉并立的两座关城。",
        "today": "比附汜水一线；与虎牢关页分开落点，同是示意。",
        "errors": [
            E("地名混位", "汜水关与虎牢关小说分置，地望实近；为关目分场，非两座并存的汉关。", 5),
        ],
    },
    "夷陵": {
        "novel": "陆逊火烧连营，刘备大败。毛评本第84回后人诗与正文或作「彝陵」。",
        "shen": "东汉县名夷陵。毛本第84回诗赞作「彝陵」；嘉靖则题用「夷陵」。文字异写，不另建城。",
        "today": "比附今宜昌夷陵/猇亭一带。",
        "errors": [
            E("地名文字错讹", "毛本或作彝陵，县名当作夷陵；嘉靖则题作夷陵。", 84),
        ],
    },
    "建业": {
        "novel": "孙权江东都城。书中亦称秣陵。",
        "shen": "东汉秣陵，孙权改建业是当时史实。别名「建康」是东晋改名，提前写进别名会混时代。",
        "today": "比附今南京。建康之名晚于本书所写孙吴前期。",
        "errors": [
            E("古今地名混用", "建业是孙权时所改；建康为东晋名，不宜提前当作吴都别称。", 29),
        ],
    },
    "京口": {
        "novel": "江东京口戍。孙权迁都前的江防重镇。",
        "shen": "东汉丹徒。京口之称盛于东晋以后；小说用后起军镇名。",
        "today": "比附今镇江。",
        "errors": [
            E("误用后代地名", "东汉丹徒；京口之称盛于东晋后。", 29),
        ],
    },
}


def patch_snapshot(kind: str) -> None:
    import build_content_snapshots as snaps

    path = snaps.OUTPUTS[kind]
    payload = json.loads(path.read_text(encoding="utf-8"))
    slug = snaps.SLUG_BY_BOOK[BOOK]
    rows = snaps.LOADERS[kind](BOOK)
    payload["books"][slug]["entries"] = snaps.json_safe(rows)
    payload["books"][slug]["count"] = len(rows)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"patched snapshot {kind} sanguo={len(rows)}")


def main() -> None:
    n_layers = 0
    n_err = 0
    for p in sorted(LOC.glob("*.md")):
        fm, body = parse_frontmatter(p)
        note = NOTES.get(p.stem)
        novel = (note or {}).get("novel") or fm.get("summary") or fm.get("name")
        today = (note or {}).get("today") or today_line(fm)
        layers: dict = {"novel": novel}
        if note and note.get("shen"):
            layers["shen"] = note["shen"]
        layers["today"] = today
        fm["layers"] = layers
        if note and note.get("errors"):
            fm["geo_errors"] = note["errors"]
            n_err += 1
        else:
            fm.pop("geo_errors", None)
        dump_md(p, fm, body)
        n_layers += 1
    extra = sorted(set(NOTES) - {p.stem for p in LOC.glob("*.md")})
    print(f"patched layers on {n_layers} locations; geo_errors on {n_err}")
    if extra:
        print("NOTES missing files:", ", ".join(extra))
    patch_snapshot("locations")
    patch_snapshot("topics")


if __name__ == "__main__":
    main()
