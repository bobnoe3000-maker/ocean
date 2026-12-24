import { defineConfig } from 'vite';
// relative base: runs at a Netlify domain root, in a sub-folder, or inside a sandboxed page
export default defineConfig({ base: './', build: { target: 'es2022', assetsDir: 'assets/build', assetsInlineLimit: 0, chunkSizeWarningLimit: 1500 } });
