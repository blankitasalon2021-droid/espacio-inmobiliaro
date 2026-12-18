# Reel navideño "Esta Navidad, regálate un nuevo comienzo" — Espacio Inmobiliario.
# Escenas generadas con IA (img/s1..s3), animadas por código: push-in, destellos, textos y cierre de marca.
# Uso (desde navidad/): python3 scripts/render.py out/navidad.mp4 [preview_t ...]
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, subprocess, sys, os

W, H, FPS, DUR = 1080, 1920, 30, 23.0
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255); GOLD = (255, 214, 140)
FONTS = '../bellavista/fonts/'; SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FT = ['lnum', 'kern']
rng = np.random.default_rng(12)

def font(name, size, wght):
    f = ImageFont.truetype(FONTS + name, size); f.set_variation_by_axes([wght]); return f
corm = lambda s, w=600: font('Cormorant.ttf', s, w)
cormi = lambda s, w=600: font('CormorantItalic.ttf', s, w)
mont = lambda s, w=600: font('Montserrat.ttf', s, w)

def tw(t, f, tr=0):
    return f.getlength(t, features=FT) if not tr else sum(f.getlength(c, features=FT) for c in t) + tr * (len(t) - 1)

def dtext(d, x, y, t, f, fill, tr=0, center=True):
    w = tw(t, f, tr); x = x - w / 2 if center else x
    if not tr: d.text((x, y), t, font=f, fill=fill, features=FT); return
    for c in t:
        d.text((x, y), c, font=f, fill=fill, features=FT); x += f.getlength(c, features=FT) + tr

def canvas(): return Image.new('RGBA', (W, H))

def shadowed(L, radius=9, alpha=170, dy=3):
    a = L.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', L.size, (20, 8, 5, 255)); sh.putalpha(a)
    out = Image.new('RGBA', L.size); out.alpha_composite(sh, (0, dy)); out.alpha_composite(L); return out

def blk(fn):
    L = canvas(); fn(ImageDraw.Draw(L)); return shadowed(L)

class Layer:
    def __init__(self, img, t0, t1, fin=0.6, fout=0.4, rise=20):
        bb = img.getbbox() or (0, 0, 1, 1); bb = (bb[0], max(0, bb[1] - 2), bb[2], min(H, bb[3] + 2))
        self.x, self.y = bb[0], bb[1]
        a = np.asarray(img.crop(bb), np.float32) / 255
        self.rgb, self.a = a[..., :3], a[..., 3:4]
        self.t0, self.t1, self.fin, self.fout, self.rise = t0, t1, fin, fout, rise
    def at(self, t):
        if t < self.t0 or t > self.t1: return 0, 0
        k = min(1, (t - self.t0) / self.fin, (self.t1 - t) / self.fout)
        e = 1 - (1 - k) ** 3
        return max(0, e), int(round(self.rise * (1 - e)))

# ---------------- escenas ----------------
def load(p):
    im = Image.open(p).convert('RGB')
    r = max(W / im.width, H / im.height) * 1.0
    return im.resize((round(im.width * r * 1.35), round(im.height * r * 1.35)), Image.LANCZOS)  # margen para zoom
S = [load('img/s%d.png' % i) for i in (1, 2, 3)]

# (t0, t1, imagen, zoom0, zoom1, centro x0,y0 -> x1,y1 en fracción)
SCENES = [(0.0, 6.2, 0, 1.00, 1.13, (0.5, 0.55), (0.5, 0.58)),
          (5.6, 11.8, 1, 1.12, 1.00, (0.5, 0.42), (0.5, 0.48)),
          (11.2, 23.0, 2, 1.00, 1.30, (0.5, 0.52), (0.62, 0.45))]
XF = 0.6  # duración de los fundidos

def ease(x): return x * x * (3 - 2 * x)

def scene_frame(i, t):
    t0, t1, idx, z0, z1, c0, c1 = SCENES[i]
    p = ease(min(1, max(0, (t - t0) / (t1 - t0))))
    im = S[idx]; z = z0 + (z1 - z0) * p
    vw, vh = im.width / 1.35 / z, im.height / 1.35 / z     # ventana visible en px de origen
    cx = (c0[0] + (c1[0] - c0[0]) * p) * im.width; cy = (c0[1] + (c1[1] - c0[1]) * p) * im.height
    cx = min(max(cx, vw / 2), im.width - vw / 2); cy = min(max(cy, vh / 2), im.height - vh / 2)
    box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=box), np.float32)

