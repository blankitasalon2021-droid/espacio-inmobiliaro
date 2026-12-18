# Utilidades compartidas por las variantes navideñas (1080x1920, 30 fps).
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
BR = '../bellavista/'
CREAM = (231, 211, 175); GOLD = (214, 178, 102); GOLD_HI = (250, 232, 180); GOLD_D = (168, 124, 58)
VINO = (102, 30, 26); VINO_D = (24, 5, 5)

def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght is not None: f.set_variation_by_axes([wght])
    return f
corm = lambda s, w=600: F(BR + 'fonts/Cormorant.ttf', s, w)
cormi = lambda s, w=600: F(BR + 'fonts/CormorantItalic.ttf', s, w)
mont = lambda s, w=400: F(BR + 'fonts/Montserrat.ttf', s, w)
script = lambda s: F('fonts/GreatVibes.ttf', s)

def cl(x): return max(0.0, min(1.0, x))
def prog(t, a, b): return cl((t - a) / (b - a))
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 3 * x * x - 2 * x ** 3
def back(x, s=1.6): x -= 1; return x * x * ((s + 1) * x + s) + 1

def text_layer(txt, font, fill, tracking=0, shadow=True, shadow_a=0.55):
    bb = font.getbbox(txt)
    w = int(font.getlength(txt) + tracking * len(txt)) + 80; h = bb[3] + 60
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); x = 40
    if tracking:
        for c in txt: d.text((x, 20), c, font=font, fill=fill); x += font.getlength(c) + tracking
    else: d.text((x, 20), txt, font=font, fill=fill)
    im = im.crop(im.getbbox())
    if shadow:
        pad = 24; out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2))
        sh = Image.new('RGBA', out.size); a = Image.new('L', out.size); a.paste(im.getchannel('A'), (pad, pad + 3))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * shadow_a)))
        out.alpha_composite(sh); out.alpha_composite(im, (pad, pad)); im = out
    return im

def grad_fill(im, top=GOLD_HI, mid=GOLD, bot=GOLD_D):
    w, h = im.size; y = np.linspace(0, 1, h)[:, None, None]
    top, mid, bot = map(np.array, (top, mid, bot))
    g = np.where(y < .5, top * (1 - y / .5) + mid * (y / .5), mid * (1 - (y - .5) / .5) + bot * ((y - .5) / .5))
    out = Image.fromarray(np.clip(np.broadcast_to(g, (h, w, 3)), 0, 255).astype(np.uint8)).convert('RGBA')
    out.putalpha(im.getchannel('A')); return out
gold_fill = grad_fill

def tint(im, col):
    out = Image.new('RGBA', im.size, col + (255,)); out.putalpha(im.getchannel('A')); return out

def with_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

def wipe(im, p, soft=90):
    if p >= 1: return im
    w, h = im.size; x0 = p * (w + soft) - soft
    ramp = np.clip((x0 + soft - np.arange(w)) / soft, 0, 1)
    m = Image.fromarray((np.tile(ramp, (h, 1)) * 255).astype(np.uint8))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return im

def shine(im, p, width=90, strength=200):
    """Destello diagonal que recorre el texto (p de 0 a 1)."""
    if p <= 0 or p >= 1: return im
    w, h = im.size; x0 = p * (w + 2 * width + h * .4) - width - h * .4
    xx = np.arange(w)[None, :] + np.arange(h)[:, None] * .4
    band = np.clip(1 - np.abs(xx - x0 - h * .4) / width, 0, 1)
    glow = Image.new('RGBA', im.size, (255, 250, 232, 0))
    glow.putalpha(ImageChops.multiply(im.getchannel('A'), Image.fromarray((band * strength).astype(np.uint8))))
    im = im.copy(); im.alpha_composite(glow); return im

def paste_c(base, im, cx, cy, a=1.0, scale=1.0):
    if a <= 0.003 or scale <= 0.01: return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    base.alpha_composite(with_alpha(im, a), (int(cx - im.width / 2), int(cy - im.height / 2)))

def soft_dot(r, col, hard=0.35):
    s = int(r * 2 + 4); yy, xx = np.mgrid[0:s, 0:s]; d = np.hypot(xx - s / 2, yy - s / 2) / r
    a = np.clip((1 - d) / (1 - hard), 0, 1) ** 1.5
    im = np.zeros((s, s, 4), np.uint8); im[..., :3] = col; im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')

def star4(r, col=(255, 245, 215)):
    s = int(r * 2 + 6); im = Image.new('RGBA', (s * 4, s * 4)); d = ImageDraw.Draw(im); c = s * 2
    d.polygon([(c, c - r * 4), (c + r * .5, c - r * .5), (c + r * 4, c), (c + r * .5, c + r * .5), (c, c + r * 4),
               (c - r * .5, c + r * .5), (c - r * 4, c), (c - r * .5, c - r * .5)], fill=col + (255,))
    return im.resize((s, s), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))

def radial_bg(inner, outer, cy=0.47, spread=0.95, power=1.3, grain=1.6, seed=3):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - W * .5) / W, (yy - H * cy) / (H * .62)); k = np.clip(d / spread, 0, 1) ** power
    bg = np.zeros((H, W, 3), np.float32)
    for i in range(3): bg[..., i] = inner[i] * (1 - k) + outer[i] * k
    bg += np.random.default_rng(seed).normal(0, grain, (H, W, 1))
    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

def logo_img(width, col=None, which=1):
    im = Image.open(BR + f'logo/t{which}.png').convert('RGBA'); im = im.crop(im.getbbox())
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return tint(im, col) if col else im

