/** 聊斋志异 · 异史氏曰索引（不含 astro:content） */

import catalog from '../data/liaozhai.yishi.json';

export interface YishiRow {
  n: number;
  juan: number;
  title: string;
  excerpt: string;
  text: string;
}

export interface YishiCatalogFile {
  work: string;
  edition: string;
  source: string;
  note: string;
  count: number;
  tale_count: number;
  without_count: number;
  multi_count: number;
  yishi: YishiRow[];
}

const data = catalog as YishiCatalogFile;

export const YISHI_JUANS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] as const;

export function yishiCatalog(): YishiCatalogFile {
  return data;
}

export function yishiHref(): string {
  return '/liaozhai/yishi';
}

export function yishiReadHref(n: number): string {
  return `/liaozhai/read/${n}`;
}

export function yishiByJuan(juan: number): YishiRow[] {
  return data.yishi.filter((r) => r.juan === juan);
}
