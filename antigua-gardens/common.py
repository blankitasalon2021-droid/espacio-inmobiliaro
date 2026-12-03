# Motor de edición compartido — Residencia Antigua Gardens (Espacio Inmobiliario)
# Video: segmentos graduados por ffmpeg -> transiciones, movimiento y gráficos en Python (OpenCV/PIL) -> H.264.
# Audio: voz limpia + efectos sintetizados + música original, masterizado a -14 LUFS.
import numpy as np, subprocess, json, math, os, cv2, wave, re
from collections import deque
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 48000
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
WORDS = json.load(open(f'{ROOT}/words.json'))
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# ---------------------------------------------------------------- tipografía
def _font(name, size, w=None):
    f = ImageFont.truetype(f'{ROOT}/fonts/{name}', size)
    if w: f.set_variation_by_axes([w])
    return f
cinzel = lambda s, w=500: _font('Cinzel.ttf', s, w)
script = lambda s: _font('GreatVibes.ttf', s)
mont = lambda s, w=600: _font('Montserrat.ttf', s, w)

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

def shadowed(L, radius=8, alpha=170, dy=3):
    a = L.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', L.size, (20, 8, 6, 255)); sh.putalpha(a)
    out = Image.new('RGBA', L.size); out.alpha_composite(sh, (0, dy)); out.alpha_composite(L)
    return out

def ease_out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def ease_io(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def ease_back(u):
    u = min(max(u, 0), 1); c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2

# ---------------------------------------------------------------- capas animadas
def to_layer_arrays(img):
    bb = img.getbbox() or (0, 0, 1, 1)
    a = np.asarray(img.crop(bb)).astype(np.float32)
    return a[..., :3], a[..., 3:4] / 255.0, bb[0], bb[1]

class Layer:
    """Imagen RGBA a pantalla completa con entrada/salida animada."""
    def __init__(self, img, t0, t1, fin=0.45, fout=0.35, anim='rise', rise=22, dx=0, sfx=None):
        self.rgb, self.a, self.x, self.y = to_layer_arrays(img)
        self.t0, self.t1, self.fin, self.fout, self.anim, self.rise, self.dx = t0, t1, fin, fout, anim, rise, dx
        self.sfx = sfx  # (tipo, ganancia) al entrar
    def render(self, t):
        if t < self.t0 or t >= self.t1: return None
        u = (t - self.t0) / max(self.fin, 1e-3)
        k = min(1.0, u)
        if self.fout > 0: k = min(k, (self.t1 - t) / self.fout)
        k = ease_io(max(0.0, min(1.0, k)))
        rgb, a, x, y = self.rgb, self.a * k, self.x, self.y
        if self.anim == 'rise':
            y += int(round(self.rise * (1 - ease_out(u))))
        elif self.anim == 'slide':
            x += int(round(self.dx * (1 - ease_out(u))))
        elif self.anim in ('pop', 'zoom'):
            s = (0.55 + 0.45 * ease_back(u)) if self.anim == 'pop' else (0.9 + 0.1 * ease_out(u * 0.6))
            if abs(s - 1) > 1e-3:
                h, w = a.shape[:2]; nw, nh = max(1, int(w * s)), max(1, int(h * s))
                rgb = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
                a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_LINEAR)[..., None]
                x += (w - nw) // 2; y += (h - nh) // 2
        return rgb, a, x, y

class Dyn:
    """Capa calculada cuadro a cuadro: fn(t) -> (rgb, a, x, y) o None."""
    def __init__(self, fn, t0, t1, sfx=None): self.fn, self.t0, self.t1, self.sfx = fn, t0, t1, sfx
    def render(self, t):
        if t < self.t0 or t >= self.t1: return None
        return self.fn(t)

def blit(frame, rgb, a, x, y):
    h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sa = a[y0 - y:y1 - y, x0 - x:x1 - x]; sr = rgb[y0 - y:y1 - y, x0 - x:x1 - x]
    reg = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (reg * (1 - sa) + sr * sa + 0.5).astype(np.uint8)

def letters(text, f, cx, y, t0, t1, per=0.06, fill=WHITE, tr=0, sh=(8, 190, 3), fin=0.22, rise=14, sfx=None):
    """Letras que aparecen una a una."""
    out = []; x = cx - tw(text, f, tr) / 2
    for i, c in enumerate(text):
        if c != ' ':
            L = canvas(); ImageDraw.Draw(L).text((x, y), c, font=f, fill=fill)
            out.append(Layer(shadowed(L, *sh), t0 + i * per, t1, fin=fin, fout=0.3, rise=rise,
                             sfx=sfx if i == 0 else None))
        x += f.getlength(c) + tr
    return out

# ---------------------------------------------------------------- voz y subtítulos
DISP = {
    '2504': ['Pasa,', 'te', 'la', 'enseño.'],
    '2517': ['Ahora,', 'arriba.'],
    '2521': ['4', 'habitaciones,', 'todas', 'con', 'su', 'baño', 'privado.'],
    '2528': ['Y', 'además', 'dos', 'son', 'máster', 'con', 'walk-in', '', 'closet.'],
    '2541': ['¿Te', 'imaginas', 'tomarte', 'el', 'café', 'todas', 'las', 'mañanas', 'con', 'esta', 'vista?'],
    '2546': ['200', 'm²', 'de', 'terreno,', '275', 'm²', 'de', 'construcción', 'en', '$397', 'mil', 'dólares.',
             'Escríbeme', 'y', 'te', 'agendo', 'una', 'visita.', 'Soy', 'Blanca', 'Oliva', 'de', 'Espacio', 'Inmobiliario.'],
}

def words(clip):
    ws = [list(w) for w in WORDS[clip]]
    if clip in DISP:
        d = DISP[clip]; ws = ws[:len(d)]; out = []
        for w, t in zip(ws, d):
            if t == '': out[-1][2] = w[2]
            else: out.append([t, w[1], w[2]])
        return out
    return ws

def line_range(clip, i0=0, i1=None):
    ws = words(clip)[i0:i1]
    return max(0.0, ws[0][1] - 0.15), ws[-1][2] + 0.35

