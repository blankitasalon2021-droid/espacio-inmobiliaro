# IDEA 3 — "De día a noche": emocional, premium, pausada. Logo: aparece (fundido + zoom).
import sys
from engine import *

VOICE = [('2389', 2.05, 9.25, 'b', 0.35),
         ('2393', 1.40, 11.0, 'c', 0.50),
         ('2396', 2.20, 8.60, 'e', 0.40),
         ('2398', 1.50, 8.50, 'h', 0.30),
         ('2406', 2.80, 9.95, 'l', 1.20),
         ('2409', 5.75, 10.95, 'r', 0.40)]

# ---------------- day -> night plate (terrace with wall lantern)
LAMP = (34, 548)
def night_gen():
    day = still('2386', 10.3, 'warm')
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lum = day.mean(2, keepdims=True)
    # golden hour
    gold = np.clip(day * np.array([1.08, 0.97, 0.80]) * 0.98 + np.array([12, 4, -6]), 0, 255)
    gold = gold * (1 - 0.18 * (yy / H)[..., None])
    # blue hour / night
    v = (yy / H)[..., None]
    top = np.array([0.42, 0.52, 1.05]); hor = np.array([1.15, 0.72, 0.62]); low = np.array([0.50, 0.58, 0.95])
    hy = 0.47
    tint = np.where(v < hy, top + (hor - top) * (v / hy) ** 1.6, hor + (low - hor) * np.clip((v - hy) / 0.2, 0, 1))
    skyish = np.clip((lum - 150) / 60, 0, 1) * np.clip((980 - yy) / 40, 0, 1)[..., None] * np.clip((xx - 400) / 60, 0, 1)[..., None]
    night = day * 0.22 * tint + skyish * lum * 0.42 * tint
    # lantern light: core + wall wash + floor pool
    def glow(cx, cy, r, s):
        return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None] * s
    warm = np.array([255, 178, 92], np.float32)
    lamp = glow(*LAMP, 22, 1.2) + glow(*LAMP, 90, 0.55) + glow(LAMP[0] + 60, LAMP[1] + 260, 300, 0.32)
    floor = glow(380, 1500, 420, 0.16)
    night_lit = night + warm * (lamp + floor) * 0.9 + night * (lamp * 1.5)
    return day, gold, night, night_lit

_DN = {}
def dn():
    if not _DN: _DN['v'] = night_gen()
    return _DN['v']

def daynight(k, N):
    day, gold, night, lit = dn()
    p = k / max(N - 1, 1)
    if p < 0.35: img = day + (gold - day) * smooth(p / 0.35)
    elif p < 0.75: img = gold + (night - gold) * smooth((p - 0.35) / 0.4)
    else: img = night
    on = smooth((p - 0.62) / 0.08) * (0.9 + 0.1 * math.sin(k * 1.7)) if p > 0.62 else 0
    img = img + (lit - night) * on
    return zoom_frame(img, 1.0 + 0.06 * smooth(p), 0.35, 0.5)

def endbg(k, N):
    if 'blur' not in _DN:
        _DN['blur'] = blur_np(dn()[3], 16)
    return zoom_frame(_DN['blur'], 1.0 + 0.04 * smooth(k / max(N - 1, 1)), 0.4, 0.5)

SEGS = [
    dict(id='a', src='2367', ss=0.0, dur=4.4, speed=0.6, zoom=(1.0, 1.06)),
    dict(id='b', sync=0, dur=7.5, tr=('fade', 0.6)),
    dict(id='c', src='2365', ss=2.0, dur=3.6, tr=('dissolve', 0.5), zoom=(1.15, 1.0)),
    dict(id='d', sync=1, dur=7.2, tr=('dissolve', 0.5)),
    dict(id='e', src='2370', ss=0.3, dur=3.0, tr=('fade', 0.5), zoom=(1.15, 1.0)),
    dict(id='f', sync=2, dur=4.4, tr=('dissolve', 0.4)),
    dict(id='g', src='2378', ss=2.0, dur=2.8, speed=0.7, tr=('fade', 0.5)),
    dict(id='h', sync=3, dur=3.6, tr=('fade', 0.5)),
    dict(id='i', src='2367', ss=5.5, dur=2.0),
    dict(id='j', src='2371', ss=9.0, dur=2.2, speed=0.8, tr=('dissolve', 0.4)),
    dict(id='k', src='2376', ss=0.3, dur=2.2, tr=('dissolve', 0.4)),
    dict(id='l', src='2380', ss=4.5, dur=3.4, speed=0.8, tr=('fade', 0.5)),
    dict(id='m', sync=4, dur=3.0, tr=('dissolve', 0.4), zoom=(1.0, 1.1), zx=0.6, zy=0.5),
    dict(id='n', src='2387', ss=0.5, dur=2.0, tr=('dissolve', 0.4)),
    dict(id='o', src='2382', ss=14.0, dur=2.6, tr=('fade', 0.4)),
    dict(id='p', src='2386', ss=0.0, dur=5.0, speed=0.6, tr=('fade', 0.7), zoom=(1.12, 1.0)),
    dict(id='q', py=plate('2364', 3.0, z=(1.0, 1.04), look='warm'), dur=4.8, tr=('flash', 0.4)),
    dict(id='r', sync=5, dur=5.6, tr=('fade', 0.5), zoom=(1.0, 1.25), zx=0.45, zy=0.45),
    dict(id='s', py=daynight, dur=4.6, tr=('fade', 0.6)),
    dict(id='t', py=endbg, dur=7.0, tr=('dissolve', 0.8)),
]
E = Edit(SEGS, VOICE)

