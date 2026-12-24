import './style.css';
import '@fontsource/grenze-gotisch/latin-600.css';
import '@fontsource/grenze/latin-500.css';
import '@fontsource/grenze/latin-700.css';
import '@fontsource/grenze/latin-800.css';
import { loadAnims, loadBody, loadProps, loadTex, loadWeapons, tex } from './assets';
import { BIOMES } from './biomes';
import { G, V3 } from './core';
import { Fx } from './fx';
import { Game, TUNE } from './game';
import { loadSave, newSave, store, type Cls } from './loot';
import { Sfx } from './audio';
import { UI } from './ui';
import { View } from './view';

const $ = (i: string) => document.getElementById(i)!;
const fail = (m: string) => { $('bootmsg').textContent = m; };
async function boot() {
  const save = loadSave(); let n = 0; const jobs: Promise<unknown>[] = [loadAnims(), loadProps(), loadWeapons(), loadTex('noise', 'noise.png', { repeat: true }), loadTex('fx', 'fx.webp'), loadTex('runes', 'runes.webp'), loadTex('icons', 'icons.webp'), loadBody('cleric'), loadBody('mage'), Promise.race([Promise.all(['800 40px Grenze', '600 40px "Grenze Gotisch"', '500 16px Grenze', '700 16px Grenze'].map((f) => document.fonts.load(f))), new Promise((r) => setTimeout(r, 4000))])];
  jobs.forEach((j) => j.then(() => { n++; $('bootbar').style.transform = `scaleX(${n / jobs.length})`; }, () => {})); await Promise.all(jobs);
  let view: View; try { view = new View($('c') as HTMLCanvasElement); } catch (e) { console.error(e); fail('This browser could not start WebGL 2, which the game needs.'); return; }
  G.uNoise.value = tex.noise; const fx = new Fx(view.scene, view.lights); fx.initGlyphs('Grenze, Georgia, serif'); const sfx = new Sfx(), ui = new UI(); const g = new Game(view, fx, sfx, ui, save ?? newSave('cleric')); ui.bind(g); let has = !!save, ty = Math.PI / 4;
  const pose = () => { const b = BIOMES[0]; g.title = true; g.running = false; g.yaw = ty - 0.3; const land = innerWidth > innerHeight; Object.assign(view, { tYaw: ty, tPitch: 0.17, tZoom: land ? 0.28 : 0.26, tLift: land ? 1.05 : 0.5, snap: true }); g.hero.loop(g.cls === 'cleric' ? 'idleC' : 'idle2h'); view.hero.color.set(b.heroL); view.side = land ? -1.25 : 0; };
  const titleScene = async () => { await Promise.all([g.w.preload(BIOMES[0])]); g.title = true; g.build(BIOMES[0], [], 0, 7); g.p.copy(g.w.chambers[0].c); g.w.resolve(g.p, 0.8); let best = -9; for (let i = 0; i < 24; i++) { const y = (i / 24) * Math.PI * 2; let d = 9; for (const k of [...g.w.chambers[0].col, ...g.w.scenery]) for (let q = 1; q < 9; q++) d = Math.min(d, Math.hypot(g.p.x + Math.sin(y) * q - k.x, g.p.z + Math.cos(y) * q - k.z) - k.r); if (d > best) { best = d; ty = y; } } pose(); }; g.makeHero(); await titleScene();
  ui.onPick = (c: Cls) => { if (g.s.cls !== c || !g.hero) { const keep = g.s; g.s = { ...newSave(c) }; g.makeHero(c); if (has) pending = keep; pose(); g.hero.play('cheer', 1.2); ui.skillBar(); fx.wave(g.p, 2.5, c === 'cleric' ? [3, 2, 0.6] : [0.5, 1.5, 3.5], 0.5); fx.burst(new V3(g.p.x, 0.4, g.p.z), 40, 3, { c: c === 'cleric' ? [3, 2, 0.6] : [0.5, 1.5, 3.5], s: 0.07, s1: 0.01, life: 1.2, f: 10, g: -1 }, 0.7, 0.7); sfx.play('holy'); } }; let pending = save;
  ui.onStart = (c, cont) => { sfx.start(); if (cont && pending) { g.s = pending; } else { g.s = newSave(c); store(g.s); } pending = g.s; g.makeHero(g.s.cls); ui.skillBar(); has = true; void g.enter(g.s.floor).catch((e) => console.error(e)); };
  ui.toTitle = () => { const k = g.s; g.gen++; void titleScene().then(() => { pending = k; ui.title(true); }); }; ui.title(has); $('boot').classList.add('off'); addEventListener('resize', () => { if (g.title) pose(); });
  let last = performance.now(), hid = false; document.addEventListener('visibilitychange', () => { hid = document.hidden; if (hid) { g.save(); if (g.running && !ui.paused) ui.openMenu(); void sfx.c?.suspend(); } else { last = performance.now(); void sfx.c?.resume(); } });
  $('c').addEventListener('webglcontextlost', (e) => { e.preventDefault(); g.save(); $('boot').classList.remove('off'); fail('Graphics were reset by the device. Reloading.'); setTimeout(() => location.reload(), 900); });
  const loop = (now: number) => { requestAnimationFrame(loop); if (hid || (window as any).__manual) return; const ms = Math.max(0, now - last); last = now; const dt = Math.min(ms / 1000, 0.1); if (!ui.paused && !g.busyLoad) { fx.res.set(view.cssW, view.cssH); view.budget(ms, dt); g.tick(dt); view.render(dt); } ui.frame(); }; requestAnimationFrame(loop);
  (window as any).__game = g; (window as any).__tune = TUNE; (window as any).__ui = ui; (window as any).__ready = true;
}
boot().catch((e) => { console.error(e); fail('Something did not load. Check your connection and reload.'); });
