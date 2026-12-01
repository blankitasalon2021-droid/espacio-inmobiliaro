# Motor de edición compartido — Casa San Miguel Dueñas (Espacio Inmobiliario)
# Cada idea (idea1.py, idea2.py, idea3.py) define tomas, voz, gráficos y sonido; este módulo
# renderiza segmentos, transiciones, capa animada (PIL), mezcla de audio y montaje final.
import subprocess, numpy as np, os, json, math, re, sys, wave, glob, hashlib
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 48000
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = '/root/.claude/uploads/19abc22d-cafd-5b9f-8203-df54179c00bf'
def P(*a): return os.path.join(ROOT, *a)
def run(c): subprocess.run(c, check=True)

def src_path(n):
    """Original 60 fps upload for clip number n (first upload wins for duplicates)."""
    c = sorted(glob.glob(f'{UP}/*-IMG_{n}.mov'), key=os.path.getmtime)
    return c[0]

# ---------------------------------------------------------------- fonts / drawing
_fc = {}
def font(name, s):
    k = (name, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(P('fonts', name), s)
    return _fc[k]
def cz(s): return font('Cinzel-Regular.ttf', s)
def czb(s): return font('Cinzel-Bold.ttf', s)
def scr(s): return font('GreatVibes.ttf', s)
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def tw(t, f, tr=0):
    if not tr: return f.getlength(t)
    return sum(f.getlength(c) for c in t) + tr * (len(t) - 1)

def dtext(d, x, y, t, f, fill, tr=0, anchor='c'):
    w = tw(t, f, tr)
    x = x - w / 2 if anchor == 'c' else (x - w if anchor == 'r' else x)
    if not tr: d.text((x, y), t, font=f, fill=fill); return w
    for c in t:
        d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + tr
    return w

def canvas(): return Image.new('RGBA', (W, H))

def shadowed(L, radius=8, alpha=170, dy=3, halo=True):
    A = L.split()[3]
    out = Image.new('RGBA', L.size)
    if halo:   # broad soft halo for legibility over white walls / sky
        h = A.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(radius * 3.2)).point(lambda v: min(255, v * 150 // 255))
        sh = Image.new('RGBA', L.size, (25, 10, 8, 255)); sh.putalpha(h); out.alpha_composite(sh)
    a = A.point(lambda v: min(255, v * (alpha + 60) // 255)).filter(ImageFilter.GaussianBlur(max(2, radius * 0.5)))
    sh = Image.new('RGBA', L.size, (20, 8, 6, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (0, dy)); out.alpha_composite(L)
    return out

def scrim_layer(t0, t1, top=0.30, cap=0.26):
    """Soft dark gradients behind the title zone (top) and caption zone, for readability."""
    y = np.arange(H, dtype=np.float32)
    a = top * np.clip(1 - y / 900, 0, 1) ** 1.6 + cap * np.exp(-((y - 1360) / 190) ** 2)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 3] = (np.clip(a, 0, 1) * 255)[:, None]
    arr[..., 0] = 18; arr[..., 1] = 8; arr[..., 2] = 6
    return Layer(Image.fromarray(arr, 'RGBA'), t0, t1, fin=0.4, fout=0.4, anim='none')

def blk(fn, r=8, a=170, dy=3):
    L = canvas(); d = ImageDraw.Draw(L); fn(d, L); return shadowed(L, r, a, dy)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def e_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def e_back(x, s=1.7):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- layers
class Layer:
    """Animated RGBA element. anim: rise | pop | slide | drop | none. mask_order: per-pixel reveal order (draw-on)."""
    def __init__(self, img, t0, t1, fin=0.45, fout=0.3, anim='rise', amt=18, dx=0, sfx=None,
                 order=None, reveal=0.0, rot=0.0):
        bb = img.getbbox() or (0, 0, 1, 1)
        pad = 3
        bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(img.width, bb[2] + pad), min(img.height, bb[3] + pad))
        self.x, self.y = bb[0], bb[1]
        self.img = img.crop(bb)
        self.order = None if order is None else order[bb[1]:bb[3], bb[0]:bb[2]]
        self.t0, self.t1, self.fin, self.fout = t0, t1, fin, fout
        self.anim, self.amt, self.dx, self.reveal, self.rot = anim, amt, dx, reveal, rot
        self.sfx = sfx
        self._cache = {}
        a = np.asarray(self.img).astype(np.float32) / 255.0
        self.rgb = a[..., :3]; self.a = a[..., 3:4]

    def state(self, t):
        if t < self.t0 or t >= self.t1: return None
        p = (t - self.t0) / max(self.fin, 1e-3)
        k = 1.0
        if self.fin > 0: k = min(k, smooth(p))
        if self.fout > 0: k = min(k, smooth((self.t1 - t) / self.fout))
        dx = dy = 0; sc = 1.0; rot = 0.0
        if self.anim == 'rise': dy = self.amt * (1 - e_out(p / 1.3))
        elif self.anim == 'pop':
            sc = 0.55 + 0.45 * e_back(p * 1.1); k = min(1.0, k * 1.6)
        elif self.anim == 'slide':
            q = e_back(p, 1.2); dx = self.dx * (1 - q); dy = self.amt * (1 - q); k = min(1.0, k * 3)
            rot = self.rot * (1 - q)
        elif self.anim == 'drop':
            sc = 1.25 - 0.25 * e_out(p); k = k
        elif self.anim == 'zoomfade':
            sc = 0.9 + 0.1 * e_out(p / 2.2)
        return k, dx, dy, sc, rot

    def pixels(self, sc, rot, t):
        rgb, a = self.rgb, self.a
        if self.order is not None and self.reveal > 0:
            pr = clamp((t - self.t0) / self.reveal) * 1.08
            m = np.clip((pr - self.order) / 0.04, 0, 1)[..., None].astype(np.float32)
            a = a * m
        if abs(sc - 1) < 0.004 and abs(rot) < 0.05: return rgb, a, 0, 0
        key = (round(sc, 2), round(rot, 1))
        if self.order is None and key in self._cache: return self._cache[key]
        im = self.img if self.order is None else Image.fromarray(
            (np.concatenate([rgb, a], 2) * 255).astype(np.uint8), 'RGBA')
        w, h = im.size
        nw, nh = max(1, int(w * key[0])), max(1, int(h * key[0]))
        im2 = im.resize((nw, nh), Image.BILINEAR)
        if abs(key[1]) >= 0.05: im2 = im2.rotate(key[1], resample=Image.BILINEAR, expand=True)
        arr = np.asarray(im2).astype(np.float32) / 255.0
        res = (arr[..., :3], arr[..., 3:4], (w - im2.width) // 2, (h - im2.height) // 2)
        if self.order is None: self._cache[key] = res
        return res

class DynLayer(Layer):
    """Layer whose image is redrawn per frame by fn(t, d, L) (e.g. counters)."""
    def __init__(self, fn, t0, t1, fin=0.3, fout=0.3, anim='none', amt=0, sfx=None, step=1 / FPS):
        self.fn = fn; self.t0, self.t1, self.fin, self.fout = t0, t1, fin, fout
        self.anim, self.amt, self.dx, self.rot, self.sfx = anim, amt, 0, 0, sfx
        self.order = None; self.reveal = 0
    def prep(self, t):
        L = canvas(); d = ImageDraw.Draw(L); self.fn(t, d, L); L = shadowed(L, 8, 180, 3)
        bb = L.getbbox() or (0, 0, 1, 1)
        self.x, self.y = bb[0], bb[1]
        a = np.asarray(L.crop(bb)).astype(np.float32) / 255.0
        self.rgb, self.a = a[..., :3], a[..., 3:4]
    def pixels(self, sc, rot, t):
        self.prep(t); return self.rgb, self.a, 0, 0

def composite(layers, t):
    out = np.zeros((H, W, 4), np.float32)
    for ly in layers:
        st = ly.state(t)
        if st is None: continue
        k, dx, dy, sc, rot = st
        if k <= 0.002: continue
        rgb, a, ox, oy = ly.pixels(sc, rot, t)
        x0 = int(round(ly.x + ox + dx)); y0 = int(round(ly.y + oy + dy))
        h, w = a.shape[:2]
        sx0, sy0 = max(0, -x0), max(0, -y0)
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(W, x0 + w), min(H, y0 + h)
        if X1 <= X0 or Y1 <= Y0: continue
        reg = out[Y0:Y1, X0:X1]
        aa = a[sy0:sy0 + (Y1 - Y0), sx0:sx0 + (X1 - X0)] * k
        cc = rgb[sy0:sy0 + (Y1 - Y0), sx0:sx0 + (X1 - X0)]
        ra = reg[..., 3:4]; na = aa + ra * (1 - aa)
        reg[..., :3] = (cc * aa + reg[..., :3] * ra * (1 - aa)) / np.maximum(na, 1e-6)
        reg[..., 3:4] = na
    return (out * 255 + 0.5).astype(np.uint8)

# ---------------------------------------------------------------- timeline
class Edit:
    def __init__(self, segs, voice):
        self.segs = segs; self.tl = {}; t = 0.0
        for k, g in enumerate(segs):
            tr = g.get('tr', ('cut', 0)) if k else ('cut', 0)
            g['tr'] = tr
            start = t - tr[1]
            self.tl[g['id']] = (start, start + g['dur'])
            t = start + g['dur']
        self.total = round(t, 3)
        # voice: (clip, a, b, anchor, off) -> absolute
        self.voice = [dict(clip=c, a=a, b=b, T=self.tl[anc][0] + off) for c, a, b, anc, off in voice]
        for g in segs:
            if 'sync' in g:
                v = self.voice[g['sync']]
                g['src'] = v['clip']; g['ss'] = round(v['a'] + (self.tl[g['id']][0] - v['T']), 3)
    def t(self, sid, off=0.0): return self.tl[sid][0] + off
    def end(self, sid, off=0.0): return self.tl[sid][1] + off
    def word_times(self, words_db, fixes=None):
        """Returns list of (word, t_start, t_end) on the timeline for all placed voice clips."""
        out = []
        for v in self.voice:
            for w, s, e in words_db[v['clip']]['words']:
                if v['a'] - 0.1 <= s < v['b'] - 0.05:
                    out.append([w.strip(), v['T'] + s - v['a'], v['T'] + min(e, v['b']) - v['a']])
        # merge "walk" "-in"
        res = []
        for w in out:
            if res and w[0].startswith('-'):
                res[-1][0] += w[0]; res[-1][2] = w[2]; continue
            res.append(w)
        if fixes:
            for w in res: w[0] = fixes.get(w[0], w[0])
        return res

# ---------------------------------------------------------------- grading / segments
_stats = {}
def luma_median(n, ss):
    k = (n, round(ss, 1))
    if k in _stats: return _stats[k]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', src_path(n), '-vf', 'fps=2,scale=108:192',
                          '-t', '2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    _stats[k] = (np.median(a.mean(1)), a.mean(0)); return _stats[k]

def grade_filter(n, ss, look='bright'):
    med, m = luma_median(n, ss)
    tgt = {'bright': 150, 'warm': 146, 'punch': 148}[look]
    g = math.log(max(med, 20) / 255) / math.log(tgt / 255)
    g = clamp(1 + (g - 1) * 0.8, 0.88, 1.3)
    sat = {'bright': 1.12, 'warm': 1.1, 'punch': 1.2}[look]
    con = {'bright': 1.05, 'warm': 1.04, 'punch': 1.09}[look]
    warm = {'bright': (1.0, 1.0, 1.0), 'warm': (1.03, 1.0, 0.95), 'punch': (1.01, 1.0, 0.98)}[look]
    return (f"colorchannelmixer=rr={warm[0]}:gg={warm[1]}:bb={warm[2]},"
            f"eq=gamma={g:.3f}:saturation={sat}:contrast={con},"
            "curves=master='0/0 0.12/0.10 0.5/0.52 0.88/0.91 1/1',"
            "unsharp=5:5:0.45:5:5:0")

def render_seg(g, look, outdir):
    out = f"{outdir}/{g['id']}.mp4"
    nfr = round(g['dur'] * FPS)
    if g.get('py'):
        return render_py(g, out, nfr, look)
    sp = g.get('speed', 1.0); ss = max(0.0, g['ss'])
    vf = ''
    if g.get('freeze'):
        vf += f"select='eq(n\\,0)',loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,"
    else:
        vf += f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
    z = g.get('zoom')                       # (z_start, z_end) or None
    if g.get('hflip'): vf += 'hflip,'
    if z:
        z0, z1 = z; N = nfr
        fy = g.get('zy', 0.5); fx = g.get('zx', 0.5)
        vf += (f"scale=2160:3840:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*(1-pow(1-on/{N},2))':"
               f"x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:s={W}x{H}:fps={FPS},")
    else:
        vf += f"scale={W}:{H}:flags=lanczos,"
    vf += grade_filter(g['src'], ss, look)
    if g.get('blur'): vf += f",gblur=sigma={g['blur']}"
    vf += ',format=yuv420p'
    srcdur = g['dur'] * sp + 0.3
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-t', f'{srcdur:.3f}', '-i', src_path(g['src']),
         '-vf', vf, '-frames:v', str(nfr), '-an', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out])
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                              'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip() or 0)
    if got < nfr:   # pad by cloning last frame
        tmp = out + '.pad.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f'tpad=stop_mode=clone:stop={nfr - got}', '-c:v', 'libx264',
             '-crf', '13', '-preset', 'fast', tmp]); os.replace(tmp, out)
    return g['id'], f"src={g['src']} ss={ss:.2f} frames={got}/{nfr}"

