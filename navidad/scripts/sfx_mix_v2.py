# v2: "Noche de Paz" + brillos en transiciones y en el encendido del farol.
import numpy as np, wave
SR = 48000; rng = np.random.default_rng(3)
with wave.open('audio/nochedepaz.wav') as w: m = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768
N = m.shape[1]; fx = np.zeros_like(m)
mtof = lambda n: 440 * 2 ** ((n - 69) / 12)
def bell(n, d=1.6):
    f = mtof(n); t = np.arange(int(d*SR))/SR
    return np.sin(2*np.pi*f*t + 1.8*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*7)) * np.exp(-t*3) * 0.035
def whoosh(d=1.0):
    n = int(d*SR); t = np.arange(n)/SR; x = rng.normal(0,1,n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n,1/SR); X *= np.exp(-((fr-2500)/2200)**2); x = np.fft.irfft(X,n)
    return x/np.max(np.abs(x)) * np.sin(np.pi*t/d)**2 * 0.045
def put(s, t, pan=0):
    i = int(t*SR); j = min(N, i+len(s)); fx[0,i:j] += s[:j-i]*np.sqrt((1-pan)/2); fx[1,i:j] += s[:j-i]*np.sqrt((1+pan)/2)
for tx in (4.8, 9.6, 15.0): put(whoosh(1.1), tx - 0.2)
for k, n in enumerate([96, 100, 103, 108]): put(bell(n, 2.0), 16.8 + k*0.07, pan=-0.45 + 0.3*k)   # farol se enciende
mix = m + fx; mix = mix/np.max(np.abs(mix))*0.9
with wave.open('audio/mix_v2_raw.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T*32767).astype('<i2').tobytes())
