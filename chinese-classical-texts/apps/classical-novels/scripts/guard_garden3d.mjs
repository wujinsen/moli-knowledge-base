// node --experimental-strip-types --test scripts/guard_garden3d.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import map from '../src/data/红楼梦.garden_map.json' with { type: 'json' };
import scene from '../src/data/红楼梦.garden_scene_full.json' with { type: 'json' };
import { relatedMapLinks } from '../src/lib/bookMapCrosslinks.ts';
import {
  buildGarden, canStand, COURT_VIEWS, GATE, GATE_VIEWS, gateElevation, gatePose, gateZone,
  PORTRAIT_FOV, roomAt, walk,
} from '../src/lib/garden3d.ts';

const world = buildGarden(map.nodes, scene.npcs);
const site = (id) => world.sites.find((s) => s.node.id === id);
const dir = new URL('../public/honglou/scene3d/', import.meta.url);

function readModel(filename) {
  const file = readFileSync(new URL(filename, dir));
  assert.equal(file.toString('ascii', 0, 4), 'glTF');
  assert.equal(file.readUInt32LE(8), file.length, `${filename} 被截断`);
  const doc = JSON.parse(file.toString('utf8', 20, 20 + file.readUInt32LE(12)));
  assert.ok(doc.buffers.every((b) => !b.uri));
  assert.ok(doc.images.every((image) => image.mimeType === 'image/ktx2' && doc.bufferViews[image.bufferView]?.byteLength));
  return doc;
}

test('每个地图地点都能落地，不会被相邻院落抢走定位', () => {
  for (const { id } of map.nodes) {
    const { entry } = site(id);
    assert.ok(canStand(world, entry), `${id} 落在水面或障碍物内`);
    const distance = (p) => Math.hypot(entry.x - p.x, entry.z - p.z);
    const nearest = world.sites.reduce((a, b) => distance(a) < distance(b) ? a : b);
    assert.equal(nearest.node.id, id);
  }
});

test('五间园门接上南墙，门外整景在竖屏能看全，门内外机位不落入石山或墙体', () => {
  const { gate, bounds } = world;
  const entrance = relatedMapLinks('honglou', 'manor', { nodeId: '大观园' }).find((link) => link.key === 'scene3d');
  assert.equal(entrance?.href, '/honglou/scene3d?view=main-gate', '两府图应从门外入园，而不是跳到竹径');
  assert.equal(gate.site, site('曲径通幽'));
  assert.equal(gateZone(gate, gate.site.entry), 'path');
  assert.equal(gate.z, bounds.z + bounds.depth / 2);
  assert.equal(GATE.posts.length - 1, 5);
  for (const key of Object.keys(GATE_VIEWS)) {
    for (const aspect of [16 / 9, 390 / 844]) {
      const point = gatePose(gate, key, aspect);
      assert.ok(canStand(world, point), `${key} 无法落地`);
      assert.ok(gateZone(gate, point));
      if (key === 'main-gate' && aspect < 1) {
        const halfWidth = (point.z - gate.z - 3.9) * Math.tan(PORTRAIT_FOV * Math.PI / 360) * aspect;
        assert.ok(halfWidth > 10.1, '竖屏应给两端檐角留白');
      }
    }
  }
  for (let dx = -GATE.wing - 1; dx <= GATE.wing + 1; dx += 0.18) {
    const crossing = { x: gate.x + dx, z: gate.z };
    assert.ok(!canStand(world, crossing), `闭门时可从 ${dx} 穿墙`);
    if (Math.abs(dx) > GATE.hinge) assert.ok(!canStand(world, crossing, 'open'));
  }
  assert.ok(!canStand(world, { x: gate.x + GATE.wing + 1, z: gate.z + 2 }));
});

