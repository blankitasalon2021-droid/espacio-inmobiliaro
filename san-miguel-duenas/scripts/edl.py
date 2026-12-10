# Edit decision list — Casa San Miguel Dueñas, Portal de Las Rosas 2 (Espacio Inmobiliario)
# Each segment: id, src, ss (source in), dur (timeline dur), speed (<1 = slow), xf (dissolve INTO this seg),
# sync=<voice anchor id> -> source in-point is computed so picture stays lip-synced with that voice clip.
FPS = 30
CLOSE = 7.6
SEGS = [
 # 1 — GANCHO: "Hoy te voy a mostrar lo que 285 mil dólares pueden comprar..."
 dict(id='a', src='IMG_2389', ss=None, dur=3.55, sync='a', scene=1),
 dict(id='b', src='IMG_2386', ss=0.25, dur=1.95, speed=0.6, scene=1),
 dict(id='c', src='IMG_2389', ss=None, dur=1.75, sync='a', scene=1),
 # 2 — UBICACIÓN Y MEDIDAS
 dict(id='d', src='IMG_2393', ss=None, dur=2.75, sync='d', xf=0.25, scene=2),
 dict(id='e', src='IMG_2389', ss=0.35, dur=2.55, speed=0.7, scene=2),
 dict(id='f', src='IMG_2364', ss=0.2, dur=4.75, scene=2),
 # 3 — HABITACIONES
 dict(id='g', src='IMG_2396', ss=None, dur=2.55, sync='g', xf=0.25, scene=3),
 dict(id='h', src='IMG_2370', ss=0.2, dur=1.95, scene=3),
 dict(id='i', src='IMG_2396', ss=None, dur=2.2, sync='g', scene=3),
 dict(id='j', src='IMG_2369', ss=0.05, dur=1.7, scene=3),
 # 4 — JARDÍN, CORREDOR Y ÁREA SOCIAL
 dict(id='k', src='IMG_2399', ss=0.1, dur=2.3, scene=4),
 dict(id='l', src='IMG_2398', ss=None, dur=1.95, sync='k', scene=4),
 dict(id='m', src='IMG_2371', ss=6.2, dur=1.9, scene=4),
 dict(id='n', src='SR3', ss=2.6, dur=1.9, scene=4),
 dict(id='o', src='IMG_2376', ss=0.2, dur=2.1, scene=4),
 # 5 — LAVANDERÍA, BAÑO DE VISITAS, SUBIDA
 dict(id='p', src='IMG_2377', ss=1.7, dur=2.0, scene=5),
 dict(id='q', src='IMG_2378', ss=2.9, dur=1.7, scene=5),
 dict(id='r', src='IMG_2402', ss=0.15, dur=2.0, speed=0.75, scene=5),
 # 6 — SEGUNDO NIVEL Y TERRAZA
 dict(id='s', src='IMG_2380', ss=5.7, dur=2.75, scene=6),
 dict(id='t', src='IMG_2406', ss=None, dur=2.0, sync='s', scene=6),
 dict(id='u', src='IMG_2382', ss=0.4, dur=1.65, scene=6),
 dict(id='v', src='IMG_2382', ss=14.2, dur=1.6, scene=6),
 dict(id='w', src='IMG_2386', ss=7.4, dur=2.4, scene=6),
 dict(id='x', src='IMG_2380', ss=8.4, dur=2.2, speed=0.7, scene=6),
 # 7 — CIERRE
 dict(id='y', src='IMG_2409', ss=None, dur=5.45, sync='y', xf=0.3, scene=7),
 dict(id='z', src='IMG_2389', ss=0.4, dur=CLOSE, xf=0.6, scene=8, closing=True, freeze=True),
]

