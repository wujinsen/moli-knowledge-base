/** 三国演义地理战役地图：城墙、江河、阵营色、事件类型 */

export interface CampaignGeo {
  lat: number;
  lng: number;
}

export interface CampaignControl {
  chapter: number;
  faction: string;
  note?: string;
}

export type GeoErrorKind =
  | '政区概念错误'
  | '大小地名混淆'
  | '误用后代地名'
  | '古今地名混用'
  | '方位错乱'
  | '地名误植'
  | '地名混位'
  | '地名文字错讹';

export interface GeoLayers {
  novel?: string;
  shen?: string;
  today?: string;
}

export interface GeoErrorNote {
  kind: GeoErrorKind;
  summary: string;
  chapter?: number;
  source?: string;
}

export interface CampaignCity {
  id: string;
  name: string;
  aliases: string[];
  category: string;
  faction: string;
  geo: CampaignGeo;
  wallKm: number;
  summary: string;
  chapters: number[];
  firstAppear?: string;
  control: CampaignControl[];
  /** 小说 / 沈校 / 今地；不改正文、不改坐标 */
  geoLayers?: GeoLayers;
  geoErrors?: GeoErrorNote[];
}

export interface CampaignEvent {
  id: string;
  title: string;
  kind: CampaignEventKind;
  chapters: number[];
  locations: string[];
  characters: string[];
  mapRoute: string[];
  summary: string;
  tags: string[];
}

export type CampaignEventKind = '结义' | '会战' | '奇袭' | '攻城' | '计谋' | '外交' | '陨落';

export interface CampaignMapData {
  cities: CampaignCity[];
  events: CampaignEvent[];
}

export const FACTION_COLORS: Record<string, string> = {
  汉廷: '#d4af37',
  董卓: '#8b5a2b',
  吕布: '#ea580c',
  袁绍: '#64748b',
  袁术: '#94a3b8',
  刘表: '#a78bfa',
  曹操: '#3b82f6',
  曹魏: '#3b82f6',
  刘备: '#22c55e',
  蜀汉: '#22c55e',
  孙权: '#ef4444',
  东吴: '#ef4444',
  南蛮: '#14b8a6',
  公孙: '#38bdf8',
  司马: '#7c3aed',
  西晋: '#7c3aed',
  群雄: '#cbd5e1',
};

/** 底栏筛选：曹操/曹魏等同色，分开写会重复按钮 */
export const FACTION_FILTER_GROUPS: { id: string; match: string[] }[] = [
  { id: '汉廷', match: ['汉廷'] },
  { id: '董卓', match: ['董卓'] },
  { id: '吕布', match: ['吕布'] },
  { id: '袁绍', match: ['袁绍'] },
  { id: '袁术', match: ['袁术'] },
  { id: '刘表', match: ['刘表'] },
  { id: '曹操/曹魏', match: ['曹操', '曹魏'] },
  { id: '刘备/蜀汉', match: ['刘备', '蜀汉'] },
  { id: '孙权/东吴', match: ['孙权', '东吴'] },
  { id: '南蛮', match: ['南蛮'] },
  { id: '公孙', match: ['公孙'] },
  { id: '司马', match: ['司马', '西晋'] },
  { id: '群雄', match: ['群雄'] },
];

export const EVENT_KIND_COLORS: Record<CampaignEventKind, string> = {
  结义: '#fb923c',
  会战: '#ef4444',
  奇袭: '#f59e0b',
  攻城: '#a78bfa',
  计谋: '#38bdf8',
  外交: '#4ade80',
  陨落: '#94a3b8',
};

export function factionColor(faction: string): string {
  return FACTION_COLORS[faction] ?? '#cbd5e1';
}

export function eventKindFromTags(tags: string[]): CampaignEventKind {
  const kinds: CampaignEventKind[] = ['结义', '会战', '奇袭', '攻城', '计谋', '外交', '陨落'];
  return kinds.find((k) => tags.includes(k)) ?? '会战';
}

function hashId(id: string): number {
  let h = 2166136261;
  for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 16777619);
  return h >>> 0;
}

