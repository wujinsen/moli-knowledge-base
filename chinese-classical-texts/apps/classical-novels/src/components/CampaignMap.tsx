import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import 'leaflet/dist/leaflet.css';
import L from '../lib/leafletClient';
import { characterHref } from '../lib/sna';
import {
  CAMPAIGN_BASEMAP,
  EVENT_KIND_COLORS,
  FACTION_FILTER_GROUPS,
  RIVERS,
  cityWallRing,
  factionAt,
  factionColor,
  firstChapter,
  flippedThisChapter,
  type CampaignCity,
  type CampaignControl,
  type CampaignEvent,
  type CampaignEventKind,
  type CampaignMapData,
} from '../lib/sanguoMap';
import { songjieByPlace, type SongjieIndex, type SongjieSite } from '../lib/songjieLayer';

interface Props {
  data: CampaignMapData;
  bookSlug: string;
  songjie?: SongjieIndex | null;
}

type GeoMode = 'novel' | 'shi';

type LayerKey = 'walls' | 'rivers' | 'events' | 'labels';

const graphHeight = 'calc(100dvh - var(--graph-chrome, 10.5rem))';
const KINDS: CampaignEventKind[] = ['结义', '会战', '奇袭', '攻城', '计谋', '外交', '陨落'];

function locationHref(bookSlug: string, id: string) {
  return `/${bookSlug}/l/${encodeURIComponent(id)}`;
}

function eventHref(bookSlug: string, id: string) {
  return `/${bookSlug}/e/${encodeURIComponent(id)}`;
}

function readChapterHref(bookSlug: string, chapter: number) {
  return `/${bookSlug}/read/${chapter}`;
}

function matchesFactionFilter(current: string, filter: string): boolean {
  if (filter === '全部') return true;
  const g = FACTION_FILTER_GROUPS.find((x) => x.id === filter);
  return g ? g.match.includes(current) : current === filter;
}

function groupColor(id: string): string {
  if (id === '全部') return '#e2e8f0';
  const g = FACTION_FILTER_GROUPS.find((x) => x.id === id);
  return factionColor(g?.match[0] ?? id);
}

function setQueryParam(key: string, value: string | null) {
  const url = new URL(window.location.href);
  if (value == null || value === '') url.searchParams.delete(key);
  else url.searchParams.set(key, value);
  window.history.replaceState({}, '', url.toString());
}

