import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  personHref,
  shuihuPindiByFocus,
  type ShuihuPindiGrade,
  type ShuihuPindiIndex,
  type ShuihuPindiPerson,
} from '../lib/shuihuPindi';

interface Props {
  index: ShuihuPindiIndex;
}

type Tab = 'grade' | 'cucu';

const TABS: { id: Tab; label: string }[] = [
  { id: 'grade', label: '品第' },
  { id: 'cucu', label: '粗鲁对照' },
];

function syncUrl(tab: Tab, focus: string | null, grade: ShuihuPindiGrade | 'all') {
  const url = new URL(window.location.href);
  if (tab === 'grade') url.searchParams.delete('tab');
  else url.searchParams.set('tab', tab);
  if (focus) url.searchParams.set('focus', focus);
  else url.searchParams.delete('focus');
  if (grade === 'all') url.searchParams.delete('grade');
  else url.searchParams.set('grade', grade);
  window.history.replaceState({}, '', url.toString());
}

function scrollToFocus(id: string) {
  const el = document.getElementById(`pindi-${id}`) ?? document.getElementById(id);
  if (!el) return;
  document.querySelectorAll('[data-pindi-focus="true"]').forEach((n) => {
    n.removeAttribute('data-pindi-focus');
  });
  el.setAttribute('data-pindi-focus', 'true');
  el.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

export default function ShuihuPindi({ index }: Props) {
  const [tab, setTab] = useState<Tab>('grade');
  const [grade, setGrade] = useState<ShuihuPindiGrade | 'all'>('all');
  const [focus, setFocus] = useState<string | null>(null);

  const filtered = useMemo(
    () => (grade === 'all' ? index.people : index.people.filter((p) => p.grade === grade)),
    [index.people, grade],
  );

  const gradeCounts = useMemo(() => {
    const m = new Map<string, number>();
    for (const p of index.people) m.set(p.grade, (m.get(p.grade) ?? 0) + 1);
    return m;
  }, [index.people]);

  const onFocus = useCallback(
    (id: string, nextTab?: Tab, nextGrade?: ShuihuPindiGrade | 'all') => {
      const t = nextTab ?? tab;
      const g = nextGrade ?? grade;
      setFocus(id);
      syncUrl(t, id, g);
      requestAnimationFrame(() => scrollToFocus(id));
    },
    [tab, grade],
  );

  useEffect(() => {
    const u = new URLSearchParams(window.location.search);
    const t = u.get('tab') as Tab | null;
    if (t && TABS.some((x) => x.id === t)) setTab(t);
    const g = u.get('grade') as ShuihuPindiGrade | null;
    if (g && index.grades.includes(g)) setGrade(g);
    const q = u.get('focus');
    if (!q) return;
    const hit = shuihuPindiByFocus(index, q);
    if (hit) {
      setFocus(hit.id);
      if (!index.people.some((p) => p.id === hit.id) && index.cucu.some((c) => c.id === hit.id)) {
        setTab('cucu');
      }
      requestAnimationFrame(() => scrollToFocus(hit.id));
    }
  }, [index]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap gap-2">
        {TABS.map((x) => (
          <button
            key={x.id}
            type="button"
            className="chip"
            style={tab === x.id ? { color: 'var(--accent)' } : undefined}
            onClick={() => {
              setTab(x.id);
              syncUrl(x.id, focus, grade);
            }}
          >
            {x.label}
          </button>
        ))}
      </div>

      {tab === 'grade' && (
        <>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="chip"
              style={grade === 'all' ? { color: 'var(--accent)' } : undefined}
              onClick={() => {
                setGrade('all');
                syncUrl('grade', focus, 'all');
              }}
            >
              全部 {index.people.length}
            </button>
            {index.grades.map((k) => (
              <button
                key={k}
                type="button"
                className="chip"
                style={grade === k ? { color: 'var(--accent)' } : undefined}
                onClick={() => {
                  setGrade(k);
                  syncUrl('grade', focus, k);
                }}
              >
                {k} {gradeCounts.get(k) ?? 0}
              </button>
            ))}
          </div>
          <p className="text-sm text-muted">
            读法只点了这些人。未考不等于写得差，也不补成九品全表。
          </p>
          <ol className="tribulation-timeline">
            {filtered.map((p, i) => (
              <GradeCard
                key={p.id}
                person={p}
                idx={i}
                focused={focus === p.id}
                onFocus={onFocus}
              />
            ))}
          </ol>
        </>
      )}

      {tab === 'cucu' && (
        <>
          <p className="text-sm text-muted">
            「《水浒传》只是写人粗卤处，便有许多写法。」读法作「粗卤」，即粗鲁。六人六样，不是同一条莽汉模板。
          </p>
          <ol className="tribulation-timeline">
            {index.cucu.map((c, i) => (
              <li
                key={c.id}
                id={`pindi-${c.id}`}
                className="timeline-item surface"
                data-pindi-focus={focus === c.id ? 'true' : undefined}
                style={
                  focus === c.id
                    ? {
                        outline: '2px solid color-mix(in srgb, var(--accent) 55%, transparent)',
                        outlineOffset: '2px',
                      }
                    : undefined
                }
              >
                <div className="timeline-marker">
                  <span className="timeline-no">{i + 1}</span>
                </div>
                <div className="timeline-body min-w-0 flex-1">
                  <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                    <h2 className="brand text-xl" style={{ color: 'var(--primary)' }}>
                      <a href={personHref(c.id)} className="hover:underline">
                        {c.id}
                      </a>
                    </h2>
                    <span className="chip text-xs">{c.kind}</span>
                  </div>
                  <p className="mt-2 text-sm leading-relaxed text-muted">{c.quote}</p>
                </div>
              </li>
            ))}
          </ol>
        </>
      )}
    </div>
  );
}

function GradeCard({
  person: p,
  idx,
  focused,
  onFocus,
}: {
  person: ShuihuPindiPerson;
  idx: number;
  focused: boolean;
  onFocus: (id: string) => void;
}) {
  return (
    <li
      className="timeline-item surface cursor-pointer transition"
      id={`pindi-${p.id}`}
      data-pindi-focus={focused ? 'true' : undefined}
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
            <a
              href={personHref(p.id)}
              className="hover:underline"
              onClick={(e) => e.stopPropagation()}
            >
              {p.id}
            </a>
          </h2>
          <span className="chip text-xs">{p.grade}</span>
          {p.epithet && <span className="chip text-xs">{p.epithet}</span>}
          {p.alias_in_source && (
            <span className="text-xs text-muted">读法称{p.alias_in_source}</span>
          )}
        </div>
        <p className="mt-2 text-sm leading-relaxed text-muted">{p.quote}</p>
      </div>
    </li>
  );
}
