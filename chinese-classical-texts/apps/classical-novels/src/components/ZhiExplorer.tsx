import { useCallback, useEffect, useMemo, useState } from 'react';
import { characterHref } from '../lib/sna';
import {
  LAYER_COLOR,
  LAYER_DESC,
  MORAL_COLOR,
  MORAL_DESC,
  OUTCOME_COLOR,
  type ZhiData,
  type ZhiRow,
} from '../lib/zhiIndex';

interface Props {
  data: ZhiData;
  bookSlug: string;
}

type FilterKey = 'phase' | 'layer' | 'moral' | 'outcome' | 'kind';

function syncUrl(f: Record<FilterKey, string | null>, focus: string | null) {
  const url = new URL(window.location.href);
  (['phase', 'layer', 'moral', 'outcome', 'kind'] as FilterKey[]).forEach((k) => {
    if (f[k]) url.searchParams.set(k, f[k]!);
    else url.searchParams.delete(k);
  });
  if (focus) url.searchParams.set('focus', focus);
  else url.searchParams.delete('focus');
  window.history.replaceState({}, '', url.toString());
}

function StatBar({
  title,
  counts,
  colors,
  titles,
  active,
  onToggle,
}: {
  title: string;
  counts: Record<string, number>;
  colors: Record<string, string>;
  titles?: Record<string, string>;
  active: string | null;
  onToggle: (k: string) => void;
}) {
  const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  const max = entries[0]?.[1] ?? 1;
  return (
    <section>
      <h3 className="section-title mb-2 text-sm">{title}</h3>
      <div className="space-y-1.5">
        {entries.map(([k, n]) => (
          <button
            key={k}
            type="button"
            title={titles?.[k]}
            onClick={() => onToggle(k)}
            className={`flex w-full items-center gap-2 rounded-lg px-2 py-1 text-left transition hover:bg-white/5 ${
              active === k ? 'ring-1 ring-[var(--accent)]' : ''
            }`}
          >
            <span className="w-16 shrink-0 text-xs font-semibold" style={{ color: colors[k] ?? 'var(--ink)' }}>
              {k}
            </span>
            <span className="h-3 flex-1 overflow-hidden rounded-full" style={{ background: 'var(--paper-2)' }}>
              <span
                className="block h-full rounded-full"
                style={{ width: `${(n / max) * 100}%`, background: colors[k] ?? 'var(--accent)' }}
              />
            </span>
            <span className="w-8 shrink-0 text-right text-xs text-muted">{n}</span>
          </button>
        ))}
      </div>
    </section>
  );
}

