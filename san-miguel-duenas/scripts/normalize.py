# Autorotate iPhone clips, cover-crop to 1080x1920 at 60 fps (keeps native frames for clean slow motion).
import subprocess, glob, os
from concurrent.futures import ThreadPoolExecutor
os.makedirs('norm', exist_ok=True)
def run(f):
    n = os.path.basename(f)[:-4]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-map', '0:v:0', '-map', '0:a:0', '-vf',
                    'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=60,format=yuv420p',
                    '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-c:a', 'pcm_s16le', '-ar', '48000', f'norm/{n}.mov'], check=True)
    return n
with ThreadPoolExecutor(3) as ex:
    for n in ex.map(run, sorted(glob.glob('src/*.mov'))): print(n, flush=True)
