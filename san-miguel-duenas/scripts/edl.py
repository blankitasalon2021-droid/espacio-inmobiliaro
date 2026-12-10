# Edit decision lists — Casa San Miguel Dueñas, Portal de Las Rosas 2 (Espacio Inmobiliario)
# Three edit ideas share Dani's narration; IDEA (env var, 1-5; 4 combines 1-3; 5 = final cut chosen from 4) picks the pacing.
# Segment keys: id, src, ss (source in), dur (timeline dur), speed (<1 slow), xf (transition INTO this seg),
# tr (xfade transition name, default fade), sync=<voice anchor id> (lip-sync), punch (zoom-in start, s), freeze.
import os
FPS = 30
IDEA = int(os.environ.get('IDEA', '1'))

# Voice clips: clip -> (src_from, src_to)
VOICE_SRC = {
 'IMG_2389': (2.05, 9.20), 'IMG_2393': (1.38, 11.10), 'IMG_2396': (2.22, 8.70),
 'IMG_2398': (1.50, 8.60), 'IMG_2406': (2.80, 10.10), 'IMG_2409': (5.60, 11.00),
}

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
              ("al área social,", 6.02, 6.7), ("donde está la sala,", 6.7, 7.6), ("comedor y", 7.6, 8.12), ("la cocina.", 8.12, 8.9)],
 'IMG_2406': [("Y en el segundo nivel", 2.86, 4.1), ("tenemos este hermoso", 4.1, 5.16), ("espacio de terraza,", 5.16, 6.1),
              ("además de las dos habitaciones,", 6.1, 7.5), ("la principal con walk-in closet", 7.6, 9.05),
              ("y baño privado.", 9.05, 10.0)],
 'IMG_2409': [("Si deseas conocer", 5.75, 7.16), ("esta u otra propiedad,", 7.16, 8.22), ("contáctanos.", 8.22, 8.95),
              ("Soy Dani Álvarez", 9.0, 9.8), ("de Espacio Inmobiliario.", 9.8, 10.95)],
}

S = dict  # shorthand

def base():
    """Version-1 cut (65.8 s): every idea starts from here."""
    segs = [
     S(id='a', src='IMG_2389', dur=7.25, sync='a'),          # Dani's whole intro in one take (no cut-aways)
     S(id='d', src='IMG_2393', dur=2.75, sync='d', xf=0.25),
     S(id='e', src='IMG_2393', dur=2.55, sync='d'),          # stays on Dani's original take
     S(id='f', src='IMG_2364', ss=0.2, dur=4.75),
     # bedroom from "Esta hermosa casa…", then Dani walking out of the room
     S(id='g', src='IMG_2370', ss=0.2, dur=3.23, xf=0.25),
     S(id='i', src='IMG_2396', dur=3.47, sync='g'),
     S(id='j', src='IMG_2369', ss=0.05, dur=1.7),
     S(id='k', src='IMG_2399', ss=0.1, dur=2.3),
     S(id='l', src='IMG_2398', dur=1.95, sync='k'),
     S(id='m', src='IMG_2371', ss=6.2, dur=1.9),
     S(id='n', src='SR3', ss=2.6, dur=1.9),
     S(id='o', src='IMG_2376', ss=0.2, dur=2.1),
     S(id='p', src='IMG_2377', ss=1.7, dur=2.0),
     S(id='q', src='IMG_2378', ss=2.9, dur=1.7),
     S(id='r', src='IMG_2402', ss=0.15, dur=2.0, speed=0.75),
     S(id='s', src='IMG_2380', ss=5.7, dur=2.75),
     S(id='t', src='IMG_2406', dur=2.0, sync='s'),
     S(id='u', src='IMG_2382', ss=0.4, dur=1.65),
     S(id='v', src='IMG_2382', ss=14.2, dur=1.6),
     S(id='w', src='IMG_2386', ss=7.4, dur=2.4),
     S(id='x', src='IMG_2380', ss=8.4, dur=2.2, speed=0.7),
     S(id='y', src='IMG_2409', dur=5.45, sync='y', xf=0.3),
     # closing card plate: last frame of the property, softly blurred (no solid dark layer)
     S(id='z', src='IMG_2409', ss=11.0, dur=7.6, xf=0.6, closing=True, freeze=True),
    ]
    # voice anchors: clip, anchor segment, offset from anchor start
    voice = [('IMG_2389', 'a', 0.00), ('IMG_2393', 'd', 0.15), ('IMG_2396', 'g', 0.15),
             ('IMG_2398', 'k', 0.15), ('IMG_2406', 's', 0.20), ('IMG_2409', 'y', 0.05)]
    return segs, voice

