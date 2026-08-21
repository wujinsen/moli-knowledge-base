import hanzhongJson from '../data/三国演义.hanzhong.json';
import { type JingzhouIndex } from './jingzhouCut';

const CUT = hanzhongJson as JingzhouIndex;

export function getHanzhongCut(bookSlug: string): JingzhouIndex | null {
  if (bookSlug !== CUT.slug) return null;
  return CUT;
}
