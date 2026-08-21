/** 阅读单元：章回用「回」，聊斋用「篇」，三国志用「卷」，山海经用「经」。 */

export type ReaderUnit = '回' | '篇' | '卷' | '经';

export function readerUnitFor(bookOrSlug: string | undefined): ReaderUnit {
  if (bookOrSlug === '聊斋志异' || bookOrSlug === 'liaozhai') return '篇';
  if (bookOrSlug === '三国志' || bookOrSlug === 'sanguozhi') return '卷';
  if (bookOrSlug === '山海经' || bookOrSlug === 'shanhai') return '经';
  return '回';
}

export function ordinalLabel(n: number, unit: ReaderUnit = '回'): string {
  return `第${n}${unit}`;
}

export function i18nUnitKey(unit: ReaderUnit): 'chapterUnit' | 'taleUnit' | 'juanUnit' | 'jingUnit' {
  if (unit === '篇') return 'taleUnit';
  if (unit === '卷') return 'juanUnit';
  if (unit === '经') return 'jingUnit';
  return 'chapterUnit';
}
