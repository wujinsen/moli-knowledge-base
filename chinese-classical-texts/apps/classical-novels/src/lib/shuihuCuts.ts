import jiuJson from '../data/水浒传.jiu.json';
import qianJson from '../data/水浒传.qian.json';
import nvJson from '../data/水浒传.nvxing.json';
import { characterHref } from './sna';
import { type JingzhouIndex, type JingzhouNode, cutChips } from './jingzhouCut';

export const SHUIHU_PHASE_TONE: Record<string, string> = {
  shijing: 'var(--accent)',
  yujie: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  zhixu: 'var(--primary)',
  dadian: 'var(--accent)',
  shucai: 'var(--primary)',
  junliang: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  huoshui: 'color-mix(in srgb, var(--danger, #b45309) 80%, var(--ink))',
  nvjiang: 'var(--primary)',
  zhaojie: 'var(--accent)',
};

const JIU = jiuJson as JingzhouIndex;
const QIAN = qianJson as JingzhouIndex;
const NV = nvJson as JingzhouIndex;

export function getShuihuJiuCut(bookSlug: string): JingzhouIndex | null {
  return bookSlug === JIU.slug ? JIU : null;
}

export function getShuihuQianCut(bookSlug: string): JingzhouIndex | null {
  return bookSlug === QIAN.slug ? QIAN : null;
}

export function getShuihuNvCut(bookSlug: string): JingzhouIndex | null {
  return bookSlug === NV.slug ? NV : null;
}

export { cutChips };

export function shuihuPersonHref(id: string): string {
  return characterHref('shuihu', id);
}

export function shuihuPlaceHref(id: string): string {
  return `/shuihu/l/${encodeURIComponent(id)}`;
}

export function shuihuReadHref(chapter: number): string {
  return `/shuihu/read/${chapter}`;
}

export function shuihuEventHref(eventId: string): string {
  return `/shuihu/e/${encodeURIComponent(eventId)}`;
}

export function shuihuItemHref(id: string): string {
  return `/shuihu/i/${encodeURIComponent(id)}`;
}

export function shuihuNodeByFocus(index: JingzhouIndex, focus: string): JingzhouNode | undefined {
  return index.nodes.find((n) => n.id === focus);
}
