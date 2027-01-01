import { defineConfig } from 'vite';

export default defineConfig({
  server: { proxy: { '/v1': 'http://127.0.0.1:8000' } },
  preview: { proxy: { '/v1': 'http://127.0.0.1:8000' } },
  base: '/thinknew-investments/',
});
