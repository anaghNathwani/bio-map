# Stock footage for the 1.8.5 montage

Drop the clips here (`.mp4`/`.mov`, vertical or horizontal, HD is plenty), then run
`cd ../../../tools/campaign && python3 build_lurk_montage.py`. The build grades them to black and white, so colour doesn't matter.

**Licence:** Pexels Licence (free for commercial use, attribution not required; not for resale as standalone clips). Terms: https://www.pexels.com/license/
Re-check each clip's page when you download it. Credit is optional but kind; list what you used below.

## Used (downloaded 2026-11-21 from Pexels, the file each clip page offers)

| File | Clip page | Creator | Size |
|---|---|---|---|
| 01-flock-vertical.mp4 | https://www.pexels.com/video/flock-of-birds-flying-7235788/ | Mariam Antadze | 10 MB |
| 02-sunset-birds-vertical.mp4 | https://www.pexels.com/video/vertical-shot-of-birds-flying-11342916/ | Vasilis Karkalas | 9 MB |
| 03-hummingbird-feeder-vertical.mp4 | https://www.pexels.com/video/close-up-view-of-bird-drinking-water-13316160/ | Viktoria B. | 18 MB |
| 04-hummingbird-slowmo.mp4 | https://www.pexels.com/video/humming-bird-2402370/ | K (Kelly) | 14 MB |
| 05-bird-foliage-vertical.mp4 | https://www.pexels.com/video/beautiful-bird-perched-in-forest-foliage-31280335/ | Soonam Wooeser | 16 MB |
| 06-bird-branch-vertical.mp4 | https://www.pexels.com/video/close-up-of-bird-perched-on-branch-37491072/ | Gizem Gokce | 3 MB |
| 07-eagle.mp4 | https://www.pexels.com/video/eagle-flying-freely-4438384/ | Ton Souza | 87 MB |
| 08-binoculars.mp4 | https://www.pexels.com/video/man-looking-through-binoculars-10431445/ | Ron Lach | 14 MB |
| 09-aerial-flock.mp4 | https://www.pexels.com/video/birds-flying-18217550/ | Manoo Media | 10 MB |
| 10-sparrow.mp4 | https://www.pexels.com/video/close-up-of-bird-13869508/ | Justin Stretch | 15 MB |

`cuts.json` says which clip (and where in it) each feature in the montage uses. Edit it to reshuffle.
Clip 08 shows an identifiable person; it is licensed like the others, but drop it if you'd rather not feature a face.
The footage folder is ~200 MB: consider keeping it out of git (add `docs/social/campaign/lurks/footage/*.mp4` to `.gitignore`).
