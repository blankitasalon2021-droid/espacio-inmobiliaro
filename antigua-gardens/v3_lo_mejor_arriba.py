# Versión 3 — "Lo mejor está arriba" (narrativa, de menos a más). Logo: aparece con fundido y zoom.
import sys
from common import *

S = lambda id, src, ss, dur, **k: dict(id=id, src=src, ss=ss, dur=dur, **k)
SEGS = [
    S('a', '2537', 0.0, 3.6, zoom=(1.12, 1.0), cy=0.35, ease=True),               # gancho: el volcán
    S('b', '2504', 0.5, 2.0, rev=True, speed=6.0, tin=('zoom', 0.35), zoom=(1.0, 1.0)),  # rebobinado a la puerta
    S('c', '2504', 0.0, 3.4, tin=('flash', 0.25), zoom=(1.0, 1.05)),
    S('d', '2504', 6.3, 3.2, tin=('fade', 0.35), zoom=(1.0, 1.05)),
    S('e', '2510', 0.0, 4.4, tin=('fade', 0.35), zoom=(1.0, 1.04)),
    S('f', '2499', 0.2, 2.5, tin=('fade', 0.35), zoom=(1.0, 1.06)),
    S('g', '2499', 4.6, 1.8, zoom=(1.03, 1.0)),
    S('h', '2516', 0.0, 4.0, tin=('fade', 0.35), zoom=(1.0, 1.04)),
    S('i', '2518', 0.6, 1.4, zoom=(1.0, 1.05)),
    S('j', '2517', 0.0, 2.6, tin=('fade', 0.35), zoom=(1.0, 1.04)),
    S('k', '2497', 1.0, 2.0, zoom=(1.0, 1.05)),
    S('l', '2521', 1.3, 3.9, tin=('fade', 0.35), zoom=(1.0, 1.04)),
    S('m', '2492', 0.3, 1.5, zoom=(1.0, 1.05)),
    S('n', '2528', 0.0, 3.7, tin=('fade', 0.35), zoom=(1.0, 1.04)),
    S('o', '2495', 0.5, 1.6, zoom=(1.0, 1.05)),
    S('p', '2491', 0.5, 2.4, tin=('fade', 0.35), zoom=(1.0, 1.06)),
    S('q', '2535', 0.4, 2.3, zoom=(1.0, 1.05)),
    S('r', '2486', 0.0, 2.4, rev=True, speed=2.0, tin=('flash', 0.3), zoom=(1.0, 1.04)),  # hiperlapso de subida
    S('s', '2537', 1.0, 2.6, tin=('twirl', 0.45), zoom=(1.0, 1.08), cy=0.35),
    S('t', '2541', 0.0, 4.2, tin=('fade', 0.45), zoom=(1.0, 1.04)),
    S('u', '2546', 0.2, 8.0, tin=('fade', 0.5), zoom=(1.0, 1.15), cy=0.42, ease=True),
    S('v', '2609', 0.0, 6.6, speed=0.8, tin=('fade', 1.0), zoom=(1.0, 1.06)),
    S('w', '2609', 1.2, 6.6, tin=('fade', 0.8), freeze=True, blur=26, zoom=(1.04, 1.0)),   # tarjeta final
]
TOTAL = timeline(SEGS)
seg = {s['id']: s for s in SEGS}

VOICE = [
    ('2536', 0, None, 'a', 0.35), ('2504', 0, 4, 'c', 'sync'), ('2510', 0, None, 'e', 'sync'),
    ('2512', 0, None, 'f', 0.15), ('2516', 0, None, 'h', 'sync'), ('2517', 0, 2, 'j', 'sync'),
    ('2521', 0, None, 'l', 'sync'), ('2528', 0, None, 'n', 'sync'), ('2534', 0, None, 'p', 0.15),
    ('2539', 0, None, 'r', 0.3), ('2541', 0, None, 't', 'sync'), ('2546', 0, None, 'u', 'sync'),
]
PLACED = place_voice(SEGS, VOICE)
EMO = (seg['r']['start'] + 0.4, seg['t']['end'])      # subida a la terraza, volcán y café: sin efectos

KEY = {'mejor', 'arriba', 'cocina', 'equipada', 'familiar', 'visitas', 'habitaciones', 'máster', 'closet',
       'balcones', 'española', 'volcanes', 'café', 'vista', '$397', 'visita'}
LAYERS = []
for c, a, b, t in PLACED:
    LAYERS += captions(c, lambda s, t=t, a=a: t + s - a, 'thin', KEY, chunk_max=4)

