import { useLayoutEffect, useState } from 'react'
import { Moon, Sun } from 'lucide-react'

const key = 'gaia.theme'

function savedTheme() {
  try {
    const theme = localStorage.getItem(key)
    if (theme === 'dark' || theme === 'light') return theme
  } catch {
    // Storage may be blocked in private browsing.
  }
  return null
}

export default function ThemeToggle() {
  const [choice, setChoice] = useState(savedTheme)
  const [night, setNight] = useState(() => matchMedia('(prefers-color-scheme: dark)').matches)
  const dark = choice ? choice === 'dark' : night

  useLayoutEffect(() => {
    const media = matchMedia('(prefers-color-scheme: dark)')
    const sync = () => setNight(media.matches)
    media.addEventListener('change', sync)
    return () => media.removeEventListener('change', sync)
  }, [])

  useLayoutEffect(() => {
    const root = document.documentElement
    const meta = document.querySelector('meta[name="theme-color"]')
    const previous = meta.content
    root.dataset.menuTheme = dark ? 'dark' : 'light'
    meta.content = dark ? '#14221c' : '#f6f3eb'
    return () => {
      delete root.dataset.menuTheme
      meta.content = previous
    }
  }, [dark])

  function toggle() {
    const next = dark ? 'light' : 'dark'
    setChoice(next)
    try {
      localStorage.setItem(key, next)
    } catch {
      // Keep the current selection in memory.
    }
  }

  const label = dark ? 'فعال کردن حالت روز' : 'فعال کردن حالت شب'
  return (
    <button type="button" className="vegan-icon-button theme-toggle"
      onClick={toggle} aria-label={label} title={label}>
      {dark ? <Sun size={20} aria-hidden /> : <Moon size={19} aria-hidden />}
    </button>
  )
}
