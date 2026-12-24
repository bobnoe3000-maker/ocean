import * as THREE from 'three';
import { G, Lights, Post, V3, clamp, damp, smooth, type Vec3 } from './core';
import type { Biome } from './biomes';
/** renderer, camera rig, shadowed key light, environment, resolution control */
export class View {
  r: THREE.WebGLRenderer; scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(30, 1, 1, 90); post: Post; lights: Lights; key = new THREE.DirectionalLight(0xffffff, 2); hemi = new THREE.HemisphereLight(0xffffff, 0x222222, 1); hero = new THREE.PointLight(0xffe0c0, 17, 9, 1.5); pm: THREE.PMREMGenerator;
  focus = new V3(); look = new V3(); shake = 0; trauma = 0; zoom = 1; dist = 26; yaw = Math.PI / 4; pitch = 0.86; tYaw = this.yaw; tPitch = this.pitch; tZoom = 1; lift = 0.8; tLift = 0.8; side = 0; snap = true; scale = 1; dpr = 1; cssW = 1; cssH = 1; ft = 16; settle = 0; env: THREE.WebGLRenderTarget | null = null; low = false; kick = new V3();
  constructor(canvas: HTMLCanvasElement) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false, stencil: false }); this.r.toneMapping = THREE.NoToneMapping; this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.info.autoReset = false;
    const touch = matchMedia('(pointer:coarse)').matches; this.post = new Post(this.r, touch ? 2 : 4); this.lights = new Lights(this.scene, touch ? 4 : 6);
    this.key.castShadow = true; this.key.shadow.mapSize.setScalar(touch ? 1024 : 2048); const c = this.key.shadow.camera; c.left = c.bottom = -13; c.right = c.top = 13; c.near = 2; c.far = 48; this.key.shadow.bias = -0.0006; this.key.shadow.normalBias = 0.035; this.key.shadow.radius = 2.2;
    this.scene.add(this.key, this.key.target, this.hemi, this.hero); this.pm = new THREE.PMREMGenerator(this.r); this.scene.background = new THREE.Color(0); this.resize(); addEventListener('resize', () => this.resize()); addEventListener('orientationchange', () => setTimeout(() => this.resize(), 250));
  }
  resize() { this.cssW = innerWidth; this.cssH = innerHeight; const touch = matchMedia('(pointer:coarse)').matches; this.dpr = Math.min(devicePixelRatio || 1, touch ? 2 : 1.75); this.apply(); this.cam.aspect = this.cssW / this.cssH; }
  apply() { const s = this.dpr * this.scale; this.r.setPixelRatio(s); this.r.setSize(this.cssW, this.cssH, false); this.post.size(Math.floor(this.cssW * s), Math.floor(this.cssH * s)); }
  /** keep the frame time near budget by trading resolution */
  budget(ms: number, dt: number) { this.ft = damp(this.ft, Math.min(ms, 80), 1.5, dt); this.settle -= dt; if (this.settle > 0 || this.low) return; if (this.ft > 21 && this.scale > 0.5) { this.scale = Math.max(0.5, this.scale - 0.1); this.settle = 1.6; this.apply(); } else if (this.ft < 14.5 && this.scale < 1) { this.scale = Math.min(1, this.scale + 0.05); this.settle = 5; this.apply(); } }
  biome(b: Biome) {
    this.key.color.set(b.key); this.key.intensity = b.keyI; this.hemi.color.set(b.sky); this.hemi.groundColor.set(b.ground); this.hemi.intensity = b.hemiI; this.hero.color.set(b.heroL); (this.scene.background as THREE.Color).set(b.fog); const u = this.post.u; u.lift.value.setRGB(...b.lift); u.gain.value.setRGB(...b.gain); u.expo.value = b.expo;
    const s = new THREE.Scene(); const g = new THREE.SphereGeometry(10, 24, 16); const m = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: new THREE.Color(b.sky) }, b: { value: new THREE.Color(b.ground) }, h: { value: new THREE.Color(b.hot) }, k: { value: new THREE.Color(b.key) } }, vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 p; uniform vec3 a,b,h,k; void main(){ vec3 c=mix(b*.5,a*.75,smoothstep(-.2,.7,p.y)); c+=h*1.1*exp(-pow((p.y+.35)*4.,2.)); c+=k*7.*pow(max(dot(p,normalize(vec3(-.5,.75,.35))),0.),40.); c+=h*3.*pow(max(dot(p,normalize(vec3(.8,.15,-.5))),0.),24.); gl_FragColor=vec4(c,1.); }' });
    s.add(new THREE.Mesh(g, m)); this.env?.dispose(); this.env = this.pm.fromScene(s, 0.02); this.scene.environment = this.env.texture; this.scene.environmentIntensity = 0.75; g.dispose(); m.dispose();
  }
  addShake(a: number) { this.trauma = Math.min(1, this.trauma + a); }
  update(dt: number, t: number, hero: Vec3, lead: Vec3) {
    const portrait = this.cssH > this.cssW; const fit = portrait ? 28.5 : 20.5; this.dist = this.snap ? fit : damp(this.dist, fit, 3, dt);
    const k = this.snap ? 1 : 1 - Math.exp(-dt * 6); this.focus.lerp(tmp.copy(hero).add(lead), k); this.yaw = this.snap ? this.tYaw : damp(this.yaw, this.tYaw, 2.2, dt); this.pitch = this.snap ? this.tPitch : damp(this.pitch, this.tPitch, 2.2, dt); this.zoom = this.snap ? this.tZoom : damp(this.zoom, this.tZoom, 2.4, dt); this.lift = this.snap ? this.tLift : damp(this.lift, this.tLift, 2.2, dt); this.snap = false;
    const d = this.dist * this.zoom, cp = Math.cos(this.pitch); this.look.copy(this.focus); this.look.y += this.lift; if (this.side) { this.look.x += Math.cos(this.yaw) * this.side; this.look.z -= Math.sin(this.yaw) * this.side; } this.cam.position.set(this.look.x + Math.sin(this.yaw) * cp * d, this.look.y + Math.sin(this.pitch) * d, this.look.z + Math.cos(this.yaw) * cp * d);
    this.trauma = Math.max(0, this.trauma - dt * 1.7); const s = this.trauma * this.trauma * 0.55; this.kick.multiplyScalar(Math.exp(-dt * 11)); this.cam.position.x += Math.sin(t * 61) * s + this.kick.x; this.cam.position.y += Math.sin(t * 73 + 1) * s; this.cam.position.z += Math.sin(t * 67 + 2) * s + this.kick.z;
    this.cam.fov = portrait ? 31 : 29; this.cam.updateProjectionMatrix(); this.cam.lookAt(this.look.x + Math.sin(t * 57) * s * 0.5, this.look.y, this.look.z); this.cam.updateMatrixWorld();
    G.uVDir.value.set(0, 0, -1).applyQuaternion(this.cam.quaternion); G.uHero.value.copy(hero); G.uTime.value = t; this.hero.position.set(hero.x + 1.5, 2.9, hero.z + 1.5);
    const sx = Math.round(this.focus.x * 2) / 2, sz = Math.round(this.focus.z * 2) / 2; this.key.target.position.set(sx, 0, sz); this.key.position.set(sx - 9, 23, sz + 12);
  }
  shockAt(p: Vec3, amp = 0.045) { amp *= 0.5; tmp.copy(p).project(this.cam); this.post.u.shock.value.set(tmp.x * 0.5 + 0.5, tmp.y * 0.5 + 0.5, 0.01, amp); }
  render(dt: number) { const s = this.post.u.shock.value; if (s.w > 0) { s.z += dt * 1.25; s.w = Math.max(0, s.w - dt * 0.075); } this.r.info.reset(); this.post.render(this.scene, this.cam); }
}
const tmp = new V3(); export { smooth, clamp };
