"""Two Reels for the "Something lurks around the corner" campaign, in the black stippled look (engine: dark.py):

  01-breaking-free.mp4        the thing behind the wall cracks it open and gets out (13 s)
  02-biomap-1-8-5-announcement.mp4   the same break-out, then everything BioMap can do, one line at a time (50 s)

  python3 build_lurk_reels.py            # both
  python3 build_lurk_reels.py free       # only the short one
  python3 build_lurk_reels.py announce   # only the announcement

Output: docs/social/campaign/lurks/reels/. The feature list (FEATURES) comes from CLAUDE.md; check it against the build you
are shipping before posting. No availability claim is made on screen (no "on the App Store"/"on TestFlight"): add one
in the caption when it is true.
"""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'instagram'))
import numpy as np
import audio as A
import dark as D

OUT = D.HERE.parents[1] / 'campaign' / 'lurks' / 'reels'
BOX = [90, 190, 900, 800]
TXT = 'bottom:480px'
VERSION = '1.8.5'

# ------------------------------------------------------------------ break-out scene
BRK = r"""
const IMP=[760,520],WX0=620,WY1=1000,rr=mul(77);
const CR=[];for(let i=0;i<11;i++){const a=(i/11)*6.283+rr()*.4;let x=IMP[0],y=IMP[1];const pts=[[x,y]];const L=260+rr()*380;let d=0;
  while(d<L){const st=36+rr()*46,aa=a+(rr()-.5)*.8;x+=Math.cos(aa)*st;y+=Math.sin(aa)*st;pts.push([x,y]);d+=st;}CR.push(pts);}
const SH=[];{const cols=8,rows=13,cw=(W-WX0)/cols,ch=WY1/rows;
  for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){const cx=WX0+(i+.5)*cw,cy=(j+.5)*ch,dx=cx-IMP[0],dy=cy-IMP[1],dist=Math.hypot(dx,dy)+30,sp=380+rr()*620;
    SH.push({cx,cy,w:cw,h:ch,vx:dx/dist*sp*(.6+rr()*.8),vy:dy/dist*sp*(.6+rr()*.8)-220,om:(rr()-.5)*9,ph:rr()*6});}}
const FIN=[540,590,560];
const CREA=birdDots(560,true,4,1),FINAL=birdDots(FIN[2],false,41,1);
const STARTS=FINAL.map(()=>{const a=rr()*6.283,r=60+rr()*620;return[IMP[0]+Math.cos(a)*r,IMP[1]+Math.sin(a)*r*.8];});
function brk(t,T0,cs){
  const pre=t<T0,press=ease((t-cs)/(T0-cs));
  if(pre){
    const j=press*7,cx=470+Math.sin(t*41)*j,cy=560+Math.cos(t*37)*j;
    drawDots(CREA,cx,cy,t,.1,1.2,1,WX0);birdLine(560,true,cx,cy,ease((t-.1)/1.4),WX0);
    wall(WX0,0,WY1,1,Math.sin(t*53)*press*5,Math.cos(t*47)*press*4);
    // cracks spread from the impact point
    ctx.save();ctx.beginPath();ctx.rect(WX0,0,W-WX0,WY1);ctx.clip();ctx.strokeStyle='rgba(255,255,255,.8)';ctx.lineWidth=2.2;
    CR.forEach((pts,i)=>{const u=ease((t-cs-.3-i*.07)/1.4);if(u<=0)return;const n=Math.max(1,Math.floor(pts.length*u));
      ctx.beginPath();ctx.moveTo(pts[0][0],pts[0][1]);for(let k=1;k<=n&&k<pts.length;k++)ctx.lineTo(pts[k][0],pts[k][1]);ctx.stroke();});
    ctx.restore();
  }else{
    const tau=t-T0;
    for(const s of SH){const a=clamp(1-tau/1.7);if(a<=0)continue;const x=s.cx+s.vx*tau,y=s.cy+s.vy*tau+.5*1500*tau*tau;
      ctx.save();ctx.globalAlpha=a;ctx.translate(x,y);ctx.rotate(s.om*tau);ctx.fillStyle='#171717';ctx.strokeStyle='rgba(255,255,255,.35)';ctx.lineWidth=1.5;
      ctx.fillRect(-s.w/2,-s.h/2,s.w,s.h);ctx.strokeRect(-s.w/2,-s.h/2,s.w,s.h);ctx.restore();}
    FINAL.forEach((d,i)=>{const p=easeIO((tau-.05-d.th*.55)/1.2),s=STARTS[i];if(p<=0&&tau<.05)return;
      const sw=(1-p)*Math.sin(tau*6+i)*14,x=s[0]+(FIN[0]+d.x-s[0])*p+sw,y=s[1]+(FIN[1]+d.y-s[1])*p+sw*.5;
      ctx.fillStyle='rgba(255,255,255,'+(d.a*clamp(tau/.12))+')';ctx.beginPath();ctx.arc(x,y,d.r,0,7);ctx.fill();});
    birdLine(FIN[2],false,FIN[0],FIN[1],ease((tau-1.2)/.8));
    const f=clamp(1-tau/.22);if(f>0){ctx.fillStyle='rgba(255,255,255,'+(f*.85)+')';ctx.fillRect(0,0,W,H);}
  }
}
"""


