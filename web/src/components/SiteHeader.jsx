import React, { useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import birdMark from '../assets/bird-mark.svg'
import ThemeToggle from './ThemeToggle.jsx'
import './SiteHeader.css'

const NAV = [
  { to: '/how-it-works', label: 'How it works' },
  { to: '/community', label: 'Community' },
  { to: '/citizen-science', label: 'Citizen science' },
  { to: '/map', label: 'Live map' },
  { to: '/faq', label: 'FAQ' },
  { to: '/blog', label: 'Blog' },
]

/** The one site masthead, used by every page except the full-screen map. */
export default function SiteHeader() {
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  // On the home page a plain hash just scrolls; elsewhere it goes home first.
  const waitlist = pathname === '/' ? '#waitlist' : '/#waitlist'

  return (
    <header className="site-header night">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-[60] focus:bg-[var(--fg)] focus:px-3 focus:py-2 focus:text-[var(--bg)]">Skip to content</a>
      <div className="site-header-row">
        <Link to="/" aria-label="BioMap home" className="site-brand">
          <img src={birdMark} alt="" width="24" height="24" className="bird-logo" />
          <span>BioMap</span>
        </Link>
        <nav id="site-nav" aria-label="Primary" className={`site-nav${open ? ' is-open' : ''}`}>
          {NAV.map(item => (
            <NavLink key={item.to} to={item.to} onClick={() => setOpen(false)}>{item.label}</NavLink>
          ))}
        </nav>
        <ThemeToggle />
        <a href={waitlist} className="btn-primary site-header-cta">Join<span className="site-header-cta-rest">&nbsp;the waitlist</span></a>
        <button
          type="button"
          className="site-menu"
          aria-expanded={open}
          aria-controls="site-nav"
          aria-label={open ? 'Close menu' : 'Open menu'}
          onClick={() => setOpen(o => !o)}
        >
          {open ? <X size={20} strokeWidth={1.5} /> : <Menu size={20} strokeWidth={1.5} />}
        </button>
      </div>
    </header>
  )
}