def still(n, t, look='bright'):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src_path(n), '-frames:v', '1',
                          '-vf', f'scale={W}:{H}:flags=lanczos,' + grade_filter(n, t, look),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)

def zoom_frame(img, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return img
    h, w = img.shape[:2]; cw, ch = w / z, h / z
    x0 = (w - cw) * fx; y0 = (h - ch) * fy
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)

def render_py(g, out, nfr, look):
    """Python-generated plate: g['py'](k, nfr) -> HxWx3 float frame."""
    gen = g['py']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast',
                          '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    for k in range(nfr):
        p.stdin.write(np.clip(gen(k, nfr), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return g['id'], 'py'

def blur_np(img, r):
    return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)

# ---------------------------------------------------------------- logo
def logo_img(kind='t3', width=440):
    im = Image.open(P('logo', kind + '.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)

def draw_order(alpha):
    """Geodesic order along strokes (BFS from each component's start), for a 'self-drawing' reveal."""
    from scipy import ndimage
    m = alpha > 40
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    order = np.full(m.shape, 2.0, np.float32)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 15: continue
        comps.append((xs.min(), i, ys, xs))
    comps.sort()
    total = sum(len(c[2]) for c in comps)
    acc = 0
    for _, i, ys, xs in comps:
        # start at leftmost-lowest pixel of the component
        s = np.argmin(xs * 10000 - ys)
        dist = {}
        q = deque([(ys[s], xs[s])]); dist[(ys[s], xs[s])] = 0
        pix = set(zip(ys.tolist(), xs.tolist()))
        while q:
            y, x = q.popleft(); dd = dist[(y, x)]
            for yy in (y - 1, y, y + 1):
                for xx in (x - 1, x, x + 1):
                    if (yy, xx) in pix and (yy, xx) not in dist:
                        dist[(yy, xx)] = dd + 1; q.append((yy, xx))
        mx = max(dist.values()) or 1
        share = len(ys) / total
        for (y, x), dd in dist.items():
            order[y, x] = acc + share * dd / mx
        acc += share
    # soft edges: dilate order into antialiased fringe
    big = ndimage.grey_erosion(np.where(m, order, 2.0), size=(3, 3))
    order = np.where(alpha > 0, np.minimum(order, big), 2.0)
    return np.clip(order, 0, 1.0).astype(np.float32)

# ---------------------------------------------------------------- end card (shared design)
def wa_icon(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
    rr = r * 0.62; lw = max(3, int(r * 0.11))
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=VINO, width=lw)
    d.polygon([(cx - rr * 0.78, cy + rr * 0.45), (cx - rr * 1.02, cy + rr * 1.05), (cx - rr * 0.35, cy + rr * 0.86)], fill=VINO)
    # handset
    hs = ImageFont.truetype(SYM, int(r * 0.78)); g = '✆'
    bb = d.textbbox((0, 0), g, font=hs); d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), g, font=hs, fill=VINO)

def pill(num, y):
    def f(d, L):
        fn = czb(46); w = tw(num, fn, 2) + 150; h = 96; x0 = W / 2 - w / 2
        d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (255,))
        wa_icon(d, x0 + 52, y + h / 2, 32)
        dtext(d, x0 + 100, y + 20, num, fn, WHITE, tr=2, anchor='l')
    L = canvas(); d = ImageDraw.Draw(L); f(d, L); return shadowed(L, 12, 130, 5, halo=False)

