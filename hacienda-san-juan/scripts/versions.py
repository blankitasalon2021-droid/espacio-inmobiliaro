# The three edit styles. Each build() returns transitions, Ken Burns, background effects and overlay layers.
import numpy as np, cv2, os, subprocess
from PIL import Image, ImageDraw
from edl import SEGS, TL, W, H, FPS, HND, CX, WORK, TOTAL, SAFE_L, SAFE_R
from gfx import *

SEG_MODEL = os.environ.get('HSJ_SEG_MODEL', os.path.join(os.path.dirname(WORK), 'selfie_multiclass.tflite'))
EMO = (TL['W'][0], TL['X'][1])          # emotional moment: terrace + volcanoes -> no SFX, no graphics

def blur_bg(sigma=22, dim=0.92):
    return lambda img, t: cv2.GaussianBlur(img, (0, 0), sigma) * dim

def still(sid, at=0.5):
    s = next(x for x in SEGS if x['id'] == sid)
    k = int((HND + s['dur'] * at) * FPS)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{WORK}/seg/{sid}.mp4', '-vf', f'select=eq(n\\,{k})', '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)

def stack(items, cx, y, gap=6):
    """items: list of PIL images (already shadowed). Returns list of (im, x, y) centred on cx."""
    out = []
    for im in items:
        x, _ = place_center(im, cx, 0)
        out.append((im, x, y)); y += im.height - 2 * getattr(im, 'off', 0) + gap
    return out, y

ROOMS = [  # seg, label, script note
 ('E', 'Sala y comedor', 'techo abovedado'),
 ('H', 'Cocina', 'con línea blanca'),
 ('J', 'Patio', 'con muro llorón'),
 ('L', 'Jardín', 'trasero'),
 ('M', 'Garaje', 'para 1 vehículo'),
 ('N', 'Lavandería', 'con estanterías'),
 ('O', 'Baño', 'de visitas'),
 ('P', 'Segundo', 'nivel'),
 ('Q', 'Habitaciones', 'con clóset'),
 ('S', 'Baño', 'completo'),
 ('T', 'Habitación', 'principal'),
 ('U', 'Clóset', 'amplio'),
 ('V', 'Baño', 'privado'),
]

