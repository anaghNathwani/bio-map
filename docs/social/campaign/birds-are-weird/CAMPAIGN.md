# "Birds are weird."

A follower-growth campaign. Unlike "Look up." (a quiet brand film that never mentions the app), this one is built to be
**saved, sent and guessed at**, because those are the actions that make Instagram show a Reel to people who don't follow you yet.
How to run it, week by week, is in `../../plans/GROWTH_PLAYBOOK.md`. This file is the creative.

**The idea:** birds are stranger than people think, and everything we say about them is true. People share a surprising fact
with the one friend who'd love it, and follow the account that keeps supplying them.
**The line:** *Birds are weird.*
**The promise to the audience:** every claim is checked (see Sources). Being reliably right about birds is the brand.

## The formats (one engine, three shapes)

| Format | What it is | Why it grows | Files |
|---|---|---|---|
| **Fact** | One surprising, true line, then the detail, then "True." | Send to a friend; save for later | `posters/02-06`, Reel 01 |
| **Name that bird** | Three text clues, a pause to guess, then the answer | Comments (people guess), replays, shares | `posters/07-08`, Reels 02-03 |
| **Hero / pinned** | "Birds are weird." with the mark | Profile grid anchor | `posters/01` |

All are produced from the `FACTS` and `QUIZZES` lists in `../../tools/campaign/build_weird.py`. Add an entry, run
`python3 build_weird.py`, and the poster and Reel scene appear. One new fact = about ten minutes including fact-checking.

## What's here

| Folder | Contents |
|---|---|
| `posters/` | 8 posters, each in 4x5 (feed, 1080x1350) and `-story` (1080x1920): 01 hero, 02-06 facts, 07-08 quizzes |
| `reels/` | 01 five facts that sound fake (24 s), 02 name that bird: cardinal (19 s), 03 name that bird: hummingbird (19 s) |
| `captions.md` | caption, first comment and hashtags for every piece |

## Look and sound

Black, stippled and typographic, the same look as the "Something lurks around the corner" posters (`../lurks/`): the bird mark drawn
in dots, viewfinder brackets, a wall, dotted paths, white Fraunces on black. Each fact has its own motif (a crow's face in
brackets, a hummingbird with chevrons trailing backward, a bird with a closed eye over a dotted sea, a dotted godwit arc, seven
birds for a parliament). The quizzes show the bird half hidden behind the wall; the wall lifts on the reveal. Engine and motifs
live in `../../tools/campaign/dark.py`. Reels use a short pad,
a pluck on each scene change and a few synthesized chirps (stylised, not recordings of real birds, and never presented as the
bird in the quiz). No stock footage, no photos, nothing to license.

## Voice

Plain, a little dry, never "OMG". The fact does the work. Short sentences. "True." is the stamp. No exclamation marks, no emoji
strings, no "you won't BELIEVE". Don't say "scientists say" without a source; say what was found, by whom, in Sources below.

## Rules

1. **No fact ships without a source** in the table below, and wording must not claim more than the source does (hedge:
   "studies show", "tracked by satellite", "about").
2. **No real-bird claims from synthesized audio.** The chirps are decoration only.
3. Not about the app: nothing here claims features, accuracy or availability. The bio link and pinned post do that job
   (see the playbook). The sign-off is the bird mark and BioMap.
4. Don't use photos of birds you don't own the rights to. Posters are type-only on purpose; when you add photos, use your own,
   a tester's with written permission, or CC0/public-domain sources and credit them.

## Sources (check again before posting; things get revised)

| Claim | Where to verify |
|---|---|
| Crows recognise individual human faces and remember them for years | Marzluff et al., University of Washington crow-mask studies (search: "Marzluff crows recognize faces") |
| Hummingbirds are the only birds capable of sustained backward flight | Cornell Lab of Ornithology, All About Birds, hummingbird flight |
| Great frigatebirds sleep in short bursts in flight | Rattenborg et al., *Nature Communications*, 2016 ("Evidence that birds sleep in mid-flight") |
| Bar-tailed godwit nonstop flight over 11,000 km | Gill et al., 2009, *Proc. R. Soc. B*; USGS/Alaska Science Center tracking reports. Records are re-set, so keep it "more than 11,000 km" |
| Owls: parliament; crows: murder; flamingos: flamboyance | Merriam-Webster / Cornell Lab (collective nouns) |
| Cardinal: male red, female tan with red; both sexes sing; state bird of seven states | Cornell Lab, All About Birds, Northern Cardinal; state-bird lists (IL, IN, KY, NC, OH, VA, WV) |
| Ruby-throated hummingbird: about penny weight, heart rate over 1,000/min, Gulf of Mexico crossing (~500 miles) | Cornell Lab, All About Birds, Ruby-throated Hummingbird |

## Extending it

- More facts and quizzes: add to the lists in `build_weird.py`. Good rule: a fact a non-birder would repeat at dinner.
- Seasonal: migration facts in spring/autumn, dawn-chorus facts in May, owl facts near Halloween.
- Real sightings: when testers have posted real ones, run "Name that bird" on a tester's photo (with permission) and credit them.
