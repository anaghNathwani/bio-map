import { initializeApp } from 'firebase/app'
import { getFirestore, collection, getDocs, orderBy, limit, query, addDoc, serverTimestamp, doc, getDoc } from 'firebase/firestore'

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID,
  appId: import.meta.env.VITE_FIREBASE_APP_ID,
}

const app = initializeApp(firebaseConfig)
export const db = getFirestore(app)

// Photos and recordings live inside the sighting documents as base64 (up to ~900 KB each) and the
// web SDK cannot leave fields out of a query, so the map list goes through Firestore's REST API,
// which can. Loading the whole collection with getDocs cost ~140 MB per map visit.
const LIST_FIELDS = [
  'latitude', 'longitude', 'mediaType', 'topSpecies', 'aiSpeciesSuggestion', 'aiConfidence',
  'annotationCount', 'notes',
]

export async function fetchSightings(maxResults = 500) {
  const { projectId, apiKey } = firebaseConfig
  const res = await fetch(
    `https://firestore.googleapis.com/v1/projects/${projectId}/databases/(default)/documents:runQuery?key=${apiKey}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        structuredQuery: {
          from: [{ collectionId: 'sightings' }],
          select: { fields: LIST_FIELDS.map(fieldPath => ({ fieldPath })) },
          orderBy: [{ field: { fieldPath: 'createdAt' }, direction: 'DESCENDING' }],
          limit: maxResults,
        },
      }),
    }
  )
  if (!res.ok) throw new Error(`Firestore query failed: ${res.status}`)
  const rows = await res.json()
  // REST wraps each value in its type ({ doubleValue: 1.5 }); integers arrive as strings.
  const plain = v => ('integerValue' in v ? Number(v.integerValue) : Object.values(v)[0])
  return rows.filter(r => r.document).map(({ document: d }) => ({
    id: d.name.split('/').pop(),
    ...Object.fromEntries(Object.entries(d.fields || {}).map(([k, v]) => [k, plain(v)])),
  }))
}

const mediaCache = new Map()

/** One sighting's photo or recording, fetched when its pin is opened. */
export function fetchSightingMedia(id) {
  if (!mediaCache.has(id)) {
    const request = getDoc(doc(db, 'sightings', id)).then(snap => {
      const { photoURL, thumbnailURL, audioURL } = snap.data() || {}
      return { photoURL, thumbnailURL, audioURL }
    })
    request.catch(() => mediaCache.delete(id))
    mediaCache.set(id, request)
  }
  return mediaCache.get(id)
}

/**
 * Writes a "Join the waitlist" signup. Write-only from the client (see
 * firestore.rules — no one can read this collection back, including other
 * visitors); ml_pipeline/notify_waitlist_signups.py is the only thing that
 * ever reads it, via the Admin SDK on a schedule, to email new signups.
 */
export async function submitWaitlistSignup({ email, name = '', source = 'website' }) {
  await addDoc(collection(db, 'waitlist'), {
    email: email.trim().toLowerCase(),
    name,
    source,
    notified: false,
    createdAt: serverTimestamp(),
  })
}

/** Public bug tracker rows (see firestore.rules `bugTracker` and ml_pipeline/sync_bug_tracker.py). */
export async function fetchBugTracker() {
  const snap = await getDocs(query(collection(db, 'bugTracker'), orderBy('reportedAt', 'desc'), limit(200)))
  return snap.docs.map(d => {
    const x = d.data()
    const ms = t => (t && t.toMillis ? t.toMillis() : null)
    return { id: d.id, title: x.title, appVersion: x.appVersion, reportedAt: ms(x.reportedAt), notedAt: ms(x.notedAt), fixedAt: ms(x.fixedAt) }
  })
}
