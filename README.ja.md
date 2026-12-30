# moli-knowledge-base

> **言語** · [简体中文](README.md) · [English](README.en.md) · **日本語**

**多領域 LLM Wiki ワークスペース** — 構造化ナレッジベースと静的サイトで、中国古典小説を検索可能・溯源可能・進化可能なデジタル文献へ。

**オンラインデモ**：[https://chinese-classical-texts.wu-jinsen.com/](https://chinese-classical-texts.wu-jinsen.com/)

[Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) パターン：原文は読み取り専用、LLM が wiki エンティティと関係を維持、ビルド時検証、静的配信。

![選書ホーム · 三大奇書](README_PIC/9bed3ed4-259a-428d-879e-8f27c059a2ab.png)

---

## プロジェクト概要

`moli-knowledge-base` は長期運用を想定した intelligent KB monorepo です。現在の実装領域は **chinese-classical-texts（中国古籍）** で、《紅楼夢》《金瓶梅》《西遊記》の三大章回小説を扱います。

| 能力 | 説明 |
|------|------|
| **真相源分離** | `raw/` と `chapters/` は読み取り専用。構造化結論は `src/content/` に出典付きで保存 |
| **Trust Guard** | 人物登場・情节アンカー・関係辺を検証し LLM 幻覚を抑制 |
| **関係グラフ** | `*.relations.json` + ECharts による没入型探索 |
| **名物百科** | 飲食・医薬・服饰・民俗・法宝 + 横断テーマ + 推演 dashboard |
| **版本モデル** | 脂評本/程高本などの `variants` / `contradicts` |
| **静的デプロイ** | Astro 6 + Pagefind 全文検索、バックエンド不要 |

ロードマップ：[`docs/ja/2026-knowledge-base-roadmap.md`](docs/ja/2026-knowledge-base-roadmap.md)

---

## 画面プレビュー

### 単書モジュール総覧（紅楼夢）

![紅楼夢 · 探索モジュール](README_PIC/de1dc0d9-9099-46ef-babd-9ef263c7009e.png)

### 空間地図 · 示意トポロジ

36 ノード・58 辺。章・賈政遊園/劉姥姥ガイドで絞り込み、第17回遊線をハイライト。

![空間地図 · トポロジ](README_PIC/b98dfa23-4413-4f3f-b73e-a05118657674.png)

### 空間地図 · デジタル文旅

大観園等角ビュー、匾聯サイドバー、遊線切替。

![大観園 · デジタル文旅](README_PIC/fb58e4e4-599a-4966-8ddb-864e52878271.png)

### 人物関係グラフ

247 ノード・2299 辺。圈层フィルタ、関係凡例、検索ハイライト。

![人物関係エクスプローラ](README_PIC/4eb522d5-27af-43b9-be53-57fdfc66f91a.png)

### 詩詞意象 · 互文ネットワーク

70 意象エンティティ・402 互文辺。

![詩詞意象互文図](README_PIC/7016d4ba-a9f7-452f-8336-6682cd9d599d.png)

### 名物百科 · 膳食推演

143 飲食エンティティを120回に展開。

![膳食推演パネル](README_PIC/d377d893-f5a0-4716-adf0-7dd590ff048a.png)

---

## 機能一覧

`chinese-classical-texts/apps/classical-novels`

| モジュール | ルート | 説明 |
|------------|--------|------|
| 選書/目録 | `/` · `/{book}` | honglou / jinpingmei / xiyouji |
| リーダー | `/{book}/read/{chapter}` | 320回、キーボード操作 |
| 人物/図鑑 | `/{book}/c/{id}` · `/{book}/bestiary` | 人物ページ、妖怪図鑑 |
| 関係グラフ | `/{book}/graph` | 陣営フィルタ、隣接ハイライト |
| 名物百科 | `/{book}/items` | 飲食/医薬/服饰/民俗/法宝 |
| 推演 | `/{book}/food/inference` 等 | 社会学推演 dashboard |
| 空間地図 | `/{book}/map` · `/{book}/scene` | トポロジ + 等角漫游 |
| 大観園 3D 散策 | `/honglou/scene3d` | WebGL 2 で園内 36 か所を巡り、瀟湘館の書斎に入って黛玉や宝玉の台詞から原文を参照 |
| 全文検索 | `/search` | Pagefind 中文索引 |

**技術スタック**：Astro 6 · React 19 · Tailwind CSS 4 · ECharts 6 · TypeScript · Python

---

## クイックスタート

### オンライン体験

**[デモサイト](https://chinese-classical-texts.wu-jinsen.com/)** へ — インストール不要。

| 入口 | リンク |
|------|--------|
| ホーム | [chinese-classical-texts.wu-jinsen.com](https://chinese-classical-texts.wu-jinsen.com/) |
| 紅楼夢 | [/honglou](https://chinese-classical-texts.wu-jinsen.com/honglou) |
| 金瓶梅 | [/jinpingmei](https://chinese-classical-texts.wu-jinsen.com/jinpingmei) |
| 西遊記 | [/xiyouji](https://chinese-classical-texts.wu-jinsen.com/xiyouji) |

### ローカル開発

Node.js 22.12+（Astro 6）· Python 3.10+ · Git

```bash
cd chinese-classical-texts/apps/classical-novels
npm install
npm run dev:clean
```

メンテナンス規範：[`AGENTS.ja.md`](chinese-classical-texts/apps/classical-novels/AGENTS.ja.md)

---

## ドキュメント

| 文書 | 説明 |
|------|------|
| [機能総覧 (JA)](chinese-classical-texts/docs/ja/feature-overview.md) | 実装済み機能 |
| [2026 ロードマップ (JA)](docs/ja/2026-knowledge-base-roadmap.md) | 五能力 · S0–S5 |
| [AGENTS.ja.md](chinese-classical-texts/apps/classical-novels/AGENTS.ja.md) | 維持規範 |
| [文書目録 (JA)](chinese-classical-texts/docs/ja/README.md) | 全企画文書 |

wiki **コンテンツ**（人物・回目・テーマ）は中文を正本とします。

---

## License

コード・サイト・構造化 wiki データ・文書：[MIT License](LICENSE)

古典原著は公有域。構造化注釈は回目出典必須。

```
MIT License · Copyright (c) 2026 wujinsen
```
