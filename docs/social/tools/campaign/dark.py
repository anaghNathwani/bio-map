"""Shared engine for the black, stippled "lurks" look: a canvas drawn as a pure function of time (window.render(t)),
text blocks that fade/rise on a timeline, and one motif library (stippled bird mark, viewfinder brackets, the wall, dotted
paths, shards). Used by build_weird.py ("Birds are weird.") and build_lurk_reels.py (break-free Reel, 1.8.5 announcement).

Posters call render(999) (everything fully drawn); Reels step render(t) frame by frame (Playwright -> ffmpeg).
"""
import pathlib, subprocess, shutil, tempfile, wave, json
import numpy as np

HERE = pathlib.Path(__file__).parent
SRC = HERE / 'src'
IGSRC = '../../instagram/src/fonts'         # fonts, relative to tools/campaign/src/*.html
FPS = 30
BIRD = "M6 27C11 14 21 7 34 7c2.7 0 5 .4 7 1.1-1.8 1-3.3 2.3-4.4 4C40 12.4 43 13.4 45 15.3c-3 .3-5.6 1.4-7.7 3.2 1 6.7-1.2 13-6.4 17.6C25.8 41.4 18.8 43.6 11 42.4c3.6-1 6.6-2.9 8.8-5.5-5-.4-9.4-3-12.2-7.1 2.6.7 5.1.6 7.4-.4C11 27.8 7.9 25 6 21.2"

CSS = """
@font-face{font-family:F;src:url(%(f)s/fraunces-latin-standard-normal.woff2);font-weight:100 900}
@font-face{font-family:F;font-style:italic;src:url(%(f)s/fraunces-latin-wght-italic.woff2);font-weight:100 900}
@font-face{font-family:G;src:url(%(f)s/geist-latin-wght-normal.woff2);font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%%;height:100%%;overflow:hidden;background:#000}
canvas{position:absolute;inset:0}
.blk{position:absolute;left:8%%;right:8%%;font-family:F,serif;color:#fff;line-height:1.04;letter-spacing:-.02em}
.blk em{font-style:italic}
.eb{font-family:G,sans-serif;font-size:26px;letter-spacing:.24em;text-transform:uppercase;color:#9b968a;margin-bottom:26px}
.s{font-family:G,sans-serif;line-height:1.5;color:#9b968a;margin-top:22px;letter-spacing:.01em;max-width:86%%}
.foot{position:absolute;left:8%%;right:8%%;display:flex;align-items:center;gap:16px;font-family:G,sans-serif;font-size:24px;letter-spacing:.24em;color:#9b968a}
.big{font-family:F,serif;font-style:italic;color:#fff;line-height:1}
[data-a]{opacity:0}
"""

