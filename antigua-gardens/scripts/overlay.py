# Animated overlay track (minimal luxury titles, feature labels, captions, closing card), RGBA per frame.
# Brand: Cormorant Garamond + Montserrat, white / beige #E7D3AF / wine #661E1A (Espacio Inmobiliario).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
from edl import SEGS, VOICE, SUBS, timeline, FPS
W, H = 1080, 1920
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
FT = ['lnum', 'kern']
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(name, size, wght):
    f = ImageFont.truetype('fonts/' + name, size); f.set_variation_by_axes([wght]); return f
corm = lambda s, w=600: font('Cormorant.ttf', s, w)
cormi = lambda s, w=600: font('CormorantItalic.ttf', s, w)
mont = lambda s, w=600: font('Montserrat.ttf', s, w)


def tw(t, f, tr=0):
    if not tr: return f.getlength(t, features=FT)
    return sum(f.getlength(c, features=FT) for c in t) + tr * (len(t) - 1)


def dtext(d, x, y, t, f, fill, tr=0, center=True):
    w = tw(t, f, tr); x = x - w / 2 if center else x
    if not tr: d.text((x, y), t, font=f, fill=fill, features=FT); return w
    for c in t:
        d.text((x, y), c, font=f, fill=fill, features=FT); x += f.getlength(c, features=FT) + tr
    return w


def shadowed(L, radius=8, alpha=150, dy=2, halo=0):
    al = L.split()[3]
    out = Image.new('RGBA', L.size)
    if halo:   # wide soft dark glow for legibility over bright walls / sky
        g = al.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(55))
        g = g.point(lambda v: min(255, v * 3) * halo // 255)
        hs = Image.new('RGBA', L.size, (18, 12, 8, 255)); hs.putalpha(g); out.alpha_composite(hs)
    a = al.point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', L.size, (20, 12, 8, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (0, dy)); out.alpha_composite(L)
    return out


class Layer:
    def __init__(self, img, t0, t1, fin=0.6, fout=0.45, rise=14, track=0):
        bb = img.getbbox() or (0, 0, 1, 1); pad = 2
        bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(W, bb[2] + pad), min(H, bb[3] + pad))
        self.x, self.y = bb[0], bb[1]
        a = np.asarray(img.crop(bb)).astype(np.float32) / 255.0
        self.rgb = a[..., :3]; self.a = a[..., 3:4]
        self.t0, self.t1, self.fin, self.fout, self.rise = t0, t1, fin, fout, rise

    def alpha_at(self, t):
        if t < self.t0 or t >= self.t1: return 0.0, 0
        k = 1.0
        if self.fin > 0: k = min(k, (t - self.t0) / self.fin)
        if self.fout > 0: k = min(k, (self.t1 - t) / self.fout)
        k = max(0.0, min(1.0, k))
        e = 1 - (1 - min(1.0, (t - self.t0) / max(self.fin * 1.4, 1e-3))) ** 3
        return k * k * (3 - 2 * k), int(round(self.rise * (1 - e)))


layers = []
tl, TOTAL = timeline()
def canvas(): return Image.new('RGBA', (W, H))
def blk(fn, r=9, a=170, halo=0):
    L = canvas(); d = ImageDraw.Draw(L); fn(d); return shadowed(L, r, a, 2, halo)


# ---------------- Title (vista) ----------------
def _title(d):
    y = 300
    dtext(d, W / 2, y, 'RESIDENCIA EN VENTA', mont(28, 600), WHITE, tr=12)
    d.line((W / 2 - 40, y + 62, W / 2 + 40, y + 62), fill=BEIGE, width=2)
    dtext(d, W / 2, y + 88, 'ANTIGUA GARDENS', corm(84, 600), WHITE, tr=7)
b0, b1 = tl['b']
layers.append(Layer(blk(_title, 12, 190, halo=95), b0 + 0.25, b1 + 0.1, fin=0.9, fout=0.4, rise=18))


# ---------------- Feature labels (upper third) ----------------
def label(top, ital=None, y=300):
    def fn(d):
        yy = y
        if top:
            dtext(d, W / 2, yy, top, mont(34, 600), WHITE, tr=11); yy += 64
        if ital:
            dtext(d, W / 2, yy, ital, cormi(62, 600), BEIGE)
    return blk(fn, 10, 200, halo=110)

FEAT = [
    ('c', 'DOS NIVELES', 'arquitectura colonial moderna', 0.2, -0.1),
    ('g', 'COCINA EQUIPADA', None, 0.2, -0.3),
    ('h', None, 'detalles en madera', 0.3, -0.1),
    ('i', 'SEGUNDO NIVEL', 'con sala familiar', 0.2, -0.1),
    ('j', '4 HABITACIONES', 'todas con baño privado', 0.15, -0.05),
    ('k', '2 MÁSTER', 'con walk-in closet', 0.15, -0.1),
]
for sid, top, ital, a, b in FEAT:
    s0, s1 = tl[sid]
    layers.append(Layer(label(top, ital), s0 + a, s1 + b, fin=0.5, fout=0.35))


