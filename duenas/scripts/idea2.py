# IDEA 2 — "Recorrido rápido": dinámica para TikTok. Logo: se arma.
import sys
from engine import *
import subprocess

VOICE = [('2389', 2.05, 9.25, 'a', 0.15),
         ('2393', 1.40, 11.0, 'b', -0.10),
         ('2396', 2.20, 8.60, 'f', 0.25),
         ('2398', 1.50, 8.50, 'k', 0.20),
         ('2406', 2.80, 9.95, 'r', 0.15),
         ('2409', 5.75, 10.95, 'w', 0.25)]

def graded_file(path, n, t, look='punch'):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-frames:v', '1', '-vf',
                          f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},' + grade_filter(n, t, look),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)

def furnish(n, t, ai_path, t_rev=0.55, d_rev=0.9):
    """Empty room -> AI-staged room with a soft light sweep (left to right)."""
    cache = {}
    def gen(k, N):
        if not cache:
            cache['a'] = still(n, t, 'punch'); cache['b'] = graded_file(ai_path, n, t)
        a, b = cache['a'], cache['b']
        tt = k / FPS; p = clamp((tt - t_rev) / d_rev)
        q = e_out(p) if p < 1 else 1.0
        x = np.arange(W, dtype=np.float32)[None, :, None]
        edge = -200 + q * (W + 400)
        m = np.clip((edge - x) / 160 + 0.5, 0, 1)
        glow = np.exp(-((x - edge) / 50) ** 2) * (0 < p < 1) * 90
        img = a * (1 - m) + b * m + glow
        return zoom_frame(img, 1.0 + 0.07 * k / max(N - 1, 1))
    return gen

AI = P('ai')

SEGS = [
    dict(id='a', sync=0, dur=7.4),
    dict(id='b', src='2365', ss=1.0, dur=1.0, tr=('whipL', 0.25)),
    dict(id='c', src='2367', ss=4.0, dur=0.9, tr=('whipR', 0.25)),
    dict(id='d', sync=1, dur=4.85, tr=('zoom', 0.25)),
    dict(id='e', src='2364', ss=0.5, dur=3.7, tr=('flash', 0.3), zoom=(1.0, 1.12)),
    dict(id='f', sync=2, dur=2.6, tr=('zoom', 0.3)),
    dict(id='g', src='2370', ss=0.5, dur=1.0, tr=('whipL', 0.25)),
    dict(id='h', py=furnish('2387', 1.0, P('ai', 'hab_vigas_ai_al.png')), dur=2.7, tr=('whipR', 0.25)),
    dict(id='i', src='2382', ss=1.0, dur=1.1, tr=('whipL', 0.25)),
    dict(id='j', py=plate('2381', 2.0, blur=20, z=(1.0, 1.08), grad=lambda im: vino_grad(im, 0.5), look='punch'),
         dur=3.4, tr=('flash', 0.3)),
    dict(id='k', sync=3, dur=2.6, tr=('twirl', 0.35)),
    dict(id='l', src='2399', ss=0.3, dur=1.0, tr=('whipL', 0.25)),
    dict(id='m', src='2367', ss=6.5, dur=1.0, tr=('whipR', 0.25)),
    dict(id='n', py=furnish('2371', 11.0, P('ai', 'sala_ai_al.png'), 0.35, 0.9), dur=3.0, tr=('zoom', 0.25)),
    dict(id='o', src='2376', ss=0.3, dur=1.4, tr=('whipL', 0.25)),
    dict(id='p', src='2402', ss=0.3, dur=1.3, tr=('zoom', 0.25)),
    dict(id='q', src='2380', ss=7.0, dur=1.3),
    dict(id='r', sync=4, dur=3.3, tr=('whipU', 0.25), zoom=(1.0, 1.15), zx=0.6, zy=0.5),
    dict(id='s', src='2384', ss=1.0, dur=1.2, tr=('whipL', 0.25)),
    dict(id='t', src='2387', ss=2.5, dur=1.2, tr=('whipR', 0.25)),
    dict(id='u', src='2381', ss=2.0, dur=2.6, tr=('zoom', 0.25), zoom=(1.0, 1.1)),
    dict(id='v', py=plate('2386', 9.0, blur=16, z=(1.08, 1.0), grad=lambda im: vino_grad(im, 0.62), look='punch'),
         dur=3.8, tr=('flash', 0.3)),
    dict(id='w', sync=5, dur=5.5, tr=('zoom', 0.3), zoom=(1.0, 1.3), zx=0.45, zy=0.45),
    dict(id='x', py=plate('2409', 11.6, blur=16, z=(1.0, 1.05), look='punch'), dur=7.0, tr=('whipL', 0.3)),
]
E = Edit(SEGS, VOICE)

