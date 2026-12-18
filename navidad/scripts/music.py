# Música original navideña compuesta y sintetizada por código (sin muestras de terceros).
# 120 bpm, Re mayor, 12 s: Navidad (0–6 s) -> transición -> Año Nuevo (6–12 s).
# Uso: python3 scripts/music.py salida.wav
import numpy as np, sys, wave
SR = 48000; DUR = 12.0; N = int((DUR + 0.5) * SR)
rng = np.random.default_rng(21)
L = np.zeros(N); R = np.zeros(N)
beat = 0.5

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * g
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))

def celesta(m, dur=1.6, vel=.6):
    f = mtof(m); n = int(dur * SR); t = np.arange(n) / SR
    idx = 2.2 * np.exp(-t * 9)
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t))
    s += .35 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 7)
    env = np.exp(-t * 3.2) * np.minimum(1, t / .002)
    return s * env * vel * .28

def glock(m, dur=2.5, vel=.5):
    f = mtof(m); n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4) + .25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 8)
    return s * np.exp(-t * 1.6) * np.minimum(1, t / .001) * vel * .22

def pizz(m, vel=.6):
    f = mtof(m); n = int(.9 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) * (.8 ** k) / k for k in range(1, 7))
    return s * np.exp(-t * 6) * np.minimum(1, t / .003) * vel * .38

def strings(ms, dur, vel=.4, att=.8):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        f = mtof(m)
        for dc in (-7, 0, 7):
            fd = f * 2 ** (dc / 1200); ph = 2 * np.pi * np.cumsum(fd * (1 + .003 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6)))) / SR
            s += sum(np.sin(k * ph) / k for k in range(1, 10) if f * k < 10000)
    s = lp(s, 2600); env = np.minimum(1, t / att); r0 = int(dur * SR); env[r0:] *= np.exp(-(np.arange(n - r0) / SR) * 3)
    return s * env * vel * .018

def sleigh(vel=.5):
    n = int(.22 * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for _ in range(9):
        f = rng.uniform(5500, 9500); s += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(25, 45))
    s += hp(rng.normal(0, 1, n), 6000) * np.exp(-t * 30) * .8
    return s * np.minimum(1, t / .0015) * vel * .05

def whoosh(dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):  # barrido de filtro ascendente
        fc = 300 + 6000 * (i / n) ** 2
        out[i:i + seg] = lp(x[i:i + seg], fc)[:len(out[i:i + seg])]
    env = (t / dur) ** 2 * np.exp(-np.maximum(0, t - dur * .92) * 40)
    return out * env * .12

def reverb(x, secs=2.6, wet=.3):
    n = int(secs * SR); t = np.arange(n) / SR; ir = rng.normal(0, 1, n) * np.exp(-t * 6.9 / secs)
    ir = lp(ir, 7000); ir /= np.sqrt(np.sum(ir ** 2)); m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    return x * (1 - wet) + y * wet * 1.5

# ---------- armonía (1 compás = 2 s) ----------
D, Bm, G, A, Em = [62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64], [55, 59, 64]
CH = [(0, D, 38), (2, Bm, 35), (4, G, 31), (5, A, 33), (6, D, 38), (8, G, 31), (9, Em, 40), (10, A, 33), (11, D, 38)]

# melodía original (tiempo en pulsos, nota MIDI, duración en pulsos)
MEL1 = [(0, 74, 1), (1, 78, .5), (1.5, 76, .5), (2, 74, 1), (3, 69, 1),
        (4, 71, .5), (4.5, 74, .5), (5, 78, 1), (6, 76, 1.5), (7.5, 74, .5),
        (8, 79, 1), (9, 78, .5), (9.5, 76, .5), (10, 74, .5), (10.5, 76, .5), (11, 81, 1)]
MEL2 = [(12, 86, 1), (13, 85, .5), (13.5, 83, .5), (14, 81, 1.5), (15.5, 78, .5),
        (16, 79, 1), (17, 83, 1), (18, 81, .5), (18.5, 79, .5), (19, 78, 1),
        (20, 76, .5), (20.5, 78, .5), (21, 81, 1), (22, 86, 2)]

for b, m, d in MEL1: add(celesta(m, vel=.62), b * beat, pan=.1)
for b, m, d in MEL2:
    add(celesta(m, vel=.6), b * beat, pan=.1); add(glock(m - 12, vel=.25), b * beat, pan=-.25)

# acompañamiento: arpegio + bajo pizzicato
for i, (t0, ch, bass) in enumerate(CH):
    t1 = CH[i + 1][0] if i + 1 < len(CH) else DUR
    nb = int(round((t1 - t0) / beat))
    for k in range(nb):
        tt = t0 + k * beat
        if tt >= 11.0: break
        add(pizz(bass if k % 2 == 0 else bass + 7, vel=.55), tt, pan=-.15)
        add(celesta(ch[k % 3] + 12, dur=.8, vel=.22), tt + beat / 2, pan=-.35 + .7 * (k % 2))
    if t0 >= 6: add(strings(ch + [ch[0] - 12], t1 - t0, vel=.55 if t0 < 11 else .7), t0, pan=0)
add(strings(D + [50], 1.0, vel=.6, att=1.2), 11.0)
add(pizz(26, vel=.7), 11.0); add(pizz(38, vel=.5), 11.0)
# Navidad: colchón suave
add(strings([62, 66], 6.0, vel=.25, att=2.0), 0)

# cascabeles en corcheas (más densos en la parte final)
for k in range(int(11 / (beat / 2))):
    tt = k * beat / 2
    if 5.6 < tt < 6.4: continue
    v = .55 if k % 2 == 0 else .35
    if tt >= 6.4: v *= 1.25
    add(sleigh(v), tt + rng.uniform(-.006, .006), pan=rng.uniform(-.5, .5))

# transición y destellos (sincronizados con el video)
add(whoosh(0.85), 5.6, g=1.0)
for i, m in enumerate([86, 90, 93, 98, 102]): add(glock(m, vel=.45), 6.45 + i * .05, pan=-.4 + .2 * i)
for t0 in (7.7, 8.6, 9.8):
    for i, m in enumerate([93, 98, 102]): add(glock(m, vel=.22), t0 + i * .04, pan=rng.uniform(-.6, .6))
for i, m in enumerate([74, 78, 81, 86]): add(glock(m + 12, vel=.3), 11.0 + i * .06)

# mezcla
L = hp(reverb(L), 45); R = hp(reverb(R), 45)
fade = np.ones(N); i0 = int((DUR - .6) * SR); fade[i0:] = np.linspace(1, 0, N - i0) ** 1.5
L *= fade; R *= fade
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / .85; R /= pk / .85
out = (np.stack([L, R], 1)[:int(DUR * SR)] * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
