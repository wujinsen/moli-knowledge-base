import { messages } from './messages';
import type { BookSlug, SiteLocale } from './types';

export const LOCALE_STORAGE = 'kb-home-locale';
export const LOCALE_CHANGE_EVENT = 'kb-locale-change';
export const DEFAULT_LOCALE: SiteLocale = 'zh';

export const LOCALE_LABEL: Record<SiteLocale, string> = {
  zh: '中',
  en: 'EN',
  ja: '日',
};

export const HTML_LANG: Record<SiteLocale, string> = {
  zh: 'zh-CN',
  en: 'en',
  ja: 'ja',
};

export function getByPath(root: unknown, path: string): unknown {
  return path.split('.').reduce<unknown>((acc, part) => {
    if (acc && typeof acc === 'object' && part in (acc as Record<string, unknown>)) {
      return (acc as Record<string, unknown>)[part];
    }
    return undefined;
  }, root);
}

export function modulesLiveLabel(locale: SiteLocale, count: number): string {
  if (locale === 'en') return `${count} module${count === 1 ? '' : 's'} live`;
  if (locale === 'ja') return `${count} モジュール公開中`;
  return `${count} 个模块已上线`;
}

export function startReadingLabel(
  locale: SiteLocale,
  book: BookSlug,
  chapter: number,
  edition?: string,
): string {
  if (locale === 'en') {
    if (book === 'honglou' && edition === 'zhiben') return `Read · Zhiping ch. ${chapter}`;
    if (book === 'jinpingmei' && edition === 'cihua') return `Read · Cihua ed. ch. ${chapter}`;
    if (book === 'liaozhai') return `Read · tale ${chapter}`;
    if (book === 'shanhai') return `Read · classic ${chapter}`;
    if (book === 'bencao') return `Read · section ${chapter}`;
    if (book === 'gangmu') return `Read · juan ${chapter}`;
    return `Read · ch. ${chapter}`;
  }
  if (locale === 'ja') {
    if (book === 'honglou' && edition === 'zhiben') return `読む · 脂本第${chapter}回`;
    if (book === 'jinpingmei' && edition === 'cihua') return `読む · 詞話本第${chapter}回`;
    if (book === 'liaozhai') return `読む · 第${chapter}篇`;
    if (book === 'shanhai') return `読む · 第${chapter}経`;
    if (book === 'bencao') return `読む · 第${chapter}部`;
    if (book === 'gangmu') return `読む · 第${chapter}巻`;
    return `読む · 第${chapter}回`;
  }
  if (book === 'honglou' && edition === 'zhiben') return `开始阅读 · 脂本第${chapter}回`;
  if (book === 'jinpingmei' && edition === 'cihua') return `开始阅读 · 词话本第${chapter}回`;
  if (book === 'liaozhai') return `开始阅读 · 第${chapter}篇`;
  if (book === 'shanhai') return `开始阅读 · 第${chapter}经`;
  if (book === 'bencao') return `开始阅读 · 第${chapter}部`;
  if (book === 'gangmu') return `开始阅读 · 第${chapter}卷`;
  return `开始阅读 · 第${chapter}回`;
}

export function readLocale(): SiteLocale {
  if (typeof window === 'undefined') return DEFAULT_LOCALE;
  const raw = localStorage.getItem(LOCALE_STORAGE);
  if (raw === 'en' || raw === 'ja' || raw === 'zh') return raw;
  return DEFAULT_LOCALE;
}

export function storeLocale(locale: SiteLocale): void {
  localStorage.setItem(LOCALE_STORAGE, locale);
}

function applyLocaleTextFields(locale: SiteLocale): void {
  document.querySelectorAll<HTMLElement>('[data-locale-text]').forEach((el) => {
    const ds = el.dataset;
    const value = ds[locale] ?? ds.zh ?? '';
    if (value) el.textContent = value;
    const usingFallback =
      locale !== 'zh' && Boolean(ds.zh) && (!ds[locale] || ds[locale] === ds.zh);
    el.classList.toggle('locale-fallback', usingFallback);
  });
}

function applyLocaleBodies(locale: SiteLocale): void {
  document.querySelectorAll<HTMLElement>('[data-locale-article]').forEach((article) => {
    article.querySelectorAll<HTMLElement>('[data-locale-body]').forEach((el) => {
      const lang = el.dataset.localeBody as SiteLocale | undefined;
      const active = lang === locale;
      el.hidden = !active;
      el.classList.toggle('is-active', active);
    });
    const hasTranslation = article.querySelector(`[data-locale-body="${locale}"]`);
    const note = article.querySelector<HTMLElement>('[data-locale-fallback-note]');
    if (note) {
      note.hidden = locale === 'zh' || Boolean(hasTranslation);
    }
  });
}