def thin(txt, y, size=60, col=WHITE, tr=8, f=cz):
    return blk(lambda d, _: dtext(d, W / 2 - 30, y, txt, f(size), col, tr=tr), 9, 210)

def letters(txt, y, t0, t1, size, col=WHITE, f=cz, tr=10, step=0.07):
    out = []; fn = f(size); x = W / 2 - 30 - tw(txt, fn, tr) / 2
    for k, ch in enumerate(txt):
        if ch != ' ':
            out.append(Layer(blk(lambda d, _, ch=ch, x=x: d.text((x, y), ch, font=fn, fill=col), 8, 210),
                             t0 + k * step, t1, fin=0.35, fout=0.6, anim='rise', amt=14))
        x += fn.getlength(ch) + tr
    return out

def layers(e):
    L = [scrim_layer(0, e.t('t', 0.2), top=0.28, cap=0.22)]
    words = e.word_times(words_db(), FIXES)
    # ---- opening: letter by letter
    L += letters('TU HOGAR', 360, 0.5, e.t('b', 0.5), 96, WHITE, czb, 12)
    L += letters('te espera', 470, 1.3, e.t('b', 0.5), 120, BEIGE, scr, 0)
    L.append(Layer(thin('SAN MIGUEL DUEÑAS', 640, 38, WHITE, 14), 2.4, e.t('b', 0.5), fin=0.8, fout=0.6, sfx='shimmer'))
    L.append(Layer(canvas(), 0.5, 1.0, sfx='shimmer'))   # sound for the letters
    # ---- price mention, thin
    t285 = wt(words, '285')
    L.append(Layer(thin('US$285,000', 300, 90, WHITE, 6), t285, e.end('b', -0.3), fin=0.7, fout=0.5, sfx='tick'))
    # ---- location & size (thin)
    ts = wt(words, 'San')
    def loc(d, _):
        pin_icon(d, W / 2 - 30, 330, 26, BEIGE, VINO)
        dtext(d, W / 2 - 30, 390, 'SAN MIGUEL DUEÑAS', cz(58), WHITE, tr=8)
        dtext(d, W / 2 - 30, 470, 'portal de las rosas 2', cz(40), BEIGE, tr=6)
    L.append(Layer(blk(loc, 9, 210), ts - 0.1, wt(words, '8') - 0.2, fin=0.7, fout=0.4, sfx='tick'))
    t8 = wt(words, '8')
    L.append(Layer(thin('8 × 15 m   ·   188 m²', 320, 64, WHITE, 4), t8, e.end('d', -0.2), fin=0.7, fout=0.4, sfx='tick'))
    L.append(Layer(thin('terreno            construcción', 410, 32, BEIGE, 6), wt(words, '188'), e.end('d', -0.2), fin=0.7, fout=0.4))
    # ---- rooms
    t3 = wt(words, 'tres')
    L.append(Layer(thin('3 habitaciones', 300, 76, WHITE, 6), t3, e.end('f', -0.2), fin=0.7, fout=0.4, sfx='tick'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 400, 'para toda la familia', scr(84), BEIGE), 9, 210),
                   wt(words, 'familia') - 0.3, e.end('f', -0.2), fin=0.7, fout=0.4, sfx='swish'))
    L.append(Layer(thin('cada una con', 300, 44, BEIGE, 10), e.t('g', 0.4), e.end('g', -0.1), fin=0.7, fout=0.4))
    L.append(Layer(thin('BAÑO PRIVADO', 370, 76, WHITE, 8), e.t('g', 0.8), e.end('g', -0.1), fin=0.7, fout=0.4, sfx='tick'))
    # ---- social area
    for k, w_ in enumerate(['sala', 'comedor', 'cocina']):
        tt = wt(words, w_)
        L.append(Layer(thin(w_, 300 + k * 92, 64, WHITE if k != 1 else BEIGE, 10), tt - 0.05, e.end('k', -0.2), fin=0.6, fout=0.4, sfx='tick'))
    tt = wt(words, 'jardín')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 300, 'jardín & corredor español', scr(80), BEIGE), 9, 210), tt, wt(words, 'sala') - 0.3, fin=0.7, fout=0.4, sfx='swish'))
    # ---- terrace
    tt = wt(words, 'terraza')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 290, 'Terraza', scr(150), BEIGE), 9, 210), tt - 0.2, e.end('m', -0.2), fin=0.8, fout=0.4, sfx='swish'))
    tt = wt(words, 'walk-in')
    L.append(Layer(thin('walk-in closet', 300, 66, WHITE, 8), tt - 0.1, e.end('o', -0.2), fin=0.6, fout=0.4, sfx='tick'))
    L.append(Layer(thin('& baño privado', 390, 50, BEIGE, 8), wt(words, 'baño') - 0.1, e.end('o', -0.2), fin=0.6, fout=0.4, sfx='tick'))
    # ---- emotional moment: no sound effects
    L += letters('AQUÍ EMPIEZA', 380, e.t('p', 0.8), e.end('p', -0.2), 64, WHITE, cz, 10, 0.06)
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 450, 'tu historia', scr(150), BEIGE), 9, 210), e.t('p', 1.8), e.end('p', -0.2), fin=1.2, fout=0.5))
    # ---- magazine cover
    q0 = e.t('q')
    def frame_(d, _):
        d.rectangle((70, 150, W - 150, H - 330), outline=WHITE + (235,), width=3)
    L.append(Layer(canvas() if False else blk(frame_, 6, 120), q0 + 0.2, e.end('q', 0.2), fin=0.5, fout=0.4, anim='drop', sfx='shutter'))
    L.append(Layer(thin('EDICIÓN SAN MIGUEL DUEÑAS  ·  DIC 2026', 180, 26, WHITE, 6), q0 + 0.4, e.end('q', 0.2), fin=0.5, fout=0.4))
    L.append(Layer(thin('PORTAL DE', 222, 44, BEIGE, 26), q0 + 0.5, e.end('q', 0.2), fin=0.5, fout=0.4))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 40, 320, 'LAS ROSAS', czb(132), WHITE, tr=6), 12, 220), q0 + 0.6, e.end('q', 0.2), fin=0.6, fout=0.4, anim='drop', sfx='hit'))
    cover = [(0, 'Casa en venta', scr(86), BEIGE, 1000), (1, '$285,000', czb(120), WHITE, 1080),
             (2, '3 HABITACIONES CON BAÑO PRIVADO', czb(38), WHITE, 1230), (3, '188 M²  ·  TERRENO 8 × 15 M', czb(38), WHITE, 1285),
             (4, 'FINANCIAMIENTO BANCARIO', czb(38), BEIGE, 1340)]
    for k, txt, fnt, col, y in cover:
        L.append(Layer(blk(lambda d, _, txt=txt, fnt=fnt, col=col, y=y: d.text((115, y), txt, font=fnt, fill=col), 10, 220),
                       q0 + 1.0 + 0.35 * k, e.end('q', 0.2), fin=0.45, fout=0.4, anim='slide', dx=-80, amt=0, sfx='pop' if k == 1 else 'tick'))
    # ---- day to night caption (no captions from Dani here)
    s0 = e.t('s')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 330, 'de día', scr(130), WHITE), 9, 200), s0 + 0.3, s0 + 2.0, fin=0.6, fout=0.5))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 330, 'y de noche', scr(110), BEIGE), 9, 200), s0 + 2.4, e.end('s', 0.3), fin=0.8, fout=0.5, sfx='bloom'))
    # ---- captions: small, lowercase (small caps), under the person
    L += captions(words, dict(kind='chunk', font=cz, size=52, y=1390, upper=False, key_color=False, maxw=4, maxlen=26))
    L += end_card(e.t('t', 0.7), e.total + 0.1, mode='fade')
    return L

def sfx(e, fx):
    trans_sfx(e, fx, skip=('p',))

def music(e, work):
    return gen_music(e, work, [0, e.t('e'), e.t('l'), e.t('p'), e.t('s')])

if __name__ == '__main__':
    build('idea3_dia_noche', E, layers, 'warm', music, sfx, stage=sys.argv[1] if len(sys.argv) > 1 else 'all', music_gain=0.32)
