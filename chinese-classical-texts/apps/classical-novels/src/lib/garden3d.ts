import type mapData from '../data/红楼梦.garden_map.json';
import type sceneData from '../data/红楼梦.garden_scene_full.json';
import courtyard from '../data/honglou.court3d.json' with { type: 'json' };
import entrance from '../data/honglou.gate3d.json' with { type: 'json' };
import { mulberry32 } from './gardenSceneCoords.ts';

type Node = (typeof mapData.nodes)[number];
type Actor = (typeof sceneData.npcs)[number];
export interface GroundPoint { x: number; z: number }
export interface Viewpoint extends GroundPoint { yaw: number; pitch: number }
export interface GardenSite extends GroundPoint { node: Node; entry: Viewpoint }
interface Rect extends GroundPoint { width: number; depth: number }
type Shape = 'box' | 'post' | 'ball' | 'stone' | 'hill' | 'leaf' | 'roof';

/** 各构件用单位几何体批量绘制。屋顶以檐口为底，其余构件以中心定位。 */
export interface GardenPart {
  position: [number, number, number];
  size: [number, number, number];
  yaw: number;
  roll: number;
  color: string;
}

/** 同一份机位与碰撞边界由 Blender 导出，不从压缩后的顶点反推。 */
export const COURT_VIEWS = courtyard.views;
export const EYE_HEIGHT = courtyard.eye;
export const FIELD_OF_VIEW = courtyard.fov;
export const STUDY_VIEW: Viewpoint = COURT_VIEWS.study;
export const ROOM_STOPS = {
  study: {
    label: '明间奉茶', chapters: [17, 40, 64, 89],
    note: '第十七回写“一明两暗”。入门左手是书案，右手是里间。茶盘和盖碗取自第四十回，鲜果见第六十四回，壁上短琴见程高本第八十九回。',
  },
  desk: {
    label: '窗下书案', chapters: [40, 45, 64],
    note: '刘姥姥见窗下笔砚、满架书卷，误认是哥儿的书房。架上的玻璃绣球灯和案头《秋窗风雨夕》见第四十五回，砚下露出的纸角取意于第六十四回。',
  },
  bedroom: {
    label: '里间帐榻', chapters: [26, 34, 52, 89],
    note: '第二十六回写宝玉隔碧纱窗望见床榻。镜台锦袱、题诗旧帕见第三十四回，玉石条盆水仙见第五十二回。门边小对取自程高本第八十九回。',
  },
  rear: {
    label: '梨蕉后院', chapters: [17],
    note: '从里间小门出来，可见梨树、芭蕉和两间小退步。泉水从墙下引入，沿屋边窄沟流向前院。',
  },
};
export type RoomStop = keyof typeof ROOM_STOPS;
export type WindowSilk = 'green' | 'rose';

/** 园正门是「曲径通幽」南侧的建筑，不新增地点，也不复用潇湘馆月洞门的机位。 */
export const GATE = entrance;
export type GateView = keyof typeof entrance.views;
export const GATE_VIEWS: Record<GateView, string> = {
  'main-gate': '门外正观',
  'gate-eaves': '卷棚侧观',
  'gate-carving': '台矶石刻',
  'gate-open': '开门见山',
  'gate-path': '山口题石',
};
export type DoorState = 'closed' | 'opening' | 'open' | 'closing';
export type GateZone = 'outside' | 'steps' | 'swing' | 'inside' | 'path';
export const PORTRAIT_FOV = 78;
// 容纳门环的凸出量与访客半径，闭门阻挡与转动时的最外缘须一致。
const DOOR_CLEARANCE = 0.45;

export function gateView(value: string | null) {
  return Object.keys(GATE_VIEWS).find((key): key is GateView => key === value);
}

export function gatePose(center: GroundPoint, view: GateView, aspect = 16 / 9): Viewpoint {
  const pose = entrance.views[view];
  // 只后退门外全景机位，让窄屏也能看到两端的檐角，近景仍按实际行走尺度。
  const halfFov = (aspect < 1 ? PORTRAIT_FOV : FIELD_OF_VIEW) * Math.PI / 360;
  const z = view === 'main-gate'
    ? Math.max(pose.z, Math.min(entrance.apron - 1, 3.9 + 11.1 / (aspect * Math.tan(halfFov))))
    : pose.z;
  return { x: center.x + pose.x, z: center.z + z, pitch: pose.pitch * pose.z / z, yaw: pose.yaw };
}

