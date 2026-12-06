import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

/* In development the web app calls /api, which Vite forwards to the FastAPI server (DENTAI_API, default port 8000).
   Knowledge Base requests also carry X-Forwarded-For, so the API can check they come from this computer. */
const upstream = { target: process.env.DENTAI_API || 'http://127.0.0.1:8000', changeOrigin: true, rewrite: (p) => p.replace(/^\/api/, '') };
const api = { '/api/knowledge': { ...upstream, xfwd: true }, '/api': upstream };

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { proxy: api },
  preview: { proxy: api },
});
