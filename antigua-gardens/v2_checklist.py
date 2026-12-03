# Versión 2 — "Checklist en movimiento" (dinámica). Logo: se arma.
import sys
from common import *

S = lambda id, src, ss, dur, **k: dict(id=id, src=src, ss=ss, dur=dur, **k)
SEGS = [
    S('a', '2504', 0.0, 2.4, zoom=(1.06, 1.0)),
    S('b', '2504', 4.3, 1.6, speed=1.6, tin=('zoom', 0.4), zoom=(1.0, 1.08)),
    S('c', '2510', 0.0, 4.3, tin=('whip', 0.3), zoom=(1.0, 1.05)),
    S('d', '2499', 0.6, 1.9, speed=1.3, tin=('whip', 0.3), zoom=(1.0, 1.07)),
    S('e', '2499', 4.8, 1.5, speed=1.3, zoom=(1.0, 1.05), punch=(0.0, 0.0)),
    S('f', '2516', 0.0, 3.9, tin=('zoom', 0.4), zoom=(1.0, 1.05)),
    S('g', '2518', 0.6, 1.1, zoom=(1.0, 1.08)),
    S('h', '2517', 0.0, 2.2, tin=('flash', 0.3), zoom=(1.0, 1.05)),
    S('i', '2497', 1.0, 1.4, speed=1.4, tin=('whip', 0.3), zoom=(1.0, 1.06)),
    S('j', '2521', 1.3, 3.8, zoom=(1.0, 1.05)),
    S('k', '2493', 0.5, 1.1, tin=('whip', 0.3), zoom=(1.0, 1.08)),
    S('l', '2492', 0.3, 1.0, zoom=(1.0, 1.06)),
    S('m', '2528', 0.0, 3.6, tin=('twirl', 0.4), zoom=(1.0, 1.05)),
    S('n', '2495', 10.6, 1.3, zoom=(1.0, 1.06)),
    S('o', '2491', 0.3, 4.6, tin=('whip', 0.3), zoom=(1.0, 1.08)),
    S('p', '2536', 0.2, 2.9, tin=('flash', 0.3), zoom=(1.0, 1.05)),
    S('q', '2537', 0.0, 3.3, tin=('fade', 0.4), zoom=(1.0, 1.08), cy=0.35),     # parte emocional
    S('r', '2541', 0.0, 4.1, tin=('fade', 0.4), zoom=(1.0, 1.04)),
    S('s', 'GRAD', 0.0, 8.4, tin=('zoom', 0.4), zoom=(1.0, 1.0)),                # escena de precio
    S('t', '2546', 8.0, 5.6, tin=('whip', 0.35), zoom=(1.0, 1.12), cy=0.42, ease=True),
    S('u', '2546', 13.2, 7.0, tin=('fade', 0.5), freeze=True, blur=26, zoom=(1.04, 1.0)),  # tarjeta final
]
TOTAL = timeline(SEGS)
seg = {s['id']: s for s in SEGS}

VOICE = [
    ('2504', 0, 4, 'a', 'sync'), ('2510', 0, None, 'c', 'sync'), ('2512', 0, None, 'd', 0.05),
    ('2516', 0, None, 'f', 'sync'), ('2517', 0, 2, 'h', 'sync'), ('2521', 0, None, 'j', 'sync'),
    ('2528', 0, None, 'm', 'sync'), ('2534', 0, None, 'o', 0.25), ('2536', 0, None, 'p', 'sync'),
    ('2539', 0, None, 'q', 0.3), ('2541', 0, None, 'r', 'sync'),
    ('2546', 0, 12, 's', 0.35), ('2546', 12, None, 't', 'sync'),
]
PLACED = place_voice(SEGS, VOICE)
EMO = (seg['q']['start'] - 0.2, seg['r']['end'])

def tof(clip, i0=0):
    for c, a, b, t in PLACED:
        if c == clip and (clip != '2546' or (i0 >= 12) == (a > 8)): return lambda s, t=t, a=a: t + s - a
LAYERS = []
for c, a, b, t in PLACED:
    if c == '2546' and a < 8: continue          # el precio se muestra en la escena de datos
    LAYERS += captions(c, lambda s, t=t, a=a: t + s - a, 'bold', i0=12 if c == '2546' else 0, chunk_max=3)

# Gancho: título apilado grande / manuscrita / pequeño
t_end = seg['b']['end'] - 0.15
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 280, 'RESIDENCIA', cinzel(104, 900), WHITE, tr=4)
LAYERS.append(Layer(shadowed(L, 14, 255, 3), 0.15, t_end, fin=0.4, anim='pop', sfx=('pop', 0.6)))
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 385, 'en venta', script(120), BEIGE)
LAYERS.append(Layer(shadowed(shadowed(L, 5, 255, 2), 14, 230, 3), 0.5, t_end, fin=0.45, anim='slide', dx=-120, sfx=('swish', 0.5)))
L = canvas(); d = ImageDraw.Draw(L)
d.rounded_rectangle((W / 2 - 300, 548, W / 2 + 300, 628), radius=40, fill=VINO + (240,))
dtext(d, W / 2, 563, 'ANTIGUA GARDENS', cinzel(46, 800), WHITE, tr=8)
LAYERS.append(Layer(shadowed(L, 12, 140, 4), 0.85, t_end, fin=0.4, anim='pop', sfx=('pop', 0.6)))

