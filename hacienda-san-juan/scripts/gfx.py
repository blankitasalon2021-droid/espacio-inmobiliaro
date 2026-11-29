# Graphics toolkit: brand fonts/colours, text images, animated layers, icons, logo animations, end card.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, cv2, math, os, json, re
from collections import deque
from edl import W, H, FPS, ROOT, CX, SAFE_T, SAFE_B, SAFE_L, SAFE_R

BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
FT = ['kern']
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
_fc = {}
def _font(name, size, wght=None):
    k = (name, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(f'{ROOT}/fonts/{name}', size)
        if wght is not None: f.set_variation_by_axes([wght])
        _fc[k] = f
    return _fc[k]
cinzel = lambda s, w=600: _font('Cinzel.ttf', s, w)
script = lambda s: _font('GreatVibes.ttf', s)
mont = lambda s, w=600: _font('Montserrat.ttf', s, w)

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back_out(x, s=1.7):
    x = min(max(x, 0), 1); x -= 1; return x * x * ((s + 1) * x + s) + 1

# ---------------------------------------------------------------- text
def text_w(t, f, tr=0):
    if not tr: return f.getlength(t, features=FT)
    return sum(f.getlength(c, features=FT) for c in t) + tr * (len(t) - 1)

def text_img(t, f, fill=WHITE, tr=0, pad=6):
    """Tight RGBA image of a text run (with optional letter tracking)."""
    w = int(text_w(t, f, tr)) + 2 * pad
    asc, desc = f.getmetrics()
    h = asc + desc + 2 * pad
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    x = pad
    if not tr:
        d.text((x, pad), t, font=f, fill=fill, features=FT)
    else:
        for c in t:
            d.text((x, pad), c, font=f, fill=fill, features=FT); x += f.getlength(c, features=FT) + tr
    return im

def shadow(im, radius=8, alpha=150, dy=3, color=(20, 10, 8)):
    p = radius * 2 + abs(dy)
    big = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p))
    big.alpha_composite(im, (p, p))
    a = big.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', big.size, color + (255,)); sh.putalpha(a)
    # tight contour shadow so thin/beige text stays legible on bright skies and walls
    a2 = big.split()[3].filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(max(1.5, radius / 4)))
    a2 = a2.point(lambda v: min(255, v * min(255, alpha + 40) // 255))
    sh2 = Image.new('RGBA', big.size, color + (255,)); sh2.putalpha(a2)
    out = Image.new('RGBA', big.size); out.alpha_composite(sh, (0, dy)); out.alpha_composite(sh2, (0, 1)); out.alpha_composite(big)
    out.off = p            # offset of the original image inside
    return out

# ---------------------------------------------------------------- layers
class Layer:
    """Static RGBA patch with an entrance/exit animation.
    anim: rise | pop | slide_l | slide_r | slide_d | fade | zoom_out"""
    def __init__(self, im, x, y, t0, t1, fin=0.45, fout=0.35, anim='rise', dist=24, sfx=None, behind=False, rot=0.0):
        off = getattr(im, 'off', 0)
        self.im = im
        a = np.asarray(im).astype(np.float32) / 255.0
        self.rgb = a[..., :3].copy(); self.a = a[..., 3:4].copy()
        self.x, self.y = x - off, y - off
        self.t0, self.t1, self.fin, self.fout = t0, t1, fin, fout
        self.anim, self.dist, self.sfx, self.behind, self.rot = anim, dist, sfx, behind, rot

    def state(self, t):
        if t < self.t0 or t >= self.t1: return None
        pin = (t - self.t0) / self.fin if self.fin > 0 else 1.0
        pout = (self.t1 - t) / self.fout if self.fout > 0 else 1.0
        k = ease_io(min(1.0, pin, pout))
        e = ease_out(pin); dx = dy = 0; sc = 1.0
        if self.anim == 'rise': dy = self.dist * (1 - e)
        elif self.anim == 'slide_l': dx = -self.dist * (1 - e)
        elif self.anim == 'slide_r': dx = self.dist * (1 - e)
        elif self.anim == 'slide_d': dy = -self.dist * (1 - e)
        elif self.anim == 'pop':
            sc = 0.55 + 0.45 * back_out(min(1, pin * 1.0)); k = min(1.0, pin * 2.5, pout); k = ease_io(k)
        elif self.anim == 'zoom_out': sc = 1 + 0.12 * (1 - e)
        return k, dx, dy, sc

    def patches(self, t):
        st = self.state(t)
        if st is None: return []
        k, dx, dy, sc = st
        if k <= 0.002: return []
        rgb, a = self.rgb, self.a
        x, y = self.x + dx, self.y + dy
        if abs(sc - 1) > 1e-3 or self.rot:
            h, w = a.shape[:2]
            M = cv2.getRotationMatrix2D((w / 2, h / 2), self.rot, sc)
            pm = np.dstack([rgb * a, a])
            pm = cv2.warpAffine(pm, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            a = pm[..., 3:4]; rgb = pm[..., :3] / np.maximum(a, 1e-6)
        return [(rgb, a * k, int(round(x)), int(round(y)))]

class FnLayer:
    """Layer whose patches are produced by a function of time."""
    def __init__(self, fn, t0, t1, sfx=None, behind=False):
        self.fn, self.t0, self.t1, self.sfx, self.behind = fn, t0, t1, sfx, behind
    def patches(self, t):
        if t < self.t0 or t >= self.t1: return []
        return self.fn(t)

def composite(base, layers, t, behind=None):
    """base: float32 HxWx3 in 0..1, modified in place."""
    for ly in layers:
        if behind is not None and getattr(ly, 'behind', False) != behind: continue
        for rgb, a, x, y in ly.patches(t):
            h, w = a.shape[:2]
            x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
            if x1 <= x0 or y1 <= y0: continue
            sa = a[y0 - y:y1 - y, x0 - x:x1 - x]; sr = rgb[y0 - y:y1 - y, x0 - x:x1 - x]
            reg = base[y0:y1, x0:x1]
            reg *= (1 - sa); reg += sr * sa
    return base

def place_center(im, cx, cy):
    off = getattr(im, 'off', 0)
    return int(cx - (im.width - 2 * off) / 2), int(cy - (im.height - 2 * off) / 2)

# ---------------------------------------------------------------- icons
def icon_check(size=64, ring=BEIGE, mark=VINO):
    s = size * 4
    im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ring)
    d.line([(s * .27, s * .52), (s * .44, s * .69), (s * .74, s * .34)], fill=mark, width=int(s * .1), joint='curve')
    return im.resize((size, size), Image.LANCZOS)

def icon_pin(size=110, fill=VINO, dot=WHITE):
    s = size * 4
    im = Image.new('RGBA', (s, int(s * 1.35))); d = ImageDraw.Draw(im)
    r = s / 2
    d.ellipse((0, 0, s, s), fill=fill)
    d.polygon([(s * .12, r * 1.35), (s * .88, r * 1.35), (r, s * 1.33)], fill=fill)
    d.ellipse((r - s * .18, r - s * .18, r + s * .18, r + s * .18), fill=dot)
    return im.resize((size, int(size * 1.35)), Image.LANCZOS)

def icon_whatsapp(size=70):
    s = size * 4
    im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=WHITE)
    c = s / 2; r = s * .30; lw = int(s * .055)
    d.ellipse((c - r, c - r, c + r, c + r), outline=VINO, width=lw)
    d.polygon([(c - r * .72, c + r * .55), (c - r * 1.05, c + r * 1.12), (c - r * .25, c + r * .9)], fill=VINO)
    d.ellipse((c - r + lw, c - r + lw, c + r - lw, c + r - lw), fill=WHITE)
    d.polygon([(c - r * .62, c + r * .62), (c - r * .78, c + r * .95), (c - r * .40, c + r * .80)], fill=WHITE)
    # handset
    hs = Image.new('RGBA', (s, s)); hd = ImageDraw.Draw(hs)
    hw = r * .34
    hd.rounded_rectangle((c - hw / 2, c - r * .62, c + hw / 2, c + r * .62), radius=hw / 2, fill=VINO)
    hd.rounded_rectangle((c - hw * 1.0, c - r * .62, c + hw * .5, c - r * .30), radius=hw / 3, fill=VINO)
    hd.rounded_rectangle((c - hw * .5, c + r * .30, c + hw * 1.0, c + r * .62), radius=hw / 3, fill=VINO)
    hs = hs.rotate(40, center=(c, c), resample=Image.BICUBIC)
    im.alpha_composite(hs)
    return im.resize((size, size), Image.LANCZOS)

def icon_social(kind, size=46, col=WHITE):
    s = size * 4
    im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
    if kind == 'fb':
        d.ellipse((0, 0, s - 1, s - 1), fill=col)
        f = mont(int(s * .78), 800); bb = d.textbbox((0, 0), 'f', font=f)
        d.text((s / 2 - (bb[0] + bb[2]) / 2 + s * .03, s * .56 - (bb[1] + bb[3]) / 2), 'f', font=f, fill=VINO)
    elif kind == 'ig':
        lw = int(s * .09)
        d.rounded_rectangle((lw / 2, lw / 2, s - lw / 2, s - lw / 2), radius=s * .28, outline=col, width=lw)
        d.ellipse((s * .29, s * .29, s * .71, s * .71), outline=col, width=lw)
        d.ellipse((s * .70, s * .17, s * .82, s * .29), fill=col)
    else:  # tiktok note
        lw = s * .16
        d.rounded_rectangle((s * .44, s * .05, s * .44 + lw, s * .72), radius=lw / 3, fill=col)
        d.ellipse((s * .14, s * .52, s * .58, s * .96), fill=col)
        d.ellipse((s * .29, s * .67, s * .43, s * .81), fill=(0, 0, 0, 0))
        d.pieslice((s * .44, -s * .30, s * .98, s * .36), 90, 180, fill=col)
        d.pieslice((s * .44 + lw, -s * .30 + lw, s * .98 - lw * .2, s * .36 - lw * .9), 90, 180, fill=(0, 0, 0, 0))
    return im.resize((size, size), Image.LANCZOS)

def rounded_photo(frame_rgb, w, h, radius=36, border=6):
    """Rounded photo card (with thin white border) from an RGB uint8 frame (center-cropped)."""
    fh, fw = frame_rgb.shape[:2]
    r = max(w / fw, h / fh)
    img = cv2.resize(frame_rgb, (int(fw * r + 1), int(fh * r + 1)), interpolation=cv2.INTER_AREA)
    y0 = (img.shape[0] - h) // 2; x0 = (img.shape[1] - w) // 2
    img = Image.fromarray(img[y0:y0 + h, x0:x0 + w])
    card = Image.new('RGBA', (w + 2 * border, h + 2 * border))
    m = Image.new('L', card.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=radius + border, fill=255)
    card.paste(Image.new('RGBA', card.size, WHITE + (255,)), (0, 0), m)
    m2 = Image.new('L', (w, h)); ImageDraw.Draw(m2).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    card.paste(img, (border, border), m2)
    return card

# ---------------------------------------------------------------- logo
LOGO = Image.open(f'{ROOT}/logo/t3.png').convert('RGBA')
LOGO_BOX = (51, 48, 450, 418)          # content bbox
LOGO_BANDS = {'farol': (48, 294), 'espacio': (296, 377), 'inmob': (390, 419)}
def logo_scaled(width):
    im = LOGO.crop(LOGO_BOX)
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS), width / im.width

