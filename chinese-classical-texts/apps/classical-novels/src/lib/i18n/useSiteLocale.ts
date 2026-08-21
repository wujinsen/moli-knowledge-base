import { useEffect, useState } from 'react';
import {
  applySiteLocale,
  LOCALE_CHANGE_EVENT,
  readLocale,
  storeLocale,
} from './apply';
import type { SiteLocale } from './types';

export function useSiteLocale(): SiteLocale {
  const [locale, setLocale] = useState<SiteLocale>(() =>
    typeof window === 'undefined' ? 'zh' : readLocale(),
  );

  useEffect(() => {
    const onChange = (e: Event) => {
      const next = (e as CustomEvent<{ locale: SiteLocale }>).detail?.locale;
      if (next) setLocale(next);
    };
    document.addEventListener(LOCALE_CHANGE_EVENT, onChange);
    return () => document.removeEventListener(LOCALE_CHANGE_EVENT, onChange);
  }, []);

  return locale;
}

export function useSiteMessages() {
  const locale = useSiteLocale();
  // Dynamic import avoided — messages are static; tree-shake via direct import in callers.
  return { locale, readLocale, storeLocale, applySiteLocale };
}
