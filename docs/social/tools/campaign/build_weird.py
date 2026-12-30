"""Campaign "Birds are weird." in the black, stippled "lurks" look. Posters (4x5 + Story) and Reels are generated from the
FACTS and QUIZZES lists below; add an entry, re-run, and the poster and Reel scene appear.

  python3 build_weird.py            # posters + reels
  python3 build_weird.py posters    # only the posters (fast)
  python3 build_weird.py reels      # only the reels (slow: ~1,800 frames)

Engine and motifs: dark.py. Soundtrack synthesized with tools/instagram/audio.py (nothing to license).
Fact-check rule: every claim needs a source in campaign/birds-are-weird/CAMPAIGN.md ("Sources") before it ships.
"""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'instagram'))
import numpy as np
import audio as A
import dark as D

OUT = D.HERE.parents[1] / 'campaign' / 'birds-are-weird'

# (headline, one-line detail, motif)
FACTS = [
    ('Crows remember <em>your face.</em>', 'Studies show they recognise individual people, and remember them for years.', 'mCrow'),
    ('Hummingbirds can <em>fly backward.</em>', 'The only birds capable of sustained backward flight.', 'mHum'),
    ('Some birds <em>sleep while flying.</em>', 'Great frigatebirds nap in short bursts, out over open ocean.', 'mSleep'),
    ('One godwit flew <em>11,000 km nonstop.</em>', 'A bar-tailed godwit, tracked by satellite, with no stops for more than a week.', 'mGodwit'),
    ('A group of owls is <em>a parliament.</em>', 'Crows are a murder. Flamingos are a flamboyance.', 'mOwls'),
]
# slug, three clues, answer, line after the reveal
QUIZZES = [
    ('northern-cardinal', ['The male is bright red. The female is warm tan with red touches.', 'Both the male and the female sing.', 'It is the state bird of seven US states.'],
     'Northern Cardinal', 'Seven states picked the same bird.'),
    ('ruby-throated-hummingbird', ['It weighs about as much as a penny.', 'Its heart beats over 1,000 times a minute.', 'It flies across the Gulf of Mexico without stopping.'],
     'Ruby-throated Hummingbird', 'About 500 miles of open water, on a few grams of fuel.'),
]


# ------------------------------------------------------------------ posters
def poster(kind, i, size):
    w, h = size
    story = h > 1500
    box = [w * .08, h * (.07 if not story else .09), w * .84, h * (.40 if not story else .42)]
    hs = w * .092
    if kind == 'hero':
        text = f'<div class="eb">Birds are weird</div><div style="font-size:{w * .13:.0f}px">Birds are <em>weird.</em></div><div class="s" style="font-size:{w * .032:.0f}px">Everything in this series is true.</div>'
        scene = f'mHero({json.dumps(box)},t);'
    elif kind == 'fact':
        hl, sub, motif = FACTS[i]
        text = f'<div class="eb">Birds are weird &middot; {i + 1:02d}</div><div style="font-size:{hs:.0f}px">{hl}</div><div class="s" style="font-size:{w * .032:.0f}px">{sub}</div>'
        scene = f'{motif}({json.dumps(box)},t);'
    else:
        _, clues, ans, _ = QUIZZES[i]
        box = [w * .08, h * .05, w * .84, h * (.30 if not story else .30)]
        items = ''.join(f'<div class="s" style="font-size:{w * .031:.0f}px;margin-top:12px;color:#d8d4c8"><span style="color:#fff;font-style:italic;font-family:F,serif;margin-right:14px">{n}</span>{c}</div>' for n, c in enumerate(clues, 1))
        text = f'<div class="eb">Name that bird</div><div style="font-size:{w * .085:.0f}px">Three clues. <em>One bird.</em></div>{items}<div class="s" style="font-size:{w * .027:.0f}px;margin-top:20px">Guess in the comments. Answer in the first one.</div>'
        scene = f'mPeek({json.dumps(box)},t,1e9);'
    body = f'<div class="blk" style="bottom:{h * .115:.0f}px;font-size:{hs:.0f}px">{text}</div>' + D.foot(w, h, int(h * .045))
    return D.page(body, scene)


def poster_names():
    names = [('01-hero', 'hero', 0)]
    names += [(f'{i + 2:02d}-fact-{i + 1}', 'fact', i) for i in range(len(FACTS))]
    names += [(f'{len(FACTS) + 2 + i:02d}-quiz-{q[0]}', 'quiz', i) for i, q in enumerate(QUIZZES)]
    return names


# ------------------------------------------------------------------ reels
BOX = [90, 190, 900, 800]
TXT = 'bottom:480px'


def blk(inner, a, b=None, size=108):
    bb = f' data-b="{b}"' if b is not None else ''
    return f'<div class="blk" data-a="{a}"{bb} style="{TXT};font-size:{size}px">{inner}</div>'