def socials(y):
    def f(d, L):
        handle = '@espacioinmobiliarioantigua'; fh = cz(34)
        total = 3 * 44 + 2 * 16 + 24 + tw(handle, fh); x = W / 2 - total / 2
        for kind in 'fit':
            cx, cy = x + 22, y + 24
            if kind == 'f':
                d.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=WHITE)
                ff = ImageFont.truetype(SYM, 34, ); bb = d.textbbox((0, 0), 'f', font=czb(36))
                d.text((cx - 9, cy - 22), 'f', font=czb(36), fill=VINO)
            elif kind == 'i':
                d.rounded_rectangle((cx - 20, cy - 20, cx + 20, cy + 20), radius=11, outline=WHITE, width=4)
                d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), outline=WHITE, width=4)
                d.ellipse((cx + 9, cy - 15, cx + 14, cy - 10), fill=WHITE)
            else:
                sf = ImageFont.truetype(SYM, 44); bb = d.textbbox((0, 0), '♪', font=sf)
                d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), '♪', font=sf, fill=WHITE)
            x += 60
        d.text((x + 8, y + 4), handle, font=fh, fill=WHITE)
    return blk(f, 8, 190, 3)

def end_card(T0, T1, mode='fade', cta='AGENDA TU VISITA'):
    """Returns layers for the closing card starting at T0. mode: draw | assemble | fade."""
    layers = []
    lg = logo_img('t3', 470)
    LX, LY = (W - lg.width) // 2, 250
    lg_sh = canvas(); lg_sh.alpha_composite(lg, (LX, LY)); lg_sh = shadowed(lg_sh, 10, 150, 4)
    t_after = T0 + 1.6
    if mode == 'fade':
        layers.append(Layer(lg_sh, T0, T1, fin=1.1, fout=0.01, anim='zoomfade', sfx='bloom'))
        t_after = T0 + 1.2
    elif mode == 'draw':
        a = np.asarray(lg)[..., 3]
        # split: graphic (lamp+spiral) above text
        rows = (a > 30).sum(1); gap = None
        for y in range(int(lg.height * 0.45), lg.height):
            if rows[y] == 0: gap = y; break
        gap = gap or int(lg.height * 0.6)
        top = lg.copy(); top.putalpha(Image.fromarray(np.where(np.arange(lg.height)[:, None] < gap, a, 0).astype(np.uint8)))
        bot = lg.copy(); bot.putalpha(Image.fromarray(np.where(np.arange(lg.height)[:, None] >= gap, a, 0).astype(np.uint8)))
        ordr = draw_order(np.asarray(top)[..., 3])
        full = np.full((H, W), 2.0, np.float32); full[LY:LY + lg.height, LX:LX + lg.width] = ordr
        Lt = canvas(); Lt.alpha_composite(top, (LX, LY))
        layers.append(Layer(shadowed(Lt, 9, 140, 3), T0, T1, fin=0.05, fout=0.01, anim='none',
                            order=full, reveal=1.9, sfx='draw'))
        # text: letters reveal left->right with a wipe
        Lb = canvas(); Lb.alpha_composite(bot, (LX, LY))
        xo = np.tile(np.linspace(0, 1, W, dtype=np.float32), (H, 1))
        layers.append(Layer(shadowed(Lb, 9, 140, 3), T0 + 1.8, T1, fin=0.05, fout=0.01, anim='none',
                            order=xo, reveal=0.8, sfx='shimmer'))
        t_after = T0 + 2.7
    elif mode == 'assemble':
        a = np.asarray(lg)[..., 3]
        rows = (a > 30).sum(1); gap = None
        for y in range(int(lg.height * 0.45), lg.height):
            if rows[y] == 0: gap = y; break
        gap = gap or int(lg.height * 0.6)
        # second gap between ESPACIO / INMOBILIARIO
        gap2 = None
        for y in range(gap + 10, lg.height):
            if rows[y] == 0 and rows[y - 1] > 0: gap2 = y; break
        gap2 = gap2 or int(lg.height * 0.85)
        cols = (a[:gap] > 30).sum(0)
        # spiral vs lamp split: column of minimal ink in middle band
        mid = slice(int(lg.width * 0.35), int(lg.width * 0.65))
        split = int(lg.width * 0.35) + int(np.argmin(cols[mid]))
        yy = np.arange(lg.height)[:, None]; xx = np.arange(lg.width)[None, :]
        parts = [((yy < gap) & (xx < split), -700, -120, -25),       # spiral from left
                 ((yy < gap) & (xx >= split), 0, -900, 0),            # lamp drops from top
                 ((yy >= gap) & (yy < gap2), 800, 0, 0),              # ESPACIO from right
                 ((yy >= gap2), 0, 700, 0)]                           # INMOBILIARIO from below
        for k, (mk, dx, dy, rot) in enumerate(parts):
            pc = lg.copy(); pc.putalpha(Image.fromarray(np.where(mk, a, 0).astype(np.uint8)))
            Lp = canvas(); Lp.alpha_composite(pc, (LX, LY))
            layers.append(Layer(shadowed(Lp, 9, 140, 3), T0 + 0.22 * k, T1, fin=0.75, fout=0.01, anim='slide',
                                amt=dy, dx=dx, rot=rot, sfx='swish'))
        layers.append(Layer(lg_sh, T0 + 1.45, T0 + 1.75, fin=0.05, fout=0.25, anim='none'))  # glint pass
        t_after = T0 + 1.8
    py = LY + lg.height + 70
    layers.append(Layer(pill('+502 5565-4621', py), t_after, T1, fin=0.45, fout=0.01, anim='pop', sfx='pop'))
    layers.append(Layer(pill('+502 5952-8514', py + 122), t_after + 0.4, T1, fin=0.45, fout=0.01, anim='pop', sfx='pop'))
    cy = py + 122 + 96 + 60
    layers.append(Layer(blk(lambda d, L: dtext(d, W / 2, cy, cta, czb(50), WHITE, tr=9), 9, 200, 3),
                        t_after + 0.8, T1, fin=0.5, fout=0.01, anim='rise', amt=20, sfx='tick'))
    layers.append(Layer(socials(cy + 110), t_after + 1.2, T1, fin=0.5, fout=0.01, anim='rise', amt=16, sfx='tick'))
    return layers

