# "Something lurks around the corner."

A teaser arc in the black, stippled look. Each piece moves the thing a little closer to the light, then it gets out.

| # | Piece | What happens | Build |
|---|---|---|---|
| 06 | `posters/06-lurks-*` | A microbe (the loader's Paramecium outline) half hidden behind a wall | `tools/campaign/build_lurk.py` |
| 07 | `posters/07-lurks-flock-*` | A flock peeks out; three are caught in viewfinder brackets | `build_lurk_flock.py` |
| 08 | `posters/08-lurks-closer-*` | A "Waiting for Review" card (version number blurred) tucked behind the wall | `build_lurk_closer.py` |
| R1 | `reels/01-breaking-free.mp4` (13.5 s) | The bird behind the wall presses, the wall cracks and bursts, the dots re-form as the bird mark: "Not anymore." | `build_lurk_reels.py free` |
| R2 | `reels/02-biomap-1-8-5-announcement.mp4` (~50 s) | The same break-out, then "BioMap 1.8.5" and twelve things it does, then "Look closer." | `build_lurk_reels.py announce` |

| R3 | `reels/03-biomap-1-8-5-montage.mp4` (~57 s) | The announcement again as a rock montage: stock bird footage in black-and-white, cut on the beat of an original synthesized rock track, with the dots and kinetic type on top | `build_lurk_montage.py` (footage in `footage/`, see `footage/SOURCES.md`) |

**Running order:** 06, 07, 08 over a week or two, then R1 the day before, then R2 (the payoff) on release day. Post 08 only while a
build is really waiting for review; post R2 only when 1.8.5 can actually be installed.

## The 1.8.5 announcement: what it says (and where each line comes from)

All twelve lines come from `CLAUDE.md` (the current code). **Check each against the build you ship**; edit `FEATURES` in
`tools/campaign/build_lurk_reels.py` and re-run `python3 build_lurk_reels.py announce` to change, remove or reorder any.

| # | On screen | Source in the project |
|---|---|---|
| 1 | Point. Shoot. It names the bird. / Photo ID runs on your phone. | On-device photo classifier (`BirdClassifier`) |
| 2 | Hear a bird. Know the bird. / up to 30 s, on your phone, uses your location | On-device BirdNET + location model; 30 s cap in `uploadAudio` |
| 3 | More than one bird? It finds them all. | `MultiBirdDetector`, `AdditionalBirdsSection`, audio multi-species |
| 4 | Not sure? It says so. | Confidence floors; "says when it isn't sure" (`INSTAGRAM_PLAN.md`) |
| 5 | Birders check the AI. You make the call. | Right / Wrong / Unsure AI-review loop |
| 6 | Every sighting, on one map. | `SightingMapView`: one pin per place, tap for a list |
| 7 | Search it. Save it. | Map search over species/notes/usernames + place search; bookmarks (UserDefaults) |
| 8 | No signal? No problem. | `UploadQueue`: failed uploads persisted, flushed on next launch |
| 9 | A camera that feels native. | `CameraControls`: zoom bar, lens buttons, tap-to-focus |
| 10 | On your Home Screen and Lock Screen. | `BioMapWidgets` (widgets + two Lock Screen controls). **Confirm these are in 1.8.5.** |
| 11 | Climb the leaderboard. | `LeaderboardView` |
| 12 | Tell us what is missing. | `FeedbackView` (bug / feature report) |

No availability claim is made on screen. Add it in the caption when true ("Now on TestFlight", etc.).

## Caption drafts

**R1, Breaking free**
```
Something lurks around the corner. Not anymore.

#birds #birding #birdwatching #citizenscience
```

**R2, 1.8.5 announcement**
```
BioMap 1.8.5. Everything it does, in under a minute: photo and sound ID on your phone, several birds at once, a shared map, offline-safe uploads, widgets and more.

[Add where to get it: TestFlight link / waitlist, when it is true.]

#birds #birding #birdwatching #citizenscience #birdID
```

## Rules

Black and white only, no photos. The bird mark is the only character. The break-out is a metaphor: nothing is violently shattered
on screen except the wall. The campaign rule from "Look up." (no features) is **lifted for R2 by request**; R1 and the posters
06-08 still keep to "the thought, not the product".
