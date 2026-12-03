import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
clips="2504 2510 2512 2516 2517 2521 2528 2534 2536 2537 2539 2541 2546".split()
out={}
for c in clips:
    f=f"norm/IMG_{c}.mov"
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language="es",word_timestamps=True,vad_filter=True,initial_prompt="Recorrido de una residencia en Antigua Gardens. Blanca Oliva de Espacio Inmobiliario. Walk-in closet, terraza española.")
    ws=[[w.word.strip(),round(w.start,2),round(w.end,2)] for s in segs for w in s.words]
    out[c]=ws; print(c,"|"," ".join(f"{w}({s})" for w,s,e in ws),flush=True)
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
