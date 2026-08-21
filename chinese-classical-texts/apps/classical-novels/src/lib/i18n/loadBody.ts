import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import fs from 'node:fs';
import path from 'node:path';

export type I18nBodyKind =
  | 'characters'
  | 'topics'
  | 'locations'
  | 'dishes'
  | 'medicines'
  | 'costumes'
  | 'customs'
  | 'artifacts'
  | 'imagery'
  | 'events';

const ROOT = path.join(process.cwd(), 'src/content-i18n');

let processor: Awaited<ReturnType<typeof createMarkdownProcessor>> | undefined;

async function getProcessor() {
  if (!processor) processor = await createMarkdownProcessor();
  return processor;
}

function stripFrontmatter(raw: string): string {
  if (!raw.startsWith('---')) return raw;
  const end = raw.indexOf('\n---', 3);
  if (end === -1) return raw;
  return raw.slice(end + 4).replace(/^\s*\n/, '');
}

export function i18nBodyPath(
  locale: 'en' | 'ja',
  kind: I18nBodyKind,
  book: string,
  id: string,
): string {
  return path.join(ROOT, locale, kind, book, `${id}.md`);
}

export function i18nBodyExists(
  locale: 'en' | 'ja',
  kind: I18nBodyKind,
  book: string,
  id: string,
): boolean {
  return fs.existsSync(i18nBodyPath(locale, kind, book, id));
}

export async function renderI18nBodyHtml(
  locale: 'en' | 'ja',
  kind: I18nBodyKind,
  book: string,
  id: string,
): Promise<string | undefined> {
  const file = i18nBodyPath(locale, kind, book, id);
  if (!fs.existsSync(file)) return undefined;
  const raw = fs.readFileSync(file, 'utf-8');
  const body = stripFrontmatter(raw);
  if (!body.trim()) return undefined;
  const md = await getProcessor();
  const { code } = await md.render(body);
  return code;
}
