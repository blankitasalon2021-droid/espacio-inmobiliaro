# Pieza navideña / Año Nuevo — Espacio Inmobiliario (1080x1920, 30 fps)
# Uso: python3 scripts/render.py salida_sin_audio.mp4   (desde la carpeta navidad/)
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS, DUR = 1080, 1920, 30, 12.0
NF = int(DUR * FPS)
BR = '../bellavista/'
CREAM = (231, 211, 175); GOLD = (214, 178, 102); GOLD_HI = (250, 232, 180)
VINO = (102, 30, 26); VINO_D = (24, 5, 5)

def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght is not None: f.set_variation_by_axes([wght])
    return f
corm = lambda s, w=600: F(BR + 'fonts/Cormorant.ttf', s, w)
mont = lambda s, w=400: F(BR + 'fonts/Montserrat.ttf', s, w)
script = lambda s: F('fonts/GreatVibes.ttf', s)

# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def prog(t, a, b): return cl((t - a) / (b - a))
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 3 * x * x - 2 * x ** 3
def back(x, s=1.6): x -= 1; return x * x * ((s + 1) * x + s) + 1

# ---------- helpers ----------
def text_layer(txt, font, fill, tracking=0, shadow=True):
    bb = font.getbbox(txt)
    w = int(font.getlength(txt) + tracking * len(txt)) + 80; h = bb[3] + 60
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    x = 40
    if tracking:
        for c in txt:
            d.text((x, 20), c, font=font, fill=fill); x += font.getlength(c) + tracking
    else:
        d.text((x, 20), txt, font=font, fill=fill)
    im = im.crop(im.getbbox())
    if shadow:
        pad = 24; out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2))
        sh = Image.new('RGBA', out.size); a = Image.new('L', out.size); a.paste(im.getchannel('A'), (pad, pad + 3))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.55))
        out.alpha_composite(sh); out.alpha_composite(im, (pad, pad)); im = out
    return im

def gold_fill(im):
    """Aplica degradado dorado vertical sobre la máscara alfa."""
    w, h = im.size; y = np.linspace(0, 1, h)[:, None, None]
    top, mid, bot = np.array(GOLD_HI), np.array(GOLD), np.array((168, 124, 58))
    g = np.where(y < .5, top * (1 - y / .5) + mid * (y / .5), mid * (1 - (y - .5) / .5) + bot * ((y - .5) / .5))
    g = np.broadcast_to(g, (h, w, 3))
    out = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    out.putalpha(im.getchannel('A')); return out

def with_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

def wipe(im, p, soft=90):
    """Revela de izquierda a derecha (efecto escritura)."""
    if p >= 1: return im
    w, h = im.size; x0 = p * (w + soft) - soft
    ramp = np.clip((x0 + soft - np.arange(w)) / soft, 0, 1)
    m = Image.fromarray((np.tile(ramp, (h, 1)) * 255).astype(np.uint8))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return im

def paste_c(base, im, cx, cy, a=1.0, scale=1.0):
    if a <= 0.003: return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    base.alpha_composite(with_alpha(im, a), (int(cx - im.width / 2), int(cy - im.height / 2)))

def soft_dot(r, col, hard=0.35):
    s = int(r * 2 + 4); yy, xx = np.mgrid[0:s, 0:s]; d = np.hypot(xx - s / 2, yy - s / 2) / r
    a = np.clip((1 - d) / (1 - hard), 0, 1) ** 1.5
    im = np.zeros((s, s, 4), np.uint8); im[..., :3] = col; im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')

# ---------- fondo ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.hypot((xx - W * 0.5) / W, (yy - H * 0.47) / (H * 0.62))
k = np.clip(d / 0.95, 0, 1) ** 1.3
bg = np.zeros((H, W, 3), np.float32)
for i in range(3): bg[..., i] = (VINO[i] * 1.18) * (1 - k) + VINO_D[i] * k
bg += np.random.default_rng(3).normal(0, 1.6, (H, W, 1))  # grano fino, evita bandas
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

rng = random.Random(11)
BOKEH = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(18, 60), sp=rng.uniform(4, 14),
              ph=rng.uniform(0, 6.28), a=rng.uniform(0.05, 0.16)) for _ in range(22)]
