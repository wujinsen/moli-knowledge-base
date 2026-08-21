import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { graphLabelsFor } from '../lib/i18n/graph-labels';
import { useSiteLocale } from '../lib/i18n/useSiteLocale';
// 布局/底栏/链接改动验收：见 AGENTS.md §5.7 与 docs/关系图谱-前端布局规范.md（三步：全图可见 → 选中不空白 → 人物页 200）
import { echarts, type EChartsOption } from '../lib/echartsCore';
import { factionColor, relationColor, graphTheme } from '../lib/graphTheme';
import { relationGraphForSlug } from '../lib/relations';
import { chainEventsForCharacter } from '../lib/chainIndex';
import { chainEventHref, silverEventHref } from '../lib/chain';
import { characterHref, maxBetweenness, snaFocusHref, snaMetricsMap, type SnaMetric } from '../lib/sna';
import {
  graphFactionBuckets,
  graphOfficeBuckets,
  graphStratumBuckets,
  hasGraphOffice,
  hasGraphStratum,
  resolveGraphOffice,
  resolveGraphStratum,
} from '../lib/bestiaryGroups';

interface Node {
  id: string;
  type: string;
  faction: string;
  weight?: number;
  chapter?: number;
  summary?: string;
  variantIds?: string[];
}
interface Edge {
  source: string;
  target: string;
  type: string;
  contradiction?: boolean;
  inference?: boolean;
}
interface Props {
  bookSlug: string;
}

type SizeMode = 'weight' | 'betweenness' | 'degree';
type GraphFilterMode = 'all' | 'stratum' | 'office' | 'faction';

function bucketKey(mode: GraphFilterMode, bookSlug: string, n: Node): string {
  if (mode === 'faction') return n.faction;
  if (mode === 'office') return resolveGraphOffice(n.id);
  return resolveGraphStratum(bookSlug, n.id, n.faction);
}

function nodeSize(
  n: Node,
  mode: SizeMode,
  sna: SnaMetric | undefined,
  bcMax: number,
): number {
  if (mode === 'betweenness' && sna) return 20 + (sna.betweenness / bcMax) * 38;
  if (mode === 'degree' && sna) return 20 + sna.degree_norm * 42;
  return 22 + (n.weight ?? 30) * 0.45;
}

function shouldShowLabel(
  n: Node,
  mode: SizeMode,
  sna: SnaMetric | undefined,
  ctx: {
    dimmed: boolean;
    highlighted: boolean;
    isSelected: boolean;
    inFocus: boolean;
    factionLeader: boolean;
  },
): boolean {
  if (ctx.dimmed) return false;
  if (ctx.highlighted || ctx.isSelected || ctx.inFocus || ctx.factionLeader) return true;
  if (mode === 'weight') return (n.weight ?? 0) >= LABEL_WEIGHT_MIN;
  if (!sna) return false;
  if (mode === 'betweenness') return (sna.betweenness_rank ?? 99) <= 15;
  return (sna.degree_rank ?? 99) <= 15;
}

function neighborSet(nodeId: string, edges: Edge[]): Set<string> {
  const set = new Set<string>([nodeId]);
  for (const e of edges) {
    if (e.source === nodeId) set.add(e.target);
    if (e.target === nodeId) set.add(e.source);
  }
  return set;
}

function circularCoords(index: number, total: number, radius = 280): { x: number; y: number } {
  const angle = (2 * Math.PI * index) / Math.max(total, 1);
  return { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius };
}

/** 筛选/小图：节点居中紧凑排布，避免单阵营仍落在外环半径 560 处导致画布空白 */
function compactClusterLayout(nodes: Node[]): Map<string, { x: number; y: number }> {
  const sorted = [...nodes].sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0));
  const radius = Math.max(64, Math.min(220, sorted.length * 16));
  const map = new Map<string, { x: number; y: number }>();
  sorted.forEach((n, i) => {
    map.set(n.id, circularCoords(i, sorted.length, radius));
  });
  return map;
}

function layoutForVisibleNodes(nodes: Node[], focused: boolean): Map<string, { x: number; y: number }> {
  if (nodes.length === 0) return new Map();
  if (focused || nodes.length <= 28) return compactClusterLayout(nodes);
  return clusterLayout(nodes);
}

function focusedZoom(nodeCount: number): number {
  if (nodeCount <= 3) return 1.85;
  if (nodeCount <= 10) return 1.45;
  if (nodeCount <= 20) return 1.2;
  return 1.05;
}

/** 阵营聚类布局系数 */
const CLUSTER_RING_RADIUS = 560;
const CLUSTER_INNER_MIN = 44;
const CLUSTER_INNER_SCALE = 18;
/** ≤此人数的阵营并入「其他地点」，避免 40+ 单点占满外环 */
const MINOR_FACTION_MAX = 3;
const OTHER_FACTION_BUCKET = '其他地点';
/** 默认显示标签的 weight 阈值 */
const LABEL_WEIGHT_MIN = 60;

function factionLayoutKey(faction: string, memberCount: number): string {
  return memberCount <= MINOR_FACTION_MAX ? OTHER_FACTION_BUCKET : faction;
}

/**
 * 阵营聚类：小阵营合并；扇区宽度按 √人数 分配；簇半径受弧长约束。
 */
