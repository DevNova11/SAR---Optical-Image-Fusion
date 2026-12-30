import '@fontsource-variable/commissioner/flar.css'
import './styles/global.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import { startPlaces } from './lib/place'
import { parseHash } from './lib/router'

startPlaces(parseHash(window.location.hash).page)
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