# ---------------------------------------------------------------- captions
KEY = set(('285 mil dólares millones quetzales san miguel dueñas portal rosas 2 8 15 188 construcción tres habitaciones '
           'familia jardín español sala comedor cocina terraza principal walk-in closet baño privado dani álvarez '
           'espacio inmobiliario nivel').split())
def norm_w(w): return re.sub(r'[^\wáéíóúñü-]', '', w.lower())

def chunk_words(words, maxw=3, maxlen=22, gap=0.32):
    chunks = []; cur = []
    for i, w in enumerate(words):
        if cur and (len(cur) >= maxw or sum(len(x[0]) + 1 for x in cur) + len(w[0]) > maxlen or w[1] - cur[-1][2] > gap):
            chunks.append(cur); cur = []
        cur.append(w)
        if re.search(r'[.,?!]$', w[0]): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def captions(words, style):
    """style: dict(kind='chunk'|'word', font, size, y, upper, key_color, maxw, maxlen)"""
    layers = []
    kind = style['kind']; y0 = style['y']; cx = style.get('cx', W / 2 - 30)
    chunks = chunk_words(words, style.get('maxw', 3), style.get('maxlen', 22))
    for ci, ch in enumerate(chunks):
        t0 = ch[0][1] - 0.05
        t1 = ch[-1][2] + 0.25
        if ci + 1 < len(chunks): t1 = min(t1, chunks[ci + 1][0][1] - 0.02)
        t1 = max(t1, t0 + 0.35)
        txt = [re.sub(r'[,.]$', '', w[0]) for w in ch]
        if style.get('upper'): txt = [x.upper() for x in txt]
        else: txt = [x.lower() for x in txt]
        f = style['font'](style['size']); sp = style['size'] * 0.32
        widths = [tw(x, f, style.get('tr', 0)) for x in txt]
        total = sum(widths) + sp * (len(txt) - 1)
        x = cx - total / 2
        if kind == 'chunk':
            def fn(d, L, txt=txt, x=x, widths=widths, ch=ch):
                xx = x
                for w, t, wd in zip(ch, txt, widths):
                    col = BEIGE if (style.get('key_color') and norm_w(w[0]) in KEY) else WHITE
                    dtext(d, xx, y0, t, f, col, tr=style.get('tr', 0), anchor='l'); xx += wd + sp
            layers.append(Layer(blk(fn, 6, 220, 2), t0, t1, fin=0.18, fout=0.12, anim='rise', amt=10))
        else:   # word-by-word build with pop, keyword in beige
            xx = x
            for k, (w, t, wd) in enumerate(zip(ch, txt, widths)):
                col = BEIGE if norm_w(w[0]) in KEY else WHITE
                def fn(d, L, t=t, xx=xx, col=col):
                    dtext(d, xx, y0, t, f, col, tr=style.get('tr', 0), anchor='l')
                layers.append(Layer(blk(fn, 6, 235, 3), max(t0, w[1] - 0.04), t1, fin=0.16, fout=0.1, anim='pop'))
                xx += wd + sp
    return layers

