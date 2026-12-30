import { Component, useEffect, useRef, useState, type ReactNode, type RefObject } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { MathUtils, PerspectiveCamera, Vector3 } from 'three';
import WebGL from 'three/addons/capabilities/WebGL.js';
import map from '../data/红楼梦.garden_map.json';
import scene from '../data/红楼梦.garden_scene_full.json';
import dialogue from '../data/红楼梦.dialogues.json';
import { readChapterPath } from '../lib/editions';
import { ZONE_LABELS, ZONE_ORDER } from '../lib/gardenMap';
import {
  buildGarden, COURT_VIEWS, EYE_HEIGHT, FIELD_OF_VIEW, GATE, GATE_VIEWS, gateElevation, gatePose, gateView, gateZone,
  PORTRAIT_FOV, ROOM_STOPS, roomAt, roomStop, STUDY_VIEW, walk,
  type DoorState, type GardenSite, type GardenWorld, type GateView, type GateZone, type RoomStop, type Viewpoint, type WindowSilk,
} from '../lib/garden3d';
import type { DialogueLine } from '../lib/gardenSceneCoords';
import GardenLandscape, { type CourtStatus, type Resident } from './GardenLandscape';
import MapCrossLinks from './MapCrossLinks';
import '../styles/garden3d.css';

const pools: Record<string, DialogueLine[]> = dialogue.pools;
const moveKeys = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight'];
const directions = [
  ['KeyW', '前进', '↑'], ['KeyA', '向左平移', '←'], ['KeyS', '后退', '↓'], ['KeyD', '向右平移', '→'],
];
const landmarks = new Set(['潇湘馆', '怡红院', '省亲别墅', '沁芳亭', '稻香村', '蘅芜苑', '曲径通幽']);
const fov = FIELD_OF_VIEW;
const portraitViews = {
  正面: { yaw: 0, pitch: 0.025, zoom: 1 },
  侧面: { yaw: -Math.PI / 2, pitch: 0.025, zoom: 1 },
  背面: { yaw: Math.PI, pitch: 0.025, zoom: 1 },
  面容: { yaw: -0.28, pitch: -0.025, zoom: 3.7 },
};

interface Controls {
  eye: Viewpoint;
  frameGate: boolean;
  orbit: number;
  tilt: number;
  zoom: number;
  portrait: { yaw: number; pitch: number; zoom: number };
  keys: Set<string>;
  drag?: { id: number; x: number; y: number };
  redraw?: () => void;
}

interface RigProps {
  world: GardenWorld;
  controls: RefObject<Controls>;
  compass: RefObject<HTMLDivElement | null>;
  pins: RefObject<HTMLDivElement | null>;
  overview: boolean;
  inspecting: boolean;
  site: GardenSite;
  nearby?: Resident;
  room?: RoomStop;
  door: DoorState;
  zone?: GateZone;
  setSite: (site: GardenSite) => void;
  setNearby: (npc?: Resident) => void;
  setRoom: (room?: RoomStop) => void;
  setZone: (zone?: GateZone) => void;
}

