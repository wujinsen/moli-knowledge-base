import grainJson from '../data/三国演义.liangcao.json';
import { type JingzhouIndex } from './jingzhouCut';

const GRAIN = grainJson as JingzhouIndex;

export function getLiangcaoCut(bookSlug: string): JingzhouIndex | null {
  if (bookSlug !== GRAIN.slug) return null;
  return GRAIN;
}