def logo_parts(width):
    """Returns {part: (rgba image, x_offset, y_offset)} in the scaled logo's coordinates."""
    full, k = logo_scaled(width)
    parts = {}
    for name, (a, b) in LOGO_BANDS.items():
        y0 = round((a - LOGO_BOX[1]) * k); y1 = round((b - LOGO_BOX[1]) * k)
        y0 = max(0, y0); y1 = min(full.height, y1)
        parts[name] = (full.crop((0, y0, full.width, y1)), 0, y0)
    return full, parts

def draw_order(alpha):
    """Geodesic 'pen' order (0..1) over each connected stroke of a mask — used to draw the farol line by line."""
    m = alpha > 40
    h, w = m.shape
    order = np.full((h, w), -1.0, np.float32)
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)
    comps = []
    for c in range(1, n):
        ys, xs = np.where(lab == c)
        if len(ys) < 15: order[ys, xs] = 0.0; continue
        comps.append((len(ys), c, ys, xs))
    comps.sort(key=lambda z: -z[0])
    for size, c, ys, xs in comps:
        # seed: the stroke end furthest from the component centroid (spiral tip / line end)
        cy, cx = ys.mean(), xs.mean()
        i0 = np.argmax((ys - cy) ** 2 + (xs - cx) ** 2)
        dist = {(ys[i0], xs[i0]): 0}; q = deque([(ys[i0], xs[i0])])
        member = lab == c
        while q:
            y, x = q.popleft(); dd = dist[(y, x)] + 1
            for yy in (y - 1, y, y + 1):
                for xx in (x - 1, x, x + 1):
                    if 0 <= yy < h and 0 <= xx < w and member[yy, xx] and (yy, xx) not in dist:
                        dist[(yy, xx)] = dd; q.append((yy, xx))
        mx = max(dist.values()) or 1
        for (y, x), v in dist.items(): order[y, x] = v / mx
    order[order < 0] = 0
    return order

