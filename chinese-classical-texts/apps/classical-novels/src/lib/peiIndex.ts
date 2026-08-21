/** 三国志 · 裴注四例与纪传互见（策展目录，不含 astro:content） */

import catalog from '../data/sanguozhi.pei.json';
import { zhuanById, zhuanHref, zhuanLabel, ZHUAN_SLUG, type ZhuanEntry } from './sanguozhi';

export type PeiKind = '补阙' | '备异' | '惩妄' | '论辩';

export interface PeiKindDef {
  id: PeiKind;
  from: string;
  desc: string;
}

export interface PeiNote {
  id: string;
  kind: PeiKind;
  title: string;
  juan: string;
  cited: string;
  summary: string;
  caution: string;
  characters: string[];
  event?: string;
}

export interface SeeAlsoJuan {
  id: string;
  role: string;
}

export interface SeeAlso {
  id: string;
  title: string;
  summary: string;
  juan: SeeAlsoJuan[];
  characters: string[];
  event?: string;
}

export interface PeiCatalogFile {
  work: string;
  host: string;
  edition: string;
  source: string;
  note: string;
  kinds: PeiKindDef[];
  notes: PeiNote[];
  seealso: SeeAlso[];
}

export interface PeiExplorerData {
  kinds: PeiKindDef[];
  notes: PeiNote[];
  seealso: SeeAlso[];
  stats: { by_kind: Record<string, number> };
  knownChars: string[];
}

export const KIND_COLOR: Record<string, string> = {
  补阙: '#4a6b8a',
  备异: '#8a7048',
  惩妄: '#8b3a3a',
  论辩: '#3d7a5a',
};

/** 策展 18 条里出现的引书。及见 / 后出是阅读分层，不是给全注编目。 */
export type CitedLayer = 'seen' | 'after' | 'pei';

export interface CitedBook {
  id: string;
  label: string;
  layer: CitedLayer;
}

export const CITED_LAYER_LABEL: Record<CitedLayer, string> = {
  seen: '陈寿及见',
  after: '后出',
  pei: '裴评',
};

export const CITED_BOOKS: CitedBook[] = [
  { id: '魏书', label: '魏书', layer: 'seen' },
  { id: '魏略', label: '魏略', layer: 'seen' },
  { id: '世语', label: '世语', layer: 'after' },
  { id: '世说系统', label: '世说', layer: 'after' },
  { id: '孙盛', label: '孙盛', layer: 'after' },
  { id: '汉晋春秋', label: '汉晋春秋', layer: 'after' },
  { id: '江表传', label: '江表传', layer: 'after' },
  { id: '云别传', label: '云别传', layer: 'after' },
  { id: '献帝春秋', label: '献帝春秋', layer: 'after' },
  { id: '蜀记', label: '蜀记', layer: 'after' },
  { id: '魏氏春秋', label: '魏氏春秋', layer: 'after' },
  { id: '吴录', label: '吴录', layer: 'after' },
  { id: '郭冲', label: '郭冲', layer: 'after' },
  { id: '山阳公载记', label: '山阳公载记', layer: 'after' },
  { id: '臣松之案', label: '臣松之案', layer: 'pei' },
];

export function normalizeCited(raw: string): string {
  const t = raw.trim();
  if (!t) return '';
  if (/^臣松之/.test(t)) return '臣松之案';
  if (t.startsWith('孙盛')) return '孙盛';
  return t;
}

export function citedKeys(cited: string): string[] {
  return cited
    .split(/\s*\/\s*/)
    .map(normalizeCited)
    .filter(Boolean);
}

export function noteHasCited(note: PeiNote, citedId: string): boolean {
  return citedKeys(note.cited).includes(citedId);
}

const data = catalog as PeiCatalogFile;

export function peiCatalog(): PeiCatalogFile {
  return data;
}

export function peiHref(query?: { tab?: string; kind?: string; focus?: string; cited?: string }): string {
  const params = new URLSearchParams();
  if (query?.tab) params.set('tab', query.tab);
  if (query?.kind) params.set('kind', query.kind);
  if (query?.focus) params.set('focus', query.focus);
  if (query?.cited) params.set('cited', query.cited);
  const q = params.toString();
  return q ? `/${ZHUAN_SLUG}/zhuan/pei?${q}` : `/${ZHUAN_SLUG}/zhuan/pei`;
}

export function juanChip(id: string): { href: string; label: string; entry?: ZhuanEntry } {
  const entry = zhuanById(id);
  return {
    href: zhuanHref(id),
    label: entry ? zhuanLabel(entry) : id,
    entry,
  };
}

export function buildPeiExplorerData(knownChars: string[]): PeiExplorerData {
  const by_kind: Record<string, number> = {};
  for (const k of data.kinds) by_kind[k.id] = 0;
  for (const n of data.notes) {
    by_kind[n.kind] = (by_kind[n.kind] ?? 0) + 1;
  }
  return {
    kinds: data.kinds,
    notes: data.notes,
    seealso: data.seealso,
    stats: { by_kind },
    knownChars,
  };
}
