# Technical Architecture · chinese-classical-texts

> **Languages** · [简体中文](../技术方案.md) · **English** · [日本語](../ja/technical-architecture.md)  
> Updated: 2026-06-14

Karpathy **LLM Wiki** + domain separation + Trust Guard / dream consolidation.

---

## 1. Three layers + domain isolation

```
[ raw ] ──ingest──▶ [ wiki ] ──build──▶ [ app ]
 read-only sources    LLM md pages       Astro static site
        ▲                  │   ▲
        └── guard ─────────┘   └── query / dream / lint
```

| Layer | Role | Maintainer |
|-------|------|------------|
| raw | Original texts, read-only | Human ingest |
| wiki | Characters, chapters, topics, relations | LLM (AGENTS.md) |
| app | Reader, graphs, search | Build output |

**Domain rule**: `chinese-classical-texts` is the classical-texts domain; future domains (insurance, education…) are sibling directories with separate raw/wiki/apps.

---

## 2. Repository layout

```
chinese-classical-texts/
  raw/                  daizhige / editions / scan / external
  wiki/                 domain index
  apps/
    classical-novels/   chapter fiction (live)
    classical-poetry/   planned
    classical-history/  planned
    classical-canon/    planned
    classical-encyclopedia/ planned
  scripts/
  docs/                 planning + daizhige-catalog (15,694 volumes)
```

---

## 3. Stack

| Layer | Choice | Notes |
|-------|--------|-------|
| Frontend | Astro 6 | Static-first content site |
| Content | Astro Collections + Zod | Build-time frontmatter validation |
| Islands | React 19 | Graphs, dashboards only |
| Graphs | ECharts 6 | Force-directed relation explorer |
| CSS | Tailwind CSS 4 | PostCSS mode |
| Language | TypeScript 6 | — |
| Data scripts | Python 3 + PyYAML | Ingest, relations, guard |
| VCS | Git | Auditable commits |

`package.json`: `"overrides": { "vite": "^7" }` for React island dev.

---

## 4. Data model: base + extensions

```
Classical base: title / author / dynasty / volume / edition / raw path
  ├─ + characters · chapters · relations → classical-novels
  ├─ + authors · works · genres          → classical-poetry
  ├─ + events · places · offices         → classical-history
  ├─ + texts · concepts · doctrines      → classical-canon
  └─ + entries · methods · catalogs      → classical-encyclopedia
```

Novel entities: `character` / `monster` / `chapter` / `book` / `topic` / `location` / `dish` / `medicine` / `costume` / `custom` / `artifact`.

- Relations use a **controlled vocabulary** (kinship / social / emotional).  
- Book `features` toggle modules: `reader` `graph` `bestiary` `items` `poems` `places` …  
- Editions: `variants` + `contradicts` rendered as dashed graph edges.

---

## 5. Search strategy

**Route A (shipped)**: Pagefind static index at build time — zero backend, Chinese `zh-cn` tokenization, filters by book and entity type.

Planned pitfalls & fixes:

| Issue | Fix |
|-------|-----|
| Classical embedding drift | Index wiki summaries, not raw alone |
| Variant chars | `normalize_text.py` on corpus copy only |
| Cross-edition names | `edition` + Pagefind filters |

---

## 6. Roadmap phases (summary)

| Phase | Focus |
|-------|-------|
| P1 | Reader enhancements, entity cards |
| P2 | Graphs, edition compare, 2D garden map |
| P3 | Scholarly retrieval, SNA |
| P4 | Teaching tools, audio optional |
| P5 | 2D/3D Grand View Garden + NPC dialogue |

Full detail: Chinese [`技术方案.md`](../技术方案.md), [`产品功能规划.md`](../产品功能规划.md).

---

## 7. Related docs

- [Feature overview](feature-overview.md)  
- [2026 roadmap](../../../docs/en/2026-knowledge-base-roadmap.md)  
- [AGENTS.en.md](../../apps/classical-novels/AGENTS.en.md)