export function gateZone(center: GroundPoint, point: GroundPoint): GateZone | undefined {
  const x = Math.abs(point.x - center.x), z = point.z - center.z;
  if (x > entrance.wing || z > entrance.apron || z < -entrance.screen - 6) return undefined;
  if (z < -8) return x < 12 ? 'path' : undefined;
  if (x < entrance.hinge + 0.36 && z > -entrance.hinge - 0.4 && z < DOOR_CLEARANCE) return 'swing';
  if (z >= 0 && z <= entrance.stepEnd && x < entrance.stair) return 'steps';
  return z >= 0 ? 'outside' : 'inside';
}

export function gateElevation(center: GroundPoint, point: GroundPoint) {
  if (Math.abs(point.x - center.x) > entrance.stair) return 0;
  const run = entrance.stepEnd - Math.abs(point.z - center.z);
  return entrance.base * Math.max(0, Math.min(1, run / (entrance.stepEnd - entrance.landing)));
}

export function roomStop(value: string | null) {
  return Object.keys(ROOM_STOPS).find((key): key is RoomStop => key === value);
}

export function roomAt({ x, z }: GroundPoint): RoomStop | undefined {
  const { divider, back, width, rearWall } = courtyard.rooms;
  if (z < back && z > rearWall && Math.abs(x) < 10.5) return 'rear';
  if (z >= 0 || z <= back || Math.abs(x) > width / 2) return undefined;
  if (x < -divider) return 'desk';
  if (x > divider) return 'bedroom';
  return 'study';
}

const WOOD = '#71392b';
const BEAM = '#482a22';
const TILE = '#354949';
const PLASTER = '#fff1d3';
const BRASS = '#d4a35b';
const TAU = 2 * Math.PI;

function constructionKit() {
  const parts: Record<Shape, GardenPart[]> = { box: [], post: [], ball: [], stone: [], hill: [], leaf: [], roof: [] };
  const walls: Rect[] = [];
  const decks: Rect[] = [];
  const water: (GroundPoint & { radius: number })[] = [];
  const random = mulberry32(170023);

  function add(shape: Shape, x: number, y: number, z: number, w: number, h: number, d: number, color: string, yaw = 0, roll = 0) {
    parts[shape].push({ position: [x, y, z], size: [w, h, d], color, yaw, roll });
  }
  const box = add.bind(null, 'box');
  function block(x: number, z: number, width: number, depth: number) {
    walls.push({ x, z, width, depth });
  }
  function wall(x: number, z: number, w: number, d: number, h: number, color = PLASTER) {
    block(x, z, w, d);
    box(x, h / 2, z, w, h, d, color);
    box(x, h, z, w + 0.18, 0.16, d + 0.18, TILE);
    box(x, 0.19, z, w + 0.04, 0.38, d + 0.04, '#7b8073');
  }
  function roof(x: number, y: number, z: number, w: number, d: number, h: number, color = TILE) {
    add('roof', x, y, z, w, h, d, color);
    box(x, y + h, z, w * 0.61, 0.17, 0.22, color);
    for (const s of [-1, 1]) box(x + s * w * 0.3, y + h + 0.09, z, 0.36, 0.24, 0.2, color, 0, s * 0.45);
  }
  function pillar(x: number, z: number, h: number) {
    block(x, z, 0.28, 0.28);
    add('post', x, h / 2, z, 0.22, h, 0.22, '#943f28');
    add('post', x, 0.23, z, 0.4, 0.46, 0.4, '#9a9582');
    add('post', x, h - 0.33, z, 0.25, 0.09, 0.25, BRASS);
    box(x, h - 0.15, z, 0.62, 0.25, 0.48, WOOD);
  }
  function lantern(x: number, y: number, z: number) {
    add('ball', x, y, z, 0.46, 0.61, 0.46, '#ea562e');
    for (const dy of [-0.29, 0.29]) add('post', x, y + dy, z, 0.25, 0.08, 0.25, BRASS);
    add('post', x, y + 0.51, z, 0.025, 0.42, 0.025, BEAM);
    add('post', x, y - 0.47, z, 0.06, 0.27, 0.06, '#d85c26');
  }
  function tree(x: number, z: number, h: number, blossom: 'pear' | 'pink' | false = false) {
    block(x, z, 0.36, 0.36);
    add('post', x + h * 0.13, 0.004, z - h * 0.08, h * 0.87, 0.009, h * 0.7, '#778e54');
    add('post', x, h * 0.29, z, 0.36, h * 0.58, 0.36, '#563f2c');
    if (blossom === 'pear') {
      const scatter = mulberry32(23);
      for (let i = 0; i < 7; i++) {
        const angle = i * 2.4;
        const dx = Math.cos(angle), dz = -Math.sin(angle);
        const y = h * 0.57 + i * 0.16;
        add('post', x + dx, y, z + dz, 0.15, 2.9, 0.15, '#634735', angle, -0.78);
        for (let j = 0; j < 16; j++) {
          const r = 1.2 + scatter() * 1.6;
          add('stone', x + r * dx + scatter() - 0.5, y + r * 0.49 + scatter() - 0.4,
            z + r * dz + scatter() - 0.5, 0.96, 0.68, 0.91, ['#8b9a50', '#ffe7d3', '#fff8e7'][j % 3], j);
        }
      }
      return;
    }
    const shades = blossom ? ['#d78482', '#e9aba1', '#ffdacc'] : ['#315e48', '#53825a', '#82a05b'];
    for (let i = 0; i < 5; i++) {
      const a = i * 2.4;
      const r = i === 4 ? 0 : h * 0.22;
      add('stone', x + r * Math.cos(a), h * (0.5 + i * 0.08), z + r * Math.sin(a),
        h * 0.61, h * 0.45, h * 0.58, shades[Math.floor(i / 2)], a);
    }
  }
  function pool(x: number, z: number, radius: number) {
    water.push({ x, z, radius });
    add('post', x, 0.015, z, radius * 2.15, 0.055, radius * 2.15, '#8a9971');
    add('post', x, 0.025, z, radius * 2, 0.069, radius * 2, '#519f9b');
    const a = random() * TAU;
    add('post', x + radius * 0.52 * Math.cos(a), 0.064, z + radius * 0.52 * Math.sin(a),
      0.38, 0.012, 0.26, '#70a456', a);
    box(x, 0.064, z, 0.25 + random() * 0.7, 0.007, 0.025, '#b6dcd1', a);
  }
  function deck(x: number, z: number, width: number, depth: number) {
    decks.push({ x, z, width, depth });
    box(x, 0.075, z, width, 0.15, depth, '#c1b89e');
  }
  return { parts, walls, decks, water, add, box, block, wall, roof, pillar, lantern, tree, pool, deck, random };
}

