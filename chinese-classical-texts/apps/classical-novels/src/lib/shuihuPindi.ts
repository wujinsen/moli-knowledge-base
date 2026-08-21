/** 水浒传 · 金批品第图层（读第五才子书法；不写入人物身份） */

import pindiJson from '../data/水浒传.pindi.json';

export type ShuihuPindiGrade = '上上' | '上中' | '中上' | '中下' | '下下';

export interface ShuihuPindiPerson {
  id: string;
  grade: ShuihuPindiGrade;
  alias_in_source?: string;
  epithet?: string;
  quote: string;
}

export interface ShuihuPindiCucu {
  id: string;
  kind: string;
  quote: string;
}

export interface ShuihuPindiIndex {
  book: string;
  generated: string;
  source: string;
  notes: string[];
  grades: ShuihuPindiGrade[];
  people: ShuihuPindiPerson[];
  cucu: ShuihuPindiCucu[];
}

const INDEX = pindiJson as ShuihuPindiIndex;

const GRADE_BY_ID = new Map(INDEX.people.map((p) => [p.id, p.grade]));

export const SHUIHU_PINDI_GRADE_ORDER: readonly ShuihuPindiGrade[] = [
  '上上',
  '上中',
  '中上',
  '中下',
  '下下',
];

export const SHUIHU_PINDI_UNRANKED = '读法未考';

export function getShuihuPindi(bookSlug: string): ShuihuPindiIndex | null {
  return bookSlug === 'shuihu' ? INDEX : null;
}

export function shuihuPindiGrade(id: string): ShuihuPindiGrade | undefined {
  return GRADE_BY_ID.get(id);
}

export function shuihuPindiByFocus(
  index: ShuihuPindiIndex,
  focus: string,
): ShuihuPindiPerson | ShuihuPindiCucu | undefined {
  return (
    index.people.find((p) => p.id === focus || p.alias_in_source === focus) ??
    index.cucu.find((c) => c.id === focus)
  );
}

export function personHref(id: string): string {
  return `/shuihu/c/${encodeURIComponent(id)}`;
}