def norm_word(w): return re.sub(r'[^\wáéíóúñü$²]', '', w.lower())

# ---------------------------------------------------------------- gradación de color
STYLE = {'grade': 'classic', 'voice': 'classic', 'vivid': False}
_GR = {}
def grade(src):
    if src in _GR: return _GR[src]
    if STYLE['grade'] == 'airy': return grade_airy(src)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/norm/IMG_{src}.mov', '-vf', 'fps=2,scale=108:192',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    med = np.median(a.mean(1)); m = a.mean(0)
    night = src == '2609'
    tgt = 120 if night else 150
    g = math.log(max(med, 5) / 255) / math.log(tgt / 255); g = 1 + (g - 1) * 0.7
    g = min(max(g, 0.88), 1.25)
    warm = m[2] / max(m[0], 1)
    rr, bb = (1.0, 1.0)
    if warm > 0.98 and not night: rr, bb = 1.02, 0.97     # interiores fríos -> un toque cálido
    sat = 1.05 if night else 1.13
    f = (f"colorchannelmixer=rr={rr}:bb={bb},eq=gamma={g:.3f}:saturation={sat}:contrast=1.06,"
         f"curves=master='0/0 0.12/0.10 0.5/0.52 0.88/0.90 1/0.985'")
    _GR[src] = f; return f

# ---------------------------------------------------------------- lectura de segmentos
class Reader:
    def __init__(self, s):
        self.s = s; self.n = 0; self.last = None; self.p = None; self.frames = None
        if s['src'] == 'GRAD':
            self.frames = [grad_bg()]
            return
        src = f"{ROOT}/norm/IMG_{s['src']}.mov"
        vf = []
        if s.get('freeze'):
            cmd = ['-ss', str(s['ss']), '-i', src, '-frames:v', '1']
        else:
            sp = s.get('speed', 1.0); sd = s['dur'] * sp + 0.4
            cmd = ['-ss', str(s['ss']), '-t', f'{sd:.3f}', '-i', src]
            if s.get('rev'): vf += [f'fps={FPS / sp:.4f}', 'reverse']
            vf.append(f'setpts=(PTS-STARTPTS)/{sp}')
            vf.append(f'fps={FPS}')
        vf.append(grade(s['src']))
        if s.get('blur'): vf.append(f"gblur=sigma={s['blur']},eq=brightness=-0.03")
        vf.append('format=rgb24')
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error'] + cmd + ['-vf', ','.join(vf), '-f', 'rawvideo', '-'],
                                  stdout=subprocess.PIPE)
        if s.get('freeze'):
            self.frames = [self._read()]; self.p.wait()

    def _read(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return None
        return np.frombuffer(b, np.uint8).reshape(H, W, 3)

    def get(self, i):
        if self.frames is not None: return self.frames[0]
        while self.n <= i:
            f = self._read()
            if f is None: break
            self.last = f; self.n += 1
        return self.last

    def close(self):
        if self.p and self.p.poll() is None: self.p.kill()

def grad_bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    top = np.array([120, 38, 33]); bot = np.array([34, 9, 8])
    g = top * (1 - y[..., None]) + bot * y[..., None]
    r = np.sqrt(x ** 2 + ((y - 0.38) * 1.6) ** 2)
    g = g * (1 + 0.28 * np.exp(-r[..., None] ** 2 * 2.2))
    g += np.random.default_rng(1).normal(0, 2.0, (H, W, 1))
    return np.clip(g, 0, 255).astype(np.uint8)

def move(img, s, t_local):
    """Movimiento de cámara: zoom suave (z0->z1) hacia un punto (cx, cy)."""
    z0, z1 = s.get('zoom', (1.0, 1.05)); u = t_local / max(s['dur'], 1e-3)
    z = z0 + (z1 - z0) * (ease_io(u) if s.get('ease') else u)
    if s.get('punch'):   # golpe de zoom
        tp, amt = s['punch']
        if t_local >= tp: z *= 1 + amt * ease_out((t_local - tp) / 0.35)
    if abs(z - 1) < 1e-3: return img
    cx, cy = s.get('cx', 0.5) * W, s.get('cy', 0.5) * H
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def scale_img(img, z, ang=0.0):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, z)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- transiciones
def transition(kind, A, B, p):
    p = min(max(p, 0.0), 1.0)
    if kind == 'fade':
        return cv2.addWeighted(A, 1 - p, B, p, 0)
    if kind == 'flash':
        base = A if p < 0.5 else B
        w = math.sin(math.pi * p) ** 1.4
        return cv2.addWeighted(base, 1 - w, np.full_like(base, 255), w, 0)
    if kind == 'whip':
        e = ease_io(p); s = int(e * W)
        out = np.empty_like(A)
        out[:, :W - s] = A[:, s:]; out[:, W - s:] = B[:, :s]
        k = int(1 + 150 * math.sin(math.pi * p))
        return cv2.blur(out, (k, 1)) if k > 2 else out
    if kind == 'zoom':
        if p < 0.5: img, z = A, 1 + (p / 0.5) ** 2 * 0.9
        else: img, z = B, 1 + ((1 - p) / 0.5) ** 2 * 0.9
        v = math.sin(math.pi * p)
        acc = np.zeros(img.shape, np.float32)
        n = 5
        for i in range(n): acc += scale_img(img, z * (1 + 0.035 * v * i))
        return (acc / n).astype(np.uint8)
    if kind == 'twirl':
        if p < 0.5: img, ang, z = A, -40 * (p / 0.5) ** 2, 1 + 0.6 * (p / 0.5) ** 2
        else: img, ang, z = B, 40 * ((1 - p) / 0.5) ** 2, 1 + 0.6 * ((1 - p) / 0.5) ** 2
        out = scale_img(img, z, ang)
        k = int(1 + 40 * math.sin(math.pi * p))
        return cv2.blur(out, (k, k)) if k > 2 else out
    raise ValueError(kind)

def timeline(SEGS):
    t = 0.0
    for s in SEGS:
        tin = s.get('tin', ('cut', 0))
        s['start'] = t - tin[1]; s['end'] = s['start'] + s['dur']; t = s['end']
    return t

