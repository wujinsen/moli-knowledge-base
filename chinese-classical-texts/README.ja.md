# chinese-classical-texts（中国古籍）

> **言語** · [简体中文](README.md) · [English](README.en.md) · **日本語**

LLM Wiki 領域ユニット：raw（原文）→ wiki 維持 → フロントエンド（apps）。

## ディレクトリ

```
chinese-classical-texts/
  raw/              読取専用真相源
  wiki/             領域 index / topics / log
  apps/classical-novels/
  scripts/
  docs/             企画文書（en/ ja/ 中文）
```

## ドキュメント

| 文書 | 説明 |
|------|------|
| [機能総覧 (JA)](docs/ja/feature-overview.md) | **最初に読む** — 実装済み機能 |
| [技術方案 (JA)](docs/ja/technical-architecture.md) | アーキテクチャ・スタック |
| [文書目録 (JA)](docs/ja/README.md) | 全企画文書 |
| [2026 ロードマップ (JA)](../docs/ja/2026-knowledge-base-roadmap.md) | 五能力 · S0–S5 |
| [AGENTS.ja.md](apps/classical-novels/AGENTS.ja.md) | 維持規範 |

研究詳細の正本は [`docs/`](docs/) 中文文書。

## ワークフロー

`apps/classical-novels/AGENTS.md`：`/ingest` `/graph` `/query` `/lint` `/dream` `/guard`

参考：[Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
