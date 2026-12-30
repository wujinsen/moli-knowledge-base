import { Suspense, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useFrame, useLoader, useThree, type ThreeEvent } from '@react-three/fiber';
import {
  BufferGeometry, CanvasTexture, Color, DoubleSide, Float32BufferAttribute,
  InstancedMesh, Mesh, Object3D, SRGBColorSpace, TextureLoader, type Group,
} from 'three';
import type { GardenPart, GardenWorld } from '../lib/garden3d';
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
  onRead: () => void;
  onTalk: (actor: Resident) => void;
  onStatus: (status: CourtStatus) => void;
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

/** 近观、漫游使用同一个人物对象；只有进入院落范围才加载建筑和光照。 */
function useCourtyard({ overview, inspecting, onStatus, onActorStatus }: Props) {
  const { gl, invalidate } = useThree();
  const [range, setRange] = useState<'unvisited' | 'near' | 'far'>('unvisited');
  const [loader, setLoader] = useState<ModelLoader>();
  useFrame(({ camera }) => {
    if (overview || inspecting) return;
    const distance = Math.hypot(camera.position.x, camera.position.z);
    if (range !== 'near' && distance < 38) setRange('near');
    if (range === 'near' && distance > 48) setRange('far');
  });
  const requested = range !== 'unvisited';
  // 从人物深链回书房时，要等下一帧才知道相机已入园，这一帧也保留解码器。
  const wantAssets = requested || inspecting || loader !== undefined;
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
        onActorStatus('failed');
      }
    });
    return () => { active = false; decoder?.dispose(); };
  }, [gl, wantAssets, onStatus, onActorStatus]);
  const model = useModel(requested ? loader : undefined, 'xiaoxiang', onStatus);
  const actor = useModel(loader, 'lin-daiyu', onActorStatus);
  const near = range === 'near' && !overview;
  useLayoutEffect(() => {
    gl.shadowMap.needsUpdate = true;
    invalidate();
  }, [gl, model, actor, near, inspecting, invalidate]);
  return { court: near ? model : undefined, daiyu: near || inspecting ? actor : undefined };
}

export default function GardenLandscape(props: Props) {
  const { world, overview, inspecting, actorFailed, onRead, onTalk } = props;
  const { parts, residents, proxy } = world;
  const { court, daiyu } = useCourtyard(props);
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
      {!overview && <fog attach="fog" args={['#e4ebd6', 15, court ? 64 : 129]} />}
      <hemisphereLight args={['#fffbee', '#d4c6ad', court ? 1.1 : 1.95]} />
      <directionalLight position={[-12, 19, 14]} intensity={court ? 3.35 : 2.24} color="#ffefce" castShadow
        shadow-mapSize={[2048, 2048]} shadow-camera-left={-17} shadow-camera-right={17}
        shadow-camera-top={17} shadow-camera-bottom={-17} shadow-camera-far={68}
        shadow-normalBias={0.022} shadow-bias={-0.00015} />
      <Instances parts={parts.box}><boxGeometry /></Instances>
      <Instances parts={parts.post}><cylinderGeometry args={[0.5, 0.5, 1, 10]} /></Instances>
      <Instances parts={parts.stone}><dodecahedronGeometry args={[0.56]} /></Instances>
      {!overview && <Instances parts={parts.hill}><dodecahedronGeometry args={[0.56]} /></Instances>}
      <Instances parts={parts.roof}><primitive object={roof} attach="geometry" /></Instances>
      {court ? (
        <>
          <primitive object={court} onClick={(e: ThreeEvent<MouseEvent>) => {
            e.stopPropagation();
            if (e.delta < 5 && e.object instanceof Mesh && e.object.material.name === 'Ornament') onRead();
          }} />
          <pointLight position={[0, 2.91, -2.3]} color="#ffe3b3" intensity={5} distance={7} />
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
      {!overview && residents.map((actor) => {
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
