/** 站内检索目录：只从 JSON 快照抽短字段，供 /search 在无 pagefind 时使用。 */

import charactersIndex from '../data/characters_index.json';
import topicsIndex from '../data/topics_index.json';
import locationsIndex from '../data/locations_index.json';
import itemsIndex from '../data/items_index.json';
import eventsIndex from '../data/events_index.json';
import chaptersIndex from '../data/chapters_index.json';
import { SLUG_BY_BOOK, type SnapshotIndex } from './contentSnapshot';
import { characterHref } from './sna';
import { readChapterPath, defaultEditionForBook } from './editions';
import { kindLabel, type ItemKind } from './itemsKind';
import { zhuanHref, zhuanLabel, type ZhuanEntry } from './sanguozhi';
import { peiHref } from './peiIndex';
import { pingHref } from './pingIndex';
import sanguozhi from '../data/sanguozhi.json';
import peiCatalog from '../data/sanguozhi.pei.json';
import pingCatalogJson from '../data/sanguozhi.ping.json';
import sagaCatalogJson from '../data/sanguozhi.saga.json';
import { sagaEventHref, sagaHref } from './zhuanSaga';
import type { SearchDoc } from './wikiSearch';

type CharRow = {
  id: string;
  type?: string;
  name: string;
  aliases?: string[];
  summary?: string;
  tags?: string[];
  book: string;
};

type TopicRow = {
  title: string;
  summary?: string;
  tags?: string[];
  book: string;
};

type LocRow = {
  id: string;
  name: string;
  aliases?: string[];
  summary?: string;
  tags?: string[];
  book: string;
};

type ItemRow = {
  id: string;
  name: string;
  summary?: string;
  tags?: string[];
  kind?: string;
  book: string;
};

type EventRow = {
  id: string;
  title: string;
  summary?: string;
  aliases?: string[];
  tags?: string[];
  book: string;
};

type ChapterRow = { number: number; title: string };

function walkBooks<T extends { book?: string }>(
  index: SnapshotIndex<T>,
  push: (slug: string, book: string, row: T) => void,
) {
  for (const [slug, pack] of Object.entries(index.books ?? {})) {
    const book = pack.book;
    for (const row of pack.entries ?? []) push(slug, book, row);
  }
}

function extra(...parts: (string | string[] | undefined)[]): string {
  return parts
    .flatMap((p) => (Array.isArray(p) ? p : p ? [p] : []))
    .filter(Boolean)
    .join(' ');
}

export function buildSearchCatalog(): SearchDoc[] {
  const docs: SearchDoc[] = [];

  walkBooks(charactersIndex as SnapshotIndex<CharRow>, (slug, book, row) => {
    docs.push({
      href: characterHref(slug, row.id),
      title: row.name,
      kind: row.type === 'monster' ? '妖怪' : '人物',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  walkBooks(topicsIndex as SnapshotIndex<TopicRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/topics/${encodeURIComponent(row.title)}`,
      title: row.title,
      kind: '主题',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.tags),
    });
  });

  walkBooks(locationsIndex as SnapshotIndex<LocRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/l/${encodeURIComponent(row.id)}`,
      title: row.name,
      kind: '地点',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  walkBooks(itemsIndex as SnapshotIndex<ItemRow>, (slug, book, row) => {
    const kind = (row.kind ?? 'artifact') as ItemKind;
    docs.push({
      href: `/${slug}/i/${encodeURIComponent(row.id)}`,
      title: row.name,
      kind: kindLabel(kind, book),
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.tags, kind),
    });
  });

  walkBooks(eventsIndex as SnapshotIndex<EventRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/e/${encodeURIComponent(row.id)}`,
      title: row.title,
      kind: '事件',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  const chapterBooks = (chaptersIndex as { books: Record<string, Record<string, ChapterRow[]>> }).books;
  for (const [book, editions] of Object.entries(chapterBooks ?? {})) {
    const slug = SLUG_BY_BOOK[book];
    if (!slug) continue;
    const ed = defaultEditionForBook(book);
    const rows = editions[ed] ?? Object.values(editions)[0] ?? [];
    for (const ch of rows) {
      docs.push({
        href: readChapterPath(slug, book, ch.number, ed),
        title: `第${ch.number}回 ${ch.title}`,
        kind: '回目',
        book,
        slug,
        summary: '',
        extra: `${ch.number} ${ed}`,
      });
    }
  }

  const juan = (sanguozhi as { juan: ZhuanEntry[] }).juan ?? [];
  for (const row of juan) {
    docs.push({
      href: zhuanHref(row.id),
      title: zhuanLabel(row),
      kind: '纪传',
      book: '三国志',
      slug: 'sanguozhi',
      summary: row.title,
      extra: extra(row.id, row.part, row.characters),
    });
  }

  const pei = peiCatalog as {
    notes: { id: string; title: string; kind: string; summary: string; cited?: string }[];
    seealso: { id: string; title: string; summary: string }[];
  };
  for (const n of pei.notes ?? []) {
    docs.push({
      href: peiHref({ tab: 'notes', kind: n.kind, focus: n.id }),
      title: n.title,
      kind: '裴注',
      book: '三国志',
      slug: 'sanguozhi',
      summary: n.summary,
      extra: extra(n.kind, n.cited, '裴注'),
    });
  }
  for (const s of pei.seealso ?? []) {
    docs.push({
      href: peiHref({ tab: 'seealso', focus: s.id }),
      title: s.title,
      kind: '互见',
      book: '三国志',
      slug: 'sanguozhi',
      summary: s.summary,
      extra: '纪传 互见',
    });
  }

  const ping = pingCatalogJson as {
    ping: { juan: string; title: string; part: string; excerpt: string }[];
  };
  docs.push({
    href: pingHref(),
    title: '评曰索引',
    kind: '评曰',
    book: '三国志',
    slug: 'sanguozhi',
    summary: '陈寿卷末史论，按魏蜀吴列。',
    extra: '评曰 史论',
  });
  for (const p of ping.ping ?? []) {
    docs.push({
      href: zhuanHref(p.juan),
      title: `评曰 · ${p.title}`,
      kind: '评曰',
      book: '三国志',
      slug: 'sanguozhi',
      summary: p.excerpt,
      extra: extra(p.part, '评曰'),
    });
  }

  const saga = sagaCatalogJson as {
    events: { id: string; title: string; summary: string; when?: string; caution?: string; phase?: string }[];
    note?: string;
  };
  docs.push({
    href: sagaHref(),
    title: '三国志 · 大事记',
    kind: '大事记',
    book: '三国志',
    slug: 'sanguozhi',
    summary: '陈寿纪传编年。不含桃园、华容、空城、七擒关目。',
    extra: extra('纲', saga.note, '编年'),
  });
  for (const e of saga.events ?? []) {
    docs.push({
      href: sagaEventHref(e.id),
      title: e.title,
      kind: '大事记',
      book: '三国志',
      slug: 'sanguozhi',
      summary: e.summary,
      extra: extra(e.id, e.when, e.phase, e.caution, '大事记'),
    });
  }

  return docs;
}
