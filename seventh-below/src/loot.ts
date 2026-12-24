import { clamp, pick, rand } from './core';
import type { RGB } from './fx';

export type StatKey = 'atk' | 'def' | 'hp' | 'mp' | 'hpr' | 'mpr' | 'crit' | 'cdmg' | 'haste' | 'move' | 'pow' | 'leech';
export type Stats = Record<StatKey, number>;
export const STAT: Record<StatKey, { n: string; pct?: boolean; dec?: number }> = { atk: { n: 'Attack' }, def: { n: 'Defense' }, hp: { n: 'Health' }, mp: { n: 'Mana' }, hpr: { n: 'Health regen', dec: 1 }, mpr: { n: 'Mana regen', dec: 1 }, crit: { n: 'Critical chance', pct: true, dec: 1 }, cdmg: { n: 'Critical damage', pct: true }, haste: { n: 'Haste', pct: true }, move: { n: 'Move speed', pct: true }, pow: { n: 'Skill power', pct: true }, leech: { n: 'Life on hit', dec: 1 } };
export const zero = (): Stats => ({ atk: 0, def: 0, hp: 0, mp: 0, hpr: 0, mpr: 0, crit: 0, cdmg: 0, haste: 0, move: 0, pow: 0, leech: 0 });
export const fmt = (k: StatKey, v: number) => (STAT[k].dec && Math.abs(v) < 100 ? v.toFixed(1) : Math.round(v).toLocaleString('en-US')) + (STAT[k].pct ? '%' : '');

