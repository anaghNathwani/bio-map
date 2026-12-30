# Website redesign: "Look up."

The old site copied Apple's marketing style (system font, grey tiles, blue pills). The new one uses BioMap's own brand,
the one already in `docs/social` ("Look up." posters): ink and paper, Fraunces and Geist, and the flock that settles
into the bird mark.

The warm paper and clay colours from those posters are left out on purpose: that look was tried on the site before and
rejected. This uses the film's black and white, plus one cardinal red.

## What we looked at (December 2026)

| Site | Works | Doesn't |
|---|---|---|
| [Rapha](https://www.rapha.cc) | One poster-like idea per screen, its own type | Auto-rotating hero |
| [Oatly](https://www.oatly.com) | Sounds and looks like nobody else: ruled grid, hard edges | Dense navigation, slow-loading tiles |
| [Birdbuddy](https://www.mybirdbuddy.com) | Shows the real output: a bird with its name on it | Sale banners and sticky bars compete with the content |
| [Patagonia](https://www.patagonia.com) | Plain, huge headline beside one strong picture | Privacy box covers the first screen |
| [RSPB](https://www.rspb.org.uk) | A brand shape and serif you'd recognise | Navigation wraps onto three lines, cookie wall |
| [Audubon](https://www.audubon.org) | Magazine-quality photography | Two donation asks before any content |
| [iNaturalist](https://www.inaturalist.org) | Clear sentence about what it is | Generic centred hero and icon row |
| [Haikubox](https://haikubox.com) | Calm and simple | Pale text on a pale photo is hard to read |

## Rules we took from that

1. One memorable thing: the live flock. Everything around it stays quiet.
2. Our own type, colour and voice, not a platform's.
3. Show what a sighting is (a species, a place, a time) instead of describing features in boxes.
4. High contrast, no text over busy pictures, no scroll-jacking, no pop-ups.
5. Navigation on one line; a menu button on phones.

## The plan

- **Brand system:** white, ink `#0b0b0b`, night `#000`, one cardinal red. Square edges and hard rules.
  Fraunces for headlines, Geist for text (both already in the repo, open licence).
- **Home page:** night hero with the flock and "Look up." → one sighting as a field record → how a sighting travels →
  night section for the map → waitlist → questions.
- **Every other page:** same header, footer, type and colour. Wording, links, routes and SEO data stay as they were.
- **Accessibility:** the flock is decorative, stands still for "reduce motion", and pauses off screen.