/** 相机与标记同帧更新；停下后不再请求帧，跨房间或进出交互范围才更新 React。 */
function CameraRig({ world, controls, compass, pins, overview, inspecting, site, nearby, room, door, zone,
  setSite, setNearby, setRoom, setZone }: RigProps) {
  const projected = useRef(new Vector3());
  const wasMoving = useRef(false);
  useFrame(({ camera, size, invalidate, viewport, setDpr }, delta) => {
    const { eye, keys, orbit, tilt, zoom, drag } = controls.current;
    const moving = !!drag || keys.size > 0;
    // 按需绘制的首帧包含静止时长。连续慢帧只降低移动中的像素比，不替换精模。
    const dt = Math.min(delta, wasMoving.current ? 0.18 : 1 / 60);
    if (moving && wasMoving.current && delta > 0.065 && viewport.dpr > 0.7) setDpr(0.7);
    if (!moving && viewport.dpr < viewport.initialDpr) setDpr(viewport.initialDpr);
    wasMoving.current = moving;
    const angle = inspecting ? 24 : !overview && size.width < size.height ? PORTRAIT_FOV : fov;
    if (camera instanceof PerspectiveCamera && camera.fov !== angle) {
      camera.fov = angle;
      camera.updateProjectionMatrix();
    }
    if (inspecting) {
      // 围绕静止人物运镜，放大时从全身构图平移到眉眼，避免广角近拍变形。
      const portrait = controls.current.portrait;
      const span = Math.max(2.08, 1.12 * size.height / size.width) / portrait.zoom;
      const radius = span / (2 * Math.tan(angle * Math.PI / 360));
      const target = 0.84 + 0.85 * (1 - 1 / portrait.zoom);
      const ground = radius * Math.cos(portrait.pitch);
      camera.position.set(Math.sin(portrait.yaw) * ground, target + Math.sin(portrait.pitch) * radius, Math.cos(portrait.yaw) * ground);
      camera.lookAt(0, target, 0);
      return;
    }
    if (overview) {
      const { x, width } = world.bounds;
      const depth = world.bounds.depth + GATE.apron, z = world.bounds.z + GATE.apron / 2;
      const c = Math.abs(Math.cos(orbit)), s = Math.abs(Math.sin(orbit));
      const spanX = c * width + s * depth, spanZ = s * width + c * depth;
      const extent = Math.max(spanX * size.height / size.width, spanZ * Math.sin(tilt));
      const distance = (extent * 1.15 / Math.tan(fov * Math.PI / 360) + spanZ * Math.cos(tilt)) / (2 * zoom);
      const ground = Math.cos(tilt) * distance;
      camera.position.set(x + Math.sin(orbit) * ground, distance * Math.sin(tilt), z + Math.cos(orbit) * ground);
      camera.lookAt(x, 0, z);
      camera.updateMatrixWorld();
      const markers = pins.current?.children;
      if (markers) world.sites.forEach((stop, i) => {
        const p = projected.current.set(stop.x, 3, stop.z).project(camera);
        const marker = markers[i] as HTMLButtonElement;
        marker.hidden = p.z > 1 || Math.abs(p.x) > 1 || Math.abs(p.y) > 1;
        marker.style.transform = `translate(${(p.x + 1) * size.width / 2}px, ${(1 - p.y) * size.height / 2}px)`;
      });
    } else {
      if (controls.current.frameGate) {
        Object.assign(eye, gatePose(world.gate, 'main-gate', size.width / size.height));
      }
      if (keys.size) {
        controls.current.frameGate = false;
        const down = (...codes: string[]) => Number(codes.some((code) => keys.has(code)));
        eye.yaw += (down('ArrowLeft') - down('ArrowRight')) * dt * 1.9;
        const forward = down('KeyW', 'ArrowUp') - down('KeyS', 'ArrowDown');
        const right = down('KeyD') - down('KeyA');
        const step = (down('ShiftLeft', 'ShiftRight') ? 7 : 3.2) * dt / Math.max(1, Math.hypot(right, forward));
        const c = Math.cos(eye.yaw), s = Math.sin(eye.yaw);
        walk(world, eye, (right * c - forward * s) * step, (-forward * c - right * s) * step, door);
        invalidate();
      }
      camera.position.set(eye.x, EYE_HEIGHT + gateElevation(world.gate, eye), eye.z);
      camera.rotation.set(eye.pitch, eye.yaw, 0, 'YXZ');
      const currentZone = gateZone(world.gate, eye);
      if (currentZone !== zone) setZone(currentZone);
      const distance = (p: { x: number; z: number }) => Math.hypot(eye.x - p.x, eye.z - p.z);
      const closest = currentZone ? world.gate.site : world.sites.reduce((a, b) => distance(a) < distance(b) ? a : b);
      if (closest !== site) setSite(closest);
      const currentRoom = closest === world.home ? roomAt(eye) : undefined;
      if (room !== currentRoom) setRoom(currentRoom);
      const actor = world.residents.find((n) => n.at === closest.node.id && distance(n) < 4.5 &&
        (n.at !== '潇湘馆' || currentRoom === 'study'));
      if (actor !== nearby) setNearby(actor);
    }
    if (compass.current) compass.current.style.transform = `rotate(${overview ? orbit : eye.yaw}rad)`;
  });
  return null;
}

