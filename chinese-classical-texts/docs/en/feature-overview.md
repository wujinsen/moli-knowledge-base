# Feature Overview

> **Languages** · [简体中文](../功能总览.md) · **English** · [日本語](../ja/feature-overview.md)  
> Updated: 2026-06-14 · Scope: `moli-knowledge-base` / `chinese-classical-texts`

One-page map of **what is shipped**, **what data exists**, **where docs live**, and **what comes next**.

---

## 1. Positioning

**moli-knowledge-base** is a multi-domain LLM Wiki workspace ([Karpathy pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)). Roadmap: [`2026-knowledge-base-roadmap.md`](../../../docs/en/2026-knowledge-base-roadmap.md).

Only shipped domain today: **chinese-classical-texts** — three-layer stack:

```
raw (read-only) → wiki (LLM-maintained) → apps (static site)
         ▲                    │
         └──── Trust Guard ───┘
```

---

## 2. Shipped features

### 2.1 `apps/classical-novels`

| Feature | Route / command | Status |
|---------|-----------------|--------|
| Book picker | `/` | ✅ |
| Book home | `/{slug}` (honglou / jinpingmei / xiyouji) | ✅ |
| Reader | `/{slug}/read/{chapter}` | ✅ 320 chapters |
| Character pages | `/{slug}/c/{id}` | ✅ |
| Relation graph | `/{slug}/graph` | ✅ immersive explorer |
| Bestiary | `/{slug}/bestiary` | ✅ Journey to the West |
| Pilgrimage GIS | `/{slug}/route` | ✅ mortal + mythic layers |
| Full-text search | `/search` | ✅ Pagefind zh-cn |
| Material hub | `/{slug}/items` | ✅ food / medicine / costume / custom / artifacts |
| Inference dashboards | `/{book}/food/inference` etc. | ✅ diet, medicine, litigation… |
| Spatial maps | `/{book}/map` · `/{book}/scene` | ✅ Grand View Garden topology + tourism |
| Edition compare | `/{book}/compare` | ✅ Zhiben vs Chenggao (Honglou) |

**Stack**: Astro 6 · React 19 · Tailwind 4 · ECharts 6 · TypeScript · `astro-pagefind`

```bash
npm run dev          # dev server
npm run build        # static build + Pagefind index
python scripts/build_relations.py  # graph JSON
python scripts/trust_guard.py      # citation guard
```

### 2.2 Text import (three novels)

| Book | Chapters | Edition | Raw source |
|------|----------|---------|------------|
| Dream of the Red Chamber | 120 | Chenggao | Daizhige fiction collection |
| The Plum in the Golden Vase | 100 | Cihua | Daizhige |
| Journey to the West | 100 | Shide Tang | `raw/editions/xiyouji/…` |

### 2.3 Content collections (Zod-validated)

| Collection | Description |
|------------|-------------|
| `books` | Book metadata + `features` flags |
| `chapters` | Chapter text + frontmatter |
| `characters` | Characters / monsters |
| `locations` | Places, buildings, gardens |
| `dishes` / `medicines` / `costumes` / `customs` / `artifacts` | Material entities |
| `topics` | Cross-cutting analysis pages |

Schemas: `apps/classical-novels/schema/`

### 2.4 Maintenance workflow (AGENTS.md)

| Command | Role | Script |
|---------|------|--------|
| `/ingest` | New chapter → wiki | `import_chapters.py` |
| `/graph` | Relations → JSON | `build_relations.py` |
| `/query` | Q&A → optional topic fill | LLM + human |
| `/lint` | Orphans, missing links | `lint_kb.py` |
| `/dream` | Consolidation | `consolidate.py` |
| `/guard` | Fact verification | `trust_guard.py` |

---

## 3. Planned (documented, not all built)

See Chinese originals for full research specs:

| Topic | Chinese doc |
|-------|---------------|
| Product roadmap (readers / scholars / teachers) | [`产品功能规划.md`](../产品功能规划.md) |
| Honglou four-dimensional graph | [`红楼梦-知识图谱架构.md`](../红楼梦-知识图谱架构.md) |
| Grand View Garden immersion | [`红楼梦-大观园沉浸体验.md`](../红楼梦-大观园沉浸体验.md) |
| Jin / Xi scholarly branches | [`金学分支与产品映射.md`](../金学分支与产品映射.md) · [`西游学分支与产品映射.md`](../西游学分支与产品映射.md) |

### Five future apps (Daizhige catalog)

| App | Family | Volumes | Status |
|-----|--------|---------|--------|
| `classical-novels` | Chapter fiction | ~686 | **Live** |
| `classical-poetry` | Poetry | ~2038 | Planned |
| `classical-history` | History | ~2043 | Planned |
| `classical-canon` | Philosophy | ~7877 | Planned |
| `classical-encyclopedia` | Reference | ~3050 | Planned |

---

## 4. Document index

Full catalog: [`docs/en/README.md`](README.md)

| Document | Content |
|----------|---------|
| [Technical architecture](technical-architecture.md) | Stack, data model |
| [2026 roadmap](../../../docs/en/2026-knowledge-base-roadmap.md) | Five capabilities |
| [AGENTS.en.md](../../apps/classical-novels/AGENTS.en.md) | Maintenance rules |

---

## 5. Classical-text retrieval rules

| Pitfall | Mitigation |
|---------|------------|
| Classical Chinese embedding drift | Use wiki `summary` as retrieval corpus |
| Variant characters / placeholders | Normalize copy only (`normalize_text.py`) |
| Cross-edition homonyms | `edition` + `variants` in schema |

Wiki **content pages** (characters, chapters, topics) stay in Chinese as the authoritative corpus.
