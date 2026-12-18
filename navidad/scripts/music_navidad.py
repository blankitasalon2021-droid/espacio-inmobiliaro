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


# ---------------- composición navideña original ----------------
def celesta(m, dur=1.2, vel=0.6):
    f = mtof(m); n = int((dur + 2.0) * SR); t = np.arange(n) / SR
    mod = np.sin(2*np.pi*f*3.5*t) * 2.2*np.exp(-t*6)
    s = np.sin(2*np.pi*f*t + mod) * np.exp(-t*2.2)
    s += 0.35*np.sin(2*np.pi*f*2*t) * np.exp(-t*4)
    return s * np.minimum(1, t/0.002) * vel * 0.16

def sleigh(vel=0.5):
    n = int(0.25*SR); t = np.arange(n)/SR
    x = rng.normal(0,1,n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n,1/SR); X *= (fr>5500)*(fr<12000); x = np.fft.irfft(X,n)
    am = 1+0.6*np.sin(2*np.pi*38*t)
    return x*am*np.exp(-t*22)*vel*0.5

BPM = 96; beat = 60/BPM; bar = 4*beat   # 2.5 s por compás
# D - Bm - G - A (I vi IV V) y final en D
prog = [(38,[62,66,69,74]), (35,[59,62,66,71]), (31,[59,62,67,71]), (33,[61,64,69,73]),
        (38,[62,66,69,74]), (35,[59,62,66,71]), (31,[62,67,71,74]), (33,[61,64,67,73])]
# melodía original (beat, midi, dur)
mel = [[(0,81,1),(1,78,.5),(1.5,79,.5),(2,81,1.5)],
       [(0,83,1),(1,81,.5),(1.5,78,.5),(2,74,1.5)],
       [(0,79,.5),(.5,81,.5),(1,83,1),(2,86,1.5)],
       [(0,85,1),(1,83,.5),(1.5,81,.5),(2,76,1.5)]]
nb = int((TOTAL - 2.5) // bar)
for b in range(nb):
    t0 = b*bar; bass, v = prog[b % 8]
    it = 0.35 if b < 2 else (0.7 if b < 6 else 0.9)
    # sleigh bells en negras desde el compás 1
    if b >= 1 and b < nb-1:
        for k in range(8): add(sleigh(0.5 if k%2==0 else 0.3), t0 + k*beat/2, pan=0.4, gain=0.6*it)
    # piano: arpegio suave en corcheas
    arp = [bass+24, v[0], v[1], v[2], v[3], v[2], v[1], v[0]]
    for k, m in enumerate(arp):
        add(piano(m, beat*1.2, 0.3+0.2*it), t0 + k*beat/2 + rng.uniform(0,.01), pan=-0.35+0.1*k, gain=0.7)
    add(piano(bass+12, bar, 0.5), t0, pan=-0.2)
    # celesta con la melodía
    for bt, m, d in mel[b % 4]:
        add(celesta(m, d*beat, 0.55+0.2*it), t0 + bt*beat, pan=0.25)
        if b >= 2: add(piano(m-12, d*beat, 0.35), t0 + bt*beat, pan=0.1, gain=0.6)
    # cuerdas
    if b >= 2:
        for m in v[:3]: add(strings(m, bar, 0.35+0.5*it, att=1.0), t0, pan=rng.uniform(-.5,.5))
        add(strings(bass+12, bar, 0.6*it, bright=900), t0)
# acorde final con brillo
tf = nb*bar
for m in [38,50,62,66,69,74,78]: add(piano(m, 3.0, 0.55), tf, pan=(m-60)/30)
for m in [86,90,93,98]: add(celesta(m, 1.0, 0.5), tf + 0.08*(m-86)/4)
for m in [50,62,66,69]: add(strings(m, 2.5, 0.6, att=0.4, rel=1.5), tf)

st = np.stack([L, R])
st = np.stack([reverb(st[0], 3.0, 0.35), reverb(st[1], 3.2, 0.35)])
st = st[:, : int(TOTAL*SR)]
fade = int(1.5*SR); st[:, -fade:] *= np.linspace(1,0,fade)**2
st[:, :int(0.05*SR)] *= np.linspace(0,1,int(0.05*SR))
st = st/np.max(np.abs(st))*0.89
with wave.open(OUT,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st.T*32767).astype('<i2').tobytes())
print('ok', OUT)