function clusterLayout(nodes: Node[]): Map<string, { x: number; y: number }> {
  const rawCounts = new Map<string, number>();
  for (const n of nodes) rawCounts.set(n.faction, (rawCounts.get(n.faction) ?? 0) + 1);

  const byFaction = new Map<string, Node[]>();
  for (const n of nodes) {
    const key = factionLayoutKey(n.faction, rawCounts.get(n.faction) ?? 1);
    if (!byFaction.has(key)) byFaction.set(key, []);
    byFaction.get(key)!.push(n);
  }

  const groups = [...byFaction.entries()].sort((a, b) => b[1].length - a[1].length);
  const totalArcWeight = groups.reduce((s, [, arr]) => s + Math.sqrt(arr.length), 0);
  const golden = 2.399963229728653;
  const map = new Map<string, { x: number; y: number }>();
  let angleCursor = -Math.PI / 2;

  for (const [, arr] of groups) {
    const wedge = (2 * Math.PI * Math.sqrt(arr.length)) / Math.max(totalArcWeight, 1);
    const midAngle = angleCursor + wedge / 2;
    angleCursor += wedge;

    const cx = Math.cos(midAngle) * CLUSTER_RING_RADIUS;
    const cy = Math.sin(midAngle) * CLUSTER_RING_RADIUS;
    const sorted = [...arr].sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0));
    const arcBudget = wedge * CLUSTER_RING_RADIUS * 0.38;
    const innerR = Math.min(
      arcBudget,
      Math.max(CLUSTER_INNER_MIN, Math.sqrt(sorted.length) * CLUSTER_INNER_SCALE),
    );

    sorted.forEach((n, i) => {
      const r = i === 0 ? 0 : innerR * Math.sqrt(i / sorted.length);
      const a = i * golden;
      map.set(n.id, { x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r });
    });
  }
  return map;
}

/** 各阵营 weight 最高者，用于默认显示簇心标签 */
function factionLeaderIds(nodes: Node[]): Set<string> {
  const byFaction = new Map<string, Node[]>();
  for (const n of nodes) {
    if (!byFaction.has(n.faction)) byFaction.set(n.faction, []);
    byFaction.get(n.faction)!.push(n);
  }
  const leaders = new Set<string>();
  for (const arr of byFaction.values()) {
    const top = [...arr].sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0))[0];
    if (top) leaders.add(top.id);
  }
  return leaders;
}

function forceSettings(nodeCount: number, edgeCount: number) {
  const avgDegree = edgeCount / Math.max(nodeCount, 1);
  // 边多的大图需要更强斥力、更弱引力，否则切回力导向会塌缩到中心
  const repulsion = Math.min(900, Math.max(220, nodeCount * (avgDegree > 4 ? 2.8 : 2)));
  return {
    repulsion,
    gravity: 0.03,
    edgeLength: nodeCount > 80 ? [90, 200] : [70, 150],
    friction: 0.55,
  };
}