bokeh_spr = {}
def bokeh(r):
    k = int(r)
    if k not in bokeh_spr: bokeh_spr[k] = soft_dot(k, GOLD_HI, hard=0.75)
    return bokeh_spr[k]
SNOW = [dict(x=rng.uniform(0, W), y=rng.uniform(-H, H), r=rng.uniform(1.6, 5.5), v=rng.uniform(40, 120),
             sw=rng.uniform(10, 40), f=rng.uniform(0.2, 0.7), ph=rng.uniform(0, 6.28)) for _ in range(170)]

# ---------- logo ----------
logo = Image.open(BR + 'logo/t1.png').convert('RGBA'); logo = logo.crop(logo.getbbox())
logo = logo.resize((560, int(logo.height * 560 / logo.width)), Image.LANCZOS)
lantern = Image.open(BR + 'logo/t2.png').convert('RGBA'); lantern = lantern.crop(lantern.getbbox())

# ---------- textos ----------
T_desea = text_layer('Les desea una', mont(44, 300), CREAM, tracking=6)
T_yun = text_layer('y un', mont(44, 300), CREAM, tracking=6)
T_navidad = gold_fill(text_layer('Feliz Navidad', script(168), (255, 255, 255)))
T_prospero = gold_fill(text_layer('Próspero Año Nuevo', script(132), (255, 255, 255)))
T_gracias1 = text_layer('GRACIAS POR CONFIAR', mont(34, 500), CREAM, tracking=7)
T_gracias2 = text_layer('EN NOSOTROS ESTE 2026', mont(34, 500), CREAM, tracking=7)
T_2027 = gold_fill(text_layer('2027', corm(300, 600), (255, 255, 255)))
T_deseo1 = text_layer('Que este nuevo año te encuentre', corm(50, 500), CREAM)
T_deseo2 = text_layer('en el hogar de tus sueños', corm(50, 500), CREAM)

# ---------- esferas navideñas ----------
def icon_house(d, cx, cy, s, col, w):
    d.line([(cx - s, cy - s * .05), (cx, cy - s * .9), (cx + s, cy - s * .05)], fill=col, width=w, joint='curve')
    d.line([(cx - s * .72, cy - s * .3), (cx - s * .72, cy + s * .75), (cx + s * .72, cy + s * .75), (cx + s * .72, cy - s * .3)], fill=col, width=w, joint='curve')
    d.rectangle([cx - s * .2, cy + s * .2, cx + s * .2, cy + s * .75], outline=col, width=w)
    d.line([(cx + s * .45, cy - s * .55), (cx + s * .45, cy - s * .85), (cx + s * .62, cy - s * .85), (cx + s * .62, cy - s * .38)], fill=col, width=w)

def icon_key(d, cx, cy, s, col, w):
    d.ellipse([cx - s * .9, cy - s * .75, cx - s * .1, cy + s * .05], outline=col, width=w)
    d.ellipse([cx - s * .6, cy - s * .45, cx - s * .4, cy - s * .25], outline=col, width=max(2, w - 2))
    d.line([(cx - s * .2, cy - s * .05), (cx + s * .8, cy + s * .75)], fill=col, width=w)
    for t in (.5, .75):
        x, y = cx - s * .2 + s * 1.0 * t, cy - s * .05 + s * .8 * t
        d.line([(x, y), (x + s * .22, y - s * .27)], fill=col, width=w)