# ---------------------------------------------------------------- audio
def load_wav(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).T
def save_wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1).T * 32767).astype('<i2').tobytes())

class Sfx:
    def __init__(self, total, seed=5):
        self.N = int(total * SR); self.x = np.zeros((2, self.N), np.float32)
        self.rng = np.random.default_rng(seed)
    def put(self, sig, t, pan=0.0):
        if sig.ndim == 1:
            sig = np.stack([sig * math.sqrt((1 - pan) / 2) * 1.414, sig * math.sqrt((1 + pan) / 2) * 1.414])
        i = int(t * SR)
        if i < 0: sig = sig[:, -i:]; i = 0
        j = min(self.N, i + sig.shape[1])
        if j > i: self.x[:, i:j] += sig[:, :j - i]
    def bandnoise(self, n, fc_fn, q=0.45):
        noise = self.rng.normal(0, 1, n); out = np.zeros(n); hop = 512; win = np.hanning(2 * hop)
        fr = np.fft.rfftfreq(2 * hop, 1 / SR)
        for s in range(0, n - 2 * hop, hop):
            X = np.fft.rfft(noise[s:s + 2 * hop] * win)
            X *= np.exp(-((np.log(fr + 1) - np.log(fc_fn((s + hop) / n))) ** 2) / (2 * q ** 2))
            out[s:s + 2 * hop] += np.fft.irfft(X, 2 * hop)
        return out / (np.abs(out).max() + 1e-9)
    def whoosh(self, t, dur=0.7, gain=0.22, lo=300, hi=5500, pan_dir=1):
        n = int(dur * SR); x = np.arange(n) / n
        sig = self.bandnoise(n, lambda p: lo * (hi / lo) ** (math.sin(math.pi * min(p / 0.7, 1) / 2) if p < 0.7 else 1 - (p - .7) / .3 * .5))
        env = np.where(x < 0.7, (x / 0.7) ** 2.2, np.exp(-(x - 0.7) * 14))
        sig = sig * env * gain
        pan = np.clip(-0.7 + 1.4 * x, -0.7, 0.7) * pan_dir
        self.put(np.stack([sig * np.sqrt((1 - pan) / 2) * 1.4, sig * np.sqrt((1 + pan) / 2) * 1.4]), t - 0.7 * dur)
    def swish(self, t, gain=0.16, pan=0.0):
        n = int(0.35 * SR); x = np.arange(n) / n
        sig = self.bandnoise(n, lambda p: 1800 + 4000 * p, 0.5) * np.sin(np.pi * x) ** 1.5 * gain
        self.put(sig, t - 0.12, pan)
    def pop(self, t, gain=0.22, f0=900, pan=0.0):
        n = int(0.16 * SR); tt = np.arange(n) / SR
        f = f0 * (1 + 0.8 * np.exp(-tt * 60))
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 38) * np.minimum(1, tt / 0.002) * gain
        self.put(sig, t, pan)
    def tick(self, t, gain=0.18, pan=0.0):
        n = int(0.09 * SR); tt = np.arange(n) / SR
        sig = (np.sin(2 * np.pi * 2400 * tt) * 0.6 + self.rng.normal(0, 1, n) * 0.4) * np.exp(-tt * 75) * gain
        self.put(sig, t, pan)
    def hit(self, t, gain=0.32):
        n = int(2.2 * SR); tt = np.arange(n) / SR
        f = 62 + 50 * np.exp(-tt * 9)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.4)
        sh = sum(np.sin(2 * np.pi * fr * tt + k) * np.exp(-tt * (1.8 + k * .5)) * 0.1 for k, fr in enumerate([880, 1320, 1760, 2640]))
        self.put((body * 0.9 + sh) * np.minimum(1, tt / 0.008) * gain, t)
    def bloom(self, t, gain=0.22):
        n = int(2.6 * SR); tt = np.arange(n) / SR
        sig = sum(np.sin(2 * np.pi * fr * tt + k) * 0.18 for k, fr in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.5]))
        env = np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - 0.6) * 1.6)
        self.put(sig * env * gain, t - 0.3)
    def shimmer(self, t, gain=0.14, dur=0.9):
        n = int(dur * SR); tt = np.arange(n) / SR
        sig = np.zeros(n)
        for k in range(14):
            st = int(self.rng.uniform(0, 0.7) * n); fr = self.rng.uniform(2500, 7000); m = n - st
            sig[st:] += np.sin(2 * np.pi * fr * tt[:m]) * np.exp(-tt[:m] * 18) * 0.25
        self.put(sig * gain, t, self.rng.uniform(-.4, .4))
    def draw(self, t, gain=0.08, dur=1.9):
        n = int(dur * SR); x = np.arange(n) / n
        sig = self.bandnoise(n, lambda p: 2500 + 1500 * math.sin(p * 30), 0.35) * (0.6 + 0.4 * np.sin(np.pi * x)) * gain
        sig *= np.minimum(1, x / 0.05) * np.minimum(1, (1 - x) / 0.1)
        self.put(sig, t)
    def riser(self, t_end, dur=1.4, gain=0.16):
        n = int(dur * SR); x = np.arange(n) / n
        sig = self.bandnoise(n, lambda p: 400 * (12 ** p), 0.4) * x ** 2.5 * gain
        self.put(sig, t_end - dur)
    def flash(self, t, gain=0.2):
        self.shimmer(t - 0.05, gain * 0.8, 0.6); self.whoosh(t, 0.5, gain * 0.7, 1500, 9000)
    def shutter(self, t, gain=0.22):
        for k, dt in enumerate([0, 0.045]):
            n = int(0.05 * SR); tt = np.arange(n) / SR
            sig = self.rng.normal(0, 1, n) * np.exp(-tt * 140) * gain
            self.put(sig, t + dt)

