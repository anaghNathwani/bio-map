# Changelog

All notable changes to BioMap are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

> Entries below referencing the ML training pipeline, `train.py`, or EfficientNet-B0 describe the original REST/Postgres-backed design, not the live Firebase-based app (see `CLAUDE.md`). The live app's actual training policy and trigger mechanism are documented in `docs/ML_PIPELINE.md`'s "Our in-house training policy" — a 500-annotation trigger now runs live via `ml_pipeline/check_training_trigger.py`, superseding the "webhook-triggered retraining" item below, which was never built under that name.

---

## [Unreleased]

**Version 2.0 Lite (build 8).** App Store version `2.0`; Profile > About shows "2.0 Lite (8)". The entries marked build 6 below ship in this build.

### Added (build 6)
- **Rapid submitting and offline queue.** Submit no longer opens the AI review sheet or a "Submitted" alert: the screen is ready for the next photo or recording, and the review is an optional card in the page. With no signal, sightings wait in the queue and send in order when it returns; connection errors never mark one as failed. A background task (`BackgroundUpload`, needs network) can send them while the app is closed, when iOS schedules it. A photo submitted before identification finished is identified as it uploads, and a slow identification can no longer land on the next photo.
- **Upload queue.** Submitting a photo or sound now saves it to a queue and returns at once, so you can take the next photo or browse the map while earlier ones send. A pill above the tab bar (every tab) shows "Uploading", "Waiting for connection", "Retrying" or "needs attention", and opens a list where each item can be retried or removed. The queue is saved to disk (`UploadManager`, replacing the unused `UploadQueue`), sends one at a time, oldest first, retries with a growing delay (5 s up to 5 min, 6 attempts), and also tries again when the network returns, when the app comes to the foreground, and when you sign in. Each sighting is created under an id chosen up front and creation is idempotent, so a retry can't duplicate it. The AI review card and annotation form still appear straight after Submit; an annotation written before the sighting has sent is kept with it and sent right after. This also fixes a bug where the post-upload review attached annotations to an id that was never the sighting's real document id. Audio that couldn't be identified on the device no longer waits 45 s for the server. Checked with a fake uploader on the simulator (order, retry, permanent failure, annotations, restart, signed-out); not yet on a real device or against live Firebase.
- **Report button** (App Store guideline 1.2): a more menu on every sighting and on each annotation (not your own) opens a report sheet (reason, optional detail, and an option to hide that person's content on this device). Reports go to a write-only `reports` collection (new rule in `firestore.rules`) and are emailed to the operator by `ml_pipeline/notify_waitlist_signups.py`. Hidden users are filtered from the map, lists, saved sightings, annotations and leaderboard; Profile > Blocked users undoes it. **Needs `firebase deploy --only firestore`**, and the Terms and Support pages updated to match.
- **Delete Account** (Profile > Delete Account): re-confirms the password or Google sign-in, then deletes the account, the sightings it posted, the annotations it wrote (including on other people's sightings), the profile, and local data. Needed for App Store guideline 5.1.1(v). **Needs `firebase deploy --only firestore`** (new collection-group annotations rule and index) for the annotation step; see `docs/ACCOUNT_DELETION.md`. Terms, Privacy and Support pages updated to match.
- **Terms of Service rewritten and shown at onboarding.** 22 sections covering eligibility (13+), your content and the license granted, community rules, wildlife safety, identification disclaimers, messaging, moderation, warranty disclaimer, limitation of liability, indemnity, governing law (California) and Apple's required clauses. One source (`web/src/content/terms.js`) feeds the website `/terms` page and the app (`npm run terms:swift` regenerates `Views/Onboarding/TermsText.swift`). The app shows `TermsAcceptanceView` full screen after sign-in until the account has accepted the current `TERMS_VERSION`: two explicit ticks (age; read and agree) and an agree button that stays off until both are set, plus "Decline and sign out". Acceptance is stored on the device and as `termsAcceptedVersion` / `termsAcceptedAt` on `users/{uid}`. Bump `TERMS_VERSION` to make everyone re-accept. This is a drafted starting point, not legal advice.

- **Live View** (Photo tab, "Live View"): the camera with a green, pixelated, terminal-style box and tag on every bird in frame; tap a bird to pick it out and see its confidence. Where the birds are comes from the bundled YOLOv3-Tiny COCO "bird" detector (`ML/Bundled/BundledBirdDetector.mlmodel`, 35 MB, same model as `ml_pipeline/output_detector`), run about 5 times a second with `.scaleFit` (stretching a portrait frame into the model's square found no birds in testing); which species comes from the photo classifier on a crop of each followed bird about once a second, voted over time. Nothing is recorded, saved or uploaded: no audio, no photo or movie output, no network. New code: `ML/LiveBirdScope.swift`, `Views/Camera/LiveScopeView.swift`. Checked on the simulator with stills (a two-bird landscape and a portrait frame: both birds found and named, 89-95%); the live camera path has not been run on a real device.

### Fixed (build 6)
- **Loading screen showed only the bird:** with Reduce Motion on, `BioLoader` held a still bird. It now cross-fades through all ten organisms (iOS `BioLoaderTimeline`, web `BioLoader.jsx`). Checked by `ios/BioMap/Tools/BioLoaderCheck/run.sh`.
- **Map always opened on San Francisco:** the map now follows the user's location once permission and a fix arrive, and stops following after the user pans or opens a sighting.
- **Multiple birds in one frame:** the Tier 2 detector was never published, so the app used the saliency fallback, which found no extra species in 160 test frames. `MultiBirdDetector` now classifies sliding windows and aggregates species. On 320 composite frames, all birds found: pairs 0% -> 96%, triples 0% -> 100%, unequal sizes 0% -> 65%; about 0.06 wrong extra species per single-bird photo. Eval tools in `ml_pipeline/multibird_eval/`. Not yet tested on a real device.
- Bug tracker page now shows times (PT); `sync_bug_tracker.py` gained `--only`, `--at`, `--tz`.

### Added (not yet released)
- **Sunrise/sunset glare:** exposure drag after tap-to-focus in the camera. A pre-processing glare correction (`GlareCorrector`) was
  built and then switched off: it helped on simulated glare but not on 1,349 real photos (see `docs/ML_PIPELINE.md` and
  `docs/GLARE_WEIGHT_PROGRAMMING.md`).

### Planned (not built yet)
- Species autocomplete via a curated species list endpoint
- Annotation offline queue (mirrors the sighting upload queue)
- Layer-freezing strategy in ML pipeline for small-dataset training runs
- ~~Webhook-triggered retraining when annotation count crosses a threshold~~ — superseded: a polling-based trigger (not a webhook) now runs live every 20 minutes, see `docs/ML_PIPELINE.md`

---

## TestFlight releases (the shipping iOS versions)

The `[1.1.0]` and `[1.0.0]` entries further down were written during the original REST-backend design, before any public
release. These are the versions testers actually receive (set in `ios/BioMap/project.yml`; see `docs/TESTFLIGHT.md`).

### 1.1 (build 5), 1.1 (build 4): beta
- **Widgets:** home screen (small, medium) and Lock Screen (circular, rectangular, inline) widgets showing the community
  sighting count, plus two Lock Screen corner controls (iOS 18+): "Photograph a bird" and "Record a bird call".
- **Fix (build 5):** the Lock Screen controls did nothing when tapped. Their intents now live in the app target as well as the
  widget extension, and the app reads a hand-off so it opens straight to the camera or recorder.
- **Camera:** native-style zoom (lens buttons, pinch 0.5× to 15×, smooth ramps, haptics), tap-to-focus, native shutter.
- **Feedback:** Profile → "Report a bug or suggest a feature", stored in the `feedback` collection.
- **Deep links:** `com.biomap.app://photo | sound | map`.
- **Design:** Apple-style system look in the app and on the website; new bird-to-microbe loading animation; new app icon.
- **Website:** inline waitlist in the hero (iCloud emails only), and a "Why we changed our name" popup.
- **Alerts:** the notifier now also emails new accounts with the total against the TestFlight cap.

### 1.0 (builds 1 to 3): first TestFlight builds
- Renamed BirdMap → BioMap (bundle ID `com.biomap.BioMap`), iPhone only, privacy manifest, 1024 px icon, App Store Connect
  record and TestFlight distribution.

---

## [1.1.0] — Battery & Performance Pass

### Changed

**iOS App — Battery optimisations**
- `CLLocationManager` accuracy reduced to `kCLLocationAccuracyHundredMeters` with a 50m `distanceFilter` — sufficient for bird sighting pins; avoids the power cost of full GPS lock
- GPS now starts and stops with the Report tab (`onAppear` / `onDisappear`) via `startLocationUpdates()` / `stopLocationUpdates()` — GPS hardware is off whenever the Report tab is not visible
- `AVCaptureSession.stopRunning()` called in `LiveCameraVC.viewWillDisappear` — camera hardware no longer keeps running after navigating back
- `VNCoreMLModel` is now cached per model version in `BirdClassifier`; only rebuilt when `ModelManager` signals a new version via `invalidateCache()` — previously recreated on every inference call
- CoreML inference moved to a dedicated `DispatchQueue` at `.userInitiated` QoS — no longer runs on the main actor
- `MLModel` cached in `ModelManager` per version string; only loaded from disk when the version changes
- `URLSession.shared` replaced with `batteryEfficientSession` (`waitsForConnectivity = true`, 60s timeout) in `APIClient` — avoids hammering the radio when offline
- Map region fetch debounced 600ms via `Task.sleep` + `Task` cancellation in `scheduleRegionLoad()` — rapid panning no longer triggers one network request per movement

**iOS App — Offline queue**
- `UploadQueue` converted from `class` + `NSLock` to `actor` for Swift 6 concurrency safety
- Pending uploads now stored as JPEG file paths in `caches/pending_uploads/` instead of base64-encoded strings in `UserDefaults` — eliminates 33% size inflation and CPU cost of base64 encode/decode
- Image files are deleted from disk after successful upload

**iOS App — Model management**
- Zip file deleted from disk after extraction to free storage
- After a model update, `ModelManager` invalidates both its own `MLModel` cache and `BirdClassifier.cachedVNModel` so the next inference immediately uses the new model

**iOS App — Reliability**
- All `URLRequest` construction now `throws` on invalid URL instead of force-unwrapping
- `APIClient` exposes typed `APIError` enum (`invalidURL`, `missingField`, `httpError`) and `checkStatus()` — HTTP 4xx/5xx are now thrown, not silently decoded as garbage
- All response field accesses use `guard let` instead of `!` force-unwraps

**Swift Package Manager**
- Added `Package.swift` with ZIPFoundation `>= 0.9.19` dependency
- `ModelManager.unzip()` now uses `FileManager.unzipItem(at:to:)` — replaces the old stub that always threw an error (model downloading was non-functional before this)

**Backend**
- `db.refresh(annotation)` added after commit in `annotations.py` so returned `id` reflects the DB-generated UUID
- Status code constant `status.HTTP_400_BAD_REQUEST` used in `auth.py` instead of raw integer
- Missing `__init__.py` added to `app/`, `app/models/`, `app/services/`
- ORM models imported in `main.py` so SQLAlchemy registers all tables
- `lifespan` handler added to run `create_all` on startup — tables are now created automatically

**ML Pipeline**
- `best_state` initialised to pre-training weights — prevents `None` crash if no epoch improves validation accuracy
- CoreML normalisation `scale` fixed to `1/255` with per-channel `bias = -mean/std` — previous formula `1/255/sum(std)/3` produced incorrect image preprocessing
- `fetch_training_data()` wrapped in `try/except` in `main()` with a meaningful error message

---

## [1.0.0] — Initial Release

### Added

**iOS App**
- User registration and login with JWT authentication
- Bird sighting capture via device camera (AVFoundation `AVCaptureSession`)
- Bird sighting capture from photo library (`UIImagePickerController`)
- Automatic GPS tagging of sightings via `CLLocationManager`
- Background offline upload queue — persists failed uploads across app restarts
- Interactive sighting map powered by SwiftUI MapKit
- Viewport bounding-box filtering — only loads sightings in current map view
- Sighting detail view with community annotations
- Species annotation form with behavior, age/plumage, and confidence fields
- Community leaderboard — top annotators ranked by annotation count
- On-device bird identification via CoreML + Vision framework
- Silent background model update — checks server version on launch, downloads if newer
- Profile tab with sign-out

**Backend (FastAPI)**
- JWT authentication — register and login endpoints
- Sighting upload — multipart photo upload with PostGIS geolocation storage
- Automatic thumbnail generation (400×400 JPEG) via Pillow
- Sighting list endpoint with PostGIS bounding box filter (`ST_Within`)
- Sighting detail endpoint with all annotations
- Annotation submission endpoint with species, behavior, confidence fields
- Leaderboard endpoint — top users by annotation count
- Model version endpoint — returns active model metadata
- Model download endpoint — returns presigned MinIO URL
- Model registration endpoint — called by ML pipeline on training completion
- Health check endpoint

**ML Pipeline**
- Automated data fetch from backend API
- Plurality-vote species label assignment per sighting
- EfficientNet-B0 fine-tuning with AdamW + CosineAnnealingLR
- CoreML export via `coremltools` with embedded class labels
- MinIO model upload and version registration
- CLI arguments for API URL, token, min-annotations threshold, epochs

**Infrastructure**
- Docker Compose stack: FastAPI + PostgreSQL/PostGIS + MinIO
- PostGIS spatial index on sightings table
- `init.sql` migration script
- `.env`-based configuration with sensible local defaults
