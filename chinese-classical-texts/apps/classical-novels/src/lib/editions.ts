/** 阅读版本与 URL（外层选版，章内不再切换） */

export const DEFAULT_EDITION = '程高本';

export const EDITION_SHORT: Record<string, string> = {
  程高本: '程高本',
  脂砚斋本: '脂本',
  词话本: '词话本',
  崇祯本: '崇祯本',
  张竹坡评本: '竹坡本',
  世德堂本: '世德堂本',
  通本: '通本',
  毛评本: '毛评本',
  嘉靖壬午本: '嘉靖本',
  百二十回全传: '百二十回',
  金圣叹七十回: '金批',
  十二卷本: '十二卷',
  百回本: '百回',
  四库郭璞注本: '郭注',
  殆知阁白文本: '白文',
};

/** 版本名 → URL 段 */
export const EDITION_SLUG: Record<string, string> = {
  程高本: 'chenggao',
  脂砚斋本: 'zhiben',
  词话本: 'cihua',
  崇祯本: 'chongzhen',
  张竹坡评本: 'zhupo',
  世德堂本: 'shide',
  通本: 'tongben',
  毛评本: 'maoping',
  嘉靖壬午本: 'jiajing',
  百二十回全传: 'quan120',
  金圣叹七十回: 'jinpi',
  十二卷本: 'juan12',
  百回本: 'baihui',
  四库郭璞注本: 'guozhu',
  殆知阁白文本: 'baiwen',
};

export const SLUG_TO_EDITION: Record<string, string> = Object.fromEntries(
  Object.entries(EDITION_SLUG).map(([name, slug]) => [slug, name]),
);

export const ZHIBEN_MAX = 80;
/** 金批楔子+七十回按全传回次对齐后的双栏上限（72 起金批无） */
export const JINPI_MAX = 71;

export function readerEditions(book: string): string[] {
  if (book === '红楼梦') return ['脂砚斋本', '程高本'];
  if (book === '金瓶梅') return ['词话本', '崇祯本', '张竹坡评本'];
  if (book === '西游记') return ['世德堂本', '通本'];
  if (book === '三国演义') return ['毛评本', '嘉靖壬午本'];
  if (book === '水浒传') return ['百二十回全传', '金圣叹七十回'];
  if (book === '聊斋志异') return ['十二卷本'];
  if (book === '封神演义') return ['百回本'];
  if (book === '山海经') return ['四库郭璞注本'];
  if (book === '神农本草经') return ['殆知阁白文本'];
  if (book === '本草纲目') return ['殆知阁白文本'];
  return [DEFAULT_EDITION];
}

export function hasMultipleEditions(book: string): boolean {
  return readerEditions(book).length > 1;
}

export function editionLabel(edition: string): string {
  return EDITION_SHORT[edition] ?? edition;
}

export function editionSlug(edition: string): string {
  return EDITION_SLUG[edition] ?? 'default';
}

export function editionFromSlug(slug: string): string | undefined {
  return SLUG_TO_EDITION[slug];
}

export function defaultEditionForBook(book: string): string {
  return readerEditions(book)[0] ?? DEFAULT_EDITION;
}

/** 某一回应使用的默认版本（脂本仅前 80 回） */
export function defaultEditionForChapter(book: string, chapter: number): string {
  if (book === '红楼梦' && chapter > ZHIBEN_MAX) return '程高本';
  if (book === '水浒传' && chapter > JINPI_MAX) return '百二十回全传';
  return defaultEditionForBook(book);
}

export function defaultEditionSlug(book: string): string {
  return editionSlug(defaultEditionForBook(book));
}

/** 阅读目录页 */
export function readIndexPath(slug: string, book: string, edition?: string): string {
  if (hasMultipleEditions(book)) {
    const ed = edition ?? defaultEditionForBook(book);
    return `/${slug}/read/${editionSlug(ed)}`;
  }
  return `/${slug}`;
}

/** 某一回阅读页 */
export function readChapterPath(
  slug: string,
  book: string,
  chapter: number,
  edition?: string,
): string {
  if (hasMultipleEditions(book)) {
    const ed = edition ?? defaultEditionForChapter(book, chapter);
    return `/${slug}/read/${editionSlug(ed)}/${chapter}`;
  }
  return `/${slug}/read/${chapter}`;
}

