// MapLibre 6 finds its web worker next to its own module (import.meta.url). Vite pre-bundles dependencies into
// another folder and the build does not copy the worker, so hand MapLibre the worker's URL explicitly. The worker
// file is self-contained; `?url` makes Vite serve it in dev and emit it as an asset in the build.
// Imported by the map components (not main.tsx), so MapLibre loads with the first page that draws a map.
import { setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'

setWorkerUrl(workerUrl)
