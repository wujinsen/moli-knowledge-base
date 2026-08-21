import { useMemo, useState } from 'react';
import { characterHref } from '../lib/sna';
import type { LieguoIndex, LieguoTier } from '../lib/fengshenLieguo';

interface Props {
  index: LieguoIndex;
}

export default function FengshenLieguo({ index }: Props) {
  const [q, setQ] = useState('');
  const [tier, setTier] = useState<LieguoTier | 'all'>('all');

  const rows = useMemo(() => {
    const needle = q.trim();
    return index.entries.filter((e) => {
      if (tier !== 'all' && e.tier !== tier) return false;
      if (!needle) return true;
      return [e.name, e.surname, e.rank, e.person, e.place, e.note, e.ocr].some((s) => s.includes(needle));
    });
  }, [index.entries, q, tier]);

  return (
    <div className="space-y-4">
      <p className="text-sm text-muted">
        正文自称共封 <strong style={{ color: 'var(--ink)' }}>{index.claim_count}</strong> 国；本表具名{' '}
        <strong style={{ color: 'var(--ink)' }}>{index.named_count}</strong> 条（详录 {index.groups[0]?.count} · 略记{' '}
        {index.groups[1]?.count}）。不凑 {index.claim_count}，不写成商周封建信史，不做朝歌 GIS。
      </p>

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="chip"
          style={tier === 'all' ? { borderColor: 'var(--accent)' } : undefined}
          onClick={() => setTier('all')}
        >
          全部 {index.named_count}
        </button>
        {index.groups.map((g) => (
          <button
            key={g.id}
            type="button"
            className="chip"
            style={tier === g.label ? { borderColor: 'var(--accent)' } : undefined}
            onClick={() => setTier(g.label)}
          >
            {g.label} {g.count}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="搜国号 / 姓 / 受封人 / 地"
          className="rounded border px-3 py-1.5 text-sm"
          style={{ borderColor: 'var(--line)', background: 'var(--paper-2)', minWidth: '12rem' }}
        />
        <span className="text-xs text-muted">本筛 {rows.length} 条</span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm" style={{ borderCollapse: 'collapse' }}>
          <thead>
            <tr className="text-left text-muted">
              <th className="py-2 pr-3">层</th>
              <th className="py-2 pr-3">国</th>
              <th className="py-2 pr-3">姓</th>
              <th className="py-2 pr-3">爵</th>
              <th className="py-2 pr-3">受封</th>
              <th className="py-2 pr-3">地</th>
              <th className="py-2">注</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((e) => (
              <tr key={e.id} style={{ borderTop: '1px solid var(--line)' }}>
                <td className="py-1.5 pr-3 whitespace-nowrap text-muted">{e.tier}</td>
                <td className="py-1.5 pr-3 whitespace-nowrap">
                  {e.name}
                  {e.parse === 'ocr' && <span className="ml-1 text-xs text-muted">切开存疑</span>}
                </td>
                <td className="py-1.5 pr-3 whitespace-nowrap">{e.surname || '—'}</td>
                <td className="py-1.5 pr-3 whitespace-nowrap">{e.rank || '—'}</td>
                <td className="py-1.5 pr-3">
                  {e.character ? (
                    <a className="hover:underline" style={{ color: 'var(--accent)' }} href={characterHref('fengshen', e.character)}>
                      {e.person || e.character}
                    </a>
                  ) : (
                    e.person || '—'
                  )}
                </td>
                <td className="py-1.5 pr-3">{e.place || '—'}</td>
                <td className="py-1.5 text-muted">
                  {e.note}
                  {e.ocr ? ` ${e.ocr}` : ''}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="text-xs text-muted space-y-1">
        <p>不进本表：</p>
        <ul className="list-disc pl-5">
          {index.excluded.map((x) => (
            <li key={x.name}>
              {x.name} — {x.reason}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
