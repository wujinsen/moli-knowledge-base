/** 阅读单元：章回用「回」，聊斋用「篇」，三国志用「卷」，山海经用「经」，本草用「部」。 */

export type ReaderUnit = '回' | '篇' | '卷' | '经' | '部';

export function readerUnitFor(bookOrSlug: string | undefined): ReaderUnit {
  if (bookOrSlug === '聊斋志异' || bookOrSlug === 'liaozhai') return '篇';
  if (bookOrSlug === '三国志' || bookOrSlug === 'sanguozhi') return '卷';
  if (bookOrSlug === '山海经' || bookOrSlug === 'shanhai') return '经';
  if (bookOrSlug === '神农本草经' || bookOrSlug === 'bencao') return '部';
  if (bookOrSlug === '本草纲目' || bookOrSlug === 'gangmu') return '卷';
  return '回';
}

export function ordinalLabel(n: number, unit: ReaderUnit = '回'): string {
  return `第${n}${unit}`;
}

export function i18nUnitKey(unit: ReaderUnit): 'chapterUnit' | 'taleUnit' | 'juanUnit' | 'jingUnit' | 'buUnit' {
  if (unit === '篇') return 'taleUnit';
  if (unit === '卷') return 'juanUnit';
  if (unit === '经') return 'jingUnit';
  if (unit === '部') return 'buUnit';
  return 'chapterUnit';
}
