# Variante B — "Cuenta regresiva 2027": 3-2-1, fuegos artificiales, confeti. 12 s.
from common import *

DUR = 12.0
BG = radial_bg((112, 30, 26), (20, 4, 4), cy=.42, spread=.95, power=1.2)
bokeh = Bokeh(n=18, seed=9, amax=.13)
LOGO = logo_img(440)
CX, CY, RR = W / 2, 930, 260
NUMS = {k: grad_fill(text_layer(str(k), corm(400, 600), (255, 255, 255), shadow_a=.7)) for k in (3, 2, 1)}
T_fan = grad_fill(text_layer('Feliz Año Nuevo', script(150), (255, 255, 255), shadow_a=.7))
T_2027 = grad_fill(text_layer('2027', corm(380, 600), (255, 255, 255), shadow_a=.75))
T_lema = text_layer('NUEVO AÑO, NUEVO HOGAR', mont(44, 500), CREAM, tracking=8)
CONTACT = contact_block(CREAM, 40, 72)
STAR = star4(16)
FLASH = soft_dot(900, (255, 236, 190), hard=0.0)

# fuegos: (t, x, y, escala, color)
FW_COL = [GOLD_HI, CREAM, (255, 170, 150), GOLD_HI, (255, 255, 255)]
FIRE = []
r = random.Random(4)
for i, (t0, x, y, s) in enumerate([(3.6, 540, 930, 1.25), (3.9, 230, 420, .8), (4.1, 860, 470, .85), (4.9, 180, 1150, .7),
                                    (5.3, 900, 1200, .7), (6.2, 300, 300, .7), (6.8, 820, 330, .75), (7.7, 540, 250, .7),
                                    (8.6, 170, 600, .65), (9.2, 910, 640, .65), (10.1, 400, 330, .7), (10.8, 760, 260, .7)]):
    col = FW_COL[i % len(FW_COL)]
    FIRE.append((t0, x, y, s, burst_parts(100 + i, 60), soft_dot(6, col, hard=.2)))

CONF_COL = [GOLD_HI, GOLD, CREAM, (200, 70, 62), (255, 255, 255)]
CONF = [dict(x=r.uniform(-50, W + 50), y0=r.uniform(-1400, -20), v=r.uniform(220, 420), w=r.uniform(10, 18), h=r.uniform(18, 30),
             rot=r.uniform(0, 6.28), vr=r.uniform(-4, 4), fl=r.uniform(3, 9), sw=r.uniform(20, 60), c=r.choice(CONF_COL)) for _ in range(115)]

def icon_house(d, cx, cy, s, col, w):
    d.line([(cx - s, cy - s * .05), (cx, cy - s * .9), (cx + s, cy - s * .05)], fill=col, width=w, joint='curve')
    d.line([(cx - s * .72, cy - s * .3), (cx - s * .72, cy + s * .75), (cx + s * .72, cy + s * .75), (cx + s * .72, cy - s * .3)], fill=col, width=w, joint='curve')
    d.rectangle([cx - s * .2, cy + s * .2, cx + s * .2, cy + s * .75], outline=col, width=w)
def icon_key(d, cx, cy, s, col, w):
    d.ellipse([cx - s * .9, cy - s * .75, cx - s * .1, cy + s * .05], outline=col, width=w)
    d.line([(cx - s * .2, cy - s * .05), (cx + s * .8, cy + s * .75)], fill=col, width=w)
    for t in (.5, .75):
        x, y = cx - s * .2 + s * t, cy - s * .05 + s * .8 * t; d.line([(x, y), (x + s * .22, y - s * .27)], fill=col, width=w)

def service_icon(kind, label, R=135):
    S = 3; s = int(R * 2 + 20) * S; im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); c = CREAM + (255,)
    cx, cy = s / 2, s / 2 - R * .2 * S
    if kind == 'house': icon_house(d, cx, cy, 36 * S, c, 4 * S)
    elif kind == 'key': icon_key(d, cx, cy, 40 * S, c, 4 * S)
    else:
        L = logo_img(78 * S, CREAM, which=2); L = L.crop(L.getbbox())
        L = L.crop((int(L.width * .52), 0, L.width, L.height)); L = L.resize((int(L.width * .8), int(L.height * .8)), Image.LANCZOS)
        im.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
    f = corm(34 * S, 700); tw = f.getlength(label) + 3 * S * (len(label) - 1); x = cx - tw / 2
    for ch in label: d.text((x, s / 2 + R * .55 * S), ch, font=f, fill=c, anchor='ls'); x += f.getlength(ch) + 3 * S
    return im.resize((s // S, s // S), Image.LANCZOS)
SERV = [(290, 'house', 'COMPRA'), (540, 'lantern', 'VENTA'), (790, 'key', 'RENTA')]
SERV = [(x, service_icon(k, l)) for x, k, l in SERV]
SR_Y, SR_R = 1460, 135

def ring(d, cx, cy, r, p, col, width):
    if p <= 0: return
    if p >= 1: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=width); return
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * p, fill=col, width=width)

