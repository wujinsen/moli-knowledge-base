import simaJson from '../data/三国演义.sima.json';
import { type JingzhouIndex } from './jingzhouCut';

const CUT = simaJson as JingzhouIndex;

export function getSimaCut(bookSlug: string): JingzhouIndex | null {
  if (bookSlug !== CUT.slug) return null;
  return CUT;
}
