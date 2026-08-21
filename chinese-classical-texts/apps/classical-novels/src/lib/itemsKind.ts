/** 名物类别：纯函数 / 常量，不依赖 astro:content，可安全用于客户端组件。 */

export type ItemKind = 'medicine' | 'dish' | 'costume' | 'custom' | 'artifact';

const KIND_LABEL: Record<ItemKind, string> = {
  medicine: '医药',
  dish: '饮食',
  costume: '服饰',
  custom: '民俗',
  artifact: '法宝',
};

export function kindLabel(kind: ItemKind, book?: string): string {
  if (kind === 'artifact' && (book === '三国演义' || book === 'sanguo')) return '名物';
  if (kind === 'custom' && (book === '三国演义' || book === 'sanguo')) return '职官';
  return KIND_LABEL[kind];
}

export function itemsIndexTitle(book: string): string {
  if (book === '西游记') return '法宝谱系';
  if (book === '三国演义') return '兵器名物';
  return '名物百科';
}