function chapterHref(chapter: number) {
  // 台词池标注的 chapters/红楼梦/NNN.md 是程高本，不跟随阅读器前八十回默认脂本。
  return readChapterPath(map.slug, map.book, chapter, '程高本');
}

type ReadingSubject = Resident | GardenSite | 'main-gate';

function Reading({ subject, room, close }: { subject: ReadingSubject; room?: RoomStop; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [index, setIndex] = useState(0);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  const gate = subject === 'main-gate';
  const actor = !gate && 'sprite' in subject ? subject : null;
  const place = !gate && 'node' in subject ? subject.node : null;
  const stop = room && place ? ROOM_STOPS[room] : undefined;
  const lines = actor && pools[actor.id];
  const line = lines?.[index];
  return (
    <dialog ref={ref} className="g3-reading" aria-labelledby="g3-title" onClose={close}
      onClick={(e) => { if (e.target === e.currentTarget) close(); }}>
      <article>
        <button className="g3-close" type="button" aria-label="关闭" onClick={close}>×</button>
        <div className="g3-eyebrow">{gate ? '门楼出处 · 脂砚斋本' : actor ? `原著摘句 · ${actor.at}` : `园中小记 · ${place?.zone}`}</div>
        <h2 id="g3-title" className="brand">{gate ? '大观园正门' : actor?.name ?? place?.name}</h2>
        {gate && (
          <>
            <blockquote>「你且把园门都关上，我们先瞧了外面再进去。」</blockquote>
            <p>第十七回，贾政从正面看五间园门。桶瓦泥鳅脊下，门窗细雕而不施朱粉；水磨群墙下是刻西番草的白石台矶，两翼粉墙以虎皮石垫底。</p>
            <p>开门只见翠嶂。循藤萝下的小径进山口，镜面白石上展示的是宝玉拟的「曲径通幽处」。第十八回元春才赐名「大观园」，所以门上没挂园名匾。</p>
            <p>六道柱线分五间，中间设双扇门，左右配槛窗。朝向、尺寸、开门位置和花纹是美术推演。</p>
            <footer>
              <a href="/honglou/l/大观园">大观园</a>
              <a href="/honglou/l/曲径通幽">曲径通幽</a>
              {[17, 18].map((ch) => <a key={ch} href={readChapterPath(map.slug, map.book, ch, '脂砚斋本')}>第{ch}回</a>)}
            </footer>
          </>
        )}
        {actor && !line && <p role="alert">未找到该人物的原文摘句，请查看<a href={actor.link}>人物小传</a>。</p>}
        {actor && lines && line && (
          <>
            <blockquote>「{line.text}」</blockquote>
            <p>程高本 · 第{line.chapter}回　{index + 1} / {lines.length}</p>
            <footer>
              <button type="button" onClick={() => setIndex((index + 1) % lines.length)}>下一句</button>
              <a href={actor.link}>人物小传</a>
              <a className="g3-primary" href={chapterHref(line.chapter)}>读第{line.chapter}回 →</a>
            </footer>
          </>
        )}
        {place && (
          <>
            {stop ? (
              <>
                <h3>{stop.label}</h3>
                <p>{stop.note}</p>
                {(room === 'desk' || room === 'bedroom') && (
                  <p>
                    <a href={chapterHref(26)} className="underline">第二十六回</a>写的是碧纱窗。
                    <a href={chapterHref(40)} className="underline">第四十回</a>贾母见竹子已绿，吩咐改用银红软烟罗，又名霞影纱。可在此试换两种窗纱。
                  </p>
                )}
                <p>方位、尺度与家具样式为美术推演，并非某一回的原景。</p>
              </>
            ) : (
              <>
                {place.plaque && <h3>匾 · {place.plaque}</h3>}
                {place.couplet && <blockquote>{place.couplet.upper}<br />{place.couplet.lower}</blockquote>}
                <p>{place.summary}</p>
                {place.plants.length > 0 && <p>草木：{place.plants.join('、')}</p>}
              </>
            )}
            <footer>
              <a href={`/${map.slug}/l/${encodeURIComponent(place.id)}`}>地点词条 →</a>
              {(stop?.chapters ?? place.chapters).map((ch) => <a key={ch} href={chapterHref(ch)}>第{ch}回</a>)}
            </footer>
          </>
        )}
      </article>
    </dialog>
  );
}

function Unavailable({ message }: { message: string }) {
  return (
    <section className="graph-explorer flex flex-col items-center justify-center gap-5 px-6 text-center" role="alert">
      <h1 className="brand text-3xl text-amber-100">大观园 3D 漫游</h1>
      <p>{message}</p>
      <MapCrossLinks bookSlug={map.slug} current="scene3d" size="sm" />
      <button type="button" className="text-amber-200 underline" onClick={() => location.reload()}>重试</button>
    </section>
  );
}

function Tour() {
  const [world] = useState(() => buildGarden(map.nodes, scene.npcs));
  const { home, gate } = world;
  const [query] = useState(() => new URLSearchParams(window.location.search));
  const view = query.get('view');
  const fromPortrait = view === 'daiyu';
  const startRoom = roomStop(view);
  const startGate = gateView(view);
  const requested = fromPortrait || startRoom || startGate ? null : query.get('place');
  const initial = startGate ? gate.site : world.sites.find((s) => s.node.id === requested);
  const startEye = startGate ? gatePose(gate, startGate)
    : fromPortrait ? STUDY_VIEW : startRoom ? COURT_VIEWS[startRoom] : (initial ?? home).entry;
  const [site, setSite] = useState(initial ?? home);
  const [nearby, setNearby] = useState<Resident>();
  const [room, setRoom] = useState<RoomStop | undefined>(startRoom);
  const [zone, setZone] = useState(() => gateZone(gate, startEye));
  const [door, setDoor] = useState<DoorState>(startGate === 'gate-open' || startGate === 'gate-path' ? 'open' : 'closed');
  const [silk, setSilk] = useState<WindowSilk>('green');
  const [reading, setReading] = useState<ReadingSubject | null>(null);
  const [overview, setOverview] = useState(false);
  const [portraitMode, setPortraitMode] = useState<'direct' | 'tour' | null>(fromPortrait ? 'direct' : null);
  const inspecting = portraitMode !== null;
  const [moonGate, setMoonGate] = useState(false);
  const [gateStatus, setGateStatus] = useState<CourtStatus>('idle');
  const [courtStatus, setCourtStatus] = useState<CourtStatus>('idle');
  const [actorStatus, setActorStatus] = useState<CourtStatus>('idle');
  const [ready, setReady] = useState(false);
  const [lost, setLost] = useState(false);
  const controls = useRef<Controls>({
    eye: { ...startEye }, frameGate: startGate === 'main-gate',
    keys: new Set(), orbit: 0, tilt: 1.08, zoom: 1,
    portrait: { ...portraitViews.正面 },
  });
  const compass = useRef<HTMLDivElement>(null);
  const pins = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const atDoor = zone && zone !== 'path';
  const turning = door === 'opening' || door === 'closing';

  function stop() {
    controls.current.keys.clear();
    controls.current.drag = undefined;
    controls.current.redraw?.();
  }
  function arrive(dest: GardenSite, eye: Viewpoint = dest.entry, gateStop?: GateView) {
    stop();
    controls.current.eye = { ...eye };
    controls.current.frameGate = gateStop === 'main-gate';
    setMoonGate(eye === COURT_VIEWS.gate);
    setZone(gateZone(gate, eye));
    if (gateStop) setDoor(gateStop === 'gate-open' || gateStop === 'gate-path' ? 'open' : 'closed');
    const nextRoom = dest === home ? roomAt(eye) : undefined;
    setRoom(nextRoom);
    setSite(dest);
    setOverview(false);
    const url = new URL(window.location.href);
    const nextView = gateStop ?? nextRoom;
    if (nextView) url.searchParams.set('view', nextView);
    else url.searchParams.delete('view');
    if (dest === home || gateStop) url.searchParams.delete('place');
    else url.searchParams.set('place', dest.node.id);
    window.history.replaceState(window.history.state, '', url);
    controls.current.redraw?.();
  }
  function visitGate(stop: GateView) {
    arrive(gate.site, gatePose(gate, stop), stop);
  }
  function toggleDoor() {
    const here = gateZone(gate, controls.current.eye);
    if (turning || !here || here === 'swing') return;
    stop();
    setDoor(door === 'closed' ? 'opening' : 'closing');
  }
  function switchView() {
    stop();
    controls.current.zoom = 1;
    setOverview((prev) => !prev);
  }
  function showPortrait(open: boolean) {
    stop();
    controls.current.portrait = { ...portraitViews.正面 };
    setPortraitMode(open ? 'tour' : null);
    const url = new URL(window.location.href);
    if (open) url.searchParams.set('view', 'daiyu');
    else if (room || portraitMode === 'direct') url.searchParams.set('view', room ?? 'study');
    else url.searchParams.delete('view');
    window.history.replaceState(window.history.state, '', url);
  }
  function zoomBy(factor: number) {
    const c = controls.current;
    if (inspecting) c.portrait.zoom = MathUtils.clamp(c.portrait.zoom * factor, 1, 4.6);
    else c.zoom = MathUtils.clamp(c.zoom * factor, 0.8, 3.2);
    c.redraw?.();
  }
  function read(subject: ReadingSubject) {
    stop();
    setReading(subject);
  }

  useEffect(() => {
    const el = canvas.current;
    const onLost = () => { stop(); setLost(true); };
    el?.addEventListener('webglcontextlost', onLost);
    window.addEventListener('blur', stop);
    document.addEventListener('visibilitychange', stop);
    return () => {
      el?.removeEventListener('webglcontextlost', onLost);
      window.removeEventListener('blur', stop);
      document.removeEventListener('visibilitychange', stop);
    };
  }, [ready]);

  useEffect(() => {
    if (reading || lost) return;
    const c = controls.current;
    function keydown(e: KeyboardEvent) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.target instanceof HTMLSelectElement) return;
      if (inspecting) {
        if (e.key === 'Escape') showPortrait(false);
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
          c.portrait.yaw += e.key === 'ArrowLeft' ? 0.15 : -0.15;
          c.redraw?.();
        } else if (e.key === '+' || e.key === '=') zoomBy(1.15);
        else if (e.key === '-') zoomBy(1 / 1.15);
        else return;
        e.preventDefault();
        return;
      }
      if (overview) {
        if (e.key === 'Escape') switchView();
        return;
      }
      if (e.code === 'KeyE' && !e.repeat) {
        if (atDoor) toggleDoor();
        else read(nearby ?? site);
      }
      if (!moveKeys.includes(e.code)) return;
      e.preventDefault();
      c.keys.add(e.code);
      c.redraw?.();
    }
    const keyup = (e: KeyboardEvent) => c.keys.delete(e.code);
    window.addEventListener('keydown', keydown);
    window.addEventListener('keyup', keyup);
    return () => {
      window.removeEventListener('keydown', keydown);
      window.removeEventListener('keyup', keyup);
    };
  }, [overview, inspecting, reading, lost, site, nearby, zone, door]);

  if (lost) return <Unavailable message="浏览器中断了三维绘制，请重试或切换地图。" />;
  const inStudy = room === 'study';
  return (
    <section className="garden3d graph-explorer" data-overview={overview} data-court={courtStatus}
      data-gate={gateStatus} data-door={door} data-gate-zone={zone}
      data-inspecting={inspecting} data-actor={actorStatus} aria-label={inspecting ? '林黛玉 3D 近观' : '大观园 3D 漫游'}>
      <Canvas ref={canvas} flat shadows="percentage" frameloop="demand" dpr={[1, 1.5]}
        camera={{ fov, near: overview ? 1 : 0.045, far: 2400 }}
        onCreated={({ gl, invalidate }) => {
          controls.current.redraw = invalidate;
          gl.shadowMap.autoUpdate = false;
          gl.shadowMap.needsUpdate = true;
          setReady(true);
        }}
        onPointerDown={(e) => {
          if (e.button !== 0 || controls.current.drag || !canvas.current) return;
          canvas.current.setPointerCapture(e.pointerId);
          controls.current.drag = { id: e.pointerId, x: e.clientX, y: e.clientY };
        }}
        onLostPointerCapture={(e) => {
          if (controls.current.drag?.id !== e.pointerId) return;
          controls.current.drag = undefined;
          controls.current.redraw?.();
        }}
        onPointerMove={(e) => {
          const from = controls.current.drag;
          if (!from || e.pointerId !== from.id) return;
          const dx = (e.clientX - from.x) * 0.005, dy = (e.clientY - from.y) * 0.005;
          const c = controls.current;
          if (inspecting) {
            c.portrait.yaw -= dx * 1.7;
            c.portrait.pitch = MathUtils.clamp(c.portrait.pitch + dy * 0.65, -0.24, 0.4);
          } else if (overview) {
            c.orbit -= dx;
            c.tilt = MathUtils.clamp(c.tilt + dy, 0.45, 1.5);
          } else {
            c.frameGate = false;
            c.eye.yaw += dx;
            c.eye.pitch = MathUtils.clamp(c.eye.pitch + dy, -1.22, 1.22);
          }
          from.x = e.clientX;
          from.y = e.clientY;
          c.redraw?.();
        }}
        onWheel={(e) => { if (overview || inspecting) zoomBy(e.deltaY > 0 ? 1 / 1.15 : 1.15); }}
      >
        <CameraRig {...{ world, controls, compass, pins, overview, inspecting, site, nearby, room, door, zone,
          setSite, setNearby, setRoom, setZone }} />
        <GardenLandscape world={world} overview={overview} inspecting={inspecting} silk={silk} actorFailed={actorStatus === 'failed'}
          onStatus={setCourtStatus} onActorStatus={setActorStatus} onGateStatus={setGateStatus}
          visitingGate={!overview && !!zone} door={door} onToggleDoor={toggleDoor} onDoorEnd={setDoor} onGateRead={() => read('main-gate')}
          onRead={() => { if (site === home) read(home); }}
          onTalk={(actor) => { if (actor.at === site.node.id) read(actor); }} />
      </Canvas>

      {inspecting ? (
        <div className="g3-portrait">
          <header>
            <span className="g3-eyebrow">红楼梦 · 人物近观</span>
            <h1 className="brand">林黛玉</h1>
            <a href={chapterHref(23)}>花锄与花囊 · 第 23 回 ↗</a>
          </header>
          <button type="button" className="g3-btn g3-return" onClick={() => showPortrait(false)}>
            ← {portraitMode === 'direct' ? '进入书房' : '返回漫游'}
          </button>
          {actorStatus === 'failed' ? (
            <p className="g3-note" role="alert">黛玉模型加载失败。<button type="button" className="underline" onClick={() => location.reload()}>重试</button></p>
          ) : actorStatus !== 'ready' ? (
            <p className="g3-note" role="status">正在载入林黛玉模型…</p>
          ) : (
            <div className="g3-angles" role="group" aria-label="人物视角">
              {Object.entries(portraitViews).map(([label, view]) => (
                <button key={label} type="button" onClick={() => {
                  controls.current.portrait = { ...view };
                  controls.current.redraw?.();
                }}>{label}</button>
              ))}
              <button type="button" aria-label="缩小" onClick={() => zoomBy(0.8)}>−</button>
              <button type="button" aria-label="放大" onClick={() => zoomBy(1.25)}>＋</button>
            </div>
          )}
          <p className="g3-gesture">拖动旋转 · 滚轮或 ± 缩放</p>
        </div>
      ) : (
      <>
      {!ready && <p className="g3-loading" role="status">正在绘制园林…</p>}
      {!overview && zone && gateStatus === 'loading' && <p className="g3-note" role="status">正在载入正门与翠嶂…</p>}
      {!overview && zone && gateStatus === 'failed' && (
        <p className="g3-note" role="alert">正门精模加载失败，当前显示简模。<button type="button" className="underline" onClick={() => location.reload()}>重新加载</button></p>
      )}
      {!overview && site === home && courtStatus === 'loading' && <p className="g3-note" role="status">正在载入潇湘馆精模…</p>}
      {!overview && inStudy && courtStatus === 'ready' && actorStatus === 'loading' && <p className="g3-note" role="status">正在载入林黛玉模型…</p>}
      {!overview && site === home && courtStatus === 'failed' && (
        <p className="g3-note" role="alert">精模加载失败，当前显示简模。<button type="button" className="underline" onClick={() => location.reload()}>重新加载</button></p>
      )}
      {!overview && site === home && courtStatus === 'ready' && actorStatus === 'failed' && (
        <p className="g3-note" role="alert">黛玉模型加载失败，暂用立绘。<button type="button" className="underline" onClick={() => location.reload()}>重试</button></p>
      )}
      {overview && (
        <div ref={pins} className="g3-pins">
          {world.sites.map((s) => (
            <button key={s.node.id} type="button" onClick={() => arrive(s)} aria-label={`前往${s.node.name}`}
              className={landmarks.has(s.node.id) ? 'g3-landmark' : undefined} aria-current={s === site}>
              <span>{s.node.name}</span>
            </button>
          ))}
        </div>
      )}
      <div className="g3-top">
        <div className="g3-place">
          <a href="/honglou/maps" aria-label="返回空间地图">←</a>
          <label>
            <span className="g3-eyebrow">大观园 · {world.sites.length} 景</span>
            <span className="g3-name brand">{atDoor ? '大观园正门' : site.node.name} <small>⌄</small></span>
            <select aria-label="选择漫游地点" value={atDoor ? 'main-gate' : site.node.id} onChange={(e) => {
              const value = e.currentTarget.value;
              if (value === 'main-gate') visitGate(value);
              else {
                const dest = world.sites.find((s) => s.node.id === value);
                if (dest) arrive(dest);
              }
              e.currentTarget.blur();
            }}>
              <option value="main-gate">大观园正门</option>
              {ZONE_ORDER.map((zone) => (
                <optgroup key={zone} label={ZONE_LABELS[zone]}>
                  {world.sites.filter((s) => s.node.zone === zone).map((s) => (
                    <option key={s.node.id} value={s.node.id}>{s.node.name}</option>
                  ))}
                </optgroup>
              ))}
            </select>
          </label>
        </div>
        <div className="g3-tools">
          <button type="button" className="g3-btn" aria-pressed={overview} onClick={switchView}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true">
              <path d="m2 6 6-3 8 3 6-3v15l-6 3-8-3-6 3z M8 3v15 M16 6v15" />
            </svg>
            {overview ? '返回漫游' : '俯瞰全园'}
          </button>
          {(overview || (!zone && site !== home)) && (
            <button type="button" className="g3-btn" onClick={() => visitGate('main-gate')}>大观园正门</button>
          )}
          {!overview && site === home && (
            <>
              <button type="button" className="g3-btn" onClick={() => arrive(home, moonGate ? home.entry : COURT_VIEWS.gate)}>
                {moonGate ? '回正院' : '月洞门'}
              </button>
              <button type="button" className="g3-btn" onClick={() => showPortrait(true)}>黛玉近观</button>
            </>
          )}
          <div className="g3-compass" aria-hidden="true"><div ref={compass}>北</div></div>
        </div>
      </div>
      {!overview && zone && (
        <nav className="g3-interior" aria-label="大观园正门导览">
          <label className="g3-btn">
            正门导览 <span aria-hidden="true">⌄</span>
            <select aria-label="正门导览" value="" onChange={(e) => {
              const stop = gateView(e.currentTarget.value);
              if (stop) visitGate(stop);
              e.currentTarget.blur();
            }}>
              <option value="" disabled>选择看点</option>
              {Object.entries(GATE_VIEWS).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
            </select>
          </label>
          {zone === 'outside' && door === 'open' && (
            <button type="button" className="g3-btn" onClick={() => visitGate('gate-open')}>上阶看山</button>
          )}
          {(zone === 'steps' || zone === 'inside') && door === 'open' && (
            <button type="button" className="g3-btn" onClick={() => visitGate('gate-path')}>循径看题石</button>
          )}
          {zone === 'path' && (
            <button type="button" className="g3-btn" onClick={() => visitGate('main-gate')}>门外正观</button>
          )}
        </nav>
      )}
      {!overview && site === home && (
        <nav className="g3-interior" aria-label="潇湘馆导览">
          <label className="g3-btn">
            {room ? ROOM_STOPS[room].label : '馆内导览'} <span aria-hidden="true">⌄</span>
            <select aria-label="馆内导览" value="" onChange={(e) => {
              const key = roomStop(e.currentTarget.value);
              if (key) arrive(home, COURT_VIEWS[key]);
              e.currentTarget.blur();
            }}>
              <option value="" disabled>选择看点</option>
              {Object.entries(ROOM_STOPS).map(([key, stop]) => <option key={key} value={key}>{stop.label}</option>)}
            </select>
          </label>
          {!room && <button type="button" className="g3-btn" onClick={() => visitGate('main-gate')}>大观园正门</button>}
          {(room === 'desk' || room === 'bedroom') && courtStatus === 'ready' && (
            <button type="button" className="g3-btn" aria-pressed={silk === 'rose'}
              onClick={() => setSilk(silk === 'green' ? 'rose' : 'green')}>
              {silk === 'rose' ? '换回碧纱' : '试换霞影纱'}
            </button>
          )}
        </nav>
      )}
      {requested && !initial && site === home && courtStatus === 'ready' && <p className="g3-note" role="status">未找到该地点，当前位于潇湘馆。</p>}
      <div className="g3-bottom">
        <div className="g3-help">
          {overview ? '拖动旋转 · 缩放后点标记前往' : (
            <><span>W A S D　行走　·　拖动环顾　·　{atDoor ? 'E 开合园门' : 'E 互动'}</span><span>按住方向键行走 · 拖动环顾</span></>
          )}
          <small>园林方位与尺寸为艺术推演，非测绘复原</small>
        </div>
        {!overview && (
          <div className="g3-pad" aria-label="行走方向">
            {directions.map(([code, label, arrow]) => (
              <button key={code} type="button" aria-label={label}
                onContextMenu={(e) => e.preventDefault()}
                onPointerDown={(e) => {
                  e.currentTarget.setPointerCapture(e.pointerId);
                  controls.current.keys.add(code);
                  controls.current.redraw?.();
                }}
                onLostPointerCapture={() => controls.current.keys.delete(code)}>{arrow}</button>
            ))}
          </div>
        )}
        <div className="g3-actions">
          {overview ? (
            <>
              <button type="button" className="g3-btn" onClick={() => zoomBy(0.8)} aria-label="缩小">−</button>
              <button type="button" className="g3-btn" onClick={() => zoomBy(1.25)} aria-label="放大">＋</button>
            </>
          ) : (
            <>
              {zone && <button type="button" className="g3-btn" onClick={() => read('main-gate')}>门楼出处</button>}
              {atDoor ? (
                <button type="button" className="g3-btn g3-primary" disabled={turning || zone === 'swing'}
                  onClick={toggleDoor} aria-live="polite">
                  {zone === 'swing' ? '请先移出门道' : turning ? (door === 'opening' ? '开门中…' : '合门中…') :
                    door === 'open' ? '合上园门' : '推开园门'}
                </button>
              ) : (
                <button type="button" className="g3-btn" onClick={() => read(site)}>{room ? '陈设出处' : '地点小记'}</button>
              )}
              {nearby && <button type="button" className="g3-btn g3-primary" onClick={() => read(nearby)}>与{nearby.name}交谈</button>}
              {!nearby && site === home && (
                <button type="button" className="g3-btn g3-primary" onClick={() => arrive(home, STUDY_VIEW)}>
                  {room ? '回明间' : '走进书房 →'}
                </button>
              )}
            </>
          )}
          {(overview || site !== home || room) && <button type="button" className="g3-btn" onClick={() => arrive(home)}>回竹径</button>}
        </div>
      </div>
      {reading && <Reading subject={reading} room={room} close={() => setReading(null)} />}
      </>
      )}
    </section>
  );
}

export default class Garden3D extends Component {
  state = { failed: false, supported: WebGL.isWebGL2Available() };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: Error) {
    console.error('大观园三维场景载入失败', error);
  }

  render(): ReactNode {
    if (!this.state.supported) return <Unavailable message="浏览器未开启 WebGL 2，请启用硬件加速或切换地图。" />;
    if (this.state.failed) return <Unavailable message="三维场景或美术资源载入失败，请重试或切换地图。" />;
    return <Tour />;
  }
}