def blk(inner, a, b=None, size=108):
    bb = f' data-b="{b}"' if b is not None else ''
    return f'<div class="blk" data-a="{a}"{bb} style="{TXT};font-size:{size}px">{inner}</div>'


def break_audio(buf, T0, cs):
    SR = A.SR
    n = len(buf)
    t = A.t_axis(n / SR)
    rumble = np.convolve(A.rng.standard_normal(n), np.ones(900) / 900, mode='same') * 38
    env = np.clip((t - cs) / (T0 - cs), 0, 1) ** 2 * (t < T0)
    buf[:, 0] += rumble * env * .09; buf[:, 1] += rumble * env * .09
    for k in range(10):                                     # the cracks
        at = cs + .35 + k * (T0 - cs - .6) / 10
        A.place(buf, A.click(1500 + 140 * k, .06, .22), at, -0.5 + k * .1)
    tt = A.t_axis(2.2)
    A.place(buf, .55 * np.exp(-tt / .35) * np.sin(2 * np.pi * (58 - 12 * tt) * tt), T0)          # the thud
    A.place(buf, A.whoosh(.9, .30), T0 - .05)
    for at, f in [(T0 + .25, A.E5), (T0 + .55, A.A5), (T0 + .9, A.C6), (T0 + 1.25, A.E6)]:
        A.place(buf, A.pluck(f, 1.6, .17), at)
    A.phrase(T0 + 1.1, [A.CH(3000, 4200), A.CH(3600, 4600), A.CH(3200, 3900, .18)], buf, .10, -.4)
    A.phrase(T0 + 1.9, [A.CH(3400, 4600), A.CH(4200, 3200, .2)], buf, .09, .4)


def finish(buf, dur, out):
    buf = A.reverb(buf, .20)
    t = A.t_axis(dur)
    buf *= (np.minimum(1, t / .25) * np.minimum(1, (dur - t) / 1.0))[:, None]
    buf /= max(1e-9, np.abs(buf).max()) / .7
    D.write_wav(buf, out, A.SR)


def free_reel():
    dur, T0, cs = 13.5, 6.4, 2.4
    body = blk('Something lurks<br><em>around the corner.</em>', .5, T0 - .3, 108)
    body += blk('Not <em>anymore.</em>', T0 + 1.6, None, 150)
    body += D.foot(1080, 1920, 330, T0 + 2.6)
    html = D.page(body, f'brk(t,{T0},{cs});', '')
    html = html.replace('function SCENE', BRK + '\nfunction SCENE')

    def audio(out):
        buf = np.zeros((int(dur * A.SR), 2)); p = A.pad(dur, [A.A3, A.E4, A.B4], .03); buf[:, 0] += p; buf[:, 1] += p
        break_audio(buf, T0, cs); finish(buf, dur, out)
    return html, dur, audio