def frame(n):
    t = n / FPS; im = BG.copy()
    bokeh.draw(im, t)
    paste_c(im, LOGO, W / 2, 190, eo(prog(t, .1, .7)))
    # cuenta regresiva
    lay = Image.new('RGBA', (W * 2, H * 2)); dd = ImageDraw.Draw(lay)
    for i, k in enumerate((3, 2, 1)):
        t0 = .6 + i; q = t - t0
        if 0 <= q < 1.0:
            a = eo(min(1, q / .15)) * (1 - eio(prog(q, .8, 1.0)))
            paste_c(im, NUMS[k], CX, CY - 10, a, 1.25 - .25 * eo(min(1, q / .5)))
            ring(dd, CX * 2, CY * 2, RR * 2, eio(min(1, q / .95)), GOLD + (int(230 * a),), 8)
            ring(dd, CX * 2, CY * 2, (RR + 22) * 2, 1, CREAM + (int(60 * a),), 3)
            for sx in (-1, 1):  # círculos laterales como en el video de marca
                ring(dd, (CX + sx * 330) * 2, (CY + 90) * 2, 190 * 2, eio(min(1, q / .95)), CREAM + (int(80 * a),), 4)
    if t < 3.7: im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    # fuegos
    lay = Image.new('RGBA', (W, H))
    for t0, x, y, s, parts, spk in FIRE: draw_burst(lay, t - t0, x, y, s, parts, spark=spk, star=STAR)
    im.alpha_composite(lay)
    # destello
    if 3.55 < t < 4.3: paste_c(im, FLASH, CX, CY, (1 - prog(t, 3.6, 4.3)) * .6 if t > 3.6 else prog(t, 3.55, 3.6) * .6)
    # textos finales
    p = prog(t, 3.65, 4.4)
    if p > 0: paste_c(im, shine(T_2027, prog(t, 5.0, 6.0)), CX, 960, eo(min(1, p * 2)), .6 + .4 * back(p, 1.5))
    paste_c(im, wipe(T_fan, eio(prog(t, 4.2, 5.3))), CX, 730, 1)
    p = eo(prog(t, 5.4, 6.2)); paste_c(im, T_lema, CX, 1205 + 20 * (1 - p), p)
    # servicios (círculos entrelazados)
    lay = Image.new('RGBA', (W * 2, H * 2)); dd = ImageDraw.Draw(lay)
    for i, (x, ic) in enumerate(SERV):
        p = prog(t, 6.3 + i * .25, 7.3 + i * .25)
        ring(dd, x * 2, SR_Y * 2, SR_R * 2, eio(p), CREAM + (230,), 5)
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    for i, (x, ic) in enumerate(SERV):
        p = eo(prog(t, 6.8 + i * .25, 7.5 + i * .25)); paste_c(im, ic, x, SR_Y + 12 * (1 - p), p, 1.0)
    p = eo(prog(t, 7.6, 8.4)); paste_c(im, CONTACT, CX, 1790 + 30 * (1 - p), p)
    # confeti
    if t > 3.6:
        lay = Image.new('RGBA', (W, H)); dd = ImageDraw.Draw(lay); q = t - 3.6
        for c in CONF:
            y = c['y0'] + c['v'] * q
            if y > H + 40: y = (y + 40) % (H + 1500) - 1500 + 40 if t > 7 else y
            if y < -40 or y > H + 40: continue
            x = c['x'] + c['sw'] * math.sin(q * 1.5 + c['rot']); ang = c['rot'] + c['vr'] * q
            fw = c['w'] * abs(math.cos(q * c['fl'])) + 2; hh = c['h'] / 2; ww = fw / 2
            pts = [(x + math.cos(ang) * px - math.sin(ang) * py, y + math.sin(ang) * px + math.cos(ang) * py) for px, py in ((-ww, -hh), (ww, -hh), (ww, hh), (-ww, hh))]
            dd.polygon(pts, fill=c['c'] + (200,))
        im.alpha_composite(lay)
    return fade_in(im, t, .3).convert('RGB')

if __name__ == '__main__': run(frame, DUR)
