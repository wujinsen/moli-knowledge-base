import { useCallback, useEffect, useMemo, useState } from 'react';
import type { ShuihuAscentPath, ShuihuChainIndex, ShuihuPathKind } from '../lib/shuihuChain';
import { shuihuPathByFocus } from '../lib/shuihuChain';

interface Props {
  index: ShuihuChainIndex;
  bookSlug: string;
}

const KIND_HINT: Record<ShuihuPathKind, string> = {
  官逼: '陷害、刺配、法场',
  失陷: '差事倾覆，不是同一套官逼',
  义从: '为义兄或结义而上山',
  计赚: '军师设计，不是自愿落草',
  聚义: '七星取纲，主动落草',
};

function scrollToFocus(focus: string) {
  const el = document.getElementById(`sh-path-${focus}`) ?? document.getElementById(focus);
  if (!el) return;
  document.querySelectorAll('[data-chain-focus="true"]').forEach((n) => {
    n.removeAttribute('data-chain-focus');
  });
  el.setAttribute('data-chain-focus', 'true');
  el.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function syncFocusUrl(focus: string | null) {
  const url = new URL(window.location.href);
  if (focus) url.searchParams.set('focus', focus);
  else url.searchParams.delete('focus');
  window.history.replaceState({}, '', url.toString());
}

const ARRIVE_MAX = 71;

export default function ShuihuChain({ index, bookSlug }: Props) {
  const [kind, setKind] = useState<ShuihuPathKind | 'all'>('all');
  const [focus, setFocus] = useState<string | null>(null);

  const filtered = useMemo(
    () => (kind === 'all' ? index.paths : index.paths.filter((p) => p.kind === kind)),
    [index.paths, kind],
  );

  const onFocus = useCallback((id: string) => {
    setFocus(id);
    syncFocusUrl(id);
    requestAnimationFrame(() => scrollToFocus(id));
  }, []);

  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get('focus');
    if (!q) return;
    const hit = shuihuPathByFocus(index, q);
    if (hit) {
      setFocus(hit.id);
      requestAnimationFrame(() => scrollToFocus(hit.id));
    }
  }, [index]);

  const kindCounts = useMemo(() => {
    const m = new Map<string, number>();
    for (const p of index.paths) m.set(p.kind, (m.get(p.kind) ?? 0) + 1);
    return m;
  }, [index.paths]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="chip"
          style={kind === 'all' ? { color: 'var(--accent)' } : undefined}
          onClick={() => setKind('all')}
        >
          全部 {index.paths.length}
        </button>
        {index.kinds.map((k) => (
          <button
            key={k}
            type="button"
            className="chip"
            title={KIND_HINT[k]}
            style={kind === k ? { color: 'var(--accent)' } : undefined}
            onClick={() => setKind(k)}
          >
            {k} {kindCounts.get(k) ?? 0}
          </button>
        ))}
      </div>

      <section>
        <h2 className="section-title mb-3 text-lg">上山回目</h2>
        <p className="mb-4 text-sm text-muted">
          横轴第 1–71 回（石碣前）。点落在「入梁山泊」那一回，二龙山 / 少华山写在路径里，不画成梁山。
        </p>
        <ArrivalChart paths={filtered} focus={focus} onFocus={onFocus} />
      </section>

      <section>
        <h2 className="section-title mb-4 text-lg">{index.paths.length} 条路径</h2>
        <div className="tribulation-timeline">
          {filtered.map((p, i) => (
            <PathCard
              key={p.id}
              path={p}
              idx={i}
              bookSlug={bookSlug}
              focused={focus === p.id}
              onFocus={onFocus}
            />
          ))}
        </div>
      </section>
    </div>
  );
}

