import * as THREE from 'three';
import { G, V3, clamp, lerp, noise2, patch, rng, smooth, TAU, type Emitter, type Lights, type Vec3 } from './core';
import { props, tex, loadTex } from './assets';
import type { Biome } from './biomes';

export const UP = new V3(-Math.SQRT1_2, 0, -Math.SQRT1_2), RIGHT = new V3(Math.SQRT1_2, 0, -Math.SQRT1_2);
export interface Collider { x: number; z: number; r: number }
export interface Chamber { c: Vec3; r: number; blobs: { x: number; z: number; r: number }[]; col: Collider[]; boss: boolean; seed: number }
export interface Bridge { a: Vec3; b: Vec3; open: boolean; k: number; mesh: THREE.InstancedMesh; slabs: { m: THREE.Vector3; r: number; d: number; s: Vec3 }[]; dir: Vec3; len: number }
const BW = 1.45;
const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), vv = new V3(), ss = new V3(), ee = new THREE.Euler(), cc = new THREE.Color();

const groundFrag = {
  vert: 'attribute vec2 aE; varying vec2 vE; varying vec3 vGN;',
  frag: `varying vec2 vE; varying vec3 vGN; uniform sampler2D gC,gN,rC,rN; uniform vec3 uTA,uTB,uGl; uniform vec4 uGP; float gEm,gRk,gTop;
vec3 wn;`,
  map: `
vec2 uA=vWP.xz*uGP.x, uB=vWP.xz*.19+.37, uX=vWP.zy*.17, uZ=vWP.xy*.17; vec3 an=abs(vGN);
vec4 cA=texture2D(gC,uA), cB=texture2D(rC,uB), cX=texture2D(rC,uX), cZ=texture2D(rC,uZ); vec3 nA=texture2D(gN,uA).xyz, nB=texture2D(rN,uB).xyz, nX=texture2D(rN,uX).xyz, nZ=texture2D(rN,uZ).xyz;
vec3 ns=texture2D(uNoise,vWP.xz*.035).rgb; vec3 n2=texture2D(uNoise,vWP.xz*.11).rgb;
gTop=smoothstep(.45,.75,vGN.y); gRk=smoothstep(-1.9,-.35,vE.x+(n2.r-.5)*2.6+(ns.g-.5)*1.2);
vec3 top=mix(cA.rgb*uTA,cB.rgb*uTB*1.15,gRk); vec3 side=(cX.rgb*an.x+cZ.rgb*an.z)/max(an.x+an.z,.001)*uTB*(.75+.35*sin(vWP.y*3.1+ns.r*9.));
diffuseColor.rgb=mix(side,top,gTop)*mix(.62,1.22,ns.r)*vE.y;
diffuseColor.rgb*=mix(1.,.72+.5*n2.g,.6);
gEm=mix((nX.z*an.x+nZ.z*an.z),mix(nA.z,nB.z*.8,gRk),gTop);
vec2 tn=mix(nA.xy,nB.xy,gRk)*2.-1.; wn=normalize(vec3(tn.x*1.15,1.,-tn.y*1.15)); vec2 sx=nX.xy*2.-1., sz=nZ.xy*2.-1.; vec3 wsd=normalize(vGN+vec3(sz.x*an.z,-(sx.y*an.x+sz.y*an.z),sx.x*an.x)*.8); wn=normalize(mix(wsd,wn,gTop));`,
  normal: 'normal=normalize((viewMatrix*vec4(wn,0.)).xyz);',
  rough: 'float roughnessFactor=mix(.92,clamp(uGP.z+(ns.b-.5)*.5+gRk*.35,.12,1.),gTop);',
  emis: `float pul=.65+.35*sin(uTime*1.3+ns.r*14.+vWP.x*.3); totalEmissiveRadiance=uGl*uGP.y*gEm*gEm*pul*(1.+(1.-gTop)*1.5);
totalEmissiveRadiance+=uGl*.10*smoothstep(-.35,.0,vE.x)*gTop;`,
};
const abyssFrag = /* glsl */`
varying vec3 vW; uniform float uTime; uniform vec3 uD,uH,uF; uniform vec3 uHero; uniform sampler2D uNoise; uniform float uKind;
void main(){ vec2 p=vW.xz*.022; float t=uTime*.012; vec3 a=texture2D(uNoise,p+vec2(t,-t*.6)).rgb; vec3 b=texture2D(uNoise,p*2.3+a.rg*.35+vec2(-t*1.7,t)).rgb; vec3 c=texture2D(uNoise,p*.55-b.rg*.12+t*.4).rgb; vec3 col;
if(uKind<.5){ float cr=smoothstep(.50,.95,b.g*.7+a.g*.45)*smoothstep(.25,.65,c.r); float crust=smoothstep(.3,.7,b.r); col=mix(uD*(.35+crust*.8),uH*.62,cr*cr)+uH*vec3(1.,.8,.5)*pow(cr,7.)*1.3; }
else if(uKind<1.5){ float m=b.r*.6+a.r*.6; col=mix(uD,uH*.55,smoothstep(.45,.95,m)*.8); col+=uH*.5*pow(smoothstep(.72,1.,b.g*c.r*1.5),2.); }
else if(uKind<2.5){ float cr=1.-smoothstep(.0,.16,b.b); col=mix(uD*1.3,uH*.45,a.r*b.r*1.6)+uH*cr*.22; }
else { float m=smoothstep(.35,.85,b.r*.55+a.r*.55); col=mix(uD,uH*.9,m*m)+uH*.6*pow(m,5.); }
float d=smoothstep(14.,46.,length(vW.xz-uHero.xz)); gl_FragColor=vec4(mix(col,uF,d*.85),1.); }`;

