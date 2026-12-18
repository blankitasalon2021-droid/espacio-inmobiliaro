# Variante C — "El mejor regalo es un hogar": versión clara, la casa se dibuja y se vuelve regalo. 12 s.
from common import *

DUR = 12.0
PAPEL_C, PAPEL_E = (250, 243, 230), (226, 208, 178)
BG = radial_bg(PAPEL_C, PAPEL_E, cy=.42, spread=1.0, power=1.6, grain=1.2)
VINO_T = (110, 30, 26)
GOLD_A, GOLD_B, GOLD_C = (226, 186, 104), (190, 144, 62), (146, 104, 40)
glitter = Snow(n=90, seed=5, col=(196, 152, 72), rmin=1.2, rmax=3.6, vmin=30, vmax=80, blur=.5, amin=.45)
bokeh = Bokeh(n=14, seed=6, col=(214, 170, 90), amax=.10)

LOGO = logo_img(470, VINO_T)
T_reg = text_layer('EL MEJOR REGALO', mont(42, 500), VINO_T, tracking=9, shadow=False)
T_hog = text_layer('es un hogar', script(178), VINO_T, shadow=False)
T_nav = text_layer('Feliz Navidad', script(168), VINO_T, shadow=False)
def row(*layers, gap=18):
    w = sum(l.width for l in layers) + gap * (len(layers) - 1); h = max(l.height for l in layers)
    im = Image.new('RGBA', (w, h)); x = 0
    for l in layers: im.alpha_composite(l, (x, h - l.height - (0 if l is layers[-1] else 14))); x += l.width + gap
    return im
T_pro = row(text_layer('y un próspero', cormi(66, 500), VINO_T, shadow=False),
            grad_fill(text_layer('2027', corm(130, 700), (0, 0, 0), shadow=False), GOLD_A, GOLD_B, GOLD_C))
T_tag = text_layer('Tu aliado en Antigua Guatemala', script(74), VINO_T, shadow=False)
LINE = Image.new('RGBA', (300, 3), VINO_T + (150,))
CONTACT = contact_block(VINO_T, 40, 72)
STAR = star4(13, (220, 170, 80))

# --- casa en trazos (coordenadas relativas al centro HX, HY) ---
HX, HY, S = 540, 790, 1.0
PATHS = [  # (puntos, inicio, fin)
    ([(-260, -10), (0, -250), (260, -10)], .5, 1.3),                       # techo
    ([(-205, -60), (-205, 230), (205, 230), (205, -60)], 1.0, 2.0),        # paredes
    ([(130, -125), (130, -205), (180, -205), (180, -80)], 1.4, 1.8),       # chimenea
    ([(-45, 230), (-45, 90), (45, 90), (45, 230)], 1.7, 2.2),              # puerta
    ([(-160, 20), (-90, 20), (-90, 90), (-160, 90), (-160, 20)], 1.9, 2.4),  # ventana izq
    ([(90, 20), (160, 20), (160, 90), (90, 90), (90, 20)], 2.0, 2.5),      # ventana der
]
def partial(pts, p):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]; L = sum(lens) * p; out = [pts[0]]
    for (a, b), l in zip(segs, lens):
        if L >= l: out.append(b); L -= l
        else:
            k = L / l if l else 0; out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
    return out

def bow_img():
    s = 4; im = Image.new('RGBA', (240 * s, 170 * s)); d = ImageDraw.Draw(im); c = GOLD_B + (255,); cd = GOLD_C + (255,)
    cx, cy = 120 * s, 70 * s
    d.ellipse([cx - 110 * s, cy - 55 * s, cx - 8 * s, cy + 25 * s], outline=c, width=13 * s)   # lazo izq
    d.ellipse([cx + 8 * s, cy - 55 * s, cx + 110 * s, cy + 25 * s], outline=c, width=13 * s)   # lazo der
    d.polygon([(cx - 10 * s, cy + 10 * s), (cx - 60 * s, cy + 95 * s), (cx - 35 * s, cy + 92 * s), (cx - 2 * s, cy + 18 * s)], fill=c)
    d.polygon([(cx + 10 * s, cy + 10 * s), (cx + 60 * s, cy + 95 * s), (cx + 35 * s, cy + 92 * s), (cx + 2 * s, cy + 18 * s)], fill=c)
    d.ellipse([cx - 22 * s, cy - 20 * s, cx + 22 * s, cy + 22 * s], fill=c, outline=cd, width=3 * s)
    return im.resize((240, 170), Image.LANCZOS)
BOW = bow_img()
TW = [(r.uniform(140, 940), r.uniform(330, 1080), r.uniform(0, 1)) for r in [random.Random(3)] for _ in range(10)]

def frame(n):
    t = n / FPS; im = BG.copy()
    bokeh.draw(im, t)
    glitter.draw(im, t, eo(prog(t, .3, 1.5)))
    paste_c(im, LOGO, W / 2, 190 + 20 * (1 - eo(prog(t, .1, .9))), eo(prog(t, .1, .9)))
    # cinta del regalo (detrás de los trazos de la casa no: encima)
    lay = Image.new('RGBA', (W * 2, H * 2)); d = ImageDraw.Draw(lay)
    X = lambda p: ((HX + p[0] * S) * 2, (HY + p[1] * S) * 2)
    rib = eio(prog(t, 2.5, 3.1))
    if rib > 0:  # cinta vertical y horizontal sobre la fachada
        d.line([X((0, -235)), X((0, -235 + 465 * rib))], fill=GOLD_B + (255,), width=40)
        d.line([X((-205, 150)), X((-205 + 410 * rib, 150))], fill=GOLD_B + (255,), width=40)
    for pts, a, b in PATHS:
        p = eio(prog(t, a, b))
        if p > 0:
            pp = [X(q) for q in partial(pts, p)]
            d.line(pp, fill=VINO_T + (255,), width=22, joint='curve')
            for q in (pp[0], pp[-1]): d.ellipse([q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10], fill=VINO_T + (255,))
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    p = prog(t, 3.0, 3.6)
    if p > 0: paste_c(im, BOW, HX, HY - 265, min(1, p * 3), .3 + .7 * back(p, 2.0))
    # destellos dorados alrededor
    lay = Image.new('RGBA', (W, H))
    for x, y, ph in TW:
        cyc = (t * .5 + ph) % 1
        if cyc < .4 and t > 3.4: paste_c(lay, STAR, x, y, math.sin(cyc / .4 * math.pi) * .9, .7)
    im.alpha_composite(lay)
    # textos
    out1 = eio(prog(t, 5.8, 6.4))
    p = eo(prog(t, 3.3, 4.0)); paste_c(im, T_reg, W / 2, 1165 + 15 * (1 - p), p * (1 - out1))
    paste_c(im, wipe(T_hog, eio(prog(t, 3.7, 4.9))), W / 2, 1290, 1 - out1)
    paste_c(im, wipe(T_nav, eio(prog(t, 6.2, 7.4))), W / 2, 1200, 1)
    p = eo(prog(t, 7.2, 8.0)); paste_c(im, shine(T_pro, prog(t, 8.3, 9.3)), W / 2, 1345 + 15 * (1 - p), p)
    p = eo(prog(t, 4.6, 5.4))
    paste_c(im, LINE, W / 2, 1480, p, max(.01, p))
    paste_c(im, T_tag, W / 2, 1580 + 15 * (1 - p), p)
    paste_c(im, CONTACT, W / 2, 1765 + 15 * (1 - p), p)
    return fade_in(im, t, .4, col=(255, 255, 255)).convert('RGB')

if __name__ == '__main__': run(frame, DUR)
