"""Poster 08, the next step in the "Something lurks around the corner" run (after 06 microbe and 07 flock).
The thing round the corner is now real: a TestFlight screenshot ("Waiting for Review") half-tucked behind the wall.
The version number in the screenshot is blurred (src/assets/testflight-blurred.png is already cropped and blurred;
do not swap in the unblurred original). Sign-off: bird mark and BIOMAP.

  python3 build_lurk_closer.py   # writes posters/08-lurks-closer-4x5.png and -story.png
"""
import pathlib

HERE = pathlib.Path(__file__).parent
SOCIAL = HERE.parents[1]                 # docs/social (this script lives in docs/social/tools/campaign)
LOOKUP = SOCIAL / 'campaign' / 'look-up'  # "Look up." film, posters 01-05, narration
LURKS = SOCIAL / 'campaign' / 'lurks'     # "Something lurks around the corner" posters 06-08
SRC = HERE / 'src'
FONTS = '../instagram/src/fonts'
BIRD = "M6 27C11 14 21 7 34 7c2.7 0 5 .4 7 1.1-1.8 1-3.3 2.3-4.4 4C40 12.4 43 13.4 45 15.3c-3 .3-5.6 1.4-7.7 3.2 1 6.7-1.2 13-6.4 17.6C25.8 41.4 18.8 43.6 11 42.4c3.6-1 6.6-2.9 8.8-5.5-5-.4-9.4-3-12.2-7.1 2.6.7 5.1.6 7.4-.4C11 27.8 7.9 25 6 21.2"


def html(w, h):
    edge, wall = w * .60, h * .47
    cw = 760 * .82 + 40                                  # card width: crop scaled .82 plus padding
    cx, cy = 44, wall * .30
    fs = w * .092
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:F;src:url({FONTS}/fraunces-latin-standard-normal.woff2);font-weight:100 900}}
@font-face{{font-family:F;font-style:italic;src:url({FONTS}/fraunces-latin-wght-italic.woff2);font-weight:100 900}}
@font-face{{font-family:G;src:url({FONTS}/geist-latin-wght-normal.woff2);font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;background:#000}}
.card{{position:absolute;left:{cx}px;top:{cy:.0f}px;width:{cw:.0f}px;padding:20px;background:#fff;border-radius:26px;box-shadow:0 0 0 1px rgba(255,255,255,.25),0 30px 80px rgba(255,255,255,.07);transform:rotate(-2.2deg)}}
.card img{{display:block;width:{760*.82:.0f}px}}
.wall{{position:absolute;left:{edge:.0f}px;top:0;width:{w-edge:.0f}px;height:{wall:.0f}px;background:linear-gradient(90deg,#141414,#050505);border-left:2px solid rgba(255,255,255,.55);border-bottom:2px solid rgba(255,255,255,.22)}}
.shade{{position:absolute;left:{edge-w*.18:.0f}px;top:0;width:{w*.18:.0f}px;height:{wall:.0f}px;background:linear-gradient(90deg,rgba(0,0,0,0),rgba(0,0,0,.45))}}
.p{{position:absolute;left:8%;right:8%;bottom:{h*.115:.0f}px;font-family:F,serif;color:#fff;font-size:{fs:.0f}px;line-height:1.04;letter-spacing:-.02em}}
.p em{{font-style:italic}}
.s{{font-family:G,sans-serif;font-size:{w*.032:.0f}px;line-height:1.5;color:#9b968a;margin-top:{h*.02:.0f}px;letter-spacing:.01em;max-width:80%}}
.foot{{position:absolute;left:8%;right:8%;bottom:{h*.045:.0f}px;display:flex;align-items:center;gap:16px;font-family:G,sans-serif;font-size:{w*.022:.0f}px;letter-spacing:.24em;color:#9b968a}}
</style></head><body>
<div class="card"><img src="src/assets/testflight-blurred.png"></div>
<div class="shade"></div><div class="wall"></div>
<div class="p">Closer.<br><em>Around the corner.</em><div class="s">Something new is waiting.</div></div>
<div class="foot"><svg viewBox="0 0 48 48" width="{int(w*.045)}" height="{int(w*.045)}" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="{BIRD}"/><circle cx="33.5" cy="14.5" r="1.4" fill="#fff" stroke="none"/></svg><span>BIOMAP</span></div>
</body></html>'''


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page()
        for w, h, tag in [(1080, 1350, '4x5'), (1080, 1920, 'story')]:
            f = HERE / f'poster-08-lurks-closer-{tag}.html'     # next to src/ so "src/assets/..." resolves
            f.write_text(html(w, h))
            pg.set_viewport_size({'width': w, 'height': h})
            pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
            out = LURKS / 'posters' / f'08-lurks-closer-{tag}.png'
            pg.screenshot(path=str(out), type='png'); print('wrote', out.name)
            f.unlink()
        b.close()


if __name__ == '__main__':
    main()
