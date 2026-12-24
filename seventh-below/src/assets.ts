import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { patch } from './core';

const BASE = './assets/';
const gl = new GLTFLoader(); const tl = new THREE.TextureLoader();
// decode embedded textures through <img>, not fetch(blob:), which strict content policies block
gl.register((parser) => { parser.textureLoader = new THREE.TextureLoader(parser.options.manager); return { name: 'img-textures' }; });
export interface Clip { name: string; n: number; fps: number; loop: boolean; q: Int16Array; p: Float32Array; dur: number }
export const clips: Record<string, Clip> = {};
export let clipBones: string[] = [];
export interface PropMesh { geo: THREE.BufferGeometry; mat: THREE.MeshStandardMaterial }
export const props: Record<string, PropMesh> = {};
export const weapons: Record<string, PropMesh> = {};
export interface Body { scene: THREE.Object3D; leg: number }
const bodies: Record<string, Promise<Body>> = {}; export const bodyReady: Record<string, Body> = {};
export const tex: Record<string, THREE.Texture> = {};

const retry = async <T,>(f: () => Promise<T>, n = 3): Promise<T> => { for (let i = 0; ; i++) try { return await f(); } catch (e) { if (i >= n - 1) throw e; await new Promise((r) => setTimeout(r, 400 * (i + 1))); } };
export async function loadAnims() {
  const b = await retry(async () => { const r = await fetch(BASE + 'anims.bin'); if (!r.ok) throw new Error('anims ' + r.status); return r.arrayBuffer(); });
  const n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), blob = b.slice(4 + n); clipBones = h.bones;
  for (const c of h.clips) clips[c.name] = { ...c, q: new Int16Array(blob, c.q, c.n * h.bones.length * 4), p: new Float32Array(blob, c.p, c.n * 3), dur: (c.n - 1) / c.fps };
}
export async function loadTex(name: string, file: string, o: { srgb?: boolean; repeat?: boolean; flip?: boolean; aniso?: number } = {}) {
  if (tex[name]) return tex[name];
  const t = await retry(() => tl.loadAsync(BASE + file)); t.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = !!o.flip; if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.aniso ?? 1; t.needsUpdate = true; return (tex[name] = t);
}
async function loadPack(file: string, into: Record<string, PropMesh>, kind: 'prop' | 'weapon') {
  const g = await retry(() => gl.loadAsync(BASE + file));
  g.scene.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return; const mat = m.material as THREE.MeshStandardMaterial;
    if (kind === 'prop') patch(mat, 'prop'); into[m.name] = { geo: m.geometry, mat };
  });
}
export const loadProps = () => Promise.all(['p_pillar', 'p_gate', 'p_skullpile', 'p_crystal'].map((f) => loadPack(f + '.glb', props, 'prop')));
export const loadWeapons = () => Promise.all(['w_mace1', 'w_staff1', 'w_bonesword'].map((f) => loadPack(f + '.glb', weapons, 'weapon')));
export function loadBody(name: string): Promise<Body> {
  return (bodies[name] ??= retry(() => gl.loadAsync(`${BASE}${name}.glb`)).then((g) => {
    g.scene.traverse((o) => { const m = o as THREE.SkinnedMesh; if (m.isSkinnedMesh) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; const mt = m.material as THREE.MeshStandardMaterial; mt.envMapIntensity = 0.9; if (mt.emissiveMap) mt.emissiveIntensity = 2.6; } });
    return (bodyReady[name] = { scene: g.scene, leg: (g.parser.json.asset.extras?.leg as number) ?? 0.9 });
  }));
}
/** free a guardian's textures once its level is behind you */
export function releaseBody(name: string) { const b = bodyReady[name]; if (!b) return; delete bodyReady[name]; delete bodies[name]; b.scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.geometry.dispose(); const mt = m.material as THREE.MeshStandardMaterial; for (const t of [mt.map, mt.normalMap, mt.roughnessMap, mt.emissiveMap]) t?.dispose(); mt.dispose(); }); }