# ====================================================================== V1 — elegante y lenta
def v1():
    trans = {s['id']: ('fade', 0.45) for s in SEGS[1:]}
    for sid in ('E', 'H', 'X'): trans[sid] = ('fade', 0.3)
    trans['Y'] = ('fade', 0.7); trans['Z'] = ('fade', 0.9)
    kb = {s['id']: (1.0, 1.07) for s in SEGS if not s['dani']}
    kb['Y'] = (1.0, 1.05); kb['Z'] = (1.05, 1.08)
    L = []
    # hook — stacked hierarchy
    items = [shadow(text_img('CASA NUEVA EN VENTA', cinzel(40, 700), WHITE, tr=9), 8, 200, 2),
             shadow(text_img('HACIENDA', cinzel(104, 700), WHITE, tr=4), 10, 190, 3),
             shadow(text_img('SAN JUAN', cinzel(104, 700), WHITE, tr=4), 10, 190, 3)]
    pos, y = stack(items, CX, 300, gap=-6)
    for i, (im, x, yy) in enumerate(pos):
        L.append(Layer(im, x, yy, 0.25 + 0.35 * i, 6.7, fin=0.9, fout=0.5, anim='rise', dist=30, sfx='swish'))
    sc = shadow(text_img('Antigua Guatemala', script(92), BEIGE), 8, 170, 2)
    x, _ = place_center(sc, CX, 0)
    L.append(Layer(sc, x, y - 20, 1.4, 6.7, fin=1.0, fout=0.5, anim='rise', dist=20, sfx='shimmer'))
    # 7 x 18
    big = shadow(text_img('7 × 18 m', cinzel(150, 700), WHITE, tr=2), 12, 200, 3)
    x, _ = place_center(big, CX, 0)
    L.append(Layer(big, x, 330, 6.85, 9.9, fin=0.6, fout=0.4, anim='rise', dist=26, sfx='bloom'))
    sc = shadow(text_img('de terreno', script(90), BEIGE), 8, 170, 2)
    x, _ = place_center(sc, CX, 0)
    L.append(Layer(sc, x, 520, 7.25, 9.9, fin=0.7, fout=0.4, anim='rise', dist=16, sfx='shimmer'))
    # location
    l1 = shadow(text_img('HACIENDA SAN JUAN', cinzel(56, 600), WHITE, tr=6), 8, 190, 2)
    l2 = shadow(text_img('a minutos de La Antigua', script(76), BEIGE), 8, 170, 2)
    pos, _ = stack([l1, l2], CX, 320, gap=-4)
    for i, (im, x, yy) in enumerate(pos):
        L.append(Layer(im, x, yy, TL['C'][0] + 0.3 + 0.4 * i, TL['C'][1] - 0.1, fin=0.8, fout=0.4, sfx='swish'))
    # room names — thin & minimal
    for sid, lab, note in ROOMS:
        t0, t1 = TL[sid]
        im = Image.new('RGBA', (900, 120)); d = ImageDraw.Draw(im)
        f = cinzel(46, 500); txt = lab.upper()
        tw_ = text_w(txt, f, 8)
        tim = text_img(txt, f, WHITE, tr=8); im.alpha_composite(tim, (int(450 - tim.width / 2), 0))
        d.line((450 - 50, 82, 450 + 50, 82), fill=BEIGE, width=3)
        im = shadow(im.crop(im.getbbox()), 8, 190, 2)
        x, _ = place_center(im, CX, 0)
        L.append(Layer(im, x, 320, t0 + 0.25, t1 - 0.05, fin=0.6, fout=0.35, anim='rise', dist=14, sfx='swish'))
    # price
    t0, t1 = TL['Y']
    rows = [(text_img('PRECIO', cinzel(36, 500), BEIGE, tr=12), 0.2),
            (text_img('USD 355,000', cinzel(112, 700), WHITE, tr=2), 0.45),
            (text_img('211 m² de construcción', cinzel(42, 500), WHITE, tr=3), 1.1),
            (text_img('terreno 7 × 18 m', cinzel(42, 500), WHITE, tr=3), 1.35),
            (text_img('3 habitaciones · 2.5 baños', cinzel(42, 500), WHITE, tr=3), 1.6)]
    y = 330
    for im, dt in rows:
        sh = shadow(im, 10, 200, 3); x, _ = place_center(sh, CX, 0)
        L.append(Layer(sh, x, y, t0 + dt, t1 - 0.05, fin=0.7, fout=0.4, anim='rise', dist=18,
                       sfx='bloom' if 'USD' in str(dt) or dt == 0.45 else 'swish'))
        y += im.height + (24 if dt == 0.45 else 4)
        if dt == 0.45:
            ln = Image.new('RGBA', (140, 4), BEIGE + (255,))
            L.append(Layer(ln, int(CX - 70), y - 10, t0 + 0.9, t1 - 0.05, fin=0.6, fout=0.4, anim='fade'))
            y += 14
    L += caption_layers('elegant')
    L += endcard_layers(TL['Z'][0], TOTAL + 1, 'fade')
    return dict(trans=trans, kb=kb, layers=L, bgfx={'Z': blur_bg(20, 0.95)})