type Kit = ReturnType<typeof constructionKit>;

function bamboo({ add, random, block }: Kit, x: number, z: number) {
  const h = 4.5 + random() * 4.8;
  block(x, z, 0.11, 0.11);
  add('post', x, h / 2, z, 0.102, h, 0.102, random() > 0.5 ? '#637d38' : '#40673d');
  for (let y = 0.44; y < h; y += 0.64) {
    add('post', x, y, z, 0.119, 0.045, 0.119, '#a6b568');
    if (y < 1.7 || random() < 0.33) continue;
    const a = random() * TAU;
    add('box', x + Math.cos(a) * 0.35, y + 0.18, z - Math.sin(a) * 0.35, 0.82, 0.026, 0.025, '#486638', a, 0.46);
    for (let j = 0; j < 5; j++) {
      const r = 0.36 + j * 0.13;
      add('leaf', x + Math.cos(a) * r, y + r * 0.43, z - Math.sin(a) * r,
        0.5 + random() * 0.5, 0.16, 0.14, j % 2 ? '#428052' : '#7f9e43', a + (j % 2 ? 0.65 : -0.65), random() - 0.65);
    }
  }
}

/** 俯瞰、远景与加载失败时使用的简模。行走边界始终以精模为准。 */
function buildCourtyardProxy(kit: Kit) {
  const { add, box, wall, roof, pillar, lantern, random, pool, deck, tree } = kit;
  const { rearWall, back, width } = courtyard.rooms;
  for (const s of [-1, 1]) {
    wall(s * 10.5, (12.5 + rearWall) / 2, 0.26, 12.5 - rearWall, 2.35);
    wall(s * 6, 12.5, 9, 0.26, 2.35);
    pillar(s * 1.5, 12.5, 3);
    wall(s * 5.8, -3, 0.24, 6.2, 3.48);
    wall(s * 3.66, 0, 4.34, 0.2, 3.48);
    lantern(s * 2.8, 2.44, 1.44);
  }
  tree(-0.475, -8.071, 5.25, 'pear');
  wall(0, rearWall, 21, 0.28, 2.35);
  box(0, 2.95, back, width, 1.06, 0.24, PLASTER);
  roof(0, 3, 12.5, 4.9, 2.4, 1.1);
  tree(8.4, -3.1, 7.6, 'pear');
  roof(0, 3.5, -2.55, 14.4, 9.25, 2.12);
  box(0, 3.32, -2.55, 12.9, 0.25, 8.35, BEAM);
  box(0, 3.1, 1.16, 12.8, 0.28, 0.3, WOOD);
  box(0, 3.02, 1.34, 12.78, 0.048, 0.05, BRASS);
  box(0, 0.07, -2, 12.55, 0.14, 8.2, '#aaa895');
  for (const x of [-5.8, -1.84, 1.84, 5.8]) pillar(x, 1.12, 3.33);
  for (let i = 0; i < 20; i++) box(0, 0.15, -5.83 + i * 0.3, 11.6, 0.022, 0.294, i % 2 ? '#a76d44' : '#a16a44');
  for (let i = -12; i <= 12; i++) box(i * 0.52, 3.39, 1.76, 0.11, 0.12, 0.64, WOOD);

  // 临窗木格在内外两侧均可见，正门留空供漫游穿过。
  function windowGrid(x: number, z: number) {
    box(x, 1.77, z, 3.55, 2.35, 0.075, '#f5e1af');
    for (let i = -6; i <= 6; i++) box(x + i * 0.294, 1.77, z, i % 3 === 0 ? 0.105 : 0.037, 2.42, 0.12, WOOD);
    for (const y of [0.6, 0.86, 1.16, 2.34, 2.63, 2.93]) box(x, y, z, 3.62, 0.069, 0.14, WOOD);
  }
  for (const s of [-1, 1]) {
    windowGrid(s * 3.68, 0.16);
    windowGrid(s * 3.68, -0.16);
    box(s * 1.5, 1.7, 0, 0.18, 3.18, 0.35, WOOD);
    box(s * 1.31, 1.75, -0.12, 0.19, 2.99, 0.18, '#597e70');
  }
  box(0, 2.99, -0.12, 2.58, 0.49, 0.13, '#608979');
  box(0, 1.82, -5.84, 1.61, 2.68, 0.07, '#b09158');
  box(0, 1.82, -5.78, 1.35, 2.42, 0.06, '#f8eac4');
  for (let i = 0; i < 9; i++) {
    const s = i % 2 ? 1 : -1;
    add('leaf', 0.04 * i + 0.13 * s - 0.21, 1.08 + i * 0.19, -5.71, 0.53, 0.14, 0.02, '#395847', 0, s * 0.5);
  }
  box(-0.05, 1.77, -5.73, 0.035, 2.16, 0.03, '#456445', 0, -0.19);

  // 西侧曲廊、石子甬路和东侧绕阶水渠。
  for (const z of [0.5, 3.5, 6.5, 9.5]) {
    for (const x of [-8.8, -6.5]) pillar(x, z, 2.86);
    lantern(-6.47, 2.18, z + 0.46);
  }
  roof(-7.65, 2.88, 5, 3.6, 11.2, 1.05);
  roof(-4.3, 2.88, 9.6, 7.1, 3.2, 0.96);
  box(-7.65, 0.06, 5, 2.8, 0.12, 11, '#b5ad94');
  box(-4.3, 0.06, 9.6, 6.7, 0.12, 2.4, '#b5ad94');
  for (let i = 0; i < 18; i++) {
    const z = 2.38 + i * 0.6;
    const x = Math.sin(i * 0.37) * 0.34;
    for (const s of [-1, 1]) {
      box(x + s * 0.47, 0.05, z, 0.91, 0.082, 0.56, i % 3 ? '#ccc4aa' : '#ded3b8', 0.08 * random());
      add('stone', x + s * (1.18 + random() * 0.34), 0.045, z, 0.45, 0.17, 0.48, '#868b70', random() * 3);
    }
  }
  for (let i = 0; i < 19; i++) {
    const x = 4.55 + Math.sin(i * 0.42) * 0.75;
    const z = 2.86 + i * 0.48;
    pool(x, z, 0.82);
    for (const s of [-1, 1]) add('stone', x + s * 0.93, 0.085, z, 0.45, 0.32, 0.64, '#68796a', random());
  }
  for (const { x, z, radius } of courtyard.water) {
    if (z < 2.86) add('post', x, 0.032, z, radius * 2.3, 0.052, radius * 2.3, '#519f9b');
  }
  deck(4.6, 6, 4.5, 1.35);
  for (let i = 0; i < 54; i++) {
    const x = i < 24 ? -5.9 + random() * 3.55 : 6.7 + random() * 3.1;
    bamboo(kit, x, 2.8 + random() * (i < 24 ? 5.1 : 8.6));
  }
  for (let i = 0; i < 5; i++) bamboo(kit, 2.82 + i * 0.16, 7.4 + i * 0.29);
  for (let i = 0; i < 110; i++) {
    const x = (1.68 + random() * 1.47) * (i % 2 ? 1 : -1);
    const z = 2.2 + random() * 6.1;
    add('leaf', x, 0.14, z, 0.61, 0.14, 0.11, i % 3 ? '#548348' : '#a3ae56', random() * TAU, random() * 1.4);
  }

  // 简模沿用精模的家具轮廓，避免旧墙封住后门或留下看不见的障碍。
  for (const { x, z, width: w, depth: d, fixture } of courtyard.walls) {
    if (fixture === 'partition' || fixture === 'backWall') {
      wall(x, z, w, d, 3.3);
    } else if (fixture === 'door') {
      box(x, 1.3, z, w, 2.18, d, WOOD);
    } else if (fixture === 'retreat') {
      wall(x, z, w, d, 2.12);
      roof(x, 2.16, z, w + 0.2, d + 0.45, 0.81);
    } else if (fixture === 'shelf') {
      box(x, 1.51, z, w, 2.7, d, BEAM);
      for (let j = 0; j < 5; j++) box(x, 0.53 + j * 0.49, z, w + 0.03, 0.31, d + 0.03, '#b7a37a');
    } else if (fixture === 'table' || fixture === 'desk' || fixture === 'chair') {
      const y = fixture === 'chair' ? 0.63 : 0.93;
      box(x, y, z, w, 0.12, d, WOOD);
      for (const a of [-1, 1]) for (const b of [-1, 1]) box(x + a * w * 0.4, y / 2, z + b * d * 0.4, 0.09, y, 0.09, BEAM);
      if (fixture === 'chair') box(x, 0.94, z - 0.27, w, 0.61, 0.08, WOOD);
      if (fixture === 'desk') box(x, y + 0.08, z, 0.89, 0.03, 0.5, '#f7eac4');
    } else if (fixture === 'bed') {
      box(x, 0.54, z, w, 0.74, d, WOOD);
      box(x, 0.96, z, w, 0.13, d, '#d59789');
      for (const s of [-1, 1]) box(x, 1.64, z + s * (d / 2 - 0.09), w, 1.68, 0.17, '#719887');
      box(x, 2.49, z, w, 0.14, d, WOOD);
    } else if (fixture === 'step') {
      box(x, 0.23, z, w, 0.19, d, WOOD);
    }
  }
}

