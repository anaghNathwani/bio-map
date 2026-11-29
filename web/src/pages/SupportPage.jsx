import React from 'react'
import { Link } from 'react-router-dom'
import { LifeBuoy } from 'lucide-react'
import ContentPage from '../components/ContentPage.jsx'
import { CONTACT_EMAIL } from '../site.js'

const mail = subject => `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}`

export default function SupportPage() {
  return (
    <ContentPage
      meta="/support"
      icon={LifeBuoy}
      title="BioMap support"
      intro="Help with the app, your account, and anything that looks wrong."
    >
      <section className="static-page-card">
        <h2 className="static-page-card-title">Contact us</h2>
        <p className="static-page-card-body">
          Email <a href={mail('BioMap support')} className="underline">{CONTACT_EMAIL}</a>. Tell us what you were doing,
          what happened, and your iPhone model and iOS version if you can. We read every message and reply as soon as we can.
        </p>
      </section>

      <section className="static-page-card">
        <h2 className="static-page-card-title">Report a bug or suggest a feature</h2>
        <p className="static-page-card-body">
          In the app, open Profile, then Report a bug or suggest a feature. Reported bugs appear, with the time each one
          was noted and fixed, on the <Link to="/blog/bug-tracker" className="underline">bug tracker</Link>.
        </p>
      </section>

      <section className="static-page-card">
        <h2 className="static-page-card-title">Report a user or a sighting</h2>
        <p className="static-page-card-body">
          If a sighting or annotation breaks the community rules in the <Link to="/terms" className="underline">Terms of Service</Link>,
          open it in the app and tap the more menu (the three dots), then Report. You can also choose to hide that person's content on
          your device, and undo it under Profile, then Blocked users. You can still email us at <a href={mail('Report content')} className="underline">{CONTACT_EMAIL}</a> with the
          username and what you saw. We review every report.
        </p>
      </section>

      <section className="static-page-card">
        <h2 className="static-page-card-title">Delete your account or your data</h2>
        <p className="static-page-card-body">
          In the app, open Profile, then Delete Account. It removes your account, the sightings you posted and the annotations you
          wrote. If you can't get into the app, email <a href={mail('Delete my BioMap account')} className="underline">{CONTACT_EMAIL}</a> from
          the address on your account and we will do it for you. See the <Link to="/privacy" className="underline">privacy notice</Link> for what BioMap stores.
        </p>
      </section>

      <section className="static-page-card">
        <h2 className="static-page-card-title">Getting the app and common questions</h2>
        <p className="static-page-card-body">
          The <Link to="/blog/install-biomap-testflight" className="underline">TestFlight install guide</Link> walks through
          installing the beta, and the <Link to="/faq" className="underline">FAQ</Link> and <Link to="/how-it-works" className="underline">How it works</Link> pages
          explain identification, accuracy and privacy.
        </p>
      </section>
    </ContentPage>
  )
}
