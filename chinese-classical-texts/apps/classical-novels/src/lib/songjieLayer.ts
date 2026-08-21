import songjieJson from '../data/三国演义.songjie.json';

export interface SongjieCorridor {
  id: string;
  title: string;
  href: string;
  note: string;
}

export interface SongjieSite {
  id: string;
  place: string;
  belt: string;
  title: string;
  why: string;
  novel: string;
  history: string;
}

export interface SongjieIndex {
  book: string;
  slug: string;
  title: string;
  quote: string;
  note: string;
  corridors: SongjieCorridor[];
  sites: SongjieSite[];
}

const INDEX = songjieJson as SongjieIndex;

export function getSongjieLayer(bookSlug: string): SongjieIndex | null {
  if (bookSlug !== INDEX.slug) return null;
  return INDEX;
}

export function songjieByPlace(index: SongjieIndex): Map<string, SongjieSite> {
  return new Map(index.sites.map((s) => [s.place, s]));
}
