import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
# mkpost.py <still.png> <out.mp4> <song_start_s> [dur=60] [zoom_dir in|out]
src,out,ss=sys.argv[1],sys.argv[2],float(sys.argv[3])
DUR=float(sys.argv[4]) if len(sys.argv)>4 else 60.0
ZD=sys.argv[5] if len(sys.argv)>5 else 'in'
W,H,FPS=1080,1920,30
im=Image.open(src).convert('RGB')
# cover-fit to 9:16
r=max(W/im.width,H/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
x0=(im.width-W)//2; y0=(im.height-H)//2; im=im.crop((x0,y0,x0+W,y0+H))
clean=np.array(im)[:,:,::-1].copy()
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
logo=Image.open('/home/claude/bmh/bodybox_music_tape_logo.png').convert('RGBA')
lw=170; logo=logo.resize((lw,round(logo.height*lw/logo.width)),Image.LANCZOS)
ov.alpha_composite(logo,(48,H-48-logo.height))
f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',34)
txt='B O D Y B O X   M U S I C'; tw=d.textlength(txt,font=f)
ty=H-48-logo.height//2-22
d.text((W-48-tw+2,ty+2),txt,font=f,fill=(0,0,0,255)); d.text((W-48-tw,ty),txt,font=f,fill=(236,226,214,255))
ova=np.array(ov).astype(np.float32); A=ova[:,:,3:4]/255.0; OC=ova[:,:,2::-1]
base=clean
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-ss',str(ss),'-t',str(DUR),'-i','/home/claude/bmh/bmh.mp3','-filter_complex',f'[1:a]afade=in:d=1.0,afade=out:st={DUR-2.5}:d=2.5[a]',
  '-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
N=int(DUR*FPS)
# overlay (logo + text) must stay fixed: zoom the clean image region only above it? keep simple: zoom whole frame gently, max 6%
for i in range(N):
    q=i/(N-1); z=1+0.06*(q if ZD=='in' else 1-q)
    M=cv2.getRotationMatrix2D((W/2,H*0.42),0,z)
    fr=cv2.warpAffine(base,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    fr=(fr*(1-A)+OC*A).astype(np.uint8)
    if i<15: fr=(fr*(i/15)).astype(np.uint8)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('ok',out)
