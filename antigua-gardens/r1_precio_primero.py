# Idea 1 (estilo referencias) — "Precio primero": gancho con el precio, voz continua, palabras gigantes detrás de Blanca.
import sys, common
from common import *
common.STYLE.update(grade='airy', voice='elegant', vivid=True, skin_fix=True)

Z = lambda a, b, **k: dict(zoom=(a, b), **k)
BEATS = [
    dict(name='m2', voice=('2546', 0, 8), vis=[('2546', 0.15, 2.75, Z(1.0, 1.15, cy=0.42, ease=True)), ('N2', 0.2, None, Z(1.0, 1.08))]),   # fachada desde la calle en '275 de construcción'
    dict(name='precio', voice=('2546', 8, 12), vis=[('N1', 0.3, None, Z(1.0, 1.08))]),   # jardín lateral
    dict(name='pasa', voice=('2504', 0, 4), vis=[('2504', 'sync', None, Z(1.0, 1.06))]),
    dict(name='sala', voice=('2510', 0, None), vis=[('2510', 'sync', 1.6, Z(1.0, 1.05)), ('2499b', 0.2, None, Z(1.0, 1.06))]),   # ella: 'sala y comedor' / toma nueva: 'cálido y acogedor'
    dict(name='cocina', voice=('2512', 0, None), extra=1.5, vis=[('2512', 'sync', tight_range('2512')[1] - tight_range('2512')[0] + 0.05, Z(1.0, 1.08)), ('N3', 0.3, None, Z(1.0, 1.08))]),   # + patio de servicio
    dict(name='familiar', voice=('2516', 0, None), vis=[('2497b', 0.0, 2.6, Z(1.0, 1.05)), ('2518', 0.6, None, Z(1.0, 1.06))]),   # toma nueva de sala familiar + baño de visitas
    dict(name='arriba', voice=('2517', 0, 2), vis=[('2517', 'sync', None, Z(1.0, 1.05))]),
    dict(name='hab', voice=('2521', 0, None), vis=[('2492', 1.2, 2.76, Z(1.0, 1.06)), ('2495', 10.6, None, Z(1.0, 1.06))]),   # habitación con balcón (2492) + baño en 'baño privado'
    dict(name='master', voice=('2528', 0, None), vis=[('2528', 'sync', None, Z(1.0, 1.05))]),   # ella hasta 'walk-in closet'
    dict(name='balcon', voice=('2534', 0, None), vis=[('2535', 0.3, None, Z(1.0, 1.06, speed=0.6))]),   # una sola toma lenta (2535)
    dict(name='mejor', voice=('2536', 0, None), vis=[('2536', 'sync', None, Z(1.0, 1.05))]),
    dict(name='vistas', voice=('2539', 0, None), vis=[('2537', 0.0, None, Z(1.0, 1.1, cy=0.35))]),
    dict(name='cafe', voice=('2541', 0, None), vis=[('2541', 'sync', None, Z(1.0, 1.05))]),
    # cierre completo con el audio nuevo (Nueva grabación 28); la fachada en cámara lenta
    dict(name='cierre', voice=('A28', 0, None), vis=[('2546', 8.4, None, Z(1.0, 1.35, cy=0.42, ease=True, speed=0.8))]),
]
SEGS, PLACED, M, _ = build_beats(BEATS)
# cintura más marcada en las tomas donde sale Blanca
for sg in SEGS:
    if sg['src'] in {'2546', '2504', '2510', '2512', '2516', '2517', '2528', '2536', '2541'}: sg['waist'] = True   # 2521 no: el barandal del balcón se dobla
card, TOTAL = add_card(SEGS, '2546', 13.0, logo='fade')
EMO = (M['vistas'][0], M['cafe'][1])

KEY = {'equipada', 'acogedor', 'familiar', 'máster', 'closet', 'española', 'tardes', 'mejor', 'volcanes', 'vista', 'visita'}
LAYERS = []
LAYERS += captions_for(PLACED, 'one', KEY)

