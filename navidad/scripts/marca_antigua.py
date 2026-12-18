# Pieza de marca (no navideña) — "¿Buscas tu lugar en Antigua Guatemala?" 12 s, 1080x1920.
from common import *

DUR = 12.0
BG = radial_bg((118, 34, 30), (22, 5, 5), cy=.4, spread=.95, power=1.25)
bokeh = Bokeh(n=14, seed=21, amax=.10)
dust = Snow(n=60, seed=31, col=GOLD_HI, rmin=1.0, rmax=2.6, vmin=-30, vmax=-10, blur=.6, amin=.3)  # polvo dorado que sube
LOGO = logo_img(470)

# ---------- ilustración: Arco de Santa Catalina + Volcán de Agua (trazos) ----------
AX, AY = 540, 560   # origen: centro, línea de suelo en AY+200
def arc_pts(cx, cy, r, a0, a1, n=40):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def smooth(pts, n=12):  # Catmull-Rom
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1]); return out
VOLC = smooth([(-470, 150), (-330, 60), (-190, -70), (-80, -175), (-30, -205), (30, -205), (80, -175), (190, -70), (330, 60), (470, 150)])
PATHS = [  # (puntos, inicio, fin, color, grosor)
    (VOLC, .3, 1.7, GOLD, 5),
    ([(-500, 200), (500, 200)], .5, 1.2, CREAM, 6),                                                    # suelo
    ([(-250, 200), (-250, 10), (250, 10), (250, 200)], .9, 1.8, CREAM, 7),                             # cuerpo
    ([(-80, 200), (-80, 118)] + arc_pts(0, 118, 80, 180, 360) + [(80, 200)], 1.3, 2.2, CREAM, 7),        # arco
    ([(-250, 10), (-90, 10), (-90, -60), (90, -60), (90, 10)], 1.6, 2.3, CREAM, 6),                     # torre
    (arc_pts(0, -60, 70, 180, 360), 1.9, 2.5, CREAM, 6),                                                # cúpula
    ([(0, -130), (0, -165)], 2.3, 2.6, CREAM, 6),                                                       # remate
    (arc_pts(0, -18, 26, -90, 270), 2.1, 2.7, GOLD_HI, 5),                                              # reloj
    ([(0, -18), (0, -34)], 2.5, 2.7, GOLD_HI, 4), ([(0, -18), (12, -14)], 2.5, 2.7, GOLD_HI, 4),
    ([(-200, 60), (-200, 140), (-150, 140), (-150, 60), (-200, 60)], 2.0, 2.5, CREAM, 4),               # ventanas
    ([(150, 60), (150, 140), (200, 140), (200, 60), (150, 60)], 2.1, 2.6, CREAM, 4),
]
def partial(pts, p):
    segs = list(zip(pts[:-1], pts[1:])); lens = [math.dist(a, b) for a, b in segs]; L = sum(lens) * p; out = [pts[0]]
    for (a, b), l in zip(segs, lens):
        if L >= l: out.append(b); L -= l
        else:
            k = L / l if l else 0; out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
    return out

# ---------- textos ----------
T_q1 = text_layer('¿Buscas tu lugar en', mont(50, 400), CREAM, tracking=3)
T_q2 = grad_fill(text_layer('Antigua Guatemala?', script(150), (255, 255, 255), shadow_a=.7))

def icon_house(d, cx, cy, s, col, w):
    d.line([(cx - s, cy - s * .05), (cx, cy - s * .9), (cx + s, cy - s * .05)], fill=col, width=w, joint='curve')
    d.line([(cx - s * .72, cy - s * .3), (cx - s * .72, cy + s * .75), (cx + s * .72, cy + s * .75), (cx + s * .72, cy - s * .3)], fill=col, width=w, joint='curve')
    d.rectangle([cx - s * .2, cy + s * .2, cx + s * .2, cy + s * .75], outline=col, width=w)
def icon_key(d, cx, cy, s, col, w):
    d.ellipse([cx - s * .9, cy - s * .75, cx - s * .1, cy + s * .05], outline=col, width=w)
    d.line([(cx - s * .2, cy - s * .05), (cx + s * .8, cy + s * .75)], fill=col, width=w)
    for t in (.5, .75):
        x, y = cx - s * .2 + s * t, cy - s * .05 + s * .8 * t; d.line([(x, y), (x + s * .22, y - s * .27)], fill=col, width=w)
def icon_tag(d, cx, cy, s, col, w):  # etiqueta de precio (venta)
    d.polygon([(cx - s * .9, cy - s * .55), (cx + s * .35, cy - s * .55), (cx + s * .95, cy), (cx + s * .35, cy + s * .55), (cx - s * .9, cy + s * .55)], outline=col, width=w)
    d.ellipse([cx + s * .2, cy - s * .12, cx + s * .44, cy + s * .12], outline=col, width=w)

