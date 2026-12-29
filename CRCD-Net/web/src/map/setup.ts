// MapLibre 6 finds its web worker next to its own module (import.meta.url). Vite pre-bundles dependencies into
// another folder and the build does not copy the worker, so hand MapLibre the worker's URL explicitly. The worker
// file is self-contained; `?url` makes Vite serve it in dev and emit it as an asset in the build.
// Imported by the modules that create a map (not main.tsx), so MapLibre and its styles load with the first map.
import 'maplibre-gl/dist/maplibre-gl.css'
import { setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'

setWorkerUrl(workerUrl)
