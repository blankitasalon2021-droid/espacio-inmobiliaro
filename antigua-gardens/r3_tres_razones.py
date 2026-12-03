# Idea 3 (estilo referencias) — "3 razones": números gigantes detrás de Blanca; el precio se revela al final.
import sys, common
from common import *
common.STYLE.update(grade='airy', voice='elegant', vivid=True)

Z = lambda a, b, **k: dict(zoom=(a, b), **k)
BEATS = [
    dict(name='hook', voice=('2541', 0, None), vis=[('2541', 'sync', None, Z(1.0, 1.06))]),
    dict(name='pasa', voice=('2504', 0, 4), vis=[('2504', 'sync', None, Z(1.0, 1.06))]),
    dict(name='r1', voice=('2510', 0, None), vis=[('2510', 'sync', None, Z(1.0, 1.05))]),
    dict(name='cocina', voice=('2512', 0, None), vis=[('2499', 0.4, 1.6, Z(1.0, 1.07)), ('2499', 4.7, None, Z(1.04, 1.0))]),
    dict(name='familiar', voice=('2516', 0, None), vis=[('2516', 'sync', 2.5, Z(1.0, 1.05)), ('2518', 0.6, None, Z(1.0, 1.06))]),
    dict(name='arriba', voice=('2517', 0, 2), vis=[('2517', 'sync', None, Z(1.0, 1.05))]),
    dict(name='r2', voice=('2521', 0, None), vis=[('2497', 1.0, 0.8, Z(1.0, 1.05)), ('2521', 'sync', None, Z(1.0, 1.05))]),
    dict(name='master', voice=('2528', 0, None), vis=[('2528', 'sync', 2.5, Z(1.0, 1.05)), ('2495', 10.6, None, Z(1.0, 1.06))]),
    dict(name='r3', voice=('2536', 0, None), vis=[('2536', 'sync', None, Z(1.0, 1.05))]),
    dict(name='balcon', voice=('2534', 0, None), vis=[('2491', 0.5, 2.0, Z(1.0, 1.06)), ('2535', 0.4, None, Z(1.0, 1.06))]),
    dict(name='vistas', voice=('2539', 0, None), vis=[('2537', 0.0, None, Z(1.0, 1.1, cy=0.35))]),
    dict(name='precio', voice=('2546', 0, 12), vis=[('2546', 'sync', None, Z(1.0, 1.3, cy=0.42, ease=True))]),
    dict(name='cierre', voice=('2546', 12, 24), vis=[('2609', 0.4, None, dict(zoom=(1.0, 1.06), speed=0.8))]),
]
SEGS, PLACED, M, _ = build_beats(BEATS)
card, TOTAL = add_card(SEGS, '2609', 1.6, logo='draw')
EMO = (M['vistas'][0], M['vistas'][1])

KEY = {'café', 'vista', 'acogedor', 'equipada', 'familiar', 'máster', 'closet', 'mejor', 'española', 'tardes', 'volcanes', 'visita'}
LAYERS = captions_for(PLACED, 'one', KEY)

def number(n, label, beat, until=None):
    t0, t1, T = M[beat]
    LAYERS.append(behind(Layer(giant(n, 120, 1000, 400), t0 + 0.02, until or t1, fin=0.35, fout=0.25, anim='zoom', sfx=('swish', 0.5))))
    LAYERS.append(Layer(giant(label, 1340, font=script(96), fill=WHITE, shadow=(12, 230, 3)), t0 + 0.3, until or t1, fin=0.35, fout=0.25, anim='fade'))

# Gancho: "3 RAZONES" detrás de ella en la terraza con el volcán
t0, t1, T = M['hook']
LAYERS.append(behind(Layer(giant('3', 120, 1000, 400), t0 + 0.05, t1, fin=0.35, fout=0.25, anim='zoom', sfx=('swish', 0.5))))
LAYERS.append(Layer(giant('razones', 300, font=script(170), fill=WHITE, shadow=(12, 230, 3)), t0 + 0.35, t1, fin=0.35, fout=0.25, anim='slide', dx=-90, sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('PARA VIVIR EN ANTIGUA GARDENS', 1340, 40, 600, tr=6), t0 + 0.7, t1, fin=0.35, fout=0.25, anim='fade'))
number('1', 'espacios amplios', 'r1')
number('2', 'habitaciones con baño', 'r2', until=M['master'][0] + 2.5)
number('3', 'la cereza del pastel', 'r3')
# Precio al final (el premio por quedarse)
t0, t1, T = M['precio']
LAYERS.append(Layer(giant('200 m²', 300, 170, 400), T(word_time('2546', 0)) - 0.05, T(word_time('2546', 4)) - 0.05, fin=0.3, fout=0.15, anim='zoom', sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('de terreno', 500, font=script(110), fill=WHITE, shadow=(12, 230, 3)), T(word_time('2546', 0)) + 0.2, T(word_time('2546', 4)) - 0.05, fin=0.3, fout=0.15, anim='fade'))
LAYERS.append(Layer(giant('275 m²', 300, 170, 400), T(word_time('2546', 4)) - 0.05, T(word_time('2546', 9)) - 0.1, fin=0.3, fout=0.15, anim='zoom', sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('de construcción', 500, font=script(110), fill=WHITE, shadow=(12, 230, 3)), T(word_time('2546', 4)) + 0.2, T(word_time('2546', 9)) - 0.1, fin=0.3, fout=0.15, anim='fade'))
LAYERS.append(Layer(giant('$397,000', 320, 190, 500), T(word_time('2546', 9)) - 0.05, t1 + 0.3, fin=0.35, fout=0.25, anim='zoom', sfx=('thump', 0.6)))
LAYERS.append(Layer(giant('+ impuestos', 540, 46, 600, tr=8), T(word_time('2546', 11)), t1 + 0.3, fin=0.3, fout=0.25, anim='fade'))
t0, t1, T = M['cierre']
LAYERS.append(Layer(giant('Blanca Oliva', 330, font=script(130), fill=WHITE, shadow=(12, 220, 3)), T(word_time('2546', 19)) - 0.05, t1 + 0.2, fin=0.4, fout=0.3, anim='fade'))
LAYERS.append(Layer(giant('ESPACIO INMOBILIARIO', 500, 40, 600, tr=8), T(word_time('2546', 22)) - 0.05, t1 + 0.2, fin=0.4, fout=0.3, anim='fade'))
LAYERS += card

EVENTS = layer_sfx(LAYERS, quiet=[EMO])
SECT = [0, M['r1'][0], M['r2'][0], M['r3'][0], M['precio'][0]]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('r3_tres_razones', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, bpm=88, drums=True, music_db=-8, preview=pv)