# Gancho: "VISTAS QUE ENAMORAN" letra por letra (delgada y elegante)
h1 = seg['a']['end'] - 0.2
LAYERS += letters('VISTAS QUE', cinzel(88, 500), W / 2, 280, 0.3, h1, per=0.07, tr=6, sh=(14, 255, 3), sfx=('shimmer', 0.4))
LAYERS += letters('ENAMORAN', cinzel(88, 500), W / 2, 385, 1.0, h1, per=0.07, tr=6, sh=(14, 255, 3))
L = canvas(); d = ImageDraw.Draw(L)
d.line((W / 2 - 60, 510, W / 2 + 60, 510), fill=BEIGE, width=2)
dtext(d, W / 2, 530, 'RESIDENCIA EN VENTA  ·  ANTIGUA GARDENS', cinzel(32, 600), WHITE, tr=5)
LAYERS.append(Layer(shadowed(L, 12, 255, 3), 1.8, h1, fin=0.7, rise=12, sfx=('swish', 0.4)))
# rebobinado
b0, b1 = seg['b']['start'], seg['b']['end']
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 380, 'pero empecemos por la entrada', script(84), WHITE)
LAYERS.append(Layer(shadowed(shadowed(L, 5, 255, 2), 14, 230, 3), b0 + 0.2, b1 + 0.1, fin=0.4, fout=0.3, anim='fade'))

# Gráfica que sube: 200 m² / 275 m²
g0, g1 = seg['d']['start'] + 0.25, seg['d']['end'] + 0.3
fn_num = cinzel(64, 700); fn_lab = cinzel(30, 700)
def graph(t):
    L = canvas(); d = ImageDraw.Draw(L)
    base = 780
    for i, (val, lab, x) in enumerate([(200, 'TERRENO', 390), (275, 'CONSTRUCCIÓN', 690)]):
        u = ease_out((t - g0 - i * 0.35) / 1.3)
        if u <= 0: continue
        hgt = int(val * 1.45 * u); bw = 170
        d.rounded_rectangle((x - bw / 2, base - hgt, x + bw / 2, base), radius=16, fill=VINO + (235,))
        d.rectangle((x - bw / 2 + 2, base - hgt, x + bw / 2 - 2, base - hgt + 8), fill=BEIGE + (255,))
        dtext(d, x, base - hgt - 92, f'{int(round(val * u))} m²', fn_num, WHITE)
        dtext(d, x, base + 18, lab, fn_lab, WHITE, tr=4)
    d.line((220, base, 860, base), fill=WHITE + (220,), width=3)
    k = min(1.0, (g1 - t) / 0.35, (t - g0) / 0.2)
    img = shadowed(L, 10, 200, 3)
    rgb, a, x, y = to_layer_arrays(img)
    return rgb, a * max(0, min(1, k)), x, y
LAYERS.append(Dyn(graph, g0, g1, sfx=('swish', 0.5)))
LAYERS.append(Dyn(lambda t: None, g0 + 1.3, g0 + 1.31, sfx=('pop', 0.5)))
LAYERS.append(Dyn(lambda t: None, g0 + 1.65, g0 + 1.66, sfx=('pop', 0.5)))

# Precio (texto delgado) sincronizado con la voz
cl, a, b, t = [p for p in PLACED if p[0] == '2546'][0]
T = lambda i: t + word_time('2546', i) - a
L = canvas(); d = ImageDraw.Draw(L)
dtext(d, W / 2, 260, '$397,000', cinzel(120, 600), WHITE, tr=3)
dtext(d, W / 2, 400, '+ impuestos', script(100), BEIGE)
LAYERS.append(Layer(shadowed(shadowed(L, 5, 255, 2), 14, 230, 3), T(9) - 0.1, seg['w']['start'] + 0.3,
                    fin=0.8, fout=0.5, anim='zoom', sfx=('shimmer', 0.5)))

# Tarjeta final: el logo aparece con fundido suave y ligero zoom
card, _ = end_card(seg['w']['start'] + 0.6, 'fade')
LAYERS += card

EVENTS = transition_sfx(SEGS, quiet=[EMO]) + layer_sfx(LAYERS, quiet=[EMO]) + [(b0 + 0.05, 'rewind', 0.7)]
SECT = [0, seg['c']['start'], seg['j']['start'], seg['r']['start'], seg['u']['start']]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('v3_lo_mejor_arriba', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, preview=pv)
