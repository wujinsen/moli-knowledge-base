import zhongyiJson from '../data/三国演义.zhongyi.json';
import { type JingzhouIndex } from './jingzhouCut';

const CUT = zhongyiJson as JingzhouIndex;

export function getZhongyiCut(bookSlug: string): JingzhouIndex | null {
  if (bookSlug !== CUT.slug) return null;
  return CUT;
}
