// node --experimental-strip-types --test scripts/guard_garden3d.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import map from '../src/data/红楼梦.garden_map.json' with { type: 'json' };
import scene from '../src/data/红楼梦.garden_scene_full.json' with { type: 'json' };
import { buildGarden, canStand, COURT_VIEWS, walk } from '../src/lib/garden3d.ts';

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

test('潇湘馆发布资产含独立光照、内嵌纹理与可交互匾联，无外部材质请求', () => {
  const doc = readModel('xiaoxiang.glb');
  const materials = doc.meshes.flatMap((m) => m.primitives.map((p) => doc.materials[p.material]));
  assert.ok(materials.find((m) => m.name === 'Ornament')?.pbrMetallicRoughness.baseColorTexture);
  for (const name of ['Timber', 'Paving', 'GreyTile']) {
    const surface = materials.find((m) => m.name === name);
    assert.ok(surface?.normalTexture && surface.pbrMetallicRoughness.metallicRoughnessTexture, name);
  }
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
