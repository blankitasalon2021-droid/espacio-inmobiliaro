# v2: 30 s con "Noche de Paz". Escenas 0-15 s; cierre estilo "A la luz de tu hogar":
# fondo vino, farol dorado que se dibuja y se enciende, "Felices Fiestas" -> "Feliz Año Nuevo 2027".
# Uso (desde navidad/): python3 scripts/render_v2.py out/video.mp4 [preview_t ...]
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import render as R
from render import (W, H, FPS, Layer, canvas, shadowed, dtext, tw, corm, cormi, mont, ease, scene_frame, grade,
                    sparkles, GRAD_T, BEIGE, WHITE, VINO, SYM, blk)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

DUR = 30.0; C0 = 15.0
R.SCENES[:] = [(0.0, 5.4, 0, 1.00, 1.12, (0.5, 0.55), (0.5, 0.58)),
               (4.8, 10.2, 1, 1.12, 1.00, (0.5, 0.42), (0.5, 0.48)),
               (9.6, 16.0, 2, 1.00, 1.30, (0.5, 0.52), (0.62, 0.45))]
XF = R.XF
script = lambda s: ImageFont.truetype('fonts/GreatVibes.woff', s)

# ---------- textos de las escenas ----------
scene_layers = []
scene_layers += [Layer(blk(lambda d: dtext(d, W/2, 250, 'Esta Navidad,', cormi(118, 600), BEIGE)), 0.3, 5.0),
                 Layer(blk(lambda d: dtext(d, W/2, 400, 'REGÁLATE UN', corm(76, 650), WHITE, tr=6)), 0.8, 5.0),
                 Layer(blk(lambda d: dtext(d, W/2, 485, 'NUEVO COMIENZO', corm(76, 650), WHITE, tr=6)), 1.1, 5.0)]
scene_layers += [Layer(blk(lambda d: (dtext(d, W/2, 250, 'No todos los regalos', cormi(92, 600), WHITE),
                                      dtext(d, W/2, 352, 'están bajo el árbol…', cormi(92, 600), WHITE))), 5.3, 9.9),
                 Layer(blk(lambda d: (dtext(d, W/2, 1480, 'ALGUNOS SE ABREN', mont(50, 700), BEIGE, tr=7),
                                      dtext(d, W/2, 1556, 'CON UNA LLAVE', mont(50, 700), BEIGE, tr=7))), 7.0, 9.9)]
scene_layers += [Layer(blk(lambda d: (dtext(d, W/2, 250, 'Tu nuevo hogar', cormi(110, 600), BEIGE),
                                      dtext(d, W/2, 390, 'TE ESTÁ ESPERANDO', corm(70, 650), WHITE, tr=6))), 10.2, 14.7)]

# ---------- cierre ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
LX, LYc = 635, 568                                   # centro del cristal del farol
rd = np.sqrt(((xx - W/2) / W) ** 2 + ((yy - 760) / H) ** 2)
BG = np.stack([np.clip(82 - 120*rd, 16, 82), np.clip(22 - 30*rd, 4, 22), np.clip(16 - 22*rd, 3, 16)], -1).astype(np.float32)
gd = np.sqrt((xx - LX) ** 2 + (yy - LYc) ** 2)
GLOW = (np.exp(-(gd / 170) ** 2) * 1.0 + np.exp(-(gd / 420) ** 2) * 0.45)[..., None] * np.array([255, 170, 80], np.float32)
CORE = np.exp(-(((xx - LX) / 70) ** 2 + ((yy - LYc - 10) / 120) ** 2))[..., None] * np.array([255, 236, 190], np.float32)

def gold_fill(mask_img):
    """Rellena una máscara L con degradado dorado vertical (tipo metal)."""
    a = np.asarray(mask_img, np.float32)[..., None] / 255
    ys = np.where(a[..., 0] > 0.05)[0]
    y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
    k = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    top = np.array([250, 228, 168], np.float32); mid = np.array([222, 178, 98], np.float32); bot = np.array([176, 126, 58], np.float32)
    col = np.where(k < 0.5, top + (mid - top) * (k / 0.5), mid + (bot - mid) * ((k - 0.5) / 0.5))
    col = np.broadcast_to(col, (H, W, 3))
    rgba = np.concatenate([col, a * 255], -1).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')

