# Edit decision list — Antigua Gardens (Espacio Inmobiliario) · Reel v1
# Segment keys: id, src, ss (source in, s), dur (timeline s), speed (<1 slow-mo), xf (dissolve INTO seg),
# push (digital push-in amount over the shot, e.g. 0.06), crop (static reframe "w:h:x:y" in source px),
# closing (blurred plate for price card), freeze.
FPS = 30
SEGS = [
 # 1 · GANCHO — terraza con volcán (voz)
 dict(id='a', src='IMG_2541', ss=0.30, dur=3.55, push=0.04),
 # 2 · Vista / título
 dict(id='b', src='IMG_2486', ss=0.20, dur=2.5, speed=0.8),
 # 3 · Fachada
 dict(id='c', src='IMG_2503', ss=0.5, dur=2.3, push=0.07),
 # 4 · "Pasa, te la enseño" (voz)
 dict(id='d', src='IMG_2504', ss=0.10, dur=4.9),
 # 5 · Sala — recorrido y "sala y comedor…" (voz, reencuadre para ocultar pies)
 dict(id='e', src='IMG_2504', ss=7.6, dur=2.6, xf=0.3),
 dict(id='f', src='IMG_2510', ss=0.20, dur=4.0, crop='744:1323:168:60', push=0.03),
 # 6 · Cocina, detalle madera
 dict(id='g', src='IMG_2499', ss=1.2, dur=2.5),
 dict(id='h', src='IMG_2498', ss=0.2, dur=2.1, speed=0.75, xf=0.3),
 # 7 · Segundo nivel, habitaciones, walk-in, baño
 dict(id='i', src='IMG_2497', ss=0.3, dur=2.5),
 dict(id='j', src='IMG_2492', ss=0.0, dur=2.3),
 dict(id='k', src='IMG_2495', ss=3.6, dur=2.2),
 dict(id='l', src='IMG_2493', ss=3.2, dur=2.1),
 # 8 · "Y lo mejor está aquí arriba…" (voz)
 dict(id='m', src='IMG_2536', ss=0.55, dur=2.6),
 # 9 · "Vistas panorámicas a los volcanes" (voz en off de IMG_2539)
 dict(id='n', src='IMG_2537', ss=0.0, dur=3.7, speed=0.8, xf=0.35),
 # 10 · Cierre: precio + contacto sobre la vista desenfocada
 dict(id='p', src='IMG_2537', ss=0.0, dur=7.5, xf=0.8, closing=True, freeze=True),
]

# Voice placements: (clip, src_from, src_to, anchor segment, offset from anchor start)
VOICE = [
 ('IMG_2541', 0.40, 3.82, 'a', 0.10),
 ('IMG_2504', 0.20, 1.80, 'd', 0.10),
 ('IMG_2510', 0.28, 4.10, 'f', 0.08),
 ('IMG_2536', 0.68, 2.85, 'm', 0.13),
 ('IMG_2539', 0.60, 3.25, 'n', 0.25),
]

# On-screen captions for the voice (source-time ranges within each voice clip)
SUBS = {
 'IMG_2541': [("¿Te imaginas tomarte el café", 0.45, 2.0), ("todas las mañanas con esta vista?", 2.0, 3.8)],
 'IMG_2504': [("Pasa, te la enseño.", 0.25, 1.8)],
 'IMG_2510': [("Sala y comedor", 0.35, 1.75), ("en un ambiente cálido y acogedor", 1.75, 4.05)],
 'IMG_2536': [("Y lo mejor está aquí arriba…", 0.75, 2.85)],
 'IMG_2539': [("Vistas panorámicas a los volcanes", 0.70, 3.2)],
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
