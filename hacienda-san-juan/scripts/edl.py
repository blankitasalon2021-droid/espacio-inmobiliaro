# Edit decision list shared by the 3 versions — Hacienda San Juan (Espacio Inmobiliario)
import os, glob
FPS = 30
W, H = 1080, 1920
HND = 0.3                      # handle rendered before/after each segment (for transitions)
UP = os.environ.get('HSJ_UPLOADS', '/root/.claude/uploads/ce8949f8-17b5-57b6-918c-6acce9355100')
WORK = os.environ.get('HSJ_WORK', '/tmp/claude-0/-home-user-espacio-inmobiliaro/ce8949f8-17b5-57b6-918c-6acce9355100/scratchpad/hsj/work')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def src_path(name):
    if name == 'extra':
        return glob.glob(f'{UP}/41d06ce4-*.mov')[0]
    return glob.glob(f'{UP}/*IMG_{name}.mov')[0]

# id, src, source-in, timeline duration, speed (>1 faster, <1 slower), dani=on-camera presenter
_S = [
 ('A', '2120', 2.95, 8.4, 1.0, True),   # hook at the façade
 ('B', '2121', 1.0,  2.2, 1.4, True),   # "Acompáñame" — walks in
 ('C', '1798', 0.3,  3.5, 1.0, False),  # condo street + volcano
 ('D', '2126', 5.35, 5.3, 1.0, True),   # colonial + modern
 ('E', '2130', 1.4,  2.7, 1.0, True),   # sala y comedor
 ('F', '2116', 0.2,  2.2, 1.0, False),  # vaulted brick ceiling
 ('G', '1813', 0.8,  1.9, 1.0, False),
 ('H', '2133', 1.2,  2.8, 1.0, True),   # cocina
 ('I', '1807', 0.8,  2.8, 1.0, False),
 ('J', '2156', 0.3,  2.6, 1.0, False),  # muro llorón
 ('K', '2106', 1.5,  2.0, 1.0, False),
 ('L', '1814', 0.5,  3.4, 1.0, False),  # corredor + jardín
 ('M', '2108', 1.0,  1.4, 1.0, False),  # garaje
 ('N', '2109', 3.5,  1.4, 1.0, False),  # lavandería
 ('O', '2113', 2.0,  1.6, 1.0, False),  # baño de visitas
 ('P', '2112', 0.2,  1.6, 1.0, False),  # escalera
 ('Q', '2139', 0.4,  2.0, 1.0, False),  # habitación 2
 ('R', '2140', 1.0,  1.7, 1.0, False),  # habitación 3
 ('S', '2142', 6.0,  1.8, 1.0, False),  # baño compartido
 ('T', '2150', 4.4,  1.6, 1.0, False),  # habitación principal
 ('U', '2152', 0.3,  0.9, 1.0, False),  # clóset
 ('V', '2153', 4.5,  1.0, 1.0, False),  # baño principal
 ('W', '2149', 0.3,  1.8, 1.0, False),  # terraza / volcanes
 ('X', 'extra', 7.4, 4.8, 1.0, True),   # Dani en la terraza — cierre
 ('Y', '2149', 1.0,  4.0, 0.5, False),  # precio (cámara lenta)
 ('Z', '2149', 3.0,  6.0, 0.4, False),  # tarjeta final (desenfocada)
]
SEGS = []
t = 0.0
for sid, src, ss, dur, sp, dani in _S:
    SEGS.append(dict(id=sid, src=src, ss=ss, dur=dur, speed=sp, dani=dani, t0=round(t, 3), t1=round(t + dur, 3)))
    t += dur
TOTAL = round(t, 3)
TL = {s['id']: (s['t0'], s['t1']) for s in SEGS}

# Dani's voice: clip, src_from, src_to, timeline start
VOICE = [
 ('2120', 2.95, 11.95, 0.0),
 ('2126', 1.85, 10.65, 10.6),
 ('2130', 1.50, 8.05, 19.5),
 ('2133', 1.30, 6.60, 26.3),
 ('2138', 1.45, 9.10, 31.9),
 ('2146', 1.20, 6.65, 45.7),
 ('extra', 2.20, 12.05, 51.4),
]

