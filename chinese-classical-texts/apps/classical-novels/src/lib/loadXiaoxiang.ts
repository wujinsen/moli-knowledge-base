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

export type GardenModel = 'xiaoxiang' | 'lin-daiyu';

/** 院落和角色共用一个转码器，单独近观人物时不下载整座院落。 */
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
    name === 'xiaoxiang' ? new HDRLoader().loadAsync('/honglou/scene3d/xiaoxiang.hdr') : null,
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
    obj.castShadow = obj.receiveShadow = true;
    const mat = obj.material;
    if (!(mat instanceof MeshStandardMaterial)) return;
    if (probe) {
      mat.envMap = probe;
      mat.envMapIntensity = mat.name === 'Water' || mat.name === 'Bronze' ? 1.1 : 0.46;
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
  return scene;
}
