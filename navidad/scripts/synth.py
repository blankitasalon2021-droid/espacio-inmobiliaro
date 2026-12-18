# Instrumentos sintetizados (originales, sin muestras) para las músicas de las variantes.
import numpy as np, wave
SR = 48000
rng = np.random.default_rng(21)

def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))

class Mix:
    def __init__(self, dur):
        self.dur = dur; self.N = int((dur + .5) * SR); self.L = np.zeros(self.N); self.R = np.zeros(self.N)
    def add(self, sig, t, pan=0.0, g=1.0):
        i = int(t * SR); j = min(self.N, i + len(sig))
        if j <= i or i < 0: return
        s = sig[:j - i] * g
        self.L[i:j] += s * np.sqrt((1 - pan) / 2); self.R[i:j] += s * np.sqrt((1 + pan) / 2)
    def save(self, path, wet=.3, secs=2.6, fade=.6):
        L, R = reverb(self.L, secs, wet), reverb(self.R, secs, wet)
        L, R = hp(L, 40), hp(R, 40)
        f = np.ones(self.N); i0 = int((self.dur - fade) * SR); f[i0:] = np.linspace(1, 0, self.N - i0) ** 1.5
        L *= f; R *= f; pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / .85; R /= pk / .85
        out = (np.stack([L, R], 1)[:int(self.dur * SR)] * 32767).astype(np.int16)
        with wave.open(path, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

def reverb(x, secs=2.6, wet=.3):
    n = int(secs * SR); t = np.arange(n) / SR; ir = rng.normal(0, 1, n) * np.exp(-t * 6.9 / secs)
    ir = lp(ir, 7000); ir /= np.sqrt(np.sum(ir ** 2)); m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    return x * (1 - wet) + y * wet * 1.5

def env_ar(n, att, dec):
    t = np.arange(n) / SR; return np.minimum(1, t / att) * np.exp(-t * dec), t

def celesta(m, dur=1.6, vel=.6):
    f = mtof(m); n = int(dur * SR); e, t = env_ar(n, .002, 3.2)
    s = np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)) + .35 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 7)
    return s * e * vel * .28

def musicbox(m, dur=2.2, vel=.6):
    f = mtof(m); n = int(dur * SR); e, t = env_ar(n, .001, 2.4)
    s = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * f * 5.9 * t) * np.exp(-t * 14)
    return s * e * vel * .25

def glock(m, dur=2.5, vel=.5):
    f = mtof(m); n = int(dur * SR); e, t = env_ar(n, .001, 1.6)
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4) + .25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 8)
    return s * e * vel * .22

def epiano(m, dur=2.0, vel=.6):
    f = mtof(m); n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t + 1.3 * np.exp(-t * 4) * np.sin(2 * np.pi * f * t)) + .15 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
    e = np.minimum(1, t / .004) * np.exp(-t * 1.1); r0 = int(dur * SR); e[r0:] *= np.exp(-(np.arange(n - r0) / SR) * 5)
    return s * e * vel * .25

def pizz(m, vel=.6):
    f = mtof(m); n = int(.9 * SR); e, t = env_ar(n, .003, 6)
    return sum(np.sin(2 * np.pi * f * k * t) * (.8 ** k) / k for k in range(1, 7)) * e * vel * .38

def bass(m, dur, vel=.6):
    f = mtof(m); n = int((dur + .2) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
    e = np.minimum(1, t / .01) * np.exp(-t * 1.5); r0 = int(dur * SR); e[r0:] *= np.exp(-(np.arange(n - r0) / SR) * 20)
    return s * e * vel * .35

def strings(ms, dur, vel=.4, att=.8, bright=2600):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        f = mtof(m)
        for dc in (-7, 0, 7):
            fd = f * 2 ** (dc / 1200); ph = 2 * np.pi * np.cumsum(fd * (1 + .003 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6)))) / SR
            s += sum(np.sin(k * ph) / k for k in range(1, 10) if f * k < 10000)
    s = lp(s, bright); e = np.minimum(1, t / att); r0 = int(dur * SR); e[r0:] *= np.exp(-(np.arange(n - r0) / SR) * 3)
    return s * e * vel * .018

def sleigh(vel=.5):
    n = int(.22 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for _ in range(9): s += np.sin(2 * np.pi * rng.uniform(5500, 9500) * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(25, 45))
    s += hp(rng.normal(0, 1, n), 6000) * np.exp(-t * 30) * .8
    return s * np.minimum(1, t / .0015) * vel * .05

def tick(vel=.5, f=2200):
    n = int(.08 * SR); e, t = env_ar(n, .0005, 70)
    return (np.sin(2 * np.pi * f * t) * .6 + hp(rng.normal(0, 1, n), 3000) * .4) * e * vel * .4

def kick(vel=.7):
    n = int(.45 * SR); t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * np.minimum(1, t / .002) * vel * .8

def clap(vel=.5):
    n = int(.25 * SR); t = np.arange(n) / SR; x = hp(rng.normal(0, 1, n), 1200)
    e = sum(np.exp(-np.maximum(0, t - d) * 60) * (t >= d) for d in (0, .01, .02)) * .6 + np.exp(-t * 18) * .4
    return lp(x, 6000) * e * np.minimum(1, t / .0008) * vel * .25

def boom(vel=.8):
    n = int(2.5 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t * 2.2)
    nz = lp(rng.normal(0, 1, n), 900) * np.exp(-t * 3) * .5
    return (low + nz) * np.minimum(1, t / .003) * vel * .7

def crackle(dur=1.4, vel=.4):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for _ in range(60):
        i = int(rng.uniform(0, dur * .9) * SR); k = int(.012 * SR)
        if i + k < n: s[i:i + k] += hp(rng.normal(0, 1, k), 2500) * np.exp(-np.arange(k) / SR * 300) * rng.uniform(.3, 1)
    return s * np.exp(-t * 1.5) * vel * .6

def whoosh(dur=1.0, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n); out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = 300 + 6000 * (i / n) ** 2; out[i:i + seg] = lp(x[i:i + seg], fc)[:len(out[i:i + seg])]
    return out * (t / dur) ** 2 * np.exp(-np.maximum(0, t - dur * .92) * 40) * .12 * vel

def shimmer(dur=1.2, vel=.4):
    """Brillo de encendido: barrido de campanitas ascendente."""
    n = int(dur * SR); s = np.zeros(n)
    for i, m in enumerate(range(86, 110, 3)):
        g = glock(m, dur=dur, vel=vel * .6); j = int(i * .035 * SR); s[j:] += g[:n - j]
    return s