/** 门外与园内共用的低精度替身，所有构件相对门轴定位，开口与精模一致。 */
function buildGateProxy() {
  const { parts, box, add, tree } = constructionKit();
  const { posts, hinge, base, wing, landing, stepEnd, stair, screen } = entrance;
  box(0, 0.012, (entrance.apron + landing) / 2, 21.6, 0.042, entrance.apron - landing, '#aba898');
  box(0, 0.019, -6.19, 4.34, 0.042, 7.21, '#aaa599');
  for (const trail of entrance.trails) {
    for (let i = 1; i < trail.length; i++) {
      const [x, z] = trail[i - 1], dx = trail[i][0] - x, dz = trail[i][1] - z;
      box(x + dx / 2, 0.019, z + dz / 2, 1.31, 0.042, Math.hypot(dx, dz) + 0.12, '#aba899', Math.atan2(dx, dz));
    }
  }
  for (const t of entrance.trees) tree(t.x, t.z, t.height);
  for (const s of [-1, 1]) {
    box(s * 2.36, 0.028, (entrance.apron + stepEnd) / 2, 0.14, 0.022, entrance.apron - stepEnd, '#7c7c70');
    box(s * (wing + 8.8) / 2, 1.54, 0, wing - 8.8, 3.08, 0.45, '#e4e1d2');
    box(s * (wing + 8.8) / 2, 0.45, 0, wing - 8.8, 0.9, 0.56, '#716851');
    box(s * (wing + 8.8) / 2, 3.12, 0, wing - 8.8, 0.21, 0.76, TILE);
    box(s * (hinge + 8.87) / 2, 2.94, 0, 8.87 - hinge, 4.38, 2.69, '#928478');
    for (let i = 0; i < 5; i++) {
      const run = (stepEnd - landing) / 5;
      box(0, base * (i + 1) / 10, s * (stepEnd - (i + 0.5) * run), 2 * stair, base * (i + 1) / 5, run, '#e1ddd0');
    }
    for (const x of posts) add('post', x, 2.95, s * 2.12, 0.38, 4.4, 0.38, '#76533b');
    for (const x of [-7.2, -3.9, 3.9, 7.2]) {
      box(x, 2.89, s * 1.36, 2.82, 2.34, 0.08, '#dfd1ab');
      for (let i = -3; i <= 3; i++) box(x + i * 0.44, 2.89, s * 1.44, 0.056, 2.38, 0.08, BEAM);
    }
    add('box', 0, 6.56, s * 1.9, 4.52, 0.26, 20.19, TILE, Math.PI / 2, s * 0.55);
  }
  box(0, base / 2, 0, 18.28, base, 2 * landing, '#dfddd2');
  box(0, 4.81, 0, 17.94, 1.19, 4.66, '#694d3a');
  for (const r of entrance.walls) {
    if (r.z > -screen + 4 || r.width < 0.7) continue;
    const height = Math.max(1.42, r.width * 1.85);
    add('stone', r.x, height * 0.41, r.z, r.width, height, r.depth, '#839080');
  }
  add('stone', -6.18, 3.58, -screen - 0.68, 4.8, 1.82, 2.52, '#7b8b71');
  return parts;
}