# ---------------------------------------------------------------- tarjeta final
LOGO = Image.open(f'{ROOT}/logo_imagotipo.png').convert('RGBA').crop((51, 48, 450, 418))

def logo_img(width=430):
    h = round(LOGO.height * width / LOGO.width)
    return LOGO.resize((width, h), Image.LANCZOS)

def wa_icon(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
    rr = r * 0.62; wd = max(3, int(r * 0.12))
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=VINO, width=wd)
    d.polygon([(cx - rr * 0.78, cy + rr * 0.45), (cx - rr * 1.02, cy + rr * 1.05), (cx - rr * 0.38, cy + rr * 0.86)], fill=VINO)
    # auricular
    hr = rr * 0.42
    d.arc((cx - hr, cy - hr, cx + hr, cy + hr), 100, 260, fill=VINO, width=max(3, int(r * 0.16)))
    for ang in (100, 260):
        a = math.radians(ang); px, py = cx + hr * math.cos(a), cy + hr * math.sin(a); q = r * 0.1
        d.ellipse((px - q, py - q, px + q, py + q), fill=VINO)

def pill_img(num, y):
    L = canvas(); d = ImageDraw.Draw(L)
    f = mont(44, 800); h = 104; w = tw(num, f, 1) + 170; x0 = W / 2 - w / 2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (255,))
    wa_icon(d, x0 + 56, y + h / 2, 36)
    dtext(d, x0 + 112, y + 24, num, f, WHITE, tr=1, center=False)
    return shadowed(L, 14, 120, 5)

def social_img(y):
    L = canvas(); d = ImageDraw.Draw(L)
    handle = '@espacioinmobiliarioantigua'; fh = mont(34, 600)
    total = 3 * 46 + 2 * 16 + 22 + tw(handle, fh); x = W / 2 - total / 2
    for kind in 'fit':
        cx, cy = x + 23, y + 24
        if kind == 'f':
            d.rounded_rectangle((cx - 21, cy - 21, cx + 21, cy + 21), radius=9, fill=WHITE)
            ff = mont(36, 800); d.text((cx - 6, cy - 23), 'f', font=ff, fill=VINO)
        elif kind == 'i':
            d.rounded_rectangle((cx - 20, cy - 20, cx + 20, cy + 20), radius=11, outline=WHITE, width=4)
            d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), outline=WHITE, width=4)
            d.ellipse((cx + 9, cy - 15, cx + 15, cy - 9), fill=WHITE)
        else:  # TikTok (nota)
            d.line((cx + 3, cy - 20, cx + 3, cy + 9), fill=WHITE, width=7)
            d.ellipse((cx - 15, cy + 1, cx + 5, cy + 21), outline=WHITE, width=7)
            d.arc((cx + 3, cy - 32, cx + 25, cy - 8), 90, 180, fill=WHITE, width=7)
        x += 46 + 16
    d.text((x + 6, y + 2), handle, font=fh, fill=WHITE)
    return shadowed(shadowed(L, 4, 255, 2), 14, 240, 3)

def _logo_parts(width):
    img = logo_img(width); a = np.asarray(img)[..., 3]
    split = int(round((294 - 48 + 2) * width / LOGO.width))   # fila que separa farol y texto
    return img, a, split

def logo_draw_layer(t0, x, y, width, dur=2.0):
    """El farol y la espiral se trazan solos (orden geodésico a lo largo del trazo); luego entra el texto."""
    img, a, split = _logo_parts(width)
    rgba = np.asarray(img).astype(np.float32)
    mask = a[:split] > 0
    n_lab, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    order = np.full(mask.shape, np.inf, np.float32); base = 0.0
    comps = sorted(range(1, n_lab), key=lambda c: np.where(lab == c)[1].min())
    for c in comps:
        ys, xs = np.where(lab == c)
        if len(ys) < 15: order[ys, xs] = base; continue
        i0 = np.argmin(xs * 1.0 - ys * 0.2)
        q = deque([(ys[i0], xs[i0])]); dist = {(ys[i0], xs[i0]): 0}
        while q:
            py, px = q.popleft(); dd = dist[(py, px)]
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    ny, nx = py + oy, px + ox
                    if 0 <= ny < split and 0 <= nx < mask.shape[1] and lab[ny, nx] == c and (ny, nx) not in dist:
                        dist[(ny, nx)] = dd + 1; q.append((ny, nx))
        m = max(dist.values())
        for (py, px), dv in dist.items(): order[py, px] = base + dv
        base += m + 1
    order /= base
    rgb_all = rgba[..., :3]; a_all = rgba[..., 3:4] / 255.0
    def fn(t):
        u = (t - t0) / dur
        r = ease_io(u) * 1.02
        top = (order <= r).astype(np.float32)[..., None]
        glow = np.clip(1 - np.abs(order - r) * 40, 0, 1)[..., None] * (u < 1.05)
        aa = a_all.copy()
        aa[:split] *= np.clip(top + glow * 0.0, 0, 1)
        kt = ease_io((t - t0 - dur * 0.85) / 0.7)
        aa[split:] *= kt
        out_a = aa
        return rgb_all, out_a, x, y + int(10 * (1 - kt)) * 0
    return Dyn(fn, t0, 1e9, sfx=('draw', 0.6))