# ------------------------------------------------------------------ announcement
FEATURES = [  # headline, detail, motif
    ('Point. Shoot. <em>It names the bird.</em>', 'Photo ID runs on your phone.', 'fPhoto'),
    ('Hear a bird. <em>Know the bird.</em>', 'Record up to 30 seconds. Sound ID runs on your phone and uses your location.', 'fSound'),
    ('More than one bird? <em>It finds them all.</em>', 'Several species in one photo or recording, each checked on its own.', 'fMulti'),
    ('Not sure? <em>It says so.</em>', 'A hunch is labelled as a hunch.', 'fUnsure'),
    ('Birders check the AI. <em>You make the call.</em>', 'Confirm it, correct it, or mark it unsure.', 'fReview'),
    ('Every sighting, <em>on one map.</em>', 'One pin per place. Tap a pin to see everything seen there.', 'fMap'),
    ('Search it. <em>Save it.</em>', 'Species, notes, people and places. Bookmark sightings on your device.', 'fSearch'),
    ('No signal? <em>No problem.</em>', 'Failed uploads are saved and retried the next time you open the app.', 'fOffline'),
    ('A camera that <em>feels native.</em>', 'Pinch to zoom, lens buttons, tap to focus.', 'fCamera'),
    ('On your Home Screen <em>and Lock Screen.</em>', 'Widgets, plus two Lock Screen controls.', 'fWidgets'),
    ('Climb the <em>leaderboard.</em>', 'Annotators are ranked by their contributions.', 'fBoard'),
    ('Tell us <em>what is missing.</em>', 'Report a bug or suggest a feature from inside the app.', 'fFeedback'),
]

