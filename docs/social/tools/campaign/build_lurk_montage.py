"""The BioMap 1.8.5 announcement as a rock montage: stock bird footage graded to black-and-white, cut on the beat of an
original synthesized rock track (rock.py), with the stippled overlay and kinetic type on top.

  python3 build_lurk_montage.py                 # full video  -> campaign/lurks/reels/03-biomap-1-8-5-montage.mp4
  python3 build_lurk_montage.py --preview 20    # first 20 s only (quick check)
  FOOTAGE_DIR=/some/dir python3 build_lurk_montage.py    # use clips from another folder

Footage goes in docs/social/campaign/lurks/footage/ (any .mp4/.mov; vertical or horizontal; credit in footage/SOURCES.md).
With no footage it still renders (black base), which is the same look as reel 02.
Pipeline: Playwright renders the overlay (dots, brackets, text on black) -> ffmpeg grades each footage cut (B&W, contrast,
grain), dims it under the text, screen-blends the overlay on top, and muxes the rock track.
"""
import json, os, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'instagram'))
import numpy as np
import audio as A
import dark as D
import rock as R
import build_lurk_reels as L

OUT = L.OUT
FOOT = pathlib.Path(os.environ.get('FOOTAGE_DIR', D.HERE.parents[1] / 'campaign' / 'lurks' / 'footage'))
FPS = 30
BAR, BEAT = R.BAR, R.BEAT
INTRO_BARS, TITLE_BARS, FEAT_BARS, OUTRO_BARS = 4, 2, 2, 3
T0 = INTRO_BARS * BAR                       # the wall bursts on the downbeat of bar 5
F0 = (INTRO_BARS + TITLE_BARS) * BAR        # first feature
FEAT = FEAT_BARS * BAR
TAIL = F0 + len(L.FEATURES) * FEAT          # outro starts
BARS = INTRO_BARS + TITLE_BARS + FEAT_BARS * len(L.FEATURES) + OUTRO_BARS
DUR = BARS * BAR
FLASH = 2 * BEAT                            # bright footage before each feature's card
CS = T0 - 3.0                               # cracks start


def frame(t): return round(t * FPS)


def overlay_html():
    body = L.blk('Something lurks<br><em>around the corner.</em>', .4, T0 - .3, 108)
    body = body.replace('<div class="blk"', '<div class="blk" data-pop="1"')
    title = L.blk(f'<div class="eb">Out of the dark</div>BioMap <em>{L.VERSION}</em><div class="s" style="font-size:38px">Everything it does. In one minute.</div>', T0 + .5, F0 - .25, 120)
    body += title.replace('<div class="blk"', '<div class="blk" data-pop="1"')
    sc = f'if(t<{F0 - .5}){{brk(t,{T0},{CS});}}'
    starts = []
    for i, (hl, sub, motif) in enumerate(L.FEATURES):
        a = F0 + i * FEAT; b = a + FEAT - .08; ca = a + FLASH + .02; starts.append(a)
        blk = L.blk(f'<div class="eb">{i + 1:02d} / {len(L.FEATURES):02d}</div>{hl}<div class="s" style="font-size:36px">{sub}</div>', ca, b, 88)
        body += blk.replace('<div class="blk"', '<div class="blk" data-pop="1"')
        sc += f'if(t>={ca - .02}&&t<{b + .4}){{ctx.globalAlpha=1-clamp((t-{b})/.4);{motif}({json.dumps(L.BOX)},t-{ca});ctx.globalAlpha=1;}}'
        sc += f'{{const f=t>={a}?clamp(1-(t-{a})/.14):0;if(f>0){{ctx.fillStyle="rgba(255,255,255,"+(f*.55)+")";ctx.fillRect(0,0,W,H);}}}}'
    body += L.blk(f'<div class="eb">BioMap {L.VERSION}</div>Look <em>closer.</em>', TAIL + .3, None, 150).replace('<div class="blk"', '<div class="blk" data-pop="1"')
    sc += f'if(t>={TAIL}){{mHero({json.dumps(L.BOX)},t-{TAIL});{{const f=t>={TAIL}?clamp(1-(t-{TAIL})/.2):0;if(f>0){{ctx.fillStyle="rgba(255,255,255,"+(f*.6)+")";ctx.fillRect(0,0,W,H);}}}}}}'
    body += D.foot(1080, 1920, 330, TAIL + .6)
    html = D.page(body, sc)
    return html.replace('function SCENE', L.BRK + L.FEAT_JS + '\nfunction SCENE'), starts