def logo_assemble_layer(t0, x, y, width, dur=1.5, seed=4):
    """Las piezas del logo entran desde fuera y se unen."""
    img, a, split = _logo_parts(width)
    rgba = np.asarray(img).astype(np.float32)
    n_lab, lab = cv2.connectedComponents((a > 30).astype(np.uint8), connectivity=8)
    lab = cv2.dilate(lab.astype(np.uint16), np.ones((3, 3), np.uint8))  # incluye el antialias
    rng = np.random.default_rng(seed); pieces = []
    for c in range(1, n_lab):
        ys, xs = np.where(lab == c)
        if len(ys) < 4: continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1].copy(); crop[..., 3] *= (lab[y0:y1, x0:x1] == c)
        ang = rng.uniform(0, 2 * np.pi); dist = rng.uniform(380, 700)
        pieces.append(dict(img=crop, x=x0, y=y0, dx=math.cos(ang) * dist, dy=math.sin(ang) * dist,
                           rot=rng.uniform(-90, 90), delay=rng.uniform(0, 0.45) + (0.25 if y0 >= split else 0)))
    PW, PH = img.size
    def fn(t):
        cv_ = np.zeros((PH + 2, PW + 2, 4), np.float32)
        big = []
        for p in pieces:
            u = ease_back((t - t0 - p['delay']) / dur) if t - t0 - p['delay'] > 0 else 0
            if u <= 0: continue
            k = 1 - u
            h, w = p['img'].shape[:2]
            M = cv2.getRotationMatrix2D((w / 2, h / 2), p['rot'] * k, 1 + 0.6 * k)
            spr = cv2.warpAffine(p['img'], M, (w, h), flags=cv2.INTER_LINEAR)
            spr[..., 3] *= min(1, u * 2.5)
            big.append((spr, int(x + p['x'] + p['dx'] * k), int(y + p['y'] + p['dy'] * k)))
        return ('multi', big)
    return Dyn(fn, t0, 1e9, sfx=('assemble', 0.6))

def logo_fade_layer(t0, x, y, width):
    img = logo_img(width); L = canvas(); L.alpha_composite(img, (x, y))
    return Layer(shadowed(L, 12, 150, 4), t0, 1e9, fin=1.3, fout=0, anim='zoom', sfx=('shimmer', 0.5))

def end_card(t0, logo_mode, cta='AGENDA TU VISITA'):
    """Tarjeta final de marca (sobre la última toma desenfocada)."""
    lw = 430; lh = round(LOGO.height * lw / LOGO.width); lx = (W - lw) // 2; ly = 250
    layers = []
    # sombra suave detrás del logo (para que se lea en cualquier fondo)
    sh = canvas(); sh.alpha_composite(logo_img(lw), (lx, ly))
    a = sh.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 150 // 255)
    shadow = Image.new('RGBA', (W, H), (20, 8, 6, 255)); shadow.putalpha(a)
    if logo_mode == 'draw':
        layers.append(Layer(shadow, t0 + 1.4, 1e9, fin=1.0, fout=0, anim='fade'))
        layers.append(logo_draw_layer(t0, lx, ly, lw, dur=2.0)); tl = t0 + 2.6
    elif logo_mode == 'assemble':
        layers.append(Layer(shadow, t0 + 1.2, 1e9, fin=0.8, fout=0, anim='fade'))
        layers.append(logo_assemble_layer(t0, lx, ly, lw)); tl = t0 + 2.2
    else:
        layers.append(logo_fade_layer(t0, lx, ly, lw)); tl = t0 + 1.3
    y = ly + lh + 70
    layers.append(Layer(pill_img('+502 5565-4621', y), tl, 1e9, fin=0.45, fout=0, anim='pop', sfx=('pop', 0.55)))
    layers.append(Layer(pill_img('+502 5952-8514', y + 130), tl + 0.35, 1e9, fin=0.45, fout=0, anim='pop', sfx=('pop', 0.55)))
    L = canvas(); dtext(ImageDraw.Draw(L), W / 2, y + 280, cta, cinzel(56, 700), WHITE, tr=9)
    layers.append(Layer(shadowed(shadowed(L, 5, 255, 2), 16, 255, 3), tl + 0.8, 1e9, fin=0.5, fout=0, rise=20, sfx=('swish', 0.5)))
    layers.append(Layer(social_img(y + 400), tl + 1.2, 1e9, fin=0.5, fout=0, rise=16, sfx=('pop', 0.4)))
    return layers, tl + 1.2

