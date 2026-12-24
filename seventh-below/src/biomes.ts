export interface Biome {
  n: number; name: string; sin: string; line: string; boss: string; bossName: string; bossTitle: string;
  tex: string; texScale: number; tint: number; rock: number; glow: number; glowK: number; rough: number; metal: number;
  fog: number; fogK: number; deep: number; hot: number; abyss: 'lava' | 'mist' | 'bog' | 'ice' | 'cloud';
  key: number; keyI: number; sky: number; ground: number; hemiI: number; rim: number; fire: number; heroL: number;
  lift: [number, number, number]; gain: [number, number, number]; expo: number;
  mote: 'ember' | 'ash' | 'spore' | 'gold' | 'rain' | 'snow' | 'feather'; tall: string[]; low: string[]; light: string; stone: number; mobs: [string, number][]; elite: string[]; mobTint: number;
}
/** level 7 is where you wake, level 1 is the way out */
export const BIOMES: Biome[] = [
  { n: 7, name: 'The Ossuary', sin: 'Sloth', line: 'Where the forgotten lie still. You did not.', boss: 'ferryman', bossName: 'Morrow', bossTitle: 'the Ferryman', tex: 'flag', texScale: 0.17, tint: 0x9fb4bb, rock: 0x7d8c92, glow: 0x2fffd0, glowK: 0.25, rough: 0.82, metal: 0,
    fog: 0x0b2a30, fogK: 0.17, deep: 0x04161b, hot: 0x1f8f86, abyss: 'mist', key: 0xa9d6e6, keyI: 2.5, sky: 0x4a7f90, ground: 0x16282c, hemiI: 1.15, rim: 0x5fe6e0, fire: 0x35ffce, heroL: 0xffd9a8, lift: [0.0, 0.012, 0.016], gain: [0.97, 1.02, 1.04], expo: 1.2, mote: 'ash',
    tall: ['pillar', 'pillarB', 'statue', 'ruinwall'], low: ['skullpile', 'tomb', 'rubble', 'candles', 'rockA'], light: 'brazier', stone: 0xa8bcc0, mobs: [['husk', 5], ['skel', 2]], elite: ['skel', 'husk'], mobTint: 0xffffff },
  { n: 6, name: 'The Maw', sin: 'Gluttony', line: 'Everything here is still being eaten.', boss: 'glutton', bossName: 'Gorrund', bossTitle: 'the Unfilled', tex: 'flesh', texScale: 0.15, tint: 0xd0b8a0, rock: 0x8a7a5c, glow: 0xa8ff2e, glowK: 0.35, rough: 0.42, metal: 0,
    fog: 0x1f2a0c, fogK: 0.17, deep: 0x121a04, hot: 0x7da82a, abyss: 'bog', key: 0xf0e0a8, keyI: 2.4, sky: 0x7d8a4a, ground: 0x2c1a14, hemiI: 1.1, rim: 0xb8e85a, fire: 0xb4ff3a, heroL: 0xffe0b0, lift: [0.010, 0.012, 0], gain: [1.03, 1.02, 0.94], expo: 1.15, mote: 'spore',
    tall: ['ribcage', 'fleshpod', 'deadtree'], low: ['fleshpod', 'skullpile', 'rockA', 'rubble'], light: 'fleshpod', stone: 0xb8a88a, mobs: [['husk', 4], ['imp', 3], ['hound', 2]], elite: ['brute', 'hound'], mobTint: 0xe8f0c8 },
  { n: 5, name: 'The Gilded Pit', sin: 'Greed', line: 'All of it is yours, if you never leave.', boss: 'hoarder', bossName: 'Aurex', bossTitle: 'the Hoarder', tex: 'gild', texScale: 0.14, tint: 0xd8c4b0, rock: 0x7a6450, glow: 0xffb52e, glowK: 0.22, rough: 0.66, metal: 0.1,
    fog: 0x2c1606, fogK: 0.16, deep: 0x1a0c03, hot: 0xffa21f, abyss: 'lava', key: 0xffe2b0, keyI: 2.7, sky: 0x9a7348, ground: 0x2a160c, hemiI: 1.05, rim: 0xffc050, fire: 0xffa826, heroL: 0xffe6c0, lift: [0.014, 0.006, 0], gain: [1.05, 1.0, 0.92], expo: 1.12, mote: 'gold',
    tall: ['pillar', 'obelisk', 'statue'], low: ['goldpile', 'goldpile', 'chest', 'rubble', 'candles'], light: 'brazier', stone: 0xc9a880, mobs: [['imp', 3], ['skel', 4], ['hexer', 2]], elite: ['brute', 'hexer'], mobTint: 0xfff0d0 },
  { n: 4, name: 'The Weeping Court', sin: 'Envy', line: 'She remembers every face but her own.', boss: 'queen', bossName: 'Ysolde', bossTitle: 'the Pale Queen', tex: 'flag', texScale: 0.15, tint: 0xa79ac8, rock: 0x6c6288, glow: 0x7dff5a, glowK: 0.45, rough: 0.55, metal: 0.05,
    fog: 0x1b1033, fogK: 0.17, deep: 0x0d0620, hot: 0x5ad84a, abyss: 'mist', key: 0xd0c0ff, keyI: 2.5, sky: 0x6a55a0, ground: 0x1c1230, hemiI: 1.15, rim: 0xb088ff, fire: 0x86ff5c, heroL: 0xffdcc0, lift: [0.008, 0.002, 0.02], gain: [1.0, 0.98, 1.06], expo: 1.18, mote: 'rain',
    tall: ['statue', 'pillarB', 'deadtree', 'pillar'], low: ['candles', 'tomb', 'crystal', 'rubble'], light: 'crystal', stone: 0xa294c0, mobs: [['wraith', 4], ['hexer', 2], ['husk', 3]], elite: ['wraith', 'hexer'], mobTint: 0xe4d8ff },
  { n: 3, name: 'The Slaughterfields', sin: 'Wrath', line: 'The war ended. Nobody told him.', boss: 'butcher', bossName: 'Khar', bossTitle: 'the Butcher King', tex: 'rock', texScale: 0.15, tint: 0xa89490, rock: 0x6a5048, glow: 0xff4a10, glowK: 1.7, rough: 0.78, metal: 0,
    fog: 0x30090a, fogK: 0.15, deep: 0x240402, hot: 0xff5a12, abyss: 'lava', key: 0xffc8a0, keyI: 2.6, sky: 0x8a4438, ground: 0x3a120a, hemiI: 1.0, rim: 0xff6a30, fire: 0xff7a28, heroL: 0xffe2c4, lift: [0.018, 0.002, 0], gain: [1.06, 0.98, 0.93], expo: 1.1, mote: 'ember',
    tall: ['spire', 'impaler', 'ribcage'], low: ['impaler', 'skullpile', 'rockB', 'rockA'], light: 'brazier', stone: 0x9a7466, mobs: [['hound', 4], ['imp', 3], ['brute', 1.4], ['skel', 2]], elite: ['brute', 'hound'], mobTint: 0xffe8e0 },
  { n: 2, name: 'Cocytus', sin: 'Treachery', line: 'The deepest cold is a broken promise.', boss: 'oathless', bossName: 'Varr', bossTitle: 'the Oathless', tex: 'ice', texScale: 0.13, tint: 0x8fa6b8, rock: 0x7f98b0, glow: 0x7fd8ff, glowK: 0.7, rough: 0.26, metal: 0.05,
    fog: 0x12304c, fogK: 0.15, deep: 0x07182c, hot: 0x6fc8f0, abyss: 'ice', key: 0xdcecff, keyI: 2.7, sky: 0x7aa6cc, ground: 0x1c3248, hemiI: 1.15, rim: 0x9fe0ff, fire: 0x6fd0ff, heroL: 0xffd8b0, lift: [0, 0.006, 0.02], gain: [0.96, 1.0, 1.07], expo: 1.08, mote: 'snow',
    tall: ['crystal', 'spire', 'pillarB', 'statue'], low: ['crystal', 'rockB', 'rockA', 'tomb'], light: 'crystal', stone: 0xb4cce0, mobs: [['skel', 4], ['wraith', 3], ['brute', 1.2], ['hexer', 1.4]], elite: ['brute', 'wraith', 'skel'], mobTint: 0xcfe6ff },
  { n: 1, name: 'The Morning Gate', sin: 'Pride', line: 'One door. One angel. He will not move.', boss: 'lucent', bossName: 'Lucian', bossTitle: 'the Fallen Morning', tex: 'marble', texScale: 0.12, tint: 0x8f807c, rock: 0xa89888, glow: 0xffc860, glowK: 0.9, rough: 0.3, metal: 0.05,
    fog: 0x4a2c3c, fogK: 0.13, deep: 0x2a1428, hot: 0xffb878, abyss: 'cloud', key: 0xffe6c8, keyI: 2.3, sky: 0x9080a0, ground: 0x4a2c34, hemiI: 1.0, rim: 0xffd890, fire: 0xffd070, heroL: 0xffffff, lift: [0.012, 0.004, 0.012], gain: [1.04, 1.0, 0.97], expo: 0.98, mote: 'feather',
    tall: ['pillar', 'statue', 'pillar', 'obelisk'], low: ['candles', 'rubble', 'pillarB', 'goldpile'], light: 'brazier', stone: 0xf0e2d4, mobs: [['hexer', 2], ['brute', 1.6], ['wraith', 3], ['skel', 3], ['hound', 2]], elite: ['brute', 'hexer', 'wraith'], mobTint: 0xfff0e0 },
];
