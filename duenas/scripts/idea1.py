# IDEA 1 — "Estilo colonial en San Miguel Dueñas": elegante y pausada. Logo: se dibuja.
import sys
from engine import *

VOICE = [('2389', 2.05, 9.25, 'b', 0.30),
         ('2393', 1.40, 11.0, 'c', 0.60),
         ('2396', 2.20, 8.60, 'f', 0.30),
         ('2398', 1.50, 8.50, 'j', 0.25),
         ('2406', 2.80, 9.95, 'q', 0.30),
         ('2409', 5.75, 10.95, 'w', 0.35)]

SEGS = [
    dict(id='a', src='2367', ss=2.2, dur=3.4, speed=0.6, zoom=(1.0, 1.08)),
    dict(id='b', sync=0, dur=7.6, tr=('fade', 0.5)),
    dict(id='c', src='2364', ss=0.2, dur=2.6, tr=('zoom', 0.35), zoom=(1.0, 1.07)),
    dict(id='d', src='2365', ss=5.5, dur=2.8, tr=('fade', 0.4)),
    dict(id='e', sync=1, dur=5.5),
    dict(id='f', src='2371', ss=0.5, dur=2.4, tr=('zoom', 0.35)),
    dict(id='g', src='2370', ss=0.3, dur=2.2, tr=('fade', 0.3), zoom=(1.07, 1.0)),
    dict(id='h', sync=2, dur=2.7),
    dict(id='i', src='2368', ss=4.3, dur=2.3, tr=('fade', 0.3)),
    dict(id='j', sync=3, dur=3.4, tr=('whipL', 0.3)),
    dict(id='k', src='2367', ss=6.0, dur=1.8),
    dict(id='l', src='2371', ss=8.3, dur=2.0),
    dict(id='m', src='2376', ss=0.3, dur=2.2, tr=('fade', 0.3)),
    dict(id='n', src='2377', ss=0.0, dur=1.8, tr=('whipL', 0.3)),
    dict(id='o', src='2402', ss=0.2, dur=1.5, tr=('zoom', 0.3)),
    dict(id='p', src='2380', ss=6.3, dur=2.6, speed=0.8),
    dict(id='q', sync=4, dur=3.3, tr=('fade', 0.3), zoom=(1.0, 1.1), zx=0.6, zy=0.5),
    dict(id='r', src='2387', ss=0.5, dur=2.0),
    dict(id='s', src='2382', ss=13.8, dur=2.6, tr=('fade', 0.3)),
    dict(id='t', src='2386', ss=5.5, dur=4.4, speed=0.7, tr=('fade', 0.6)),
    dict(id='u', src='2385', ss=0.3, dur=4.8, tr=('fade', 0.4)),
    dict(id='v', py=plate('2364', 3.0, blur=14, z=(1.06, 1.0), grad=lambda im: vino_grad(im, 0.72)), dur=4.2, tr=('flash', 0.4)),
    dict(id='w', sync=5, dur=5.6, tr=('fade', 0.4), zoom=(1.0, 1.25), zx=0.45, zy=0.45),
    dict(id='x', py=plate('2409', 11.6, blur=16, z=(1.0, 1.05)), dur=7.4, tr=('fade', 0.6)),
]
E = Edit(SEGS, VOICE)