def wa_icon(sz=74, col=CREAM):
    S = 4; s = sz * S; im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); c = col + (255,)
    d.ellipse([s * .07, s * .05, s * .93, s * .91], outline=c, width=int(s * .075))
    d.polygon([(s * .06, s * .98), (s * .15, s * .66), (s * .36, s * .86)], fill=c)
    h = Image.new('RGBA', (s, s)); hd = ImageDraw.Draw(h)
    hd.arc([s * .3, s * .26, s * .72, s * .7], 105, 255, fill=c, width=int(s * .085))
    hd.rounded_rectangle([s * .38, s * .22, s * .5, s * .36], int(s * .04), fill=c)
    hd.rounded_rectangle([s * .38, s * .6, s * .5, s * .74], int(s * .04), fill=c)
    h = h.rotate(-40, resample=Image.BICUBIC, center=(s * .5, s * .48))
    h = h.transform(h.size, Image.AFFINE, (1, 0, -s * .02, 0, 1, 0), Image.BICUBIC)
    im.alpha_composite(h); return im.resize((sz, sz), Image.LANCZOS)

def contact_block(col=CREAM, size=40, icon=74):
    """Ícono WhatsApp + dos números, ya compuesto."""
    t1 = text_layer('+502 5952 8514', mont(size, 400), col, shadow=False)
    t2 = text_layer('+502 5565 4621', mont(size, 400), col, shadow=False)
    ic = wa_icon(icon, col); gap = 22; tw = max(t1.width, t2.width)
    h = max(icon, t1.height + t2.height + 14)
    im = Image.new('RGBA', (icon + gap + tw + 4, h + 4))
    im.alpha_composite(ic, (0, (im.height - icon) // 2))
    im.alpha_composite(t1, (icon + gap, 0)); im.alpha_composite(t2, (icon + gap, t1.height + 14))
    return im

# ---------- partículas ----------
class Snow:
    def __init__(self, n=170, seed=11, col=(255, 250, 244), rmin=1.6, rmax=5.5, vmin=40, vmax=120, blur=1.1, amin=.35):
        r = random.Random(seed); self.col = col; self.blur = blur; self.amin = amin; self.rmax = rmax
        self.p = [dict(x=r.uniform(0, W), y=r.uniform(-H, H), r=r.uniform(rmin, rmax), v=r.uniform(vmin, vmax),
                       sw=r.uniform(10, 40), f=r.uniform(.2, .7), ph=r.uniform(0, 6.28)) for _ in range(n)]
    def draw(self, im, t, a=1.0):
        if a <= 0: return
        lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
        for s in self.p:
            y = (s['y'] + s['v'] * t) % (H + 40) - 20; x = s['x'] + s['sw'] * math.sin(t * s['f'] * 2 + s['ph'])
            r = s['r']; al = int(255 * (self.amin + (1 - self.amin) * .7 * (r / self.rmax)) * a)
            d.ellipse([x - r, y - r, x + r, y + r], fill=self.col + (al,))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(self.blur)) if self.blur else lay)

class Bokeh:
    def __init__(self, n=22, seed=11, col=GOLD_HI, amax=.16):
        r = random.Random(seed); self.col = col; self.spr = {}
        self.p = [dict(x=r.uniform(0, W), y=r.uniform(0, H), r=r.uniform(18, 60), sp=r.uniform(4, 14),
                       ph=r.uniform(0, 6.28), a=r.uniform(.05, amax)) for _ in range(n)]
    def draw(self, im, t, a=1.0):
        lay = Image.new('RGBA', (W, H))
        for b in self.p:
            k = int(b['r'])
            if k not in self.spr: self.spr[k] = soft_dot(k, self.col, hard=.75)
            y = (b['y'] - b['sp'] * t) % (H + 120) - 60
            paste_c(lay, self.spr[k], b['x'] + 12 * math.sin(t * .4 + b['ph']), y, b['a'] * (.7 + .3 * math.sin(t * 1.3 + b['ph'])) * a)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))

SPARK = soft_dot(6, GOLD_HI, hard=.2); SPARK_S = soft_dot(3, (255, 245, 220), hard=.3)

def burst_parts(seed, n=46):
    r = random.Random(seed); return [(r.uniform(0, 6.283), r.uniform(.55, 1.0)) for _ in range(n)]

def draw_burst(lay, q, x, y, s, parts, spark=SPARK, core=SPARK_S, dur=1.6, star=None):
    if not (0 <= q < dur): return
    fade = (1 - q / dur) ** 1.4
    for ang, sp in parts:
        r = 330 * s * sp * eo(min(1, q / 1.1))
        px, py = x + math.cos(ang) * r, y + math.sin(ang) * r + 60 * q * q
        paste_c(lay, spark, px, py, fade * .9); paste_c(lay, core, px, py, fade)
    if star is not None and q < .5: paste_c(lay, star, x, y, 1 - q / .5, 1 + q * 4)

def fade_in(im, t, d=.35, col=(0, 0, 0)):
    if t >= d: return im
    return Image.blend(Image.new('RGBA', (W, H), col + (255,)), im, t / d)

def run(frame, dur):
    out = sys.argv[1]
    if len(sys.argv) > 2:
        frame(int(float(sys.argv[2]) * FPS)).save(out); return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)):
        p.stdin.write(frame(n).tobytes())
        if n % 30 == 0: print('frame', n, flush=True)
    p.stdin.close(); p.wait()