# ---------------------------------------------------------------- end card
PHONES = ['+502 5565-4621', '+502 5952-8514']
HANDLE = '@espacioinmobiliarioantigua'

def endcard_layers(t0, t1, logo_mode, cta='AGENDA TU VISITA', events=None):
    """Brand end card. logo_mode: 'fade' (fundido + zoom), 'build' (se arma), 'draw' (se dibuja)."""
    L = []
    LW = 440
    full, parts = logo_parts(LW)
    lx = W // 2 - LW // 2; ly = 300
    lh = full.height
    T_LOGO_END = t0 + {'fade': 1.1, 'build': 1.5, 'draw': 2.4}[logo_mode]

    sh_full = shadow(full, 10, 140, 4)
    if logo_mode == 'fade':
        L.append(Layer(sh_full, lx, ly, t0 + 0.15, t1, fin=1.0, fout=0.01, anim='zoom_out', sfx='bloom'))
    elif logo_mode == 'build':
        specs = [('farol', 'slide_d', 260, 0.0), ('espacio', 'slide_l', 380, 0.35), ('inmob', 'slide_r', 380, 0.6)]
        for name, anim, dist, dt in specs:
            im, ox, oy = parts[name]
            L.append(Layer(shadow(im, 10, 140, 4), lx + ox, ly + oy, t0 + 0.15 + dt, t1, fin=0.6, fout=0.01,
                           anim=anim, dist=dist, sfx='swoosh'))
    else:  # draw
        im, ox, oy = parts['farol']
        a = np.asarray(im)[..., 3].astype(np.float32) / 255
        order = draw_order(np.asarray(im)[..., 3])
        rgb = np.asarray(im)[..., :3].astype(np.float32) / 255
        # shadow of farol (fades in with drawing)
        shf = shadow(im, 10, 140, 4); sha = np.asarray(shf).astype(np.float32) / 255
        so = shf.off
        D0, D1 = t0 + 0.15, t0 + 1.55
        def fn(t):
            p = (t - D0) / (D1 - D0)
            if p <= 0: return []
            p = min(1.0, p)
            reveal = np.clip((p * 1.08 - order) / 0.06, 0, 1)
            al = (a * reveal)[..., None]
            out = [(sha[..., :3], sha[..., 3:4] * ease_io(p) * 0.9, lx + ox - so, ly + oy - so), (rgb, al, lx + ox, ly + oy)]
            # glowing pen tip
            return out
        L.append(FnLayer(fn, t0 + 0.15, t1, sfx='draw'))
        # text letters reveal left->right (one by one)
        for name, dt in (('espacio', 1.45), ('inmob', 1.8)):
            im2, ox2, oy2 = parts[name]
            a2 = np.asarray(im2).astype(np.float32) / 255
            cols = np.where(a2[..., 3].max(0) > 0.1)[0]
            c0, c1 = cols.min(), cols.max()
            def fn2(t, a2=a2, ox2=ox2, oy2=oy2, dt=dt, c0=c0, c1=c1):
                p = (t - t0 - dt) / 0.55
                if p <= 0: return []
                p = min(1, p)
                xx = np.arange(a2.shape[1])
                rv = np.clip(((c0 + (c1 - c0) * p * 1.1) - xx) / 18, 0, 1)[None, :, None]
                return [(a2[..., :3], a2[..., 3:4] * rv, lx + ox2, ly + oy2)]
            L.append(FnLayer(fn2, t0 + dt, t1, sfx='shimmer'))

    # pills
    y = ly + lh + 70
    fnum = mont(44, 700)
    for i, num in enumerate(PHONES):
        pw, ph = 600, 104
        im = Image.new('RGBA', (pw, ph)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=VINO + (255,))
        ic = icon_whatsapp(74); im.alpha_composite(ic, (15, (ph - 74) // 2))
        tx = 15 + 74 + 30
        tw_ = text_w(num, fnum, 1)
        tx = tx + (pw - tx - 30 - tw_) / 2
        bb = d.textbbox((0, 0), num, font=fnum)
        ImageDraw.Draw(im).text((tx, ph / 2 - (bb[1] + bb[3]) / 2), num, font=fnum, fill=WHITE)
        L.append(Layer(shadow(im, 12, 120, 5), W // 2 - pw // 2, y, T_LOGO_END + 0.1 + 0.35 * i, t1, fin=0.5, fout=0.01,
                       anim='pop', sfx='pop'))
        y += ph + 26
    # CTA
    y += 34
    cta_im = shadow(text_img(cta, cinzel(48, 700), WHITE, tr=7), 8, 170, 3)
    x, _ = place_center(cta_im, W / 2, 0)
    L.append(Layer(cta_im, x, y, T_LOGO_END + 0.95, t1, fin=0.5, fout=0.01, anim='rise', dist=26, sfx='swish'))
    y += 100
    # socials
    fh = mont(31, 600)
    icons = [icon_social(k, 46) for k in ('fb', 'ig', 'tt')]
    hw = text_w(HANDLE, fh)
    total = 3 * 46 + 2 * 16 + 22 + hw
    row = Image.new('RGBA', (int(total) + 4, 60)); d = ImageDraw.Draw(row)
    x = 0
    for ic in icons: row.alpha_composite(ic, (int(x), 7)); x += 46 + 16
    x += 6
    bb = d.textbbox((0, 0), HANDLE, font=fh)
    d.text((x, 30 - (bb[1] + bb[3]) / 2), HANDLE, font=fh, fill=WHITE)
    row = shadow(row, 7, 170, 3)
    L.append(Layer(row, W // 2 - int(total) // 2, y, T_LOGO_END + 1.35, t1, fin=0.5, fout=0.01, anim='rise', dist=20,
                   sfx='tick'))
    return L

# ---------------------------------------------------------------- captions
TR = json.load(open(f'{ROOT}/transcripts.json'))
STOP = set('a al de del el en la las los y o con por para su sus que se le un una te es esta este lo hoy mira soy'.split())

def word_starts(clip, toks, s0, s1):
    ws = [w for seg in TR[clip] for w in seg['w'] if s0 - 0.15 <= w[0] < s1 - 0.02]
    if len(ws) == len(toks):
        return [max(s0, w[0]) for w in ws]
    lens = np.array([len(t) + 2 for t in toks], float)
    return list(s0 + (s1 - 0.25 - s0) * np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum())

def caption_layers(style, y_base=1300, hide=()):
    """style: 'elegant' (chunk fades), 'pop' (word by word, keywords beige), 'karaoke' (active word turns beige)."""
    from edl import SUBS, VOICE
    vs = {c: (a, t0) for c, a, b, t0 in VOICE}
    L = []
    for ci, (clip, txt, s0, s1) in enumerate(SUBS):
        a, tv = vs[clip]; off = tv - a
        T0, T1 = s0 + off, s1 + off
        if any(h0 <= T0 < h1 for h0, h1 in hide): continue
        nxt = SUBS[ci + 1] if ci + 1 < len(SUBS) else None
        end = T1 + 0.25
        if nxt:
            na, ntv = vs[nxt[0]]; nT0 = nxt[2] + ntv - na
            end = min(end, nT0 - 0.02) if nT0 - T1 < 0.6 else end
        toks = txt.split()
        starts = [s + off for s in word_starts(clip, toks, s0, s1)]
        if style == 'elegant':
            f = cinzel(50, 600)
            im = shadow(text_img(txt.upper(), f, WHITE, tr=2), 7, 200, 2)
            if im.width - 2 * im.off > SAFE_R - SAFE_L:
                f = cinzel(int(50 * (SAFE_R - SAFE_L - 10) / (im.width - 2 * im.off)), 600)
                im = shadow(text_img(txt.upper(), f, WHITE, tr=2), 7, 200, 2)
            x, y = place_center(im, CX, y_base)
            L.append(Layer(im, x, y, T0 - 0.05, end, fin=0.25, fout=0.2, anim='rise', dist=12))
            continue
        # word layout (wrap within safe width)
        fb = cinzel(58 if style == 'pop' else 54, 800 if style == 'pop' else 700)
        imgs = []
        for tk in toks:
            core = re.sub(r'[^\wáéíóúñü×]', '', tk.lower())
            key = core not in STOP and len(core) > 3
            col = BEIGE if (style == 'pop' and key) else WHITE
            imgs.append((text_img(tk.upper(), fb, col, tr=1, pad=4), text_img(tk.upper(), fb, BEIGE, tr=1, pad=4), key))
        sp = 16; maxw = SAFE_R - SAFE_L
        lines = [[]]; cur = 0
        for i, (im, _, _) in enumerate(imgs):
            if lines[-1] and cur + sp + im.width > maxw: lines.append([]); cur = 0
            cur += (sp if lines[-1] else 0) + im.width; lines[-1].append(i)
        lh = imgs[0][0].height + 4
        y = y_base - (len(lines) - 1) * lh // 2
        for li, line in enumerate(lines):
            lw = sum(imgs[i][0].width for i in line) + sp * (len(line) - 1)
            x = CX - lw / 2
            for i in line:
                im, im_hi, key = imgs[i]
                ws = starts[i]
                if style == 'pop':
                    L.append(Layer(shadow(im, 6, 220, 2), int(x), int(y), ws - 0.04, end, fin=0.18, fout=0.12, anim='pop'))
                else:  # karaoke: whole chunk visible, active word beige
                    L.append(Layer(shadow(im, 6, 220, 2), int(x), int(y), T0 - 0.05, end, fin=0.2, fout=0.15, anim='rise', dist=10))
                    we = starts[i + 1] if i + 1 < len(starts) else T1
                    L.append(Layer(im_hi, int(x), int(y), ws, max(we, ws + 0.15), fin=0.06, fout=0.1, anim='fade'))
                x += im.width + sp
            y += lh
    return L
