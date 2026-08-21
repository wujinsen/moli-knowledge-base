/** 水浒传 · 逼上梁山链（人物路径，不是金瓶白银链） */

import chainJson from '../data/水浒传.chain.json';

export type ShuihuPathKind = '官逼' | '失陷' | '义从' | '计赚' | '聚义';

export interface ShuihuPathNode {
  chapter: number;
  title: string;
  note: string;
  event?: string;
}

export interface ShuihuAscentPath {
  id: string;
  character: string;
  nickname: string;
  kind: ShuihuPathKind;
  seat: number | null;
  star: string | null;
  arrive_chapter: number;
  arrive_note: string;
  summary: string;
  lifeline: boolean;
  opponents?: string[];
  nodes: ShuihuPathNode[];
}

export interface ShuihuChainIndex {
  book: string;
  generated: string;
  note: string;
  kinds: ShuihuPathKind[];
  paths: ShuihuAscentPath[];
}

const INDEX = chainJson as ShuihuChainIndex;

export function getShuihuChain(bookSlug: string): ShuihuChainIndex | null {
  return bookSlug === 'shuihu' ? INDEX : null;
}

export function shuihuPathByFocus(index: ShuihuChainIndex, focus: string): ShuihuAscentPath | undefined {
  return index.paths.find((p) => p.id === focus || p.character === focus);
}
