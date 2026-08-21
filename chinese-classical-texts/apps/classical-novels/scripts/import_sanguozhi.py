#!/usr/bin/env python3
"""导入陈寿《三国志》+裴注（四库本），按卷切页。

不进 chapters/（那是演义原文）。挂 sagao 史传层 /sanguo/zhuan。
裴注在底本【】内；四库馆臣考证不倒灌陈寿本文。
不按 120 回切，不对勘平话，不新建关索。

用法: python scripts/import_sanguozhi.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from _common import CHAR_DIR, DATA_DIR, ROOT

CCT_ROOT = ROOT.parent.parent
SRC = CCT_ROOT / "raw" / "daizhige" / "史藏" / "正史" / "三国志.txt"
OUT_DIR = ROOT / "src" / "content" / "annals" / "三国志"
INDEX_JSON = DATA_DIR / "sanguozhi.json"
SOURCE_REL = "raw/daizhige/史藏/正史/三国志.txt"

CN_DIGIT = {
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
}


def parse_cn(s: str) -> int:
    s = s.strip()
    if s in CN_DIGIT:
        return CN_DIGIT[s]
    if s.startswith("二十"):
        rest = s[2:]
        return 20 + (CN_DIGIT[rest] if rest else 0)
    if s.startswith("三十"):
        rest = s[2:]
        return 30 + (CN_DIGIT[rest] if rest else 0)
    if s.startswith("十"):
        rest = s[1:]
        return 10 + (CN_DIGIT[rest] if rest else 0)
    raise ValueError(s)


# 目录所见正传主名（用于标题 + 链已有人物）。附传不单独立卷。
JUAN_META: list[tuple[str, int, str, str, list[str]]] = [
    ("魏书", 1, "wei-01", "武帝纪", ["曹操"]),
    ("魏书", 2, "wei-02", "文帝纪", ["曹丕"]),
    ("魏书", 3, "wei-03", "明帝纪", ["曹睿"]),
    ("魏书", 4, "wei-04", "三少帝纪", ["曹芳", "曹髦", "曹奂"]),
    ("魏书", 5, "wei-05", "后妃传", []),
    ("魏书", 6, "wei-06", "董卓袁绍袁术刘表传", ["董卓", "袁绍", "袁术", "刘表"]),
    ("魏书", 7, "wei-07", "吕布张邈臧洪传", ["吕布", "张邈", "臧洪", "陈宫"]),
    ("魏书", 8, "wei-08", "二公孙陶张传", ["公孙瓒", "陶谦", "张绣", "张鲁"]),
    ("魏书", 9, "wei-09", "诸夏侯曹传", ["夏侯惇", "夏侯渊", "曹仁", "曹洪", "曹真"]),
    ("魏书", 10, "wei-10", "荀彧荀攸贾诩传", ["荀彧", "荀攸", "贾诩"]),
    ("魏书", 11, "wei-11", "袁张凉国田王邴管传", ["田畴"]),
    ("魏书", 12, "wei-12", "崔毛徐何邢鲍司马传", ["许攸"]),
    ("魏书", 13, "wei-13", "钟繇华歆王朗传", ["钟繇", "华歆"]),
    ("魏书", 14, "wei-14", "程郭董刘蒋刘传", ["程昱", "郭嘉", "董昭", "刘晔", "蒋济"]),
    ("魏书", 15, "wei-15", "刘司马梁张温贾传", []),
    ("魏书", 16, "wei-16", "任苏杜郑仓传", []),
    ("魏书", 17, "wei-17", "张乐于张徐传", ["张辽", "乐进", "于禁", "张郃", "徐晃"]),
    ("魏书", 18, "wei-18", "二李臧文吕许典二庞阎传", ["李典", "文聘", "许褚", "典韦", "庞德"]),
    ("魏书", 19, "wei-19", "任城陈萧王传", ["曹彰", "曹植"]),
    ("魏书", 20, "wei-20", "武文世王公传", []),
    ("魏书", 21, "wei-21", "王卫二刘傅传", ["杨修"]),
    ("魏书", 22, "wei-22", "桓二陈徐卫卢传", ["陈群"]),
    ("魏书", 23, "wei-23", "和常杨杜赵裴传", []),
    ("魏书", 24, "wei-24", "韩崔高孙王传", []),
    ("魏书", 25, "wei-25", "辛毗杨阜高堂隆传", ["辛毗"]),
    ("魏书", 26, "wei-26", "满田牵郭传", ["满宠"]),
    ("魏书", 27, "wei-27", "徐胡二王传", []),
    ("魏书", 28, "wei-28", "王毌丘诸葛邓钟传", ["邓艾", "钟会"]),
    ("魏书", 29, "wei-29", "方技传", ["华佗"]),
    ("魏书", 30, "wei-30", "乌丸鲜卑东夷传", []),
    ("蜀书", 1, "shu-01", "刘二牧传", ["刘焉", "刘璋"]),
    ("蜀书", 2, "shu-02", "先主传", ["刘备"]),
    ("蜀书", 3, "shu-03", "后主传", ["刘禅"]),
    ("蜀书", 4, "shu-04", "二主妃子传", ["孙尚香", "吴懿"]),
    ("蜀书", 5, "shu-05", "诸葛亮传", ["诸葛亮"]),
    ("蜀书", 6, "shu-06", "关张马黄赵传", ["关羽", "张飞", "马超", "黄忠", "赵云"]),
    ("蜀书", 7, "shu-07", "庞统法正传", ["庞统", "法正"]),
    ("蜀书", 8, "shu-08", "许麋孙简伊秦传", ["糜竺", "简雍", "秦宓"]),
    ("蜀书", 9, "shu-09", "董刘马陈董吕传", ["马谡"]),
    ("蜀书", 10, "shu-10", "刘彭廖李刘魏杨传", ["刘封", "李严", "魏延", "杨仪"]),
    ("蜀书", 11, "shu-11", "霍王向张杨费传", []),
    ("蜀书", 12, "shu-12", "杜周杜许孟来尹李谯郤传", ["谯周"]),
    ("蜀书", 13, "shu-13", "黄李吕马王张传", ["黄权", "马忠", "王平"]),
    ("蜀书", 14, "shu-14", "蒋琬费祎姜维传", ["蒋琬", "费祎", "姜维"]),
    ("蜀书", 15, "shu-15", "邓张宗杨传", ["邓芝", "张翼", "廖化"]),
    ("吴书", 1, "wu-01", "孙破虏讨逆传", ["孙坚", "孙策"]),
    ("吴书", 2, "wu-02", "吴主传", ["孙权"]),
    ("吴书", 3, "wu-03", "三嗣主传", ["孙亮", "孙休", "孙皓"]),
    ("吴书", 4, "wu-04", "刘繇太史慈士燮传", ["太史慈"]),
    ("吴书", 5, "wu-05", "妃嫔传", []),
    ("吴书", 6, "wu-06", "宗室传", []),
    ("吴书", 7, "wu-07", "张顾诸葛步传", ["张昭", "顾雍", "诸葛瑾"]),
    ("吴书", 8, "wu-08", "张严程阚薛传", []),
    ("吴书", 9, "wu-09", "周瑜鲁肃吕蒙传", ["周瑜", "鲁肃", "吕蒙"]),
    ("吴书", 10, "wu-10", "程黄韩蒋周陈董甘凌徐潘丁传", ["黄盖", "蒋钦", "周泰", "甘宁", "凌统"]),
    ("吴书", 11, "wu-11", "朱治朱然吕范朱桓传", []),
    ("吴书", 12, "wu-12", "虞陆张骆陆吾朱传", []),
    ("吴书", 13, "wu-13", "陆逊传", ["陆逊"]),
    ("吴书", 14, "wu-14", "吴主五子传", []),
    ("吴书", 15, "wu-15", "贺全吕周钟离传", []),
    ("吴书", 16, "wu-16", "潘濬陆凯传", []),
    ("吴书", 17, "wu-17", "是仪胡综传", []),
    ("吴书", 18, "wu-18", "吴范刘惇赵达传", []),
    ("吴书", 19, "wu-19", "诸葛滕二孙濮阳传", ["诸葛恪"]),
    ("吴书", 20, "wu-20", "王楼贺韦华传", []),
]

PART_PREFIX = {"魏书": "wei", "蜀书": "shu", "吴书": "wu"}
JUAN_START = re.compile(
    r"^[　\s]*(魏志|蜀志|呉志|吴志)卷([一二三四五六七八九十]+)\s*$",
    re.M,
)
WRITER_LINE = re.compile(r"晋著作郎")
KAOZHENG_LINE = re.compile(
    r"^[　\s]*.{0,16}卷[一二三四五六七八九十]+考证",
    re.M,
)
QING_TAIL = re.compile(r"^[　\s]*乾隆四十一年", re.M)
CATALOG_TAG = re.compile(r"<史部,正史类,三国志__[^>]+>")
SIKU_NOTE = re.compile(
    r"^臣(照|浩|明楷|清植|淸植|龙官|良裘|英|曹文埴|】等)"
)
BANNED_CHARS = {"关索", "花关索"}


def load_wiki_ids() -> set[str]:
    d = CHAR_DIR / "三国演义"
    return {p.stem for p in d.glob("*.md")}


def is_siku_note(inner: str) -> bool:
    s = inner.strip()
    if s.startswith("臣松之"):
        return False
    if SIKU_NOTE.match(s):
        return True
    if s.startswith("臣") and "松之" not in s[:8]:
        if re.match(r"^臣[\u4e00-\u9fff]{1,4}】?按", s):
            return True
    return False


def split_brackets(text: str) -> list[tuple[str, str]]:
    """Yield (kind, chunk) where kind is text|pei|siku."""
    out: list[tuple[str, str]] = []
    buf: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "【":
            if buf:
                out.append(("text", "".join(buf)))
                buf = []
            depth = 1
            j = i + 1
            inner: list[str] = []
            while j < n and depth:
                if text[j] == "【":
                    depth += 1
                    inner.append(text[j])
                elif text[j] == "】":
                    depth -= 1
                    if depth:
                        inner.append(text[j])
                else:
                    inner.append(text[j])
                j += 1
            note = "".join(inner)
            out.append(("siku" if is_siku_note(note) else "pei", note))
            i = j
            continue
        buf.append(ch)
        i += 1
    if buf:
        out.append(("text", "".join(buf)))
    return out


def wrap_chunks(chunks: list[tuple[str, str]]) -> str:
    parts: list[str] = []
    for kind, raw in chunks:
        if kind == "text":
            parts.append(html.escape(raw))
            continue
        if kind == "siku":
            if not raw.strip():
                continue
            parts.append(
                f'<details class="siku-fold"><summary>四库</summary>'
                f"{html.escape(raw)}</details>"
            )
            continue
        s = raw.strip()
        if len(s) <= 4 and not re.search(r"[曰云案音按]", s):
            parts.append(f'<span class="annal-gloss">{html.escape(s)}</span>')
            continue
        esc = html.escape(raw)
        if len(raw) <= 28:
            parts.append(f'<span class="pei-note pei-inline">{esc}</span>')
        else:
            parts.append(f'<details class="pei-fold"><summary>裴注</summary>{esc}</details>')
    return "".join(parts)


def split_paragraphs(body: str) -> list[str]:
    lines = [re.sub(r"[　\s]+", " ", ln).strip() for ln in body.splitlines()]
    lines = [ln for ln in lines if ln and not CATALOG_TAG.fullmatch(ln)]
    paras: list[str] = []
    for ln in lines:
        if ln in {"钦定四库全书", "晋著作郎巴西中正安汉陈 寿撰", "晋著作郎巴西中正安汉陈　寿撰"}:
            continue
        if ln.startswith("晋著作郎") or ln.startswith("宋太中大夫"):
            continue
        if re.fullmatch(r"(魏志|蜀志|呉志|吴志)卷[一二三四五六七八九十]+", ln):
            continue
        paras.append(ln)
    return paras


def extract_juan_starts(text: str) -> list[tuple[int, str, int]]:
    starts: list[tuple[int, str, int]] = []
    for m in JUAN_START.finditer(text):
        after = text[m.end() : m.end() + 80]
        if not WRITER_LINE.search(after):
            continue
        part_raw = m.group(1).replace("呉", "吴")
        part = {"魏志": "魏书", "蜀志": "蜀书", "吴志": "吴书"}[part_raw]
        n = parse_cn(m.group(2))
        starts.append((m.start(), part, n))
    return starts


def cut_body(text: str, start: int, end: int) -> str:
    chunk = text[start:end]
    cuts = []
    k = KAOZHENG_LINE.search(chunk)
    if k:
        cuts.append(k.start())
    q = QING_TAIL.search(chunk)
    if q:
        cuts.append(q.start())
    tag = CATALOG_TAG.search(chunk)
    if tag:
        cuts.append(tag.start())
    if cuts:
        chunk = chunk[: min(cuts)]
    return chunk


def extract_pei_biao(text: str) -> str:
    m = re.search(r"上三国志注表", text)
    if not m:
        return ""
    rest = text[m.start() :]
    stop = re.search(r"元嘉六年七月二十四日", rest)
    block = rest[: stop.end() + 40] if stop else rest[:2500]
    lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
    kept: list[str] = []
    for ln in lines:
        kept.append(ln)
        if "裴松之上" in ln:
            break
    return "\n".join(kept)


def yaml_list(ids: list[str]) -> str:
    if not ids:
        return "[]"
    return "[" + ", ".join(ids) + "]"


def write_page(
    *,
    page_id: str,
    juan: int,
    part: str,
    title: str,
    characters: list[str],
    body_html: str,
    kind: str = "juan",
    summary: str = "",
) -> None:
    fm = "\n".join(
        [
            "---",
            "type: annal",
            "work: 三国志",
            "host: 三国演义",
            f"id: {page_id}",
            f"kind: {kind}",
            f"juan: {juan}",
            f"part: {part}",
            f"title: {title}",
            "edition: 四库全书本",
            f"source: {SOURCE_REL}",
            f"characters: {yaml_list(characters)}",
            f"summary: {summary}" if summary else "summary: ",
            "---",
            "",
            body_html,
            "",
        ]
    )
    (OUT_DIR / f"{page_id}.md").write_text(fm, encoding="utf-8")


def main() -> int:
    if not SRC.exists():
        print(f"missing {SRC}", file=sys.stderr)
        return 1
    text = SRC.read_text(encoding="utf-8")
    wiki = load_wiki_ids()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.md"):
        old.unlink()

    starts = extract_juan_starts(text)
    if len(starts) != 65:
        print(f"expected 65 juan starts, got {len(starts)}", file=sys.stderr)
        for s in starts:
            print(" ", s[1], s[2])
        return 1

    meta_by = {(p, n): (jid, title, names) for p, n, jid, title, names in JUAN_META}

    catalog: list[dict] = []
    by_char: dict[str, list[str]] = {}

    # 裴注表（四例出处），不按卷
    biao = extract_pei_biao(text)
    if biao:
        paras = []
        for ln in split_paragraphs(biao):
            paras.append(f'<div class="annal-p">{wrap_chunks(split_brackets(ln))}</div>')
        write_page(
            page_id="pei-biao",
            juan=0,
            part="裴注",
            title="上三国志注表",
            characters=[],
            body_html="\n".join(paras),
            kind="memorial",
            summary="裴松之上表：补阙、备异、惩妄、论辩。不是陈寿纪传本文。",
        )
        catalog.append(
            {
                "id": "pei-biao",
                "juan": 0,
                "part": "裴注",
                "title": "上三国志注表",
                "kind": "memorial",
                "characters": [],
            }
        )

    for i, (pos, part, n) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        raw = cut_body(text, pos, end)
        jid, title, names = meta_by[(part, n)]
        chars = [c for c in names if c in wiki and c not in BANNED_CHARS]
        paras_html: list[str] = []
        for ln in split_paragraphs(raw):
            wrapped = wrap_chunks(split_brackets(ln))
            if wrapped.strip():
                paras_html.append(f'<div class="annal-p">{wrapped}</div>')
        summary = f"《三国志·{part}》卷{n}「{title}」。四库本；【】内为裴注。"
        write_page(
            page_id=jid,
            juan=n if part == "魏书" else (30 + n if part == "蜀书" else 45 + n),
            part=part,
            title=title,
            characters=chars,
            body_html="\n".join(paras_html),
            summary=summary,
        )
        rec = {
            "id": jid,
            "juan": n,
            "global": n if part == "魏书" else (30 + n if part == "蜀书" else 45 + n),
            "part": part,
            "title": title,
            "kind": "juan",
            "characters": chars,
        }
        catalog.append(rec)
        for c in chars:
            by_char.setdefault(c, []).append(jid)

    INDEX_JSON.write_text(
        json.dumps(
            {
                "work": "三国志",
                "host": "三国演义",
                "edition": "四库全书本",
                "source": SOURCE_REL,
                "count": 65,
                "juan": catalog,
                "by_character": by_char,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(list(OUT_DIR.glob('*.md')))} pages → {OUT_DIR}")
    print(f"index {INDEX_JSON} characters linked {len(by_char)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
