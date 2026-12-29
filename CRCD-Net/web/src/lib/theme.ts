import { createContext, useCallback, useContext, useEffect, useState } from 'react'

export type Theme = 'dark' | 'light'
const KEY = 'crcd-theme'
/** The page ground of each theme (--card in styles/tokens.css), for the browser's own chrome. */
const GROUND: Record<Theme, string> = { light: '#e7e8e4', dark: '#1d1e1b' }

function initial(): Theme {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

export function useThemeState(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(initial)
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', GROUND[theme])
  }, [theme])
  const toggle = useCallback(() => {
    setTheme((t) => {
      const next = t === 'dark' ? 'light' : 'dark'
      try {
        localStorage.setItem(KEY, next)
      } catch {
        /* private mode: the choice just isn't remembered */
      }
      return next
    })
  }, [])
  return [theme, toggle]
}

export const ThemeContext = createContext<Theme>('light')
export const useTheme = () => useContext(ThemeContext)
