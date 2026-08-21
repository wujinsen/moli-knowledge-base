# 2026 Intelligent Knowledge Base Roadmap

> **Languages** · [简体中文](../2026智能知识库演进路线.md) · **English** · [日本語](../ja/2026-knowledge-base-roadmap.md)  
> Updated: 2026-06-14 · Scope: **moli-knowledge-base** workspace

How this project maps to 2026-era **dynamic cognitive hub** standards: what we have, what is missing, how to evolve.

Related: [Technical architecture](../../chinese-classical-texts/docs/en/technical-architecture.md) · [Feature overview](../../chinese-classical-texts/docs/en/feature-overview.md)

---

## 1. Paradigm shift

| Dimension | Traditional KB (pre-2023) | 2026 intelligent KB |
|-----------|----------------------------|---------------------|
| Interaction | Human finds knowledge | **Knowledge finds human** (context-aware) |
| Content | Static PDF/Wiki | **Omni-modal** (AV, 3D, code) |
| Depth | Reference only | **Agentic** — tools + deliverables |
| Value metric | Data volume | **Action types** executable |

Starting point: [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — LLM-maintained wiki, not a static CMS. Goal: add five capabilities without a rewrite.

---

## 2. Five core capabilities

1. **Agentic orchestration** — multi-agent task decomposition, tool/API calls  
2. **Self-healing Graph RAG** — vector + native graph, continuous entity injection, multi-hop reasoning  
3. **Omni-modal ingestion** — AV, spatial, code treated like text  
4. **Context-aware delivery** — atomic chunks, situational push, role-based views  
5. **Granular security & lineage** — entity ACL, 100% provenance anchors  

---

## 3. Current project status

| Capability | Shipped | Partial | Not yet | Notes (classical texts) |
|------------|---------|---------|---------|-------------------------|
| ① Agents | Six AGENTS commands | LLM wiki maintenance | Multi-agent orchestrator UI | Agents must obey Trust Guard; never edit raw |
| ② Graph RAG | `relations.json` + ECharts | Pagefind search | Neo4j hybrid RAG | Fact vs inference edges layered |
| ③ Omni-modal | scan raw reserved; garden maps | 320-chapter ingest | OCR, audio, commentary layers | Multi-edition collation needs raw |
| ④ Proactive delivery | Reader + search + graph routes | Chapter anchors | In-reader contextual push | Material topics as entry points |
| ⑤ Provenance | raw read-only; `source`/`edition`; Trust Guard | Topic citations | Paragraph highlight jump | Academic trust is priority |

**Summary**: Strongest on **⑤ provenance** and **① single-agent workflow**; **②** has schema + static graph but lacks dynamic graph DB; **③④** grow with maps and NPC dialogue.

---

## 4. Engineering mapping

### 4.1 Agents → six commands + orchestrator

| Agent role | Command | Action |
|------------|---------|--------|
| Archivist | `/ingest` | Read chapter → update entities → log |
| Graph builder | `/graph` | Rebuild relations JSON |
| Researcher | `/query` | Synthesize with citations → optional topic |
| QA | `/guard` | Verify facts against raw |
| Consolidator | `/dream` | Aliases, links, weights |
| Auditor | `/lint` | Orphans, gaps, conflicts |

**S1**: Lightweight orchestrator chaining ingest → graph → guard.  
**S2**: Persona agents (reader / scholar / teacher).  
**S3**: External tools (reports, Neo4j, dialogue API).

### 4.2 Graph RAG → markdown truth + graph replica

Principle: git-auditable `content/` + `raw/` is primary; graph DB is export/query replica.

| Stage | Capability |
|-------|------------|
| G0 (now) | frontmatter relations → JSON → ECharts ✅ |
| G1 | LLM proposes edges → guard → md |
| G2 | Pagefind + vectors + graph multi-hop |
| G3 | Neo4j optional; cross-entity paths |
| G4 | Auto-merge conflicts on ingest |

### 4.3–4.5 (summary)

- **Omni-modal**: Daizhige txt ✅; facsimile/OCR/commentary P2; 2D/3D garden P5  
- **Context delivery**: Push by reading context (Ch.27 → burial-of-flowers chain)  
- **Lineage**: Fact vs inference UI; paragraph anchors; edition lineage  

---

## 5. S-series phases (parallel to P/K/M)

| Phase | Theme | Focus |
|-------|-------|-------|
| **S0** | LLM Wiki base | Provenance, six commands — **now** |
| **S1** | Queryable graph | G0→G1, main NPC graph |
| **S2** | Hybrid retrieval | G2, in-reader context |
| **S3** | Agent orchestration | Orchestrator + persona agents |
| **S4** | Omni-modal | Commentary/scan, personalization |
| **S5** | Cognitive hub | G3–G4, 3D+NPC, tool calls |

---

## 6. Multi-domain reuse

```
moli-knowledge-base/
  docs/                    ← cross-domain standards (this doc)
  chinese-classical-texts/ ← domain 1
  <future-domain>/         ← domain 2+ with own raw/wiki/apps
```

Shared: orchestrator pattern, Trust Guard model, graph export, Pagefind UI.  
Domain-specific: entity types, relation vocab, normalization, ACL policies.

---

## 7. Deliberately not doing (for now)

1. Neo4j **replacing** markdown truth layer  
2. Edition-compare UI without commentary raw  
3. CRM/IDE plugins before in-reader context push  
4. Agents writing or merging raw sources  
5. Skipping Guard for ingest speed  

---

Chinese authoritative version: [`2026智能知识库演进路线.md`](../2026智能知识库演进路线.md)
