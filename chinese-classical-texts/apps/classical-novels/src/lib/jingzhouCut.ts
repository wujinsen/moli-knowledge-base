import jingzhouJson from '../data/三国演义.jingzhou.json';
import { characterHref } from './sna';

export interface JingzhouChip {
  chapter: number;
  label: string;
  note: string;
}

export interface JingzhouControl {
  chapter: number;
  faction: string;
  note: string;
}

export interface JingzhouPhase {
  id: string;
  title: string;
  mood: string;
  range: [number, number];
  summary: string;
}

export interface JingzhouNode {
  id: string;
  phase: string;
  chapter: number;
  title: string;
  impact: string;
  people: string[];
  places: string[];
  source: string;
  event?: string;
  zhi?: string;
  artifact?: string;
  /** 水浒菜酒页 id，挂 /shuihu/i/ */
  dish?: string;
}

export interface JingzhouIndex {
  book: string;
  slug: string;
  title: string;
  quote: string;
  quote_chapter: number;
  note: string;
  chipTitle?: string;
  chips?: JingzhouChip[];
  jiangling?: JingzhouControl[];
  phases: JingzhouPhase[];
  nodes: JingzhouNode[];
}

const INDEX = jingzhouJson as JingzhouIndex;

export const PHASE_TONE: Record<string, string> = {
  yunyu: 'var(--accent)',
  dingli: 'var(--primary)',
  nizhuan: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  weisheng: 'var(--muted, #6b7280)',
  tactic: 'var(--accent)',
  yunshu: 'var(--primary)',
  tiliang: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  ruju: 'var(--accent)',
  zhenghan: 'var(--primary)',
  chengwang: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  shishou: 'var(--muted, #6b7280)',
  qianfu: 'var(--accent)',
  kangheng: 'var(--primary)',
  bingzheng: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  daiwei: 'var(--muted, #6b7280)',
  jieyi: 'var(--accent)',
  xunyi: 'var(--primary)',
  xunnan: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  jiazhong: 'var(--muted, #6b7280)',
};

export function cutChips(index: JingzhouIndex): { title: string; items: JingzhouChip[] } | null {
  if (index.chips && index.chips.length > 0) {
    return { title: index.chipTitle ?? '关目', items: index.chips };
  }
  if (index.jiangling && index.jiangling.length > 0) {
    return {
      title: index.chipTitle ?? '江陵易手',
      items: index.jiangling.map((c) => ({ chapter: c.chapter, label: c.faction, note: c.note })),
    };
  }
  return null;
}

export function getJingzhouCut(bookSlug: string): JingzhouIndex | null {
  return bookSlug === INDEX.slug ? INDEX : null;
}

export function jingzhouNodeByFocus(index: JingzhouIndex, focus: string): JingzhouNode | undefined {
  return index.nodes.find((n) => n.id === focus);
}

export function personHref(id: string): string {
  return characterHref('sanguo', id);
}

export function placeHref(id: string): string {
  return `/sanguo/l/${encodeURIComponent(id)}`;
}

export function readHref(chapter: number): string {
  return `/sanguo/read/${chapter}`;
}

export function campaignChapterHref(chapter: number): string {
  return `/sanguo/campaign?chapter=${chapter}`;
}

export function campaignEventHref(eventId: string): string {
  return `/sanguo/campaign?event=${eventId}`;
}

export function eventHref(eventId: string): string {
  return `/sanguo/e/${encodeURIComponent(eventId)}`;
}

export function artifactHref(id: string): string {
  return `/sanguo/i/${encodeURIComponent(id)}`;
}
