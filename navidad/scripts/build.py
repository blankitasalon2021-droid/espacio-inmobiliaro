# Anuncio navideño 9:16 (~15 s) a partir de IMG_2974.mov: clip con gráficos + cierre de marca.
# Uso: python3 scripts/build.py <video.mov> <salida.mp4>
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BV = os.path.join(os.path.dirname(__file__), '..', '..', 'bellavista')
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
CLIP = 9.0; CLOSE = 5.6; TOTAL = CLIP + CLOSE
BEIGE = (231, 211, 175); VINO = (102, 30, 26); WHITE = (255, 255, 255)
FT = ['lnum', 'kern']; SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n, s, w):
    f = ImageFont.truetype(f'{BV}/fonts/{n}', s); f.set_variation_by_axes([w]); return f
corm = lambda s, w=600: font('Cormorant.ttf', s, w)
cormi = lambda s, w=600: font('CormorantItalic.ttf', s, w)
mont = lambda s, w=600: font('Montserrat.ttf', s, w)
def tw(t, f, tr=0):
    return f.getlength(t, features=FT) if not tr else sum(f.getlength(c, features=FT) for c in t) + tr * (len(t) - 1)
def dtext(d, x, y, t, f, fill, tr=0, center=True):
    w = tw(t, f, tr); x = x - w / 2 if center else x
    for c in ([t] if not tr else t):
        d.text((x, y), c, font=f, fill=fill, features=FT); x += f.getlength(c, features=FT) + tr
def shadowed(L, r=8, alpha=200, dy=3):
    a = L.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(r))
    sh = Image.new('RGBA', L.size, (20, 10, 6, 255)); sh.putalpha(a)
    out = Image.new('RGBA', L.size); out.alpha_composite(sh, (0, dy)); out.alpha_composite(L); return out
canvas = lambda: Image.new('RGBA', (W, H))
def blk(fn, r=9, a=210):
    L = canvas(); d = ImageDraw.Draw(L); fn(d); return shadowed(L, r, a)

class Layer:
    def __init__(s, img, t0, t1, fin=0.45, fout=0.3, rise=18, pop=False):
        bb = img.getbbox(); s.x, s.y = bb[0], bb[1]
        a = np.asarray(img.crop(bb)).astype(np.float32) / 255
        s.rgb, s.a = a[..., :3], a[..., 3:4]; s.t0, s.t1, s.fin, s.fout, s.rise = t0, t1, fin, fout, rise
    def at(s, t):
        if t < s.t0 or t >= s.t1: return 0, 0
        k = min(1, (t - s.t0) / s.fin if s.fin else 1, (s.t1 - t) / s.fout if s.fout else 1)
        e = 1 - (1 - min(1, (t - s.t0) / (s.fin * 1.3))) ** 3
        return k * k * (3 - 2 * k), int(round(s.rise * (1 - e)))
L = []
# ---- Gancho y mensaje sobre el clip ----
def pill(d, y, txt, f, tr=6, pad=44, h=92):
    w = tw(txt, f, tr) + 2 * pad; x0 = W / 2 - w / 2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h / 2, fill=VINO + (238,), outline=BEIGE + (210,), width=2)
    dtext(d, W / 2, y + (h - f.size) / 2 - 4, txt, f, WHITE, tr)
L.append(Layer(blk(lambda d: (pill(d, 150, 'POV', mont(46, 800), tr=12),
                              dtext(d, W/2, 262, 'Ya compraste', cormi(96, 700), WHITE),
                              dtext(d, W/2, 385, 'TODOS LOS REGALOS…', mont(50, 800), WHITE, tr=6))), 0.15, 3.6, fin=0.35))
L.append(Layer(blk(lambda d: (dtext(d, W/2, 150, '…y este año', cormi(96, 700), WHITE),
                              dtext(d, W/2, 268, 'TAMBIÉN', mont(50, 800), BEIGE, tr=10),
                              pill(d, 345, 'TU CASA PROPIA', mont(56, 800), tr=6, h=110))), 3.75, 6.6, fin=0.35))
L.append(Layer(blk(lambda d: (dtext(d, W/2, 150, 'El mejor regalo', cormi(100, 700), WHITE),
                              dtext(d, W/2, 272, 'ES UN HOGAR', mont(60, 800), WHITE, tr=10),
                              d.line((W/2 - 60, 368, W/2 + 60, 368), fill=BEIGE, width=4),
                              dtext(d, W/2, 385, 'que es tuyo', cormi(64, 600), BEIGE))), 6.75, CLIP + 0.25, fin=0.4, fout=0.35))
# ---- Cierre de marca ----
B0 = CLIP + 0.15
L.append(Layer(blk(lambda d: (dtext(d, W/2, 300, '¿ESTRENAS CASA', corm(66, 700), WHITE, tr=3),
                              dtext(d, W/2, 372, 'en 2027?', cormi(76, 700), BEIGE))), B0, TOTAL + 1, fin=0.6, fout=0.01, rise=14))
