import numpy as np, subprocess, sys, os
from PIL import Image
# usage: monafilm.py <prefix MONA_GTA|MONA_3D> <out.mp4> a_end,b_end,b_click,c_end [hp.mp4]
W,H,FPS=1080,1920,30; D='/home/claude/bodybox/mona/'
pre,out=sys.argv[1],sys.argv[2]
a_end,b_end,b_click,c_end=[float(x) for x in sys.argv[3].split(',')]
HPF=sys.argv[4] if len(sys.argv)>4 else None
XF=0.35; LOGO=6.0; SS=42.9; SONG='/home/claude/staycalm/staycalm.mp3'
def load(p,ss,dur):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(dur+0.1),'-i',p,'-vf',f'fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
A=load(D+pre+'1_Gemini.mp4',0,a_end); B=load(D+pre+'2_Gemini.mp4',0,b_end); C=load(D+pre+'3_Gemini.mp4',0,c_end)
TA=a_end; TB=TA+b_end; TC=TB+c_end; DUR=TC+LOGO; TCLICK=TA+b_click
logo_t=SS+(TC-TCLICK)
if HPF is None:
    print('logo song t',round(logo_t,2)); sys.exit()
HP=load(HPF,0,LOGO)
sr=44100
def aud(p,ss,dur):
    return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(dur),'-i',p,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,np.float32).copy()
mix=np.zeros(int(sr*DUR)+sr,np.float32)
def put(sig,t0,g):
    k=int(t0*sr); n=min(len(sig),len(mix)-k); mix[k:k+n]+=sig[:n]*g
def fade(x,s=0.25):
    n=min(int(s*sr),len(x)//2); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
put(fade(aud(D+pre+'1_Gemini.mp4',0,a_end)),0,0.5)
b=fade(aud(D+pre+'2_Gemini.mp4',0,b_end),0.15); kc=int(b_click*sr)
if len(b)>kc: b[kc:]*=np.linspace(1,0.35,len(b)-kc)
put(b,TA,0.55)
put(fade(aud(D+pre+'3_Gemini.mp4',0,c_end)),TB,0.18)
song=aud(SONG,SS,DUR-TCLICK)
fi=np.clip(np.arange(len(song))/(0.25*sr),0,1); fo=np.clip((len(song)-np.arange(len(song)))/(1.5*sr),0,1)
put(song*fi*fo,TCLICK,0.9)
mix=mix[:int(sr*DUR)]
open('/tmp/mona.f32','wb').write(np.clip(mix,-1,1).tobytes())
SEG=[(0,TA,A),(TA,TB,B),(TB,TC,C),(TC,DUR,HP)]
def frame(seg,lt):
    fr=seg[2]; return fr[min(max(int(lt*FPS),0),len(fr)-1)].astype(np.float32)
tmp=out+'.tmp.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','f32le','-ar',str(sr),'-ac','1','-i','/tmp/mona.f32','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',tmp],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
    t=i/FPS
    si=[k for k,s in enumerate(SEG) if s[0]<=t<s[1]+1e-9][0]; s=SEG[si]; lt=t-s[0]
    f=frame(s,lt)
    # dissolve from previous segment over XF (previous clip keeps playing its tail frame)
    if si>0 and lt<XF:
        pv=SEG[si-1]; g=lt/XF; f=f*g+frame(pv,pv[1]-pv[0]-1/FPS)*(1-g)
    if si==0 and lt<0.5: f=f*(lt/0.5)
    dt=t-TCLICK
    if 0<=dt<0.25: f=f+90*(1-dt/0.25)   # soft glow on the play click
    if si==3 and lt<0.5: f=f+(1-lt/0.5)*120
    p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); os.replace(tmp,out); print('ok',round(DUR,2),'click',round(TCLICK,2),'logo song t',round(logo_t,2))