# ====================================================================== V2 — dinámica con checklist
def chip(label, h=86):
    f = cinzel(40, 700); txt = label.upper()
    tw_ = text_w(txt, f, 3)
    w = int(tw_ + h + 50)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=VINO + (232,))
    ic = icon_check(h - 20); im.alpha_composite(ic, (10, 10))
    t = text_img(txt, f, WHITE, tr=3, pad=0)
    im.alpha_composite(t, (h + 12, (h - t.height) // 2 + 2))
    return shadow(im, 10, 130, 4)

def v2():
    trans = {}
    d = 1
    whipdir = {}
    for s in SEGS[1:]:
        trans[s['id']] = ('whip', 0.32); whipdir[s['id']] = d; d = -d
    for sid in ('C', 'F', 'P', 'T'): trans[sid] = ('zoom', 0.4)
    trans['E'] = ('cut', 0); trans['X'] = ('fade', 0.3); trans['W'] = ('fade', 0.4)
    trans['Y'] = ('flash', 0.4); trans['Z'] = ('fade', 0.5)
    kb = {s['id']: (1.0, 1.10) for s in SEGS if not s['dani']}
    kb['Y'] = (1.0, 1.06); kb['Z'] = (1.06, 1.1)
    L = []
    # hook: CASA NUEVA letters one by one + script "en venta"
    f = cinzel(118, 800); x = CX - text_w('CASA NUEVA', f, 6) / 2
    for i, c in enumerate('CASA NUEVA'):
        if c != ' ':
            im = shadow(text_img(c, f, WHITE, pad=4), 10, 200, 3)
            L.append(Layer(im, int(x) - 4, 300, 0.15 + 0.07 * i, 6.75, fin=0.25, fout=0.3, anim='pop', sfx='tick' if i % 3 == 0 else None))
        x += f.getlength(c) + 6
    sc = shadow(text_img('en venta', script(120), BEIGE), 8, 200, 2)
    x, _ = place_center(sc, CX + 120, 0)
    L.append(Layer(sc, x, 405, 1.0, 6.75, fin=0.5, fout=0.3, anim='rise', dist=20, sfx='swish', rot=-4))
    # 7 m x 18 m tiles
    for i, (txt, dx) in enumerate((('7 m', -240), ('×', 0), ('18 m', 240))):
        if txt == '×':
            im = shadow(text_img('×', cinzel(90, 700), BEIGE), 8, 200, 2)
        else:
            tw_ = text_w(txt, cinzel(84, 800)); w = int(tw_ + 70); h = 130
            im = Image.new('RGBA', (w, h)); dd = ImageDraw.Draw(im)
            dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=VINO + (235,))
            t = text_img(txt, cinzel(84, 800), WHITE, pad=0); im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 4))
            im = shadow(im, 12, 140, 5)
        x, _ = place_center(im, CX + dx, 0)
        L.append(Layer(im, x, 330 if txt != '×' else 345, 6.85 + 0.25 * i, 9.9, fin=0.35, fout=0.3, anim='pop', sfx='pop'))
    lab = shadow(text_img('DE TERRENO', cinzel(44, 700), WHITE, tr=10), 8, 200, 2)
    x, _ = place_center(lab, CX, 0)
    L.append(Layer(lab, x, 485, 7.7, 9.9, fin=0.4, fout=0.3, anim='rise', sfx='swish'))
    # location pin
    t0, t1 = TL['C']
    pin = shadow(icon_pin(120), 10, 140, 5)
    x, _ = place_center(pin, CX, 0)
    L.append(Layer(pin, x, 290, t0 + 0.2, t1 - 0.05, fin=0.45, fout=0.3, anim='slide_d', dist=140, sfx='drop'))
    a = shadow(text_img('HACIENDA SAN JUAN', cinzel(62, 800), WHITE, tr=4), 9, 210, 3)
    b = shadow(text_img('a minutos de La Antigua', script(84), BEIGE), 8, 200, 2)
    x, _ = place_center(a, CX, 0); L.append(Layer(a, x, 470, t0 + 0.55, t1 - 0.05, fin=0.4, fout=0.3, anim='pop', sfx='pop'))
    x, _ = place_center(b, CX, 0); L.append(Layer(b, x, 545, t0 + 0.9, t1 - 0.05, fin=0.5, fout=0.3, anim='rise', sfx='swish'))
    # colonial + moderno over D
    t0, t1 = TL['D']
    a = shadow(text_img('COLONIAL', cinzel(84, 800), WHITE, tr=4), 9, 210, 3)
    b = shadow(text_img('+ moderno', script(96), BEIGE), 8, 200, 2)
    x, _ = place_center(a, CX, 0); L.append(Layer(a, x, 300, 17.6, t1 - 0.1, fin=0.35, fout=0.3, anim='pop', sfx='pop'))
    x, _ = place_center(b, CX + 60, 0); L.append(Layer(b, x, 385, 18.0, t1 - 0.1, fin=0.4, fout=0.3, anim='rise', sfx='swish', rot=-4))
    # checklist chips per room
    for sid, lab, note in ROOMS:
        t0, t1 = TL[sid]
        label = {'Sala y comedor': 'Sala y comedor', 'Cocina': 'Cocina equipada', 'Patio': 'Muro llorón',
                 'Jardín': 'Jardín trasero', 'Segundo': 'Segundo nivel', 'Habitaciones': '2 habitaciones',
                 'Baño': 'Baño ' + note, 'Habitación': 'Hab. principal', 'Clóset': 'Clóset', 'Garaje': 'Garaje',
                 'Lavandería': 'Lavandería'}[lab]
        im = chip(label); x, _ = place_center(im, CX, 0)
        L.append(Layer(im, x, 300, t0 + 0.12, t1 - 0.02, fin=0.3, fout=0.2, anim='pop', sfx='tick'))
    L.append(Layer(chip('Techo abovedado'), place_center(chip('Techo abovedado'), CX, 0)[0], 300, TL['F'][0] + 0.12,
                   TL['G'][1] - 0.02, fin=0.3, fout=0.2, anim='pop', sfx='tick'))
    # price + "incluye" checklist
    t0, t1 = TL['Y']
    hd = shadow(text_img('INCLUYE', cinzel(40, 700), BEIGE, tr=12), 8, 200, 2)
    x, _ = place_center(hd, CX, 0); L.append(Layer(hd, x, 300, t0 + 0.2, t1 - 0.05, fin=0.3, fout=0.3, anim='rise', sfx='swish'))
    y = 370
    for i, it in enumerate(('Cisterna y bomba', 'Calentador eléctrico', '211 m² · 3 hab · 2.5 baños')):
        row = Image.new('RGBA', (820, 76)); ic = icon_check(62); row.alpha_composite(ic, (0, 7))
        t = text_img(it.upper(), cinzel(40, 700), WHITE, tr=2, pad=0); row.alpha_composite(t, (82, (76 - t.height) // 2 + 3))
        row = shadow(row.crop(row.getbbox()), 8, 200, 3)
        x = int(CX - (row.width - 2 * row.off) / 2)
        L.append(Layer(row, x, y, t0 + 0.45 + 0.3 * i, t1 - 0.05, fin=0.3, fout=0.3, anim='slide_l', dist=60, sfx='tick'))
        y += 92
    pr = shadow(text_img('USD 355,000', cinzel(120, 800), WHITE, tr=2), 12, 220, 4)
    x, _ = place_center(pr, CX, 0)
    L.append(Layer(pr, x, y + 30, t0 + 1.5, t1 - 0.05, fin=0.4, fout=0.3, anim='pop', sfx='hit'))
    L += caption_layers('pop')
    L += endcard_layers(TL['Z'][0], TOTAL + 1, 'build')
    return dict(trans=trans, kb=kb, layers=L, whipdir=whipdir, bgfx={'Z': blur_bg(20, 0.95)})

# ====================================================================== V3 — historia con Dani
def v3():
    T = {}
    seq = {'B': 'cut', 'C': 'zoom', 'D': 'whip', 'E': 'fade', 'F': 'zoom', 'G': 'fade', 'H': 'whip', 'I': 'fade',
           'J': 'whip', 'K': 'fade', 'L': 'fade', 'M': 'whip', 'N': 'whip', 'O': 'whip', 'P': 'zoom', 'Q': 'fade',
           'R': 'fade', 'S': 'cut', 'T': 'whip', 'U': 'fade', 'V': 'fade', 'W': 'fade', 'X': 'fade', 'Y': 'flash', 'Z': 'fade'}
    dur = {'fade': 0.4, 'whip': 0.32, 'zoom': 0.4, 'flash': 0.4, 'cut': 0}
    for k, v in seq.items(): T[k] = (v, dur[v])
    T['W'] = ('fade', 0.6); T['Z'] = ('fade', 0.8)
    kb = {s['id']: (1.0, 1.08) for s in SEGS if not s['dani']}
    kb['Y'] = (1.0, 1.05); kb['Z'] = (1.05, 1.08)
    L = []
    # text behind Dani
    big = text_img('7×18', cinzel(260, 800), WHITE, tr=4)
    big = shadow(big, 14, 120, 4)
    x, _ = place_center(big, W / 2 + 40, 0)
    L.append(Layer(big, x, 780, 0.2, TL['A'][1] - 0.05, fin=0.8, fout=0.3, anim='rise', dist=40, sfx='bloom', behind=True))
    sm = shadow(text_img('TERRENO DE', cinzel(48, 700), BEIGE, tr=12), 8, 200, 2)
    x, _ = place_center(sm, W / 2 + 40, 0)
    L.append(Layer(sm, x, 720, 0.5, TL['A'][1] - 0.05, fin=0.6, fout=0.3, anim='rise', sfx='swish', behind=True))
    sc = shadow(text_img('metros', script(100), BEIGE), 8, 200, 2)
    x, _ = place_center(sc, W / 2 + 160, 0)
    L.append(Layer(sc, x, 1050, 1.0, TL['A'][1] - 0.05, fin=0.6, fout=0.3, anim='rise', sfx='shimmer', rot=-5))
    # location: bold caps + script
    t0, t1 = TL['C']
    a = shadow(text_img('HACIENDA', cinzel(96, 800), WHITE, tr=4), 10, 210, 3)
    b = shadow(text_img('San Juan', script(120), BEIGE), 8, 200, 2)
    x, _ = place_center(a, CX, 0); L.append(Layer(a, x, 310, t0 + 0.3, t1 - 0.05, fin=0.5, fout=0.3, anim='rise', sfx='swish'))
    x, _ = place_center(b, CX + 80, 0); L.append(Layer(b, x, 390, t0 + 0.7, t1 - 0.05, fin=0.6, fout=0.3, anim='rise', sfx='shimmer', rot=-4))
    # caps + script labels on montage / key rooms
    for sid in ('E', 'H', 'J', 'L', 'M', 'N', 'O', 'P', 'T', 'U', 'V'):
        lab, note = next((l, n) for s, l, n in ROOMS if s == sid)
        t0, t1 = TL[sid]
        a = shadow(text_img(lab.upper(), cinzel(76, 800), WHITE, tr=3), 9, 210, 3)
        b = shadow(text_img(note, script(84), BEIGE), 8, 200, 2)
        x, _ = place_center(a, CX, 0); L.append(Layer(a, x, 300, t0 + 0.15, t1 - 0.05, fin=0.4, fout=0.25, anim='rise', sfx='swish'))
        x, _ = place_center(b, CX + 70, 0); L.append(Layer(b, x, 370, t0 + 0.4, t1 - 0.05, fin=0.45, fout=0.25, anim='rise', rot=-4))
    # floating rounded photo cards over blurred background (Q..S)
    c0, c1 = TL['R'][0], TL['S'][1]
    cards = [(still('Q', 0.6), 90, 300, -6, 0.0), (still('R', 0.5), 500, 390, 5, 0.45), (still('S', 0.4), 290, 720, -2, 1.3)]
    for img, x, y, rot, dt in cards:
        cd = shadow(rounded_photo(img, 340, 540, 34, 7), 16, 150, 8)
        L.append(Layer(cd, x, y, c0 + 0.05 + dt, c1 - 0.02, fin=0.55, fout=0.3, anim='rise', dist=380, rot=rot, sfx='swoosh'))
    # price: keyword changes colour
    t0, t1 = TL['Y']
    usd = shadow(text_img('USD', cinzel(52, 700), WHITE, tr=10), 8, 200, 2)
    x, _ = place_center(usd, CX, 0); L.append(Layer(usd, x, 320, t0 + 0.3, t1 - 0.05, fin=0.5, fout=0.3, anim='rise', sfx='swish'))
    pw = shadow(text_img('355,000', cinzel(150, 800), WHITE, tr=3), 12, 220, 4)
    pb = shadow(text_img('355,000', cinzel(150, 800), BEIGE, tr=3), 12, 220, 4)
    x, _ = place_center(pw, CX, 0)
    L.append(Layer(pw, x, 385, t0 + 0.5, t1 - 0.05, fin=0.5, fout=0.3, anim='pop', sfx='hit'))
    L.append(Layer(pb, x, 385, t0 + 1.4, t1 - 0.05, fin=0.5, fout=0.3, anim='fade', sfx='shimmer'))
    sc = shadow(text_img('tu casa en La Antigua', script(84), BEIGE), 8, 200, 2)
    x, _ = place_center(sc, CX, 0); L.append(Layer(sc, x, 580, t0 + 1.7, t1 - 0.05, fin=0.6, fout=0.3, anim='rise', sfx='swish'))
    sp = shadow(text_img('211 m² · 3 hab · 2.5 baños', cinzel(42, 600), WHITE, tr=3), 8, 200, 2)
    x, _ = place_center(sp, CX, 0); L.append(Layer(sp, x, 700, t0 + 2.0, t1 - 0.05, fin=0.6, fout=0.3, anim='rise', sfx='swish'))
    L += caption_layers('karaoke', y_base=1430)
    L += endcard_layers(TL['Z'][0], TOTAL + 1, 'draw')
    bg = {'Z': blur_bg(20, 0.95), 'R': blur_bg(26, 0.8), 'S': blur_bg(26, 0.8)}
    return dict(trans=T, kb=kb, layers=L, bgfx=bg, mask_segs={'A'}, whipdir={'D': 1, 'H': -1, 'J': 1, 'M': -1, 'N': 1, 'O': -1, 'T': 1})

def build(v):
    cfg = {'v1': v1, 'v2': v2, 'v3': v3}[v]()
    # no graphics SFX in the emotional moment
    for ly in cfg['layers']:
        if getattr(ly, 'sfx', None) and EMO[0] - 0.2 <= ly.t0 < EMO[1]: ly.sfx = None
    return cfg
