# Growth playbook: how to "farm" followers (the legitimate way)

"Farming" here means building a **repeatable loop** that turns content into reach into followers, then doing it on a schedule.
It does **not** mean buying followers, bots, follow/unfollow, engagement pods or giveaway-for-follow spam. Those inflate a
number, tank reach (Instagram down-ranks accounts whose followers don't engage), risk the account, and give a citizen-science
app an audience that will never download or contribute. This repo's rules already say the same (`SOCIAL_PLAN.md`).

Platform features and numbers change. Anything marked **(verify)** is how Instagram worked when this was written; check it in
the app before building a habit on it.

## 0. The goal, in numbers you set yourself

Don't chase a headline follower count. Measure the loop:

| Metric | Where | Why it matters |
|---|---|---|
| **Sends per reach** (shares / reach) | Insights, per Reel | Strongest signal that a Reel should be shown to non-followers |
| **Follows per 1,000 reach** | Insights, per post: "follows" | The real conversion: viewers who became followers |
| **3-second hold / avg watch time** | Insights, per Reel | Did the hook work |
| **Saves per reach** | Insights | Evergreen value (facts, tips) |
| **Non-follower share of reach** | Insights, audience | Are you growing past the people you already have |

Run the first two weeks with no targets, just to get **your own baseline**. After that the target is "beat my own median by
a bit each fortnight", and "double down on the top quarter of posts". Invented benchmarks from the internet are noise at your size.

## 1. Position the account so strangers follow in one glance

- **Name field (searchable):** `BioMap | Bird Facts & ID` (the name field is indexed by search; put the keyword in it, **verify** length).
- **Bio (3 lines):** who it's for, what you get, what to do.
  `Weird, true facts about birds.` / `Citizen science for bird lovers.` / `New one every few days. Follow.`
  Don't promise a cadence you can't keep. Keep availability claims accurate (TestFlight/waitlist status, see the notes in `INSTAGRAM_PLAN.md`).
- **Link:** one link (the site or waitlist). Change it when the app status changes, and say so in a Story.
- **Pinned posts (3):** (1) the hero "Birds are weird." (who we are), (2) the best-performing fact Reel (proof), (3) the best
  "How it works" Reel (the product, for people who want it). Pins are your landing page.
- **Highlights:** Facts, Quizzes, How it works, Sightings. Covers are in `instagram/profile/`.
- **Grid:** keep the posters (black, stippled, serif) as a consistent tile and let Reels be the reach engine. A profile that looks
  like one thing converts.

## 2. The content engine: three pillars, one weekly rhythm

| Pillar | Job | Share of posts | Content |
|---|---|---|---|
| **Weird facts** (Birds are weird) | Reach: shares and saves | 50% | `campaign/birds-are-weird/` Reel 01 + fact posters |
| **Name that bird** | Engagement: comments, replays | 25% | Reels 02-03, quiz posters, quiz stickers in Stories |
| **Real birds, real people** | Trust and community | 25% | Tester sightings (with permission), "how it works", behind the scenes |

**Weekly cadence (3 Reels + 2 posters + daily Stories, ~3 hours a week once batched):**

| Day | Post |
|---|---|
| Mon | Reel: a fact Reel (hook in the first second) |
| Tue | Poster: a fact (carousel when you have 5) |
| Wed | Reel: Name that bird |
| Thu | Story day: quiz sticker, poll, reshare answers |
| Fri | Reel: real birds / how it works / behind the scenes |
| Sat | Poster or carousel (save-worthy: tips) |
| Sun | Rest or one Story |

Batch: **one 90-minute session a week** to add facts to `build_weird.py`, fact-check, render, write captions. Schedule posts
in Meta Business Suite (free) so posting isn't a daily chore.

## 3. The hook is the whole game (first 1-2 seconds)

Reels live or die on whether someone stays three seconds. Our hook patterns, each already a Reel template:

1. **Number + contradiction:** "5 bird facts that sound fake." (Reel 01)
2. **Challenge:** "Name that bird. Three clues." (Reels 02-03)
3. **Curiosity gap:** "A hummingbird's heart beats..." (cut before the number)
4. **Relatable:** "POV: you hear a bird and stop mid-sentence." (existing Reel 05)
5. **Contrarian:** "Birds aren't boring. Here's proof."

Rules: words on screen in frame one; the payoff arrives within 15-20 seconds; end on a reason to **send or follow** ("Send this
to a birder", not "Like and subscribe"); make the last frame loop into the first if you can (replays count).

## 4. Distribution: where followers actually come from

1. **Trial Reels (verify availability):** post a Reel to non-followers first; if it performs, share it to followers. A free way
   to test hooks without annoying your audience.
2. **Collab posts:** invite a birding account as co-author on a post; it appears on both profiles and both audiences. The best
   growth lever for a small account. Start with accounts your size (see Outreach).
3. **Keyword captions + alt text + on-screen text:** Instagram search and Google index them. First sentence of the caption
   should contain the words people search ("bird facts", "bird ID", "birdwatching").
4. **3-5 hashtags, relevant.** Not 30. They're topic labels, not a growth hack.
5. **Reply to comments with a Reel (reply-with-video):** turns a question into content and notifies the commenter.
6. **Cross-post the same Reels:** YouTube Shorts and TikTok (export the MP4; no watermarks from other apps). Different audiences,
   same files, almost no extra work. Keep the caption keywords; add the handle in the description.
7. **Native audio is optional.** Our Reels carry original audio, so nothing to license. If you add trending audio, use the
   library for business accounts only.
8. **Local angle:** tag the location when it's real ("Seen in Golden Gate Park"). Location tags put posts in local discovery.
9. **Posting time:** use Insights "Most active times" for your audience; don't trust generic charts.

## 5. Comments and community (the unglamorous part that works)

- **15 minutes a day, before and after you post:** leave **real, specific** comments on 10 posts from birders, naturalists,
  bird clubs, wildlife photographers. Add something ("the white eyebrow stripe is what separates it from the...") instead of
  "Great pic!". Profile visits from useful comments are the cheapest follows there are.
- **Reply to every comment in the first hour** after posting. Ask a follow-up question; it extends the thread.
- **Pin a good comment** and **heart** all of them.
- **Turn on Broadcast Channel (verify)** once you have a few hundred followers, for a weekly "birds I saw" note; it gives
  the most engaged followers a place to be.
- **Quiz mechanics:** answer in the first comment (not the caption), reshare right guesses to Stories (with permission).

## 6. Partnerships and outreach (borrow other people's audiences, honestly)

Start with a list of 30 accounts across three tiers; reach 5 per week:
- **Micro-birders (500-5,000 followers):** the best collab ratio. Offer to feature their photo (credited, with permission) in a
  Name that bird post and co-author it.
- **Local Audubon chapters, bird clubs, nature centres, university ornithology labs, school science clubs:** they want
  content their members will use. Offer the facts/quizzes as a free resource, credit them for corrections.
- **Educators:** a "Name that bird" classroom pack (the quiz posters as a printable) is shareable and cites its sources.
- **Message template (DM or email, edit it):**
  > Hi [name], I'm [you] from BioMap, a citizen-science bird app. I love your [specific post]. We make a weekly "Name that bird"
  > Reel and would love to feature your [photo] with full credit, as a collab post so it shows on your profile too. Happy to
  > send a draft first. No strings.
- Never mass-DM. Personalise every one. One follow-up, then stop.

## 7. Conversion: from viewer to follower to user

- Every post has one job: **follow** (reach posts) or **try the app** (product posts). Don't mix.
- Product posts live on the pinned/highlight "How it works" and in Stories, not in the hook of a fact Reel.
- When someone asks about the app in comments, answer plainly and give the current status (TestFlight or waitlist) and the link.
  A pinned FAQ Story ("How do I get it?") saves you typing.
- Keep the waitlist accurate: iCloud-only for TestFlight (see CLAUDE.md), say so.

## 8. The experiment loop (weekly, 30 minutes)

1. Open Insights, sort last week's posts by **sends per reach** and **follows per 1,000 reach**.
2. Top quarter: make **two variations** (new hook, same fact; same hook, new fact). Bottom quarter: note why (slow hook?
   too niche? weak first frame?) and stop doing it.
3. Change **one variable at a time** (hook, length, format, time). Log it in `STATUS.md` notes or a sheet.
4. Every fourth week, post one **big swing** (a longer explainer, a collab, a trend remake in our voice).

## 9. 30 / 60 / 90 days

**Days 1-30 (foundation + baseline):** set up profile, pin the three posts, post the 3 Reels and 8 posters from this campaign,
daily comments, one collab outreach batch (5 DMs/week), start the weekly Insights review. Output: baseline and 2-3 winning hooks.
**Days 31-60 (iterate):** 6-8 new facts/quizzes using the winning hooks, first collab posts live, cross-post Shorts/TikTok,
start Broadcast Channel, first "real sightings" post (permissioned tester photo).
**Days 61-90 (compound):** double the winning format, a recurring series (e.g. "Bird of the Week" or "Name that bird, Fridays"),
a partnership with one club/chapter/educator, a recap post of what you learned (people follow transparency).

## 10. Don'ts (these protect the account and the brand)

- Don't buy followers, likes or comments. Don't use bots, auto-follow/unfollow or engagement pods.
- Don't ask for "like/share/comment to win" in a way that violates Instagram's promotion rules; no giveaway whose entry is "follow us" unless you've read them.
- Don't claim accuracy numbers, "best", user counts, partnerships (Cornell, Google) or App Store availability we don't have.
- Don't present the map's labelled SAMPLE sightings as real activity.
- Don't use others' photos or audio without rights. Don't name or tag a person without permission.
- Don't post a fact you haven't sourced. One wrong fact costs more trust than ten good ones earn.

## 11. Tools (all free)

- Meta Business Suite (scheduling, Insights, inbox). Instagram's Edits app if you need quick cuts beyond the generators.
- `tools/campaign/build_weird.py` for facts/quizzes; `tools/instagram/build.py` for the rest (see `../README.md`).
- A plain spreadsheet: post, date, hook, sends/reach, follows/1k reach, note. That is your analytics.
