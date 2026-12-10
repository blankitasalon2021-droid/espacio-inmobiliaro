# Shared graphics toolkit for the three edit ideas (Espacio Inmobiliario brand: Cinzel, #E7D3AF, #661E1A, white).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json, re, os
W, H = 1080, 1920
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
HERE = os.path.dirname(os.path.realpath(__file__))
FONTS = os.path.join(HERE, '..', 'fonts')
LOGO = os.path.join(HERE, '..', '..', 'bellavista', 'logo')
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HANDLE = '@espacioinmobiliarioantigua'
SFX = []   # (time, kind, gain) — one sound per moving element

_fc = {}
def cin(size, w=600):
    k = ('c', size, w)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), size); f.set_variation_by_axes([w]); _fc[k] = f
    return _fc[k]
def scr(size):
    k = ('s', size)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, 'GreatVibes.ttf'), size)
    return _fc[k]

def tw(t, f, tr=0):
    if not tr: return f.getlength(t)
    return sum(f.getlength(c) for c in t) + tr * (len(t) - 1)

def dtext(d, x, y, t, f, fill, tr=0, center=True):
    w = tw(t, f, tr); x = x - w / 2 if center else x
    if not tr: d.text((x, y), t, font=f, fill=fill); return w
    for c in t:
        d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + tr
    return w

def canvas(): return Image.new('RGBA', (W, H))

STRONG_SHADOW = False   # final cut: no dark gradient bands, so text carries a tight extra shadow

def shadowed(L, radius=7, alpha=120, dy=3):
    if STRONG_SHADOW and radius < 12:
        L = _shadow(L, 2.5, 235, 1)
    return _shadow(L, radius, alpha, dy)

def _shadow(L, radius, alpha, dy):
    a = L.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', L.size, (25, 12, 8, 255)); sh.putalpha(a)
    out = Image.new('RGBA', L.size); out.alpha_composite(sh, (0, dy)); out.alpha_composite(L)
    return out

def ease(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

class Layer:
    """RGBA element with timed fade, rise / side slide, pop-scale and wipe-reveal; may register a sound."""
    def __init__(self, img, t0, t1, fin=0.5, fout=0.4, rise=18, dx=0, pop=0.0, wipe=None, wdur=None,
                 sfx=None, sfx_gain=1.0, sfx_at=0.0):
        bb = img.getbbox() or (0, 0, 1, 1)
        bb = (max(0, bb[0] - 2), max(0, bb[1] - 2), min(img.width, bb[2] + 2), min(img.height, bb[3] + 2))
        self.x, self.y = bb[0], bb[1]
        self.img = img.crop(bb)
        a = np.asarray(self.img).astype(np.float32) / 255.0
        self.rgb = a[..., :3]; self.a = a[..., 3:4]
        self.t0, self.t1, self.fin, self.fout, self.rise = t0, t1, fin, fout, rise
        self.dx, self.pop, self.wipe, self.wdur = dx, pop, wipe, wdur or max(fin, 0.6)
        self._sc = {}
        if sfx: SFX.append((t0 + sfx_at, sfx, sfx_gain))
    def state(self, t):
        if t < self.t0 or t >= self.t1: return None
        k = 1.0
        if self.fin > 0: k = min(k, (t - self.t0) / self.fin)
        if self.fout > 0: k = min(k, (self.t1 - t) / self.fout)
        k = max(0.0, min(1.0, k)); k = k * k * (3 - 2 * k)
        e = ease((t - self.t0) / max(self.fin * 1.3, 1e-3))
        return k, e
    def arrays(self, t, e):
        rgb, a = self.rgb, self.a; x, y = self.x, self.y
        if self.pop:
            s = round(1 - self.pop * (1 - e), 3)
            if s != 1.0:
                if s not in self._sc:
                    w0, h0 = self.img.size; w1, h1 = max(1, int(w0 * s)), max(1, int(h0 * s))
                    im = np.asarray(self.img.resize((w1, h1), Image.BILINEAR)).astype(np.float32) / 255.0
                    self._sc[s] = im
                im = self._sc[s]; rgb, a = im[..., :3], im[..., 3:4]
                x += (self.img.width - im.shape[1]) // 2; y += (self.img.height - im.shape[0]) // 2
        if self.wipe:
            p = ease((t - self.t0) / self.wdur) if self.wipe != 'diag' else min(1, (t - self.t0) / self.wdur)
            h, w = a.shape[:2]; soft = 0.18
            if self.wipe == 'l': g = np.linspace(0, 1, w)[None, :, None]
            elif self.wipe == 'd': g = np.linspace(0, 1, h)[:, None, None]
            else: g = (np.linspace(0, 1, w)[None, :] * 0.55 + np.linspace(0, 1, h)[:, None] * 0.45)[..., None]
            m = np.clip((p * (1 + soft) - g) / soft, 0, 1)
            a = a * m
        return rgb, a, x + int(round(self.dx * (1 - e))), y + int(round(self.rise * (1 - e)))

LAYERS = []
def add(*a, **k):
    L = Layer(*a, **k); LAYERS.append(L); return L

def frame(t):
    out = np.zeros((H, W, 4), np.float32)
    for ly in LAYERS:
        st = ly.state(t)
        if not st: continue
        k, e = st
        rgb, a, x0, y0 = ly.arrays(t, e)
        h, w = a.shape[:2]
        xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
        if xb <= xa or yb <= ya: continue
        sa = a[ya - y0:yb - y0, xa - x0:xb - x0] * k
        sr = rgb[ya - y0:yb - y0, xa - x0:xb - x0]
        reg = out[ya:yb, xa:xb]; ra = reg[..., 3:4]
        na = sa + ra * (1 - sa)
        reg[..., :3] = (sr * sa + reg[..., :3] * ra * (1 - sa)) / np.maximum(na, 1e-6)
        reg[..., 3:4] = na
    return (out * 255 + 0.5).astype(np.uint8)

# ---------------- reusable pieces ----------------
def gradient(y0, y1, peak, a):
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)
    prof = np.where(ys < peak, (ys - y0) / max(peak - y0, 1), (y1 - ys) / max(y1 - peak, 1))
    prof = np.clip(prof, 0, 1) ** 1.6 * a
    g[..., 0] = 20; g[..., 1] = 12; g[..., 2] = 8; g[..., 3] = (prof * 255)[:, None].astype(np.uint8)
    return Image.fromarray(g, 'RGBA')

