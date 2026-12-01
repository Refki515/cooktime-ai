import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { CookingPot, Menu, X } from 'lucide-react'
import { Link, NavLink, Route, Routes, useLocation, useMatch } from 'react-router-dom'
import { motion, MotionConfig, useReducedMotion } from 'motion/react'
import tokens from '../../outputs/docs/DESIGN_TOKENS.json'
import type { CSSProperties } from 'react'
import Home from './pages/Home'
import Analyzer from './pages/Analyzer'

const Research = lazy(() => import('./pages/Research'))
const Methodology = lazy(() => import('./pages/Methodology'))
const navigation = [
  ['/', 'Beranda'],
  ['/analyze', 'Analisis Resep'],
  ['/research', 'Hasil Penelitian'],
  ['/methodology', 'Metodologi'],
] as const
const aliases = {
  cream: tokens.color.brand.background,
  surface: tokens.color.brand.surface,
  ink: tokens.color.brand['text-primary'],
  muted: tokens.color.brand['text-secondary'],
  line: tokens.color.brand.border,
  burgundy: tokens.color.brand['primary-700'],
  maroon: tokens.color.brand['primary-950'],
  wine: tokens.color.brand['primary-500'],
  rose: tokens.color.brand['primary-100'],
  accent: tokens.color.brand.accent,
  'accent-ink': tokens.color.semantic['accent-ink'],
  'border-control': tokens.color.semantic['border-control'],
  danger: tokens.color.brand.danger,
  'error-surface': tokens.color.semantic['error-surface'],
  'probability-track': tokens.color.semantic['probability-track'],
}
const theme = Object.fromEntries([
  ...Object.entries(aliases).map(([key, value]) => ['--' + key, value]),
  ...Object.entries(tokens.color.classification).flatMap(([key, value]) => [
    ['--' + key, value.ink], ['--' + key + '-surface', value.surface],
  ]),
]) as CSSProperties

export default function App() {
  const [menuOpen, setMenuOpen] = useState(false)
  const menuToggleRef = useRef<HTMLButtonElement>(null)
  const location = useLocation()
  const isAnalyzer = useMatch('/analyze') !== null
  const reduceMotion = useReducedMotion()

  useEffect(() => {
    const title = navigation.find(([path]) => path === location.pathname)?.[1] ?? 'Halaman tidak ditemukan'
    document.title = title === 'Beranda' ? 'CookTime AI · Analisis durasi resep' : title + ' · CookTime AI'
    if (!location.hash) window.scrollTo(0, 0)
  }, [location.pathname, location.hash])

  useEffect(() => {
    if (!menuOpen) return
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMenuOpen(false)
        menuToggleRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [menuOpen])

  return (
    <div className="shell" style={theme}>
      <a className="skip-link" href="#main">Lewati ke konten</a>
      <header className="site-header">
        <div className="container masthead">
          <Link className="brand" to="/" onClick={() => setMenuOpen(false)}>
            <CookingPot aria-hidden="true" size={25} strokeWidth={1.65} /> CookTime <span>AI</span>
          </Link>
          <button ref={menuToggleRef} type="button" className="menu-toggle" aria-expanded={menuOpen} aria-controls="site-navigation"
            onClick={() => setMenuOpen(!menuOpen)} aria-label={menuOpen ? 'Tutup menu' : 'Buka menu'}>
            {menuOpen ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
          </button>
          <nav id="site-navigation" aria-label="Navigasi utama" className={menuOpen ? 'main-nav expanded' : 'main-nav'}>
            {navigation.map(([path, label]) => <NavLink end key={path} to={path} onClick={() => setMenuOpen(false)}>{label}</NavLink>)}
          </nav>
          <Link className="button primary header-action" to="/analyze">Coba Analisis</Link>
        </div>
      </header>
      <main id="main" tabIndex={-1}>
        <MotionConfig reducedMotion="user">
          <Suspense fallback={<p role="status" className="container page-intro">Memuat halaman…</p>}>
            <motion.div
              key={location.pathname}
              initial={isAnalyzer && reduceMotion ? false : { opacity: isAnalyzer ? 1 : 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.25, ease: 'easeOut' }}
            >
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/analyze" element={<Analyzer />} />
                <Route path="/research" element={<Research />} />
                <Route path="/methodology" element={<Methodology />} />
                <Route path="*" element={<section className="container page-intro"><h1>Halaman tidak ditemukan</h1><Link className="button primary" to="/">Kembali ke Beranda</Link></section>} />
              </Routes>
            </motion.div>
          </Suspense>
        </MotionConfig>
      </main>
      <footer className="site-footer">
        <div className="container footer-layout">
          <div><Link className="brand" to="/">CookTime <span>AI</span></Link><p>Prototipe penelitian resep Indonesia.</p></div>
          <nav aria-label="Navigasi footer"><Link to="/research">Hasil Penelitian</Link><Link to="/methodology">Metodologi</Link></nav>
        </div>
      </footer>
    </div>
  )
}
