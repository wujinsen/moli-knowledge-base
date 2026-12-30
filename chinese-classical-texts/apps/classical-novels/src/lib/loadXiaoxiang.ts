import { EquirectangularReflectionMapping, LoadingManager, Mesh, MeshStandardMaterial, Texture } from 'three';
import type { Group, WebGLRenderer } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import basisScript from 'three/addons/libs/basis/basis_transcoder.js?url';
import basisWasm from 'three/addons/libs/basis/basis_transcoder.wasm?url';

function releaseModel(scene: Group) {
  const textures = new Set<Texture>();
  scene.traverse((obj) => {
    if (!(obj instanceof Mesh)) return;
    obj.geometry.dispose();
    for (const mat of Array.isArray(obj.material) ? obj.material : [obj.material]) {
      for (const prop of Object.values(mat)) if (prop instanceof Texture) textures.add(prop);
      mat.dispose();
    }
  });
  for (const texture of textures) texture.dispose();
}

export type GardenModel = 'xiaoxiang' | 'lin-daiyu' | 'main-gate';

/** 正门、院落和角色共用转码器，各自加载模型，只有建筑需要本区的 HDR。 */
export function createGardenLoader(gl: WebGLRenderer) {
  const manager = new LoadingManager();
  manager.setURLModifier((url) => {
    if (url.endsWith('basis_transcoder.js')) return basisScript;
    if (url.endsWith('basis_transcoder.wasm')) return basisWasm;
    return url;
  });
  const basis = new KTX2Loader(manager).detectSupport(gl).setWorkerLimit(2);
  return {
    load: (name: GardenModel) => loadModel(name, gl, basis),
    release: releaseModel,
    dispose: () => basis.dispose(),
  };
}

async function loadModel(name: GardenModel, gl: WebGLRenderer, basis: KTX2Loader) {
  const manager = new LoadingManager();
  let failedTexture = false;
  manager.onError = () => { failedTexture = true; };
  const loader = new GLTFLoader(manager).setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(basis);
  const [model, light] = await Promise.allSettled([
    loader.loadAsync(`/honglou/scene3d/${name}.glb`),
    name === 'lin-daiyu' ? null : new HDRLoader().loadAsync(`/honglou/scene3d/${name}.hdr`),
  ]);
  if (model.status === 'rejected') {
    if (light.status === 'fulfilled') light.value?.dispose();
    throw model.reason;
  }
  const { scene } = model.value;
  if (light.status === 'rejected') {
    releaseModel(scene);
    throw light.reason;
  }
  const probe = light.value;
  if (probe) probe.mapping = EquirectangularReflectionMapping;
  const anisotropy = Math.min(4, gl.capabilities.getMaxAnisotropy());
  scene.traverse((obj) => {
    if (!(obj instanceof Mesh)) return;
    const mat = obj.material;
    // 单层窗纱和绣球灯的玻璃要透光，阴影只由真实窗棂和灯骨遮挡。
    obj.castShadow = !mat.transparent;
    obj.receiveShadow = true;
    if (!(mat instanceof MeshStandardMaterial)) return;
    if (mat.transparent) mat.depthWrite = false;
    if (probe) {
      mat.envMap = probe;
      mat.envMapIntensity = mat.name === 'Water' || mat.name.startsWith('Bronze') ? 1.1 : 0.46;
    }
    if (mat.map) mat.map.anisotropy = anisotropy;
    if (name === 'lin-daiyu' && ['Eyes', 'Complexion', 'Wisteria', 'Celadon', 'Hair'].includes(mat.name) && !mat.map) {
      failedTexture = true;
    }
  });
  // GLTFLoader 对解码失败的贴图可能仅写日志并返回无纹理的模型。
  if (failedTexture) {
    releaseModel(scene);
    throw new Error(`${name} 材质不完整，请核对 GLB 与 KTX2 解码器。`);
  }
  if (name === 'main-gate' && (!scene.getObjectByName('WestLeaf') || !scene.getObjectByName('EastLeaf'))) {
    releaseModel(scene);
    throw new Error('正门模型缺少独立门轴，请保留节点名称后重新导出。');
  }
  return scene;
}
