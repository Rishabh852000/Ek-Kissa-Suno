# follows each person's head frame by frame and reports sudden jumps (jerk) in the head angle and in its place on screen
import sys,json,numpy as np
from pathlib import Path
from playwright.sync_api import sync_playwright
ep=json.load(open(sys.argv[1],encoding='utf8')); n=len(ep['scenes']); D=4.0; root=Path(sys.argv[2])
JS='''([a,b,D])=>{const out=[];for(let s=a;s<b;s++)for(let i=12;i<D*30;i++){render(s*D+i/30);const r=[s];for(const c of window.EP.scenes[s].characters){const e=document.querySelector('[data-k="'+c.id+'"]');if(!e)continue;
 const f=e.querySelector('clipPath[id^="fc"]').parentNode,m=f.getScreenCTM(),h=[...e.querySelectorAll('g')].pop();r.push(m.e,m.f,Math.atan2(m.b,m.a)*57.3,m.a*m.d-m.b*m.c)}out.push(r)}return out}'''
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport={'width':1080,'height':1920});g.goto((root/'engine.html').resolve().as_uri())
    g.evaluate(f"window.EP={json.dumps(ep)};window.SCENES={json.dumps([D*(i+1) for i in range(n)])}")
    R=g.evaluate(JS,[0,n,D]);b.close()
for s in range(n):
    a=np.array([r[1:] for r in R if r[0]==s]);v=np.diff(a,axis=0);j=np.abs(np.diff(v,axis=0))
    if not j.size: print('scene',s+1,'no people'); continue
    print('scene',s+1,'px jump %.2f'%j[:,[k for k in range(a.shape[1]) if k%4<2]].max(),'angle jump %.3f'%j[:,2::4].max(),'| travel px/s %.0f'%np.abs(v[:,:2]).sum(1).mean().__mul__(30),'zoom x%.2f'%(np.sqrt(abs(a[-1,3]/a[0,3]))))
