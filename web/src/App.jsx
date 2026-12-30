import React, { useEffect, useRef, useState, useCallback } from 'react'
import L from 'leaflet'
import 'leaflet'
import 'leaflet/dist/leaflet.css'
import 'leaflet.markercluster/dist/MarkerCluster.css'
import 'leaflet.markercluster/dist/MarkerCluster.Default.css'
import FilterBar from './components/FilterBar.jsx'
import SightingPopup from './components/SightingPopup.jsx'
import BioLoader from './components/BioLoader.jsx'
import birdMark from './assets/bird-mark.svg'
import { fetchSightings } from './firebase.js'
import usePageMeta from './lib/pageMeta.js'
import './App.css'

// Each refresh costs one Firestore read per sighting, out of 50,000 free a day.
const REFRESH_MS = 5 * 60 * 1000

const photoIcon = L.divIcon({
  html: `<div class="marker-dot marker-dot--photo"></div>`,
  className: '',
  iconSize: [14, 14],
  iconAnchor: [7, 7],
})

const audioIcon = L.divIcon({
  html: `<div class="marker-dot marker-dot--audio"></div>`,
  className: '',
  iconSize: [14, 14],
  iconAnchor: [7, 7],
})

export default function App() {
  usePageMeta('/map')
  const mapRef = useRef(null)
  const leafletRef = useRef(null)
  const clusterRef = useRef(null)
  const markersRef = useRef({})
  const [sightings, setSightings] = useState([])
  const [filtered, setFiltered] = useState([])
  const [selected, setSelected] = useState(null)
  const [count, setCount] = useState(0)
  const [loaded, setLoaded] = useState(false)

  // Init map
  useEffect(() => {
    if (leafletRef.current) return
    const map = L.map(mapRef.current, { center: [39.5, -98.35], zoom: 4 })
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://openstreetmap.org">OpenStreetMap</a>',
      className: 'map-tiles',
    }).addTo(map)

    // Dark tile overlay
    map.getContainer().style.filter = 'brightness(0.85) saturate(1.1)'

    leafletRef.current = map

    // Use plain L.LayerGroup since MarkerCluster may not be available as ESM
    let cluster
    try {
      // eslint-disable-next-line no-undef
      cluster = L.markerClusterGroup({ chunkedLoading: true })
    } catch {
      cluster = L.layerGroup()
    }
    cluster.addTo(map)
    clusterRef.current = cluster

    return () => { map.remove(); leafletRef.current = null }
  }, [])

  // Fetch sightings from Firestore
  const loadSightings = useCallback(async () => {
    try {
      const data = await fetchSightings(500)
      setSightings(data)
      setCount(data.length)
      return true
    } catch (e) {
      console.warn('Firestore fetch failed:', e)
      return false
    } finally {
      setLoaded(true)
    }
  }, [])

  useEffect(() => {
    // Only a successful load counts as fresh, so a failed one is retried on the next tick.
    let last = 0
    let busy = false
    const load = async () => {
      busy = true
      if (await loadSightings()) last = Date.now()
      busy = false
    }
    const refreshIfStale = () => {
      if (!busy && !document.hidden && Date.now() - last >= REFRESH_MS) load()
    }
    load()
    const interval = setInterval(refreshIfStale, 30000)
    document.addEventListener('visibilitychange', refreshIfStale)
    return () => {
      clearInterval(interval)
      document.removeEventListener('visibilitychange', refreshIfStale)
    }
  }, [loadSightings])

  // Sync markers when filtered list changes
  useEffect(() => {
    if (!clusterRef.current) return
    const cluster = clusterRef.current
    cluster.clearLayers()
    markersRef.current = {}

    filtered.forEach(s => {
      const icon = s.mediaType === 'audio' ? audioIcon : photoIcon
      const marker = L.marker([s.latitude, s.longitude], { icon })
      marker.on('click', () => setSelected(s))
      cluster.addLayer(marker)
      markersRef.current[s.id] = marker
    })
  }, [filtered])
  return (
    <div className="app">
      <h1 className="sr-only">BioMap live bird sighting map</h1>
      <header className="app-header">
        <div>
          <div className="app-logo"><img src={birdMark} alt="" width="22" height="22" style={{ filter: "invert(1)" }} /> BioMap</div>
          <div className="app-subtitle">Live community bird sightings</div>
        </div>
        <FilterBar sightings={sightings} onFiltered={setFiltered} />
        <div className="app-badge">{count} sightings</div>
      </header>

      <div className="map-container">
        <div ref={mapRef} className="map" />

        {!loaded && (
          <div className="map-loading">
            <BioLoader size={150} />
          </div>
        )}

        <div className="legend">
          <div className="legend-title">Sighting type</div>
          <div className="legend-row"><div className="legend-dot legend-dot--photo" /> Photo</div>
          <div className="legend-row"><div className="legend-dot legend-dot--audio" /> Audio</div>
        </div>

        {selected && (
          <SightingPopup key={selected.id} sighting={selected} onClose={() => setSelected(null)} />
        )}
      </div>
    </div>
  )
}