# Checklist con palomitas (se va llenando)
def row(text, y):
    L = canvas(); d = ImageDraw.Draw(L); f = cinzel(46, 800)
    w = tw(text, f) + 150; h = 86; x0 = 80
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (232,))
    cx, cy = x0 + 44, y + h / 2
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=BEIGE)
    d.line([(cx - 12, cy + 1), (cx - 3, cy + 11), (cx + 14, cy - 10)], fill=VINO, width=7, joint='curve')
    d.text((x0 + 92, y + 16), text, font=f, fill=WHITE)
    return shadowed(L, 12, 150, 4)
def chapter(items, t_close):
    for i, (txt, t0) in enumerate(items):
        LAYERS.append(Layer(row(txt, 240 + i * 100), t0, t_close, fin=0.35, fout=0.3, anim='slide', dx=-140, sfx=('ding', 0.6)))
T = lambda clip, i, i0=0: tof(clip, i0)(word_time(clip, i))
chapter([('SALA Y COMEDOR', T('2510', 0)), ('COCINA EQUIPADA', T('2512', 1)),
         ('SALA FAMILIAR', T('2516', 3)), ('BAÑO DE VISITAS', T('2516', 5))], seg['h']['start'] + 0.1)
chapter([('4 HABITACIONES CON BAÑO', T('2521', 0)), ('2 MÁSTER + WALK-IN CLOSET', T('2528', 4))], seg['o']['start'] + 0.1)

# Tarjetas de foto flotantes sobre la terraza
cards = [('2491', 1.2, -6, 90, 300), ('2535', 3.5, 5, 560, 380), ('2521', 6.0, -3, 300, 620)]
t0 = seg['o']['start'] + 0.45
for i, (src, ts, ang, x, y) in enumerate(cards):
    im = still(src, ts, 400, 540).rotate(ang, resample=Image.BICUBIC, expand=True)
    L = canvas(); L.alpha_composite(im, (x, y))
    LAYERS.append(Layer(shadowed(L, 18, 170, 8), t0 + i * 0.55, seg['o']['end'] + 0.1, fin=0.45, fout=0.3, anim='pop', sfx=('pop', 0.55)))

# Escena de precio: fondo degradado vino + pin de ubicación
s0, s1 = seg['s']['start'], seg['s']['end']
def pin_img():
    L = canvas(); d = ImageDraw.Draw(L); cx, cy, r = W / 2, 560, 70
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BEIGE)
    d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, cy + r * 2.1)], fill=BEIGE)
    d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=VINO)
    d.ellipse((cx - 70, 745, cx + 70, 763), fill=(0, 0, 0, 90))
    return shadowed(L, 16, 160, 6)
LAYERS.append(Layer(pin_img(), s0 + 0.3, s1, fin=0.5, fout=0.3, anim='pop', sfx=('thump', 0.6)))
L = canvas(); dtext(ImageDraw.Draw(L), W / 2, 810, 'ANTIGUA GARDENS', cinzel(54, 800), WHITE, tr=10)
LAYERS.append(Layer(L, s0 + 0.6, s1, fin=0.4, fout=0.3, rise=20, sfx=('swish', 0.5)))
P = lambda i: tof('2546', 0)(word_time('2546', i))
def big(n, small, ta, tb, sfx=('pop', 0.6)):
    L = canvas(); d = ImageDraw.Draw(L)
    dtext(d, W / 2, 930, n, cinzel(150, 900), WHITE)
    dtext(d, W / 2, 1110, small, cinzel(46, 700), BEIGE, tr=10)
    return Layer(shadowed(L, 12, 150, 4), ta, tb, fin=0.35, fout=0.2, anim='pop', sfx=sfx)
LAYERS.append(big('200 m²', 'DE TERRENO', P(0) - 0.05, P(4) - 0.05))
LAYERS.append(big('275 m²', 'DE CONSTRUCCIÓN', P(4) - 0.05, P(9) - 0.08))
L = canvas(); d = ImageDraw.Draw(L)
dtext(d, W / 2, 930, '$397,000', cinzel(150, 900), WHITE)
dtext(d, W / 2, 1105, '+ impuestos', script(96), BEIGE)
LAYERS.append(Layer(shadowed(L, 12, 150, 4), P(9) - 0.08, s1, fin=0.4, fout=0.3, anim='pop', sfx=('thump', 0.8)))
L = canvas(); d = ImageDraw.Draw(L)
dtext(d, W / 2, 1250, '200 m² TERRENO  ·  275 m² CONSTRUCCIÓN', cinzel(34, 700), WHITE, tr=3)
LAYERS.append(Layer(L, P(9) + 0.5, s1, fin=0.4, fout=0.3, rise=14, sfx=('swish', 0.4)))

# Tarjeta final: el logo se arma
card, _ = end_card(seg['u']['start'] + 0.6, 'assemble')
LAYERS += card

EVENTS = transition_sfx(SEGS, quiet=[EMO]) + layer_sfx(LAYERS, quiet=[EMO])
SECT = [0, 2.0, seg['h']['start'], seg['q']['start'], seg['s']['start']]

if __name__ == '__main__':
    pv = [float(v) for v in sys.argv[1:]] if len(sys.argv) > 1 else None
    finish('v2_checklist', SEGS, LAYERS, PLACED, EVENTS, TOTAL, SECT, bpm=96, drums=True, music_db=-5, preview=pv)
