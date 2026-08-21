# 技術方案 · chinese-classical-texts

> **言語** · [简体中文](../技术方案.md) · [English](../en/technical-architecture.md) · **日本語**  
> 更新：2026-06-14

Karpathy **LLM Wiki** + 領域分治 + Trust Guard / 睡眠巩固。

---

## 1. 三層 + 領域分離

```
[ raw ] ──ingest──▶ [ wiki ] ──build──▶ [ app ]
 読取専用原文          LLM md ページ      Astro 静的サイト
        ▲                  │   ▲
        └── guard ─────────┘   └── query / dream / lint
```

| 層 | 役割 |
|----|------|
| raw | 原文、読取専用 |
| wiki | 人物/回目/テーマ/関係 |
| app | リーダー/グラフ/検索 |

**分治原則**：`chinese-classical-texts` は古籍領域。将来の保険/教育等は兄弟ディレクトリ。

---

## 2. スタック

| 層 | 選定 |
|----|------|
| フロント | Astro 6 |
| コンテンツ | Content Collections + Zod |
| 島 | React 19 |
| グラフ | ECharts 6 |
| CSS | Tailwind CSS 4 |
| スクリプト | Python 3 |

---

## 3. データモデル

章回叙事エンティティ：`character` / `monster` / `chapter` / `book` / `topic` / 名物各種。

- 関係は**受控語彙**（親属/社会/情感）  
- `books/<書>.md` の `features` でモジュール ON/OFF  
- `variants` + `contradicts` で版本異文

---

## 4. 検索

**Route A（実装済）**：Pagefind 静的索引、中文 zh-cn、書/タイプ筛选。

| 課題 | 対策 |
|------|------|
| 文言 embedding | wiki summary を語料に |
| 異体字 | 正規化はコピーのみ |
| 跨版本 | `edition` + 筛选 |

---

## 5. ロードマップ（要約）

P1 リーダー強化 → P2 グラフ/版本/2D地図 → P3 学術検索 → P4 教学 → P5 2D/3D大観園+NPC

詳細：中文 [`技术方案.md`](../技术方案.md)

---

関連：[機能総覧](feature-overview.md) · [2026 ロードマップ](../../../docs/ja/2026-knowledge-base-roadmap.md) · [AGENTS.ja.md](../../apps/classical-novels/AGENTS.ja.md)
