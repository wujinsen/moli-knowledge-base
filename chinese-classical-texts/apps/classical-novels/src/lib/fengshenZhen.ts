/** 封神演义 · 十绝 / 诛仙 / 万仙 */

import zhenJson from '../data/封神演义.zhen.json';

export interface ZhenRow {
  seq: number;
  id: string;
  name: string;
  name_raw?: string;
  lord: string;
  lord_title: string;
  breaker: string;
  fallen: string[];
  treasures: string[];
  chapter_set: number;
  chapter_break: number;
  note: string;
}

export interface ZhenArray {
  id: string;
  label: string;
  status: 'seeded' | 'stub';
  event?: string;
  chapters: number[];
  rows?: ZhenRow[];
  note?: string;
}

export interface ZhenIndex {
  work: string;
  edition: string;
  generated: string;
  source: string;
  notes: string[];
  arrays: ZhenArray[];
}

const INDEX = zhenJson as ZhenIndex;

export function getFengshenZhen(bookSlug: string): ZhenIndex | null {
  return bookSlug === 'fengshen' ? INDEX : null;
}

export function zhenArrayById(index: ZhenIndex, id: string): ZhenArray | undefined {
  return index.arrays.find((a) => a.id === id);
}

export function shijueRows(index: ZhenIndex): ZhenRow[] {
  return zhenArrayById(index, 'shijue')?.rows ?? [];
}
