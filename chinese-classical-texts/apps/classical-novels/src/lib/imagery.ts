/** 诗词意象 / 互文网络（纯函数，不含 astro:content） */

export type ImageryPhase = '欲起' | '聚敛' | '极盛' | '反噬' | '散尽';
export type ImageryTemperature = '冷' | '热';

export interface ImageryLink {
  target: string;
  target_kind: 'character' | 'imagery';
  predicate: string;
  inference: boolean;
  chapter?: number;
  note?: string;
  phase?: ImageryPhase;
  temperature?: ImageryTemperature;
}

export type ImageryLayer = '太虚' | '人间';

export interface ImageryData {
  id: string;
  subtype: string;
  title: string;
  text?: string;
  layer?: ImageryLayer;
  chapters: number[];
  characters: string[];
  links: ImageryLink[];
  tags?: string[];
  summary?: string;
}

export type ImageryEntry = { data: ImageryData };

export type ImageryNodeKind =
  | 'character'
  | 'judgment'
  | 'poem'
  | 'symbol'
  | 'flower_lot'
  | 'myth'
  | 'name_omen'
  | 'object_omen'
  | 'tune_omen'
  | 'alchemy'
  | 'place_omen';

export interface ImageryGraphNode {
  id: string;
  label: string;
  kind: ImageryNodeKind;
  size: number;
  layer?: ImageryLayer;
}

/** 跨层映射边（太虚↔人间）：投胎历劫 / 还泪 / 投影 / 归空 */
export const MAPPING_PREDICATES = new Set(['还泪', '历劫', '投影', '归彼大荒']);
/** 影身边：丫鬟为主子之影（晴雯→黛玉、袭人→宝钗） */
export const SHADOW_PREDICATES = new Set(['影身']);

export interface ImageryGraphEdge {
  source: string;
  target: string;
  predicate: string;
  inference: boolean;
  chapter?: number;
  note?: string;
  phase?: ImageryPhase;
  temperature?: ImageryTemperature;
}

export interface ImageryGraph {
  nodes: ImageryGraphNode[];
  edges: ImageryGraphEdge[];
}

export const SUBTYPE_LABEL: Record<string, string> = {
  myth: '神话本源',
  judgment: '判词',
  poem: '诗词',
  symbol: '象征',
  flower_lot: '花签',
  name_omen: '名字谶',
  object_omen: '物象谶',
  tune_omen: '曲牌宝卷',
  alchemy: '丹道意象',
  place_omen: '地名隐喻',
  character: '人物',
};

/** 示例链路（按书 slug 区分；图谱按 bookSlug 取对应链路） */
export const HIGHLIGHT_CHAINS: Record<string, { name: string; path: string[] }[]> = {
  honglou: [
    { name: '木石前盟：绛珠→黛玉', path: ['hl-myth-jiangzhu', '林黛玉', 'hl-s-zhu'] },
    { name: '顽石历劫→宝玉', path: ['hl-myth-stone', '贾宝玉', 'hl-s-yu'] },
    { name: '太虚→判词→黛玉', path: ['hl-myth-taixu', 'hl-j-01', '林黛玉'] },
    { name: '影身：晴雯→黛玉', path: ['晴雯', 'hl-s-furong', '林黛玉'] },
    { name: '影身：袭人→宝钗', path: ['袭人', '薛宝钗', 'hl-s-jin'] },
    { name: '金玉—钗黛', path: ['hl-s-yu', '贾宝玉', 'hl-s-jin', '薛宝钗'] },
    { name: '迎春—中山狼', path: ['hl-j-07', 'hl-p-19', '孙绍祖', '贾迎春'] },
  ],
  jinpingmei: [
    { name: '总纲：酒色财气→西门庆', path: ['jpm-tune-jiusecaiqi', '西门庆'] },
    { name: '聚敛：瓶→瓶儿→西门府', path: ['jpm-name-pinger', '李瓶儿', '西门庆'] },
    { name: '转折：雪狮子→瓶儿崩塌', path: ['jpm-obj-xueshizi', '李瓶儿', '西门庆'] },
    { name: '反噬：胡僧药→西门庆暴亡', path: ['jpm-obj-husengyao', '西门庆'] },
    { name: '散尽：陈经济败家', path: ['jpm-name-chenjingji', '陈经济', '西门庆'] },
  ],
  sanguo: [
    { name: '临江仙→分合古风', path: ['sgy-p-linjiangxian', 'sgy-p-c120-fenhe'] },
    { name: '短歌行→曹操', path: ['sgy-p-c048-duange', '曹操'] },
    { name: '斩华雄→关羽', path: ['sgy-p-c005-huaxiong', '关羽'] },
    { name: '华容义释', path: ['曹操', 'sgy-p-c050-huarong', '关羽'] },
    { name: '出师表诗→诸葛亮', path: ['sgy-p-c104-tangshi', '诸葛亮'] },
    { name: '空城抚琴', path: ['sgy-p-c095-kongcheng', '诸葛亮'] },
  ],
  xiyouji: [
    { name: '心猿→悟空（金）', path: ['xyj-dan-xinyuan', '孙悟空'] },
    { name: '意马→龙马', path: ['xyj-dan-yima', '白龙马'] },
    { name: '金木相克：心猿—木母', path: ['xyj-dan-xinyuan', 'xyj-dan-mumu', '猪八戒'] },
    { name: '黄婆调和金木', path: ['xyj-dan-huangpo', 'xyj-dan-xinyuan', 'xyj-dan-mumu'] },
    { name: '水火相济：心猿—意马', path: ['xyj-dan-xinyuan', 'xyj-dan-yima', '白龙马'] },
    { name: '婴儿火性：火焰山—红孩儿', path: ['xyj-place-huoyanshan', 'xyj-dan-yinger', '红孩儿'] },
    { name: '修心起点：灵台方寸山', path: ['xyj-place-lingtai', '孙悟空'] },
  ],
};