def grade_airy(src):
    """Look claro y luminoso (como las referencias): blancos limpios, sombras abiertas, cálido suave."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/norm/IMG_{src}.mov', '-vf', 'fps=2,scale=108:192',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    med = np.median(a.mean(1)); m = a.mean(0)
    night = src == '2609'
    sky = m[2] > m[0] * 1.08            # exteriores con cielo
    tgt = 125 if night else (158 if sky else 172)
    g = math.log(max(med, 5) / 255) / math.log(tgt / 255); g = 1 + (g - 1) * 0.8
    g = min(max(g, 0.9), 1.45)
    # balance: neutraliza dominantes amarillas/grises hacia un blanco cálido limpio
    rb = m[0] / max(m[2], 1)
    rr, bb = 1.0, 1.0
    if not night and not sky:
        if rb > 1.12: rr, bb = 0.985, 1.03      # demasiado amarillo
        elif rb < 1.02: rr, bb = 1.025, 0.98    # frío/gris -> cálido
    sat = 1.0 if night else (1.12 if sky else 1.06)
    curve = "0/0.02 0.2/0.22 0.5/0.55 0.8/0.86 1/0.99" if not night else "0/0 0.25/0.23 0.6/0.62 1/1"
    con = 1.03; vib = ''
    if STYLE.get('vivid'):
        # colores vivos: más saturación en tonos apagados (vibrance), contraste, cielo y vegetación más intensos
        sat = 1.12 if night else (1.26 if sky else 1.10)
        con = 1.09
        if not sky and not night: bb *= 1.025; rr *= 0.99     # blancos limpios en interiores
        curve = "0/0 0.18/0.16 0.5/0.54 0.82/0.88 1/0.99" if not night else "0/0 0.25/0.22 0.6/0.63 1/1"
        vib = (",vibrance=intensity=0.35:rbal=0.9:gbal=1.1:bbal=1.25" if sky or night else
               ",vibrance=intensity=0.18:rbal=0.6:gbal=1.0:bbal=1.3")
    skin = ''
    if STYLE.get('skin_fix'):
        # piel menos amarillenta (y blancos más limpios): baja saturación/amarillo en rojos y amarillos
        skin = (",huesaturation=saturation=-0.34:colors=r+y:strength=2.5,"
                "selectivecolor=yellows='0 0.02 -0.25 0':reds='0 0.03 -0.14 0'")
    f = (f"colorchannelmixer=rr={rr}:bb={bb},eq=gamma={g:.3f}:saturation={sat}:contrast={con}{vib},"
         f"curves=master='{curve}'{skin},unsharp=5:5:0.35:5:5:0")
    _GR[src] = f; return f

# ---------------------------------------------------------------- texto detrás de la persona
_SEG = None
def person_mask(frame):
    global _SEG
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    if _SEG is None:
        _SEG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=f'{ROOT}/models/selfie_multiclass.tflite'), output_confidence_masks=True))
    r = _SEG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame)))
    m = 1 - np.squeeze(r.confidence_masks[0].numpy_view())
    if m.shape != (H, W): m = cv2.resize(m, (W, H))
    m = np.clip((m - 0.35) / 0.3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(m, (5, 5), 0)[..., None]

# ---------------------------------------------------------------- cintura más marcada (ajuste sutil)
_POSE = None
def _pose(frame):
    global _POSE
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    if _POSE is None:
        _POSE = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f'{ROOT}/models/pose_full.task'), num_poses=1))
    small = np.ascontiguousarray(cv2.resize(frame, (W // 2, H // 2)))
    r = _POSE.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=small))
    return r.pose_landmarks[0] if r.pose_landmarks else None

def waist_warp(frame, st, k=0.13):
    """Estrecha suavemente la cintura de la persona. st: estado por segmento para suavizar en el tiempo."""
    lm = _pose(frame); tgt = None
    if lm is not None:
        sh = [lm[11], lm[12]]; hp = [lm[23], lm[24]]
        if min(p.visibility for p in sh + hp) > 0.5 and all(0 < p.y < 1 and 0 < p.x < 1 for p in hp):
            sy = (sh[0].y + sh[1].y) / 2 * H; hy = (hp[0].y + hp[1].y) / 2 * H
            hd = abs(hp[0].x - hp[1].x) * W
            if hy - sy > 120:
                wy = sy + WAIST_POS * (hy - sy)
                cx = (sh[0].x + sh[1].x + hp[0].x + hp[1].x) / 4 * W
                tgt = np.array([cx, wy, max(hd * 0.95, 40), (hy - sy) * 0.30, 1.0])
    prev = st.get('v')
    if tgt is None:
        if prev is None: return frame
        tgt = prev.copy(); tgt[4] = 0.0
    v = tgt if prev is None else prev * 0.75 + tgt * 0.25
    st['v'] = v
    cx, wy, hw, sig, on = v
    if on < 0.05: return frame
    R = hw * 2.4; amt = k * hw * on
    y0, y1 = int(max(0, wy - 3 * sig)), int(min(H, wy + 3 * sig))
    if y1 <= y0: return frame
    xs = np.arange(W, dtype=np.float32); r = np.abs(xs - cx)
    prof = np.where(r < hw, r / hw, np.clip((R - r) / (R - hw), 0, 1)) * np.sign(xs - cx)
    ys = np.arange(y0, y1, dtype=np.float32); g = np.exp(-((ys - wy) / sig) ** 2)
    mapx = (xs[None, :] + amt * g[:, None] * prof[None, :]).astype(np.float32)
    mapy = np.repeat(ys[:, None], W, 1).astype(np.float32)
    out = frame.copy()
    out[y0:y1] = cv2.remap(frame, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out
WAIST_POS = 0.62

def draw_layers(frame, LAYERS, t):
    behind = [ly for ly in LAYERS if getattr(ly, 'behind', False) and ly.t0 <= t < ly.t1]
    orig = frame.copy() if behind else None
    for ly in LAYERS:
        if not getattr(ly, 'behind', False): continue
        r = ly.render(t)
        if r is not None: blit(frame, *r)
    if behind:
        m = person_mask(orig)
        frame[:] = (frame * (1 - m) + orig * m + 0.5).astype(np.uint8)
    for ly in LAYERS:
        if getattr(ly, 'behind', False): continue
        r = ly.render(t)
        if r is None: continue
        if isinstance(r[0], str):
            for spr, x, y in r[1]: blit(frame, spr[..., :3], spr[..., 3:4] / 255.0, x, y)
        else: blit(frame, *r)
    return frame

def behind(layer): layer.behind = True; return layer

# ---------------------------------------------------------------- render de video
def render_video(SEGS, LAYERS, out, total, audio):
    NF = int(round(total * FPS))
    readers = {}
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '12M', '-bufsize', '24M',
                          '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    for n in range(NF):
        t = n / FPS
        act = [s for s in SEGS if s['start'] <= t + 1e-6 < s['end']]
        imgs = []
        for s in act:
            if s['id'] not in readers: readers[s['id']] = Reader(s)
            lt = t - s['start']
            fr = move(readers[s['id']].get(int(lt * FPS + 1e-6)), s, lt)
            if s.get('waist'): fr = waist_warp(fr, s.setdefault('_wst', {}))
            imgs.append((s, fr))
        for s in SEGS:
            if s['id'] in readers and s['end'] <= t: readers.pop(s['id']).close()
        if len(imgs) == 1: frame = imgs[0][1].copy()
        else:
            (sa, A), (sb, B) = imgs[-2], imgs[-1]
            kind, d = sb['tin']; frame = transition(kind, A, B, (t - sb['start']) / d).copy()
        frame = draw_layers(frame, LAYERS, t)
        if t > total - 0.5: frame = (frame * ((total - t) / 0.5)).astype(np.uint8)
        p.stdin.write(frame.tobytes())
        if n % 300 == 0: print('frame', n, '/', NF, flush=True)
    p.stdin.close(); p.wait()
    for r in readers.values(): r.close()

# ---------------------------------------------------------------- audio
def run(c): subprocess.run(c, check=True)

def load(pth):
    with wave.open(pth) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).T
def savewav(pth, x):
    x = np.clip(x, -1, 1)
    with wave.open(pth, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x.T * 32767).astype('<i2').tobytes())

VCHAIN = ("highpass=f=90,lowpass=f=13500,afftdn=nr=14:nf=-40:tn=1,"
          "equalizer=f=250:t=q:w=1.1:g=-2.5,equalizer=f=3000:t=q:w=1.3:g=2.5,"
          "acompressor=threshold=-24dB:ratio=3:attack=8:release=160:makeup=4dB,loudnorm=I=-16:TP=-2:LRA=7")

VCHAIN_ELEGANT = ("highpass=f=85,lowpass=f=12500,afftdn=nr=16:nf=-42:tn=1,"
          "equalizer=f=170:t=q:w=1.0:g=1.5,equalizer=f=320:t=q:w=1.2:g=-3.0,"
          "equalizer=f=3400:t=q:w=1.2:g=-2.0,equalizer=f=6500:t=q:w=1.5:g=-1.5,equalizer=f=10500:t=h:w=0.7:g=0.8,"
          "deesser=i=0.7:m=0.6:f=0.45,"
          "acompressor=threshold=-30dB:ratio=3.2:attack=6:release=220:knee=6:makeup=5dB,"
          "alimiter=limit=0.7:attack=3:release=80,"
          "aecho=0.9:0.5:28|52:0.07|0.045,loudnorm=I=-16:TP=-2.5:LRA=5")

def voice_bus(PLACED, total, tag):
    """PLACED: [(clip, a, b, t_timeline)]"""
    N = int(total * SR) + SR; bus = np.zeros((2, N), np.float32)
    os.makedirs(f'{ROOT}/aud', exist_ok=True)
    for i, pl in enumerate(PLACED):
        clip, a, b, t = pl[:4]; pre = (pl[4] + ',') if len(pl) > 4 else ''
        o = f'{ROOT}/aud/{tag}_v{i}.wav'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', f'{b - a:.3f}', '-i', f'{ROOT}/norm/IMG_{clip}.mov',
             '-af', pre + (VCHAIN_ELEGANT if STYLE['voice'] == 'elegant' else VCHAIN) + f",afade=t=in:d=0.06,afade=t=out:st={b - a - 0.18:.3f}:d=0.18,aresample={SR}",
             '-ac', '2', '-ar', str(SR), o])
        x = load(o); i0 = int(t * SR); j = min(N, i0 + x.shape[1]); bus[:, i0:j] += x[:, :j - i0]
    return bus[:, :int(total * SR)]

_rng = np.random.default_rng(11)
def _bp_noise(n, f_lo, f_hi):
    x = _rng.normal(0, 1, n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= ((fr > f_lo) & (fr < f_hi)); return np.fft.irfft(X, n)

def sfx_sound(kind):
    if kind in ('whoosh', 'swish'):
        dur = 0.55 if kind == 'whoosh' else 0.32; n = int(dur * SR); t = np.arange(n) / SR
        # barrido de ruido filtrado (suave, sin agudos molestos)
        x = np.zeros(n); seg = 8
        for k in range(seg):
            lo = 300 + 2500 * k / seg; hi = lo * 2.2
            part = _bp_noise(n, lo, hi); w = np.exp(-((t / dur - (k + 0.5) / seg) ** 2) / 0.02)
            x += part * w
        env = np.sin(np.pi * t / dur) ** 2
        y = x * env; y /= np.max(np.abs(y)) + 1e-9
        return y * (0.5 if kind == 'whoosh' else 0.38)
    if kind == 'pop':
        n = int(0.16 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 18) + 380
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
        y += _bp_noise(n, 2000, 6000) * np.exp(-t * 120) * 0.15
        return y * 0.45
    if kind == 'ding':
        n = int(0.9 * SR); t = np.arange(n) / SR
        y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                [(1568, 1, 5), (2349, .45, 7), (3136, .25, 9), (784, .3, 4)])
        y *= np.minimum(1, t / 0.003)
        return y * 0.22
    if kind in ('shimmer', 'draw', 'assemble'):
        dur = 1.6 if kind != 'assemble' else 1.2; n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
        notes = [2093, 2637, 3136, 3951, 4186, 3136, 2637]
        for i, f in enumerate(notes):
            t0 = i * dur / 10; m = t >= t0; tt = t[m] - t0
            y[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) * 0.5
        y += _bp_noise(n, 4000, 9000) * np.sin(np.pi * t / dur) ** 2 * 0.12
        if kind == 'assemble':
            for i in range(6):
                t0 = 0.05 + i * 0.09; m = (t >= t0) & (t < t0 + 0.05); tt = t[m] - t0
                y[m] += np.sin(2 * np.pi * 1200 * tt) * np.exp(-tt * 90) * 0.6
        return y * 0.22
    if kind == 'thump':
        n = int(0.7 * SR); t = np.arange(n) / SR
        f = 120 * np.exp(-t * 9) + 45
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
        y += _bp_noise(n, 80, 1500) * np.exp(-t * 40) * 0.3
        return y * 0.6
    if kind == 'rewind':
        dur = 1.6; n = int(dur * SR); t = np.arange(n) / SR
        f = 300 + 1500 * (t / dur) ** 1.5
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 + _bp_noise(n, 1000, 5000) * 0.3
        y = np.convolve(y, np.ones(12) / 12, 'same')
        return y * np.sin(np.pi * t / dur) * 0.5
    if kind == 'flash':
        n = int(0.6 * SR); t = np.arange(n) / SR
        y = _bp_noise(n, 3000, 12000) * np.exp(-((t - 0.25) ** 2) / 0.01)
        return y / (np.max(np.abs(y)) + 1e-9) * 0.25
    raise ValueError(kind)

def sfx_bus(EVENTS, total):
    N = int(total * SR); bus = np.zeros((2, N), np.float32)
    for t, kind, g in EVENTS:
        y = sfx_sound(kind) * g
        lead = {'whoosh': 0.3, 'swish': 0.12, 'flash': 0.25}.get(kind, 0.0)
        i = int((t - lead) * SR)
        if i < 0: y = y[-i:]; i = 0
        j = min(N, i + len(y))
        bus[:, i:j] += y[:j - i]
    return bus

def mix(tag, voice, sfx, music_wav, total, music_db=-4):
    savewav(f'{ROOT}/aud/{tag}_voice.wav', voice); savewav(f'{ROOT}/aud/{tag}_sfx.wav', sfx)
    pm = f'{ROOT}/aud/{tag}_pre.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', music_wav, '-i', f'{ROOT}/aud/{tag}_voice.wav', '-i', f'{ROOT}/aud/{tag}_sfx.wav',
         '-filter_complex',
         f"[0:a]volume={music_db}dB[m];[1:a]asplit=2[v][key];"
         "[m][key]sidechaincompress=threshold=0.04:ratio=5:attack=60:release=500:makeup=1[md];"
         "[2:a]volume=-5dB[fx];[md][v][fx]amix=inputs=3:normalize=0[mix];[mix]alimiter=limit=0.95:attack=5:release=60",
         '-ar', str(SR), '-ac', '2', pm])
    r = subprocess.run(['ffmpeg', '-i', pm, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = f'{ROOT}/aud/{tag}_master.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', pm, '-af', ln + f',aresample={SR}', '-ar', str(SR), out])
    return out

# ---------------------------------------------------------------- subtítulos
def captions(clip, t_of_src, style, keywords=(), i0=0, i1=None, maxw=860, y=None, chunk_max=4):
    if y is None: y = 1180 if style == 'one' else 1300
    """Subtítulos palabra por palabra sincronizados con la voz. t_of_src(s) -> tiempo en la línea de tiempo."""
    ws = words(clip)[i0:i1]
    # agrupar en frases cortas
    chunks = [[]]
    for w in ws:
        chunks[-1].append(w)
        if len(chunks[-1]) >= chunk_max or w[0][-1] in '.,?!':
            chunks.append([])
    chunks = [c for c in chunks if c]
    layers = []
    if style == 'one': return captions_one(clip, t_of_src, keywords, i0, i1, y)
    if style == 'elegant': f = cinzel(60, 700); fk = cinzel(60, 800); sp = 20
    elif style == 'bold': f = cinzel(68, 900); fk = f; sp = 20
    else: f = cinzel(58, 650); fk = cinzel(58, 750); sp = 18
    for ci, ch in enumerate(chunks):
        tend = (t_of_src(chunks[ci + 1][0][1]) - 0.02) if ci + 1 < len(chunks) else t_of_src(ch[-1][2]) + 0.45
        toks = [w[0] if style != 'bold' else w[0].upper() for w in ch]
        isk = [norm_word(w[0]) in keywords for w in ch]
        fonts = [fk if k else f for k in isk]
        widths = [tw(t, fo) for t, fo in zip(toks, fonts)]
        lines = [[]]; cur = 0
        for i, wv in enumerate(widths):
            if lines[-1] and cur + sp + wv > maxw: lines.append([]); cur = 0
            cur += (sp if lines[-1] else 0) + wv; lines[-1].append(i)
        yy = y - (len(lines) - 1) * 42
        for line in lines:
            lw = sum(widths[i] for i in line) + sp * (len(line) - 1); x = W / 2 - lw / 2
            for i in line:
                ts = t_of_src(ch[i][1]) - 0.04
                if style == 'bold':
                    # caja vino detrás de la palabra que se está diciendo
                    nxt = t_of_src(ch[i + 1][1]) if i + 1 < len(ch) else tend
                    B = canvas(); bd = ImageDraw.Draw(B)
                    bb = bd.textbbox((x, yy), toks[i], font=fonts[i])
                    bd.rounded_rectangle((bb[0] - 14, bb[1] - 12, bb[2] + 14, bb[3] + 12), radius=14, fill=VINO + (235,))
                    layers.append(Layer(B, ts, nxt, fin=0.06, fout=0.06, anim='fade'))
                L = canvas(); d = ImageDraw.Draw(L)
                col = BEIGE if (isk[i] and style != 'bold') else WHITE
                d.text((x, yy), toks[i], font=fonts[i], fill=col)
                L = shadowed(L, 6, 230, 2) if style != 'thin' else shadowed(shadowed(L, 4, 255, 2), 12, 220, 2)
                if style == 'thin':
                    layers.append(Layer(L, ts, tend, fin=0.3, fout=0.2, anim='fade'))
                else:
                    layers.append(Layer(L, ts, tend, fin=0.14, fout=0.12, rise=12 if style == 'elegant' else 0,
                                        anim='rise' if style == 'elegant' else 'pop'))
                x += widths[i] + sp
            yy += 84
    return layers

def captions_one(clip, t_of_src, keywords=(), i0=0, i1=None, y=1180):
    """Una sola palabra a la vez, delgada y blanca, a media altura (estilo de las referencias)."""
    ws = words(clip)[i0:i1]; layers = []
    f = cinzel(54, 500); fk = script(84)
    for i, (w, s0, s1) in enumerate(ws):
        t0 = t_of_src(s0) - 0.03
        t1 = (t_of_src(ws[i + 1][1]) - 0.03) if i + 1 < len(ws) else t_of_src(s1) + 0.35
        t1 = min(t1, t_of_src(s1) + 0.6)
        txt = re.sub(r'[,.]$', '', w)
        L = canvas(); d = ImageDraw.Draw(L)
        if norm_word(w) in keywords:
            dtext(d, W / 2, y - 22, txt.lower(), fk, WHITE)
        else:
            dtext(d, W / 2, y, txt.lower(), f, WHITE)
        layers.append(Layer(shadowed(shadowed(L, 3, 200, 1), 10, 160, 2), t0, t1, fin=0.08, fout=0.06, anim='fade'))
    return layers

def word_time(clip, idx): return words(clip)[idx][1]

# ---------------------------------------------------------------- utilidades de construcción
def place_voice(SEGS, spec):
    """spec: (clip, i0, i1, seg_id, mode) mode='sync' o un desfase en segundos (solo audio)."""
    seg = {s['id']: s for s in SEGS}
    out = []
    for clip, i0, i1, sid, mode in spec:
        a, b = line_range(clip, i0, i1); s = seg[sid]
        if mode == 'sync': t = s['start'] + (a - s['ss'])
        else: t = s['start'] + mode
        out.append((clip, a, b, t))
    return out

def transition_sfx(SEGS, quiet=()):
    ev = []
    for s in SEGS:
        k = s.get('tin', ('cut', 0))[0]
        t = s['start'] + s.get('tin', ('cut', 0))[1] / 2
        if any(a <= t <= b for a, b in quiet): continue
        if k in ('whip', 'zoom', 'twirl'): ev.append((t, 'whoosh', 0.8))
        elif k == 'flash': ev.append((t, 'flash', 0.8))
    return ev

def layer_sfx(LAYERS, quiet=()):
    ev = []
    for ly in LAYERS:
        if getattr(ly, 'sfx', None):
            t = ly.t0
            if any(a <= t <= b for a, b in quiet): continue
            ev.append((t, ly.sfx[0], ly.sfx[1]))
    return ev

def still(src, t, w, h, radius=36):
    """Foto (cuadro fijo) redondeada para tarjetas flotantes."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f'{ROOT}/norm/IMG_{src}.mov', '-frames:v', '1',
                          '-vf', grade(src) + f',scale={w}:-2,crop={w}:{h},format=rgb24', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    im = Image.frombytes('RGB', (w, h), raw).convert('RGBA')
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    im.putalpha(m)
    fr = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle((0, 0, w + 15, h + 15), radius=radius + 8, fill=WHITE + (255,))
    fr.alpha_composite(im, (8, 8))
    return fr

