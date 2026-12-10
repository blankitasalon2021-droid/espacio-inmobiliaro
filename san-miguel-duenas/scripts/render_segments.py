# Renders each EDL segment to a graded 1080x1920@30 intermediate (video only).
# Sources are pre-normalised to 1080x1920@60 by normalize.py. Results are cached by their parameters,
# so the three ideas share identical segments. Writes seg/<idea>/<id>.mp4 links to the cache.
import subprocess, numpy as np, os, sys, math, hashlib, json
from concurrent.futures import ThreadPoolExecutor
from edl import SEGS, FPS, IDEA
PREMIUM = IDEA == 6
SKIN = False   # skin-lightening pass (scripts/skin.py) tried in v3; the client preferred Dani's natural skin tone
if PREMIUM and SKIN: from skin import SEEDS, process as skin_process   # cinema-camera look: cleaner noise, filmic tone, adaptive sharpening
W, H = 1080, 1920
os.makedirs('cache', exist_ok=True); os.makedirs(f'seg/{IDEA}', exist_ok=True)
_stats = {}

def stats(src):
    if src in _stats: return _stats[src]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'norm/{src}.mov', '-vf', 'fps=2,scale=108:192',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float)
    _stats[src] = (a.mean(0), np.median(a.mean(1)))
    return _stats[src]

def grade(src):
    m, med = stats(src)
    br = m[2] / m[0]
    tgt = 160.0
    g = math.log(med / 255) / math.log(tgt / 255)
    g = min(max(1 + (g - 1) * 0.85, 0.85), 1.3)
    sat = 1.18 if br > 0.9 else 1.12
    curve = "0/0 0.15/0.135 0.5/0.51 0.85/0.87 1/0.99"
    return (f"eq=gamma={g:.3f}:saturation={sat}:contrast=1.07,curves=master='{curve}',")

def render(s):
    key = {k: s.get(k) for k in ('src', 'ss', 'dur', 'speed', 'freeze', 'closing', 'punch')}
    key['ss'] = round(key['ss'], 3)
    if PREMIUM:
        key['look'] = 'premium1'
        if SKIN and s['id'] in SEEDS and s.get('sync'): key['skin'] = ('v1', SEEDS[s['id']])
    h = hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:12]
    out = f"cache/{h}.mp4"
    link = f"seg/{IDEA}/{s['id']}.mp4"
    if os.path.lexists(link): os.remove(link)
    os.symlink(os.path.abspath(out), link)
    if os.path.exists(out): return s['id'], 'cached'
    nfr = round(s['dur'] * FPS)
    sp = s.get('speed', 1.0)
    srcdur = s['dur'] * sp + 0.2
    vf = ''
    if s.get('freeze'):
        vf += f"select='eq(n\\,0)',loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,"
    elif sp != 1.0:
        vf += f"setpts=PTS/{sp},fps={FPS}," if sp >= 0.5 else f"setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci,"
    else:
        vf += f"fps={FPS},"
    if s.get('punch') is not None:
        # quick push-in on the presenter (ease-out over 0.3 s) to 112 %
        p0 = s['punch']
        z = f"(1+0.12*(1-pow(1-min(max((t-{p0})/0.3,0),1),3)))"
        vf += f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=bicubic,crop={W}:{H},"
    if PREMIUM:
        vf += ("hqdn3d=2:1.5:4:4," + grade(s['src']) +
               "curves=master='0/0.012 0.12/0.10 0.35/0.34 0.65/0.68 0.9/0.92 1/0.985',"
               "colorbalance=rs=-0.02:bs=0.025:rh=0.025:bh=-0.02,vibrance=intensity=0.16,"
               "cas=strength=0.6,")
    else:
        vf += "hqdn3d=1:1:2:2,unsharp=5:5:0.4:5:5:0," + grade(s['src'])
    if s.get('closing'):
        vf += "gblur=sigma=18,eq=brightness=-0.03:saturation=1.05,"
    vf += "format=yuv420p"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(s['ss']), '-t', f'{srcdur:.3f}', '-i', f"norm/{s['src']}.mov",
           '-vf', vf, '-frames:v', str(nfr), '-an', '-c:v', 'libx264', '-crf', '10' if PREMIUM else '12', '-preset', 'medium',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out + '.tmp.mp4']
    subprocess.run(cmd, check=True)
    if key.get('skin'):
        skin_process(out + '.tmp.mp4', out + '.skin.mp4', SEEDS[s['id']], FPS); os.replace(out + '.skin.mp4', out + '.tmp.mp4')
    os.replace(out + '.tmp.mp4', out)
    return s['id'], 'rendered'

if __name__ == '__main__':
    todo = [s for s in SEGS if not sys.argv[1:] or s['id'] in sys.argv[1:]]
    for s in todo: stats(s['src'])
    with ThreadPoolExecutor(4) as ex:
        for sid, info in ex.map(render, todo): print(sid, info, flush=True)
