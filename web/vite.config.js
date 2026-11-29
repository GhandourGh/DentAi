import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

/* Default: the components talk to the real DentAi backend (src/live/), through /api -> FastAPI.
   `--mode mock` keeps the original simulated backend (src/mock/), which needs no server. */
const live = fileURLToPath(new URL('./src/live/', import.meta.url));
const api = { '/api': { target: process.env.DENTAI_API || 'http://127.0.0.1:8000', changeOrigin: true, rewrite: (p) => p.replace(/^\/api/, '') } };

export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss()],
  resolve: { alias: mode === 'mock' ? [] : [{ find: /^(?:\.\.\/)+mock\/(.*)$/, replacement: `${live}$1` }] },
  server: { proxy: api },
  preview: { proxy: api },
}));
