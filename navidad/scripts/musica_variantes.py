# Músicas originales para las variantes A, B y C (compuestas y sintetizadas por código).
# Uso: python3 scripts/musica_variantes.py a|b|c salida.wav
import sys
from synth import *

def chord_at(mx, inst, notes, t, vel, spread=0.0, pan=0.0):
    for i, m in enumerate(notes): mx.add(inst(m, vel=vel), t + i * spread, pan=pan + (i - 1) * .15)

def score_a():  # "La luz de tu hogar": cálida, lenta (72 bpm), Fa mayor
    mx = Mix(12.0)
    mx.add(strings([53, 60, 65], 1.6, vel=.35, att=1.2, bright=1400), 0)
    mx.add(shimmer(1.4, .55), 1.38)
    prog = [(1.4, [53, 60, 64, 69], 41), (3.05, [50, 57, 62, 65], 38), (4.7, [46, 53, 57, 62], 34),
            (6.0, [48, 55, 58, 64], 36), (6.25, [53, 60, 64, 69], 41), (7.9, [45, 52, 57, 60], 33),
            (9.5, [46, 53, 58, 62], 34), (10.7, [53, 60, 65, 69], 29)]
    for i, (t, ch, b) in enumerate(prog):
        t1 = prog[i + 1][0] if i + 1 < len(prog) else 12
        chord_at(mx, lambda m, vel: epiano(m, t1 - t, vel), ch, t, .42, spread=.03)
        mx.add(bass(b, t1 - t, .55), t)
        mx.add(strings(ch[1:], t1 - t, vel=.32 if t < 6 else .45, att=.9), t)
    beat = 60 / 72
    mel = [(2.2, 77, 1), (2.2 + beat, 76, .5), (2.2 + 1.5 * beat, 72, .5), (2.2 + 2 * beat, 74, 1.5),
           (4.7, 74, 1), (4.7 + beat, 77, 1), (4.7 + 2 * beat, 81, 1),
           (6.25, 84, 1), (6.25 + beat, 81, .5), (6.25 + 1.5 * beat, 79, .5), (6.25 + 2 * beat, 77, 1.5),
           (7.9, 76, 1), (7.9 + beat, 77, 1), (7.9 + 2 * beat, 79, 1), (9.5, 82, 1), (9.5 + beat, 81, 1),
           (10.7, 77, 2)]
    for t, m, d in mel: mx.add(celesta(m, vel=.5), t, pan=.15)
    for t in (6.25, 7.4): mx.add(shimmer(1.0, .3), t)
    for k in range(int((12 - 6.25) / (beat / 2))):  # cascabeles suaves en la 2.ª parte
        mx.add(sleigh(.32 if k % 2 == 0 else .2), 6.25 + k * beat / 2, pan=rng.uniform(-.5, .5))
    mx.save(sys.argv[2], wet=.38, secs=3.2)

def score_b():  # "Cuenta regresiva": festiva, 120 bpm, Re mayor
    mx = Mix(12.0)
    for k in range(7): mx.add(tick(.35 if k % 2 else .2, 1800), .1 + k * .5)  # reloj
    for i, t in enumerate((.6, 1.6, 2.6)):
        mx.add(glock(81 + i * 2, vel=.6), t); mx.add(kick(.45), t); mx.add(tick(.6, 2600), t)
    mx.add(strings([62, 66, 69], 3.0, vel=.35, att=2.5), .6)
    mx.add(whoosh(1.0, 1.4), 2.6)
    mx.add(boom(.9), 3.6); mx.add(shimmer(1.4, .6), 3.62)
    for t in (3.9, 4.1, 4.9, 5.3, 6.2, 6.8, 7.7, 8.6, 9.2, 10.1, 10.8):
        mx.add(crackle(1.2, .25), t + .25, pan=rng.uniform(-.7, .7)); mx.add(boom(.18), t, pan=rng.uniform(-.5, .5))
    beat = .5; t0 = 3.6
    prog = [(t0, [62, 66, 69], 38), (t0 + 2, [61, 64, 69], 33), (t0 + 4, [59, 62, 66], 35), (t0 + 6, [55, 59, 62], 31), (t0 + 7, [57, 61, 64], 33)]
    for i, (t, ch, b) in enumerate(prog):
        t1 = prog[i + 1][0] if i + 1 < len(prog) else 12
        mx.add(strings(ch + [ch[0] - 12], t1 - t, vel=.5, att=.3), t)
        k = 0; tt = t
        while tt < t1 - .01:
            mx.add(bass(b if k % 2 == 0 else b + 12, .22, .6), tt)
            mx.add(celesta(ch[k % 3] + 12, dur=.6, vel=.2), tt + beat / 2, pan=-.3 + .6 * (k % 2))
            k += 1; tt += beat
    for k in range(int((12 - t0) / beat)):
        t = t0 + k * beat
        mx.add(kick(.55), t)
        if k % 2: mx.add(clap(.5), t)
        mx.add(sleigh(.5), t, pan=-.3); mx.add(sleigh(.3), t + beat / 2, pan=.3)
    mel = [(0, 81, 1), (1, 85, .5), (1.5, 86, .5), (2, 88, 1), (3, 86, 1), (4, 85, 1), (5, 81, .5), (5.5, 83, .5),
           (6, 85, 1.5), (7.5, 83, .5), (8, 86, 1), (9, 85, .5), (9.5, 83, .5), (10, 81, 1), (11, 78, 1),
           (12, 79, 1), (13, 83, 1), (14, 81, 2), (15.5, 86, 2)]
    for b, m, d in mel: mx.add(celesta(m, vel=.55), t0 + b * beat, pan=.1); mx.add(glock(m, vel=.15), t0 + b * beat, pan=-.2)
    mx.save(sys.argv[2], wet=.25, secs=2.0)

