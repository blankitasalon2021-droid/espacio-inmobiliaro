# Variante A — "La luz de tu hogar": el farol de la marca se enciende. 12 s.
from common import *

DUR = 12.0
BG = radial_bg((70, 16, 14), (8, 2, 2), cy=.33, spread=.9, power=1.1)
bokeh = Bokeh(n=16, seed=4, amax=.12)
glitter = Snow(n=110, seed=8, col=GOLD_HI, rmin=1.0, rmax=3.2, vmin=25, vmax=70, blur=.6, amin=.25)

# farol grande (t2) — vidrio en (0.735, 0.72) de la imagen recortada
LW = 640
lant = Image.open(BR + 'logo/t2.png').convert('RGBA'); lant = lant.crop(lant.getbbox())
lant = lant.resize((LW, int(lant.height * LW / lant.width)), Image.LANCZOS)
LX, LY = W / 2 - 70, 560                      # centro de la imagen
GX, GY = LX + (0.735 - .5) * LW, LY + (0.72 - .5) * lant.height  # centro del vidrio
lant_cream = tint(lant, CREAM); lant_gold = grad_fill(lant, GOLD_HI, GOLD, GOLD_D)
GLOW_L = soft_dot(330, (255, 190, 90), hard=0.0); GLOW_M = soft_dot(150, (255, 214, 140), hard=0.0)
GLOW_S = soft_dot(60, (255, 244, 214), hard=0.15)
# interior del farol iluminado (trapecio cálido)
inner = Image.new('RGBA', (220, 240)); d = ImageDraw.Draw(inner)
d.polygon([(30, 20), (190, 20), (160, 200), (60, 200)], fill=(255, 220, 150, 255))
inner = inner.filter(ImageFilter.GaussianBlur(14))

r = random.Random(2)
EMBERS = [dict(x=r.uniform(-90, 90), v=r.uniform(40, 110), ph=r.uniform(0, 1), sw=r.uniform(15, 60), s=r.uniform(.4, 1)) for _ in range(40)]
STAR = star4(12)

T_fel = grad_fill(text_layer('Felices Fiestas', script(176), (255, 255, 255), shadow_a=.7))
T_l1 = text_layer('Que la luz de esta Navidad', corm(54, 500), CREAM)
T_l2 = text_layer('ilumine cada rincón de tu hogar', corm(54, 500), CREAM)
T_fan = grad_fill(text_layer('Feliz Año Nuevo', script(124), (255, 255, 255), shadow_a=.7))
T_2027 = grad_fill(text_layer('2027', corm(250, 600), (255, 255, 255), shadow_a=.7))
T_m1 = text_layer('y que el nuevo año abra las puertas', corm(50, 500), CREAM)
T_m2 = text_layer('de tu nuevo hogar', corm(50, 500), CREAM)
T_sep = Image.new('RGBA', (360, 3), GOLD + (200,))
LOGO = logo_img(380)
CONTACT = contact_block(CREAM, 38, 68)

def frame(n):
    t = n / FPS; im = BG.copy()
    on = eio(prog(t, 1.4, 2.2))                               # encendido
    flick = .92 + .05 * math.sin(t * 11) + .03 * math.sin(t * 23.7)
    bokeh.draw(im, t, eo(prog(t, 1.6, 3)))
    # resplandor
    lay = Image.new('RGBA', (W, H))
    paste_c(lay, GLOW_L, GX, GY, .6 * on * flick)
    paste_c(lay, GLOW_M, GX, GY, .7 * on * flick)
    paste_c(lay, inner, GX, GY - 5, .9 * on * flick)
    paste_c(lay, GLOW_S, GX, GY, .8 * on * flick)
    im.alpha_composite(lay)
    # farol: aparece en crema y se vuelve dorado al encender
    a = eo(prog(t, .2, 1.3)); y = LY + 30 * (1 - a)
    paste_c(im, lant_cream, LX, y, a * (1 - on))
    paste_c(im, lant_gold, LX, y, a * on)
    if 1.4 < t < 1.75:  # chispazo de encendido
        paste_c(im, STAR, GX, GY, math.sin(prog(t, 1.4, 1.75) * math.pi), 2.2)
    # brasas doradas que suben del farol
    lay = Image.new('RGBA', (W, H))
    for e in EMBERS:
        q = ((t - 1.8) * .22 + e['ph']) % 1.0
        if t < 1.8: break
        px = GX + e['x'] + e['sw'] * math.sin(q * 6 + e['ph'] * 9); py = GY - 40 - q * e['v'] * 5.5
        paste_c(lay, SPARK, px, py, math.sin(q * math.pi) * .8 * e['s'], .5 + .5 * e['s'])
    im.alpha_composite(lay)
    glitter.draw(im, t, eo(prog(t, 1.8, 3)))

    # fase 1
    out1 = eio(prog(t, 5.8, 6.4))
    paste_c(im, shine(wipe(T_fel, eio(prog(t, 2.2, 3.5))), prog(t, 3.8, 4.8)), W / 2, 1080, 1 - out1)
    p = eo(prog(t, 3.3, 4.1))
    paste_c(im, T_l1, W / 2, 1225 + 16 * (1 - p), p * (1 - out1))
    paste_c(im, T_l2, W / 2, 1285 + 16 * (1 - p), p * (1 - out1))
    # fase 2
    p = prog(t, 6.2, 7.2)
    if p > 0:
        paste_c(im, shine(T_2027, prog(t, 7.4, 8.5)), W / 2, 1150 + 40 * (1 - eo(p)), eo(p), .9 + .1 * eo(p))
    paste_c(im, wipe(T_fan, eio(prog(t, 6.0, 7.0))), W / 2, 985, 1)
    p = eo(prog(t, 7.2, 8.0))
    paste_c(im, T_m1, W / 2, 1300 + 16 * (1 - p), p)
    paste_c(im, T_m2, W / 2, 1358 + 16 * (1 - p), p)
    # pie: separador, logo y contacto
    p = eo(prog(t, 3.8, 4.6))
    paste_c(im, T_sep, W / 2, 1460, p, max(.01, p))
    paste_c(im, LOGO, W / 2, 1590 + 20 * (1 - p), p)
    paste_c(im, CONTACT, W / 2, 1790 + 20 * (1 - p), p)
    return fade_in(im, t, .5).convert('RGB')

if __name__ == '__main__': run(frame, DUR)
