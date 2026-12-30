# BioMap social (everything marketing lives here)

Start with **`STATUS.md`** (what exists and whether it has been posted) and **`plans/NEXT_CAMPAIGN.md`** (what to do next).

```
docs/social/
├── README.md              this map
├── STATUS.md              ship tracker: one line per finished asset (tools/make_status.py refreshes it)
├── plans/                 strategy docs
│   ├── SOCIAL_PLAN.md       channels, voice, 4-week calendar
│   ├── INSTAGRAM_PLAN.md    account setup, posting schedule, how to post each type
│   ├── CAMPAIGN.md          the "Look up." brand campaign (rules, voice, how it is made)
│   ├── NEXT_CAMPAIGN.md     what to run after "Something is around the corner"
│   └── GROWTH_PLAYBOOK.md   how to grow followers organically (cadence, hooks, collabs, metrics, 30/60/90)
├── instagram/             FINISHED Instagram assets
│   ├── captions.md          caption, hashtags, first comment for the Reels and carousels
│   ├── reels/               12 feature Reels (+ covers/)
│   ├── carousels/           3 swipe posts
│   ├── stories/             question/poll backgrounds
│   ├── profile/             profile picture + highlight covers
│   └── announcements/       rebrand/ (BirdMap is now BioMap) and testflight/ (rename + "TestFlight is live"), each with its caption
├── campaign/              FINISHED campaigns ("Look up." and lurks are brand pieces; see plans/CAMPAIGN.md)
│   ├── look-up/             film/ (4 cuts), posters/ 01-05, vo/ (narration)
│   ├── lurks/               posters/ 06-08 + reels/ (breaking free, the 1.8.5 announcement); see lurks/CAMPAIGN.md
│   └── birds-are-weird/     the follower-growth campaign: posters/ (8), reels/ (3), CAMPAIGN.md, captions.md
├── posts/                 copy/paste text for Bluesky, Mastodon, Reddit, HN, LinkedIn, Dev.to, YouTube, outreach
├── share-images/          1200x675 images used by posts/
└── tools/                 the generators (source, not output)
    ├── instagram/           build.py (reels, carousels, stories, profile, rebrand), genz.py, audio.py, evolve.py, final_ad.py, testflight.py, src/ (html + fonts)
    └── campaign/            build_campaign.py (film + posters 01-05), build_lurk.py / _flock.py / _closer.py (06-08), vo.py, score.py, flock.js, src/
```

## Rebuilding things

Run from the generator's folder; they write into the finished folders above. They need Google Chrome (Playwright) and ffmpeg.

| To change | Run |
|---|---|
| Any Instagram Reel / carousel / story / profile art | `cd tools/instagram && python3 build.py [reels\|genz\|rebrand\|carousels\|stories\|profile]` |
| TestFlight / rename announcement Reels | `cd tools/instagram && python3 testflight.py` / `evolve.py` / `final_ad.py` |
| "Look up." film or posters 01-05 | `cd tools/campaign && python3 build_campaign.py [posters\|film]` |
| Posters 06, 07, 08 | `cd tools/campaign && python3 build_lurk.py` / `build_lurk_flock.py` / `build_lurk_closer.py` |
| Lurks Reels (breaking free, 1.8.5 announcement) | `cd tools/campaign && python3 build_lurk_reels.py [free\|announce]` |
| 1.8.5 rock montage (needs clips in `campaign/lurks/footage/`) | `cd tools/campaign && python3 build_lurk_montage.py [--preview 20]` |
| "Birds are weird." posters and Reels | `cd tools/campaign && python3 build_weird.py [posters\|reels]` (add facts/quizzes to the lists at the top) |

## House rules

- Brand campaign pieces (`campaign/`) never mention the app, its features or availability. Sign-off is the bird mark and BIOMAP.
- Never present the map's labelled SAMPLE sightings as real activity.
- Don't put real people, unblurred internal screens or version numbers in a poster (08 uses a blurred screenshot: keep
  `tools/campaign/src/assets/testflight-blurred.png`, never the original).
- Naming: `NN-slug` (zero-padded order), `-4x5` / `-story` / `-9x16` / `-16x9` for the format.
