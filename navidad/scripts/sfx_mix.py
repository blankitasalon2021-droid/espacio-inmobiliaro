# Efectos (brillo/whoosh en transiciones, campanitas en el cierre) + música, a -14 LUFS.
import numpy as np, wave
SR = 48000; rng = np.random.default_rng(3)
def rd(p):
    with wave.open(p) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768
    return x
m = rd('audio/musica.wav'); N = m.shape[1]; fx = np.zeros_like(m)
def mtof(n): return 440 * 2 ** ((n - 69) / 12)
def bell(n, d=1.6):
    f = mtof(n); t = np.arange(int(d * SR)) / SR
    return (np.sin(2*np.pi*f*t + 1.8*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*7)) * np.exp(-t*3)) * 0.12
def whoosh(d=1.0):
    n = int(d*SR); t = np.arange(n)/SR; x = rng.normal(0,1,n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n,1/SR); X *= np.exp(-((fr-2500)/2200)**2); x = np.fft.irfft(X,n)
    return x/np.max(np.abs(x)) * np.sin(np.pi*t/d)**2 * 0.18
def put(s, t, pan=0):
    i = int(t*SR); j = min(N, i+len(s)); fx[0, i:j] += s[:j-i]*np.sqrt((1-pan)/2); fx[1, i:j] += s[:j-i]*np.sqrt((1+pan)/2)
for tx in (5.6, 11.2, 17.0):
    put(whoosh(1.1), tx - 0.25)
    for k, n in enumerate([86, 90, 93, 98, 102]): put(bell(n), tx + 0.25 + k*0.06, pan=-0.6 + 0.3*k)
for k, n in enumerate([98, 93, 90, 86]): put(bell(n, 2.2), 17.9 + k*0.09, pan=0.5 - 0.3*k)
mix = m + fx
# normaliza aprox. a -14 LUFS con ffmpeg loudnorm después; aquí solo evita clipping
mix = mix / np.max(np.abs(mix)) * 0.9
with wave.open('audio/mix_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T*32767).astype('<i2').tobytes())
