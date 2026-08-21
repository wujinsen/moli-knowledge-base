import { readChapterPath } from './editions';

export interface PortraitSource {
  chapter: number;
  quote: string;
}

export interface PortraitSlide {
  id: string;
  src: string;
  alt: string;
  scene: string;
  label?: string;
  costume?: string;
  chapter: number;
  quote: string;
}

export interface CharacterPortrait {
  src?: string;
  alt?: string;
  credit: string;
  edition?: string;
  sources?: PortraitSource[];
  slides?: PortraitSlide[];
}

type PortraitCatalog = {
  book: string;
  portraits: Record<string, CharacterPortrait>;
};

const catalogs: Record<string, PortraitCatalog> = {};

const modules = import.meta.glob('../data/*.portraits.json', { eager: true });
for (const [path, mod] of Object.entries(modules)) {
  const data = (mod as { default?: PortraitCatalog }).default ?? (mod as PortraitCatalog);
  const slug = path.match(/\/([a-z]+)\.portraits\.json$/)?.[1];
  if (slug && data?.portraits) catalogs[slug] = data;
}

export function portraitFor(bookSlug: string, id: string): CharacterPortrait | undefined {
  return catalogs[bookSlug]?.portraits[id];
}

export function portraitSourceHref(bookSlug: string, book: string, src: PortraitSource, edition?: string): string {
  return readChapterPath(bookSlug, book, src.chapter, edition);
}

export function portraitSlides(portrait: CharacterPortrait): PortraitSlide[] {
  if (portrait.slides && portrait.slides.length > 0) return portrait.slides;
  if (!portrait.src) return [];
  const first = portrait.sources?.[0];
  return [
    {
      id: 'main',
      src: portrait.src,
      alt: portrait.alt || '',
      scene: portrait.credit,
      chapter: first?.chapter ?? 0,
      quote: portrait.sources?.map((s) => s.quote).join('；') ?? '',
    },
  ];
}