def glow_layer(img, radius=14, strength=0.55):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength))
    g = Image.new('RGBA', img.size, (255, 196, 110, 255)); g.putalpha(a)
    out = Image.new('RGBA', img.size); out.alpha_composite(g); out.alpha_composite(img); return out

# farol (logo t2) en dorado
lan = Image.open('../bellavista/logo/t2.png').convert('RGBA').crop((86, 88, 388, 388))
lw = 560; lh = round(lan.height * lw / lan.width); lan = lan.resize((lw, lh), Image.LANCZOS)
LXo, LYo = 470 - lw // 2 + 30, 190          # posición del farol
M = Image.new('L', (W, H)); M.paste(lan.split()[3], (LXo, LYo))
LAN_GOLD = glow_layer(gold_fill(M), 12, 0.5)
LAN_LINE = Image.new('RGBA', (W, H), (244, 230, 205, 0)); LAN_LINE.putalpha(M)
LG_ = np.asarray(LAN_GOLD, np.float32) / 255; LL_ = np.asarray(LAN_LINE, np.float32) / 255
bb = M.getbbox()

def text_gold(fn):
    m = Image.new('L', (W, H)); fn(ImageDraw.Draw(m)); return glow_layer(gold_fill(m), 16, 0.6)

def ctext(d, y, t, f, tr=0): dtext(d, W/2, y, t, f, 255, tr=tr)
FF = text_gold(lambda d: ctext(d, 900, 'Felices Fiestas', script(150)))
FF_sub = blk(lambda d: (dtext(d, W/2, 1110, 'Que la luz de esta Navidad', cormi(50, 500), (240, 228, 210)),
                        dtext(d, W/2, 1170, 'ilumine cada rincón de tu hogar', cormi(50, 500), (240, 228, 210))))
AN = text_gold(lambda d: (ctext(d, 905, 'Feliz Año Nuevo', script(140)), ctext(d, 1055, '2027', corm(190, 700), tr=4)))
AN_sub = blk(lambda d: (dtext(d, W/2, 1282, 'y que el nuevo año abra las puertas', cormi(48, 500), (240, 228, 210)),
                        dtext(d, W/2, 1338, 'de tu nuevo hogar', cormi(48, 500), (240, 228, 210))))
def footer(d):
    d.line((W/2 - 180, 1440, W/2 + 180, 1440), fill=(206, 160, 90), width=3)
LINE = Image.new('RGBA', (W, H)); footer(ImageDraw.Draw(LINE))
logo = Image.open('../bellavista/logo/t1.png').convert('RGBA').crop((62, 202, 440, 306))
lw2 = 400; logo = logo.resize((lw2, round(logo.height * lw2 / logo.width)), Image.LANCZOS)
LOGO = canvas(); LOGO.alpha_composite(logo, ((W - lw2) // 2, 1500)); LOGO = shadowed(LOGO, 8, 120, 2)
def contact(d):
    f = mont(44, 500); col = (238, 226, 205)
    x0 = W/2 - 150; y = 1680
    cx, cy = x0 - 40, y + 50
    d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), outline=col, width=5)
    d.polygon([(cx - 26, cy + 18), (cx - 36, cy + 38), (cx - 12, cy + 30)], fill=col)
    sf = ImageFont.truetype(SYM, 36); g = '✆'; b = d.textbbox((0, 0), g, font=sf)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), g, font=sf, fill=col)
    d.text((x0 + 10, y), '+502 5952 8514', font=f, fill=col)
    d.text((x0 + 10, y + 56), '+502 5565 4621', font=f, fill=col)
    dtext(d, W/2, 1825, '@espacio.inmobiliariogt', mont(30, 500), (206, 160, 90), tr=2)
CONTACT = canvas(); contact(ImageDraw.Draw(CONTACT)); CONTACT = shadowed(CONTACT, 6, 120, 2)