# Gancho: CASA en VENTA gigante, luego los m²
t0, t1, T = M['m2']
LAYERS.append(Layer(giant('CASA', 250, 240, 400, tr=6), t0, t0 + 2.6, fin=0.35, fout=0.25, anim='zoom', sfx=('swish', 0.5)))
LAYERS.append(Layer(giant('en', 420, font=script(260), fill=VINO, shadow=(12, 120, 3)), t0 + 0.25, t0 + 2.6, fin=0.35, fout=0.25, anim='slide', dx=-90))
LAYERS.append(Layer(giant('VENTA', 610, 240, 400, tr=6), t0 + 0.45, t0 + 2.6, fin=0.35, fout=0.25, anim='zoom', sfx=('swish', 0.4)))
w275 = T(word_time('2546', 4))
# contador que sube hasta 275
def count275(t, t0=w275 - 0.05, t1=t1):
    u = ease_out((t - t0) / 1.1); n = int(round(100 + 175 * u))
    img = giant(f'{n} m²', 330, 220, 400)
    rgb, a, x, y = to_layer_arrays(img)
    k = min(1.0, (t - t0) / 0.2, (t1 - t) / 0.2)
    return rgb, a * max(0.0, k), x, y
LAYERS.append(Dyn(count275, w275 - 0.05, t1, sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('de construcción', 580, font=script(120), fill=WHITE, shadow=(12, 230, 3)), w275 + 0.4, t1, fin=0.35, fout=0.2, anim='fade'))
# Precio
t0, t1, T = M['precio']
LAYERS.append(Layer(giant('precio', 300, font=script(160), fill=WHITE, shadow=(12, 230, 3)), t0, t1 + 0.1, fin=0.35, fout=0.2, anim='slide', dx=-80, sfx=('swish', 0.4)))
LAYERS.append(Layer(giant('$397,000', 440, 190, 500), T(word_time('2546', 9)) - 0.05, t1 + 0.1, fin=0.35, fout=0.2, anim='zoom', sfx=('thump', 0.5)))
LAYERS.append(Layer(giant('+ impuestos', 660, 46, 600, tr=8), T(word_time('2546', 11)), t1 + 0.1, fin=0.3, fout=0.2, anim='fade'))
# patio de servicio (toma nueva, sin voz)
t0, t1, T = M['cocina']
LAYERS.append(Layer(giant('patio de servicio', 330, font=script(120), fill=WHITE, shadow=(12, 230, 3)), t1 - 1.5, t1, fin=0.3, fout=0.2, anim='fade', sfx=('swish', 0.4)))
# Palabras / números gigantes detrás de Blanca
t0, t1, T = M['sala']
LAYERS.append(behind(Layer(giant('SALA', 540, 300, 400, tr=10), T(0.08) - 0.05, t0 + 1.6, fin=0.4, fout=0.25, anim='zoom', sfx=('swish', 0.4))))
t0, t1, T = M['arriba']
LAYERS.append(behind(Layer(giant('ARRIBA', 380, 210, 400, tr=6), t0, t1, fin=0.3, fout=0.2, anim='zoom', sfx=('swish', 0.4))))
t0, t1, T = M['hab']
LAYERS.append((Layer(giant('4', 150, 900, 400), T(word_time('2521', 0)) - 0.05, T(word_time('2521', 5)) - 0.06, fin=0.35, fout=0.25, anim='zoom', sfx=('swish', 0.4))))
t0, t1, T = M['master']
LAYERS.append(behind(Layer(giant('2', 150, 900, 400, cx=300), T(word_time('2528', 2)) - 0.05, t0 + 2.5, fin=0.35, fout=0.2, anim='zoom', sfx=('swish', 0.4))))
t0, t1, T = M['vistas']
LAYERS.append(Layer(giant('360°', 330, 230, 400), t0 + 0.3, t1, fin=0.8, fout=0.3, anim='fade'))
# Firma
t0, t1, T = M['cierre']
LAYERS.append(Layer(giant('Blanca Oliva', 330, font=script(130), fill=WHITE, shadow=(12, 220, 3)), T(word_time('A28', 7)) - 0.05, t1 + 0.2, fin=0.4, fout=0.3, anim='fade'))
LAYERS.append(Layer(giant('ESPACIO INMOBILIARIO', 500, 40, 600, tr=8), T(word_time('A28', 10)) - 0.05, t1 + 0.2, fin=0.4, fout=0.3, anim='fade'))
LAYERS += card

EVENTS = layer_sfx(LAYERS, quiet=[EMO])
SECT = [0, M['pasa'][0], M['arriba'][0], M['vistas'][0], M['cierre'][0]]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('r1_precio_primero', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, bpm=92, drums=True, music_db=None, preview=pv)   # sin música