function buildExterior(kit: Kit, { x, z, node }: GardenSite) {
  const { box, roof, pillar, wall, tree, deck } = kit;
  const { id, zone, category } = node;
  if (id === '云步石梯') {
    for (let i = 0; i < 7; i++) box(x, 0, z - i * 0.48, 3.6, 0.23 + i * 0.15, 0.46, '#afa994');
    return;
  }
  if (id.endsWith('桥') || id === '沁芳闸' || id === '沁芳亭') {
    const across = !id.endsWith('桥');
    deck(x, z, across ? 11 : 3.8, across ? 3.8 : 11);
    for (const s of [-1, 1]) {
      const dx = across ? 0 : s * 1.8;
      const dz = across ? s * 1.8 : 0;
      box(x + dx, 0.62, z + dz, across ? 10 : 0.18, 0.18, across ? 0.18 : 10, '#dad0b9');
      for (let i = -5; i <= 5; i++) {
        box(x + dx + (across ? i : 0), 0.46, z + dz + (across ? 0 : i), 0.14, 0.78, 0.14, '#c6bca7');
      }
    }
    if (id !== '沁芳亭') return;
  } else if (zone === '水系') {
    deck(x, z + 1.1, 5, 5.6);
    return;
  }
  const open = category === '亭' || category === '榭' || id === '回廊' || id === '后门';
  const grand = zone === '仪典';
  const tall = grand || category === '楼' || category === '阁';
  const w = grand ? 15 : id === '回廊' ? 12 : open ? 4.6 : 7.4;
  const d = grand ? 8 : open ? 3.2 : 4.9;
  const h = grand ? 5 : 3.2;
  const tile = id === '稻香村' ? '#ac894b' : grand ? '#b67429' : TILE;
  if (!open) {
    wall(x, z, w, d, h, zone === '寺观' ? '#c5794e' : PLASTER);
    for (const s of [-1, 1]) {
      box(x + s * w * 0.29, h * 0.56, z + d / 2, w * 0.22, h * 0.52, 0.09, '#56716a');
      for (let i = -2; i <= 2; i++) {
        box(x + s * w * 0.29 + i * w * 0.05, h * 0.56, z + d / 2 + 0.06, 0.064, h * 0.54, 0.05, WOOD);
      }
      box(x + s * 0.17, 1.27, z + d / 2 + 0.09, 0.1, 0.2, 0.08, BRASS);
      pillar(x + s * w * 0.47, z + d / 2 + 0.55, h);
      tree(x + s * (w / 2 + 1.95), z + 0.9, 3.9, id === '怡红院' || id === '稻香村' ? 'pink' : false);
    }
    box(x, h * 0.41, z + d / 2, 1.72, h * 0.82, 0.12, WOOD);
  } else {
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) pillar(x + sx * w * 0.44, z + sz * d * 0.43, h);
  }
  box(x, h - 0.15, z, w + 0.7, 0.32, d + 1.28, WOOD);
  roof(x, h, z, w + 2, d + 2.42, 1.9, tile);
  if (tall) {
    box(x, h + 1.72, z, w * 0.76, 2.9, d * 0.8, '#b35735');
    roof(x, h + 3.15, z, w * 0.88 + 1.8, d + 1.4, 2.17, tile);
  }
}

