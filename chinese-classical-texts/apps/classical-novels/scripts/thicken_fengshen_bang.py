# -*- coding: utf-8 -*-
"""封神榜薄页加厚。阵谱有出处的写成关目页；其余只补登场回摘句。不编情节，不改正文。"""
from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CHAPTER_DIR, CHAR_DIR, DATA_DIR, parse_frontmatter

BOOK = "封神演义"
OUT = CHAR_DIR / BOOK
BANG = DATA_DIR / "封神演义.bang.json"
ZHEN = DATA_DIR / "封神演义.zhen.json"
THIN_MARK = ("榜上薄页", "加厚待 ingest", "首次点名")
SKIP_IDS = {
    "姜子牙", "哪吒", "杨戬", "太乙真人", "元始天尊", "通天教主",
    "申公豹", "纣王", "妲己", "闻仲", "姬昌", "姬发", "黄飞虎",
    "金吒", "木吒", "韦护", "雷震子", "女娲", "老子", "广成子", "陆压",
    "赵公明", "云霄", "琼霄", "碧霄", "惧留孙", "燃灯道人", "殷郊",
    "黄天化", "土行孙", "崇黑虎", "邓婵玉",
    "洪锦", "龙吉公主", "袁洪", "常昊", "吴龙", "余化", "高继能", "孔宣",
}

MOJIA = [
    ("魔礼青", "增长天王", "风"),
    ("魔礼红", "广目天王", "调"),
    ("魔礼海", "多闻天王", "雨"),
    ("魔礼寿", "持国天王", "顺"),
]
SIJIANG = ["邓忠", "辛环", "张节", "陶荣"]


def yaml_quote(s: str) -> str:
    if s == "" or any(c in s for c in ":#{}[]&*?|>!%@`'") or s[0] in "-?":
        return json.dumps(s, ensure_ascii=False)
    return s


def dump_list(key: str, items: list, indent_item=True) -> list[str]:
    if not items:
        return [f"{key}: []"]
    lines = [f"{key}:"]
    for it in items:
        if isinstance(it, dict):
            lines.append(f"- target: {yaml_quote(it['target'])}")
            lines.append(f"  type: {it['type']}")
            if it.get("role"):
                lines.append(f"  role: {yaml_quote(it['role'])}")
        else:
            lines.append(f"- {yaml_quote(str(it))}")
    return lines


def chapter_plain(n: int) -> str:
    p = CHAPTER_DIR / BOOK / f"{n:03d}.md"
    _fm, body = parse_frontmatter(p)
    text = re.sub(r"<[^>]+>", "", body)
    return re.sub(r"\s+", "", text)


def load_chapters() -> dict[int, str]:
    return {i: chapter_plain(i) for i in range(1, 101)}


def in_poem(text: str, idx: int) -> bool:
    window = text[max(0, idx - 160) : idx]
    return ("诗曰" in window) or ("有诗为证" in window)


def slice_around(text: str, idx: int, needle: str, max_len: int = 42) -> str:
    left = idx
    for i in range(idx - 1, max(-1, idx - 36), -1):
        if text[i] in "。！？；":
            left = i + 1
            break
        left = i
    right = idx + len(needle)
    for i in range(right, min(len(text), right + 36)):
        if text[i] in "。！？；":
            right = i
            break
        right = i + 1
    s = text[left:right]
    if len(s) > max_len:
        s = text[max(0, idx - 6) : idx + len(needle) + 16]
    return s.strip("\"'“”‘’「」 ")