LIB = r"""
const W=innerWidth,H=innerHeight;
const cv=document.getElementById('cv');cv.width=W;cv.height=H;const ctx=cv.getContext('2d');
const BIRDP=new Path2D(__BIRD__);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=t=>1-Math.pow(1-clamp(t),3);
const easeIO=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
const mul=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const RESET=()=>ctx.setTransform(1,0,0,1,0,0);
const cache={};
// Dots filling the bird mark, in local pixels around its centre. size = approx width of the mark; flip faces it left.
function birdDots(size,flip,seed,dens=1){
  const key=[size,flip,seed,dens].join();if(cache[key])return cache[key];
  const r=mul(seed),s=size/40,fx=flip?-1:1,dots=[];
  ctx.setTransform(fx*s,0,0,s,-fx*s*25.5,-s*25);
  const n=Math.floor(size*20*dens);let k=0;
  while(dots.length<n&&k++<400000){const x=(r()-.5)*size*1.3,y=(r()-.5)*size*1.3;
    if(ctx.isPointInPath(BIRDP,x,y))dots.push({x,y,r:.9+r()*1.2,a:.3+.5*r(),th:r()});}
  RESET();return cache[key]=dots;
}
function drawDots(dots,cx,cy,t,t0,dur,bright=1,clipX=1e9){
  for(const d of dots){const p=clamp((t-t0-d.th*dur)/.35);if(p<=0)continue;const x=cx+d.x;if(x>clipX)continue;
    ctx.fillStyle='rgba(255,255,255,'+(d.a*bright*p).toFixed(3)+')';ctx.beginPath();ctx.arc(x,cy+d.y,d.r,0,7);ctx.fill();}
}
// dotted outline + eye
function birdLine(size,flip,cx,cy,alpha,clipX=1e9,eye='open'){
  if(alpha<=0)return;const s=size/40,fx=flip?-1:1;
  ctx.save();ctx.beginPath();ctx.rect(0,0,clipX,H);ctx.clip();
  ctx.setTransform(fx*s,0,0,s,cx-fx*s*25.5,cy-s*25);
  ctx.strokeStyle='rgba(255,255,255,'+(.95*alpha)+')';ctx.lineCap='round';ctx.lineWidth=3.2/s;ctx.setLineDash([.1/s,5.5/s]);ctx.stroke(BIRDP);
  ctx.setLineDash([]);ctx.fillStyle='rgba(255,255,255,'+alpha+')';
  if(eye==='closed'){ctx.strokeStyle='rgba(255,255,255,'+alpha+')';ctx.lineWidth=2.2/s;ctx.beginPath();ctx.moveTo(31.8,14.6);ctx.lineTo(35.2,14.6);ctx.stroke();}
  else{ctx.beginPath();ctx.arc(33.5,14.5,1.6,0,7);ctx.fill();}
  ctx.restore();
}
// a bird: dots + outline, appearing from t0 over dur
function bird(size,flip,cx,cy,t,t0,dur,o={}){
  const dots=birdDots(size,flip,o.seed||3,o.dens||1),br=o.bright==null?1:o.bright;
  drawDots(dots,cx,cy,t,t0,dur,br,o.clipX);birdLine(size,flip,cx,cy,ease((t-t0)/(dur+.2))*br,o.clipX,o.eye);
}
function brackets(cx,cy,b,L,alpha,clipX=1e9){
  if(alpha<=0)return;ctx.save();ctx.beginPath();ctx.rect(0,0,clipX,H);ctx.clip();
  ctx.strokeStyle='rgba(255,255,255,'+(.85*alpha)+')';ctx.lineWidth=2.4;ctx.lineCap='square';ctx.beginPath();
  for(const [sx,sy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const px=cx+sx*b,py=cy+sy*b;ctx.moveTo(px,py-sy*L);ctx.lineTo(px,py);ctx.lineTo(px-sx*L,py);}
  ctx.stroke();ctx.restore();
}
function wall(edge,top,bottom,alpha=1,dx=0,dy=0){
  if(alpha<=0)return;const g=ctx.createLinearGradient(edge,0,W,0);g.addColorStop(0,'#141414');g.addColorStop(1,'#050505');
  ctx.save();ctx.globalAlpha=alpha;ctx.translate(dx,dy);ctx.fillStyle=g;ctx.fillRect(edge,top,W-edge,bottom-top);
  ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(edge,top);ctx.lineTo(edge,bottom);ctx.stroke();
  ctx.strokeStyle='rgba(255,255,255,.22)';ctx.beginPath();ctx.moveTo(edge,bottom);ctx.lineTo(W,bottom);ctx.stroke();ctx.restore();
}
function dotLine(pts,n,t,t0,dur,alpha=1,r=2.2){ // dots along a polyline function pts(u)->[x,y], appearing in order
  for(let i=0;i<n;i++){const u=i/(n-1),p=clamp((t-t0-u*dur)/.3);if(p<=0)continue;const [x,y]=pts(u);
    ctx.fillStyle='rgba(255,255,255,'+(.9*alpha*p)+')';ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill();}
}
function dotRect(x,y,w,h,rad,step,t,t0,dur,alpha=1){ // dotted rounded rectangle outline
  const per=2*(w+h-4*rad)+2*Math.PI*rad,n=Math.floor(per/step);
  const pt=u=>{let d=u*per;const a=w-2*rad,b=h-2*rad;
    if(d<a)return[x+rad+d,y];d-=a;if(d<Math.PI*rad/2){const th=d/rad;return[x+w-rad+Math.sin(th)*rad,y+rad-Math.cos(th)*rad];}d-=Math.PI*rad/2;
    if(d<b)return[x+w,y+rad+d];d-=b;if(d<Math.PI*rad/2){const th=d/rad;return[x+w-rad+Math.cos(th)*rad,y+h-rad+Math.sin(th)*rad];}d-=Math.PI*rad/2;
    if(d<a)return[x+w-rad-d,y+h];d-=a;if(d<Math.PI*rad/2){const th=d/rad;return[x+rad-Math.sin(th)*rad,y+h-rad+Math.cos(th)*rad];}d-=Math.PI*rad/2;
    if(d<b)return[x,y+h-rad-d];d-=b;const th=d/rad;return[x+rad-Math.cos(th)*rad,y+rad-Math.sin(th)*rad];};
  dotLine(pt,n,t,t0,dur,alpha,2.1);
}
function ring(cx,cy,r,t,t0,dur,alpha=1){dotLine(u=>[cx+r*Math.cos(u*6.2832),cy+r*Math.sin(u*6.2832)],Math.floor(r*.45),t,t0,dur,alpha,2.1);}
// timeline for DOM text: [data-a] fades/rises in, [data-b] out
function txt(t){document.querySelectorAll('[data-a]').forEach(el=>{const a=+el.dataset.a,b=el.dataset.b?+el.dataset.b:1e9,d=+(el.dataset.d||.5);
  const i=ease((t-a)/d),o=clamp((t-b)/.35);const pop=el.dataset.pop?1+(1-(1+2.7*Math.pow(clamp((t-a)/d)-1,3)+1.7*Math.pow(clamp((t-a)/d)-1,2)))*.14*-1:1;
  el.style.transformOrigin='0 100%';el.style.opacity=(i*(1-o)).toFixed(3);el.style.transform='translateY('+((1-i)*(el.dataset.pop?10:26)-o*16).toFixed(1)+'px) scale('+(el.dataset.pop?pop:1).toFixed(4)+')';});}
window.render=function(t){ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);SCENE(t);txt(t);};
""".replace('__BIRD__', json.dumps(BIRD))