export default function ZhiExplorer({ data, bookSlug }: Props) {
  const [phase, setPhase] = useState<string | null>(null);
  const [layer, setLayer] = useState<string | null>(null);
  const [moral, setMoral] = useState<string | null>(null);
  const [outcome, setOutcome] = useState<string | null>(null);
  const [kind, setKind] = useState<string | null>(null);
  const [focus, setFocus] = useState<string | null>(null);

  useEffect(() => {
    const u = new URL(window.location.href).searchParams;
    const p = u.get('phase');
    const l = u.get('layer');
    const m = u.get('moral');
    const o = u.get('outcome');
    const k = u.get('kind');
    const f = u.get('focus');
    if (p && data.phases.some((x) => x.key === p)) setPhase(p);
    if (l) setLayer(l);
    if (m) setMoral(m);
    if (o) setOutcome(o);
    if (k) setKind(k);
    if (f) setFocus(f);
  }, [data.phases]);

  const apply = useCallback(
    (next: Partial<Record<FilterKey, string | null>> & { focus?: string | null }) => {
      const f = {
        phase: next.phase !== undefined ? next.phase : phase,
        layer: next.layer !== undefined ? next.layer : layer,
        moral: next.moral !== undefined ? next.moral : moral,
        outcome: next.outcome !== undefined ? next.outcome : outcome,
        kind: next.kind !== undefined ? next.kind : kind,
      };
      const foc = next.focus !== undefined ? next.focus : focus;
      setPhase(f.phase);
      setLayer(f.layer);
      setMoral(f.moral);
      setOutcome(f.outcome);
      setKind(f.kind);
      setFocus(foc);
      syncUrl(f, foc);
    },
    [phase, layer, moral, outcome, kind, focus],
  );

  const known = useMemo(() => new Set(data.knownChars), [data.knownChars]);

  const rows: ZhiRow[] = useMemo(
    () =>
      data.rows.filter((r) => {
        if (phase && r.phase !== phase) return false;
        if (layer && r.layer !== layer) return false;
        if (moral && r.moral !== moral) return false;
        if (outcome && r.outcome !== outcome) return false;
        if (kind && r.kind !== kind) return false;
        return true;
      }),
    [data.rows, phase, layer, moral, outcome, kind],
  );

  useEffect(() => {
    if (!focus) return;
    const el = document.getElementById(`zhi-${focus}`);
    el?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }, [focus, rows]);

  const kindEntries = Object.entries(data.stats.by_kind).sort((a, b) => b[1] - a[1]);

  return (
    <div className="zhi-explorer">
      <p className="mb-4 text-xs leading-relaxed text-muted">
        沈伯俊：篇幅以战争为主，却斗智优于斗力。符合统一与民生的才是智，害民权术是阴谋。点条形可筛选；空城、草船、借东风标「演」，不写成信史。
      </p>

      <div className="mb-6 grid gap-5 sm:grid-cols-3">
        <StatBar
          title="成败"
          counts={data.stats.by_outcome}
          colors={OUTCOME_COLOR}
          active={outcome}
          onToggle={(k) => apply({ outcome: outcome === k ? null : k })}
        />
        <StatBar
          title="史 / 演"
          counts={data.stats.by_layer}
          colors={LAYER_COLOR}
          titles={LAYER_DESC}
          active={layer}
          onToggle={(k) => apply({ layer: layer === k ? null : k })}
        />
        <StatBar
          title="道制约术"
          counts={data.stats.by_moral}
          colors={MORAL_COLOR}
          titles={MORAL_DESC}
          active={moral}
          onToggle={(k) => apply({ moral: moral === k ? null : k })}
        />
      </div>

      {data.stats.by_planner.length > 0 && (
        <section className="mb-6 rounded-xl border p-3" style={{ borderColor: 'var(--line)', background: 'var(--paper-2)' }}>
          <h4 className="mb-2 text-xs font-semibold text-muted">献计者</h4>
          <ul className="flex flex-wrap gap-x-4 gap-y-1">
            {data.stats.by_planner.map(([name, n]) => (
              <li key={name} className="text-xs" style={{ color: 'var(--ink)' }}>
                {known.has(name.split('、')[0]) ? (
                  <a href={characterHref(bookSlug, name.split('、')[0])} className="hover:underline" style={{ color: 'var(--accent)' }}>
                    {name}
                  </a>
                ) : (
                  name
                )}
                <span className="text-muted"> · {n}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <div className="mb-3 flex flex-wrap items-center gap-2">
        <button
          type="button"
          className={`chip text-xs ${!phase ? 'ring-1 ring-[var(--accent)]' : ''}`}
          onClick={() => apply({ phase: null })}
        >
          全程（{data.total}）
        </button>
        {data.phases.map((p) => (
          <button
            key={p.key}
            type="button"
            className={`chip text-xs ${phase === p.key ? 'ring-1 ring-[var(--accent)]' : ''}`}
            onClick={() => apply({ phase: phase === p.key ? null : p.key })}
          >
            {p.label}（{p.count}）
          </button>
        ))}
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        {kindEntries.map(([k, n]) => (
          <button
            key={k}
            type="button"
            className={`chip text-xs ${kind === k ? 'ring-1 ring-[var(--accent)]' : ''}`}
            onClick={() => apply({ kind: kind === k ? null : k })}
          >
            {k}（{n}）
          </button>
        ))}
      </div>

      <div className="text-xs text-muted">共 {rows.length} 计</div>
      <ul className="mt-2 space-y-2">
        {rows.map((r) => (
          <li
            key={r.id}
            id={`zhi-${r.id}`}
            className="rounded-xl border px-3 py-2.5"
            style={{
              borderColor: focus === r.id ? 'var(--accent)' : 'var(--line)',
              background: 'var(--paper-2)',
            }}
          >
            <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
              <a href={`/${bookSlug}/e/${r.id}`} className="font-bold hover:underline" style={{ color: 'var(--primary)' }}>
                {r.title}
              </a>
              {r.chapters[0] != null && (
                <a href={`/${bookSlug}/read/${r.chapters[0]}`} className="chip chip-mini hover:opacity-80">
                  第{r.chapters[0]}回
                </a>
              )}
              <span className="chip chip-mini" style={{ color: OUTCOME_COLOR[r.outcome] }}>
                {r.outcome}
              </span>
              <span className="chip chip-mini" style={{ color: LAYER_COLOR[r.layer] }} title={LAYER_DESC[r.layer]}>
                {r.layer}
              </span>
              <span className="chip chip-mini" style={{ color: MORAL_COLOR[r.moral] }} title={MORAL_DESC[r.moral]}>
                {r.moral}
              </span>
              {r.kind && <span className="chip chip-mini">{r.kind}</span>}
              <span className="chip chip-mini">{r.phaseLabel}</span>
            </div>
            {r.summary && <p className="mt-1.5 text-xs leading-snug text-muted">{r.summary}</p>}
            <div className="mt-2 flex flex-wrap gap-1.5 text-xs">
              {r.planner && <span className="text-muted">献计：{r.planner}</span>}
              {r.characters.map((c) =>
                known.has(c) ? (
                  <a key={c} href={characterHref(bookSlug, c)} className="chip chip-mini hover:opacity-80">
                    {c}
                  </a>
                ) : (
                  <span key={c} className="chip chip-mini">
                    {c}
                  </span>
                ),
              )}
              {r.related_event && (
                <a href={`/${bookSlug}/campaign?event=${r.related_event}`} className="chip chip-mini hover:opacity-80" style={{ color: 'var(--accent)' }}>
                  战役地图
                </a>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
