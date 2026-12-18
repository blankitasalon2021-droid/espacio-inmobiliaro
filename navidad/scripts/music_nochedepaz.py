# Original score composed & synthesized in code for this production (no third-party samples).
# Usage: python3 music.py total_seconds out.wav
import numpy as np, sys, wave
SR = 48000
rng = np.random.default_rng(7)
TOTAL = float(sys.argv[1]); OUT = sys.argv[2]
N = int(TOTAL * SR) + SR * 2
L = np.zeros(N); R = np.zeros(N)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)

def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

def piano(m, dur, vel=0.6):
    f = mtof(m); n = int((dur + 2.5) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    B = 0.0004
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 16000: break
        dec = 1.2 + 0.9 * k + f / 400
        amp = (0.9 ** k) / k ** 0.6 * (1 + 0.3 * vel * (k > 2))
        s += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t * dec / (1 + 1.5 * (1 - vel)))
    # damper release
    rel = np.ones(n); r0 = int(dur * SR)
    if r0 < n: rel[r0:] = np.exp(-(np.arange(n - r0) / SR) * 3.5)
    att = np.minimum(1, t / 0.004)
    ham = rng.normal(0, 1, n) * np.exp(-t * 90) * 0.05
    return (s * rel * att + ham) * vel * 0.22

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); p = 0.0
    # vectorised one-pole via scipy-free cumulative approach (loop in chunks)
    import numpy as _n
    from numpy.lib.stride_tricks import sliding_window_view  # noqa
    for i in range(len(x)):
        p = (1 - a) * x[i] + a * p; y[i] = p
    return y

def lp_fast(x, fc):
    # FFT brickwall-ish smooth lowpass
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (fr / fc) ** 4)
    return np.fft.irfft(X, len(x))

def strings(m, dur, vel=0.5, att=1.2, rel=1.8, bright=2200):
    f = mtof(m); n = int((dur + rel) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for d in (-6, -2, 2, 6):  # ensemble detune (cents)
        fd = f * 2 ** (d / 1200)
        vib = 1 + 0.003 * np.sin(2 * np.pi * (5 + rng.uniform(-.5, .5)) * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(fd * vib) / SR + rng.uniform(0, 6)
        saw = np.zeros(n)
        for k in range(1, 14):
            if f * k > 12000: break
            saw += np.sin(k * ph) / k
        s += saw
    s = lp_fast(s, bright)
    env = np.minimum(1, t / att)
    r0 = int(dur * SR); env[r0:] *= np.exp(-(np.arange(n - r0) / SR) * 4 / rel)
    return s * env * vel * 0.05

def reverb(x, secs=3.2, wet=0.35):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.normal(0, 1, n) * np.exp(-t * 6.9 / secs)
    ir = lp_fast(ir, 6000); ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
    return x * (1 - wet) + y * wet * 1.4


# ---- "Noche de Paz" (F. X. Gruber, 1818, dominio público) — arreglo original ----
def celesta(m, dur=1.2, vel=0.6):
    f = mtof(m); n = int((dur + 2.5) * SR); t = np.arange(n) / SR
    mod = np.sin(2*np.pi*f*3.5*t) * 1.6*np.exp(-t*5)
    s = np.sin(2*np.pi*f*t + mod) * np.exp(-t*1.8) + 0.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*3.5)
    return s * np.minimum(1, t/0.002) * vel * 0.15
def harp(m, vel=0.5):
    f = mtof(m); n = int(3*SR); t = np.arange(n)/SR; s = np.zeros(n)
    for k in range(1,7): s += np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.2+0.8*k))/k**1.3
    return s*np.minimum(1,t/0.003)*vel*0.14
def sleigh(vel=0.5):
    n = int(0.3*SR); t = np.arange(n)/SR; x = rng.normal(0,1,n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n,1/SR); X *= (fr>6000)*(fr<13000); x = np.fft.irfft(X,n)
    return x*(1+0.6*np.sin(2*np.pi*40*t))*np.exp(-t*16)*vel*0.4

