import { getByPath } from './apply';
import { messages } from './messages';
import type { SiteLocale } from './types';

export function t(locale: SiteLocale, path: string): string {
  const value = getByPath(messages[locale], path);
  return typeof value === 'string' ? value : path;
}
