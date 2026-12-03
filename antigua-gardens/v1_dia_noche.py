# Versión 1 — "Día a noche" (elegante, de lujo). Logo: se dibuja.
import sys
from common import *

S = lambda id, src, ss, dur, **k: dict(id=id, src=src, ss=ss, dur=dur, **k)
SEGS = [
    S('a', '2546', 0.5, 2.2, zoom=(1.10, 1.02), cy=0.45),
    S('b', '2609', 0.2, 2.6, tin=('fade', 1.1), zoom=(1.02, 1.08)),           # día -> noche
    S('c', '2504', 0.0, 3.4, tin=('whip', 0.35), zoom=(1.0, 1.05)),
    S('d', '2504', 6.2, 2.0, tin=('zoom', 0.4), zoom=(1.0, 1.04)),
    S('e', '2510', 0.0, 4.4, tin=('whip', 0.35), zoom=(1.0, 1.04)),
    S('f', '2499', 0.2, 2.5, tin=('whip', 0.35), zoom=(1.0, 1.06)),
    S('g', '2499', 4.6, 1.8, zoom=(1.03, 1.0)),
    S('h', '2516', 0.0, 4.0, tin=('whip', 0.35), zoom=(1.0, 1.04)),
    S('i', '2518', 0.6, 1.4, zoom=(1.0, 1.06)),
    S('j', '2517', 0.0, 2.6, tin=('flash', 0.3), zoom=(1.0, 1.04)),
    S('k', '2497', 1.0, 2.0, tin=('whip', 0.35), zoom=(1.0, 1.05)),
    S('l', '2521', 1.3, 3.9, zoom=(1.0, 1.04)),
    S('m', '2493', 0.5, 1.5, tin=('whip', 0.35), zoom=(1.0, 1.06)),
    S('n', '2492', 0.3, 1.4, zoom=(1.0, 1.05)),
    S('o', '2528', 0.0, 3.7, tin=('whip', 0.35), zoom=(1.0, 1.04)),
    S('p', '2495', 0.5, 1.6, zoom=(1.0, 1.05)),
    S('q', '2495', 10.6, 1.5, zoom=(1.0, 1.05)),
    S('r', '2491', 0.5, 2.4, tin=('whip', 0.35), zoom=(1.0, 1.06)),
    S('s', '2535', 0.4, 2.3, zoom=(1.0, 1.05)),
    S('t', '2536', 0.2, 3.0, tin=('flash', 0.3), zoom=(1.0, 1.04)),
    S('u', '2537', 0.0, 3.4, tin=('fade', 0.5), zoom=(1.0, 1.08), cy=0.35),     # volcán (parte emocional)
    S('v', '2486', 0.2, 1.8, zoom=(1.0, 1.06)),
    S('w', '2541', 0.0, 4.2, tin=('fade', 0.4), zoom=(1.0, 1.04)),
    S('x', '2546', 0.2, 6.4, tin=('fade', 0.5), zoom=(1.0, 1.14), cx=0.5, cy=0.42, ease=True),
    S('y', '2609', 0.0, 8.3, speed=0.7, tin=('fade', 0.9), zoom=(1.0, 1.06)),              # de nuevo a la noche
    S('z', '2609', 1.0, 7.2, tin=('fade', 0.7), freeze=True, blur=26, zoom=(1.04, 1.0)),  # tarjeta final
]
TOTAL = timeline(SEGS)
seg = {s['id']: s for s in SEGS}

VOICE = [
    ('2504', 0, 4, 'c', 'sync'), ('2510', 0, None, 'e', 'sync'), ('2512', 0, None, 'f', 0.15),
    ('2516', 0, None, 'h', 'sync'), ('2517', 0, 2, 'j', 'sync'), ('2521', 0, None, 'l', 'sync'),
    ('2528', 0, None, 'o', 'sync'), ('2534', 0, None, 'r', 0.15), ('2536', 0, None, 't', 'sync'),
    ('2539', 0, None, 'u', 0.35), ('2541', 0, None, 'w', 'sync'), ('2546', 0, None, 'x', 'sync'),
]
PLACED = place_voice(SEGS, VOICE)
EMO = (seg['u']['start'] - 0.2, seg['w']['end'])      # parte emocional: sin efectos de sonido

LAYERS = []
KEY = {'cocina', 'equipada', 'familiar', 'visitas', 'habitaciones', 'máster', 'closet', 'balcones', 'española',
       'mejor', 'volcanes', 'café', 'vista', 'visita'}