def finish(tag, SEGS, LAYERS, PLACED, EVENTS, total, sect, bpm=70, drums=False, music_db=-4, preview=None):
    """Mezcla el audio y renderiza el video final. preview=[t,...] solo guarda cuadros de revisión."""
    if preview is not None:
        os.makedirs(f'{ROOT}/chk/{tag}', exist_ok=True)
        for t in preview:
            render_still(SEGS, LAYERS, t, f'{ROOT}/chk/{tag}/{t:06.2f}.jpg')
        return
    voice = voice_bus(PLACED, total, tag)
    sfx = sfx_bus(EVENTS, total)
    mus = f'{ROOT}/aud/{tag}_music.wav'
    if music_db is None:      # sin música de fondo: solo voz + efectos
        savewav(mus, np.zeros_like(sfx)); music_db = 0
    else:
        run(['python3', f'{ROOT}/music.py', str(total), mus, ','.join(f'{x:.2f}' for x in sect), str(bpm)] + (['drums'] if drums else []))
    master = mix(tag, voice, sfx, mus, total, music_db)
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    render_video(SEGS, LAYERS, f'{ROOT}/out/{tag}.mp4', total, master)
    print('listo', tag, round(total, 2))

def render_still(SEGS, LAYERS, t, path):
    act = [s for s in SEGS if s['start'] <= t + 1e-6 < s['end']]
    imgs = []
    for s in act:
        r = Reader(s); lt = t - s['start']; fr = move(r.get(int(lt * FPS)), s, lt); r.close()
        if s.get('waist'):
            for _ in range(6): fr2 = waist_warp(fr, s.setdefault('_wst', {}))   # estabiliza el suavizado
            fr = fr2
        imgs.append((s, fr))
    if len(imgs) == 1: frame = imgs[0][1].copy()
    else:
        (sa, A), (sb, B) = imgs[-2], imgs[-1]; kind, d = sb['tin']
        frame = transition(kind, A, B, (t - sb['start']) / d).copy()
    frame = draw_layers(frame, LAYERS, t)
    Image.fromarray(frame).resize((540, 960)).save(path, quality=88)