# Voice placements: clip, src_from, src_to, anchor segment id, timeline offset relative to anchor start
VOICE = [
 ('IMG_2389', 2.05, 9.20, 'a', 0.00),
 ('IMG_2393', 1.38, 11.10, 'd', 0.15),
 ('IMG_2396', 2.22, 8.70, 'g', 0.15),
 ('IMG_2398', 1.50, 8.60, 'k', 0.15),
 ('IMG_2406', 2.80, 10.10, 's', 0.20),
 ('IMG_2409', 5.60, 11.00, 'y', 0.05),
]

# Subtitles (source-time ranges within each dialogue clip). Chunks set to None are carried by graphics instead.
SUBS = {
 'IMG_2389': [("Hoy te voy a mostrar", 2.15, 3.32), ("lo que 285 mil dólares", 3.32, 5.08), ("pueden comprar", 5.08, 5.8),
              ("o más o menos", 5.8, 6.86), ("2 millones 200 mil quetzales.", 6.86, 8.55), ("Acompáñame.", 8.6, 9.15)],
 'IMG_2393': [("Hoy me encuentro", 1.45, 2.94), ("en San Miguel Dueñas,", 2.94, 3.95),
              ("precisamente en residencial", 4.05, 5.38), ("Portal de Las Rosas 2.", 5.38, 6.7),
              ("Esta casa tiene", 6.9, 7.62), ("8 metros por 15", 7.62, 8.7), ("y 188 metros cuadrados", 8.7, 10.32),
              ("de construcción.", 10.32, 11.05)],
 'IMG_2396': [("Esta hermosa casa", 2.3, 3.3), ("tiene tres habitaciones", 3.3, 4.6), ("y es perfecta", 4.6, 5.36),
              ("para toda la familia,", 5.36, 6.25), ("ya que una de las habitaciones", 6.25, 7.6),
              ("está en el primer nivel.", 7.6, 8.65)],
 'IMG_2398': [("Contamos también", 1.6, 2.42), ("con un jardín de buen tamaño", 2.42, 3.45),
              ("que lo ameniza", 3.45, 4.1), ("un corredor tipo español", 4.1, 5.15), ("que le da entrada", 5.15, 6.02),
              ("al área social,", 6.02, 6.7), ("donde está la sala,", 6.7, 7.6), ("comedor y la cocina.", 7.6, 8.55)],
 'IMG_2406': [("Y en el segundo nivel", 2.86, 4.1), ("tenemos este hermoso", 4.1, 5.16), ("espacio de terraza,", 5.16, 6.1),
              ("además de las dos habitaciones,", 6.1, 7.5), ("la principal con walk-in closet", 7.6, 9.05),
              ("y baño privado.", 9.05, 10.0)],
 'IMG_2409': [("Si deseas conocer", 5.75, 7.16), ("esta u otra propiedad,", 7.16, 8.22), ("contáctanos.", 8.22, 8.95),
              ("Soy Dani Álvarez", 9.0, 9.8), ("de Espacio Inmobiliario.", 9.8, 10.95)],
}

def timeline():
    """Return dict id -> (start, end) on the output timeline (dissolves overlap)."""
    t = 0.0; out = {}
    for s in SEGS:
        xf = s.get('xf', 0.0)
        st = t - xf
        out[s['id']] = (st, st + s['dur'])
        t = st + s['dur']
    return out, t

def resolve_sync():
    tl, _ = timeline()
    vmap = {v[3]: v for v in VOICE}
    for s in SEGS:
        if s.get('sync'):
            anc = s['sync']; clip, a, b, _, off = vmap[anc]
            s['ss'] = a + (tl[s['id']][0] - (tl[anc][0] + off))
resolve_sync()

if __name__ == '__main__':
    tl, total = timeline()
    vmap = {v[3]: v for v in VOICE}
    for s in SEGS:
        print(s['id'], s['src'], round(s['ss'], 2), [round(x, 2) for x in tl[s['id']]])
    for clip, a, b, anc, off in VOICE:
        st = tl[anc][0] + off; print('VOICE', clip, round(st, 2), '->', round(st + b - a, 2))
    print('TOTAL', round(total, 2))
