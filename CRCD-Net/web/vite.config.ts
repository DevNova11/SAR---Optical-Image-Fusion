import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// The Flask API (python app.py) is proxied in dev, so the app and the API share an
// origin and no CORS setup is needed. `npm run build` writes dist/, which Flask also serves at /app/.
const api = process.env.CRCD_API ?? 'http://127.0.0.1:5000'

export default defineConfig({
  base: './',
  plugins: [react()],
  server: { host: '127.0.0.1', port: 5173, strictPort: true, proxy: { '/api': { target: api } } },
  preview: { host: '127.0.0.1', port: 4173, proxy: { '/api': { target: api } } },
  build: { chunkSizeWarningLimit: 1600, sourcemap: false },
  // style files are blank in tests, except the one that a test reads (src/styles/paper.test.ts)
  test: { environment: 'jsdom', include: ['src/**/*.test.{ts,tsx}'], css: { include: [/paper\.css/] } },
})