for clip, a, b, t in PLACED:
    if clip == '2546':
        LAYERS += captions(clip, lambda s, t=t, a=a: t + s - a, 'elegant', KEY, i0=12)
    else:
        LAYERS += captions(clip, lambda s, t=t, a=a: t + s - a, 'elegant', KEY)

# Gancho: EXCLUSIVIDAD letra por letra + "y vistas que enamoran" manuscrita
h0, h1 = 0.35, seg['b']['end'] - 0.25
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 300, 'RESIDENCIA EN VENTA', cinzel(38, 600), WHITE, tr=10)
LAYERS.append(Layer(shadowed(L, 12, 255, 3), h0, h1, fin=0.6, rise=14, sfx=('swish', 0.5)))
LAYERS += letters('EXCLUSIVIDAD', cinzel(104, 800), W / 2, 360, h0 + 0.3, h1, per=0.07, sh=(14, 255, 3), sfx=('shimmer', 0.45))
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 470, 'y vistas que enamoran', script(96), BEIGE)
LAYERS.append(Layer(shadowed(shadowed(L, 6, 255, 2), 14, 230, 3), h0 + 1.3, h1, fin=0.8, rise=10, anim='slide', dx=-40, sfx=('swish', 0.4)))
L = canvas(); d = ImageDraw.Draw(L)
d.line((W / 2 - 70, 610, W / 2 + 70, 610), fill=BEIGE, width=3)
dtext(d, W / 2, 630, 'ANTIGUA GARDENS', cinzel(46, 700), WHITE, tr=8)
LAYERS.append(Layer(shadowed(L, 12, 255, 3), h0 + 1.9, h1, fin=0.6, rise=14, sfx=('pop', 0.4)))

# Dato de la terraza (texto delgado y elegante)
L = canvas(); d = ImageDraw.Draw(L)
dtext(d, W / 2, 300, 'TERRAZA CAMINABLE', cinzel(44, 500), WHITE, tr=8)
dtext(d, W / 2, 360, 'vistas de 360°', script(92), BEIGE)
LAYERS.append(Layer(shadowed(shadowed(L, 6, 255, 2), 14, 230, 3), seg['u']['start'] + 0.4, seg['v']['end'] - 0.1, fin=1.0, fout=0.5, rise=10))

# Datos y precio sobre la fachada (sincronizados con la voz)
cl, a, b, t = [p for p in PLACED if p[0] == '2546'][0]
T = lambda i: t + word_time('2546', i) - a
def data(big, small, y, t0, t1, sfx=('pop', 0.5)):
    L = canvas(); d = ImageDraw.Draw(L)
    dtext(d, W / 2, y, big, cinzel(108, 700), WHITE)
    dtext(d, W / 2, y + 128, small, cinzel(38, 700), WHITE, tr=9)
    return Layer(shadowed(shadowed(L, 5, 255, 2), 14, 230, 3), t0, t1, fin=0.45, fout=0.35, rise=18, sfx=sfx)
LAYERS.append(data('200 m²', 'DE TERRENO', 260, T(0) - 0.1, T(4) - 0.05))
LAYERS.append(data('275 m²', 'DE CONSTRUCCIÓN', 260, T(4) - 0.05, T(9) - 0.1))
L = canvas(); d = ImageDraw.Draw(L)
dtext(d, W / 2, 230, 'PRECIO', cinzel(38, 600), BEIGE, tr=12)
dtext(d, W / 2, 280, '$397,000', cinzel(132, 800), WHITE)
dtext(d, W / 2, 440, '+ impuestos', script(80), BEIGE)
LAYERS.append(Layer(shadowed(shadowed(L, 5, 255, 2), 14, 230, 3), T(9) - 0.1, seg['z']['start'] + 0.2, fin=0.55, fout=0.5, anim='pop', sfx=('thump', 0.7)))

# Tarjeta final: el logo se dibuja solo
card, _ = end_card(seg['z']['start'] + 0.7, 'draw')
LAYERS += card

EVENTS = transition_sfx(SEGS, quiet=[EMO]) + layer_sfx(LAYERS, quiet=[EMO])
SECT = [0, seg['c']['start'], seg['j']['start'], seg['u']['start'], seg['x']['start']]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('v1_dia_a_noche', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, preview=pv)
