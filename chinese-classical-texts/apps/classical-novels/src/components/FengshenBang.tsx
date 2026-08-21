import { useMemo, useState } from 'react';
import { characterHref } from '../lib/sna';
import {
  bangDeptLabel,
  type BangIndex,
  type BangRole,
} from '../lib/fengshenBang';

interface Props {
  index: BangIndex;
}

export default function FengshenBang({ index }: Props) {
  const [q, setQ] = useState('');
  const [dept, setDept] = useState<string>('all');
  const [role, setRole] = useState<BangRole | 'all'>('all');

  const rows = useMemo(() => {
    const needle = q.trim();
    return index.entries.filter((e) => {
      if (e.role === '说明') {
        if (role !== 'all') return false;
        if (dept !== 'all' && e.dept !== dept) return false;
      } else {
        if (dept !== 'all' && e.dept !== dept) return false;
        if (role !== 'all' && e.role !== role) return false;
      }
      if (!needle) return true;
      return [e.name, e.name_raw, e.title, e.note, e.ocr].some((s) => s.includes(needle));
    });
  }, [index.entries, q, dept, role]);

  const namedRows = rows.filter((e) => e.role !== '说明');

  return (
    <div className="space-y-4">
      <p className="text-sm text-muted">
        正文自称封罢 <strong style={{ color: 'var(--ink)' }}>{index.claim_count}</strong> 位；本表具名{' '}
        <strong style={{ color: 'var(--ink)' }}>{index.named_count}</strong> 条（含第100回飞廉、恶来续封）。不凑
        {index.claim_count}，不写成商周祀典。
      </p>

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="chip"
          style={dept === 'all' ? { borderColor: 'var(--accent)' } : undefined}
          onClick={() => setDept('all')}
        >
          全部 {index.named_count}
        </button>
        {index.departments.map((d) => (
          <button
            key={d.id}
            type="button"
            className="chip"
            style={dept === d.id ? { borderColor: 'var(--accent)' } : undefined}
            onClick={() => setDept(d.id)}
          >
            {d.label} {d.count}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="搜封号 / 人名"
          className="rounded border px-3 py-1.5 text-sm"
          style={{ borderColor: 'var(--line)', background: 'var(--paper-2)', minWidth: '12rem' }}
        />
        {(['all', '正神', '部属'] as const).map((r) => (
          <button
            key={r}
            type="button"
            className="chip"
            style={role === r ? { borderColor: 'var(--primary)' } : undefined}
            onClick={() => setRole(r)}
          >
            {r === 'all' ? '正神+部属' : r}
          </button>
        ))}
        <span className="text-xs text-muted">本筛 {namedRows.length} 人</span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm" style={{ borderCollapse: 'collapse' }}>
          <thead>
            <tr className="text-left text-muted">
              <th className="py-2 pr-3">部</th>
              <th className="py-2 pr-3">封号</th>
              <th className="py-2 pr-3">人名</th>
              <th className="py-2 pr-3">回</th>
              <th className="py-2">注</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((e) => (
              <tr key={e.id} style={{ borderTop: '1px solid var(--line)' }}>
                <td className="py-1.5 pr-3 whitespace-nowrap">{bangDeptLabel(e.dept)}</td>
                <td className="py-1.5 pr-3">{e.title}</td>
                <td className="py-1.5 pr-3">
                  {e.character ? (
                    <a className="hover:underline" style={{ color: 'var(--accent)' }} href={characterHref('fengshen', e.character)}>
                      {e.name}
                    </a>
                  ) : (
                    e.name
                  )}
                  {e.parse === 'ocr' && <span className="ml-1 text-xs text-muted">切开存疑</span>}
                </td>
                <td className="py-1.5 pr-3 whitespace-nowrap">
                  <a className="hover:underline" style={{ color: 'var(--primary)' }} href={`/fengshen/read/${e.chapter}`}>
                    {e.chapter}
                  </a>
                </td>
                <td className="py-1.5 text-muted">
                  {e.note}
                  {e.ocr ? ` ${e.ocr}` : ''}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