export default function CampaignMap({ data, bookSlug, songjie = null }: Props) {
  const mapEl = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const overlayRef = useRef<L.LayerGroup | null>(null);
  const routeRef = useRef<L.LayerGroup | null>(null);
  const animRef = useRef<number | 0>(0);
  const fittedRef = useRef(false);

  const cityById = useMemo(() => new Map(data.cities.map((c) => [c.id, c])), [data.cities]);
  const maxChapter = useMemo(() => {
    const fromEvents = data.events.flatMap((e) => e.chapters);
    const fromControl = data.cities.flatMap((c) => c.control.map((r) => r.chapter));
    return Math.max(120, ...fromEvents, ...fromControl, 1);
  }, [data.events, data.cities]);

  const [chapter, setChapter] = useState(() => {
    if (typeof window === 'undefined') return 120;
    const n = Number(new URL(window.location.href).searchParams.get('chapter') || '');
    return Number.isFinite(n) && n >= 1 ? Math.min(120, Math.floor(n)) : 120;
  });
  const [faction, setFaction] = useState('全部');
  const [layers, setLayers] = useState<Record<LayerKey, boolean>>({
    walls: true,
    rivers: true,
    events: true,
    labels: true,
  });
  const [selectedCity, setSelectedCity] = useState<string | null>(null);
  const [selectedEvent, setSelectedEvent] = useState<string | null>(null);
  const [playing, setPlaying] = useState(false);
  const [query, setQuery] = useState('');
  const [geoMode, setGeoMode] = useState<GeoMode>(() => {
    if (typeof window === 'undefined') return 'novel';
    return new URL(window.location.href).searchParams.get('geo') === 'shi' ? 'shi' : 'novel';
  });
  const songjieMap = useMemo(() => (songjie ? songjieByPlace(songjie) : new Map<string, SongjieSite>()), [songjie]);
  const selectedSongjie = selectedCity ? songjieMap.get(selectedCity) ?? null : null;

  const visibleCities = useMemo(() => {
    if (geoMode === 'shi') return data.cities;
    return data.cities.filter((c) => {
      const appear = firstChapter(c.chapters);
      if (appear > chapter) return false;
      const now = factionAt(c, chapter);
      return matchesFactionFilter(now, faction);
    });
  }, [data.cities, faction, chapter, geoMode]);

  const visibleEvents = useMemo(() => {
    if (geoMode === 'shi') return [];
    return data.events.filter((e) => {
      const ch = firstChapter(e.chapters);
      if (ch > chapter) return false;
      if (faction !== '全部') {
        const hit = e.locations.some((id) => {
          const city = cityById.get(id);
          return city ? matchesFactionFilter(factionAt(city, chapter), faction) : false;
        });
        if (!hit) return false;
      }
      return true;
    });
  }, [data.events, chapter, faction, cityById, geoMode]);

  const flips = useMemo(
    () =>
      data.cities
        .filter((c) => firstChapter(c.chapters) <= chapter)
        .map((c) => {
          const row = flippedThisChapter(c, chapter);
          return row ? { city: c, row } : null;
        })
        .filter((x): x is { city: CampaignCity; row: CampaignControl } => Boolean(x)),
    [data.cities, chapter],
  );

  const factionCounts = useMemo(() => {
    const shown = data.cities.filter((c) => firstChapter(c.chapters) <= chapter);
    return FACTION_FILTER_GROUPS.map((g) => ({
      id: g.id,
      n: shown.filter((c) => g.match.includes(factionAt(c, chapter))).length,
    })).filter((g) => g.n > 0);
  }, [data.cities, chapter]);

  const filterButtons = useMemo(() => ['全部', ...factionCounts.map((g) => g.id)], [factionCounts]);

  const selectedCityNode = selectedCity ? cityById.get(selectedCity) ?? null : null;
  const selectedEventNode = selectedEvent
    ? data.events.find((e) => e.id === selectedEvent) ?? null
    : null;
  const eventsAtCity = useMemo(() => {
    if (!selectedCity) return [];
    return visibleEvents.filter((e) => e.locations.includes(selectedCity));
  }, [selectedCity, visibleEvents]);

  const searchHits = useMemo(() => {
    const q = query.trim();
    if (!q) return [] as { type: 'city' | 'event'; id: string; name: string }[];
    const cities = data.cities
      .filter((c) => c.name.includes(q) || c.aliases.some((a) => a.includes(q)))
      .slice(0, 6)
      .map((c) => ({ type: 'city' as const, id: c.id, name: c.name }));
    const events = data.events
      .filter((e) => e.title.includes(q) || e.tags.some((t) => t.includes(q)))
      .slice(0, 6)
      .map((e) => ({ type: 'event' as const, id: e.id, name: e.title }));
    return [...events, ...cities].slice(0, 8);
  }, [query, data.cities, data.events]);

  const flyToCity = useCallback((id: string, zoom = 8) => {
    const city = cityById.get(id);
    const map = mapRef.current;
    if (!city || !map) return;
    map.flyTo([city.geo.lat, city.geo.lng], Math.max(map.getZoom(), zoom), { duration: 0.8 });
  }, [cityById]);

  const stopAnim = () => {
    if (animRef.current) cancelAnimationFrame(animRef.current);
    animRef.current = 0;
    routeRef.current?.clearLayers();
  };

  const playRoute = useCallback(
    (event: CampaignEvent) => {
      const map = mapRef.current;
      const group = routeRef.current;
      if (!map || !group) return;
      group.clearLayers();
      const stops = event.mapRoute
        .map((id) => cityById.get(id))
        .filter((c): c is CampaignCity => Boolean(c?.geo));
      if (stops.length === 0 && event.locations[0]) {
        flyToCity(event.locations[0], 8);
        return;
      }
      const latlngs = stops.map((c) => [c.geo.lat, c.geo.lng] as [number, number]);
      if (latlngs.length === 1) {
        map.flyTo(latlngs[0], 8, { duration: 0.7 });
        L.circleMarker(latlngs[0], {
          radius: 14,
          color: EVENT_KIND_COLORS[event.kind],
          weight: 2,
          fillOpacity: 0.15,
        }).addTo(group);
        return;
      }
      const line = L.polyline(latlngs, {
        color: EVENT_KIND_COLORS[event.kind],
        weight: 3,
        opacity: 0.9,
        dashArray: '8 6',
      }).addTo(group);
      map.fitBounds(line.getBounds(), { padding: [48, 48], maxZoom: 8 });
      const walker = L.circleMarker(latlngs[0], {
        radius: 7,
        color: '#0f172a',
        weight: 1.5,
        fillColor: EVENT_KIND_COLORS[event.kind],
        fillOpacity: 1,
      }).addTo(group);
      const segs: { from: [number, number]; to: [number, number]; len: number }[] = [];
      let total = 0;
      for (let i = 0; i < latlngs.length - 1; i++) {
        const from = latlngs[i];
        const to = latlngs[i + 1];
        const len = map.distance(from, to);
        segs.push({ from, to, len });
        total += len;
      }
      const duration = Math.min(7000, 1600 + stops.length * 900);
      const t0 = performance.now();
      const tick = (now: number) => {
        const t = Math.min(1, (now - t0) / duration);
        let dist = t * total;
        let pt = latlngs[latlngs.length - 1];
        for (const s of segs) {
          if (dist <= s.len) {
            const u = s.len === 0 ? 1 : dist / s.len;
            pt = [s.from[0] + (s.to[0] - s.from[0]) * u, s.from[1] + (s.to[1] - s.from[1]) * u];
            break;
          }
          dist -= s.len;
        }
        walker.setLatLng(pt);
        if (t < 1) animRef.current = requestAnimationFrame(tick);
      };
      if (animRef.current) cancelAnimationFrame(animRef.current);
      animRef.current = requestAnimationFrame(tick);
    },
    [cityById, flyToCity],
  );

  const selectEvent = useCallback(
    (id: string) => {
      const ev = data.events.find((e) => e.id === id);
      setSelectedEvent(id);
      setSelectedCity(ev?.locations[0] ?? null);
      if (ev) playRoute(ev);
      const url = new URL(window.location.href);
      url.searchParams.set('event', id);
      url.searchParams.delete('city');
      window.history.replaceState({}, '', url.toString());
    },
    [data.events, playRoute],
  );

  const selectCity = useCallback(
    (id: string) => {
      setSelectedCity(id);
      setSelectedEvent(null);
      stopAnim();
      flyToCity(id);
      const url = new URL(window.location.href);
      url.searchParams.delete('event');
      url.searchParams.set('city', id);
      window.history.replaceState({}, '', url.toString());
    },
    [flyToCity],
  );

  useEffect(() => {
    setQueryParam('chapter', String(chapter));
  }, [chapter]);

  useEffect(() => {
    setQueryParam('geo', geoMode === 'shi' ? 'shi' : null);
  }, [geoMode]);

  useEffect(() => {
    if (!mapEl.current) return;
    const map = L.map(mapEl.current, {
      zoomControl: true,
      attributionControl: true,
      scrollWheelZoom: true,
      minZoom: 4,
      maxZoom: 11,
    });
    mapRef.current = map;
    L.tileLayer(CAMPAIGN_BASEMAP.url, CAMPAIGN_BASEMAP.options).addTo(map);
    overlayRef.current = L.layerGroup().addTo(map);
    routeRef.current = L.layerGroup().addTo(map);
    map.setView([33.4, 112.6], 5);
    const t = window.setTimeout(() => map.invalidateSize(), 80);
    const ro = new ResizeObserver(() => map.invalidateSize());
    ro.observe(mapEl.current);
    const params = new URL(window.location.href).searchParams;
    const bootEvent = params.get('event');
    const bootCity = params.get('city');
    if (bootEvent) {
      window.setTimeout(() => selectEvent(bootEvent), 200);
    } else if (bootCity) {
      window.setTimeout(() => selectCity(bootCity), 200);
    }
    return () => {
      window.clearTimeout(t);
      ro.disconnect();
      stopAnim();
      map.remove();
      mapRef.current = null;
    };
    // boot once
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const overlay = overlayRef.current;
    if (!map || !overlay) return;
    overlay.clearLayers();

    if (layers.rivers) {
      for (const river of RIVERS) {
        L.polyline(river.latlngs, {
          color: river.color,
          weight: river.id === '长江' ? 3.2 : 2.2,
          opacity: 0.85,
        })
          .bindTooltip(river.name, { sticky: true })
          .addTo(overlay);
      }
    }

    for (const city of visibleCities) {
      const site = songjieMap.get(city.id);
      const shiHit = geoMode === 'shi' && Boolean(site);
      const nowFaction = factionAt(city, chapter);
      const color = shiHit ? '#5eead4' : geoMode === 'shi' ? '#64748b' : factionColor(nowFaction);
      const flipped = geoMode === 'novel' && Boolean(flippedThisChapter(city, chapter));
      const showWalls = layers.walls && city.wallKm > 0 && city.category !== '战场' && city.category !== '山岭';
      if (showWalls && (geoMode === 'novel' || shiHit)) {
        L.polygon(cityWallRing(city), {
          color: shiHit ? '#5eead4' : flipped ? '#fde68a' : '#3f2a12',
          weight: shiHit ? 1.6 : city.category === '都城' ? 2.2 : 1.4,
          fillColor: color,
          fillOpacity: shiHit ? 0.16 : flipped ? 0.38 : 0.22,
          opacity: geoMode === 'shi' && !shiHit ? 0.25 : 0.9,
          dashArray: shiHit ? '5 4' : undefined,
        })
          .on('click', () => selectCity(city.id))
          .addTo(overlay);
      }
      const marker = L.circleMarker([city.geo.lat, city.geo.lng], {
        radius:
          (shiHit ? 8 : city.category === '都城' ? 7 : city.category === '关隘' ? 5 : 5.5) + (flipped ? 2 : 0),
        color: selectedCity === city.id ? '#f8fafc' : shiHit ? '#99f6e4' : flipped ? '#fde68a' : '#1c1917',
        weight: selectedCity === city.id || flipped || shiHit ? 2 : 1,
        fillColor: color,
        fillOpacity: geoMode === 'shi' && !shiHit ? 0.35 : 0.95,
      }).addTo(overlay);
      marker.on('click', () => selectCity(city.id));
      const label = geoMode === 'shi'
        ? site
          ? `${city.name} · ${site.belt}`
          : city.name
        : `${city.name} · ${nowFaction}`;
      if (layers.labels && (shiHit || city.category === '都城' || city.category === '关隘' || city.category === '郡城' || selectedCity === city.id)) {
        marker.bindTooltip(label, {
          permanent: true,
          direction: 'right',
          offset: [8, 0],
          className: 'campaign-label',
        });
      } else {
        marker.bindTooltip(label, { direction: 'top' });
      }
    }

    if (layers.events) {
      const used = new Map<string, number>();
      for (const ev of visibleEvents) {
        const locId = ev.locations[0] ?? ev.mapRoute[0];
        const city = locId ? cityById.get(locId) : undefined;
        if (!city) continue;
        const n = used.get(city.id) ?? 0;
        used.set(city.id, n + 1);
        const offset = n * 0.12;
        const lat = city.geo.lat + 0.18 + (n % 2) * 0.08;
        const lng = city.geo.lng + offset * (n % 2 === 0 ? 1 : -1);
        const icon = L.divIcon({
          className: 'campaign-event-icon',
          html: `<span style="background:${EVENT_KIND_COLORS[ev.kind]};border:${selectedEvent === ev.id ? '2px solid #fff' : '1px solid #1c1917'}">${ev.kind.slice(0, 1)}</span>`,
          iconSize: [22, 22],
          iconAnchor: [11, 11],
        });
        L.marker([lat, lng], { icon, zIndexOffset: 400 + n })
          .on('click', () => selectEvent(ev.id))
          .bindTooltip(`${ev.title} · 第${firstChapter(ev.chapters)}回`, { direction: 'top' })
          .addTo(overlay);
      }
    }

    if (!fittedRef.current && data.cities.length > 0) {
      fittedRef.current = true;
      const b = L.latLngBounds(data.cities.map((c) => [c.geo.lat, c.geo.lng]));
      map.fitBounds(b, { padding: [40, 40], maxZoom: 6 });
    }
  }, [visibleCities, visibleEvents, layers, selectedCity, selectedEvent, cityById, selectCity, selectEvent, chapter, data.cities, geoMode, songjieMap]);

  useEffect(() => {
    if (!playing) return;
    const ordered = [...data.events].sort(
      (a, b) => firstChapter(a.chapters) - firstChapter(b.chapters),
    );
    let i = ordered.findIndex((e) => e.id === selectedEvent);
    if (i < 0) i = -1;
    const tick = window.setInterval(() => {
      i = (i + 1) % ordered.length;
      const ev = ordered[i];
      setChapter((ch) => Math.max(ch, firstChapter(ev.chapters)));
      selectEvent(ev.id);
    }, 4200);
    return () => window.clearInterval(tick);
  }, [playing, data.events, selectEvent, selectedEvent]);

  const toggleLayer = (key: LayerKey) => setLayers((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <div
      className="graph-explorer campaign-explorer flex min-h-0 flex-col overflow-hidden"
      style={{ height: graphHeight, minHeight: graphHeight }}
    >
      <div className="graph-chart-stage relative min-h-0 flex-1">
        <div ref={mapEl} className="campaign-map absolute inset-0 h-full w-full" />

        <div className="absolute left-3 top-3 z-[700] w-[min(18rem,calc(100vw-2rem))]">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="搜事件 / 城池… 如 长坂坡"
            className="w-full rounded-md border border-white/15 bg-slate-950/85 px-3 py-2 text-sm text-slate-100 outline-none placeholder:text-slate-500"
          />
          {searchHits.length > 0 && (
            <ul className="mt-1 overflow-hidden rounded-md border border-white/10 bg-slate-950/95 text-sm">
              {searchHits.map((h) => (
                <li key={`${h.type}-${h.id}`}>
                  <button
                    type="button"
                    className="flex w-full items-center justify-between px-3 py-1.5 text-left text-slate-200 hover:bg-white/10"
                    onClick={() => {
                      setQuery('');
                      if (h.type === 'event') selectEvent(h.id);
                      else selectCity(h.id);
                    }}
                  >
                    <span>{h.name}</span>
                    <span className="text-xs text-slate-500">{h.type === 'event' ? '事件' : '城池'}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        {(selectedCityNode || selectedEventNode) && (
          <aside className="absolute bottom-3 right-3 top-3 z-[720] w-[min(20rem,calc(100vw-1.5rem))] overflow-auto rounded-lg border border-white/10 bg-slate-950/90 p-4 text-slate-200 shadow-xl backdrop-blur-md">
            {selectedEventNode && (
              <div className="mb-4">
                <p className="text-[11px] tracking-widest text-amber-200/80">{selectedEventNode.kind}</p>
                <h2 className="mt-1 font-serif text-xl text-amber-100">{selectedEventNode.title}</h2>
                <p className="mt-1 text-xs text-slate-400">
                  第{selectedEventNode.chapters.join('、')}回
                </p>
                <p className="mt-2 text-sm leading-relaxed text-slate-300">{selectedEventNode.summary}</p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {selectedEventNode.characters.map((id) => (
                    <a
                      key={id}
                      href={characterHref(bookSlug, id)}
                      className="rounded-full border border-white/15 px-2 py-0.5 text-xs text-amber-100 hover:border-amber-300/50"
                    >
                      {id}
                    </a>
                  ))}
                </div>
                <div className="mt-3 flex flex-wrap gap-2 text-xs">
                  {selectedEventNode.chapters.slice(0, 3).map((n) => (
                    <a key={n} href={readChapterHref(bookSlug, n)} className="text-sky-300 hover:underline">
                      读第{n}回 →
                    </a>
                  ))}
                  <a href={eventHref(bookSlug, selectedEventNode.id)} className="text-amber-200 hover:underline">
                    事件页 →
                  </a>
                </div>
              </div>
            )}
            {selectedCityNode && (
              <div>
                <p className="text-[11px] tracking-widest text-slate-400">
                  {geoMode === 'shi' && selectedSongjie
                    ? `史地 · ${selectedSongjie.belt}`
                    : `${selectedCityNode.category} · 第${chapter}回 ${factionAt(selectedCityNode, chapter)}`}
                </p>
                <h2 className="mt-1 font-serif text-lg text-slate-50">{selectedCityNode.name}</h2>
                {selectedCityNode.wallKm > 0 && geoMode === 'novel' && (
                  <p className="mt-1 text-xs text-slate-500">
                    示意城垣约 {selectedCityNode.wallKm} km 见方（比附尺度，非实测）
                  </p>
                )}
                {selectedSongjie && geoMode === 'shi' ? (
                  <div className="mt-2 space-y-2 text-sm leading-relaxed text-slate-300">
                    <p>{selectedSongjie.why}</p>
                    <p className="text-xs text-slate-400">
                      <span className="text-slate-500">小说 </span>
                      {selectedSongjie.novel}
                    </p>
                    <p className="text-xs text-teal-200/80">
                      <span className="text-slate-500">史地 </span>
                      {selectedSongjie.history}
                    </p>
                  </div>
                ) : (
                  <p className="mt-2 text-sm leading-relaxed text-slate-300">{selectedCityNode.summary}</p>
                )}
                {(selectedCityNode.geoLayers || (selectedCityNode.geoErrors?.length ?? 0) > 0) && (
                  <div className="mt-3 space-y-2 border-t border-white/10 pt-3 text-xs">
                    {selectedCityNode.geoErrors && selectedCityNode.geoErrors.length > 0 && (
                      <div className="flex flex-wrap gap-1">
                        {selectedCityNode.geoErrors.map((err) => (
                          <span
                            key={`${err.kind}-${err.chapter ?? 0}`}
                            className="rounded-full border border-amber-400/40 px-2 py-0.5 text-[11px] text-amber-200"
                          >
                            {err.kind}
                            {err.chapter ? ` · 第${err.chapter}回` : ''}
                          </span>
                        ))}
                      </div>
                    )}
                    {selectedCityNode.geoLayers?.novel && (
                      <p className="leading-relaxed text-slate-300">
                        <span className="text-slate-500">小说 </span>
                        {selectedCityNode.geoLayers.novel}
                      </p>
                    )}
                    <p className="leading-relaxed text-slate-300">
                      <span className="text-slate-500">沈校 </span>
                      {selectedCityNode.geoLayers?.shen ?? '无单独校记（不改正文）'}
                    </p>
                    {selectedCityNode.geoLayers?.today && (
                      <p className="leading-relaxed text-slate-400">
                        <span className="text-slate-500">今地 </span>
                        {selectedCityNode.geoLayers.today}
                      </p>
                    )}
                  </div>
                )}
                {selectedCityNode.control.length > 0 && (
                  <ol className="mt-2 space-y-0.5 border-l border-white/10 pl-2 text-xs text-slate-400">
                    {selectedCityNode.control.map((r) => {
                      const active = factionAt(selectedCityNode, chapter) === r.faction && r.chapter <= chapter;
                      const last = [...selectedCityNode.control.filter((x) => x.chapter <= chapter)].pop();
                      const isNow = last?.chapter === r.chapter && last?.faction === r.faction;
                      return (
                        <li key={`${r.chapter}-${r.faction}`} className={isNow ? 'text-amber-200' : active ? 'text-slate-300' : undefined}>
                          第{r.chapter}回 {r.faction}
                          {r.note ? ` · ${r.note}` : ''}
                        </li>
                      );
                    })}
                  </ol>
                )}
                <a
                  href={locationHref(bookSlug, selectedCityNode.id)}
                  className="mt-2 inline-block text-xs text-amber-200 hover:underline"
                >
                  地点详情 →
                </a>
                {eventsAtCity.length > 0 && (
                  <ul className="mt-3 space-y-1 border-t border-white/10 pt-3 text-sm">
                    {eventsAtCity.map((e) => (
                      <li key={e.id}>
                        <button
                          type="button"
                          className="text-left text-amber-100 hover:underline"
                          onClick={() => selectEvent(e.id)}
                        >
                          {e.title}
                          <span className="ml-1 text-xs text-slate-500">第{firstChapter(e.chapters)}回</span>
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
            <button
              type="button"
              className="mt-4 text-xs text-slate-500 hover:text-slate-300"
              onClick={() => {
                setSelectedCity(null);
                setSelectedEvent(null);
                stopAnim();
              }}
            >
              关闭
            </button>
          </aside>
        )}
      </div>

      <div className="graph-bottom-dock z-[650] flex-shrink-0 border-t border-white/10 bg-slate-950/90 px-3 py-2 text-xs text-slate-300 backdrop-blur-md">
        <div className="mb-2 flex flex-wrap items-center gap-2">
          {songjie && (
            <div className="flex rounded-md border border-white/15 p-0.5">
              {(['novel', 'shi'] as GeoMode[]).map((mode) => (
                <button
                  key={mode}
                  type="button"
                  onClick={() => {
                    setGeoMode(mode);
                    if (mode === 'shi') {
                      setPlaying(false);
                      setSelectedEvent(null);
                      stopAnim();
                    }
                  }}
                  className="rounded px-2 py-0.5"
                  style={{
                    backgroundColor: geoMode === mode ? 'rgba(94,234,212,0.18)' : 'transparent',
                    color: geoMode === mode ? '#99f6e4' : '#94a3b8',
                  }}
                >
                  {mode === 'novel' ? '演义' : '史地'}
                </button>
              ))}
            </div>
          )}
          {geoMode === 'novel' && (
          <button
            type="button"
            onClick={() => setPlaying((p) => !p)}
            className="rounded-md border border-amber-400/40 bg-amber-500/15 px-2.5 py-1 text-amber-100"
          >
            {playing ? '暂停回放' : '回放战役'}
          </button>
          )}
          {geoMode === 'novel' && (
          <label className="flex min-w-[12rem] flex-1 items-center gap-2">
            <span className="whitespace-nowrap text-slate-400">至第 {chapter} 回</span>
            <input
              type="range"
              min={1}
              max={maxChapter}
              value={chapter}
              onChange={(e) => setChapter(Number(e.target.value))}
              className="w-full accent-amber-400"
            />
          </label>
          )}
          {geoMode === 'shi' && songjie && (
            <p className="flex-1 text-[11px] text-teal-200/80">
              {songjie.note}
              {songjie.corridors.map((c) => (
                <a key={c.id} href={c.href} className="ml-2 underline decoration-teal-700 hover:text-teal-100">
                  {c.title}
                </a>
              ))}
            </p>
          )}
          <div className="flex flex-wrap gap-1">
            {(geoMode === 'shi' ? (['walls', 'rivers', 'labels'] as LayerKey[]) : (['walls', 'rivers', 'events', 'labels'] as LayerKey[])).map((k) => (
              <button
                key={k}
                type="button"
                onClick={() => toggleLayer(k)}
                className="rounded border px-2 py-0.5"
                style={{
                  borderColor: layers[k] ? 'rgba(251,191,36,0.45)' : 'rgba(255,255,255,0.12)',
                  color: layers[k] ? '#fde68a' : '#94a3b8',
                }}
              >
                {k === 'walls' ? '城墙' : k === 'rivers' ? '江河' : k === 'events' ? '事件' : '城名'}
              </button>
            ))}
          </div>
        </div>
        {geoMode === 'novel' && (
        <div className="flex flex-wrap items-center gap-1.5">
          {filterButtons.map((f) => (
            <button
              key={f}
              type="button"
              onClick={() => setFaction(f)}
              className="rounded-full px-2 py-0.5"
              style={{
                backgroundColor: f === faction ? 'rgba(255,255,255,0.12)' : 'transparent',
                color: groupColor(f),
                boxShadow: f === faction ? `inset 0 0 0 1px ${groupColor(f)}` : undefined,
              }}
            >
              {f}
              {f !== '全部' && (
                <span className="ml-1 text-slate-500">{factionCounts.find((g) => g.id === f)?.n}</span>
              )}
            </button>
          ))}
          <span className="ml-auto text-slate-500">
            {visibleCities.length} 城 · {visibleEvents.length} 事 · 染色随回目 · 城墙为示意尺度
          </span>
        </div>
        )}
        {geoMode === 'shi' && (
          <p className="text-[11px] text-slate-500">
            {songjie?.sites.length ?? 0} 处要地 · 虚线是史地取向 · 坐标仍比附，不是考古 GIS
          </p>
        )}
        {geoMode === 'novel' && flips.length > 0 && (
          <p className="mt-1 text-[11px] text-amber-200/80">
            本回易手：{flips.map((f) => `${f.city.name}→${f.row.faction}`).join(' · ')}
          </p>
        )}
        {geoMode === 'novel' && (
        <div className="mt-1.5 hidden flex-wrap gap-2 text-[11px] text-slate-500 sm:flex">
          {KINDS.map((k) => (
            <span key={k} className="inline-flex items-center gap-1">
              <i className="inline-block h-2 w-2 rounded-sm" style={{ background: EVENT_KIND_COLORS[k] }} />
              {k}
            </span>
          ))}
        </div>
        )}
      </div>
    </div>
  );
}
