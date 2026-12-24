import sys,subprocess,math,random,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,DUR=1080,1920,30,15
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
CREAM=(244,234,216);GOLD=(255,178,62);RED=(196,22,30)
S='/home/claude/src/'
def fit(p):
    im=Image.open(S+p).convert('RGB');r=max(W/im.width,H/im.height)
    im=im.resize((math.ceil(im.width*r),math.ceil(im.height*r)),Image.LANCZOS)
    x=(im.width-W)//2;y=(im.height-H)//2;return im.crop((x,y,x+W,y+H))
rng=np.random.default_rng(4)
_n=cv2.resize(rng.random((480,270)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
_n2=rng.random((H,W)).astype(np.float32)
WEAR=np.clip(1-((_n>.80)&(_n2>.62))*.55,0,1)
def line(txt,size,col,maxw=940,sk=.16):
    f=ImageFont.truetype(AN,size)
    while f.getlength(txt)>maxw-sk*size: size-=2;f=ImageFont.truetype(AN,size)
    a,b,c,d=f.getbbox(txt);w,h=c-a,d-b;pad=6
    im=Image.new('RGBA',(int(w+sk*h)+2*pad,h+2*pad),(0,0,0,0))
    big=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(big).text((pad-a,pad-b),txt,font=f,fill=col+(255,))
    return big.transform(im.size,Image.AFFINE,(1,sk,-sk*(h+pad),0,1,0),Image.BICUBIC)
def stroke(w,h,col,seed):
    r=random.Random(seed);im=Image.new('RGBA',(w*2,h*2),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(26):
        y=h*2*(.12+.76*i/25);x0=r.uniform(0,.05)*w*2;x1=w*2*(1-r.uniform(0,.06))
        d.line((x0,y+r.uniform(-2,2),x1,y+r.uniform(-3,3)-h*.10),fill=col+(255,),width=int(h*2/16))
    return im.resize((w,h),Image.LANCZOS)
def paste(ov,im,cx,y): ov.alpha_composite(im,(int(cx-im.width/2),int(y)))
def shadowed(ov,wear=True):
    a=np.array(ov)
    if wear: a[:,:,3]=(a[:,:,3]*WEAR).astype(np.uint8)
    o=Image.fromarray(a);al=ov.split()[3];sh=Image.new('RGBA',ov.size,(0,0,0,0))
    b=al.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5)).resize((W,H)).point(lambda v:min(255,int(v*1.5)))
    sh.putalpha(b);out=Image.new('RGBA',ov.size,(0,0,0,0));out.alpha_composite(sh);out.alpha_composite(sh.transform(ov.size,Image.AFFINE,(1,0,-5,0,1,-7)));out.alpha_composite(o);return out
def logo(ov,y=1640,h=170):
    l=Image.open(S+'songclips/bodybox_music_tape_logo.png').convert('RGBA');l=l.resize((round(l.width*h/l.height),h),Image.LANCZOS);paste(ov,l,W/2,y)
def small(txt,size=36,col=CREAM):
    f=ImageFont.truetype(AN,size);t=' '.join(txt);w=int(f.getlength(t));im=Image.new('RGBA',(w+280,size+20),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((140,0),t,font=f,fill=col+(255,));y=size*.78
    d.line((0,y,115,y),fill=RED+(255,),width=4);d.line((w+165,y,w+280,y),fill=RED+(255,),width=4);return im
def layers0(s):
    """returns list of (rgba layer,start time)"""
    kind=s['kind'];L=[]
    new=lambda:Image.new('RGBA',(W,H),(0,0,0,0))
    if kind=='lyric':
        gta=s['art'].startswith(('gta','crewart'))
        lines=s['lines'];ims=[line(t.lstrip('*'),s.get('size',124),GOLD if t[0]=='*' else CREAM) for t in lines]
        tot=sum(i.height+4 for i in ims);y=1600-tot
        base=new()
        if gta: paste(base,small('BODY, MIND & HEART',34),W/2,y-74)
        logo(base);L.append((shadowed(base,False),0))
        for k,im in enumerate(ims):
            o=new();paste(o,im,W/2,y);y+=im.height+4;L.append((shadowed(o),.5+.75*k))
    elif kind in('tonight','up'):
        y=s.get('y',1235)
        o=new();paste(o,line(s['big'],215 if kind=='tonight' else 170,GOLD),W/2,y);h=o.getbbox();L.append((shadowed(o),.3));y=h[3]+12
        o=new();t=line(s['slab'],96,CREAM,860);st=stroke(t.width+110,t.height+34,RED,3);paste(o,st,W/2,y);paste(o,t,W/2,y+14);y+=st.height+4
        L.append((shadowed(o,False),.9))
        b=new();paste(b,small(s['sub'],32),W/2,y+12);logo(b,1675,150);L.insert(0,(shadowed(b,False),0))
    return L
def scrim(img,top):
    y=np.arange(H,dtype=np.float32);a=np.clip((y-top)/200,0,1)*np.clip((1760-y)/110,0,1)*.62
    return (np.array(img)*(1-a)[:,None,None]).astype(np.uint8)
def poster(s):
    if s.get('noscrim'): return layers(s),np.array(fit(s['art']))
    return layers(s),scrim(fit(s['art']),s.get('scrim',1060))
def still(s,out):
    L,b=poster(s);im=Image.fromarray(b).convert('RGBA')
    for l,_ in L: im.alpha_composite(l)
    im.convert('RGB').save(out,quality=92)
def video(s,out):
    L,base=poster(s);pre=[]
    for l,t in L:
        x0,y0,x1,y1=l.getbbox();a=np.array(l.crop((x0,y0,x1,y1)));al=a[:,:,3:]/255.;pre.append((x0,y0,x1,y1,(a[:,:,:3]*al).astype(np.float32),al.astype(np.float32),t))
    lum=cv2.GaussianBlur(cv2.resize(base,(W//4,H//4)),(0,0),14);glow=cv2.resize(lum,(W,H))
    R=random.Random(s['id']);P=[(R.uniform(0,W),R.uniform(300,1500),R.uniform(-14,14),R.uniform(-34,-8),R.uniform(1.2,3.4),R.uniform(0,6.3)) for _ in range(70)]
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(s['ss']),'-t',str(DUR),'-i','hol/song.wav','-af',f'afade=in:d=0.5,afade=out:st={DUR-1.5}:d=1.5','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    N=FPS*DUR
    for i in range(N):
        t=i/FPS;z=1+s.get('zoom',.05)*i/N
        fr=cv2.warpAffine(base,cv2.getRotationMatrix2D((W/2,H*.40),0,z),(W,H),flags=cv2.INTER_LINEAR)
        g=.16+.10*math.sin(t*2.1)+.05*math.sin(t*7.3)
        fr=cv2.addWeighted(fr,1,glow,max(0,g),0)
        d=np.zeros((H//2,W//2,3),np.uint8)
        for x,y,vx,vy,r,ph in P:
            q=.5+.5*math.sin(t*1.7+ph);c=(int(245*q),int(140*q),int(60*q))
            cv2.circle(d,(int(((x+vx*t)%W)*4),int((y+vy*t)*4)),int(r*4),c,-1,cv2.LINE_AA,3)
        fr=cv2.add(fr,cv2.resize(d,(W,H)))
        for x0,y0,x1,y1,c,a,ts in pre:
            k=min(1,max(0,(t-ts)/.35)) if ts else 1
            if k<=0: continue
            k=1-(1-k)**3;roi=fr[y0:y1,x0:x1];roi[:]=(roi*(1-a*k)+c*k).astype(np.uint8)
        if i<8: fr=cv2.convertScaleAbs(fr,alpha=.3+.7*i/8)
        p.stdin.write(fr.tobytes())
    p.stdin.close();p.wait()

def layers(s):
    L=[];new=lambda:Image.new('RGBA',(W,H),(0,0,0,0));ims=[]
    for t in s['lines']:
        if t[0]=='#':
            tx=line(t[1:],92 if not s.get('cover') else 74,CREAM,820 if not s.get('cover') else 540);st=stroke(tx.width+110,tx.height+32,RED,3);c=Image.new('RGBA',st.size,(0,0,0,0));c.alpha_composite(st);c.alpha_composite(tx,((st.width-tx.width)//2,13));ims.append((c,False))
        else: ims.append((line(t.lstrip('*'),s.get('size',128),GOLD if t[0]=='*' else CREAM,960),True))
    tot=sum(i.height+8 for i,_ in ims);sub=s.get('sub')
    y=s.get('bottom',1610)-tot-(60 if sub else 0)
    for k,(im,wr) in enumerate(ims):
        o=new();paste(o,im,W/2,y);y+=im.height+8;L.append((shadowed(o,wr),.6+.8*k))
    if sub: o=new();paste(o,small(sub,32),W/2,y+10);L.append((shadowed(o,False),.6+.8*len(ims)))
    if s.get('tape'): o=new();logo(o,1665,165);L.insert(0,(shadowed(o,False),0))
    return L
