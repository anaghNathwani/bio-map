import React, { useEffect, useState } from 'react'
import { fetchSightingMedia } from '../firebase.js'
import './SightingPopup.css'

function speciesName(s) {
  return s.topSpecies || s.aiSpeciesSuggestion || 'Unknown bird'
}

function ebirUrl(species) {
  return `https://ebird.org/search?q=${encodeURIComponent(species)}`
}
function wikiUrl(species) {
  return `https://en.wikipedia.org/wiki/${encodeURIComponent(species.replace(/ /g, '_'))}`
}
function aabUrl(species) {
  return `https://www.allaboutbirds.org/guide/${encodeURIComponent(species.replace(/ /g, '_'))}`
}

export default function SightingPopup({ sighting: s, onClose }) {
  const name = speciesName(s)
  const isAudio = s.mediaType === 'audio'
  const conf = s.aiConfidence ? Math.round(s.aiConfidence * 100) : null

  // The list carries no media; App keys this component by sighting id.
  const [media, setMedia] = useState(null)
  useEffect(() => {
    let open = true
    fetchSightingMedia(s.id)
      .then(m => open && setMedia(m))
      .catch(() => open && setMedia({ failed: true }))
    return () => { open = false }
  }, [s.id])
  const photo = media?.thumbnailURL || media?.photoURL
  const status = !media ? 'Loading…' : media.failed ? 'Couldn’t load' : null

  return (
    <div className="sighting-popup">
      <button className="sighting-popup-close-btn" onClick={onClose}>✕</button>

      {!isAudio && photo ? (
        <img src={photo} alt={name} className="sighting-popup-photo" />
      ) : (
        <div className="sighting-popup-audio-placeholder">
          {isAudio ? '🎙️' : '🐦'}
          {status && <span className="sighting-popup-status">{status}</span>}
        </div>
      )}

      {isAudio && media?.audioURL && (
        <audio controls className="sighting-popup-audio-player">
          <source src={media.audioURL} />
        </audio>
      )}

      <div className="sighting-popup-body">
        <div className="sighting-popup-species">{name}</div>

        <span className={`sighting-popup-badge ${isAudio ? 'sighting-popup-badge--audio' : 'sighting-popup-badge--photo'}`}>
          {isAudio ? '🎙 Audio' : '📷 Photo'}
        </span>

        {conf && <div className="sighting-popup-meta">AI confidence: {conf}%</div>}
        <div className="sighting-popup-meta">📍 {s.latitude.toFixed(4)}, {s.longitude.toFixed(4)}</div>
        {s.annotationCount > 0 && (
          <div className="sighting-popup-meta">💬 {s.annotationCount} annotation{s.annotationCount !== 1 ? 's' : ''}</div>
        )}
        {s.notes && <div className="sighting-popup-meta sighting-popup-meta--notes">"{s.notes}"</div>}

        {name !== 'Unknown bird' && (
          <div className="sighting-popup-links">
            <a href={wikiUrl(name)} target="_blank" rel="noreferrer" className="sighting-popup-link">Wikipedia</a>
            <a href={ebirUrl(name)} target="_blank" rel="noreferrer" className="sighting-popup-link">eBird</a>
            <a href={aabUrl(name)} target="_blank" rel="noreferrer" className="sighting-popup-link">AllAboutBirds</a>
          </div>
        )}
      </div>
    </div>
  )
}