function inside({ x, z }: GroundPoint, r: Rect, radius = 0) {
  return Math.abs(x - r.x) < r.width / 2 + radius && Math.abs(z - r.z) < r.depth / 2 + radius;
}

/** 逻辑图只给方位。以潇湘馆门槛为原点，东为 +X、南为 +Z；场景单位不是考证丈尺。 */
export function buildGarden(nodes: Node[], actors: Actor[]) {
  const origin = nodes.find((n) => n.id === '潇湘馆');
  if (!origin) throw new Error('园林快照缺少潇湘馆');
  const sites: GardenSite[] = nodes.map((node) => {
    const x = (node.x - origin.x) * 0.4;
    const z = (node.y - origin.y) * 0.4;
    if (node === origin) return { node, x, z, entry: COURT_VIEWS.court };
    // 临水和紧邻别院的地点从侧面落地，避免把访客放在河道或相邻院落里。
    let dx = 0, dz = node.zone === '仪典' ? 13 : 7.4;
    if (node.id === '沁芳亭' || node.id === '沁芳闸') [dx, dz] = [7.4, 0];
    if (['秋爽斋', '蓼风轩', '凹晶馆'].includes(node.id)) [dx, dz] = [-3.6, 4.8];
    const entry = { x: x + dx, z: z + dz, yaw: Math.atan2(dx, dz), pitch: 0.057 };
    return { node, x, z, entry };
  });
  function at(id: string, dx = 0, dz = 0) {
    const site = sites.find((s) => s.node.id === id);
    if (!site) throw new Error(`园林快照缺少${id}`);
    return { x: site.x + dx, z: site.z + dz };
  }
  const kit = constructionKit();
  const { parts, walls, decks, water, box, wall, add, pool, block, tree, random } = kit;
  const xs = sites.map((s) => s.x), zs = sites.map((s) => s.z);
  const width = Math.max(...xs) - Math.min(...xs) + 32;
  const depth = Math.max(...zs) - Math.min(...zs) + 32;
  const cx = Math.min(...xs) + width / 2 - 16, cz = Math.min(...zs) + depth / 2 - 16;
  const bounds = { x: cx, z: cz, width, depth };
  const gateSite = sites.find((s) => s.node.id === '曲径通幽');
  if (!gateSite) throw new Error('园林快照缺少正门锚点「曲径通幽」');
  const gate = { x: gateSite.x, z: gateSite.z + entrance.screen, site: gateSite, proxy: buildGateProxy() };
  gateSite.entry = gatePose(gate, 'gate-path');
  const forecourt = { x: gate.x, z: gate.z + entrance.apron / 2 - 1, width: 2 * entrance.wing, depth: entrance.apron + 2 };
  box(cx, -1.85, cz, width + 1.2, 3.6, depth + 1.2, '#425d4a');
  box(cx, -0.76, cz, width + 1.36, 0.3, depth + 1.36, BRASS);
  box(cx, -0.1, cz, width, 0.2, depth, '#9aac71');
  box(gate.x, -1.86, forecourt.z, forecourt.width + 1, 3.7, forecourt.depth + 2, '#8b986b');
  wall(cx, cz - depth / 2, width, 0.4, 2.6);
  for (const s of [-1, 1]) {
    const end = cx + s * width / 2, start = gate.x + s * entrance.wing;
    wall((start + end) / 2, gate.z, Math.abs(end - start), 0.4, 2.6);
    wall(cx + s * width / 2, cz, 0.4, depth, 2.6);
  }
  for (const r of entrance.walls) block(gate.x + r.x, gate.z + r.z, r.width, r.depth);
  for (let i = 0; i < 52; i++) {
    const a = i / 52 * TAU;
    add('hill', cx + Math.sin(a) * (width * 0.8), -9, cz + Math.cos(a) * (depth * 0.86),
      65, 45 + random() * 65, 62, i % 3 ? '#779a89' : '#58786c', a);
  }

  // 题额游线是叙事顺序，不能直接连中心点铺路（会穿过怡红院和沁芳闸）。
  const pathPoints: GroundPoint[] = [];
  function line(kind: 'bank' | 'path', ...points: GroundPoint[]) {
    for (let i = 1; i < points.length; i++) {
      const a = points[i - 1], b = points[i];
      const dx = b.x - a.x, dz = b.z - a.z;
      const length = Math.hypot(dx, dz);
      if (kind === 'path') {
        box(a.x + dx / 2, 0.012, a.z + dz / 2, 2.3, 0.02, length + 1, '#d7cbab', Math.atan2(dx, dz));
        for (let d = 0; d < length; d += 2) pathPoints.push({ x: a.x + dx * d / length, z: a.z + dz * d / length });
      } else {
        for (let d = 0; d < length; d += 1.1) pool(a.x + dx * d / length, a.z + dz * d / length, 2.3 + random() * 0.5);
      }
    }
  }
  line('bank', at('沁芳亭', 0, -13), at('沁芳亭'), at('沁芳闸'), at('沁芳闸', 0, 14), at('翠烟桥'), at('柳叶渚'));
  line('bank', at('沁芳亭', 0, 7), at('蓼溆'), at('船坞'));
  line('bank', at('沁芳闸', 0, 14), at('蜂腰桥'), at('蜂腰桥', 12, 2));
  const [exitX, exitZ] = entrance.trails[0].at(-1)!;
  line('path', { x: gate.x + exitX, z: gate.z + exitZ }, at('曲径通幽', -10, -8), at('怡红院', -16, 8), at('沁芳闸', -14, 3), at('沁芳亭', -9), at('沁芳亭'));
  line('path', at('潇湘馆', 0, 12.5), at('潇湘馆', 0, 21), at('回廊', 0, 5), at('沁芳亭', -9), at('省亲别墅', 0, 10));
  line('path', at('潇湘馆', 0, 21), at('紫菱洲', 0, 6), at('柳叶渚', 0, 4));
  line('path', at('芦雪庵', 0, 6), at('稻香村', 0, 6), at('省亲别墅', 0, 10), at('栊翠庵', 0, 6), at('玉皇庙', 0, 5));
  line('path', at('沁芳亭'), at('沁芳亭', 14), at('船坞', -16, -9), at('蘅芜苑', 0, -8));
  line('path', at('玉皇庙', 0, 5), at('缀锦阁', 0, 6), at('蘅芜苑', 0, -8), at('秋爽斋', -5, 6), at('缀锦楼', 0, 6), at('蓼风轩', -6, 5), at('蜂腰桥', 0, -8), at('蜂腰桥'));
  line('path', at('回廊', 0, 5), at('翠烟桥'), at('怡红院', -16, 8), at('怡红院', 0, 8), at('蜂腰桥'));
  const proxy = constructionKit();
  buildCourtyardProxy(proxy);
  walls.push(...courtyard.walls);
  water.push(...courtyard.water);
  decks.push(...courtyard.decks);
  for (const site of sites) if (site.node.id !== origin.id && site !== gateSite) buildExterior(kit, site);

  const residents = actors.map((actor) => {
    const point = actor.at === origin.id ? courtyard.resident : at(actor.at, 0.62, 3.67);
    // 黛玉的袖口和裙摆有实际纵深，原立绘的窄碰撞区会让镜头穿进衣褶。
    if (actor.id === '林黛玉') block(point.x, point.z, 0.74, 0.68);
    else block(point.x, point.z, 0.57, 0.4);
    return { ...actor, ...point };
  });
  for (let i = 0; i < 330; i++) {
    const x = cx + (random() - 0.5) * (width - 4), z = cz + (random() - 0.5) * (depth - 4);
    if (Math.abs(x) < 12 && Math.abs(z) < 18) continue;
    if (sites.some((s) => Math.hypot(s.x - x, s.z - z) < 9)) continue;
    if (pathPoints.some((p) => (p.x - x) ** 2 + (p.z - z) ** 2 < 4)) continue;
    if (water.some((w) => Math.hypot(w.x - x, w.z - z) < w.radius + 0.4)) continue;
    // 先取高度再留出门区视线，不让剔除一棵近树改变后续全园的随机序列。
    const height = 3.6 + random() * 4.6;
    const fromGate = Math.abs(x - gate.x);
    if (fromGate < entrance.wing + 9 && z > gate.z - entrance.screen - 6) continue;
    if (fromGate < 12 && z > gate.z - entrance.screen - 15) continue;
    tree(x, z, height, i % 12 === 0 ? 'pink' : false);
  }
  const home = sites.find((site) => site.node === origin)!;
  return { sites, home, residents, parts, proxy: proxy.parts, gate, forecourt, bounds, walls, decks, water };
}

