import React, { lazy, Suspense } from 'react'
import { Routes, Route } from 'react-router-dom'
import LandingPage from './pages/LandingPage.jsx'
import CitizenSciencePage from './pages/CitizenSciencePage.jsx'
import CommunityPage from './pages/CommunityPage.jsx'
import AIPage from './pages/AIPage.jsx'
import TermsPage from './pages/TermsPage.jsx'
import HowItWorksPage from './pages/HowItWorksPage.jsx'
import FaqPage from './pages/FaqPage.jsx'
import AboutPage from './pages/AboutPage.jsx'
import PrivacyPage from './pages/PrivacyPage.jsx'
import SupportPage from './pages/SupportPage.jsx'
import SoundIdPage from './pages/SoundIdPage.jsx'
import PhotoIdPage from './pages/PhotoIdPage.jsx'
import BlogIndexPage from './pages/BlogIndexPage.jsx'
import BugTrackerPage from './pages/BugTrackerPage.jsx'
import BlogPostPage from './pages/BlogPostPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import BioLoader from './components/BioLoader.jsx'

// The map pulls in Leaflet + Firebase; keep them out of every other page's bundle.
const MapApp = lazy(() => import('./App.jsx'))

/** Shared by the browser entry (main.jsx) and the prerender entry (entry-server.jsx). */
export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/map" element={<Suspense fallback={<div className="flex min-h-screen items-center justify-center bg-[var(--bg)]"><BioLoader /></div>}><MapApp /></Suspense>} />
      <Route path="/citizen-science" element={<CitizenSciencePage />} />
      <Route path="/community" element={<CommunityPage />} />
      <Route path="/ai" element={<AIPage />} />
      <Route path="/terms" element={<TermsPage />} />
      <Route path="/how-it-works" element={<HowItWorksPage />} />
      <Route path="/faq" element={<FaqPage />} />
      <Route path="/about" element={<AboutPage />} />
      <Route path="/privacy" element={<PrivacyPage />} />
      <Route path="/support" element={<SupportPage />} />
      <Route path="/bird-sound-identification" element={<SoundIdPage />} />
      <Route path="/bird-photo-identification" element={<PhotoIdPage />} />
      <Route path="/blog" element={<BlogIndexPage />} />
      <Route path="/blog/bug-tracker" element={<BugTrackerPage />} />
      <Route path="/blog/:slug" element={<BlogPostPage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
