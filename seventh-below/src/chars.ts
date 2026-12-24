import * as THREE from 'three';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { bodyReady, clips, clipBones, weapons, type Clip } from './assets';
import { V3, clamp, damp, patch, type Vec3 } from './core';

const NB = 21;
const UPPER = new Set(['spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'handslot.l', 'upperarm.r', 'lowerarm.r', 'hand.r', 'handslot.r']);
let upperMask: Float32Array;
const qa = new Float32Array(NB * 4), qb = new Float32Array(NB * 4), ha = new Float32Array(3), hb = new Float32Array(3);
function sample(c: Clip, t: number, q: Float32Array, h: Float32Array) {
  let f = t * c.fps; const last = c.n - 1; if (c.loop) f = ((f % last) + last) % last; else f = clamp(f, 0, last);
  const i = Math.min(Math.floor(f), last - 1 < 0 ? 0 : last - 1), j = Math.min(i + 1, last), u = f - i, S = c.q, I = i * NB * 4, J = j * NB * 4;
  for (let b = 0; b < NB; b++) {
    const k = b * 4, A = I + k, B = J + k; const d = S[A] * S[B] + S[A + 1] * S[B + 1] + S[A + 2] * S[B + 2] + S[A + 3] * S[B + 3], s = d < 0 ? -1 : 1, v = (1 - u) / 32767, w = (u * s) / 32767;
    q[k] = S[A] * v + S[B] * w; q[k + 1] = S[A + 1] * v + S[B + 1] * w; q[k + 2] = S[A + 2] * v + S[B + 2] * w; q[k + 3] = S[A + 3] * v + S[B + 3] * w;
  }
  for (let k = 0; k < 3; k++) h[k] = c.p[i * 3 + k] * (1 - u) + c.p[j * 3 + k] * u;
}
function mix(a: Float32Array, b: Float32Array, w: number, mask?: Float32Array, low = 1) {
  for (let i = 0; i < NB; i++) {
    const W = mask ? w * (mask[i] ? 1 : low) : w; if (W <= 0) continue; const k = i * 4;
    const s = a[k] * b[k] + a[k + 1] * b[k + 1] + a[k + 2] * b[k + 2] + a[k + 3] * b[k + 3] < 0 ? -W : W;
    for (let j = 0; j < 4; j++) a[k + j] = a[k + j] * (1 - W) + b[k + j] * s;
  }
}
interface Spring { bone: THREE.Object3D; parent: THREE.Object3D; rest: Vec3; restQ: THREE.Quaternion; tip: Vec3; prev: Vec3; len: number; grav: number; stiff: number; side: number; init: boolean }
const v1 = new V3(), v2 = new V3(), v3 = new V3(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion();

export type Gait = 'biped' | 'quad' | 'float';
export class Character {
  root = new THREE.Group(); bones: Record<string, THREE.Object3D> = {}; rig: (THREE.Object3D | null)[] = []; mesh!: THREE.SkinnedMesh; mat: THREE.MeshStandardMaterial;
  u = { uFlash: { value: new THREE.Color(1, 1, 1) }, uFlashA: { value: 0 }, uDis: { value: 0 }, uRimK: { value: 1 }, uTint: { value: new THREE.Color(1, 1, 1) }, uDisC: { value: new THREE.Color(1, 0.35, 0.08) }, uAura: { value: new THREE.Color(0, 0, 0) } };
  q = new Float32Array(NB * 4); h = new Float32Array(3); hip0 = new V3(); leg: number; gait: Gait = 'biped';
  base: Clip; bt = 0; bs = 1; old: Clip | null = null; ot = 0; os = 1; fade = 1; fadeT = 0.18;
  act: Clip | null = null; at = 0; as = 1; aw = 0; aOut = 0.18; aIn = 0.09; hold = false; moving = 0; ended = true;
  springs: Spring[] = []; wings: { b: THREE.Object3D; m: number; tip: boolean; amp: number }[] = []; flap = 1; flapT = Math.random() * 9; phase = Math.random() * 6; quad: Record<string, THREE.Quaternion> = {}; quadPos = new V3(); biteT = 9; speed = 0; slots: Record<string, THREE.Mesh | null> = {}; loose = 1;
  constructor(public name: string, base = 'idle') {
    const B = bodyReady[name]; const s = cloneSkinned(B.scene); this.leg = B.leg; this.root.add(s);
    s.traverse((o) => { if ((o as THREE.SkinnedMesh).isSkinnedMesh) this.mesh = o as THREE.SkinnedMesh; else if (o.name) this.bones[o.name] = o; });
    this.mat = (this.mesh.material as THREE.MeshStandardMaterial).clone(); patch(this.mat, 'char', this.u as any); this.mesh.material = this.mat; this.mesh.frustumCulled = false;
    upperMask ??= Float32Array.from(clipBones, (b) => (UPPER.has(b) ? 1 : 0));
    this.rig = clipBones.map((b) => this.bones[b.replace('.', '')] ?? null); if (this.bones.hips) this.hip0.copy(this.bones.hips.position); this.base = clips[base]; this.bt = Math.random() * 2;
    if (this.bones.fl1l) { this.gait = 'quad'; for (const k in this.bones) this.quad[k] = this.bones[k].quaternion.clone(); }
    this.root.updateMatrixWorld(true);
    const sp = (n: string, kid: string | null, dir: [number, number, number], grav: number, stiff: number, side = 0) => {
      const b = this.bones[n]; if (!b) return; const k = kid ? this.bones[kid] : null; const rest = k ? k.position.clone() : new V3(...dir); this.springs.push({ bone: b, parent: b.parent!, rest, restQ: b.quaternion.clone(), tip: new V3(), prev: new V3(), len: rest.length(), grav, stiff, side, init: false });
    };
    sp('cape1', 'cape2', [0, -0.4, -0.05], 9, 26, -1); sp('cape2', 'cape3', [0, -0.4, -0.05], 11, 9, -1); sp('cape3', null, [0, -0.42, -0.05], 12, 6, -1);
    sp('skirtF', null, [0, -0.5, 0.03], 12, 14, 1); sp('skirtB', null, [0, -0.5, -0.03], 12, 14, -1);
    if (this.gait !== 'quad') { sp('tail1', 'tail2', [0, -0.25, -0.1], 3, 40); sp('tail2', this.bones.tail3 ? 'tail3' : null, [0, -0.25, -0.1], 2, 22); sp('tail3', null, [0, -0.3, -0.08], 2, 14); }
    for (const [n, m, tip, amp] of [['wingl', 1, false, 0.42], ['wingr', -1, false, 0.42], ['wing2l', 1, true, 0.5], ['wing2r', -1, true, 0.5], ['wingAl', 1, false, 0.22], ['wingAr', -1, false, 0.22], ['wingA2l', 1, true, 0.26], ['wingA2r', -1, true, 0.26], ['wingBl', 1, false, 0.16], ['wingBr', -1, false, 0.16], ['wingB2l', 1, true, 0.2], ['wingB2r', -1, true, 0.2]] as [string, number, boolean, number][]) if (this.bones[n]) this.wings.push({ b: this.bones[n], m, tip, amp });
  }
  hold2(slot: 'r' | 'l', name: string | null, scale = 1) {
    const b = this.bones['handslot' + slot]; if (!b) return null; const o = this.slots[slot]; if (o) b.remove(o); this.slots[slot] = null; if (!name || !weapons[name]) return null;
    const w = weapons[name]; const mt = w.mat.clone(); patch(mt, 'char', this.u as any); mt.emissiveIntensity = 2.4; const m = new THREE.Mesh(w.geo, mt); m.castShadow = true; m.scale.setScalar(scale); if (name.startsWith('shield')) m.position.set(0, 0, 0.12); if (name.startsWith('focus')) m.position.set(0, 0.24, 0.05);
    m.frustumCulled = false; b.add(m); this.slots[slot] = m; return m;
  }
  loop(name: string, speed = 1, fade = 0.18) { const c = clips[name], os = this.bs; this.bs = speed; if (!c || c === this.base) return; this.old = this.base; this.ot = this.bt; this.os = os; this.base = c; this.bt = this.old.loop && c.loop ? (this.bt / this.old.dur) * c.dur : 0; this.fade = 0; this.fadeT = fade; }
  play(name: string, speed = 1, o: { hold?: boolean; fin?: number; fout?: number; from?: number } = {}) { const c = clips[name]; if (!c) return 0.5; this.act = c; this.at = o.from ?? 0; this.as = speed; this.hold = !!o.hold; this.aIn = o.fin ?? 0.08; this.aOut = o.fout ?? 0.2; this.ended = false; if (this.aw > 0.6) this.aw = 0.45; return (c.dur - this.at) / speed; }
  stop() { this.hold = false; this.act = null; this.aw = 0; }
  flash(r: number, g: number, b: number, a = 0.85) { this.u.uFlash.value.setRGB(r, g, b); this.u.uFlashA.value = a; }
  bite() { this.biteT = 0; }
  update(dt: number) {
    this.u.uFlashA.value = Math.max(0, this.u.uFlashA.value - dt * 6.5); this.flapT += dt * this.flap;
    if (this.gait === 'quad') this.quadPose(dt); else this.biped(dt);
    for (const w of this.wings) { const s = Math.sin(this.flapT * 5 - (w.tip ? 0.9 : 0)); w.b.rotation.set(w.tip ? -0.06 * s : 0, w.m * (0.10 + 0.16 * s) * (w.tip ? 1.4 : 1), w.m * (w.amp * s - 0.04)); }
    this.root.updateMatrixWorld(true); if (this.springs.length) this.spring(Math.min(dt, 0.033));
  }
  private biped(dt: number) {
    this.bt += dt * this.bs; sample(this.base, this.bt, this.q, this.h);
    if (this.old && this.fade < 1) { this.fade = Math.min(1, this.fade + dt / this.fadeT); this.ot += dt * this.os; sample(this.old, this.ot, qa, ha); const w = 1 - this.fade; mix(this.q, qa, w * w * (3 - 2 * w)); for (let k = 0; k < 3; k++) this.h[k] += (ha[k] - this.h[k]) * w; }
    if (this.act) {
      this.at += dt * this.as; const c = this.act, rem = (c.dur - this.at) / this.as; if (rem <= 0 && !this.hold) this.ended = true;
      const tgt = !this.hold && rem < this.aOut ? clamp(rem / this.aOut) : 1; this.aw = tgt < 1 ? Math.min(this.aw, tgt) : Math.min(1, this.aw + dt / this.aIn);
      sample(c, this.at, qb, hb); const low = this.gait === 'float' ? 0.4 : 1 - this.moving; mix(this.q, qb, this.aw, upperMask, low); const lw = this.aw * low; for (let k = 0; k < 3; k++) this.h[k] += (hb[k] - this.h[k]) * lw;
      if (rem <= 0 && !this.hold) { this.act = null; this.aw = 0; }
    }
    for (let i = 0; i < NB; i++) { const b = this.rig[i]; if (!b) continue; const k = i * 4; b.quaternion.set(this.q[k], this.q[k + 1], this.q[k + 2], this.q[k + 3]).normalize(); }
    this.bones.hips?.position.set(this.hip0.x + this.h[0] * this.leg, this.hip0.y + this.h[1] * this.leg, this.hip0.z + this.h[2] * this.leg);
    if (this.gait === 'float') this.bones.hips.position.y = this.hip0.y + 0.16 + 0.07 * Math.sin(this.flapT * 2.2 + this.phase);
  }
  /** galloping hound: phase-driven legs, spine flex, bite lunge */
  private quadPose(dt: number) {
    const B = this.bones, R = (n: string, x: number, y = 0, z = 0) => { const b = B[n]; if (b) b.quaternion.copy(this.quad[n]).multiply(q1.setFromEuler(e1.set(x, y, z))); };
    const sp = this.speed; this.phase += dt * (1.6 + sp * 2.5); const run = clamp(sp / 3.2), p = this.phase, t = this.flapT; this.biteT += dt; const bt = this.biteT, bw = bt < 0.55 ? Math.sin((bt / 0.55) * Math.PI) : 0, wind = bt < 0.18 ? bt / 0.18 : 0;
    const L = (n: 'fl' | 'bl', s: string, o: number) => { const a = Math.sin(p + o), c = Math.max(0, Math.cos(p + o)), A = run * 0.78 + (n === 'fl' ? -bw * 0.5 : 0); R(`${n}1${s}`, -a * run * 0.78 - (n === 'fl' ? bw * 0.55 : -bw * 0.35)); R(`${n}2${s}`, (n === 'fl' ? -1 : 1) * c * run * 0.95 * (A ? 1 : 0)); R(`${n}3${s}`, (n === 'fl' ? 0.6 : -0.7) * c * run); };
    L('fl', 'l', 0); L('fl', 'r', 0.55); L('bl', 'l', Math.PI * 0.95); L('bl', 'r', Math.PI * 0.95 + 0.55);
    const fx = Math.sin(p + 0.8) * run; R('spine', fx * 0.20 - bw * 0.1); R('chest', -fx * 0.16 + wind * 0.15, Math.sin(t * 1.1) * 0.03); R('neck', 0.12 * fx - bw * 0.35 + 0.05 * Math.sin(t * 2), Math.sin(t * 0.7) * 0.12 * (1 - run)); R('head', 0.1 + bw * 0.25 + 0.05 * Math.sin(t * 2 + 1), 0, 0); R('jaw', 0.10 + 0.06 * Math.sin(t * 6) + (bt < 0.3 ? 0.65 * Math.sin((bt / 0.3) * Math.PI) : 0));
    R('tail1', 0.25 * Math.sin(p * 0.5) * 0.4 + 0.2, 0.35 * Math.sin(t * 3.1)); R('tail2', 0.15, 0.45 * Math.sin(t * 3.1 - 0.8)); B.hips.position.copy(this.hip0); B.hips.position.y += Math.abs(Math.sin(p)) * 0.10 * run + 0.012 * Math.sin(t * 2.4);
  }
  private spring(dt: number) {
    this.root.getWorldQuaternion(q3); const s0 = this.root.scale.x; const inv = q2.copy(q3).invert().clone();
    for (const s of this.springs) {
      const o = v1.setFromMatrixPosition(s.bone.matrixWorld); s.parent.getWorldQuaternion(q1); const len = s.len * s0; const want = v2.copy(s.rest).applyQuaternion(s.restQ).normalize().applyQuaternion(q1);
      if (!s.init || s.tip.distanceToSquared(o) > 9) { s.tip.copy(o).addScaledVector(want, len); s.prev.copy(s.tip); s.init = true; }
      const dx = v3.copy(s.tip).sub(s.prev).multiplyScalar(Math.pow(0.03, dt)); s.prev.copy(s.tip); s.tip.add(dx); s.tip.y -= s.grav * dt * dt * 1.2 * this.loose; const k = 1 - Math.exp(-s.stiff * dt * 0.55); s.tip.lerp(dx.copy(o).addScaledVector(want, len), k);
      dx.copy(s.tip).sub(o).normalize(); if (s.side) { dx.applyQuaternion(inv); const mn = s.side < 0 ? 0.10 : 0.02; if (dx.z * s.side < mn) dx.z = mn * s.side; if (dx.y > -0.12) dx.y = -0.12; dx.normalize().applyQuaternion(q3); }
      s.tip.copy(o).addScaledVector(dx, len); const loc = dx.applyQuaternion(q1.invert()); const from = v2.copy(s.rest).applyQuaternion(s.restQ).normalize(); s.bone.quaternion.setFromUnitVectors(from, loc).multiply(s.restQ); s.bone.updateMatrixWorld(true);
    }
  }
  bonePos(n: string, out: Vec3, local?: Vec3) { const b = this.bones[n] ?? this.root; if (local) return out.copy(local).applyMatrix4(b.matrixWorld); return out.setFromMatrixPosition(b.matrixWorld); }
  dispose() { this.mat.dispose(); for (const k in this.slots) { const m = this.slots[k]; if (m) (m.material as THREE.Material).dispose(); } this.mesh.skeleton.dispose(); }
}
const e1 = new THREE.Euler();
