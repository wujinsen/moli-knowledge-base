# Classical Novels Knowledge Base (classical-novels)

> **Languages** · [简体中文](README.md) · **English** · [日本語](README.ja.md)

Karpathy **LLM Wiki**–style knowledge base and visualization site for classical Chinese novels.
One app serves three books: *Dream of the Red Chamber*, *The Plum in the Golden Vase*, *Journey to the West*.

- Maintenance rules: [`AGENTS.en.md`](AGENTS.en.md)
- Data schemas: [`schema/`](schema/)

## Architecture

```
chapters (read-only) → structured content (characters/…) → relations.json → Astro site
                              ↑ Trust Guard              ↑ /consolidate
```

| Layer | Path |
|-------|------|
| Source text (read-only) | `src/content/chapters/<book>/NNN.md` |
| Characters / monsters | `src/content/characters/<book>/*.md` |
| Book metadata | `src/content/books/<book>.md` |
| Relation graph (generated) | `src/data/<book>.relations.json` |
| Validation (Zod) | `src/content.config.ts` |

## Routes

- `/` — book picker
- `/<slug>` — book home + catalog
- `/<slug>/read/<chapter>` — reader
- `/<slug>/graph` — relation graph (ECharts, contradiction edges)
- `/<slug>/bestiary` — character / monster bestiary
- `/<slug>/c/<id>` — character detail

Slugs: 红楼梦=`honglou`, 金瓶梅=`jinpingmei`, 西游记=`xiyouji`.

## Quick start

```bash
npm install
pip install -r requirements.txt
python scripts/build_relations.py 西游记
npm run dev
```

## Maintenance scripts

| Command | Purpose |
|---------|---------|
| `python scripts/import_chapters.py <book>` | Import chapters from raw |
| `python scripts/build_relations.py [book]` | `/graph` — rebuild relations JSON |
| `python scripts/trust_guard.py [book]` | `/guard` — citation verification |
| `python scripts/lint_kb.py [book]` | `/lint` — audit report only |
| `python scripts/consolidate.py [book] [--write]` | `/dream` — weights, alias merge |

Daily loop: Ingest → Query → Lint → Dream. See [`AGENTS.en.md`](AGENTS.en.md).

### Studio (MVP)

```bash
npm run studio:api   # terminal A
npm run dev          # terminal B
```

- `/{slug}/studio` — entity workspace & batch jobs
- API: `../kb-orchestrator/`