# ---------------------------------------------------------------- montaje por frases (voz continua)
def tight_range(clip, i0=0, i1=None):
    ws = words(clip)[i0:i1]
    return max(0.0, ws[0][1] - 0.1), ws[-1][2] + 0.25

def build_beats(BEATS, gap=0.08):
    """BEATS: lista de dict(voice=(clip,i0,i1) | None, dur=solo si no hay voz, vis=[(src, ss|'sync', dur|None, extra)], name=)
    Devuelve SEGS, PLACED, marcas {name: (t0, t1, t_of_src)}."""
    SEGS = []; PLACED = []; marks = {}; t = 0.0; k = 0
    for bi, bt in enumerate(BEATS):
        if bt.get('voice'):
            clip, i0, i1 = bt['voice']; a, b = tight_range(clip, i0, i1); dur = b - a
            PLACED.append((clip, a, b, t)); tos = (lambda s, t=t, a=a: t + s - a)
        else:
            a = 0; dur = bt['dur']; tos = None
        total = dur + (gap if bi + 1 < len(BEATS) else 0) + bt.get('extra', 0)
        marks[bt.get('name', f'b{bi}')] = (t, t + total, tos)
        tt = t; vis = bt['vis']
        for vi, v in enumerate(vis):
            src, ss, d = v[0], v[1], v[2]; ex = dict(v[3]) if len(v) > 3 else {}
            if d is None or vi == len(vis) - 1: d = t + total - tt
            if ss == 'sync': ss = a + (tt - t)
            s = dict(id=f's{k}', src=src, ss=ss, dur=d, start=tt, end=tt + d, **ex); k += 1
            if 'tin' not in s: s['tin'] = ('cut', 0)
            SEGS.append(s); tt += d
        t += total
    return SEGS, PLACED, marks, t

