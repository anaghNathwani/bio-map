"""Regenerates STATUS.md from the files on disk, keeping any Status you already filled in (matched by path).
  python3 tools/make_status.py
"""
import pathlib, re
S = pathlib.Path(__file__).parent.parent
old = {}
if (S / 'STATUS.md').exists():
    for line in (S / 'STATUS.md').read_text().splitlines():
        m = re.match(r'\| `([^`]+)` \| (.*?) \| (.*?) \|$', line)
        if m:
            old[m.group(1)] = m.group(3)
ig = S / 'instagram'
groups = [
    ('Instagram feature Reels (calm 01-04, Gen Z 05-08, extras 09-12)', sorted(ig.glob('reels/*.mp4')), 'instagram/captions.md'),
    ('Instagram carousels', sorted(p for p in ig.glob('carousels/*') if p.is_dir()), 'instagram/captions.md'),
    ('Instagram Stories', sorted(ig.glob('stories/*.png')), '(add a Question/Poll sticker)'),
    ('Announcement Reels (rename / TestFlight)', sorted(ig.glob('announcements/*/*.mp4')), 'caption*.md beside each file'),
    ('"Look up." brand film', sorted(S.glob('campaign/look-up/film/*.mp4')), '(brand piece, no caption)'),
    ('"Look up." posters', sorted(S.glob('campaign/look-up/posters/*-4x5.png')), '(brand piece, no caption)'),
    ('"Something lurks around the corner" posters', sorted(S.glob('campaign/lurks/posters/*-4x5.png')), 'campaign/lurks/CAMPAIGN.md'),
    ('"Something lurks around the corner" Reels (incl. the 1.8.5 announcement)', sorted(S.glob('campaign/lurks/reels/*.mp4')), 'campaign/lurks/CAMPAIGN.md'),
    ('"Birds are weird." posters (follower-growth campaign)', sorted(S.glob('campaign/birds-are-weird/posters/*-4x5.png')), 'campaign/birds-are-weird/captions.md'),
    ('"Birds are weird." Reels', sorted(S.glob('campaign/birds-are-weird/reels/*.mp4')), 'campaign/birds-are-weird/captions.md'),
    ('Text posts (copy/paste)', sorted(S.glob('posts/*.md')), '(the file is the post)'),
]
out = ["# Ship tracker", "",
       "One line per finished asset. **Status** starts as `unmarked`: nothing here has been confirmed as posted. Change it to "
       "`posted <date> <where>`, `scheduled <date>`, or `hold`. Paths are relative to `docs/social/`. Re-running "
       "`python3 tools/make_status.py` after you add assets keeps the statuses you wrote.", "",
       "| Asset | Caption / copy | Status |", "|---|---|---|"]
for g, files, cap in groups:
    if not files:
        continue
    out.append(f"| **{g}** | | |")
    for f in files:
        rel = str(f.relative_to(S))
        out.append(f"| `{rel}` | {cap} | {old.get(rel, 'unmarked')} |")
out += ["", "Posters: each `-4x5.png` has a `-story.png` twin beside it; the pair counts as one asset. Carousels count as one asset per folder.", ""]
(S / 'STATUS.md').write_text("\n".join(out))
print('wrote STATUS.md', sum(len(f) for _, f, _ in groups), 'assets')
