import { z } from 'zod';

/** Optional EN/JA strings; zh remains the canonical `name` / `summary` / body. */
export const localeTextSchema = z
  .object({
    en: z.string().optional(),
    ja: z.string().optional(),
  })
  .optional();

export type LocaleText = z.infer<typeof localeTextSchema>;
