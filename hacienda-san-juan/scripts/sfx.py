# Sound design per version: one synthesized effect per moving element / transition (from events_<v>.json),
# none in the emotional moment, ducked under Dani's voice. Master: -14 LUFS / -1 dBTP.
import numpy as np, wave, json, subprocess, sys
from edl import TOTAL, WORK, TL
SR = 48000
ver = sys.argv[1]
rng = np.random.default_rng(7)
N = int(TOTAL * SR)
EMO = (TL['W'][0] - 0.2, TL['X'][1])

def load(p):
    with wave.open(p) as w:
        return (np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768).reshape(-1, w.getnchannels()).T
def save(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1).T * 32767).astype('<i2').tobytes())

def bandnoise(dur, f_lo, f_hi, env_fn, sweep=True):
    n = int(dur * SR); out = np.zeros(n); hop = 512; win = np.hanning(2 * hop)
    noise = rng.normal(0, 1, n + 2 * hop)
    fr = np.fft.rfftfreq(2 * hop, 1 / SR)
    for s in range(0, n, hop):
        X = np.fft.rfft(noise[s:s + 2 * hop] * win)
        p = s / n
        fc = f_lo * (f_hi / f_lo) ** (np.sin(np.pi * p) if sweep else p)
        X *= np.exp(-((np.log(fr + 1) - np.log(fc)) ** 2) / (2 * 0.5 ** 2))
        seg = np.fft.irfft(X, 2 * hop)
        e = min(n, s + 2 * hop) - s
        out[s:s + e] += seg[:e]
    x = np.arange(n) / n
    out = out / (np.abs(out).max() + 1e-9) * env_fn(x)
    return out

def tone(dur, f0, f1, decay, harm=(1,), amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h) / (i + 1) for i, h in enumerate(harm))
    return s * np.exp(-t * decay) * np.minimum(1, t / 0.003) * amp

def add(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)

def st(x, pan=0.0):
    return np.stack([x * np.sqrt((1 - pan) / 2) * 1.41, x * np.sqrt((1 + pan) / 2) * 1.41])

def make(kind):
    if kind == 'swish':      # soft air for text rising in
        return st(bandnoise(0.45, 900, 5000, lambda x: np.sin(np.pi * x) ** 2) * 0.10), 0.12
    if kind == 'swoosh':     # bigger air for logo parts / cards
        return st(bandnoise(0.6, 400, 4000, lambda x: np.sin(np.pi * x) ** 1.5) * 0.16, rng.uniform(-.4, .4)), 0.3
    if kind == 'shimmer':    # script / sparkle
        n = int(0.9 * SR); t = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * (3 + i)) for i, f in enumerate([1760, 2349, 2637, 3520]))
        return st(s * np.minimum(1, t / 0.02) * 0.022), 0.0
    if kind == 'bloom':      # warm low hit for big reveals
        b = tone(1.6, 140, 62, 2.6, (1, 2), 0.32)
        a = bandnoise(1.6, 300, 1200, lambda x: np.exp(-x * 6)) * 0.05
        return st(add(b, a)), 0.0
    if kind == 'hit':
        b = tone(1.4, 160, 50, 3.2, (1, 2, 3), 0.40)
        a = bandnoise(1.2, 2000, 6000, lambda x: np.exp(-x * 9)) * 0.08
        return st(add(b, a)), 0.0
    if kind == 'pop':
        return st(tone(0.18, 900, 520, 28, (1, 2), 0.16)), 0.0
    if kind == 'tick':
        return st(add(tone(0.09, 2400, 1900, 60, (1, 1.5), 0.10), bandnoise(0.05, 3000, 6000, lambda x: np.exp(-x * 8)) * 0.03)), 0.0
    if kind == 'drop':       # pin dropping in
        return st(tone(0.35, 1400, 300, 10, (1,), 0.14)), 0.0
    if kind == 'draw':       # pen tracing the farol
        n = int(1.45 * SR); x = np.arange(n) / n
        s = bandnoise(1.45, 2500, 4500, lambda x: (0.5 + 0.5 * np.sin(2 * np.pi * 7 * x) ** 2) * np.minimum(1, x * 10) * np.minimum(1, (1 - x) * 6), sweep=False)
        return st(s * 0.05), 0.0
    if kind == 'tr_whip':
        return st(bandnoise(0.42, 300, 6500, lambda x: np.where(x < 0.6, (x / 0.6) ** 2, np.exp(-(x - 0.6) * 12))) * 0.22, rng.choice([-.5, .5])), 0.25
    if kind == 'tr_zoom':
        r = bandnoise(0.5, 200, 3500, lambda x: np.where(x < 0.8, (x / 0.8) ** 3, np.exp(-(x - 0.8) * 20)), sweep=False) * 0.2
        return st(add(r, np.pad(tone(0.3, 120, 60, 9, (1,), 0.25), (int(0.4 * SR), 0)))), 0.4
    if kind == 'tr_flash':
        return st(add(bandnoise(0.6, 4000, 9000, lambda x: np.exp(-x * 7)) * 0.10, tone(0.6, 300, 100, 6, (1,), 0.12))), 0.05
    if kind == 'tr_fade':
        return st(bandnoise(0.7, 250, 1500, lambda x: np.sin(np.pi * x) ** 2) * 0.06), 0.35
    return None, 0

fx = np.zeros((2, N), np.float32)
events = json.load(open(f'{WORK}/events_{ver}.json'))
last = {}
used = 0
for t, kind in events:
    if EMO[0] <= t < EMO[1]: continue
    if kind in ('tick',) and t - last.get(kind, -9) < 0.12: continue
    sig, lead = make(kind)
    if sig is None: continue
    i = int((t - lead) * SR)
    if i < 0: sig = sig[:, -i:]; i = 0
    j = min(N, i + sig.shape[1]); fx[:, i:j] += sig[:, :j - i]; last[kind] = t; used += 1
# keep effects inaudible inside the emotional window (tails included)
a, b = int(EMO[0] * SR), int(EMO[1] * SR)
fade = np.ones(N); fade[a:b] = 0; fade = np.convolve(fade, np.ones(2400) / 2400, mode='same')
fx *= fade

voice = load(f'{WORK}/aud/voice_bus.wav')[:, :N]
# duck effects ~5 dB while Dani speaks
env = np.abs(voice).mean(0); k = int(0.15 * SR)
env = np.convolve(env, np.ones(k) / k, mode='same')
duck = 1 - 0.45 * np.clip(env / 0.02, 0, 1)
mix = voice + fx * duck * 1.6
pre = f'{WORK}/aud/pre_{ver}.wav'; save(pre, mix * 0.8)
r = subprocess.run(['ffmpeg', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.0:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', ln + ',alimiter=limit=0.89:level=false,aresample=48000',
                '-ar', '48000', f'{WORK}/aud/master_{ver}.wav'], check=True)
print(ver, 'sfx events used:', used, 'of', len(events))