# Corrected subtitles: (clip, text, src_start, src_end) — chunks of a few words
SUBS = [
 ('2120', '¿Quién dijo que necesitas', 3.09, 4.47),
 ('2120', 'tener un terreno enorme', 4.47, 5.43),
 ('2120', 'para tener una casa espectacular?', 5.43, 6.95),
 ('2120', 'Hoy te voy a mostrar', 7.37, 8.09),
 ('2120', 'lo que se puede lograr', 8.09, 9.19),
 ('2120', 'en un terreno de 7 × 18', 9.19, 10.85),
 ('2120', 'Acompáñame', 11.37, 11.9),
 ('2126', 'Estamos en Hacienda San Juan', 1.94, 3.5),
 ('2126', 'a pocos minutos de La Antigua Guatemala', 3.68, 5.25),
 ('2126', 'Esta casa combina', 5.66, 7.0),
 ('2126', 'la arquitectura colonial', 7.0, 7.94),
 ('2126', 'con toques modernos', 7.94, 9.04),
 ('2126', 'que hacen el match perfecto', 9.04, 10.6),
 ('2130', 'Mira el área de sala y comedor', 1.65, 3.7),
 ('2130', 'con su techo abovedado en ladrillo', 4.01, 5.45),
 ('2130', 'que le da muchísimo carácter', 5.63, 6.99),
 ('2130', 'y un toque elegante', 6.99, 8.0),
 ('2133', 'Y la cocina totalmente moderna', 1.39, 3.41),
 ('2133', 'con línea blanca', 3.41, 4.15),
 ('2133', 'y lo mejor es que se vende', 4.15, 5.57),
 ('2133', 'totalmente equipada', 5.57, 6.55),
 ('2138', 'Y mira este patio', 1.52, 2.54),
 ('2138', 'con muro llorón', 2.54, 3.35),
 ('2138', 'que le da un ambiente fresco y agradable', 3.5, 5.15),
 ('2138', 'y además, en la parte de atrás', 5.32, 6.75),
 ('2138', 'un jardín', 6.86, 7.38),
 ('2138', 'que le da mucha iluminación a la casa', 7.38, 9.05),
 ('2146', 'En el segundo nivel encontramos', 1.26, 2.82),
 ('2146', 'dos habitaciones secundarias', 2.82, 4.38),
 ('2146', 'que comparten baño', 4.38, 5.3),
 ('2146', 'y cada una tiene clóset', 5.3, 6.6),
 ('extra', 'Y la habitación principal', 2.29, 3.65),
 ('extra', 'con terraza privada', 3.65, 5.05),
 ('extra', 'y esta espectacular vista', 5.05, 6.31),
 ('extra', 'hacia los volcanes', 6.31, 7.25),
 ('extra', 'Si deseas más información', 7.43, 8.31),
 ('extra', 'y conocer la casa, contáctanos', 8.31, 10.05),
 ('extra', 'Soy Dani Alvarez', 10.27, 11.05),
 ('extra', 'de Espacio Inmobiliario', 11.13, 11.95),
]
_vstart = {c: (a, t0) for c, a, b, t0 in VOICE}
def sub_times():
    """Subtitle chunks in timeline seconds."""
    out = []
    for c, txt, s0, s1 in SUBS:
        a, t0 = _vstart[c]
        out.append((txt, t0 + s0 - a, t0 + s1 - a))
    return out

# Safe area (keeps text clear of the Instagram/TikTok UI)
SAFE_T, SAFE_B, SAFE_L, SAFE_R = 250, 1540, 70, 940
CX = (SAFE_L + SAFE_R) / 2 + 20   # optical centre of the safe area

if __name__ == '__main__':
    for s in SEGS: print(s['id'], s['src'], s['t0'], s['t1'])
    print('TOTAL', TOTAL)
    for x in sub_times(): print(f'{x[1]:6.2f}-{x[2]:6.2f} {x[0]}')