close_layers = [Layer(FF, 17.6, 22.2, fin=0.9, fout=0.6, rise=10), Layer(FF_sub, 18.2, 22.2, fin=0.8, fout=0.6, rise=10),
                Layer(AN, 22.5, DUR, fin=1.0, fout=0.01, rise=10), Layer(AN_sub, 23.3, DUR, fin=0.9, fout=0.01, rise=10),
                Layer(LINE, 18.6, DUR, fin=0.8, fout=0.01, rise=0), Layer(LOGO, 18.9, DUR, fin=0.9, fout=0.01, rise=8),
                Layer(CONTACT, 19.3, DUR, fin=0.9, fout=0.01, rise=8)]

# bokeh grande del cierre
rng = np.random.default_rng(5); NB = 16
BK = dict(x=rng.uniform(0, W, NB), y=rng.uniform(0, H, NB), r=rng.uniform(25, 70, NB), v=rng.uniform(8, 25, NB), a=rng.uniform(0.025, 0.065, NB))
def bokeh(f, t):
    for i in range(NB):
        x = BK['x'][i]; y = (BK['y'][i] - BK['v'][i] * t) % H; r = BK['r'][i]
        x0, x1, y0, y1 = int(max(0, x - r - 3)), int(min(W, x + r + 3)), int(max(0, y - r - 3)), int(min(H, y + r + 3))
        if x1 <= x0 or y1 <= y0: continue
        d = np.sqrt((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2)
        m = np.clip(r - d, 0, 1) * (0.6 + 0.4 * (d / r))
        f[y0:y1, x0:x1] += m[..., None] * np.array([255, 205, 160], np.float32) * BK['a'][i]
    return f

def comp(f, layers, t):
    for ly in layers:
        k, dy = ly.at(t)
        if k <= 0: continue
        y0 = ly.y + dy; h, w = ly.a.shape[:2]; y1 = min(H, y0 + h); hh = y1 - y0
        reg = f[y0:y1, ly.x:ly.x + w]; a = ly.a[:hh] * k
        reg[:] = reg * (1 - a) + ly.rgb[:hh] * 255 * a
    return f

def closing(t):
    f = BG.copy()
    f = bokeh(f, t)
    # encendido del farol
    on = ease(np.clip((t - 16.7) / 1.3, 0, 1)) * (1 + 0.04 * np.sin(t * 7.3) * np.sin(t * 3.1))
    if on > 0: f = f + GLOW * 0.55 * on + CORE * 0.9 * on
    # dibujo del farol: barrido de izquierda a derecha con borde suave, luego pasa a dorado
    draw = np.clip((t - C0 - 0.3) / 1.5, 0, 1)
    if draw > 0:
        edge = bb[0] + (bb[2] - bb[0] + 80) * ease(draw)
        wipe = np.clip((edge - xx) / 80, 0, 1)[..., None]
        g = ease(np.clip((t - 16.4) / 1.2, 0, 1))
        A = (LL_[..., 3:] * (1 - g) + LG_[..., 3:] * g) * wipe
        C = LL_[..., :3] * (1 - g) + LG_[..., :3] * g
        f = f * (1 - A) + C * 255 * A
    f = sparkles(f, t, 0.45)
    return comp(f, close_layers, t)

def frame(t):
    if t < C0 + 0.9:
        act = [i for i, s in enumerate(R.SCENES) if s[0] <= t <= s[1]]
        f = None
        for i in act:
            fr = scene_frame(i, t); t0 = R.SCENES[i][0]
            w = ease((t - t0) / XF) if (i > 0 and t < t0 + XF) else 1.0
            f = fr if f is None else f * (1 - w) + fr * w
        f = grade(f)
        for tx in (4.8, 9.6):
            dd = abs(t - (tx + XF / 2))
            if dd < 0.5: f = f + (1 - dd / 0.5) ** 2 * 0.28 * np.array([255, 225, 170], np.float32)
        f = f * (1 - 0.45 * GRAD_T)
        f = sparkles(f, t, 0.9)
        f = comp(f, scene_layers, t)
        if t > C0:  # fundido al cierre
            k = ease(min(1, (t - C0) / 0.9))
            f = f * (1 - k) + closing(t) * k
    else:
        f = closing(t)
    return np.clip(f, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for t in map(float, sys.argv[2:]): Image.fromarray(frame(t)).save(f'{out}_{t}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
        if k % 150 == 0: print(k, '/', n, flush=True)
    p.stdin.close(); p.wait(); print('ok', out)