def grade(f):
    # calidez y viñeta suave
    f = f * np.array([1.04, 1.0, 0.94], np.float32)
    return f * VIG

yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.38 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2))[..., None].astype(np.float32)
VIG = np.clip(VIG, 0.55, 1)
# degradado superior/inferior para legibilidad de textos
GRAD_T = np.clip(1 - yy / (H * 0.42), 0, 1)[..., None].astype(np.float32) ** 1.6

# ---------------- destellos dorados ----------------
NP = 70
P = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), vy=rng.uniform(25, 80, NP), vx=rng.uniform(-12, 12, NP),
         r=rng.uniform(2, 7, NP), ph=rng.uniform(0, 6.28, NP), fr=rng.uniform(1.5, 4, NP))
def sprite(r):
    s = int(r * 6) | 1; g = np.mgrid[0:s, 0:s] - s // 2; d = np.sqrt(g[0] ** 2 + g[1] ** 2)
    return (np.exp(-(d / r) ** 2) + 0.35 * np.exp(-(d / (r * 2.5)) ** 2)).astype(np.float32)
SPR = [sprite(r) for r in P['r']]
def sparkles(f, t, amt):
    if amt <= 0: return f
    for i in range(NP):
        x = (P['x'][i] + P['vx'][i] * t) % W; y = (P['y'][i] - P['vy'][i] * t) % H
        tw_ = (0.55 + 0.45 * np.sin(P['ph'][i] + P['fr'][i] * t)) * amt
        s = SPR[i]; n = s.shape[0]; x0, y0 = int(x) - n // 2, int(y) - n // 2
        xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + n), min(H, y0 + n)
        if xb <= xa or yb <= ya: continue
        f[ya:yb, xa:xb] += s[ya - y0:yb - y0, xa - x0:xb - x0, None] * np.array(GOLD, np.float32) * tw_
    return f

# ---------------- textos ----------------
layers = []
L1a = blk(lambda d: dtext(d, W / 2, 250, 'Esta Navidad,', cormi(118, 600), BEIGE))
L1b = blk(lambda d: dtext(d, W / 2, 400, 'REGÁLATE UN', corm(76, 650), WHITE, tr=6))
L1c = blk(lambda d: dtext(d, W / 2, 485, 'NUEVO COMIENZO', corm(76, 650), WHITE, tr=6))
layers += [Layer(L1a, 0.5, 5.8), Layer(L1b, 1.1, 5.8), Layer(L1c, 1.4, 5.8)]

L2a = blk(lambda d: (dtext(d, W / 2, 250, 'No todos los regalos', cormi(92, 600), WHITE),
                     dtext(d, W / 2, 352, 'están bajo el árbol…', cormi(92, 600), WHITE)))
L2b = blk(lambda d: (dtext(d, W / 2, 1480, 'ALGUNOS SE ABREN', mont(50, 700), BEIGE, tr=7),
                     dtext(d, W / 2, 1556, 'CON UNA LLAVE', mont(50, 700), BEIGE, tr=7)))
layers += [Layer(L2a, 6.1, 11.4), Layer(L2b, 8.0, 11.4)]

L3a = blk(lambda d: (dtext(d, W / 2, 250, 'Tu nuevo hogar', cormi(110, 600), BEIGE),
                     dtext(d, W / 2, 390, 'TE ESTÁ ESPERANDO', corm(70, 650), WHITE, tr=6)))
layers += [Layer(L3a, 11.8, 16.6)]

# cierre
C0 = 17.0
logo = Image.open('../bellavista/logo/t3.png').convert('RGBA').crop((51, 48, 450, 418))
lw = 430; lh = round(logo.height * lw / logo.width); logo = logo.resize((lw, lh), Image.LANCZOS)
LY = 470
Lc1 = blk(lambda d: (dtext(d, W / 2, 230, '¡Feliz Navidad!', cormi(120, 600), BEIGE),
                     dtext(d, W / 2, 378, 'Y UN PRÓSPERO 2027', mont(36, 700), WHITE, tr=8)))