test('长步不能穿过闭门或转动中的门扇，双扇开足后能上下台阶，翠嶂正面挡路', () => {
  const { gate } = world;
  const visitor = gatePose(gate, 'main-gate', 16 / 9);
  assert.equal(gateElevation(gate, visitor), 0);
  walk(world, visitor, 0, -35);
  assert.equal(gateZone(gate, visitor), 'steps', '抵达门环前须能开门');
  assert.equal(gateElevation(gate, visitor), GATE.base);
  for (const state of ['opening', 'closing']) {
    walk(world, visitor, 0, -7, state);
    assert.ok(visitor.z > gate.z);
  }
  walk(world, visitor, 0, -1.5, 'open');
  assert.equal(gateZone(gate, visitor), 'swing', '门扇扫过的位置不允许合门');
  assert.ok(!canStand(world, { x: gate.x + GATE.hinge - 0.3, z: visitor.z }, 'open'));
  for (const face of [-1, 1]) {
    const z = gate.z + face * (GATE.stepEnd + GATE.landing) / 2;
    assert.ok(Math.abs(gateElevation(gate, { x: gate.x, z }) - GATE.base / 2) < 0.001);
    assert.equal(gateElevation(gate, { x: gate.x + 4, z }), 0, '台阶两侧应为平地');
  }
  walk(world, visitor, 0, -30, 'open');
  assert.equal(gateElevation(gate, visitor), 0);
  assert.ok(visitor.z < gate.z - 10 && visitor.z > gate.site.z, '不能径直穿山');
  for (const trail of GATE.trails) {
    const p = gatePose(gate, 'gate-open', 16 / 9);
    for (const [x, z] of [[0, -9], ...trail]) {
      walk(world, p, gate.x + x - p.x, gate.z + z - p.z, 'open');
      assert.ok(Math.hypot(p.x - gate.x - x, p.z - gate.z - z) < 0.01, `石径不通：${x}, ${z}`);
    }
    assert.ok(p.z < gate.site.z, '小径须能绕至山后');
  }
});

test('正门精模的铜件与木刻随独立门轴转动，镜石、瓦垄及反射贴图独立发布', () => {
  const doc = readModel('main-gate.glb');
  function materials(index) {
    const { mesh, children = [] } = doc.nodes[index];
    if (mesh === undefined) return children.flatMap(materials);
    return doc.meshes[mesh].primitives.map((p) => doc.materials[p.material].name.split('.')[0]);
  }
  for (const [name, sign] of [['WestLeaf', -1], ['EastLeaf', 1]]) {
    const index = doc.nodes.findIndex((n) => n.name === name);
    assert.ok(index >= 0, `缺少 ${name}`);
    assert.ok(Math.abs(doc.nodes[index].translation[0] - sign * GATE.hinge) < 0.001);
    assert.deepEqual(new Set(materials(index)), new Set(['Timber', 'Bronze']));
  }
  assert.ok(doc.materials.find((m) => m.name === 'Inscription')?.pbrMetallicRoughness.baseColorTexture);
  for (const name of ['Timber', 'GreyTile', 'Paving', 'Limestone', 'Limewash']) {
    const mat = doc.materials.find((m) => m.name === name);
    assert.ok(mat?.normalTexture && mat.pbrMetallicRoughness.metallicRoughnessTexture, name);
  }
  assert.match(readFileSync(new URL('main-gate.hdr', dir)).toString('ascii', 0, 256), /FORMAT=32-bit_rle_rgbe/);
});

test('从月洞门经竹径可进书房，长步移动也不能穿过门旁的墙', () => {
  const visitor = { ...COURT_VIEWS.gate };
  assert.ok(canStand(world, visitor));
  for (const target of [site('潇湘馆').entry, COURT_VIEWS.study]) {
    walk(world, visitor, target.x - visitor.x, target.z - visitor.z);
    assert.ok(Math.hypot(visitor.x - target.x, visitor.z - target.z) < 0.01);
  }
  const wall = { x: 3.8, z: 1.3 };
  walk(world, wall, 0, -3);
  assert.ok(wall.z > 0);
});

