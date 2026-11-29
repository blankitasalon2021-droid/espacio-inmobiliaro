# Builds Dani's voice bus: each line cleaned, loudness-matched and placed on the timeline.
import subprocess, numpy as np, wave, json, os
from edl import VOICE, TOTAL, WORK, src_path
SR = 48000
os.makedirs(f'{WORK}/aud', exist_ok=True)

def load(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).T

bus = np.zeros((2, int((TOTAL + 1) * SR)), np.float32)
for clip, a, b, t0 in VOICE:
    tmp = f'{WORK}/aud/v_{clip}.wav'
    chain = ("highpass=f=85,lowpass=f=12000,afftdn=nr=14:nf=-42:tn=1,"
             "equalizer=f=220:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=3,"
             "acompressor=threshold=0.08:ratio=3:attack=8:release=120:makeup=1.5")
    pre = f'{WORK}/aud/vp_{clip}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', src_path(clip), '-map', '0:a:0',
                    '-af', chain, '-ac', '1', '-ar', str(SR), pre], check=True)
    r = subprocess.run(['ffmpeg', '-i', pre, '-af', 'loudnorm=I=-17:TP=-2:LRA=7:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-17:TP=-2:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', ln, '-ar', str(SR), '-ac', '1', tmp], check=True)
    x = load(tmp)[0]
    n = len(x); f = int(0.04 * SR)
    env = np.ones(n); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    x = x * env
    i = int(t0 * SR)
    bus[:, i:i + n] += x[None, :]
    print(clip, m['input_i'], '->', -17, f'{t0:.2f}-{t0 + n / SR:.2f}')

with wave.open(f'{WORK}/aud/voice_bus.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(bus[:, :int(TOTAL * SR)], -1, 1).T * 32767).astype('<i2').tobytes())
print('voice bus ok')
