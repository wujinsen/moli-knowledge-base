/** 三国志 · 纪传编年大事记（不含 astro:content） */

import catalog from '../data/sanguozhi.saga.json';
import { zhuanHref, zhuanLabel, zhuanById, ZHUAN_SLUG } from './sanguozhi';
import { peiCatalog, peiHref } from './peiIndex';

export interface ZhuanSagaPhase {
  id: string;
  label: string;
  span: string;
}

export interface ZhuanSagaEvent {
  id: string;
  phase: string;
  year: number;
  when: string;
  title: string;
  summary: string;
  juan: string[];
  characters: string[];
  pei?: string;
  yanyi?: string;
  caution?: string;
}

export interface ZhuanSagaFile {
  work: string;
  edition: string;
  note: string;
  phases: ZhuanSagaPhase[];
  events: ZhuanSagaEvent[];
}

const data = catalog as ZhuanSagaFile;

export function zhuanSagaCatalog(): ZhuanSagaFile {
  return data;
}

export function sagaHref(): string {
  return `/${ZHUAN_SLUG}/saga`;
}

export function sagaEventHref(id: string): string {
  return `/${ZHUAN_SLUG}/saga#saga-${id}`;
}

export function zhuanSagaGrouped(): { phase: ZhuanSagaPhase; items: ZhuanSagaEvent[] }[] {
  return data.phases
    .map((phase) => ({
      phase,
      items: data.events.filter((e) => e.phase === phase.id),
    }))
    .filter((g) => g.items.length > 0);
}

export function juanChips(ids: string[]) {
  return ids.map((id) => {
    const entry = zhuanById(id);
    return {
      href: zhuanHref(id),
      label: entry ? zhuanLabel(entry) : id,
    };
  });
}

export function peiSeeHref(id: string): string {
  return peiHref({ tab: 'seealso', focus: id });
}

export function peiSeeAlsoExists(id: string): boolean {
  return peiCatalog().seealso.some((s) => s.id === id);
}

export function yanyiEventHref(id: string): string {
  return `/sanguo/e/${encodeURIComponent(id)}`;
}

export function zhuanSagaNeighbors(id: string): { prev?: ZhuanSagaEvent; next?: ZhuanSagaEvent } {
  const list = data.events;
  const i = list.findIndex((e) => e.id === id);
  if (i < 0) return {};
  return {
    prev: i > 0 ? list[i - 1] : undefined,
    next: i < list.length - 1 ? list[i + 1] : undefined,
  };
}