FEAT_JS = r"""
function polyU(P,closed){const Q=closed?P.concat([P[0]]):P;const L=[0];for(let i=1;i<Q.length;i++)L.push(L[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]));
  const tot=L[L.length-1];return u=>{const d=u*tot;let i=1;while(i<L.length-1&&L[i]<d)i++;const k=(d-L[i-1])/(L[i]-L[i-1]||1);return[Q[i-1][0]+(Q[i][0]-Q[i-1][0])*k,Q[i-1][1]+(Q[i][1]-Q[i-1][1])*k];};}
function stroke(a,w=3){ctx.strokeStyle='rgba(255,255,255,'+a+')';ctx.lineWidth=w;ctx.lineCap='round';ctx.lineJoin='round';}
function fPhoto(b,t){const [x,y,w,h]=b,cx=x+w*.5,cy=y+h*.5,size=w*.52;bird(size,false,cx,cy,t,.1,1.1,{seed:31});brackets(cx,cy,size*(.85-.3*ease((t-.9)/.8)),size*.12,ease((t-.7)/.4));}
function fSound(b,t){const [x,y,w,h]=b,n=34;for(let i=0;i<n;i++){const a=ease((t-.1-i*.02)/.4);if(a<=0)continue;const px=x+w*.06+i*(w*.88/(n-1));
  const k=.18+.82*Math.abs(Math.sin(t*3.1+i*.55)*Math.cos(t*1.7+i*.31)),hh=h*.42*k;
  for(let yy=0;yy<=hh;yy+=13){ctx.fillStyle='rgba(255,255,255,'+(.9*a*(1-yy/(hh+40)))+')';ctx.beginPath();ctx.arc(px,y+h*.5-yy,3,0,7);ctx.fill();if(yy>0){ctx.beginPath();ctx.arc(px,y+h*.5+yy,3,0,7);ctx.fill();}}}}
function fMulti(b,t){const [x,y,w,h]=b,P=[[.3,.38,.3],[.66,.3,.22],[.55,.7,.18]];P.forEach((p,i)=>{const cx=x+w*p[0],cy=y+h*p[1],sz=w*p[2];bird(sz,i===1,cx,cy,t,.1+i*.4,.8,{seed:32+i,dens:.8});brackets(cx,cy,sz*.62,sz*.14,ease((t-.9-i*.4)/.4));});}
function fUnsure(b,t){const [x,y,w,h]=b;bird(w*.46,false,x+w*.32,y+h*.5,t,.1,1.1,{seed:36,bright:.42,dens:.8});
  ctx.save();ctx.globalAlpha=ease((t-.9)/.6);ctx.fillStyle='#fff';ctx.font='italic 560px F, serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('?',x+w*.78,y+h*.52);ctx.restore();}
function fReview(b,t){const [x,y,w,h]=b,cy=y+h*.5,r=w*.15;[0,1,2].forEach(i=>{const cx=x+w*(.2+i*.3),t0=.2+i*.5;ring(cx,cy,r,t,t0,.9);const a=ease((t-t0-.7)/.4);if(a<=0)return;stroke(a,5);ctx.beginPath();
  if(i===0){ctx.moveTo(cx-r*.4,cy);ctx.lineTo(cx-r*.1,cy+r*.3);ctx.lineTo(cx+r*.45,cy-r*.3);}else if(i===1){ctx.moveTo(cx-r*.3,cy-r*.3);ctx.lineTo(cx+r*.3,cy+r*.3);ctx.moveTo(cx+r*.3,cy-r*.3);ctx.lineTo(cx-r*.3,cy+r*.3);}else{ctx.moveTo(cx-r*.35,cy);ctx.lineTo(cx+r*.35,cy);}ctx.stroke();});}
function fMap(b,t){const [x,y,w,h]=b;for(let i=1;i<6;i++)dotLine(u=>[x+u*w,y+h*i/6],60,t,0,1.2,.16,1.6);for(let i=1;i<6;i++)dotLine(u=>[x+w*i/6,y+u*h],60,t,0,1.2,.16,1.6);
  [[.3,.42,0],[.62,.3,1],[.5,.7,0],[.8,.62,0]].forEach((p,i)=>{const cx=x+w*p[0],cy=y+h*p[1],t0=.5+i*.35;ring(cx,cy,34,t,t0,.7);dotLine(u=>[cx,cy+34+u*34],6,t,t0+.3,.3,.9,2.1);
    const a=ease((t-t0-.4)/.3);ctx.fillStyle='rgba(255,255,255,'+a+')';ctx.beginPath();ctx.arc(cx,cy,9,0,7);ctx.fill();
    if(p[2]){ctx.fillStyle='rgba(255,255,255,'+a+')';ctx.beginPath();ctx.arc(cx+34,cy-34,20,0,7);ctx.fill();ctx.fillStyle='#000';ctx.font='700 26px G, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('5',cx+34,cy-33);}});}
function fSearch(b,t){const [x,y,w,h]=b,cx=x+w*.36,cy=y+h*.44,r=w*.2;ring(cx,cy,r,t,.1,1.1);dotLine(u=>[cx+r*.72+u*r*.9,cy+r*.72+u*r*.9],20,t,.8,.5,.9,2.4);
  const bx=x+w*.74,by=y+h*.2,bw=w*.2,bh=h*.55,P=[[bx,by],[bx+bw,by],[bx+bw,by+bh],[bx+bw/2,by+bh*.8],[bx,by+bh]];dotLine(polyU(P,true),150,t,.9,1.2,.95,2.3);}
function fOffline(b,t){const [x,y,w,h]=b,cy=y+h*.5;dotLine(u=>[x+w*.04+u*w*.38,cy],30,t,.1,.8,.9);dotLine(u=>[x+w*.58+u*w*.38,cy],30,t,.1,.8,.9);
  const a=ease((t-.5)/.4);stroke(a*.9,5);ctx.beginPath();ctx.moveTo(x+w*.46,cy-30);ctx.lineTo(x+w*.54,cy+30);ctx.moveTo(x+w*.54,cy-30);ctx.lineTo(x+w*.46,cy+30);ctx.stroke();
  for(let i=0;i<3;i++){const p=clamp((t-1.3-i*.3)/1.4),px=x+w*(.06+i*.07)+p*w*.8,aa=ease((t-.9-i*.15)/.3);if(aa<=0)continue;dotRect(px-22,cy-70-i*0,44,44,8,10,t,0,.01,aa);}}
function fCamera(b,t){const [x,y,w,h]=b,cx=x+w*.5,cy=y+h*.42;ring(cx,cy,w*.34,t,.1,1.2);ring(cx,cy,w*.22,t,.3,1.1,.8);ring(cx,cy,w*.1,t,.5,1,.6);
  brackets(cx,cy,w*.07+ease((t-1.2)/.5)*0,w*.04,ease((t-1.1)/.3));
  const ty=y+h*.9;for(let i=0;i<31;i++){const a=ease((t-.2-i*.02)/.3);stroke(.9*a,i%5?2:4);ctx.beginPath();const px=x+w*.1+i*w*.8/30;ctx.moveTo(px,ty);ctx.lineTo(px,ty-(i%5?14:26));ctx.stroke();}
  const sx=x+w*.1+w*.8*(.15+.5*easeIO((t-1)/1.4));ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(sx,ty-42,8,0,7);ctx.fill();}
function fWidgets(b,t){const [x,y,w,h]=b;dotRect(x+w*.04,y+h*.1,w*.56,h*.36,34,11,t,.1,1.2);dotRect(x+w*.66,y+h*.1,w*.3,h*.17,34,11,t,.4,1);dotRect(x+w*.66,y+h*.3,w*.3,h*.17,34,11,t,.6,1);
  ring(x+w*.2,y+h*.78,w*.1,t,.9,.9);ring(x+w*.5,y+h*.78,w*.1,t,1.1,.9);bird(w*.16,false,x+w*.3,y+h*.28,t,.6,.8,{seed:44,dens:.7});}
function fBoard(b,t){const [x,y,w,h]=b,base=y+h*.92;[[.18,.45],[.4,.75],[.62,.55]].forEach((p,i)=>{const hh=h*p[1]*ease((t-.1-i*.3)/.9),bx=x+w*p[0],bw=w*.2;if(hh>12)dotRect(bx,base-hh,bw,hh,10,11,t,0,.01);
  const a=ease((t-.9-i*.3)/.4);ctx.save();ctx.globalAlpha=a;ctx.fillStyle='#fff';ctx.font='italic 90px F, serif';ctx.textAlign='center';ctx.fillText(['2','1','3'][i],bx+bw/2,base-hh-24);ctx.restore();});}
function fFeedback(b,t){const [x,y,w,h]=b,bx=x+w*.12,by=y+h*.14,bw=w*.76,bh=h*.5;const P=[[bx+60,by],[bx+bw-60,by],[bx+bw,by+60],[bx+bw,by+bh-60],[bx+bw-60,by+bh],[bx+bw*.38,by+bh],[bx+bw*.28,by+bh+90],[bx+bw*.24,by+bh],[bx+60,by+bh],[bx,by+bh-60],[bx,by+60]];
  dotLine(polyU(P,true),260,t,.1,1.6,.95,2.4);for(let i=0;i<3;i++){const a=ease((t-1.4-i*.2)/.3);ctx.fillStyle='rgba(255,255,255,'+a+')';ctx.beginPath();ctx.arc(bx+bw*.34+i*bw*.16,by+bh*.5,12,0,7);ctx.fill();}}
"""