def legibility(t_end, top=(0, 760, 130, 0.40), bottom=(1080, 1640, 1340, 0.36)):
    if top: add(gradient(*top), 0.0, t_end, fin=0.0, fout=0.6, rise=0)
    if bottom: add(gradient(*bottom), 0.0, t_end, fin=0.0, fout=0.6, rise=0)

def wa_icon(d, cx, cy, r, fg=WHITE, bg=VINO):
    """WhatsApp-style mark: speech-bubble circle with a handset."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fg)
    d.polygon([(cx - r * 0.78, cy + r * 0.45), (cx - r * 1.05, cy + r * 1.05), (cx - r * 0.25, cy + r * 0.85)], fill=fg)
    sf = ImageFont.truetype(SYM, int(r * 1.15)); g = '✆'
    bb = d.textbbox((0, 0), g, font=sf); d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), g, font=sf, fill=bg)

def phone_pill(num, y):
    L = canvas(); d = ImageDraw.Draw(L)
    f = cin(40, 800); w = tw(num, f, 1) + 140; h = 88; x0 = W / 2 - w / 2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (245,))
    wa_icon(d, x0 + 50, y + h / 2, 26)
    dtext(d, x0 + 96, y + 17, num, f, WHITE, tr=1, center=False)
    return shadowed(L, 10, 120, 4)

def social_row(y):
    L = canvas(); d = ImageDraw.Draw(L)
    fh = cin(30, 600); total = 3 * 40 + 2 * 12 + 20 + tw(HANDLE, fh); x = W / 2 - total / 2
    for kind in 'fit':
        cx, cy = x + 20, y + 22
        if kind == 'f':
            d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=WHITE)
            ff = cin(32, 900); d.text((cx - 6, cy - 23), 'f', font=ff, fill=VINO)
        elif kind == 'i':
            d.rounded_rectangle((cx - 18, cy - 18, cx + 18, cy + 18), radius=10, outline=WHITE, width=4)
            d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=WHITE, width=4)
            d.ellipse((cx + 8, cy - 13, cx + 13, cy - 8), fill=WHITE)
        else:
            sf = ImageFont.truetype(SYM, 40); bb = d.textbbox((0, 0), '♪', font=sf)
            d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), '♪', font=sf, fill=WHITE)
        x += 52
    d.text((x + 8, y + 4), HANDLE, font=fh, fill=WHITE)
    return shadowed(L, 8, 170, 3)

def logo_parts(width=440, top=300):
    """Imagotipo split into lantern / ESPACIO / INMOBILIARIO bands, positioned on a full canvas."""
    lg = Image.open(os.path.join(LOGO, 't3.png')).convert('RGBA').crop((51, 48, 450, 418))
    s = width / lg.width; lg = lg.resize((width, round(lg.height * s)), Image.LANCZOS)
    x = (W - width) // 2
    cuts = [0, round((296 - 48) * s), round((385 - 48) * s), lg.height]
    parts = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        L = canvas(); L.alpha_composite(lg.crop((0, a, width, b)), (x, top + a)); parts.append(shadowed(L, 10, 150, 4))
    full = canvas(); full.alpha_composite(lg, (x, top))
    return parts, shadowed(full, 10, 150, 4), top + lg.height

def closing(t0, t_end, price_dur=3.4, logo_style='fade'):
    """Price phase, then the Espacio end card: logo, two WhatsApp pills, CTA, socials + handle."""
    A0 = t0; A1 = t0 + price_dur
    def blk(fn):
        L = canvas(); d = ImageDraw.Draw(L); fn(d); return shadowed(L, 10, 200, 3)
    add(blk(lambda d: (dtext(d, W/2, 470, 'CASA EN VENTA', cin(34, 700), WHITE, tr=10),
                       dtext(d, W/2, 515, 'San Miguel Dueñas', scr(96), BEIGE))),
        A0, A1, fin=0.6, fout=0.35, sfx='whoosh', sfx_gain=0.6)
    add(blk(lambda d: (dtext(d, W/2, 680, 'US$285,000', cin(118, 700), WHITE, tr=2),
                       dtext(d, W/2, 838, 'PORTAL DE LAS ROSAS 2', cin(30, 700), BEIGE, tr=8))),
        A0 + 0.35, A1, fin=0.6, fout=0.35, rise=14, pop=0.08, sfx='pop')
    def _specs(d):
        y = 935
        d.line((W/2 - 60, y, W/2 + 60, y), fill=BEIGE, width=3); y += 38
        for t in ['188 m² DE CONSTRUCCIÓN', '8 × 15 m DE TERRENO', '3 HABITACIONES CON BAÑO PRIVADO',
                  'JARDÍN  ·  TERRAZA  ·  PARQUEO']:
            dtext(d, W/2, y, t, cin(32, 600), WHITE, tr=3); y += 60
    add(blk(_specs), A0 + 0.8, A1, fin=0.6, fout=0.35, rise=14, sfx='tick', sfx_gain=0.7)

    B0 = A1 + 0.1
    parts, full, ybot = logo_parts(430, 300)
    if logo_style == 'fade':
        add(full, B0, t_end, fin=0.9, fout=0.01, rise=0, pop=0.08, sfx='shimmer')
    elif logo_style == 'draw':
        add(parts[0], B0, t_end, fin=0.25, fout=0.01, rise=0, wipe='diag', wdur=1.1, sfx='draw')
        add(parts[1], B0 + 0.95, t_end, fin=0.2, fout=0.01, rise=0, wipe='l', wdur=0.55)
        add(parts[2], B0 + 1.25, t_end, fin=0.2, fout=0.01, rise=0, wipe='l', wdur=0.45, sfx='shimmer', sfx_gain=0.7)
    else:  # assemble
        add(parts[0], B0, t_end, fin=0.55, fout=0.01, rise=-90, sfx='whoosh')
        add(parts[1], B0 + 0.2, t_end, fin=0.5, fout=0.01, rise=0, dx=-160)
        add(parts[2], B0 + 0.35, t_end, fin=0.5, fout=0.01, rise=0, dx=160, sfx='pop', sfx_at=0.4)
    tL = B0 + (1.6 if logo_style == 'draw' else 0.9)
    y = ybot + 50
    add(phone_pill('+502 5565-4621', y), tL, t_end, fin=0.45, fout=0.01, rise=0, dx=-60, sfx='pop')
    add(phone_pill('+502 5952-8514', y + 106), tL + 0.3, t_end, fin=0.45, fout=0.01, rise=0, dx=60, sfx='pop')
    add(blk(lambda d: dtext(d, W/2, y + 232, 'AGENDA TU VISITA', cin(40, 800), WHITE, tr=8)),
        tL + 0.65, t_end, fin=0.45, fout=0.01, rise=12, sfx='tick')
    add(social_row(y + 318), tL + 0.95, t_end, fin=0.5, fout=0.01, rise=12, sfx='pop', sfx_gain=0.6)
    return A0, B0

# ---------------- captions ----------------
STOP = set('a al de del el en la las los y o con por para sus su mis mi que se nos una uno un te es esta este esa '
           'sino no solo ya lo le da hoy me u si soy'.split())
SKIP = {'8 metros por 15', 'y 188 metros cuadrados', 'de construcción.'}

def word_starts(words, toks, s0, s1):
    ws = [w for w in words if s0 - 0.15 <= w[1] < s1 - 0.05]
    if len(ws) == len(toks): return [max(s0, w[1]) for w in ws]
    lens = np.array([len(t) + 2 for t in toks], float)
    return list(s0 + (s1 - 0.3 - s0) * np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum())

def captions(tl, VOICE, SUBS, style, transcripts='transcripts.json', skip_clips=()):
    words_db = json.load(open(transcripts))
    vmap = {v[0]: v for v in VOICE}
    for clip, chunks in SUBS.items():
        if clip in skip_clips: continue
        _, a, b, anc, off = vmap[clip]
        base = tl[anc][0] + off - a
        wd = words_db[clip]['words']
        for ci, (txt, s0, s1) in enumerate(chunks):
            if txt in SKIP: continue
            end = s1 + 0.12
            if ci + 1 < len(chunks): end = min(end, chunks[ci + 1][1])
            toks = txt.split(); starts = word_starts(wd, toks, s0, s1)
            if style == 'editorial':
                L = canvas(); d = ImageDraw.Draw(L)
                dtext(d, W / 2, 1430, txt.lower().rstrip('.,'), cin(46, 700), WHITE, tr=1)
                add(shadowed(shadowed(L, 4, 255, 2), 12, 230, 2), base + s0 - 0.05, base + end, fin=0.18, fout=0.15, rise=6)
                continue
            if style == 'kinetic':
                fb, fs, y0, sp_ = cin(56, 800), cin(48, 600), 1300, 16
                key = None
            else:  # 'stack': one big keyword per phrase (beige), the rest small
                fb, fs, y0, sp_ = cin(112, 800), cin(54, 700), 1180, 18
                cands = [i for i, t in enumerate(toks) if re.sub(r'[^\wáéíóúñü]', '', t.lower()) not in STOP]
                nums = [i for i in cands if re.search(r'\d', toks[i])]
                key = (nums or sorted(cands, key=lambda i: -len(toks[i])) or [len(toks) - 1])[0]
            styled = []
            for i, t in enumerate(toks):
                core = re.sub(r'[^\wáéíóúñü-]', '', t.lower())
                if style == 'kinetic':
                    styled.append((t.upper(), fb, WHITE, 0) if core not in STOP else (t.lower(), fs, WHITE, 4))
                else:
                    styled.append((t.upper(), fb, BEIGE, 0) if i == key else (t.lower(), fs, WHITE, 0))
            widths = [tw(t, f) for t, f, _, _ in styled]
            lines = [[]]; cur = 0
            for i, wv in enumerate(widths):
                big = style == 'stack' and i == key
                if lines[-1] and (big or cur + sp_ + wv > 860 or
                                  (style == 'stack' and key is not None and i == key + 1)):
                    lines.append([]); cur = 0
                cur += (sp_ if lines[-1] else 0) + wv; lines[-1].append(i)
            heights = [max((128 if (style == 'stack' and i == key) else 70) for i in ln) for ln in lines]
            y = y0 - sum(heights) / 2
            for ln, lh in zip(lines, heights):
                lw = sum(widths[i] for i in ln) + sp_ * (len(ln) - 1); x = W / 2 - lw / 2
                for i in ln:
                    t, f, col, dy = styled[i]
                    L = canvas(); d = ImageDraw.Draw(L)
                    d.text((x, y + dy + (lh - 70 if (style == 'stack' and i != key) else 0) * 0.5), t, font=f, fill=col)
                    big = style == 'stack' and i == key
                    add(shadowed(L, 6, 225, 2), base + starts[i] - 0.03, base + end,
                        fin=0.16 if not big else 0.22, fout=0.12, rise=10, pop=0.25 if big else 0.0)
                    x += widths[i] + sp_
                y += lh
