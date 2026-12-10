# Animated graphics track for the three edit ideas (IDEA env var). Rendered frame-by-frame as RGBA.
#  1 — "Precio que sube": price counter, location pin, room labels with drawn line, kinetic captions, logo draws itself.
#  2 — "Pero espera…": stacked big/small captions, teaser beats, punch-ins, comment-keyword bubble, logo fades in.
#  3 — "Tour editorial": thin captions, floating photo cards (spoilers), elegant numbers, logo assembles.
import subprocess, io, math
from PIL import Image, ImageDraw, ImageFilter
from common import *
from edl import SEGS, VOICE, SUBS, timeline, IDEA, FPS
tl, TOTAL = timeline()
z0 = tl['z'][0]
# intro beats inside Dani's single opening take
B0 = tl['a'][0] + 3.55; C0 = tl['a'][0] + 5.5; C1 = tl['a'][1]

def blk(fn, r=10, a=210):
    L = canvas(); d = ImageDraw.Draw(L); fn(d); return shadowed(L, r, a, 3)

def still(sid, at=0.5):
    """Graded still from a rendered segment (for photo cards)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'seg/{IDEA}/{sid}.mp4', '-vf',
                          f"select=eq(n\\,{int(at * FPS)})", '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')

def card(img, cx, cy, w=300, ratio=1.25, rot=0.0, border=7, crop_y=0.42):
    h = int(w * ratio)
    s = w / img.width; im = img.resize((w, int(img.height * s)), Image.LANCZOS)
    top = int((im.height - h) * crop_y); im = im.crop((0, top, w, top + h))
    c = Image.new('RGBA', (w + 2 * border, h + 2 * border), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius=30, fill=WHITE + (255,))
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=24, fill=255)
    c.paste(im, (border, border), m)
    c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    L = canvas(); L.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
    return shadowed(L, 16, 150, 8)

def label(word, script, y=330, x=96, t0=0, t1=0, sfx=True):
    """Room label: bold Cinzel word + script accent, underline that bends down (drawn left→right)."""
    L = canvas(); d = ImageDraw.Draw(L)
    fb = cin(56, 800); fs = scr(70)
    wb = dtext(d, x, y, word, fb, WHITE, tr=3, center=False)
    ws = 0
    if script:
        ws = tw(script, fs); d.text((x + wb + 14, y - 14), script, font=fs, fill=BEIGE)
    ly = y + 78; lx1 = x + wb + (ws + 14 if script else 0) + 10
    d.line((x - 6, ly, lx1, ly), fill=BEIGE, width=3)
    d.line((lx1, ly, lx1 + 34, ly + 34), fill=BEIGE, width=3)
    add(shadowed(L, 7, 200, 2), t0, t1, fin=0.25, fout=0.3, rise=0, dx=-30, wipe='l', wdur=0.55,
        sfx='whoosh' if sfx else None, sfx_gain=0.5)

def numbers_block(rows, t0, t1, y=250, weight=700, size=112, stagger=0.45, sfx=True):
    for i, (big, small) in enumerate(rows):
        yy = y + i * 205
        add(blk(lambda d, yy=yy, big=big, small=small: (dtext(d, W/2, yy, big, cin(size, weight), WHITE, tr=2),
                                                        dtext(d, W/2, yy + size + 18, small, cin(30, 700), BEIGE, tr=9))),
            t0 + i * stagger, t1, fin=0.4, fout=0.35, rise=16, pop=0.12, sfx='pop' if sfx else None, sfx_gain=0.7)

def price_counter(y=230):
    """Price counts up from US$0 and lands on US$285,000 as Dani says it."""
    c0 = tl['a'][0] + 1.45; c1 = c0 + 1.0
    n = int((c1 - c0) * FPS)
    for k in range(n):
        v = int(round(285000 * ease((k + 1) / n) / 1000.0)) * 1000
        add(blk(lambda d, v=v: dtext(d, W/2, y, f'US${v:,}', cin(128, 800), WHITE, tr=2)),
            c0 + k / FPS, c0 + (k + 1) / FPS, fin=0, fout=0, rise=0)
    SFX.append((c0, 'count', 0.7))
    add(blk(lambda d: dtext(d, W/2, y, 'US$285,000', cin(128, 800), WHITE, tr=2)), c1, C1 - 0.1,
        fin=0, fout=0.35, rise=0, pop=0.06, sfx='pop')
    q0 = C0 - 0.2
    add(blk(lambda d: dtext(d, W/2, 400, 'aprox. Q2,200,000', scr(80), BEIGE)), q0, C1 - 0.1,
        fin=0.4, fout=0.35, rise=12, sfx='whoosh', sfx_gain=0.4)

def teaser(t0, t1, line1, line2=None, sfx=True, lead=True):
    def _d(d):
        if lead: dtext(d, W/2, 515, 'pero espera…', scr(124), WHITE)
        dtext(d, W/2, 690, line1, cin(66, 800), WHITE, tr=4)
        if line2: dtext(d, W/2, 776, line2, cin(66, 800), WHITE, tr=4)
    add(blk(_d, 12, 225), t0, t1, fin=0.35, fout=0.3, rise=20, pop=0.1, sfx='whoosh' if sfx else None)

# ============================== IDEA 1 ==============================
def idea1():
    legibility(z0 + 0.6)
    add(blk(lambda d: dtext(d, W/2, 255, 'CASA EN VENTA', cin(42, 800), WHITE, tr=14)), 0.1, 1.5,
        fin=0.35, fout=0.25, rise=14, sfx='whoosh', sfx_gain=0.5)
    price_counter()
    # location pin
    def _pin(d):
        x, y = 96, 300
        d.ellipse((x, y, x + 64, y + 64), fill=VINO); d.polygon([(x + 6, y + 44), (x + 58, y + 44), (x + 32, y + 92)], fill=VINO)
        d.ellipse((x + 18, y + 18, x + 46, y + 46), fill=WHITE)
        d.text((x + 86, y - 18), 'Aquí en', font=scr(60), fill=BEIGE)
        dtext(d, x + 86, y + 44, 'SAN MIGUEL DUEÑAS', cin(50, 800), WHITE, tr=3, center=False)
    add(blk(_pin), tl['d'][0] + 0.35, tl['d'][1] - 0.05, fin=0.4, fout=0.3, rise=0, dx=-70, sfx='whoosh', sfx_gain=0.6)
    label('PORTAL DE LAS ROSAS 2', None, t0=tl['e'][0] + 0.1, t1=tl['e'][1] - 0.1)
    add(blk(lambda d: d.text((96, 418), 'ubicación privilegiada', font=scr(58), fill=BEIGE)),
        tl['e'][0] + 0.5, tl['e'][1] - 0.1, fin=0.35, fout=0.3, rise=10)
    numbers_block([('8 × 15 m', 'DE TERRENO'), ('188 m²', 'DE CONSTRUCCIÓN')], tl['f'][0] + 0.3, tl['f2'][1] - 0.15)
    for sid, w, s in [('g', 'HABITACIÓN', None), ('j', 'BAÑO', 'privado'), ('k', 'JARDÍN', None),
                      ('l', 'CORREDOR', 'tipo español'), ('n', 'SALA Y COMEDOR', None), ('o', 'COCINA', None),
                      ('p', 'LAVANDERÍA', None), ('t', 'TERRAZA', None), ('u', 'HABITACIÓN', 'principal'),
                      ('v', 'BAÑO', 'privado')]:
        label(w, s, t0=tl[sid][0] + 0.12, t1=tl[sid][1] - 0.08)
    captions(tl, VOICE, SUBS, 'kinetic')
    closing(z0 + 0.6, TOTAL, price_dur=3.2, logo_style='draw')

# ============================== IDEA 2 ==============================
def idea2():
    legibility(z0 + 0.6, bottom=(940, 1460, 1180, 0.34))
    add(blk(lambda d: (dtext(d, W/2, 250, 'CASA EN VENTA', cin(40, 800), WHITE, tr=14),
                       dtext(d, W/2, 300, 'San Miguel Dueñas', scr(104), BEIGE))), 0.1, B0 - 0.05,
        fin=0.45, fout=0.3, rise=16, sfx='whoosh', sfx_gain=0.5)
    numbers_block([('8 × 15 m', 'DE TERRENO'), ('188 m²', 'DE CONSTRUCCIÓN')], tl['f'][0] + 0.3, tl['f'][1] - 0.15)
    teaser(tl['j'][0] + 0.15, tl['j'][1] - 0.05, 'AÚN FALTA', 'LO MEJOR')
    teaser(tl['q'][0] + 0.1, tl['r'][1] - 0.1, 'SUBAMOS A', 'LA TERRAZA')
    teaser(tl['x'][0] + 0.1, tl['x'][1] - 0.05, '¿TE IMAGINAS', 'VIVIENDO AQUÍ?', sfx=False)   # emotional: no sound
    # comment keyword bubble while Dani says "contáctanos"
    def _bubble(d):
        x0, y0, w, h = 150, 690, 780, 150
        d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=40, fill=WHITE + (250,))
        d.ellipse((x0 + 22, y0 + 25, x0 + 122, y0 + 125), fill=VINO)
        iso = Image.open(os.path.join(LOGO, 't2.png')).convert('RGBA').crop((86, 88, 388, 388)).resize((70, 70), Image.LANCZOS)
        L2 = d._image; L2.alpha_composite(iso, (x0 + 37, y0 + 40))
        d.text((x0 + 148, y0 + 22), HANDLE, font=cin(24, 700), fill=(120, 90, 80))
        dtext(d, x0 + 148, y0 + 62, 'ESCRÍBENOS “CASA”', cin(46, 900), VINO, tr=1, center=False)
    t_ct = tl['y'][0] + 2.6
    add(blk(_bubble, 14, 140), t_ct, tl['y'][1] + 0.4, fin=0.4, fout=0.3, rise=30, pop=0.15, sfx='pop')
    captions(tl, VOICE, SUBS, 'stack')
    closing(z0 + 0.7, TOTAL, price_dur=3.4, logo_style='fade')

# ============================== IDEA 3 ==============================
def idea3():
    legibility(z0 + 0.6, bottom=(1220, 1670, 1452, 0.62))
    add(blk(lambda d: (dtext(d, W/2, 245, 'CASA EN VENTA', cin(30, 500), WHITE, tr=16),
                       dtext(d, W/2, 285, 'San Miguel Dueñas', scr(104), BEIGE))), 0.15, 1.5,
        fin=0.6, fout=0.35, rise=12, sfx='whoosh', sfx_gain=0.4)
    p0 = tl['a'][0] + 1.55
    add(blk(lambda d: (dtext(d, W/2, 240, 'US$285,000', cin(112, 450), WHITE, tr=3),
                       dtext(d, W/2, 380, 'APROX. Q2,200,000', cin(30, 500), BEIGE, tr=10))), p0, C0 - 0.1,
        fin=0.5, fout=0.35, rise=14, sfx='pop', sfx_gain=0.6)
    # spoiler cards while Dani says "...quetzales. Acompáñame."
    t0 = C0 + 0.05; t1 = C1 + 0.15
    for i, (sid, at, cx, rot) in enumerate([('w', 1.2, 300, -6), ('o', 0.8, 540, 2), ('f', 1.5, 780, 7)]):
        add(card(still(sid, at), cx, 500, w=250, rot=rot), t0 + i * 0.18, t1, fin=0.35, fout=0.25, rise=60,
            pop=0.2, sfx='pop', sfx_gain=0.6)
    add(blk(lambda d: dtext(d, W/2, 760, 'un adelanto', scr(70), WHITE)), t0 + 0.6, t1, fin=0.35, fout=0.25, rise=8)
    numbers_block([('8 × 15 m', 'DE TERRENO'), ('188 m²', 'DE CONSTRUCCIÓN')], tl['f'][0] + 0.3, tl['f'][1] - 0.15,
                  weight=450, size=104, stagger=0.5)
    # terrace spoiler over the bathroom shot
    g0 = tl['j'][0] + 0.1
    add(card(still('x', 1.0), 540, 520, w=380, ratio=1.0, rot=-3), g0, tl['j'][1] - 0.05, fin=0.4, fout=0.3,
        rise=50, pop=0.15, sfx='pop', sfx_gain=0.6)
    add(blk(lambda d: dtext(d, W/2, 750, 'spoiler: la terraza', scr(74), WHITE), 9, 245), g0 + 0.3, tl['j'][1] - 0.05,
        fin=0.35, fout=0.3, rise=8)
    # kitchen + laundry cards over the corridor-to-dining shot
    m0 = tl['m'][0] + 0.1
    add(card(still('o', 0.6), 380, 470, w=300, ratio=1.1, rot=-4), m0, tl['n'][0] + 0.3, fin=0.3, fout=0.25,
        rise=0, dx=-200, sfx='whoosh', sfx_gain=0.5)
    add(card(still('p', 0.8), 700, 560, w=300, ratio=1.1, rot=5), m0 + 0.2, tl['n'][0] + 0.3, fin=0.3, fout=0.25,
        rise=0, dx=200, sfx='whoosh', sfx_gain=0.5)
    for sid, txt in [('k', 'el jardín'), ('o', 'la cocina'), ('p', 'lavandería'), ('t', 'la terraza'), ('u', 'la principal')]:
        add(blk(lambda d, txt=txt: d.text((96, 300), txt, font=scr(84), fill=WHITE), 8, 200),
            tl[sid][0] + 0.2, tl[sid][1] - 0.1, fin=0.45, fout=0.3, rise=10, wipe='l', wdur=0.7, sfx='draw', sfx_gain=0.35)
    captions(tl, VOICE, SUBS, 'editorial')
    closing(z0 + 0.8, TOTAL, price_dur=3.4, logo_style='assemble')


# ============================== IDEA 4 ==============================
def idea4():
    """Combination: price counter of idea 1 + lettering, colours and teasers of idea 2; nothing over Dani at the end."""
    legibility(tl['y'][0], bottom=(940, 1460, 1180, 0.34))
    add(blk(lambda d: dtext(d, W/2, 255, 'CASA EN VENTA', cin(42, 800), WHITE, tr=14)), 0.1, 1.5,
        fin=0.35, fout=0.25, rise=14, sfx='whoosh', sfx_gain=0.5)
    price_counter()
    numbers_block([('8 × 15 m', 'DE TERRENO'), ('188 m²', 'DE CONSTRUCCIÓN')], tl['f'][0] + 0.3, tl['f'][1] - 0.15)
    teaser(tl['j'][0] + 0.15, tl['j'][1] - 0.05, 'AÚN FALTA', 'LO MEJOR')
    teaser(tl['q'][0] + 0.1, tl['r'][1] - 0.1, 'SUBAMOS A', 'LA TERRAZA')
    teaser(tl['x'][0] + 0.1, tl['x'][1] - 0.05, '¿TE IMAGINAS', 'VIVIENDO AQUÍ?', sfx=False)
    captions(tl, VOICE, SUBS, 'stack', skip_clips={'IMG_2409'})   # Dani's closing take stays clean
    closing(z0 + 0.7, TOTAL, price_dur=3.4, logo_style='fade')

# ============================== IDEA 5 (final) ==============================
def idea5(clean_end=True):
    """Final cut from the combination: no gradient bands, no "pero espera…", laundry label, logo draws itself,
    nothing over Dani's closing take."""
    import common; common.STRONG_SHADOW = True
    add(blk(lambda d: dtext(d, W/2, 255, 'CASA EN VENTA', cin(42, 800), WHITE, tr=14)), 0.1, 1.5,
        fin=0.35, fout=0.25, rise=14, sfx='whoosh', sfx_gain=0.5)
    price_counter()
    nb0, nb1 = tl['f'] if 'f' in tl else (tl['e'][1] - 4.75, tl['e'][1])   # same moment in the narration
    numbers_block([('8 × 15 m', 'DE TERRENO'), ('188 m²', 'DE CONSTRUCCIÓN')], nb0 + 0.3, nb1 - 0.15)
    teaser(tl['j'][0] + 0.15, tl['j'][1] - 0.05, 'AÚN FALTA', 'LO MEJOR', lead=False)
    def _lav(d):
        dtext(d, W/2, 600, 'ÁREA DE', cin(66, 800), WHITE, tr=4)
        dtext(d, W/2, 686, 'LAVANDERÍA', cin(66, 800), WHITE, tr=4)
        dtext(d, W/2, 770, 'con salida al jardín', scr(84), BEIGE)
    add(blk(_lav, 12, 225), tl['p'][0] + 0.2, tl['p'][1] - 0.05, fin=0.35, fout=0.3, rise=20, pop=0.1, sfx='whoosh')
    teaser(tl['q'][0] + 0.1, tl['q'][1] - 0.1, 'SUBAMOS A', 'LA TERRAZA', lead=False)
    teaser(tl['x'][0] + 0.1, tl['x'][1] - 0.05, '¿TE IMAGINAS', 'VIVIENDO AQUÍ?', sfx=False, lead=False)
    captions(tl, VOICE, SUBS, 'stack', skip_clips={'IMG_2409'} if clean_end else ())
    closing(z0 + 0.7, TOTAL, price_dur=3.4, logo_style='draw')

{1: idea1, 2: idea2, 3: idea3, 4: idea4, 5: idea5, 6: lambda: idea5(clean_end=False)}[IDEA]()

if __name__ == '__main__':
    import sys
    print(len(LAYERS), 'layers', len(SFX), 'sfx')