def score_c():  # "El mejor regalo": vals de caja de música, 90 bpm (3/4), Sol mayor
    mx = Mix(12.0); beat = 60 / 90; bar = 3 * beat
    prog = [(0, [55, 59, 62], 43), (bar, [52, 55, 59], 40), (2 * bar, [48, 52, 55], 36),
            (3 * bar, [55, 59, 62], 43), (4 * bar, [48, 52, 55], 36), (5 * bar, [50, 54, 57], 38)]
    for i, (t, ch, b) in enumerate(prog):
        t1 = prog[i + 1][0] if i + 1 < len(prog) else 12
        mx.add(musicbox(b + 12, vel=.5), t)
        for k in (1, 2): mx.add(musicbox(ch[1] + 12, vel=.28), t + k * beat, pan=-.3); mx.add(musicbox(ch[2] + 12, vel=.24), t + k * beat, pan=.3)
        if t >= 3 * bar - .01:
            mx.add(strings(ch + [b], t1 - t, vel=.42, att=.7), t); mx.add(pizz(b, .5), t)
    mx.add(musicbox(55 + 12, vel=.45), 11.0); mx.add(strings([55, 59, 62, 67], 1.0, vel=.45), 11.0)
    mel = [(0, 0, 74), (0, 1, 79), (0, 2, 81), (1, 0, 83), (1, 2, 79), (2, 0, 81), (2, 1, 79), (2, 2, 76), (3, 0, 74),
           (3, 2, 78), (4, 0, 76), (4, 1, 79), (4, 2, 84), (5, 0, 83), (5, 1, 81), (5, 2, 78)]
    for b, k, m in mel: mx.add(musicbox(m + 12, vel=.6), b * bar + k * beat, pan=.1)
    mx.add(musicbox(91, vel=.5), 11.0)
    mx.add(shimmer(1.2, .5), 3.0)       # moño
    mx.add(shimmer(1.0, .3), 6.2)       # Feliz Navidad
    for k in range(int((12 - 4 * bar) / beat)): mx.add(sleigh(.25 if k % 3 == 0 else .12), 4 * bar + k * beat, pan=rng.uniform(-.5, .5))
    mx.save(sys.argv[2], wet=.35, secs=2.8)

def score_m():  # Marca (no navideña): moderna y cálida, 100 bpm, La mayor
    mx = Mix(12.0); beat = .6; bar = 4 * beat
    prog = [(0, [57, 61, 64, 68], 33), (bar, [54, 57, 61, 64], 30), (2 * bar, [50, 54, 57, 61], 38),
            (3 * bar, [52, 56, 59, 62], 40), (4 * bar, [57, 61, 64, 68], 33)]
    for i, (t, ch, b) in enumerate(prog):
        t1 = prog[i + 1][0] if i + 1 < len(prog) else 12
        for k in range(int(round((t1 - t) / beat))):
            tt = t + k * beat
            if tt > 11.4: break
            for j, m in enumerate(ch): mx.add(epiano(m, beat * .9, .26 if k % 2 == 0 else .18), tt + .012 * j, pan=-.2 + .13 * j)
            if t >= bar - .01: mx.add(bass(b if k % 2 == 0 else b + 7, beat * .8, .6), tt)
        mx.add(strings(ch[1:], t1 - t, vel=.22 if t < 2 * bar else .32, att=1.0), t)
    for k in range(int(round((11.4 - bar) / beat))):
        tt = bar + k * beat; mx.add(kick(.45), tt)
        if k % 2: mx.add(clap(.35), tt)
        mx.add(tick(.12, 7000), tt + beat / 2, pan=.3)
    mx.add(strings([57, 64, 69], 1.2, vel=.35), 11.0); mx.add(bass(33, 1.0, .5), 11.0)
    mel = [(2.8, 76), (3.1, 78), (3.4, 81), (4.0, 80), (4.3, 76), (4.6, 78), (4.9, 81),   # pregunta + tarjetas
           (6.3, 83), (6.65, 85), (7.0, 88), (7.6, 85), (8.2, 83), (9.3, 81), (9.6, 85), (10.2, 88)]
    for t, m in mel: mx.add(celesta(m, vel=.45), t, pan=.15)
    for t in (4.25, 4.55, 4.85): mx.add(whoosh(.35, .6), t - .3, pan=rng.uniform(-.4, .4))
    mx.add(shimmer(1.2, .45), 2.6); mx.add(shimmer(1.2, .5), 8.6); mx.add(shimmer(1.0, .3), 9.6)
    mx.save(sys.argv[2], wet=.25, secs=2.2)

{'a': score_a, 'b': score_b, 'c': score_c, 'm': score_m}[sys.argv[1]]()
