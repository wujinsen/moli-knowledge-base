import { getCollection, type CollectionEntry } from 'astro:content';
import { BOOKS_CATALOG, catalogBookBySlug } from './booksCatalog';

export type BookEntry = CollectionEntry<'books'>;

function catalogEntries(): BookEntry[] {
  return BOOKS_CATALOG.map((data) => ({
    id: `${data.slug}.md`,
    collection: 'books',
    data,
    body: '',
  })) as BookEntry[];
}

/**
 * 读取书目列表。优先 Astro content store；若 dev 下 data-store 写入失败导致空集合，回退静态 catalog。
 * features 与 BOOKS_CATALOG 取并集；catalog 里有而 store 没有的书（如新开的三国志）一并并入。
 */
export async function getBooks(): Promise<BookEntry[]> {
  try {
    const fromStore = await getCollection('books');
    if (fromStore.length > 0) {
      const merged = fromStore.map((entry) => {
        const cat = catalogBookBySlug(entry.data.slug);
        if (!cat) return entry;
        const storeFeatures = entry.data.features ?? [];
        const mergedFeatures = [...new Set([...storeFeatures, ...cat.features])];
        const unchanged =
          mergedFeatures.length === storeFeatures.length &&
          mergedFeatures.every((f) => storeFeatures.includes(f));
        if (unchanged) return entry;
        return {
          ...entry,
          data: { ...entry.data, features: mergedFeatures },
        } as BookEntry;
      });
      const seen = new Set(merged.map((e) => e.data.slug));
      return [...merged, ...catalogEntries().filter((e) => !seen.has(e.data.slug))];
    }
  } catch {
    /* content store unavailable */
  }
  return catalogEntries();
}