def patch(segs, sid, **kw):
    for s in segs:
        if s['id'] == sid: s.update(kw); return
    raise KeyError(sid)

def insert_after(segs, sid, new):
    i = [s['id'] for s in segs].index(sid); segs.insert(i + 1, new)

def build(idea):
    segs, voice = base()
    if idea == 1:
        # Faster, labelled tour: tighter gaps, extra cut-aways, whip transitions between scenes.
        patch(segs, 'd', xf=0.22, tr='slideleft')
        patch(segs, 'f', dur=2.45)
        insert_after(segs, 'f', S(id='f2', src='SR2', ss=0.9, dur=2.3))
        patch(segs, 'g', xf=0.22, tr='slideleft')
        patch(segs, 'j', dur=1.25)
        patch(segs, 'o', dur=1.6)
        patch(segs, 'p', dur=1.6, xf=0.22, tr='slideleft')
        patch(segs, 'q', dur=1.15)
        patch(segs, 'r', dur=1.6)
        patch(segs, 'w', dur=2.0)
        patch(segs, 'x', dur=1.7)
        patch(segs, 'y', xf=0.25)
        patch(segs, 'z', dur=7.2)
    elif idea in (2, 4, 5, 6):
        # "Pero espera…" beats: longer B-roll pauses carry the on-screen teasers; punch-ins on Dani.
        patch(segs, 'a', punch=1.55)
        patch(segs, 'i', punch=2.3)
        patch(segs, 'j', dur=2.0, tr='fadewhite', xf=0.2)
        patch(segs, 'q', dur=1.9)
        patch(segs, 'r', dur=2.1)
        patch(segs, 's', tr='fadewhite', xf=0.2)
        patch(segs, 'x', dur=2.5)
        patch(segs, 'y', tr='fadewhite', xf=0.25)
    elif idea == 3:
        # Editorial: softer dissolves between scenes, slightly longer holds.
        for sid, x in [('d', 0.45), ('g', 0.45), ('k', 0.4), ('p', 0.4), ('s', 0.4), ('w', 0.5), ('y', 0.5)]:
            patch(segs, sid, xf=x)
        patch(segs, 'k', dur=2.7)
        patch(segs, 'w', dur=2.9)
        patch(segs, 'z', dur=7.8, xf=0.8)
        voice = [(c, a, o + {'d': 0.25, 'g': 0.35}.get(a, 0.0)) for c, a, o in voice]
    if idea in (5, 6):
        # Final cut (chosen: combination video) — drop the repeated stairs shot (feet climbing), keep the reveal.
        segs[:] = [x for x in segs if x['id'] != 'r']
        patch(segs, 'q', dur=2.1)
    if idea == 6:
        # Dani stays on camera until he finishes "…188 metros cuadrados de construcción" (no B-roll cut-away).
        segs[:] = [x for x in segs if x['id'] != 'f']
        patch(segs, 'e', dur=2.55 + 4.75)
        # Kitchen shot lands on the word "cocina": sala shot starts on "sala", kitchen at ~32.1 s; later cuts unchanged.
        patch(segs, 'm', dur=1.55)
        patch(segs, 'n', dur=1.0)
        patch(segs, 'o', dur=3.35)
    vfull = []
    for clip, anc, off in voice:
        a, b = VOICE_SRC[clip]; vfull.append((clip, a, b, anc, off))
    return segs, vfull

def timeline(segs=None):
    segs = segs or SEGS
    t = 0.0; out = {}
    for s in segs:
        st = t - s.get('xf', 0.0)
        out[s['id']] = (st, st + s['dur']); t = st + s['dur']
    return out, t

def resolve_sync(segs, voice):
    tl, _ = timeline(segs)
    vmap = {v[3]: v for v in voice}
    for s in segs:
        if s.get('sync'):
            clip, a, b, _, off = vmap[s['sync']]
            s['ss'] = a + (tl[s['id']][0] - (tl[s['sync']][0] + off))

SEGS, VOICE = build(IDEA)
resolve_sync(SEGS, VOICE)

if __name__ == '__main__':
    tl, total = timeline()
    for s in SEGS:
        print(s['id'], s['src'], round(s['ss'], 2), [round(x, 2) for x in tl[s['id']]], s.get('tr', ''))
    for clip, a, b, anc, off in VOICE:
        st = tl[anc][0] + off; print('VOICE', clip, round(st, 2), '->', round(st + b - a, 2))
    print('IDEA', IDEA, 'TOTAL', round(total, 2))
