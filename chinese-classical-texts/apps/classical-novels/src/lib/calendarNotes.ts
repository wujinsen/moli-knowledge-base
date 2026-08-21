import calendarJson from '../data/三国演义.calendar.json';

export interface CalendarNote {
  chapter: number;
  novel: string;
  kind: '望日' | '干支' | '年号';
  layer: '演' | '演饰' | '史核演饰';
  note: string;
}

export interface CalendarIndex {
  book: string;
  slug: string;
  title: string;
  note: string;
  notes: CalendarNote[];
}

const INDEX = calendarJson as CalendarIndex;

export function calendarNotesForChapter(bookSlug: string, chapter: number): CalendarNote[] {
  if (bookSlug !== INDEX.slug) return [];
  return INDEX.notes.filter((n) => n.chapter === chapter);
}

export function getCalendarIndex(bookSlug: string): CalendarIndex | null {
  if (bookSlug !== INDEX.slug) return null;
  return INDEX;
}