# ------------------------------------------------------------------ audio
def plan(b):
    if b < 2: return dict(drums=1)
    if b < 4: return dict(drums=2, bass=True, roll=(b == 3))
    if b < 6: return dict(guitar='open', bass=True, drums=3, crash=(b == 4))
    if b < 18: return dict(guitar='mute', bass=True, drums=3, crash=((b - 6) % 4 == 0))
    if b < BARS - OUTRO_BARS: return dict(guitar='open', bass=True, drums=3, crash=((b - 18) % 2 == 0))
    if b < BARS - 1: return dict(guitar='open', bass=True, drums=3, crash=(b == BARS - OUTRO_BARS))
    return dict(guitar='open', drums=1, crash=True)


def audio_track(out):
    buf = R.track(BARS, plan, tail=2.5)
    n = len(buf)
    t = A.t_axis(n / A.SR)
    rumble = np.convolve(A.rng.standard_normal(n), np.ones(900) / 900, mode='same') * 38
    env = np.clip((t - CS) / (T0 - CS), 0, 1) ** 2 * (t < T0)
    buf[:, 0] += rumble * env * .09; buf[:, 1] += rumble * env * .09
    for k in range(10):
        at = CS + .35 + k * (T0 - CS - .6) / 10
        A.place(buf, A.click(1500 + 140 * k, .06, .22), at, -0.5 + k * .1)
    tt = A.t_axis(2.2)
    A.place(buf, .55 * np.exp(-tt / .35) * np.sin(2 * np.pi * (58 - 12 * tt) * tt), T0)
    A.place(buf, A.whoosh(.9, .30), T0 - .05)
    buf = np.tanh(buf * .9)
    total = BARS * BAR + 2.5
    buf *= np.minimum(1, (total - t) / 1.5)[:, None]
    buf /= max(1e-9, np.abs(buf).max()) / .92
    D.write_wav(buf, out, A.SR)


# ------------------------------------------------------------------ footage base
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', str(path)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    return float(j['format']['duration']), j['streams'][0]['width'], j['streams'][0]['height']


def clips():
    return sorted(p for p in FOOT.glob('*') if p.suffix.lower() in ('.mp4', '.mov', '.m4v'))


GRADE = 'format=gray,eq=contrast=1.32:brightness=-0.03:gamma=0.95,noise=alls=6:allf=t,format=gbrp'