def announce_reel():
    T0, cs = 3.4, 1.4
    F0, step = 7.2, 3.1
    tail = F0 + len(FEATURES) * step                     # 44.4
    dur = tail + 5.6
    body = blk('Something lurks<br><em>around the corner.</em>', .4, T0 - .25, 108)
    body += blk(f'<div class="eb">Out of the dark</div>BioMap <em>{VERSION}</em><div class="s" style="font-size:38px">Everything it does. Forty-odd seconds.</div>', T0 + 1.5, F0 - .3, 120)
    sc = f'if(t<{F0 - .6}){{ctx.globalAlpha=1-clamp((t-{F0 - 1.0})/.4);brk(t,{T0},{cs});ctx.globalAlpha=1;}}'
    starts = [T0]
    for i, (hl, sub, motif) in enumerate(FEATURES):
        a = F0 + i * step; b = a + step - .1; starts.append(a)
        body += blk(f'<div class="eb">{i + 1:02d} / {len(FEATURES):02d}</div>{hl}<div class="s" style="font-size:36px">{sub}</div>', a + .15, b, 88)
        sc += f'if(t>={a}&&t<{b + .4}){{ctx.globalAlpha=1-clamp((t-{b})/.4);{motif}({json.dumps(BOX)},t-{a});ctx.globalAlpha=1;}}'
    body += blk(f'<div class="eb">BioMap {VERSION}</div>Look <em>closer.</em>', tail + .3, None, 150)
    sc += f'if(t>={tail}){{ctx.globalAlpha=1;mHero({json.dumps(BOX)},t-{tail});}}'
    body += D.foot(1080, 1920, 330, tail + .6)
    html = D.page(body, sc)
    html = html.replace('function SCENE', BRK + FEAT_JS + '\nfunction SCENE')

    def audio(out):
        buf = np.zeros((int(dur * A.SR), 2)); p = A.pad(dur, [A.A3, A.E4, A.B4], .03); buf[:, 0] += p; buf[:, 1] += p
        break_audio(buf, T0, cs)
        notes = [A.E5, A.G5, A.A5, A.C6, A.G5, A.A5, A.E5, A.G5]
        for k, at in enumerate(starts[1:]):
            A.place(buf, A.pluck(notes[k % len(notes)], 1.0, .16), at)
            if k % 2:
                A.phrase(at + .6, [A.CH(3000, 4200), A.CH(3600, 4600)], buf, .06, -.3 if k % 4 == 1 else .3)
        A.place(buf, A.pluck(A.A5, 2.6, .2), tail); A.place(buf, A.pluck(A.E6, 2.6, .13), tail + .05)
        A.phrase(tail + .9, [A.CH(3400, 4600), A.CH(4200, 3200, .2), A.CH(3600, 4800, .16)], buf, .10, 0)
        finish(buf, dur, out)
    return html, dur, audio


