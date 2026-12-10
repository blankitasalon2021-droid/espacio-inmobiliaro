# Voice cleanup + original score + one sound effect per animated element + ducking + loudness (-14 LUFS).
import subprocess, numpy as np, wave, os, json
from edl import VOICE, SEGS, timeline, IDEA
NOMUSIC = IDEA in (5, 6)   # final cuts: no music
CLEAN = IDEA == 6          # only Dani's voice + effects: no location sound, voice denoised by RNNoise
import overlay
from common import SFX
SR = 48000
A = f'aud{IDEA}'; os.makedirs(A, exist_ok=True)
tl, TOTAL = timeline(); TOTAL = round(TOTAL, 3)
rng = np.random.default_rng(11)
def run(c): subprocess.run(c, check=True)

RNN = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'models', 'bd.rnnn')
VCHAIN = (("highpass=f=85,lowpass=f=14000,arnndn=m='" + RNN + "':mix=1,afftdn=nr=10:nf=-45,") if CLEAN else
          "highpass=f=85,lowpass=f=14000,afftdn=nr=12:nf=-38:tn=1,")
VCHAIN += (
          "equalizer=f=220:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1.3:g=2.5,equalizer=f=9000:t=h:w=0.7:g=1.0,"
          "acompressor=threshold=-24dB:ratio=3:attack=8:release=160:makeup=4dB,loudnorm=I=-16:TP=-2:LRA=7")
if CLEAN:   # gate after levelling: silences the room between Dani's phrases
    VCHAIN += ",agate=threshold=0.02:ratio=8:attack=3:release=150:range=0.03"
def load(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).T
def savewav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype('<i2').tobytes())

N = int(TOTAL * SR)
voice = np.zeros((2, N), np.float32)
for i, (clip, a, b, anc, off) in enumerate(VOICE):
    out = f'{A}/v{i}.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', f'{b - a:.3f}', '-i', f'norm/{clip}.mov',
         '-af', VCHAIN + f",afade=t=in:d=0.08,afade=t=out:st={b - a - 0.15:.3f}:d=0.15", '-ac', '2', '-ar', str(SR), out])
    x = load(out); s = int((tl[anc][0] + off) * SR); e = min(N, s + x.shape[1]); voice[:, s:e] += x[:, :e - s]
savewav(f'{A}/voice_bus.wav', voice)

# ---- sound design, synthesized (no third-party samples) ----
def bandnoise(n, fc, q=0.6):
    X = np.fft.rfft(rng.normal(0, 1, n)); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((np.log(fr + 1) - np.log(fc)) ** 2) / (2 * q ** 2)); y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / n
    lo, hi = bandnoise(n, 700), bandnoise(n, 3500)
    y = lo * (1 - t) + hi * t
    return y * np.sin(np.pi * t) ** 1.6 * 0.55
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 950 * np.exp(-t * 18) + 420; ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 38) * 0.6 + bandnoise(n, 5000) * np.exp(-t * 300) * 0.15)
def tick():
    n = int(0.04 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * 0.5 + bandnoise(n, 6000) * 0.3) * np.exp(-t * 160)
def count(d=1.0):
    n = int(d * SR); y = np.zeros(n); k = 16
    for i in range(k):
        p = 1 - (1 - (i + 1) / k) ** 3; s = int(p * (n - 2000)); tk = tick() * (0.55 + 0.45 * i / k)
        y[s:s + len(tk)] += tk[:n - s]
    t = np.arange(n) / n; y += bandnoise(n, 2500) * t ** 2 * 0.12
    return y
def shimmer():
    n = int(1.6 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, g in [(1318.5, .5), (1975.5, .35), (2637, .25), (3951, .12)]:
        y += g * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.6)
    return y * np.minimum(1, t / 0.01) * 0.45
def draw():
    n = int(0.9 * SR); t = np.arange(n) / n
    y = bandnoise(n, 4200, 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2)
    return y * np.sin(np.pi * t) ** 0.8 * 0.22
GEN = dict(whoosh=whoosh, pop=pop, tick=tick, count=count, shimmer=shimmer, draw=draw)
fx = np.zeros((2, N), np.float32)
for i, (t, kind, gain) in enumerate(sorted(SFX)):
    y = GEN[kind]() * gain * 0.42
    pan = rng.uniform(-0.25, 0.25)
    s = int(max(0, t - (0.18 if kind == 'whoosh' else 0)) * SR); e = min(N, s + len(y))
    if e <= s: continue
    fx[0, s:e] += y[:e - s] * np.sqrt((1 - pan) / 2) * 1.41; fx[1, s:e] += y[:e - s] * np.sqrt((1 + pan) / 2) * 1.41
savewav(f'{A}/fx.wav', fx)

if CLEAN:
    savewav(f'{A}/music_raw.wav', np.zeros((2, N), np.float32))   # no bed at all
elif NOMUSIC:
    # Background sound: each B-roll shot keeps its own location audio (voice clips already carry theirs).
    amb = np.zeros((2, N), np.float32)
    for sg in SEGS:
        if sg.get('sync') or sg.get('freeze') or sg.get('speed', 1.0) != 1.0: continue
        st, en = tl[sg['id']]; d = en - st
        out = f"{A}/amb_{sg['id']}.wav"
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{sg['ss']:.3f}", '-t', f'{d:.3f}', '-i', f"norm/{sg['src']}.mov",
             '-af', f"highpass=f=90,lowpass=f=12000,afftdn=nr=8:nf=-45,afade=t=in:d=0.12,afade=t=out:st={max(0, d - 0.15):.3f}:d=0.15",
             '-ac', '2', '-ar', str(SR), out])
        x = load(out)
        rms = np.sqrt(np.mean(x ** 2)) + 1e-9
        x *= min(0.035 / rms, 6.0)           # bring quiet rooms up to a gentle, even bed (about -29 dBFS RMS)
        i0 = int(st * SR); e = min(N, i0 + x.shape[1]); amb[:, i0:e] += x[:, :e - i0]
    savewav(f'{A}/music_raw.wav', amb)       # the "bed" slot holds ambience instead of music
else:
    sect = [0, tl['d'][0], tl['k'][0], tl['s'][0], tl['y'][0]]
    run(['python3', 'music.py', str(TOTAL), f'{A}/music_raw.wav', ','.join(f'{s:.2f}' for s in sect)])

run(['ffmpeg', '-v', 'error', '-y', '-i', f'{A}/music_raw.wav', '-i', f'{A}/voice_bus.wav', '-i', f'{A}/fx.wav',
     '-filter_complex',
     ("[0:a]volume=0dB[m];" if NOMUSIC else "[0:a]volume=-3dB[m];") + "[1:a]asplit=3[v][key][key2];"
     "[m][key]sidechaincompress=threshold=0.05:ratio=4:attack=80:release=600:makeup=1[md];"
     "[2:a][key2]sidechaincompress=threshold=0.08:ratio=2.5:attack=20:release=300[fd];"
     "[md][v][fd]amix=inputs=3:normalize=0[mix];[mix]alimiter=limit=0.95:attack=5:release=60",
     '-ar', '48000', '-ac', '2', f'{A}/premaster.wav'])
r = subprocess.run(['ffmpeg', '-i', f'{A}/premaster.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{A}/premaster.wav', '-af', ln + ',aresample=48000', '-ar', '48000', f'{A}/master.wav'])
print('audio done', IDEA, TOTAL, len(SFX), 'sfx')
