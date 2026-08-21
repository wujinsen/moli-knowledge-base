/** 聊斋志异 · 十二卷篇目索引（不改正文） */

import catalog from '../data/liaozhai.tales.json';

export interface LiaozhaiTaleRow {
  n: number;
  juan: number;
  title: string;
}

interface LiaozhaiTalesFile {
  tales: LiaozhaiTaleRow[];
}

const tales = (catalog as LiaozhaiTalesFile).tales;

const juanByN = new Map(tales.map((t) => [t.n, t.juan]));

export function juanForTale(n: number): number | undefined {
  return juanByN.get(n);
}

export type JuanGroup<T> = {
  juan: number;
  from: number;
  to: number;
  items: T[];
};

/** 按十二卷分组。缺卷次则退回 null（调用方用扁平列表）。 */
export function groupByTaleJuan<T extends { number: number }>(items: T[]): JuanGroup<T>[] | null {
  const map = new Map<number, T[]>();
  for (const item of items) {
    const j = juanByN.get(item.number);
    if (j == null) return null;
    const arr = map.get(j);
    if (arr) arr.push(item);
    else map.set(j, [item]);
  }
  if (map.size <= 1) return null;
  return [...map.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([juan, groupItems]) => {
      const nums = groupItems.map((x) => x.number);
      return {
        juan,
        from: Math.min(...nums),
        to: Math.max(...nums),
        items: groupItems,
      };
    });
}

export function juanOptionLabel(g: { juan: number; from: number; to: number }): string {
  return `卷${g.juan} · ${g.from}–${g.to}篇`;
}