REELS = {'free': ('01-breaking-free', free_reel), 'announce': ('02-biomap-1-8-5-announcement', announce_reel)}


def main(which='all'):
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(channel='chrome')
        pg = br.new_page(viewport={'width': 1080, 'height': 1920})
        pg.on('pageerror', lambda e: print('JS error:', e))
        for key, (name, fn) in REELS.items():
            if which not in ('all', key):
                continue
            html, dur, audio = fn()
            mp4 = OUT / f'{name}.mp4'
            D.reel(pg, 'lurks-' + name, html, dur, mp4)
            with tempfile.TemporaryDirectory() as d:
                wav = pathlib.Path(d) / 'a.wav'; audio(wav); D.mux(mp4, wav)
        br.close()


def preview(which, times):
    """Stills at given times, to eyeball a Reel without rendering it: python3 -c 'import build_lurk_reels as b; b.preview("free",[1,5,7])'"""
    from playwright.sync_api import sync_playwright
    html, dur, _ = REELS[which][1]()
    with sync_playwright() as p:
        br = p.chromium.launch(channel='chrome'); pg = br.new_page(viewport={'width': 1080, 'height': 1920})
        pg.on('pageerror', lambda e: print('JS error:', e))
        for t in times:
            D.shot(pg, f'preview-{which}', html, (1080, 1920), OUT.parent / f'_prev-{which}-{t}.png', t=t)
        br.close()


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'all')
