# chinese-classical-texts (Classical Chinese Texts)

> **Languages** · [简体中文](README.md) · **English** · [日本語](README.ja.md)

LLM Wiki domain unit: raw sources → wiki maintenance → frontend apps.

## Layout

```
chinese-classical-texts/
  raw/              Read-only truth sources (never reordered)
    daizhige/       Daizhige v20 (10 collections)
    editions/       Curated editions (LaTeX, facsimile)
    scan/           Scan images
    external/       Other sources
  wiki/             Domain index (index / topics / log)
  apps/
    classical-novels/   Chapter-fiction frontend + schemas
  scripts/          Raw ingest & validation
  docs/             Planning docs (en/ ja/ zh)
    daizhige-catalog/   15,694 volume index
```

## Documentation

| Document | Description |
|----------|-------------|
| [Feature overview (EN)](docs/en/feature-overview.md) | **Start here** — shipped + planned features |
| [Technical architecture (EN)](docs/en/technical-architecture.md) | Stack, data model, roadmap |
| [Full catalog (EN)](docs/en/README.md) | All planning documents |
| [2026 roadmap (EN)](../docs/en/2026-knowledge-base-roadmap.md) | Five capabilities · S0–S5 |
| [AGENTS.en.md](apps/classical-novels/AGENTS.en.md) | Maintenance constitution |

Chinese originals remain in [`docs/`](docs/) — authoritative for research detail.

## Workflow

See `apps/classical-novels/AGENTS.md`: `/ingest` `/graph` `/query` `/lint` `/dream` `/guard`.

Reference: [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
