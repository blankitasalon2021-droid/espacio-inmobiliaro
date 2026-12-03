import json,os,subprocess,sys,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8")
out=json.load(open("transcripts.json"))
for k in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"raw/{k}.mov","-map","0:a:0","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    if len(a)==0: print(k,"| (sin audio)",flush=True); continue
    segs,info=m.transcribe(a,language="es",word_timestamps=True,vad_filter=True)
    words=[];txt=[]
    for s in segs:
        txt.append(s.text)
        for w in s.words: words.append([w.word,round(w.start,2),round(w.end,2)])
    out[k]={"text":"".join(txt),"words":words}
    print(k,"|","".join(txt),flush=True)
    json.dump(out,open("transcripts.json","w"),ensure_ascii=False,indent=1)
