# Idea 2 (estilo referencias) — "House tour rápido": precio + "pasa", luego un corte por compás con el nombre de cada espacio.
import sys, common
from common import *
common.STYLE.update(grade='airy', voice='elegant', vivid=True)

BPM = 110; BEAT = 60 / BPM; STEP = 2 * BEAT          # un corte cada 2 tiempos (~1.09 s)
Z = lambda a, b, **k: dict(zoom=(a, b), **k)
TOUR = [  # (toma, entrada, nombre)
    ('2504', 6.3, 'Recibidor'), ('2510', 0.6, 'Sala'), ('2504', 10.2, 'Comedor'), ('2499', 0.4, 'Cocina'),
    ('2512', 2.2, 'Cocina equipada'), ('2516', 1.0, 'Sala familiar'), ('2518', 0.6, 'Baño de visitas'),
    ('2517', 0.4, 'Escaleras'), ('2497', 1.0, 'Segundo nivel'), ('2492', 0.3, 'Habitación 1'), ('2493', 0.5, 'Baño privado'),
    ('2521', 2.2, 'Habitación 2'), ('2495', 0.5, 'Habitación 3'), ('2528', 1.0, 'Dormitorio máster'), ('2495', 10.8, 'Baño máster'),
    ('2535', 0.4, 'Balcón'), ('2491', 0.6, 'Terraza española'), ('2486', 4.0, 'Terraza caminable'),
    ('2537', 0.3, 'Vista 360°'), ('2541', 0.6, 'Volcanes'), ('2609', 1.0, 'Garaje'),
]
BEATS = [
    dict(name='precio', voice=('2546', 9, 12), vis=[('2546', 5.5, None, Z(1.0, 1.25, cy=0.42, ease=True))]),
    dict(name='pasa', voice=('2504', 0, 4), vis=[('2504', 'sync', None, Z(1.0, 1.06))]),
]
SEGS, PLACED, M, t = build_beats(BEATS)
# alinear el inicio del recorrido con el compás de la música
start = math.ceil((t + 0.05) / BEAT) * BEAT
SEGS[-1]['dur'] += start - t; SEGS[-1]['end'] = start
LAYERS = []; EVENTS = []
tt = start
for i, (src, ss, name) in enumerate(TOUR):
    s = dict(id=f'tour{i}', src=src, ss=ss, dur=STEP, start=tt, end=tt + STEP, tin=('cut', 0), zoom=(1.0, 1.07) if i % 2 else (1.07, 1.0))
    SEGS.append(s)
    L = canvas(); f = cinzel(66, 500) if len(name) < 14 else cinzel(58, 500)
    dtext(ImageDraw.Draw(L), W / 2, 880, name, f, WHITE, tr=3)
    LAYERS.append(Layer(shadowed(shadowed(L, 3, 220, 1), 14, 170, 2), tt + 0.04, tt + STEP, fin=0.12, fout=0.08, rise=10, sfx=('swish', 0.25)))
    tt += STEP
# cierre con su voz
c_a, c_b = tight_range('2546', 12, 24)
PLACED.append(('2546', c_a, c_b, tt + 0.05))
SEGS.append(dict(id='cierre', src='2546', ss=c_a - 0.05, dur=c_b - c_a + 0.15, start=tt, end=tt + c_b - c_a + 0.15,
                 tin=('cut', 0), zoom=(1.0, 1.35), cy=0.42, ease=True))
M['cierre'] = (tt, tt + c_b - c_a + 0.15, lambda s, t=tt + 0.05, a=c_a: t + s - a)
card, TOTAL = add_card(SEGS, '2546', 13.0, logo='assemble')
EMO = (-1, -1)

LAYERS += captions_for(PLACED, 'one', {'visita'})
# Gancho
t0, t1, T = M['precio']
LAYERS.append(Layer(giant('$397,000', 300, 190, 500), t0 + 0.05, t1 + 0.4, fin=0.3, fout=0.2, anim='zoom', sfx=('thump', 0.5)))
LAYERS.append(Layer(giant('house tour', 520, font=script(150), fill=WHITE, shadow=(12, 230, 3)), t0 + 0.5, M['pasa'][1], fin=0.35, fout=0.2, anim='slide', dx=-90, sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('ANTIGUA GARDENS', 720, 52, 600, tr=10), t0 + 0.8, M['pasa'][1], fin=0.35, fout=0.2, anim='fade'))
t0, t1, T = M['cierre']
LAYERS.append(Layer(giant('Blanca Oliva', 330, font=script(130), fill=WHITE, shadow=(12, 220, 3)), T(word_time('2546', 19)) - 0.05, t1 + 0.2, fin=0.4, fout=0.3, anim='fade'))
LAYERS += card

EVENTS = layer_sfx(LAYERS)
SECT = [0, 0.5, start, start + 10 * STEP, tt]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('r2_house_tour', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, bpm=BPM, drums=True, music_db=-6, preview=pv)