/** 不规则矩形城垣（东汉城池多为四方城墙 + 城门微凸） */
export function cityWallRing(city: CampaignCity): [number, number][] {
  const { lat, lng } = city.geo;
  const km = Math.max(city.wallKm, 0.8);
  const dLat = km / 111.2;
  const dLng = km / (111.2 * Math.cos((lat * Math.PI) / 180));
  const h = hashId(city.id);
  const stretch = 0.82 + (h % 17) / 80;
  const squat = 0.68 + ((h >> 5) % 13) / 70;
  const halfW = dLng * stretch;
  const halfH = dLat * squat;
  const gate = Math.min(halfW, halfH) * 0.18;
  const jitter = (n: number) => 1 + (((h >> n) & 7) - 3) * 0.012;
  const pts: [number, number][] = [
    [lat + halfH * jitter(1), lng - halfW * 0.35],
    [lat + halfH + gate * 0.4, lng],
    [lat + halfH * jitter(2), lng + halfW * 0.35],
    [lat + halfH * 0.35, lng + halfW * jitter(3)],
    [lat, lng + halfW + gate * 0.35],
    [lat - halfH * 0.35, lng + halfW * jitter(4)],
    [lat - halfH * jitter(5), lng + halfW * 0.35],
    [lat - halfH - gate * 0.3, lng],
    [lat - halfH * jitter(6), lng - halfW * 0.35],
    [lat - halfH * 0.35, lng - halfW * jitter(7)],
    [lat, lng - halfW - gate * 0.35],
    [lat + halfH * 0.35, lng - halfW * jitter(8)],
  ];
  pts.push(pts[0]);
  return pts;
}

export const RIVERS: { id: string; name: string; color: string; latlngs: [number, number][] }[] = [
  {
    id: '黄河',
    name: '黄河',
    color: '#c4a35a',
    latlngs: [
      [40.1, 106.8],
      [39.0, 110.2],
      [35.55, 110.45],
      [34.82, 112.6],
      [34.85, 114.3],
      [34.95, 115.8],
      [36.1, 117.8],
      [37.85, 118.85],
    ],
  },
  {
    id: '长江',
    name: '长江',
    color: '#4f8fbf',
    latlngs: [
      [31.05, 109.55],
      [30.72, 111.28],
      [30.35, 112.18],
      [29.73, 113.9],
      [30.55, 114.28],
      [30.5, 114.95],
      [29.72, 115.99],
      [31.95, 117.4],
      [32.06, 118.79],
      [32.2, 119.45],
    ],
  },
  {
    id: '汉水',
    name: '汉水',
    color: '#6aa8c9',
    latlngs: [
      [33.07, 107.02],
      [32.7, 108.9],
      [32.01, 112.12],
      [31.2, 113.4],
      [30.58, 114.3],
    ],
  },
  {
    id: '淮河',
    name: '淮河',
    color: '#7a9bb0',
    latlngs: [
      [32.7, 113.9],
      [32.32, 116.5],
      [32.45, 117.8],
      [33.3, 119.1],
    ],
  },
];

/** 中文注记底图（高德）。Carto Voyager 会把省名渲成拼音。 */
export const CAMPAIGN_BASEMAP = {
  url: 'https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
  options: {
    subdomains: '1234' as const,
    maxZoom: 18,
    minZoom: 3,
    attribution: '&copy; 高德地图',
  },
};

export function chaptersOfAppear(appearIn: string[]): number[] {
  return [
    ...new Set(
      appearIn
        .map((s) => {
          const m = s.match(/第(\d+)回/);
          return m ? Number(m[1]) : null;
        })
        .filter((n): n is number => n != null),
    ),
  ].sort((a, b) => a - b);
}

export function firstChapter(chapters: number[]): number {
  return chapters[0] ?? 1;
}

/** 第 N 回时该城归属（取 control 中 chapter≤N 的最后一条；无则回落静态 faction） */
export function factionAt(city: CampaignCity, chapter: number): string {
  const rows = city.control
    .filter((r) => r.chapter <= chapter)
    .sort((a, b) => a.chapter - b.chapter);
  if (rows.length === 0) return city.faction;
  return rows[rows.length - 1].faction;
}

export function controlNoteAt(city: CampaignCity, chapter: number): string | undefined {
  const rows = city.control.filter((r) => r.chapter <= chapter);
  return rows[rows.length - 1]?.note;
}

export function flippedThisChapter(city: CampaignCity, chapter: number): CampaignControl | undefined {
  const hits = city.control.filter((r) => r.chapter === chapter);
  return hits[hits.length - 1];
}