def card(kind, label, w=290, h=170):
    S = 3; im = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2 * S, 2 * S, (w - 2) * S, (h - 2) * S], 22 * S, fill=(60, 14, 12, 170), outline=GOLD + (255,), width=3 * S)
    c = CREAM + (255,); cx = w * S / 2; cy = h * S * .38
    {'house': icon_house, 'tag': icon_tag, 'key': icon_key}[kind](d, cx, cy, 34 * S, c, 4 * S)
    f = corm(38 * S, 700); tw = f.getlength(label) + 4 * S * (len(label) - 1); x = cx - tw / 2
    for ch in label: d.text((x, h * S * .86), ch, font=f, fill=c, anchor='ls'); x += f.getlength(ch) + 4 * S
    return im.resize((w, h), Image.LANCZOS)
CARDS = [(205, card('house', 'COMPRA')), (540, card('tag', 'VENTA')), (875, card('key', 'RENTA'))]
T_val = [text_layer(s, corm(50, 600), CREAM) for s in ('Confianza', 'Claridad', 'Acompañamiento')]
T_val2 = text_layer('personalizado en cada paso', cormi(46, 500), CREAM)
DOT = soft_dot(7, GOLD_HI, hard=.6)
_gap = 56; _tot = sum(l.width for l in T_val) + _gap * 2; _x = W / 2 - _tot / 2; xs = []; DOTS = []
for _l in T_val:
    xs.append(_x + _l.width / 2); _x += _l.width + _gap; DOTS.append(_x - _gap / 2)

def pill(txt):
    f = mont(44, 600); tw = f.getlength(txt); w, h = int(tw + 140), 104; S = 3
    im = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], h * S // 2, fill=(255, 255, 255, 255))
    im = grad_fill(im, GOLD_HI, GOLD, GOLD_D); d = ImageDraw.Draw(im)
    d.text((w * S / 2, h * S / 2), txt, font=mont(44 * S, 600), fill=(70, 18, 15, 255), anchor='mm')
    return im.resize((w, h), Image.LANCZOS)
PILL = pill('ESCRÍBENOS HOY')
CONTACT = contact_block(CREAM, 40, 72)
STAR = star4(12)

def frame(n):
    t = n / FPS; im = BG.copy()
    bokeh.draw(im, t); dust.draw(im, t, eo(prog(t, 1, 2.5)))
    paste_c(im, LOGO, W / 2, 175 + 20 * (1 - eo(prog(t, .1, .8))), eo(prog(t, .1, .8)))
    # ilustración
    lay = Image.new('RGBA', (W * 2, H * 2)); d = ImageDraw.Draw(lay)
    for pts, a, b, col, wd in PATHS:
        p = eio(prog(t, a, b))
        if p > 0:
            pp = [((AX + x) * 2, (AY + y) * 2) for x, y in partial(pts, p)]
            if len(pp) > 1: d.line(pp, fill=col + (255,), width=wd * 2, joint='curve')
            for q in (pp[0], pp[-1]): d.ellipse([q[0] - wd, q[1] - wd, q[0] + wd, q[1] + wd], fill=col + (255,))
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    if 2.6 < t < 3.2: paste_c(im, STAR, AX, AY - 18, math.sin(prog(t, 2.6, 3.2) * math.pi), 1.6)
    # pregunta
    p = eo(prog(t, 2.4, 3.1)); paste_c(im, T_q1, W / 2, 870 + 18 * (1 - p), p)
    paste_c(im, shine(wipe(T_q2, eio(prog(t, 2.8, 4.0))), prog(t, 10.2, 11.2)), W / 2, 985, 1)
    # servicios
    for i, (x, c) in enumerate(CARDS):
        p = prog(t, 4.3 + i * .3, 5.0 + i * .3)
        if p > 0: paste_c(im, c, x, 1200 + 70 * (1 - eo(p)), eo(min(1, p * 1.5)), .85 + .15 * back(p, 1.3))
    # valores
    vy = 1375
    for i, (x, tl) in enumerate(zip(xs, T_val)):
        p = eo(prog(t, 6.3 + i * .35, 6.9 + i * .35)); paste_c(im, tl, x, vy + 14 * (1 - p), p)
        if i: paste_c(im, DOT, DOTS[i - 1], vy + 4, p)
    p = eo(prog(t, 7.5, 8.2)); paste_c(im, T_val2, W / 2, vy + 62 + 14 * (1 - p), p)
    # llamado a la acción
    p = prog(t, 8.6, 9.3)
    if p > 0:
        pulse = 1 + .035 * math.sin((t - 9.3) * 5.5) * (t > 9.3)
        paste_c(im, PILL, W / 2, 1600, eo(min(1, p * 1.5)), (.7 + .3 * back(p, 1.6)) * pulse)
        paste_c(im, shine(PILL, prog(t, 9.6, 10.4)) if 9.6 < t < 10.4 else PILL, W / 2, 1600, 0)  # (sin efecto, mantiene caché)
        if 9.6 < t < 10.4: paste_c(im, shine(PILL, prog(t, 9.6, 10.4)), W / 2, 1600, 1, pulse)
    p = eo(prog(t, 9.0, 9.7)); paste_c(im, CONTACT, W / 2, 1770 + 20 * (1 - p), p)
    return fade_in(im, t, .3).convert('RGB')

if __name__ == '__main__': run(frame, DUR)
