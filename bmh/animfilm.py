import subprocess, sys, json, os
# animfilm.py <out.mp4> <song_start> '<json list of [clip,start,end]>'
D='/home/claude/bmh/'; SONG=D+'bmh.mp3'
out=sys.argv[1]; SS=float(sys.argv[2]); clips=json.loads(sys.argv[3])
XF=0.3; LOGO=6.0
TC=sum(b-a for _,a,b in clips)-XF*(len(clips)-1)
DUR=TC+LOGO-XF
hp='/tmp/hp_bmh_%d.mp4'%int(SS*100+TC*10)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i','/tmp/hp_bmh.png','-vf','format=yuv420p,loop=-1:1,trim=duration=15','-c:v','libx264','-crf','18','-preset','veryfast','/tmp/hp_bmh_src.mp4'],check=True)
logo_t=SS+TC-XF
subprocess.run(['python3','/home/claude/bbmkit/bars_anim.py','/tmp/hp_bmh_src.mp4',hp,SONG,str(logo_t)],check=True)
args=['ffmpeg','-v','error','-y']
for c,a,b in clips: args+=['-ss',str(a),'-t',str(b-a),'-i',D+c]
args+=['-t',str(LOGO),'-i',hp,'-ss',str(SS),'-t',str(DUR),'-i',SONG]
n=len(clips); fc=[]
for i in range(n):
    fc.append(f'[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,settb=AVTB[v{i}]')
    fc.append(f'[{i}:a]aresample=44100,volume=0.15[a{i}]')
fc.append(f'[{n}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,settb=AVTB[v{n}]')
cur='v0'; off=0
segs=[b-a for _,a,b in clips]+[LOGO]
for i in range(1,n+1):
    off+=segs[i-1]-XF
    fc.append(f'[{cur}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); cur=f'x{i}'
fc.append(f'[{cur}]fade=t=in:d=0.5[vout]')
# clip ambience placed at their start times
starts=[]; t=0
for s in segs[:-1]: starts.append(t); t+=s-XF
for i,st in enumerate(starts):
    ms=int(st*1000); fc.append(f'[a{i}]adelay={ms}|{ms}[d{i}]')
fc.append(f'[{n+1}:a]aresample=44100,volume=0.9,afade=in:d=0.6,afade=out:st={DUR-1.5:.2f}:d=1.5[song]')
fc.append(''.join(f'[d{i}]' for i in range(n))+f'[song]amix=inputs={n+1}:normalize=0:duration=longest,atrim=0:{DUR:.2f}[aout]')
args+=['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',f'{DUR:.2f}',out+'.tmp.mp4']
subprocess.run(args,check=True); os.replace(out+'.tmp.mp4',out); print('ok',out,round(DUR,1))
