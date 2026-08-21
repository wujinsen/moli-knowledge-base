import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  personHref,
  SHUIHU_OFFICE_ORDER,
  type ShuihuFateKind,
  type ShuihuXingIndex,
  type ShuihuXingPerson,
} from '../lib/shuihuXing';

interface Props {
  index: ShuihuXingIndex;
}

type Tab = 'tablet' | 'office' | 'ascent' | 'fate' | 'yishi';

const TABS: { id: Tab; label: string }[] = [
  { id: 'tablet', label: '石碣' },
  { id: 'office', label: '职司' },
  { id: 'ascent', label: '上山 × 座次' },
  { id: 'fate', label: '存殁' },
  { id: 'yishi', label: '遗事三十六' },
];

function syncUrl(tab: Tab, focus: string | null) {
  const url = new URL(window.location.href);
  if (tab === 'tablet') url.searchParams.delete('tab');
  else url.searchParams.set('tab', tab);
  if (focus) url.searchParams.set('focus', focus);
  else url.searchParams.delete('focus');
  window.history.replaceState({}, '', url.toString());
}

function PersonChip({
  p,
  focus,
  onFocus,
  extra,
}: {
  p: ShuihuXingPerson;
  focus: string | null;
  onFocus: (id: string) => void;
  extra?: string;
}) {
  const active = focus === p.id;
  return (
    <a
      href={personHref(p.id)}
      id={`xing-${p.id}`}
      onClick={(e) => {
        if (e.metaKey || e.ctrlKey) return;
        e.preventDefault();
        onFocus(p.id);
      }}
      className="chip chip-md"
      style={
        active
          ? {
              borderColor: 'color-mix(in srgb, var(--accent) 45%, transparent)',
              background: 'color-mix(in srgb, var(--accent) 12%, var(--paper-2))',
            }
          : undefined
      }
    >
      {p.seat != null && <span className="text-muted mr-1">{String(p.seat).padStart(2, '0')}</span>}
      {p.id}
      {p.star && <span className="text-muted ml-1">{p.star}</span>}
      {extra && <span className="text-muted ml-1">{extra}</span>}
    </a>
  );
}