def add_card(SEGS, src, ss, dur=6.5, fade=0.5, logo='fade'):
    last = SEGS[-1]
    s = dict(id='card', src=src, ss=ss, dur=dur, freeze=True, blur=26, zoom=(1.04, 1.0), tin=('fade', fade))
    s['start'] = last['end'] - fade; s['end'] = s['start'] + dur; SEGS.append(s)
    layers, _ = end_card(s['start'] + 0.5, logo)
    return layers, s['end']

def giant(text, y, size=230, weight=400, fill=WHITE, tr=0, font=None, shadow=(16, 120, 4), cx=W / 2):
    L = canvas(); d = ImageDraw.Draw(L); f = font or cinzel(size, weight)
    dtext(d, cx, y, text, f, fill, tr=tr)
    return shadowed(L, *shadow)

def captions_for(PLACED, style, keywords=(), **kw):
    """Subtítulos de cada frase colocada, usando solo las palabras dentro de su rango."""
    out = []
    for pl in PLACED:
        c, a, b, t = pl[:4]
        ws = words(c); idx = [i for i, w in enumerate(ws) if a - 0.01 <= w[1] < b]
        if not idx: continue
        out += captions(c, lambda s, t=t, a=a: t + s - a, style, keywords, i0=idx[0], i1=idx[-1] + 1, **kw)
    return out
