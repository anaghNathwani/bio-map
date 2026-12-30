import React from 'react'
import { Link } from 'react-router-dom'
import WaitlistForm from '../components/WaitlistForm.jsx'
import NameStoryLink from '../components/NameStory.jsx'
import Flock from '../components/Flock.jsx'
import SiteHeader from '../components/SiteHeader.jsx'
import SiteFooter from '../components/SiteFooter.jsx'
import { FAQ } from '../content/faq.js'
import usePageMeta from '../lib/pageMeta.js'
import './LandingPage.css'

const STEPS = [
  {
    title: 'You notice it.',
    body: 'Something moves, or something chirps. Take a picture or record the call.',
    links: [
      { to: '/bird-photo-identification', label: 'By photo' },
      { to: '/bird-sound-identification', label: 'By sound' },
    ],
  },
  {
    title: 'Your phone names it.',
    body: 'A model on the phone suggests the species, from Google’s AIY Birds for photos and Cornell’s BirdNET for calls. If it isn’t confident, it says so. Nothing leaves your device until you choose to share it.',
    links: [{ to: '/ai', label: 'On-device AI' }],
  },
  {
    title: 'Other birders check it.',
    body: 'Every sighting can be confirmed or corrected, so the consensus gets better each time someone looks.',
    links: [{ to: '/community', label: 'Community review' }],
  },
  {
    title: 'It joins the map.',
    body: 'Geotagged, timestamped and plotted beside everyone else’s, in a shared dataset that researchers and conservationists can rely on.',
    links: [
      { to: '/map', label: 'Live map' },
      { to: '/citizen-science', label: 'Citizen science' },
    ],
  },
]

const RECORD = [
  ['Species', <>Northern Cardinal <i>Cardinalis cardinalis</i></>],
  ['How', 'Heard, then recorded'],
  ['Where', 'The hedge behind the house'],
  ['When', 'A little after seven'],
  ['Checked', 'Waiting for a second birder'],
]

const FAQ_TEASER = [
  'Is BioMap free?',
  'Where can I get the app?',
  'Do I need an internet connection to identify a bird?',
  'Who can see my photos and location?',
].map(q => FAQ.find(item => item.q === q)).filter(Boolean)

export default function LandingPage() {
  usePageMeta('/')
  return (
    <div className="home">
      <SiteHeader />

      <main id="main">
        <section className="hero night">
          <Flock className="hero-flock" />
          <div className="wrap hero-copy">
            <h1 className="display">
              <em className="hero-look">Look up.</em>
              <span className="hero-line">Every bird you see becomes data that matters.</span>
            </h1>
            <p className="hero-sub">
              Snap a photo or record a call. The community verifies it, and a live map of the whole flock takes shape.
            </p>
            <div className="hero-actions">
              <a href="#waitlist" className="btn-primary px-6 py-3">Join the waitlist</a>
              <Link to="/map" className="link-more">Open the live map</Link>
              <NameStoryLink className="hero-story" />
            </div>
          </div>
        </section>

        <section className="wrap band fact">
          <div>
            <h2 className="display h-large">One bird is a small fact. <em>A place, a time, a name.</em></h2>
            <p className="lede">
              BioMap turns everyday sightings into a living, self-improving dataset: identified on your phone, verified
              by a community, and mapped for everyone.
            </p>
          </div>
          <figure className="record">
            <dl>
              {RECORD.map(([label, value]) => (
                <div key={label}>
                  <dt>{label}</dt>
                  <dd>{value}</dd>
                </div>
              ))}
            </dl>
            <figcaption>An example record, not a real sighting.</figcaption>
          </figure>
        </section>

        <section className="wrap band">
          <h2 className="display h-large">How a sighting <em>travels.</em></h2>
          <ol className="steps">
            {STEPS.map((step, i) => (
              <li key={step.title}>
                <span className="step-number display" aria-hidden="true">{i + 1}</span>
                <h3 className="display">{step.title}</h3>
                <div>
                  <p>{step.body}</p>
                  <p className="step-links">
                    {step.links.map(l => <Link key={l.to} to={l.to} className="link-more">{l.label}</Link>)}
                  </p>
                </div>
              </li>
            ))}
          </ol>
        </section>

        <section className="chorus night">
          <div className="wrap">
            <p className="display chorus-line">A thousand of them <em>move like a single thought.</em></p>
            <div className="chorus-foot">
              <p>
                Migration, range, the first swallow of the year: they show up when many people write down what they saw.
              </p>
              <Link to="/map" className="btn-primary px-6 py-3">See the live map</Link>
            </div>
          </div>
        </section>

        <section id="waitlist" className="wrap band join">
          <div>
            <h2 className="display h-large">The world keeps a diary. <em>You are its handwriting.</em></h2>
            <p className="lede">
              The beta is rolling out gradually through TestFlight. Leave your iCloud email and we’ll send an invite as
              soon as a spot opens up.
            </p>
          </div>
          <div>
            <h3 className="display join-title">Join the waitlist</h3>
            <WaitlistForm idPrefix="waitlist-hero" />
          </div>
        </section>

        <section className="wrap band faq">
          <div>
            <h2 className="display h-medium">Common questions</h2>
            <p className="mt-6"><Link to="/faq" className="link-more">Read them all</Link></p>
          </div>
          <div>
            {FAQ_TEASER.map(item => (
              <details key={item.q}>
                <summary><h3>{item.q}</h3></summary>
                <p>{item.a}</p>
              </details>
            ))}
          </div>
        </section>
      </main>

      <SiteFooter />
    </div>
  )
}