export default function ShuihuXing({ index }: Props) {
  const [tab, setTab] = useState<Tab>('tablet');
  const [focus, setFocus] = useState<string | null>(null);
  const [fateKind, setFateKind] = useState<ShuihuFateKind | 'all'>('all');

  useEffect(() => {
    const u = new URL(window.location.href).searchParams;
    const t = u.get('tab') as Tab | null;
    if (t && TABS.some((x) => x.id === t)) setTab(t);
    const f = u.get('focus');
    if (f) setFocus(f);
  }, []);

  const onTab = useCallback(
    (next: Tab) => {
      setTab(next);
      syncUrl(next, focus);
    },
    [focus],
  );

  const onFocus = useCallback(
    (id: string) => {
      setFocus(id);
      syncUrl(tab, id);
      requestAnimationFrame(() => {
        document.getElementById(`xing-${id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    },
    [tab],
  );

  const byId = useMemo(() => new Map(index.people.map((p) => [p.id, p])), [index.people]);
  const tiangang = useMemo(
    () => index.people.filter((p) => p.seat != null && p.seat <= 36),
    [index.people],
  );
  const disha = useMemo(
    () => index.people.filter((p) => p.seat != null && p.seat > 36),
    [index.people],
  );
  const fate120 = useMemo(() => new Map(index.fate_120.map((x) => [x.id, x])), [index.fate_120]);

  const inversions = useMemo(() => {
    const rows = index.people.filter((p) => p.seat && p.first);
    const lateHigh = rows.filter((p) => p.first! >= 54 && p.seat! <= 16);
    const earlyLow = rows.filter((p) => p.first! <= 15 && p.seat! >= 80);
    return { lateHigh, earlyLow };
  }, [index.people]);

  const focused = focus ? byId.get(focus) : undefined;

  return (
    <div className="shuihu-xing">
      <div className="bestiary-tabs mb-5" role="tablist" aria-label="星宿层">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            className="bestiary-tab"
            aria-selected={tab === t.id}
            onClick={() => onTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {focused && (
        <p className="mb-4 text-sm">
          当前：
          <a href={personHref(focused.id)} className="hover:underline" style={{ color: 'var(--accent)' }}>
            {focused.id}
          </a>
          <span className="text-muted">
            {' '}
            · {focused.star} · 座次 {focused.seat} · {focused.office} · 第{focused.first}回登场 · {focused.fate}
          </span>
        </p>
      )}

      {tab === 'tablet' && (
        <div className="shuihu-xing-split">
          <section>
            <h2 className="brand mb-3 text-2xl" style={{ color: 'var(--primary)' }}>
              天罡三十六
            </h2>
            <div className="flex flex-wrap gap-2">
              {tiangang.map((p) => (
                <PersonChip key={p.id} p={p} focus={focus} onFocus={onFocus} extra={p.nick} />
              ))}
            </div>
          </section>
          <section>
            <h2 className="brand mb-3 text-2xl" style={{ color: 'var(--primary)' }}>
              地煞七十二
            </h2>
            <div className="flex flex-wrap gap-2">
              {disha.map((p) => (
                <PersonChip key={p.id} p={p} focus={focus} onFocus={onFocus} extra={p.nick} />
              ))}
            </div>
          </section>
        </div>
      )}

      {tab === 'office' && (
        <div className="space-y-6">
          {SHUIHU_OFFICE_ORDER.map((bucket) => {
            const groups = index.offices.filter((o) => o.bucket === bucket);
            const n = groups.reduce((s, g) => s + g.ids.length, 0);
            return (
              <section key={bucket}>
                <h2 className="brand mb-2 text-2xl" style={{ color: 'var(--primary)' }}>
                  {bucket}
                  <span className="ml-2 text-sm font-normal text-muted">{n} 人</span>
                </h2>
                {groups.map((g) => (
                  <div key={g.id} className="mb-3">
                    <p className="mb-1 text-sm text-muted">
                      {g.title}
                      {g.fill_note && <span> · {g.fill_note}</span>}
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {g.ids.map((id) => {
                        const p = byId.get(id);
                        if (!p) return null;
                        return <PersonChip key={id} p={p} focus={focus} onFocus={onFocus} extra={p.filled ? '补' : undefined} />;
                      })}
                    </div>
                  </div>
                ))}
              </section>
            );
          })}
        </div>
      )}

      {tab === 'ascent' && (
        <div>
          <p className="page-lead mb-4 max-w-2xl text-sm">
            登场回相对第71回石碣。来得晚坐得高、来得早垫底，都是叙事安排，不是星名预言。
          </p>
          <h3 className="mb-2 text-sm font-semibold">来晚位高</h3>
          <div className="mb-4 flex flex-wrap gap-2">
            {inversions.lateHigh.map((p) => (
              <PersonChip key={p.id} p={p} focus={focus} onFocus={onFocus} extra={`第${p.first}回`} />
            ))}
          </div>
          <h3 className="mb-2 text-sm font-semibold">来早位低</h3>
          <div className="mb-6 flex flex-wrap gap-2">
            {inversions.earlyLow.map((p) => (
              <PersonChip key={p.id} p={p} focus={focus} onFocus={onFocus} extra={`第${p.first}回`} />
            ))}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-muted">
                  <th className="py-1 pr-3">座次</th>
                  <th className="py-1 pr-3">人</th>
                  <th className="py-1 pr-3">星</th>
                  <th className="py-1 pr-3">登场</th>
                  <th className="py-1">职司</th>
                </tr>
              </thead>
              <tbody>
                {index.people.map((p) => (
                  <tr key={p.id} style={focus === p.id ? { background: 'color-mix(in srgb, var(--accent) 8%, transparent)' } : undefined}>
                    <td className="py-1 pr-3 tabular-nums">{p.seat ?? '—'}</td>
                    <td className="py-1 pr-3">
                      <a href={personHref(p.id)} className="hover:underline" style={{ color: 'var(--accent)' }} onClick={(e) => { e.preventDefault(); onFocus(p.id); }}>
                        {p.id}
                      </a>
                    </td>
                    <td className="py-1 pr-3">{p.star}</td>
                    <td className="py-1 pr-3">{p.first ? `第${p.first}回` : '—'}</td>
                    <td className="py-1">{p.office}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'fate' && (
        <div>
          <p className="page-lead mb-4 max-w-2xl text-sm">
            第119回表上「谨录存殁人数」。朝觐二十七人是当时见存，不是全书结局；宋江李逵药酒见第120回叠层。不把星名读成谶语。
          </p>
          <div className="mb-4 flex flex-wrap gap-2">
            <button type="button" className="chip" aria-pressed={fateKind === 'all'} onClick={() => setFateKind('all')}>
              全部 108
            </button>
            {index.fate_kinds.map((k) => (
              <button key={k} type="button" className="chip" aria-pressed={fateKind === k} onClick={() => setFateKind(k)}>
                {k} {index.people.filter((p) => p.fate === k).length}
              </button>
            ))}
          </div>
          {index.fate_kinds
            .filter((k) => fateKind === 'all' || fateKind === k)
            .map((k) => {
              const rows = index.people.filter((p) => p.fate === k);
              return (
                <section key={k} className="mb-5">
                  <h2 className="brand mb-2 text-2xl" style={{ color: 'var(--primary)' }}>
                    {k}
                    <span className="ml-2 text-sm font-normal text-muted">{rows.length}</span>
                  </h2>
                  <div className="flex flex-wrap gap-2">
                    {rows.map((p) => {
                      const after = fate120.get(p.id);
                      return (
                        <PersonChip
                          key={p.id}
                          p={p}
                          focus={focus}
                          onFocus={onFocus}
                          extra={after ? `后：${after.kind}` : p.fate_rank}
                        />
                      );
                    })}
                  </div>
                </section>
              );
            })}
        </div>
      )}

      {tab === 'yishi' && (
        <div>
          <p className="page-lead mb-4 max-w-2xl text-sm">
            《大宋宣和遗事》天书三十六。只链 raw，不进阅读器。三阮绰号、吴加亮 / 卢进义等与石碣不同，对照即可，不改正文。
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-muted">
                  <th className="py-1 pr-3">#</th>
                  <th className="py-1 pr-3">遗事</th>
                  <th className="py-1 pr-3">本库</th>
                  <th className="py-1">备注</th>
                </tr>
              </thead>
              <tbody>
                {index.yishi.map((row, i) => (
                  <tr key={row.name}>
                    <td className="py-1 pr-3 tabular-nums">{i + 1}</td>
                    <td className="py-1 pr-3">{row.name}</td>
                    <td className="py-1 pr-3">
                      {row.wiki ? (
                        <a href={personHref(row.wiki)} className="hover:underline" style={{ color: 'var(--accent)' }}>
                          {row.wiki}
                          {row.in_stone ? '' : '（未入石碣）'}
                        </a>
                      ) : (
                        <span className="text-muted">无页</span>
                      )}
                    </td>
                    <td className="py-1 text-muted">{row.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