export function maxChapterForEdition(book: string, edition: string, bookTotal: number): number {
  if (edition === '脂砚斋本' && book === '红楼梦') return ZHIBEN_MAX;
  if (edition === '金圣叹七十回' && book === '水浒传') return JINPI_MAX;
  return bookTotal;
}

export function editionAvailable(book: string, chapter: number, edition: string): boolean {
  if (edition === '脂砚斋本' && book === '红楼梦') return chapter <= ZHIBEN_MAX;
  if (edition === '金圣叹七十回' && book === '水浒传') return chapter <= JINPI_MAX;
  return readerEditions(book).includes(edition);
}

/** 版本 Tab 副标题（书目 / 阅读外层） */
export function editionTabMeta(book: string, edition: string): string | undefined {
  if (book === '红楼梦') {
    if (edition === '脂砚斋本') return '前 80 回 · 含脂批 · 默认';
    if (edition === '程高本') return '120 回 · 通行本';
  }
  if (book === '金瓶梅') {
    if (edition === '词话本') return '100 回 · 最接近原貌 · 默认';
    if (edition === '崇祯本') return '100 回 · 文学加工版';
    if (edition === '张竹坡评本') return '100 回 · 含批语 · 影响最大';
  }
  if (book === '西游记') {
    if (edition === '世德堂本') return '100 回 · 万历金陵最早百回足本 · 默认';
    if (edition === '通本') return '100 回 · 殆知阁通行本 · 署吴承恩';
  }
  if (book === '三国演义') {
    if (edition === '毛评本') return '120 回对偶回目 · 临江仙 · 默认';
    if (edition === '嘉靖壬午本') return '240 则两则合一回对勘 · 近罗本';
  }
  if (book === '水浒传') {
    if (edition === '百二十回全传') return '120 回 · 田虎王庆后增 · 默认';
    if (edition === '金圣叹七十回') return '楔子+70 回按全传回次对齐 · 含金批';
  }
  return undefined;
}

/** 版本对勘：按书分 slug → [左版, 右版] */
export const COMPARE_PAIRS_BY_BOOK: Record<string, Record<string, { left: string; right: string; label: string }>> = {
  jinpingmei: {
    'cihua-chongzhen': { left: '词话本', right: '崇祯本', label: '词话 ↔ 崇祯' },
    'cihua-zhupo': { left: '词话本', right: '张竹坡评本', label: '词话 ↔ 竹坡' },
    'chongzhen-zhupo': { left: '崇祯本', right: '张竹坡评本', label: '崇祯 ↔ 竹坡' },
  },
  xiyouji: {
    'shide-tongben': { left: '世德堂本', right: '通本', label: '世德堂 ↔ 通本' },
  },
  honglou: {
    'zhiben-chenggao': { left: '脂砚斋本', right: '程高本', label: '脂本 ↔ 程高' },
  },
  sanguo: {
    'jiajing-maoping': { left: '嘉靖壬午本', right: '毛评本', label: '嘉靖 ↔ 毛评' },
  },
  shuihu: {
    'jinpi-quan120': { left: '金圣叹七十回', right: '百二十回全传', label: '金批 ↔ 全传' },
  },
};

/** 金瓶梅对勘组合（兼容旧引用） */
export const COMPARE_PAIRS = COMPARE_PAIRS_BY_BOOK.jinpingmei;
export type ComparePairSlug = string;

export function comparePairsFor(bookSlug: string): Record<string, { left: string; right: string; label: string }> {
  return COMPARE_PAIRS_BY_BOOK[bookSlug] ?? {};
}

export function comparePairSlugs(bookSlug: string): string[] {
  return Object.keys(comparePairsFor(bookSlug));
}

export function comparePairFromSlug(bookSlug: string, slug: string) {
  return comparePairsFor(bookSlug)[slug];
}

export function compareChapterPath(bookSlug: string, pairSlug: string, chapter: number): string {
  return `/${bookSlug}/compare/${pairSlug}/${chapter}`;
}

export function defaultComparePair(bookSlug: string): string {
  const slugs = comparePairSlugs(bookSlug);
  return slugs[0] ?? 'cihua-chongzhen';
}

/** 双栏对勘用尽后的单栏阅读版本 slug */
export function beyondDualEditionSlug(bookSlug: string): string {
  if (bookSlug === 'shuihu') return 'quan120';
  return 'chenggao';
}

export function beyondDualRowLabel(bookSlug: string): string {
  if (bookSlug === 'shuihu') return '全传后半（单栏；金批无）';
  return '程高续书（单栏）';
}

