import type { SiteLocale } from './types';
import type { LocaleText } from './schema';

export function pickLocaleText(
  zh: string | undefined,
  i18n: LocaleText | undefined,
  locale: SiteLocale,
): string | undefined {
  if (locale === 'zh') return zh;
  const translated = locale === 'en' ? i18n?.en : i18n?.ja;
  return translated?.trim() || zh;
}

export function localeTextAttrs(
  zh: string | undefined,
  i18n: LocaleText | undefined,
): Record<string, string> {
  const attrs: Record<string, string> = {
    'data-locale-text': '',
    'data-zh': zh ?? '',
  };
  if (i18n?.en) attrs['data-en'] = i18n.en;
  if (i18n?.ja) attrs['data-ja'] = i18n.ja;
  return attrs;
}
