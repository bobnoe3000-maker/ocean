import * as THREE from 'three';

export const V3 = THREE.Vector3;
export type Vec3 = THREE.Vector3;
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const damp = (a: number, b: number, k: number, dt: number) => lerp(a, b, 1 - Math.exp(-k * dt));
export const smooth = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const rand = (a = 1, b?: number) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a));
export const pick = <T,>(a: readonly T[]): T => a[Math.floor(Math.random() * a.length)];
export const TAU = Math.PI * 2;
export const angDiff = (a: number, b: number) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
export function rng(seed: number) { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** cheap smooth value noise, about -1..1 */
export function noise2(x: number, y: number) {
  const h = (i: number, j: number) => { let n = Math.imul(i, 374761393) + Math.imul(j, 668265263); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 2147483648 - 1; };
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  return lerp(lerp(h(i, j), h(i + 1, j), a), lerp(h(i, j + 1), h(i + 1, j + 1), a), b);
}

/** uniforms shared by every lit material */
export const G = {
  uTime: { value: 0 }, uHero: { value: new V3() }, uFogC: { value: new THREE.Color() }, uFogP: { value: new THREE.Vector4(0.2, 16, 34, -0.6) },
  uRimC: { value: new THREE.Color() }, uEmis: { value: new THREE.Color() }, uVDir: { value: new V3() }, uNoise: { value: null as THREE.Texture | null },
};
const HEAD = /* glsl */`
varying vec3 vWP; varying vec3 vOP;
uniform float uTime; uniform vec3 uHero,uFogC,uRimC,uEmis,uVDir; uniform vec4 uFogP; uniform sampler2D uNoise;
vec3 applyFog(vec3 c){
  float h=1.-exp(-max(0.,uFogP.w-vWP.y)*uFogP.x);
  float d=smoothstep(uFogP.y,uFogP.z,length(vWP.xz-uHero.xz));
  return mix(c,uFogC,clamp(max(h,d*.92),0.,1.));
}
float dith(vec2 p){ return fract(52.9829189*fract(dot(floor(p),vec2(.06711056,.00583715)))); }
`;
export type Uni = Record<string, THREE.IUniform>;
/** add world position, fog, rim light and per-kind extras to a standard material */
export function patch(m: THREE.MeshStandardMaterial, kind: 'char' | 'prop' | 'ground', u: Uni = {}, extra?: { vert?: string; frag?: string; map?: string; normal?: string; emis?: string; rough?: string }) {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, G, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP; varying vec3 vOP;\n${extra?.vert ?? ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
vec4 wp_=vec4(transformed,1.);
#ifdef USE_INSTANCING
wp_=instanceMatrix*wp_;
#endif
vWP=(modelMatrix*wp_).xyz; vOP=position;
${kind === 'ground' ? 'vE=aE; vGN=normalize(mat3(modelMatrix)*normal);' : ''}`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}\n${extra?.frag ?? ''}\n${kind === 'char' ? 'uniform vec3 uFlash; uniform float uFlashA,uDis,uRimK; uniform vec3 uTint,uDisC,uAura;' : ''}`);
    if (kind === 'char') {
      f = f.replace('#include <map_fragment>', `
float nD=texture2D(uNoise,vOP.xy*.9+vOP.z*.7).r*.6+texture2D(uNoise,vOP.zy*2.3).b*.4;
if(uDis>0.&&nD<uDis*1.05) discard;
#include <map_fragment>
diffuseColor.rgb*=uTint;`)
        .replace('#include <opaque_fragment>', `
vec3 vd=normalize(vViewPosition); float fr=pow(1.-saturate(dot(normal,vd)),2.6);
vec3 upv=(viewMatrix*vec4(0.,1.,0.,0.)).xyz; float upf=.30+.70*saturate(dot(normal,upv)*.7+.4);
outgoingLight+=diffuseColor.rgb*vec3(.46,.42,.39)*(.30+.70*saturate(dot(normal,vd)));
outgoingLight+=uRimC*fr*upf*uRimK+uAura*(fr*1.6+.05);
outgoingLight=mix(outgoingLight,uFlash,uFlashA*(.55+.45*fr));
if(uDis>0.) outgoingLight+=uDisC*smoothstep(.16,.0,nD-uDis*1.05)*5.;
outgoingLight=applyFog(outgoingLight);
#include <opaque_fragment>`);
    } else if (kind === 'prop') {
      f = f.replace('#include <map_fragment>', `
vec3 toH=vWP-uHero-vec3(0.,.9,0.); float al=-dot(toH,uVDir); float pd=length(toH+uVDir*al);
if(al>.7&&vWP.y>.9){ float a=smoothstep(1.1,2.5,pd); if(a<dith(gl_FragCoord.xy)*.86+.02) discard; }
#include <map_fragment>`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
float eL=max(totalEmissiveRadiance.r,max(totalEmissiveRadiance.g,totalEmissiveRadiance.b));
totalEmissiveRadiance=uEmis*eL*(2.1+.5*sin(uTime*3.+vWP.x*2.+vWP.z));`)
        .replace('#include <opaque_fragment>', `
vec3 vd=normalize(vViewPosition); float fr=pow(1.-saturate(dot(normal,vd)),3.); outgoingLight+=uRimC*fr*.35;
outgoingLight=applyFog(outgoingLight);
#include <opaque_fragment>`);
    } else {
      f = f.replace('#include <map_fragment>', extra!.map!).replace('#include <normal_fragment_maps>', extra!.normal!).replace('#include <roughnessmap_fragment>', extra!.rough!).replace('#include <emissivemap_fragment>', extra!.emis!)
        .replace('#include <opaque_fragment>', 'outgoingLight=applyFog(outgoingLight);\n#include <opaque_fragment>');
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'sb-' + kind;
  return m;
}

// ---------------------------------------------------------------- post
const FSV = /* glsl */`varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
const fsGeo = new THREE.BufferGeometry(); fsGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const pass = (frag: string, u: Uni, blending: THREE.Blending = THREE.NoBlending) => new THREE.ShaderMaterial({ vertexShader: FSV, fragmentShader: frag, uniforms: u, depthTest: false, depthWrite: false, blending, toneMapped: false });

export class Post {
  rt: THREE.WebGLRenderTarget; mips: THREE.WebGLRenderTarget[] = []; w = 1; h = 1;
  scene = new THREE.Scene(); cam = new THREE.Camera(); quad = new THREE.Mesh(fsGeo);
  down = pass(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float first;
vec3 s(vec2 o){ vec3 c=min(texture2D(t,vUv+o*px).rgb,vec3(24.)); if(first>.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.75,1.9,l); } return c; }
void main(){ gl_FragColor=vec4((s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.25,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
  up = pass(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float k;
void main(){ vec3 c=texture2D(t,vUv).rgb*4.; c+=(texture2D(t,vUv+vec2(px.x,0.)).rgb+texture2D(t,vUv-vec2(px.x,0.)).rgb+texture2D(t,vUv+vec2(0.,px.y)).rgb+texture2D(t,vUv-vec2(0.,px.y)).rgb)*2.;
c+=texture2D(t,vUv+px).rgb+texture2D(t,vUv-px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv+vec2(-px.x,px.y)).rgb; gl_FragColor=vec4(c/16.*k,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } }, THREE.AdditiveBlending);
  u = { t: { value: null as any }, b: { value: null as any }, bloom: { value: 0.55 }, expo: { value: 1.1 }, vig: { value: 0.5 }, hurt: { value: 0 }, time: G.uTime, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, asp: { value: 1 }, shock: { value: new THREE.Vector4(0, 0, 0, 0) }, fade: { value: 1 }, ca: { value: 0 }, sat: { value: 1.08 } };
  comp = pass(/* glsl */`varying vec2 vUv; uniform sampler2D t,b; uniform float bloom,expo,vig,hurt,time,asp,fade,ca,sat; uniform vec3 lift,gain; uniform vec4 shock;
vec3 tm(vec3 x){ x*=.72; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 uv=vUv; vec2 q=(uv-shock.xy)*vec2(asp,1.); float r=length(q); if(shock.w>0.) uv-=q/max(r,.001)/vec2(asp,1.)*exp(-pow((r-shock.z)*19.,2.))*shock.w*smoothstep(.02,.16,r);
vec2 c=uv-.5; vec3 col; if(ca>.001){ col=vec3(texture2D(t,uv-c*ca).r,texture2D(t,uv).g,texture2D(t,uv+c*ca).b);} else col=texture2D(t,uv).rgb;
col+=texture2D(b,uv).rgb*bloom; col*=expo;
float v=dot(c*vec2(.9,1.),c); col*=1.-vig*smoothstep(.08,.62,v*1.9);
col=tm(col); float l=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(l),col,sat); col=pow(max(col,0.),vec3(1./2.2));
col=col*gain+lift*(1.-col); col=mix(col,vec3(.55,.02,.03),hurt*smoothstep(.10,.42,v)*.8);
col+=(fract(sin(dot(gl_FragCoord.xy+time,vec2(12.9898,78.233)))*43758.5)-.5)*.014; gl_FragColor=vec4(col*fade,1.); }`, this.u);
  constructor(public r: THREE.WebGLRenderer, public samples: number) {
    this.quad.frustumCulled = false; this.scene.add(this.quad); this.rt = this.mk(2, 2, samples, true);
    for (let i = 0; i < 5; i++) this.mips.push(this.mk(2, 2, 0, false));
  }
  mk(w: number, h: number, samples: number, depth: boolean) { return new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples, depthBuffer: depth, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }); }
  size(w: number, h: number) { this.w = w; this.h = h; this.rt.setSize(w, h); let a = w, b = h; for (const m of this.mips) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); m.setSize(a, b); } this.u.asp.value = w / h; }
  blit(m: THREE.ShaderMaterial, t: THREE.WebGLRenderTarget | null) { this.quad.material = m; this.r.setRenderTarget(t); this.r.render(this.scene, this.cam); }
  render(scene: THREE.Scene, cam: THREE.Camera) {
    const r = this.r; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); r.autoClear = false;
    let src = this.rt;
    this.mips.forEach((m, i) => { this.down.uniforms.t.value = src.texture; this.down.uniforms.px.value.set(0.5 / src.width * 1.6, 0.5 / src.height * 1.6); this.down.uniforms.first.value = i ? 0 : 1; this.blit(this.down, m); src = m; });
    for (let i = this.mips.length - 1; i > 0; i--) { const s = this.mips[i]; this.up.uniforms.t.value = s.texture; this.up.uniforms.px.value.set(1 / s.width, 1 / s.height); this.up.uniforms.k.value = 0.95; this.blit(this.up, this.mips[i - 1]); }
    this.u.t.value = this.rt.texture; this.u.b.value = this.mips[0].texture; this.blit(this.comp, null); r.autoClear = true;
  }
}

// ---------------------------------------------------------------- point-light pool
export interface Emitter { pos: Vec3; color: THREE.Color; power: number; range: number; flicker?: number; life?: number; max?: number; dead?: boolean }
export class Lights {
  list: Emitter[] = []; pool: { l: THREE.PointLight; e: Emitter | null; k: number }[] = [];
  constructor(scene: THREE.Scene, n: number) { for (let i = 0; i < n; i++) { const l = new THREE.PointLight(0xffffff, 0, 8, 1.6); scene.add(l); this.pool.push({ l, e: null, k: 0 }); } }
  add(e: Emitter) { this.list.push(e); return e; }
  flash(pos: Vec3, color: THREE.Color, power: number, range: number, life: number) { this.add({ pos: pos.clone(), color, power, range, life, max: life }); }
  clear() { this.list.length = 0; this.pool.forEach((p) => { p.e = null; p.k = 0; p.l.intensity = 0; }); }
  update(dt: number, focus: Vec3, t: number) {
    for (let i = this.list.length - 1; i >= 0; i--) { const e = this.list[i]; if (e.life !== undefined) { e.life -= dt; if (e.life <= 0) e.dead = true; } if (e.dead) this.list.splice(i, 1); }
    const want = this.list.map((e) => ({ e, s: e.power * (e.life !== undefined ? 2.2 : 1) / (6 + e.pos.distanceToSquared(focus)) })).sort((a, b) => b.s - a.s).slice(0, this.pool.length).map((x) => x.e);
    for (const p of this.pool) if (p.e && !want.includes(p.e)) { p.k -= dt * 6; if (p.k <= 0 || p.e.dead) p.e = null; }
    for (const e of want) if (!this.pool.some((p) => p.e === e)) { const f = this.pool.find((p) => !p.e); if (f) { f.e = e; f.k = e.life !== undefined ? 1 : 0; } }
    for (const p of this.pool) {
      if (!p.e) { p.l.intensity = 0; continue; }
      const e = p.e; if (want.includes(e)) p.k = Math.min(1, p.k + dt * 5);
      const fl = e.flicker ? 1 + e.flicker * (Math.sin(t * 11 + e.pos.x * 7) * 0.5 + Math.sin(t * 23.7 + e.pos.z * 5) * 0.5) : 1;
      p.l.position.copy(e.pos); p.l.color.copy(e.color); p.l.distance = e.range; p.l.intensity = e.power * p.k * fl * (e.life !== undefined ? (e.life / e.max!) ** 1.3 : 1);
    }
  }
}