export type GardenWorld = ReturnType<typeof buildGarden>;

export function canStand(world: GardenWorld, point: GroundPoint, door: DoorState = 'closed'): boolean {
  if (!inside(point, world.bounds, -0.25) && !inside(point, world.forecourt, -0.25)) return false;
  // 正面走到门环前仍能推门；向内转动时访客不能站在门后。
  const offset = Math.abs(point.x - world.gate.x);
  if (door === 'closed' && offset < entrance.hinge + 0.22 && Math.abs(point.z - world.gate.z) < DOOR_CLEARANCE) return false;
  // 开合过程中保留两扇门的扫掠区，避免低帧率下挤进门板或被关在墙里。
  if (gateZone(world.gate, point) === 'swing') {
    if (door === 'open' && offset > entrance.hinge - 0.37) return false;
    if (door === 'opening' || door === 'closing') return false;
  }
  if (world.walls.some((wall) => inside(point, wall, 0.22))) return false;
  if (world.decks.some((deck) => inside(point, deck, -0.1))) return true;
  return !world.water.some((w) => Math.hypot(point.x - w.x, point.z - w.z) < w.radius + 0.08);
}

/** 分轴滑动，长帧也不能一步跨过薄墙。 */
export function walk(world: GardenWorld, point: GroundPoint, dx: number, dz: number, door: DoorState = 'closed') {
  const steps = Math.ceil(Math.hypot(dx, dz) / 0.18);
  for (let i = 0; i < steps; i++) {
    if (canStand(world, { x: point.x + dx / steps, z: point.z }, door)) point.x += dx / steps;
    if (canStand(world, { x: point.x, z: point.z + dz / steps }, door)) point.z += dz / steps;
  }
}
