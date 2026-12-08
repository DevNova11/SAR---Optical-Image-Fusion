import '@fontsource-variable/inter/opsz.css'
import 'maplibre-gl/dist/maplibre-gl.css'
import './styles/global.css'
import './map/setup'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
