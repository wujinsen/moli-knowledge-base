import { Suspense, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useFrame, useLoader, useThree, type ThreeEvent } from '@react-three/fiber';
import {
  BufferGeometry, CanvasTexture, Color, DoubleSide, Float32BufferAttribute,
  InstancedMesh, Mesh, MeshStandardMaterial, Object3D, SRGBColorSpace, TextureLoader, type Group,
} from 'three';
import { GATE, type DoorState, type GardenPart, type GardenWorld, type WindowSilk } from '../lib/garden3d';
import type { createGardenLoader, GardenModel } from '../lib/loadXiaoxiang';

/** 同类构件只提交一批实例，竹叶、瓦顶等不各自占用一次绘制调用。 */
function Instances({ parts, children }: { parts: GardenPart[]; children: ReactNode }) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current!;
    const transform = new Object3D();
    const tint = new Color();
    parts.forEach(({ position, size, yaw, roll, color }, i) => {
      transform.position.set(...position);
      transform.scale.set(...size);
      transform.rotation.set(0, yaw, roll, 'YXZ');
      transform.updateMatrix();
      mesh.setMatrixAt(i, transform.matrix);
      mesh.setColorAt(i, tint.set(color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [parts]);
  return (
    <instancedMesh ref={ref} args={[undefined, undefined, parts.length]} castShadow receiveShadow>
      {children}
      <meshLambertMaterial side={DoubleSide} />
    </instancedMesh>
  );
}

/** 四坡从檐口收至正脊，檐角外翘；沿坡交替抬高窄条，形成瓦垄。 */
function tiledRoof() {
  const vertices: number[] = [];
  const corners = [[-0.5, 0.5], [0.5, 0.5], [0.5, -0.5], [-0.5, -0.5]];
  for (let side = 0; side < 4; side++) {
    const [ax, az] = corners[side], [bx, bz] = corners[(side + 1) % 4];
    const n = side % 2 ? 28 : 56;
    const point = (i: number, t: number) => {
      const u = i / n;
      const turn = Math.pow(2 * u - 1, 6) * 0.19 * (1 - t) ** 2;
      const tile = i % 2 ? 0.022 * (1 - t) : 0;
      return [
        (ax + (bx - ax) * u) * (1 - 0.44 * t),
        t * (0.42 + t * 0.58) + turn + tile,
        (az + (bz - az) * u) * (1 - t),
      ];
    };
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 5; j++) {
        const a = point(i, j / 5), b = point(i + 1, j / 5);
        const c = point(i + 1, (j + 1) / 5), d = point(i, (j + 1) / 5);
        vertices.push(...a, ...b, ...c);
        if (side % 2 === 0 || j !== 4) vertices.push(...a, ...c, ...d);
      }
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(vertices, 3));
  geometry.computeVertexNormals();
  return geometry;
}

function inscription(text: string, vertical: boolean) {
  const canvas = document.createElement('canvas');
  canvas.width = vertical ? 128 : 768;
  canvas.height = vertical ? 1024 : 192;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('无法绘制潇湘馆匾联');
  const { width: w, height: h } = canvas;
  ctx.fillStyle = vertical ? '#542c24' : '#163730';
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = '#d7ad64';
  for (const inset of [5, 12]) {
    ctx.lineWidth = inset === 5 ? 5 : 2;
    ctx.strokeRect(inset, inset, w - 2 * inset, h - 2 * inset);
  }
  ctx.fillStyle = '#ffe09a';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `bold ${vertical ? 86 : 120}px KaiTi, STKaiti, "Noto Serif SC", serif`;
  Array.from(text).forEach((char, i) => {
    const t = (i + 0.5) / text.length;
    ctx.fillText(char, vertical ? w / 2 : 45 + t * (w - 90), vertical ? 34 + t * (h - 68) : h / 2);
  });
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

function Sign({ text, side = 0, onRead }: { text: string; side?: number; onRead: () => void }) {
  const texture = useMemo(() => inscription(text, side !== 0), [text, side]);
  useEffect(() => () => texture.dispose(), [texture]);
  return (
    <mesh position={side ? [side * 1.84, 1.62, 1.26] : [0, 2.83, 1.39]}
      onClick={(e) => { if (e.delta < 5) onRead(); }}>
      <planeGeometry args={side ? [0.26, 2.08] : [3.1, 0.775]} />
      <meshBasicMaterial map={texture} />
    </mesh>
  );
}

export type Resident = GardenWorld['residents'][number];

function ResidentSprite({ actor, onTalk, indoors }: { actor: Resident; onTalk: (actor: Resident) => void; indoors: boolean }) {
  const source = useLoader(TextureLoader, actor.sprite);
  const texture = useMemo(() => {
    // 两张原立绘均为 3:2 透明画布，裁掉两侧留白，以免空白处也能点中人物。
    const map = source.clone();
    map.colorSpace = SRGBColorSpace;
    map.offset.x = 0.32;
    map.repeat.x = 0.36;
    map.needsUpdate = true;
    return map;
  }, [source]);
  useEffect(() => () => texture.dispose(), [texture]);
  function select(e: ThreeEvent<MouseEvent>) {
    e.stopPropagation();
    if (e.delta < 5) onTalk(actor);
  }
  return (
    <group position={[actor.x, 0, actor.z]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position-y={indoors ? 0.196 : 0.17} scale={[0.45, 0.23, 1]}>
        <circleGeometry args={[1, 20]} />
        <meshBasicMaterial color="#2a1910" transparent opacity={0.28} />
      </mesh>
      <sprite position-y={indoors ? 1.09 : 1.04} scale={[0.972, 1.8, 1]} onClick={select}>
        <spriteMaterial map={texture} color={indoors ? '#e5d5c2' : '#ffffff'} alphaTest={0.28} />
      </sprite>
    </group>
  );
}

export type CourtStatus = 'idle' | 'loading' | 'ready' | 'failed';
type ModelLoader = ReturnType<typeof createGardenLoader>;

interface Props {
  world: GardenWorld;
  overview: boolean;
  inspecting: boolean;
  actorFailed: boolean;
  visitingGate: boolean;
  door: DoorState;
  onToggleDoor: () => void;
  onDoorEnd: (state: 'closed' | 'open') => void;
  onGateRead: () => void;
  silk: WindowSilk;
  onRead: () => void;
  onTalk: (actor: Resident) => void;
  onStatus: (status: CourtStatus) => void;
  onGateStatus: (status: CourtStatus) => void;
  onActorStatus: (status: CourtStatus) => void;
}

function useModel(loader: ModelLoader | undefined, name: GardenModel, onStatus: Props['onStatus']) {
  const [model, setModel] = useState<Group>();
  useEffect(() => {
    if (!loader) return;
    let active = true;
    let loaded: Group | undefined;
    onStatus('loading');
    loader.load(name).then((group) => {
      if (!active) return loader.release(group);
      loaded = group;
      setModel(group);
      onStatus('ready');
    }).catch((error) => {
      console.error(`${name} 模型加载失败`, error);
      if (active) onStatus('failed');
    });
    return () => {
      active = false;
      if (loaded) loader.release(loaded);
    };
  }, [loader, name, onStatus]);
  return model;
}

/** 进入实景范围才请求资源，退出时多留十个场景单位，避免在分界处反复切换。 */
function useRange(x: number, z: number, radius: number, walking: boolean) {
  const [range, setRange] = useState<'unvisited' | 'near' | 'far'>('unvisited');
  useFrame(({ camera }) => {
    if (!walking) return;
    const distance = Math.hypot(camera.position.x - x, camera.position.z - z);
    if (range !== 'near' && distance < radius) setRange('near');
    if (range === 'near' && distance > radius + 10) setRange('far');
  });
  return range;
}

/** 正门、潇湘馆和人物共用解码器，不互相触发下载。离开后只卸下显示对象，重访复用。 */
function useGardenModels({ world, overview, inspecting, onStatus, onGateStatus, onActorStatus }: Props) {
  const { gl, invalidate } = useThree();
  const walking = !overview && !inspecting;
  const courtRange = useRange(0, 0, 38, walking);
  const gateRange = useRange(world.gate.x, world.gate.z + 6, 40, walking);
  const [loader, setLoader] = useState<ModelLoader>();
  const [fromPortrait] = useState(inspecting);
  const wantCourt = courtRange !== 'unvisited';
  const wantGate = gateRange !== 'unvisited';
  // 从人物深链回到书房时，下一帧才会检测到已在潇湘馆内。
  const wantActor = wantCourt || inspecting || fromPortrait;
  const wantAssets = wantGate || wantActor;
  useEffect(() => {
    if (!wantAssets) return;
    let active = true;
    let decoder: ModelLoader | undefined;
    import('../lib/loadXiaoxiang').then(({ createGardenLoader }) => {
      if (!active) return;
      decoder = createGardenLoader(gl);
      setLoader(decoder);
    }).catch((error) => {
      console.error('三维解码器加载失败', error);
      if (active) {
        onStatus('failed');
        onGateStatus('failed');
        onActorStatus('failed');
      }
    });
    return () => { active = false; decoder?.dispose(); };
  }, [gl, wantAssets, onStatus, onGateStatus, onActorStatus]);
  const court = useModel(wantCourt ? loader : undefined, 'xiaoxiang', onStatus);
  const gate = useModel(wantGate ? loader : undefined, 'main-gate', onGateStatus);
  const actor = useModel(wantActor ? loader : undefined, 'lin-daiyu', onActorStatus);
  const nearCourt = courtRange === 'near' && walking;
  const nearGate = gateRange === 'near' && walking;
  useLayoutEffect(() => {
    gl.shadowMap.needsUpdate = true;
    invalidate();
  }, [gl, court, gate, actor, nearCourt, nearGate, inspecting, invalidate]);
  return {
    court: nearCourt ? court : undefined, gate: nearGate ? gate : undefined,
    daiyu: nearCourt || inspecting ? actor : undefined, nearGate,
  };
}

const hinges = ['WestLeaf', 'EastLeaf'];

function swingDoors(root: Group, fraction: number) {
  const angle = fraction * Math.PI / 2;
  root.getObjectByName(hinges[0])!.rotation.y = angle;
  root.getObjectByName(hinges[1])!.rotation.y = -angle;
}

/** 两个命名门轴同时带动木雕和铜件。简模也使用相同门轴与开合状态。 */
function MainGate({ world: { gate }, model, door, onToggleDoor, onDoorEnd, onGateRead, visitingGate }:
  Pick<Props, 'world' | 'door' | 'onToggleDoor' | 'onDoorEnd' | 'onGateRead' | 'visitingGate'> & { model?: Group }) {
  const root = useRef<Group>(null);
  const started = useRef(0);
  const { gl, invalidate } = useThree();
  const { box, post, stone } = gate.proxy;
  useLayoutEffect(() => {
    started.current = performance.now();
  }, [door]);
  useLayoutEffect(() => {
    if (door === 'open' || door === 'closed') swingDoors(root.current!, door === 'open' ? 1 : 0);
    gl.shadowMap.needsUpdate = true;
    invalidate();
  }, [door, model, gl, invalidate]);
  useFrame(() => {
    if (door !== 'opening' && door !== 'closing') return;
    const t = Math.min(1, (performance.now() - started.current) / 1050);
    const eased = t * t * (3 - 2 * t);
    swingDoors(root.current!, door === 'opening' ? eased : 1 - eased);
    gl.shadowMap.needsUpdate = true;
    if (t < 1) invalidate();
    else onDoorEnd(door === 'opening' ? 'open' : 'closed');
  });
  function select(e: ThreeEvent<MouseEvent>) {
    e.stopPropagation();
    if (e.delta >= 5) return;
    if (hinges.some((name) => root.current?.getObjectByName(name)?.getObjectById(e.object.id))) onToggleDoor();
    else if (e.object instanceof Mesh && e.object.material.name === 'Inscription') onGateRead();
  }
  return (
    <group ref={root} position={[gate.x, 0, gate.z]} onClick={visitingGate ? select : undefined}>
      {model ? <primitive object={model} /> : (
        <>
          <Instances parts={box}><boxGeometry /></Instances>
          <Instances parts={post}><cylinderGeometry args={[0.5, 0.5, 1, 12]} /></Instances>
          <Instances parts={stone}><dodecahedronGeometry args={[0.56]} /></Instances>
          {hinges.map((name, i) => {
            const x = (i * 2 - 1) * GATE.hinge;
            return (
              <group key={name} name={name} position-x={x}>
                <mesh castShadow receiveShadow position={[-x / 2, GATE.base + 1.75, 0]}>
                  <boxGeometry args={[GATE.hinge, 3.5, 0.17]} />
                  <meshLambertMaterial color="#72503b" />
                </mesh>
              </group>
            );
          })}
        </>
      )}
    </group>
  );
}

export default function GardenLandscape(props: Props) {
  const { world, overview, inspecting, actorFailed, silk, onRead, onTalk } = props;
  const { parts, residents, proxy } = world;
  const { court, gate, daiyu, nearGate } = useGardenModels(props);
  const sunTarget = useMemo(() => new Object3D(), []);
  const invalidate = useThree((state) => state.invalidate);
  useLayoutEffect(() => {
    if (!court) return;
    court.traverse((obj) => {
      if (!(obj instanceof Mesh) || !(obj.material instanceof MeshStandardMaterial) || obj.material.name !== 'WindowSilk') return;
      // 窗纱背光的漫射只落在纱面，保留窗外竹影，不给整间屋子套色。
      const fabric = obj.material;
      fabric.color.set(silk === 'green' ? '#79d5bf' : '#ffa1a0');
      fabric.emissive.copy(fabric.color).multiplyScalar(0.16);
      fabric.opacity = 0.66;
    });
    invalidate();
  }, [court, silk, invalidate]);
  const roof = useMemo(tiledRoof, []);
  useEffect(() => () => roof.dispose(), [roof]);
  const house = world.home.node;
  if (inspecting) {
    return (
      <>
        <hemisphereLight args={['#fffbf3', '#d2d7d8', 1.66]} />
        <directionalLight position={[-2, 3.1, 3]} color="#ffede3" intensity={1.88} />
        <directionalLight position={[3, 1.4, 1]} color="#d6e5ff" intensity={0.62} />
        <directionalLight position={[1, 2.6, -3]} color="#ffebcd" intensity={1.7} />
        {daiyu && <primitive object={daiyu} />}
      </>
    );
  }
  return (
    <>
      {!overview && <fog attach="fog" args={['#e4ebd6', nearGate ? 24 : 15, nearGate ? 68 : court ? 64 : 129]} />}
      <hemisphereLight args={[gate ? '#f2f7ff' : '#fffbee', '#d4c6ad', court ? 1.1 : gate ? 1.2 : 1.95]} />
      <group position={nearGate ? [world.gate.x, 1, world.gate.z - 3] : [0, 0, 0]}>
        <primitive object={sunTarget} />
        <directionalLight target={sunTarget} position={nearGate ? [-13, 15, 22] : court ? [-8, 11.6, 18] : [-12, 19, 14]}
          intensity={gate ? 3.15 : court ? 3.35 : 2.24} color={gate ? '#fff0d8' : '#ffefce'} castShadow
          shadow-mapSize={[2048, 2048]} shadow-camera-left={nearGate ? -22 : -17} shadow-camera-right={nearGate ? 22 : 17}
          shadow-camera-top={17} shadow-camera-bottom={-17} shadow-camera-far={68}
          shadow-normalBias={0.022} shadow-bias={-0.00015} />
      </group>
      {nearGate && (
        <mesh position={[world.gate.x, -0.07, world.gate.z + 50]} rotation-x={-Math.PI / 2} receiveShadow>
          <planeGeometry args={[world.bounds.width, 102]} />
          <meshLambertMaterial color="#67694a" />
        </mesh>
      )}
      <Instances parts={parts.box}><boxGeometry /></Instances>
      <Instances parts={parts.post}><cylinderGeometry args={[0.5, 0.5, 1, 10]} /></Instances>
      <Instances parts={parts.stone}><dodecahedronGeometry args={[0.56]} /></Instances>
      {!overview && !court && !nearGate && <Instances parts={parts.hill}><dodecahedronGeometry args={[0.56]} /></Instances>}
      <Instances parts={parts.roof}><primitive object={roof} attach="geometry" /></Instances>
      <MainGate {...props} model={gate} />
      {court ? (
        <>
          <primitive object={court} onClick={(e: ThreeEvent<MouseEvent>) => {
            e.stopPropagation();
            if (e.delta < 5 && e.object instanceof Mesh && ['Ornament', 'Glass', 'WindowSilk'].includes(e.object.material.name)) onRead();
          }} />
          <pointLight position={[0, 2.91, -2.3]} color="#ffe7c0" intensity={4.2} distance={6} />
          <pointLight position={[-3.82, 2.36, -0.63]} color="#fff0d8" intensity={3.2} distance={5.5} />
          <pointLight position={[3.85, 2.36, -0.63]} color="#ffedd1" intensity={3.2} distance={5.5} />
        </>
      ) : (
        <>
          <Instances parts={proxy.box}><boxGeometry /></Instances>
          <Instances parts={proxy.post}><cylinderGeometry args={[0.5, 0.5, 1, 10]} /></Instances>
          <Instances parts={proxy.stone}><dodecahedronGeometry args={[0.56]} /></Instances>
          <Instances parts={proxy.ball}><sphereGeometry args={[0.5, 12, 8]} /></Instances>
          <Instances parts={proxy.leaf}><octahedronGeometry args={[0.5]} /></Instances>
          <Instances parts={proxy.roof}><primitive object={roof} attach="geometry" /></Instances>
        </>
      )}
      {!overview && !court && (
        <>
          {house.plaque && <Sign text={house.plaque} onRead={onRead} />}
          {house.couplet && (
            <>
              <Sign text={house.couplet.upper} side={1} onRead={onRead} />
              <Sign text={house.couplet.lower} side={-1} onRead={onRead} />
            </>
          )}
        </>
      )}
      {!overview && !props.visitingGate && residents.map((actor) => {
        if (actor.id !== '林黛玉' || actorFailed) {
          return (
            <Suspense key={actor.id} fallback={null}>
              <ResidentSprite actor={actor} onTalk={onTalk} indoors={!!court && actor.at === house.id} />
            </Suspense>
          );
        }
        if (!daiyu) return null;
        return (
          <group key={actor.id} position={[actor.x, court ? 0.193 : 0.162, actor.z]} rotation-y={-0.11}>
            <mesh rotation-x={-Math.PI / 2} position-y={0.004} scale={[0.35, 0.32, 1]}>
              <circleGeometry args={[1, 40]} />
              <meshBasicMaterial color="#2c1712" transparent opacity={0.36} />
            </mesh>
            <primitive object={daiyu} onClick={(e: ThreeEvent<MouseEvent>) => {
              e.stopPropagation();
              if (e.delta < 5) onTalk(actor);
            }} />
          </group>
        );
      })}
    </>
  );
}
