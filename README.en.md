# moli-knowledge-base

> **Languages** · [简体中文](README.md) · **English** · [日本語](README.ja.md)

**Multi-domain LLM Wiki workspace** — structured knowledge bases and static sites that turn classical Chinese novels into searchable, traceable, evolving digital corpora.

**Live demo**: [https://chinese-classical-texts.wu-jinsen.com/](https://chinese-classical-texts.wu-jinsen.com/)

Built on the [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern: read-only source texts, LLM-maintained wiki entities and relations, build-time validation, static deployment.

![Home · Three classic novels](README_PIC/9bed3ed4-259a-428d-879e-8f27c059a2ab.png)

---

## Overview

`moli-knowledge-base` is a long-horizon intelligent knowledge-base monorepo. The first shipped domain is **chinese-classical-texts**, covering *Dream of the Red Chamber*, *The Plum in the Golden Vase*, and *Journey to the West*.

| Capability | Description |
|------------|-------------|
| **Source separation** | `raw/` and `chapters/` are read-only; structured claims live in `src/content/` with citations |
| **Trust Guard** | Scripts verify character appearances, plot anchors, and relation edges to reduce LLM hallucination |
| **Relation graphs** | Character/social/emotional edges in `*.relations.json`, explored with ECharts |
| **Material encyclopedia** | Food, medicine, costume, custom, artifacts + cross-cutting topics + inference dashboards |
| **Edition modeling** | `variants` / `contradicts` for Zhiben vs Chenggao and other textual differences |
| **Static deploy** | Astro 6 static build, Pagefind full-text search, no backend required |

Roadmap: [`docs/en/2026-knowledge-base-roadmap.md`](docs/en/2026-knowledge-base-roadmap.md) (Agent · Graph RAG · omni-modal · proactive delivery · provenance).

---

## Screenshots

### Book hub (*Dream of the Red Chamber*)

Each novel has its own landing page aggregating reading, graphs, maps, material topics, poetry, and edition compare.

![Dream of the Red Chamber · module hub](README_PIC/de1dc0d9-9099-46ef-babd-9ef263c7009e.png)

### Spatial map · schematic topology

36 garden nodes, 58 adjacency edges; filter by chapter or tour scenarios (Jia Zheng’s inspection, Granny Liu); Chapter 17 route highlighted.

![Spatial map · topology](README_PIC/b98dfa23-4413-4f3f-b73e-a05118657674.png)

### Spatial map · digital tourism

Isometric Grand View Garden with in/out-garden labels, plaque sidebar, and tour-line switching.

![Grand View Garden · digital tourism](README_PIC/fb58e4e4-599a-4966-8ddb-864e52878271.png)

### Character relation graph

247 nodes, 2299 edges; faction filters, relation legend, search highlight; dashed edges = inference or edition conflict.

![Character relation explorer](README_PIC/4eb522d5-27af-43b9-be53-57fdfc66f91a.png)

### Poetry & imagery · intertext network

70 imagery entities, 402 intertext edges; circles vs diamonds for mortal vs mythic layers.

![Poetry imagery intertext graph](README_PIC/7016d4ba-a9f7-452f-8336-6682cd9d599d.png)

### Material encyclopedia · dietary inference

143 food entities across 120 chapters; luxury and coarse–rich dual-axis curves with chapter drill-down.

![Dietary inference dashboard](README_PIC/d377d893-f5a0-4716-adf0-7dd590ff048a.png)

---

## Features

Site root: `chinese-classical-texts/apps/classical-novels`

| Module | Route | Notes |
|--------|-------|-------|
| Home / catalog | `/` · `/{book}` | `honglou` · `jinpingmei` · `xiyouji` |
| Reader | `/{book}/read/{chapter}` | 320 chapters, keyboard navigation |
| Characters / bestiary | `/{book}/c/{id}` · `/{book}/bestiary` | Character pages; monster bestiary (XYJ) |
| Relation graph | `/{book}/graph` | Faction filter, adjacency highlight |
| Material hub | `/{book}/items` | Food / medicine / costume / custom / artifacts |
| Inference | `/{book}/food/inference` etc. | Sociological inference dashboards |
| Spatial maps | `/{book}/map` · `/{book}/scene` | Topology + isometric tourism |
| Grand View Garden 3D | `/honglou/scene3d` | WebGL 2 walk through 36 locations, with an accessible study at Xiaoxiang Lodge and chapter links for Daiyu and Baoyu |
| Search | `/search` | Pagefind Chinese index |

**Stack**: Astro 6 · React 19 · Tailwind CSS 4 · ECharts 6 · TypeScript · Python

---

## Quick start

### Try online

Visit the **[live demo](https://chinese-classical-texts.wu-jinsen.com/)** — no local setup required.

| Entry | Link |
|-------|------|
| Home | [chinese-classical-texts.wu-jinsen.com](https://chinese-classical-texts.wu-jinsen.com/) |
| *Dream of the Red Chamber* | [/honglou](https://chinese-classical-texts.wu-jinsen.com/honglou) |
| *The Plum in the Golden Vase* | [/jinpingmei](https://chinese-classical-texts.wu-jinsen.com/jinpingmei) |
| *Journey to the West* | [/xiyouji](https://chinese-classical-texts.wu-jinsen.com/xiyouji) |

### Local development

Requirements: Node.js 22.12+ (Astro 6), Python 3.10+, Git

```bash
cd chinese-classical-texts/apps/classical-novels
npm install
pip install -r requirements.txt   # optional, for maintenance scripts
npm run dev:clean                 # recommended
```

Open `http://localhost:4321` (typical).

```bash
npm run build && npm run preview
```

Maintenance: see [`AGENTS.en.md`](chinese-classical-texts/apps/classical-novels/AGENTS.en.md).

---

## Repository layout

```
moli-knowledge-base/
├── README.md · README.en.md · README.ja.md
├── README_PIC/
├── LICENSE
├── docs/                    # workspace docs (en/ ja/ zh)
└── chinese-classical-texts/
    ├── raw/                 # read-only sources
    ├── docs/                # domain planning (en/ ja/ zh)
    └── apps/classical-novels/
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [Feature overview (EN)](chinese-classical-texts/docs/en/feature-overview.md) | Shipped features and data scale |
| [2026 roadmap (EN)](docs/en/2026-knowledge-base-roadmap.md) | Five capabilities · S0–S5 |
| [AGENTS.en.md](chinese-classical-texts/apps/classical-novels/AGENTS.en.md) | Wiki maintenance constitution |
| [classical-novels README (EN)](chinese-classical-texts/apps/classical-novels/README.en.md) | App architecture |
| [Full doc catalog (EN)](chinese-classical-texts/docs/en/README.md) | All planning documents |

Wiki **content** (characters, chapters, topics) remains in Chinese as primary source material.

---

## License

Code, site, structured wiki data, and documentation: [MIT License](LICENSE).

Classical source texts are public-domain literature; edition-specific punctuation and chapter division follow each source. Structured annotations must cite chapter sources.

```
MIT License · Copyright (c) 2026 wujinsen
```