def big(txt, y, size=96, col=WHITE, f=czb, tr=4):
    return blk(lambda d, _: dtext(d, W / 2 - 30, y, txt, f(size), col, tr=tr), 10, 220)

def photo_card(n, t, w=430, h=600, rot=0):
    im = Image.fromarray(still(n, t, 'punch').astype(np.uint8))
    # crop center to card aspect
    s = max(w / im.width, h / im.height) * 1.15
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x0 = (im.width - w) // 2; y0 = (im.height - h) // 2; im = im.crop((x0, y0, x0 + w, y0 + h)).convert('RGBA')
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius=34, fill=255)
    card = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, w + 15, h + 15), radius=40, fill=WHITE + (255,))
    im.putalpha(m); card.alpha_composite(im, (8, 8))
    return card.rotate(rot, resample=Image.BICUBIC, expand=True)

def layers(e):
    L = [scrim_layer(0, e.t('x', 0.3), top=0.34, cap=0.30)]
    words = e.word_times(words_db(), FIXES)
    # ---- hook: price pop
    t285 = wt(words, '285'); tq = wt(words, 'millones')
    L.append(Layer(big('$285,000', 300, 150), t285, e.end('a', -0.1), fin=0.35, fout=0.2, anim='pop', sfx='hit'))
    L.append(Layer(big('≈ Q2.2 MILLONES', 500, 58, BEIGE), tq, e.end('a', -0.1), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    # ---- location
    ts = wt(words, 'San')
    def loc(d, _):
        pin_icon(d, W / 2 - 30, 330, 40, VINO, WHITE)
        dtext(d, W / 2 - 30, 410, 'SAN MIGUEL DUEÑAS', czb(70), WHITE, tr=3)
        dtext(d, W / 2 - 30, 505, 'PORTAL DE LAS ROSAS 2', czb(46), BEIGE, tr=6)
    L.append(Layer(blk(loc, 10, 220), ts - 0.1, wt(words, '8') - 0.1, fin=0.35, fout=0.2, anim='pop', sfx='pop'))
    t8 = wt(words, '8'); t188 = wt(words, '188')
    L.append(Layer(big('8 × 15 M', 300, 120), t8, t188 - 0.05, fin=0.3, fout=0.15, anim='pop', sfx='pop'))
    L.append(Layer(big('DE TERRENO', 460, 46, BEIGE, tr=10), t8 + 0.15, t188 - 0.05, fin=0.3, fout=0.15, sfx='tick'))
    def count188(t, d, L_):
        p = e_out((t - t188) / 0.9); v = int(round(188 * p))
        dtext(d, W / 2 - 30, 280, f'{v} M²', czb(170), WHITE, tr=4)
        dtext(d, W / 2 - 30, 490, 'DE CONSTRUCCIÓN', czb(48), BEIGE, tr=8)
    L.append(DynLayer(count188, t188, e.end('e', -0.05), fin=0.2, fout=0.2, sfx='riser'))
    # ---- rooms
    t3 = wt(words, 'tres')
    L.append(Layer(big('3 HABITACIONES', 300, 92), t3, e.end('i', -0.1), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    tn = wt(words, 'primer')
    L.append(Layer(big('UNA EN PRIMER NIVEL', 430, 46, BEIGE, tr=6), tn - 0.2, e.end('i', -0.1), fin=0.3, fout=0.2, anim='pop', sfx='tick'))
    # ---- floating photo cards (bathrooms)
    j0 = e.t('j')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 250, 'TODAS CON', czb(72), WHITE, tr=6), 10, 220), j0 + 0.15, e.end('j', 0.1), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 330, 'baño privado', scr(130), BEIGE), 10, 220), j0 + 0.45, e.end('j', 0.1), fin=0.4, fout=0.2, anim='pop', sfx='swish'))
    cards = [('2369', 1.0, 140, 500, -7, -900, 0), ('2378', 4.0, 560, 530, 6, 900, 0), ('2381', 2.6, 330, 700, -2, 0, 1100)]
    for k, (n, t, x, y, rot, dx, dy) in enumerate(cards):
        c = photo_card(n, t, 380, 520, rot)
        C = canvas(); C.alpha_composite(c, (int(x - 30), int(y)))
        L.append(Layer(shadowed(C, 18, 170, 10, halo=False), j0 + 0.55 + 0.32 * k, e.end('j', 0.1), fin=0.55, fout=0.2,
                       anim='slide', dx=dx, amt=dy, rot=-rot * 2, sfx='shutter'))
    # ---- social area labels
    for w_, txt in [('jardín', 'JARDÍN'), ('español', 'CORREDOR ESPAÑOL')]:
        tt = wt(words, w_)
        L.append(Layer(big(txt, 300, 88 if len(txt) < 10 else 66), tt - 0.1, tt + 1.3, fin=0.25, fout=0.2, anim='pop', sfx='pop'))
    for k, (w_, txt) in enumerate([('sala', 'SALA'), ('comedor', 'COMEDOR'), ('cocina', 'COCINA')]):
        tt = wt(words, w_)
        L.append(Layer(big(txt, 280 + k * 120, 84, BEIGE if k == 1 else WHITE), tt - 0.05, e.end('o', -0.1), fin=0.25, fout=0.2, anim='pop', sfx='pop'))
    # ---- upstairs
    tt = wt(words, 'terraza')
    L.append(Layer(big('TERRAZA', 300, 110), tt - 0.1, e.end('r', -0.05), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    tt = wt(words, 'walk-in')
    L.append(Layer(big('WALK-IN CLOSET', 300, 80), tt - 0.1, e.end('u', -0.1), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    tt = wt(words, 'baño')
    L.append(Layer(big('+ BAÑO PRIVADO', 420, 62, BEIGE), tt - 0.1, e.end('u', -0.1), fin=0.3, fout=0.2, anim='pop', sfx='pop'))
    # ---- price counter + financing badge
    v0 = e.t('v') + 0.3
    def price(t, d, L_):
        p = e_out((t - v0) / 1.1); v = int(round(285 * p))
        dtext(d, W / 2 - 30, 470, f'${v},000', czb(170), WHITE, tr=3)
        # rising bars ("gráfica que sube")
        for k in range(5):
            hh = (60 + k * 45) * clamp((t - v0 - 0.12 * k) / 0.6)
            x = W / 2 - 30 - 170 + k * 70
            d.rounded_rectangle((x, 420 - hh, x + 46, 420), radius=8, fill=BEIGE + (230,))
    L.append(DynLayer(price, v0, e.end('v', 0.2), fin=0.2, fout=0.3, sfx='riser'))
    L.append(Layer(big('PRECIO DE VENTA', 690, 44, BEIGE, tr=12), v0 + 0.9, e.end('v', 0.2), fin=0.3, fout=0.3, sfx='hit'))
    def badge(d, _):
        txt = 'FINANCIAMIENTO BANCARIO'; f = czb(46); w = tw(txt, f, 3) + 90; h = 100; x0 = W / 2 - 30 - w / 2; y = 800
        d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (255,), outline=BEIGE + (255,), width=3)
        dtext(d, W / 2 - 30, y + 26, txt, f, WHITE, tr=3)
    L.append(Layer(blk(badge, 12, 160), v0 + 1.5, e.end('v', 0.2), fin=0.4, fout=0.3, anim='pop', sfx='pop'))
    # ---- AI staging tag (disclosure)
    def tag(d, _):
        txt = 'AMBIENTACIÓN VIRTUAL'; f = czb(26); w = tw(txt, f, 3) + 50; h = 50; x0 = 80; y = 1560 - 80
        d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (225,), outline=BEIGE + (220,), width=2)
        dtext(d, x0 + 25, y + 11, txt, f, WHITE, tr=3, anchor='l')
    for sid, tr_ in (('h', 0.55), ('n', 0.35)):
        L.append(Layer(blk(tag, 6, 120), e.t(sid, tr_ + 0.6), e.end(sid, -0.05), fin=0.3, fout=0.15, anim='rise', amt=10))
    # ---- captions word by word, keyword colour
    L += captions(words, dict(kind='word', font=czb, size=64, y=1310, upper=True, maxw=2, maxlen=16))
    L += end_card(e.t('x', 0.4), e.total + 0.1, mode='assemble')
    return L

def sfx(e, fx):
    trans_sfx(e, fx)
    for sid, tr_ in (('h', 0.55), ('n', 0.35)):
        fx.whoosh(e.t(sid, tr_ + 0.5), 0.9, 0.2, 600, 9000)
        fx.shimmer(e.t(sid, tr_ + 0.2), 0.16, 1.2)

def music(e, work):
    out = f'{work}/music_raw.wav'
    run(['python3', P('scripts', 'beat.py'), str(e.total), out, str(e.t('b'))])
    return out

if __name__ == '__main__':
    build('idea2_rapido', E, layers, 'punch', music, sfx, stage=sys.argv[1] if len(sys.argv) > 1 else 'all', music_gain=0.34)
