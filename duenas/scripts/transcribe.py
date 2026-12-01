import json,subprocess,numpy as np,sys
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1] if len(sys.argv)>1 else "small",device="cpu",compute_type="int8",cpu_threads=4)
out={}
for n in ['2389','2393','2396','2398','2406','2409','2390','2368','2385','2399']:
    f=f'norm/IMG_{n}.mov'
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language="es",word_timestamps=True,initial_prompt="Casa en venta en San Miguel Dueñas, Portal de Las Rosas, Espacio Inmobiliario.")
    words=[];txt=[]
    for s in segs:
        txt.append(s.text); words+= [[w.word,round(w.start,2),round(w.end,2)] for w in s.words]
    out[n]={"text":"".join(txt),"words":words}; print(n,"|","".join(txt),flush=True)
json.dump(out,open("transcripts.json","w"),ensure_ascii=False,indent=1)
