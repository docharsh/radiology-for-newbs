import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { cloudflare } from "@cloudflare/vite-plugin";
export default defineConfig({
  plugins: [react(), cloudflare()],
  resolve: { alias: { events: 'events/' } },
  server: { port: 5178, watch: { ignored: ['**/data/**', '**/.venv/**', '**/public/cases/**'] } },
  worker: { format: 'es' },
});