MOTIFS = r"""
// every motif draws inside box b=[x,y,w,h]; t = seconds since the motif's scene started (999 = fully drawn)
function mHero(b,t){const [x,y,w,h]=b;bird(w*.62,false,x+w*.5,y+h*.5,t,.1,1.4,{seed:5});}
function mCrow(b,t){const [x,y,w,h]=b,cx=x+w*.5,cy=y+h*.5,size=w*.58,s=size/40;bird(size,false,cx,cy,t,.1,1.2,{seed:7});
  const hx=cx+10.5*s,hy=cy-12.5*s,k=ease((t-1)/.9);brackets(hx,hy,size*(.55-.3*k),size*.09,ease((t-.9)/.4));}
function mHum(b,t){const [x,y,w,h]=b,cx=x+w*.36,cy=y+h*.5,size=w*.5;bird(size,true,cx,cy,t,.1,1.2,{seed:9});
  for(let i=0;i<5;i++){const a=ease((t-.9-i*.14)/.3);if(a<=0)continue;const px=cx+size*.62+i*size*.17;
    ctx.strokeStyle='rgba(255,255,255,'+(a*(1-i*.15))+')';ctx.lineWidth=3;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(px,cy-20);ctx.lineTo(px+18,cy);ctx.lineTo(px,cy+20);ctx.stroke();}}
function mSleep(b,t){const [x,y,w,h]=b,cx=x+w*.5,cy=y+h*.38;bird(w*.42,false,cx,cy,t,.1,1.2,{seed:11,eye:'closed'});
  dotLine(u=>[x+w*.04+u*w*.92,y+h*.78+Math.sin(u*15)*h*.035],80,t,.5,1.4,.65);
  dotLine(u=>[x+w*.14+u*w*.7,y+h*.9+Math.sin(u*11+1)*h*.025],55,t,.8,1.4,.35);}
function mGodwit(b,t){const [x,y,w,h]=b,p0=[x+w*.06,y+h*.86],p1=[x+w*.5,y+h*-.1],p2=[x+w*.92,y+h*.34];
  const pts=u=>[(1-u)*(1-u)*p0[0]+2*(1-u)*u*p1[0]+u*u*p2[0],(1-u)*(1-u)*p0[1]+2*(1-u)*u*p1[1]+u*u*p2[1]];
  dotLine(pts,100,t,.2,2.4,.85);const u=clamp((t-.2)/2.5),hd=pts(u);bird(w*.2,false,hd[0],hd[1]-w*.05,t,.1,.5,{seed:13});}
function mOwls(b,t){const [x,y,w,h]=b,sz=w*.2;const P=[[.14,.30],[.38,.26],[.62,.30],[.86,.26],[.26,.68],[.5,.64],[.74,.68]];
  P.forEach((p,i)=>bird(sz,i%2===1,x+w*p[0],y+h*p[1],t,.1+i*.16,.7,{seed:20+i,dens:.7}));}
// quiz: a bird half hidden behind the wall, in brackets; the wall fades away at `reveal`
function mPeek(b,t,reveal){const [x,y,w,h]=b,edge=x+w*.66,cx=x+w*.5,cy=y+h*.5,size=Math.min(w*.6,h*.9);
  const open=ease((t-reveal)/.9),wa=1-open;bird(size,true,cx,cy,t,.1,1.3,{seed:15});
  wall(edge,y-h*.05,y+h*1.05,wa);brackets(cx,cy,size*.55,size*.12,ease((t-.9)/.5),wa>.02?edge:1e9);}
"""