export default function RelationGraph({ bookSlug }: Props) {
  const locale = useSiteLocale();
  const gl = graphLabelsFor(locale);
  const data = useMemo(() => relationGraphForSlug(bookSlug), [bookSlug]);
  const gt = useMemo(() => graphTheme(bookSlug), [bookSlug]);
  const snaMap = useMemo(() => snaMetricsMap(bookSlug), [bookSlug]);
  const bcMax = useMemo(() => maxBetweenness(bookSlug), [bookSlug]);
  const hasSna = snaMap.size > 0;
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const layoutPositionsRef = useRef<Map<string, { x: number; y: number }>>(new Map());
  /** 区分点击与拖拽/平移，避免松手时误触节点选中 */
  const pointerRef = useRef({ moved: false, x: 0, y: 0 });

  const [chartReady, setChartReady] = useState(false);
  const [chartError, setChartError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [filterMode, setFilterMode] = useState<GraphFilterMode>('all');
  const [activeBuckets, setActiveBuckets] = useState<Set<string>>(new Set());
  const [physics, setPhysics] = useState(true);
  const [sizeMode, setSizeMode] = useState<SizeMode>('weight');
  const [expandedEdgeTypes, setExpandedEdgeTypes] = useState<Set<string>>(new Set());

  useEffect(() => {
    const focus = new URLSearchParams(window.location.search).get('focus');
    if (focus && data.nodes.some((n) => n.id === focus)) {
      setSelectedId(focus);
      setQuery(focus);
      setFilterMode('all');
      setActiveBuckets(new Set());
    }
  }, [data.nodes]);

  const showStratum = hasGraphStratum(bookSlug);
  const showOffice = hasGraphOffice(bookSlug);
  const stratumBuckets = useMemo(
    () => graphStratumBuckets(bookSlug, data.nodes),
    [bookSlug, data.nodes],
  );
  const officeBuckets = useMemo(
    () => (showOffice ? graphOfficeBuckets(data.nodes) : []),
    [showOffice, data.nodes],
  );
  const { top: topFactions, rest: restFactions } = useMemo(
    () => graphFactionBuckets(data.nodes, 12),
    [data.nodes],
  );
  const factions = useMemo(
    () => [...new Set(data.nodes.map((n) => n.faction))],
    [data.nodes],
  );

  const visibleNodes = useMemo(() => {
    if (filterMode === 'all' || activeBuckets.size === 0) return data.nodes;
    return data.nodes.filter((n) => activeBuckets.has(bucketKey(filterMode, bookSlug, n)));
  }, [data.nodes, filterMode, activeBuckets, bookSlug]);
  const isFocusedView = filterMode !== 'all' && activeBuckets.size > 0;
  const visibleIds = useMemo(() => new Set(visibleNodes.map((n) => n.id)), [visibleNodes]);
  const visibleEdges = useMemo(
    () => data.edges.filter((e) => visibleIds.has(e.source) && visibleIds.has(e.target)),
    [data.edges, visibleIds],
  );

  const clusterPositions = useMemo(
    () => layoutForVisibleNodes(visibleNodes, isFocusedView),
    [visibleNodes, isFocusedView],
  );
  const factionLeaders = useMemo(() => factionLeaderIds(visibleNodes), [visibleNodes]);

  const selectedNode = selectedId ? data.nodes.find((n) => n.id === selectedId) : null;
  const chainEvents = useMemo(
    () =>
      selectedNode && selectedNode.type !== 'topic'
        ? chainEventsForCharacter(bookSlug, selectedNode.id)
        : [],
    [bookSlug, selectedNode],
  );
  const selectedSna = selectedNode && selectedNode.type !== 'topic' ? snaMap.get(selectedNode.id) : undefined;
  const selectedEdges = useMemo(
    () =>
      selectedId
        ? visibleEdges.filter((e) => e.source === selectedId || e.target === selectedId)
        : [],
    [selectedId, visibleEdges],
  );

  const groupedSelectedEdges = useMemo(() => {
    if (!selectedNode) return [];
    const map = new Map<
      string,
      { target: string; inference?: boolean; contradiction?: boolean }[]
    >();
    for (const e of selectedEdges) {
      const other = e.source === selectedNode.id ? e.target : e.source;
      if (!map.has(e.type)) map.set(e.type, []);
      map.get(e.type)!.push({
        target: other,
        inference: e.inference,
        contradiction: e.contradiction,
      });
    }
    return [...map.entries()]
      .map(([type, items]) => ({
        type,
        items: [...items].sort((a, b) => a.target.localeCompare(b.target, 'zh-CN')),
      }))
      .sort((a, b) => b.items.length - a.items.length);
  }, [selectedEdges, selectedNode]);

  useEffect(() => {
    if (!selectedId) {
      setExpandedEdgeTypes(new Set());
      return;
    }
    const edges = visibleEdges.filter((e) => e.source === selectedId || e.target === selectedId);
    const typeCounts = new Map<string, number>();
    for (const e of edges) {
      typeCounts.set(e.type, (typeCounts.get(e.type) ?? 0) + 1);
    }
    const auto = new Set<string>();
    for (const [type, count] of typeCounts) {
      if (count <= 4) auto.add(type);
    }
    if (auto.size === 0) {
      const top = [...typeCounts.entries()].sort((a, b) => b[1] - a[1])[0];
      if (top) auto.add(top[0]);
    }
    setExpandedEdgeTypes(auto);
  }, [selectedId, visibleEdges]);

  const toggleEdgeType = (type: string) => {
    setExpandedEdgeTypes((prev) => {
      const next = new Set(prev);
      if (next.has(type)) next.delete(type);
      else next.add(type);
      return next;
    });
  };

  const buildOption = useCallback((): EChartsOption => {
    const focusNeighbors = selectedId ? neighborSet(selectedId, visibleEdges) : null;
    const q = query.trim().toLowerCase();

    const categories = factions.map((f, i) => ({
      name: f,
      itemStyle: { color: factionColor(i) },
    }));

    return {
      backgroundColor: 'transparent',
      animation: !physics,
      animationDuration: physics ? 0 : 1200,
      animationEasing: 'cubicOut',
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(15, 23, 42, 0.92)',
        borderColor: gt.accentLine,
        borderWidth: 1,
        textStyle: { color: '#e2e8f0', fontSize: 13 },
        formatter: (p: unknown) => {
          const params = p as { dataType?: string; data?: Record<string, unknown> };
          if (params.dataType === 'edge') {
            const d = params.data ?? {};
            const relType = typeof d.type === 'string' ? d.type : '关系';
            const tags = [d.inference ? '推论' : null, d.contradiction ? '矛盾' : null]
              .filter(Boolean)
              .join(' · ');
            return `<strong>${d.source}</strong> — ${relType} — <strong>${d.target}</strong>${tags ? `<br/><span style="color:${gt.accent}">${tags}</span>` : ''}`;
          }
          const d = params.data ?? {};
          if (d.nodeType === 'topic') {
            const hint =
              bookSlug === 'jinpingmei'
                ? '词话/崇祯/竹坡版本差异'
                : '脂评/探佚与程高本分歧';
            const summary = d.summary ? `<br/>${d.summary}` : '';
            return `<strong style="font-size:15px">${d.name}</strong><br/><span style="color:${gt.accent}">版本异文议题</span><br/>${hint}${summary}`;
          }
          return `<strong style="font-size:15px">${d.name}</strong><br/>${
            showOffice
              ? `职司：${resolveGraphOffice(String(d.name ?? ''))}<br/>`
              : ''
          }${
            showStratum
              ? `圈层：${resolveGraphStratum(bookSlug, String(d.name ?? ''), String(d.faction ?? ''))}<br/>`
              : ''
          }阵营：${d.faction ?? '—'}<br/>类型：${d.nodeType === 'monster' ? '妖怪' : '人物'}${
            (() => {
              const sm = snaMap.get(String(d.name ?? ''));
              if (!sm) return '';
              return `<br/>度 ${sm.degree} · 介数 ${sm.betweenness.toFixed(4)} (#${sm.betweenness_rank ?? '—'})`;
            })()
          }`;
        },
      },
      legend: {
        show: false,
      },
      series: [
        {
          type: 'graph',
          layout: physics ? 'force' : 'none',
          roam: true,
          draggable: true,
          scaleLimit: { min: 0.2, max: 4 },
          center: ['50%', '50%'],
          zoom: isFocusedView ? focusedZoom(visibleNodes.length) : 0.88,
          focusNodeAdjacency: false,
          selectedMode: false,
          labelLayout: { hideOverlap: true },
          emphasis: selectedId
            ? { disabled: true }
            : {
                focus: 'self',
                scale: 1.12,
                lineStyle: { width: 2, opacity: 0.75 },
                itemStyle: { shadowBlur: 20 },
              },
          blur: {
            itemStyle: { opacity: 1 },
            lineStyle: { opacity: 0.75 },
            label: { opacity: 1 },
          },
          force: physics
            ? { ...forceSettings(visibleNodes.length, visibleEdges.length), layoutAnimation: true }
            : { layoutAnimation: false },
          categories,
          data: visibleNodes.map((n, idx) => {
            const fi = factions.indexOf(n.faction);
            const color = factionColor(fi);
            const matched = q && n.id.toLowerCase().includes(q);
            const dimmed =
              (focusNeighbors && !focusNeighbors.has(n.id)) ||
              (q && !matched);
            const highlighted = q && matched;
            const isSelected = selectedId === n.id;
            const inFocus = focusNeighbors?.has(n.id) ?? false;
            const sm = snaMap.get(n.id);
            const showLabel = shouldShowLabel(n, sizeMode, sm, {
              dimmed: !!dimmed,
              highlighted: !!highlighted,
              isSelected,
              inFocus,
              factionLeader: factionLeaders.has(n.id),
            });
            const size = nodeSize(n, sizeMode, sm, bcMax);
            const isSnaHub = sm && (sm.betweenness_rank ?? 99) <= 5;

            const saved = layoutPositionsRef.current.get(n.id);
            const clusterPos = clusterPositions.get(n.id);
            const layoutPos = clusterPos ?? circularCoords(idx, visibleNodes.length);
            const fixedPos = !physics ? (saved ?? layoutPos) : null;
            const forceSeed = physics ? layoutPos : null;

            return {
              id: n.id,
              name: n.id,
              category: fi,
              faction: n.faction,
              nodeType: n.type,
              summary: n.summary,
              chapter: n.chapter,
              ...(physics && forceSeed
                ? { x: forceSeed.x, y: forceSeed.y, fixed: false }
                : fixedPos
                  ? { x: fixedPos.x, y: fixedPos.y, fixed: true }
                  : {}),
              symbol:
                n.type === 'monster' ? 'diamond' : n.type === 'topic' ? 'roundRect' : 'circle',
              symbolSize: highlighted ? size * 1.2 : size,
              itemStyle: {
                color,
                borderColor:
                  isSnaHub && sizeMode !== 'weight'
                    ? gt.accentSoft
                    : highlighted
                      ? gt.accentSoft
                      : 'rgba(255,255,255,0.35)',
                borderWidth: isSnaHub && sizeMode !== 'weight' ? 3 : highlighted ? 3 : 1.5,
                shadowBlur: dimmed ? 4 : highlighted ? 32 : 18,
                shadowColor: color,
                opacity: dimmed ? 0.22 : 1,
              },
              label: {
                show: showLabel,
                position: 'bottom',
                distance: 6,
                color: dimmed ? 'rgba(148,163,184,0.5)' : '#f1f5f9',
                fontSize: highlighted || isSelected ? 14 : 11,
                fontWeight: highlighted || isSelected || factionLeaders.has(n.id) ? 600 : 400,
              },
            };
          }),
          edges: visibleEdges.map((e) => {
            const color = relationColor(e.type);
            const dimmed = focusNeighbors
              ? !(focusNeighbors.has(e.source) && focusNeighbors.has(e.target))
              : false;
            const isInference = e.inference || e.contradiction;

            return {
              source: e.source,
              target: e.target,
              type: e.type,
              inference: e.inference,
              contradiction: e.contradiction,
              lineStyle: {
                color: isInference ? gt.accent : color,
                width: dimmed ? 0.6 : isInference ? 2 : 1.8,
                opacity: dimmed ? 0.12 : 0.75,
                curveness: 0.22,
                type: isInference ? 'dashed' : 'solid',
              },
              label: {
                show: !dimmed && visibleEdges.length <= 40,
                formatter: e.type,
                fontSize: 14,
                color: 'rgba(203,213,225,0.85)',
                backgroundColor: 'rgba(15,23,42,0.65)',
                padding: [2, 4],
                borderRadius: 3,
              },
              emphasis: {
                lineStyle: { width: 4, opacity: 1 },
              },
            };
          }),
        },
      ],
    };
  }, [factions, physics, query, selectedId, visibleEdges, visibleNodes, clusterPositions, factionLeaders, gt, sizeMode, snaMap, bcMax, bookSlug, showStratum, showOffice, isFocusedView]);

  useEffect(() => {
    const el = chartRef.current;
    const container = containerRef.current;
    if (!el) return;

    let chart: echarts.ECharts | null = null;
    let cancelled = false;
    let attempts = 0;
    let rafId = 0;
    setChartError(null);

    const mountChart = () => {
      if (cancelled || chart) return;
      if (el.clientWidth < 16 || el.clientHeight < 16) {
        attempts += 1;
        if (attempts > 240) {
          setChartError(gl.chartZeroHeight);
          return;
        }
        cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(mountChart);
        return;
      }
      try {
        setChartError(null);
        chart = echarts.init(el, undefined, { renderer: 'canvas' });
      } catch (err) {
        setChartError(err instanceof Error ? err.message : gl.chartInitFailed);
        return;
      }
      chartInstance.current = chart;

      const DRAG_THRESHOLD = 6;
      const zr = chart.getZr();
      zr.on('mousedown', (e) => {
        pointerRef.current.moved = false;
        pointerRef.current.x = e.offsetX;
        pointerRef.current.y = e.offsetY;
      });
      zr.on('mousemove', (e) => {
        const dx = e.offsetX - pointerRef.current.x;
        const dy = e.offsetY - pointerRef.current.y;
        if (dx * dx + dy * dy > DRAG_THRESHOLD * DRAG_THRESHOLD) {
          pointerRef.current.moved = true;
        }
      });

      chart.on('click', (params) => {
        if (pointerRef.current.moved) {
          pointerRef.current.moved = false;
          return;
        }
        if (params.dataType === 'node' && params.data && typeof params.data === 'object') {
          const id = (params.data as { id?: string; name?: string }).id ?? (params.data as { name?: string }).name;
          if (id) setSelectedId((prev) => (prev === id ? null : id));
        }
      });
      zr.on('click', (e) => {
        if (pointerRef.current.moved) {
          pointerRef.current.moved = false;
          return;
        }
        if (!e.target) setSelectedId(null);
      });

      chart.setOption(buildOption(), { notMerge: true });
      setChartReady(true);
      window.setTimeout(() => chart?.resize(), 0);
    };

    const onLayoutChange = () => {
      if (!chart) {
        attempts = 0;
        setChartError(null);
        mountChart();
      } else chart.resize();
    };

    const ro = new ResizeObserver(onLayoutChange);
    ro.observe(el);
    if (container && container !== el) ro.observe(container);

    mountChart();

    window.addEventListener('resize', onLayoutChange);
    window.addEventListener('graph-chrome-sync', onLayoutChange);

    return () => {
      cancelled = true;
      cancelAnimationFrame(rafId);
      ro.disconnect();
      window.removeEventListener('resize', onLayoutChange);
      window.removeEventListener('graph-chrome-sync', onLayoutChange);
      chart?.dispose();
      chartInstance.current = null;
      setChartReady(false);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- mount once; data updates via effect below
  }, []);

  useEffect(() => {
    layoutPositionsRef.current.clear();
  }, [isFocusedView, filterMode, activeBuckets]);

  useEffect(() => {
    if (!chartReady || !chartInstance.current) return;
    const chart = chartInstance.current;

    chart.clear();
    chart.setOption(buildOption(), { notMerge: true });

    const t1 = window.setTimeout(() => chart.resize(), 0);
    const t2 = physics ? window.setTimeout(() => chart.resize(), 180) : undefined;
    return () => {
      clearTimeout(t1);
      if (t2) clearTimeout(t2);
    };
  }, [chartReady, buildOption, physics]);

  const togglePhysics = () => {
    if (physics) {
      // 固定布局用阵营聚类坐标，不冻结力导向结果
      layoutPositionsRef.current.clear();
      setPhysics(false);
      return;
    }
    layoutPositionsRef.current.clear();
    setSelectedId(null);
    setPhysics(true);
  };

  const toggleBucket = (key: string) => {
    setActiveBuckets((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
    setSelectedId(null);
  };

  const setGraphFilterMode = (mode: GraphFilterMode) => {
    setFilterMode(mode);
    setActiveBuckets(new Set());
    setSelectedId(null);
  };

  const resetView = () => {
    setQuery('');
    setSelectedId(null);
    setFilterMode('all');
    setActiveBuckets(new Set());
    chartInstance.current?.dispatchAction({ type: 'restore' });
  };

  const toggleFullscreen = () => {
    const el = containerRef.current;
    if (!el) return;
    if (document.fullscreenElement) document.exitFullscreen();
    else el.requestFullscreen();
  };

  const relationTypes = [...new Set(visibleEdges.map((e) => e.type))];
  const graphHeight = 'calc(100dvh - var(--graph-chrome, 10.5rem))';
  const showRelationLegend = relationTypes.length > 0 && !selectedNode;

  const filterModeOptions: { mode: GraphFilterMode; label: string }[] = [
    { mode: 'all', label: gl.filterAll },
    ...(showOffice ? [{ mode: 'office' as const, label: gl.filterOffice }] : []),
    ...(showStratum ? [{ mode: 'stratum' as const, label: gl.filterStratum }] : []),
    { mode: 'faction', label: gl.filterFaction },
  ];

  const renderFilterTabs = () => (
    <div
      className="graph-filter-tabs graph-filter-tabs--sidebar"
      role="tablist"
      aria-label={gl.filterView}
    >
      <div className="graph-filter-tabs__heading" style={{ color: gt.accentSoft }}>
        {gl.filterView}
      </div>
      {filterModeOptions.map(({ mode, label }) => {
        const active = filterMode === mode;
        const filtered = mode !== 'all' && active && activeBuckets.size > 0;
        return (
          <button
            key={mode}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => setGraphFilterMode(mode)}
            className={`graph-filter-tabs__btn${active ? ' graph-filter-tabs__btn--active' : ''}`}
            style={
              active
                ? {
                    backgroundColor: `${gt.accent}40`,
                    borderColor: gt.accentSoft,
                    color: gt.accentSoft,
                    boxShadow: `0 0 0 1px ${gt.accentLine}`,
                  }
                : undefined
            }
          >
            <span>{label}</span>
            {filtered && (
              <span className="graph-filter-tabs__badge" aria-hidden>
                {activeBuckets.size}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );

  const renderSidebarBucket = (
    b: { key: string; count: number },
    color: string,
    active: boolean,
    dimmed: boolean,
    onClick: () => void,
  ) => (
    <button
      key={b.key}
      type="button"
      onClick={onClick}
      className="graph-sidebar-bucket flex w-full items-center gap-2.5 rounded-lg border px-3 py-2.5 text-left transition"
      style={{
        borderColor: active ? `${color}aa` : 'rgba(255,255,255,0.08)',
        backgroundColor: active ? `${color}22` : 'rgba(15,23,42,0.35)',
        color: active ? color : dimmed ? '#94a3b8' : '#e2e8f0',
        opacity: dimmed ? 0.5 : 1,
      }}
    >
      <span
        className="h-2 w-2 shrink-0 rounded-full"
        style={{ backgroundColor: active ? color : `${color}88` }}
      />
      <span className="min-w-0 flex-1 leading-snug">{b.key}</span>
      <span className="shrink-0 tabular-nums opacity-70">{b.count}</span>
    </button>
  );

  if (data.nodes.length === 0) {
    return (
      <div
        className="flex h-full min-h-[50vh] flex-col items-center justify-center px-4 text-center text-slate-400"
        style={{ minHeight: graphHeight }}
      >
        <p className="mb-2 text-lg" style={{ color: gt.accentSoft }}>
          {gl.emptyTitle}
        </p>
        <p className="max-w-md text-sm">{gl.emptyBody}</p>
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      className="graph-explorer graph-explorer--with-sidebar"
      style={{ height: graphHeight, minHeight: graphHeight }}
    >
      {/* 左侧 · 分类筛选 */}
      <aside
        className="graph-left-dock pointer-events-auto flex shrink-0 flex-col border-r border-white/8 bg-slate-950/95 backdrop-blur-md"
        aria-label={gl.sidebarFilter}
        style={{ borderColor: gt.accentLine }}
      >
        {renderFilterTabs()}

        <div className="graph-left-dock__meta shrink-0 space-y-2.5 border-b border-white/8 px-3.5 py-3">
          <div className="graph-stat-pill graph-stat-pill--dock w-full justify-center">
            <strong style={{ color: gt.accentSoft }}>{visibleNodes.length}</strong>
            <span>{gl.nodes}</span>
            <span className="text-slate-600">/</span>
            <span>{data.nodes.length}</span>
            <span className="text-slate-600">·</span>
            <strong style={{ color: gt.accentSoft }}>{visibleEdges.length}</strong>
            <span>{gl.edges}</span>
          </div>
          {filterMode !== 'all' && activeBuckets.size > 0 ? (
            <button
              type="button"
              onClick={() => setActiveBuckets(new Set())}
              className="graph-left-dock__btn w-full rounded-lg border border-white/10 bg-slate-800/80 py-2 text-sm text-slate-200 hover:border-white/20 hover:text-white"
            >
              {gl.clearFilter}
            </button>
          ) : filterMode !== 'all' ? (
            <p className="graph-left-dock__hint text-center">{gl.filterHint}</p>
          ) : (
            <p className="graph-left-dock__hint text-center">{factions.length} {gl.factionCount}</p>
          )}
        </div>

        <div className="graph-left-dock__scroll min-h-0 flex-1 space-y-2 px-3 py-2.5">
          {filterMode === 'all' && showOffice && officeBuckets.length > 0 && (
            <>
              <div className="graph-left-dock__section-label px-0.5">{gl.quickOffice}</div>
              {officeBuckets.map((b, i) =>
                renderSidebarBucket(b, factionColor(i), false, false, () => {
                  setFilterMode('office');
                  setActiveBuckets(new Set([b.key]));
                  setSelectedId(null);
                }),
              )}
            </>
          )}

          {filterMode === 'all' && showStratum && stratumBuckets.length > 0 && (
            <>
              <div className="graph-left-dock__section-label px-0.5">{gl.quickStratum}</div>
              {stratumBuckets.map((b, i) =>
                renderSidebarBucket(b, factionColor(i), false, false, () => {
                  setFilterMode('stratum');
                  setActiveBuckets(new Set([b.key]));
                  setSelectedId(null);
                }),
              )}
            </>
          )}

          {filterMode === 'office' && showOffice &&
            officeBuckets.map((b, i) => {
              const active = activeBuckets.has(b.key);
              const dimmed = activeBuckets.size > 0 && !active;
              return renderSidebarBucket(b, factionColor(i), active, dimmed, () => toggleBucket(b.key));
            })}

          {filterMode === 'stratum' && showStratum &&
            stratumBuckets.map((b, i) => {
              const active = activeBuckets.has(b.key);
              const dimmed = activeBuckets.size > 0 && !active;
              return renderSidebarBucket(b, factionColor(i), active, dimmed, () => toggleBucket(b.key));
            })}

          {filterMode === 'faction' && (
            <>
              {topFactions.map((b, i) => {
                const active = activeBuckets.has(b.key);
                const dimmed = activeBuckets.size > 0 && !active;
                return renderSidebarBucket(b, factionColor(i), active, dimmed, () => toggleBucket(b.key));
              })}
              {restFactions.length > 0 && (
                <details className="graph-faction-more pt-1">
                  <summary className="graph-left-dock__hint cursor-pointer select-none rounded px-0.5 py-1.5 hover:text-slate-200">
                    {gl.restFactions} {restFactions.length} {gl.restFactionsSuffix}
                  </summary>
                  <div className="mt-1 space-y-1">
                    {restFactions.map((b, i) => {
                      const active = activeBuckets.has(b.key);
                      const dimmed = activeBuckets.size > 0 && !active;
                      return renderSidebarBucket(
                        b,
                        factionColor(i + topFactions.length),
                        active,
                        dimmed,
                        () => toggleBucket(b.key),
                      );
                    })}
                  </div>
                </details>
              )}
            </>
          )}
        </div>
      </aside>

      <div className="graph-main flex min-h-0 min-w-0 flex-1 flex-col">
      <div className="graph-chart-stage relative min-h-0 min-w-0 flex-1">
      {/* 背景装饰 */}
      <div
        className="pointer-events-none absolute inset-0"
        aria-hidden
        style={{ background: gt.backdrop }}
      />
      <div
        className="pointer-events-none absolute inset-0 opacity-[0.04]"
        aria-hidden
        style={{
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.5) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
        }}
      />

      {/* 顶栏控件 */}
      <div className="graph-toolbar absolute left-0 right-0 top-0 z-10 flex h-12 items-center gap-2 px-3">
        <input
          type="search"
          placeholder={gl.searchPlaceholder}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="w-40 rounded-lg border border-white/10 bg-slate-900/80 px-3 py-1.5 text-sm text-slate-100 placeholder:text-slate-500 backdrop-blur-sm focus:border-white/40 focus:outline-none sm:w-44"
        />
        <button
          type="button"
          onClick={resetView}
          className="rounded-lg border border-white/10 bg-slate-900/80 px-3 py-1.5 text-sm text-slate-300 backdrop-blur-sm hover:border-white/20 hover:text-white"
        >
          {gl.reset}
        </button>
        <button
          type="button"
          onClick={togglePhysics}
          className="hidden rounded-lg border border-white/10 bg-slate-900/80 px-3 py-1.5 text-sm text-slate-300 backdrop-blur-sm hover:border-white/20 hover:text-white sm:inline-block"
        >
          {physics ? gl.layoutFixed : gl.layoutForce}
        </button>
        {hasSna && (
          <button
            type="button"
            onClick={() =>
              setSizeMode((m) =>
                m === 'weight' ? 'betweenness' : m === 'betweenness' ? 'degree' : 'weight',
              )
            }
            className="rounded-lg border border-white/10 bg-slate-900/80 px-3 py-1.5 text-sm backdrop-blur-sm hover:border-white/20"
            style={{
              color: sizeMode !== 'weight' ? gt.accentSoft : '#cbd5e1',
              borderColor: sizeMode !== 'weight' ? `${gt.accentSoft}66` : undefined,
            }}
            title="J3：按 SNA 介数/度调整节点大小"
          >
            {sizeMode === 'weight' ? gl.sizeWeight : sizeMode === 'betweenness' ? gl.sizeBetweenness : gl.sizeDegree}
          </button>
        )}
        <button
          type="button"
          onClick={toggleFullscreen}
          className="ml-auto rounded-lg border border-white/10 bg-slate-900/80 px-3 py-1.5 text-sm text-slate-300 backdrop-blur-sm hover:border-white/20 hover:text-white"
        >
          {gl.fullscreen}
        </button>
      </div>

      <div ref={chartRef} className="absolute inset-0 z-[1] h-full w-full" />

      {/* 关系类型图例 · 右侧 */}
      {showRelationLegend && (
        <aside
          className="graph-relation-legend pointer-events-auto absolute right-3 top-14 z-20 flex flex-col rounded-xl border bg-slate-900/92 shadow-lg backdrop-blur-md"
          style={{ borderColor: gt.accentLine }}
          aria-label={gl.relationLegend}
        >
          <div className="graph-relation-legend__title shrink-0" style={{ color: gt.accentSoft }}>
            {gl.relationTypes}
          </div>
          <ul className="graph-relation-legend__list min-h-0 flex-1 overflow-y-auto">
            {relationTypes.map((t) => (
              <li key={t} className="graph-relation-legend__item">
                <span
                  className="graph-relation-legend__swatch shrink-0 rounded-sm"
                  style={{ backgroundColor: relationColor(t) }}
                />
                <span className="min-w-0 leading-snug">{t}</span>
              </li>
            ))}
          </ul>
          <p className="graph-relation-legend__foot shrink-0">{gl.legendFoot}</p>
        </aside>
      )}

      {/* 选中详情（置于 canvas 之后，确保可点击） */}
      {selectedNode && (
        <aside
          className="graph-detail-panel pointer-events-auto absolute bottom-3 right-3 top-[3.25rem] z-30 flex w-80 flex-col rounded-xl border bg-slate-900/92 shadow-2xl backdrop-blur-md sm:w-96"
          style={{ borderColor: gt.accentLine }}
        >
          <div className="shrink-0 border-b border-white/5 px-4 py-3">
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <div className="truncate text-lg font-semibold" style={{ color: gt.accentSoft }}>
                  {selectedNode.id}
                </div>
                <div className="mt-0.5 text-xs text-slate-400">
                  {selectedNode.type === 'topic'
                    ? bookSlug === 'jinpingmei'
                      ? gl.jpmTopic
                      : gl.hlmTopic
                    : showOffice
                      ? `${resolveGraphOffice(selectedNode.id)} · ${selectedNode.faction} · ${selectedNode.type === 'monster' ? gl.monster : gl.character}`
                      : showStratum
                      ? `${resolveGraphStratum(bookSlug, selectedNode.id, selectedNode.faction)} · ${selectedNode.faction} · ${selectedNode.type === 'monster' ? gl.monster : gl.character}`
                      : `${selectedNode.faction} · ${selectedNode.type === 'monster' ? gl.monster : gl.character}`}
                </div>
                {selectedNode.type === 'topic' && selectedNode.summary && (
                  <p className="mt-2 text-xs leading-relaxed text-slate-400">{selectedNode.summary}</p>
                )}
              </div>
              <button
                type="button"
                onClick={() => setSelectedId(null)}
                className="shrink-0 rounded-md p-1 text-slate-500 hover:bg-white/5 hover:text-slate-200"
                aria-label={gl.closeDetail}
              >
                ✕
              </button>
            </div>
            <div className="graph-stat-pill mt-2.5 w-fit text-[11px]">
              <strong style={{ color: gt.accentSoft }}>{selectedEdges.length}</strong>
              <span>{gl.adjEdges}</span>
              <span className="text-slate-600">·</span>
              <strong style={{ color: gt.accentSoft }}>{groupedSelectedEdges.length}</strong>
              <span>{gl.relTypes}</span>
            </div>
            {selectedSna && (
              <div className="mt-2 text-xs text-slate-400">
                SNA · 度 {selectedSna.degree} · 介数 {selectedSna.betweenness.toFixed(4)}
                {selectedSna.betweenness_rank != null && ` · 介#${selectedSna.betweenness_rank}`}
                {' · '}
                <a href={snaFocusHref(bookSlug, selectedNode!.id)} className="hover:underline" style={{ color: gt.accent }}>
                  {gl.snaAnalysis}
                </a>
              </div>
            )}
          </div>
          <div className="graph-panel-scroll min-h-0 flex-1 overflow-y-auto px-3 py-2 text-sm text-slate-200">
            {groupedSelectedEdges.length === 0 ? (
              <p className="px-2 py-4 text-center text-xs text-slate-500">{gl.noAdjacency}</p>
            ) : (
              groupedSelectedEdges.map((group) => {
              const open = expandedEdgeTypes.has(group.type);
              const color = relationColor(group.type);
              return (
                <div key={group.type} className="mb-1.5 rounded-lg border border-white/5 bg-slate-950/40">
                  <button
                    type="button"
                    onClick={() => toggleEdgeType(group.type)}
                    className="flex w-full items-center gap-2 px-3 py-2 text-left hover:bg-white/5"
                  >
                    <span
                      className="inline-block h-0.5 w-3 shrink-0 rounded"
                      style={{ backgroundColor: color }}
                    />
                    <span className="font-medium" style={{ color }}>
                      {group.type}
                    </span>
                    <span className="ml-auto text-xs text-slate-500">{group.items.length}</span>
                    <span className="text-xs text-slate-500" aria-hidden>
                      {open ? '▾' : '▸'}
                    </span>
                  </button>
                  {open && (
                    <ul className="space-y-0.5 border-t border-white/5 px-3 py-2">
                      {group.items.map((item) => (
                        <li key={`${group.type}-${item.target}`} className="leading-snug">
                          <a
                            href={characterHref(bookSlug, item.target)}
                            className="text-slate-200 hover:text-white hover:underline"
                            onClick={(e) => e.stopPropagation()}
                          >
                            {item.target}
                          </a>
                          {(item.inference || item.contradiction) && (
                            <span className="ml-1 text-xs text-slate-500">
                              {item.contradiction ? gl.contradiction : gl.inference}
                            </span>
                          )}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              );
            })
            )}
            {selectedEdges.length > 12 && (
              <p className="px-1 py-2 text-center text-xs text-slate-500">
                {gl.expandHint}
              </p>
            )}
          </div>
          {selectedNode.type === 'topic' && selectedNode.chapter ? (
            <div className="shrink-0 space-y-2 border-t border-white/5 px-4 py-3">
              <a
                href={`/${bookSlug}/compare/cihua-chongzhen/${selectedNode.chapter}`}
                className="inline-block text-sm hover:underline"
                style={{ color: gt.accent }}
              >
                {gl.compareChapter} {selectedNode.chapter} {gl.compareChapterSuffix}
              </a>
              <a
                href={`/${bookSlug}/graph`}
                className="block text-xs text-slate-500 hover:text-slate-300"
              >
                {gl.backFullGraph}
              </a>
            </div>
          ) : selectedNode.type !== 'topic' ? (
            <div className="shrink-0 space-y-2 border-t border-white/5 px-4 py-3">
              <a
                href={characterHref(bookSlug, selectedNode.id)}
                className="inline-block text-sm hover:underline"
                style={{ color: gt.accent }}
              >
                {bookSlug === 'sanguozhi' ? '查看本传 →' : gl.viewCharacter}
              </a>
              {bookSlug === 'jinpingmei' && chainEvents.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <span className="text-xs text-slate-500">{gl.decayChain}</span>
                  {chainEvents.slice(0, 3).map((ev) => (
                    <a
                      key={ev.id}
                      href={chainEventHref(bookSlug, ev.id)}
                      className="rounded px-2 py-0.5 text-xs hover:underline"
                      style={{ color: gt.accent, background: `${gt.accent}18` }}
                    >
                      {ev.title.length > 10 ? `${ev.title.slice(0, 10)}…` : ev.title}
                    </a>
                  ))}
                  {chainEvents.some((e) => e.transaction_refs.length > 0) && (
                    <a
                      href={silverEventHref(bookSlug, chainEvents.find((e) => e.transaction_refs.length)?.id ?? chainEvents[0]!.id)}
                      className="rounded px-2 py-0.5 text-xs text-slate-400 hover:underline"
                    >
                      白银流
                    </a>
                  )}
                </div>
              )}
            </div>
          ) : null}
        </aside>
      )}

      {chartError && (
        <div className="absolute inset-0 z-20 flex flex-col items-center justify-center gap-2 bg-slate-950/80 px-4 text-center text-sm text-slate-300">
          <p>图谱渲染失败：{chartError}</p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="rounded-lg border border-white/15 px-3 py-1.5 hover:border-white/30"
          >
            重新加载
          </button>
        </div>
      )}

      <p className="pointer-events-none absolute left-1/2 top-1/2 z-0 -translate-x-1/2 -translate-y-1/2 select-none text-center text-slate-700/40 text-sm">
        按阵营分簇 · 点击节点点亮关系 · 仅核心人物显示名
      </p>
      </div>
      </div>
    </div>
  );
}