const NODE_SIZE: Record<string, number> = {
  character: 28,
  myth: 30,
  judgment: 22,
  poem: 20,
  symbol: 24,
  flower_lot: 20,
  name_omen: 24,
  object_omen: 24,
  tune_omen: 22,
  alchemy: 28,
  place_omen: 24,
};

function nodeKind(subtype: string | 'character'): ImageryGraphNode['kind'] {
  if (subtype === 'character') return 'character';
  return subtype as ImageryGraphNode['kind'];
}

function resolveTargetId(target: string, targetKind: string): string {
  return targetKind === 'imagery' ? target : target;
}

/** 从 imagery 实体 + 额外 JSON 边构建互文图 */
export function buildImageryGraph(
  items: ImageryEntry[],
  extraLinks: ImageryGraphEdge[] = [],
  labelById?: Map<string, string>,
): ImageryGraph {
  const nodeMap = new Map<string, ImageryGraphNode>();
  const edges: ImageryGraphEdge[] = [...extraLinks];
  const edgeKeys = new Set(extraLinks.map((e) => `${e.source}|${e.predicate}|${e.target}`));

  const resolveLabel = (id: string, fallback: string) =>
    labelById?.get(id) ?? items.find((i) => i.data.id === id)?.data.title ?? fallback;

  const resolveKind = (id: string, defaultKind: ImageryGraphNode['kind']): ImageryGraphNode['kind'] => {
    const item = items.find((i) => i.data.id === id);
    if (item) return nodeKind(item.data.subtype);
    if (id.startsWith('hl-') || id.startsWith('jpm-') || id.startsWith('xyj-')) return 'symbol';
    return defaultKind;
  };

  const addNode = (
    id: string,
    label: string,
    kind: ImageryGraphNode['kind'],
    layer?: ImageryLayer,
  ) => {
    const existing = nodeMap.get(id);
    if (!existing) {
      nodeMap.set(id, { id, label, kind, size: NODE_SIZE[kind] ?? 20, layer });
    } else if (layer && !existing.layer) {
      existing.layer = layer;
    }
  };

  for (const item of items) {
    const d = item.data;
    addNode(d.id, d.title, nodeKind(d.subtype), d.layer);
    for (const c of d.characters) {
      addNode(c, c, 'character', d.layer === '太虚' ? undefined : '人间');
    }
    for (const link of d.links) {
      const tid = resolveTargetId(link.target, link.target_kind);
      const tlabel = link.target_kind === 'imagery' ? resolveLabel(tid, link.target) : link.target;
      addNode(tid, tlabel, resolveKind(tid, link.target_kind === 'imagery' ? 'symbol' : 'character'));
      const edge: ImageryGraphEdge = {
        source: d.id,
        target: tid,
        predicate: link.predicate,
        inference: link.inference,
        chapter: link.chapter,
        note: link.note,
        phase: link.phase,
        temperature: link.temperature,
      };
      const key = `${edge.source}|${edge.predicate}|${edge.target}`;
      if (!edgeKeys.has(key)) {
        edges.push(edge);
        edgeKeys.add(key);
      }
    }
  }

  for (const e of extraLinks) {
    const sk = resolveKind(e.source, e.source.startsWith('hl-') || e.source.startsWith('jpm-') || e.source.startsWith('xyj-') ? 'symbol' : 'character');
    const tk = resolveKind(e.target, e.target.startsWith('hl-') || e.target.startsWith('jpm-') || e.target.startsWith('xyj-') ? 'symbol' : 'character');
    addNode(e.source, resolveLabel(e.source, e.source), sk);
    addNode(e.target, resolveLabel(e.target, e.target), tk);
  }

  // 修正 extra link 节点 label：用 items 里的 title
  for (const item of items) {
    const n = nodeMap.get(item.data.id);
    if (n) n.label = item.data.title;
  }

  return { nodes: [...nodeMap.values()], edges };
}