def page(body, scene_js, extra_css=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS % dict(f=IGSRC)}{extra_css}</style></head><body>'
            f'<canvas id="cv"></canvas>{body}<script>{LIB}\n{MOTIFS}\nfunction SCENE(t){{{scene_js}}}</script></body></html>')


def foot_svg(size):
    return (f'<svg viewBox="0 0 48 48" width="{size}" height="{size}" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{BIRD}"/><circle cx="33.5" cy="14.5" r="1.4" fill="#fff" stroke="none"/></svg>')


def foot(w, h, bottom, a=None):
    da = f' data-a="{a}" data-d=".5"' if a is not None else ''
    return f'<div class="foot" style="bottom:{bottom}px;font-size:{w * .022:.0f}px"{da}>{foot_svg(int(w * .045))}<span>BIOMAP</span></div>'


# ------------------------------------------------------------------ rendering
def _write(name, html):
    SRC.mkdir(exist_ok=True)
    p = SRC / f'{name}.html'
    p.write_text(html)
    return p.as_uri()


def shot(pg, name, html, size, out, t=999):
    pg.set_viewport_size({'width': size[0], 'height': size[1]})
    pg.goto(_write(name, html)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
    pg.evaluate(f'render({t})')
    pg.screenshot(path=str(out), type='png')


def reel(pg, name, html, dur, out):
    pg.set_viewport_size({'width': 1080, 'height': 1920})
    pg.goto(_write('reel-' + name, html)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    tmp = pathlib.Path(tempfile.mkdtemp())
    pg.set_default_timeout(120000)
    for i in range(int(dur * FPS)):
        for attempt in range(4):                         # a screenshot occasionally stalls; retry the same frame
            try:
                pg.evaluate(f'render({i / FPS})')
                pg.screenshot(path=str(tmp / f'{i:05d}.jpg'), type='jpeg', quality=94)
                break
            except Exception as e:
                print('frame', i, 'retry', attempt, type(e).__name__, flush=True)
                if attempt == 3:
                    raise
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(tmp / '%05d.jpg'),
                    '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                    '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-movflags', '+faststart', str(out)], check=True)
    shutil.rmtree(tmp)
    print('reel', out.name, f'{dur}s', f'{out.stat().st_size / 1e6:.1f} MB', flush=True)


def mux(mp4, wav):
    tmp = pathlib.Path(mp4).with_suffix('.tmp.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-16:TP=-2.5:LRA=7', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-shortest', str(tmp)], check=True)
    tmp.replace(mp4)
    print('audio added:', pathlib.Path(mp4).name, flush=True)


def write_wav(buf, out, sr):
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