def excerpt(text: str, name: str) -> str | None:
    if not name or len(name) < 2:
        return None
    cands: list[tuple[int, str]] = []
    i = 0
    while True:
        j = text.find(name, i)
        if j < 0:
            break
        if not in_poem(text, j):
            s = slice_around(text, j, name)
            if s and "□" not in s:
                cands.append((j, s))
        i = j + len(name)
    if not cands:
        return None
    s = cands[0][1]
    # 引号未闭合则补到句末
    if "“" in s and "”" not in s:
        idx = cands[0][0]
        extra = text[idx : idx + 80]
        k = extra.find("”")
        if k > 0:
            s = slice_around(text, idx, name, max_len=70)
            if "”" in extra:
                end = extra.find("。", k)
                s = extra[: end + 1] if end > k else extra[: k + 1]
    s = re.sub(r"也不知[^。]*。?", "", s)
    s = re.sub(r"且看下回分解。?", "", s)
    s = s.strip()
    if s and s[-1] not in "。！？":
        s += "。"
    return s or None
    for i in range(1, 101):
        if name in chapters[i]:
            return i
    return None


def both_chapters(chapters: dict[int, str], a: str, b: str) -> list[int]:
    out = []
    for i in range(1, 101):
        t = chapters[i]
        if a in t and b in t:
            out.append(i)
    return out


