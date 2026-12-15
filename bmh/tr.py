from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8')
segs,_=m.transcribe('bmh.mp3',vad_filter=False)
with open('segs.txt','w') as f:
    for s in segs: f.write(f"{s.start:6.1f} {s.end:6.1f} {s.text}\n")
print('done')
