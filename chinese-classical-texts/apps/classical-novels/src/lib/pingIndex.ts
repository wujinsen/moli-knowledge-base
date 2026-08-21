/** 三国志 · 陈寿评曰索引（不含 astro:content） */

import catalog from '../data/sanguozhi.ping.json';
import { zhuanById, zhuanHref, zhuanLabel, ZHUAN_SLUG, type ZhuanEntry } from './sanguozhi';

export interface PingRow {
  id: string;
  juan: string;
  part: string;
  title: string;
  global: number;
  excerpt: string;
  text: string;
}

export interface PingCatalogFile {
  work: string;
  edition: string;
  source: string;
  note: string;
  count: number;
  missing: string[];
  ping: PingRow[];
}

const data = catalog as PingCatalogFile;

export const PING_PARTS = ['魏书', '蜀书', '吴书'] as const;

export function pingCatalog(): PingCatalogFile {
  return data;
}

export function pingHref(): string {
  return `/${ZHUAN_SLUG}/ping`;
}

export function pingByPart(part: string): PingRow[] {
  return data.ping.filter((r) => r.part === part);
}

export function pingJuanChip(id: string): { href: string; label: string; entry?: ZhuanEntry } {
  const entry = zhuanById(id);
  return {
    href: zhuanHref(id),
    label: entry ? zhuanLabel(entry) : id,
    entry,
  };
}