def build_base(out, limit):
    cl = clips()
    f_intro = frame(F0)
    seg_frames = [(frame(F0 + i * FEAT), frame(F0 + (i + 1) * FEAT)) for i in range(len(L.FEATURES))]
    tail_start, total = frame(TAIL), frame(DUR)
    ins, flt, labels = [], [], []
    flt.append(f'color=c=black:s=1080x1920:r={FPS}:d={f_intro / FPS + .5},format=gbrp,trim=end_frame={f_intro},setpts=PTS-STARTPTS[intro]')
    labels.append('[intro]')
    n_in = 0

    cuts = json.loads((FOOT / 'cuts.json').read_text()) if (FOOT / 'cuts.json').exists() else {}
    by_name = {c.name: c for c in cl}

    def seg(i, a, b, fade_out=False, flash_frames=None, pick=None):
        nonlocal n_in
        if pick and pick['clip'] in by_name:                        # explicit choice from footage/cuts.json
            c, want = by_name[pick['clip']], float(pick.get('start', 0))
        else:
            c, want = cl[i % len(cl)], ((i // len(cl)) * 3.7)
        dur, w, h = probe(c)
        need = (b - a) / FPS + .4
        off = min(want, max(0.0, dur - need - .2)) if dur > need else 0
        ins.extend(['-stream_loop', '-1', '-ss', f'{off:.2f}', '-t', f'{need + .2:.2f}', '-i', str(c)])
        k = n_in; n_in += 1
        fl = flash_frames if flash_frames is not None else min(frame(FLASH), b - a)
        chain = (f'[{k}:v]fps={FPS},scale=-2:1920:flags=lanczos,crop=1080:1920,setsar=1,{GRADE},setpts=PTS-STARTPTS,split=2[a{k}][b{k}];'
                 f'[a{k}]trim=end_frame={fl},setpts=PTS-STARTPTS[fa{k}];'
                 f'[b{k}]trim=start_frame={fl}:end_frame={b - a},setpts=PTS-STARTPTS,eq=brightness=-0.26:contrast=0.95,fade=t=in:st=0:d=0.08:color=white'
                 + (f',fade=t=out:st={(b - a - fl) / FPS - 1.6:.3f}:d=1.6' if fade_out else '') + f'[fb{k}];'
                 f'[fa{k}][fb{k}]concat=n=2:v=1:a=0[s{k}]')
        flt.append(chain); labels.append(f'[s{k}]')

    if cl:
        feats = cuts.get('features', [])
        for i, (a, b) in enumerate(seg_frames):
            seg(i, a, b, pick=feats[i] if i < len(feats) else None)
        seg(len(seg_frames), tail_start, total, fade_out=True, flash_frames=frame(.3), pick=cuts.get('outro'))
        flt.append(''.join(labels) + f'concat=n={len(labels)}:v=1:a=0[base]')
    else:
        flt.append(f'color=c=black:s=1080x1920:r={FPS}:d={DUR + .5},format=gbrp,trim=end_frame={total},setpts=PTS-STARTPTS[base]')
    return ins, ';'.join(flt)


def main(preview=None):
    OUT.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    html, starts = overlay_html()
    dur = min(DUR, preview) if preview else DUR
    name = '03-biomap-1-8-5-montage' + ('-preview' if preview else '')
    final = OUT / f'{name}.mp4'
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        ov, wav, base_script = d / 'overlay.mp4', d / 'a.wav', d / 'filter.txt'
        with sync_playwright() as p:
            br = p.chromium.launch(channel='chrome')
            pg = br.new_page(viewport={'width': 1080, 'height': 1920})
            pg.on('pageerror', lambda e: print('JS error:', e))
            D.reel(pg, 'lurks-montage', html, dur, ov)
            br.close()
        audio_track(wav)
        ins, flt = build_base(None, None)
        grad = d / 'grad.png'                              # bottom-heavy black gradient so the type reads over footage
        from PIL import Image
        gi = Image.new('RGBA', (1080, 1920))
        px = gi.load()
        for yy in range(1920):
            al = int(215 * min(1, max(0, (yy - 700) / 900)) ** 1.4)
            for xx in range(1080):
                px[xx, yy] = (0, 0, 0, al)
        gi.save(grad)
        n = len([x for x in ins if x == '-i'])            # footage inputs 0..n-1, overlay n, audio n+1, gradient n+2
        base_script.write_text(flt + f';[base][{n + 2}:v]overlay=0:0:format=auto,format=gbrp[base2];[base2][{n}:v]blend=all_mode=screen:shortest=1,format=yuv420p[v]')
        cmd = (['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-i', str(ov), '-i', str(wav), '-loop', '1', '-t', f'{dur + 1:.2f}', '-i', str(grad),
               '-filter_complex_script', str(base_script),
               '-map', '[v]', '-map', f'{n + 1}:a', '-t', f'{dur:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-profile:v', 'high',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', 'loudnorm=I=-14:TP=-2:LRA=9,alimiter=limit=0.84:level=disabled',
               '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', str(final)])
        subprocess.run(cmd, check=True)
    print('wrote', final, f'{final.stat().st_size / 1e6:.1f} MB', f'{dur:.1f}s', 'clips:', len(clips()))


if __name__ == '__main__':
    pv = None
    if '--preview' in sys.argv:
        pv = float(sys.argv[sys.argv.index('--preview') + 1])
    main(pv)