test('明间两侧可通行，窗下案、床榻和隔扇不可穿越，里间小门通后院', () => {
  const { study, desk, bedroom, rear } = COURT_VIEWS;
  const visitor = { ...study };
  function reach(point) {
    walk(world, visitor, point.x - visitor.x, point.z - visitor.z);
    assert.ok(Math.hypot(visitor.x - point.x, visitor.z - point.z) < 0.001, `走不到 ${JSON.stringify(point)}`);
  }
  const aisle = { x: 0, z: -2.68 };
  assert.equal(roomAt(visitor), 'study');
  reach(aisle);
  reach({ x: desk.x, z: aisle.z });
  reach(desk);
  assert.equal(roomAt(visitor), 'desk');
  assert.ok(!canStand(world, { x: -3.75, z: -0.8 }), '书案应紧靠前窗');
  assert.ok(!canStand(world, { x: -2.02, z: -0.8 }), '明间与书案之间有隔扇');
  reach({ x: desk.x, z: aisle.z });
  reach(aisle);
  reach({ x: bedroom.x, z: aisle.z });
  reach(bedroom);
  assert.equal(roomAt(visitor), 'bedroom');
  assert.ok(!canStand(world, { x: 4.78, z: -2.75 }), '床榻不能穿过');
  reach({ x: 3.04, z: bedroom.z });
  reach({ x: 3.04, z: -6.88 });
  reach(rear);
  assert.equal(roomAt(visitor), 'rear');
  assert.ok(!canStand(world, { x: 0, z: -6 }), '后墙只能走小门');
  assert.ok(!canStand(world, { x: 6.47, z: -8 }), '泉沟不能横穿');
});

test('潇湘馆发布资产含独立光照、内嵌纹理与可交互匾联，无外部材质请求', () => {
  const doc = readModel('xiaoxiang.glb');
  const materials = doc.meshes.flatMap((m) => m.primitives.map((p) => doc.materials[p.material]));
  assert.ok(materials.find((m) => m.name === 'Ornament')?.pbrMetallicRoughness.baseColorTexture);
  for (const name of ['Timber', 'Paving', 'GreyTile']) {
    const surface = materials.find((m) => m.name === name);
    assert.ok(surface?.normalTexture && surface.pbrMetallicRoughness.metallicRoughnessTexture, name);
  }
  const silk = materials.find((m) => m.name === 'WindowSilk');
  assert.ok(silk?.alphaMode === 'BLEND' && silk.pbrMetallicRoughness.baseColorFactor[3] < 1, '窗纱应透出窗外真景');
  assert.match(readFileSync(new URL('xiaoxiang.hdr', dir)).toString('ascii', 0, 256), /FORMAT=32-bit_rle_rgbe/);
});

test('黛玉的面部、发髻与衣裙都有立体网格、贴图和近身碰撞空间', () => {
  const doc = readModel('lin-daiyu.glb');
  const primitives = doc.meshes.flatMap((m) => m.primitives);
  for (const name of ['Complexion', 'Hair', 'Wisteria', 'Celadon']) {
    const part = primitives.find((p) => doc.materials[p.material].name === name);
    assert.ok(part && doc.materials[part.material].pbrMetallicRoughness.baseColorTexture, name);
    const position = doc.accessors[part.attributes.POSITION];
    assert.ok(position.max.every((v, i) => v > position.min[i]), `${name} 不应是平面`);
  }
  const actor = world.residents.find((n) => n.id === '林黛玉');
  assert.ok(canStand(world, { x: actor.x, z: actor.z + 1 }));
  assert.ok(!canStand(world, { x: actor.x, z: actor.z + 0.48 }), '镜头不能进入衣袖和花锄');
});

test('沁芳亭可以横跨水面，离桥不能涉水', () => {
  const bridge = site('沁芳亭');
  const visitor = { ...bridge.entry };
  walk(world, visitor, -2 * (visitor.x - bridge.x), 0);
  assert.ok(visitor.x < bridge.x - 4);
  assert.equal(canStand(world, { x: bridge.x, z: bridge.z + 4 }), false);
});