def voice_bus(edit, normdir, total, workdir):
    VCH = ("highpass=f=90,lowpass=f=13000,afftdn=nr=14:nf=-40:tn=1,"
           "equalizer=f=250:t=q:w=1.1:g=-2.5,equalizer=f=3000:t=q:w=1.3:g=3,equalizer=f=8500:t=h:w=0.7:g=1.5,"
           "acompressor=threshold=-24dB:ratio=3.2:attack=6:release=150:makeup=4dB,loudnorm=I=-16:TP=-2:LRA=6")
    N = int(total * SR); bus = np.zeros((2, N), np.float32)
    for i, v in enumerate(edit.voice):
        o = f'{workdir}/v{i}.wav'; d = v['b'] - v['a']
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(v['a']), '-t', f'{d:.3f}', '-i', f"{normdir}/IMG_{v['clip']}.mov",
             '-af', VCH + f",afade=t=in:d=0.06,afade=t=out:st={d - 0.12:.3f}:d=0.12,aresample={SR}", '-ac', '2', '-ar', str(SR), o])
        x = load_wav(o); i0 = int(v['T'] * SR); j = min(N, i0 + x.shape[1]); bus[:, i0:j] += x[:, :j - i0]
    return bus

def master(voice, music, fx, workdir, out, music_gain=0.30):
    N = voice.shape[1]
    save_wav(f'{workdir}/voice.wav', voice); save_wav(f'{workdir}/fx.wav', fx)
    m = load_wav(music)[:, :N]
    if m.shape[1] < N: m = np.pad(m, ((0, 0), (0, N - m.shape[1])))
    save_wav(f'{workdir}/music.wav', m * music_gain)
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{workdir}/voice.wav', '-i', f'{workdir}/music.wav', '-i', f'{workdir}/fx.wav',
         '-filter_complex',
         "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400:makeup=1[md];"
         "[v][md][2:a]amix=inputs=3:normalize=0[m];[m]alimiter=limit=0.95:attack=5:release=60",
         '-ar', str(SR), f'{workdir}/pre.wav'])
    r = subprocess.run(['ffmpeg', '-i', f'{workdir}/pre.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    mm = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
          f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{workdir}/pre.wav', '-af', ln + f',aresample={SR}', '-ar', str(SR), out])

# ---------------------------------------------------------------- assemble
XF = {'fade': 'fade', 'zoom': 'zoomin', 'whipL': 'slideleft', 'whipR': 'slideright', 'whipU': 'slideup',
      'flash': 'fadewhite', 'twirl': 'radial', 'dissolve': 'dissolve', 'black': 'fadeblack'}

def assemble(edit, layers, segdir, audio, out, look_post=''):
    segs = edit.segs; inputs = []; fc = []
    for g in segs: inputs += ['-i', f"{segdir}/{g['id']}.mp4"]
    fc.append(f"[0:v]settb=1/{FPS},setpts=PTS-STARTPTS[s0]"); cur = '[s0]'; curlen = segs[0]['dur']
    hblur = []; gblur = []
    for k, g in enumerate(segs[1:], start=1):
        fc.append(f"[{k}:v]settb=1/{FPS},setpts=PTS-STARTPTS[s{k}]")
        typ, xf = g['tr']
        if xf > 0:
            off = curlen - xf
            fc.append(f"{cur}[s{k}]xfade=transition={XF[typ]}:duration={xf}:offset={off:.4f},settb=1/{FPS}[j{k}]")
            mid = off + xf / 2
            if typ.startswith('whip'): hblur.append((mid - xf * 0.42, mid + xf * 0.42))
            if typ in ('zoom', 'twirl'): gblur.append((mid - xf * 0.3, mid + xf * 0.3))
            curlen = off + g['dur']
        else:
            fc.append(f"{cur}[s{k}]concat=n=2:v=1:a=0,settb=1/{FPS}[j{k}]"); curlen += g['dur']
        cur = f'[j{k}]'
    post = ''
    if hblur:
        en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in hblur)
        post += f",gblur=sigma=38:sigmaV=0.01:steps=2:enable='{en}'"
    if gblur:
        en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in gblur)
        post += f",gblur=sigma=10:steps=2:enable='{en}'"
    fc.append(f"{cur}null{post}{look_post}[base]")
    NF = round(edit.total * FPS)
    ov = len(segs); au = ov + 1
    inputs += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0', '-i', audio]
    fc.append(f"[{ov}:v]settb=1/{FPS},setpts=PTS-STARTPTS[ovl]")
    fc.append(f"[base][ovl]overlay=0:0:format=auto:shortest=0,fade=t=in:st=0:d=0.25,"
              f"fade=t=out:st={edit.total - 0.35:.3f}:d=0.35,format=yuv420p[vout]")
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + [
        '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', f'{au}:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.2', '-preset', 'medium', '-crf', '19',
        '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', '60',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-frames:v', str(NF), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(NF):
        p.stdin.write(composite(layers, n / FPS).tobytes())
        if n % 450 == 0: print('frame', n, '/', NF, flush=True)
    p.stdin.close(); p.wait(); assert p.returncode == 0
    print('done', out, edit.total)

# ---------------------------------------------------------------- driver
def build(name, edit, make_layers, look, music_fn, sfx_fn, stage='all', music_gain=0.30):
    work = P('work', name); segdir = f'{work}/seg'; os.makedirs(segdir, exist_ok=True)
    os.makedirs(P('out'), exist_ok=True)
    print(name, 'total', edit.total)
    for g in edit.segs:
        print(f"  {g['id']:>3} {str(g.get('src')):>6} ss={g.get('ss', 0)!s:>6} dur={g['dur']:.2f} "
              f"t={edit.tl[g['id']][0]:6.2f} tr={g['tr']}")
    if stage == 'plan': return
    layers = make_layers(edit)
    if stage in ('all', 'seg'):
        with ThreadPoolExecutor(3) as ex:
            for sid, info in ex.map(lambda g: render_seg(g, look, segdir), edit.segs): print('  seg', sid, info, flush=True)
    if stage in ('all', 'audio'):
        voice = voice_bus(edit, P('norm'), edit.total, work)
        fx = Sfx(edit.total)
        for ly in layers:
            if ly.sfx: getattr(fx, ly.sfx)(ly.t0)
        sfx_fn(edit, fx)
        mus = music_fn(edit, work)
        master(voice, mus, fx.x, work, f'{work}/master.wav', music_gain)
    if stage in ('all', 'video'):
        assemble(edit, layers, segdir, f'{work}/master.wav', P('out', f'{name}.mp4'))
    if stage.startswith('still'):
        ts = [float(x) for x in stage.split(':')[1].split(',')]
        for t in ts:
            Image.fromarray(composite(layers, t), 'RGBA').save(f'{work}/ov_{t}.png')

# ---------------------------------------------------------------- helpers shared by ideas
def trans_sfx(edit, fx, skip=()):
    d = 1
    for g in edit.segs[1:]:
        typ, xf = g['tr']
        if xf == 0 or g['id'] in skip: continue
        tm = edit.t(g['id']) + xf / 2; d = -d
        if typ.startswith('whip'): fx.whoosh(tm + 0.08, 0.55, 0.22, 400, 6500, pan_dir=d)
        elif typ in ('zoom', 'twirl'): fx.whoosh(tm + 0.08, 0.65, 0.2, 500, 8000, pan_dir=d)
        elif typ == 'flash': fx.flash(tm)
        else: fx.whoosh(tm + 0.15, 0.9, 0.07, 250, 2500, pan_dir=d)

def plate(n, t, blur=0, z=(1.0, 1.06), grad=None, look='bright', night=None):
    """Still-based plate generator for py segments."""
    base = still(n, t, look)
    if blur: base = blur_np(base, blur)
    if grad is not None: base = grad(base)
    def gen(k, N):
        return zoom_frame(base, z[0] + (z[1] - z[0]) * smooth(k / max(N - 1, 1)))
    return gen

def vino_grad(img, strength=0.8):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    a = strength * (0.55 + 0.45 * np.abs(y - 0.45) / 0.55)
    col = np.array([45, 10, 9], np.float32)
    return img * (1 - a) + col * a

def wt(words, w, n=1):
    """timeline start of the n-th occurrence of word w"""
    c = 0
    for x in words:
        if norm_w(x[0]) == norm_w(w):
            c += 1
            if c == n: return x[1]
    raise KeyError(w)

def pin_icon(d, cx, cy, r, col=VINO, inner=WHITE):
    d.ellipse((cx - r, cy - r * 1.6, cx + r, cy + r * 0.4), fill=col)
    d.polygon([(cx - r * 0.86, cy - r * 0.2), (cx + r * 0.86, cy - r * 0.2), (cx, cy + r * 1.3)], fill=col)
    d.ellipse((cx - r * 0.42, cy - r * 1.02, cx + r * 0.42, cy - r * 0.18), fill=inner)

def check_icon(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BEIGE)
    d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=VINO, width=max(4, int(r * .22)), joint='curve')

FIXES = {'Danny': 'Dani', 'contactanos.': 'contáctanos.', 'walk-in': 'walk-in', 'acompáñame.': 'acompáñame.'}
def words_db(): return json.load(open(P('transcripts.json')))

def gen_music(edit, work, sections):
    out = f'{work}/music_raw.wav'
    run(['python3', P('scripts', 'music.py'), str(edit.total), out, ','.join(f'{s:.2f}' for s in sections)])
    return out
