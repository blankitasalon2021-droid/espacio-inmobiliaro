# Original upbeat track synthesized in code (no third-party samples). 112 BPM, A minor / C major pop-house feel.
# Usage: python3 beat.py total_seconds out.wav drop_time
import numpy as np, sys, wave
SR = 48000
TOTAL = float(sys.argv[1]); OUT = sys.argv[2]; DROP = float(sys.argv[3]) if len(sys.argv) > 3 else 7.5
rng = np.random.default_rng(21)
N = int((TOTAL + 2) * SR); L = np.zeros(N); R = np.zeros(N)
BPM = 112; beat = 60 / BPM; bar = 4 * beat

def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i or i < 0: return
    s = sig[:j - i] * g; L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR; f = 48 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.9 + rng.normal(0, 1, n) * np.exp(-t * 300) * 0.08
def clap():
    n = int(0.25 * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-((np.log(fr + 1) - np.log(1500)) ** 2) / 0.5)
    x = np.fft.irfft(X, n); x /= np.abs(x).max()
    env = np.exp(-t * 22) + 0.6 * np.exp(-np.maximum(0, t - 0.012) * 40) * (t > 0.012)
    return x * env * 0.35
def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    x = np.diff(np.concatenate([[0], x])); x = np.diff(np.concatenate([[0], x]))
    return x / np.abs(x).max() * np.exp(-t * (14 if open_ else 80)) * 0.12
def pluck(m, dur=0.35, v=0.3, bright=6):
    f = mtof(m); n = int((dur + 0.4) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 10):
        s += np.sin(2 * np.pi * f * k * t + k) / k ** 1.1 * np.exp(-t * (bright + 2.5 * k))
    return s * v * np.minimum(1, t / 0.003)
def bass(m, dur):
    f = mtof(m); n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.05)
    return s * env * 0.32
def pad(ms, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for d in (-0.08, 0.08):
            ph = rng.uniform(0, 6); s += np.sin(2 * np.pi * mtof(m + d) * t + ph) + 0.3 * np.sin(4 * np.pi * mtof(m + d) * t + ph)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    return s * env * 0.022
# Am - F - C - G
prog = [(45, [69, 72, 76]), (41, [69, 72, 77]), (48, [67, 72, 76]), (43, [67, 71, 74])]
nb = int(np.ceil(TOTAL / bar)) + 1
for b in range(nb):
    t0 = b * bar
    if t0 > TOTAL: break
    bm, ch = prog[b % 4]
    full = t0 >= DROP - 0.01 and t0 < TOTAL - bar * 1.5
    add(pad(ch, bar + 0.3), t0, 0, 1.0)
    # plucked arpeggio 8ths (always)
    pat = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
    for k, m in enumerate(pat):
        add(pluck(m, v=0.20 if full else 0.15), t0 + k * beat / 2, pan=0.35 if k % 2 else -0.35)
    if full:
        for k in range(4):
            add(kick(), t0 + k * beat)
            add(hat(), t0 + k * beat + beat / 2, 0.3); add(hat(), t0 + k * beat + beat * 0.75, -0.2, 0.6)
            if k in (1, 3): add(clap(), t0 + k * beat, 0.05)
            add(bass(bm, beat * 0.42), t0 + k * beat + beat / 2)
            add(bass(bm, beat * 0.2), t0 + k * beat + beat * 0.25, 0, 0.5)
        if b % 4 == 3: add(hat(True), t0 + 3.5 * beat, 0.2)
    else:
        if t0 < DROP: add(kick(), t0, 0, 0.5)
# final hit
tf = TOTAL - bar * 1.5
for m in [45, 57, 69, 72, 76]: add(pluck(m, 2, 0.25, 1.5), tf)
add(kick(), tf)
st = np.stack([L, R])[:, :int(TOTAL * SR)]
f = int(1.5 * SR); st[:, -f:] *= np.linspace(1, 0, f) ** 2
st = st / np.abs(st).max() * 0.89
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st.T * 32767).astype('<i2').tobytes())
print('ok', OUT)
