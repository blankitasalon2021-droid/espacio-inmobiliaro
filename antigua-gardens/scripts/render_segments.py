# Renders each EDL segment to a graded 1080x1920@30 intermediate (video only).
# Grade: per-clip white balance + exposure normalisation, gentle S-curve, controlled saturation,
# warm-neutral luxury look (no crushed blacks, no HDR look), light denoise + sharpening.
import subprocess, numpy as np, os, sys, math
from concurrent.futures import ThreadPoolExecutor
from edl import SEGS, FPS
os.makedirs('seg', exist_ok=True)
W, H = 1080, 1920
TALENT = {'IMG_2541', 'IMG_2510', 'IMG_2536', 'IMG_2504', 'IMG_2503'}


def stats(src, ss, dur, pre):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(max(dur, 1)), '-i', f'raw/{src}.mov',
                          '-vf', pre + 'fps=3,scale=108:192', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    return a.mean(0), float(np.median(a.mean(1)))


def grade(s, pre):
    m, med = stats(s['src'], s['ss'], s['dur'], pre)
    br = m[2] / m[0]
    exterior = s['src'] in ('IMG_2486', 'IMG_2537', 'IMG_2541', 'IMG_2539', 'IMG_2545', 'IMG_2546', 'IMG_2608')
    # white balance toward warm-neutral (keep creams/terracotta authentic)
    target = 0.93 if not exterior else 1.0
    rg = gg = bg = 1.0
    if not exterior and br < target:
        k = min(math.sqrt(target / br), 1.22)
        rg = k ** -0.4; bg = k ** 0.6
    if not exterior and br > 0.98:          # too cool interior
        k = min(math.sqrt(br / 0.94), 1.1)
        rg = k ** 0.5; bg = k ** -0.5
    tgt = 150.0 if exterior else 168.0
    g = math.log(max(med, 5) / 255) / math.log(tgt / 255)
    g = 1 + (g - 1) * 0.8
    g = min(max(g, 0.88), 1.45)
    if s.get('night'): g = 1.08
    sat = 1.10 if not exterior else 1.14
    curve = "0/0.015 0.12/0.11 0.5/0.52 0.82/0.86 1/0.985"
    # subtle golden warmth in highlights, neutral-cool shadows (luxury look)
    look = "colorbalance=rs=-0.015:bs=0.02:rh=0.03:bh=-0.03,"
    f = (f"colorchannelmixer=rr={rg:.3f}:gg={gg:.3f}:bb={bg:.3f},"
         f"eq=gamma={g:.3f}:saturation={sat}:contrast=1.05,"
         f"curves=master='{curve}',{look}")
    if exterior and not s.get('night'):   # lift subject/shadows on backlit dusk terrace, keep sky
        f += "curves=r='0/0 0.25/0.29 1/1':g='0/0 0.25/0.29 1/1':b='0/0 0.25/0.285 1/1',"
    return f, dict(br=round(br, 2), med=round(med), gamma=round(g, 3), rg=round(rg, 3), bg=round(bg, 3))


def render(s):
    out = f"seg/{s['id']}.mp4"
    nfr = round(s['dur'] * FPS)
    sp = s.get('speed', 1.0)
    srcdur = s['dur'] * sp + 0.25
    pre = f"crop={s['crop']}," if s.get('crop') else ''
    gf, info = grade(s, pre)
    vf = pre
    if s.get('freeze'):
        vf += f"select='eq(n\\,0)',loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,"
    elif sp != 1.0:
        vf += f"setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
    else:
        vf += f"fps={FPS},"
    vf += f"scale={W}:{H}:flags=lanczos,"
    if s.get('push'):
        z = s['push']; D = s['dur']
        vf += (f"scale=w='trunc({W}*(1+{z}*t/{D})/2)*2':h='trunc({H}*(1+{z}*t/{D})/2)*2':eval=frame:flags=bicubic,"
               f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2,")
    vf += ("hqdn3d=4:3:6:6," if s.get('night') else "") + "hqdn3d=1.2:1.2:2.5:2.5,unsharp=5:5:0.45:5:5:0,"
    vf += gf
    if s.get('closing'):
        vf += "gblur=sigma=22,eq=brightness=-0.12:saturation=0.95:contrast=0.95,vignette=angle=PI/4,"
    vf += "format=yuv420p"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(s['ss']), '-t', f'{srcdur:.3f}', '-i', f"raw/{s['src']}.mov",
           '-vf', vf, '-frames:v', str(nfr), '-an', '-r', str(FPS), '-c:v', 'libx264', '-crf', '13', '-preset', 'medium',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out]
    subprocess.run(cmd, check=True)
    return s['id'], info


only = sys.argv[1:]
todo = [s for s in SEGS if not only or s['id'] in only]
todo.sort(key=lambda s: -(s['dur'] if s.get('speed', 1) != 1 else 0))
with ThreadPoolExecutor(4) as ex:
    for sid, info in ex.map(render, todo):
        print(sid, info, flush=True)