export type Cls = 'cleric' | 'mage';
export const SLOTS = ['weapon', 'offhand', 'helm', 'chest', 'gloves', 'boots', 'ring', 'amulet'] as const;
export type Slot = (typeof SLOTS)[number];
export const SLOT_N: Record<Slot, string> = { weapon: 'Weapon', offhand: 'Off hand', helm: 'Helm', chest: 'Chest', gloves: 'Gloves', boots: 'Boots', ring: 'Ring', amulet: 'Amulet' };
export interface Rarity { n: string; css: string; c: RGB; mul: number; aff: number; w: number; salvage: number }
export const RAR: Rarity[] = [
  { n: 'Common', css: '#b9b2a8', c: [0.8, 0.8, 0.8], mul: 1, aff: 0, w: 50, salvage: 2 }, { n: 'Magic', css: '#6aa6ff', c: [0.25, 0.65, 2.2], mul: 1.18, aff: 1, w: 28, salvage: 5 }, { n: 'Rare', css: '#ffd84a', c: [2.2, 1.6, 0.25], mul: 1.38, aff: 2, w: 14, salvage: 12 },
  { n: 'Epic', css: '#c67bff', c: [1.5, 0.45, 2.6], mul: 1.65, aff: 3, w: 6, salvage: 30 }, { n: 'Legendary', css: '#ff8a2a', c: [3.2, 1.1, 0.15], mul: 2.0, aff: 4, w: 1.7, salvage: 90 }, { n: 'Mythic', css: '#ff3d6e', c: [3.6, 0.35, 0.8], mul: 2.5, aff: 5, w: 0.3, salvage: 260 },
];
export type PowerKey = 'ember' | 'soul' | 'twin' | 'rime' | 'martyr' | 'storm' | 'thorns' | 'giant';
export const POWERS: Record<PowerKey, { n: string; d: (k: number) => string }> = {
  ember: { n: 'Emberwake', d: (k) => `Basic hits have a ${Math.round(18 * k)}% chance to explode for 120% damage.` }, soul: { n: 'Gravecaller', d: (k) => `Slain foes release a soul that seeks another for ${Math.round(110 * k)}% damage.` },
  twin: { n: 'Second Hand', d: (k) => `Basic attacks strike again for ${Math.round(45 * k)}% damage.` }, rime: { n: 'Rimebite', d: (k) => `Hits chill, slowing foes by ${Math.round(32 * k)}%.` }, martyr: { n: 'Last Rites', d: (k) => `Below 40% health you deal ${Math.round(45 * k)}% more damage.` },
  storm: { n: 'Stormcrown', d: (k) => `Every 3 seconds lightning strikes a foe for ${Math.round(160 * k)}% damage.` }, thorns: { n: 'Thornheart', d: (k) => `Being struck releases a nova for ${Math.round(130 * k)}% damage.` }, giant: { n: 'Kingsbane', d: (k) => `Deal ${Math.round(28 * k)}% more damage to elites and guardians.` },
};
export interface Item { id: number; slot: Slot; r: number; name: string; il: number; main: [StatKey, number][]; aff: [StatKey, number][]; power?: PowerKey; icon: [number, number]; fresh?: boolean }
let uid = Math.floor(Math.random() * 1e9);
const PRE = [['Worn', 'Cracked', 'Grave', 'Plain', 'Rusted'], ['Ashen', 'Hallowed', 'Runed', 'Keen', 'Pale'], ['Warden’s', 'Penitent', 'Bloodbound', 'Moonlit', 'Dread'], ['Abyssal', 'Seraphic', 'Hollow King’s', 'Stormforged', 'Oathsworn']];
const BASE: Record<Slot, Record<Cls, string[]>> = { weapon: { cleric: ['Mace', 'Sunmace', 'Warhammer'], mage: ['Gnarled Staff', 'Crescent Staff', 'Astral Staff'] }, offhand: { cleric: ['Buckler', 'Kite Shield', 'Sunshield'], mage: ['Skull Focus', 'Grimoire', 'Astrolabe'] }, helm: { cleric: ['Pot Helm', 'Horned Helm', 'Winged Helm'], mage: ['Iron Cowl', 'Horned Cowl', 'Winged Circlet'] }, chest: { cleric: ['Cuirass', 'War Plate', 'Sunplate'], mage: ['Vestment', 'War Robe', 'Star Raiment'] }, gloves: { cleric: ['Gauntlets', 'Grips', 'Sunfists'], mage: ['Wraps', 'Channelers', 'Starhands'] }, boots: { cleric: ['Greaves', 'Sabatons', 'Sunstriders'], mage: ['Boots', 'Treads', 'Starsteps'] }, ring: { cleric: ['Band', 'Signet', 'Seal'], mage: ['Band', 'Signet', 'Seal'] }, amulet: { cleric: ['Charm', 'Pendant', 'Reliquary'], mage: ['Charm', 'Pendant', 'Reliquary'] } };
const UNIQ: Record<Slot, string[]> = { weapon: ['Dawn’s Verdict', 'The Unburied Star', 'Mercy, Denied', 'Last Word of Kings'], offhand: ['Oath of the Ninth Bell', 'What the Moon Kept', 'Wall of Quiet Names'], helm: ['Crown of the Drowned Choir', 'The Unblinking', 'Halo, Broken'], chest: ['Hide of the First Sin', 'The Weight of Wings', 'Shroud of Morning'], gloves: ['Hands That Let Go', 'The Butcher’s Regret', 'Gravedigger’s Prayer'], boots: ['Seven Steps Up', 'Ferryman’s Refusal', 'Ashwalkers'], ring: ['A Promise in Iron', 'Eye of Ysolde', 'The Hoarder’s Debt'], amulet: ['Heart of the Pit', 'Tear of the Pale Queen', 'Lantern for the Lost'] };
const AFF: [StatKey, number, number][] = [['atk', 2.2, 1], ['def', 2, 1], ['hp', 17, 1], ['mp', 9, 1], ['hpr', 0.42, 1], ['mpr', 0.5, 1], ['crit', 3.2, 0], ['cdmg', 11, 0], ['haste', 4.5, 0], ['move', 3.5, 0], ['pow', 6, 0], ['leech', 0.8, 1]];
export const COL: Record<Slot, (c: Cls) => number> = { weapon: (c) => (c === 'cleric' ? 0 : 1), offhand: (c) => (c === 'cleric' ? 2 : 3), helm: () => 4, chest: () => 5, gloves: () => 6, boots: () => 7, ring: () => 8, amulet: () => 9 };
export const tierOf = (r: number) => (r < 2 ? 0 : r < 4 ? 1 : 2);
export function rollRarity(luck: number, min = 0) { const w = RAR.map((r, i) => (i < min ? 0 : r.w * (i === 0 ? 1 / (1 + luck) : 1 + luck * i * 0.42))); let x = Math.random() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < w.length; i++) { x -= w[i]; if (x < 0 && w[i] > 0) return i; } return min; }
export function makeItem(cls: Cls, il: number, r: number, slot: Slot = pick(SLOTS)): Item {
  const R = RAR[r], g = (1 + il * 0.27) * R.mul, j = () => rand(0.9, 1.12), t = tierOf(r); const main: [StatKey, number][] =
    slot === 'weapon' ? [['atk', 6 * g * j()]] : slot === 'offhand' ? (cls === 'cleric' ? [['def', 5 * g * j()], ['hp', 14 * g * j()]] : [['mp', 14 * g * j()], ['atk', 2.4 * g * j()]]) : slot === 'helm' ? [['def', 2.6 * g * j()], ['hp', 13 * g * j()]] : slot === 'chest' ? [['def', 4 * g * j()], ['hp', 20 * g * j()]] : slot === 'gloves' ? [['atk', 2.0 * g * j()], ['def', 1.4 * g * j()]] : slot === 'boots' ? [['def', 1.8 * g * j()], ['move', clamp(3 + r * 1.2, 0, 10)]] : slot === 'ring' ? [['atk', 1.8 * g * j()], ['mpr', 0.32 * g * j()]] : [['hp', 15 * g * j()], ['hpr', 0.36 * g * j()]];
  const pool = AFF.slice(), aff: [StatKey, number][] = []; for (let i = 0; i < R.aff; i++) { const k = Math.floor(Math.random() * pool.length); const [s, v, sc] = pool.splice(k, 1)[0]; aff.push([s, v * (sc ? 1 + il * 0.25 : 1 + r * 0.22) * j()]); }
  const base = BASE[slot][cls][t], name = r >= 4 ? pick(UNIQ[slot]) : `${pick(PRE[Math.min(r, 3)])} ${base}`; const it: Item = { id: uid++, slot, r, name, il, main, aff, icon: [COL[slot](cls), t], fresh: true };
  if (r >= 4) it.power = pick(Object.keys(POWERS) as PowerKey[]); return it;
}
export const powerK = (r: number) => (r >= 5 ? 1.6 : 1);
export function score(it: Item | null | undefined, cls: Cls) { if (!it) return 0; const W: Stats = cls === 'cleric' ? { atk: 5, def: 3.2, hp: 0.5, mp: 0.25, hpr: 9, mpr: 7, crit: 7, cdmg: 1.7, haste: 5, move: 2, pow: 3.2, leech: 11 } : { atk: 6, def: 2.4, hp: 0.42, mp: 0.4, hpr: 7, mpr: 9, crit: 7, cdmg: 1.8, haste: 5, move: 2, pow: 4.2, leech: 9 }; let s = 0; for (const [k, v] of [...it.main, ...it.aff]) s += W[k] * v; return s * (it.power ? 1.22 : 1); }

