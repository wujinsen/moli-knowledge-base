# 機能総覧

> **言語** · [简体中文](../功能总览.md) · [English](../en/feature-overview.md) · **日本語**  
> 更新：2026-06-14 · 範囲：`moli-knowledge-base` / `chinese-classical-texts`

実装済み機能・データ規模・文書位置・次の一手を一覧。

---

## 1. 位置づけ

**moli-knowledge-base** は多領域 LLM Wiki（[Karpathy パターン](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)）。ロードマップ：[`2026-knowledge-base-roadmap.md`](../../../docs/ja/2026-knowledge-base-roadmap.md)。

現時点の実装領域：**chinese-classical-texts**

```
raw（読取専用）→ wiki（LLM 維持）→ apps（静的サイト）
         ▲                    │
         └──── Trust Guard ───┘
```

---

## 2. 実装済み機能

### 2.1 `apps/classical-novels`

| 機能 | ルート | 状態 |
|------|--------|------|
| 選書ホーム | `/` | ✅ |
| 単書目録 | `/{slug}` | ✅ |
| リーダー | `/{slug}/read/{chapter}` | ✅ 320回 |
| 人物ページ | `/{slug}/c/{id}` | ✅ |
| 関係グラフ | `/{slug}/graph` | ✅ |
| 妖怪図鑑 | `/{slug}/bestiary` | ✅ 西遊記 |
| 取经路 GIS | `/{slug}/route` | ✅ |
| 全文検索 | `/search` | ✅ Pagefind |
| 名物百科 | `/{slug}/items` | ✅ |
| 推演 dashboard | `/{book}/food/inference` 等 | ✅ |
| 空間地図 | `/{book}/map` · `/scene` | ✅ 大観園 |
| 版本対照 | `/{book}/compare` | ✅ 脂評 vs 程高 |

**スタック**：Astro 6 · React 19 · Tailwind 4 · ECharts 6 · TypeScript

### 2.2 正文インポート

| 書 | 回数 | 版本 |
|----|------|------|
| 紅楼夢 | 120 | 程高本 |
| 金瓶梅 | 100 | 詞話本 |
| 西遊記 | 100 | 世德堂本 |

### 2.3 維持ワークフロー

| コマンド | 役割 |
|----------|------|
| `/ingest` | 新回目 → wiki |
| `/graph` | 関係 JSON |
| `/query` | 質問 → topic 回填可 |
| `/lint` | 体检 |
| `/dream` | 睡眠巩固 |
| `/guard` | 出典検証 |

詳細：[`AGENTS.ja.md`](../../apps/classical-novels/AGENTS.ja.md)

---

## 3. 企画（文書化済み・未実装含む）

中文正本：[`docs/`](../) 内各研究文書。目録：[`docs/ja/README.md`](README.md)

### 将来の五 app

| app | 家族 | 状態 |
|-----|------|------|
| `classical-novels` | 章回叙事 | **稼働中** |
| `classical-poetry` 他 | 詩文/史籍/子部/博物 | 企画中 |

---

## 4. 検索鉄則

| 課題 | 対策 |
|------|------|
| 文言 embedding 漂移 | wiki `summary` を検索語料に |
| 異体字 | 正規化はコピーのみ |
| 跨版本 | `edition` + `variants` |

wiki **コンテンツ**（人物・回目・テーマ）は中文正本。