def bauble(R, kind, label):
    S = 4  # supersampling
    string = 230 if kind != 'lantern' else 300
    w, h = int(R * 2.3), int(string + R * 2.3)
    im = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(im)
    cx, cy = w * S / 2, (string + R * 1.1) * S
    # hilo dorado
    d.line([(cx, 0), (cx, cy - R * S - 30 * S)], fill=GOLD + (230,), width=3 * S)
    # cuerpo con degradado radial
    s = R * 2 * S; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    dd = np.hypot(xx - s * .36, yy - s * .32) / s
    body = np.zeros((s, s, 4), np.float32)
    c1, c2 = np.array([170, 52, 44]), np.array([62, 12, 10])
    t = np.clip(dd / 0.9, 0, 1)[..., None]
    body[..., :3] = c1 * (1 - t) + c2 * t
    edge = np.hypot(xx - s / 2, yy - s / 2) / (s / 2)
    body[..., 3] = np.clip((1 - edge) * s * .5, 0, 1) * 255
    bim = Image.fromarray(body.astype(np.uint8), 'RGBA'); im.alpha_composite(bim, (int(cx - s / 2), int(cy - s / 2)))
    # aro dorado y brillo
    d.ellipse([cx - R * S, cy - R * S, cx + R * S, cy + R * S], outline=GOLD + (255,), width=4 * S)
    d.ellipse([cx - R * S * .78, cy - R * S * .78, cx + R * S * .78, cy + R * S * .78], outline=GOLD + (90,), width=2 * S)
    # tapa
    d.rounded_rectangle([cx - 26 * S, cy - R * S - 34 * S, cx + 26 * S, cy - R * S + 4 * S], 6 * S, fill=GOLD + (255,))
    for i in range(-2, 3):
        d.line([(cx + i * 10 * S, cy - R * S - 32 * S), (cx + i * 10 * S, cy - R * S + 2 * S)], fill=(160, 120, 60, 255), width=2 * S)
    d.ellipse([cx - 12 * S, cy - R * S - 50 * S, cx + 12 * S, cy - R * S - 26 * S], outline=GOLD + (255,), width=4 * S)
    # icono
    ic = (240, 224, 190, 255); iw = 6 * S; isz = R * .42 * S; icy = cy - R * .18 * S
    if kind == 'house': icon_house(d, cx, icy, isz, ic, iw)
    elif kind == 'key': icon_key(d, cx, icy, isz, ic, iw)
    else:
        L = lantern.resize((int(R * .9 * S), int(lantern.height * R * .9 * S / lantern.width)), Image.LANCZOS)
        L = Image.composite(Image.new('RGBA', L.size, ic), Image.new('RGBA', L.size, (0, 0, 0, 0)), L.getchannel('A'))
        im.alpha_composite(L, (int(cx - L.width / 2), int(icy - L.height / 2 - R * .05 * S)))
    f = corm(int(R * .27 * S), 700)
    tw = f.getlength(label) + 3 * S * (len(label) - 1); x = cx - tw / 2
    for c in label:
        d.text((x, cy + R * .42 * S), c, font=f, fill=ic, anchor='ls'); x += f.getlength(c) + 3 * S
    # reflejo
    hl = soft_dot(R * .22 * S, (255, 240, 220), hard=0.1); hl = with_alpha(hl, .35)
    im.alpha_composite(hl, (int(cx - R * .5 * S - hl.width / 2), int(cy - R * .45 * S - hl.height / 2)))
    im = im.resize((w, h), Image.LANCZOS)
    return im, string  # pivote arriba al centro

GAR_Y = 440
BAUB = [dict(x=215, R=125, kind='house', label='COMPRA', t0=1.7, ph=0.0),
        dict(x=540, R=150, kind='lantern', label='VENTA', t0=1.9, ph=1.7),
        dict(x=865, R=125, kind='key', label='RENTA', t0=2.1, ph=3.1)]
for b in BAUB:
    b['img'], _ = bauble(b['R'], b['kind'], b['label'])
    if b['kind'] != 'lantern': b['img'] = b['img'].crop((0, 0, b['img'].width, b['img'].height))
# cuerdas de distinta longitud (las laterales más cortas)
BAUB[0]['img'] = BAUB[0]['img'].crop((0, 40, BAUB[0]['img'].width, BAUB[0]['img'].height))
BAUB[2]['img'] = BAUB[2]['img'].crop((0, 40, BAUB[2]['img'].width, BAUB[2]['img'].height))

def garland_y(x):  # guirnalda en forma de festón
    return GAR_Y + 34 * math.sin(math.pi * ((x % 325) / 325)) - 10
GLIGHTS = [(x, garland_y(x)) for x in range(18, W, 54)]

