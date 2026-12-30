import type mapData from '../data/红楼梦.garden_map.json';
import type sceneData from '../data/红楼梦.garden_scene_full.json';
import courtyard from '../data/honglou.court3d.json' with { type: 'json' };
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
  const { add, box, wall, roof, pillar, lantern, random, block, pool, deck, tree } = kit;
  for (const s of [-1, 1]) {
    wall(s * 10.5, 1, 0.26, 23, 2.35);
    wall(s * 6, 12.5, 9, 0.26, 2.35);
    pillar(s * 1.5, 12.5, 3);
    wall(s * 5.8, -3, 0.24, 6.2, 3.48);
    wall(s * 3.66, 0, 4.34, 0.2, 3.48);
    lantern(s * 2.8, 2.44, 1.44);
    tree(s * 4.7, -8.8, 6.8, 'pear');
  }
  wall(0, -10.5, 21, 0.28, 2.35);
  wall(0, -6, 11.6, 0.24, 3.48);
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
    windowGrid(s * 3.68, -5.81);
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

  // 靠墙书架与案头笔墨，给门口到黛玉之间留出通道。
  for (const x of [-4.18, 4.18]) {
    block(x, -5.16, 2.7, 0.74);
    box(x, 1.52, -5.16, 2.7, 2.8, 0.62, BEAM);
    for (let i = 0; i < 5; i++) {
      const y = 0.32 + i * 0.51;
      box(x, y, -4.92, 2.66, 0.08, 0.39, WOOD);
      for (let j = 0; j < 12; j++) {
        const h = 0.24 + random() * 0.19;
        const spine = x - 1.14 + j * 0.21;
        box(spine, y + 0.04 + h / 2, -4.84, 0.18, h, 0.18, ['#415966', '#d6b483', '#894836', '#728272'][j % 4]);
        box(spine, y + h - 0.046, -4.744, 0.076, 0.11, 0.014, '#ebd5a6');
      }
    }
  }
  block(-1.54, -3.36, 2.38, 1.06);
  box(-1.54, 0.89, -3.36, 2.38, 0.14, 1.06, WOOD);
  for (const x of [-2.55, -0.53]) for (const z of [-3.74, -2.98]) box(x, 0.5, z, 0.13, 0.8, 0.13, BEAM);
  box(-1.5, 0.977, -3.32, 0.9, 0.029, 0.58, '#fff4cc', 0.14);
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 6; j++) box(-1.23 - i * 0.085 + j * 0.01, 0.994, -3.55 + j * 0.072 + i * 0.012,
      0.041, 0.004, 0.024 + j % 3 * 0.01, '#514b34', 0.14);
  }
  add('post', -1.95, 1, -3.31, 0.028, 0.79, 0.028, BEAM, Math.PI / 2 - 0.14, Math.PI / 2);
  box(-0.77, 0.996, -3.46, 0.28, 0.07, 0.36, '#283530');
  add('post', -2.28, 1.1, -3.55, 0.19, 0.29, 0.19, '#426963');
  for (let i = -1; i <= 1; i++) add('post', -2.28 + i * 0.046, 1.29, -3.55, 0.025, 0.43, 0.025, BEAM, 0, -i * 0.22);
  add('post', -1.9, 0.39, -2.27, 0.61, 0.48, 0.61, WOOD);
  block(-1.9, -2.27, 0.61, 0.61);
}

function buildExterior(kit: Kit, { x, z, node }: GardenSite) {
  const { box, roof, pillar, wall, tree, deck, add, block } = kit;
  const { id, zone, category } = node;
  if (id === '曲径通幽') {
    for (let i = -3; i <= 3; i++) {
      const h = 4.8 - Math.abs(i) * 0.67;
      add('stone', x + i * 1.4, h * 0.39, z, 3, h, 3, i % 2 ? '#657768' : '#859184', i);
    }
    block(x, z, 10, 2.7);
    return;
  }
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
  box(cx, -1.85, cz, width + 1.2, 3.6, depth + 1.2, '#425d4a');
  box(cx, -0.76, cz, width + 1.36, 0.3, depth + 1.36, BRASS);
  box(cx, -0.1, cz, width, 0.2, depth, '#9aac71');
  for (const s of [-1, 1]) {
    wall(cx, cz + s * depth / 2, width, 0.4, 2.6);
    wall(cx + s * width / 2, cz, 0.4, depth, 2.6);
  }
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
  line('path', at('曲径通幽', 0, 10), at('曲径通幽', -10, 3), at('怡红院', -16, 8), at('沁芳闸', -14, 3), at('沁芳亭', -9), at('沁芳亭'));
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
  for (const site of sites) if (site.node.id !== origin.id) buildExterior(kit, site);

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
    tree(x, z, 3.6 + random() * 4.6, i % 12 === 0 ? 'pink' : false);
  }
  const home = sites.find((site) => site.node === origin)!;
  return { sites, home, residents, parts, proxy: proxy.parts, bounds, walls, decks, water };
}

export type GardenWorld = ReturnType<typeof buildGarden>;

export function canStand(world: GardenWorld, point: GroundPoint): boolean {
  if (!inside(point, world.bounds, -0.25) || world.walls.some((wall) => inside(point, wall, 0.22))) return false;
  if (world.decks.some((deck) => inside(point, deck, -0.1))) return true;
  return !world.water.some((w) => Math.hypot(point.x - w.x, point.z - w.z) < w.radius + 0.08);
}

/** 分轴滑动，长帧也不能一步跨过薄墙。 */
export function walk(world: GardenWorld, point: GroundPoint, dx: number, dz: number) {
  const steps = Math.ceil(Math.hypot(dx, dz) / 0.18);
  for (let i = 0; i < steps; i++) {
    if (canStand(world, { x: point.x + dx / steps, z: point.z })) point.x += dx / steps;
    if (canStand(world, { x: point.x, z: point.z + dz / steps })) point.z += dz / steps;
  }
}
