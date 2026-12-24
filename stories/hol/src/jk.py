import sys,os,subprocess,math,random,wave,numpy as np,cv2
import hk
from PIL import Image
W,H=1080,1920
_a=None
def env(ss,n=450):
    w=wave.open('hol/song.wav');w.setpos(int(ss*44100));a=np.abs(np.frombuffer(w.readframes(int(44100*(n/30+1))),np.int16).reshape(-1,2).astype(float).mean(1))
    a=a[:len(a)//1470*1470].reshape(-1,1470).mean(1)[:n];a=np.pad(a,(0,max(0,n-len(a))));e=np.clip(a/np.percentile(a,96),0,1.1)
    return e
def art(p):
    im=cv2.cvtColor(cv2.imread('hol/'+p+'.png'),cv2.COLOR_BGR2RGB);h,w=im.shape[:2];r=max(W/w,H/h)
    im=cv2.resize(im,(math.ceil(w*r),math.ceil(h*r)),interpolation=cv2.INTER_LANCZOS4);x=(im.shape[1]-W)//2;y=(im.shape[0]-H)//2;return im[y:y+H,x:x+W].copy()
def shade(im,top):
    y=np.arange(H,dtype=np.float32);a=np.clip((y-top)/220,0,1)*.72;return (im*(1-a)[:,None,None]).astype(np.uint8)
def pre(s):
    out=[]
    for l,t in hk.layers(s):
        bb=l.getbbox();a=np.array(l.crop(bb));al=a[:,:,3:]/255.;out.append((*bb,(a[:,:,:3]*al).astype(np.float32),(al).astype(np.float32),t))
    return out
def rainlayer(seed,n,ln):
    r=random.Random(seed);im=np.zeros((H,W,3),np.uint8)
    for _ in range(n):
        x,y=r.uniform(0,W),r.uniform(0,H);k=r.uniform(.4,1);c=tuple(int(v*k) for v in (120,105,95))
        for dy in(0,-H): cv2.line(im,(int(x*8),int((y+dy)*8)),(int((x-ln*.16)*8),int((y+dy+ln)*8)),c,2,cv2.LINE_AA,3)
    return im
def bg_still(s):
    p=s['art'];cov=s.get('cover')
    b=art(p)
    if not s.get('raw'): b=shade(b,s['top'])
    if p.startswith(('Story','Lions')) : b=(b*(1-np.clip((np.arange(H,dtype=np.float32)-1500)/160,0,1)*.97)[:,None,None]).astype(np.uint8)
    lum=cv2.GaussianBlur(cv2.resize(b,(270,480)),(0,0),14);gl=cv2.resize(lum,(W,H));e=env(s['ss']);R=random.Random(s['id'])
    storm='Story_1' in p or 'Story_2' in p;rain=storm or 'Cub' in p
    L=[(rainlayer(1,170,95),2600),(rainlayer(2,120,150),3500)] if rain else []
    P=[(R.uniform(0,W),R.uniform(200,1700),R.uniform(-16,16),R.uniform(-60,-14),R.uniform(1.2,3.6),R.uniform(0,6.3)) for _ in range(30 if rain else 75)]
    dx,dy=s.get('drift',(0,0));cy=s.get('cy',.40);z0,z1=s.get('z',(1.0,1.07));flashes=[f for f in (2.6,8.3,12.1)] if storm else []
    def f(i):
        t=i/30;u=i/450;z=z0+(z1-z0)*u+(.022*e[i] if not cov else .008*e[i]*0)
        M=cv2.getRotationMatrix2D((W/2+dx,H*cy+dy),0,z);fr=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        g=.06+.26*e[i]**1.5
        for q in flashes:
            if t>=q: g+=.55*math.exp(-(t-q)*7)+(.35*math.exp(-(t-q-.16)*9) if t>q+.16 else 0)
        fr=cv2.addWeighted(fr,1,gl,g,0)
        d=np.zeros((H//2,W//2,3),np.uint8)
        for x,y,vx,vy,r,ph in P:
            k=.5+.5*math.sin(t*1.9+ph);cv2.circle(d,(int(((x+vx*t)%W)*4),int(((y+vy*t)%H)*4)),int(r*4),(int(250*k),int(145*k),int(55*k)),-1,cv2.LINE_AA,3)
        fr=cv2.add(fr,cv2.resize(d,(W,H)))
        for l,v in L: o=int(v*t)%H;fr=cv2.addWeighted(fr,1,np.roll(l,o,0),.62,0)
        return fr
    return f
def bg_clip(s):
    c=cv2.VideoCapture('/home/claude/src/songclips/'+s['clip']);fps=c.get(5);c.set(cv2.CAP_PROP_POS_FRAMES,int(s['at']*fps));y=np.arange(H,dtype=np.float32);a=np.clip((y-s['top'])/220,0,1)*.72
    m=cv2.merge([((1-a)[:,None]*np.ones((1,W),np.float32)*255).astype(np.uint8)]*3);st={'k':-1,'f':None}
    def f(i):
        k=int(i/30*fps)
        while st['k']<k:
            ok,x=c.read();st['k']+=1
            if ok: st['f']=x
        return cv2.multiply(cv2.cvtColor(st['f'],cv2.COLOR_BGR2RGB),m,scale=1/255.)
    return f
def bg_cuts(s):
    fs=[bg_still({**s,'art':a,'id':s['id']+j,'z':(1.0,1.5)}) for j,a in enumerate(s['arts'])];T=s['cut']
    def f(i):
        t=i/30;j=int(t/T);fr=fs[j%len(fs)](min(449,int((t-j*T)*30*1.6)+2));q=t-j*T
        if j and q<.1: fr=cv2.addWeighted(fr,1,np.full_like(fr,(255,215,160)),.55*(1-q/.1),0)
        return fr
    return f
def frames(s):
    bg=(bg_cuts if 'arts' in s else bg_clip if 'clip' in s else bg_still)(s);P=pre(s)
    def f(i):
        t=i/30;fr=bg(i)
        for x0,y0,x1,y1,c,a,ts in P:
            k=min(1,max(0,(t-ts)/.3)) if ts else 1
            if k<=0: continue
            k=1-(1-k)**3;roi=fr[y0:y1,x0:x1];roi[:]=(roi*(1-a*k)+c*k).astype(np.uint8)
        if i<8: fr=cv2.convertScaleAbs(fr,alpha=.3+.7*i/8)
        if i>437: fr=cv2.convertScaleAbs(fr,alpha=(450-i)/13)
        return fr
    return f
def video(s,out):
    f=frames(s);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-ss',str(s['ss']),'-t','15','-i','hol/song.wav','-af','afade=in:d=0.35,afade=out:st=13.7:d=1.3','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for i in range(450): p.stdin.write(np.ascontiguousarray(f(i)).tobytes())
    p.stdin.close();assert p.wait()==0
