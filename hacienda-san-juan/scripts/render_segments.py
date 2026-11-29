# Renders each EDL segment to a graded 1080x1920@30 intermediate with HND-second handles on both sides.
# Frame k of seg/<id>.mp4 is timeline time  t0 - HND + k/FPS.
import subprocess, numpy as np, os, sys, math
from concurrent.futures import ThreadPoolExecutor
from edl import SEGS, FPS, W, H, HND, WORK, src_path
os.makedirs(f'{WORK}/seg', exist_ok=True)

def probe_dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)

def stats(p, ss, dur):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', p, '-vf', 'fps=3,scale=108:192',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    return a.mean(0), np.median(a.mean(1))

def grade(s, p):
    m, med = stats(p, s['ss'], s['dur'] * s['speed'])
    tgt = 150.0 if s['src'] != '2149' else 132.0
    g = math.log(max(med, 8) / 255) / math.log(tgt / 255)
    g = 1 + (g - 1) * 0.6
    g = min(max(g, 0.85), 1.35)
    # gentle white balance: tame strong orange casts from tungsten interiors
    br = m[2] / max(m[0], 1)
    rr = bb = 1.0
    if br < 0.72:
        k = min(math.sqrt(0.72 / br), 1.18); rr = k ** -0.4; bb = k ** 0.6
    sat = 1.12
    f = (f"colorchannelmixer=rr={rr:.3f}:bb={bb:.3f},eq=gamma={g:.3f}:saturation={sat}:contrast=1.06,"
         "curves=master='0/0 0.12/0.10 0.5/0.52 0.88/0.90 1/0.99',")
    return f, dict(med=round(med), g=round(g, 3), br=round(br, 2))

def render(s):
    p = src_path(s['src']); sp = s['speed']
    out = f"{WORK}/seg/{s['id']}.mp4"
    N = round((s['dur'] + 2 * HND) * FPS)
    pre_src = min(s['ss'], HND * sp)
    missing = HND - pre_src / sp
    gf, info = grade(s, p)
    vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
    if s['src'] == 'extra':
        vf += f"scale={W}:{H}:flags=lanczos,hqdn3d=2:2:4:4,unsharp=5:5:1.0:5:5:0,"
    else:
        vf += f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.35:5:5:0,"
    vf += gf
    vf += f"tpad=start_mode=clone:start_duration={missing:.3f}:stop_mode=clone:stop_duration=3,format=yuv420p"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{s['ss'] - pre_src:.3f}", '-i', p, '-vf', vf, '-frames:v', str(N),
           '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', out]
    subprocess.run(cmd, check=True)
    return s['id'], info

only = sys.argv[1:]
todo = [s for s in SEGS if not only or s['id'] in only]
with ThreadPoolExecutor(4) as ex:
    for sid, info in ex.map(render, todo):
        print(sid, info, flush=True)
