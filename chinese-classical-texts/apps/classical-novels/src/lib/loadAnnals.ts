/** 三国志纪传：content store 优先，dev 未 sync 时读 annals 源文件，避免 /zhuan/:id 404。 */

import { getCollection, type CollectionEntry } from 'astro:content';

export type AnnalEntry = CollectionEntry<'annals'>;

export type AnnalData = AnnalEntry['data'];

export type AnnalPage = {
  data: AnnalData;
  html: string;
  fromStore: boolean;
};

const rawFiles = import.meta.glob('../content/annals/**/*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

function parseList(raw: string): string[] {
  const inner = raw.trim().replace(/^\[/, '').replace(/\]$/, '').trim();
  if (!inner) return [];
  return inner
    .split(',')
    .map((s) => s.trim().replace(/^['"]|['"]$/g, ''))
    .filter(Boolean);
}

function parseFrontmatter(raw: string): { data: AnnalData; html: string } {
  const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!m) throw new Error('annal missing frontmatter');
  const fm: Record<string, string> = {};
  for (const line of m[1].split(/\r?\n/)) {
    const i = line.indexOf(':');
    if (i < 0) continue;
    fm[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  const part = fm.part as AnnalData['part'];
  const data: AnnalData = {
    type: 'annal',
    work: '三国志',
    host: (fm.host as AnnalData['host']) ?? '三国演义',
    id: fm.id,
    kind: (fm.kind as AnnalData['kind']) ?? 'juan',
    juan: Number(fm.juan ?? 0),
    part,
    title: fm.title,
    edition: fm.edition,
    source: fm.source,
    characters: parseList(fm.characters ?? ''),
    summary: fm.summary,
  };
  return { data, html: m[2].trim() };
}

function fromFiles(): AnnalPage[] {
  return Object.values(rawFiles).map((raw) => {
    const { data, html } = parseFrontmatter(raw);
    return { data, html, fromStore: false };
  });
}

export async function loadAnnals(): Promise<AnnalPage[]> {
  const files = fromFiles();
  const fileHtml = new Map(files.map((p) => [p.data.id, p.html]));
  try {
    const fromStore = await getCollection('annals');
    if (fromStore.length > 0) {
      return fromStore.map((e) => ({
        data: e.data,
        html: fileHtml.get(e.data.id) || (e.body ?? '').trim(),
        fromStore: true,
      }));
    }
  } catch {
    /* content store unavailable */
  }
  return files;
}

export async function loadAnnal(id: string): Promise<AnnalPage | undefined> {
  const all = await loadAnnals();
  return all.find((e) => e.data.id === id);
}