export class World {
  group = new THREE.Group(); chambers: Chamber[] = []; bridges: Bridge[] = []; b!: Biome; ground!: THREE.MeshStandardMaterial; emitters: Emitter[] = []; portal = new V3(); start = new V3();
  fires: { p: Vec3; s: number; kind: string }[] = []; private disposables: { dispose(): void }[] = []; floaters: { o: THREE.InstancedMesh; d: { p: Vec3; s: number; r: Vec3; v: number }[] }[] = [];
  constructor(public scene: THREE.Scene, public lights: Lights) { scene.add(this.group); }
  static need(b: Biome) { return [b.tex, 'rock']; }
  async preload(b: Biome) { await Promise.all(World.need(b).flatMap((t) => [loadTex('g_' + t + '_c', `g_${t}_c.webp`, { srgb: true, repeat: true, aniso: 4 }), loadTex('g_' + t + '_n', `g_${t}_n.webp`, { repeat: true, aniso: 2 })])); }
  clear() { this.group.clear(); this.disposables.forEach((d) => d.dispose()); this.disposables = []; this.chambers = []; this.bridges = []; this.emitters = []; this.fires = []; this.floaters = []; }

  chamberSdf(c: Chamber, x: number, z: number) {
    let d = 99; for (const b of c.blobs) { const e = Math.hypot(x - b.x, z - b.z) - b.r, k = 1.6, h = clamp(0.5 + (0.5 * (d - e)) / k); d = d === 99 ? e : lerp(d, e, h) - k * h * (1 - h); }
    return d + noise2(x * 0.45 + c.seed, z * 0.45) * 0.55 + noise2(x * 1.4, z * 1.4 + c.seed) * 0.22;
  }
  bridgeSdf(b: Bridge, x: number, z: number) { const px = x - b.a.x, pz = z - b.a.z, e = 1.5 / b.len, t = clamp((px * b.dir.x + pz * b.dir.z) / b.len, -e, 1 + e); return Math.hypot(px - b.dir.x * b.len * t, pz - b.dir.z * b.len * t) - BW; }
  /** negative inside walkable ground */
  /** while a fight is on, only that platform counts as ground */
  lock = -1; scenery: Collider[] = [];
  walk(x: number, z: number) { if (this.lock >= 0) return this.chamberSdf(this.chambers[this.lock], x, z); let d = 99; for (const c of this.chambers) { if (Math.hypot(x - c.c.x, z - c.c.z) < c.r + 8) d = Math.min(d, this.chamberSdf(c, x, z)); } for (const b of this.bridges) if (b.open && b.k > 0.85) d = Math.min(d, this.bridgeSdf(b, x, z)); return d; }
  chamberAt(p: Vec3) { let bi = 0, bd = 1e9; this.chambers.forEach((c, i) => { const d = Math.hypot(p.x - c.c.x, p.z - c.c.z); if (d < bd) { bd = d; bi = i; } }); return bi; }
  /** room for a body of radius r here? */
  private free(x: number, z: number, r: number) { if (this.walk(x, z) > -r * 0.62) return false; for (const c of this.chambers) if (Math.hypot(x - c.c.x, z - c.c.z) < c.r + 3) for (const k of c.col) if (Math.hypot(x - k.x, z - k.z) < k.r + r) return false; return true; }
  private mains: { x0: number; z0: number; W: number; ok: Uint8Array; back: Int32Array }[] = [];
  /** flood each platform from its middle: ground that is cut off by props is not ground */
  private mapGround() {
    const S = 0.25; this.mains = this.chambers.map((c) => {
      const W = Math.ceil((c.r + 4) * 2 / S), x0 = c.c.x - (W * S) / 2, z0 = c.c.z - (W * S) / 2, ok = new Uint8Array(W * W), back = new Int32Array(W * W).fill(-1); const free = (i: number, j: number) => { const x = x0 + i * S, z = z0 + j * S; if (this.chamberSdf(c, x, z) > -0.27) return false; for (const k of c.col) if (Math.hypot(x - k.x, z - k.z) < k.r + 0.44) return false; return true; };
      let best = -1, bd = 99; for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) { const d = Math.hypot(i - W / 2, j - W / 2); if (d < bd && d < 16 && free(i, j)) { bd = d; best = j * W + i; } } if (best < 0) return { x0, z0, W, ok, back };
      const Q = [best]; ok[best] = 1; for (let h = 0; h < Q.length; h++) { const n = Q[h], i = n % W, j = (n - i) / W; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = i + a, v = j + b, m = v * W + u; if (u >= 0 && v >= 0 && u < W && v < W && !ok[m] && free(u, v)) { ok[m] = 1; back[m] = n; Q.push(m); } } } return { x0, z0, W, ok, back };
    });
  }
  /** nearest connected ground within reach of p */
  private ground2(x: number, z: number, reach: number, ci: number, out: Vec3) { const m = this.mains[ci]; if (!m) return 99; const S = 0.25, n = Math.ceil(reach / S), a = Math.round((x - m.x0) / S), b = Math.round((z - m.z0) / S); let bd = 99; for (let j = b - n; j <= b + n; j++) for (let i = a - n; i <= a + n; i++) { if (i < 0 || j < 0 || i >= m.W || j >= m.W || !m.ok[j * m.W + i]) continue; const X = m.x0 + i * S, Z = m.z0 + j * S, d = Math.hypot(X - x, Z - z); if (d < bd) { bd = d; out.set(X, 0, Z); } } return bd; }
  private onBridge(x: number, z: number, pad = 0) { return this.lock < 0 && this.bridges.some((b) => b.open && b.k > 0.85 && this.bridgeSdf(b, x, z) < pad); }
  /** if a body sits in a pocket cut off by props, the nearest real ground; otherwise null */
  escape(p: Vec3, out = new V3()): Vec3 | null { if (this.onBridge(p.x, p.z)) return null; const c = this.chamberAt(p); if (this.ground2(p.x, p.z, 0.5, c, out) < 0.45) return null; return this.ground2(p.x, p.z, 3.5, c, out) < 90 ? out : null; }
  /** can a body of radius r walk straight from a to b? */
  clearLine(a: Vec3, b: Vec3, r = 0.42) { const X = b.x - a.x, Z = b.z - a.z, m = Math.ceil(Math.hypot(X, Z) / 0.25); for (let i = 1; i < m; i++) if (!this.free(a.x + (X * i) / m, a.z + (Z * i) / m, r)) return false; return true; }
  /** breadth-first search on a half-metre grid; returns where to head next, or null if there is no way */
  route(from: Vec3, to: Vec3, r = 0.44, ahead = 3, out = new V3()): Vec3 | null { return this.search(from, to, r, ahead, out, 0.5) ?? this.search(from, to, r - 0.03, ahead * 2, out, 0.25) ?? this.inward(from, out); }
  /** every bit of connected ground remembers its way back to the middle: a route that always exists */
  private inward(p: Vec3, out: Vec3) { const c = this.chamberAt(p), m = this.mains[c]; if (this.ground2(p.x, p.z, 2, c, out) > 90) return null; const S = 0.25; let n = Math.round((out.z - m.z0) / S) * m.W + Math.round((out.x - m.x0) / S); if (Math.hypot(out.x - p.x, out.z - p.z) > 0.16) return out; for (let i = 0; i < 2 && m.back[n] >= 0; i++) n = m.back[n]; return out.set(m.x0 + (n % m.W) * S, 0, m.z0 + Math.floor(n / m.W) * S); }
  private search(from: Vec3, to: Vec3, r: number, ahead: number, out: Vec3, S: number): Vec3 | null {
    const pad = 9, x0 = Math.min(from.x, to.x) - pad, z0 = Math.min(from.z, to.z) - pad, W = Math.ceil((Math.abs(from.x - to.x) + pad * 2) / S), H = Math.ceil((Math.abs(from.z - to.z) + pad * 2) / S); const seen = new Int32Array(W * H).fill(-2); const open = (p: Vec3, x: number, z: number) => { for (const q of this.chambers) for (const k of q.col) { const X = x - p.x, Z = z - p.z, t = clamp(((k.x - p.x) * X + (k.z - p.z) * Z) / (X * X + Z * Z || 1)); if (t > 0.05 && Math.hypot(p.x + X * t - k.x, p.z + Z * t - k.z) < k.r + 0.3) return false; } return true; }; const cell = (p: Vec3, near = false) => { const i = Math.round((p.x - x0) / S), j = Math.round((p.z - z0) / S); const w = Math.round(1.5 / S); let b = -1, bd = 99; for (let q = -w; q <= w; q++) for (let k = -w; k <= w; k++) { const a = i + k, c = j + q; if (a < 0 || c < 0 || a >= W || c >= H) continue; const d = Math.hypot(x0 + a * S - p.x, z0 + c * S - p.z); if (d < bd && this.free(x0 + a * S, z0 + c * S, r) && (!near || (open(p, x0 + a * S, z0 + c * S) && (this.onBridge(x0 + a * S, z0 + c * S) || this.ground2(x0 + a * S, z0 + c * S, 0.4, this.chamberAt(tmpC.set(x0 + a * S, 0, z0 + c * S)), tmpC) < 0.3)))) { bd = d; b = c * W + a; } } return b; };
    const s = cell(to), g0 = cell(from, true), g = g0 < 0 ? cell(from) : g0; if (s < 0 || g < 0) return null; const Q = new Int32Array(W * H); let h = 0, t = 0; Q[t++] = s; seen[s] = -1; const D = [1, -1, W, -W, W + 1, W - 1, -W + 1, -W - 1];
    while (h < t && seen[g] === -2) { const c = Q[h++], cx = c % W; for (const d of D) { const n = c + d; if (n < 0 || n >= W * H || Math.abs((n % W) - cx) > 1 || seen[n] !== -2) continue; seen[n] = this.free(x0 + (n % W) * S, z0 + Math.floor(n / W) * S, r) ? c : -3; if (seen[n] >= 0) Q[t++] = n; } }
    if (seen[g] < -1) return null; const clear = (n: number) => { const X = x0 + (n % W) * S - from.x, Z = z0 + Math.floor(n / W) * S - from.z, m = Math.ceil(Math.hypot(X, Z) / 0.2); for (let i = 1; i < m; i++) if (!this.free(from.x + (X * i) / m, from.z + (Z * i) / m, r * 0.92)) return false; return true; };
    // look as far along the path as a straight walk allows, never across a corner
    let c = g; for (let i = 0, n = g; i < ahead && seen[n] >= 0; i++) { n = seen[n]; if (clear(n) || (i < 1 && Math.hypot(x0 + (g % W) * S - from.x, z0 + Math.floor(g / W) * S - from.z) < 0.2)) c = n; else break; } return out.set(x0 + (c % W) * S, 0, z0 + Math.floor(c / W) * S);
  }
  /** push a circle back onto the ground and out of props; returns true if something was hit */
  resolve(p: Vec3, r: number, soft = false) {
    let hit = false;
    for (let it = 0; it < 3; it++) { const d = this.walk(p.x, p.z) + r * 0.6; if (d <= 0) break; hit = true; const e = 0.08, gx = this.walk(p.x + e, p.z) - this.walk(p.x - e, p.z), gz = this.walk(p.x, p.z + e) - this.walk(p.x, p.z - e), l = Math.hypot(gx, gz) || 1; p.x -= (gx / l) * Math.min(d, 1.5); p.z -= (gz / l) * Math.min(d, 1.5); }
    if (!soft) for (const c of this.chambers) { if (Math.hypot(p.x - c.c.x, p.z - c.c.z) > c.r + 4) continue; for (const k of c.col) { const dx = p.x - k.x, dz = p.z - k.z, l = Math.hypot(dx, dz), m = k.r + r; if (l < m) { hit = true; const s = (m - l) / (l || 1); p.x += dx * s; p.z += dz * s; } } }
    return hit;
  }
  randomPoint(i: number, margin = 1.4, away?: Vec3, minD = 0, out = new V3()) { const c = this.chambers[i]; for (let k = 0; k < 60; k++) { const a = Math.random() * TAU, r = Math.sqrt(Math.random()) * c.r; out.set(c.c.x + Math.cos(a) * r, 0, c.c.z + Math.sin(a) * r); if (this.chamberSdf(c, out.x, out.z) < -margin && !c.col.some((q) => Math.hypot(q.x - out.x, q.z - out.z) < q.r + 0.7) && (!away || out.distanceTo(away) > minD)) return out; } return out.copy(c.c); }

  build(b: Biome, seed: number, nCh = 5) {
    this.clear(); this.b = b; const R = rng(seed);
    G.uFogC.value.set(b.fog); G.uFogP.value.set(b.fogK, 17, 36, -0.5); G.uRimC.value.set(b.rim).multiplyScalar(0.62); G.uEmis.value.set(b.fire);
    const c0 = new V3(); let side = R() < 0.5 ? 1 : -1;
    for (let i = 0; i < nCh; i++) {
      const boss = i === nCh - 1, r = boss ? 9.6 : i === 0 ? 5.6 : 6.6 + R() * 1.3; const c = c0.clone(); const blobs = [{ x: c.x, z: c.z, r: r * (boss ? 0.95 : 0.78) }]; const n = boss ? 2 : 3;
      for (let k = 0; k < n; k++) { const a = R() * TAU, d = r * (boss ? 0.25 : 0.52); blobs.push({ x: c.x + Math.cos(a) * d, z: c.z + Math.sin(a) * d, r: r * (0.42 + R() * 0.2) }); }
      this.chambers.push({ c, r, blobs, col: [], boss, seed: R() * 90 }); const next = i + 1 === nCh - 1 ? 9.6 : 7.4; side = -side; c0.addScaledVector(UP, r + next + 3.6).addScaledVector(RIGHT, side * (3 + R() * 3.5));
    }
    this.start.copy(this.chambers[0].c).addScaledVector(UP, -2.2); const bc = this.chambers[nCh - 1]; this.portal.copy(bc.c).addScaledVector(UP, 5.4);
    // ground
    const u = { gC: { value: tex['g_' + b.tex + '_c'] }, gN: { value: tex['g_' + b.tex + '_n'] }, rC: { value: tex.g_rock_c }, rN: { value: tex.g_rock_n }, uTA: { value: new THREE.Color(b.tint).multiplyScalar(1.12) }, uTB: { value: new THREE.Color(b.rock).multiplyScalar(1.2) }, uGl: { value: new THREE.Color(b.glow) }, uGP: { value: new THREE.Vector4(b.texScale, b.glowK, b.rough, 0) } };
    this.ground = patch(new THREE.MeshStandardMaterial({ roughness: b.rough, metalness: b.metal, emissive: 0xffffff }), 'ground', u, groundFrag); this.disposables.push(this.ground);
    this.placeProps(R); this.mapGround();
    for (const c of this.chambers) { const g = this.island(c); const m = new THREE.Mesh(g, this.ground); m.receiveShadow = true; this.group.add(m); this.disposables.push(g); }
    for (let i = 0; i < nCh - 1; i++) this.mkBridge(this.chambers[i], this.chambers[i + 1], R);
    // abyss
    const kind = { lava: 0, mist: 1, bog: 1, ice: 2, cloud: 3 }[b.abyss]; const mid = this.chambers[nCh >> 1].c;
    const am = new THREE.ShaderMaterial({ vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: abyssFrag, uniforms: { uTime: G.uTime, uHero: G.uHero, uNoise: G.uNoise, uD: { value: new THREE.Color(b.deep) }, uH: { value: new THREE.Color(b.hot) }, uF: { value: new THREE.Color(b.fog) }, uKind: { value: kind } } });
    const pg = new THREE.PlaneGeometry(240, 240); pg.rotateX(-Math.PI / 2); const ab = new THREE.Mesh(pg, am); ab.position.set(mid.x, -13, mid.z); this.group.add(ab); this.disposables.push(pg, am);
    for (const e of this.emitters) this.lights.add(e);
  }
  private island(c: Chamber) {
    const S = 0.5, n = Math.ceil((c.r + 3.5) / S), ox = c.c.x - n * S, oz = c.c.z - n * S, N = 2 * n + 1; const f = new Float32Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) f[j * N + i] = this.chamberSdf(c, ox + i * S, oz + j * S);
    const pos: number[] = [], e: number[] = [], idx: number[] = [], key = new Map<number, number>(); const seg: [number, number][] = [];
    const ao = (x: number, z: number) => { let a = 1; for (const k of c.col) { const d = Math.hypot(x - k.x, z - k.z); a *= 1 - 0.62 * Math.exp(-(((d / (k.r + 0.35)) ** 2) * 1.1)); } return a; };
    const vert = (k: number, x: number, z: number, d: number) => { let v = key.get(k); if (v === undefined) { v = pos.length / 3; const lip = smooth(-0.8, 0, d); pos.push(x, noise2(x * 0.7, z * 0.7) * 0.035 - lip * 0.10 + (d < 0 ? 0 : 0), z); e.push(d, ao(x, z)); key.set(k, v); } return v; };
    for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) {
      const cs = [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]; const poly: number[] = []; let out = -1, inn = -1;
      for (let k = 0; k < 4; k++) {
        const [ai, aj] = cs[k], [bi, bj] = cs[(k + 1) % 4], fa = f[aj * N + ai], fb = f[bj * N + bi]; if (fa < 0) poly.push(vert((aj * N + ai) * 3, ox + ai * S, oz + aj * S, fa));
        if (fa < 0 !== fb < 0) { const t = fa / (fa - fb), hz = aj === bj, lo = hz ? aj * N + Math.min(ai, bi) : Math.min(aj, bj) * N + ai; const v = vert(lo * 3 + (hz ? 1 : 2), ox + lerp(ai, bi, t) * S, oz + lerp(aj, bj, t) * S, 0); poly.push(v); if (fa < 0) out = v; else inn = v; }
      }
      for (let k = 1; k < poly.length - 1; k++) idx.push(poly[0], poly[k], poly[k + 1]); if (out >= 0 && inn >= 0) seg.push([out, inn]);
    }
    // cliff skirt tapering to a hanging root of rock
    const prof: [number, number][] = [[0, 0], [-0.28, -0.12], [-0.9, 0.10], [-1.9, -0.05], [-3.4, 0.9], [-5.6, 2.1], [-9, 4.2]]; const col = new Map<number, number>();
    const column = (v: number) => { let s = col.get(v); if (s !== undefined) return s; s = pos.length / 3; col.set(v, s); const x = pos[v * 3], y = pos[v * 3 + 1], z = pos[v * 3 + 2], h = 0.25; let gx = this.chamberSdf(c, x + h, z) - this.chamberSdf(c, x - h, z), gz = this.chamberSdf(c, x, z + h) - this.chamberSdf(c, x, z - h); const l = Math.hypot(gx, gz) || 1; gx /= l; gz /= l; const L = 1 + 0.45 * noise2(x * 0.5 + 40, z * 0.5);
      prof.forEach(([dy, ins], k) => { const w = k ? noise2(x * 1.1 + k * 7, z * 1.1 - dy) * (0.16 + k * 0.10) : 0; pos.push(x - gx * (ins + w), y + dy * (k > 3 ? L : 1), z - gz * (ins + w)); e.push(0.4 + k, 1 - k * 0.07); }); return s; };
    for (const [p, q] of seg) { const a = column(p), b = column(q); for (let k = 0; k < prof.length - 1; k++) idx.push(b + k, a + k, a + k + 1, b + k, a + k + 1, b + k + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aE', new THREE.Float32BufferAttribute(e, 2)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
  }
  private mkBridge(A: Chamber, B: Chamber, R: () => number) {
    const dir = B.c.clone().sub(A.c); const L = dir.length(); dir.divideScalar(L); let t0 = 0, t1 = L; while (t0 < L && this.chamberSdf(A, A.c.x + dir.x * t0, A.c.z + dir.z * t0) < -0.5) t0 += 0.1; while (t1 > 0 && this.chamberSdf(B, A.c.x + dir.x * t1, A.c.z + dir.z * t1) < -0.5) t1 -= 0.1;
    const a = A.c.clone().addScaledVector(dir, t0), b = A.c.clone().addScaledVector(dir, t1), len = a.distanceTo(b), rows = Math.ceil(len / 0.78), nrm = new V3(-dir.z, 0, dir.x), yaw = Math.atan2(dir.x, dir.z);
    const g = slab(); const slabs: Bridge['slabs'] = []; for (let i = 0; i < rows; i++) for (let k = -1; k <= 1; k++) { if (Math.abs(k) === 1 && R() < 0.10) continue; const p = a.clone().addScaledVector(dir, (i + 0.5) * (len / rows)).addScaledVector(nrm, k * 0.94 + (R() - 0.5) * 0.08); p.y = -0.10 + (R() - 0.5) * 0.06 - 0.0 * Math.abs(k); slabs.push({ m: p, r: yaw + (R() - 0.5) * 0.12, d: i / rows + R() * 0.12, s: new V3(0.92 + R() * 0.06, 0.8 + R() * 0.7, (len / rows) * 1.2) }); }
    const mesh = new THREE.InstancedMesh(g, this.ground, slabs.length); mesh.receiveShadow = mesh.castShadow = true; mesh.frustumCulled = false; mesh.visible = false; this.group.add(mesh); this.disposables.push(g, mesh); this.bridges.push({ a, b, open: false, k: 0, mesh, slabs, dir, len });
  }
  openBridge(i: number) { const b = this.bridges[i]; if (b && !b.open) { b.open = true; b.mesh.visible = true; } }
  update(dt: number, t: number) {
    for (const b of this.bridges) if (b.open && b.k < 1.3) { b.k += dt * 0.72; b.slabs.forEach((s, i) => { const k = clamp((b.k - s.d * 0.62) / 0.42), e = 1 - (1 - k) ** 3, o = 1 + 0.12 * Math.sin(k * Math.PI); vv.copy(s.m); vv.y += (e * o - 1) * 9; qq.setFromEuler(ee.set((1 - e) * 2.2, s.r + (1 - e) * 3, (1 - e) * 1.6)); mesh4(b.mesh, i, vv, qq, s.s); }); b.mesh.instanceMatrix.needsUpdate = true; }
    for (const f of this.floaters) { f.d.forEach((d, i) => { vv.copy(d.p); vv.y += Math.sin(t * d.v + d.r.x * 9) * 0.35; qq.setFromEuler(ee.set(d.r.x + Math.sin(t * d.v * 0.6) * 0.05, d.r.y + t * 0.02, d.r.z)); mesh4(f.o, i, vv, qq, ss.setScalar(d.s)); }); f.o.instanceMatrix.needsUpdate = true; }
  }
  private placeProps(R: () => number) {
    this.scenery = [];
    const b = this.b, out: Record<string, { p: Vec3; y: number; s: number; sy?: number }[]> = {}; const put = (n: string, p: Vec3, y: number, s: number, sy?: number) => (out[n] ??= []).push({ p, y, s, sy });
    const RAD: Record<string, number> = { pillar: 0.55, pillarB: 0.7, statue: 0.6, ruinwall: 0.9, spire: 0.65, impaler: 0.55, ribcage: 1.2, crystal: 0.6, deadtree: 0.4, obelisk: 0.5, fleshpod: 0.6, skullpile: 0.65, tomb: 0.8, rubble: 0.0, candles: 0.0, rockA: 0.75, rockB: 0.6, goldpile: 0.8, chest: 0.45, brazier: 0.4, gate: 0 };
    const nCh = this.chambers.length;
    this.chambers.forEach((c, ci) => {
      const prev = this.chambers[ci - 1], next = this.chambers[ci + 1]; const lanes = [prev, next].filter(Boolean).map((o) => Math.atan2(o.c.z - c.c.z, o.c.x - c.c.x)); const nearLane = (a: number, w: number) => lanes.some((l) => Math.abs(((a - l + Math.PI * 3) % TAU) - Math.PI) < w);
      const edge = (a: number, inset: number) => { let r = 0; const x = Math.cos(a), z = Math.sin(a); while (r < c.r + 6 && this.chamberSdf(c, c.c.x + x * r, c.c.z + z * r) < -inset) r += 0.12; return c.c.clone().add(new V3(x * r, 0, z * r)); };
      const add = (n: string, p: Vec3, y: number, s: number) => { const r = RAD[n] * s; if (r > 0) { for (const b of this.bridges) for (const e of [b.a, b.b]) if (Math.hypot(e.x - p.x, e.z - p.z) < r + 1.9) return false; if (c.col.some((k) => Math.hypot(k.x - p.x, k.z - p.z) < k.r + r + 0.15)) return false; c.col.push({ x: p.x, z: p.z, r }); } put(n, p, y, s); return true; };
      const face = (p: Vec3) => Math.atan2(c.c.x - p.x, c.c.z - p.z);
      // light sources first, evenly around the rim
      const nl = c.boss ? 6 : 3; for (let i = 0; i < nl; i++) { let a = (i / nl) * TAU + 0.5 + R() * 0.7; if (nearLane(a, 0.42)) a += 0.6; const p = edge(a, c.boss ? 1.0 : 0.9); const s = b.light === 'crystal' ? 0.75 + R() * 0.4 : b.light === 'fleshpod' ? 0.9 : 1.05; if (add(b.light, p, R() * TAU, s)) { const hy = b.light === 'brazier' ? 1.55 : 1.2; this.emitters.push({ pos: new V3(p.x + (c.c.x - p.x) * 0.06, hy + 0.35, p.z + (c.c.z - p.z) * 0.06), color: new THREE.Color(b.fire), power: 19, range: 9.5, flicker: b.light === 'brazier' ? 0.13 : 0.03 }); if (b.light === 'brazier') this.fires.push({ p: new V3(p.x, 1.14 * s, p.z), s, kind: 'fire' }); } }
      const nTall = c.boss ? 9 : 6; for (let i = 0; i < nTall; i++) { const a = R() * TAU; if (nearLane(a, 0.36)) continue; const p = edge(a, 0.25 + R() * 0.7); const back = p.clone().sub(c.c).dot(UP) > -1.5; const n = back ? b.tall[Math.floor(R() * b.tall.length)] : b.low[Math.floor(R() * b.low.length)]; add(n, p, n === 'ruinwall' || n === 'statue' ? face(p) : R() * TAU, 0.85 + R() * 0.35); }
      for (let i = 0; i < 9; i++) { const a = R() * TAU; if (nearLane(a, 0.30)) continue; const p = edge(a, 0.1 + R() * 1.2); add(b.low[Math.floor(R() * b.low.length)], p, R() * TAU, 0.6 + R() * 0.55); }
      if (!c.boss && ci > 0 && R() < 0.7) { const a = R() * TAU, p = c.c.clone().add(new V3(Math.cos(a) * 2.2, 0, Math.sin(a) * 2.2)); add(b.tall[Math.floor(R() * b.tall.length)], p, R() * TAU, 0.85); }
      // hanging rock and spires in the abyss around the island
      for (let i = 0; i < 5; i++) { const a = R() * TAU; if (nearLane(a, 0.45)) continue; const p = c.c.clone().add(new V3(Math.cos(a), 0, Math.sin(a)).multiplyScalar(c.r + 3.5 + R() * 6)); p.y = -3.5 - R() * 6; this.scenery.push({ x: p.x, z: p.z, r: 2.2 }); put(R() < 0.5 ? 'spire' : 'rockB', p, R() * TAU, 1.8 + R() * 2.4, 1.5 + R()); }
    });
    const g = this.portal; put('gate', new V3(g.x, 0, g.z), Math.atan2(-UP.x, -UP.z), 1.0); for (const s of [-1, 1]) this.chambers[nCh - 1].col.push({ x: g.x + RIGHT.x * s * 1.8, z: g.z + RIGHT.z * s * 1.8, r: 0.6 });
    const tint = new THREE.Color(b.stone);
    for (const n in out) { const P = props[n]; if (!P) continue; const L = out[n], im = new THREE.InstancedMesh(P.geo, P.mat, L.length); im.castShadow = im.receiveShadow = true; const keep = n === 'goldpile' || n === 'fleshpod' || n === 'candles' || n === 'chest'; L.forEach((o, i) => { qq.setFromEuler(ee.set(0, o.y, 0)); mesh4(im, i, o.p, qq, ss.set(o.s, o.s * (o.sy ?? 1), o.s)); im.setColorAt(i, cc.copy(keep ? WHITE : tint).multiplyScalar(0.88 + R() * 0.24)); }); im.computeBoundingSphere(); this.group.add(im); this.disposables.push(im); }
    // drifting debris
    const P = props.rockA, D: { p: Vec3; s: number; r: Vec3; v: number }[] = []; for (const c of this.chambers) for (let i = 0; i < 9; i++) { const a = R() * TAU, r = c.r + 1.8 + R() * 5; const p = new V3(c.c.x + Math.cos(a) * r, -1.2 - R() * 3.2, c.c.z + Math.sin(a) * r); if (this.chambers.some((k) => Math.hypot(k.c.x - p.x, k.c.z - p.z) < k.r + 1.2)) continue; D.push({ p, s: 0.16 + R() * 0.5, r: new V3(R() * 6, R() * 6, R() * 6), v: 0.4 + R() * 0.6 }); }
    const im = new THREE.InstancedMesh(P.geo, P.mat, D.length); im.frustumCulled = false; for (let i = 0; i < D.length; i++) im.setColorAt(i, tint); this.group.add(im); this.floaters.push({ o: im, d: D }); this.disposables.push(im);
  }
}
const WHITE = new THREE.Color(1, 1, 1);
function mesh4(im: THREE.InstancedMesh, i: number, p: Vec3, q: THREE.Quaternion, s: Vec3) { im.setMatrixAt(i, m4.compose(p, q, s)); }
function slab() { const g = new THREE.BoxGeometry(1, 0.34, 1, 3, 2, 3); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const ed = Math.max(Math.abs(x), Math.abs(z)) > 0.49 ? 1 : 0; if (y > 0.1 && ed) p.setY(i, y - 0.05); if (y < 0) { p.setX(i, x * (0.86 + 0.1 * noise2(x * 5, z * 5))); p.setZ(i, z * 0.86); p.setY(i, y - 0.12 * (1 - ed)); } } g.computeVertexNormals(); const e = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { e[i * 2] = -1.4; e[i * 2 + 1] = p.getY(i) > 0 ? 1 : 0.75; } g.setAttribute('aE', new THREE.BufferAttribute(e, 2)); return g; }

const tmpC = new V3();
