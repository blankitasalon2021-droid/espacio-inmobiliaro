# Edit decision list — Antigua Gardens (Espacio Inmobiliario) · Reel v2
# Segment keys: id, src, ss (source in, s), dur (timeline s), speed (<1 slow-mo), xf (dissolve INTO seg),
# push (digital push-in amount over the shot, e.g. 0.06), crop (static reframe "w:h:x:y" in source px),
# closing (blurred plate for price card), freeze.
FPS = 30
SEGS = [
 # 1 · GANCHO — terraza con volcán (voz)
 dict(id='a', src='IMG_2541', ss=0.30, dur=3.55, push=0.04),
 # 2 · Vista / título
 dict(id='b', src='IMG_2486', ss=0.20, dur=2.5, speed=0.8),
 # 3 · Fachada completa (dos niveles + garaje) y puerta
 dict(id='c', src='IMG_2545', ss=1.0, dur=2.6, push=0.07),
 # 4 · "Pasa, te la enseño" (voz)
 dict(id='e', src='IMG_2504', ss=0.10, dur=4.9),
 # 5 · Sala y comedor (voz, reencuadre para ocultar pies)
 dict(id='g', src='IMG_2510', ss=0.20, dur=4.3, crop='744:1323:168:60', push=0.03, xf=0.25),
 # 6 · Detalle madera
 dict(id='i', src='IMG_2498', ss=0.2, dur=2.1, speed=0.75, xf=0.3),
 # 7 · Cocina (voz)
 dict(id='h', src='IMG_2512', ss=0.85, dur=3.25),
 # 8 · Sala familiar + baño de visitas (voz)
 dict(id='j', src='IMG_2516', ss=0.30, dur=2.75),
 dict(id='k', src='IMG_2518', ss=0.3, dur=1.35),
 # 9 · "Ahora arriba" (voz)
 dict(id='l', src='IMG_2517', ss=0.0, dur=2.6),
 # 10 · Habitaciones (voz) + su baño
 dict(id='n', src='IMG_2521', ss=1.70, dur=3.4),
 dict(id='o', src='IMG_2521', ss=7.3, dur=1.9),
 # 11 · Máster + walk-in (voz) y revelación del clóset
 dict(id='p', src='IMG_2528', ss=0.45, dur=3.15),
 dict(id='q', src='IMG_2495', ss=3.6, dur=1.7),
 # 12 · Terraza española (voz)
 dict(id='r', src='IMG_2534', ss=0.45, dur=3.75),
 # 13 · "Y lo mejor está aquí arriba…" (voz)
 dict(id='s', src='IMG_2536', ss=0.55, dur=2.6),
 # 14 · "Vistas panorámicas a los volcanes" (voz en off de IMG_2539)
 dict(id='t', src='IMG_2537', ss=0.0, dur=3.7, speed=0.8, xf=0.35),
 # 15 · Cierre (voz desde el balcón) + fachada de noche + tarjeta de precio/contacto
 dict(id='u', src='IMG_2546', ss=0.0, dur=3.0, push=0.06, xf=0.4),
 dict(id='v', src='IMG_2608', ss=5.0, dur=2.5, xf=0.3, night=True),
 dict(id='w', src='IMG_2537', ss=0.0, dur=7.6, xf=0.6, closing=True, freeze=True),
]

# Voice placements: (clip, src_from, src_to, anchor segment, offset from anchor start)
VOICE = [
 ('IMG_2541', 0.40, 3.82, 'a', 0.10),
 ('IMG_2504', 0.20, 1.80, 'e', 0.10),
 ('IMG_2510', 0.28, 4.10, 'g', 0.08),
 ('IMG_2512', 1.00, 3.98, 'h', 0.15),
 ('IMG_2516', 0.38, 3.78, 'j', 0.08),
 ('IMG_2517', 0.00, 1.25, 'l', 0.10),
 ('IMG_2521', 1.85, 5.05, 'n', 0.15),
 ('IMG_2528', 0.55, 3.55, 'p', 0.10),
 ('IMG_2534', 0.55, 4.15, 'r', 0.10),
 ('IMG_2536', 0.68, 2.85, 's', 0.13),
 ('IMG_2539', 0.60, 3.25, 't', 0.25),
 ('IMG_2546', 0.22, 10.80, 'u', 0.10),
]

# On-screen captions for the voice (source-time ranges within each voice clip)
SUBS = {
 'IMG_2541': [("¿Te imaginas tomarte el café", 0.45, 2.0), ("todas las mañanas con esta vista?", 2.0, 3.8)],
 'IMG_2504': [("Pasa, te la enseño.", 0.25, 1.8)],
 'IMG_2510': [("Sala y comedor", 0.35, 1.75), ("en un ambiente cálido y acogedor", 1.75, 4.05)],
 'IMG_2512': [("La cocina ya viene equipada.", 1.1, 3.95)],
 'IMG_2516': [("Además, tiene sala familiar", 0.45, 2.3), ("y baño de visitas.", 2.3, 3.75)],
 'IMG_2517': [("¡Ahora arriba!", 0.05, 1.25)],
 'IMG_2521': [("Cuatro habitaciones,", 1.9, 3.42), ("todas con su baño privado.", 3.42, 5.0)],
 'IMG_2528': [("Y además, dos son máster", 0.6, 1.95), ("con walk-in closet.", 1.95, 3.5)],
 'IMG_2534': [("Balcones y terraza española", 0.6, 2.99), ("para las tardes.", 2.99, 4.1)],
 'IMG_2536': [("Y lo mejor está aquí arriba…", 0.75, 2.85)],
 'IMG_2539': [("Vistas panorámicas a los volcanes.", 0.70, 3.2)],
 'IMG_2546': [("200 m² de terreno,", 0.3, 2.6), ("275 de construcción…", 2.86, 5.15)],
}


def timeline():
    t = 0.0; out = {}
    for s in SEGS:
        st = t - s.get('xf', 0.0)
        out[s['id']] = (st, st + s['dur'])
        t = st + s['dur']
    return out, t


if __name__ == '__main__':
    tl, total = timeline()
    for s in SEGS:
        print(s['id'], s['src'], s['ss'], [round(v, 2) for v in tl[s['id']]])
    print('TOTAL', round(total, 2))
