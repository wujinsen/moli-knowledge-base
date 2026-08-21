/** 封神演义 · 第100回分封列国（小说层，不是商周封建信史） */

import lieguoJson from '../data/封神演义.lieguo.json';

export type LieguoParse = 'ok' | 'ocr';
export type LieguoTier = '详录' | '略记';

export interface LieguoEntry {
  id: string;
  seq: number;
  name: string;
  tier: LieguoTier;
  surname: string;
  rank: string;
  person: string;
  place: string;
  character: string | null;
  parse: LieguoParse;
  ocr: string;
  note: string;
  chapter: number;
}

export interface LieguoGroup {
  id: string;
  label: LieguoTier;
  count: number;
}

export interface LieguoExcluded {
  name: string;
  reason: string;
}

export interface LieguoIndex {
  work: string;
  edition: string;
  generated: string;
  source: string;
  notes: string[];
  claim_count: number;
  named_count: number;
  groups: LieguoGroup[];
  excluded: LieguoExcluded[];
  entries: LieguoEntry[];
}

const INDEX = lieguoJson as LieguoIndex;

export function getFengshenLieguo(bookSlug: string): LieguoIndex | null {
  return bookSlug === 'fengshen' ? INDEX : null;
}
