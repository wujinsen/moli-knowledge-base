/** 封神演义 · 第99回神位表（小说层，不是商周祀典） */

import bangJson from '../data/封神演义.bang.json';

export type BangParse = 'ok' | 'ocr' | 'note';
export type BangRole = '正神' | '部属' | '说明';

export interface BangEntry {
  id: string;
  dept: string;
  seq: number;
  name: string;
  name_raw: string;
  title: string;
  role: BangRole;
  chapter: number;
  parse: BangParse;
  character: string | null;
  note: string;
  ocr: string;
}

export interface BangDepartment {
  id: string;
  label: string;
  count: number;
  chapter: number;
}

export interface BangIndex {
  work: string;
  edition: string;
  generated: string;
  source: string;
  appendix_source: string;
  notes: string[];
  claim_count: number;
  named_count: number;
  departments: BangDepartment[];
  entries: BangEntry[];
}

const INDEX = bangJson as BangIndex;

export function getFengshenBang(bookSlug: string): BangIndex | null {
  return bookSlug === 'fengshen' ? INDEX : null;
}

export function bangDeptLabel(id: string): string {
  return INDEX.departments.find((d) => d.id === id)?.label ?? id;
}