export function applySiteLocale(locale: SiteLocale): void {
  const copy = messages[locale];
  document.documentElement.lang = HTML_LANG[locale];

  document.querySelectorAll<HTMLElement>('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (!key) return;
    if (el.childElementCount > 0) return;
    const value = getByPath(copy, key);
    if (typeof value === 'string') el.textContent = value;
  });

  document.querySelectorAll<HTMLElement>('[data-i18n-aria]').forEach((el) => {
    const key = el.dataset.i18nAria;
    if (!key) return;
    const value = getByPath(copy, key);
    if (typeof value === 'string') el.setAttribute('aria-label', value);
  });

  document.querySelectorAll<HTMLElement>('[data-i18n-modules]').forEach((el) => {
    const count = Number(el.dataset.i18nModules ?? '0');
    el.textContent = modulesLiveLabel(locale, count);
  });

  document.querySelectorAll<HTMLElement>('[data-i18n-items-extra]').forEach((el) => {
    const count = el.dataset.i18nItemsExtra ?? '0';
    const prefix = getByPath(copy, 'ui.itemsExtraPrefix');
    const suffix = getByPath(copy, 'ui.itemsExtraSuffix');
    if (typeof prefix === 'string' && typeof suffix === 'string') {
      el.textContent = `${prefix}${count}${suffix}`;
    }
  });

  document.querySelectorAll<HTMLElement>('[data-i18n-fold-hint]').forEach((el) => {
    const scope = el.closest('.catalog-fold-page');
    if (!scope) return;
    const anyOpen = [...scope.querySelectorAll('details.catalog-fold-group')].some(
      (d) => (d as HTMLDetailsElement).open,
    );
    el.hidden = anyOpen;
  });

  document.querySelectorAll<HTMLElement>('[data-i18n-reading]').forEach((el) => {
    const book = el.dataset.i18nBook as BookSlug;
    const chapter = Number(el.dataset.i18nChapter ?? '1');
    const edition = el.dataset.i18nEdition;
    if (book) el.textContent = startReadingLabel(locale, book, chapter, edition);
  });

  applyLocaleTextFields(locale);
  applyLocaleBodies(locale);

  const chapterPrefix = getByPath(copy, 'entity.chapterPrefix');
  const defaultSuffix = getByPath(copy, 'entity.chapterSuffix');
  if (typeof chapterPrefix === 'string' && typeof defaultSuffix === 'string') {
    const bookTheme = document.documentElement.getAttribute('data-book') ?? '';
    const suffix =
      bookTheme === 'liaozhai'
        ? (locale === 'en' ? '' : '篇')
        : bookTheme === 'sanguozhi'
          ? (locale === 'en' ? '' : '卷')
          : bookTheme === 'shanhai'
            ? (locale === 'en' ? '' : '经')
            : bookTheme === 'bencao'
              ? (locale === 'en' ? '' : '部')
              : bookTheme === 'gangmu'
                ? (locale === 'en' ? '' : '卷')
              : defaultSuffix;
    const prefix =
      locale === 'en' && bookTheme === 'liaozhai'
        ? 'Tale '
        : locale === 'en' && bookTheme === 'shanhai'
          ? 'Classic '
          : locale === 'en' && bookTheme === 'bencao'
            ? 'Section '
            : locale === 'en' && bookTheme === 'gangmu'
              ? 'Juan '
            : chapterPrefix;
    document.querySelectorAll<HTMLElement>('[data-i18n-chapter]').forEach((el) => {
      if (el.hasAttribute('data-i18n-reading') || el.closest('[data-i18n-reading]')) return;
      const n = el.dataset.i18nChapter;
      if (n) el.textContent = `${prefix}${n}${suffix}`;
    });
  }

  const searchPh = getByPath(copy, 'ui.searchPlaceholder');
  if (typeof searchPh === 'string') {
    document
      .querySelectorAll<HTMLInputElement>(
        '.pagefind-ui input[type="search"], input[data-i18n-search]',
      )
      .forEach((el) => {
        el.placeholder = searchPh;
      });
  }

  const pageTitle = document.body.dataset.pageTitle;
  if (pageTitle) {
    const localizedTitle =
      document.querySelector<HTMLElement>('[data-page-title-locale]')?.dataset[locale] ??
      document.querySelector<HTMLElement>('[data-page-title-locale]')?.dataset.zh ??
      pageTitle;
    document.title = `${localizedTitle} · ${copy.siteTitle}`;
  }

  document.dispatchEvent(new CustomEvent(LOCALE_CHANGE_EVENT, { detail: { locale } }));
}