export interface Save { v: 1; cls: Cls; lvl: number; xp: number; souls: number; ess: Partial<Stats>; essN: number; eq: Partial<Record<Slot, Item>>; bag: Item[]; temper: Partial<Record<Slot, number>>; floor: number; ng: number; kills: number; time: number; deaths: number; auto: boolean; autoEq: boolean; best: number; won: number }
const KEY = 'seventh-below-v1';
export const newSave = (cls: Cls): Save => ({ v: 1, cls, lvl: 1, xp: 0, souls: 0, ess: {}, essN: 0, eq: {}, bag: [], temper: {}, floor: 0, ng: 0, kills: 0, time: 0, deaths: 0, auto: true, autoEq: true, best: 0, won: 0 });
export function loadSave(): Save | null { try { const s = JSON.parse(localStorage.getItem(KEY) ?? 'null'); return s?.v === 1 && s.cls && Array.isArray(s.bag) ? s : null; } catch { return null; } }
export function store(s: Save) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* private mode: the run just is not kept */ } }
export const xpNeed = (l: number) => Math.round(48 * Math.pow(l, 1.52) + 30);
export const temperCost = (n: number) => Math.round(14 * Math.pow(1.42, n));
export function derive(s: Save): Stats & { powers: Partial<Record<PowerKey, number>> } {
  const c = s.cls === 'cleric', L = s.lvl - 1, o = zero(); o.atk = c ? 12 + 2.5 * L : 15 + 3.1 * L; o.def = c ? 9 + 1.7 * L : 5 + 1.1 * L; o.hp = c ? 190 + 25 * L : 140 + 18 * L; o.mp = c ? 70 + 6 * L : 110 + 10 * L; o.hpr = c ? 2 + 0.28 * L : 1.4 + 0.2 * L; o.mpr = c ? 4 + 0.2 * L : 6.5 + 0.32 * L; o.crit = 6; o.cdmg = 60;
  for (const k in s.ess) o[k as StatKey] += s.ess[k as StatKey] ?? 0; const powers: Partial<Record<PowerKey, number>> = {};
  for (const sl of SLOTS) { const it = s.eq[sl]; if (!it) continue; const t = 1 + 0.06 * (s.temper[sl] ?? 0); for (const [k, v] of it.main) o[k] += v * t; for (const [k, v] of it.aff) o[k] += v * t; if (it.power) powers[it.power] = Math.max(powers[it.power] ?? 0, powerK(it.r)); }
  o.crit = Math.min(o.crit, 70); o.haste = Math.min(o.haste, 90); o.move = Math.min(o.move, 40); return { ...o, powers };
}
export const ESS: { k: StatKey; n: string; v: number; c: RGB; css: string }[] = [{ k: 'atk', n: 'Attack', v: 2.2, c: [3, 0.7, 0.3], css: '#ff7a4a' }, { k: 'def', n: 'Defense', v: 2, c: [1.6, 1.5, 1.2], css: '#d8cdb4' }, { k: 'hp', n: 'Health', v: 16, c: [3, 0.3, 0.45], css: '#ff5468' }, { k: 'mp', n: 'Mana', v: 9, c: [0.3, 0.8, 3], css: '#5aa4ff' }, { k: 'hpr', n: 'Health regen', v: 0.5, c: [0.5, 2.6, 0.7], css: '#7cf08a' }, { k: 'mpr', n: 'Mana regen', v: 0.55, c: [0.4, 2.2, 2.8], css: '#6ae4f4' }];