# ---------- WhatsApp ----------
def wa_icon(sz=74):
    S = 4; s = sz * S; im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); c = CREAM + (255,)
    d.ellipse([s * .07, s * .05, s * .93, s * .91], outline=c, width=int(s * .075))
    d.polygon([(s * .06, s * .98), (s * .15, s * .66), (s * .36, s * .86)], fill=c)
    # auricular
    h = Image.new('RGBA', (s, s)); hd = ImageDraw.Draw(h)
    hd.arc([s * .3, s * .26, s * .72, s * .7], 105, 255, fill=c, width=int(s * .085))
    hd.rounded_rectangle([s * .38, s * .22, s * .5, s * .36], int(s * .04), fill=c)
    hd.rounded_rectangle([s * .38, s * .6, s * .5, s * .74], int(s * .04), fill=c)
    h = h.rotate(-40, resample=Image.BICUBIC, center=(s * .5, s * .48)); h = h.transform(h.size, Image.AFFINE, (1, 0, -s * .02, 0, 1, 0), Image.BICUBIC)
    im.alpha_composite(h)
    return im.resize((sz, sz), Image.LANCZOS)
WA = wa_icon()
T_tel1 = text_layer('+502 5952 8514', mont(40, 400), CREAM, shadow=False)
T_tel2 = text_layer('+502 5565 4621', mont(40, 400), CREAM, shadow=False)

# ---------- chispas / fuegos ----------
BURSTS = [(6.45, 540, 1480, 1.0), (7.7, 230, 330, .7), (8.6, 870, 300, .7), (9.8, 540, 230, .6)]
brng = random.Random(5)
for i, (t0, x, y, s) in enumerate(BURSTS):
    BURSTS[i] = (t0, x, y, s, [(brng.uniform(0, 6.283), brng.uniform(.55, 1.0)) for _ in range(46)])
SPARK = soft_dot(6, GOLD_HI, hard=0.2); SPARK_S = soft_dot(3, (255, 245, 220), hard=0.3)

def star4(r, a=1.0):
    s = int(r * 2 + 6); im = Image.new('RGBA', (s * 4, s * 4)); d = ImageDraw.Draw(im); c = s * 2
    d.polygon([(c, c - r * 4), (c + r * .5, c - r * .5), (c + r * 4, c), (c + r * .5, c + r * .5), (c, c + r * 4),
               (c - r * .5, c + r * .5), (c - r * 4, c), (c - r * .5, c - r * .5)], fill=(255, 245, 215, int(255 * a)))
    return im.resize((s, s), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))
STAR = star4(14)