export function sortImagery(items: ImageryEntry[]): ImageryEntry[] {
  const order = [
    'myth', 'judgment', 'poem', 'symbol', 'flower_lot',
    'tune_omen', 'name_omen', 'object_omen',
    'alchemy', 'place_omen',
  ];
  return [...items].sort((a, b) => {
    const ia = order.indexOf(a.data.subtype);
    const ib = order.indexOf(b.data.subtype);
    if (ia !== ib) return ia - ib;
    return a.data.title.localeCompare(b.data.title, 'zh');
  });
}

export function subtypeLabel(subtype: string): string {
  return SUBTYPE_LABEL[subtype] ?? subtype;
}

export function chapterLabel(chapters: number[]): string {
  if (chapters.length === 0) return '—';
  if (chapters.length === 1) return `第${chapters[0]}回`;
  return `第${chapters[0]}–${chapters[chapters.length - 1]}回`;
}

function isImageryId(id: string): boolean {
  return id.startsWith('hl-') || id.startsWith('jpm-') || id.startsWith('xyj-') || id.startsWith('sgy-p-');
}

/** imagery id 前缀 → 书 slug */
export function imageryBookSlugFromId(id: string): string | null {
  if (id.startsWith('hl-')) return 'honglou';
  if (id.startsWith('jpm-')) return 'jinpingmei';
  if (id.startsWith('xyj-')) return 'xiyouji';
  if (id.startsWith('sgy-p-')) return 'sanguo';
  return null;
}

/** 意象或人物详情页 href（跨书 id 自动解析 slug） */
export function imageryEntityHref(id: string, fallbackBookSlug: string): string {
  const bookSlug = imageryBookSlugFromId(id);
  if (bookSlug) {
    return `/${bookSlug}/imagery/${id}`;
  }
  return `/${fallbackBookSlug}/c/${encodeURIComponent(id)}`;
}

export interface CrossBookImageryLink extends ImageryGraphEdge {
  crossBook?: boolean;
}

/** 某书 slug 相关的跨书边（source 或 target 属本书） */
export function crossBookEdgesForSlug(
  allLinks: CrossBookImageryLink[],
  bookSlug: string,
): CrossBookImageryLink[] {
  return allLinks.filter((e) => {
    const s = imageryBookSlugFromId(e.source);
    const t = imageryBookSlugFromId(e.target);
    return s === bookSlug || t === bookSlug;
  });
}

/** 详情页：与 entityId 相关的跨书边 → ImageryLink */
export function crossBookLinksForEntity(
  entityId: string,
  allLinks: CrossBookImageryLink[],
): ImageryLink[] {
  const out: ImageryLink[] = [];
  for (const e of allLinks) {
    if (e.source === entityId) {
      out.push({
        target: e.target,
        target_kind: isImageryId(e.target) ? 'imagery' : 'character',
        predicate: e.predicate,
        inference: e.inference,
        chapter: e.chapter,
        note: e.note ? `[跨书] ${e.note}` : '[跨书]',
        phase: e.phase,
        temperature: e.temperature,
      });
    } else if (e.target === entityId) {
      out.push({
        target: e.source,
        target_kind: isImageryId(e.source) ? 'imagery' : 'character',
        predicate: e.predicate,
        inference: e.inference,
        chapter: e.chapter,
        note: e.note ? `[跨书↩] ${e.note}` : '[跨书↩]',
        phase: e.phase,
        temperature: e.temperature,
      });
    }
  }
  return out;
}

/** 从 *.imagery-links.json 取出以 id 为 source 的额外边（详情页用） */
export function extraLinksFromJson(
  id: string,
  extra: ImageryGraphEdge[],
): ImageryLink[] {
  return extra
    .filter((e) => e.source === id)
    .map((e) => ({
      target: e.target,
      target_kind: isImageryId(e.target) ? 'imagery' as const : 'character' as const,
      predicate: e.predicate,
      inference: e.inference,
      chapter: e.chapter,
      note: e.note,
      phase: e.phase,
      temperature: e.temperature,
    }));
}
