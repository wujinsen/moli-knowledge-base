import { getCollection } from 'astro:content';
import chaptersIndex from '../data/chapters_index.json';
import { DEFAULT_EDITION } from './editions';
import { unionByKey } from './contentSnapshot';

export interface ChapterLite {
  book: string;
  number: number;
  title: string;
  edition: string;
}

function fromSnapshot(book: string): ChapterLite[] {
  const byEdition = chaptersIndex.books[book as keyof typeof chaptersIndex.books];
  if (!byEdition) return [];
  const out: ChapterLite[] = [];
  for (const [edition, items] of Object.entries(byEdition)) {
    for (const item of items) {
      out.push({
        book,
        number: item.number,
        title: item.title,
        edition,
      });
    }
  }
  return out.sort((a, b) => a.number - b.number || a.edition.localeCompare(b.edition));
}

function asLite(
  book: string,
  number: number,
  title: string,
  edition: string,
): ChapterLite {
  return { book, number, title, edition };
}

/** 列出某书全部回目元数据；store 无本书时回退 chapters_index.json */
export async function loadChapterList(book: string): Promise<ChapterLite[]> {
  const snap = fromSnapshot(book);
  try {
    const fromStore = await getCollection('chapters');
    if (fromStore.length > 0) {
      const ofBook = fromStore
        .filter((c) => c.data.book === book)
        .map((c) =>
          asLite(c.data.book, c.data.number, c.data.title, c.data.edition ?? DEFAULT_EDITION),
        );
      return unionByKey(ofBook, snap, (c) => `${c.edition}:${c.number}`).sort(
        (a, b) => a.number - b.number || a.edition.localeCompare(b.edition),
      );
    }
  } catch {
    /* content store unavailable */
  }
  return snap;
}

export function filterChaptersByEdition(chapters: ChapterLite[], edition: string): ChapterLite[] {
  return chapters.filter((c) => c.edition === edition);
}