# ---------- frame ----------
def frame(n):
    t = n / FPS
    im = BG.copy()
    # bokeh
    lay = Image.new('RGBA', (W, H))
    for b in BOKEH:
        y = (b['y'] - b['sp'] * t) % (H + 120) - 60
        a = b['a'] * (0.7 + 0.3 * math.sin(t * 1.3 + b['ph'])) * eo(prog(t, 0, 1.2))
        paste_c(lay, bokeh(b['r']), b['x'] + 12 * math.sin(t * .4 + b['ph']), y, a)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))

    # logo
    p = eo(prog(t, .15, 1.0)); paste_c(im, logo, W / 2, 205 + 30 * (1 - p), p, .92 + .08 * p)

    # guirnalda
    p = eio(prog(t, .8, 1.7)); xe = p * W
    if p > 0:
        d = ImageDraw.Draw(im); pts = [(x, garland_y(x)) for x in range(0, int(xe) + 1, 4)]
        if len(pts) > 1: d.line(pts, fill=GOLD + (210,), width=3)
        for i, (x, y) in enumerate(GLIGHTS):
            if x <= xe:
                tw = .55 + .45 * math.sin(t * 4 + i * 1.7)
                paste_c(im, SPARK, x, y + 6, .9 * tw); paste_c(im, SPARK_S, x, y + 6, 1)

    # esferas
    for b in BAUB:
        p = prog(t, b['t0'], b['t0'] + .9)
        if p <= 0: continue
        drop = (1 - back(p, 1.2)) * -260
        ang = 6.0 * math.exp(-1.6 * max(0, t - b['t0'])) * math.sin(5.5 * (t - b['t0'])) + 2.2 * math.sin(1.7 * t + b['ph'])
        spr = b['img'].rotate(ang, resample=Image.BICUBIC, center=(b['img'].width / 2, 0), expand=False)
        im.alpha_composite(with_alpha(spr, eo(min(1, p * 2))), (int(b['x'] - spr.width / 2), int(GAR_Y + 4 + drop)))

    # Fase 1: Navidad  |  Fase 2: Año Nuevo
    out1 = eio(prog(t, 5.6, 6.2)); in2 = eo(prog(t, 6.0, 6.8))
    p = eo(prog(t, 1.0, 1.8)); paste_c(im, T_desea, W / 2, 1165 + 20 * (1 - p), p * (1 - out1))
    paste_c(im, T_yun, W / 2, 1165 + 20 * (1 - in2), in2)
    if out1 < 1:
        paste_c(im, wipe(T_navidad, eio(prog(t, 1.4, 2.7))), W / 2, 1285, 1 - out1, 1 + .04 * out1)
    paste_c(im, wipe(T_prospero, eio(prog(t, 6.1, 7.3))), W / 2, 1285, 1)
    p = eo(prog(t, 2.6, 3.4))
    paste_c(im, T_gracias1, W / 2, 1440 + 20 * (1 - p), p * (1 - out1))
    paste_c(im, T_gracias2, W / 2, 1490 + 20 * (1 - p), p * (1 - out1))
    # 2027 con brillo
    p = prog(t, 6.4, 7.2)
    if p > 0:
        sc = .7 + .3 * back(p, 1.4)
        num = T_2027
        sh = prog(t, 7.4, 8.6)
        if 0 < sh < 1:  # destello que recorre el número
            w, h = num.size; x0 = sh * (w + 300) - 150
            band = np.clip(1 - np.abs(np.arange(w) - x0) / 90, 0, 1)
            m = (np.tile(band, (h, 1)) * 200).astype(np.uint8)
            glow = Image.new('RGBA', num.size, (255, 250, 230, 0)); glow.putalpha(ImageChops.multiply(num.getchannel('A'), Image.fromarray(m)))
            num = num.copy(); num.alpha_composite(glow)
        paste_c(im, num, W / 2, 1500, eo(min(1, p * 1.6)), sc)
    p = eo(prog(t, 7.6, 8.4))
    paste_c(im, T_deseo1, W / 2, 1665 + 18 * (1 - p), p)
    paste_c(im, T_deseo2, W / 2, 1715 + 18 * (1 - p), p)

    # contacto
    p = eo(prog(t, 3.0, 3.8)); yb = 1838 + 40 * (1 - p)
    if out1 > 0: p2 = p  # siempre visible
    paste_c(im, WA, 330, yb, p)
    im.alpha_composite(with_alpha(T_tel1, p), (395, int(yb - 46)))
    im.alpha_composite(with_alpha(T_tel2, p), (395, int(yb + 4)))
    # en fase 2 el contacto baja un poco de opacidad para dar aire al deseo
    # (se mantiene legible)

    # fuegos dorados
    lay = Image.new('RGBA', (W, H))
    for t0, x, y, s, parts in BURSTS:
        q = t - t0
        if 0 <= q < 1.6:
            fade = (1 - q / 1.6) ** 1.4
            for ang, sp in parts:
                r = 330 * s * sp * eo(min(1, q / 1.1))
                px, py = x + math.cos(ang) * r, y + math.sin(ang) * r + 60 * q * q
                paste_c(lay, SPARK, px, py, fade * .9); paste_c(lay, SPARK_S, px, py, fade)
            if q < .5: paste_c(lay, STAR, x, y, 1 - q / .5, 1 + q * 4)
    # destellos que parpadean
    for i in range(9):
        cyc = (t * .6 + i * .37) % 1.0
        if cyc < .35:
            sx = (i * 397 + 160) % W; sy = 120 + (i * 613) % 1500
            paste_c(lay, STAR, sx, sy, math.sin(cyc / .35 * math.pi) * .8 * eo(prog(t, 1.5, 2.5)), .5)
    im.alpha_composite(lay)

    # nieve
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    for s in SNOW:
        y = (s['y'] + s['v'] * t) % (H + 40) - 20
        x = s['x'] + s['sw'] * math.sin(t * s['f'] * 2 + s['ph'])
        r = s['r']; a = int(255 * (.35 + .5 * (r / 5.5)) * eo(prog(t, 0, 1.0)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 244, a))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.1)))

    # fundido de entrada
    if t < .35:
        im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .35)
    return im.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:  # vista previa de un fotograma: render.py x.png segundos
        frame(int(float(sys.argv[2]) * FPS)).save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(NF):
        p.stdin.write(frame(n).tobytes())
        if n % 30 == 0: print('frame', n, flush=True)
    p.stdin.close(); p.wait()