def facts_reel():
    dur = 24.0
    body = blk('<div class="eb">Birds are weird</div>5 bird facts that sound <em>fake.</em><div class="s" style="font-size:38px">(They are all true.)</div>', .5, 2.8, 112)
    sc = f'ctx.globalAlpha=1-clamp((t-2.8)/.4);if(t<3.2)mHero({json.dumps(BOX)},t);ctx.globalAlpha=1;'
    starts = [0.3]
    for i, (hl, sub, motif) in enumerate(FACTS):
        a = 3.0 + i * 3.4; b = a + 3.2; starts.append(a)
        body += blk(f'<div class="eb">{i + 1} of 5</div>{hl}<div class="s" style="font-size:36px">{sub}</div>', a + .2, b, 92)
        sc += f'if(t>={a}&&t<{b + .4}){{ctx.globalAlpha=1-clamp((t-{b})/.4);{motif}({json.dumps(BOX)},t-{a});ctx.globalAlpha=1;}}'
    a = 20.2; starts.append(a)
    body += blk('<div class="eb">Birds are weird</div>Send this to <em>a birder.</em><div class="s" style="font-size:38px">Follow for more weird birds.</div>', a + .3, None, 108)
    sc += f'if(t>={a})mHero({json.dumps(BOX)},t-{a});'
    body += D.foot(1080, 1920, 330, .4)
    return D.page(body, sc), dur, starts, None


def quiz_reel(i):
    slug, clues, ans, tail = QUIZZES[i]
    dur = 19.0
    body = blk('<div class="eb">Name that bird</div>Three clues. <em>One bird.</em>', .5, 2.6, 112)
    starts = [0.3]
    for n, c in enumerate(clues, 1):
        a = 2.8 + (n - 1) * 3.4; starts.append(a)
        body += blk(f'<div class="eb">Clue {n} of 3</div>{c}', a, a + 3.2, 80)
    starts.append(13.2)
    body += blk('Got it?<div class="s" style="font-size:44px">Guess in the comments.</div>', 13.2, 15.4, 130)
    rv = 15.6; starts.append(rv)
    body += blk(f'<div class="eb">It is the</div><em>{ans}.</em><div class="s" style="font-size:38px">{tail}</div>', rv + .6, None, 104)
    body += D.foot(1080, 1920, 330, .4)
    return D.page(body, f'mPeek({json.dumps(BOX)},t,{rv});'), dur, starts, rv


REELS = {'01-five-facts-that-sound-fake': facts_reel, '02-name-that-bird-cardinal': lambda: quiz_reel(0), '03-name-that-bird-hummingbird': lambda: quiz_reel(1)}


def soundtrack(dur, starts, reveal, out):
    SR = A.SR
    buf = np.zeros((int(dur * SR), 2))
    p = A.pad(dur, [A.A3, A.E4, A.B4]); buf[:, 0] += p; buf[:, 1] += p
    notes = [A.E5, A.G5, A.A5, A.C6, A.G5, A.A5, A.E5, A.G5]
    for k, at in enumerate(starts):
        A.place(buf, A.pluck(notes[k % len(notes)], 1.0, 0.18), at)
    for at in starts[1::2]:
        A.phrase(at + .5, [A.CH(3000, 4200), A.CH(3600, 4600)], buf, 0.07, -0.3 if int(at) % 2 else 0.3)
    if reveal:
        A.place(buf, A.pluck(A.A5, 2.4, 0.2), reveal); A.place(buf, A.pluck(A.E6, 2.4, 0.13), reveal + .05)
        A.phrase(reveal + .8, [A.CH(3400, 4600), A.CH(4200, 3200, .2), A.CH(3600, 4800, .16)], buf, 0.10, 0.0)
    buf = A.reverb(buf, 0.22)
    t = A.t_axis(dur)
    buf *= (np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.9))[:, None]
    buf /= max(1e-9, np.abs(buf).max()) / 0.7
    D.write_wav(buf, out, SR)


def main(which='all'):
    from playwright.sync_api import sync_playwright
    (OUT / 'posters').mkdir(parents=True, exist_ok=True); (OUT / 'reels').mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(channel='chrome')
        pg = br.new_page(viewport={'width': 1080, 'height': 1920})
        pg.on('pageerror', lambda e: print('JS error:', e))
        if which in ('all', 'posters'):
            for name, kind, i in poster_names():
                for tag, size in [('4x5', (1080, 1350)), ('story', (1080, 1920))]:
                    D.shot(pg, f'weird-{name}-{tag}', poster(kind, i, size), size, OUT / 'posters' / f'{name}-{tag}.png')
                print('poster', name, flush=True)
        if which in ('all', 'reels'):
            for name, fn in REELS.items():
                html, dur, starts, reveal = fn()
                mp4 = OUT / 'reels' / f'{name}.mp4'
                D.reel(pg, 'weird-' + name, html, dur, mp4)
                with tempfile.TemporaryDirectory() as d:
                    wav = pathlib.Path(d) / 'a.wav'; soundtrack(dur, starts, reveal, wav); D.mux(mp4, wav)
        br.close()


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'all')
