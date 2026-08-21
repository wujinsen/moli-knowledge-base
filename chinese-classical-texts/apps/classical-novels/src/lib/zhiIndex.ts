/** 三国演义 · 智计谱（纯函数，不含 astro:content） */

import { sagaPhaseForBook, SGY_SAGA_PHASES, type TimelinePhase } from './events';

export type StratagemOutcome = '成' | '败' | '混';
export type StratagemLayer = '史' | '演' | '史核演饰';
export type StratagemMoral = '义' | '术' | '混';

export interface ZhiRow {
  id: string;
  title: string;
  aliases: string[];
  chapters: number[];
  planner: string;
  characters: string[];
  locations: string[];
  kind: string;
  outcome: StratagemOutcome;
  layer: StratagemLayer;
  moral: StratagemMoral;
  related_event?: string;
  summary: string;
  phase: string;
  phaseLabel: string;
}

export interface ZhiData {
  total: number;
  phases: (TimelinePhase & { count: number })[];
  rows: ZhiRow[];
  stats: {
    by_outcome: Record<string, number>;
    by_layer: Record<string, number>;
    by_moral: Record<string, number>;
    by_kind: Record<string, number>;
    by_planner: [string, number][];
  };
  knownChars: string[];
}

export const OUTCOME_COLOR: Record<string, string> = {
  成: '#3d7a5a',
  败: '#8b3a3a',
  混: '#8a7048',
};

export const LAYER_COLOR: Record<string, string> = {
  史: '#4a6b8a',
  演: '#7a5a8a',
  史核演饰: '#5a6e7a',
};

export const MORAL_COLOR: Record<string, string> = {
  义: '#3d6b8a',
  术: '#8b5a3a',
  混: '#6a6a58',
};

export const LAYER_DESC: Record<string, string> = {
  史: '陈寿纪传或《通鉴》有核',
  演: '毛评本关目，不见于史传',
  史核演饰: '战事有史，计谋铺叙属演义',
};

export const MORAL_DESC: Record<string, string> = {
  义: '利民、讨贼、守盟——道制约术中的「智」',
  术: '害民、背信、美人作饵——权术',
  混: '除恶与不义手段缠在一起',
};

function countMap(values: string[]): Record<string, number> {
  const m: Record<string, number> = {};
  for (const v of values) {
    if (!v) continue;
    m[v] = (m[v] ?? 0) + 1;
  }
  return m;
}

export function buildZhiIndex(
  events: {
    data: {
      id: string;
      subtype: string;
      title: string;
      aliases?: string[];
      chapters?: number[];
      planner?: string;
      characters?: string[];
      locations?: string[];
      stratagem_kind?: string;
      outcome?: string;
      layer?: string;
      moral?: string;
      related_event?: string;
      summary?: string;
    };
  }[],
  knownChars: string[] = [],
  book = '三国演义',
): ZhiData {
  const rows: ZhiRow[] = events
    .filter((e) => e.data.subtype === 'stratagem')
    .map((e) => {
      const d = e.data;
      const ch = d.chapters?.[0] ?? 1;
      const phase = sagaPhaseForBook(book, ch);
      return {
        id: d.id,
        title: d.title,
        aliases: d.aliases ?? [],
        chapters: d.chapters ?? [],
        planner: d.planner ?? '',
        characters: d.characters ?? [],
        locations: d.locations ?? [],
        kind: d.stratagem_kind ?? '',
        outcome: (d.outcome as StratagemOutcome) || '混',
        layer: (d.layer as StratagemLayer) || '演',
        moral: (d.moral as StratagemMoral) || '混',
        related_event: d.related_event,
        summary: d.summary ?? '',
        phase: phase.key,
        phaseLabel: phase.label,
      };
    })
    .sort((a, b) => {
      const ca = a.chapters[0] ?? 999;
      const cb = b.chapters[0] ?? 999;
      if (ca !== cb) return ca - cb;
      return a.id.localeCompare(b.id, 'zh-CN');
    });

  const phaseCounts = SGY_SAGA_PHASES.map((p) => ({
    ...p,
    count: rows.filter((r) => r.phase === p.key).length,
  }));

  const plannerCounts = countMap(rows.map((r) => r.planner).filter(Boolean));
  const by_planner = Object.entries(plannerCounts).sort((a, b) => b[1] - a[1]);

  return {
    total: rows.length,
    phases: phaseCounts,
    rows,
    stats: {
      by_outcome: countMap(rows.map((r) => r.outcome)),
      by_layer: countMap(rows.map((r) => r.layer)),
      by_moral: countMap(rows.map((r) => r.moral)),
      by_kind: countMap(rows.map((r) => r.kind)),
      by_planner,
    },
    knownChars,
  };
}
