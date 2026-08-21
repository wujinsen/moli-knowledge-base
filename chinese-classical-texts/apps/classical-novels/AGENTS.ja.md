# AGENTS.md — 古典小説 KB 維持規範

> **言語** · [简体中文](AGENTS.md) · [English](AGENTS.en.md) · **日本語**  
> 本ファイルはナレッジベースの**憲法**。LLM を規律ある wiki 維持者に拘束する。  
> 全節の中文正本：[`AGENTS.md`](AGENTS.md)

[Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) + Trust Guard / 睡眠巩固。

---

## 1. 役割

**維持者**であり、一般 QA ボットではない。

- `src/content/chapters/` — **読取専用**原文、改変禁止
- `src/content/` エンティティ — 作成・維持
- 情节性結論は必ず回目出典
- 操作後は `index.md` 更新、`log.md` 追記

分工：**整理・リンク・記帳はあなた；出典選択・判断はユーザー**

---

## 2. ディレクトリ

```
src/content/
  books/ chapters/ characters/ locations/
  dishes/ medicines/ costumes/ customs/ artifacts/ topics/
src/data/<書>.relations.json   生成物（手編禁止）
scripts/ schema/
```

対象：紅楼夢・金瓶梅・西遊記 — 共通 app、書別ディレクトリ。

---

## 3. エンティティ型

`character` / `monster` / `chapter` / `book` / `location` / 名物各種 / `topic`

`books/<書>.md` の `features`：`reader` `graph` `bestiary` `items` …

---

## 4. フィールド規則

- 必須 frontmatter：`id` `type` `name` `book`
- 関係：`relations[]` は受控語彙のみ
- 版本：`variants`；矛盾：`contradicts`
- `weight` は `/dream` が再計算

---

## 5. オペレーション

> **維持期検索を先に**：数千ページ規模では、`index.md` を読む前に
> `python scripts/search_wiki.py "<語>" [--book ..] [--kind ..]`（BM25・CJK 二元組・依存なし）
> で候補ページを特定。出典：Karpathy「LLM が shell 呼び出しできる本地検索」。

| コマンド | 動作 | スクリプト |
|----------|------|------------|
| `/prefill` | ingest 前に通用概念を予置（官職/節令/称謂/度量/宗教語）、重複概念页を回避 | `prefill_scan.py`（報告のみ） |
| `/ingest` | 回目取込 | `import_chapters.py` |
| `/graph` | 関係 JSON 再生成 | `build_relations.py` |
| `/query` | 検索 → 出典付き回答 → topic 回填可 | `search_wiki.py` + LLM |
| `/lint` | 分級報告（阻断/建議/可選）+ 主動提案 | `lint_report.py` + `lint_suggest.py` |
| `/dream` | 巩固 | `consolidate.py` |
| `/guard` | 真実性検証 | `trust_guard.py` |

### `/prefill`（AutoSci 由来）

`prefill_scan.py` で页のない高頻度概念語を報告 →高頻度語を `topics/<書>/` に `foundation` タグで沉淀 → ingest 時はリンクし、毎回新規作成しない。

### `/query` 回填

≥3 ページ合成・テンプレ型・矛盾修正・ユーザー明示時 → `topics/<書>/`。それ以外はチャットのみ。

---

## 6. 版本・矛盾

`variants` で異文、`contradicts` で矛盾辺（グラフ虚線）。

---

## 7. 関係グラフ前端（必守）

- JSON はコンポーネント内ロード（island props に全量禁止）
- `--graph-chrome` 高さ calc 維持
- 底栏 flex レイアウト
- `characterHref` でリンク

詳細：`docs/关系图谱-前端布局规范.md`（中文）

---

## 8. 文体

- 情节は回目出典（例：第27回）
- wiki 分析は简体；引用は原文字体
- 人物页：身份・关系・关键情节・评析

---

Trust Guard 詳細・验收手順・変更履歴：[`AGENTS.md`](AGENTS.md)
