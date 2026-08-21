import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  SHUIHU_PHASE_TONE,
  cutChips,
  shuihuEventHref,
  shuihuItemHref,
  shuihuPersonHref,
  shuihuPlaceHref,
  shuihuReadHref,
} from '../lib/shuihuCuts';
import type { JingzhouIndex, JingzhouNode } from '../lib/jingzhouCut';

interface Props {
  index: JingzhouIndex;
  idPrefix?: string;
}

function syncUrl(phase: string | null, focus: string | null) {
  const url = new URL(window.location.href);
  if (phase) url.searchParams.set('phase', phase);
  else url.searchParams.delete('phase');
  if (focus) url.searchParams.set('focus', focus);
  else url.searchParams.delete('focus');
  window.history.replaceState({}, '', url.toString());
}

function NodeCard({
  n,
  active,
  onFocus,
  idPrefix,
}: {
  n: JingzhouNode;
  active: boolean;
  onFocus: (id: string) => void;
  idPrefix: string;
}) {
  return (
    <article
      id={`${idPrefix}-${n.id}`}
      className="rounded-xl border p-4"
      style={{
        borderColor: active
          ? 'color-mix(in srgb, var(--accent) 45%, transparent)'
          : 'color-mix(in srgb, var(--ink) 8%, transparent)',
        background: active ? 'color-mix(in srgb, var(--accent) 8%, var(--paper-2))' : 'var(--paper-2)',
      }}
    >
      <button type="button" className="w-full text-left" onClick={() => onFocus(n.id)}>
        <p className="text-xs text-muted">第{n.chapter}回</p>
        <h3 className="mt-1 text-lg font-semibold" style={{ color: 'var(--ink)' }}>
          {n.title}
        </h3>
        <p className="mt-2 text-sm leading-relaxed">{n.impact}</p>
      </button>
      <div className="mt-3 flex flex-wrap gap-2">
        <a href={shuihuReadHref(n.chapter)} className="chip chip-md hover:opacity-80">
          读第{n.chapter}回
        </a>
        {n.event && (
          <a href={shuihuEventHref(n.event)} className="chip chip-md hover:opacity-80">
            大事记
          </a>
        )}
        {n.dish && (
          <a href={shuihuItemHref(n.dish)} className="chip chip-md hover:opacity-80">
            {n.dish}
          </a>
        )}
      </div>
      {(n.people.length > 0 || n.places.length > 0) && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {n.people.map((p) => (
            <a key={p} href={shuihuPersonHref(p)} className="chip hover:opacity-80">
              {p}
            </a>
          ))}
          {n.places.map((p) => (
            <a key={p} href={shuihuPlaceHref(p)} className="chip hover:opacity-80">
              {p}
            </a>
          ))}
        </div>
      )}
    </article>
  );
}

export default function ShuihuCut({ index, idPrefix = 'shc' }: Props) {
  const [phase, setPhase] = useState<string | null>(null);
  const [focus, setFocus] = useState<string | null>(null);

  useEffect(() => {
    const u = new URL(window.location.href).searchParams;
    const p = u.get('phase');
    const f = u.get('focus');
    if (p && index.phases.some((x) => x.id === p)) setPhase(p);
    if (f && index.nodes.some((n) => n.id === f)) setFocus(f);
  }, [index]);

  const onPhase = useCallback(
    (id: string | null) => {
      setPhase(id);
      syncUrl(id, focus);
    },
    [focus],
  );

  const onFocus = useCallback(
    (id: string) => {
      setFocus(id);
      const n = index.nodes.find((x) => x.id === id);
      const nextPhase = n?.phase ?? phase;
      if (n) setPhase(n.phase);
      syncUrl(nextPhase ?? null, id);
      requestAnimationFrame(() => {
        document.getElementById(`${idPrefix}-${id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    },
    [index.nodes, phase, idPrefix],
  );

  const visible = useMemo(
    () => (phase ? index.nodes.filter((n) => n.phase === phase) : index.nodes),
    [index.nodes, phase],
  );

  const currentPhase = index.phases.find((p) => p.id === phase);
  const chips = cutChips(index);

  return (
    <div className="space-y-8">
      <blockquote className="max-w-3xl text-sm leading-relaxed" style={{ color: 'var(--ink)' }}>
        「{index.quote}」（第{index.quote_chapter}回）
        <span className="mt-2 block text-muted">{index.note}</span>
      </blockquote>

      {chips && (
        <section>
          <h3 className="section-title mb-2 text-sm">{chips.title}</h3>
          <div className="flex flex-wrap gap-2">
            {chips.items.map((c) => (
              <a
                key={`${c.chapter}-${c.label}`}
                href={shuihuReadHref(c.chapter)}
                className="chip chip-md hover:opacity-80"
              >
                第{c.chapter}回 · {c.label}
                <span className="text-muted ml-1">{c.note}</span>
              </a>
            ))}
          </div>
        </section>
      )}

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="chip"
          style={phase === null ? { color: 'var(--accent)' } : undefined}
          onClick={() => onPhase(null)}
        >
          全部 {index.nodes.length}
        </button>
        {index.phases.map((p) => (
          <button
            key={p.id}
            type="button"
            className="chip"
            style={
              phase === p.id
                ? {
                    color: SHUIHU_PHASE_TONE[p.id] ?? 'var(--accent)',
                    borderColor: SHUIHU_PHASE_TONE[p.id],
                  }
                : undefined
            }
            onClick={() => onPhase(p.id)}
          >
            {p.mood} · {p.title}
            <span className="text-muted ml-1">
              {p.range[0]}–{p.range[1]}
            </span>
          </button>
        ))}
      </div>

      {currentPhase && <p className="max-w-2xl text-sm leading-relaxed">{currentPhase.summary}</p>}

      <div className="grid gap-4">
        {visible.map((n) => (
          <NodeCard key={n.id} n={n} active={focus === n.id} onFocus={onFocus} idPrefix={idPrefix} />
        ))}
      </div>
    </div>
  );
}