# ---------------- Captions for the voice (lower third, word reveal) ----------------
words_db = json.load(open('transcripts.json'))
vmap = {v[0]: v for v in VOICE}
fcap = mont(50, 600); SPACE = 15; MAXW = 860; CAP_Y = 1330
for clip, chunks in SUBS.items():
    _, a, b, anc, off = vmap[clip]
    base = tl[anc][0] + off - a
    wd = words_db[clip]['words']
    for ci, (txt, s0, s1) in enumerate(chunks):
        toks = txt.split()
        ws = [w for w in wd if s0 - 0.2 <= w[1] < s1 - 0.05]
        if len(ws) == len(toks):
            starts = [max(s0, w[1]) for w in ws]
        else:
            lens = np.array([len(t) + 2 for t in toks], float)
            starts = list(s0 + (s1 - 0.35 - s0) * np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum())
        widths = [tw(t, fcap) for t in toks]
        lines = [[]]; cur = 0
        for i, wv in enumerate(widths):
            if lines[-1] and cur + SPACE + wv > MAXW: lines.append([]); cur = 0
            cur += (SPACE if lines[-1] else 0) + wv; lines[-1].append(i)
        y = CAP_Y - (len(lines) - 1) * 34
        end = s1 + 0.15
        if ci + 1 < len(chunks): end = min(end, chunks[ci + 1][1])
        for line in lines:
            lw = sum(widths[i] for i in line) + SPACE * (len(line) - 1)
            x = W / 2 - lw / 2
            for i in line:
                L = canvas(); ImageDraw.Draw(L).text((x, y), toks[i], font=fcap, fill=WHITE, features=FT)
                layers.append(Layer(shadowed(L, 6, 235, 2, halo=70), base + starts[i] - 0.03, base + end,
                                    fin=0.18, fout=0.15, rise=8))
                x += widths[i] + SPACE
            y += 68


# ---------------- Closing card (over blurred volcano view) ----------------
p0, p1 = tl['p']
A0 = p0 + 0.6; A1 = p0 + 4.3
B0 = A1 - 0.3; B1 = TOTAL
layers.append(Layer(blk(lambda d: (dtext(d, W/2, 470, 'RESIDENCIA EN VENTA', mont(30, 600), WHITE, tr=12),
                                   dtext(d, W/2, 520, 'ANTIGUA GARDENS', corm(70, 600), WHITE, tr=8))),
                    A0, A1, fin=0.7, fout=0.4))
def _price(d):
    dtext(d, W/2, 660, 'US$397,000', corm(150, 600), WHITE, tr=3)
layers.append(Layer(blk(_price, 12, 190), A0 + 0.35, A1, fin=0.7, fout=0.35, rise=12))
def _specs(d):
    y = 885
    d.line((W/2 - 50, y, W/2 + 50, y), fill=BEIGE, width=2); y += 44
    for t in ['200 m² DE TERRENO', '275 m² DE CONSTRUCCIÓN', '4 HABITACIONES CON BAÑO PRIVADO']:
        dtext(d, W/2, y, t, mont(33, 500), WHITE, tr=6); y += 62
layers.append(Layer(blk(_specs), A0 + 0.8, A1, fin=0.7, fout=0.35, rise=12))

logo = Image.open('logo/t3.png').convert('RGBA').crop((51, 48, 450, 418))
lw = 400; lh = round(logo.height * lw / logo.width); logo = logo.resize((lw, lh), Image.LANCZOS)
LG = canvas(); LG.alpha_composite(logo, ((W - lw) // 2, 420))
layers.append(Layer(shadowed(LG, 10, 140, 3), B0 + 0.1, B1, fin=0.9, fout=0.01, rise=0))
def phone_pill(d, y, num):
    f = mont(38, 600); w = tw(num, f, 2) + 120; h = 78; x0 = W/2 - w/2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h/2, fill=VINO + (235,), outline=BEIGE + (160,), width=2)
    cx, cy = x0 + 44, y + h/2
    d.ellipse((cx - 23, cy - 23, cx + 23, cy + 23), fill=BEIGE)
    sf = ImageFont.truetype(SYM, 28); g = '✆'
    bb = d.textbbox((0, 0), g, font=sf); d.text((cx - (bb[0]+bb[2])/2, cy - (bb[1]+bb[3])/2), g, font=sf, fill=VINO)
    dtext(d, x0 + 86, y + 16, num, f, WHITE, tr=2, center=False)
def _contact(d):
    y = 420 + lh + 60
    dtext(d, W/2, y, 'ESCRÍBEME Y AGENDA TU VISITA', mont(34, 600), WHITE, tr=8); y += 90
    phone_pill(d, y, '+502 5565-4621'); phone_pill(d, y + 98, '+502 5952-8514')
    y += 240
    handle = '@espacio.inmobiliariogt'; fh = mont(30, 500)
    dtext(d, W/2, y, handle, fh, BEIGE, tr=2)
layers.append(Layer(blk(_contact), B0 + 0.5, B1, fin=0.8, fout=0.01, rise=10))


def frame(t):
    out = np.zeros((H, W, 4), np.float32)
    for ly in layers:
        k, dy = ly.alpha_at(t)
        if k <= 0: continue
        y0 = ly.y + dy; h, w = ly.a.shape[:2]
        y1 = min(H, y0 + h); hh = y1 - y0
        if hh <= 0: continue
        reg = out[y0:y1, ly.x:ly.x + w]
        a = ly.a[:hh] * k
        ra = reg[..., 3:4]
        na = a + ra * (1 - a)
        rgb = (ly.rgb[:hh] * a + reg[..., :3] * ra * (1 - a)) / np.maximum(na, 1e-6)
        reg[..., :3] = rgb; reg[..., 3:4] = na
    return (out * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    print(len(layers), 'layers', round(TOTAL, 2))