E8 = 60/72/3          # corchea; compás 6/8 = 1.667 s
BAR = 6*E8
# melodía en Do (midi, corcheas) por compás
M = {1:[(67,3),(69,1),(67,2)], 2:[(64,6)], 3:[(67,3),(69,1),(67,2)], 4:[(64,6)],
     5:[(74,4),(74,2)], 6:[(71,6)], 7:[(72,4),(72,2)], 8:[(67,6)],
     17:[(74,4),(74,2)], 18:[(77,3),(74,1),(71,2)], 19:[(72,6)], 20:[(76,6)],
     21:[(72,3),(67,1),(64,2)], 22:[(67,3),(65,1),(62,2)], 23:[(60,6)], 24:[]}
CH = {1:'C',2:'C',3:'C',4:'C',5:'G',6:'G',7:'C',8:'C',17:'G',18:'G',19:'C',20:'C',21:'C',22:'G',23:'C',24:'C'}
CHD = {'C':(36,[60,64,67]), 'G':(43,[59,62,65,67]), 'F':(41,[60,65,69])}
ORDER = [1,2,3,4,5,6,7,8,17,18,19,20,21,22,23,24]
T0 = BAR   # 1 compás de introducción
# intro: arpegio de celesta brillante + cascabeles
for k, m in enumerate([84,88,91,96,91,88]): add(celesta(m, E8, 0.45), k*E8, pan=-0.5+0.2*k)
add(sleigh(0.6), 0.0, pan=0.4); add(sleigh(0.4), 3*E8, pan=0.4)
for i, b in enumerate(ORDER):
    t0 = T0 + i*BAR; bass, v = CHD[CH[b]]
    second = i >= 8
    it = 0.55 if i < 4 else (0.75 if i < 8 else (1.0 if i < 13 else 0.8))
    # arpa/piano: arpegio en corcheas (estilo canción de cuna)
    arp = [bass+12, v[0], v[1], v[2], v[1], v[0]]
    for k, m in enumerate(arp):
        add(harp(m, 0.55), t0 + k*E8 + rng.uniform(0,.008), pan=-0.4+0.12*k)
    add(piano(bass, BAR, 0.45), t0, pan=-0.1, gain=0.8)
    # melodía: celesta + piano a la octava (en la 2ª parte se suma el violín)
    x = 0
    for m, d in M[b]:
        add(celesta(m+12, d*E8, 0.5+0.2*it), t0 + x*E8, pan=0.2)
        add(piano(m, d*E8, 0.45+0.15*it), t0 + x*E8, pan=0.1, gain=0.9)
        if second: add(strings(m+12, d*E8, 0.55, att=0.25, rel=0.8, bright=4200), t0 + x*E8, pan=0.3)
        x += d
    # colchón de cuerdas
    for m in v[:3]: add(strings(m, BAR, 0.25 + 0.45*it, att=0.9), t0, pan=rng.uniform(-.5,.5))
    add(strings(bass+12, BAR, 0.5*it, bright=900), t0)
    # cascabeles suaves en la 2ª parte (pulso de negra con puntillo)
    if second and i < 15:
        add(sleigh(0.35), t0, pan=0.5); add(sleigh(0.25), t0 + 3*E8, pan=0.5)
# final: acorde de Do que resuena + brillo
tf = T0 + 15*BAR
for m in [36,48,60,64,67,72,76]: add(piano(m, 3.0, 0.5), tf, pan=(m-60)/30)
for k, m in enumerate([96,91,88,84]): add(celesta(m, 1.0, 0.45), tf + 0.3 + k*0.12, pan=0.5-0.3*k)
for m in [48,60,64,67,79]: add(strings(m, 3.0, 0.55, att=0.6, rel=1.5), tf)

st = np.stack([L, R])
st = np.stack([reverb(st[0], 3.4, 0.4), reverb(st[1], 3.6, 0.4)])
st = st[:, : int(TOTAL*SR)]
fade = int(1.6*SR); st[:, -fade:] *= np.linspace(1,0,fade)**2
st = st/np.max(np.abs(st))*0.89
with wave.open(OUT,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st.T*32767).astype('<i2').tobytes())
print('ok', OUT, 'fin acorde', tf)
