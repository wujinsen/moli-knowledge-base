# 古典小説ナレッジベース（classical-novels）

> **言語** · [简体中文](README.md) · [English](README.en.md) · **日本語**

Karpathy **LLM Wiki** 方式の中国古典小説ナレッジベース + 可視化サイト。
紅楼夢・金瓶梅・西遊記を同一アプリで提供。

- 維持規範：[`AGENTS.ja.md`](AGENTS.ja.md)
- スキーマ：[`schema/`](schema/)

## アーキテクチャ

```
chapters（読取専用）→ 構造化データ（characters/…）→ relations.json → Astro サイト
                         ↑ Trust Guard              ↑ /consolidate
```

| 層 | パス |
|----|------|
| 原文（読取専用） | `src/content/chapters/<書>/NNN.md` |
| 人物/妖怪 | `src/content/characters/<書>/*.md` |
| 書メタ | `src/content/books/<書>.md` |
| 関係グラフ（生成） | `src/data/<書>.relations.json` |
| 検証（Zod） | `src/content.config.ts` |

## ルート

- `/` — 選書ホーム
- `/<slug>/read/<回>` — リーダー
- `/<slug>/graph` — 人物関係グラフ
- `/<slug>/bestiary` — 図鑑
- `/<slug>/c/<id>` — 人物詳細

slug：紅楼夢=`honglou`、金瓶梅=`jinpingmei`、西遊記=`xiyouji`

## クイックスタート

```bash
npm install
pip install -r requirements.txt
python scripts/build_relations.py 西游记
npm run dev
```

## 維持スクリプト

| コマンド | 用途 |
|----------|------|
| `python scripts/build_relations.py [書]` | `/graph` |
| `python scripts/trust_guard.py [書]` | `/guard` |
| `python scripts/lint_kb.py [書]` | `/lint` |
| `python scripts/consolidate.py [書] [--write]` | `/dream` |

詳細：[`AGENTS.ja.md`](AGENTS.ja.md)

### Studio（MVP）

```bash
npm run studio:api && npm run dev
```

- `/{slug}/studio` — エンティティ作業区
- API：`../kb-orchestrator/`
