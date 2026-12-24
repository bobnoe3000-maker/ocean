import { rand } from './core';
/** everything you hear is synthesised here, no files */
export class Sfx {
  c: AudioContext | null = null; out!: GainNode; mus!: GainNode; noise!: AudioBuffer; rev!: ConvolverNode; on = true; last: Record<string, number> = {}; root = 41; tense = 0; next = 0; step = 0; pads: { o: OscillatorNode; g: GainNode }[] = []; lp!: BiquadFilterNode;
  start() {
    if (this.c) { if (this.c.state === 'suspended') void this.c.resume(); return; } const A = window.AudioContext ?? (window as any).webkitAudioContext; if (!A) return; try { const c = (this.c = new A()); const cp = c.createDynamicsCompressor(); cp.threshold.value = -16; cp.ratio.value = 5; cp.connect(c.destination); this.out = c.createGain(); this.out.gain.value = this.on ? 0.8 : 0; this.out.connect(cp); this.mus = c.createGain(); this.mus.gain.value = 0.34; this.mus.connect(this.out);
      this.noise = c.createBuffer(1, c.sampleRate, c.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const ir = c.createBuffer(2, c.sampleRate * 2.6, c.sampleRate); for (let k = 0; k < 2; k++) { const e = ir.getChannelData(k); for (let i = 0; i < e.length; i++) e[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / e.length, 2.8); } this.rev = c.createConvolver(); this.rev.buffer = ir; const rg = c.createGain(); rg.gain.value = 0.32; this.rev.connect(rg); rg.connect(this.out);
      this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 420; this.lp.connect(this.mus); this.lp.connect(this.rev); for (const [m, v] of [[0, 0.20], [0.06, 0.18], [12.05, 0.09], [7, 0.10], [15, 0.05]]) { const o = c.createOscillator(), g = c.createGain(); o.type = 'sawtooth'; o.frequency.value = this.hz(this.root + m); (o as any).m = m; g.gain.value = v; o.connect(g); g.connect(this.lp); o.start(); this.pads.push({ o, g }); } this.next = c.currentTime + 0.2; } catch { this.c = null; }
  }
  hz(m: number) { return 440 * Math.pow(2, (m - 69) / 12); }
  mute(m: boolean) { this.on = !m; if (this.c) this.out.gain.setTargetAtTime(m ? 0 : 0.8, this.c.currentTime, 0.05); }
  key(root: number) { this.root = root; if (this.c) for (const p of this.pads) p.o.frequency.setTargetAtTime(this.hz(root + (p.o as any).m), this.c.currentTime, 1.5); }
  update() {
    const c = this.c; if (!c || c.state !== 'running') return; this.lp.frequency.setTargetAtTime(330 + this.tense * 560 + 90 * Math.sin(c.currentTime * 0.23), c.currentTime, 0.6); if (this.next < c.currentTime - 1) this.next = c.currentTime;
    while (this.next < c.currentTime + 0.25) { const t = this.next, s = this.step++ % 32, bt = this.tense; const sc = [0, 3, 7, 8, 12, 14, 15, 19];
      if (bt > 0.25) { if (s % 8 === 0 || (bt > 0.6 && s % 8 === 5)) this.drum(t, 62, 0.55 * bt); if (s % 8 === 4) this.drum(t, 96, 0.3 * bt); if (bt > 0.6 && s % 2 === 1) this.n(t, 0.05, 6200, 0.05, 'highpass', this.mus); if (s % 4 === 0 || (bt > 0.7 && s % 4 === 3)) this.t(t, 'sawtooth', this.hz(this.root + [0, 0, 3, -2][s >> 3]), 0.2, 0.10 * bt, 0, this.lp); }
      if (s % 16 === 0 || (s % 8 === 4 && Math.random() < 0.4)) { const m = this.root + 24 + sc[Math.floor(Math.random() * sc.length)]; this.t(t, 'sine', this.hz(m), 2.6, 0.06, 0, this.rev, 0.4); this.t(t, 'triangle', this.hz(m + 12), 1.6, 0.018, 0, this.rev, 0.3); } this.next += 0.17; }
  }
  private drum(t: number, f: number, v: number) { this.t(t, 'sine', f * 2, 0.32, v, -f * 1.35, this.mus); this.n(t, 0.05, 900, v * 0.25, 'lowpass', this.mus); }
  private t(t: number, type: OscillatorType, f: number, d: number, v: number, slide = 0, to?: AudioNode, att = 0.004) { const c = this.c!; const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(18, f + slide), t + d); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + att); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(to ?? this.out); o.start(t); o.stop(t + d + 0.03); return g; }
  private n(t: number, d: number, f: number, v: number, type: BiquadFilterType = 'bandpass', to?: AudioNode, f2?: number, q = 1) { const c = this.c!; const s = c.createBufferSource(); s.buffer = this.noise; s.loop = true; const b = c.createBiquadFilter(); b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + d); const g = c.createGain(); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(b); b.connect(g); g.connect(to ?? this.out); s.start(t, Math.random()); s.stop(t + d + 0.02); return g; }
  play(k: string, v = 1) {
    const c = this.c; if (!c || c.state !== 'running' || !this.on) return; const t = c.currentTime; if (t - (this.last[k] ?? -1) < 0.045) return; this.last[k] = t; const r = rand(0.92, 1.09);
    switch (k) {
      case 'swing': this.n(t, 0.16, 900 * r, 0.22 * v, 'bandpass', undefined, 2600 * r, 1.6); break;
      case 'hit': this.t(t, 'triangle', 170 * r, 0.12, 0.32 * v, -110); this.n(t, 0.09, 1900 * r, 0.24 * v, 'bandpass', undefined, 500); break;
      case 'crit': this.t(t, 'triangle', 150, 0.2, 0.5 * v, -110); this.n(t, 0.14, 2600, 0.34 * v); this.t(t, 'square', 1320 * r, 0.16, 0.05 * v, -300, this.rev); break;
      case 'bolt': this.t(t, 'sine', 620 * r, 0.18, 0.12 * v, 500); this.n(t, 0.16, 1400, 0.10 * v, 'bandpass', undefined, 3000); break;
      case 'fire': this.n(t, 0.35, 480 * r, 0.32 * v, 'lowpass', undefined, 1800); this.t(t, 'sawtooth', 110, 0.2, 0.06 * v, -50); break;
      case 'zap': for (let i = 0; i < 5; i++) this.n(t + i * 0.028 * r, 0.04, 3600 * rand(0.6, 1.4), 0.28 * v, 'bandpass', undefined, undefined, 3); this.t(t, 'sawtooth', 90, 0.25, 0.14 * v, 60, this.rev); break;
      case 'ice': for (let i = 0; i < 6; i++) this.t(t + i * 0.03, 'sine', rand(1800, 4600), 0.35, 0.05 * v, 0, this.rev); this.n(t, 0.3, 5200, 0.16 * v, 'highpass'); break;
      case 'boom': this.t(t, 'sine', 120, 0.7, 0.75 * v, -90); this.n(t, 0.55, 900, 0.5 * v, 'lowpass', undefined, 120); this.n(t, 0.5, 400, 0.2 * v, 'lowpass', this.rev); break;
      case 'holy': for (const m of [0, 4, 7, 12]) this.t(t + m * 0.01, 'sine', 523 * Math.pow(2, m / 12), 1.0, 0.07 * v, 0, this.rev, 0.02); break;
      case 'heal': [0, 5, 9, 14].forEach((m, i) => this.t(t + i * 0.06, 'triangle', 440 * Math.pow(2, m / 12), 0.5, 0.07 * v, 0, this.rev)); break;
      case 'hurt': this.t(t, 'sawtooth', 130 * r, 0.16, 0.22 * v, -60); this.n(t, 0.1, 700, 0.25 * v, 'lowpass'); break;
      case 'die': this.t(t, 'sawtooth', 190 * r, 0.42, 0.12 * v, -140, this.rev); this.n(t, 0.35, 1200, 0.14 * v, 'bandpass', undefined, 260); break;
      case 'roar': for (const f of [58, 61, 87]) { const g = this.t(t, 'sawtooth', f, 1.5, 0.22 * v, -18, this.rev, 0.12); g.connect(this.out); } this.n(t, 1.3, 520, 0.3 * v, 'bandpass', this.rev, 180); break;
      case 'coin': this.t(t, 'sine', 1560 * r, 0.12, 0.05 * v); this.t(t + 0.05, 'sine', 2100 * r, 0.16, 0.05 * v); break;
      case 'loot': [0, 7, 12].forEach((m, i) => this.t(t + i * 0.07, 'triangle', 392 * Math.pow(2, m / 12), 0.4, 0.09 * v, 0, this.rev)); break;
      case 'legend': [0, 7, 12, 16, 19, 24].forEach((m, i) => { this.t(t + i * 0.09, 'triangle', 330 * Math.pow(2, m / 12), 1.3, 0.11 * v, 0, this.rev); this.t(t + i * 0.09, 'sine', 660 * Math.pow(2, m / 12), 1.5, 0.05 * v, 0, this.rev); }); break;
      case 'level': [0, 4, 7, 12, 16].forEach((m, i) => this.t(t + i * 0.08, 'sawtooth', 262 * Math.pow(2, m / 12), 0.8, 0.06 * v, 0, this.rev, 0.02)); break;
      case 'stone': this.n(t, 0.9, 260, 0.45 * v, 'lowpass', undefined, 90); this.t(t, 'sine', 52, 0.9, 0.35 * v, -14); break;
      case 'ui': this.t(t, 'sine', 700, 0.07, 0.07 * v, 200); break;
      case 'dash': this.n(t, 0.2, 500, 0.24 * v, 'bandpass', undefined, 1700); break;
      case 'bell': for (const [f, a] of [[131, 0.3], [262, 0.18], [313, 0.12], [393, 0.1], [524, 0.08]]) this.t(t, 'sine', f, 3.4, a * v, 0, this.rev, 0.005); break;
    }
  }
}
