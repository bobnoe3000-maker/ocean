# Seventh Below

An isometric action RPG with optional autoplay. You wake dead on the seventh level of hell and climb to the first.

Vite, TypeScript and Three.js (WebGL 2). It is a static site: no server, functions or environment variables.

    npm install
    npm run dev       # local play
    npm run build     # type-check, then write dist/

**Netlify** reads `netlify.toml` at the repository root: base `seventh-below`, command `npm run build`, publish `dist`.

| Control | Touch | Keyboard |
| --- | --- | --- |
| Move | Drag anywhere | WASD or arrows |
| Skills | Four buttons | 1 to 4 |
| Dodge, flask | Buttons, right | Space, Q |
| Autoplay | Auto button | F |
| Gear, menu | Top right | I, Esc |

Moving by thumb always overrides autoplay, which resumes shortly after you let go.

## Code

- `src/game.ts`: combat, enemy and guardian scripts, autoplay, loot drops, level flow. `TUNE` holds the difficulty curve.
- `src/world.ts`, `biomes.ts`: platform generation, bridges, path search, and the look of each level.
- `src/chars.ts`, `core.ts`, `fx.ts`, `view.ts`: rigs and animation layers, shaders and post, effects, camera.
- `src/loot.ts`, `ui.ts`, `audio.ts`: items and saves, interface, synthesised sound.
- `pipeline/`: the Python scripts that sculpt, texture, rig and export every model.

See `CREDITS.md` for third-party work.
