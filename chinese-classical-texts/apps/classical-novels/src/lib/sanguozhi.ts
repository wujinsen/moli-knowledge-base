import catalog from '../data/sanguozhi.json';

export type ZhuanKind = 'juan' | 'memorial';

export interface ZhuanEntry {
  id: string;
  juan: number;
  global?: number;
  part: string;
  title: string;
  kind: ZhuanKind;
  characters: string[];
}

interface ZhuanCatalog {
  work: string;
  host: string;
  edition: string;
  source: string;
  count: number;
  juan: ZhuanEntry[];
  by_character: Record<string, string[]>;
}

const data = catalog as ZhuanCatalog;

export function zhuanCatalog(): ZhuanCatalog {
  return data;
}

export function zhuanEntries(): ZhuanEntry[] {
  return data.juan;
}

export function zhuanById(id: string): ZhuanEntry | undefined {
  return data.juan.find((j) => j.id === id);
}

export const ZHUAN_SLUG = 'sanguozhi';

export function zhuanHref(id: string): string {
  return `/${ZHUAN_SLUG}/zhuan/${encodeURIComponent(id)}`;
}

/** 阅读入口：武帝纪，不上表 */
export function zhuanStartHref(): string {
  return zhuanHref('wei-01');
}

export function zhuanLabel(entry: ZhuanEntry): string {
  if (entry.kind === 'memorial') return entry.title;
  return `${entry.part}卷${entry.juan} · ${entry.title}`;
}

export function zhuanLinksForCharacter(characterId: string): ZhuanEntry[] {
  const ids = data.by_character[characterId] ?? [];
  return ids.map((id) => zhuanById(id)).filter((x): x is ZhuanEntry => Boolean(x));
}

/** 有本传走纪传；无专传才进演义人物页 */
export function personLayer(characterId: string): {
  layer: 'zhuan' | 'yanyi';
  href: string;
  title: string;
} {
  const bio = zhuanLinksForCharacter(characterId)[0];
  if (bio) {
    return {
      layer: 'zhuan',
      href: zhuanHref(bio.id),
      title: `陈寿本传 · ${zhuanLabel(bio)}`,
    };
  }
  return {
    layer: 'yanyi',
    href: `/sanguo/c/${encodeURIComponent(characterId)}?from=zhuan`,
    title: '三国志无专传 · 演义人物页（毛评本）',
  };
}

export function zhuanPartForCharacter(characterId: string): string | undefined {
  return zhuanLinksForCharacter(characterId)[0]?.part;
}

export function zhuanNeighbors(id: string): { prev?: ZhuanEntry; next?: ZhuanEntry } {
  const list = data.juan;
  const i = list.findIndex((j) => j.id === id);
  if (i < 0) return {};
  return {
    prev: i > 0 ? list[i - 1] : undefined,
    next: i < list.length - 1 ? list[i + 1] : undefined,
  };
}