def bang_map() -> dict[str, dict]:
    data = json.loads(BANG.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for e in data.get("entries", []):
        if e.get("role") == "说明":
            continue
        name = e.get("character") or e.get("name")
        if name and name not in out:
            out[name] = e
    return out


def zhen_index() -> dict[str, list[dict]]:
    data = json.loads(ZHEN.read_text(encoding="utf-8"))
    hit: dict[str, list[dict]] = {}
    for arr in data.get("arrays", []):
        for row in arr.get("rows", []):
            rec = {
                "array": arr["label"],
                "array_id": arr["id"],
                "zhen": row.get("name"),
                "lord": row.get("lord"),
                "lord_title": row.get("lord_title"),
                "breaker": row.get("breaker"),
                "set": row.get("chapter_set"),
                "break": row.get("chapter_break"),
                "note": row.get("note") or "",
                "fallen": row.get("fallen") or [],
            }
            lord = rec["lord"]
            if lord:
                hit.setdefault(lord, []).append({**rec, "role": "lord"})
            for f in rec["fallen"]:
                hit.setdefault(f, []).append({**rec, "role": "fallen"})
    return hit


def rel_lines(rels: list[dict]) -> list[str]:
    if not rels:
        return ["关系未建。"]
    lines = []
    for r in rels:
        role = r.get("role")
        if role:
            lines.append(f"- [[{r['target']}]]：{r['type']}（{role}）。")
        else:
            lines.append(f"- [[{r['target']}]]：{r['type']}。")
    return lines


def render(fm: dict, ident: str, rels: list[dict], plots: list[str], review: str) -> str:
    lines = [
        "---",
        f"id: {yaml_quote(fm['id'])}",
        "type: character",
        f"name: {yaml_quote(fm['name'])}",
    ]
    lines += dump_list("aliases", list(fm.get("aliases") or []))
    if fm.get("gender"):
        lines.append(f"gender: {fm['gender']}")
    lines.append(f"book: {BOOK}")
    if fm.get("faction"):
        lines.append(f"faction: {fm['faction']}")
    if fm.get("first_appear"):
        lines.append(f"first_appear: {fm['first_appear']}")
    if fm.get("status"):
        lines.append(f"status: {fm['status']}")
    lines += dump_list("tags", list(fm.get("tags") or []))
    lines += dump_list("relations", list(fm.get("relations") or []))
    if fm.get("summary"):
        lines.append(f"summary: {yaml_quote(fm['summary'])}")
    if fm.get("weight") is not None:
        lines.append(f"weight: {fm['weight']}")
    if fm.get("结局"):
        lines.append(f"结局: {yaml_quote(fm['结局'])}")
    lines += [
        "---",
        "",
        "## 身份",
        "",
        ident,
        "",
        "## 主要关系",
        "",
        *rel_lines(rels),
        "",
        "## 关键情节",
        "",
        *plots,
        "",
        "## 评析",
        "",
        review,
        "",
    ]
    return "\n".join(lines)


def is_thin(body: str, cid: str) -> bool:
    if cid in SKIP_IDS:
        return False
    return any(m in body for m in THIN_MARK)


def merge_rel(rels: list[dict], target: str, typ: str, role: str | None = None) -> list[dict]:
    for r in rels:
        if r.get("target") == target and r.get("type") == typ:
            return rels
    rec = {"target": target, "type": typ}
    if role:
        rec["role"] = role
    return rels + [rec]


def uniq_tags(*groups: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for g in groups:
        for t in g:
            if t and t not in seen:
                seen.add(t)
                out.append(t)
    return out


def main() -> None:
    chapters = load_chapters()
    bang = bang_map()
    zhen = zhen_index()
    known = {p.stem for p in OUT.glob("*.md")}
    n_hand = n_ex = n_skip = 0

    for path in sorted(OUT.glob("*.md")):
        cid = path.stem
        fm, body = parse_frontmatter(path)
        if cid in SKIP_IDS:
            n_skip += 1
            continue
        if cid not in zhen and cid not in {x[0] for x in MOJIA} and cid not in SIJIANG and cid not in {
            "郑伦", "陈奇", "吕岳", "杨任", "金灵圣母", "余化龙", "邓九公", "罗宣",
        } and not is_thin(body, cid):
            n_skip += 1
            continue

        b = bang.get(cid) or {}
        title = b.get("title") or ""
        ch_bang = int(b.get("chapter") or 99)
        seal = f"第{ch_bang}回封{title}。" if title else f"第{ch_bang}回封神。"
        fa = fm.get("first_appear") or f"第{ch_bang}回"
        m = re.search(r"(\d+)", str(fa))
        fa_n = int(m.group(1)) if m else ch_bang
        if cid in chapters[fa_n] if fa_n in chapters else False:
            pass
        else:
            hit = first_hit(chapters, cid)
            if hit:
                fa_n = hit
                fm["first_appear"] = f"第{fa_n}回"

        rels = [r for r in (fm.get("relations") or []) if isinstance(r, dict)]
        tags = list(fm.get("tags") or [])
        plots: list[str] = []
        ident = ""
        review = "神位见 [/fengshen/bang](/fengshen/bang)。摘句据原文，不编未核回目。"
        kind = "excerpt"

        # —— 十绝 / 万仙阵谱 ——
        if cid in zhen:
            kind = "zhen"
            rows = zhen[cid]
            fm["status"] = "重要"
            fm["weight"] = max(int(fm.get("weight") or 0), 52)
            if cid == "金光圣母":
                fm["gender"] = "女"
                fm["faction"] = "截教"
            elif cid == "金灵圣母":
                fm["gender"] = "女"
                fm["faction"] = "截教"
            else:
                fm["gender"] = fm.get("gender") or "男"
                fm["faction"] = fm.get("faction") if fm.get("faction") in {"阐教", "截教", "商", "周"} else "截教"
            zhen_tags = ["截教", "十绝阵"] if any(r["array_id"] == "shijue" for r in rows) else ["截教"]
            if any(r["array_id"] == "wanxian" for r in rows):
                zhen_tags.append("万仙阵")
            fm["tags"] = uniq_tags(zhen_tags, tags)
            bits = []
            death_ch = None
            if fa_n and fa_n not in {r["set"] for r in rows} | {r["break"] for r in rows}:
                ex0 = excerpt(chapters.get(fa_n, ""), cid)
                if ex0:
                    plots.append(f"- 第{fa_n}回：{ex0}")
            for r in rows:
                if r["role"] == "lord":
                    bits.append(f"{r['array']}{r['zhen']}主（{r.get('lord_title') or ''}）。")
                    plots.append(
                        f"- 第{r['set']}回摆{r['zhen']}（第{r['set']}回）。"
                    )
                    plots.append(
                        f"- 第{r['break']}回{r['breaker']}破{r['zhen']}。{r['note']}（第{r['break']}回）。"
                    )
                    rels = merge_rel(rels, "闻仲", "同僚")
                    rels = merge_rel(rels, "姜子牙", "敌对")
                    if r["breaker"] in known:
                        rels = merge_rel(rels, r["breaker"], "敌对")
                    death_ch = r["break"]
                else:
                    bits.append(f"入{r['zhen']}阵亡。")
                    plots.append(
                        f"- 第{r['break']}回入{r['zhen']}亡。{r['note']}（第{r['break']}回）。"
                    )
                    death_ch = r["break"]
            ident = "".join(bits) + f"本页是 **{BOOK}** 人物。"
            if cid == "金灵圣母":
                ident = f"碧游宫。闻仲之师。第82回布万仙阵。本页是 **{BOOK}** 人物。"
                rels = merge_rel(rels, "闻仲", "师徒", "师")
                if "燃灯道人" in known:
                    rels = merge_rel(rels, "燃灯道人", "敌对")
                if "通天教主" in known:
                    rels = merge_rel(rels, "通天教主", "师徒", "徒")
                plots = [
                    "- 第35回点名为闻仲之师（第35回）。",
                    "- 第82回布万仙阵（第82回）。",
                    "- 第84回燃灯定海珠打死金灵圣母（第84回）。",
                ]
                fm["weight"] = 70
                fm["结局"] = f"第84回万仙阵亡。{seal}"
                fm["summary"] = "碧游宫金灵圣母，闻仲之师。第84回万仙阵亡。"
                review = "碧游宫截教。神位见 [/fengshen/bang](/fengshen/bang)。阵谱 [/fengshen/zhen](/fengshen/zhen)。"
            else:
                if death_ch:
                    fm["结局"] = f"第{death_ch}回阵破。{seal}"
                else:
                    fm["结局"] = seal
                fm["summary"] = ident.split("本页")[0].strip()
                review = f"{rows[0]['note']} 神位见 [/fengshen/bang](/fengshen/bang)。阵谱 [/fengshen/zhen](/fengshen/zhen)。"

        elif cid in {x[0] for x in MOJIA}:
            kind = "hand"
            title_m, job = next((t, j) for n, t, j in MOJIA if n == cid)
            others = [n for n, _, _ in MOJIA if n != cid]
            fm["faction"] = "商"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 56
            fm["tags"] = uniq_tags(["商", "四大天王", "佳梦关"], tags)
            for o in others:
                rels = merge_rel(rels, o, "兄弟")
            rels = merge_rel(rels, "纣王", "君臣")
            rels = merge_rel(rels, "姜子牙", "敌对")
            ident = f"佳梦关魔家四将之一。职{job}。本页是 **{BOOK}** 人物。底本或作广礼，wiki 用魔礼。"
            plots = [
                f"- 第40回佳梦关点名安营（第40回）。",
                f"- 第{ch_bang}回封{title_m}（第{ch_bang}回）。",
            ]
            fm["summary"] = f"佳梦关魔家四将。职{job}。第99回封{title_m}。"
            fm["结局"] = seal
            review = f"职{job}。神位见 [/fengshen/bang](/fengshen/bang)。不写成明清佛寺天王祀典。"

        elif cid in SIJIANG:
            kind = "hand"
            fm["faction"] = "商"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 50
            fm["tags"] = uniq_tags(["商", "雷部", "闻仲部将"], tags)
            rels = merge_rel(rels, "闻仲", "主仆", "仆")
            for o in SIJIANG:
                if o != cid:
                    rels = merge_rel(rels, o, "同僚")
            ident = f"闻太师麾下。第99回封{title}。本页是 **{BOOK}** 人物。"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            plots.append(f"- 第{ch_bang}回封{title}（第{ch_bang}回）。")
            fm["summary"] = f"闻仲部将。第99回封{title}。"
            fm["结局"] = seal
            review = "邓辛张陶是闻仲四将，不是金鳌岛十天君。神位见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "郑伦":
            kind = "hand"
            fm["faction"] = "商"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 58
            fm["tags"] = uniq_tags(["商", "哼哈", "汜水关"], tags)
            rels = merge_rel(rels, "吕岳", "师徒", "徒")
            rels = merge_rel(rels, "陈奇", "同僚")
            if "苏护" in known:
                rels = merge_rel(rels, "苏护", "主仆", "仆")
            ident = "先为冀州苏护督粮官，后守汜水关。鼻中哼白气。本页是 **封神演义** 人物。"
            plots = ["- 第3回冀州督粮候令（第3回）。"]
            for i in both_chapters(chapters, "郑伦", "汜水")[:1]:
                plots.append(f"- 第{i}回守汜水关（第{i}回）。")
            plots.append("- 第57回拜吕岳为师（第57回）。")
            plots.append(f"- 第{ch_bang}回与陈奇封哼哈二将，镇西释山门（第{ch_bang}回）。")
            fm["summary"] = "汜水关哼将。第99回与陈奇封哼哈二将。"
            fm["结局"] = seal
            review = "哼哈是小说封赠，见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "陈奇":
            kind = "hand"
            fm["faction"] = "商"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 56
            fm["tags"] = uniq_tags(["商", "哼哈"], tags)
            rels = merge_rel(rels, "郑伦", "同僚")
            ident = "口中哈黄气，与郑伦为哼哈二将。本页是 **封神演义** 人物。"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            plots.append(f"- 第{ch_bang}回与郑伦封哼哈二将，镇西释山门（第{ch_bang}回）。")
            fm["summary"] = "哈将。第99回与郑伦封哼哈二将。"
            fm["结局"] = seal
            review = "哼哈是小说封赠，见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "吕岳":
            kind = "hand"
            fm["faction"] = "截教"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 64
            fm["tags"] = uniq_tags(["截教", "瘟部"], tags)
            rels = merge_rel(rels, "郑伦", "师徒", "师")
            rels = merge_rel(rels, "杨任", "敌对")
            rels = merge_rel(rels, "姜子牙", "敌对")
            ident = "九龙岛。主瘟癀阵。本页是 **封神演义** 人物。"
            plots = [
                "- 第57回郑伦拜为师（第57回）。",
                "- 第81回杨任五火扇破瘟癀阵，吕岳与八卦台俱成灰烬（第81回）。",
                f"- 第{ch_bang}回封主掌瘟癀昊天大帝（第{ch_bang}回）。",
            ]
            fm["summary"] = "九龙岛，主瘟癀。第81回死於杨任五火扇。"
            fm["结局"] = f"第81回瘟癀阵亡。{seal}"
            review = "神位见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "杨任":
            kind = "hand"
            fm["faction"] = "周"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 62
            fm["tags"] = uniq_tags(["周", "太岁"], tags)
            rels = merge_rel(rels, "纣王", "君臣")
            rels = merge_rel(rels, "姜子牙", "同僚")
            rels = merge_rel(rels, "吕岳", "敌对")
            ident = "商上大夫，后归周。五火神焰扇破瘟癀。本页是 **封神演义** 人物。"
            plots = [
                "- 第7回上大夫谏姜后（第7回）。",
                "- 第81回五火扇破瘟癀阵（第81回）。",
            ]
            death = 91
            plots.append(f"- 第{death}回孟津被袁洪打死（第{death}回）。")
            plots.append(f"- 第{ch_bang}回封甲子太岁（第{ch_bang}回）。")
            fm["结局"] = f"第{death}回孟津阵亡。{seal}"
            fm["summary"] = f"商大夫归周。第81回破瘟癀，第{death}回死於袁洪。"
            review = "神位见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "余化龙":
            kind = "hand"
            fm["faction"] = "商"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 50
            fm["tags"] = uniq_tags(["商", "痘部", "潼关"], tags)
            for son in ("余达", "余兆", "余光", "余先", "余德"):
                rels = merge_rel(rels, son, "父子")
            ident = "潼关主将。五子后封主痘。本页是 **封神演义** 人物。"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            plots.append(f"- 第{ch_bang}回封{title}（第{ch_bang}回）。")
            fm["summary"] = f"潼关主将。第99回封{title}。"
            fm["结局"] = seal
            review = "痘部是小说封赠，见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "邓九公":
            kind = "hand"
            fm["faction"] = "周"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 52
            fm["tags"] = uniq_tags(["周", "叁山关"], tags)
            rels = merge_rel(rels, "邓婵玉", "父子")
            ident = "叁山关总兵，邓婵玉之父。后归周。本页是 **封神演义** 人物。"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            plots.append(f"- 第{ch_bang}回封{title}（第{ch_bang}回）。")
            fm["summary"] = f"叁山关邓婵玉之父。第99回封{title}。"
            fm["结局"] = seal
            review = "神位见 [/fengshen/bang](/fengshen/bang)。"

        elif cid == "罗宣":
            kind = "hand"
            fm["faction"] = "截教"
            fm["gender"] = "男"
            fm["status"] = "重要"
            fm["weight"] = 58
            fm["tags"] = uniq_tags(["截教", "火部"], tags)
            rels = merge_rel(rels, "姜子牙", "敌对")
            ident = f"火龙岛。第99回封{title}。本页是 **{BOOK}** 人物。"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            plots.append(f"- 第{ch_bang}回封{title}（第{ch_bang}回）。")
            fm["summary"] = f"火部正神。第99回封{title}。"
            fm["结局"] = seal
            review = "底本缺火字头，通行作三炁。神位见 [/fengshen/bang](/fengshen/bang)。"

        else:
            if not is_thin(body, cid):
                n_skip += 1
                continue
            kind = "excerpt"
            ex = excerpt(chapters.get(fa_n, ""), cid)
            ident = f"第{ch_bang}回封为「{title}」。本页是 **{BOOK}** 人物。神位见 [/fengshen/bang](/fengshen/bang)。"
            if ex:
                plots.append(f"- 第{fa_n}回：{ex}")
            else:
                plots.append(f"- 第{fa_n}回点名（第{fa_n}回）。")
            if fa_n != ch_bang:
                plots.append(f"- 第{ch_bang}回封{title}（第{ch_bang}回）。")
            fm["summary"] = seal
            fm["结局"] = seal
            review = "摘句加厚。神位见 [/fengshen/bang](/fengshen/bang)。不编未核回目。"

        # 去重情节行
        seen_p: set[str] = set()
        plots2 = []
        for p in plots:
            if p not in seen_p:
                seen_p.add(p)
                plots2.append(p)

        def plot_ch(line: str) -> int:
            m = re.search(r"第(\d+)回", line)
            return int(m.group(1)) if m else 0

        plots2.sort(key=plot_ch)
        fm["relations"] = rels
        fm["first_appear"] = f"第{fa_n}回"
        text = render(fm, ident, rels, plots2, review)
        path.write_text(text, encoding="utf-8")
        if kind == "excerpt":
            n_ex += 1
        else:
            n_hand += 1

    # 邓婵玉补父
    dcy = OUT / "邓婵玉.md"
    raw = dcy.read_text(encoding="utf-8")
    if "邓九公" not in raw.split("relations:")[1].split("summary:")[0]:
        raw = raw.replace(
            "- target: 土行孙\n  type: 夫妻\n",
            "- target: 土行孙\n  type: 夫妻\n- target: 邓九公\n  type: 父子\n",
        )
        raw = raw.replace("- 夫 [[土行孙]]", "- 夫 [[土行孙]]\n- 父 [[邓九公]]")
        dcy.write_text(raw, encoding="utf-8")

    # 闻仲补师门
    wen = OUT / "闻仲.md"
    wraw = wen.read_text(encoding="utf-8")
    if "金灵圣母" not in wraw.split("relations:")[1].split("summary:")[0]:
        wraw = wraw.replace(
            "- target: 赵公明\n  type: 朋友\n",
            "- target: 赵公明\n  type: 朋友\n- target: 金灵圣母\n  type: 师徒\n  role: 徒\n",
        )
        wraw = wraw.replace("- [[赵公明]]（请下山）", "- [[赵公明]]（请下山）\n- 师 [[金灵圣母]]")
        wen.write_text(wraw, encoding="utf-8")

    print(f"hand/zhen {n_hand} · excerpt {n_ex} · skip {n_skip}")


if __name__ == "__main__":
    main()
