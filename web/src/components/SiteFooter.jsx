import React from 'react'
import { Link } from 'react-router-dom'
import { ROUTES, SOCIAL_PROFILES } from '../site.js'
import birdMark from '../assets/bird-mark.svg'

// Internal linking: every page links to every other public page (labels come
// from the route registry, so new pages show up here automatically).
export default function SiteFooter() {
  const links = ROUTES.filter(r => r.footerLabel)
  const link = 'text-[var(--fg-soft)] transition-colors hover:text-[var(--fg)]'
  return (
    <footer className="night border-t border-[var(--rule)] px-6 pb-10 pt-16 text-[14px]">
      <div className="mx-auto max-w-[1192px]">
        <p className="display text-[clamp(56px,11vw,150px)]" aria-hidden="true"><em>Look up.</em></p>
        <nav aria-label="Footer" className="mt-12 grid grid-cols-2 gap-x-6 gap-y-3 border-t border-[var(--rule)] pt-8 sm:grid-cols-3 lg:grid-cols-5">
          <Link to="/" className={link}>Home</Link>
          {links.map(r => (
            <Link key={r.path} to={r.path} className={link}>{r.footerLabel}</Link>
          ))}
        </nav>
        {SOCIAL_PROFILES.length > 0 && (
          <nav aria-label="Social profiles" className="mt-6 flex flex-wrap gap-x-6 gap-y-2">
            {SOCIAL_PROFILES.map(url => (
              <a key={url} href={url} rel="me noopener" className={link}>
                {new URL(url).hostname.replace(/^www\./, '')}
              </a>
            ))}
          </nav>
        )}
        <p className="mt-12 flex items-center gap-3 text-[12px] uppercase tracking-[0.24em] text-[var(--fg-soft)]">
          <img src={birdMark} alt="" width="20" height="20" className="bird-logo" />
          © 2026 BioMap · Citizen Science
        </p>
      </div>
    </footer>
  )
}