def layers(e):
    L = [scrim_layer(0, e.t('x', 0.3))]
    words = e.word_times(words_db(), FIXES)
    # ---- title (stacked, script over bold caps)
    a0 = 0.35
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2, 330, 'Esta casa', scr(120), BEIGE)), a0, e.t('b', 0.6), fin=0.6, fout=0.5, sfx='swish'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2, 470, 'COLONIAL', czb(150), WHITE, tr=6), 10, 200), a0 + 0.55, e.t('b', 0.6), fin=0.7, fout=0.5, anim='zoomfade', sfx='hit'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2, 680, 'SAN MIGUEL DUEÑAS', czb(48), WHITE, tr=10)), a0 + 1.2, e.t('b', 0.6), fin=0.6, fout=0.5, sfx='tick'))
    # ---- price mention
    t285 = wt(words, '285'); tq = wt(words, 'millones')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2, 300, 'US$285,000', czb(104), WHITE, tr=3), 10, 200), t285, e.end('b', -0.2), fin=0.5, fout=0.4, anim='zoomfade', sfx='pop'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2, 440, '≈ Q2,200,000', czb(54), BEIGE, tr=4)), tq, e.end('b', -0.2), fin=0.5, fout=0.4, sfx='tick'))
    # ---- location pin
    ts = wt(words, 'San')
    def loc(d, _):
        pin_icon(d, W / 2 - 30, 360, 34, VINO, WHITE)
        dtext(d, W / 2 - 30, 430, 'SAN MIGUEL DUEÑAS', czb(64), WHITE, tr=4)
        dtext(d, W / 2 - 30, 520, 'Residencial Portal de Las Rosas 2', czb(42), BEIGE)
    L.append(Layer(blk(loc, 10, 210), ts - 0.1, e.end('d', -0.1), fin=0.6, fout=0.4, anim='pop', sfx='pop'))
    # ---- sizes (thin, minimal)
    t8 = wt(words, '8'); t188 = wt(words, '188')
    def sz(big, small, y):
        return blk(lambda d, _: (dtext(d, W / 2 - 30, y, big, cz(92), WHITE, tr=4), dtext(d, W / 2 - 30, y + 112, small, czb(38), BEIGE, tr=12)), 10, 220)
    L.append(Layer(sz('8 × 15 m', 'TERRENO', 290), t8, e.end('e'), fin=0.5, fout=0.3, sfx='tick'))
    L.append(Layer(sz('188 m²', 'DE CONSTRUCCIÓN', 520), t188, e.end('e'), fin=0.5, fout=0.3, sfx='tick'))
    # ---- 3 habitaciones + script
    t3 = wt(words, 'tres')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 300, '3 HABITACIONES', czb(84), WHITE, tr=4), 10, 210), t3, e.end('g'), fin=0.5, fout=0.3, anim='zoomfade', sfx='pop'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 300, 'cada una con', scr(100), BEIGE), 8, 200), e.t('i', 0.1), e.end('i', -0.1), fin=0.5, fout=0.3, sfx='swish'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 410, 'BAÑO PRIVADO', czb(84), WHITE, tr=4), 10, 210), e.t('i', 0.45), e.end('i', -0.1), fin=0.5, fout=0.3, anim='zoomfade', sfx='pop'))
    # ---- emotional terrace: no SFX
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 330, 'Un lugar', scr(130), BEIGE), 9, 190), e.t('t', 0.7), e.end('t', -0.2), fin=1.0, fout=0.5))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 500, 'PARA QUEDARSE', cz(58), WHITE, tr=12), 9, 200), e.t('t', 1.3), e.end('t', -0.2), fin=1.0, fout=0.5))
    # ---- checklist
    items = ['3 habitaciones con baño', 'Sala, comedor y cocina', 'Jardín y lavandería', 'Parqueo', 'Terraza con vista']
    for k, it in enumerate(items):
        y = 330 + k * 118
        def ck(d, _, it=it, y=y):
            check_icon(d, 150, y + 30, 30)
            d.text((205, y + 2), it.upper(), font=czb(48), fill=WHITE)
        L.append(Layer(blk(ck, 8, 220), e.t('u', 0.35 + 0.6 * k), e.end('u', -0.1), fin=0.4, fout=0.3, anim='slide', dx=-120, amt=0, sfx='tick'))
    # ---- price scene
    v0 = e.t('v')
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 470, 'PRECIO', cz(44), BEIGE, tr=18)), v0 + 0.35, e.end('v', 0.2), fin=0.5, fout=0.4))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 540, '$285,000', czb(156), WHITE, tr=4), 12, 220), v0 + 0.55, e.end('v', 0.2), fin=0.6, fout=0.4, anim='zoomfade', sfx='hit'))
    L.append(Layer(blk(lambda d, _: dtext(d, W / 2 - 30, 740, '≈ Q2,200,000', cz(52), BEIGE, tr=4)), v0 + 1.1, e.end('v', 0.2), fin=0.5, fout=0.4, sfx='tick'))
    def fin_(d, _):
        d.line((W / 2 - 110, 850, W / 2 + 50, 850), fill=BEIGE, width=3)
        dtext(d, W / 2 - 30, 900, 'APLICA', cz(40), WHITE, tr=14)
        dtext(d, W / 2 - 30, 960, 'FINANCIAMIENTO BANCARIO', czb(54), WHITE, tr=4)
    L.append(Layer(blk(fin_, 10, 220), v0 + 1.7, e.end('v', 0.2), fin=0.6, fout=0.4, anim='rise', sfx='pop'))
    # ---- captions
    L += captions(words, dict(kind='chunk', font=czb, size=54, y=1325, upper=True, key_color=True, maxw=3, maxlen=20))
    # ---- end card (logo se dibuja)
    L += end_card(e.t('x', 0.6), e.total + 0.1, mode='draw')
    return L

def sfx(e, fx):
    trans_sfx(e, fx, skip=('t', 'u'))

def music(e, work):
    return gen_music(e, work, [0, e.t('c'), e.t('j'), e.t('t'), e.t('v')])

if __name__ == '__main__':
    build('idea1_colonial', E, layers, 'warm', music, sfx, stage=sys.argv[1] if len(sys.argv) > 1 else 'all')
