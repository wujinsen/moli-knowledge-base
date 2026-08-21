import { useCallback, useEffect, useMemo, useState } from 'react';
import { personLayer } from '../lib/sanguozhi';
import {
  CITED_BOOKS,
  CITED_LAYER_LABEL,
  KIND_COLOR,
  juanChip,
  noteHasCited,
  type CitedLayer,
  type PeiExplorerData,
  type PeiKind,
  type PeiNote,
  type SeeAlso,
} from '../lib/peiIndex';

interface Props {
  data: PeiExplorerData;
}

type Tab = 'notes' | 'seealso';

function eventHref(id: string): string {
  if (id.startsWith('sgy-z-')) return `/sanguo/e/${encodeURIComponent(id)}`;
  return `/sanguo/campaign?event=${encodeURIComponent(id)}`;
}

function eventLabel(id: string): string {
  return id.startsWith('sgy-z-') ? '智计' : '战役地图';
}

export default function PeiExplorer({ data }: Props) {
  const [tab, setTab] = useState<Tab>('notes');
  const [kind, setKind] = useState<PeiKind | null>(null);
  const [cited, setCited] = useState<string | null>(null);
  const [focus, setFocus] = useState<string | null>(null);

  useEffect(() => {
    const u = new URL(window.location.href).searchParams;
    const t = u.get('tab');
    const k = u.get('kind');
    const c = u.get('cited');
    const f = u.get('focus');
    if (t === 'seealso' || t === 'notes') setTab(t);
    if (k && data.kinds.some((x) => x.id === k)) setKind(k as PeiKind);
    if (c && CITED_BOOKS.some((x) => x.id === c)) setCited(c);
    if (f) setFocus(f);
  }, [data.kinds]);

  const sync = useCallback(
    (next: { tab?: Tab; kind?: PeiKind | null; cited?: string | null; focus?: string | null }) => {
      const t = next.tab ?? tab;
      const k = next.kind !== undefined ? next.kind : kind;
      const c = next.cited !== undefined ? next.cited : cited;
      const f = next.focus !== undefined ? next.focus : focus;
      setTab(t);
      setKind(k);
      setCited(c);
      setFocus(f);
      const url = new URL(window.location.href);
      if (t === 'notes') url.searchParams.delete('tab');
      else url.searchParams.set('tab', t);
      if (k) url.searchParams.set('kind', k);
      else url.searchParams.delete('kind');
      if (c) url.searchParams.set('cited', c);
      else url.searchParams.delete('cited');
      if (f) url.searchParams.set('focus', f);
      else url.searchParams.delete('focus');
      window.history.replaceState({}, '', url.toString());
    },
    [tab, kind, cited, focus],
  );

  const known = useMemo(() => new Set(data.knownChars), [data.knownChars]);

  const notes: PeiNote[] = useMemo(() => {
    let rows = kind ? data.notes.filter((n) => n.kind === kind) : data.notes;
    if (cited) rows = rows.filter((n) => noteHasCited(n, cited));
    return rows;
  }, [data.notes, kind, cited]);

  useEffect(() => {
    if (!focus) return;
    const el = document.getElementById(`pei-${focus}`);
    el?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }, [focus, notes, tab]);

  const maxKind = Math.max(...Object.values(data.stats.by_kind), 1);

  return (
    <div className="pei-explorer">
      <p className="mb-4 text-xs leading-relaxed text-muted">
        裴松之上表四例：补阙、备异、惩妄、论辩。本页是策展目录，不是给注以千计自动贴标签。点条形筛四例；再按引书筛。互见表是一事分见多卷，演义线性回目做不到的那一格。
      </p>

      <div className="mb-4 flex flex-wrap gap-2">
        <button
          type="button"
          className={`chip text-xs ${tab === 'notes' ? 'ring-1 ring-[var(--accent)]' : ''}`}
          onClick={() => sync({ tab: 'notes' })}
        >
          四例（{data.notes.length}）
        </button>
        <button
          type="button"
          className={`chip text-xs ${tab === 'seealso' ? 'ring-1 ring-[var(--accent)]' : ''}`}
          onClick={() => sync({ tab: 'seealso', kind: null })}
        >
          互见（{data.seealso.length}）
        </button>
      </div>

      {tab === 'notes' && (
        <>
          <div className="mb-6 grid gap-3 sm:grid-cols-2">
            {data.kinds.map((k) => (
              <button
                key={k.id}
                type="button"
                title={k.from}
                onClick={() => sync({ kind: kind === k.id ? null : k.id })}
                className={`rounded-xl border px-3 py-2.5 text-left transition hover:bg-white/5 ${
                  kind === k.id ? 'ring-1 ring-[var(--accent)]' : ''
                }`}
                style={{ borderColor: 'var(--line)', background: 'var(--paper-2)' }}
              >
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold" style={{ color: KIND_COLOR[k.id] }}>
                    {k.id}
                  </span>
                  <span className="h-2 flex-1 overflow-hidden rounded-full" style={{ background: 'var(--paper)' }}>
                    <span
                      className="block h-full rounded-full"
                      style={{
                        width: `${((data.stats.by_kind[k.id] ?? 0) / maxKind) * 100}%`,
                        background: KIND_COLOR[k.id],
                      }}
                    />
                  </span>
                  <span className="text-xs text-muted">{data.stats.by_kind[k.id] ?? 0}</span>
                </div>
                <p className="mt-1.5 text-[11px] leading-snug text-muted">{k.desc}</p>
                <p className="mt-0.5 text-[11px] leading-snug text-muted">上表：「{k.from}」</p>
              </button>
            ))}
          </div>

          <div className="mb-4">
            <p className="mb-2 text-[11px] leading-relaxed text-muted">
              引书筛只作用于本页策展条。及见 / 后出是阅读分层（王文进两种读法的简化），不是给全注编目。
            </p>
            {(['seen', 'after', 'pei'] as CitedLayer[]).map((layer) => (
              <div key={layer} className="mb-1.5 flex flex-wrap items-center gap-1.5">
                <span className="w-16 shrink-0 text-[11px] text-muted">{CITED_LAYER_LABEL[layer]}</span>
                {CITED_BOOKS.filter((b) => b.layer === layer).map((b) => (
                  <button
                    key={b.id}
                    type="button"
                    className={`chip text-xs ${cited === b.id ? 'ring-1 ring-[var(--accent)]' : ''}`}
                    onClick={() => sync({ cited: cited === b.id ? null : b.id })}
                  >
                    {b.label}
                  </button>
                ))}
              </div>
            ))}
          </div>

          <div className="text-xs text-muted">共 {notes.length} 条</div>
          <ul className="mt-2 space-y-2">
            {notes.map((n) => (
              <NoteCard
                key={n.id}
                note={n}
                known={known}
                focused={focus === n.id}
              />
            ))}
          </ul>
        </>
      )}

      {tab === 'seealso' && (
        <>
          <p className="mb-3 text-xs leading-relaxed text-muted">
            只收陈寿纪传能互见的战事。华容义释、空城抚琴、桃园仪式不入此表。
          </p>
          <ul className="space-y-2">
            {data.seealso.map((row) => (
              <SeeCard
                key={row.id}
                row={row}
                known={known}
                focused={focus === row.id}
              />
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

function CharChips({
  ids,
  known,
}: {
  ids: string[];
  known: Set<string>;
}) {
  return (
    <>
      {ids.map((c) => {
        const layer = personLayer(c);
        const isZhuan = layer.layer === 'zhuan';
        if (!isZhuan && !known.has(c)) {
          return (
            <span key={c} className="chip chip-mini">
              {c}
            </span>
          );
        }
        return (
          <a
            key={c}
            href={layer.href}
            className={`chip chip-mini hover:opacity-80 ${isZhuan ? 'chip-zhuan' : 'chip-yanyi'}`}
            title={layer.title}
          >
            <span className={`chip-layer-tag${isZhuan ? ' chip-layer-tag-zhuan' : ''}`} aria-hidden="true">
              {isZhuan ? '志' : '演'}
            </span>
            {c}
          </a>
        );
      })}
    </>
  );
}

function NoteCard({
  note,
  known,
  focused,
}: {
  note: PeiNote;
  known: Set<string>;
  focused: boolean;
}) {
  const juan = juanChip(note.juan);
  return (
    <li
      id={`pei-${note.id}`}
      className="rounded-xl border px-3 py-2.5"
      style={{
        borderColor: focused ? 'var(--accent)' : 'var(--line)',
        background: 'var(--paper-2)',
      }}
    >
      <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
        <span className="font-bold" style={{ color: 'var(--primary)' }}>
          {note.title}
        </span>
        <span className="chip chip-mini" style={{ color: KIND_COLOR[note.kind] }}>
          {note.kind}
        </span>
        <a href={juan.href} className="chip chip-mini hover:opacity-80" style={{ color: 'var(--accent)' }}>
          {juan.label}
        </a>
        <span className="chip chip-mini">{note.cited}</span>
      </div>
      <p className="mt-1.5 text-xs leading-snug" style={{ color: 'var(--ink)' }}>
        {note.summary}
      </p>
      <p className="mt-1 text-[11px] leading-snug text-muted">{note.caution}</p>
      <div className="mt-2 flex flex-wrap gap-1.5 text-xs">
        <CharChips ids={note.characters} known={known} />
        {note.event && (
          <a
            href={eventHref(note.event)}
            className="chip chip-mini hover:opacity-80"
            style={{ color: 'var(--accent)' }}
          >
            {eventLabel(note.event)}
          </a>
        )}
      </div>
    </li>
  );
}

function SeeCard({
  row,
  known,
  focused,
}: {
  row: SeeAlso;
  known: Set<string>;
  focused: boolean;
}) {
  return (
    <li
      id={`pei-${row.id}`}
      className="rounded-xl border px-3 py-2.5"
      style={{
        borderColor: focused ? 'var(--accent)' : 'var(--line)',
        background: 'var(--paper-2)',
      }}
    >
      <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
        <span className="font-bold" style={{ color: 'var(--primary)' }}>
          {row.title}
        </span>
        <span className="chip chip-mini">陈寿互见</span>
      </div>
      <p className="mt-1.5 text-xs leading-snug" style={{ color: 'var(--ink)' }}>
        {row.summary}
      </p>
      <ul className="mt-2 space-y-1 text-xs">
        {row.juan.map((j) => {
          const chip = juanChip(j.id);
          return (
            <li key={`${row.id}-${j.id}`}>
              <a href={chip.href} className="hover:underline" style={{ color: 'var(--accent)' }}>
                {chip.label}
              </a>
              <span className="text-muted"> · {j.role}</span>
            </li>
          );
        })}
      </ul>
      <div className="mt-2 flex flex-wrap gap-1.5 text-xs">
        <CharChips ids={row.characters} known={known} />
        {row.event && (
          <a
            href={eventHref(row.event)}
            className="chip chip-mini hover:opacity-80"
            style={{ color: 'var(--accent)' }}
          >
            {eventLabel(row.event)}
          </a>
        )}
      </div>
    </li>
  );
}
