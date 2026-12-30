/** 书目 slug ↔ 中文名，供 JSON 快照回退共用 */
export const SLUG_BY_BOOK: Record<string, string> = {
  红楼梦: 'honglou',
  金瓶梅: 'jinpingmei',
  西游记: 'xiyouji',
  三国演义: 'sanguo',
  水浒传: 'shuihu',
  聊斋志异: 'liaozhai',
  封神演义: 'fengshen',
  山海经: 'shanhai',
  神农本草经: 'bencao',
  本草纲目: 'gangmu',
};

export type SnapshotBook<T> = {
  book: string;
  slug: string;
  count: number;
  entries: T[];
};

export type SnapshotIndex<T> = {
  generated_by: string;
  books: Record<string, SnapshotBook<T>>;
};

export function snapshotEntries<T>(
  index: SnapshotIndex<T>,
  book: string,
): T[] {
  const slug = SLUG_BY_BOOK[book];
  if (!slug) return [];
  return index.books[slug]?.entries ?? [];
}

export function wrapEntry<T>(
  collection: string,
  id: string,
  data: T,
): { id: string; collection: string; data: T; body: string } {
  return { id, collection, data, body: '' };
}

/** store 有他书、本书尚未 sync 时，用快照补上（新开书图鉴空白的根因） */
export function unionByKey<T>(
  primary: T[],
  extra: T[],
  key: (row: T) => string,
): T[] {
  if (extra.length === 0) return primary;
  if (primary.length === 0) return extra;
  const byKey = new Map(primary.map((row) => [key(row), row]));
  for (const row of extra) {
    const k = key(row);
    if (!byKey.has(k)) byKey.set(k, row);
  }
  return [...byKey.values()];
}
