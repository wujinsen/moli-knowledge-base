/** 山海经 · 十八经按五部分组（不改正文） */

import catalog from '../data/shanhai.jing.json';

export interface ShanhaiJingRow {
  n: number;
  title: string;
  bu: string;
}

interface ShanhaiJingFile {
  jing: ShanhaiJingRow[];
}

const jing = (catalog as ShanhaiJingFile).jing;
const buByN = new Map(jing.map((j) => [j.n, j.bu]));

export type JingGroup<T> = {
  juan: number;
  bu: string;
  from: number;
  to: number;
  items: T[];
};

const BU_ORDER = ['山经', '海外经', '海内四经', '大荒经', '海内经'] as const;

/** 按五部分组。缺部则退回 null。 */
export function groupByJingBu<T extends { number: number }>(items: T[]): JingGroup<T>[] | null {
  const map = new Map<string, T[]>();
  for (const item of items) {
    const bu = buByN.get(item.number);
    if (bu == null) return null;
    const arr = map.get(bu);
    if (arr) arr.push(item);
    else map.set(bu, [item]);
  }
  if (map.size <= 1) return null;
  return BU_ORDER.filter((bu) => map.has(bu)).map((bu, i) => {
    const groupItems = map.get(bu)!;
    const nums = groupItems.map((x) => x.number);
    return {
      juan: i + 1,
      bu,
      from: Math.min(...nums),
      to: Math.max(...nums),
      items: groupItems,
    };
  });
}

export function jingBuOptionLabel(g: { bu: string; from: number; to: number }): string {
  if (g.from === g.to) return `${g.bu} · 第${g.from}经`;
  return `${g.bu} · ${g.from}–${g.to}经`;
}
