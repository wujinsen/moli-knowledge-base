/** CJK 二元组检索（与 scripts/search_wiki.py 同哲学，零依赖） */

export interface SearchDoc {
  href: string;
  title: string;
  kind: string;
  book: string;
  slug: string;
  summary: string;
  extra: string;
}

const ASCII = /[a-zA-Z0-9]+/g;
const CJK = /[\u4e00-\u9fff]/g;

export function tokenize(text: string): string[] {
  const s = text.toLowerCase();
  const tokens: string[] = [];
  const ascii = s.match(ASCII);
  if (ascii) tokens.push(...ascii);
  const cjk = s.match(CJK) ?? [];
  if (cjk.length === 1) tokens.push(cjk[0]);
  for (let i = 0; i < cjk.length - 1; i += 1) tokens.push(cjk[i] + cjk[i + 1]);
  return tokens;
}

function haystack(doc: SearchDoc): string {
  return `${doc.title}\n${doc.extra}\n${doc.summary}`;
}

export function scoreDoc(query: string, doc: SearchDoc): number {
  const q = query.trim();
  if (!q) return 0;
  const text = haystack(doc);
  if (doc.title.includes(q)) return 1000 + Math.min(doc.title.length, 80);
  if (text.includes(q)) return 400;
  const qTokens = tokenize(q);
  if (qTokens.length === 0) return 0;
  const titleTok = new Set(tokenize(doc.title));
  const allTok = new Set(tokenize(text));
  let s = 0;
  for (const t of qTokens) {
    if (titleTok.has(t)) s += 12;
    else if (allTok.has(t)) s += 3;
  }
  return s;
}

export function searchDocs(
  docs: SearchDoc[],
  query: string,
  opts?: { slug?: string | null; kind?: string | null; limit?: number },
): SearchDoc[] {
  const slug = opts?.slug ?? null;
  const kind = opts?.kind ?? null;
  const limit = opts?.limit ?? 40;
  const q = query.trim();
  if (!q) return [];
  const ranked: { doc: SearchDoc; score: number }[] = [];
  for (const doc of docs) {
    if (slug && doc.slug !== slug) continue;
    if (kind && doc.kind !== kind) continue;
    const score = scoreDoc(q, doc);
    if (score <= 0) continue;
    ranked.push({ doc, score });
  }
  ranked.sort((a, b) => b.score - a.score || a.doc.title.localeCompare(b.doc.title, 'zh'));
  return ranked.slice(0, limit).map((x) => x.doc);
}
