import { useEffect, useMemo, useState } from 'react';
import { searchDocs, type SearchDoc } from '../lib/wikiSearch';

interface Props {
  docs: SearchDoc[];
}

const BOOKS: { slug: string | null; label: string }[] = [
  { slug: null, label: '全部' },
  { slug: 'honglou', label: '红楼' },
  { slug: 'jinpingmei', label: '金瓶' },
  { slug: 'xiyouji', label: '西游' },
  { slug: 'sanguo', label: '演义' },
  { slug: 'sanguozhi', label: '三国志' },
];

export default function WikiSearch({ docs }: Props) {
  const [q, setQ] = useState('');
  const [slug, setSlug] = useState<string | null>(null);
  const [kind, setKind] = useState<string | null>(null);

  useEffect(() => {
    const u = new URL(window.location.href);
    const query = u.searchParams.get('q');
    const s = u.searchParams.get('book');
    const k = u.searchParams.get('kind');
    if (query) setQ(query);
    if (s && BOOKS.some((b) => b.slug === s)) setSlug(s);
    if (k) setKind(k);
  }, []);

  const kinds = useMemo(() => {
    const m = new Map<string, number>();
    for (const d of docs) m.set(d.kind, (m.get(d.kind) ?? 0) + 1);
    return [...m.entries()].sort((a, b) => b[1] - a[1]);
  }, [docs]);

  const hits = useMemo(() => searchDocs(docs, q, { slug, kind }), [docs, q, slug, kind]);

  useEffect(() => {
    const url = new URL(window.location.href);
    if (q.trim()) url.searchParams.set('q', q.trim());
    else url.searchParams.delete('q');
    if (slug) url.searchParams.set('book', slug);
    else url.searchParams.delete('book');
    if (kind) url.searchParams.set('kind', kind);
    else url.searchParams.delete('kind');
    window.history.replaceState({}, '', url.toString());
  }, [q, slug, kind]);

  return (
    <div className="wiki-search">
      <label className="relative block">
        <span className="sr-only">检索</span>
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          data-i18n-search
          placeholder="搜索人物 / 回目 / 主题…"
          autoFocus
          className="w-full rounded-xl border px-4 py-3 text-base outline-none"
          style={{
            borderColor: 'var(--line)',
            background: 'var(--paper)',
            color: 'var(--ink)',
          }}
        />
      </label>

      <div className="mt-3 flex flex-wrap gap-2">
        {BOOKS.map((b) => (
          <button
            key={b.label}
            type="button"
            className={`chip text-xs ${slug === b.slug ? 'ring-1 ring-[var(--accent)]' : ''}`}
            onClick={() => setSlug(b.slug)}
          >
            {b.label}
          </button>
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-2">
        <button
          type="button"
          className={`chip text-xs ${!kind ? 'ring-1 ring-[var(--accent)]' : ''}`}
          onClick={() => setKind(null)}
        >
          类型
        </button>
        {kinds.map(([k, n]) => (
          <button
            key={k}
            type="button"
            className={`chip text-xs ${kind === k ? 'ring-1 ring-[var(--accent)]' : ''}`}
            onClick={() => setKind(kind === k ? null : k)}
          >
            {k}（{n}）
          </button>
        ))}
      </div>

      {!q.trim() && (
        <p className="mt-6 text-sm text-muted">
          {docs.length} 条可检索：人物、回目、主题、地点、名物、事件、纪传、裴注、评曰。不依赖 pagefind 全量索引。
        </p>
      )}

      {q.trim() && hits.length === 0 && <p className="mt-6 text-sm text-muted">无匹配。</p>}

      {hits.length > 0 && (
        <ul className="mt-6 space-y-2">
          {hits.map((h) => (
            <li key={h.href}>
              <a
                href={h.href}
                className="block rounded-xl border px-3 py-2.5 hover:opacity-90"
                style={{ borderColor: 'var(--line)', background: 'var(--paper-2)' }}
              >
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
                  <span className="font-semibold" style={{ color: 'var(--primary)' }}>
                    {h.title}
                  </span>
                  <span className="chip chip-mini">{h.kind}</span>
                  <span className="chip chip-mini">{h.book}</span>
                </div>
                {h.summary && <p className="mt-1 text-xs leading-snug text-muted">{h.summary}</p>}
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
