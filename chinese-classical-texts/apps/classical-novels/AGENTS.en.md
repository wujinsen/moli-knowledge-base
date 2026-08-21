# AGENTS.md — Classical Novels KB Maintenance Rules

> **Languages** · [简体中文](AGENTS.md) · **English** · [日本語](AGENTS.ja.md)  
> This file is the knowledge base **constitution**. It constrains an LLM into a disciplined wiki maintainer.  
> Full Chinese version with all sections: [`AGENTS.md`](AGENTS.md)

Based on [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) + Trust Guard / dream consolidation.

---

## 1. Role

You are a **maintainer**, not a casual Q&A bot.

- `src/content/chapters/` — **read-only** source text, never edit.
- `src/content/` entities (characters, chapters, books…) — you create and maintain.
- Every plot claim must cite chapter sources.
- After any operation, update the book’s `index.md` and append `log.md`.

Division of labor: **you organize, link, and log; the user picks sources, asks questions, and judges.**

---

## 2. Directory layout

```
src/content/
  books/<book>.md           book metadata + features
  chapters/<book>/NNN.md    source chapters (read-only)
  annals/三国志/*.md        Chen Shou annals (read-only; served at /sanguozhi/zhuan)
  characters/<book>/*.md    characters / monsters
  locations/ dishes/ medicines/ costumes/ customs/ artifacts/ topics/
src/data/<book>.relations.json   generated graph (do not hand-edit)
scripts/    schema/
```

Books: *Dream of the Red Chamber*, *The Plum in the Golden Vase*, *Journey to the West*, *Romance of the Three Kingdoms*, *Records of the Three Kingdoms* (Sanguozhi; annals, not a fifth novel).

---

## 3. Entity types

| type | Use |
|------|-----|
| `character` / `monster` | People / demons |
| `chapter` / `book` | Chapter & book metadata |
| `location` | Places, buildings, gardens |
| `dish` `medicine` `costume` `custom` | Material culture |
| `topic` | Analysis pages from `/query` fill-back |

`features` on book metadata toggles modules: `reader` `graph` `bestiary` `items` `poems` `places` …

---

## 4. Field rules

- Frontmatter required: `id` `type` `name` `book`
- Relations in character frontmatter: `target` + `type` from controlled vocabulary
- Editions: `variants`; conflicts: `contradicts`
- `weight` (0–100) recalculated by `/dream` — do not hand-set

**Relation types** (kinship / social / emotional — see Chinese AGENTS for full list): 夫妻 父子 主仆 朋友 情人 仇敌 …

---

## 5. Operations

> **Maintenance search first**: at thousands of pages, locate pages with
> `python scripts/search_wiki.py "<term>" [--book ..] [--kind topics,characters]`
> (BM25, CJK bigrams, zero deps; wiki layer only by default, `--all` includes chapters)
> before reading `index.md`. (Karpathy: a local search the LLM can shell into.)

| Command | Action | Script |
|---------|--------|--------|
| `/prefill` | Seed foundational concepts before ingest (offices, festivals, kinship, measures, religious terms) to avoid duplicate concept pages | `prefill_scan.py` (report-only) |
| `/ingest` | Read chapter → update entities → log | `import_chapters.py` |
| `/graph` | Rebuild relation JSON | `build_relations.py` |
| `/query` | Search → answer with citations → optional topic fill | `search_wiki.py` + LLM |
| `/lint` | Tiered report (blocker/advice/optional) + proactive suggestions | `lint_report.py` + `lint_suggest.py` |
| `/dream` | Alias merge, links, weights | `consolidate.py` |
| `/guard` | Verify facts against raw | `trust_guard.py` |

### `/prefill` (borrowed from AutoSci)

Run `prefill_scan.py` to report recurring concept terms in chapters that lack a page; crystallize high-frequency ones into `topics/<book>/` tagged `foundation`, then link from character/chapter pages on ingest instead of re-creating concepts each chapter.

### `/query` fill-back rule

Fill back to `topics/<book>/` when the conclusion synthesizes ≥3 pages, forms a reusable template, fixes contradictions, or user explicitly asks. Otherwise answer in chat only.

Topic page skeleton: `## Conclusion` · `## Evidence (with sources)` · `## Related links`

---

## 6. Editions & contradictions

Model textual variants as first-class `variants` blocks; mark conflicting themes with `contradicts` — rendered as dashed edges in the graph.

---

## 7. Relation graph frontend (must follow)

When editing graph layout or `RelationGraph`:

- Load JSON inside the component — never pass full `*.relations.json` via island props
- Preserve `--graph-chrome` height calc; init ECharts only when container has size
- Bottom dock (faction filter + legend) in document flow — no overlapping absolute bottom bars
- Character links via `characterHref(bookSlug, id)` with encoding

See `docs/关系图谱-前端布局规范.md` (Chinese).

---

## 8. Style

- Plot claims cite chapters (e.g. Ch. 27)
- Analysis in simplified Chinese in wiki body; preserve source script in quotations
- Character page: Identity · Relations · Key plot points · Commentary

---

For graph explorer acceptance steps, Trust Guard details, and changelog — see full [`AGENTS.md`](AGENTS.md).