logo = Image.open(f'{BV}/logo/t3.png').convert('RGBA').crop((51, 48, 450, 418))
lw = 430; lh = round(logo.height * lw / logo.width); logo = logo.resize((lw, lh), Image.LANCZOS)
LG = canvas(); LG.alpha_composite(logo, ((W - lw) // 2, 500))
L.append(Layer(shadowed(LG, 10, 140, 4), B0 + 0.3, TOTAL + 1, fin=0.8, fout=0.01, rise=0))
def phone(d, y, num):
    f = mont(40, 700); w = tw(num, f, 1) + 130; h = 82; x0 = W/2 - w/2
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=h/2, fill=VINO + (240,))
    cx, cy = x0 + 46, y + h/2; d.ellipse((cx-25, cy-25, cx+25, cy+25), fill=WHITE)
    sf = ImageFont.truetype(SYM, 30); bb = d.textbbox((0, 0), '✆', font=sf)
    d.text((cx - (bb[0]+bb[2])/2, cy - (bb[1]+bb[3])/2), '✆', font=sf, fill=VINO)
    dtext(d, x0 + 92, y + 16, num, f, WHITE, tr=1, center=False)
def contact(d):
    y = 500 + lh + 50
    phone(d, y, '+502 5565-4621'); phone(d, y + 102, '+502 5952-8514'); y += 230
    dtext(d, W/2, y, 'AGENDA TU VISITA', mont(38, 800), WHITE, tr=8); y += 96
    handle = '@espacio.inmobiliariogt'; fh = mont(32, 600)
    x = W/2 - (3*40 + 2*12 + 20 + tw(handle, fh))/2
    for k in 'fit':
        cx, cy = x + 20, y + 22
        if k == 'f':
            d.ellipse((cx-19, cy-19, cx+19, cy+19), fill=WHITE); d.text((cx-7, cy-21), 'f', font=mont(30, 800), fill=VINO)
        elif k == 'i':
            d.rounded_rectangle((cx-18, cy-18, cx+18, cy+18), radius=10, outline=WHITE, width=4)
            d.ellipse((cx-8, cy-8, cx+8, cy+8), outline=WHITE, width=4); d.ellipse((cx+8, cy-13, cx+13, cy-8), fill=WHITE)
        else:
            sf = ImageFont.truetype(SYM, 40); bb = d.textbbox((0, 0), '♪', font=sf)
            d.text((cx-(bb[0]+bb[2])/2, cy-(bb[1]+bb[3])/2), '♪', font=sf, fill=WHITE)
        x += 52
    d.text((x + 8, y + 2), handle, font=fh, fill=WHITE)
L.append(Layer(blk(contact), B0 + 0.65, TOTAL + 1, fin=0.7, fout=0.01, rise=12))

def frame(t):
    out = np.zeros((H, W, 4), np.float32)
    for ly in L:
        k, dy = ly.at(t)
        if k <= 0: continue
        y0 = ly.y + dy; h, w = ly.a.shape[:2]; y1 = min(H, y0 + h)
        reg = out[y0:y1, ly.x:ly.x + w]; a = ly.a[:y1 - y0] * k; ra = reg[..., 3:4]; na = a + ra * (1 - a)
        reg[..., :3] = (ly.rgb[:y1 - y0] * a + reg[..., :3] * ra * (1 - a)) / np.maximum(na, 1e-6); reg[..., 3:4] = na
    return (out * 255 + .5).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 3:   # vista previa de cuadros: build.py src out t1 t2 ...
        for t in map(float, sys.argv[3:]): Image.fromarray(frame(t), 'RGBA').save(f'{OUT}_{t}.png')
        sys.exit()
    NF = round(TOTAL * FPS)
    grade = ("fps=30,scale=1080:1920:flags=lanczos,hqdn3d=1.5:1.5:3:3,"
             "eq=contrast=1.08:saturation=1.22:gamma=1.04,colorbalance=rh=0.04:bh=-0.03:rm=0.02,"
             "curves=master='0/0.02 0.5/0.52 1/0.98',unsharp=5:5:0.6:5:5:0")
    MUS = f'{BV}/audio/musica_original.wav'
    fc = (f"[0:v]{grade},split[a][b];"
          f"[b]trim=start=8.6,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={CLOSE},trim=duration={CLOSE+0.4},"
          f"gblur=sigma=28,eq=brightness=-0.2:saturation=0.85,setpts=PTS-STARTPTS[c];"
          f"[a]trim=duration={CLIP},setpts=PTS-STARTPTS[a2];"
          f"[a2][c]xfade=transition=fade:duration=0.4:offset={CLIP-0.4}[v];"
          f"[2:v]setpts=PTS-STARTPTS[o];[v][o]overlay=0:0:format=auto,fade=t=out:st={TOTAL-0.35}:d=0.35,format=yuv420p[vout];"
          f"[1:a]atrim=start=0,asetpts=PTS-STARTPTS,atrim=duration={TOTAL},afade=t=in:d=0.3,afade=t=out:st={TOTAL-1.6}:d=1.6,"
          f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-i', MUS,
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
           '-filter_complex', fc, '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-r', str(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-frames:v', str(NF), OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(NF): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0; print('ok', OUT, TOTAL)