function ArrivalChart({
  paths,
  focus,
  onFocus,
}: {
  paths: ShuihuAscentPath[];
  focus: string | null;
  onFocus: (id: string) => void;
}) {
  const W = 880;
  const rowH = 28;
  const padL = 88;
  const padR = 24;
  const padT = 12;
  const H = padT + paths.length * rowH + 28;
  const innerW = W - padL - padR;
  const xAt = (ch: number) => padL + (Math.min(ch, ARRIVE_MAX) / ARRIVE_MAX) * innerW;

  return (
    <div className="surface overflow-x-auto px-3 py-4 sm:px-5">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" style={{ minWidth: 640 }} role="img" aria-label="上山回目">
        {[1, 20, 40, 71].map((ch) => (
          <g key={ch}>
            <line x1={xAt(ch)} y1={padT} x2={xAt(ch)} y2={H - 22} stroke="var(--line)" strokeDasharray="3 4" />
            <text x={xAt(ch)} y={H - 6} textAnchor="middle" fontSize="11" fill="var(--muted)">
              第{ch}回
            </text>
          </g>
        ))}
        {paths.map((p, i) => {
          const y = padT + i * rowH + 14;
          const cx = xAt(p.arrive_chapter);
          const on = focus === p.id;
          return (
            <g
              key={p.id}
              style={{ cursor: 'pointer' }}
              onClick={() => onFocus(p.id)}
            >
              <text x={padL - 10} y={y + 4} textAnchor="end" fontSize="12" fill="var(--ink)" className="brand">
                {p.character}
              </text>
              <line x1={padL} y1={y} x2={cx} y2={y} stroke="var(--line)" />
              <circle
                cx={cx}
                cy={y}
                r={on ? 6 : 4.5}
                fill={on ? 'var(--accent)' : 'var(--primary)'}
                stroke="var(--bg)"
                strokeWidth="2"
              />
              <text x={cx + 10} y={y + 4} fontSize="10" fill="var(--muted)">
                {p.kind} · {p.arrive_chapter}回
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

function PathCard({
  path: p,
  idx,
  bookSlug,
  focused,
  onFocus,
}: {
  path: ShuihuAscentPath;
  idx: number;
  bookSlug: string;
  focused: boolean;
  onFocus: (id: string) => void;
}) {
  return (
    <article
      className="timeline-item surface cursor-pointer transition"
      id={p.id}
      data-chain-focus={focused ? 'true' : undefined}
      onClick={() => onFocus(p.id)}
      style={
        focused
          ? {
              outline: '2px solid color-mix(in srgb, var(--accent) 55%, transparent)',
              outlineOffset: '2px',
              background: 'color-mix(in srgb, var(--accent) 6%, var(--surface))',
            }
          : undefined
      }
    >
      <div className="timeline-marker">
        <span className="timeline-no">{idx + 1}</span>
      </div>
      <div className="timeline-body min-w-0 flex-1">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 className="brand text-xl" style={{ color: 'var(--primary)' }}>
            <a href={`/${bookSlug}/c/${encodeURIComponent(p.character)}`} className="hover:underline" onClick={(e) => e.stopPropagation()}>
              {p.character}
            </a>
          </h2>
          <span className="chip text-xs">{p.nickname}</span>
          <span className="chip text-xs">{p.kind}</span>
          {p.star && p.seat != null && (
            <span className="text-xs text-muted">
              {p.star} · 座次 {p.seat}
            </span>
          )}
          {!p.star && <span className="text-xs text-muted">未入石碣</span>}
        </div>
        <p className="mt-1 text-sm leading-snug text-muted">{p.summary}</p>
        <p className="mt-1 text-xs text-muted">
          入梁山约第{p.arrive_chapter}回 · {p.arrive_note}
        </p>
        <ol className="mt-3 space-y-1.5 text-sm">
          {p.nodes.map((n) => (
            <li key={`${n.chapter}-${n.title}`} className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
              <a
                href={`/${bookSlug}/read/${n.chapter}`}
                className="chip hover:opacity-80"
                onClick={(e) => e.stopPropagation()}
              >
                第{n.chapter}回
              </a>
              <span className="brand" style={{ color: 'var(--ink)' }}>
                {n.title}
              </span>
              <span className="text-muted">{n.note}</span>
              {n.event && (
                <a
                  href={`/${bookSlug}/e/${n.event}`}
                  className="chip hover:opacity-80"
                  style={{ color: 'var(--accent)' }}
                  onClick={(e) => e.stopPropagation()}
                >
                  大事记
                </a>
              )}
            </li>
          ))}
        </ol>
        <div className="mt-3 flex flex-wrap gap-2">
          {p.opponents?.map((name) => (
            <a
              key={name}
              href={`/${bookSlug}/c/${encodeURIComponent(name)}`}
              className="chip hover:opacity-80"
              onClick={(e) => e.stopPropagation()}
            >
              对手 · {name}
            </a>
          ))}
          {p.lifeline && (
            <a
              href={`/${bookSlug}/lifeline/${encodeURIComponent(p.character)}`}
              className="chip hover:opacity-80"
              style={{ color: 'var(--accent)' }}
              onClick={(e) => e.stopPropagation()}
            >
              命运曲线
            </a>
          )}
          <a
            href={`/${bookSlug}/bestiary`}
            className="chip hover:opacity-80"
            onClick={(e) => e.stopPropagation()}
          >
            图鉴座次筛
          </a>
        </div>
      </div>
    </article>
  );
}