LG = canvas(); LG.alpha_composite(logo, ((W - lw) // 2, LY)); LG = shadowed(LG, 12, 150, 4)

def phone_pill(d, y, num):
    f = mont(40, 700); w = tw(num, f, 1) + 130; h = 82; x0 = W / 2 - w / 2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (245,))
    cx, cy = x0 + 46, y + h / 2
    d.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), fill=WHITE)
    sf = ImageFont.truetype(SYM, 30); g = '✆'; bb = d.textbbox((0, 0), g, font=sf)
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), g, font=sf, fill=VINO)
    dtext(d, x0 + 92, y + 16, num, f, WHITE, tr=1, center=False)

def contact(d):
    y = LY + lh + 60
    phone_pill(d, y, '+502 5565-4621'); phone_pill(d, y + 102, '+502 5952-8514')
    y += 236
    dtext(d, W / 2, y, 'ABRE LA PUERTA A TU', mont(36, 800), WHITE, tr=7)
    dtext(d, W / 2, y + 56, 'PRÓXIMO HOGAR', mont(36, 800), WHITE, tr=7)
    y += 150; handle = '@espacio.inmobiliariogt'; fh = mont(32, 600)
    total = 3 * 40 + 2 * 12 + 20 + tw(handle, fh); x = W / 2 - total / 2
    for kind in 'fit':
        cx, cy = x + 20, y + 22
        if kind == 'f':
            d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=WHITE)
            d.text((cx - 7, cy - 21), 'f', font=mont(30, 800), fill=VINO)
        elif kind == 'i':
            d.rounded_rectangle((cx - 18, cy - 18, cx + 18, cy + 18), radius=10, outline=WHITE, width=4)
            d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=WHITE, width=4)
            d.ellipse((cx + 8, cy - 13, cx + 13, cy - 8), fill=WHITE)
        else:
            sf = ImageFont.truetype(SYM, 40); bb = d.textbbox((0, 0), '♪', font=sf)
            d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), '♪', font=sf, fill=WHITE)
        x += 52
    d.text((x + 8, y + 2), handle, font=fh, fill=WHITE)
layers += [Layer(Lc1, C0 + 0.3, DUR, fout=0.01), Layer(LG, C0 + 0.6, DUR, fin=0.9, fout=0.01, rise=0),
           Layer(blk(contact), C0 + 1.0, DUR, fin=0.8, fout=0.01, rise=14)]

def composite(f, t):
    for ly in layers:
        k, dy = ly.at(t)
        if k <= 0: continue
        y0 = ly.y + dy; h, w = ly.a.shape[:2]; y1 = min(H, y0 + h); hh = y1 - y0
        reg = f[y0:y1, ly.x:ly.x + w]; a = ly.a[:hh] * k
        reg[:] = reg * (1 - a) + ly.rgb[:hh] * 255 * a
    return f

def frame(t):
    act = [i for i, s in enumerate(SCENES) if s[0] <= t <= s[1]]
    f = None
    for i in act:
        fr = scene_frame(i, t); t0, t1 = SCENES[i][:2]
        w = 1.0
        if i > 0 and t < t0 + XF: w = ease((t - t0) / XF)
        f = fr if f is None else f * (1 - w) + fr * w
    f = grade(f)
    # destello cálido en cada transición
    for tx in (5.6, 11.2, C0):
        d = abs(t - (tx + XF / 2))
        if d < 0.5: f = f + (1 - d / 0.5) ** 2 * 0.28 * np.array([255, 225, 170], np.float32)
    # oscurecer arriba para textos
    f = f * (1 - 0.45 * GRAD_T)
    # cierre: desenfoque y oscurecido progresivo
    if t >= C0:
        k = ease(min(1, (t - C0) / 0.9))
        f = f * (1 - 0.42 * k)
    f = sparkles(f, t, 0.9 if t < C0 else 0.6)
    f = composite(f, t)
    return np.clip(f, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for t in map(float, sys.argv[2:]):
            Image.fromarray(frame(t)).save(f'{out}_{t}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
        if k % 90 == 0: print(k, '/', n, flush=True)
    p.stdin.close(); p.wait(); print('ok', out)
