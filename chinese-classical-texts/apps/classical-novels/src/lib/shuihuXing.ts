/** 水浒传 · 石碣 / 计开 / 存殁 / 遗事三十六（不写入人物身份） */

import xingJson from '../data/水浒传.xing.json';

export type ShuihuOfficeBucket = '帅府' | '马军' | '步军' | '水军' | '四店' | '探报中军' | '监造';
export type ShuihuFateKind = '阵亡' | '病故' | '坐化' | '出家' | '辞去' | '留京' | '朝觐';

export interface ShuihuXingPerson {
  id: string;
  seat: number | null;
  star: string;
  nick: string;
  faction: string;
  first: number | null;
  office: string;
  office_id: string;
  bucket: ShuihuOfficeBucket;
  filled: boolean;
  fate: ShuihuFateKind;
  fate_rank: string;
}

export interface ShuihuXingOffice {
  id: string;
  bucket: ShuihuOfficeBucket;
  title: string;
  ids: string[];
  filled_ids?: string[];
  fill_note?: string;
}

export interface ShuihuXingYishi {
  name: string;
  wiki: string | null;
  note: string;
  in_stone: boolean;
}

export interface ShuihuXingFate120 {
  id: string;
  kind: string;
  note: string;
  chapter: number;
}

export interface ShuihuXingIndex {
  work: string;
  edition: string;
  generated: string;
  source: string;
  fate_source: string;
  yishi_source: string;
  notes: string[];
  office_buckets: ShuihuOfficeBucket[];
  fate_kinds: ShuihuFateKind[];
  offices: ShuihuXingOffice[];
  people: ShuihuXingPerson[];
  fate_120: ShuihuXingFate120[];
  yishi: ShuihuXingYishi[];
}

const INDEX = xingJson as ShuihuXingIndex;

const OFFICE_BY_ID = new Map(INDEX.people.map((p) => [p.id, p.bucket]));
const PERSON_BY_ID = new Map(INDEX.people.map((p) => [p.id, p]));

export const SHUIHU_OFFICE_ORDER: readonly ShuihuOfficeBucket[] = [
  '帅府',
  '马军',
  '步军',
  '水军',
  '四店',
  '探报中军',
  '监造',
];

export function getShuihuXing(bookSlug: string): ShuihuXingIndex | null {
  return bookSlug === 'shuihu' ? INDEX : null;
}

export function shuihuOfficeBucket(id: string): ShuihuOfficeBucket | undefined {
  return OFFICE_BY_ID.get(id);
}

export function shuihuXingPerson(id: string): ShuihuXingPerson | undefined {
  return PERSON_BY_ID.get(id);
}

const STAR_RE = /^(?:天|地).{1,2}星$/;

/** 图鉴卡片副行：天魁星 · 座次 1；未入石碣则回退阵营 */
export function shuihuCardSubline(tags: string[] | undefined, faction?: string): string {
  const list = tags ?? [];
  const seatTag = list.find((t) => t.startsWith('座次-'));
  const star = list.find((t) => STAR_RE.test(t));
  if (star && seatTag) {
    const n = Number(seatTag.replace('座次-', ''));
    if (Number.isFinite(n) && n > 0) return `${star} · 座次 ${n}`;
  }
  if (list.includes('未入石碣')) return '未入石碣';
  return faction ?? '';
}

export function personHref(id: string): string {
  return `/shuihu/c/${encodeURIComponent(id)}`;
}
